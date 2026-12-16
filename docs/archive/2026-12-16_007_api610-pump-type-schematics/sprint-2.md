# Sprint 2 — Original parametric construction schematics

## Goal

Deliver 18 distinguishable original configurations and BB1 mounting variants using bounded shared primitives; about eight hours. If full review cannot fit, request an approved sprint split.

## Files

Update `pump/pump_types.py`, canonical SVG/data/provenance under `pump/design/pump_types/`, `tests/test_pump_types.py`, `tests/test_pump_type_assets.py`, `tests/test_pump_type_semantics.py`; create project `construction-review.md`. Optional packaged renderer helper; packaging/CI only as required.

## Reuse

Shared resource loading and design tokens, reviewed classification contract, current JSON-safe catalog fields. Preserve existing measurement behavior until sprint 3. Existing package-data wildcards may cover new assets; verify.

## Work

- Independently devise shaft, impeller, support, casing, bearing, coupling, gearbox, column and discharge primitives; no API geometry/layout input or tracing.
- Resolve construction assets by subtype/variant, not measurement group alone. Semantic feature IDs make technical review/test assertions possible.
- OH diagrams distinguish mounting, single housing, coupling/bracket/direct shaft and integral gearing. OH2 must not show rear housing support or separate bearing blocks as separate housings.
- BB diagrams distinguish stages, casing split, ring sections and barrel/inner arrangement. BB1-A/B previews do not create engine codes or saved fields.
- VS diagrams distinguish hydraulic form, column/separate discharge, line shaft versus cantilever and single/double casing. Optional alternatives must not appear universally mandatory.
- Keep concise readable callouts and generic/informative scope; not manufacturing dimensions. Record original authorship/license separately from clause verification.
- Review all rendered codes/variants against required/forbidden features. Update brittle five-asset test assumptions through catalog-driven coverage, not weakened safety tests.

## Tests

Semantic feature tests, deterministic XML/safety/tokens/alt text, unknown/empty behavior, all-code coverage and installed-wheel resources. Technical acceptance is not pixel resemblance to API figures.

## Acceptance

```bash
python -m pytest tests/test_pump_type_semantics.py tests/test_pump_type_assets.py tests/test_pump_types.py tests/test_pump_type_ui.py tests/test_pump_type_docs.py tests/test_design_tokens.py
python -m black --check pump/pump_types.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_semantics.py
python -m mypy pump --ignore-missing-imports
python -m build
npm --prefix web run vendor
npm --prefix web run check -- --maxWorkers=2
npm --prefix web run parity
MSYS_NO_PATHCONV=1 PUMPFLOW_BASE=/app/ npm --prefix web run build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pump/pump_types.py pump/design/pump_types tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_semantics.py docs/archive/2026-12-16_007_api610-pump-type-schematics
git diff --check
```

Include every new helper in Black/CI/leak gates. Set web `PYTHON` to verified `pump` interpreter before vendor/parity.

## Definition of done

All type/variant drawings technically reviewed, original, safe, packaged and compatible. Measurement rules/verdicts unchanged; no silent partial coverage.

## Assumes

Sprint 1 checked; essential construction facts resolved and renderer contract defined. Shared-primitives implementation and complete review fit the run; otherwise stop for a split.
