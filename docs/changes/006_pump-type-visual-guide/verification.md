# Delivery verification — 2026-12-03

Final acceptance passed; project ready to archive on explicit request.
Tested code revision: `8e54c0b` on `feat/pump-type-visual-guide`.

## Executed gates

- Full Python suite: **1046 passed, 8 skipped, 1 warning**, 861.56 seconds.
  The eight skips are existing POSIX-only hook/snapshot checks on Windows;
  required guide GUI tests executed. The warning is Jupyter/Windows event-loop
  compatibility, not a failed test. The successful run used `pytest -x` and
  reached 100%; no failures caused early termination.
- Seven new Python catalog/UI/gallery/test files: Black passes. Mypy checks
  30 library source files successfully. Package build and Sphinx `-W` pass.
- Final web check: 31 files, 235 tests, TypeScript and ESLint pass. Two workers
  avoid Windows process startup timeouts without omitting checks.
- Vendor refreshed using `pump` Python; all 11 public parity cases match;
  `/app/` production build succeeds. Git Bash requires `MSYS_NO_PATHCONV=1`
  to preserve that deployment base value.
- Private aggregate comparison exits 0 with the editable public checkout.
  No private identifiers/results copied and no expectations regenerated.
- Final browser smoke repeats selection, measurement view, Portuguese, keyboard
  and focus, 390×844 layout and request-blocked cached reload at `/app/`.
  Page errors: none. See [web record](web-verification.md) for method/limitations.
- Native Windows Qt rendering, Escape/focus and inherited-empty browsing were
  executed through QTest; screenshot inspected. See [desktop record](desktop-verification.md).
- Sprint 5: 33 selected tests passed including existing notebooks; a Windows
  event-loop compatibility warning did not indicate a test failure.
- Rendered Sphinx HTML in Edge: all 18 code sections and 36 SVG images loaded.
- Final explicit-public-path leak scan and whitespace check passed.

## Scope audit

18 codes, five original **generic** diagrams, bilingual presentation and separate
construction/measurement groups. Canonical packaged assets load from an extracted
wheel independently of checkout. Existing vibration mapping, acceptance engine
and settings codec are unchanged from baseline `41682b4`. Owner SVGs remain
untracked/untouched. No private source, licensed figure or standard passage used.

The existing web-save fixture has a working-copy status change after test runs,
but Git reports no content diff; it is excluded from project commits rather than
overwritten. This is not an expected-verdict change.

## Evidence limits

References stay `code-recorded-unverified`, not independent normative validation.
No HI crosswalk, exact subtype cutaways or surrounding-UI language redesign.
Desktop comparison uses a list and large preview; web uses cards. Documentation
gallery renders for HTML; non-HTML explanatory text remains. External docs may
be unavailable offline.

Rendered-browser testing uses real headless Edge plus request blocking after
service-worker caching; it does not claim a physical network disconnect or human
usability evaluation. External feedback is pending, not a release prerequisite.
Initial full pytest timed out without a result; the background rerun subsequently
completed successfully. No push or archive operation was performed.
