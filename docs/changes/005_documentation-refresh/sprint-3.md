# Sprint 3 — Claims, names and links

## Goal
Every capability, standards and status claim on the reading paths matches its source;
current-app references say PumpFlow; links on the reading paths resolve.

## Files
- `README.md`: capability table (reports in Word, LaTeX, PDF, HTML and the Annex M
  summary), standards-verification paragraph, project status lines (link to
  `docs/changes/NEXT_STEPS.md` instead of hand-written status), the real Pages URLs from
  `pages.yml` in place of `<owner>`.
- `docs/overview.md`: correct the Mermaid sentence (it renders via
  `sphinxcontrib.mermaid` in every build) and the `.docx`-only diagram label.
- `pumpflow/docs/*.md`: "PumpLab" → "PumpFlow" where the current app is meant; leave
  clearly historical mentions.
- Pages listed by sprint 1 with broken links on the reading paths (README, overview,
  index, concepts, training, web, RUN_AND_TEST).

## Reuse
- Sprint-3 rows of `audit.md`.
- Sources of truth: `pump/standards/api610.toml` and `clients/*.toml` (`verified`,
  `unverified`, `performance_unverified`); `docs/changes/*/README.md` status lines;
  `.github/workflows/pages.yml` (site root and `app/`); report modules under
  `pump/utilities/`.

## Tests
Re-run linkcheck and the unsuppressed-reference build; the counts in `audit.md` for
reading-path pages go to zero.

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
sphinx-build -b linkcheck docs docs/_build/linkcheck || true
sphinx-build -b html docs "$TMPDIR/xref" -D suppress_warnings= 2> "$TMPDIR/xref.log" || true
grep -rn "<owner>" README.md docs/*.md && exit 1 || true
pytest tests/test_design_tokens.py
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt README.md docs pumpflow/docs
```
Record the new linkcheck and reference-warning counts in `audit.md`.

## Definition of done
Sprint-3 rows fixed or moved to "deferred" with a reason; no broken link or missing
reference on the reading paths; every standards sentence states verified vs provisional.

## Assumes
Sprint 2: one introduction and correct install commands in README, overview, index.
