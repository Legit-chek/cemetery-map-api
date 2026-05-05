from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import httpx


REPO_ROOT = Path(__file__).resolve().parents[1]
API_ROOT = REPO_ROOT / "api"
WEB_ROOT = REPO_ROOT / "web"
VENV_PYTHON = REPO_ROOT / ".venv" / "bin" / "python"
API_DB_PATH = Path("/tmp/kutcebo_map_view_api.sqlite")
WEB_DB_PATH = Path("/tmp/kutcebo_map_view_web.sqlite3")
API_DATABASE_URL = os.getenv("SMOKE_DATABASE_URL") or os.getenv("DATABASE_URL") or f"sqlite:///{API_DB_PATH}"
API_PORT = int(os.getenv("API_PORT", "8014"))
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


def _api_ensure_free_place(access_token: str) -> dict:
    response = httpx.get(
        f"{API_BASE_URL}/queries/burial-places",
        params={"cemetery_id": 1, "status": "free", "page": 1, "page_size": 1},
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )
    response.raise_for_status()
    items = response.json()["items"]
    if items:
        return items[0]

    created = httpx.post(
        f"{API_BASE_URL}/commands/burial-places",
        json={
            "cemetery_id": 1,
            "quarter_id": 1,
            "place_number": "VIEW-SMOKE-01",
            "place_type": "single",
            "status": "free",
            "width_m": "2.4",
            "height_m": "1.8",
            "x": "8.6",
            "y": "5.4",
            "width": "1.8",
            "height": "1.35",
            "rotation": "0",
            "shape": "rectangle",
            "notes": "Создано для map view smoke",
        },
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )
    created.raise_for_status()
    return created.json()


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
        if not skip_api_start:
            api_process = _start_api()
            _wait_for_api()
        _setup_django()
        token = _api_login()

        from django.test import Client  # noqa: WPS433

        client = Client()
        login = client.post("/auth/login/", {"username": "manager", "password": "manager123"}, follow=True)
        assert login.status_code == 200

        map_response = httpx.get(
            f"{API_BASE_URL}/queries/cemeteries/1/map",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5.0,
        )
        map_response.raise_for_status()
        places = map_response.json()["places"]
        occupied_place_payload = next(place for place in places if place["status"] == "occupied" and place.get("deceased_full_name"))
        free_place_payload = next((place for place in places if place["status"] == "free"), None)
        if free_place_payload is None:
            free_place_payload = _api_ensure_free_place(token)
        assert occupied_place_payload["deceased_full_name"] == "Иванов Иван Иванович"
        assert free_place_payload["status"] == "free"

        occupied = client.get(f"/cemeteries/1/map/?selected_place_id={occupied_place_payload['id']}")
        occupied_html = occupied.content.decode("utf-8")
        assert occupied.status_code == 200
        assert "Карточка места" in occupied_html
        assert "Место занято" in occupied_html

        free_place = client.get(f"/cemeteries/1/map/?selected_place_id={free_place_payload['id']}")
        free_html = free_place.content.decode("utf-8")
        assert free_place.status_code == 200
        assert "Место свободно." in free_html
        assert free_place_payload["place_number"] in free_html
        assert "Квадрат" in free_html or "Прямоугольник" in free_html

        print("map_view_open_ok", True)
        print("occupied_place_card_ok", True)
        print("free_place_card_ok", True)
    finally:
        if api_process is not None and api_process.poll() is None:
            api_process.send_signal(signal.SIGTERM)
            try:
                api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                api_process.kill()


if __name__ == "__main__":
    main()
