from app.db.session import Base, engine, SessionLocal
from app.models import *  # noqa
from app.models import Role, User
from app.core.security import hash_password

DEFAULT_USERS = [
    ("admin", "admin123", "Администратор", ["admin"]),
    ("manager", "manager123", "Менеджер", ["manager"]),
]

ROLE_DESCRIPTIONS = {
    "admin": "полный доступ ко всем данным",
    "manager": "основной пользователь desktop-клиента, работа с заявлениями, кладбищами, захоронениями и отчетами",
    "chief_manager": "зарезервированная роль для следующего этапа",
}


def get_or_create_role(db, name: str) -> Role:
    role = db.query(Role).filter(Role.name == name).first()
    if role:
        return role
    role = Role(name=name, description=ROLE_DESCRIPTIONS.get(name, name))
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        roles = {name: get_or_create_role(db, name) for name in ROLE_DESCRIPTIONS}
        for username, password, full_name, role_names in DEFAULT_USERS:
            existing = db.query(User).filter(User.username == username).first()
            if existing:
                continue
            user = User(
                username=username,
                full_name=full_name,
                password_hash=hash_password(password),
                roles=[roles[name] for name in role_names],
            )
            db.add(user)
        db.commit()
        print("База данных готова")
        print("Тестовые пользователи:")
        for username, password, _, role_names in DEFAULT_USERS:
            print(f"- {username} / {password} / роли: {', '.join(role_names)}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
