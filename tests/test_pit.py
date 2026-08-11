from quant_research_audit.pit import validate_pit_rows

BASE = {
    "event_time": "2024-01-01T00:00:00Z",
    "available_time": "2024-01-02T00:00:00Z",
    "observation_time": "2024-01-03T00:00:00Z",
}


def test_pit_valid_row_passes():
    report = validate_pit_rows([BASE])
    assert report.passed and report.metadata["rows_checked"] == 1


def test_pit_flags_unavailable_observation():
    report = validate_pit_rows([{**BASE, "observation_time": "2024-01-01T12:00:00Z"}])
    assert report.findings[0].code == "not_point_in_time"


def test_pit_flags_available_before_event():
    report = validate_pit_rows([{**BASE, "available_time": "2023-12-31T00:00:00Z"}])
    assert report.findings[0].code == "available_before_event"


def test_pit_requires_timezone():
    report = validate_pit_rows([{**BASE, "event_time": "2024-01-01T00:00:00"}])
    assert report.findings[0].code == "invalid_timestamp"


def test_pit_reports_missing_value_and_csv_row_number():
    report = validate_pit_rows([{**BASE, "event_time": ""}])
    assert report.findings[0].row == 2
    assert report.findings[0].code == "missing_timestamp"
