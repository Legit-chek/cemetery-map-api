from .base import BaseApiClient


class DashboardApiClient(BaseApiClient):
    def get_dashboard(self):
        return self._request("GET", "/web/dashboard")
