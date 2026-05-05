import os
from uuid import uuid4

import httpx


API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8010")


def main() -> None:
    with httpx.Client(base_url=API_BASE_URL, timeout=10) as client:
        login = client.post("/auth/login", json={"username": "manager", "password": "manager123"})
        login.raise_for_status()
        auth = login.json()
        headers = {"Authorization": f"Bearer {auth['access_token']}"}

        free_places = client.get("/queries/burial-places", headers=headers, params={"status": "free", "page_size": 50})
        free_places.raise_for_status()
        free_items = free_places.json()["items"]
        if not free_items:
            raise RuntimeError("Нет свободных мест для smoke-теста")
        create_place = free_items[0]

        occupied_places = client.get("/queries/burial-places", headers=headers, params={"status": "occupied", "page_size": 50})
        occupied_places.raise_for_status()
        occupied_items = occupied_places.json()["items"]
        if not occupied_items:
            raise RuntimeError("Нет занятых мест для проверки конфликта")
        conflict_place = occupied_items[0]

        unique_number = f"SMOKE-{uuid4().hex[:8].upper()}"
        create_payload = {
            "cemetery_id": create_place["cemetery_id"],
            "quarter_id": create_place["quarter_id"],
            "burial_place_id": create_place["id"],
            "burial_number": unique_number,
            "type": "single",
            "status": "occupied",
            "deceased_full_name": "Тестов Тест Тестович",
            "deceased_birth_date": "1955-01-01",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-02",
            "responsible_person_full_name": "Интеграционный Смоук",
            "responsible_person_phone": "+79990005566",
            "funeral_company": "Smoke Funeral",
            "notes": "create smoke",
        }
        created = client.post("/commands/burials", headers=headers, json=create_payload)
        created.raise_for_status()
        created_payload = created.json()

        detail = client.get(f"/queries/burials/{created_payload['id']}", headers=headers)
        detail.raise_for_status()
        detail_payload = detail.json()

        update_payload = {
            **create_payload,
            "expected_version": created_payload["version"],
            "notes": "updated smoke",
            "responsible_person_full_name": "Интеграционный Смоук Обновлен",
        }
        updated = client.put(f"/commands/burials/{created_payload['id']}", headers=headers, json=update_payload)
        updated.raise_for_status()
        updated_payload = updated.json()

        conflict_payload = {
            **update_payload,
            "expected_version": updated_payload["version"],
            "cemetery_id": conflict_place["cemetery_id"],
            "quarter_id": conflict_place["quarter_id"],
            "burial_place_id": conflict_place["id"],
        }
        conflict = client.put(f"/commands/burials/{created_payload['id']}", headers=headers, json=conflict_payload)

    print("created_id", created_payload["id"])
    print("created_place", created_payload["burial_place_number"])
    print("detail_name", detail_payload["deceased_full_name"])
    print("updated_note", updated_payload["notes"])
    print("conflict_status", conflict.status_code)
    print("conflict_code", conflict.json()["error"]["code"])


if __name__ == "__main__":
    main()
