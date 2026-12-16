# Sprint 2 — Explorer data: one Qt-free source, readout flow setting, webapi view

## Goal
The Performance Explorer's plotted data and readout come from Qt-free Python functions that the desktop dialog and the web both use. A new optional setting `readout_q` holds the readout flow. `webapi` gains a view for `explore_plot`.

## Files
- `pumpflow/nodes/explore_plot.py`:
  - new module functions:
    - `explorer_layers(models, testsets, corrected, points, rated)` returns a plain dict of float lists in canonical units (m³/h, m, kW, %);
    - `explorer_readout(models, q)` returns readout rows;
    - `readout_default_q(models, rated, setting)`;
  - `_plot_all` and `_build_readout` refactored to call them, with the drawing unchanged;
  - the `readout_q` setting.
- `pumpflow/webapi.py`: `_view_explore_plot` registered in the view dict (near `webapi.py:818`).
- `pumpflow/settings_codec.py` (if node settings are declared there): `readout_q` as an optional capacity, `OptDisp`, omitted when unset.
- `tests/test_webapi.py`, `tests/test_explore_plot.py` (new; or extend an existing Explorer test if there is one).

## Data shapes
- `explorer_layers` returns:
  - `models`: `[{label, pump_tag, poly: {q, head, power, eff}, spline: {q, head, power, eff} | None}]`. The poly is `np.polyval` on 160 points across the fitted flow span, as `_plot_all` does now. The spline uses `spline.sample(160)` per quantity.
  - `testsets`: `[{label, q, head, power, eff}]`, with head and η from `binding.row_head` / `binding.row_efficiency`. A missing η is `None`, not NaN.
  - `corrected`: `[{label, q, head, power, eff}]`, from `before_after[i]["corrected"]`. The label is `"<tag> @ <rpm> rpm"`, as on the desktop.
  - `points`: `[{label, q, head, power, eff}]`; a missing value is `None`.
  - `rated_q`: m³/h or `None`.
  - `span`: `[qmin, qmax]` across the fits.
- `explorer_readout(models, q)` returns `{q, rows: [{label, q, head, power, eff, d_head, d_power, d_eff}]}`.
  - The values come from `np.polyval` of each model's coefficients at `q`.
  - Each Δ is a signed percentage string against the **first** model, made with the existing `_rel_delta`. The first model's Δ is "—".
- The readout flow defaults to: the `readout_q` setting if set, else the rated flow, else the middle of the span (the dialog's current rule plus the setting).
- `_view_explore_plot` returns `{**explorer_layers(...), "readout": explorer_readout(...)}`, made strict-JSON with `_arr` / `_jsonable`. NaN becomes `None`.

## Desktop
- The dialog's readout field starts from `readout_default_q` and, when changed, writes `readout_q` through the node's normal settings path and `on_change`. The flow then persists in the saved project.
- The dialog's look and behaviour are otherwise unchanged.

## Reuse
- `binding.row_head`, `binding.row_efficiency` (already imported in `explore_plot.py`).
- `_rel_delta` and `_mag` in `explore_plot.py`.
- In `webapi.py`: `_arr`, `_f`, `_jsonable`, the `_VIEWS` dict pattern, and `_view_performance_plot` as a model.
- The optional-setting pattern of another node that stores an optional quantity (look in `settings_codec.py` for `OptDisp` uses, e.g. Performance Plot y-limits or Test Points pump type).

## Tests
- `test_explore_plot.py`, using `tests/fixtures/v1/explore_performance.pumpflow`, loaded the way other tests do (`export_cli.build_scene`, or the Qt-free engine `pumpflow.engine`):
  - each layer's lists have equal lengths and no NaN;
  - readout values equal `np.polyval` of the first model's coefficients at the rated flow;
  - the Δ of the first row is "—";
  - with `readout_q` set, the readout follows it.
- `test_webapi.py`:
  - the `explore_plot` view on that fixture is strict JSON (`json.dumps(..., allow_nan=False)`), has the keys above, and gives 160 poly points per model;
  - an idle Explorer node (nothing wired) gives no view, or an empty one, without error.
- Persistence: a document without `readout_q` re-saves byte-identical (`tests/test_persistence_roundtrip.py` still passes), and one with it round-trips.
- Desktop smoke test (offscreen): `ExploreChartNode().create_dialog(None, lambda: None)` builds once the fixture inputs are computed. Skip it if pyqtgraph is missing.

## Acceptance
- Full `python -m pytest -q`, deselecting `test_keyboard_focus_restored`, which is then run alone.
- `mypy pump --ignore-missing-imports`: no new error.
- `black --check` on every touched file listed in ci.yml. If `explore_plot.py` or `webapi.py` is listed, it must stay clean.
- `python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out <tmp>`: same verdicts.
- `npm --prefix web run vendor && npm --prefix web run check && npm --prefix web run parity`. Parity covers the Explorer fixture, whose status in `tests/fixtures/v1/expected.json` must not change.
- Leak scan; `git diff --check`.

## Definition of done
`webapi.evaluate` returns an `explore_plot` view with layers and a readout. The desktop dialog uses the same functions and remembers the readout flow. All Python and web checks pass, and fixtures and verdicts are unchanged.

## Assumes
- Sprint 1 is committed (independent of this sprint).
- `ExploreChartNode.compute` stores `_points`, `_testsets`, `_corrected`, `_models` and `_rated`.
- `webapi.py` has a per-kind view registry.
