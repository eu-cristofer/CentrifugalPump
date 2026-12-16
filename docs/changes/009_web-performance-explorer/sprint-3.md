# Sprint 3 — Explorer form and chart in the web

## Goal
Selecting a Performance Explorer node in the web opens a form with the interactive chart and the flow readout, instead of "Edit this node in the desktop app".

## Files
- `web/src/engine/types.ts`: `ExplorerLayer`, `ExplorerModel`, `ExplorerReadout`, `ExplorerView`, matching sprint 2's `_view_explore_plot`.
- `web/src/charts/explorerPanels.ts` (new):
  - `buildExplorerPanels(view)` returns three `PanelSpec`s (H, P, η) in the shape `charts/panels.ts` uses;
  - all datasets share one x grid through `unionX`; lines use `alignLine` and markers `alignExact`.
- `web/src/charts/Chart.tsx`, two backward-compatible additions:
  - a `"hollow"` `SeriesStyle` (marker outline only), for corrected points;
  - a vertical-line mark variant for the readout flow, so it looks different from the rated line (e.g. `shape: "line"` with a `variant: "readout"` that draws dashed in `--chart-power`).
- `web/src/charts/ExplorerChart.tsx` (new): three stacked synced `Chart`s, like `PerformanceChart.tsx`, with the x axis on the bottom one only.
- `web/src/forms/ExplorePlotForm.tsx` (new), registered in `FORMS` in `web/src/forms/FormPanel.tsx`.
- CSS for the readout table in `web/src/forms/forms.css` (tokens only).
- Tests: `web/src/charts/explorerPanels.test.ts`, `web/src/forms/ExplorePlotForm.test.tsx`, and an update to `web/src/forms/FormPanel.test.tsx`.

## Behaviour
- **Colours:** each dataset gets a colour in this order, the desktop `_PALETTE`: `--chart-head`, `--chart-power`, `--chart-efficiency`, `--chart-series-4`, `--chart-series-5`, `--chart-series-6`. Models come first, then test sets, then corrected points.
- **Series styles:** fit is a `line`, spline `dashed`, measured `markers`, corrected `hollow`. Point overlays are `diamond` marks with their labels in the legend or a title. The rated flow is a dotted vertical line, and the readout flow is the new readout line.
- **Legend:** uPlot's legend lets you click a series to hide it, and the shared cursor shows the values of all three panes.
- **Readout:** a "Readout flow Q" `UnitField` (capacity, in display units) from `forms/fields.tsx`. A change dispatches `setSettings` with `readout_q` (`{value, unit}`) through `useNodeForm` (debounced, `FORM_DEBOUNCE_MS`). The new view then brings the table and the line.
  - TypeScript evaluates no polynomial and converts no units by itself. It uses the existing unit helpers the other forms use (`engine.convert`).
- **Readout table:** Curve, Q, H, P, η, ΔH, ΔP, Δη. Numbers are shown with the decimal separator in use (`decimal.ts`).
- **Idle:** when nothing is wired, show the node status in a `Banner` and no chart.
- **View error:** when the view has an `error`, show it in a `Banner` (error kind), as the other forms do.

## Reuse
- `charts/panels.ts` (`unionX`, `alignLine`, `alignExact`, `PanelSpec`, `X_LABEL`).
- `charts/PerformanceChart.tsx` (stack layout, `useId` sync key).
- `forms/PerformancePlotForm.tsx` (how a form reads `result.view` and lays out the chart and fields).
- `forms/fields.tsx` (`UnitField`, `Section`, `Row`, `Banner`), `forms/useNodeForm.ts`.
- `charts/uplotMock.ts` and `forms/fakeEngine.ts` for tests.

## Tests
- `explorerPanels.test.ts`:
  - with two models, one test set, one corrected set and one Point: series order, labels, tokens and styles;
  - fits on different flow grids align onto one x grid (nulls outside each range);
  - a missing η stays null;
  - rated and readout marks are present when given.
- `ExplorePlotForm.test.tsx`:
  - renders three charts (uplot mock) and the readout table rows;
  - typing a flow dispatches `setSettings` with `readout_q` after the debounce;
  - the idle state; the error state.
- `FormPanel.test.tsx`: `explore_plot` no longer shows "Edit this node in the desktop app".

## Acceptance
- `npm --prefix web run check` and `npm --prefix web run build`.
- `npm --prefix web run vendor && npm --prefix web run parity` (the Python is unchanged, but this confirms the view still flows through).
- Full `python -m pytest -q` (no Python changes expected; it guards `tests/test_design_tokens.py`).
- Leak scan; `git diff --check`.

## Definition of done
In `npm --prefix web run dev`, the bundled example "Performance Explorer — interactive" shows the three panes with all its layers. The legend toggles series, and changing the readout flow moves the line and updates the table. All checks pass.

## Assumes
- Sprint 2's `explore_plot` view exists, with the shapes given in sprint-2.md.
- Sprint 1's resizable panel is in place (the form must work at 320 px and at wide widths).
