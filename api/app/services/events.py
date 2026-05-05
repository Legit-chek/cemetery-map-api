from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.services.tasks import enqueue_tracked_task
from app.tasks.stats_tasks import recalculate_stats_task


@dataclass(frozen=True)
class BurialCreated:
    burial_id: int
    cemetery_ids: list[int]
    quarter_ids: list[int]
    owner_id: int

    @property
    def event_name(self) -> str:
        return "BurialCreated"


@dataclass(frozen=True)
class BurialUpdated:
    burial_id: int
    cemetery_ids: list[int]
    quarter_ids: list[int]
    owner_id: int

    @property
    def event_name(self) -> str:
        return "BurialUpdated"


def publish_domain_event(db: Session, event: BurialCreated | BurialUpdated):
    return enqueue_tracked_task(
        db,
        recalculate_stats_task,
        name="recalculate_stats",
        owner_id=event.owner_id,
        args=[event.event_name, event.burial_id, event.cemetery_ids, event.quarter_ids],
    )
