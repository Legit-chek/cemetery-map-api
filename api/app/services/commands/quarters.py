from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Cemetery, Quarter
from app.schemas.command import QuarterCreateCommand, QuarterUpdateCommand
from app.schemas.query import QuarterListItemOut
from app.services.audit import log_action
from app.services.ownership import assert_owner, filter_owned
from app.services.queries.cemeteries import get_quarter_detail_query


def _get_cemetery(db: Session, user, cemetery_id: int) -> Cemetery:
    cemetery = filter_owned(db.query(Cemetery), Cemetery, user).filter(Cemetery.id == cemetery_id).first()
    if not cemetery:
        raise AppError(code="cemetery_not_found", message="Кладбище не найдено", status_code=404)
    return assert_owner(cemetery, user)


def create_quarter_command(db: Session, user, payload: QuarterCreateCommand, client_ip: str | None = None) -> QuarterListItemOut:
    _get_cemetery(db, user, payload.cemetery_id)
    quarter = Quarter(
        owner_id=user.id,
        cemetery_id=payload.cemetery_id,
        name=payload.name,
        status=payload.status,
        x=payload.x,
        y=payload.y,
        width=payload.width,
        height=payload.height,
        notes=payload.notes,
    )
    db.add(quarter)
    db.commit()
    db.refresh(quarter)
    log_action(
        db,
        user.id,
        "create",
        "quarters",
        quarter.id,
        new_value=payload.model_dump(mode="json"),
        ip_address=client_ip,
    )
    return get_quarter_detail_query(db, user, quarter.id)


def update_quarter_command(
    db: Session,
    user,
    quarter_id: int,
    payload: QuarterUpdateCommand,
    client_ip: str | None = None,
) -> QuarterListItemOut:
    _get_cemetery(db, user, payload.cemetery_id)
    quarter = filter_owned(db.query(Quarter), Quarter, user).filter(Quarter.id == quarter_id).first()
    if not quarter:
        raise AppError(code="quarter_not_found", message="Квартал не найден", status_code=404)
    quarter = assert_owner(quarter, user)
    geometry_changed = any(
        [
            str(quarter.x or 0) != str(payload.x),
            str(quarter.y or 0) != str(payload.y),
            str(quarter.width or 0) != str(payload.width),
            str(quarter.height or 0) != str(payload.height),
        ]
    )
    if geometry_changed:
        raise AppError(
            code="quarter_geometry_locked",
            message="После сохранения квартал нельзя перемещать или менять его размер через редактор схемы",
            status_code=409,
            details={"quarter_id": quarter_id},
        )
    old_value = {
        "cemetery_id": quarter.cemetery_id,
        "name": quarter.name,
        "status": quarter.status,
        "x": str(quarter.x or 0),
        "y": str(quarter.y or 0),
        "width": str(quarter.width or 0),
        "height": str(quarter.height or 0),
        "notes": quarter.notes,
    }
    quarter.cemetery_id = payload.cemetery_id
    quarter.name = payload.name
    quarter.status = payload.status
    quarter.notes = payload.notes
    db.commit()
    db.refresh(quarter)
    log_action(
        db,
        user.id,
        "update",
        "quarters",
        quarter.id,
        old_value=old_value,
        new_value=payload.model_dump(mode="json"),
        ip_address=client_ip,
    )
    return get_quarter_detail_query(db, user, quarter.id)
