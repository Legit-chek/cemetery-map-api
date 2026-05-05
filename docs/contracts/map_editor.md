# Map Editor Contract

## Web BFF

### `GET /web/cemeteries/{cemetery_id}/map-editor`

Назначение:
- отдать всё, что нужно web-редактору схемы мест;
- не собирать экран из нескольких разрозненных запросов.

Параметры:
- `quarter_id` — optional

Ответ:

```json
{
  "cemetery_id": 1,
  "cemetery_name": "Мемориальное кладбище",
  "owner_id": 1,
  "viewport": {
    "min_x": 0,
    "min_y": 0,
    "max_x": 20,
    "max_y": 12,
    "width": 20,
    "height": 12
  },
  "quarters": [
    {
      "id": 1,
      "owner_id": 1,
      "cemetery_id": 1,
      "name": "А-1",
      "status": "active",
      "x": 1,
      "y": 1,
      "width": 12,
      "height": 8
    }
  ],
  "places": [
    {
      "id": 10,
      "version": 3,
      "owner_id": 1,
      "cemetery_id": 1,
      "quarter_id": 1,
      "quarter_name": "А-1",
      "place_number": "A1-01",
      "place_type": "single",
      "status": "occupied",
      "x": 2,
      "y": 3,
      "width": 1.2,
      "height": 0.9,
      "rotation": 0,
      "width_m": 2.2,
      "height_m": 1.8,
      "shape": "rectangle",
      "can_move": false,
      "can_resize": false,
      "can_change_shape": false,
      "is_selectable": false
    }
  ],
  "constraints": {
    "allowed_shapes": ["rectangle", "square"],
    "occupied_can_move": false,
    "occupied_can_resize": false,
    "occupied_can_change_shape": false,
    "place_number_scope": "quarter",
    "preview_units_per_meter": 0.75
  }
}
```

## Commands

### `POST /commands/burial-places`

```json
{
  "cemetery_id": 1,
  "quarter_id": 1,
  "place_number": "A1-10",
  "place_type": "single",
  "status": "free",
  "width_m": 2.3,
  "height_m": 1.9,
  "x": 10,
  "y": 4,
  "width": 1.2,
  "height": 1.0,
  "rotation": 0,
  "shape": "rectangle",
  "notes": "Создано в редакторе"
}
```

### `PUT /commands/burial-places/{id}`

```json
{
  "expected_version": 3,
  "cemetery_id": 1,
  "quarter_id": 1,
  "place_number": "A1-01",
  "place_type": "single",
  "status": "occupied",
  "width_m": 2.2,
  "height_m": 1.8,
  "x": 3,
  "y": 3.5,
  "width": 1.2,
  "height": 0.9,
  "rotation": 0,
  "shape": "rectangle",
  "notes": "Перемещено"
}
```

## Business Errors

### Duplicate number inside quarter

```json
{
  "error": {
    "code": "burial_place_number_duplicate",
    "message": "Место с таким номером уже существует в этом квартале",
    "details": {
      "quarter_id": 1,
      "place_number": "A1-01"
    },
    "trace_id": "..."
  }
}
```

### Occupied geometry lock

```json
{
  "error": {
    "code": "occupied_place_geometry_locked",
    "message": "Нельзя менять форму, размеры или положение занятого места",
    "details": {
      "burial_place_id": 123
    },
    "trace_id": "..."
  }
}
```

### Quarter bounds guard

```json
{
  "error": {
    "code": "burial_place_outside_quarter",
    "message": "Место должно находиться внутри границ выбранного квартала",
    "details": {
      "quarter_id": 1
    },
    "trace_id": "..."
  }
}
```

### Optimistic locking

```json
{
  "error": {
    "code": "burial_place_revision_conflict",
    "message": "Место уже было изменено другим пользователем. Обновите схему и повторите попытку.",
    "details": {
      "current_version": 4
    },
    "trace_id": "..."
  }
}
```
