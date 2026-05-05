from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import Document, User
from app.schemas.common import DocumentCreate, DocumentOut
from app.services.audit import log_action
from app.services.ownership import assert_owner, filter_owned

router = APIRouter(prefix="/documents", tags=["documents"])

@router.get("", response_model=list[DocumentOut])
def list_documents(
    burial_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = filter_owned(db.query(Document), Document, user)
    if burial_id is not None:
        query = query.filter(Document.burial_id == burial_id)
    return query.order_by(Document.generated_at.desc()).all()

@router.post("", response_model=DocumentOut, dependencies=[Depends(require_role("manager", "admin"))])
def create_document(
    payload: DocumentCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    obj = Document(**payload.model_dump(), owner_id=user.id)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    log_action(db, user.id, "create", "documents", obj.id, new_value=payload.model_dump(), ip_address=request.client.host)
    return obj

@router.get("/{document_id}", response_model=DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return assert_owner(db.get(Document, document_id), user)
