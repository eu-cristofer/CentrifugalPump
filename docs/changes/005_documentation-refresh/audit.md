# Documentation audit: 005 documentation refresh

Sprint 1 output. Audit date 2026-12-03, branch `docs/documentation-refresh`, base `origin/main` 41682b4.
Site: https://eu-cristofer.github.io/CentrifugalPump/ (web app at https://eu-cristofer.github.io/CentrifugalPump/app/).

## How to use this file

- Each finding has an ID (F-01, F-02, …) and a target sprint. Line numbers refer to the base commit.
- When a later sprint fixes a row, start the **fix** cell with `fixed (sprint N)` and keep the original text.
- If a row cannot be fixed, write `deferred: <reason>` in the fix cell. Sprint 8 moves deferred rows to `docs/changes/NEXT_STEPS.md`.
- Do not renumber rows. Add new findings at the end of their sprint group with the next free ID.

## 1. Baseline

| Measure | Value |
|---|---|
| Strict build (`sphinx-build -W -b html docs …`) | passes, 0 warnings |
| Content pages | 70 (98 HTML files including `_modules`) |
| Hidden reference warnings (`-D suppress_warnings=`; `conf.py` normally suppresses `myst.xref_missing`) | 30 |
| linkcheck: working | 35 |
| linkcheck: redirected | 2 (pint.readthedocs.io, pyodide.org → `/en/stable/`) |
| linkcheck: "broken" | 1 (`app/` in `docs/index.rst:12`; it exists only on Pages and is live) |
| linkcheck: unchecked anchors | 7 |
| Unknown URL on Pages | HTTP 404, generic GitHub Pages page (no `404.html` in the build) |
| Sidebar | 10 captions, about 75 entries; historical pages take up most of it |
| Logo / favicon / meta description | none / none / none |
| Source link | "View this page" (`.txt` source) only; no edit-on-GitHub link |

Not verified by this audit (no browser available): search quality, mobile layout, dark mode, and whether the web app links back to the docs. These are checked in the sprint 8 reader journeys.

**After sprint 3:** hidden reference warnings 30 → 17, none on the reading paths (the rest are history pages, F-46–F-50); linkcheck 48 working, 0 redirected, 0 broken, 1 ignored (`app/`), 7 unchecked anchors (history pages and `api/pumpflow`, F-57).

**Sprint 7 contrast (WCAG, light mode, from `pump.design` values):** links `accent` on `surface` 5.2:1, hover `accent-hover` 6.1:1, body text 13.0:1, secondary text 5.9:1, headings `title-bg` 11.6:1, code text on `mono-bg` 12.2:1, table text on `surface-muted` 11.6:1 — all above 4.5:1.  Dark mode: `accent` on Furo's dark background is 3.5:1 (below 4.5:1), so dark mode keeps Furo's palette.  Screenshots were not taken by the agent (no browser); the owner reviews the pilot in a local build.

Pages reviewed in detail: `README.md`, `docs/README.md`, `docs/index.rst`, `docs/overview.md`, `docs/RUN_AND_TEST.md`, `docs/BUILD.md`, `docs/web.md`, `docs/ARCHITECTURE.md`, `docs/concepts/*.md`, `docs/training/*.md`, `docs/api/pump.rst`, `docs/api/pumpflow.rst`. Historical pages (ADRs, sprints, `archive/2026-12-16_001_masterpiece`, product, reviews, `REMOVAL_MAP`) were checked through the build and linkcheck output only.

## 2. Findings

Columns: `ID | file:line | problem | reader impact | source checked | fix | sprint`.

### Sprint 2: setup, safety and one introduction

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-01 | README.md:29–31 | Tells every reader to clone the data repo and run `../CentrifugalPump-data/check.sh` before merging. The data repo is private. | Outside readers follow steps they cannot complete. | Workspace policy (private data repo is maintainer-only) | fixed (sprint 2) — Move to a short "Maintainers" note. | 2 |
| F-02 | README.md:173 | Presents `PUMP_LEAK_SKIP=1 git push …` as a normal option. | Encourages bypassing the leak guard in the public repo. | Project policy: the bypass is for the private archive only, never this repo | fixed (sprint 2) — State that it is never used for this repo. | 2 |
| F-03 | README.md:177–182 | An orphan web-build code block with no heading at the end of the file, after "Leak guard". | Readers cannot tell what it is for. | README.md | fixed (sprint 2) — Move it under a web-app heading. | 2 |
| F-04 | README.md:64 | GUI install is `pip install PySide6 matplotlib numpy`, not the `gui` extra. | Misses pyqtgraph; drifts from `pyproject.toml`. | pyproject.toml `gui` extra | fixed (sprint 2) — `pip install -e ".[gui]"`. | 2 |
| F-05 | docs/overview.md:17, 52 | Same ad-hoc install. | Same as F-04. | pyproject.toml | fixed (sprint 2) — Use the `gui` extra. | 2 |
| F-06 | docs/RUN_AND_TEST.md:76, 285, 299 | Same ad-hoc install. | Same as F-04. | pyproject.toml | fixed (sprint 2) — Use the `gui` extra. | 2 |
| F-07 | docs/BUILD.md:46 | `pip install PySide6 pyqtgraph` instead of the extra. | Drifts from the manifest. | pyproject.toml | fixed (sprint 2) — Use the `gui` extra. | 2 |
| F-08 | docs/index.rst:4–10 | Introduction covers only `pump/` and the PySide6 workbench; the web app is a single later line (12). | Visitors miss the fastest way in. | Landing page HTML; pages.yml | fixed (sprint 2) — One introduction: library, desktop app, web app. | 2 |
| F-09 | README.md:10; docs/README.md:7; docs/ARCHITECTURE.md:37 | "`.docx` reporting". | Undersells the reports (Word, LaTeX/PDF, HTML, Annex M summary in docx/tex/pdf/xlsx). | pump/utilities/report.py, report_latex.py, report_html.py, test_summary.py | fixed (sprint 2) — Name all formats. | 2 |
| F-10 | docs/overview.md:70; docs/README.md:42 | Diagram node "ReportGenerator (.docx)". | Same as F-09. | Same as F-09 | fixed (sprint 2) — Rename the node. | 2 |
| F-11 | docs/README.md:37 | "7 widget nodes". | Wrong count. | pumpflow/nodes/registry.py `_CLASSES` (18) | fixed (sprint 2) — Remove the count. | 2 |
| F-12 | docs/README.md:50 | "11 passing tests" with `tests/test_pump_smoke.py`. | Stale. | tests/ | rejected (sprint 2): tests/test_pump_smoke.py does collect 11 tests; the claim was removed with the rest of the old hub anyway — Point to RUN_AND_TEST. | 2 |
| F-13 | docs/README.md:28 | "UI As-Built Register" row has no link. | Dead entry. | docs/README.md | fixed (sprint 2) — Link UI_SPEC or drop it. | 2 |
| F-14 | docs/README.md | Excluded from the site but acts as the GitHub doc hub; lists the 2026-07-13 review as "start here". | Two competing entry points; old review presented as current. | docs/conf.py exclude_patterns | fixed (sprint 2) — Reduce to a pointer to the site. | 2 |
| F-15 | docs/overview.md:3–7 | Links ARCHITECTURE and RUN_AND_TEST as GitHub URLs; both are site pages. | Readers leave the site. | Built page list | fixed (sprint 2) — Relative doc links. | 2 |

### Sprint 3: claims, names, URLs and broken links on reading paths

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-16 | README.md:97 | "configured for Read the Docs via `.readthedocs.yaml`"; the file was removed. | Wrong host. | CHANGELOG.md:43; .github/workflows/pages.yml | fixed (sprint 3) — Say GitHub Pages via `pages.yml`. | 3 |
| F-17 | README.md:157 | "In progress: 003_public-split". | Stale status. | docs/archive/2026-12-16_003_public-split/README.md:13 ("ready to archive") | fixed (sprint 3) — Link NEXT_STEPS instead of hand-written status. | 3 |
| F-18 | README.md:160; docs/web.md:73–74 | `https://<owner>.github.io/…` placeholders. | Not clickable. | pages.yml; live site | fixed (sprint 3) — Real URLs. | 3 |
| F-19 | README.md:15–19 | "8-hour sprints (docs/sprints/README.md)". | Old planning method; current work is `docs/changes/`. | AGENTS.md | fixed (sprint 3) — Describe `docs/changes/`; mark `docs/sprints/` as history. | 3 |
| F-20 | README.md:148–151 | Lists only the 10th edition and mechanical-run limits as open; vibration limits of the 11th and 12th (incl. high-speed) are also unverified. | Overstates verified coverage. | pump/standards/api610.toml:208, 220, 306, 318 (`verified = false`); :87 (8th vibration verified) | fixed (sprint 3) — Add 11th/12th vibration to the open list. | 3 |
| F-21 | README.md:148–151; docs/training/README.md:30–33 | README names only N-553 rev E; training says rev D and E were checked. Consistent with the data (overlay encodes rev E; rev D checked, differs on NPSH), but the README does not say which revision the overlay encodes. | Readers may apply the overlay to a rev D datasheet. | pump/standards/clients/n553.toml:1–13 | fixed (sprint 3) — Say the overlay encodes rev E. | 3 |
| F-22 | docs/overview.md:74–75 | Mermaid "renders on Read the Docs … locally a fenced code block". | False: it renders in every build. | docs/conf.py (`sphinxcontrib.mermaid`, `myst_fence_as_directive`) | fixed (sprint 3) — Delete the sentence. | 3 |
| F-23 | pumpflow/docs/index.md:1,7; data_formats.md:3,8; architecture.md:3 | "PumpLab" for the current app. | Two product names. | pumpflow/app.py:51; web/src/App.tsx:191 | fixed (sprint 3) — "PumpFlow"; keep historical mentions (§3). | 3 |
| F-24 | docs/web.md:3, 62 | Links to excluded `archive/2026-12-16_002_web/README` and `MOTIVATION`. | Dead links. | Hidden xref warnings | fixed (sprint 3) — GitHub URLs. | 3 |
| F-25 | docs/training/README.md:6, 12 | Links `../../use_cases/` and the TR-01 notebook, outside the site. | Dead on Pages. | Hidden xref warnings | fixed (sprint 3) — GitHub `blob/main/use_cases/…` URLs. | 3 |
| F-26 | docs/ARCHITECTURE.md:37, 38, 40, 80, 82, 83, 295 | Relative links to source folders. | Dead on the site. | Hidden xref warnings | fixed (sprint 3) — GitHub `tree/main/…` URLs. | 3 |
| F-27 | docs/RUN_AND_TEST.md:142, 200, 313 | Links to `../pumpflow/docs/data_formats.md` and `../pumpflow/docs/index.md`, outside the site. | Dead links in the tutorial. | Hidden xref warnings; grep | fixed (sprint 3) — GitHub URLs. | 3 |
| F-28 | docs/RUN_AND_TEST.md:33 | Anchor `#coupling-dependencies-risk-spots` unchecked. | May land at page top. | linkcheck | fixed (sprint 2) — Verify; fix. | 3 |
| F-29 | docs/ARCHITECTURE.md:52; docs/web.md:3 | Redirecting pint / pyodide links. | Extra hop. | linkcheck | fixed (sprint 3) — Use `/en/stable/`. | 3 |
| F-30 | docs/index.rst:12 | linkcheck reports `app/` broken (exists only on Pages). | Noise hides real breaks. | Live site | fixed (sprint 3) — `linkcheck_ignore` for `app/`. | 3 |
| F-31 | (decision) | Source-folder links on historical pages (F-46–F-50). | — | — | fixed (sprint 3) — Fix only reading paths in sprint 3; historical pages deferred. | 3 |
| F-65 | docs/ARCHITECTURE.md:81, 83 | "Seven `BaseNode` widgets" and `mathx.py` "(not yet in `pump`)". | Stale architecture facts. | pumpflow/nodes/registry.py (18); pumpflow/mathx.py docstring (shim; ADR 0009) | fixed (sprint 3) — 18 kinds; mathx is a re-export shim of `pump.fitting`. | 3 |
| F-66 | pumpflow/README.md:18–29 | Install steps check out a branch `orange` that no longer exists, tell readers to "drop this package at the repo root", and install PySide6 by hand. | The package README's install fails. | pyproject.toml `gui` extra; repo layout | fixed (sprint 3) — `pip install -e ".[gui]"` then `python -m pumpflow`. | 3 |
| F-67 | pumpflow/docs/architecture.md:4 | "only `binding.py` is allowed to import from `pump`"; binding is now a package. | Stale path. | pumpflow/binding/ | fixed (sprint 3) — "the `binding/` package". | 3 |

### Sprint 4: navigation and site features

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-32 | docs/index.rst | 10 captions, about 75 sidebar entries; history dominates. | Guide, concepts and training hard to find. | Published sidebar | fixed (sprint 4) — Four reader groups. | 4 |
| F-33 | docs/index.rst (`001_masterpiece` glob) | Sprint pages sort 1, 10, 11, …, 2, 3. | History out of order. | Published sidebar | fixed (sprint 4) — Explicit order. | 4 |
| F-34 | docs/archive/2026-12-16_001_masterpiece/README.md | "Loop Protocol" is a separate sidebar entry. | Clutter. | Published sidebar | fixed (sprint 4) — List the README once. | 4 |
| F-35 | docs/conf.py | No edit-on-GitHub link. | Hard to report or fix errors. | Published HTML | fixed (sprint 4) — Furo `source_repository` / `source_branch` / `source_directory`. | 4 |
| F-36 | (build) | No `404.html`. | Lost readers get no way back. | Live /CentrifugalPump/no-such-page/ | fixed (sprint 4) — 404 page that works under the sub-path. | 4 |
| F-37 | docs/conf.py | No meta descriptions. | Poor search and link previews. | Published HTML | fixed (sprint 4) — Per-page descriptions on main pages. | 4 |
| F-39 | web app | Link from `/app/` back to the docs not known (not verified inside the app). | App users cannot find help. | Live `/app/` loads | deferred: the app has no link to the docs (web/src has none); adding one is a code change in web/. docs/web.md now tells app users to bookmark the docs address (sprint 4) — Verify; if missing, deferred (code change in `web/`); docs/web.md notes the docs URL. | 4 |

### Sprint 5: concept and training pages

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-41 | docs/concepts/*.md | No links to other concepts, training lessons or notebooks; no "See also". | Dead ends. | Matrix §4 | fixed (sprint 5) — Add "See also". | 5 |
| F-42 | docs/concepts/*.md | API names are backticked code, not links to `api/pump`. | Cannot jump to the reference. | Matrix §4 | fixed (sprint 5) — MyST `{py:class}` / `{py:meth}` roles. | 5 |
| F-43 | docs/concepts/acceptance-tolerances.md; mechanical-run.md | No assumptions/limits section. | Limits hidden in prose. | Matrix §4 | fixed (sprint 5) — Add one. | 5 |
| F-44 | docs/concepts/vibration.md | No note that 11th/12th vibration limits (incl. high-speed) are unverified. | Witnesses may trust provisional limits. | api610.toml:208, 220, 306, 318 | fixed (sprint 5) — Add a provisional note; check mechanical-run.md too. | 5 |
| F-45 | docs/concepts/affinity.md:25 | Table label "Breaking power". | Non-standard term (brake power / power input). | affinity.md | fixed (sprint 5) — Label wording only; `breaking_power` stays. | 5 |
| F-51 | docs/training/README.md | "Before you start" omits system-curve, viscosity, vibration; no order or prerequisites per module. | No learning path. | Matrix §4 | fixed (sprint 5) — Learning-path table. | 5 |
| F-52 | docs/training/TR-01, TR-02 | No limits section; no "See also". | As F-41/F-43. | Matrix §4 | fixed (sprint 5) — Add both. | 5 |
| F-53 | docs/training/*.md | Steps do not link the concept pages they rely on. | Lost context. | Matrix §4 | fixed (sprint 5) — Link each step. | 5 |

### Sprint 6: API reference

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-54 | docs/api/pump.rst | Six section headings with no introduction. | Readers do not know where to start. | pump.rst | fixed (sprint 6) — One or two sentences each. | 6 |
| F-55 | docs/api/pumpflow.rst | Only `signals`, `sample_data`, `persistence`, `nodes.base`; missing `engine`, `webapi`, `binding`, `export_cli`. | Key boundaries undocumented. | pumpflow.rst | fixed (sprint 6) — Add them. | 6 |
| F-56 | docs/api/pumpflow.rst:23–25 | Says concrete nodes subclass Qt dialogs and cannot be imported under mocked Qt. Stale: `BaseNode` imports no Qt (pumpflow/nodes/base.py:15–28); nodes import Qt only in `create_dialog`. | Misleads about the architecture. | pumpflow/nodes/base.py; tests/test_qt_free_engine.py | fixed (sprint 6) — Correct the text; document node classes if they import cleanly. | 6 |
| F-57 | docs/api/pumpflow.rst | Unchecked anchor `#pump.utilities.pressure.Pressure`. | Possible dead jump. | linkcheck | fixed (sprint 6) — `:py:class:` role. | 6 |
| F-58 | 24 modules (pump, unit_conversion, pressure, constants, quantity_io, point, fitting, viscosity, trim, acceptance, npsh, mechanical_run, system_curve, operating_point, catalogue, compare, vibration, test_summary, annex_m_charts, design, signals, sample_data, persistence, nodes.base) | First docstring line is only the module name. | API pages open with a bare word. | Module docstrings | fixed (sprint 6) — One-line summary each. | 6 |
| F-59 | pump/performance_curve.py | First docstring line "peroformance_curve" (misspelt). | Looks careless. | Module docstring | fixed (sprint 6) — Real summary. | 6 |
| F-60 | pump/utilities/report.py | No module docstring. | Empty page header. | report.py | fixed (sprint 6) — Add one. | 6 |
| F-61 | pump.design.rgba_hex; pumpflow.persistence.write_json; pumpflow.nodes.base.BaseNode | Public objects without docstrings. | Undocumented entries. | Introspection | fixed (sprint 6) — Add docstrings. | 6 |

### Sprint 7: identity

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-38 | docs/conf.py:86–87; docs/_static | No logo or favicon; brand is plain text; no token colours. | The site does not look like PumpFlow. | Identity inventory §3 | fixed (sprint 7) — Logo/favicon from the generated impeller icon; token CSS. | 7 |
| F-63 | web/public/icon.svg | Generated icon is git-ignored (.gitignore:238); the docs need a build step to reuse it. | Affects F-38. | tokens.mjs:72–81 | fixed (sprint 7) — Run `node web/scripts/tokens.mjs` before Sphinx in CI and Pages. | 7 |

### Sprint 8: verification

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-40 | (site) | Search, mobile layout and dark mode not verified. | Unknown. | — | Reader journeys. | 8 |

### Deferred

| ID | file:line | problem | reader impact | source checked | fix | sprint |
|---|---|---|---|---|---|---|
| F-46 | docs/REMOVAL_MAP.md:105, 118, 162 | Links to `../use_cases/README.md` (outside the site) and a missing DEV_JOURNEY anchor. | Historical page. | Hidden xref warnings; grep | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: off the reading paths | deferred |
| F-47 | docs/adr/0007…:11; adr/0013…:6 | Links to `../../pumpflow/binding.py` and excluded `archive/2026-12-16_002_web/*`. | Dead on the site. | Hidden xref warnings | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: ADRs are records | deferred |
| F-48 | docs/product/audience.md:3, 26, 31, 54; product/use-cases.md:3, 32 | Links to source folders; unchecked anchor `#repo-vs-spec-discrepancy`. | Dead on the site. | Hidden xref warnings; linkcheck | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: historical spec (use-cases stays on the reading path but its links are to source) | deferred |
| F-49 | docs/sprints/README.md:7; sprint-01…:11; sprint-06…:9 | Links to `tests/…` and `../../README.md`. | Dead on the site. | Hidden xref warnings; grep | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: history | deferred |
| F-50 | adr/0001:6, adr/0003:6, adr/0010:14 | Unchecked anchors. | Low. | linkcheck | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: history | deferred |
| F-62 | docs/conf.py | `myst.xref_missing` suppressed, so broken references stay hidden. | Regressions unnoticed. | Unsuppressed build | fixed (sprint 7): history pages excluded from the site (owner decision); xref suppression removed — deferred: unsuppress once F-46–F-50 are fixed | deferred |
| F-64 | tools/hooks/pre-push:19–20 | When the word list is missing, the hook suggests `PUMP_LEAK_SKIP=1` to bypass the scan, contradicting the README rule (never for this repo). | Contributors are steered to the bypass. | tools/hooks/pre-push; README.md "Leak guard" | deferred: code change (hook message), found in sprint 2 | deferred |

## 3. Identity inventory (facts)

- **Names:** "CentrifugalPump" is the repo, the Sphinx `project` and `html_title` (docs/conf.py:14, 86) and the package `centrifugal-pump` (pyproject.toml:6). "PumpFlow" is the desktop window title (pumpflow/app.py:51), the welcome title (pumpflow/welcome.py:169), the web header (web/src/App.tsx:191) and the web manifest name (web/scripts/tokens.mjs:84).
- **Subtitle:** "API 610 Pump Performance Workbench" (pumpflow/app.py:51; pumpflow/__init__.py:2).
- **Legacy "PumpLab":** current-app uses in F-23. Historical uses to keep: docs/product/audience.md:4, 55; docs/sprints/sprint-00-product-context.md:25; pumpflow/docs/RELEASE_NOTES.md:1; AGENTS.md:116.
- **Tokens:** pump/design/tokens.json (name "PumpFlow", version 2, light theme only); sans stack `"Segoe UI", Inter, "Helvetica Neue", Arial, sans-serif`. The web header uses `--title-bg` / `--title-text` (web/src/App.css:66–67). Rules and contrast floors: docs/design-system.md.
- **Icon:** impeller (ring, four curved vanes, hub; title-text on title-bg) generated by web/scripts/tokens.mjs:72–81 into web/public/icon.svg (git-ignored, .gitignore:238); web favicon (web/index.html:8) and manifest.
- **External brand book:** the "PumpFlow design-system artifact" (docs/design-system.md:8, 96–100) is not in the repo.
- **Licence:** Apache 2.0 (LICENSE); §6 grants no trademark rights. No NOTICE, TRADEMARK or brand file; no ™ or ®.
- **docs/_static/:** only `.gitkeep` tracked; `html_static_path = ["_static"]` (docs/conf.py:87). Untracked `pump_types/*.svg` in another checkout: owner work, out of scope.

## 4. Page-quality matrix (concepts and training)

| Page | Lines | See also | Limits section | Concept links | Training links | API refs | Provisional mentions |
|---|---|---|---|---|---|---|---|
| concepts/acceptance-tolerances | 159 | no | no | 0 | 2 | 0 | 6 |
| concepts/affinity | 68 | no | yes | 0 | 0 | 1 | 0 |
| concepts/head-components | 62 | no | yes | 0 | 0 | 1 | 0 |
| concepts/mechanical-run | 126 | no | no | 0 | 0 | 1 | 3 |
| concepts/npsh | 70 | no | yes | 0 | 0 | 1 | 1 |
| concepts/system-curve | 73 | no | yes | 0 | 0 | 1 | 0 |
| concepts/vibration | 76 | no | yes | 0 | 1 | 0 | 0 |
| concepts/viscosity | 58 | no | yes | 0 | 0 | 1 | 0 |
| training/README | 37 | no | – | – | 4 | 0 | 1 |
| training/TR-01 | 407 | no | no | 0 | 2 | 0 | 1 |
| training/TR-02 | 67 | no | no | 0 | 3 | 0 | 1 |
| training/TR-03 | 201 | no | yes | 0 | 5 | 0 | 5 |

## 5. Deferred

F-46–F-50 and F-62 (table above). F-39 becomes deferred if the app has no docs link. Sprint 8 copies all deferred rows into `docs/changes/NEXT_STEPS.md`.

## 6. Built page list (70 content pages)

<details>
<summary>Show the 70 pages</summary>

- **root (14):** index, overview, ARCHITECTURE, BUILD, RUN_AND_TEST, web, UI_SPEC, design-system, multi-unit-philosophy, DEV_JOURNEY, REMOVAL_MAP, genindex, search, py-modindex
- **adr/ (14):** README, 0001–0013
- **api/ (2):** pump, pumpflow
- **changes/ (17):** NEXT_STEPS; 001_masterpiece/{MOTIVATION, README, sprint-1 … sprint-14}
- **concepts/ (8):** acceptance-tolerances, affinity, head-components, mechanical-run, npsh, system-curve, vibration, viscosity
- **product/ (2):** audience, use-cases
- **reviews/ (1):** 2026-07-13-next-gen-code-review
- **sprints/ (8):** README, sprint-00 … sprint-06
- **training/ (4):** README, TR-01, TR-02, TR-03

Total: 14 + 14 + 2 + 17 + 8 + 2 + 1 + 8 + 4 = 70.

</details>

## 7. Final numbers and reader journeys (sprint 8, 2026-12-04)

### Baseline vs final

| Measure | Sprint 1 | Final |
|---|---|---|
| Strict build (`sphinx-build -W`) | passes | passes, and `myst.xref_missing` is no longer suppressed |
| Hidden reference warnings | 30 | 0 (history pages left the site; links to the repository use GitHub URLs) |
| Content pages on the site | 70 | 28 (+ `404.html`) |
| linkcheck | 35 working, 2 redirected, 1 broken (`app/`), 7 unchecked anchors | 66 working, 0 redirected, 0 broken, 1 ignored (`app/`), 25 unchecked page-local anchors |
| Internal links inside articles | not measured | 0 broken (scripted check of every built page, anchors included) |
| Sidebar | 10 captions, about 75 entries | 3 groups, 23 entries |
| Logo / favicon / meta description | none / none / none | PF logo + welcome-style band / impeller / on 18 pages (landing page, overview, web, tutorial, concepts, training, API) |
| Source link | "View this page" only | "Edit this page" on GitHub on every page |
| Unknown URL | generic GitHub 404 | `404.html` with links home (rewritten to the `/CentrifugalPump/` sub-path) |

### Screenshots (Microsoft Edge, headless, 1400 px wide)

Taken from the local build served under `/CentrifugalPump/`: landing page in light and dark,
TR-01 (tables, code chips, scope list) in dark, and the concept page for NPSH in light.  The
header band and PF logo render identically in light and dark mode.  A 390 px phone-width
render reflows to one column and shows the hamburger menu; the page itself is not wider than
the window (measured: `scrollWidth` = `clientWidth`).  One finding came out of the
screenshots and was fixed in this sprint: the landing page repeated the sidebar's section
lists in its body, burying "Choose your path"; the three body lists are now hidden.

### Tests (Windows, sprint 8)

Full suite, mypy (29 files) and black on the CI-listed files pass.  One unrelated failure:
`tests/test_webapi.py::test_imports_and_evaluates_without_qt` when pytest is started with
the interpreter directly (a cp1252 console-encoding error in the test's child process); it
fails the same way on a clean `origin/main` and passes under `conda run` or `PYTHONUTF8=1`,
so it is recorded in NEXT_STEPS §6, not fixed here.

### Reader journeys

Counted on the built site by following links inside the article body, starting at the
home page (the sidebar reaches every listed page in one click from any page):

| Journey | Steps | Clicks from the home page |
|---|---|---|
| 1. First-time browser user | home → web app (link) → TR-02 (witnessing in the browser) → web guide | web app 1 · TR-02 1 · web guide 2 |
| 2. Desktop user | home → Overview (install with `.[gui]`) → `python -m pumpflow` → TR-01 | install 1 · TR-01 1 |
| 3. Python developer | home → Run & test tutorial → `pytest` → API reference → concept page | tutorial 1 · API 1 · NPSH concept 2 |

Docs-only problems found and fixed: the duplicated section lists on the landing page.
Problems not fixed (need a code change, see NEXT_STEPS §6): the web app has no link back to
these docs (journey 1 ends at the app), and the leak hook's message still names the bypass.

### Post-merge checklist (owner)

1. The **Pages** workflow is green (it runs `node web/scripts/tokens.mjs`, then Sphinx `-W`,
   the web build and the leak scan).
2. On <https://eu-cristofer.github.io/CentrifugalPump/>: the **PF logo and header band**,
   the browser-tab **impeller**, the **site title** "PumpFlow", **search** (try "affinity"),
   the **Edit this page** link, and dark mode.
3. An unknown address (for example `/CentrifugalPump/no-such-page/`) shows the new **404
   page** with working links; `/CentrifugalPump/app/` still opens the web app.
4. Old history addresses (`/adr/…`, `/sprints/…`, `/changes/…`) now end at the 404 page:
   expected.
5. The leak scan step of the Pages run reports clean.
6. Branch `feat/pump-type-visual-guide` still carries the docs-plan commit
   `1722d23`: rebase it onto `main` before its own PR.
