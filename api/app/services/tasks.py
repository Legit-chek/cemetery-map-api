from __future__ import annotations

import json
from uuid import uuid4

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import TaskStatus
from app.services.ownership import filter_owned


def enqueue_tracked_task(
    db: Session,
    task,
    *,
    name: str,
    owner_id: int,
    args: list | None = None,
    kwargs: dict | None = None,
    countdown: int = 0,
) -> TaskStatus:
    task_id = uuid4().hex
    row = TaskStatus(task_id=task_id, name=name, status="pending", owner_id=owner_id, attempts=0)
    db.add(row)
    db.commit()

    try:
        task.apply_async(args=args or [], kwargs=kwargs or {}, countdown=countdown, task_id=task_id)
    except Exception as exc:
        row.status = "failed"
        row.result = json.dumps({"error": str(exc)}, ensure_ascii=False)
        db.commit()
    else:
        db.refresh(row)

    return row


def get_task_status_query(db: Session, user, task_id: str) -> TaskStatus:
    row = filter_owned(db.query(TaskStatus), TaskStatus, user).filter(TaskStatus.task_id == task_id).first()
    if not row:
        raise AppError(code="task_not_found", message="Задача не найдена", status_code=404)
    return row


def list_recent_tasks_query(db: Session, user, limit: int = 5) -> list[TaskStatus]:
    return (
        filter_owned(db.query(TaskStatus), TaskStatus, user)
        .filter(TaskStatus.archived_at.is_(None))
        .order_by(TaskStatus.created_at.desc(), TaskStatus.id.desc())
        .limit(limit)
        .all()
    )


def archive_old_task_statuses(db: Session, older_than_days: int) -> int:
    threshold = datetime.now(timezone.utc) - timedelta(days=older_than_days)
    rows = (
        db.query(TaskStatus)
        .filter(
            TaskStatus.archived_at.is_(None),
            TaskStatus.created_at < threshold,
            TaskStatus.status.in_(("success", "failed")),
        )
        .all()
    )
    now = datetime.now(timezone.utc)
    for row in rows:
        row.archived_at = now
    db.commit()
    return len(rows)
