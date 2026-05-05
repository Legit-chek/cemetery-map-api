from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Cemetery
from app.schemas.command import CemeteryCreateCommand, CemeteryUpdateCommand
from app.schemas.query import CemeteryDetailOut
from app.services.audit import log_action
from app.services.ownership import assert_owner, filter_owned
from app.services.queries.cemeteries import get_cemetery_detail_query


def create_cemetery_command(db: Session, user, payload: CemeteryCreateCommand, client_ip: str | None = None) -> CemeteryDetailOut:
    cemetery = Cemetery(
        owner_id=user.id,
        name=payload.name,
        status=payload.status,
        area=payload.area,
        has_quarters=payload.has_quarters,
        address=payload.address,
        notes=payload.notes,
    )
    db.add(cemetery)
    db.commit()
    db.refresh(cemetery)
    log_action(
        db,
        user.id,
        "create",
        "cemeteries",
        cemetery.id,
        new_value=payload.model_dump(mode="json"),
        ip_address=client_ip,
    )
    return get_cemetery_detail_query(db, user, cemetery.id)


def update_cemetery_command(
    db: Session,
    user,
    cemetery_id: int,
    payload: CemeteryUpdateCommand,
    client_ip: str | None = None,
) -> CemeteryDetailOut:
    cemetery = filter_owned(db.query(Cemetery), Cemetery, user).filter(Cemetery.id == cemetery_id).first()
    if not cemetery:
        raise AppError(code="cemetery_not_found", message="Кладбище не найдено", status_code=404)
    cemetery = assert_owner(cemetery, user)
    old_value = {
        "name": cemetery.name,
        "status": cemetery.status,
        "area": str(cemetery.area or 0),
        "has_quarters": cemetery.has_quarters,
        "address": cemetery.address,
        "notes": cemetery.notes,
    }
    cemetery.name = payload.name
    cemetery.status = payload.status
    cemetery.area = payload.area
    cemetery.has_quarters = payload.has_quarters
    cemetery.address = payload.address
    cemetery.notes = payload.notes
    db.commit()
    db.refresh(cemetery)
    log_action(
        db,
        user.id,
        "update",
        "cemeteries",
        cemetery.id,
        old_value=old_value,
        new_value=payload.model_dump(mode="json"),
        ip_address=client_ip,
    )
    return get_cemetery_detail_query(db, user, cemetery.id)
