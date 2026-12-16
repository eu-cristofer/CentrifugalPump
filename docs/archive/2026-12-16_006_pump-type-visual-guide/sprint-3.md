# Sprint 3 — Web preview and visual comparison

## Goal

Accessible offline visual assistance without changing selection semantics. One approximately eight-hour run.

## Files

Update `pumpflow/webapi.py`, `web/src/engine/{types.ts,client.ts,boot.js}`, relevant `web/src/forms/{RatedPointForm,TestPointsForm,MrtLogForm}.tsx`. Create reusable preview/comparison components with colocated Vitest tests. Update actual asset/service-worker scripts; extend `tests/test_pump_types.py` for API coverage.

## Reuse

Existing `pump_types`/`pump_type_hint` compatibility, form state/update helpers, inherited view metadata, tokens/cache infrastructure. Consume shared Python catalog/artwork, never TypeScript-authored taxonomy; evaluation stays in worker.

## Work

1. Expose JSON-safe metadata and deterministic assets; retain list and automatically update only the selected code's preview.
2. Add OH/BB/VS cards, construction/measurement views, explicit confirmation and side-effect-free cancel.
3. Display generic/empty/unknown guidance without changing validation. Preserve wired inheritance even when type empty; show origin/read-only state.
4. MRT Log may show contextual measurements without changing channels. Provide pt/en content, alt text, keyboard/focus restoration and small-screen layout.
5. Cache assets for offline reload and deployment-relative `/app/` URLs; no external artwork dependencies or image paths in saved settings.

## Tests

Vitest: preview updates, filter, confirm/cancel, both views, generic labels, empty/unknown, inherited-empty/read-only, clearing omission, focus/base URLs. Python: adapter parity and JSON-safe metadata. Preserve project round trips.

## Acceptance

```bash
python -m pytest tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_qt_free_engine.py tests/test_persistence_roundtrip.py
python -m black --check tests/test_pump_types.py
python -m mypy pump --ignore-missing-imports
npm --prefix web run vendor
npm --prefix web run check
npm --prefix web run parity
npm --prefix web run build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pumpflow/webapi.py web/src tests/test_pump_types.py docs/archive/2026-12-16_006_pump-type-visual-guide
git diff --check
```

Include actual edited build scripts/new Python helpers in leak/Black gates. Record actual keyboard/small-viewport and `/app/` offline smoke results; missing required browser verification is a blocker.

## Definition of done

Guide optional; no changes before confirmation; inheritance/persistence/engine unchanged. Automated and required manual gates pass.

## Assumes

Sprints 1–2 checked; catalog, cleared packaged artwork, UI contract and asset tests exist. Verify actual web build paths first. Browser/Node available for checks.
