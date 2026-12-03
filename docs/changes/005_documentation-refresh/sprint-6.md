# Sprint 6 — Roll out, document and verify

## Goal
Finish the styling across the site, document how the docs use the identity, record the
deferred items, and verify the whole site before the PR.

## Files
- Pages flagged in the pilot review: tables, admonitions, code blocks, Mermaid diagrams
  and maths that render badly under the new styling (presentation fixes only).
- `docs/design-system.md`: a short "Documentation site" section: the conf hook, the
  generated CSS and icon, the light/dark rule, and "never edit the generated files".
- `docs/changes/NEXT_STEPS.md`: one entry per deferred finding from `audit.md` (code
  errors found in the docs, broken links off the reading paths, open decisions such as
  the external brand book and the untracked pump-type SVGs).
- `CHANGELOG.md`: user-visible bullets for the project (if not already added per sprint).
- `docs/changes/005_documentation-refresh/README.md`: `Status: ready to archive`.

## Reuse
- `audit.md` (deferred list, baseline counts, screenshots list).
- Sprint 5 hook and `pumpflow.css`.

## Tests
Final comparison against the sprint-1 baseline: Sphinx warnings, linkcheck, unsuppressed
reference warnings, built page list; screenshots desktop/mobile, light/dark, keyboard
focus, search, API reference.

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
Whole site styled; final numbers recorded in `audit.md`; deferred items in NEXT_STEPS;
design-system page documents the docs styling; project marked ready to archive.

## Assumes
Sprint 5: pilot accepted by the owner (review note under the sprint-5 tracker line).
