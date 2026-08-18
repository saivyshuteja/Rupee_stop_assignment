from backend.schemas import PortfolioAnalysisResponse


def evidence_coverage(response: PortfolioAnalysisResponse) -> float:
    """Share of surfaced insights that carry at least one evidence record."""
    if not response.insights:
        return 1.0
    return sum(bool(item.evidence) for item in response.insights) / len(response.insights)
