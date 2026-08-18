from __future__ import annotations

from datetime import datetime
from typing import Protocol
import httpx


class MutualFundDataProvider(Protocol):
    def search(self, query: str) -> list[dict]: ...


class MfApiProvider:
    """Small, defensive adapter for mfapi.in. It never affects core calculations."""
    base_url = "https://api.mfapi.in/mf/search"

    def search(self, query: str) -> list[dict]:
        try:
            response = httpx.get(self.base_url, params={"q": query}, timeout=4.0)
            response.raise_for_status()
            data = response.json()
            return [{"scheme_id": str(item.get("schemeCode", "")), "scheme_name": item.get("schemeName", ""),
                     "source": "mfapi.in", "retrieved_at": datetime.utcnow().isoformat() + "Z"} for item in data[:10]]
        except (httpx.HTTPError, ValueError, TypeError):
            return []
