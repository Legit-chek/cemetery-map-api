from __future__ import annotations

from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import BurialPlace, Cemetery, Quarter
from app.schemas.command import BurialPlaceCreateCommand, BurialPlaceUpdateCommand
from app.services.audit import log_action
from app.services.ownership import assert_owner, filter_owned
from app.services.queries.burial_places import get_burial_place_detail_query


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


def _validate_quarter_belongs_to_cemetery(cemetery: Cemetery, quarter: Quarter | None) -> None:
    if quarter and quarter.cemetery_id != cemetery.id:
        raise AppError(
            code="quarter_cemetery_mismatch",
            message="Квартал не принадлежит выбранному кладбищу",
            status_code=400,
            details={"quarter_id": quarter.id, "cemetery_id": cemetery.id},
        )


def _ensure_place_fits_quarter(data: dict, quarter: Quarter | None) -> None:
    if quarter is None:
        return
    min_x = Decimal(quarter.x or 0)
    min_y = Decimal(quarter.y or 0)
    max_x = min_x + Decimal(quarter.width or 0)
    max_y = min_y + Decimal(quarter.height or 0)
    place_x = Decimal(data["x"])
    place_y = Decimal(data["y"])
    place_max_x = place_x + Decimal(data["width"])
    place_max_y = place_y + Decimal(data["height"])
    if place_x < min_x or place_y < min_y or place_max_x > max_x or place_max_y > max_y:
        raise AppError(
            code="burial_place_outside_quarter",
            message="Место должно находиться внутри границ выбранного квартала",
            status_code=400,
            details={"quarter_id": quarter.id},
        )


def _ensure_unique_place_number(
    db: Session,
    user,
    *,
    cemetery_id: int,
    quarter_id: int | None,
    place_number: str,
    current_place_id: int | None = None,
) -> None:
    query = filter_owned(db.query(BurialPlace), BurialPlace, user).filter(
        BurialPlace.cemetery_id == cemetery_id,
        BurialPlace.place_number == place_number,
    )
    if quarter_id is None:
        query = query.filter(BurialPlace.quarter_id.is_(None))
    else:
        query = query.filter(BurialPlace.quarter_id == quarter_id)
    if current_place_id is not None:
        query = query.filter(BurialPlace.id != current_place_id)
    if query.first() is not None:
        raise AppError(
            code="burial_place_number_duplicate",
            message="Место с таким номером уже существует в этом квартале",
            status_code=409,
            details={"quarter_id": quarter_id, "place_number": place_number},
        )


def _normalize_payload(db: Session, user, payload: BurialPlaceCreateCommand | BurialPlaceUpdateCommand) -> dict:
    data = payload.model_dump()
    data.pop("expected_version", None)
    cemetery = _get_cemetery(db, user, data["cemetery_id"])
    quarter = _get_quarter(db, user, data["quarter_id"]) if data.get("quarter_id") else None
    _validate_quarter_belongs_to_cemetery(cemetery, quarter)
    _ensure_place_fits_quarter(data, quarter)
    data["area_sq_m"] = Decimal(data["width_m"]) * Decimal(data["height_m"])
    return data


def _ensure_occupied_place_geometry_lock(place: BurialPlace, data: dict) -> None:
    if place.status != "occupied":
        return
    locked_fields = (
        "shape",
        "x",
        "y",
        "width",
        "height",
        "width_m",
        "height_m",
        "area_sq_m",
        "rotation",
    )
    for field_name in locked_fields:
        current_value = getattr(place, field_name)
        new_value = data[field_name]
        if current_value != new_value:
            raise AppError(
                code="occupied_place_geometry_locked",
                message="Нельзя менять форму, размеры или положение занятого места",
                status_code=409,
                details={"burial_place_id": place.id},
            )


def create_burial_place_command(db: Session, user, payload: BurialPlaceCreateCommand, client_ip: str | None = None):
    data = _normalize_payload(db, user, payload)
    _ensure_unique_place_number(
        db,
        user,
        cemetery_id=data["cemetery_id"],
        quarter_id=data.get("quarter_id"),
        place_number=data["place_number"],
    )

    place = BurialPlace(**data, owner_id=user.id)
    db.add(place)
    db.commit()
    db.refresh(place)
    log_action(db, user.id, "create", "burial_places", place.id, new_value=data, ip_address=client_ip)
    return get_burial_place_detail_query(db, user, place.id)


def update_burial_place_command(
    db: Session,
    user,
    burial_place_id: int,
    payload: BurialPlaceUpdateCommand,
    client_ip: str | None = None,
):
    place = assert_owner(
        filter_owned(db.query(BurialPlace), BurialPlace, user).filter(BurialPlace.id == burial_place_id).with_for_update().first(),
        user,
        "burial_place_not_found",
        "Место захоронения не найдено",
    )
    if place.version != payload.expected_version:
        raise AppError(
            code="burial_place_revision_conflict",
            message="Место уже было изменено другим пользователем. Обновите схему и повторите попытку.",
            status_code=409,
            details={"current_version": place.version},
        )

    data = _normalize_payload(db, user, payload)
    _ensure_unique_place_number(
        db,
        user,
        cemetery_id=data["cemetery_id"],
        quarter_id=data.get("quarter_id"),
        place_number=data["place_number"],
        current_place_id=place.id,
    )
    _ensure_occupied_place_geometry_lock(place, data)

    old_values = {column.name: getattr(place, column.name) for column in place.__table__.columns}
    for field_name, value in data.items():
        setattr(place, field_name, value)
    place.version += 1

    db.commit()
    db.refresh(place)
    log_action(db, user.id, "update", "burial_places", place.id, old_value=old_values, new_value=data, ip_address=client_ip)
    return get_burial_place_detail_query(db, user, place.id)
