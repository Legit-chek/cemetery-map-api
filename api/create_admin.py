from app.db.session import Base, engine, SessionLocal
from app.models import *  # noqa
from app.models import Role, User
from app.core.security import hash_password

Base.metadata.create_all(bind=engine)

db = SessionLocal()
try:
    role = db.query(Role).filter(Role.name == "admin").first()
    if not role:
        role = Role(name="admin", description="полный доступ")
        db.add(role)
        db.commit()
        db.refresh(role)

    reserved_role = db.query(Role).filter(Role.name == "chief_manager").first()
    if not reserved_role:
        db.add(Role(name="chief_manager", description="зарезервированная роль для следующего этапа"))
        db.commit()

    user = db.query(User).filter(User.username == "admin").first()
    if user:
        print("Администратор уже существует: admin")
    else:
        user = User(
            username="admin",
            full_name="Администратор",
            password_hash=hash_password("admin123"),
            roles=[role],
        )
        db.add(user)
        db.commit()
        print("Создан admin / admin123")
finally:
    db.close()
