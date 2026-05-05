from __future__ import annotations

import os
import sys
from pathlib import Path
from uuid import uuid4


REPO_ROOT = Path(__file__).resolve().parents[1]
API_ROOT = REPO_ROOT / "api"
DB_PATH = Path("/tmp/kutcebo_async.sqlite")

os.environ["DATABASE_URL"] = f"sqlite:///{DB_PATH}"
os.environ["CELERY_TASK_ALWAYS_EAGER"] = "true"
os.environ["CELERY_TASK_STORE_EAGER_RESULT"] = "false"
os.environ["SECRET_KEY"] = "dev-secret"

if str(API_ROOT) not in sys.path:
    sys.path.insert(0, str(API_ROOT))

if DB_PATH.exists():
    DB_PATH.unlink()

from seed_demo_data import main as seed_demo_data  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


def auth_headers(client: TestClient) -> dict[str, str]:
    login = client.post("/auth/login", json={"username": "manager", "password": "manager123"})
    login.raise_for_status()
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def main() -> None:
    seed_demo_data()
    client = TestClient(app)
    headers = auth_headers(client)

    cemetery_before = client.get("/queries/cemeteries/1", headers=headers)
    quarter1_before = client.get("/queries/quarters/1", headers=headers)
    quarter2_before = client.get("/queries/quarters/2", headers=headers)

    create_payload = {
        "cemetery_id": 1,
        "quarter_id": 1,
        "burial_place_id": 2,
        "burial_number": f"ASYNC-{uuid4().hex[:6].upper()}",
        "type": "single",
        "status": "occupied",
        "deceased_full_name": "Асинхронов Алексей Петрович",
        "deceased_birth_date": "1961-01-01",
        "deceased_death_date": "2026-05-01",
        "burial_date": "2026-05-02",
        "responsible_person_full_name": "Смоук Тестер",
        "responsible_person_phone": "+79995554433",
        "funeral_company": "Async Funeral",
        "notes": "async create",
    }
    created = client.post("/commands/burials", json=create_payload, headers=headers)
    created.raise_for_status()
    created_body = created.json()
    create_task_id = created.headers["X-Stats-Task-Id"]
    create_task = client.get(f"/tasks/{create_task_id}", headers=headers)
    create_task.raise_for_status()

    cemetery_after_create = client.get("/queries/cemeteries/1", headers=headers)
    quarter1_after_create = client.get("/queries/quarters/1", headers=headers)

    update_payload = {
        "cemetery_id": 1,
        "quarter_id": 2,
        "burial_place_id": 3,
        "burial_number": created_body["burial_number"],
        "type": created_body["type"],
        "status": created_body["status"],
        "deceased_full_name": created_body["deceased_full_name"],
        "deceased_birth_date": created_body["deceased_birth_date"],
        "deceased_death_date": created_body["deceased_death_date"],
        "burial_date": created_body["burial_date"],
        "responsible_person_full_name": created_body["responsible_person_full_name"],
        "responsible_person_phone": created_body["responsible_person_phone"],
        "funeral_company": created_body["funeral_company"],
        "notes": "async update move place",
        "expected_version": created_body["version"],
    }
    updated = client.put(f"/commands/burials/{created_body['id']}", json=update_payload, headers=headers)
    updated.raise_for_status()
    updated_body = updated.json()
    update_task_id = updated.headers["X-Stats-Task-Id"]
    update_task = client.get(f"/tasks/{update_task_id}", headers=headers)
    update_task.raise_for_status()

    quarter1_after_update = client.get("/queries/quarters/1", headers=headers)
    quarter2_after_update = client.get("/queries/quarters/2", headers=headers)
    place2_after_update = client.get("/queries/burial-places/2", headers=headers)
    place3_after_update = client.get("/queries/burial-places/3", headers=headers)

    print("cemetery_burials_before", cemetery_before.json()["stats"]["burial_count"])
    print("cemetery_burials_after_create", cemetery_after_create.json()["stats"]["burial_count"])
    print("quarter1_free_before", quarter1_before.json()["stats"]["free_place_count"])
    print("quarter1_free_after_create", quarter1_after_create.json()["stats"]["free_place_count"])
    print("quarter2_free_before", quarter2_before.json()["stats"]["free_place_count"])
    print("create_task_status", create_task.json()["status"])
    print("create_task_event", create_task.json()["result"]["event"])
    print("created_burial_id", created_body["id"])
    print("updated_burial_version", updated_body["version"])
    print("update_task_status", update_task.json()["status"])
    print("update_task_event", update_task.json()["result"]["event"])
    print("quarter1_free_after_update", quarter1_after_update.json()["stats"]["free_place_count"])
    print("quarter1_burials_after_update", quarter1_after_update.json()["stats"]["burial_count"])
    print("quarter2_free_after_update", quarter2_after_update.json()["stats"]["free_place_count"])
    print("quarter2_burials_after_update", quarter2_after_update.json()["stats"]["burial_count"])
    print("place2_status_after_update", place2_after_update.json()["status"])
    print("place3_status_after_update", place3_after_update.json()["status"])


if __name__ == "__main__":
    main()
