from quant_research_audit.leakage import detect_lookahead_rows

BASE = {
    "feature_time": "2024-01-01T00:00:00Z",
    "decision_time": "2024-01-02T00:00:00Z",
    "target_time": "2024-01-03T00:00:00Z",
}


def test_valid_timing_passes():
    assert detect_lookahead_rows([BASE]).passed


def test_future_feature_is_leakage():
    report = detect_lookahead_rows([{**BASE, "feature_time": "2024-01-02T01:00:00Z"}])
    assert report.findings[0].code == "future_feature"


def test_target_at_decision_is_invalid():
    report = detect_lookahead_rows([{**BASE, "target_time": BASE["decision_time"]}])
    assert report.findings[0].code == "invalid_target_horizon"


def test_missing_feature_timestamp_is_reported():
    report = detect_lookahead_rows([{**BASE, "feature_time": ""}])
    assert not report.passed and "missing feature_time" in report.findings[0].message
