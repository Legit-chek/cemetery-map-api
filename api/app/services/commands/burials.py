from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Burial, BurialPlace, Cemetery, Quarter
from app.schemas.command import BurialCreateCommand, BurialUpdateCommand
from app.services.audit import log_action
from app.services.events import BurialCreated, BurialUpdated, publish_domain_event
from app.services.ownership import assert_owner, filter_owned
from app.services.queries.burials import get_burial_detail_query


def _get_cemetery(db: Session, user, cemetery_id: int) -> Cemetery:
    cemetery = filter_owned(db.query(Cemetery), Cemetery, user).filter(Cemetery.id == cemetery_id).first()
    if not cemetery:
        raise AppError(code="cemetery_not_found", message="Кладбище не найдено", status_code=404)
    return cemetery


def _get_quarter(db: Session, user, quarter_id: int) -> Quarter:
    quarter = filter_owned(db.query(Quarter), Quarter, user).filter(Quarter.id == quarter_id).first()
    if not quarter:
        raise AppError(code="quarter_not_found", message="Квартал не найден", status_code=404)
    return quarter


def _get_burial_place(db: Session, user, burial_place_id: int, lock: bool = False) -> BurialPlace:
    query = filter_owned(db.query(BurialPlace), BurialPlace, user).filter(BurialPlace.id == burial_place_id)
    if lock:
        query = query.with_for_update()
    place = query.first()
    if not place:
        raise AppError(code="burial_place_not_found", message="Место захоронения не найдено", status_code=404)
    return place


def _ensure_place_available(db: Session, place: BurialPlace, current_burial_id: int | None = None) -> None:
    existing = db.query(Burial).filter(Burial.burial_place_id == place.id).with_for_update()
    if current_burial_id is not None:
        existing = existing.filter(Burial.id != current_burial_id)
    if existing.first() is not None or place.status == "occupied":
        raise AppError(
            code="burial_place_occupied",
            message="Место захоронения уже занято",
            status_code=409,
            details={"burial_place_id": place.id},
        )


def _normalize_payload(db: Session, user, payload: BurialCreateCommand | BurialUpdateCommand) -> tuple[dict, BurialPlace, Burial | None]:
    data = payload.model_dump()
    data.pop("expected_version", None)
    cemetery = _get_cemetery(db, user, data["cemetery_id"])
    quarter = _get_quarter(db, user, data["quarter_id"]) if data.get("quarter_id") else None
    place = _get_burial_place(db, user, data["burial_place_id"], lock=True)

    if place.cemetery_id != cemetery.id:
        raise AppError(
            code="burial_place_cemetery_mismatch",
            message="Место не принадлежит выбранному кладбищу",
            status_code=400,
            details={"burial_place_id": place.id, "cemetery_id": cemetery.id},
        )

    place_quarter = None
    if place.quarter_id is not None:
        place_quarter = _get_quarter(db, user, place.quarter_id)
        if place_quarter.cemetery_id != cemetery.id:
            raise AppError(
                code="quarter_cemetery_mismatch",
                message="Квартал не принадлежит выбранному кладбищу",
                status_code=400,
                details={"quarter_id": place_quarter.id, "cemetery_id": cemetery.id},
            )

    if quarter and quarter.cemetery_id != cemetery.id:
        raise AppError(
            code="quarter_cemetery_mismatch",
            message="Квартал не принадлежит выбранному кладбищу",
            status_code=400,
            details={"quarter_id": quarter.id, "cemetery_id": cemetery.id},
        )

    if quarter and place.quarter_id and quarter.id != place.quarter_id:
        raise AppError(
            code="burial_place_quarter_mismatch",
            message="Место не принадлежит выбранному кварталу",
            status_code=400,
            details={"burial_place_id": place.id, "quarter_id": quarter.id},
        )

    if quarter is None and place_quarter is not None:
        data["quarter_id"] = place_quarter.id

    return data, place, quarter


def _release_place_if_unused(db: Session, place_id: int | None, excluded_burial_id: int | None = None) -> None:
    if not place_id:
        return
    place = db.get(BurialPlace, place_id)
    if place is None:
        return
    query = db.query(Burial).filter(Burial.burial_place_id == place_id)
    if excluded_burial_id is not None:
        query = query.filter(Burial.id != excluded_burial_id)
    if query.first() is None:
        place.status = "free"


def create_burial_command(
    db: Session,
    user,
    payload: BurialCreateCommand,
    client_ip: str | None = None,
):
    data, place, _quarter = _normalize_payload(db, user, payload)
    _ensure_place_available(db, place)

    burial = Burial(**data, owner_id=user.id)
    place.status = "occupied"
    db.add(burial)
    db.commit()
    db.refresh(burial)
    log_action(
        db,
        user.id,
        "create",
        "burials",
        burial.id,
        new_value=data,
        ip_address=client_ip,
    )
    task_row = publish_domain_event(
        db,
        BurialCreated(
            burial_id=burial.id,
            cemetery_ids=[burial.cemetery_id],
            quarter_ids=[burial.quarter_id] if burial.quarter_id is not None else [],
            owner_id=user.id,
        ),
    )
    return get_burial_detail_query(db, user, burial.id), task_row.task_id


def update_burial_command(
    db: Session,
    user,
    burial_id: int,
    payload: BurialUpdateCommand,
    client_ip: str | None = None,
):
    burial = assert_owner(
        filter_owned(db.query(Burial), Burial, user).filter(Burial.id == burial_id).with_for_update().first(),
        user,
        "burial_not_found",
        "Захоронение не найдено",
    )
    if burial.version != payload.expected_version:
        raise AppError(
            code="burial_revision_conflict",
            message="Запись уже была изменена другим пользователем. Обновите карточку и повторите попытку.",
            status_code=409,
            details={"current_version": burial.version},
        )
    old_values = {column.name: getattr(burial, column.name) for column in burial.__table__.columns}
    old_place_id = burial.burial_place_id
    old_cemetery_id = burial.cemetery_id
    old_quarter_id = burial.quarter_id

    data, new_place, _quarter = _normalize_payload(db, user, payload)
    if new_place.id != old_place_id:
        _ensure_place_available(db, new_place, current_burial_id=burial.id)
    else:
        new_place.status = "occupied"

    for field, value in data.items():
        setattr(burial, field, value)

    burial.version += 1
    new_place.status = "occupied"
    if old_place_id != new_place.id:
        _release_place_if_unused(db, old_place_id, excluded_burial_id=burial.id)

    db.commit()
    db.refresh(burial)
    log_action(
        db,
        user.id,
        "update",
        "burials",
        burial.id,
        old_value=old_values,
        new_value=data,
        ip_address=client_ip,
    )
    task_row = publish_domain_event(
        db,
        BurialUpdated(
            burial_id=burial.id,
            cemetery_ids=[old_cemetery_id, burial.cemetery_id],
            quarter_ids=[old_quarter_id, burial.quarter_id],
            owner_id=user.id,
        ),
    )
    return get_burial_detail_query(db, user, burial.id), task_row.task_id
