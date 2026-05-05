from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import Application, User
from app.schemas.common import ApplicationCreate, ApplicationOut, ApplicationStatusUpdate
from app.services.audit import log_action
from app.services.ownership import assert_owner, filter_owned

router = APIRouter(prefix="/applications", tags=["applications"])

@router.get("", response_model=list[ApplicationOut])
def list_applications(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    status: str | None = None,
    kind: str | None = None,
    q: str | None = None,
):
    query = filter_owned(db.query(Application), Application, user)
    if status:
        query = query.filter(Application.status == status)
    if kind:
        query = query.filter(Application.kind == kind)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            Application.deceased_full_name.ilike(pattern) |
            Application.applicant_full_name.ilike(pattern) |
            Application.requested_burial_number.ilike(pattern)
        )
    return query.order_by(Application.created_at.desc()).all()

@router.post("", response_model=ApplicationOut, dependencies=[Depends(require_role("manager", "admin"))])
def create_application(
    payload: ApplicationCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = Application(**payload.model_dump(), owner_id=user.id, registered_by_user_id=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "create", "applications", obj.id, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.get("/{application_id}", response_model=ApplicationOut)
def get_application(application_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return assert_owner(db.get(Application, application_id), user)

@router.put("/{application_id}", response_model=ApplicationOut, dependencies=[Depends(require_role("manager", "admin"))])
def update_application(
    application_id: int,
    payload: ApplicationCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = assert_owner(db.get(Application, application_id), user)
    old = {
        "status": obj.status,
        "applicant_full_name": obj.applicant_full_name,
        "deceased_full_name": obj.deceased_full_name,
        "requested_burial_number": obj.requested_burial_number,
    }
    for key, value in payload.model_dump().items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "update", "applications", obj.id, old_value=old, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.post("/{application_id}/status", response_model=ApplicationOut, dependencies=[Depends(require_role("manager", "admin"))])
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = assert_owner(db.get(Application, application_id), user)
    old_status = obj.status
    obj.status = payload.status
    db.commit()
    db.refresh(obj)
    log_action(
        db,
        user.id,
        "update_status",
        "applications",
        obj.id,
        old_value={"status": old_status},
        new_value={"status": payload.status},
        ip_address=request.client.host,
    )
    return obj
