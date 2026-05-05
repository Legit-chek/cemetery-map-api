# Git Workflow

Документ описывает рекомендованный Git-процесс для команды, которая развивает `API`, `web`, `map editor`, `CQRS/BFF` и фоновые задачи.

## 1. Стратегия веток

- `main` — стабильный релиз, только проверенный код.
- `develop` — интеграционная ветка для следующего релиза.
- `feature/*` — отдельные продуктовые или технические задачи.
- `hotfix/*` — срочные исправления поверх `main`.

Рекомендуемые примеры:

- `feature/auth-refresh-rotation`
- `feature/query-burials-search`
- `feature/map-editor-quarter-create`
- `feature/dashboard-bff`
- `feature/async-stats-recalc`
- `hotfix/map-editor-validation-500`

## 2. Базовый flow

### 2.1. Новая задача

1. Актуализировать локальный `develop`.
2. Создать feature-ветку.
3. Сделать изменения небольшими логическими шагами.
4. Прогнать smoke и regression.
5. Открыть Pull Request в `develop`.

Пример:

```bash
git checkout develop
git pull
git checkout -b feature/map-editor-quarter-create
```

### 2.2. Срочное исправление

1. Взять `main`.
2. Создать `hotfix/*`.
3. Исправить баг.
4. Открыть PR в `main`.
5. После merge перенести исправление обратно в `develop`.

## 3. Feature Workflow по подсистемам

### 3.1. Login / Auth

Ветка:

```text
feature/auth-login-refresh
```

Что обычно входит:

- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/me`
- обновление JWT/session flow в web

Перед PR проверить:

- `scripts/auth_smoke.sh`
- логин через web

### 3.2. CQRS / Query-Command split

Ветка:

```text
feature/cqrs-burials-queries
```

Что обычно входит:

- новый query endpoint;
- новый command endpoint;
- DTO read/write;
- защита unified error contract;
- smoke на список/поиск/деталь.

Перед PR проверить:

- `scripts/read_smoke.py`
- `scripts/write_smoke.py`

### 3.3. BFF Endpoints

Ветка:

```text
feature/dashboard-bff
```

Что обычно входит:

- `/web/dashboard`
- `/web/cemeteries/{id}/map-editor`
- screen-oriented DTO

Перед PR проверить:

- screen smoke
- web regression

### 3.4. Map Editor

Ветка:

```text
feature/map-editor-quarter-and-places
```

Что обычно входит:

- геометрия кварталов;
- геометрия мест;
- toolbar;
- zoom/pan;
- сохранение через API;
- визуальные smoke и regression.

Перед PR проверить:

- `scripts/map_view_smoke.py`
- `scripts/map_editor_smoke.py`
- `scripts/catalog_smoke.py`
- `scripts/mvp_acceptance_smoke.py`

### 3.5. Async Tasks

Ветка:

```text
feature/async-stats-tasks
```

Что обычно входит:

- domain events;
- Celery/Redis;
- task status API;
- snapshot stats.

Перед PR проверить:

- `scripts/async_stats_smoke.py`
- dashboard/task regression

## 4. Pull Request Template

Рекомендуемая структура PR:

### 4.1. Что изменено

- кратко описать продуктовый смысл;
- перечислить ключевые модули;
- отметить, меняется ли контракт API.

Пример:

```text
Добавлен editor-flow создания квартала прямо на карте.
Сохранённый квартал фиксируется по геометрии.
В map viewer/editor добавлены clamp для viewBox, чтобы территория не пропадала при zoom.
```

### 4.2. Какие endpoint’ы добавлены или изменены

Пример:

```text
POST /commands/cemeteries
PUT /commands/cemeteries/{id}
POST /commands/quarters
PUT /commands/quarters/{id}
GET /web/cemeteries/{id}/map-editor
```

### 4.3. Как проверить

- шаги в UI;
- curl/httpie или swagger сценарии;
- какие env нужны.

### 4.4. Какие smoke-тесты прогнать

Минимум:

- `scripts/auth_smoke.sh`
- `scripts/read_smoke.py`
- `scripts/map_view_smoke.py`
- `scripts/map_editor_smoke.py`
- `scripts/mvp_acceptance_smoke.py`

Дополнительно по задаче:

- `scripts/catalog_smoke.py`
- `scripts/async_stats_smoke.py`
- `scripts/security_smoke.py`

### 4.5. Скриншоты для UI

Для UI PR желательно приложить:

- список/карточку;
- экран карты;
- editor с выбранным кварталом или местом;
- сообщение об ошибке/конфликте.

### 4.6. Риски и миграции

В PR нужно отдельно указать:

- нужны ли миграции;
- есть ли breaking changes в contract;
- влияет ли change на mobile/desktop;
- нужно ли пересоздание seed/demo-данных.

## 5. Commit Message Standard

Используем conventional commits.

Поддерживаемые префиксы:

- `feat:`
- `fix:`
- `refactor:`
- `docs:`
- `test:`
- `chore:`

### 5.1. Примеры для проекта

```text
feat: add quarter commands for cemetery map editor
feat: add cemetery create and edit screens
fix: clamp map viewport to keep cemetery territory visible
fix: handle duplicate place number in quarter
refactor: split burial queries and commands into separate services
docs: add map api contract for mobile and desktop clients
docs: describe git workflow for api and map development
test: add catalog smoke for cemetery and quarter creation
test: extend map editor smoke with quarter workflow
chore: refresh demo seed layout for map visualization
```

### 5.2. Хорошие commit groups

Лучше несколько маленьких коммитов:

```text
feat: add quarter create command endpoint
feat: add quarter form in web editor
fix: lock saved quarter geometry in editor
test: add catalog smoke for quarter creation
docs: update handoff docs for map editor
```

Вместо одного большого:

```text
feat: update map
```

## 6. Merge Rules

- В `main` — только через PR.
- В `develop` — тоже через PR, без прямого push.
- Перед merge обязательны smoke/regression.
- Если затронуты contracts, обновить `docs/contracts/*`.
- Если затронута карта, обновить handoff для mobile/desktop при необходимости.
