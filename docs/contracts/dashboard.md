# Dashboard BFF Contract

## GET /web/dashboard

Screen-oriented endpoint для стартового экрана web-клиента.

Требует `Authorization: Bearer <access_token>`.

## Response

```json
{
  "summary": {
    "cemeteries_total": 2,
    "quarters_total": 3,
    "burial_places_total": 5,
    "free_places_total": 2,
    "burials_total": 2,
    "pending_tasks_total": 1,
    "failed_tasks_total": 0
  },
  "cemeteries": [],
  "recent_burials": [],
  "recent_tasks": []
}
```

## Notes

- `cemeteries` — первые 5 кладбищ со stats;
- `recent_burials` — последние 5 захоронений;
- `recent_tasks` — последние 5 неархивированных задач пользователя;
- для фоновых задач используется контракт из [tasks.md](/Users/ivankukuskin/Desktop/kutcebo/docs/contracts/tasks.md:1).
