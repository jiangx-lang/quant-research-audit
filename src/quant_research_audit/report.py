"""Machine-readable audit report models."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class Finding(BaseModel):
    """One actionable audit observation."""

    code: str
    message: str
    severity: Literal["error", "warning", "info"] = "error"
    row: int | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class AuditReport(BaseModel):
    """Stable JSON envelope returned by every audit command."""

    check: str
    passed: bool
    findings: list[Finding] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    def to_json(self) -> str:
        return self.model_dump_json(indent=2)
