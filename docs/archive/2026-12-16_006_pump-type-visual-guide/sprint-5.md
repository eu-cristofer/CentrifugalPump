# Sprint 5 — Documentation gallery and training

## Goal

Source-shared gallery and identification/measurement training. One approximately eight-hour run.

## Files

Create `docs/concepts/pump-types.md`, update `docs/concepts/vibration.md`, `docs/index.rst`/`docs/conf.py` as needed. Update `docs/training/{README.md,TR-01-witness-performance-test.md,TR-02-witness-with-the-browser.md}`; create `TR-04-pump-types-and-measurement-locations.md` there. Create `tests/test_pump_type_docs.py`. Extend shared derivative builder if needed; optional notebook via `use_cases/build_notebooks.py`, never hand-edit generated notebooks.

## Reuse

Shared catalog/artwork and measurement adapters, Sphinx/MyST entry point `docs/index.rst`, guide/exercises/answers and notebook conventions. No independently maintained docs SVGs/descriptions.

## Work

1. Explain construction vs measurement groups, 18-code source-derived gallery, generic labels, distinguishing characteristics and verified API/optional HI references.
2. State image limits, datasheet/manufacturer confirmation, not hydraulic selection or official standard reproduction. Unknown citations remain unverified.
3. TR-04 exercises/answers cover recognition, similar types, insufficient imagery, measurement lookup and selection/inheritance, using fictional data. Add executable catalog/adapter notebook if useful.
4. Link existing training/vibration material and describe both interfaces. Preserve URLs and project `005` independence.
5. Deterministic HTML gallery/assets with alt text.

## Tests

New tests verify code coverage, generic disclosure, derivative consistency and training sections/links, without hard-coded second taxonomy. Existing notebook tests cover added notebook if any; Sphinx warnings fail.

## Acceptance

```bash
python -m pytest tests/test_pump_type_docs.py tests/test_pump_types.py tests/test_pump_type_assets.py tests/test_notebooks.py
python -m black --check tests/test_pump_type_docs.py
python -m mypy pump --ignore-missing-imports
python -m sphinx -W -b html docs docs/_build/html
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs/concepts/pump-types.md docs/concepts/vibration.md docs/index.rst docs/conf.py docs/training tests/test_pump_type_docs.py docs/archive/2026-12-16_006_pump-type-visual-guide
git diff --check
```

Include actual builder/notebook paths in gates; use verified generation command from sprint 1. Browser-used Python changes require web `vendor`, `check`, `parity`, `build`.

## Definition of done

One-source gallery/training, exercises/answers, clear limitations. Sphinx/notebooks pass; no licensed/private material, broken existing URLs or `005` completion claims.

## Assumes

Sprints 1–4 checked; cleared catalog and tested interfaces exist. Sources distinguish verified/unknown references; docs/notebook conventions verified. `005` implementation not required.
