"""Point-in-time timestamp consistency checks."""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from .report import AuditReport, Finding


def _parse_timestamp(value: str) -> datetime:
    normalized = value.strip().replace("Z", "+00:00")
    return datetime.fromisoformat(normalized)


def validate_pit_rows(
    rows: list[dict[str, str]],
    event_column: str = "event_time",
    available_column: str = "available_time",
    observation_column: str = "observation_time",
) -> AuditReport:
    """Validate that data existed by observation time and not before its event."""
    findings: list[Finding] = []
    required = {event_column, available_column, observation_column}
    for number, row in enumerate(rows, start=2):
        missing = sorted(column for column in required if not row.get(column, "").strip())
        if missing:
            findings.append(
                Finding(
                    code="missing_timestamp",
                    message=f"Missing required timestamp(s): {', '.join(missing)}",
                    row=number,
                )
            )
            continue
        try:
            event = _parse_timestamp(row[event_column])
            available = _parse_timestamp(row[available_column])
            observation = _parse_timestamp(row[observation_column])
            if event.tzinfo is None or available.tzinfo is None or observation.tzinfo is None:
                raise ValueError("timezone offset is required")
        except ValueError as exc:
            findings.append(Finding(code="invalid_timestamp", message=str(exc), row=number))
            continue
        if available < event:
            findings.append(
                Finding(
                    code="available_before_event",
                    message="available_time precedes event_time",
                    row=number,
                )
            )
        if observation < available:
            findings.append(
                Finding(
                    code="not_point_in_time",
                    message="observation_time precedes available_time",
                    row=number,
                )
            )
    return AuditReport(
        check="pit_timestamp_consistency",
        passed=not findings,
        findings=findings,
        metadata={"rows_checked": len(rows)},
    )


def validate_pit_csv(path: str | Path, **columns: str) -> AuditReport:
    """Load a CSV and run point-in-time validation."""
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return validate_pit_rows(list(csv.DictReader(handle)), **columns)
