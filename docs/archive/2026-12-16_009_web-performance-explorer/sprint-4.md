# Sprint 4 — Docs, roadmap and visual verification

## Goal
Document the web Explorer and the resizable panel, update the roadmap, and check both by eye in the web and the desktop.

## Files
- `docs/UI_SPEC.md`: the web forms section (§13):
  - the Explorer form (chart layers, legend, readout flow `readout_q`, the Δ against the first model);
  - the resizable panel (handle, keyboard, limits, saved width, narrow screens).
- The Explorer node's section in the same file: `readout_q` (an optional setting, omitted when unset; the desktop dialog keeps it too).
- `docs/web.md`: the Explorer is now editable in the browser. The panel width is the one UI preference kept in `localStorage`; projects are still never stored without the opt-in.
- `docs/training/TR-02-witness-with-the-browser.md`: a short step, "explore curves in the browser", plus a mention of the resizable panel.
- `docs/changes/NEXT_STEPS.md` §3d: remove the Performance Explorer from "Web forms for the other six node kinds" (five remain: Point, Trim, System Curve, Operating Point, Pump Selection).
- `CHANGELOG.md`: if sprints 1 to 3 have not already added user-facing bullets, add them.

## Reuse
- The welcome-screen work's headless screenshot approach: a small Node CDP script that waits for a selector before taking the shot. It lives in the session scratchpad, not the repo.

## Tests
- No new code. If a doc page is linked from Sphinx, it must build with `-W`.

## Acceptance
- `python -m sphinx -W -b html docs <tmp>`.
- Full `python -m pytest -q` (focus test deselected and run alone), mypy, and `black --check` on the touched CI-listed files.
- `npm --prefix web run vendor && check && parity && build`.
- `python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out <tmp>`: same verdicts.
- Checks by eye, recorded in the commit message:
  - web (`npm --prefix web run dev`): drag and keyboard-resize the panel; reload and the width is kept; at ≤ 899 px the panel is still full screen. Open "Performance Explorer — interactive": three panes, legend toggles, and the readout moves.
  - desktop (`python -m pumpflow`): the Explorer dialog looks as before and keeps a typed readout flow after save and reopen.
- Leak scan; `git diff --check`.

## Definition of done
The docs describe both features, EN only (these pages have no PT copies). The roadmap is updated, everything passes, and the project README says `Status: ready to archive`.

## Assumes
- Sprints 1 to 3 are committed.
