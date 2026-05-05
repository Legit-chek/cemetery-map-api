from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import Quarter, User
from app.schemas.command import QuarterCreateCommand, QuarterUpdateCommand
from app.schemas.common import QuarterCreate, QuarterOut
from app.services.audit import log_action
from app.services.commands.quarters import create_quarter_command, update_quarter_command
from app.services.ownership import assert_owner, filter_owned

router = APIRouter(prefix="/quarters", tags=["quarters"])
commands_router = APIRouter(
    prefix="/commands/quarters",
    tags=["quarter-commands"],
    dependencies=[Depends(require_role("manager", "admin"))],
)

@router.get("", response_model=list[QuarterOut])
def list_quarters(
    cemetery_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = filter_owned(db.query(Quarter), Quarter, user)
    if cemetery_id is not None:
        query = query.filter(Quarter.cemetery_id == cemetery_id)
    return query.order_by(Quarter.name).all()

@router.post("", response_model=QuarterOut, dependencies=[Depends(require_role("manager", "admin"))])
def create_quarter(
    payload: QuarterCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = Quarter(**payload.model_dump(), owner_id=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "create", "quarters", obj.id, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.get("/{quarter_id}", response_model=QuarterOut)
def get_quarter(quarter_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return assert_owner(db.get(Quarter, quarter_id), user)

@router.put("/{quarter_id}", response_model=QuarterOut, dependencies=[Depends(require_role("manager", "admin"))])
def update_quarter(
    quarter_id: int,
    payload: QuarterCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = assert_owner(db.get(Quarter, quarter_id), user)
    old = {"name": obj.name, "status": obj.status, "cemetery_id": obj.cemetery_id}
    for key, value in payload.model_dump().items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "update", "quarters", obj.id, old_value=old, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj


@commands_router.post("", response_model=QuarterOut)
def create_quarter_command_endpoint(
    payload: QuarterCreateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return create_quarter_command(db, user, payload, request.client.host if request.client else None)


@commands_router.put("/{quarter_id}", response_model=QuarterOut)
def update_quarter_command_endpoint(
    quarter_id: int,
    payload: QuarterUpdateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return update_quarter_command(db, user, quarter_id, payload, request.client.host if request.client else None)
