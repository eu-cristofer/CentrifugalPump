# Why 009_web-performance-explorer

## Problem

- In the web version, the Performance Explorer node (`explore_plot`) loads and evaluates, but its side panel says only "Edit this node in the desktop app". It is one of the six kinds without a web form (`docs/changes/NEXT_STEPS.md` §3d). The bundled example "Performance Explorer — interactive" (`explore_performance.pumpflow`) therefore shows nothing useful in the browser.
- The desktop version (`pumpflow/nodes/explore_plot.py`, pyqtgraph) has:
  - three X-linked panes (Q×H, Q×P, Q×η);
  - for every wired fit, the polynomial plus a dashed spline;
  - measured points (circles), corrected points (triangles), labelled Point markers, a rated-flow line, a hover crosshair and a legend;
  - a **readout**: a flow field and a table of each model's H, P and η at that flow, with ΔH/ΔP/Δη % against the first model;
  - PNG export.
- Its dialog computes the readout and the curve samples inline in Qt code, so the web cannot reuse it.
- The web's right panel (`web/src/forms/FormPanel.tsx`) has a fixed width of 420 px (`web/src/forms/forms.css`), which is cramped for charts and wide tables.

## Approach

1. **One source for the Explorer's data.** Move the sampling, scatter and readout logic into Qt-free functions in `explore_plot.py`.
   - The desktop dialog and a new `webapi` view both call them, so the two apps cannot drift.
   - The physics stays where it is: the `binding` helpers (`row_head`, `row_efficiency`) and the fitted model's coefficients and splines.
2. **Readout flow as an optional node setting** (`readout_q`, omitted when unset).
   - The web form changes the flow through the normal settings → evaluate path, so TypeScript computes nothing.
   - The desktop dialog starts from the setting and saves the flow you type.
3. **A web form and chart** built from the existing uPlot pieces (`charts/Chart.tsx`, `charts/panels.ts`, `PerformanceChart.tsx`), with small, backward-compatible additions to `Chart.tsx`.
4. **A resizable panel**:
   - a drag handle that is also keyboard accessible;
   - the width held in a CSS variable, so the full-screen layout on narrow screens is unaffected;
   - the width remembered in `localStorage` (a display preference, not project data).

## Decisions

- 2026-12-16: the owner asked for the Explorer in the web and a resizable right panel, and approved registering the plan as a sprint project.
- 2026-12-16: both parts go in one project and one PR. The resizable panel is sprint 1, because it is small, independent and gives the Explorer's chart room.
- 2026-12-16: PNG export stays out of scope. `NEXT_STEPS` §3d already lists "PNG export and a zoom toolbar" for the Performance Plot, and both charts can get it together later.
- 2026-12-16: corrected points use a new hollow-marker style instead of the desktop's triangles. uPlot has no triangle marker without a custom path renderer.
- 2026-12-16: the saved panel width uses the key `pumpflow.ui.panelWidth`. `docs/web.md` promises that projects are never stored without opt-in. A width is not project data, and the docs will say so.

## Risks

- **Refactoring the desktop dialog could change what it draws.** Mitigation: an offscreen smoke test that the dialog still builds, the readout numbers checked against `np.polyval`, and a look in `python -m pumpflow`.
- **A new optional setting could break the byte-identical re-save of older files.** Mitigation: write it only when set (`OptDisp`), and run `tests/test_persistence_roundtrip.py`.
- **Different flow grids per dataset (fits, measured, corrected) must line up in one uPlot data table.** Mitigation: reuse `unionX`, `alignLine` and `alignExact` from `charts/panels.ts`, and test the alignment.
- **An inline width could override the full-screen rule for narrow screens.** Mitigation: the width lives in a CSS variable that the narrow-screen rule does not read, and the handle is hidden there.
- **The fixture `tests/fixtures/v1/explore_performance.pumpflow` is pinned in `expected.json` and run by parity.** The node's status must not change. Mitigation: run parity and the fixture tests.
