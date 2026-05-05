# Map API Contract For Clients

Документ для команд `web`, `mobile` и `desktop`.

Цель:
- все клиенты рисуют одну и ту же схему кладбища;
- геометрия кварталов и мест хранится только на backend;
- никакой локальной графики или локального формата карты у клиента нет.

Все endpoints требуют `Authorization: Bearer <access_token>`.

## 1. Просмотр карты

### `GET /queries/cemeteries/{cemetery_id}/map`

Query params:
- `quarter_id` optional
- `current_place_id` optional

Назначение:
- просмотр схемы кладбища;
- выбор места;
- отображение occupied/free и burial summary для занятых мест.

### Response

```json
{
  "cemetery_id": 1,
  "cemetery_name": "Мемориальное кладбище",
  "owner_id": 1,
  "quarter_id": null,
  "viewport": {
    "min_x": 0,
    "min_y": 0,
    "max_x": 28,
    "max_y": 18,
    "width": 28,
    "height": 18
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
    },
    {
      "id": 2,
      "owner_id": 1,
      "cemetery_id": 1,
      "name": "А-2",
      "status": "active",
      "x": 14.5,
      "y": 1,
      "width": 12,
      "height": 8
    }
  ],
  "places": [
    {
      "id": 1,
      "version": 1,
      "owner_id": 1,
      "cemetery_id": 1,
      "quarter_id": 1,
      "quarter_name": "А-1",
      "place_number": "A1-01",
      "place_type": "single",
      "status": "occupied",
      "x": 2,
      "y": 2,
      "width": 1.8,
      "height": 1.35,
      "rotation": 0,
      "width_m": 2.4,
      "height_m": 1.8,
      "shape": "rectangle",
      "burial_id": 1,
      "deceased_full_name": "Иванов Иван Иванович",
      "deceased_birth_date": "1950-01-10",
      "deceased_death_date": "2026-04-10",
      "burial_date": "2026-04-12",
      "responsible_person_full_name": "Петров Сергей",
      "responsible_person_phone": "+79990001122",
      "funeral_company": "Ритуал-Сервис",
      "notes": null,
      "can_move": false,
      "can_resize": false,
      "can_change_shape": false,
      "is_selectable": false
    },
    {
      "id": 2,
      "version": 1,
      "owner_id": 1,
      "cemetery_id": 1,
      "quarter_id": 1,
      "quarter_name": "А-1",
      "place_number": "A1-02",
      "place_type": "single",
      "status": "free",
      "x": 4.2,
      "y": 2,
      "width": 1.8,
      "height": 1.35,
      "rotation": 0,
      "width_m": 2.4,
      "height_m": 1.8,
      "shape": "rectangle",
      "burial_id": null,
      "deceased_full_name": null,
      "deceased_birth_date": null,
      "deceased_death_date": null,
      "burial_date": null,
      "responsible_person_full_name": null,
      "responsible_person_phone": null,
      "funeral_company": null,
      "notes": null,
      "can_move": true,
      "can_resize": true,
      "can_change_shape": true,
      "is_selectable": true
    }
  ]
}
```

## 2. Workspace редактора карты

### `GET /web/cemeteries/{cemetery_id}/map-editor`

Query params:
- `quarter_id` optional

Назначение:
- отдать всё для editor UI;
- constraints по формам и блокировкам;
- тот же состав quarter/place геометрии, что и в view endpoint.

### Response

```json
{
  "cemetery_id": 1,
  "cemetery_name": "Мемориальное кладбище",
  "owner_id": 1,
  "viewport": {
    "min_x": 0,
    "min_y": 0,
    "max_x": 28,
    "max_y": 18,
    "width": 28,
    "height": 18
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
  "places": [],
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

## 3. Создание или редактирование места

### `POST /commands/burial-places`

```json
{
  "cemetery_id": 1,
  "quarter_id": 1,
  "place_number": "A1-10",
  "place_type": "single",
  "status": "free",
  "width_m": 2.4,
  "height_m": 1.8,
  "x": 6.5,
  "y": 3.2,
  "width": 1.8,
  "height": 1.35,
  "rotation": 0,
  "shape": "rectangle",
  "notes": "Свободное место"
}
```

### `PUT /commands/burial-places/{id}`

```json
{
  "expected_version": 3,
  "cemetery_id": 1,
  "quarter_id": 1,
  "place_number": "A1-10",
  "place_type": "single",
  "status": "free",
  "width_m": 2.4,
  "height_m": 1.8,
  "x": 7.1,
  "y": 3.2,
  "width": 1.8,
  "height": 1.35,
  "rotation": 0,
  "shape": "rectangle",
  "notes": "Перемещено"
}
```

Правила:
- `width/height > 0`
- `width_m/height_m > 0`
- `shape in {rectangle, square}`
- для `square`:
  - `width == height`
  - `width_m == height_m`
- `place_number` уникален в рамках квартала
- место должно находиться внутри выбранного квартала
- `occupied` место:
  - нельзя двигать
  - нельзя менять размер
  - нельзя менять форму

## 4. Создание захоронения через карту

### `POST /commands/map/burials`

Назначение:
- одним вызовом создать место и burial;
- после сохранения место становится `occupied`.

### Новый place + burial

```json
{
  "cemetery_id": 1,
  "quarter_id": 1,
  "place_number": "A1-11",
  "place_type": "single",
  "width_m": 2.4,
  "height_m": 1.8,
  "x": 8.8,
  "y": 3.2,
  "width": 1.8,
  "height": 1.35,
  "rotation": 0,
  "shape": "rectangle",
  "deceased_full_name": "Петров Петр Петрович",
  "deceased_birth_date": "1955-01-01",
  "deceased_death_date": "2026-05-01",
  "burial_date": "2026-05-02",
  "responsible_person_full_name": "Сидоров Иван",
  "responsible_person_phone": "+79990000000",
  "funeral_company": "Ритуал-Сервис",
  "notes": "Создано из схемы"
}
```

### Существующее свободное place + burial

```json
{
  "existing_burial_place_id": 2,
  "cemetery_id": 1,
  "quarter_id": 1,
  "deceased_full_name": "Петров Петр Петрович",
  "deceased_birth_date": "1955-01-01",
  "deceased_death_date": "2026-05-01",
  "burial_date": "2026-05-02",
  "responsible_person_full_name": "Сидоров Иван",
  "responsible_person_phone": "+79990000000",
  "funeral_company": "Ритуал-Сервис",
  "notes": "Использовано готовое место"
}
```

### Response

Ответ — detail DTO burial, где уже есть `burial_place_id`, `burial_place_number`, `quarter_id`, `quarter_name`.

## 5. Ошибки

### Duplicate number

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

### Place outside quarter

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
