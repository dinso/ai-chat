from typing import Any

import httpx


class APIError(Exception):
    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class APIClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def request(
        self,
        method: str,
        path: str,
        *,
        token: str | None = None,
        payload: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        try:
            response = httpx.request(
                method,
                f"{self.base_url}{path}",
                headers=headers,
                json=payload,
                timeout=10,
            )
        except httpx.HTTPError as exc:
            raise APIError(f"Could not reach the API at {self.base_url}.") from exc

        if not response.is_success:
            try:
                detail = response.json().get("detail")
            except ValueError:
                detail = None
            message = (
                detail
                if isinstance(detail, str)
                else f"API request failed ({response.status_code})."
            )
            raise APIError(message, response.status_code)

        if response.status_code == 204:
            return None
        return response.json()
