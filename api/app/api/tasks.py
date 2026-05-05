import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import User
from app.schemas.common import TaskArchiveOut, TaskStatusOut
from app.services.tasks import archive_old_task_statuses, get_task_status_query

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(require_role("manager", "admin"))],
)


@router.get("/{task_id}", response_model=TaskStatusOut)
def get_task_status(task_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = get_task_status_query(db, user, task_id)
    result = row.result
    if result:
        try:
            result = json.loads(result)
        except json.JSONDecodeError:
            pass
    return TaskStatusOut(
        task_id=row.task_id,
        name=row.name,
        status=row.status,
        owner_id=row.owner_id,
        attempts=row.attempts,
        result=result,
        created_at=row.created_at,
        updated_at=row.updated_at,
        archived_at=row.archived_at,
    )


@router.post("/archive-old", response_model=TaskArchiveOut, dependencies=[Depends(require_role("admin"))])
def archive_old_tasks(older_than_days: int = 30, db: Session = Depends(get_db)):
    archived_count = archive_old_task_statuses(db, older_than_days)
    return TaskArchiveOut(archived_count=archived_count, older_than_days=older_than_days)
