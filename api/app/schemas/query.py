from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class PaginatedResponse(BaseModel):
    total: int
    page: int
    page_size: int


class CemeteryStatsOut(BaseModel):
    quarter_count: int
    burial_place_count: int
    free_place_count: int
    burial_count: int


class CemeteryListItemOut(BaseModel):
    id: int
    name: str
    status: str
    area: Decimal
    has_quarters: bool
    address: str | None
    notes: str | None = None
    owner_id: int
    stats: CemeteryStatsOut


class CemeteryListResponse(PaginatedResponse):
    items: list[CemeteryListItemOut]


class CemeteryDetailOut(CemeteryListItemOut):
    owner_id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None


class QuarterStatsOut(BaseModel):
    burial_place_count: int
    free_place_count: int
    burial_count: int


class QuarterListItemOut(BaseModel):
    id: int
    cemetery_id: int
    cemetery_name: str
    name: str
    status: str
    owner_id: int
    x: Decimal
    y: Decimal
    width: Decimal
    height: Decimal
    notes: str | None = None
    stats: QuarterStatsOut


class QuarterListResponse(PaginatedResponse):
    items: list[QuarterListItemOut]


class BurialPlaceListItemOut(BaseModel):
    id: int
    version: int
    cemetery_id: int
    cemetery_name: str
    quarter_id: int | None
    quarter_name: str | None
    owner_id: int
    place_number: str
    place_type: str
    status: str
    area_sq_m: Decimal
    width_m: Decimal
    height_m: Decimal
    x: Decimal
    y: Decimal
    width: Decimal
    height: Decimal
    rotation: Decimal
    shape: str
    notes: str | None


class BurialPlaceListResponse(PaginatedResponse):
    items: list[BurialPlaceListItemOut]


class BurialPlaceDetailOut(BurialPlaceListItemOut):
    owner_id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None


class BurialListItemOut(BaseModel):
    id: int
    version: int
    cemetery_id: int
    cemetery_name: str
    quarter_id: int | None
    quarter_name: str | None
    burial_place_id: int | None
    burial_place_number: str | None
    owner_id: int
    burial_number: str
    type: str
    status: str
    deceased_full_name: str
    deceased_death_date: date | None
    burial_date: date | None
    responsible_person_full_name: str | None
    funeral_company: str | None


class BurialListResponse(PaginatedResponse):
    items: list[BurialListItemOut]


class BurialDetailOut(BurialListItemOut):
    deceased_birth_date: date | None
    responsible_person_phone: str | None
    notes: str | None
    created_at: datetime | None = None
    updated_at: datetime | None = None


class MapViewportOut(BaseModel):
    min_x: Decimal
    min_y: Decimal
    max_x: Decimal
    max_y: Decimal
    width: Decimal
    height: Decimal


class MapQuarterOut(BaseModel):
    id: int
    owner_id: int
    cemetery_id: int
    name: str
    status: str
    x: Decimal
    y: Decimal
    width: Decimal
    height: Decimal
    notes: str | None = None


class MapPlaceOut(BaseModel):
    id: int
    version: int
    owner_id: int
    cemetery_id: int
    quarter_id: int | None
    quarter_name: str | None
    place_number: str
    place_type: str
    status: str
    x: Decimal
    y: Decimal
    width: Decimal
    height: Decimal
    rotation: Decimal
    width_m: Decimal
    height_m: Decimal
    shape: str
    burial_id: int | None = None
    deceased_full_name: str | None = None
    deceased_birth_date: date | None = None
    deceased_death_date: date | None = None
    burial_date: date | None = None
    responsible_person_full_name: str | None = None
    responsible_person_phone: str | None = None
    funeral_company: str | None = None
    notes: str | None = None
    can_move: bool
    can_resize: bool
    can_change_shape: bool
    is_selectable: bool


class CemeteryMapOut(BaseModel):
    cemetery_id: int
    cemetery_name: str
    owner_id: int
    quarter_id: int | None
    viewport: MapViewportOut
    quarters: list[MapQuarterOut]
    places: list[MapPlaceOut]
