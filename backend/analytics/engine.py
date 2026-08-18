from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
from math import sqrt

from backend.schemas import Evidence, Insight, PortfolioRequest

EQUITY_MARKERS = ("equity", "small cap", "mid cap", "large cap", "flexi", "multi cap", "elss", "index", "contra", "value", "focused")
DEBT_MARKERS = ("debt", "bond", "liquid", "money market", "gilt", "corporate", "short duration", "overnight")
DEMO_HOLDINGS = {
    "hdfc": {"HDFC Bank": 11, "ICICI Bank": 9, "Reliance Industries": 8, "Infosys": 6},
    "sbi": {"HDFC Bank": 10, "ICICI Bank": 8, "Reliance Industries": 7, "Larsen & Toubro": 5},
    "axis": {"HDFC Bank": 9, "ICICI Bank": 8, "Bharti Airtel": 6, "Infosys": 5},
    "icici": {"HDFC Bank": 8, "ICICI Bank": 9, "Reliance Industries": 7, "Bharti Airtel": 5},
}


def asset_type(category: str | None) -> str:
    text = (category or "").lower()
    if any(marker in text for marker in DEBT_MARKERS): return "debt"
    if "hybrid" in text or "balanced" in text: return "hybrid"
    if any(marker in text for marker in EQUITY_MARKERS): return "equity"
    return "unknown"


def demo_holdings(name: str) -> dict[str, float] | None:
    text = name.lower()
    for provider, holdings in DEMO_HOLDINGS.items():
        if provider in text: return holdings
    return None


def _severity(value: float, medium: float, high: float) -> str:
    return "high" if value >= high else "medium" if value >= medium else "low"


def _insight(title: str, category: str, severity: str, finding: str, why: str, metrics: dict, evidence: Evidence, actionability: str, investor_context: str = "Portfolio-level analysis", limitations: list[str] | None = None) -> Insight:
    return Insight(title=title, category=category, severity=severity, finding=finding, why_it_matters=why,
                   evidence=[evidence], metrics=metrics, investor_context=investor_context,
                   confidence=evidence.confidence, actionability=actionability, limitations=limitations or [], priority=1)


def analyze_portfolio(request: PortfolioRequest) -> tuple[dict, list[Insight], list[str], list[str]]:
    holdings = request.holdings
    total = sum(h.current_value for h in holdings)
    invested = sum(h.investment_amount for h in holdings)
    weights = [h.current_value / total * 100 for h in holdings]
    asset_alloc = defaultdict(float)
    for holding, weight in zip(holdings, weights): asset_alloc[asset_type(holding.category)] += weight
    categories = Counter((h.category or "Unclassified").strip() for h in holdings)
    amcs = Counter((h.amc or h.scheme_name.split()[0]).strip() for h in holdings)
    hhi = sum(weight ** 2 for weight in weights)
    top = max(weights)
    insights: list[Insight] = []
    issues: list[str] = []
    now = date.today()

    concentration_severity = "high" if top > 40 or hhi > 2500 else "medium" if top >= 25 or hhi >= 1500 else "low"
    if concentration_severity != "low":
        largest = holdings[weights.index(top)]
        evidence = Evidence(fact=f"{largest.scheme_name} represents {top:.1f}% of the portfolio; HHI is {hhi:.0f}.", source="User-supplied portfolio", confidence=1, calculated_by="concentration")
        insights.append(_insight("Portfolio concentration", "concentration", concentration_severity,
            f"{largest.scheme_name} is the largest position at {top:.1f}%.", "A large single position can make results depend heavily on one scheme's outcome.",
            {"largest_fund_weight_pct": round(top, 2), "hhi": round(hhi, 2)}, evidence, "Review whether this position size matches your diversification preference."))

    if len(holdings) < 3 or len(categories) < 2:
        evidence = Evidence(fact=f"Portfolio has {len(holdings)} schemes across {len(categories)} categories.", source="User-supplied portfolio", confidence=1, calculated_by="diversification")
        insights.append(_insight("Limited diversification", "diversification", "medium", "The portfolio has limited scheme or category breadth.", "Fewer distinct exposures can make portfolio outcomes less resilient to a single market segment.", {"fund_count": len(holdings), "category_count": len(categories)}, evidence, "Consider whether the existing mix provides the intended spread of exposures."))

    pair_overlaps = []
    for (i, first), (j, second) in combinations(enumerate(holdings), 2):
        first_h, second_h = demo_holdings(first.scheme_name), demo_holdings(second.scheme_name)
        if first_h and second_h:
            overlap = sum(min(first_h.get(stock, 0), second_h.get(stock, 0)) for stock in set(first_h) | set(second_h))
            pair_overlaps.append((overlap, first.scheme_name, second.scheme_name))
    if pair_overlaps:
        overlap, first, second = max(pair_overlaps)
        if overlap >= 20:
            evidence = Evidence(fact=f"Demo holdings overlap between {first} and {second} is {overlap:.1f}%.", source="DEMO DATA", source_identifier="synthetic holdings mapping", confidence=.65, calculated_by="overlap")
            insights.append(_insight("Potential fund overlap", "overlap", _severity(overlap, 20, 35), f"{first} and {second} share an estimated {overlap:.1f}% of top holdings.", "Funds with similar underlying holdings may provide less diversification than their scheme count suggests.", {"overlap_pct": overlap}, evidence, "Treat this as a demonstration signal; verify against current AMC factsheets.", limitations=["Holdings are labeled DEMO DATA, not live AMC factsheet data."]))
    else:
        issues.append("Holdings-level overlap unavailable: no matching demo holdings for supplied schemes.")

    investor = request.investor
    equity = asset_alloc["equity"] + asset_alloc["hybrid"] * .5
    absolute_return = (total - invested) / invested * 100 if invested else 0
    # This is a transparent portfolio-composition proxy, not a volatility estimate.
    risk_band = "high" if equity >= 75 else "moderate" if equity >= 40 else "low"
    risk_evidence = Evidence(fact=f"Estimated equity exposure is {equity:.1f}%, which maps to a {risk_band} composition-risk band.", source="User-supplied portfolio categories", confidence=.8, calculated_by="risk")
    insights.append(_insight("Portfolio risk characteristics", "risk", "high" if risk_band == "high" else "medium" if risk_band == "moderate" else "low", f"The portfolio's composition is assessed as {risk_band} risk based on {equity:.1f}% estimated equity exposure.", "Equity-heavy portfolios can have larger short-term movements; this is a composition proxy rather than a forecast of future volatility.", {"estimated_equity_pct": round(equity, 2), "composition_risk_band": risk_band}, risk_evidence, "Use this as one input when considering whether the portfolio fits your capacity for short-term fluctuations.", limitations=["No historical NAV series was supplied, so volatility, drawdown, and Sharpe ratio are unavailable."]))
    if invested:
        performance_evidence = Evidence(fact=f"Current value is INR {total:.2f} against invested amount INR {invested:.2f}, an absolute return of {absolute_return:.2f}%.", source="User-supplied portfolio", confidence=1, calculated_by="performance")
        insights.append(_insight("Reported portfolio performance", "performance", "low", f"The portfolio's reported absolute return is {absolute_return:.1f}%.", "Absolute return is useful context, but does not show whether performance was achieved over a suitable time period or versus a benchmark.", {"absolute_return_pct": round(absolute_return, 2), "total_invested": round(invested, 2), "current_value": round(total, 2)}, performance_evidence, "Review this alongside your investment horizon and any applicable benchmark.", limitations=["CAGR, benchmark comparison, and historical NAV-based risk metrics require dated NAV history."]))
    if investor and investor.risk_tolerance:
        mismatch = (investor.risk_tolerance == "low" and equity > 60) or (investor.risk_tolerance == "moderate" and equity > 85)
        short_horizon = investor.investment_horizon_years is not None and investor.investment_horizon_years < 3 and equity > 60
        if mismatch or short_horizon:
            reason = "stated low risk tolerance" if mismatch else "investment horizon below three years"
            evidence = Evidence(fact=f"Estimated equity exposure is {equity:.1f}% with {reason}.", source="User profile and portfolio", confidence=.9, calculated_by="suitability")
            insights.append(_insight("Risk-profile mismatch", "suitability", "high" if investor.risk_tolerance == "low" else "medium", f"The estimated equity exposure is {equity:.1f}% relative to your {reason}.", "Higher equity exposure can have larger short-term value swings, which may not align with the stated profile.", {"estimated_equity_pct": round(equity, 2)}, evidence, "This may warrant review in the context of your goals; it is not a buy or sell recommendation.", "Personalized using the provided investor profile."))
    else:
        issues.append("Personalization limited: investor risk tolerance was not supplied.")

    unknown_categories = [h.scheme_name for h in holdings if asset_type(h.category) == "unknown"]
    if unknown_categories:
        issues.append(f"Allocation classification unavailable for: {', '.join(unknown_categories)}.")
    issues.append("Fund-level metadata (AUM, expense ratio, manager, and benchmark) is unavailable without an AMC factsheet source.")

    seen = Counter(h.scheme_name.strip().lower() for h in holdings)
    duplicates = [name for name, count in seen.items() if count > 1]
    stale = [h.scheme_name for h in holdings if h.purchase_date and h.purchase_date > now]
    if duplicates or stale:
        text = (f"Duplicate scheme entries: {', '.join(duplicates)}. " if duplicates else "") + (f"Future purchase dates: {', '.join(stale)}." if stale else "")
        evidence = Evidence(fact=text, source="User-supplied portfolio", confidence=1, calculated_by="anomaly")
        insights.append(_insight("Input data needs review", "anomaly", "medium", text, "Input anomalies can distort weights and the conclusions based on them.", {"duplicate_count": len(duplicates), "future_date_count": len(stale)}, evidence, "Confirm the portfolio entries before relying on the analysis."))

    severity_weight = {"high": 3, "medium": 2, "low": 1}
    insights.sort(key=lambda item: (severity_weight[item.severity], item.confidence), reverse=True)
    for rank, item in enumerate(insights[:5], start=1): item.priority = rank
    quality = "partial" if issues else "complete"
    summary = {"total_invested": round(invested, 2), "current_value": round(total, 2), "fund_count": len(holdings), "equity_allocation": round(equity, 2), "debt_allocation": round(asset_alloc["debt"], 2), "absolute_return_pct": round(absolute_return, 2)}
    sources = ["User-supplied portfolio"] + (["DEMO DATA (synthetic holdings overlap)"] if pair_overlaps else [])
    return summary, insights[:5], issues, sources
