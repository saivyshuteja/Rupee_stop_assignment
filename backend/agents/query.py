from backend.schemas import QueryResponse, PortfolioAnalysisResponse


def answer_query(analysis: PortfolioAnalysisResponse, question: str) -> QueryResponse:
    q = question.lower()
    selected = analysis.insights
    if "risk" in q or "risky" in q:
        selected = [item for item in selected if item.category in {"concentration", "suitability", "risk"}]
    elif "overlap" in q:
        selected = [item for item in selected if item.category == "overlap"]
    elif "allocation" in q or "equity" in q or "debt" in q:
        summary = analysis.portfolio_summary
        return QueryResponse(answer=f"The portfolio has an estimated equity allocation of {summary['equity_allocation']}% and debt allocation of {summary['debt_allocation']}%.", evidence=[], limitations=["Allocation is inferred from the supplied scheme categories."])
    if not selected:
        return QueryResponse(answer="I do not have verified evidence in this analysis to answer that question.", evidence=[], limitations=["Ask about the analysed portfolio's concentration, overlap, allocation, or suitability."])
    statements = [item.finding for item in selected[:2]]
    evidence = [evidence for item in selected[:2] for evidence in item.evidence]
    return QueryResponse(answer=" ".join(statements), evidence=evidence, limitations=[limitation for item in selected[:2] for limitation in item.limitations])
