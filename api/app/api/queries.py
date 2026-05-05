from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import User
from app.schemas.query import (
    BurialDetailOut,
    BurialListResponse,
    BurialPlaceDetailOut,
    BurialPlaceListResponse,
    CemeteryMapOut,
    CemeteryDetailOut,
    CemeteryListResponse,
    QuarterListItemOut,
    QuarterListResponse,
)
from app.services.queries.burial_places import get_burial_place_detail_query, list_burial_places_query
from app.services.queries.burials import get_burial_detail_query, list_burials_query
from app.services.queries.cemeteries import (
    get_cemetery_detail_query,
    get_quarter_detail_query,
    list_cemeteries_query,
    list_quarters_query,
)
from app.services.queries.map import get_cemetery_map_query

router = APIRouter(
    prefix="/queries",
    tags=["queries"],
    dependencies=[Depends(require_role("manager", "chief_manager", "admin"))],
)


@router.get("/cemeteries", response_model=CemeteryListResponse)
def list_cemeteries(
    search: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return list_cemeteries_query(db, user, search, status, page, page_size)


@router.get("/cemeteries/{cemetery_id}", response_model=CemeteryDetailOut)
def get_cemetery(cemetery_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_cemetery_detail_query(db, user, cemetery_id)


@router.get("/cemeteries/{cemetery_id}/quarters", response_model=QuarterListResponse)
def list_cemetery_quarters(
    cemetery_id: int,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return list_quarters_query(db, user, cemetery_id, page, page_size)


@router.get("/cemeteries/{cemetery_id}/map", response_model=CemeteryMapOut)
def get_cemetery_map(
    cemetery_id: int,
    quarter_id: int | None = None,
    current_place_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_cemetery_map_query(db, user, cemetery_id, quarter_id, current_place_id)


@router.get("/quarters/{quarter_id}", response_model=QuarterListItemOut)
def get_quarter(quarter_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_quarter_detail_query(db, user, quarter_id)


@router.get("/burial-places", response_model=BurialPlaceListResponse)
def list_burial_places(
    cemetery_id: int | None = None,
    quarter_id: int | None = None,
    status: str | None = None,
    place_type: str | None = None,
    q: str | None = None,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return list_burial_places_query(db, user, cemetery_id, quarter_id, status, place_type, q, page, page_size)


@router.get("/burial-places/{burial_place_id}", response_model=BurialPlaceDetailOut)
def get_burial_place(burial_place_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_burial_place_detail_query(db, user, burial_place_id)


@router.get("/burials", response_model=BurialListResponse)
def list_burials(
    q: str | None = None,
    cemetery_id: int | None = None,
    quarter_id: int | None = None,
    status: str | None = None,
    burial_place_id: int | None = None,
    burial_date_from: date | None = None,
    burial_date_to: date | None = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return list_burials_query(
        db=db,
        user=user,
        q=q,
        cemetery_id=cemetery_id,
        quarter_id=quarter_id,
        status=status,
        burial_place_id=burial_place_id,
        burial_date_from=burial_date_from,
        burial_date_to=burial_date_to,
        page=page,
        page_size=page_size,
    )


@router.get("/burials/{burial_id}", response_model=BurialDetailOut)
def get_burial(burial_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_burial_detail_query(db, user, burial_id)
