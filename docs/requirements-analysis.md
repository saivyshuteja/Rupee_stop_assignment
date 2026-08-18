# Requirements Analysis

Derived from the official assignment PDF (`Ai Engineer Assignment`). This is Phase 1 of the build process — everything below must be traceable to a component in `architecture.md`.

## A. Mandatory functionality

| # | Requirement (from PDF) | Component |
|---|---|---|
| 1 | Investor profile input | `schemas/investor.py`, `POST /api/portfolio/analyze` |
| 2 | Mutual fund portfolio input (JSON/CSV/API) | `api/routes/portfolio.py`, `services/ingestion.py` |
| 3 | Asset allocation analysis | `analytics/allocation.py` |
| 4 | Scheme/category diversification | `analytics/diversification.py` |
| 5 | Concentration risk | `analytics/concentration.py` |
| 6 | Fund or category overlap | `analytics/overlap.py` |
| 7 | Risk characteristics | `analytics/risk.py` |
| 8 | Fund-level characteristics | `services/fund_data.py`, canonical `Fund` model |
| 9 | Historical performance | `analytics/performance.py` |
| 10 | Suitability relative to investor profile | `analytics/suitability.py` |
| 11 | Portfolio-level patterns/anomalies | `analytics/anomaly.py` |
| 12 | Personalized, prioritized insights (not raw summary) | `analytics/scoring.py`, `agents/insight_engine.py` |
| 13 | Evidence for important claims | evidence store + `validate_claims` node |
| 14 | Structured/machine-readable output | Pydantic `Insight` / `PortfolioAnalysisResponse` |
| 15 | Missing/inconsistent/insufficient data handling | `validators/`, per-metric `status` fields |
| 16 | Protection against unsupported claims/hallucination | evidence gate, `validate_claims` |

## B. Engineering expectations

| # | Expectation | Component |
|---|---|---|
| 1 | Reliability under edge cases | reliability matrix, §7 of `architecture.md` |
| 2 | Deterministic calculations | `analytics/` package, zero LLM calls |
| 3 | LLM reasoning where it adds value | `agents/insight_engine.py`, narrative generation only |
| 4 | Tool calling | query agent tool list |
| 5 | Agentic workflow | LangGraph analysis graph + query agent |
| 6 | RAG where appropriate | `rag/` — factsheet & scheme-definition retrieval only |
| 7 | APIs / external data sources | `MutualFundDataProvider` adapters |
| 8 | Database/vector store where useful | SQLite/Postgres for structured data; Chroma/FAISS only for factsheet text |
| 9 | Validation | Pydantic schemas at every boundary |
| 10 | Fallbacks | secondary data provider, template narrative fallback |
| 11 | Hallucination prevention | evidence-gate architecture |
| 12 | Security (prompt injection from retrieved content) | untrusted-context handling in `rag/` |
| 13 | Testability | `analytics/` pure functions, `pytest` suite |
| 14 | Observability | structured logging (§10 below) |

## C. Deliverables checklist (assignment §Deliverables)

- [x] `README.md` — problem, solution, architecture, decisions, install/run instructions
- [x] `docs/architecture.md` — orchestration diagram + component interaction
- [x] `docs/data-sources.md` — sources selected, why, limitations/assumptions
- [x] `docs/technical-decisions.md` — trade-offs per major technology choice
- [ ] Evaluation & reliability report — populated once `evaluation/` runs against real code
- [ ] Sample outputs — populated once analytics modules produce real JSON
- [ ] Working prototype — not yet built; this package is the pre-build blueprint

## D. Explicit non-goals (from PDF "Constraints" + "Do not overengineer")

- No polished frontend required — CLI/notebook/API is acceptable.
- No requirement to use every listed technology — judged on reasoning, not tech count.
- No investment-product completeness — this is a research/insight prototype, not a broker.
- No direct buy/sell recommendations — observations and implications only.

## E. Assumptions (stated per assignment instruction "state them clearly")

1. Portfolio input is user-supplied (JSON/CSV), not auto-fetched from a CAS/RTA feed.
2. NAV and scheme metadata come from AMFI-derived sources (`mfapi.in`, `mftool`); both ultimately trace to AMFI as the source of record.
3. Stock-level holdings/sector-allocation data is not available through a free structured API in the assignment timeframe — overlap analysis is demonstrated on clearly labeled `DEMO DATA` alongside real NAV/category data where available.
4. "Risk-free rate" for Sharpe ratio, when used, will be a documented static assumption (e.g. current 91-day T-bill yield), not fetched live, unless a reliable free source is found.
5. Currency is INR throughout; no multi-currency handling.
6. A single investor/session model is assumed for the prototype — no multi-tenant auth.

## F. Risk list

| Risk | Mitigation |
|---|---|
| `mfapi.in` is an unofficial third-party wrapper, could go down or drift from AMFI | secondary `mftool` provider; treat NAV values as needing cross-check, not blind trust |
| No free holdings-level data → overlap engine can't run on 100% real data | label synthetic data explicitly, document as a known limitation, do not present as real |
| LLM cost/latency for every request | cache LLM narrative per (finding-hash, investor-profile-hash); only regenerate when evidence changes |
| Over-engineering (per PDF's explicit warning) | one LangGraph graph + one query agent, no multi-agent swarm, no RAG for numbers |
