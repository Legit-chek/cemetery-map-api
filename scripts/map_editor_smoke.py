from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

import httpx


REPO_ROOT = Path(__file__).resolve().parents[1]
API_ROOT = REPO_ROOT / "api"
WEB_ROOT = REPO_ROOT / "web"
VENV_PYTHON = REPO_ROOT / ".venv" / "bin" / "python"
API_DB_PATH = Path("/tmp/kutcebo_map_api.sqlite")
WEB_DB_PATH = Path("/tmp/kutcebo_map_web.sqlite3")
API_DATABASE_URL = os.getenv("SMOKE_DATABASE_URL") or os.getenv("DATABASE_URL") or f"sqlite:///{API_DB_PATH}"
API_PORT = int(os.getenv("API_PORT", "8013"))
API_BASE_URL = os.getenv("API_BASE_URL", f"http://127.0.0.1:{API_PORT}")


def _cleanup_db_files():
    if API_DATABASE_URL.startswith("sqlite:///") and API_DB_PATH.exists():
        API_DB_PATH.unlink()
    if WEB_DB_PATH.exists():
        WEB_DB_PATH.unlink()


def _seed_api_db():
    os.environ["DATABASE_URL"] = API_DATABASE_URL
    os.environ["CELERY_TASK_ALWAYS_EAGER"] = "true"
    os.environ["CELERY_TASK_STORE_EAGER_RESULT"] = "false"
    os.environ["SECRET_KEY"] = "dev-secret"
    if str(API_ROOT) not in sys.path:
        sys.path.insert(0, str(API_ROOT))
    from seed_demo_data import main as seed_demo_data  # noqa: WPS433

    seed_demo_data()


def _start_api() -> subprocess.Popen:
    env = os.environ.copy()
    env["DATABASE_URL"] = API_DATABASE_URL
    env["CELERY_TASK_ALWAYS_EAGER"] = "true"
    env["CELERY_TASK_STORE_EAGER_RESULT"] = "false"
    env["SECRET_KEY"] = "dev-secret"
    env["PYTHONPATH"] = str(API_ROOT)
    return subprocess.Popen(
        [str(VENV_PYTHON), "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(API_PORT)],
        cwd=API_ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _wait_for_api():
    for _ in range(50):
        try:
            response = httpx.get(f"{API_BASE_URL}/health", timeout=1.0)
            if response.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.2)
    raise RuntimeError("API did not start in time")


def _setup_django():
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
    os.environ["DJANGO_DB_PATH"] = str(WEB_DB_PATH)
    os.environ["API_BASE_URL"] = API_BASE_URL
    if str(WEB_ROOT) not in sys.path:
        sys.path.insert(0, str(WEB_ROOT))
    import django  # noqa: WPS433
    from django.core.management import call_command  # noqa: WPS433

    django.setup()
    call_command("migrate", run_syncdb=True, verbosity=0)


def _api_login() -> str:
    response = httpx.post(
        f"{API_BASE_URL}/auth/login",
        json={"username": "manager", "password": "manager123"},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def _api_get_place(access_token: str, burial_place_id: int) -> dict:
    response = httpx.get(
        f"{API_BASE_URL}/queries/burial-places/{burial_place_id}",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()


def _api_search_burials(access_token: str, query: str) -> list[dict]:
    response = httpx.get(
        f"{API_BASE_URL}/queries/burials",
        params={"q": query},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()["items"]


def _api_update_place(access_token: str, burial_place_id: int, payload: dict) -> httpx.Response:
    return httpx.put(
        f"{API_BASE_URL}/commands/burial-places/{burial_place_id}",
        json=payload,
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )


def _extract_selected_place_id_from_redirect(redirect_chain: list[tuple[str, int]]) -> int:
    if not redirect_chain:
        raise AssertionError("redirect chain is empty")
    final_url = redirect_chain[-1][0]
    params = parse_qs(urlparse(final_url).query)
    selected_place = params.get("selected_place_id", [])
    if not selected_place:
        raise AssertionError("selected burial place id not found in redirect")
    return int(selected_place[0])


def main():
    skip_api_start = os.getenv("SKIP_API_START") == "1"
    if skip_api_start:
        if WEB_DB_PATH.exists():
            WEB_DB_PATH.unlink()
    else:
        _cleanup_db_files()
        _seed_api_db()
    api_process = None
    try:
        if skip_api_start:
            _wait_for_api()
        else:
            api_process = _start_api()
            _wait_for_api()
        _setup_django()
        token = _api_login()

        from django.test import Client  # noqa: WPS433

        client = Client()
        login = client.post("/auth/login/", {"username": "manager", "password": "manager123"}, follow=True)
        assert login.status_code == 200

        editor = client.get("/cemeteries/1/map-editor/")
        assert editor.status_code == 200
        assert "Редактор схемы мест" in editor.content.decode("utf-8")

        place_number = f"A1-{uuid4().hex[:4].upper()}"
        create_payload = {
            "place_number": place_number,
            "quarter_id": "1",
            "shape": "rectangle",
            "width": "1.40",
            "height": "0.90",
            "width_m": "2.60",
            "height_m": "1.80",
            "x": "6.2",
            "y": "2.4",
            "place_type": "single",
            "rotation": "0",
            "deceased_full_name": "Тестов Тест Тестович",
            "deceased_birth_date": "1955-01-02",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-02",
            "responsible_person_full_name": "Петров Сергей",
            "responsible_person_phone": "+79990000001",
            "funeral_company": "Ритуал-Сервис",
            "notes": "Создано из редактора карты",
        }
        created = client.post("/cemeteries/1/map-editor/save/", create_payload, follow=True)
        assert created.status_code == 200
        created_html = created.content.decode("utf-8")
        assert "Захоронение создано и место закреплено на схеме." in created_html
        assert "Это занятое место." in created_html
        created_place_id = _extract_selected_place_id_from_redirect(created.redirect_chain)

        created_place = _api_get_place(token, created_place_id)
        assert created_place["place_number"] == place_number
        assert created_place["status"] == "occupied"
        burials = _api_search_burials(token, "Тестов Тест Тестович")
        assert burials
        assert burials[0]["burial_place_id"] == created_place_id

        reloaded = client.get(f"/cemeteries/1/map-editor/?selected_place_id={created_place_id}")
        assert reloaded.status_code == 200
        reloaded_html = reloaded.content.decode("utf-8")
        assert place_number in reloaded_html
        assert "Редактировать захоронение" in reloaded_html

        duplicate = client.post("/cemeteries/1/map-editor/save/", create_payload, follow=True)
        assert duplicate.status_code == 200
        assert "Место с таким номером уже существует в этом квартале" in duplicate.content.decode("utf-8")

        invalid_payload = {
            "place_number": f"B1-{uuid4().hex[:4].upper()}",
            "quarter_id": "1",
            "shape": "square",
            "width": "2.00",
            "height": "1.00",
            "width_m": "2.20",
            "height_m": "1.50",
            "x": "9.1",
            "y": "3.2",
            "place_type": "single",
            "rotation": "0",
            "deceased_full_name": "Ошибка Валидации",
            "deceased_birth_date": "2026-05-04",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-02",
        }
        invalid = client.post("/cemeteries/1/map-editor/save/", invalid_payload, follow=True)
        invalid_html = invalid.content.decode("utf-8")
        assert invalid.status_code == 200
        assert "Проверьте данные:" in invalid_html
        assert "Внутренняя ошибка сервера" not in invalid_html

        occupied_place = _api_get_place(token, created_place_id)
        locked_payload = {
            "expected_version": occupied_place["version"],
            "cemetery_id": occupied_place["cemetery_id"],
            "quarter_id": occupied_place["quarter_id"],
            "place_number": occupied_place["place_number"],
            "place_type": occupied_place["place_type"],
            "status": occupied_place["status"],
            "shape": occupied_place["shape"],
            "x": str(float(occupied_place["x"]) + 1.0),
            "y": str(occupied_place["y"]),
            "width": str(occupied_place["width"]),
            "height": str(occupied_place["height"]),
            "rotation": str(occupied_place["rotation"]),
            "width_m": str(occupied_place["width_m"]),
            "height_m": str(occupied_place["height_m"]),
            "notes": occupied_place.get("notes") or "",
        }
        locked = _api_update_place(token, created_place_id, locked_payload)
        assert locked.status_code == 409
        assert locked.json()["error"]["code"] == "occupied_place_geometry_locked"

        print("editor_open_ok", True)
        print("create_burial_from_map_ok", True)
        print("reload_persist_ok", True)
        print("duplicate_guard_ok", True)
        print("validation_error_ux_ok", True)
        print("occupied_geometry_lock_ok", True)
    finally:
        if api_process is not None and api_process.poll() is None:
            api_process.send_signal(signal.SIGTERM)
            try:
                api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                api_process.kill()


if __name__ == "__main__":
    main()
