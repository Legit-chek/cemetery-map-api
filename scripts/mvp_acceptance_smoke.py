from __future__ import annotations

import os
import re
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
API_DB_PATH = Path("/tmp/kutcebo_accept_api.sqlite")
WEB_DB_PATH = Path("/tmp/kutcebo_accept_web.sqlite3")
API_DATABASE_URL = os.getenv("SMOKE_DATABASE_URL") or os.getenv("DATABASE_URL") or f"sqlite:///{API_DB_PATH}"
API_PORT = int(os.getenv("API_PORT", "8012"))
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


def _extract_expected_version(html: str) -> str:
    match = re.search(r'name="expected_version"[^>]*value="(\d+)"', html)
    if not match:
        raise AssertionError("expected_version not found in edit form")
    return match.group(1)


def _api_login() -> str:
    response = httpx.post(
        f"{API_BASE_URL}/auth/login",
        json={"username": "manager", "password": "manager123"},
        timeout=5.0,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def _api_get_first_free_place(access_token: str, *, cemetery_id: int) -> dict:
    response = httpx.get(
        f"{API_BASE_URL}/queries/burial-places",
        params={
            "cemetery_id": cemetery_id,
            "status": "free",
            "page": 1,
            "page_size": 1,
        },
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=5.0,
    )
    response.raise_for_status()
    items = response.json()["items"]
    if not items:
        place_number = f"ACC-{uuid4().hex[:6].upper()}"
        create_response = httpx.post(
            f"{API_BASE_URL}/commands/burial-places",
            json={
                "cemetery_id": cemetery_id,
                "quarter_id": 1,
                "place_number": place_number,
                "place_type": "single",
                "status": "free",
                "width_m": "2.4",
                "height_m": "1.8",
                "x": "9.2",
                "y": "5.4",
                "width": "1.8",
                "height": "1.35",
                "rotation": "0",
                "shape": "rectangle",
                "notes": "Автоматически создано для acceptance smoke",
            },
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=5.0,
        )
        create_response.raise_for_status()
        return create_response.json()
    return items[0]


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
        access_token = _api_login()
        free_place = _api_get_first_free_place(access_token, cemetery_id=1)

        from django.test import Client  # noqa: WPS433

        client = Client()

        login = client.post("/auth/login/", {"username": "manager", "password": "manager123"}, follow=True)
        assert login.status_code == 200
        assert "Дашборд менеджера" in login.content.decode("utf-8")

        dashboard = client.get("/")
        assert dashboard.status_code == 200
        assert "Кладбища" in dashboard.content.decode("utf-8")

        cemeteries = client.get("/cemeteries/")
        assert cemeteries.status_code == 200
        assert "Мемориальное кладбище" in cemeteries.content.decode("utf-8")

        cemetery_detail = client.get("/cemeteries/1/")
        assert cemetery_detail.status_code == 200

        cemetery_map = client.get("/cemeteries/1/map/")
        assert cemetery_map.status_code == 200
        assert "A1-01" in cemetery_map.content.decode("utf-8")

        burials_search = client.get("/burials/?q=Иванов")
        assert burials_search.status_code == 200
        assert "Иванов Иван Иванович" in burials_search.content.decode("utf-8")

        open_map = client.post(
            "/burials/create/",
            {
                "action": "open_map",
                "cemetery_id": str(free_place["cemetery_id"]),
                "quarter_id": str(free_place["quarter_id"]),
            },
            follow=False,
        )
        assert open_map.status_code == 302
        assert "/burials/map-select/" in open_map.headers["Location"]

        map_select = client.get(open_map.headers["Location"])
        assert map_select.status_code == 200
        assert free_place["place_number"] in map_select.content.decode("utf-8")

        choose_place = client.post(
            "/burials/map-choose/",
            {"mode": "create", "place_id": str(free_place["id"])},
            follow=False,
        )
        assert choose_place.status_code == 302
        assert choose_place.headers["Location"] == "/burials/create/"

        create_page = client.get("/burials/create/")
        assert create_page.status_code == 200
        assert free_place["place_number"] in create_page.content.decode("utf-8")

        burial_number = f"MVP-{uuid4().hex[:6].upper()}"
        create_payload = {
            "cemetery_id": str(free_place["cemetery_id"]),
            "quarter_id": str(free_place["quarter_id"]),
            "burial_place_id": str(free_place["id"]),
            "burial_number": burial_number,
            "type": "single",
            "status": "occupied",
            "deceased_full_name": "Приемов Петр Тестович",
            "deceased_birth_date": "1962-02-02",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-03",
            "responsible_person_full_name": "Тест Приемки",
            "responsible_person_phone": "+79990008877",
            "funeral_company": "Acceptance Funeral",
            "notes": "acceptance create",
        }
        created = client.post("/burials/create/", create_payload, follow=True)
        assert created.status_code == 200
        created_html = created.content.decode("utf-8")
        assert "Приемов Петр Тестович" in created_html

        created_path = created.redirect_chain[-1][0] if created.redirect_chain else None
        if created_path is None:
            raise AssertionError("create redirect chain is empty")
        match = re.search(r"/burials/(\d+)/", created_path)
        if not match:
            raise AssertionError("created burial id not found in redirect path")
        burial_id = int(match.group(1))

        edit_page = client.get(f"/burials/{burial_id}/edit/")
        assert edit_page.status_code == 200
        expected_version = _extract_expected_version(edit_page.content.decode("utf-8"))

        edit_payload = {
            "expected_version": expected_version,
            "cemetery_id": "1",
            "quarter_id": "1",
            "burial_place_id": "2",
            "burial_number": burial_number,
            "type": "single",
            "status": "occupied",
            "deceased_full_name": "Приемов Петр Тестович",
            "deceased_birth_date": "1962-02-02",
            "deceased_death_date": "2026-05-01",
            "burial_date": "2026-05-03",
            "responsible_person_full_name": "Тест Приемки",
            "responsible_person_phone": "+79990008877",
            "funeral_company": "Acceptance Funeral",
            "notes": "acceptance update",
        }
        updated = client.post(f"/burials/{burial_id}/edit/", edit_payload, follow=True)
        assert updated.status_code == 200
        updated_html = updated.content.decode("utf-8")
        assert "acceptance update" in updated_html

        dashboard_after = client.get("/")
        dashboard_after_html = dashboard_after.content.decode("utf-8")
        assert dashboard_after.status_code == 200
        assert "Пересчёт статистики" in dashboard_after_html
        assert any(
            marker in dashboard_after_html
            for marker in ("Успешно", "В очереди", "В работе", "Ошибка")
        )

        print("login_ok", True)
        print("dashboard_ok", True)
        print("cemeteries_ok", True)
        print("map_view_ok", True)
        print("search_ok", True)
        print("map_select_ok", True)
        print("create_ok", True)
        print("edit_ok", True)
        print("dashboard_tasks_ok", True)
    finally:
        if api_process is not None and api_process.poll() is None:
            api_process.send_signal(signal.SIGTERM)
            try:
                api_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                api_process.kill()


if __name__ == "__main__":
    main()
