from app.core.errors import AppError
from app.models import BurialPlace
from app.schemas.query import BurialPlaceDetailOut, BurialPlaceListItemOut, BurialPlaceListResponse
from app.services.ownership import filter_owned
from app.services.queries.common import paginate


def list_burial_places_query(db, user, cemetery_id: int | None, quarter_id: int | None, status: str | None, place_type: str | None, q: str | None, page: int, page_size: int) -> BurialPlaceListResponse:
    query = filter_owned(db.query(BurialPlace), BurialPlace, user)
    if cemetery_id is not None:
        query = query.filter(BurialPlace.cemetery_id == cemetery_id)
    if quarter_id is not None:
        query = query.filter(BurialPlace.quarter_id == quarter_id)
    if status:
        query = query.filter(BurialPlace.status == status)
    if place_type:
        query = query.filter(BurialPlace.place_type == place_type)
    if q:
        query = query.filter(BurialPlace.place_number.ilike(f"%{q}%"))

    items, total, page, page_size = paginate(query.order_by(BurialPlace.place_number.asc()), page, page_size)
    return BurialPlaceListResponse(
        items=[
            BurialPlaceListItemOut(
                id=item.id,
                version=item.version,
                cemetery_id=item.cemetery_id,
                cemetery_name=item.cemetery.name,
                quarter_id=item.quarter_id,
                quarter_name=item.quarter.name if item.quarter else None,
                owner_id=item.owner_id,
                place_number=item.place_number,
                place_type=item.place_type,
                status=item.status,
                area_sq_m=item.area_sq_m,
                width_m=item.width_m,
                height_m=item.height_m,
                x=item.x,
                y=item.y,
                width=item.width,
                height=item.height,
                rotation=item.rotation,
                shape=item.shape,
                notes=item.notes,
            )
            for item in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_burial_place_detail_query(db, user, burial_place_id: int) -> BurialPlaceDetailOut:
    item = filter_owned(db.query(BurialPlace), BurialPlace, user).filter(BurialPlace.id == burial_place_id).first()
    if not item:
        raise AppError(code="burial_place_not_found", message="Место захоронения не найдено", status_code=404)

    return BurialPlaceDetailOut(
        id=item.id,
        version=item.version,
        cemetery_id=item.cemetery_id,
        cemetery_name=item.cemetery.name,
        quarter_id=item.quarter_id,
        quarter_name=item.quarter.name if item.quarter else None,
        owner_id=item.owner_id,
        place_number=item.place_number,
        place_type=item.place_type,
        status=item.status,
        area_sq_m=item.area_sq_m,
        width_m=item.width_m,
        height_m=item.height_m,
        x=item.x,
        y=item.y,
        width=item.width,
        height=item.height,
        rotation=item.rotation,
        shape=item.shape,
        notes=item.notes,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )
