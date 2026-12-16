# Sprint 4 — Desktop preview and visual comparison

## Goal

Desktop behavior equivalent to web from the same sources. One approximately eight-hour run.

## Files

Update `pumpflow/nodes/rated_point.py`, `pumpflow/nodes/test_points.py`. Create reusable UI widget under existing `pumpflow/` conventions and `tests/test_pump_type_ui.py`; extend persistence tests if needed. Packaging/CI changes only as required.

## Reuse

Existing combos/hints, `effective_pump_type`, `pump_type_note`, shared catalog/resources/tokens/localization. QtSvg only in UI, not module-level library/engine imports; use safety-tested SVGs.

## Work

1. Immediate preview with existing list, comparison cards/views and explicit confirm/cancel; support enlarged figure and readable legends.
2. Match web bilingual generic/empty/unknown states. Inherited-empty Test Points remains read-only with origin shown.
3. Keyboard/accessibility/focus behavior; installed-package loading, never working-directory paths.
4. Preserve clearing omission/settings and engineering rules; no Qt in library/engine imports.

## Tests

Required offscreen GUI tests execute, not skip for absent PySide6. Cover preview, confirm/cancel, views, generic/empty/unknown, inherited-empty, focus and package resources. Round-trip and Qt-free gates remain.

## Acceptance

```bash
QT_QPA_PLATFORM=offscreen python -m pytest tests/test_pump_type_ui.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_persistence_roundtrip.py tests/test_qt_free_engine.py
python -m black --check tests/test_pump_type_ui.py
python -m mypy pump --ignore-missing-imports
python -m build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pumpflow/nodes/rated_point.py pumpflow/nodes/test_points.py tests/test_pump_type_ui.py tests/test_persistence_roundtrip.py docs/archive/2026-12-16_006_pump-type-visual-guide
git diff --check
```

Check new widget/helper paths too. Browser-used Python changes require web `vendor`, `check`, `parity`, `build`. Record actual desktop keyboard/comparison/inheritance/resource smoke separately from headless tests.

## Definition of done

Interfaces agree; required GUI/packaging gates pass, engine/catalog Qt-free and saved-project behavior unchanged.

## Assumes

Sprints 1–3 checked; cleared catalog/assets, UI contract and tested web semantics exist. Qt dependencies/interactive runtime available in `pump`; use `mamba-env` for missing dependencies.
