# Technical Decisions

Each decision follows: **Problem → Choice → Alternative → Trade-off → Decision**, as requested by the assignment.

---

### Why FastAPI?
**Problem**: need a Python-native API layer with strong request/response validation and auto-generated docs.
**Choice**: FastAPI.
**Alternative**: Flask, Django REST Framework.
**Trade-off**: FastAPI has a smaller ecosystem than Django but native Pydantic integration matches the schema-validation-heavy design of this system exactly; Flask would need bolt-on validation libraries.
**Decision**: FastAPI — validation is central to hallucination prevention here, not an afterthought.

### Why Pydantic?
**Problem**: every boundary (API input, LLM output, provider response) needs strict schema enforcement.
**Choice**: Pydantic v2 models throughout (`InvestorProfile`, `Fund`, `Insight`, API response).
**Alternative**: manual dict validation, dataclasses + custom checks.
**Trade-off**: Pydantic adds a dependency and slight overhead per validation; manual validation is more error-prone and duplicated across the codebase.
**Decision**: Pydantic — it's the mechanism that lets an LLM response be *rejected* deterministically rather than trusted.

### Why LangGraph (for the analysis pipeline)?
**Problem**: the pipeline has explicit sequential + conditional stages (retry on invalid LLM JSON, fallback on provider failure) that need visible state, not a black-box chain.
**Choice**: LangGraph with one graph, ~10 named nodes (see `architecture.md §2`).
**Alternative**: a plain Python function pipeline; a full multi-agent framework (CrewAI, AutoGen).
**Trade-off**: a plain function pipeline is simpler and would work for the deterministic lane alone, but LangGraph's explicit node/state model makes the retry/fallback logic around the LLM step (and future extensibility, e.g. adding a human-review node) cleaner to reason about and test node-by-node. A full multi-agent framework was rejected as overkill — the assignment explicitly warns against unnecessary agents, and this system needs one linear graph, not autonomous multi-agent negotiation.
**Decision**: LangGraph, kept intentionally small (one graph for analysis, one lightweight tool-calling agent for free-text query).

### Why LangChain?
**Problem**: need consistent LLM-call abstraction (retries, structured-output parsing, tool-calling) without hand-rolling API plumbing.
**Choice**: LangChain primitives (chat model wrapper, output parsers) underneath the LangGraph nodes.
**Alternative**: raw Anthropic/OpenAI SDK calls.
**Trade-off**: LangChain adds an abstraction layer and occasional version churn; raw SDK calls are more transparent but mean re-implementing structured-output validation and retry logic by hand.
**Decision**: LangChain for the plumbing, but the *validation* itself is still hand-written Pydantic + evidence-gate logic, not delegated to a framework — the framework should not own correctness.

### Why an LLM at all?
**Problem**: raw metrics ("HHI=2840, top fund=46.2%") are not what an investor wants to read.
**Choice**: LLM used narrowly for (a) turning verified findings into personalized plain-language explanations, (b) qualitative trade-off framing, (c) free-text Q&A via tool-calling.
**Alternative**: pure template strings (`f"Your largest fund is {pct}% of your portfolio"`).
**Trade-off**: templates are 100% predictable and zero-cost but read robotically and can't adapt tone to investor context (goal, horizon, risk tolerance); LLM adds latency, cost, and a new failure mode.
**Decision**: LLM for narrative + Q&A, with a template fallback when the LLM is unavailable — best of both, and the system never depends on the LLM for anything numeric.

### Why deterministic analytics (not LLM-computed numbers)?
**Problem**: the assignment explicitly penalizes using AI where deterministic logic is more reliable, and financial numbers must be exactly reproducible.
**Choice**: Pandas/NumPy for every calculation with a known formula (allocation %, HHI, CAGR, overlap, drawdown).
**Alternative**: ask the LLM to "calculate" from the raw data.
**Trade-off**: none, really — LLMs are unreliable at exact arithmetic over structured data and provide no audit trail; code does.
**Decision**: 100% of numeric output traces to a named function in `analytics/`, testable independently of any model.

### Why RAG, and why only there?
**Problem**: fund factsheet text, category definitions, and investor-education content are unstructured and don't fit a numeric schema, but should still ground LLM explanations rather than being invented.
**Choice**: Chroma vector store over factsheet excerpts / scheme definitions, retrieved only to support the narrative-generation step.
**Alternative**: no RAG (LLM explains from parametric knowledge only); RAG over everything including portfolio numbers.
**Trade-off**: no-RAG risks the LLM inventing generic-sounding but wrong category descriptions; RAG-over-numbers would be actively wrong (vector similarity is not a reliable way to retrieve an exact percentage) and is explicitly the anti-pattern the assignment warns against.
**Decision**: RAG scoped strictly to unstructured explanatory text; every numeric claim still goes through the evidence gate regardless of what RAG returns.

### Why a vector database (Chroma/FAISS)?
**Problem**: small-scale semantic search over factsheet text and definitions.
**Choice**: Chroma (embedded, no separate server needed for a prototype).
**Alternative**: FAISS (faster at scale, more setup), Postgres `pgvector` (one less moving part if already on Postgres).
**Trade-off**: Chroma is simplest to run locally for a prototype; FAISS/`pgvector` would be considered if this moved to production scale with millions of factsheet chunks — not needed here.
**Decision**: Chroma for the prototype; documented as swappable via the same retriever interface.

### Why a relational database (SQLite/Postgres)?
**Problem**: portfolios, holdings, funds, analytics runs, and insights are all structured, relational data with clear foreign keys.
**Choice**: SQLite for local/prototype runs, Postgres-compatible schema for production (same SQLAlchemy models).
**Alternative**: storing everything in the vector store, or a NoSQL document store.
**Trade-off**: a document store would be more flexible for evolving schemas but loses relational integrity checks (e.g., a holding must reference a real portfolio) that matter for a financial system.
**Decision**: relational store for all structured data; vector store reserved for genuinely unstructured text only (per assignment's explicit instruction not to force everything into a vector DB).

### Why this insight-ranking strategy?
**Problem**: many findings can be generated; the assignment wants a *small, prioritized* set, not a dump of every metric.
**Choice**: `priority_score = severity_score × investor_relevance × evidence_strength × actionability`, all four sub-scores computed deterministically (0–1 scale), sorted descending, top 3–5 returned.
**Alternative**: let the LLM rank findings by "judgment."
**Trade-off**: LLM-based ranking is more flexible but non-reproducible (same input could rank differently across calls) and harder to unit-test; a deterministic formula is fully reproducible and can be evaluated against the labeled test cases in `evaluation/test_cases.json`.
**Decision**: deterministic scoring; the LLM may explain *why* something ranked highly, but never sets the number.

### Why this evaluation methodology?
**Problem**: need to show the system is tested and measured, not judged by cherry-picked examples.
**Choice**: labeled synthetic test-portfolio suite (`evaluation/test_cases.json`) with expected findings, run automatically through the full pipeline; metrics tracked: calculation correctness, schema validity rate, unsupported-claim rate, evidence coverage, tool-call correctness, failure-mode behavior, latency.
**Alternative**: manual spot-checking of a few example outputs.
**Trade-off**: building a labeled test set takes more upfront time than eyeballing outputs, but it's the only way to catch regressions and to honestly answer "how do you know it works," which the assignment asks for directly.
**Decision**: automated evaluation harness is a first-class deliverable, not an afterthought.

### Why React for the (optional) frontend?
**Problem**: assignment explicitly says a polished frontend is not required.
**Choice**: if built at all, a minimal React dashboard for demo purposes only.
**Alternative**: no frontend; CLI/notebook demo instead.
**Trade-off**: time spent on UI is time not spent on analytics/evaluation depth, which the assignment weights more heavily.
**Decision**: backend/API/CLI-first; React dashboard deprioritized behind analytics correctness and evaluation coverage.
