from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx


REPO_ROOT = Path(__file__).resolve().parents[1]
API_ROOT = REPO_ROOT / "api"
WEB_ROOT = REPO_ROOT / "web"
VENV_PYTHON = REPO_ROOT / ".venv" / "bin" / "python"
API_DB_PATH = Path("/tmp/kutcebo_security_api.sqlite")
WEB_DB_PATH = Path("/tmp/kutcebo_security_web.sqlite3")
API_DATABASE_URL = os.getenv("SMOKE_DATABASE_URL") or os.getenv("DATABASE_URL") or f"sqlite:///{API_DB_PATH}"
API_PORT = int(os.getenv("API_PORT", "8015"))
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


def main():
    skip_api_start = os.getenv("SKIP_API_START") == "1"
    if not skip_api_start:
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
        headers = {"Authorization": f"Bearer {token}"}

        from django.test import Client  # noqa: WPS433

        client = Client()
        login = client.post("/auth/login/", {"username": "manager", "password": "manager123"}, follow=True)
        assert login.status_code == 200

        invalid_place_number = httpx.post(
            f"{API_BASE_URL}/commands/map/burials",
            headers=headers,
            json={
                "cemetery_id": 1,
                "quarter_id": 1,
                "place_number": "<script>alert(1)</script>",
                "width_m": "2.4",
                "height_m": "1.8",
                "x": "7.4",
                "y": "3.4",
                "width": "1.8",
                "height": "1.35",
                "rotation": "0",
                "shape": "rectangle",
                "deceased_full_name": "Bad Place Number",
            },
            timeout=5.0,
        )
        assert invalid_place_number.status_code == 422

        place_number = f"XSS-{uuid4().hex[:5].upper()}"
        xss_payload = {
            "cemetery_id": 1,
            "quarter_id": 1,
            "place_number": place_number,
            "width_m": "2.4",
            "height_m": "1.8",
            "x": "7.4",
            "y": "3.4",
            "width": "1.8",
            "height": "1.35",
            "rotation": "0",
            "shape": "rectangle",
            "deceased_full_name": "Тест <script>alert(1)</script>",
            "deceased_birth_date": "1955-01-01",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-02",
            "responsible_person_full_name": "Ответственный <img src=x onerror=alert(1)>",
            "responsible_person_phone": "+79990000000",
            "funeral_company": "<b>Компания</b>",
            "notes": "<svg onload=alert(1)>",
        }
        created = httpx.post(f"{API_BASE_URL}/commands/map/burials", headers=headers, json=xss_payload, timeout=5.0)
        created.raise_for_status()
        created_payload = created.json()
        burial_id = created_payload["id"]
        place_id = created_payload["burial_place_id"]

        burial_page = client.get(f"/burials/{burial_id}/")
        burial_html = burial_page.content.decode("utf-8")
        assert burial_page.status_code == 200
        assert "<script>alert(1)</script>" not in burial_html
        assert "<img src=x onerror=alert(1)>" not in burial_html
        assert "<svg onload=alert(1)>" not in burial_html
        assert "&lt;script&gt;alert(1)&lt;/script&gt;" in burial_html

        map_page = client.get(f"/cemeteries/1/map/?selected_place_id={place_id}")
        map_html = map_page.content.decode("utf-8")
        assert map_page.status_code == 200
        assert "<script>alert(1)</script>" not in map_html
        assert "<img src=x onerror=alert(1)>" not in map_html
        assert "<svg onload=alert(1)>" not in map_html

        sql_payloads = ["' OR 1=1 --", "\" OR 1=1 --", "' UNION SELECT * FROM users --"]
        for payload in sql_payloads:
            burials_response = httpx.get(
                f"{API_BASE_URL}/queries/burials",
                headers=headers,
                params={"q": payload},
                timeout=5.0,
            )
            places_response = httpx.get(
                f"{API_BASE_URL}/queries/burial-places",
                headers=headers,
                params={"q": payload},
                timeout=5.0,
            )
            assert burials_response.status_code == 200
            assert places_response.status_code == 200
            assert burials_response.json()["total"] == 0
            assert places_response.json()["total"] == 0

        print("xss_place_number_validation_ok", True)
        print("xss_render_escape_ok", True)
        print("sql_injection_search_ok", True)
    finally:
        if api_process is not None and api_process.poll() is None:
            api_process.send_signal(signal.SIGTERM)
            try:
                api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                api_process.kill()


if __name__ == "__main__":
    main()
