"""Benjamini-Hochberg false discovery rate control."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FDRResult:
    index: int
    pvalue: float
    adjusted_pvalue: float
    rejected: bool


def benjamini_hochberg(pvalues: list[float], q: float = 0.05) -> list[FDRResult]:
    """Return BH adjusted p-values and rejection decisions in input order."""
    if not 0 < q < 1:
        raise ValueError("q must be strictly between 0 and 1")
    if any(not 0 <= value <= 1 for value in pvalues):
        raise ValueError("p-values must be between 0 and 1")
    count = len(pvalues)
    if count == 0:
        return []
    order = sorted(range(count), key=pvalues.__getitem__)
    cutoff_rank = 0
    for rank, index in enumerate(order, start=1):
        if pvalues[index] <= q * rank / count:
            cutoff_rank = rank
    adjusted = [1.0] * count
    running = 1.0
    for rank in range(count, 0, -1):
        index = order[rank - 1]
        running = min(running, pvalues[index] * count / rank)
        adjusted[index] = min(1.0, running)
    rejected_indices = set(order[:cutoff_rank])
    return [
        FDRResult(i, value, adjusted[i], i in rejected_indices) for i, value in enumerate(pvalues)
    ]


def read_pvalues_csv(path: str | Path, column: str = "pvalue") -> list[float]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or column not in reader.fieldnames:
            raise ValueError(f"missing p-value column: {column}")
        return [float(row[column]) for row in reader]
