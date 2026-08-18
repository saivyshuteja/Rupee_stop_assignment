# Data Sources

Researched independently, as required by the assignment ("you will not be provided with data sources"). Every source below was checked for reliability, accessibility, licensing, and limitations before being selected. Nothing here is fabricated — where a needed data type has no good free source, that is stated explicitly rather than papered over.

---

## 1. AMFI — Association of Mutual Funds in India (`amfiindia.com`)

- **What it is**: the official industry body; publishes the daily NAV file for every registered scheme in India.
- **Data collected**: scheme code, scheme name, ISIN (growth/dividend), NAV, NAV date, category (as encoded in the scheme-name grouping of the file).
- **Access**: plain-text daily dump at `https://www.amfiindia.com/spages/NAVAll.txt`; a historical-range endpoint also exists (`portal.amfiindia.com/DownloadNAVHistoryReport_Po.aspx`).
- **Why selected**: source of record — every other NAV API (including the two below) ultimately re-publishes this data.
- **Reliability**: high (official), but it's a raw text dump, not a REST/JSON API — no formal SLA, no versioning, format changes are the consumer's problem.
- **Update frequency**: daily (post market close, business days).
- **Limitations**: no holdings, sector allocation, expense ratio, AUM, or fund-manager data; text format requires custom parsing; no authentication but also no rate-limit guarantees or uptime commitment.
- **License/terms**: publicly published for market transparency; used here as a read-only reference source, no redistribution.

## 2. mfapi.in — free Indian Mutual Fund API

- **What it is**: a free, no-auth, community-run REST API (`api.mfapi.in`) that wraps AMFI's daily data into clean JSON.
- **Data collected**: scheme list + metadata (`GET /mf`), full historical NAV (`GET /mf/{scheme_code}`), latest NAV (`GET /mf/{scheme_code}/latest`), scheme search (`GET /mf/search`).
- **Why selected**: this is the primary programmatic source in the prototype — JSON responses, no API key, complete historical NAV per scheme, updated daily, low integration cost.
- **Reliability**: good for a free/community service, but it is an **unofficial third-party wrapper**, not AMFI-operated. Treated as *convenience access to official data*, not as an independently authoritative source — NAV values are cross-checked against AMFI's raw file when both are available, and any discrepancy is surfaced as a data-conflict rather than silently trusted.
- **Update frequency**: daily.
- **Limitations**: no formal uptime SLA; no holdings/sector/expense-ratio/AUM data; single point of failure if the maintainer's infra goes down (mitigated by fallback provider below).
- **Backup source**: `mftool` (below) and, if both are unavailable, direct AMFI `NAVAll.txt` parsing.

## 3. `mftool` (PyPI Python package)

- **What it is**: an open-source Python library that independently scrapes/wraps AMFI data (last-updated quote, historical NAV, scheme-code validation, scheme list).
- **Why selected**: acts as a **fallback provider** implementing the same `MutualFundDataProvider` interface as `mfapi.in` — if the primary API is down, the analytics layer doesn't need to know the difference.
- **Reliability**: no external dependencies (pure stdlib), actively maintained on GitHub, but accuracy is explicitly documented by the maintainers as "only as correct as provided on amfiindia.com" — i.e., same underlying source as #1 and #2, so it does not add independent ground truth, only redundancy.
- **Limitations**: same core gap as `mfapi.in` — no holdings/sector/expense-ratio/AUM.

## 4. AMC scheme factsheets (PDF, per fund house, monthly)

- **What it is**: every AMC (HDFC, SBI, ICICI Prudential, Axis, etc.) publishes a monthly factsheet PDF per scheme containing top holdings, sector allocation, expense ratio, AUM, fund manager, and benchmark.
- **Why this matters**: this is the *only* source for the stock-level holdings data the assignment's overlap-analysis feature needs.
- **Why NOT fully integrated in the prototype**: no free, structured, machine-readable API exists for this data across AMCs. It's locked in monthly PDFs with inconsistent layouts per AMC — reliable parsing would need a dedicated PDF-extraction pipeline per AMC template, which is out of scope for a reliable prototype in the assignment timeframe.
- **Decision**: documented as a genuine data-availability limitation rather than worked around by scraping unreliable third-party aggregators. The overlap-analysis engine is demonstrated using clearly labeled **synthetic/demo holdings data** (`DEMO DATA`) that mirrors realistic factsheet structure, so the *algorithm* is real and tested even though the *specific numbers* for arbitrary user-supplied schemes are not guaranteed live.
- **Future improvement**: a scheduled factsheet-PDF ingestion job per AMC (see `README.md §Future Improvements`).

## 5. Sources considered and rejected

| Source | Why rejected |
|---|---|
| Random third-party "mutual fund data" scraper sites | No documented reliability/update cadence; terms of use unclear; would violate the assignment's explicit instruction not to "blindly scrape random websites." |
| Paid data vendors (e.g. full RTA/BSE StarMF integration) | Requires commercial agreements/KYC, not accessible for a prototype/assignment context. |
| RapidAPI third-party NAV wrappers | Same underlying AMFI data as `mfapi.in`/`mftool` with less transparency about maintenance and no clear advantage; redundant. |

## 6. Summary table

| Data type | Primary source | Backup | Status |
|---|---|---|---|
| Scheme list / metadata | mfapi.in | mftool | Available, free, daily |
| NAV (current + historical) | mfapi.in | mftool → AMFI raw file | Available, free, daily |
| Category (broad) | Derived from scheme name / mfapi.in metadata | — | Available, requires normalization |
| Expense ratio, AUM, fund manager, benchmark | AMC factsheet PDF | — | **Not available via free API** — documented limitation |
| Holdings (stock-level) | AMC factsheet PDF | — | **Not available via free API** — demo data used, clearly labeled |
| Sector allocation | AMC factsheet PDF | — | **Not available via free API** — demo data used, clearly labeled |

Every synthetic value used in place of unavailable real data is tagged `"data_source": "DEMO DATA"` in the canonical `Fund` model and surfaced in the `data_quality` block of every API response — never presented as live market data.
