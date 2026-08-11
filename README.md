# quant-research-audit

`quant-research-audit` (`qra`) is an open-source audit and governance toolkit for
reproducible quantitative research. It turns common research-integrity checks into
repeatable CLI commands and machine-readable reports.

The project addresses three recurring problems: point-in-time correctness and data
leakage, incomplete experiment preregistration, and weak lineage/reproducibility
evidence. It also includes Benjamini-Hochberg false discovery rate control for
multiple testing.

> This is **not a trading-strategy library** and provides **no investment advice**.
> The included datasets are small, synthetic public examples; no alpha, production
> strategy, or investment result is included.

## Features

- PIT validation: requires timezone-aware event, availability, and observation times.
- Look-ahead detection: flags features observed after a decision and invalid targets.
- Preregistration validation: checks a documented, versionable YAML/JSON schema.
- Lineage manifests: verifies artifact SHA256 hashes and rejects path traversal.
- Multiple testing: returns BH adjusted p-values and rejection decisions.
- JSON audit output: stable reports suitable for CI, archives, and downstream tooling.

## Install

Python 3.11 or newer is required.

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
```

## Quick start

All commands below run against files committed in `examples/`:

```bash
qra pit-check examples/sample_dataset.csv
qra leakage-check examples/leakage_dataset.csv
qra manifest-verify examples/manifest.json
qra prereg validate examples/preregistration.yaml
qra fdr --pvalues examples/pvalues.csv --q 0.10
qra --help
```

PIT, leakage, manifest, and preregistration commands exit with status `1` when a
check fails and print a JSON report. Use `--output report.json` to persist the same
report. The FDR command emits indexed results containing original p-values, adjusted
p-values, and rejection flags.

Expected PIT report (timestamps vary):

```json
{
  "check": "pit_timestamp_consistency",
  "passed": true,
  "findings": [],
  "metadata": {"rows_checked": 2}
}
```

## Input contracts

- `pit-check`: CSV columns `event_time`, `available_time`, `observation_time`.
- `leakage-check`: CSV columns `feature_time`, `decision_time`, `target_time`.
- `manifest-verify`: JSON with `version` and `files` entries containing a relative
  `path` and lowercase SHA256 value.
- `prereg validate`: YAML/JSON fields shown in the committed example.
- `fdr`: CSV column `pvalue` by default; select another with `--column`.

ISO 8601 timestamps must include `Z` or a UTC offset. Manifest paths are resolved
relative to the manifest and may not escape that directory.

## Development

```bash
pytest
ruff check .
ruff format --check .
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and the
[v0.1.0 roadmap](#v010-roadmap). The public API is intentionally small and all core
checks have unit and CLI coverage.

## v0.1.0 roadmap

- [x] PIT timestamp validator and simple leakage detector
- [x] Preregistration schema validation
- [x] SHA256 lineage manifest verification
- [x] Benjamini-Hochberg FDR
- [x] JSON reports, CLI, tests, and CI
- [ ] Collect public feedback on schemas and report stability
- [ ] Add documented extension points for custom checks
- [ ] Publish signed release artifacts and a schema-versioning policy

## Limitations

These checks detect explicit timestamp and lineage inconsistencies. They cannot prove
that a dataset is historically complete, that every transformation is unbiased, or
that a research conclusion is valid. Treat reports as auditable evidence within a
broader review process.

## License

MIT

