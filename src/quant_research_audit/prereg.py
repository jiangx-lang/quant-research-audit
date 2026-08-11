"""Experiment preregistration schema and validation."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, ValidationError, field_validator

from .report import AuditReport, Finding


class Preregistration(BaseModel):
    """Minimum information fixed before running a research experiment."""

    title: str = Field(min_length=3)
    hypothesis: str = Field(min_length=10)
    registered_at: datetime
    dataset: str = Field(min_length=1)
    sample_start: datetime
    sample_end: datetime
    outcome: str = Field(min_length=1)
    method: str = Field(min_length=3)
    exclusion_rules: list[str]
    significance_level: float = Field(gt=0, lt=1)

    @field_validator("sample_end")
    @classmethod
    def sample_end_after_start(cls, value: datetime, info: object) -> datetime:
        data = getattr(info, "data", {})
        start = data.get("sample_start")
        if start is not None and value <= start:
            raise ValueError("sample_end must be later than sample_start")
        return value


def load_preregistration(path: str | Path) -> dict[str, object]:
    source = Path(path)
    text = source.read_text(encoding="utf-8")
    data = json.loads(text) if source.suffix.lower() == ".json" else yaml.safe_load(text)
    if not isinstance(data, dict):
        raise ValueError("preregistration document must be a mapping")
    return data


def validate_preregistration(path: str | Path) -> AuditReport:
    findings: list[Finding] = []
    try:
        model = Preregistration.model_validate(load_preregistration(path))
    except ValidationError as exc:
        for error in exc.errors(include_url=False):
            findings.append(
                Finding(
                    code="schema_error",
                    message=error["msg"],
                    details={"field": ".".join(str(item) for item in error["loc"])},
                )
            )
    except (OSError, ValueError, json.JSONDecodeError, yaml.YAMLError) as exc:
        findings.append(Finding(code="invalid_document", message=str(exc)))
    else:
        return AuditReport(
            check="preregistration_schema",
            passed=True,
            metadata={"title": model.title},
        )
    return AuditReport(check="preregistration_schema", passed=False, findings=findings)
