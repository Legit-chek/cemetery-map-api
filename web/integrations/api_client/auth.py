from .base import BaseApiClient


class AuthApiClient(BaseApiClient):
    def login(self, username: str, password: str) -> dict:
        return self._request("POST", "/auth/login", json={"username": username, "password": password})

    def refresh(self, refresh_token: str) -> dict:
        return self._request("POST", "/auth/refresh", json={"refresh_token": refresh_token})

    def logout(self, refresh_token: str) -> dict:
        return self._request("POST", "/auth/logout", json={"refresh_token": refresh_token})

    def me(self) -> dict:
        return self._request("GET", "/auth/me")
