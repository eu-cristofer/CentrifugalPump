# Sprint 1 — Shaft-displacement channels

## Goal

The MRT Log can record proximity-probe readings in both apps: a `shaft_displacement` role, a `vibration_displacement` unit dimension, a standard channel group with X/Y probes at DE and NDE, a plot panel, and the Annex M shaft rows shown when probes were logged. No limit yet: displacement is information only until sprint 3.

The code already exists **uncommitted in the working tree** of `feat/mrt-shaft-displacement` (written before registration, without a drafter). This sprint reviews it against this spec, through a drafter pass, before committing: the drafter gets the spec and the current files and returns the corrected files; the orchestrator compares, applies and verifies.

## Files

- `pump/mechanical_run.py`: `ROLES` gains `shaft_displacement` (after `vibration_unfiltered`); `_GROUPS` gains a "Shaft displacement" plot panel.
- `pumpflow/units.py`: `UNIT_OPTIONS["vibration_displacement"] = [("µm","micrometer"), ("mm","mm"), ("mil","thou")]`; `_DIRECT_STD` maps it to micrometer; presets SI µm, US mil.
- `pumpflow/settings_codec.py`: `ROLE_DIMENSIONS["shaft_displacement"] = "vibration_displacement"`.
- `pumpflow/nodes/mechanical_run.py`: `_DIMENSIONS` gains it; `CHANNEL_GROUPS` gains `("shaft_displacement", "Shaft displacement (proximity probes X/Y, peak-to-peak)")`; `standard_channels` adds Shaft DE X, DE Y, NDE X, NDE Y (keys `shaft_de_x` …, location DE/NDE) after vibration velocity, before the temperatures.
- `pumpflow/binding/summary.py`: `_has_shaft_probes(branch)` sets `TestDataSummary.shaft_displacement`.
- Docs: `docs/UI_SPEC.md` (standard channels paragraph), `docs/concepts/mechanical-run.md` (role list + a "Shaft displacement" paragraph saying limits come in sprint 3: write it so sprint 3 only replaces the limit sentence).
- Tests: `tests/test_mrt_standard_channels.py`, `tests/test_test_summary.py`.

## Reuse

`pump.mechanical_run.MechanicalRunChecker._check_channel` (a role without `role_max` is `info`), `pump.utilities.test_summary._vib_rows` (prints the shaft rows when the flag is set), `webapi.mrt_options` (roles, dimensions, `CHANNEL_GROUPS`, `ROLE_DIMENSIONS` reach the web forms without TypeScript changes), `units.options_for` / `units.to_standard`.

## Tests

- Group adds four probes, µm, role `shaft_displacement`, ordered before the temperatures.
- `units.to_standard(1, "vibration_displacement", "mil") == 25.4`.
- A shaft channel with no limit is `info`; with a `role_max` override (1.2 mil) a 34 µm reading fails.
- `_has_shaft_probes`: true only when a `shaft_displacement` channel has readings; P-9001A summary keeps `shaft_displacement is False`.

## Acceptance

```bash
python -m pytest -q --deselect tests/test_pump_type_ui.py::test_keyboard_focus_restored
python -m mypy pump --ignore-missing-imports      # no new error (main has one local Pint annotation error that CI does not show)
python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out "$TMPDIR/p9001a"   # same verdicts
python -m sphinx -W -q -b html docs "$TMPDIR/sphinx"
npm --prefix web run vendor && npm --prefix web run check && npm --prefix web run parity
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt <edited paths>
git diff --check
```

Black: only files listed in the CI "Black" step must stay clean (`pump/mechanical_run.py`, `pumpflow/settings_codec.py`, `tests/test_test_summary.py`).

## Definition of done

Both apps offer the group; readings in µm or mil are stored, plotted on their own panel and shown in the MRT Check as info; the Annex M shows the shaft rows; all gates green; one commit.

## Assumes

Baseline `fafee28` plus registration (sprint 0). The uncommitted working-tree changes listed under Files exist on `feat/mrt-shaft-displacement` (if they are missing, draft them from this spec).
