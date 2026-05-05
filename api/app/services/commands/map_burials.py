from __future__ import annotations

from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Burial, BurialPlace, Cemetery, Quarter
from app.schemas.command import MapBurialCreateCommand
from app.services.audit import log_action
from app.services.events import BurialCreated, publish_domain_event
from app.services.ownership import filter_owned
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


def _ensure_quarter_belongs_to_cemetery(cemetery: Cemetery, quarter: Quarter | None) -> None:
    if quarter and quarter.cemetery_id != cemetery.id:
        raise AppError(
            code="quarter_cemetery_mismatch",
            message="Квартал не принадлежит выбранному кладбищу",
            status_code=400,
            details={"quarter_id": quarter.id, "cemetery_id": cemetery.id},
        )


def _ensure_place_fits_quarter(payload: MapBurialCreateCommand, quarter: Quarter | None) -> None:
    if quarter is None or payload.existing_burial_place_id is not None:
        return
    assert payload.x is not None and payload.y is not None and payload.width is not None and payload.height is not None
    min_x = Decimal(quarter.x or 0)
    min_y = Decimal(quarter.y or 0)
    max_x = min_x + Decimal(quarter.width or 0)
    max_y = min_y + Decimal(quarter.height or 0)
    place_x = Decimal(payload.x)
    place_y = Decimal(payload.y)
    place_max_x = place_x + Decimal(payload.width)
    place_max_y = place_y + Decimal(payload.height)
    if place_x < min_x or place_y < min_y or place_max_x > max_x or place_max_y > max_y:
        raise AppError(
            code="burial_place_outside_quarter",
            message="Место должно находиться внутри границ выбранного квартала",
            status_code=400,
            details={"quarter_id": quarter.id},
        )


def _ensure_unique_place_number(db: Session, user, *, cemetery_id: int, quarter_id: int | None, place_number: str) -> None:
    query = filter_owned(db.query(BurialPlace), BurialPlace, user).filter(
        BurialPlace.cemetery_id == cemetery_id,
        BurialPlace.place_number == place_number,
    )
    if quarter_id is None:
        query = query.filter(BurialPlace.quarter_id.is_(None))
    else:
        query = query.filter(BurialPlace.quarter_id == quarter_id)
    if query.first() is not None:
        raise AppError(
            code="burial_place_number_duplicate",
            message="Место с таким номером уже существует в этом квартале",
            status_code=409,
            details={"quarter_id": quarter_id, "place_number": place_number},
        )


def _get_existing_free_place(db: Session, user, payload: MapBurialCreateCommand) -> BurialPlace | None:
    if payload.existing_burial_place_id is None:
        return None
    place = (
        filter_owned(db.query(BurialPlace), BurialPlace, user)
        .filter(BurialPlace.id == payload.existing_burial_place_id)
        .with_for_update()
        .first()
    )
    if not place:
        raise AppError(code="burial_place_not_found", message="Место захоронения не найдено", status_code=404)
    if place.status == "occupied":
        raise AppError(
            code="burial_place_occupied",
            message="Место захоронения уже занято",
            status_code=409,
            details={"burial_place_id": place.id},
        )
    return place


def create_map_burial_command(db: Session, user, payload: MapBurialCreateCommand, client_ip: str | None = None):
    cemetery = _get_cemetery(db, user, payload.cemetery_id)
    quarter = _get_quarter(db, user, payload.quarter_id) if payload.quarter_id else None
    _ensure_quarter_belongs_to_cemetery(cemetery, quarter)
    _ensure_place_fits_quarter(payload, quarter)

    existing_place = _get_existing_free_place(db, user, payload)
    if existing_place:
        if existing_place.cemetery_id != cemetery.id:
            raise AppError(
                code="burial_place_cemetery_mismatch",
                message="Место не принадлежит выбранному кладбищу",
                status_code=400,
                details={"burial_place_id": existing_place.id, "cemetery_id": cemetery.id},
            )
        if quarter and existing_place.quarter_id and existing_place.quarter_id != quarter.id:
            raise AppError(
                code="burial_place_quarter_mismatch",
                message="Место не принадлежит выбранному кварталу",
                status_code=400,
                details={"burial_place_id": existing_place.id, "quarter_id": quarter.id},
            )
        place = existing_place
        burial_number = place.place_number
    else:
        assert payload.place_number is not None
        _ensure_unique_place_number(
            db,
            user,
            cemetery_id=payload.cemetery_id,
            quarter_id=payload.quarter_id,
            place_number=payload.place_number,
        )
        place = BurialPlace(
            cemetery_id=payload.cemetery_id,
            quarter_id=payload.quarter_id,
            place_number=payload.place_number,
            place_type=payload.place_type,
            status="occupied",
            width_m=payload.width_m,
            height_m=payload.height_m,
            area_sq_m=Decimal(payload.width_m) * Decimal(payload.height_m),
            x=payload.x,
            y=payload.y,
            width=payload.width,
            height=payload.height,
            rotation=payload.rotation,
            shape=payload.shape,
            owner_id=user.id,
        )
        db.add(place)
        db.flush()
        burial_number = payload.place_number

    burial = Burial(
        cemetery_id=cemetery.id,
        quarter_id=quarter.id if quarter else place.quarter_id,
        burial_place_id=place.id,
        burial_number=burial_number,
        type=place.place_type,
        status="occupied",
        deceased_full_name=payload.deceased_full_name,
        deceased_birth_date=payload.deceased_birth_date,
        deceased_death_date=payload.deceased_death_date,
        burial_date=payload.burial_date,
        responsible_person_full_name=payload.responsible_person_full_name,
        responsible_person_phone=payload.responsible_person_phone,
        funeral_company=payload.funeral_company,
        notes=payload.notes,
        owner_id=user.id,
    )
    place.status = "occupied"
    db.add(burial)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise AppError(
            code="burial_place_number_duplicate",
            message="Место с таким номером уже существует в этом квартале",
            status_code=409,
            details={"quarter_id": payload.quarter_id, "place_number": payload.place_number},
        ) from exc

    db.refresh(place)
    db.refresh(burial)
    log_action(
        db,
        user.id,
        "create",
        "burial_places",
        place.id,
        new_value={"place_number": place.place_number, "quarter_id": place.quarter_id, "status": place.status},
        ip_address=client_ip,
    )
    log_action(
        db,
        user.id,
        "create",
        "burials",
        burial.id,
        new_value={"burial_number": burial.burial_number, "burial_place_id": burial.burial_place_id},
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
    return get_burial_detail_query(db, user, burial.id), place.id, task_row.task_id
