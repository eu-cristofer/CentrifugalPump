# Sprint 3 — Apply the limits in the MRT Check and Annex M; docs and verification

## Goal

A logged shaft-displacement channel is judged against the edition limit in the MRT Check (desktop and web) and its plot shows the limit line; the Annex M summary prints the measured maximum and the limit; docs, training and the roadmap say what is and is not checked.

## Files

- `pumpflow/binding/acceptance.py`, `check_mechanical_run`: when the Rated Point has a speed and `full.vibration.shaft` exists, set `role_max["shaft_displacement"]` from `shaft.limit(pump_type, rated.speed)` (no pump type → OH/BB, as the housing limits) **before** `role_max.update(ov.get("role_max") ...)`, so a witness override still wins; append the basis to the criteria `source`. Without a speed the channel stays information only.
- `pumpflow/binding/summary.py` + `pump/utilities/test_summary.py`: the shaft rows carry, per bearing (DE, NDE), the highest X/Y reading from the MRT and the limit, in µm, labelled "µm pk-pk" so the mm/s RMS columns do not mislead; "Filtered" rows stay blank. New strings in both `.po` files.
- Docs: `docs/concepts/mechanical-run.md` (limits per edition by table number, rounding, cap, speed input, override, out-of-scope list), `docs/UI_SPEC.md` (MRT Check: shaft limit from the Rated Point), `docs/training/TR-04-pump-types-and-measurement-locations.md` and `docs/training/TR-01-witness-performance-test.md` (what to check on site), `docs/changes/NEXT_STEPS.md` (tick "Shaft displacement (proximity probes) limits", with the edition difference).
- Tests: `tests/test_mrt_standard_channels.py` (replace the "recorded without a limit" test), `tests/test_test_summary.py`, a binding test for the override order.

## Reuse

`pumpflow.binding.acceptance.vibration_limits_for` / `check_mechanical_run` (pattern for `vibration_unfiltered`), `criteria_for`, `MechanicalRunChecker` (limit, status, plot dashed line), `pump.utilities.test_summary.VibrationLine` / `_vib_rows`, sprint 2's `ShaftDisplacementRule`.

## Tests

- Rated Point OH2, 2980 r/min, API 610 12th + MRT Log with the shaft group: Shaft DE X limit 42 µm; readings up to 45 µm → fail; up to 40 µm → pass; MRT Check overall verdict follows.
- A witness `role_max` override for `shaft_displacement` replaces the edition limit.
- No Rated Point speed → `info`, no limit.
- 10th-edition project: the verdict is labelled provisional (unverified part listed).
- Annex M: shaft DE/NDE overall rows show max and limit; P-9001A summary unchanged.

## Acceptance

```bash
python -m pytest -q --deselect tests/test_pump_type_ui.py::test_keyboard_focus_restored
python -m pytest -q tests/test_pump_type_ui.py::test_keyboard_focus_restored
python -m mypy pump --ignore-missing-imports
python -m sphinx -W -q -b html docs "$TMPDIR/sphinx"
python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out "$TMPDIR/p9001a"   # same verdicts
npm --prefix web run vendor && npm --prefix web run check && npm --prefix web run parity && npm --prefix web run build
(cd .. && CentrifugalPump-data/check.sh)   # real cases: report any move, never regenerate expected/
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt <edited paths>
git diff --check
```

Manual: open an MRT Log with the shaft group under a Rated Point (OH2, 2980 r/min, 12th) in `python -m pumpflow` and in `npm --prefix web run dev`; the MRT Check shows the 42 µm limit and the plot its dashed line.

## Definition of done

Shaft displacement is judged in both apps with the edition limit and a clause basis, overrides win, the Annex M prints it, docs and training explain it, the roadmap item is ticked, all gates green; README `Status: ready to archive`; one commit.

## Assumes

Sprints 1 and 2 committed: the channels exist and `VibrationCriteria.shaft.limit` returns the edition limit.
