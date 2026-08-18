from __future__ import annotations

import csv
import io
from pathlib import Path
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.analytics import analyze_portfolio
from backend.agents.query import answer_query
from backend.schemas import PortfolioRequest, PortfolioHolding, PortfolioAnalysisResponse, QueryRequest, QueryResponse
from backend.services.fund_data import MfApiProvider
from backend.services.storage import get, save

app = FastAPI(title="RupeeStop Mutual Fund Intelligence", version="1.0.0", description="Evidence-backed portfolio analytics. Not financial advice.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
WEB_DIR = Path(__file__).parent / "web"
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/health")
def health(): return {"status": "ok"}


@app.get("/")
def dashboard(): return FileResponse(WEB_DIR / "index.html")


@app.post("/api/portfolio/analyze", response_model=PortfolioAnalysisResponse)
def analyze(request: PortfolioRequest):
    summary, insights, issues, sources = analyze_portfolio(request)
    response = PortfolioAnalysisResponse(portfolio_summary=summary, insights=insights, data_quality={"status": "partial" if issues else "complete", "issues": issues}, sources=sources, llm_status="unavailable")
    response.portfolio_id = save(request, response)
    return response


@app.post("/api/portfolio/analyze-csv", response_model=PortfolioAnalysisResponse)
async def analyze_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Upload a CSV file")
    try:
        rows = list(csv.DictReader(io.StringIO((await file.read()).decode("utf-8-sig"))))
        holdings = [PortfolioHolding(**{**row, "investment_amount": float(row["investment_amount"]), "current_value": float(row["current_value"])}) for row in rows]
        return analyze(PortfolioRequest(holdings=holdings))
    except (KeyError, ValueError) as exc:
        raise HTTPException(422, f"Invalid CSV: {exc}") from exc


@app.get("/api/funds/search")
def fund_search(q: str):
    if len(q.strip()) < 2:
        raise HTTPException(422, "Enter at least two characters")
    return {"results": MfApiProvider().search(q)}


@app.post("/api/query", response_model=QueryResponse)
def query(request: QueryRequest):
    analysis = get(request.portfolio_id)
    if not analysis:
        raise HTTPException(404, "Analysis not found. Analyse a portfolio first.")
    return answer_query(analysis, request.question)
