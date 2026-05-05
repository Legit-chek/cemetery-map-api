# Burial Commands Contract

## POST /commands/burials

Создает новое захоронение и назначает место.

## PUT /commands/burials/{burial_id}

Обновляет данные захоронения и при необходимости меняет место.

Оба command endpoint возвращают header:

`X-Stats-Task-Id: <task_id>`

Это идентификатор фоновой задачи пересчёта статистики, запущенной после `BurialCreated` или `BurialUpdated`.

## Request DTO

```json
{
  "cemetery_id": 1,
  "quarter_id": 1,
  "burial_place_id": 2,
  "burial_number": "MB-002",
  "type": "single",
  "status": "occupied",
  "deceased_full_name": "Петров Петр Петрович",
  "deceased_birth_date": "1955-01-01",
  "deceased_death_date": "2026-05-01",
  "burial_date": "2026-05-02",
  "responsible_person_full_name": "Сидоров Иван",
  "responsible_person_phone": "+79990000000",
  "funeral_company": "Ритуал-Сервис",
  "notes": "..."
}
```

`extra fields` запрещены. Ошибки валидации возвращаются через unified error contract.

Для `PUT /commands/burials/{burial_id}` дополнительно требуется:

```json
{
  "expected_version": 1
}
```

Это optimistic check против тихого перетирания более свежих данных.

## Business rules

- место должно существовать;
- место должно принадлежать выбранному кладбищу;
- если указан квартал, место должно принадлежать выбранному кварталу;
- если квартал не указан, но у места он есть, квартал подставляется автоматически;
- нельзя создать или переназначить захоронение в занятое место;
- при update требуется актуальный `expected_version`;
- при смене места старое место освобождается, если к нему больше не привязаны другие захоронения.
