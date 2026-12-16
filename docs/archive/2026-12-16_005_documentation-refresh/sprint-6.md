# Sprint 6 — API reference quality

## Goal
The API reference is navigable and readable: each section opens with what it is for,
the main entry points come first, and the warnings and empty docstrings found in sprint 1
are fixed.  Docstring wording only; no signature or behaviour change.

## Files
- `docs/api/pump.rst`: one or two sentences under each section heading (Units & fluids,
  Points, Performance curves & corrections, Acceptance, System/selection/comparison,
  Reporting) naming the main classes or functions to start with and linking the matching
  concept page.  Same for `docs/api/pumpflow.rst` (engine, binding, webapi, persistence,
  nodes), stating that `pumpflow` re-implements no physics.
- Module and public-object docstrings in `pump/` and `pumpflow/` listed in the sprint-6
  rows of `audit.md`: NumPy style, Pint quantities written as `Q_`, units stated,
  doctest examples only where they run.
- `docs/conf.py`: only to fix a warning at its cause (for example a missing intersphinx
  target or a type alias in `napoleon_type_aliases`); do not add new suppressions.

## Reuse
- Sprint-6 rows of `audit.md`.
- `docs/conf.py` napoleon settings (NumPy docstrings, `Q_` → `pint.Quantity`, `:ivar:`).
- `pump/__init__.py` public exports (the entry points to name first).
- Black-clean file list in `.github/workflows/ci.yml`: keep listed files black-clean.

## Tests
- `pytest` collects `pump/` doctests: every new or changed example must pass.
- `mypy pump --ignore-missing-imports` stays clean (docstrings only, but run it).
- Behaviour unchanged: `python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out "$TMPDIR/r"` succeeds and
  `pytest tests/test_persistence_roundtrip.py -q` passes.

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
sphinx-build -b html docs "$TMPDIR/xref" -D suppress_warnings= 2> "$TMPDIR/xref.log" || true
pytest -q
mypy pump --ignore-missing-imports
black --check <changed .py files that are on the ci.yml black list>
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs pump pumpflow
```
No autodoc warnings; reference warnings from `api/` gone from `$TMPDIR/xref.log`.

## Definition of done
Each API section has an orienting introduction; sprint-6 rows fixed or deferred; tests,
doctests, mypy and black unchanged-green; no behaviour change.

## Assumes
Sprint 5: concept pages exist to link from the API sections; sprint 1 API notes in
`audit.md`.
