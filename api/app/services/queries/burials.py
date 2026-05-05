from datetime import date

from sqlalchemy.orm import selectinload

from app.core.errors import AppError
from app.models import Burial
from app.schemas.query import BurialDetailOut, BurialListItemOut, BurialListResponse
from app.services.ownership import filter_owned
from app.services.queries.common import paginate


def list_burials_query(
    db,
    user,
    q: str | None,
    cemetery_id: int | None,
    quarter_id: int | None,
    status: str | None,
    burial_place_id: int | None,
    burial_date_from: date | None,
    burial_date_to: date | None,
    page: int,
    page_size: int,
) -> BurialListResponse:
    query = filter_owned(db.query(Burial).options(selectinload(Burial.documents)), Burial, user)
    if q:
        pattern = f"%{q}%"
        query = query.filter(
            Burial.deceased_full_name.ilike(pattern) |
            Burial.burial_number.ilike(pattern) |
            Burial.responsible_person_full_name.ilike(pattern)
        )
    if cemetery_id is not None:
        query = query.filter(Burial.cemetery_id == cemetery_id)
    if quarter_id is not None:
        query = query.filter(Burial.quarter_id == quarter_id)
    if status:
        query = query.filter(Burial.status == status)
    if burial_place_id is not None:
        query = query.filter(Burial.burial_place_id == burial_place_id)
    if burial_date_from is not None:
        query = query.filter(Burial.burial_date >= burial_date_from)
    if burial_date_to is not None:
        query = query.filter(Burial.burial_date <= burial_date_to)

    items, total, page, page_size = paginate(query.order_by(Burial.burial_date.desc().nullslast(), Burial.id.desc()), page, page_size)
    return BurialListResponse(
        items=[
            BurialListItemOut(
                id=item.id,
                version=item.version,
                cemetery_id=item.cemetery_id,
                cemetery_name=item.cemetery.name,
                quarter_id=item.quarter_id,
                quarter_name=item.quarter.name if item.quarter else None,
                burial_place_id=item.burial_place_id,
                burial_place_number=item.burial_place.place_number if item.burial_place else None,
                owner_id=item.owner_id,
                burial_number=item.burial_number,
                type=item.type,
                status=item.status,
                deceased_full_name=item.deceased_full_name,
                deceased_death_date=item.deceased_death_date,
                burial_date=item.burial_date,
                responsible_person_full_name=item.responsible_person_full_name,
                funeral_company=item.funeral_company,
            )
            for item in items
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


def get_burial_detail_query(db, user, burial_id: int) -> BurialDetailOut:
    item = filter_owned(db.query(Burial), Burial, user).filter(Burial.id == burial_id).first()
    if not item:
        raise AppError(code="burial_not_found", message="Захоронение не найдено", status_code=404)

    return BurialDetailOut(
        id=item.id,
        version=item.version,
        cemetery_id=item.cemetery_id,
        cemetery_name=item.cemetery.name,
        quarter_id=item.quarter_id,
        quarter_name=item.quarter.name if item.quarter else None,
        burial_place_id=item.burial_place_id,
        burial_place_number=item.burial_place.place_number if item.burial_place else None,
        owner_id=item.owner_id,
        burial_number=item.burial_number,
        type=item.type,
        status=item.status,
        deceased_full_name=item.deceased_full_name,
        deceased_birth_date=item.deceased_birth_date,
        deceased_death_date=item.deceased_death_date,
        burial_date=item.burial_date,
        responsible_person_full_name=item.responsible_person_full_name,
        responsible_person_phone=item.responsible_person_phone,
        funeral_company=item.funeral_company,
        notes=item.notes,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )
