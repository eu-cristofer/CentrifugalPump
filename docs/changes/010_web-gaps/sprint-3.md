# Sprint 3 — Pump Selection in the browser

## Goal
The web app ranks a catalogue for a duty (`feat/web-forms-selection`).  The user picks
`*.pumpcurve.json` files; they are not saved in the project; after a reload the form asks
for them again.

## Files
- `pumpflow/webapi.py`: `load_catalogue(files)` writes them to one folder of the engine's
  file system, replacing the previous set (file names only, no paths); a `selection` node
  whose `folder` is not a directory uses it during evaluate and report export, on the
  in-memory graph only, so the saved `folder` is unchanged.  Add `_view_selection` and the
  kind to `WEB_FORM_KINDS`.
- `web/src/engine/boot.js` (`_ALLOWED`), `client.ts`, `types.ts`.
- `web/src/forms/SelectionForm.tsx`: file picker, duty Q and H, speed and trim checkboxes,
  ranked candidates (a click sets `choice`), load errors and rejection reasons.

## Reuse
`select_pumps` (`pumpflow/binding/engineering.py`), `Catalogue.from_folder`
(`pump/catalogue.py`), `pumpflow/nodes/selection.py` (fields and messages).

## Tests
Python: load, replace, a bad file listed in the errors, a name with a path refused, the
saved `folder` unchanged, report export with an uploaded catalogue.  Vitest: the form.

## Assumes
Sprint 2 merged (`WEB_FORM_KINDS` and the view builders follow that pattern).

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
