"""Run labelled synthetic portfolio cases without relying on external services."""
import json
from pathlib import Path
from backend.analytics import analyze_portfolio
from backend.schemas import PortfolioRequest


def run() -> dict:
    cases = json.loads((Path(__file__).parent / "test_cases.json").read_text())
    passed = 0
    results = []
    for case in cases:
        _, insights, _, _ = analyze_portfolio(PortfolioRequest.model_validate(case["portfolio"]))
        observed = {item.category for item in insights}
        expected = set(case["expected_categories"])
        high_categories = {item.category for item in insights if item.severity == "high"}
        no_high_ok = not case.get("no_high_severity") or not high_categories
        ok = expected.issubset(observed) and no_high_ok
        passed += ok
        results.append({"name": case["name"], "passed": ok, "expected": sorted(expected), "observed": sorted(observed), "high_severity": sorted(high_categories)})
    return {"total": len(cases), "passed": passed, "results": results}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
