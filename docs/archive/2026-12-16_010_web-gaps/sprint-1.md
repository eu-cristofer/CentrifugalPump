# Sprint 1 — docs link, PNG export, zoom reset, undo

## Goal
Four small web improvements, one PR (`feat/web-toolbar-polish`, which also carries the
registration commit).

- A "Docs" link in the top bar opens <https://eu-cristofer.github.io/CentrifugalPump/> in a
  new tab.
- "Save PNG" on the performance and explorer chart stacks: the panels composed into one
  image with the `--surface` background and a drawn legend (design tokens only); the file
  name comes from the pump tag.
- "Reset zoom" restores the full x range on every synced panel, with a one-line hint that
  dragging zooms.
- Consecutive `setSettings` of the same node and the same changed keys within 2 s make one
  undo entry.  Any other action, key or node starts a new one; redo and the dirty flag stay
  correct, also when a save happened in between.

## Files
`web/src/App.tsx`, `web/src/App.css`, `web/src/charts/{Chart,PerformanceChart,ExplorerChart}.tsx`,
`web/src/charts/chart.css`, `web/src/project/store.ts`, their tests.

## Reuse
`cssVar` and `ChartSeries` (`web/src/charts/Chart.tsx`), `web/src/forms/download.ts`,
`web/src/charts/uplotMock.ts`, the `commit` helper of `store.ts`.

## Tests
Vitest: the link's target; PNG button calls the download with the expected name; reset
restores the x scale on all panels; undo merge and each case that must not merge.

## Assumes
Nothing beyond `main` with #26 and #27 merged.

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
