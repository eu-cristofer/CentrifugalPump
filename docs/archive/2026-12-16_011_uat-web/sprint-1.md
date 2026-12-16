# Sprint 1 — roteiro de UAT do PumpFlow web

## Goal
A Portuguese guideline at `docs/uat/roteiro-uat-web.md`, linked from `docs/index.rst`
("Engineering & training"), with:

1. **Objetivo e escopo** (out of scope: desktop, LaTeX/PDF, engineering validation of the
   standards).
2. **Preparação:** published app, browser, "Ready offline", version under test (date and
   `main` commit), where to get the test files.
3. **Como executar e registrar:** Aprovado / Reprovado / Bloqueado, evidence, defect
   severity (crítica, alta, média, baixa).
4. **Casos de teste**, tables with ID, passos, resultado esperado, resultado:
   open / save / reopen; undo and redo; Docs link; install and work offline; the witness
   flow (rated point, test points, correction, curve fit, API 610 check, NPSH, mechanical
   run, verdicts); Point, Impeller Trim, System Curve, Operating Point, Pump Selection;
   chart zoom in/out, pan, reset, Ctrl/⌘ + wheel, Save PNG; export to Word, HTML / Print to
   PDF and Excel summary; invalid input gives a clear message and no crash.
5. **Critérios de aceite:** every case run; no open crítica or alta defect; every verdict
   as expected.
6. **Registro de defeitos** and **termo de aceite** (blank tables, signature lines).

## Files
`docs/uat/roteiro-uat-web.md` (new), `docs/index.rst`, `CHANGELOG.md`.

## Reuse
`docs/web.md`, `docs/UI_SPEC.md` §13, `docs/training/TR-02-witness-with-the-browser.md`.
Test data: the welcome-screen examples (`pumpflow/examples/`), `examples/user/*.pumpflow`
(P-9001A, P-9001B, P-9010A, P-9011A), `examples/catalogue/*.pumpcurve.json`.  No real tags,
vendors or documents.  Button and field names exactly as in `web/src/`.

## Tests
Run the cases in a browser against a local build; correct every expected result that
differs.  Cases that cannot be automated (offline install, trackpad, Word layout) are named
in the pull request as not tried.

## Acceptance
`sphinx-build -W -b html docs docs/_build/html`; the leak scan of the repository and of the
built site.

## Definition of done
Page written and checked, index and CHANGELOG updated, pull request opened.  The owner
merges.

## Assumes
The web app of 010_web-gaps, Pump Selection included (PR #32).  While #32 is open the branch
sits on it; retarget to `main` after it merges.
