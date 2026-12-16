# Sprint 8 — Roll out, reader-test and verify

## Goal
Finish the styling across the site, test it with three reader journeys, document how
the docs use the identity, record deferred items, and leave a checklist for the deployed
site after merge.

## Files
- Pages flagged in the pilot review: tables, admonitions, code blocks, Mermaid diagrams,
  maths and the 404 page that render badly under the new styling (presentation only).
- `docs/design-system.md`: a short "Documentation site" section: the conf hook, the
  generated CSS and icon, the light/dark rule, and "never edit the generated files".
- `docs/archive/2026-12-16_005_documentation-refresh/audit.md`:
  - **Reader journeys**, each walked on the local build served under
    `/CentrifugalPump/` and recorded as steps, clicks and problems found:
    1. First-time browser user: landing page → web app → open an example → back to docs.
    2. Desktop user: landing page → install with `.[gui]` → `python -m pumpflow` → open
       `examples/sample_project.pumpflow` → TR-01.
    3. Python developer: landing page → `RUN_AND_TEST` → `pytest` → an API section →
       the matching concept page.
    Problems found are fixed in this sprint if they are docs-only, otherwise deferred.
  - **Final numbers** against the sprint-1 baseline (Sphinx warnings, linkcheck,
    unsuppressed reference warnings, built page list).
  - **Post-merge checklist** for the owner: Pages workflow green; on the deployed site
    the icon, colours, search, source links, 404 under the sub-path, the `app/` link and
    the way back; leak scan step in the Pages run reported clean.
- `docs/changes/NEXT_STEPS.md`: one entry per deferred finding (code errors found in the
  docs, broken links off the reading paths, the external brand book, the untracked
  pump-type SVGs).
- `CHANGELOG.md`: user-visible bullets for the project (if not already added per sprint).
- `docs/archive/2026-12-16_005_documentation-refresh/README.md`: `Status: ready to archive`.

## Reuse
- `audit.md` (deferred list, baseline counts, screenshot list).
- Sprint 7 hook and `pumpflow.css`; sprint 4 404 page and source links.
- The sub-path serving recipe from `docs/archive/2026-12-16_003_public-split/sprint-4.md` (Tests).

## Tests
Reader journeys above; screenshots desktop/mobile, light/dark, keyboard focus, search,
an API page and the 404 page.

## Acceptance
```bash
node web/scripts/tokens.mjs
sphinx-build -W -b html docs docs/_build/html
sphinx-build -b linkcheck docs docs/_build/linkcheck || true
pytest -q
npm --prefix web run check          # only if a script under web/ changed
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt README.md docs pumpflow/docs
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt docs/_build/html
git status --short docs/_static/pump_types   # still untracked, untouched
```

## Definition of done
Whole site styled; three reader journeys pass without a docs-only problem left open;
final numbers and the post-merge checklist in `audit.md`; deferred items in NEXT_STEPS;
design-system page documents the docs styling; project marked ready to archive.

## Assumes
Sprint 7: pilot accepted by the owner (review note under the sprint-7 tracker line).
