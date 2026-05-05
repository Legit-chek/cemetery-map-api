from __future__ import annotations

from decimal import Decimal

from app.core.errors import AppError
from app.models import Burial, BurialPlace, Cemetery, Quarter
from app.schemas.query import CemeteryMapOut, MapPlaceOut, MapQuarterOut, MapViewportOut
from app.services.ownership import filter_owned

MIN_VIEWPORT_WIDTH = Decimal("28")
MIN_VIEWPORT_HEIGHT = Decimal("18")
VIEWPORT_PADDING = Decimal("1.5")
DEFAULT_QUARTER_WIDTH = Decimal("8")
DEFAULT_QUARTER_HEIGHT = Decimal("6")
QUARTER_GAP_X = Decimal("1.5")
QUARTER_GAP_Y = Decimal("1.5")


def get_cemetery_map_query(db, user, cemetery_id: int, quarter_id: int | None = None, current_place_id: int | None = None) -> CemeteryMapOut:
    cemetery = filter_owned(db.query(Cemetery), Cemetery, user).filter(Cemetery.id == cemetery_id).first()
    if not cemetery:
        raise AppError(code="cemetery_not_found", message="Кладбище не найдено", status_code=404)

    quarter_rows = (
        filter_owned(db.query(Quarter), Quarter, user)
        .filter(Quarter.cemetery_id == cemetery_id)
        .order_by(Quarter.name.asc())
        .all()
    )
    query = filter_owned(db.query(BurialPlace), BurialPlace, user).filter(BurialPlace.cemetery_id == cemetery_id)
    if quarter_id is not None:
        query = query.filter(BurialPlace.quarter_id == quarter_id)

    places = query.order_by(BurialPlace.place_number.asc()).all()
    quarter_zones = _build_quarter_zones(quarter_rows, places)
    burial_map = {
        item.burial_place_id: item
        for item in filter_owned(db.query(Burial), Burial, user)
        .filter(Burial.burial_place_id.in_([place.id for place in places]))
        .all()
    } if places else {}
    if not places and not quarter_zones:
        return CemeteryMapOut(
            cemetery_id=cemetery.id,
            cemetery_name=cemetery.name,
            owner_id=cemetery.owner_id,
            quarter_id=quarter_id,
            viewport=MapViewportOut(
                min_x=Decimal("0"),
                min_y=Decimal("0"),
                max_x=MIN_VIEWPORT_WIDTH,
                max_y=MIN_VIEWPORT_HEIGHT,
                width=MIN_VIEWPORT_WIDTH,
                height=MIN_VIEWPORT_HEIGHT,
            ),
            quarters=[],
            places=[],
        )

    viewport = _build_viewport(quarter_zones, places)

    return CemeteryMapOut(
        cemetery_id=cemetery.id,
        cemetery_name=cemetery.name,
        owner_id=cemetery.owner_id,
        quarter_id=quarter_id,
        viewport=viewport,
        quarters=quarter_zones,
        places=[
            MapPlaceOut(
                burial_id=burial_map.get(place.id).id if burial_map.get(place.id) else None,
                id=place.id,
                version=place.version,
                owner_id=place.owner_id,
                cemetery_id=place.cemetery_id,
                quarter_id=place.quarter_id,
                quarter_name=place.quarter.name if place.quarter else None,
                place_number=place.place_number,
                place_type=place.place_type,
                status=place.status,
                x=place.x,
                y=place.y,
                width=place.width,
                height=place.height,
                rotation=place.rotation,
                width_m=place.width_m,
                height_m=place.height_m,
                shape=place.shape,
                deceased_full_name=burial_map.get(place.id).deceased_full_name if burial_map.get(place.id) else None,
                deceased_birth_date=burial_map.get(place.id).deceased_birth_date if burial_map.get(place.id) else None,
                deceased_death_date=burial_map.get(place.id).deceased_death_date if burial_map.get(place.id) else None,
                burial_date=burial_map.get(place.id).burial_date if burial_map.get(place.id) else None,
                responsible_person_full_name=burial_map.get(place.id).responsible_person_full_name if burial_map.get(place.id) else None,
                responsible_person_phone=burial_map.get(place.id).responsible_person_phone if burial_map.get(place.id) else None,
                funeral_company=burial_map.get(place.id).funeral_company if burial_map.get(place.id) else None,
                notes=burial_map.get(place.id).notes if burial_map.get(place.id) else place.notes,
                can_move=place.status != "occupied",
                can_resize=place.status != "occupied",
                can_change_shape=place.status != "occupied",
                is_selectable=place.status == "free" or place.id == current_place_id,
            )
            for place in places
        ],
    )


def _build_quarter_zones(quarters: list[Quarter], places: list[BurialPlace]) -> list[MapQuarterOut]:
    places_by_quarter: dict[int, list[BurialPlace]] = {}
    for place in places:
        if place.quarter_id is not None:
            places_by_quarter.setdefault(place.quarter_id, []).append(place)

    zones: list[MapQuarterOut] = []
    for index, quarter in enumerate(quarters):
        fallback_x = Decimal(index % 3) * (DEFAULT_QUARTER_WIDTH + QUARTER_GAP_X)
        fallback_y = Decimal(index // 3) * (DEFAULT_QUARTER_HEIGHT + QUARTER_GAP_Y)
        quarter_places = places_by_quarter.get(quarter.id, [])
        x, y, width, height = _resolve_quarter_geometry(quarter, quarter_places, fallback_x, fallback_y)
        zones.append(
            MapQuarterOut(
                id=quarter.id,
                owner_id=quarter.owner_id,
                cemetery_id=quarter.cemetery_id,
                name=quarter.name,
                status=quarter.status,
                x=x,
                y=y,
                width=width,
                height=height,
                notes=quarter.notes,
            )
        )
    return zones


def _resolve_quarter_geometry(
    quarter: Quarter,
    quarter_places: list[BurialPlace],
    fallback_x: Decimal,
    fallback_y: Decimal,
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    raw_x = Decimal(quarter.x or 0)
    raw_y = Decimal(quarter.y or 0)
    raw_width = Decimal(quarter.width or 0)
    raw_height = Decimal(quarter.height or 0)
    if raw_width > 0 and raw_height > 0:
        return raw_x, raw_y, raw_width, raw_height
    if quarter_places:
        min_x = min(place.x for place in quarter_places) - Decimal("0.6")
        min_y = min(place.y for place in quarter_places) - Decimal("0.6")
        max_x = max(place.x + place.width for place in quarter_places) + Decimal("0.8")
        max_y = max(place.y + place.height for place in quarter_places) + Decimal("0.8")
        return min_x, min_y, max(max_x - min_x, DEFAULT_QUARTER_WIDTH), max(max_y - min_y, DEFAULT_QUARTER_HEIGHT)
    return fallback_x, fallback_y, DEFAULT_QUARTER_WIDTH, DEFAULT_QUARTER_HEIGHT


def _build_viewport(quarters: list[MapQuarterOut], places: list[BurialPlace]) -> MapViewportOut:
    max_x_candidates = [quarter.x + quarter.width for quarter in quarters]
    max_y_candidates = [quarter.y + quarter.height for quarter in quarters]
    if places:
        max_x_candidates.extend(place.x + place.width for place in places)
        max_y_candidates.extend(place.y + place.height for place in places)

    max_x = max(max_x_candidates, default=Decimal("0")) + VIEWPORT_PADDING
    max_y = max(max_y_candidates, default=Decimal("0")) + VIEWPORT_PADDING
    max_x = max(max_x, MIN_VIEWPORT_WIDTH)
    max_y = max(max_y, MIN_VIEWPORT_HEIGHT)
    return MapViewportOut(
        min_x=Decimal("0"),
        min_y=Decimal("0"),
        max_x=max_x,
        max_y=max_y,
        width=max_x,
        height=max_y,
    )
