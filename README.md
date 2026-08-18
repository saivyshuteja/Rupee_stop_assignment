# RupeeStop Mutual Fund Portfolio Intelligence

Complete FastAPI web application for analysing a user-supplied Indian mutual-fund portfolio. It deliberately keeps financial calculations deterministic and attaches evidence to every insight. It is an analytical prototype, not financial advice.

## What it does

- Includes a browser dashboard at `http://127.0.0.1:8000`, JSON input and CSV uploads.
- Calculates allocation, HHI and single-fund concentration, diversification breadth, suitability signals, and input anomalies.
- Reports composition-based risk characteristics and absolute-return performance context, while explicitly marking historical-NAV metrics as unavailable when no NAV history is supplied.
- Demonstrates fund-overlap calculations using explicitly-labelled **DEMO DATA** only for known AMC names; it never presents those holdings as live data.
- Produces a small, ordered set of evidence-backed insights, persists each analysis locally, and provides evidence-bounded follow-up questions.
- Offers scheme-name search through mfapi.in when the network is available; external data never changes deterministic calculations.

## Run it

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation. To analyse the included example:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/portfolio/analyze -ContentType 'application/json' -InFile data/sample/concentrated_portfolio.json
```

For dashboard and CSV field instructions, see [docs/input-guide.md](docs/input-guide.md). A ready-to-upload CSV is available at `data/sample/portfolio_upload_template.csv`.

## Test

```powershell
py -m pytest -q
py -m evaluation.evaluator
```

## Important limitations

- Live NAV history and AMC factsheet parsing are intentionally not yet enabled. The input portfolio is sufficient for allocation and concentration analysis; live provider failures degrade safely.
- No LLM is required. `llm_status` is `unavailable` until a constrained narrative service is wired in; all current narrative is template-based from verified findings.
- The prototype makes no direct buy/sell recommendations.
- Live fact-sheet data (expense ratio, AUM, manager, benchmark, holdings) is intentionally not fabricated. The API records this as a data-quality limitation.
