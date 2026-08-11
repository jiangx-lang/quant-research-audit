"""SHA256 research artifact manifest verification."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from .report import AuditReport, Finding


class ManifestEntry(BaseModel):
    path: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


class Manifest(BaseModel):
    version: int = Field(ge=1)
    files: list[ManifestEntry]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_manifest(path: str | Path) -> AuditReport:
    manifest_path = Path(path).resolve()
    findings: list[Finding] = []
    try:
        manifest = Manifest.model_validate_json(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValidationError, json.JSONDecodeError) as exc:
        return AuditReport(
            check="sha256_manifest",
            passed=False,
            findings=[Finding(code="invalid_manifest", message=str(exc))],
        )
    root = manifest_path.parent.resolve()
    for entry in manifest.files:
        candidate = (root / entry.path).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            findings.append(
                Finding(
                    code="unsafe_path", message=f"Path escapes manifest directory: {entry.path}"
                )
            )
            continue
        if not candidate.is_file():
            findings.append(Finding(code="missing_file", message=f"Missing file: {entry.path}"))
        elif (actual := sha256_file(candidate)) != entry.sha256:
            findings.append(
                Finding(
                    code="hash_mismatch",
                    message=f"SHA256 mismatch: {entry.path}",
                    details={"expected": entry.sha256, "actual": actual},
                )
            )
    return AuditReport(
        check="sha256_manifest",
        passed=not findings,
        findings=findings,
        metadata={"files_checked": len(manifest.files)},
    )
