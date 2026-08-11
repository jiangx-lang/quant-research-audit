import json

from typer.testing import CliRunner

from quant_research_audit.cli import app

runner = CliRunner()


def test_cli_help_lists_commands():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "pit-check" in result.stdout and "manifest-verify" in result.stdout


def test_pit_cli_outputs_json(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(
        "event_time,available_time,observation_time\n"
        "2024-01-01T00:00:00Z,2024-01-02T00:00:00Z,2024-01-03T00:00:00Z\n",
        encoding="utf-8",
    )
    result = runner.invoke(app, ["pit-check", str(path)])
    assert result.exit_code == 0
    assert json.loads(result.stdout)["passed"] is True


def test_pit_cli_failure_exit_code(tmp_path):
    path = tmp_path / "data.csv"
    path.write_text(
        "event_time,available_time,observation_time\n"
        "2024-01-01T00:00:00Z,2024-01-03T00:00:00Z,2024-01-02T00:00:00Z\n",
        encoding="utf-8",
    )
    result = runner.invoke(app, ["pit-check", str(path)])
    assert result.exit_code == 1
    assert json.loads(result.stdout)["findings"][0]["code"] == "not_point_in_time"


def test_fdr_cli(tmp_path):
    path = tmp_path / "p.csv"
    path.write_text("pvalue\n0.001\n0.8\n", encoding="utf-8")
    result = runner.invoke(app, ["fdr", "--pvalues", str(path), "--q", "0.1"])
    payload = json.loads(result.stdout)
    assert result.exit_code == 0 and payload["rejections"] == 1
