"""Command-line interface for quant-research-audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from .fdr import benjamini_hochberg, read_pvalues_csv
from .leakage import detect_lookahead_csv
from .manifest import verify_manifest
from .pit import validate_pit_csv
from .prereg import validate_preregistration
from .report import AuditReport

app = typer.Typer(help="Audit and governance tools for reproducible quantitative research.")
prereg_app = typer.Typer(help="Validate experiment preregistrations.")
app.add_typer(prereg_app, name="prereg")


def _emit(report: AuditReport, output: Path | None) -> None:
    rendered = report.to_json()
    if output:
        output.write_text(rendered + "\n", encoding="utf-8")
    typer.echo(rendered)
    if not report.passed:
        raise typer.Exit(code=1)


@app.command("pit-check")
def pit_check(
    path: Path, output: Annotated[Path | None, typer.Option("--output", "-o")] = None
) -> None:
    """Check event, availability, and observation timestamp consistency."""
    _emit(validate_pit_csv(path), output)


@app.command("leakage-check")
def leakage_check(
    path: Path, output: Annotated[Path | None, typer.Option("--output", "-o")] = None
) -> None:
    """Detect simple feature/decision/target look-ahead leakage."""
    _emit(detect_lookahead_csv(path), output)


@app.command("manifest-verify")
def manifest_verify(
    path: Path, output: Annotated[Path | None, typer.Option("--output", "-o")] = None
) -> None:
    """Verify files against a SHA256 manifest."""
    _emit(verify_manifest(path), output)


@prereg_app.command("validate")
def prereg_validate(
    path: Path, output: Annotated[Path | None, typer.Option("--output", "-o")] = None
) -> None:
    """Validate a YAML or JSON preregistration document."""
    _emit(validate_preregistration(path), output)


@app.command("fdr")
def fdr(
    pvalues: Annotated[Path, typer.Option("--pvalues")],
    q: Annotated[float, typer.Option(min=0.0, max=1.0)] = 0.05,
    column: Annotated[str, typer.Option("--column")] = "pvalue",
) -> None:
    """Apply Benjamini-Hochberg false discovery rate control."""
    try:
        results = benjamini_hochberg(read_pvalues_csv(pvalues, column), q)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    typer.echo(
        json.dumps(
            {
                "check": "benjamini_hochberg_fdr",
                "passed": True,
                "q": q,
                "hypotheses": len(results),
                "rejections": sum(result.rejected for result in results),
                "results": [result.__dict__ for result in results],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    app()
