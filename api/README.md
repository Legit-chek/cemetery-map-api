# Cemetery Information System API

Полная локальная инструкция по развертыванию backend на машине разработчика.

Этот `README` должен быть самодостаточным. Его можно отправить отдельно вместе с директорией `api`, чтобы другой разработчик смог:
- поставить зависимости;
- поднять свой PostgreSQL;
- подключить API к своей отдельной БД;
- восстановить dev-бэкап;
- запустить backend локально;
- дать другому frontend-разработчику доступ к API по локальной сети.

---

## 1. Что находится в директории `api`

- [`app`](./app) — исходный код FastAPI-приложения
- [`app/core/config.py`](./app/core/config.py) — конфигурация приложения
- [`app/db/session.py`](./app/db/session.py) — создание SQLAlchemy engine/session
- [`.env.example`](./.env.example) — шаблон переменных окружения
- [`init_db.py`](./init_db.py) — создание таблиц и тестовых пользователей
- [`create_admin.py`](./create_admin.py) — создание администратора
- [`backups/cemetery_dev.sql`](./backups/cemetery_dev.sql) — dev-бэкап базы
- [`scripts/restore_dev_backup.sh`](./scripts/restore_dev_backup.sh) — скрипт восстановления бэкапа

---

## 2. Что нужно установить

Для локальной backend-разработки нужны:
- `Python 3.13`
- `PostgreSQL 18`
- `Redis` — только если тестируются фоновые отчеты через Celery

### 2.1. Установка на macOS через Homebrew

```bash
brew update
brew install python@3.13
brew install postgresql@18
brew install redis
```

Проверка:

```bash
python3 --version
psql --version
redis-server --version
```

### 2.2. Если не macOS

Подойдут любые аналоги:
- Windows: `Python 3.13`, `PostgreSQL installer`, `Redis for Windows` или Docker
- Linux: системные пакеты `python`, `postgresql`, `redis`

Главное, чтобы на машине были:
1. запущенный PostgreSQL;
2. отдельный пользователь БД;
3. отдельная база для проекта;
4. строка подключения в `.env`.

---

## 3. Подготовка PostgreSQL

### 3.1. Запусти PostgreSQL

На macOS через Homebrew:

```bash
brew services start postgresql@18
```

Проверка:

```bash
brew services list | grep postgresql
psql postgres -Atc "select version();"
```

### 3.2. Создай отдельного пользователя и отдельную базу

Открой `psql`:

```bash
psql postgres
```

Внутри выполни:

```sql
CREATE ROLE cemetery_app LOGIN PASSWORD 'CHANGE_ME_STRONG_PASSWORD';
CREATE DATABASE cemetery OWNER cemetery_app;
\q
```

Проверка:

```bash
psql postgres -Atc "select rolname from pg_roles where rolname = 'cemetery_app';"
psql postgres -Atc "select datname from pg_database where datname = 'cemetery';"
```

### 3.3. Настрой безопасную локальную аутентификацию

Не оставляй `trust` в `pg_hba.conf`, если хочешь нормальную парольную схему.

Проверь пути конфигов:

```bash
psql postgres -Atc "show hba_file; show config_file;"
```

Рекомендуемая схема:

```text
local   all             postgres                                peer
local   all             <твой_системный_пользователь>          peer
local   all             all                                     scram-sha-256
host    all             all             127.0.0.1/32            scram-sha-256
host    all             all             ::1/128                 scram-sha-256
```

После правок перезагрузи конфиг:

```bash
psql postgres -Atc "select pg_reload_conf();"
```

### 3.4. Проверь логин прикладным пользователем

```bash
PGPASSWORD='CHANGE_ME_STRONG_PASSWORD' \
psql -h 127.0.0.1 -U cemetery_app -d cemetery -Atc "select current_user, current_database();"
```

Ожидаемо:

```text
cemetery_app|cemetery
```

---

## 4. Подготовка backend

### 4.1. Перейди в директорию `api`

Если ты уже находишься внутри нее, этот шаг не нужен.

```bash
cd api
```

### 4.2. Создай виртуальное окружение

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4.3. Создай `.env`

```bash
cp .env.example .env
```

Открой [`.env`](./.env) и укажи свои значения:

```env
DATABASE_URL=postgresql+psycopg://cemetery_app:CHANGE_ME_STRONG_PASSWORD@127.0.0.1:5432/cemetery
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=CHANGE_ME_RANDOM_SECRET
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173
```

### 4.4. Что менять в `app/core/config.py`

Файл:

[`app/core/config.py`](./app/core/config.py)

Сейчас в нем есть fallback-значения по умолчанию:

```python
database_url: str = "postgresql+psycopg://cemetery_app:change-me@127.0.0.1:5432/cemetery"
redis_url: str = "redis://localhost:6379/0"
secret_key: str = "change-me"
cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:5173,http://127.0.0.1:5173"
```

Что это значит:
- `database_url` — строка подключения к PostgreSQL;
- `redis_url` — адрес Redis;
- `secret_key` — ключ JWT;
- `cors_origins` — origins для web-клиента.

Практическое правило:
- в обычной разработке меняется только `.env`;
- `config.py` трогается только если нужно поменять fallback прямо в коде;
- приоритет настроек такой: `.env` -> `config.py`.

Если нужно поменять fallback вручную, меняются эти строки:

```python
database_url: str = "postgresql+psycopg://USER:PASSWORD@HOST:5432/DB_NAME"
cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://192.168.1.60:3000"
```

### 4.5. Как сгенерировать `SECRET_KEY`

```bash
openssl rand -base64 32
```

### 4.6. Инициализируй таблицы и тестовых пользователей

```bash
python init_db.py
```

Будут созданы:
- таблицы;
- тестовые пользователи:
  - `admin / admin123`
  - `manager / manager123`

### 4.7. Запусти API

```bash
uvicorn app.main:app --reload
```

Если не активировал окружение:

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

---

## 5. Проверка backend после запуска

Swagger:

```text
http://127.0.0.1:8000/docs
```

Health:

```text
http://127.0.0.1:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "ok",
  "database": "ok"
}
```

### 5.1. Проверка логина через Swagger

1. Открой `http://127.0.0.1:8000/docs`
2. Найди `POST /auth/login`
3. Нажми `Try it out`
4. Введи:

```text
username: manager
password: manager123
```

5. Выполни запрос
6. При необходимости используй токен в `Authorize`

### 5.2. Проверка логина через curl

```bash
curl -X POST "http://127.0.0.1:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=manager&password=manager123"
```

---

## 6. Как другому разработчику использовать свою отдельную БД

Если коллега не должен подключаться к твоему PostgreSQL, он поднимает свою собственную БД и запускает backend полностью независимо.

Схема такая:
1. поднимает свой PostgreSQL;
2. создает свою роль и свою БД;
3. восстанавливает dev-бэкап;
4. прописывает свой `DATABASE_URL`;
5. запускает API уже против своей БД.

Пример собственного `DATABASE_URL`:

```env
DATABASE_URL=postgresql+psycopg://cemetery_dev_user:MY_STRONG_PASSWORD@127.0.0.1:5432/cemetery_dev
```

Если база у него на отдельном хосте:

```env
DATABASE_URL=postgresql+psycopg://cemetery_dev_user:MY_STRONG_PASSWORD@10.10.0.15:5432/cemetery_dev
```

---

## 7. Dev-бэкап и восстановление

### 7.1. Где лежит dev-бэкап

SQL-бэкап лежит здесь:

[`backups/cemetery_dev.sql`](./backups/cemetery_dev.sql)

Это обычный plain SQL dump, который можно восстановить через `psql`.

### 7.2. Как вручную восстановить dev-бэкап

1. Создай свою роль и свою БД:

```sql
CREATE ROLE cemetery_dev_user LOGIN PASSWORD 'MY_STRONG_PASSWORD';
CREATE DATABASE cemetery_dev OWNER cemetery_dev_user;
```

2. Восстанови бэкап:

```bash
PGPASSWORD='MY_STRONG_PASSWORD' \
psql -h 127.0.0.1 -U cemetery_dev_user -d cemetery_dev -f backups/cemetery_dev.sql
```

Если база на отдельном хосте:

```bash
PGPASSWORD='MY_STRONG_PASSWORD' \
psql -h 10.10.0.15 -U cemetery_dev_user -d cemetery_dev -f backups/cemetery_dev.sql
```

3. Обнови `.env`:

```env
DATABASE_URL=postgresql+psycopg://cemetery_dev_user:MY_STRONG_PASSWORD@127.0.0.1:5432/cemetery_dev
```

### 7.3. Быстрое восстановление через скрипт

Есть скрипт:

[`scripts/restore_dev_backup.sh`](./scripts/restore_dev_backup.sh)

Пример:

```bash
export PGPASSWORD='MY_STRONG_PASSWORD'
export DB_HOST=127.0.0.1
export DB_PORT=5432
export DB_NAME=cemetery_dev
export DB_USER=cemetery_dev_user

bash scripts/restore_dev_backup.sh
```

Если нужен конкретный backup-файл:

```bash
bash scripts/restore_dev_backup.sh backups/cemetery_dev.sql
```

Если backup лежит в другом месте:

```bash
bash scripts/restore_dev_backup.sh /path/to/your/custom_backup.sql
```

### 7.4. Как пересоздать dev-бэкап

Если нужно обновить общий dev-бэкап:

```bash
PGPASSWORD='MY_STRONG_PASSWORD' \
pg_dump -h 127.0.0.1 -U cemetery_dev_user -d cemetery_dev \
  --no-owner --no-privileges \
  -f backups/cemetery_dev.sql
```

---

## 8. Как дать frontend-разработчику доступ к локальному API

Это нужно, когда backend поднят у тебя на машине, а frontend коллега тестирует свой клиент по локальной сети.

### 8.1. Узнай свой локальный IP

На macOS:

```bash
ipconfig getifaddr en0
```

Если не `en0`, можно посмотреть:

```bash
ifconfig
```

### 8.2. Запусти API на всех интерфейсах

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

После этого API будет доступен по адресу вида:

```text
http://192.168.1.50:8000
```

### 8.3. Если тестируется web-клиент, проверь CORS

В `.env` при необходимости добавь origin коллеги:

```env
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://192.168.1.60:3000,http://192.168.1.60:5173
```

Для `desktop` и большинства `mobile` dev-сценариев CORS обычно не нужен, а для `web` нужен.

---

## 9. Опционально: Redis и Celery

Нужны только если тестируются фоновые отчеты.

### 9.1. Запусти Redis

```bash
brew services start redis
```

### 9.2. Запусти Celery worker

В отдельном терминале:

```bash
cd api
source .venv/bin/activate
celery -A app.tasks.celery_app.celery_app worker --loglevel=info
```

Если Redis не запущен, базовые API-сценарии все равно будут работать.

---

## 10. Типичные проблемы

### Проблема: `psql: connection failed`

Проверь:
- запущен ли PostgreSQL;
- правильный ли логин/пароль в `.env`;
- создана ли база;
- создан ли пользователь;
- не сломан ли `pg_hba.conf`.

### Проблема: `/health` не показывает `"database": "ok"`

Проверь:
- `DATABASE_URL`;
- доступность PostgreSQL;
- пароль;
- существование базы.

### Проблема: не работает логин

Проверь:
- что выполнен `python init_db.py`;
- что пользователь `manager / manager123` создан;
- что API запущен;
- что Swagger открывается.

### Проблема: старый `venv` не работает

Не чини старый `venv`, просто пересоздай:

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 11. Самый короткий сценарий запуска

Если PostgreSQL уже стоит и запущен:

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python init_db.py
uvicorn app.main:app --reload
```

Потом открой:
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/health`
