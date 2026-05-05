from decimal import Decimal

from pydantic import BaseModel

from app.schemas.common import TaskStatusOut
from app.schemas.query import BurialListItemOut, CemeteryListItemOut, MapPlaceOut, MapQuarterOut, MapViewportOut


class DashboardSummaryOut(BaseModel):
    cemeteries_total: int
    quarters_total: int
    burial_places_total: int
    free_places_total: int
    burials_total: int
    pending_tasks_total: int
    failed_tasks_total: int


class DashboardOut(BaseModel):
    summary: DashboardSummaryOut
    cemeteries: list[CemeteryListItemOut]
    recent_burials: list[BurialListItemOut]
    recent_tasks: list[TaskStatusOut]


class MapEditorConstraintsOut(BaseModel):
    allowed_shapes: list[str]
    occupied_can_move: bool
    occupied_can_resize: bool
    occupied_can_change_shape: bool
    place_number_scope: str
    preview_units_per_meter: Decimal


class MapEditorOut(BaseModel):
    cemetery_id: int
    cemetery_name: str
    owner_id: int
    viewport: MapViewportOut
    quarters: list[MapQuarterOut]
    places: list[MapPlaceOut]
    constraints: MapEditorConstraintsOut
