# Sprint 7 — Identity pilot: tokens, icon, two pages

## Goal
The docs take PumpFlow's existing identity from its sources: colours and fonts from
`pump/design/tokens.json`, the impeller icon from `web/scripts/tokens.mjs`.  Piloted on
the landing page and TR-01, reviewed before roll-out.

## Files
- `docs/conf.py`:
  - A `setup(app)` hook on `builder-inited` that reads `tokens.json` through `pump.design`
    (resolving aliases) and writes `docs/_static/pumpflow-tokens.css`: CSS custom
    properties for the colour tokens it maps, and the `sans` / `mono` families.
  - `html_theme_options` mapping Furo light variables to those properties:
    brand and links → `accent` / `accent-hover`; text → `body-text`, `subtle-text`;
    surfaces → `surface`, `surface-sunken`, `mono-bg`; fonts → token families.  Furo's
    own sizes and line length stay.
  - Dark mode: Furo's dark palette; only the brand accent changes, and only if it meets
    4.5:1 on Furo's dark background — otherwise leave dark mode untouched.
  - `html_logo` / `html_favicon` → `_static/icon.svg` when present.
- `docs/_static/pumpflow.css`: hand-written rules that use only `var(--…)` names (no hex):
  heading and table-header treatment from `title-bg` / `steel`, focus rings from `accent`.
- Icon: copy `web/public/icon.svg` into `docs/_static/icon.svg` at build time in the
  same hook when it exists; do not redraw it.
- `.gitignore`: `docs/_static/pumpflow-tokens.css`, `docs/_static/icon.svg` (generated).
- `.github/workflows/ci.yml` (`docs` job) and `.github/workflows/pages.yml`: run
  `node web/scripts/tokens.mjs` before `sphinx-build` (Node built-ins only; add
  `actions/setup-node@v4` with Node 22 to the `docs` job).
- `docs/index.rst`, `docs/training/TR-01-witness-performance-test.md`: the pilot pages; no
  content change beyond what the styling needs (for example a tidy admonition).

## Reuse
- `pump.design` (`color`, alias resolution) — `pump/design/__init__.py`.
- `web/scripts/tokens.mjs` — already writes `web/public/icon.svg` from `title-bg` /
  `title-text`; the web header (`web/src/App.css` `.topbar`, `.brand`) shows the pairing.
- Contrast floors and rules in `docs/design-system.md` (text 4.5:1, controls 3:1; status
  colours always with a word).

## Tests
- `tests/test_design_tokens.py` stays green (no colour literal added under `pump/` or
  `pumpflow/`).
- Add a small test (for example `tests/test_docs_tokens.py`) that runs the conf hook's
  CSS writer into a temp dir and asserts: every mapped token exists in `tokens.json`, the
  output has no unresolved `{alias}`, and `docs/_static/pumpflow.css` contains no
  `#rrggbb` literal.  Add it to the black list in `ci.yml` if black-clean.
- Manual: screenshots of the two pilot pages, desktop and mobile, light and dark, plus
  keyboard focus; contrast of link and heading pairs measured and written in `audit.md`.

## Acceptance
```bash
node web/scripts/tokens.mjs
sphinx-build -W -b html docs docs/_build/html
pytest tests/test_design_tokens.py tests/test_docs_tokens.py
grep -nE "#[0-9a-fA-F]{3,8}\b" docs/_static/pumpflow.css && exit 1 || true
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs/_build/html
```
Then **stop for owner review** of the pilot screenshots before sprint 8 (note the review
result under the tracker line).

## Definition of done
Docs build shows the PumpFlow icon and token colours on all pages (pilot reviewed on two),
nothing hand-copied, generated files ignored, CI and Pages build the icon first.

## Assumes
Sprints 4–6: regrouped `index.rst`, the 404 page and the improved concept, training and
API pages exist (the pilot styles final content); `web/scripts/tokens.mjs` writes
`web/public/icon.svg` without `npm ci`.
