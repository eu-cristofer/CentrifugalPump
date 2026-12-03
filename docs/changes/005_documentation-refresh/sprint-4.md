# Sprint 4 — Navigation by reader

## Goal
The site's table of contents is grouped by what the reader wants to do; a newcomer
reaches install, a first project and the concepts within two clicks.  No page moves.

## Files
- `docs/index.rst`:
  - Top: the sprint-2 introduction plus three short "choose your path" entries
    (browser app, desktop workbench, Python library), each a link.
  - Toctrees, in order:
    1. **Get started** — `overview`, `web`, `RUN_AND_TEST`.
    2. **Engineering & training** — `concepts/*`, `training/*`, `product/use-cases`.
    3. **Developer reference** — `ARCHITECTURE`, `design-system`, `UI_SPEC`,
       `multi-unit-philosophy`, `BUILD`, `api/pump`, `api/pumpflow`.
    4. **Project history** — `product/audience`, `changes/NEXT_STEPS`,
       `changes/001_masterpiece/*`, `sprints/*`, `adr/*`, `reviews/*`, `DEV_JOURNEY`,
       `REMOVAL_MAP`.
  - Keep every page currently in a toctree; keep the indices section.
  - `changes/005_documentation-refresh/*` stays excluded in `docs/conf.py`, like 002 and 003.

## Reuse
- Sprint-4 rows of `audit.md`.
- Existing toctree entries in `docs/index.rst` (all must survive regrouping).
- Excluded paths already in `docs/conf.py` `exclude_patterns`.

## Tests
Compare the set of built pages before and after: no page lost, no new orphan.

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
find docs/_build/html -name '*.html' | sort > "$TMPDIR/after.txt"   # compare with the sprint-1 list
pytest tests/test_design_tokens.py
```

## Definition of done
Four groups in the sidebar; the landing page offers the three paths; built page set
unchanged apart from intended additions.

## Assumes
Sprint 3: reading-path pages accurate and links resolving; sprint 1 saved the built page
list in `audit.md`.
