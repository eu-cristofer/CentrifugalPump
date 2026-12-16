# Sprint 2 — Setup, safety and one introduction

## Goal
A reader with no access to the private repos can install and run everything from the
public docs, maintainer-only steps are labelled as such, and the three introductions
tell the same story.

## Files
- `README.md`:
  - **Quickstart** for public users: `pip install -e ".[dev]"`, `pytest`; desktop
    `pip install -e ".[gui]"` then `python -m pumpflow`; web app link.
  - **Repositories** section moves under a "Maintainers" heading: the private data repo
    and `check.sh` are maintainer-only; public contributors do not need them.
  - **Leak guard:** keep install and CI behaviour; state that `PUMP_LEAK_SKIP=1` is never
    used for this public repo (it exists only for the private archive).
  - One three-part introduction: `pump/` library, PumpFlow desktop workbench, PumpFlow
    web app (offline, in the browser).
- `docs/overview.md`: same introduction and the same commands (`.[gui]`, `.[docs]`).
- `docs/index.rst`: same introduction (top paragraph only; the toctree is sprint 4).
- `docs/README.md`: becomes a short GitHub-facing pointer: the same introduction, a link
  to the published site and to `index.rst` sections; remove the stale "7 widget nodes"
  diagram and the "11 passing tests" claim.
- `docs/RUN_AND_TEST.md`, `docs/web.md`: only the install lines that sprint 1 flagged.

## Reuse
- `audit.md` findings assigned to sprint 2 (the fix column is the spec).
- Commands from `pyproject.toml` extras (`dev`, `gui`, `docs`, `xlsx`), `.github/workflows/ci.yml`
  and `web/package.json` scripts (Node 22, `vendor` needs the network).
- App naming from `pumpflow/app.py` window title and `web/scripts/tokens.mjs` manifest.

## Tests
Run every command a changed page shows that is runnable offline in the `pump` env
(`pytest -q`, `python -m pumpflow.export_cli --help`).

## Acceptance
```bash
sphinx-build -W -b html docs docs/_build/html
pytest tests/test_design_tokens.py
pytest -q
grep -n "PySide6 matplotlib numpy" README.md docs/*.md && exit 1 || true
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt README.md docs
```

## Definition of done
Sprint-2 rows in `audit.md` marked fixed; README, overview, index and docs/README share
one introduction; no install command contradicts `pyproject.toml`.

## Assumes
Sprint 1: `audit.md` exists with findings assigned to sprint 2.
