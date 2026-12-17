# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Fixed

- Leak scan: a plain-word entry is matched only as written, so compiled code no longer
  raises false alarms that stopped the site from publishing.  Entries with a digit or a
  separator still match without separators.

### Added

- UAT guide: three cases (UAT-36 to UAT-38) that open the BB2, BB5 and OH6 welcome examples and
  check their verdicts; the overlapping-new-nodes defect is recorded in the roadmap.
- Three welcome screen examples named by API 610 pump type: **BB2** (test with shut-off
  point and NPSH), **BB5** and **OH6** (both with a 4 h mechanical run).
- Documentation: a user acceptance testing guideline for the web app, in Portuguese
  (`docs/uat/roteiro-uat-web.md`), with 35 test cases on the public example files.
- Project **011_uat-web** registered (`docs/archive/2026-12-16_011_uat-web/`): a user acceptance
  testing guideline for the web app, in Portuguese.
- Web: **Pump Selection** works in the browser from curve files you pick; they are not saved
  in the project.  Every node kind now has a web form (010 sprint 3).
- Web: the curve charts have a zoom toolbar (zoom in, zoom out, pan, reset, save PNG) and
  Ctrl/⌘ + wheel zoom (010 sprint 4).
- Web: **Point**, **Impeller Trim**, **System Curve** and **Operating Point** can be edited
  in the browser, with their charts (010 sprint 2).
- Web: a **Docs** link in the top bar opens the documentation site (010 sprint 1).
- Web: the performance charts have **Reset zoom** and **Save PNG**, one image of all panes
  named after the pump tag (010 sprint 1).
- Web: successive edits of the same setting within 2 s are one undo step (010 sprint 1).
- Project **010_web-gaps** registered (`docs/archive/2026-12-16_010_web-gaps/`): docs link,
  chart PNG export and zoom reset, coarser undo, and web forms for the five node
  kinds that only the desktop edits.
- Docs: UI_SPEC §13, `docs/web.md` and TR-02 describe the resizable side panel, the
  web Performance Explorer and its `readout_q` setting; NEXT_STEPS §3d lists the five
  kinds still without a web form (009 sprint 4).
- Web: the Performance Explorer has a form: three linked panes (Q×H, Q×P, Q×η) with
  every fit and spline, measured and corrected points, Point markers, the rated flow,
  a legend that toggles series, and the readout flow with its table of H, P, η and
  Δ % against the first model (009 sprint 3).
- Performance Explorer: the readout flow is saved with the project (optional setting
  `readout_q`); its plotted data and readout come from Qt-free functions shared with
  the browser, which gets an `explore_plot` view (009 sprint 2).
- Web: the right side panel can be resized by dragging its left edge or with the
  keyboard (←/→, Shift for bigger steps, Home/End, Enter to reset); the width is
  remembered in this browser, and small screens keep the full-screen panel (009 sprint 1).
- Project **009_web-performance-explorer** registered
  (`docs/archive/2026-12-16_009_web-performance-explorer/`): the Performance Explorer
  in the web and a resizable side panel.
- Web welcome screen like the desktop one: new project, open a file, the demo
  pipeline and the bundled examples, plus an opt-in list of recent projects kept
  only in the browser (off by default; turning it off deletes the copies).
- MRT Check: shaft-displacement channels are judged against the API 610 shaft limit
  of the edition, from the Rated Point speed and pump type (an override still wins;
  a 10th-edition limit is provisional), and the Annex M shaft rows print the highest
  reading per bearing against the limit in µm pk-pk (008 sprint 3).
- Acceptance criteria: API 610 shaft-displacement limits per edition and pump family
  (8th Tables 2-5 / 2-6, 11th / 12th Tables 8 / 9; 10th unverified), from the rated
  speed, rounded to two significant figures and capped (008 sprint 2).
- MRT Log: shaft-displacement channels (proximity probes X/Y at DE and NDE,
  peak-to-peak, µm or mil) in desktop and web, with their own plot panel; the Annex M
  summary prints its shaft rows when probes were logged (008 sprint 1).
- Project **008_shaft-displacement-limits** registered
  (`docs/archive/2026-12-16_008_shaft-displacement-limits/`): proximity-probe channels in the MRT
  Log and the API 610 shaft-displacement limits per edition (8th Tables 2-5 / 2-6,
  11th / 12th Tables 8 / 9), in three sprints.
- Original subtype schematic delivery verified (007 sprint 5): 1074 Python tests
  passed, web parity and unchanged private-case comparison; evaluation protocol prepared.
- Shared edition-12 scope and measurement notices, special-construction guidance,
  ephemeral BB1 mounting previews and revised training (007 sprint 4).
- Field-scoped edition-12 measurement guidance after licensed PDF review;
  directions, alternatives and conditional shaft guidance remain separate from
  unchanged application inputs and unverified OH4/OH5 extrapolation (007 sprint 3).
- Original type-specific construction renderer for all 18 pump codes and BB1
  mounting variants, with shape-backed semantic checks (007 sprint 2).
- Edition-12 classification source contracts and semantic requirements for original
  subtype schematics (007 sprint 1); no runtime or acceptance behavior changed.
- Project **007_api610-pump-type-schematics** registered: original subtype-specific
  construction schematics, edition-12 source review, scoped measurement guidance,
  special-consideration notices and shared training integration; five planned sprints.
- Pump-type visual-guide delivery verified (006 sprint 6): full Python suite,
  web parity, cached-browser and native desktop checks; public evaluation protocol.
- Source-derived 18-code documentation gallery and TR-04 hands-on identification
  training with eight exercises, answers and executable checks (006 sprint 5).
- Desktop pump-type preview and comparison, enlarged SVG view, guide-local en/pt,
  explicit confirmation and inherited-value browsing (006 sprint 4).
- Web pump-type preview and visual comparison with explicit confirmation,
  read-only inherited values, guide-local en/pt and cached artwork (006 sprint 3).
- Shared bilingual pump-type presentation catalog and five original generic
  configuration diagrams with measurement overlays and packaged provenance
  (006 sprint 2); unknown values never infer a type.
- Pump-type guide technical inventory, original-artwork source strategy and planned
  interaction contract (006 sprint 1); existing calculations and UI remain unchanged.
- Project **006_pump-type-visual-guide** registered (`docs/archive/2026-12-16_006_pump-type-visual-guide/`):
  shared construction/measurement illustrations, web/desktop selection previews,
  visual comparison, documentation gallery and TR-04 training; six planned sprints.
- Project **005_documentation-refresh** registered (`docs/archive/2026-12-16_005_documentation-refresh/`):
  accurate entry points and setup, reader-based navigation and site features, better
  concept, training and API pages, and the site styled with the existing PumpFlow tokens
  and icon (no new brand assets).
- **Client NPSH limit line** (`pump.npsh.max_allowed_npshr`): the highest NPSHr the client
  margin rule allows (NPSHa − margin, or NPSHa / ratio; the lower governs), drawn on the
  desktop and web NPSH charts with its rule in the label.  None under API 610 alone.
- **MRT Check output units**: optional display units per dimension (vibration,
  temperature, …) convert the tables only; absolute and delta temperatures convert
  correctly, the verdict never moves, and the setting is stored only when set.
- **Test Points pump type as a local fallback** (UI_SPEC §7): without a wired Rated Point
  the node offers its own API 610 pump-type field for the vibration columns; a wired
  input always wins and makes the field read-only.  Desktop and web forms.
- Training module **TR-03**, the canonical case (P-9001B): from a scanned vendor test
  record to a report whose verdicts trace to a page, a clause and a line of code; six
  lessons (governing edition, rated-data drift, NPSH fit degree, unverified limits,
  missing data as findings, shut-off and rising curve) with exercises and answers.
- `AGENTS.md` is the single source of agent/developer guidance (it absorbs the former
  `CLAUDE.md`, which now only imports it); notes the `PumpWorkspace` master folder and
  points the licensed standard texts to the private data repo.
- `docs/DEV_JOURNEY.md` rewritten for today: the three repositories, setup, the
  change loop with its local gates, guarded files, confidentiality rules.  The public
  split cutover is done (2026-11-24).
- `tools/make_public_snapshot.sh` (one leak-scanned commit of HEAD for the public repo)
  and `tools/verdicts.py` (write/compare project verdicts; the private data repo's
  `check.sh` guards the real cases with it).  README "Repositories" section —
  003_public-split sprint 5.
- GitHub Pages: `.github/workflows/pages.yml` publishes the documentation at the site
  root and the web app under `app/` on every merge to `main`; the web build takes its
  base path from `PUMPFLOW_BASE`.  Read the Docs config removed — 003_public-split
  sprint 4.
- Leak guard: `tools/hooks/pre-push` (enable with `sh tools/install_hooks.sh`) blocks a
  push whose commits contain a word from the private word list; CI job `leak-scan`
  runs the same scan with the `LEAK_WORDLIST` secret — 003_public-split sprint 3.
- Examples, fixtures, notebooks and docs anonymised (tags → `P-9xxx`, vendor →
  "Vendor A"; measured numbers and verdicts unchanged).  The regression fixture is now
  `examples/user/P-9001A_MRT_reference.pumpflow`.  Neutral Word report templates built by
  `pump/templates/build_templates.py`; a site template can be set with `PUMP_TEMPLATE_DIR`.
  `graphify-out/` is no longer tracked — 003_public-split sprint 2.
- `tools/anonymise.py` (rewrite names and tags from a private map, numbers untouched)
  and `tools/leak_scan.py` (find confidential words in files, docx/xlsx, file names
  and commits) — 003_public-split sprint 1.
- **Project 003_public-split registered** ([docs/archive/2026-12-16_003_public-split](docs/archive/2026-12-16_003_public-split/README.md)):
  a public code repo with anonymised examples, a private data repo for customer files,
  a leak guard on every push, and GitHub Pages for the docs and the web app.
- **Project 002_web registered** ([docs/archive/2026-12-16_002_web](docs/archive/2026-12-16_002_web/README.md)):
  PumpFlow in the browser, offline, with the unchanged Python engine in Pyodide
  (witness flow first; React Flow + TypeScript; 9 sprints).
  - Sprint 1: `pumpflow.engine` — Qt-free graph engine (`Graph`, `topo_order`,
    `evaluate_in_order`) shared by the canvas and `export_cli`, which no longer
    needs a `QApplication`.
  - Sprint 2: node modules import PySide6 / pyqtgraph / matplotlib Qt backends only
    inside their dialogs, so the engine runs where Qt does not exist (Pyodide);
    `tests/test_qt_free_engine.py` guards it.
  - Sprint 3: `pumpflow.webapi` — the JSON boundary for the browser: `catalog`,
    `evaluate` (states, statuses, verdict badges and per-kind views: test-point
    heads, fitted series, compliance rows, NPSH, MRT checks), `default_settings`,
    `export_report` (docx, html, xlsx test summary; LaTeX/PDF stay desktop-only).
  - Sprint 4: `web/` (Vite + React + TypeScript).  The unchanged Python engine
    runs offline in Pyodide 314.0.7 inside a Web Worker (32 MB vendored bundle:
    `npm --prefix web run vendor`); `npm --prefix web run parity` proves Pyodide =
    desktop on 11 projects (states, statuses, badges, compliance limits).
  - Sprint 5: web canvas (React Flow): open / drag-and-drop, move, add from the
    grouped toolbox, wire with type checks (single inputs replace their edge),
    delete, undo/redo, save `.pumpflow` (the desktop opens it unchanged); verdict
    pills, state glyphs and the zoomed-out overview as on the desktop.
  - Sprint 6: web forms (side panel, double-click a node) for Rated Point,
    Fluid, Test Points (grid with per-column units, live Head/η from Python, paste,
    bench geometry disabled until applied), Speed correction, Curve fit and
    Compliance (verdict, parameter table, override section with Reason).  Unit
    conversions, parsing and display strings come from Python; the desktop now
    shares `pump_type_hint`, `paste_rows`, `banner_message`, `viscous_summary`
    and `param_cells` with the web.
  - Sprint 7: web charts (uPlot, pinned) — Q×H / Q×P / Q×η / NPSHr panels with
    measured points, polynomial and spline, rated-point crosshair, NPSHa line and a
    synced hover readout, in the Performance Plot and Curve Fit forms; forms for
    NPSH, MRT Log ("Add reading" uses the desktop +15 min rule), MRT Check
    (verdict, per-channel table, overrides) and Note (sanitised Markdown preview,
    no remote content).  The desktop MRT paste is shared (`mechanical_run.paste_rows`).
  - Sprint 8: Report Export in the browser — Word (.docx), HTML and the test data
    summary (.xlsx) come from the same Python report code as the desktop (docx text
    identical to `export_cli`); "Print to PDF" prints the HTML report; LaTeX/PDF stay
    desktop-only.  Installable offline app: service worker precaches the app and the
    30 MB engine; after the first load it reloads, evaluates and exports with no
    network.  Forms load lazily (no chunk over 500 kB).  See `docs/web.md`.
  - Sprint 9: CI job `web` (blocking) runs `check`, `parity` and `build` on every
    push and uploads `web/dist` as the `pumpflow-web` artifact, so CI fails if the
    browser ever disagrees with the desktop on the fixtures.  New: UI_SPEC §13,
    the engine / webapi / worker diagram in ARCHITECTURE, ADR 0013 and training
    note TR-02 (witnessing with the browser).
- **UI/UX review, round 2 (2026-11-18)**
  - Toolbox (now "Nodes") and the Add node menu are grouped: Inputs,
    Corrections, Curves & analysis, Checks, Output.  Node glyphs are distinct
    monochrome symbols (Fluid ≈, System Curve ∪, Compliance ⚖, MRT Check ◈,
    Pump Selection ⊕) and never a state glyph.
  - Disabled inputs, checkboxes and labels look disabled (`disabled-bg`,
    `disabled-text`, `disabled-border` tokens); the Test Points bench-geometry
    rows are disabled until "Apply bench geometry" is checked.
  - Checked checkboxes draw a tick (`check-mark` token).
  - Rated Point: the free-text "Standard" field is "Label on report cover",
    under Standard / edition and Client overlay.
  - Welcome: "Skip" is "Demo pipeline"; "Curve & Report" no longer renders as
    "Curve _Report"; recent projects show folder and modified date.
- **Verdicts read the same everywhere (UI/UX review, 2026-11-17)**
  - `ComplianceResult.verdict_text`: `APPROVED ✓` / `NOT FULLY ASSESSED ⚠` /
    `REJECTED ✗`, qualified "provisional" and "tolerances overridden".  The
    Compliance node, Report Export and its consolidated verdict use it; Report
    Export no longer shows a NOT FULLY ASSESSED pump as REJECTED.  Pinned node
    statuses in `tests/fixtures/v1/expected.json` changed wording only.
  - Tolerance overrides reach the report: docx, LaTeX and HTML state every
    overridden tolerance next to its criteria default, with the user's reason
    (or "Reason: not given").  `PerformanceChecker(tolerances=…)` makes the
    report's summary limits match the verdict.  New strings in both `.po` files.
  - Compliance: tolerance editors in a collapsed "Override acceptance
    criteria…" section with a Reason field (`override_reason`, omitted when
    unset).
  - Canvas: verdict pill + OVERRIDDEN / PROVISIONAL chips on Compliance,
    Report Export, MRT Check and NPSH nodes; state glyphs ✓ ! ✗ in the status
    dot; below zoom 0.75 a node shows only its title and verdict.
  - Node windows open sized to their content (≤ 90 % × 85 % of the screen) and
    table columns are at least as wide as their headers.

- **`pumpflow/app.py` — modeless node property dialogs (Orange3-style)**
  - Double-clicking a node now opens its property dialog with `show()` instead
    of `exec()`, as a **parentless top-level window**.  The canvas and menus stay
    fully interactive, and many node windows can be open and arranged at once.
  - `MainWindow._open_dialogs` tracks **one window per node** (keyed by node
    logic): re-activating a node raises its existing window instead of spawning a
    duplicate.  Windows use `WA_DeleteOnClose`; `_on_dialog_closed` cleans up and
    runs a final `scene.evaluate()`, and `closeEvent` disposes any still open so
    the app quits cleanly.  Dialogs already use live-apply, so nothing depended
    on modal blocking.
  - **`pumpflow/nodes/ui.py`** — `PropertyDialog` now carries the `Qt.Window`
    flag so each editor is an independent tool window with its own frame.
  - **`pumpflow/canvas/scene.py`** — new `GraphScene.node_removed` signal
    (emitted from `remove_node`); `MainWindow` connects it to close a node's open
    dialog when the node is deleted.

- **`pumpflow/nodes/performance_plot.py` — Refresh button**
  - A **Refresh** button in the plot toolbar re-pulls the latest upstream model
    and redraws — useful while the (now modeless) window stays open as upstream
    nodes are edited.

- **`pumpflow/nodes/curve_fit.py` — optional, side-by-side preview**
  - Two-column layout: fit settings + coefficients + R² on the left, the chart
    in a **right-side** pane.
  - New **Show preview** checkbox (persisted as `settings["show_preview"]`) hides
    the chart; when hidden, `refresh()` skips building the matplotlib figure, so
    degree/spline edits update coefficients instantly without rendering.

- **`pumpflow/canvas/view.py` — Figma-style touchpad navigation**
  - **Two-finger / plain scroll now pans** the canvas (previously the wheel
    always zoomed). Uses high-resolution `pixelDelta` when the device reports it
    and falls back to `angleDelta`, so panning also works where a touchpad
    emulates a classic wheel (e.g. X11/xcb / WSLg).
  - **Zoom** moves to **Ctrl/Cmd+scroll** and **trackpad pinch** (a
    `Qt.ZoomNativeGesture` handled via `event()`), still anchored under the cursor
    and clamped to `ZOOM_MIN..ZOOM_MAX`. The existing **middle / Alt+drag** pan is
    unchanged. Zoom/pan logic factored into `_zoom_by()` / `_pan_by()` helpers.

- **`docs/pumpflow-theming.md` — color-scheme guide**
  - Documents the two sources of pumpflow's look — `style.py` (`APP_QSS` widget
    stylesheet) and `canvas/theme.py` (`QColor` palette + metrics for canvas
    painting) — with a "what you see → what to edit" table, the shared-accent
    (`#2f6fb0` lives in both files) gotcha, a worked re-accent example, and
    how to add a port color.  Linked into `docs/index.rst` and cross-referenced
    from a new "Node property dialogs are modeless" note in `docs/ARCHITECTURE.md`.

- **`pumpflow/nodes/rated_point.py` — alternative units + Service field**
  - Per-field unit selectors for **Capacity Q** (m³/h · l/s · l/min · US GPM),
    **Differential head H** (m · ft), **Power P** (kW · hp · CV), and
    **Nominal viscosity** (cSt · cP).
  - Switching units auto-converts the displayed value via `pump.utilities.unit_conversion.quantity_factory`
    (Q, H, P) or explicit Pint math (viscosity — kinematic ↔ dynamic requires
    density, which is not in `STANDARD_UNITS`).  The `RatedPoint` signal always
    carries standard units (m³/h, m, kW, cSt) so all downstream nodes are unaffected.
  - New **Service** text field (human-readable service description, e.g.
    "Crude Oil Transfer") above the TAG field in the Identification section.
    Persisted as `RatedPoint.service` and round-tripped in the data-exchange JSON.
  - **Fluid name** is now editable directly in the dialog (previously hidden).
  - Status line shows the user's chosen display unit (e.g. `3665 US GPM · 239.5 ft`).

- **`pumpflow/signals.py`** — `RatedPoint.service: str = ""` field added.

- **`pumpflow/nodes/ui.py`** — `unit_row(label, spinbox, unit_combo)` helper:
  like `row()` but accepts a `QWidget` (combo box) as the suffix instead of a
  static string.

- **`pumpflow/nodes/plotting.py`** — performance-curve plot title now includes
  the service name when set: `"<Service> — <pump_tag> — performance curve"`.

- **`pumpflow/persistence.py`** — `service` key round-tripped in both
  `rated_from_json` and `json_from_signals`.

- **`pumpflow/sample_data.py`** + **`examples/sample_project.pumpflow`** —
  updated to include the new default settings keys (`service`, `q_unit`,
  `head_unit`, `power_unit`, `visc_unit`) so the fixed-point persistence
  round-trip test continues to pass.

- **`pumpflow/canvas/view.py` — zoom control (fit-to-extents + persist/restore)**
  - `GraphView.fit_to_contents()` — frames every node via
    `fitInView(itemsBoundingRect()+margin, KeepAspectRatio)`, clamped to the
    existing `0.3–2.8` wheel-zoom band; falls back to 100 % at the origin when
    the scene is empty.
  - `GraphView.view_state()` / `apply_view_state()` — capture and restore the
    zoom level + scene-space center using `QTransform().scale(...)` + `centerOn`
    (reads the live transform, so it is independent of the `_zoom` accumulator).
  - **`pumpflow/app.py`** — `save_project` now stores `doc["view"]`; new
    canvases and bundled examples open framed to fit, while opened user projects
    restore their saved zoom + center. `scene.to_dict` stays nodes/edges-only,
    so the persistence round-trip remains a fixed point.

- **`pumpflow/nodes/point.py` — Point node** (`PointNode`)
  - A lightweight source node: a single ad-hoc Q/H/P/η marker (label + values)
    to overlay on the Performance Explorer (guarantee point, re-test point,
    datasheet value). Emits the new `signals.PointSample` payload.
  - Registered in `nodes/registry.py`, so it appears in the toolbox and the
    **Add node** menu automatically.

- **`pumpflow/nodes/explore_plot.py` — Performance Explorer** (`ExploreChartNode`)
  - An interactive **pyqtgraph** chart: three X-linked panes (Q×H / Q×P / Q×η)
    with native pan/zoom, a cursor crosshair readout, legend, rated-capacity
    marker, fitted polynomial + spline overlays, measured scatter and ad-hoc
    `Point` markers, plus **Export PNG**.
  - Fan-in inputs `Points` / `TestPointSet` / `FittedModel` (multi) + optional
    `RatedPoint`. Re-implements no physics — head/η via existing `binding`
    helpers, curves merely sampled. pyqtgraph is lazy-imported inside the dialog
    so the registry and headless tests import without it.

- **`pumpflow/sample_data.py` + examples — exploratory dataset**
  - `EXPLORE_POINTS` and the Qt-free `explore_project_doc()` builder.
  - `pumpflow/examples/explore_performance.pumpflow` — bundled project wiring
    Test Points + Curve Fit + two Point markers into the Performance Explorer;
    added to the start-screen examples in `welcome.py`.
  - `examples/exploratory_performance.ipynb` — builds the **same** dataset via
    the `pump` library and renders a polished matplotlib Q×H/Q×P/Q×η chart with
    measured points, the degree-3 fit, the BEP and the ad-hoc markers.

- **`pumpflow/welcome.py` — start-screen dialog** (`WelcomeDialog`)
  - Modal dialog shown over the main window on every launch via
    `QTimer.singleShot(0, _show_welcome)`.
  - Two-column layout: *Recent Projects* (left) and *Examples* (right).
  - Recent projects persisted across sessions via
    `QSettings("PumpFlow", "PumpFlow")`, key `"recentFiles"` (max 5 entries,
    missing paths silently skipped).  Module-level helpers `load_recent()` and
    `save_recent()` encapsulate all `QSettings` access.
  - Bundled examples resolved from `pumpflow/examples/` via the package
    `__file__` pointer so they work from both the source tree and installed
    wheels.
  - Footer buttons: **New empty canvas** · **Open file…** · **Skip**
    (Skip / close-with-× both fall back to `build_default_pipeline`,
    preserving the previous startup behaviour).
  - `result_action`, `result_doc`, `result_path` attributes carry the user's
    choice back to `MainWindow._show_welcome` without exposing Qt internals.

- **`pumpflow/examples/` — bundled example pipelines**
  - `single_pump_fat_hc.pumpflow` — light-hydrocarbon FAT example (SG 0.736,
    833 m³/h, 73 m, 1750 rpm); mirrors the existing `examples/sample_project.pumpflow`.
  - `water_pump_curve_report.pumpflow` — clean-water FAT example (SG 1.0,
    400 m³/h, 100 m, 1480 rpm, 6 test points); produces a smooth polynomial
    curve, compliance passes, and exercises the full 7-node Report Export
    flow end-to-end.

- **`pumpflow/app.py` — welcome integration and project-load helper**
  - `MainWindow._show_welcome()` — dispatches on `WelcomeDialog.result_action`
    to load a project, start empty, or fall back to the default pipeline.
  - `MainWindow._load_project(doc, path=None)` — single place that calls
    `scene.load_dict`, resets the view, marks clean, registers the path in
    recent files, and updates the status bar.  Used by both `_show_welcome`
    and `open_project`.

- **`pumpflow/style.py` — welcome dialog styles**
  - New selectors: `#WelcomeDialog`, `#WelcomeHeader`, `#WelcomeTitle`,
    `#WelcomeSubtitle`, `#WelcomeContent`, `#WelcomePanel`,
    `#WelcomeSectionLabel`, `#WelcomePlaceholder`, `#WelcomeDivider`,
    `#WelcomeFooter`, `#RecentItem`, `#ExampleItem`, `#ExampleDesc`.
    All colours reuse the existing palette tokens.

- **`pumpflow/app.py` — unsaved-changes guard**
  - `MainWindow._dirty` (`bool`) and `MainWindow._current_path` (`Path | None`)
    instance variables track whether the canvas has changes not written to disk
    and the path of the last saved/opened file respectively.
  - `MainWindow._mark_dirty()` — sets `_dirty = True` and appends ` *` to the
    window title as a persistent visual cue.
  - `MainWindow._mark_clean()` — clears `_dirty` and strips the ` *` suffix.
  - `MainWindow._maybe_save()` — modal **Save / Discard / Cancel** guard called
    before any destructive canvas replacement.  Returns `False` if the user
    cancels, keeping the current project intact.
  - `MainWindow.new_project()` — **File > New (empty canvas)** (`Ctrl+N`):
    calls `_maybe_save()`, then loads an empty `{"nodes": [], "edges": []}` graph.
    Replaces the old behaviour that re-built the default pre-wired pipeline.
  - `MainWindow.closeEvent()` — intercepts the window-close event to call
    `_maybe_save()` so unsaved work is never silently lost.

- **`pumpflow/app.py` — save/open improvements**
  - `save_project` now pre-fills the file-picker with `_current_path` when a
    project has already been saved, and calls `_mark_clean()` on success.
  - `open_project` now guards unsaved changes via `_maybe_save()` before
    replacing the canvas, and calls `_mark_clean()` after a successful load.
  - `_on_dialog_change` now calls `_mark_dirty()` so edits made through node
    property dialogs are correctly reflected in the dirty state.

- **`pumpflow/canvas/scene.py` — graph-change signals**
  - `GraphScene.add_node()` now emits `graph_changed` after inserting a node so
    `MainWindow` can track mutations that originate inside the scene.
  - `GraphScene.connect_ports()` now emits `graph_changed` after a successful
    port connection for the same reason.

### Changed

- Documentation entry points (README, overview, landing page, docs hub) share one
  introduction: PumpFlow in the browser, PumpFlow desktop and the `pump` library.  GUI
  installs use the `gui` extra everywhere; maintainer-only steps (the private data
  repo, `check.sh`) are labelled; the README says the leak-guard bypass is never used
  for this repository — 005_documentation-refresh sprint 2.
- Documentation claims match the code and data: hosting is GitHub Pages (not Read the
  Docs), the real Pages URLs replace placeholders, project status points to NEXT_STEPS,
  the standards paragraph lists the 11th/12th vibration limits as still provisional,
  "PumpLab" is "PumpFlow" in the package docs, the package README install works, and
  links on the reading paths that pointed outside the site now go to GitHub —
  005_documentation-refresh sprint 3.
- The documentation site is grouped by reader (Get started; Engineering & training;
  Developer reference; Project history), the landing page offers three paths (browser,
  desktop, Python), every page links to its source on GitHub ("Edit this page"), unknown
  addresses show a 404 page with links home (`sphinx-notfound-page`, added to the
  `docs` extra), and the main pages carry a search description —
  005_documentation-refresh sprint 4.
- Concept and training pages read as one course: each concept page says when a witness
  needs it, has an "Assumptions and limits" section, marks unverified criteria as
  provisional (the 11th/12th-edition vibration limits now say so), links its API entries,
  and ends with "See also" (related concepts, the lesson, the notebook, the module).
  The training README is a learning path with prerequisites; TR-01 and TR-02 gain a scope
  section, and every lesson links the concept pages it relies on —
  005_documentation-refresh sprint 5.
- API reference: every section opens with where to start and links its concept page;
  the `pumpflow` reference now covers the engine, the library binding, the browser API
  and the headless export, and no longer claims that node classes need Qt; module
  docstrings open with a one-line summary instead of a bare module name —
  005_documentation-refresh sprint 6.
- The documentation site wears PumpFlow's identity: the impeller icon as logo and
  favicon, and Furo's light-mode colours and fonts mapped onto CSS properties generated
  at build time from `pump/design/tokens.json` (`docs/_ext/pumpflow_theme.py`; nothing
  hand-copied, `tests/test_docs_tokens.py` guards it).  Dark mode keeps Furo's palette.
  CI and Pages run `node web/scripts/tokens.mjs` before Sphinx so the icon exists —
  005_documentation-refresh sprint 7.  The sidebar brand is the PumpFlow welcome-screen
  header (`title-bg` band, "PumpFlow" wordmark, subtitle; texts and sizes from the
  token samples and text styles); the impeller is the favicon only.
- The site is titled **PumpFlow** and its sidebar brand opens with a new **PF logo**: the
  letters P and F built from Tetris pieces, generated as SVG at build time from two
  design-token blues (every row at least 3:1 on the header band) —
  005_documentation-refresh sprint 7, owner request.
- Documentation refresh closed (005_documentation-refresh sprint 8): the landing page no
  longer repeats the sidebar lists, the README names PumpFlow as the product, the design
  system page documents how the site takes its identity from the tokens, three reader
  journeys were walked on the built site (0 broken internal links), and the follow-ups
  that need code are listed in `docs/changes/NEXT_STEPS.md` §6.
- Project history (decision records, sprint records, reviews, NEXT_STEPS) is no longer
  published on the documentation site; the files stay in the repository and the landing
  page links them on GitHub.  Broken internal links now fail the docs build
  (`myst.xref_missing` is no longer suppressed) — 005_documentation-refresh, owner
  decision after sprint 7.
- Compliance table columns read **Rated | Test** (were Predicted / Actual).
- **File > New** menu item renamed from *"New pipeline"* to *"New (empty canvas)"*
  and now calls `new_project()` instead of `build_default_pipeline()`.
- **`open_project`** body delegated to `_load_project`; no behaviour change.
- **`pyproject.toml`** — added `[tool.setuptools.package-data]` so
  `pumpflow/examples/*.pumpflow` files are included in source distributions
  and wheels.
- **`pyproject.toml`** — new optional `gui` extra (`PySide6`, `pyqtgraph`);
  the workbench install line in `CLAUDE.md` now includes `pyqtgraph`
  (`pip install PySide6 matplotlib numpy pyqtgraph`, or `pip install -e ".[gui]"`).
- **`pumpflow/app.py` — `_reset_view`** now frames the whole pipeline via
  `GraphView.fit_to_contents()` instead of resetting to 100 % at the origin.

### Fixed

- Workbench: deleting nodes and then repainting the canvas no longer crashes.  The scene
  uses no BSP index (a deleted node with a drop-shadow left a stale pointer in it);
  `tests/test_canvas_delete_crash.py` checks it in a subprocess.
- Annex M test curve (`plot_annex_m_curve`): efficiency (Y2) and power (Y3) no longer
  share height.  Each quantity has its own band (head 0.66–0.97, power 0.42–0.57,
  efficiency 0.28–0.40 above the NPSH3 band 0–0.24, or 0–0.40 without NPSH), so their
  curves cannot cross; the efficiency scale follows the measured range instead of
  starting at zero, and the operating-region arrows and impeller box move up with the
  head band.

---

## [0.1.0] — initial release

- Headless `pump` library: Pint-based units, `Fluid`, `TestPoint`,
  `PerformanceCurve`, API 610 compliance checker, `.docx` report generation.
- `pumpflow` visual workbench: PySide6 node canvas, seven workflow nodes,
  `.pumpflow` project persistence, default pre-wired pipeline.
