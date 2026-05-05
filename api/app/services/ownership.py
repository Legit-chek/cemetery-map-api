from sqlalchemy.orm import Query

from app.core.errors import AppError
from app.core.security import is_admin, is_manager

def filter_owned(query: Query, model, user):
    if is_admin(user) or is_manager(user):
        return query
    return query.filter(model.owner_id == user.id)

def assert_owner(obj, user, not_found_code: str = "not_found", not_found_message: str = "Не найдено"):
    if obj is None:
        raise AppError(code=not_found_code, message=not_found_message, status_code=404)
    if not is_admin(user) and not is_manager(user) and getattr(obj, "owner_id", None) != user.id:
        raise AppError(code="forbidden", message="Нет доступа к записи", status_code=403)
    return obj
