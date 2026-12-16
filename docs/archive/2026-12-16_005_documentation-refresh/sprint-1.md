# Sprint 1 — Baseline and content audit

## Goal
Measure the documentation as it is — the local build **and the published site** — and
write a source-traceable audit that drives sprints 2–6.  No documentation page changes
in this sprint.

## Files
- New `docs/archive/2026-12-16_005_documentation-refresh/audit.md`:
  - **Baseline:** Sphinx warning count, linkcheck results (broken / redirected), the
    reference warnings that appear when `myst.xref_missing` is not suppressed, and the
    list of pages reviewed.
  - **Findings table:** `ID | file:line | problem | reader impact | source checked | fix | sprint`.
    Each row names the executable source used (manifest, workflow, registry, TOML, tracker).
  - **Identity inventory:** names in use (CentrifugalPump, PumpFlow, PumpLab), the app
    subtitle, the token families used by the web app header, the icon generator, the
    licence §6 wording, and the untracked `docs/_static/pump_types/` (status only).
  - **Published site:** the Pages URL from `pages.yml`; on desktop and mobile, light and
    dark: landing page, sidebar, search (a query such as "affinity"), one concept, one
    training, one API page, the link to the web app at `app/`, and an unknown URL (what
    the 404 shows).  Note missing site features: source ("edit") links, a useful 404,
    page descriptions for search and link previews, a way back from the app to the docs.
  - **Page-quality notes:** for each `docs/concepts/*.md` and `docs/training/*.md`:
    terms consistent across pages and with the names used in `pump/`, assumptions and
    limits stated, verified vs provisional criteria marked, links to related concept/training/use-case
    pages, figures and formulas render.  One row per problem, assigned to sprint 5.
  - **API-reference notes:** warnings from autodoc, modules in `docs/api/*.rst` with no
    module docstring, public classes/functions with empty or unclear docstrings.  One row
    per problem, assigned to sprint 6.
  - **Deferred:** findings that need a code change (go to NEXT_STEPS in sprint 8).
  - **Built page list:** the sorted list of `docs/_build/html/**/*.html` (sprint 4
    compares against it).
- `docs/conf.py`: **unchanged**.  Unsuppressed reference warnings come from a temporary
  override on the command line (`-D suppress_warnings=`), not an edit.

## Reuse
- Known suspects to confirm or reject (cite each as a row):
  - `README.md`, `docs/README.md`, `docs/index.rst`, `docs/overview.md` disagree on the
    project description.
  - `docs/README.md` "7 widget nodes" vs `pumpflow/nodes/registry.py` `_CLASSES`.
  - `pip install PySide6 matplotlib numpy` vs `pyproject.toml` extra `gui`.
  - README asks all readers to clone the private data repo; README lists the leak-guard
    bypass as a normal option.
  - `.docx`-only report wording vs `pump/utilities/report_{latex,html}.py` and
    `test_summary.py`.
  - README standards-verification sentence vs `verified` / `unverified` in
    `pump/standards/api610.toml` and `pump/standards/clients/*.toml`.
  - README project status ("In progress: 003_public-split") vs
    `docs/archive/2026-12-16_003_public-split/README.md` (`Status: ready to archive`).
  - README `https://<owner>.github.io/...` placeholder vs `.github/workflows/pages.yml`.
  - `docs/overview.md` claim that Mermaid only renders on Read the Docs vs
    `sphinxcontrib.mermaid` in `docs/conf.py` (Read the Docs config was removed).
  - "PumpLab" in `pumpflow/docs/*.md` where the current app is meant.
- `grep` across `README.md`, `docs/`, `pumpflow/docs/` for: `PumpLab`, `pip install`,
  `<owner>`, `docx`, `PUMP_LEAK_SKIP`, `Read the Docs`.

## Tests
None beyond the build; this sprint writes one Markdown file.

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
sphinx-build -b linkcheck docs docs/_build/linkcheck || true   # results recorded in audit.md
sphinx-build -b html docs "$TMPDIR/xref" -D suppress_warnings= 2> "$TMPDIR/xref.log" || true
pytest tests/test_design_tokens.py
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs/archive/2026-12-16_005_documentation-refresh
```
The whole project folder is in `exclude_patterns` (`docs/conf.py`), so `audit.md` needs
no toctree entry.

## Definition of done
`audit.md` committed with baseline numbers (local and published), every known suspect
resolved as a finding or rejected with its evidence, each finding assigned to a sprint
(2–6) or "deferred".

## Assumes
Branch `docs/documentation-refresh` from origin/main; `pip install -e ".[docs,dev]"` in
the `pump` env; the private word list at `../CentrifugalPump-data/wordlist.txt`.
