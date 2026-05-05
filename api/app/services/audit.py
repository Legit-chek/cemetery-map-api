import json
from sqlalchemy.orm import Session
from app.models import AuditLog

def log_action(db: Session, user_id: int | None, action: str, table_name: str, record_id: int | None = None, old_value=None, new_value=None, ip_address: str | None = None):
    row = AuditLog(
        user_id=user_id,
        action=action,
        table_name=table_name,
        record_id=record_id,
        old_value=json.dumps(old_value, ensure_ascii=False, default=str) if old_value is not None else None,
        new_value=json.dumps(new_value, ensure_ascii=False, default=str) if new_value is not None else None,
        ip_address=ip_address,
    )
    db.add(row)
    db.commit()
