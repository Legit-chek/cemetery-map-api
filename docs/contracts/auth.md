# Auth Contract Pack

## Endpoints

### `POST /auth/login`
Request:
```json
{
  "username": "manager",
  "password": "manager123"
}
```

Response:
```json
{
  "access_token": "<jwt>",
  "refresh_token": "<jwt>",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": 2,
    "username": "manager",
    "full_name": "Менеджер",
    "is_active": true,
    "roles": [
      { "id": 2, "name": "manager" }
    ]
  }
}
```

### `POST /auth/refresh`
Request:
```json
{
  "refresh_token": "<jwt>"
}
```

Response: same shape as `/auth/login`.

### `POST /auth/logout`
Request:
```json
{
  "refresh_token": "<jwt>"
}
```

Response:
```json
{
  "message": "Выход выполнен"
}
```

### `GET /auth/me`
Headers:
```text
Authorization: Bearer <access_token>
```

Response:
```json
{
  "id": 2,
  "username": "manager",
  "full_name": "Менеджер",
  "is_active": true,
  "roles": [
    { "id": 2, "name": "manager" }
  ]
}
```

## Unified Error Contract

```json
{
  "error": {
    "code": "invalid_credentials",
    "message": "Неверный логин или пароль",
    "details": {},
    "trace_id": "a1b2c3d4"
  }
}
```

## Notes
- `access_token` используется для доступа к защищенным endpoint'ам.
- `refresh_token` используется только для `/auth/refresh` и `/auth/logout`.
- Зарезервированная роль `chief_manager` создается в системе, но не используется в MVP-сценариях.
