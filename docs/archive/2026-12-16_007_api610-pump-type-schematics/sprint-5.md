# Sprint 5 — Technical and software regression evaluation

## Goal

Complete technical review, regression, packaging/offline checks and private-case comparison; about eight hours, bounded fixes only.

## Files

Create project `verification.md`, `evaluation.md`; finalize review records/tracker/changelog. Fix only project-introduced files/tests. No 006 rewriting, report toolkit work or expected-verdict regeneration.

## Reuse

Semantic/catalog/assets/UI/docs tests, full pytest, wheel/Sphinx/web tooling and private sibling `check.sh` using editable public code in `pump`.

## Work

- Review all 18 codes and BB1 variants against field matrix and actual renders: required/forbidden features, original provenance, edition scope, alternatives/warnings and bilingual accessibility text.
- Verify unchanged engineering mappings/criteria/settings; missing essential technical evidence blocks completion.
- Execute native Qt and actual Edge cached `/app/` checks; distinguish assisted observations, automation and pending external users.
- Prepare evaluation tasks for identification, insufficient data, variants, exceptions, measurement alternatives and edition scope. Never invent participant results.
- Compare private cases with verified interpreter/public checkout. Any difference is investigated, not hidden by refreshing expectations. Public evidence includes revision/aggregate success only.

## Tests

Full regression and semantic/rendered technical review. Required GUI tests execute. Give long full-suite runs sufficient timeout/background execution; timeout is not success.

## Acceptance

From public repo in `pump`:

```bash
QT_QPA_PLATFORM=offscreen python -m pytest
python -m black --check pump/pump_types.py pumpflow/pump_type_guide.py docs/pump_type_gallery.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_semantics.py tests/test_pump_type_ui.py tests/test_pump_type_docs.py
python -m mypy pump --ignore-missing-imports
python -m build
python -m sphinx -W -b html docs docs/_build/html
npm --prefix web run vendor
npm --prefix web run check -- --maxWorkers=2
npm --prefix web run parity
MSYS_NO_PATHCONV=1 PUMPFLOW_BASE=/app/ npm --prefix web run build
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pump/pump_types.py pump/design/pump_types pumpflow/pump_type_guide.py pumpflow/webapi.py web/src docs/pump_type_gallery.py docs/concepts docs/training docs/UI_SPEC.md tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_pump_type_semantics.py tests/test_pump_type_ui.py tests/test_pump_type_docs.py docs/archive/2026-12-16_007_api610-pump-type-schematics
git diff --check
```

Expand Black/leak coverage to actual edited helpers, root docs and CI. Inspect diff for forbidden engine/acceptance/group/schema/expected changes. From workspace root, with `PYTHON` set to verified `pump` interpreter and `PUMP_CODE` to public checkout if needed:

```bash
bash CentrifugalPump-data/check.sh
```

## Definition of done

All predecessors, technical reviews and acceptance checks pass; unchanged private-case verdicts. Mark ready to archive, without automatically archiving/pushing. Evaluation honestly pending or actually documented.

## Assumes

Sprints 1–4 checked, reviews/integration evidence complete. Verified environment, interactive runtimes and private cases available. Missing required validation or unresolved essential features blocks closure.
