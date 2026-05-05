# PostgreSQL Dev/Test Contour

Основной dev/test контур для предметной БД должен использовать PostgreSQL.

## Быстрый старт

Из корня репозитория:

```bash
docker compose -f docker-compose.postgres.yml up -d
```

Сервисы:
- PostgreSQL: `127.0.0.1:5432`
- Redis: `127.0.0.1:6379`

## Переменные окружения backend

```env
DATABASE_URL=postgresql+psycopg://cemetery_app:change-me@127.0.0.1:5432/cemetery
REDIS_URL=redis://127.0.0.1:6379/0
CELERY_TASK_ALWAYS_EAGER=false
CELERY_TASK_STORE_EAGER_RESULT=false
SECRET_KEY=change-me
```

## Запуск backend

```bash
cd api
PYTHONPATH=$PWD ../.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

## Запуск Celery worker

```bash
cd api
PYTHONPATH=$PWD ../.venv/bin/celery -A app.tasks.celery_app.celery_app worker --loglevel=info
```

## Seed demo data

```bash
cd api
DATABASE_URL=postgresql+psycopg://cemetery_app:change-me@127.0.0.1:5432/cemetery \
PYTHONPATH=$PWD ../.venv/bin/python seed_demo_data.py
```

## Smoke scripts

Все self-contained smoke scripts поддерживают `SMOKE_DATABASE_URL`.

Пример:

```bash
SMOKE_DATABASE_URL=postgresql+psycopg://cemetery_app:change-me@127.0.0.1:5432/cemetery \
../.venv/bin/python scripts/mvp_acceptance_smoke.py
```

Поддержанные скрипты:
- `scripts/mvp_acceptance_smoke.py`
- `scripts/map_editor_smoke.py`
- `scripts/map_view_smoke.py`
- `scripts/security_smoke.py`

Если `SMOKE_DATABASE_URL` не задан, скрипты переходят на sqlite fallback только для локального быстрого режима.
