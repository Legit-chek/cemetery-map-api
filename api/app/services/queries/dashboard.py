from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models import Burial, BurialPlace, Cemetery, Quarter, TaskStatus
from app.schemas.common import TaskStatusOut
from app.schemas.web import DashboardOut, DashboardSummaryOut
from app.services.ownership import filter_owned
from app.services.queries.burials import list_burials_query
from app.services.queries.cemeteries import list_cemeteries_query
from app.services.tasks import list_recent_tasks_query


def _parse_task_result(value: str | None):
    if not value:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def get_dashboard_query(db: Session, user) -> DashboardOut:
    cemeteries_query = filter_owned(db.query(Cemetery), Cemetery, user)
    quarters_query = filter_owned(db.query(Quarter), Quarter, user)
    places_query = filter_owned(db.query(BurialPlace), BurialPlace, user)
    burials_query = filter_owned(db.query(Burial), Burial, user)
    tasks_query = filter_owned(db.query(TaskStatus), TaskStatus, user).filter(TaskStatus.archived_at.is_(None))

    summary = DashboardSummaryOut(
        cemeteries_total=cemeteries_query.count(),
        quarters_total=quarters_query.count(),
        burial_places_total=places_query.count(),
        free_places_total=places_query.filter(BurialPlace.status == "free").count(),
        burials_total=burials_query.count(),
        pending_tasks_total=tasks_query.filter(TaskStatus.status.in_(("pending", "in_progress"))).count(),
        failed_tasks_total=tasks_query.filter(TaskStatus.status == "failed").count(),
    )

    cemeteries = list_cemeteries_query(db, user, search=None, status=None, page=1, page_size=5).items
    recent_burials = list_burials_query(
        db=db,
        user=user,
        q=None,
        cemetery_id=None,
        quarter_id=None,
        status=None,
        burial_place_id=None,
        burial_date_from=None,
        burial_date_to=None,
        page=1,
        page_size=5,
    ).items
    recent_tasks = [
        TaskStatusOut(
            task_id=row.task_id,
            name=row.name,
            status=row.status,
            owner_id=row.owner_id,
            attempts=row.attempts,
            result=_parse_task_result(row.result),
            created_at=row.created_at,
            updated_at=row.updated_at,
            archived_at=row.archived_at,
        )
        for row in list_recent_tasks_query(db, user, limit=5)
    ]

    return DashboardOut(summary=summary, cemeteries=cemeteries, recent_burials=recent_burials, recent_tasks=recent_tasks)
