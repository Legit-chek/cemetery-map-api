from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Burial, BurialPlace, CemeteryStatsSnapshot, Quarter, QuarterStatsSnapshot
from app.schemas.query import CemeteryStatsOut, QuarterStatsOut


def _max_defined(*values):
    filtered = [value for value in values if value is not None]
    return max(filtered) if filtered else None


def _cemetery_last_changed_at(db: Session, cemetery_ids: list[int]) -> dict[int, datetime]:
    if not cemetery_ids:
        return {}
    quarter_changes = dict(
        db.query(Quarter.cemetery_id, func.max(Quarter.created_at))
        .filter(Quarter.cemetery_id.in_(cemetery_ids))
        .group_by(Quarter.cemetery_id)
        .all()
    )
    place_changes = dict(
        db.query(BurialPlace.cemetery_id, func.max(func.coalesce(BurialPlace.updated_at, BurialPlace.created_at)))
        .filter(BurialPlace.cemetery_id.in_(cemetery_ids))
        .group_by(BurialPlace.cemetery_id)
        .all()
    )
    burial_changes = dict(
        db.query(Burial.cemetery_id, func.max(func.coalesce(Burial.updated_at, Burial.created_at)))
        .filter(Burial.cemetery_id.in_(cemetery_ids))
        .group_by(Burial.cemetery_id)
        .all()
    )
    return {
        cemetery_id: _max_defined(
            quarter_changes.get(cemetery_id),
            place_changes.get(cemetery_id),
            burial_changes.get(cemetery_id),
        )
        for cemetery_id in cemetery_ids
    }


def _quarter_last_changed_at(db: Session, quarter_ids: list[int]) -> dict[int, datetime]:
    if not quarter_ids:
        return {}
    place_changes = dict(
        db.query(BurialPlace.quarter_id, func.max(func.coalesce(BurialPlace.updated_at, BurialPlace.created_at)))
        .filter(BurialPlace.quarter_id.in_(quarter_ids))
        .group_by(BurialPlace.quarter_id)
        .all()
    )
    burial_changes = dict(
        db.query(Burial.quarter_id, func.max(func.coalesce(Burial.updated_at, Burial.created_at)))
        .filter(Burial.quarter_id.in_(quarter_ids))
        .group_by(Burial.quarter_id)
        .all()
    )
    return {
        quarter_id: _max_defined(place_changes.get(quarter_id), burial_changes.get(quarter_id))
        for quarter_id in quarter_ids
    }


def _live_cemetery_stats(db: Session, cemetery_ids: list[int]) -> dict[int, CemeteryStatsOut]:
    if not cemetery_ids:
        return {}

    quarter_counts = dict(
        db.query(Quarter.cemetery_id, func.count(Quarter.id))
        .filter(Quarter.cemetery_id.in_(cemetery_ids))
        .group_by(Quarter.cemetery_id)
        .all()
    )
    place_counts = dict(
        db.query(BurialPlace.cemetery_id, func.count(BurialPlace.id))
        .filter(BurialPlace.cemetery_id.in_(cemetery_ids))
        .group_by(BurialPlace.cemetery_id)
        .all()
    )
    free_counts = dict(
        db.query(BurialPlace.cemetery_id, func.count(BurialPlace.id))
        .filter(BurialPlace.cemetery_id.in_(cemetery_ids), BurialPlace.status == "free")
        .group_by(BurialPlace.cemetery_id)
        .all()
    )
    burial_counts = dict(
        db.query(Burial.cemetery_id, func.count(Burial.id))
        .filter(Burial.cemetery_id.in_(cemetery_ids))
        .group_by(Burial.cemetery_id)
        .all()
    )

    return {
        cemetery_id: CemeteryStatsOut(
            quarter_count=int(quarter_counts.get(cemetery_id, 0)),
            burial_place_count=int(place_counts.get(cemetery_id, 0)),
            free_place_count=int(free_counts.get(cemetery_id, 0)),
            burial_count=int(burial_counts.get(cemetery_id, 0)),
        )
        for cemetery_id in cemetery_ids
    }


def _live_quarter_stats(db: Session, quarter_ids: list[int]) -> dict[int, QuarterStatsOut]:
    if not quarter_ids:
        return {}

    place_counts = dict(
        db.query(BurialPlace.quarter_id, func.count(BurialPlace.id))
        .filter(BurialPlace.quarter_id.in_(quarter_ids))
        .group_by(BurialPlace.quarter_id)
        .all()
    )
    free_counts = dict(
        db.query(BurialPlace.quarter_id, func.count(BurialPlace.id))
        .filter(BurialPlace.quarter_id.in_(quarter_ids), BurialPlace.status == "free")
        .group_by(BurialPlace.quarter_id)
        .all()
    )
    burial_counts = dict(
        db.query(Burial.quarter_id, func.count(Burial.id))
        .filter(Burial.quarter_id.in_(quarter_ids))
        .group_by(Burial.quarter_id)
        .all()
    )

    return {
        quarter_id: QuarterStatsOut(
            burial_place_count=int(place_counts.get(quarter_id, 0)),
            free_place_count=int(free_counts.get(quarter_id, 0)),
            burial_count=int(burial_counts.get(quarter_id, 0)),
        )
        for quarter_id in quarter_ids
    }


def get_cemetery_stats(db: Session, cemetery_ids: list[int]) -> dict[int, CemeteryStatsOut]:
    if not cemetery_ids:
        return {}
    snapshot_rows = {
        row.cemetery_id: row
        for row in db.query(CemeteryStatsSnapshot).filter(CemeteryStatsSnapshot.cemetery_id.in_(cemetery_ids)).all()
    }
    last_changed_by_id = _cemetery_last_changed_at(db, cemetery_ids)
    result: dict[int, CemeteryStatsOut] = {}
    stale_ids: list[int] = []
    for cemetery_id in cemetery_ids:
        row = snapshot_rows.get(cemetery_id)
        last_changed_at = last_changed_by_id.get(cemetery_id)
        if row is None or row.calculated_at is None or (last_changed_at is not None and row.calculated_at < last_changed_at):
            stale_ids.append(cemetery_id)
            continue
        if row is not None:
            result[cemetery_id] = CemeteryStatsOut(
                quarter_count=row.quarter_count,
                burial_place_count=row.burial_place_count,
                free_place_count=row.free_place_count,
                burial_count=row.burial_count,
            )
    if stale_ids:
        result.update(_live_cemetery_stats(db, stale_ids))
    return result


def get_quarter_stats(db: Session, quarter_ids: list[int]) -> dict[int, QuarterStatsOut]:
    if not quarter_ids:
        return {}
    snapshot_rows = {
        row.quarter_id: row
        for row in db.query(QuarterStatsSnapshot).filter(QuarterStatsSnapshot.quarter_id.in_(quarter_ids)).all()
    }
    last_changed_by_id = _quarter_last_changed_at(db, quarter_ids)
    result: dict[int, QuarterStatsOut] = {}
    stale_ids: list[int] = []
    for quarter_id in quarter_ids:
        row = snapshot_rows.get(quarter_id)
        last_changed_at = last_changed_by_id.get(quarter_id)
        if row is None or row.calculated_at is None or (last_changed_at is not None and row.calculated_at < last_changed_at):
            stale_ids.append(quarter_id)
            continue
        if row is not None:
            result[quarter_id] = QuarterStatsOut(
                burial_place_count=row.burial_place_count,
                free_place_count=row.free_place_count,
                burial_count=row.burial_count,
            )
    if stale_ids:
        result.update(_live_quarter_stats(db, stale_ids))
    return result


def _normalize_ids(ids: Iterable[int | None]) -> list[int]:
    return sorted({item for item in ids if item is not None})


def recalculate_stats_snapshots(db: Session, cemetery_ids: Iterable[int | None], quarter_ids: Iterable[int | None]) -> dict:
    normalized_cemetery_ids = _normalize_ids(cemetery_ids)
    normalized_quarter_ids = _normalize_ids(quarter_ids)
    now = datetime.now(timezone.utc)

    cemetery_stats = _live_cemetery_stats(db, normalized_cemetery_ids)
    quarter_stats = _live_quarter_stats(db, normalized_quarter_ids)

    cemetery_rows = {
        row.cemetery_id: row
        for row in db.query(CemeteryStatsSnapshot)
        .filter(CemeteryStatsSnapshot.cemetery_id.in_(normalized_cemetery_ids))
        .all()
    }
    for cemetery_id in normalized_cemetery_ids:
        row = cemetery_rows.get(cemetery_id)
        stats = cemetery_stats.get(cemetery_id, CemeteryStatsOut(quarter_count=0, burial_place_count=0, free_place_count=0, burial_count=0))
        if row is None:
            row = CemeteryStatsSnapshot(cemetery_id=cemetery_id)
            db.add(row)
        row.quarter_count = stats.quarter_count
        row.burial_place_count = stats.burial_place_count
        row.free_place_count = stats.free_place_count
        row.burial_count = stats.burial_count
        row.calculated_at = now

    quarter_rows = {
        row.quarter_id: row
        for row in db.query(QuarterStatsSnapshot)
        .filter(QuarterStatsSnapshot.quarter_id.in_(normalized_quarter_ids))
        .all()
    }
    for quarter_id in normalized_quarter_ids:
        row = quarter_rows.get(quarter_id)
        stats = quarter_stats.get(quarter_id, QuarterStatsOut(burial_place_count=0, free_place_count=0, burial_count=0))
        if row is None:
            row = QuarterStatsSnapshot(quarter_id=quarter_id)
            db.add(row)
        row.burial_place_count = stats.burial_place_count
        row.free_place_count = stats.free_place_count
        row.burial_count = stats.burial_count
        row.calculated_at = now

    db.commit()

    return {
        "calculated_at": now.isoformat(),
        "cemeteries": {str(cemetery_id): stats.model_dump() for cemetery_id, stats in cemetery_stats.items()},
        "quarters": {str(quarter_id): stats.model_dump() for quarter_id, stats in quarter_stats.items()},
    }
