from datetime import date
from decimal import Decimal

from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models import Burial, BurialPlace, Cemetery, Quarter, Role, User


def ensure_role(db, name: str, description: str) -> Role:
    role = db.query(Role).filter(Role.name == name).first()
    if role:
        return role
    role = Role(name=name, description=description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def ensure_manager(db) -> User:
    role = ensure_role(db, "manager", "основной пользователь web/mobile/desktop-клиентов")
    user = db.query(User).filter(User.username == "manager").first()
    if user:
        return user
    user = User(username="manager", full_name="Менеджер", password_hash=hash_password("manager123"), roles=[role])
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Cemetery).count() > 0:
            print("Демо-данные уже существуют")
            return

        manager = ensure_manager(db)
        cemeteries = [
            Cemetery(
                name="Мемориальное кладбище",
                status="open",
                area=12.5,
                has_quarters=True,
                address="Калининград, ул. Центральная, 1",
                owner_id=manager.id,
            ),
            Cemetery(
                name="Южное кладбище",
                status="restricted",
                area=8.2,
                has_quarters=True,
                address="Калининград, Южный тракт, 4",
                owner_id=manager.id,
            ),
        ]
        db.add_all(cemeteries)
        db.commit()
        for cemetery in cemeteries:
            db.refresh(cemetery)

        quarters = [
            Quarter(
                cemetery_id=cemeteries[0].id,
                name="А-1",
                status="active",
                x=Decimal("1.0"),
                y=Decimal("1.0"),
                width=Decimal("9.2"),
                height=Decimal("6.8"),
                owner_id=manager.id,
            ),
            Quarter(
                cemetery_id=cemeteries[0].id,
                name="А-2",
                status="active",
                x=Decimal("11.4"),
                y=Decimal("1.0"),
                width=Decimal("9.2"),
                height=Decimal("6.8"),
                owner_id=manager.id,
            ),
            Quarter(
                cemetery_id=cemeteries[1].id,
                name="Б-1",
                status="active",
                x=Decimal("1.0"),
                y=Decimal("1.0"),
                width=Decimal("9.2"),
                height=Decimal("6.8"),
                owner_id=manager.id,
            ),
        ]
        db.add_all(quarters)
        db.commit()
        for quarter in quarters:
            db.refresh(quarter)

        places = [
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                place_number="A1-01",
                place_type="single",
                status="occupied",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("2.0"),
                y=Decimal("2.2"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                place_number="A1-02",
                place_type="single",
                status="free",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("4.2"),
                y=Decimal("2.2"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[1].id,
                place_number="A2-01",
                place_type="family",
                status="free",
                width_m=Decimal("3.0"),
                height_m=Decimal("2.2"),
                area_sq_m=Decimal("6.60"),
                x=Decimal("12.4"),
                y=Decimal("2.2"),
                width=Decimal("2.25"),
                height=Decimal("1.65"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                place_number="A1-03",
                place_type="single",
                status="free",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("6.4"),
                y=Decimal("2.2"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                place_number="A1-04",
                place_type="single",
                status="free",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("2.0"),
                y=Decimal("4.0"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                place_number="A1-05",
                place_type="single",
                status="occupied",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("4.2"),
                y=Decimal("4.0"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[1].id,
                place_number="A2-02",
                place_type="single",
                status="occupied",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("14.9"),
                y=Decimal("2.2"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[1].id,
                place_number="A2-03-ДЛИННЫЙ-НОМЕР",
                place_type="single",
                status="free",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("17.1"),
                y=Decimal("2.2"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[1].id,
                place_number="A2-04",
                place_type="single",
                status="free",
                width_m=Decimal("2.4"),
                height_m=Decimal("1.8"),
                area_sq_m=Decimal("4.32"),
                x=Decimal("12.4"),
                y=Decimal("4.0"),
                width=Decimal("1.8"),
                height=Decimal("1.35"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[1].id,
                quarter_id=quarters[2].id,
                place_number="B1-01",
                place_type="single",
                status="occupied",
                width_m=Decimal("2.5"),
                height_m=Decimal("1.9"),
                area_sq_m=Decimal("4.75"),
                x=Decimal("2.0"),
                y=Decimal("2.2"),
                width=Decimal("1.88"),
                height=Decimal("1.43"),
                shape="rectangle",
                owner_id=manager.id,
            ),
            BurialPlace(
                cemetery_id=cemeteries[1].id,
                quarter_id=quarters[2].id,
                place_number="B1-02",
                place_type="single",
                status="free",
                width_m=Decimal("2.5"),
                height_m=Decimal("1.9"),
                area_sq_m=Decimal("4.75"),
                x=Decimal("4.3"),
                y=Decimal("2.2"),
                width=Decimal("1.88"),
                height=Decimal("1.43"),
                shape="rectangle",
                owner_id=manager.id,
            ),
        ]
        db.add_all(places)
        db.commit()
        for place in places:
            db.refresh(place)

        burials = [
            Burial(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                burial_place_id=places[0].id,
                burial_number="MB-001",
                type="single",
                status="occupied",
                deceased_full_name="Иванов Иван Иванович",
                deceased_death_date=date(2026, 4, 10),
                burial_date=date(2026, 4, 12),
                responsible_person_full_name="Петров Сергей",
                responsible_person_phone="+79990001122",
                funeral_company="Ритуал-Сервис",
                owner_id=manager.id,
            ),
            Burial(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[0].id,
                burial_place_id=places[5].id,
                burial_number="MB-002",
                type="single",
                status="occupied",
                deceased_full_name="Кузнецов Алексей Борисович",
                deceased_death_date=date(2026, 4, 14),
                burial_date=date(2026, 4, 16),
                responsible_person_full_name="Кузнецова Ирина",
                responsible_person_phone="+79990005566",
                funeral_company="Ритуал-Сервис",
                owner_id=manager.id,
            ),
            Burial(
                cemetery_id=cemeteries[0].id,
                quarter_id=quarters[1].id,
                burial_place_id=places[6].id,
                burial_number="MB-003",
                type="single",
                status="occupied",
                deceased_full_name="Смирнов Павел Игоревич",
                deceased_death_date=date(2026, 4, 17),
                burial_date=date(2026, 4, 18),
                responsible_person_full_name="Смирнова Ольга",
                responsible_person_phone="+79990007788",
                funeral_company="Память",
                owner_id=manager.id,
            ),
            Burial(
                cemetery_id=cemeteries[1].id,
                quarter_id=quarters[2].id,
                burial_place_id=places[9].id,
                burial_number="SB-001",
                type="single",
                status="occupied",
                deceased_full_name="Сидоров Петр Алексеевич",
                deceased_death_date=date(2026, 3, 1),
                burial_date=date(2026, 3, 3),
                responsible_person_full_name="Сидорова Анна",
                responsible_person_phone="+79990003344",
                funeral_company="Память",
                owner_id=manager.id,
            ),
        ]
        db.add_all(burials)
        db.commit()
        print("Демо-данные созданы")
    finally:
        db.close()


if __name__ == "__main__":
    main()
