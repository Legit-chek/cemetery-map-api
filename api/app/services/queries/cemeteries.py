from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.errors import AppError
from app.models import Cemetery, Quarter
from app.schemas.query import (
    CemeteryDetailOut,
    CemeteryListItemOut,
    CemeteryListResponse,
    CemeteryStatsOut,
    QuarterListItemOut,
    QuarterListResponse,
    QuarterStatsOut,
)
from app.services.ownership import filter_owned
from app.services.queries.common import paginate
from app.services.stats import get_cemetery_stats, get_quarter_stats


def list_cemeteries_query(db: Session, user, search: str | None, status: str | None, page: int, page_size: int) -> CemeteryListResponse:
    query = filter_owned(db.query(Cemetery), Cemetery, user)
    if search:
        query = query.filter(Cemetery.name.ilike(f"%{search}%"))
    if status:
        query = query.filter(Cemetery.status == status)

    items, total, page, page_size = paginate(query.order_by(Cemetery.name.asc()), page, page_size)
    stats_by_id = get_cemetery_stats(db, [item.id for item in items])
    empty_stats = CemeteryStatsOut(quarter_count=0, burial_place_count=0, free_place_count=0, burial_count=0)

    return CemeteryListResponse(
        items=[
            CemeteryListItemOut(
                id=item.id,
                name=item.name,
                status=item.status,
                area=item.area or Decimal("0"),
                has_quarters=item.has_quarters,
                address=item.address,
                notes=item.notes,
                owner_id=item.owner_id,
                stats=stats_by_id.get(item.id, empty_stats),
            )
            for item in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_cemetery_detail_query(db: Session, user, cemetery_id: int) -> CemeteryDetailOut:
    item = filter_owned(db.query(Cemetery), Cemetery, user).filter(Cemetery.id == cemetery_id).first()
    if not item:
        raise AppError(code="cemetery_not_found", message="Кладбище не найдено", status_code=404)

    stats = get_cemetery_stats(db, [item.id]).get(
        item.id,
        CemeteryStatsOut(quarter_count=0, burial_place_count=0, free_place_count=0, burial_count=0),
    )
    return CemeteryDetailOut(
        id=item.id,
        name=item.name,
        status=item.status,
        area=item.area or Decimal("0"),
        has_quarters=item.has_quarters,
        address=item.address,
        notes=item.notes,
        owner_id=item.owner_id,
        created_at=item.created_at,
        updated_at=item.updated_at,
        stats=stats,
    )

def list_quarters_query(db: Session, user, cemetery_id: int | None, page: int, page_size: int) -> QuarterListResponse:
    query = filter_owned(db.query(Quarter), Quarter, user)
    if cemetery_id is not None:
        query = query.filter(Quarter.cemetery_id == cemetery_id)

    items, total, page, page_size = paginate(query.order_by(Quarter.name.asc()), page, page_size)
    stats_by_id = get_quarter_stats(db, [item.id for item in items])
    empty_stats = QuarterStatsOut(burial_place_count=0, free_place_count=0, burial_count=0)

    return QuarterListResponse(
        items=[
            QuarterListItemOut(
                id=item.id,
                cemetery_id=item.cemetery_id,
                cemetery_name=item.cemetery.name,
                name=item.name,
                status=item.status,
                owner_id=item.owner_id,
                x=item.x or Decimal("0"),
                y=item.y or Decimal("0"),
                width=item.width or Decimal("8"),
                height=item.height or Decimal("6"),
                notes=item.notes,
                stats=stats_by_id.get(item.id, empty_stats),
            )
            for item in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_quarter_detail_query(db: Session, user, quarter_id: int) -> QuarterListItemOut:
    item = filter_owned(db.query(Quarter), Quarter, user).filter(Quarter.id == quarter_id).first()
    if not item:
        raise AppError(code="quarter_not_found", message="Квартал не найден", status_code=404)

    stats = get_quarter_stats(db, [item.id]).get(
        item.id,
        QuarterStatsOut(burial_place_count=0, free_place_count=0, burial_count=0),
    )
    return QuarterListItemOut(
        id=item.id,
        cemetery_id=item.cemetery_id,
        cemetery_name=item.cemetery.name,
        name=item.name,
        status=item.status,
        owner_id=item.owner_id,
        x=item.x or Decimal("0"),
        y=item.y or Decimal("0"),
        width=item.width or Decimal("8"),
        height=item.height or Decimal("6"),
        notes=item.notes,
        stats=stats,
    )
