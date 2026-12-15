# Web verification — sprint 3, 2026-12-03

- `npm --prefix web run check -- --maxWorkers=2`: 31 files, 235 tests pass,
  including 14 guide cases; TypeScript and ESLint pass. Two workers avoid local
  Windows process-start timeouts; no checks are omitted.
- Targeted Python catalog/assets/Qt-free/persistence: 51 tests pass; mypy passes.
- Vendored wheel refreshed with the verified `pump` interpreter; parity passes
  all 11 public reference projects without differences.
- Production built with `PUMPFLOW_BASE=/app/` and `MSYS_NO_PATHCONV=1` (Git Bash
  otherwise rewrites the environment value into a Windows path).
- Real Edge browser, driven through temporary Playwright tooling: loaded public
  sample, selected OH2 through comparison, inspected measurement labels, switched
  to Portuguese, used Enter/Escape and checked focus restoration, inspected a
  390×844 viewport screenshot. No browser page errors.
- After cache population and active service-worker control, blocked uncached
  page network requests, reloaded `/app/`, reopened the public sample and selected
  VS1 successfully from cached Python/catalog resources. No page errors.
  Playwright's `context.setOffline` initially rejected cached module requests in
  this Edge runtime; the successful check uses request-failure routing instead.
  This is an executed browser cache/reload check, not a claim of human testing
  or a physical network disconnect.

Canonical assets stay inside the cached project wheel. No runtime external
artwork requests or inline SVG DOM insertion. External documentation opens only
on explicit user action; its new page is delivered in sprint 5.
