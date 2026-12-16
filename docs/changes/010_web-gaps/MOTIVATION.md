# Why

The web app (`web/`) cannot edit five node types (Point, Impeller Trim, System Curve,
Operating Point, Pump Selection): they show "Edit this node in the desktop app".  It has no
link to the documentation, no chart PNG export or visible zoom reset, and one field edit can
take several undo steps.  Source: `docs/changes/NEXT_STEPS.md` §3d and §6.

# Approach and decisions (owner, 2026-12-16)

- Three pull requests, small items first, Pump Selection last.
- Every number shown comes from Python (`pumpflow/webapi.py`); TypeScript computes nothing.
- Pump Selection: the user picks `*.pumpcurve.json` files.  They are not saved in the
  project, so catalogue curves (possibly confidential) do not travel inside `.pumpflow`
  files and the schema does not change.
- No standard values or verdicts change.

# Risks

- uPlot legends are HTML, so the PNG needs its own legend drawing.
- Merging undo entries must never swallow a different field, node or action.
- The catalogue override must not overwrite the desktop `folder` setting on save.
- The forms must be checked by eye: unit tests do not show layout or chart problems.
