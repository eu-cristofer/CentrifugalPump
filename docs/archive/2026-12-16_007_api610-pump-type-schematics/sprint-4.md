# Sprint 4 — Shared guide, documentation and training

## Goal

Integrate reviewed subtypes, source scopes and considerations into existing consumers, about eight hours; no guide architecture rewrite.

## Files

Update `pumpflow/pump_type_guide.py`, `pumpflow/webapi.py`, relevant create-dialog wiring, `web/src/forms/PumpTypeGuide.tsx`/tests, `web/src/engine/pumpTypes.ts`/contracts as needed. Update `docs/pump_type_gallery.py`, concept/training pages including TR-04, UI_SPEC §14, `tests/test_pump_type_ui.py`, `tests/test_pump_type_docs.py`; project integration evidence. Keep 006 records unchanged.

## Reuse

Shared `get_type`, `catalog`, `guide_labels`, engine `pumpTypeCatalog` boundary, Qt/widget controls, existing tokens/localization and Sphinx renderer. Qt imported only inside node dialog paths.

## Work

- Show distinct construction and reviewed measurement views, ephemeral BB1-A/B preview, field-level verification and explicit edition-12 caption.
- Bilingual special-consideration notices and manufacturer confirmation; no blanket compliance badge. Other selected acceptance editions remain unchanged/unverified by this guide review.
- Preserve existing list, preview, confirm/cancel/focus, unknown/empty and inherited-empty read-only states; no persisted variant/language/asset paths.
- Share gallery content; training exercises cover mounting/coupling, BB1 variants, VS paths, exceptions and conditional/unverified measurements with fictional data.
- Amend as-built specification only for implemented verified behavior. Run actual Edge and native Qt smoke, small viewport, keyboard and cached `/app/` reload. Record observations, not human feedback claims.

## Tests

Qt/Python/Vitest test source scope/warnings, ephemeral variants, draft semantics, inheritance and settings omission. Gallery/TR-04 consistency, Qt-free/persistence and notebook gates.

## Acceptance

```bash
QT_QPA_PLATFORM=offscreen python -m pytest tests/test_pump_type_ui.py tests/test_pump_type_docs.py tests/test_pump_types.py tests/test_persistence_roundtrip.py tests/test_qt_free_engine.py tests/test_notebooks.py
python -m black --check pumpflow/pump_type_guide.py docs/pump_type_gallery.py tests/test_pump_type_ui.py tests/test_pump_type_docs.py
python -m mypy pump --ignore-missing-imports
python -m sphinx -W -b html docs docs/_build/html
npm --prefix web run vendor
npm --prefix web run check -- --maxWorkers=2
npm --prefix web run parity
MSYS_NO_PATHCONV=1 PUMPFLOW_BASE=/app/ npm --prefix web run build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pumpflow/pump_type_guide.py pumpflow/webapi.py web/src/forms web/src/engine docs/pump_type_gallery.py docs/concepts docs/training docs/UI_SPEC.md tests/test_pump_type_ui.py tests/test_pump_type_docs.py docs/archive/2026-12-16_007_api610-pump-type-schematics
git diff --check
```

## Definition of done

One-source views show accurate distinctions and scoped warnings, without settings/verdict drift. Required rendered checks executed; missing runtimes block, external user feedback can remain pending.

## Assumes

Sprints 1–3 checked; essential reviewed metadata available. Verify consumer paths before editing. Edge/Qt/Node/Sphinx available for required validation.
