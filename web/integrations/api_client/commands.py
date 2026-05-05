from .base import BaseApiClient


class BurialCommandApiClient(BaseApiClient):
    def create_cemetery(self, payload: dict):
        return self._request("POST", "/commands/cemeteries", json=payload)

    def update_cemetery(self, cemetery_id: int, payload: dict):
        return self._request("PUT", f"/commands/cemeteries/{cemetery_id}", json=payload)

    def create_quarter(self, payload: dict):
        return self._request("POST", "/commands/quarters", json=payload)

    def update_quarter(self, quarter_id: int, payload: dict):
        return self._request("PUT", f"/commands/quarters/{quarter_id}", json=payload)

    def create_burial(self, payload: dict):
        return self._request("POST", "/commands/burials", json=payload)

    def update_burial(self, burial_id: int, payload: dict):
        return self._request("PUT", f"/commands/burials/{burial_id}", json=payload)

    def create_burial_with_meta(self, payload: dict):
        return self._request("POST", "/commands/burials", json=payload, include_meta=True)

    def update_burial_with_meta(self, burial_id: int, payload: dict):
        return self._request("PUT", f"/commands/burials/{burial_id}", json=payload, include_meta=True)

    def create_burial_place(self, payload: dict):
        return self._request("POST", "/commands/burial-places", json=payload)

    def update_burial_place(self, burial_place_id: int, payload: dict):
        return self._request("PUT", f"/commands/burial-places/{burial_place_id}", json=payload)

    def create_map_burial_with_meta(self, payload: dict):
        return self._request("POST", "/commands/map/burials", json=payload, include_meta=True)
