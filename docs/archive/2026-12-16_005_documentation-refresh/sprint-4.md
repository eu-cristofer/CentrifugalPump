# Sprint 4 — Navigation and site features

## Goal
The site's table of contents is grouped by what the reader wants to do; a newcomer
reaches install, a first project and the concepts within two clicks; the site gains the
basic features a reader expects.  No page moves.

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
       `archive/2026-12-16_001_masterpiece/*`, `sprints/*`, `adr/*`, `reviews/*`, `DEV_JOURNEY`,
       `REMOVAL_MAP`.
  - Keep every page currently in a toctree; keep the indices section.
  - `archive/2026-12-16_005_documentation-refresh/*` stays excluded in `docs/conf.py`, like 002 and 003.
- `docs/conf.py`, site features:
  - **Source links:** Furo `html_theme_options` `source_repository`
    (`https://github.com/eu-cristofer/CentrifugalPump/`), `source_branch` `main`,
    `source_directory` `docs/`.
  - **404 page:** a `docs/404.md` (front matter `orphan: true`) with links to the
    landing page, search and the web app.  Links must work from any depth under the
    Pages sub-path: use the `sphinx-notfound-page` extension (add it to the `docs`
    extra in `pyproject.toml`) with `notfound_urls_prefix = "/CentrifugalPump/"`.
  - **Page descriptions:** `html_meta`/front-matter `description` for the landing page,
    overview, web, each concept and training page (one sentence each).  No new
    extension for social cards in this sprint.
- `docs/web.md`: a short "Back to the documentation" note for app users (the app itself
  is not changed).

## Reuse
- Sprint-4 rows of `audit.md` (navigation and site features).
- Existing toctree entries in `docs/index.rst` (all must survive regrouping).
- `exclude_patterns` in `docs/conf.py`; the Pages base path in `pages.yml`.

## Tests
- Compare the built page list with the one in `audit.md`: no page lost, no new orphan;
  `404.html` present.
- Open `docs/_build/html/404.html` served under a `/CentrifugalPump/` prefix (copy the
  build into `$TMPDIR/site/CentrifugalPump/`, `python -m http.server -d $TMPDIR/site`)
  and check its links and styles load.

## Acceptance
```bash
pip install -e ".[docs]"
sphinx-build -W -b html docs docs/_build/html
test -f docs/_build/html/404.html
find docs/_build/html -name '*.html' | sort > "$TMPDIR/after.txt"   # compare with audit.md
pytest tests/test_design_tokens.py
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs
```

## Definition of done
Four groups in the sidebar; the landing page offers the three paths; every page has a
source link; a 404 page that works under the sub-path; descriptions on the main pages;
built page set unchanged apart from intended additions.

## Assumes
Sprint 3: reading-path pages accurate and links resolving; sprint 1 saved the built page
list in `audit.md`.
