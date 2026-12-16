# Sprint 3 — Measurement-view verification

## Goal

Verify edition-12 guidance separately from existing application measurement inputs; approximately eight hours, no acceptance/channel changes.

## Files

Update shared catalog, presentation metadata/artwork/provenance, `tests/test_pump_type_semantics.py`, `tests/test_pump_types.py`; create `measurement-review.md`, update project source matrix.

## Reuse

Original construction renderer and source contracts. `locations_for`, `vibration_keys`, `LOCATIONS` supply existing compatibility inputs, not normative proof; current `_ANCHORS` are presentation coordinates only.

## Work

- Verify §6.9.4.2 and Figures 32–34 locations/directions/surfaces per field, consulting PDF when geometry/OCR unclear. Do not derive artwork coordinates from API figures.
- Figure 32: check OH/BB directions and measurement-plane guidance, not a blanket H/V/A requirement for every type/location.
- Figure 33/Table 9: distinguish VS surface/housing arrangements and alternatives; do not make all alternatives simultaneously mandatory.
- Figure 34: OH3 surfaces/housing versus OH6 gearbox and mounting guidance. OH4/OH5 extrapolation cannot inherit verified OH3 status without evidence.
- Explain conditional shaft X/Y guidance where bearings/probes make it applicable; do not add engine channels or limits.
- Expose reviewed normative guidance separately from unchanged application-recorded locations. Differences become scoped notes/issues, not automatic `locations_for` changes.

## Tests

Field-scoped references/status, direction applicability, alternatives/conditions, unverified extrapolation, JSON safety, unchanged vibration adapter outputs and acceptance regression.

## Acceptance

```bash
python -m pytest tests/test_pump_type_semantics.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_vibration.py tests/test_acceptance.py tests/test_qt_free_engine.py
python -m black --check pump/pump_types.py tests/test_pump_types.py tests/test_pump_type_semantics.py
python -m mypy pump --ignore-missing-imports
npm --prefix web run vendor
npm --prefix web run check -- --maxWorkers=2
npm --prefix web run parity
MSYS_NO_PATHCONV=1 PUMPFLOW_BASE=/app/ npm --prefix web run build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pump/pump_types.py pump/design/pump_types tests/test_pump_types.py tests/test_pump_type_semantics.py docs/archive/2026-12-16_007_api610-pump-type-schematics
git diff --check
```

## Definition of done

Verified/conditional/unverified guidance is explicit; no engine mapping/verdict change. Essential ambiguities block affected delivery; no guessed normative directions or blanket status.

## Assumes

Sprints 1–2 checked; reviewed original geometry/contracts available. Source figures can be inspected privately when necessary. Engineering changes require separate approval outside this sprint.
