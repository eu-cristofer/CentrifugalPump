# 005_documentation-refresh — motivation

## The problem

The documentation is rich but hard to trust and hard to enter:

- **Three introductions disagree.**  `README.md`, `docs/README.md` and `docs/index.rst`
  describe the project differently; `docs/README.md` still says "7 widget nodes" while
  `pumpflow/nodes/registry.py` registers 18, and several pages present reports as
  `.docx`-only.
- **Public and maintainer setup are mixed.**  The README asks every reader to clone the
  private data repo beside this one, and lists the leak-guard bypass next to normal
  usage, while project policy forbids it for public pushes.
- **Commands drift from the manifests.**  Some pages install `PySide6` by hand instead of
  the `.[gui]` extra.
- **Claims age.**  Standards-verification sentences, project status labels and a
  placeholder Pages URL (`<owner>`) need checking against `pump/standards/*.toml`, the
  trackers and `pages.yml`.
- **Navigation mixes audiences.**  Sprints, reviews and records sit beside concepts and
  training, so a newcomer cannot tell learning material from history.
- **The site ignores the app's identity.**  A token-driven design system exists
  (`pump/design/tokens.json`, `docs/design-system.md`, the generated impeller icon) and
  the web app uses it, but `docs/conf.py` runs plain Furo with no logo or brand colours.
- **A green build hides broken references.**  `docs/conf.py` suppresses
  `myst.xref_missing`, so a passing `-W` build does not prove the links work.
- **The pages themselves need work, not just restyling.**  Concept and training pages
  vary in terms, limits and cross-links; API sections have no orienting text; the site
  lacks source links, a useful 404 under the Pages sub-path and page descriptions; and
  nothing checks the deployed site or what a real reader experiences.

## The approach

1. Measure first (baseline build, link check, unsuppressed reference warnings,
   screenshots of the local and the published site) and audit every claim against an
   executable source.
2. Fix content before style: setup and safety, one introduction, commands, claims, names.
3. Regroup the table of contents by reader without moving files; add site features.
4. Improve the concept, training and API pages.
5. Pilot the existing identity on two pages, then roll it out.
6. Walk three reader journeys; leave a checklist for the deployed site.

## Decisions

- 2026-12-03 — **Reuse, don't invent.**  Styling derives from `tokens.json` at build time;
  the docs icon is the one `web/scripts/tokens.mjs` generates.  No hand-copied colours.
- 2026-12-03 — **Names:** CentrifugalPump = project, site, library; PumpFlow = app.
- 2026-12-04 — **Names, revised (owner):** PumpFlow is also the site title and the
  landing page; CentrifugalPump stays the project, repository and package name.
- 2026-12-04 — **PF logo (owner):** the letters P and F built from Tetris pieces (each
  letter splits exactly into tetrominoes), generated as SVG at build time from two
  existing blue tokens; it heads the sidebar brand above the wordmark.  The impeller
  stays as the favicon.
- 2026-12-03 — **No trademark claims.**  No asset or file in the repo establishes a
  trademark; the Apache 2.0 licence (§6) grants no trademark rights.  No `™`/`®` or
  `NOTICE` without owner approval.
- 2026-12-03 — **Keep Furo** and its reading layout, accessibility and dark mode.  Light
  mode uses token colours; dark mode keeps Furo's palette with a contrast-checked accent
  (tokens define a light theme only).
- 2026-12-03 — **Icon build order (default):** run `node web/scripts/tokens.mjs` before
  Sphinx in the docs jobs (it uses only Node built-ins), rather than copying the icon's
  geometry into Python.
- 2026-12-03 — **No page moves**, so published URLs stay valid.
- 2026-12-03 — **Status colours** (`ok-green`, `reject-red`, `banner-*`) only in
  engineering-verdict examples, always beside the word PASS, FAIL or unverified.
- 2026-12-03 — **Site scope widened:** the project also improves concept, training and
  API pages, adds source links, a 404 page (`sphinx-notfound-page`, added to the `docs`
  extra) and page descriptions, and ends with reader journeys and a deployed-site check.
  Content changes precede styling, so the pilot styles final pages.
- 2026-12-03 — **Project history off the site (owner's decision).**  ADRs, sprint
  records, `archive/2026-12-16_001_masterpiece`, NEXT_STEPS, reviews, DEV_JOURNEY, REMOVAL_MAP and
  the product audience page stay in the repository but are excluded from the build; the
  landing page points to them on GitHub.  Their published URLs end at the 404 page.
  With them gone, every remaining cross-reference resolves, so `myst.xref_missing` is no
  longer suppressed: a broken internal link now fails the `-W` build.
- Open: the external "PumpFlow design-system artifact" (brand book) named in
  `docs/design-system.md` is not in the repo; it is a reference only if the owner provides
  it, and the repo's tokens stay the source of truth.

## Risks

| Risk | Mitigation |
|---|---|
| Unsuppressed checks surface many old broken links | Fix those on main reading paths; list the rest as deferred in NEXT_STEPS |
| Moving pages breaks published URLs | No moves in this project |
| Styling scope grows | Pilot on two pages, reviewed before roll-out |
| A doc error is really a code error | Separate NEXT_STEPS entry; docs state only verified behaviour |
| Polished pages make stale claims look authoritative | Content sprints precede the style sprints |
| Generated CSS or icon drifts from the tokens | Generated at build time, git-ignored, never edited |
| Confidential material reaches the public site | Leak scan of sources and built site before each commit |
