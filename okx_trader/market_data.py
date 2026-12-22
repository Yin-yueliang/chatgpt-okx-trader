"""Read-only OKX API v5 public market-data client (standard library only)."""
from __future__ import annotations

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class OKXAPIError(RuntimeError):
    """Raised when OKX returns an API or transport error."""


class OKXPublicClient:
    def __init__(self, base_url: str = "https://www.okx.com", timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _get(self, path: str, params: dict | None = None) -> list[dict]:
        query = "?" + urlencode(params) if params else ""
        request = Request(
            self.base_url + path + query,
            headers={"Accept": "application/json", "User-Agent": "chatgpt-okx-trader/0.1"},
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            raise OKXAPIError(f"OKX request failed: {exc}") from exc
        if payload.get("code") != "0":
            raise OKXAPIError(f"OKX API error {payload.get('code')}: {payload.get('msg')}")
        return payload.get("data", [])

    def instruments(self, inst_type: str = "SWAP", inst_id: str | None = None) -> list[dict]:
        params = {"instType": inst_type}
        if inst_id:
            params["instId"] = inst_id
        return self._get("/api/v5/public/instruments", params)

    def ticker(self, inst_id: str) -> dict:
        rows = self._get("/api/v5/market/ticker", {"instId": inst_id})
        if not rows:
            raise OKXAPIError(f"No ticker returned for {inst_id}")
        return rows[0]

    def candles(self, inst_id: str, bar: str = "1H", limit: int = 100) -> list[list[str]]:
        if not 1 <= limit <= 300:
            raise ValueError("limit must be between 1 and 300")
        return self._get("/api/v5/market/candles", {
            "instId": inst_id, "bar": bar, "limit": str(limit)
        })
