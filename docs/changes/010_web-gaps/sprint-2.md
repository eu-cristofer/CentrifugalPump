# Sprint 2 — forms for Point, Trim, System Curve, Operating Point

## Goal
These four kinds are edited in the web app (`feat/web-forms-analysis`).

## Files
- `pumpflow/webapi.py`: `_view_point`, `_view_trim`, `_view_system_curve`,
  `_view_operating_point` in `_VIEWS`; the kinds in `WEB_FORM_KINDS`.
- `web/src/forms/{Point,Trim,SystemCurve,OperatingPoint}Form.tsx`, registered in `FORMS`
  (`forms/FormPanel.tsx`); types in `web/src/engine/types.ts`.
- Tests: `tests/test_webapi.py`, one Vitest file per form.

Fields, modes and messages mirror each `create_dialog` in
`pumpflow/nodes/{point,trim,system_curve,operating_point}.py`.  Charts: trim shows
reference and trimmed curve; system curve shows its curve; operating point shows pump curve,
system curve and the intersection.  Unit dimensions are already in
`pumpflow/settings_codec.py`.

## Reuse
`_fit_series`, `_f` (`webapi.py`), `resolve_fluid`, each node's `_info` / `_last`;
`useNodeForm`, `forms/fields.tsx`, `forms/settings.ts`, `charts/Chart.tsx`;
`ExplorePlotForm.tsx` as the pattern.

## Tests
Python: each view for a wired node and for the idle and invalid states, and no Qt import.
Vitest: each form's fields, mode switching and saved settings.

## Assumes
Sprint 1 merged (PNG and reset-zoom controls exist on the chart stacks).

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
