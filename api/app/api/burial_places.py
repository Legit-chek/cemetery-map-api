from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import BurialPlace, User
from app.schemas.command import BurialPlaceCreateCommand, BurialPlaceUpdateCommand
from app.schemas.common import BurialPlaceCreate, BurialPlaceOut
from app.schemas.query import BurialPlaceDetailOut
from app.services.audit import log_action
from app.services.commands.burial_places import create_burial_place_command, update_burial_place_command
from app.services.ownership import assert_owner, filter_owned

router = APIRouter(prefix="/burial-places", tags=["burial-places"])
commands_router = APIRouter(
    prefix="/commands/burial-places",
    tags=["burial-place-commands"],
    dependencies=[Depends(require_role("manager", "admin"))],
)

@router.get("", response_model=list[BurialPlaceOut])
def list_burial_places(
    cemetery_id: int | None = None,
    quarter_id: int | None = None,
    status: str | None = None,
    place_type: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = filter_owned(db.query(BurialPlace), BurialPlace, user)
    if cemetery_id is not None:
        query = query.filter(BurialPlace.cemetery_id == cemetery_id)
    if quarter_id is not None:
        query = query.filter(BurialPlace.quarter_id == quarter_id)
    if status:
        query = query.filter(BurialPlace.status == status)
    if place_type:
        query = query.filter(BurialPlace.place_type == place_type)
    if q:
        query = query.filter(BurialPlace.place_number.ilike(f"%{q}%"))
    return query.order_by(BurialPlace.place_number).all()

@router.post("", response_model=BurialPlaceOut, dependencies=[Depends(require_role("manager", "admin"))])
def create_burial_place(
    payload: BurialPlaceCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = BurialPlace(**payload.model_dump(), owner_id=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "create", "burial_places", obj.id, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.get("/{burial_place_id}", response_model=BurialPlaceOut)
def get_burial_place(burial_place_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return assert_owner(db.get(BurialPlace, burial_place_id), user)

@router.put("/{burial_place_id}", response_model=BurialPlaceOut, dependencies=[Depends(require_role("manager", "admin"))])
def update_burial_place(
    burial_place_id: int,
    payload: BurialPlaceCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = assert_owner(db.get(BurialPlace, burial_place_id), user)
    old = {"place_number": obj.place_number, "status": obj.status, "quarter_id": obj.quarter_id}
    for key, value in payload.model_dump().items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "update", "burial_places", obj.id, old_value=old, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj


@commands_router.post("", response_model=BurialPlaceDetailOut)
def create_burial_place_command_endpoint(
    payload: BurialPlaceCreateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return create_burial_place_command(db, user, payload, request.client.host if request.client else None)


@commands_router.put("/{burial_place_id}", response_model=BurialPlaceDetailOut)
def update_burial_place_command_endpoint(
    burial_place_id: int,
    payload: BurialPlaceUpdateCommand,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return update_burial_place_command(db, user, burial_place_id, payload, request.client.host if request.client else None)
