"""Losant Enterprise IoT Platform REST API client."""

import os
from typing import Any

import httpx


class LosantAPIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"Losant API error {status_code}: {message}")


class LosantClient:
    """Async client for the Losant Enterprise IoT Platform REST API."""

    def __init__(self):
        api_key = os.environ.get("LOSANT_API_KEY")
        if not api_key:
            raise ValueError("LOSANT_API_KEY environment variable is required")
        app_id = os.environ.get("LOSANT_APPLICATION_ID")
        if not app_id:
            raise ValueError("LOSANT_APPLICATION_ID environment variable is required")
        base_url = os.environ.get("LOSANT_API_BASE", "https://api.losant.com")

        self._app_id = app_id
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            timeout=httpx.Timeout(60.0, connect=10.0),
        )

    @property
    def application_id(self) -> str:
        return self._app_id

    async def close(self) -> None:
        await self._client.aclose()

    def _handle(self, response: httpx.Response) -> Any:
        if response.status_code >= 400:
            try:
                body = response.json()
                message = body.get("message", str(body))
            except Exception:
                message = response.text or "unknown error"
            raise LosantAPIError(status_code=response.status_code, message=message)
        return response.json() if response.content else {}

    async def list_devices(self, limit: int = 50) -> Any:
        resp = await self._client.get(f"/applications/{self._app_id}/devices", params={"limit": limit})
        return self._handle(resp)

    async def get_device(self, device_id: str) -> Any:
        resp = await self._client.get(f"/applications/{self._app_id}/devices/{device_id}")
        return self._handle(resp)

    async def get_device_data(self, device_id: str, limit: int = 100, attributes: list[str] | None = None) -> Any:
        params: dict[str, Any] = {"limit": limit}
        if attributes:
            params["attributes"] = ",".join(attributes)
        resp = await self._client.get(f"/applications/{self._app_id}/devices/{device_id}/data", params=params)
        return self._handle(resp)

    async def send_device_command(self, device_id: str, command_name: str, payload: dict | None = None) -> Any:
        body = {"name": command_name}
        if payload is not None:
            body["payload"] = payload
        resp = await self._client.post(f"/applications/{self._app_id}/devices/{device_id}/command", json=body)
        return self._handle(resp)

    async def get_application(self) -> Any:
        resp = await self._client.get(f"/applications/{self._app_id}")
        return self._handle(resp)

    async def list_experiences(self, limit: int = 50) -> Any:
        resp = await self._client.get(f"/applications/{self._app_id}/experience/views", params={"limit": limit})
        return self._handle(resp)

    async def list_dashboards(self, limit: int = 50) -> Any:
        resp = await self._client.get("/dashboards", params={"limit": limit})
        return self._handle(resp)

    async def list_data_tables(self, limit: int = 50) -> Any:
        resp = await self._client.get(f"/applications/{self._app_id}/data-tables", params={"limit": limit})
        return self._handle(resp)
