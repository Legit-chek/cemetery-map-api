from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from uuid import uuid4


REPO_ROOT = Path(__file__).resolve().parents[1]
WEB_ROOT = REPO_ROOT / "web"
WEB_DB_PATH = Path("/tmp/kutcebo_catalog_web.sqlite3")


def _setup_django():
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
    os.environ["DJANGO_DB_PATH"] = str(WEB_DB_PATH)
    if str(WEB_ROOT) not in sys.path:
        sys.path.insert(0, str(WEB_ROOT))
    import django  # noqa: WPS433
    from django.core.management import call_command  # noqa: WPS433

    django.setup()
    call_command("migrate", run_syncdb=True, verbosity=0)


def _extract_id(path: str, pattern: str) -> int:
    match = re.search(pattern, path)
    if not match:
        raise AssertionError(f"id not found in redirect path: {path}")
    return int(match.group(1))


def main():
    _setup_django()
    from django.test import Client  # noqa: WPS433

    client = Client()
    login = client.post("/auth/login/", {"username": "manager", "password": "manager123"}, follow=True)
    assert login.status_code == 200

    cemetery_name = f"Тестовое кладбище {uuid4().hex[:5].upper()}"
    created_cemetery = client.post(
        "/cemeteries/create/",
        {
            "name": cemetery_name,
            "status": "open",
            "address": "Калининград, тестовый адрес",
            "area": "3.50",
            "has_quarters": "on",
            "notes": "Создано в catalog smoke",
        },
        follow=True,
    )
    assert created_cemetery.status_code == 200
    cemetery_id = _extract_id(created_cemetery.redirect_chain[-1][0], r"/cemeteries/(\d+)/")

    quarter_name = f"Q-{uuid4().hex[:4].upper()}"
    created_quarter = client.post(
        f"/cemeteries/{cemetery_id}/quarters/create/",
        {
            "cemetery_id": str(cemetery_id),
            "name": quarter_name,
            "status": "active",
            "x": "1.0",
            "y": "1.0",
            "width": "8.5",
            "height": "6.0",
            "notes": "Тестовый квартал",
        },
        follow=True,
    )
    assert created_quarter.status_code == 200
    quarter_id = _extract_id(created_quarter.redirect_chain[-1][0], r"/cemeteries/quarters/(\d+)/")

    map_editor = client.get(f"/cemeteries/{cemetery_id}/map-editor/?quarter_id={quarter_id}")
    html = map_editor.content.decode("utf-8")
    assert map_editor.status_code == 200
    assert quarter_name in html
    assert "Добавить квартал" in html
    assert "Zoom +" in html

    print("create_cemetery_ok", True)
    print("create_quarter_ok", True)
    print("map_editor_quarter_ok", True)


if __name__ == "__main__":
    main()
