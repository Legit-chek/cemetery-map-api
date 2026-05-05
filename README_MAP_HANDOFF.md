# Cemetery Map API Handoff

Этот пакет подготовлен для передачи разработчику, который будет продолжать `API`, `map editor`, `BFF` и связанные web-экраны.

## Что смотреть в первую очередь

### Backend

- `api/app/api/`
- `api/app/services/commands/`
- `api/app/services/queries/`
- `api/app/schemas/`
- `api/app/models/`

### Web

- `web/apps/cemeteries/`
- `web/templates/cemeteries/`
- `web/templates/base.html`
- `web/integrations/api_client/`

### Документация

- `api/README.md` — запуск backend
- `docs/postgresql_dev.md` — PostgreSQL-first dev/test контур
- `docs/contracts/map_api_for_clients.md` — Map API для web/mobile/desktop
- `docs/contracts/map_editor.md` — контракт editor payload
- `docs/git_workflow.md` — ветки, PR, conventional commits
- `docs/map_catalog_migrations.sql` — SQL-ориентир для миграций

### Smoke / Regression

- `scripts/auth_smoke.sh`
- `scripts/read_smoke.py`
- `scripts/write_smoke.py`
- `scripts/map_view_smoke.py`
- `scripts/map_editor_smoke.py`
- `scripts/catalog_smoke.py`
- `scripts/security_smoke.py`
- `scripts/async_stats_smoke.py`
- `scripts/mvp_acceptance_smoke.py`

## Что уже реализовано

- JWT auth, RBAC, unified error contract
- query/command split
- burial create/edit flow
- map view / map select / map editor
- создание кладбищ и кварталов
- quarter-first editor flow
- zoom/pan/fit/reset
- dashboard и async stats
- русский UI и тёмная тема

## Что важно помнить

- Web не хранит геометрию локально как источник истины.
- Координаты, кварталы, места, статусы и burial summary идут через API.
- Контракт карты должен быть одинаково пригоден для web, mobile и desktop.
- Для production нужны нормальные миграции вместо `create_all`.
