# Sprint 1 — Inventory, sources and interaction specification

## Goal

Establish a bounded contract and cleared artwork route. One approximately eight-hour run; no implementation.

## Files

Create project-local `inventory.md`, `sources.md`; update `docs/UI_SPEC.md`. Read the five untracked `docs/_static/pump_types/*.svg` only; never stage/edit/delete in this sprint. Read consumers/build paths below.

## Reuse

`pump/vibration.py`: `PUMP_TYPES`, `LOCATIONS`, `locations_for`, `vibration_keys`, `pump_family`. `pumpflow/nodes/rated_point.py`: `pump_type_hint`, existing combo. `pumpflow/nodes/test_points.py`: `effective_pump_type`, `pump_type_note`. `pumpflow/webapi.py`: `pump_types`, `pump_type_hint`. Forms `web/src/forms/{RatedPointForm,TestPointsForm,MrtLogForm}.tsx`; contracts `web/src/engine/{types.ts,client.ts,boot.js}`. Review `pyproject.toml`, `docs/{index.rst,conf.py}`, tokens and actual web asset/service-worker scripts.

## Work

1. Map 18 codes to construction family, measurement group, descriptions, consumers and drawing coverage; do not conflate taxonomies.
2. Inventory owner sources read-only; record cleared/pending/rejected provenance. Select explicitly approved reuse or independent-original route. Unknown sources never imply permission.
3. Specify Qt-free shared catalog, package resources, deterministic derivatives, construction/measurement views and per-code generic labels. Proposed paths: `pump/pump_types.py`, `pump/design/pump_types/`; verify against conventions.
4. Define immediate preview, explicit confirm/cancel, empty/unknown guidance and inherited-empty/read-only states. Preserve serialization.
5. Define pt/en localization and offline `/app/` delivery. Optional HI references need verification; engineering discoveries become separate issues.
6. Record actual notebook/build invocations and planned test contracts for subsequent runs.

## Tests

Existing baseline tests only; public source/spec review covers all 18 codes and stated UI states. Label future tests as planned.

## Acceptance

```bash
python -m pytest tests/test_design_tokens.py tests/test_qt_free_engine.py tests/test_persistence_roundtrip.py
python -m sphinx -W -b html docs docs/_build/html
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs/UI_SPEC.md docs/archive/2026-12-16_006_pump-type-visual-guide
git diff --check
```

Confirm owner SVGs unchanged/untracked; no private material in sources.

## Definition of done

Inventory, source decisions and UI specification agree; cleared or independent-original route explicit. No UI code, engineering/schema or project `005` tracker changes. Baseline passes.

## Assumes

Registered project, code baseline `41682b4`, named existing functions/files present. `005` may remain unimplemented. No prior artifacts needed; unresolved substantive assumptions block execution.
