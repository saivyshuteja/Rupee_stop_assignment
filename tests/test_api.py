from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_concentrated_risk_mismatch_is_evidenced():
    payload = {"investor": {"risk_tolerance": "low", "investment_horizon_years": 2}, "holdings": [
        {"scheme_name": "HDFC Flexi Cap Fund", "category": "Equity - Flexi Cap", "investment_amount": 100000, "current_value": 150000},
        {"scheme_name": "SBI Bluechip Fund", "category": "Equity - Large Cap", "investment_amount": 10000, "current_value": 12000},
        {"scheme_name": "Axis Liquid Fund", "category": "Debt - Liquid", "investment_amount": 10000, "current_value": 10000},
    ]}
    response = client.post("/api/portfolio/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert any(i["category"] == "concentration" and i["severity"] == "high" for i in body["insights"])
    assert any(i["category"] == "suitability" for i in body["insights"])
    assert any(i["category"] == "risk" for i in body["insights"])
    assert any(i["category"] == "performance" for i in body["insights"])
    assert all(i["evidence"] for i in body["insights"])


def test_empty_portfolio_rejected():
    assert client.post("/api/portfolio/analyze", json={"holdings": []}).status_code == 422


def test_missing_category_is_explicitly_partial():
    response = client.post("/api/portfolio/analyze", json={"holdings": [{"scheme_name": "Unknown Fund", "investment_amount": 1, "current_value": 2}]})
    assert response.status_code == 200
    assert response.json()["data_quality"]["status"] == "partial"
    assert any("Allocation classification" in item for item in response.json()["data_quality"]["issues"])


def test_evidence_bounded_query():
    response = client.post("/api/portfolio/analyze", json={"holdings": [
        {"scheme_name": "HDFC Flexi Cap Fund", "category": "Equity - Flexi Cap", "investment_amount": 10, "current_value": 90},
        {"scheme_name": "SBI Liquid Fund", "category": "Debt - Liquid", "investment_amount": 10, "current_value": 10},
    ]}).json()
    question = client.post("/api/query", json={"portfolio_id": response["portfolio_id"], "question": "Why is my portfolio risky?"})
    assert question.status_code == 200
    assert question.json()["evidence"]
