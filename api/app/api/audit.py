from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import AuditLog, User
from app.schemas.common import AuditLogOut

router = APIRouter(prefix="/audit", tags=["audit"])

@router.get("", response_model=list[AuditLogOut], dependencies=[Depends(require_role("manager", "admin"))])
def list_audit_logs(
    table_name: str | None = None,
    record_id: int | None = None,
    limit: int = 200,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(AuditLog)
    if table_name:
        query = query.filter(AuditLog.table_name == table_name)
    if record_id is not None:
        query = query.filter(AuditLog.record_id == record_id)
    return query.order_by(AuditLog.created_at.desc()).limit(min(limit, 500)).all()
