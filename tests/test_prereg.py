import yaml

from quant_research_audit.prereg import validate_preregistration

VALID = {
    "title": "Fixed public experiment",
    "hypothesis": "A prespecified association is different from zero.",
    "registered_at": "2024-01-01T00:00:00Z",
    "dataset": "synthetic-v1",
    "sample_start": "2020-01-01T00:00:00Z",
    "sample_end": "2023-01-01T00:00:00Z",
    "outcome": "next_value",
    "method": "fixed linear model",
    "exclusion_rules": [],
    "significance_level": 0.05,
}


def save(tmp_path, data):
    path = tmp_path / "prereg.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_valid_preregistration(tmp_path):
    report = validate_preregistration(save(tmp_path, VALID))
    assert report.passed and report.metadata["title"] == VALID["title"]


def test_missing_hypothesis_fails(tmp_path):
    data = {key: value for key, value in VALID.items() if key != "hypothesis"}
    report = validate_preregistration(save(tmp_path, data))
    assert any(item.details.get("field") == "hypothesis" for item in report.findings)


def test_invalid_significance_level_fails(tmp_path):
    report = validate_preregistration(save(tmp_path, {**VALID, "significance_level": 1.0}))
    assert not report.passed


def test_reversed_sample_fails(tmp_path):
    report = validate_preregistration(
        save(tmp_path, {**VALID, "sample_end": "2019-01-01T00:00:00Z"})
    )
    assert "sample_end" in report.findings[0].details["field"]


def test_non_mapping_document_fails(tmp_path):
    path = tmp_path / "prereg.yaml"
    path.write_text("- one\n- two\n", encoding="utf-8")
    assert validate_preregistration(path).findings[0].code == "invalid_document"
