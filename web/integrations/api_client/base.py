import httpx
from django.conf import settings

from .exceptions import ApiClientError


class BaseApiClient:
    def __init__(self, access_token: str | None = None):
        self.access_token = access_token

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.access_token:
            headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    def _request(self, method: str, path: str, json: dict | None = None, include_meta: bool = False):
        with httpx.Client(base_url=settings.API_BASE_URL, timeout=settings.API_TIMEOUT_SECONDS) as client:
            response = client.request(method, path, json=json, headers=self._headers())

        if response.is_success:
            payload = response.json() if response.content else {}
            if include_meta:
                return payload, dict(response.headers)
            return payload

        try:
            payload = response.json()
        except ValueError:
            raise ApiClientError("API вернул некорректный ответ", status_code=response.status_code)

        error = payload.get("error", {})
        raise ApiClientError(
            message=error.get("message", "Ошибка API"),
            status_code=response.status_code,
            code=error.get("code", "api_error"),
            details=error.get("details", {}),
        )
