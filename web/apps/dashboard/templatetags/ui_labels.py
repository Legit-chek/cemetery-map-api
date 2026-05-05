from django import template

register = template.Library()


STATUS_LABELS = {
    "free": "Свободно",
    "occupied": "Занято",
    "open": "Открыто",
    "restricted": "Ограничено",
    "closed": "Закрыто",
    "active": "Активен",
    "archived": "Архив",
    "pending": "В очереди",
    "in_progress": "Выполняется",
    "success": "Успешно",
    "failed": "Ошибка",
    "draft": "Черновик",
}

SHAPE_LABELS = {
    "rectangle": "Прямоугольник",
    "square": "Квадрат",
}

PLACE_TYPE_LABELS = {
    "single": "Одиночное",
    "family": "Семейное",
}

ROLE_LABELS = {
    "manager": "Менеджер",
    "admin": "Администратор",
    "chief_manager": "Главный менеджер",
}

TASK_LABELS = {
    "recalculate_stats": "Пересчёт статистики",
}

EVENT_LABELS = {
    "BurialCreated": "Создано захоронение",
    "BurialUpdated": "Обновлено захоронение",
}


@register.filter
def status_label(value):
    return STATUS_LABELS.get(value, value or "—")


@register.filter
def shape_label(value):
    return SHAPE_LABELS.get(value, value or "—")


@register.filter
def place_type_label(value):
    return PLACE_TYPE_LABELS.get(value, value or "—")


@register.filter
def role_label(value):
    return ROLE_LABELS.get(value, value or "—")


@register.filter
def task_label(value):
    return TASK_LABELS.get(value, value or "—")


@register.filter
def event_label(value):
    return EVENT_LABELS.get(value, value or "—")


@register.filter
def badge_class(value):
    if value in {"free", "open", "success", "active"}:
        return "success"
    if value in {"occupied", "closed", "failed"}:
        return "danger"
    if value in {"restricted", "pending", "archived"}:
        return "warning"
    return "info"
