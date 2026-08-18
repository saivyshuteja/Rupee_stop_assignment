from evaluation.evaluator import run


def test_labelled_evaluation_cases():
    report = run()
    assert report["passed"] == report["total"]


def test_diversified_case_has_no_high_severity_finding():
    diversified = next(item for item in run()["results"] if item["name"] == "diversified")
    assert diversified["high_severity"] == []
