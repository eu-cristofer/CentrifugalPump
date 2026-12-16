# Sprint 4 — chart zoom toolbar (runs before sprint 3)

## Goal
Plotly-like zoom controls on every curve chart stack (`feat/web-chart-toolbar`), added by
the owner on 2026-12-16.

- Toolbar: **Zoom in**, **Zoom out** (steps about the centre of the view), **Pan** (a toggle:
  dragging moves the view instead of selecting a range), **Reset zoom** and **Save PNG** as
  icon buttons with accessible names and tooltips.
- Ctrl/⌘ + mouse wheel zooms about the capacity under the pointer; a plain wheel keeps
  scrolling the side panel.
- The panes of a stack share one capacity range.  Each vertical scale fits the visible data;
  fixed limits set by the user stay.  No rectangle (two-axis) zoom.
- The view never leaves the data's capacity range, and zoom in stops at a minimum width.
- No new dependency: uPlot only.  Colours from design tokens.

## Files
`web/src/charts/ChartStack.tsx`, `Chart.tsx`, `chart.css`, `uplotMock.ts`, their tests; a
Qt-free, pure module for the range arithmetic.

## Reuse
`ChartStack` (its plot map and `resetZoom`), the `onPlot` prop of `Chart`,
`web/src/charts/png.ts`.

## Tests
Vitest: the range arithmetic (steps, clamping, minimum width, pan at an edge); each button
on every pane; wheel with and without the modifier; pan mode on and off.

## Assumes
Sprint 2 merged (Trim, System Curve and Operating Point use `ChartStack`).

## Environment

The `pump` conda env, with `PYTHONNOUSERSITE=1 QT_QPA_PLATFORM=offscreen MPLBACKEND=Agg`.
In a git worktree the editable install points at the main checkout: run Python with
`PYTHONPATH="$PWD"` so this worktree is tested, and check `python -c "import pumpflow;
print(pumpflow.__file__)"`.

## Acceptance
```sh
python -m pytest -q
npm --prefix web ci && npm --prefix web run vendor && npm --prefix web run check \
  && npm --prefix web run parity && npm --prefix web run build
sphinx-build -W -b html docs docs/_build/html
```

Also: `black --check` on the file list of the "Black" step in `.github/workflows/ci.yml`,
with the Black version CI installs (26.12 at registration; a local 26.5 misses differences);
the leak scan; `check.sh` of the private data repository pointed at this worktree; and the
change looked at in a browser (`npm --prefix web run dev`) with screenshots.  If no browser
is available, say so in the pull request.

## Definition of done

`docs/UI_SPEC.md` §13 and `docs/web.md` describe the change, its lines in
`docs/changes/NEXT_STEPS.md` are ticked, CHANGELOG updated, PR opened.  The owner merges.
