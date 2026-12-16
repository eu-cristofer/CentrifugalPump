# Sprint 2 — Shared catalog, original artwork and packaging

## Goal

Ship Qt-free catalog and bounded canonical artwork. One approximately eight-hour run, not 18 bespoke cutaways.

## Files

Create `pump/pump_types.py`, `pump/design/pump_types/` artwork/provenance, `tests/test_pump_types.py`, `tests/test_pump_type_assets.py`. Update `pyproject.toml` package-data, project `sources.md`/`inventory.md`. Optional `tools/build_pump_type_assets.py`; extend CI Black paths for new clean Python.

## Reuse

Existing `PUMP_TYPES` and measurement adapters; `importlib.resources`, shared tokens and sprint 1's presentation/localization contract. Preserve `pump_family`; never duplicate engineering logic.

## Work

1. Implement OH/BB/VS presentation mapping, bilingual descriptions, asset IDs, generic flags and verified references, with no second code authority.
2. Cover 18 codes with approved generic drawings and explicit textual differences; additional original schematics bounded by sprint 1 scope.
3. Separate construction/measurement renderings; preserve empty/unknown handling and serialize nothing new.
4. Record authorship/origin/license/approval. Exclude unapproved sources; no copying/tracing licensed or owner files to circumvent clearance.
5. Package all resources; reject scripts, event handlers and external/network references in SVGs.
6. Generate derivatives deterministically if needed; existing interfaces remain operational without integration.

## Tests

New tests: code coverage, group separation, adapter parity, localization, generic labels, empty/unknown, Qt-free imports, safe SVGs and deterministic output. Asset tests build/inspect a wheel in approved temporary storage and exercise resource loading independently of checkout. Packaging checks may not silently skip.

## Acceptance

```bash
python -m pytest tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_design_tokens.py tests/test_qt_free_engine.py tests/test_persistence_roundtrip.py
python -m build
python -m black --check pump/pump_types.py tests/test_pump_types.py tests/test_pump_type_assets.py
python -m mypy pump --ignore-missing-imports
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pump/pump_types.py pump/design/pump_types pyproject.toml tests/test_pump_types.py tests/test_pump_type_assets.py docs/archive/2026-12-16_006_pump-type-visual-guide
git diff --check
```

Include optional builder/edited CI paths in checks. Browser-used Python changes require web `vendor`, `check`, `parity`, `build` in that order.

## Definition of done

Honest all-code coverage, every adopted source cleared, installed resources tested. Qt-free and existing engineering/persistence unchanged. UI integration deferred.

## Assumes

Sprint 1 checked; inventory/sources/UI_SPEC define catalog and cleared-reuse or independent-original route. No adopted source lacks approval/provenance; baseline tests pass.
