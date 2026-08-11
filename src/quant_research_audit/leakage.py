"""Simple feature/target look-ahead checks."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from .report import AuditReport, Finding


def detect_lookahead_rows(
    rows: list[dict[str, str]],
    feature_time_column: str = "feature_time",
    decision_time_column: str = "decision_time",
    target_time_column: str = "target_time",
) -> AuditReport:
    """Flag features unavailable at decision time and targets not strictly later."""
    findings: list[Finding] = []
    required = (feature_time_column, decision_time_column, target_time_column)
    for number, row in enumerate(rows, start=2):
        try:
            values = []
            for column in required:
                raw = row.get(column, "").strip().replace("Z", "+00:00")
                if not raw:
                    raise ValueError(f"missing {column}")
                value = datetime.fromisoformat(raw)
                if value.tzinfo is None:
                    raise ValueError(f"{column} requires timezone offset")
                values.append(value)
            feature_time, decision_time, target_time = values
        except ValueError as exc:
            findings.append(Finding(code="invalid_timestamp", message=str(exc), row=number))
            continue
        if feature_time > decision_time:
            findings.append(
                Finding(
                    code="future_feature",
                    message="feature_time is later than decision_time",
                    row=number,
                )
            )
        if target_time <= decision_time:
            findings.append(
                Finding(
                    code="invalid_target_horizon",
                    message="target_time must be later than decision_time",
                    row=number,
                )
            )
    return AuditReport(
        check="lookahead_leakage",
        passed=not findings,
        findings=findings,
        metadata={"rows_checked": len(rows)},
    )


def detect_lookahead_csv(path: str | Path, **columns: str) -> AuditReport:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return detect_lookahead_rows(list(csv.DictReader(handle)), **columns)
