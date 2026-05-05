# Read Queries Contract

Все query endpoints требуют `Authorization: Bearer <access_token>`.

## Ownership

`owner_id` возвращается:
- в detail-ответах;
- в list item DTO для кладбищ, кварталов, мест и захоронений.

## GET /queries/cemeteries/{cemetery_id}/map

Назначение:
- просмотр схемы кладбища;
- выбор места для create/edit burial;
- без редактирования геометрии.

### Query params

- `quarter_id` optional
- `current_place_id` optional

### Response

```json
{
  "cemetery_id": 1,
  "cemetery_name": "Мемориальное кладбище",
  "owner_id": 1,
  "quarter_id": 2,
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
  "places": [
    {
      "id": 3,
      "version": 2,
      "owner_id": 1,
      "cemetery_id": 1,
      "quarter_id": 2,
      "quarter_name": "А-2",
      "place_number": "A2-01",
      "place_type": "family",
      "status": "free",
      "x": 16,
      "y": 2.2,
      "width": 2.25,
      "height": 1.65,
      "rotation": 0,
      "width_m": 3.0,
      "height_m": 2.2,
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

`is_selectable=true`, если место свободно или равно `current_place_id`.

`quarters` всегда содержат геометрию зон кварталов. Эту же геометрию используют web, mobile и desktop.

## Other read endpoints

- `/queries/cemeteries`
- `/queries/cemeteries/{id}`
- `/queries/cemeteries/{id}/quarters`
- `/queries/quarters/{id}`
- `/queries/burial-places`
- `/queries/burial-places/{id}`
- `/queries/burials`
- `/queries/burials/{id}`

Для всех них read DTO зафиксированы в [api/app/schemas/query.py](/Users/ivankukuskin/Desktop/kutcebo/api/app/schemas/query.py:1).
