from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from uuid import uuid4

from backend.schemas import PortfolioAnalysisResponse, PortfolioRequest

DB_PATH = Path("data/app.db")


def _connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS analyses (id TEXT PRIMARY KEY, request_json TEXT NOT NULL, response_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return conn


def save(request: PortfolioRequest, response: PortfolioAnalysisResponse) -> str:
    portfolio_id = uuid4().hex
    with _connection() as conn:
        conn.execute("INSERT INTO analyses (id, request_json, response_json) VALUES (?, ?, ?)", (portfolio_id, request.model_dump_json(), response.model_dump_json()))
    return portfolio_id


def get(portfolio_id: str) -> PortfolioAnalysisResponse | None:
    with _connection() as conn:
        row = conn.execute("SELECT response_json FROM analyses WHERE id = ?", (portfolio_id,)).fetchone()
    return PortfolioAnalysisResponse.model_validate(json.loads(row[0])) if row else None
