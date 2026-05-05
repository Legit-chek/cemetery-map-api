from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import TaskStatus, User
from app.schemas.common import TaskOut
from app.tasks.report_tasks import generate_report

router = APIRouter(prefix="/reports", tags=["reports"])

@router.post("/generate", response_model=TaskOut, dependencies=[Depends(require_role("manager", "admin"))])
def enqueue_report(delayed_seconds: int = 0, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = generate_report.apply_async(args=[user.id, delayed_seconds], countdown=delayed_seconds)
    row = TaskStatus(task_id=task.id, name="generate_report", status="pending", owner_id=user.id)
    db.add(row); db.commit()
    return TaskOut(task_id=task.id, status="pending", message="Отчет поставлен в очередь, API не ожидает завершения")

@router.get("/tasks/{task_id}", response_model=TaskOut)
def task_status(task_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    row = db.query(TaskStatus).filter(TaskStatus.task_id == task_id).first()
    if not row:
        return TaskOut(task_id=task_id, status="unknown", message="Задача не найдена")
    return TaskOut(task_id=task_id, status=row.status, message=row.result)
