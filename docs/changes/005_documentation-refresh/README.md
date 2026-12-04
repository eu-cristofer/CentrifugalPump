# 005_documentation-refresh — accurate docs in the PumpFlow identity

Makes the published documentation site accurate, easy to navigate, better to read and
visibly part of PumpFlow.  Content comes first: one consistent introduction, commands
that match the manifests, public setup separated from maintainer setup, and claims
checked against the code and the standards data.  Then the site is regrouped by reader
(get started, engineering and training, developer reference, project history) and gains
source links, a working 404 page and page descriptions; the concept, training and API
pages are improved; and the site is styled with the identity that already exists:
`pump/design/tokens.json` and the impeller icon built by `web/scripts/tokens.mjs`.
Reader journeys and a post-merge check of the deployed site close it.  No new logo,
palette, brand name or legal notice.

See [MOTIVATION.md](MOTIVATION.md) for the why, the decisions and the risks.

Status: active · Branch: docs/documentation-refresh · Baseline: origin/main 41682b4

# 005_documentation-refresh — Loop Protocol

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
    Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 005_documentation-refresh` or
   `/sprint-loop run 005_documentation-refresh`: the hosted drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `005_documentation-refresh sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 005_documentation-refresh`.

## Standing rules (every sprint)

- **Reuse the existing identity.**  Colours, fonts, spacing and radii come only from
  `pump/design/tokens.json`; the icon only from `web/scripts/tokens.mjs`.  No hex values
  outside generated files, no redrawn logo, no new palette.
- **Names.**  "PumpFlow" is the product, the desktop and web apps and this site (owner
  decision 2026-12-04: the site title is PumpFlow); "CentrifugalPump" is the project and
  repository, and `centrifugal-pump` the Python package of the `pump` library.  The
  subtitle stays "API 610 Pump Performance Workbench".
- **No legal additions.**  No `™`, `®`, trademark policy or `NOTICE` file without the
  owner's approval.  Third-party names (API 610, HI, client standards, Sphinx, Furo) only
  describe what they are.
- **Public repo.**  Nothing from the private data repo or the report toolkit: no real
  names, company logos, report forms or standard text.  Quote standards by clause number
  and short phrase only.  Leak-scan docs before each commit.
- **Docs only.**  No physics, verdict, report-template or app UI change; docstring wording
  may change, signatures and behaviour may not.  A doc error that is really a code error
  becomes an entry in `docs/changes/NEXT_STEPS.md`, not a fix here.
- **Keep URLs.**  Pages are not moved or renamed in this project.  Exception (owner,
  2026-12-03): the project-history pages are excluded from the site and stay in the repo.
- **Untracked `docs/_static/pump_types/`** is owner work of unknown origin: never stage,
  edit or delete it.
- **Gates.**  `sphinx-build -W -b html docs docs/_build/html` and
  `pytest tests/test_design_tokens.py` green after every sprint.

## Tracker

- [x] [Sprint 1 — Baseline and content audit (local and published site)](sprint-1.md) — done 2026-12-03
- [x] [Sprint 2 — Setup, safety and one introduction](sprint-2.md) — done 2026-12-03
- [x] [Sprint 3 — Claims, names and links](sprint-3.md) — done 2026-12-03
- [x] [Sprint 4 — Navigation and site features](sprint-4.md) — done 2026-12-03
- [x] [Sprint 5 — Concept and training page quality](sprint-5.md) — done 2026-12-03
- [x] [Sprint 6 — API reference quality](sprint-6.md) — done 2026-12-03
- [x] [Sprint 7 — Identity pilot: tokens, icon, two pages](sprint-7.md) — done 2026-12-03
  Owner review: PENDING (pilot pages: landing page and TR-01; build with
  `node web/scripts/tokens.mjs` then `sphinx-build -b html docs docs/_build/html`).
- [ ] [Sprint 8 — Roll out, reader-test and verify](sprint-8.md)
  BLOCKED: awaiting the owner's review of the sprint 7 identity pilot (sprint 8 Assumes).
