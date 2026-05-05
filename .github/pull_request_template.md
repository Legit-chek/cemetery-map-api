# Pull Request

## 📌 Что изменено

Краткое описание изменений:

- добавлен функционал редактора карты;
- добавлены команды для кладбищ и кварталов;
- улучшен zoom/pan карты;
- добавлена тёмная тема и русификация;
- подготовлен API для mobile/desktop.

---

## 🚀 Что реализовано

### Backend
- команды:
  - POST /commands/cemeteries
  - POST /commands/quarters
  - POST /commands/burial-places
  - PUT /commands/burial-places/{id}
- BFF:
  - GET /web/cemeteries/{id}/map-editor
- CQRS (query/command разделение)
- optimistic locking
- валидации и бизнес-правила

### Web
- редактор карты:
  - создание кварталов
  - создание мест
  - drag & resize
  - ограничения для занятых мест
- zoom / pan
- тёмная тема
- полный русский UI

### Integration
- карта работает через API
- данные пригодны для mobile и desktop

### Docs
- README_MAP_HANDOFF.md
- docs/git_workflow.md
- docs/map_catalog_migrations.sql

### Tests
- map_editor_smoke.py
- mvp_acceptance_smoke.py
- catalog_smoke.py

---

## 🔗 Связанные задачи

- BE-MAP-01
- BE-MAP-03
- WEB-MAP-02
- WEB-UI-03
- INT-MAP-02

---

## 🧪 Как проверить

1. Запустить backend:
```bash
uvicorn app.main:app --reload
