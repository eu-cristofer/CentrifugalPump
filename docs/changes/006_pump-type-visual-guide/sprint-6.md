# Sprint 6 — Regression, offline checks and delivery review

## Goal

Verify all surfaces and unchanged verdicts; prepare evaluation without claiming unreceived feedback. One approximately eight-hour run; bounded fixes only.

## Files

Create project-local `verification.md`, `evaluation.md`. Update tracker/status/changelog with delivered changes. Fix previously introduced project files/tests only; no unrelated rewrite or expected regeneration.

## Reuse

Full pytest, catalog/artifact/UI/docs tests, tokens/persistence/Qt-free gates, notebooks, wheel/Sphinx/web builds; private sibling `check.sh` with editable public checkout in `pump`.

## Work

1. Audit 18 codes, grouping, generic labels, source clearance, pt/en and unchanged selection/settings on both interfaces.
2. Verify installed resources, `/app/` offline reload, keyboard/focus/small-screen behavior; record actual observations.
3. Evaluate docs consistency; prepare tasks for known-type identification, similar subtypes, measurements, insufficient data and inheritance.
4. Distinguish automation, actual manual checks, limitations and pending external feedback. External participation is not required; required smoke checks cannot become pending notes.
5. Real-case differences block delivery; never refresh expectations or publish private identifiers. Record engineering discoveries separately.
6. Verify owner sources untouched except explicitly cleared adoption authorized earlier.

## Tests

Full regression with required GUI tests executing. Public-safe evidence; no claims of unperformed verification.

## Acceptance

From `CentrifugalPump/`, in `pump`:

```bash
QT_QPA_PLATFORM=offscreen python -m pytest
python -m black --check pump/pump_types.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_ui.py tests/test_pump_type_docs.py
python -m mypy pump --ignore-missing-imports
python -m build
python -m sphinx -W -b html docs docs/_build/html
npm --prefix web run vendor
npm --prefix web run check
npm --prefix web run parity
npm --prefix web run build
git diff --check
```

Check other new Python helpers. Run `python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt <explicit-edited-public-paths>` after replacing the placeholder with actual catalog/assets, adapter/widgets, web/build files, tests, docs/training, README/changelog and project paths. No private deliverables.

From workspace root using verified `pump` interpreter and editable public checkout:

```bash
bash CentrifugalPump-data/check.sh
```

Set `PYTHON`/`PUMP_CODE` only to verified paths if required. Record code revision/aggregate success, not private identifiers. Actual desktop and `/app/` offline browser smoke checks required; missing runtimes block.

## Definition of done

All gates/smoke checks pass, case verdicts unchanged, resources/source clearance verified, evaluation honest. Tick sprint 6 and set `Status: ready to archive` only after predecessors pass. Archive/push require separate authorization.

## Assumes

Sprints 1–5 checked, artifacts/tests exist and previous gates passed. `pump`, interactive runtimes and sibling data repo available. Missing required verification or unresolved adopted-source clearance blocks delivery.
