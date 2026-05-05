# Tasks Contract

## Purpose

Task API используется для чтения статуса фоновых задач, запущенных из domain events и command flow.

В MVP это нужно прежде всего для пересчёта статистики после:
- `BurialCreated`
- `BurialUpdated`

## GET /tasks/{task_id}

Требует `Authorization: Bearer <access_token>`.

### Response

```json
{
  "task_id": "2dbf2d6d1f06430a9677a5300eb94980",
  "name": "recalculate_stats",
  "status": "success",
  "owner_id": 1,
  "attempts": 1,
  "result": {
    "event": "BurialCreated",
    "burial_id": 3,
    "calculated_at": "2026-05-05T14:10:00+00:00",
    "cemeteries": {
      "1": {
        "quarter_count": 2,
        "burial_place_count": 3,
        "free_place_count": 1,
        "burial_count": 2
      }
    },
    "quarters": {
      "1": {
        "burial_place_count": 2,
        "free_place_count": 0,
        "burial_count": 2
      }
    }
  },
  "created_at": "2026-05-05T14:09:59+00:00",
  "updated_at": "2026-05-05T14:10:00+00:00",
  "archived_at": null
}
```

### Status values

- `pending`
- `in_progress`
- `success`
- `failed`

## POST /tasks/archive-old

Архивирует старые задачи со статусами `success/failed`.

Только для `admin`.

### Query params

- `older_than_days` default `30`

### Response

```json
{
  "archived_count": 12,
  "older_than_days": 30
}
```

## Notes

- task status хранится в таблице `task_statuses`;
- для локального smoke можно включить `CELERY_TASK_ALWAYS_EAGER=true`;
- в production-конфигурации задача отправляется в `Celery + Redis`.
