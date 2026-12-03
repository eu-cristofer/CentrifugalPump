# Sprint 5 — Concept and training page quality

## Goal
The concept and training pages read as one consistent course: the same terms, explicit
assumptions and limits, verified vs provisional criteria marked, and links between a
concept, its training exercise, its use-case notebook and its API page.  Content only;
no rule, value or code change.

## Files
- `docs/concepts/*.md` (affinity, head-components, npsh, viscosity,
  acceptance-tolerances, system-curve, mechanical-run, vibration):
  - A short opening sentence saying what the page answers and when a witness needs it.
  - An "Assumptions and limits" section where missing.
  - Criteria that come from `pump/standards/*.toml` say whether they are verified, using
    the same wording as the Compliance node ("provisional" for unverified).
  - A closing "See also" list: related concepts, the training lesson, the `use_cases/`
    notebook, and the API module (`api/pump`).
  - Terms aligned across pages (for example rated point, shut-off head, NPSHa/NPSHr,
    test speed); symbols and units as in `pump/` and `pumpflow/explain.py`.
- `docs/training/README.md` and `TR-01`…`TR-03`: a learning-path table (order, prerequisite
  concepts, time, outcome); cross-links to concepts; exercises reference anonymised
  examples only.
- `use_cases/build_notebooks.py` **only** if a notebook's text must change: edit the
  script, regenerate, never hand-edit the `.ipynb`.

## Reuse
- Sprint-5 rows of `audit.md`.
- Sources of truth for every value or rule mentioned: `pump/standards/api610.toml`,
  `pump/standards/clients/*.toml`, the module that computes it under `pump/`, and
  `pumpflow/explain.py` formula tooltips.
- `docs/product/use-cases.md` (UC numbers and notebook names).
- Repo rule: training material is updated with every rule change; this sprint changes
  wording, not rules.

## Tests
- Every value or rule a changed sentence states is checked against its source file; the
  check is recorded in the finding's row ("source checked").
- If a notebook was regenerated: `pytest tests/test_notebooks.py -q`.

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
sphinx-build -b html docs "$TMPDIR/xref" -D suppress_warnings= 2> "$TMPDIR/xref.log" || true
pytest tests/test_design_tokens.py
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs use_cases
```
No reference warnings from `concepts/` or `training/` in `$TMPDIR/xref.log`.

## Definition of done
Sprint-5 rows fixed or deferred; every concept page has assumptions/limits and See also;
the training README shows a learning path; no standard text quoted beyond clause numbers
and short phrases.

## Assumes
Sprint 4: regrouped navigation (concepts and training in one group); sprint 1 page-quality
notes in `audit.md`.
