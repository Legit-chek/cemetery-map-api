from __future__ import annotations

import json

from app.db.session import SessionLocal
from app.models import TaskStatus
from app.services.stats import recalculate_stats_snapshots
from app.tasks.celery_app import celery_app


@celery_app.task(
    bind=True,
    name="recalculate_stats",
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3},
)
def recalculate_stats_task(self, event_name: str, burial_id: int, cemetery_ids: list[int], quarter_ids: list[int]):
    db = SessionLocal()
    row = None
    try:
        row = db.query(TaskStatus).filter(TaskStatus.task_id == self.request.id).first()
        if row:
            row.status = "in_progress"
            row.attempts = (self.request.retries or 0) + 1
            db.commit()

        result = recalculate_stats_snapshots(db, cemetery_ids, quarter_ids)
        result["event"] = event_name
        result["burial_id"] = burial_id

        if row:
            row.status = "success"
            row.result = json.dumps(result, ensure_ascii=False)
            db.commit()
        return result
    except Exception as exc:
        if row:
            max_retries = getattr(self, "max_retries", 0) or 0
            if (self.request.retries or 0) >= max_retries:
                row.status = "failed"
            else:
                row.status = "pending"
            row.result = json.dumps(
                {
                    "error": str(exc),
                    "event": event_name,
                    "burial_id": burial_id,
                    "attempt": (self.request.retries or 0) + 1,
                    "max_retries": max_retries,
                },
                ensure_ascii=False,
            )
            db.commit()
        raise
    finally:
        db.close()
