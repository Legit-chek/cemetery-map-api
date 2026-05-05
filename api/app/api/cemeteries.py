from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import Cemetery, User
from app.schemas.command import CemeteryCreateCommand, CemeteryUpdateCommand
from app.schemas.common import CemeteryCreate, CemeteryOut
from app.schemas.query import CemeteryDetailOut
from app.services.ownership import filter_owned, assert_owner
from app.services.audit import log_action
from app.services.commands.cemeteries import create_cemetery_command, update_cemetery_command

router = APIRouter(prefix="/cemeteries", tags=["cemeteries"])
commands_router = APIRouter(
    prefix="/commands/cemeteries",
    tags=["cemetery-commands"],
    dependencies=[Depends(require_role("manager", "admin"))],
)

@router.get("", response_model=list[CemeteryOut])
def list_cemeteries(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    sort: str = "name",
    status: str | None = None,
):
    sort_col = getattr(Cemetery, sort, Cemetery.name)
    query = filter_owned(db.query(Cemetery), Cemetery, user)
    if status:
        query = query.filter(Cemetery.status == status)
    return query.order_by(sort_col).all()

@router.post("", response_model=CemeteryOut, dependencies=[Depends(require_role("manager", "admin"))])
def create_cemetery(payload: CemeteryCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = Cemetery(**payload.model_dump(), owner_id=user.id)
    db.add(obj); db.commit(); db.refresh(obj)
    log_action(db, user.id, "create", "cemeteries", obj.id, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.get("/{cemetery_id}", response_model=CemeteryOut)
def get_cemetery(cemetery_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return assert_owner(db.get(Cemetery, cemetery_id), user)

@router.put("/{cemetery_id}", response_model=CemeteryOut, dependencies=[Depends(require_role("manager", "admin"))])
def update_cemetery(cemetery_id: int, payload: CemeteryCreate, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    obj = assert_owner(db.get(Cemetery, cemetery_id), user)
    old = {"name": obj.name, "status": obj.status, "area": str(obj.area)}
    for k, v in payload.model_dump().items(): setattr(obj, k, v)
    db.commit(); db.refresh(obj)
    log_action(db, user.id, "update", "cemeteries", obj.id, old_value=old, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj


@commands_router.post("", response_model=CemeteryDetailOut)
def create_cemetery_command_endpoint(
    payload: CemeteryCreateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return create_cemetery_command(db, user, payload, request.client.host if request.client else None)


@commands_router.put("/{cemetery_id}", response_model=CemeteryDetailOut)
def update_cemetery_command_endpoint(
    cemetery_id: int,
    payload: CemeteryUpdateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return update_cemetery_command(db, user, cemetery_id, payload, request.client.host if request.client else None)
