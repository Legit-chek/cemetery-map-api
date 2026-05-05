import os

import httpx


API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8010")


def main() -> None:
    with httpx.Client(base_url=API_BASE_URL, timeout=10) as client:
        login = client.post("/auth/login", json={"username": "manager", "password": "manager123"})
        login.raise_for_status()
        auth = login.json()
        headers = {"Authorization": f"Bearer {auth['access_token']}"}

        cemeteries = client.get("/queries/cemeteries", headers=headers)
        cemeteries.raise_for_status()
        cemeteries_payload = cemeteries.json()
        first_cemetery = cemeteries_payload["items"][0]

        quarters = client.get(f"/queries/cemeteries/{first_cemetery['id']}/quarters", headers=headers)
        quarters.raise_for_status()
        quarters_payload = quarters.json()
        first_quarter = quarters_payload["items"][0]

        places = client.get("/queries/burial-places", headers=headers, params={"quarter_id": first_quarter["id"]})
        places.raise_for_status()
        places_payload = places.json()

        burials = client.get("/queries/burials", headers=headers, params={"q": "Иванов"})
        burials.raise_for_status()
        burials_payload = burials.json()

    print("cemeteries_total", cemeteries_payload["total"])
    print("first_cemetery", first_cemetery["name"])
    print("quarters_total", quarters_payload["total"])
    print("first_quarter", first_quarter["name"])
    print("places_total", places_payload["total"])
    print("burials_total", burials_payload["total"])
    print("burials_first", burials_payload["items"][0]["deceased_full_name"] if burials_payload["items"] else None)


if __name__ == "__main__":
    main()
