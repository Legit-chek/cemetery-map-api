from urllib.parse import urlencode

from .base import BaseApiClient


def _compact_params(params: dict) -> str:
    compact = {key: value for key, value in params.items() if value not in (None, "", [])}
    return urlencode(compact)


class QueryApiClient(BaseApiClient):
    def get_map_editor_workspace(self, cemetery_id: int, quarter_id=None):
        query = _compact_params({"quarter_id": quarter_id})
        url = f"/web/cemeteries/{cemetery_id}/map-editor"
        return self._request("GET", f"{url}?{query}" if query else url)

    def list_cemeteries(self, search=None, status=None, page=1, page_size=20):
        query = _compact_params({"search": search, "status": status, "page": page, "page_size": page_size})
        return self._request("GET", f"/queries/cemeteries?{query}" if query else "/queries/cemeteries")

    def get_cemetery(self, cemetery_id: int):
        return self._request("GET", f"/queries/cemeteries/{cemetery_id}")

    def list_cemetery_quarters(self, cemetery_id: int, page=1, page_size=50):
        query = _compact_params({"page": page, "page_size": page_size})
        url = f"/queries/cemeteries/{cemetery_id}/quarters"
        return self._request("GET", f"{url}?{query}" if query else url)

    def get_cemetery_map(self, cemetery_id: int, quarter_id=None, current_place_id=None):
        query = _compact_params({"quarter_id": quarter_id, "current_place_id": current_place_id})
        url = f"/queries/cemeteries/{cemetery_id}/map"
        return self._request("GET", f"{url}?{query}" if query else url)

    def get_quarter(self, quarter_id: int):
        return self._request("GET", f"/queries/quarters/{quarter_id}")

    def list_burial_places(self, cemetery_id=None, quarter_id=None, status=None, place_type=None, q=None, page=1, page_size=50):
        query = _compact_params({
            "cemetery_id": cemetery_id,
            "quarter_id": quarter_id,
            "status": status,
            "place_type": place_type,
            "q": q,
            "page": page,
            "page_size": page_size,
        })
        return self._request("GET", f"/queries/burial-places?{query}" if query else "/queries/burial-places")

    def get_burial_place(self, burial_place_id: int):
        return self._request("GET", f"/queries/burial-places/{burial_place_id}")

    def list_burials(self, q=None, cemetery_id=None, quarter_id=None, status=None, page=1, page_size=20):
        query = _compact_params({
            "q": q,
            "cemetery_id": cemetery_id,
            "quarter_id": quarter_id,
            "status": status,
            "page": page,
            "page_size": page_size,
        })
        return self._request("GET", f"/queries/burials?{query}" if query else "/queries/burials")

    def get_burial(self, burial_id: int):
        return self._request("GET", f"/queries/burials/{burial_id}")
