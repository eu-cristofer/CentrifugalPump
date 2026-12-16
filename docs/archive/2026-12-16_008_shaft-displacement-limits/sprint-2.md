# Sprint 2 — Edition limits: data and library

## Goal

The acceptance criteria know the API 610 shaft-displacement limit of each edition and pump family, computed from the rated speed. Library only: nothing in `pumpflow` uses it yet.

## Files

- `pump/standards/api610.toml`: a `[editions."N".vibration.shaft]` table for 8, 10, 11, 12:
  - `oh_bb_k`, `vs_k` in µm²·r/min (8th: 5.2e6 / 6.5e6; 10th, 11th, 12th: 5.2e6 / 6.2e6), `oh_bb_cap = "50 µm"`, `vs_cap = "100 µm"`;
  - `source`: table numbers (8th Tables 2-5 / 2-6; 11th / 12th Tables 8 / 9), "peak-to-peak" clause (8th 2.8.3.5, 11th 6.9.3.5, 12th 6.9.4.5), "rounded to two significant figures", the note that Figures 34 / 35 are bearing-housing only, and the 6.2 vs (10 000/n)^0.5 mils = 6.45·10⁶ note; the out-of-scope parts (discrete frequencies, +30 % outside the POR, runout);
  - `verified = true` for 8, 11, 12; 10th `verified = false`, "11th values; 10th-edition text not consulted".
- `pump/vibration.py`: `ShaftDisplacementRule` (frozen dataclass next to `HighSpeedRule`): `oh_bb_k`, `oh_bb_cap`, `vs_k`, `vs_cap`, `source`, `verified`; `from_table(t)` (None when absent); `limit(pump_type, speed) -> dict` `{"limit": Q_ µm, "basis": str}` = `min(_two_significant(sqrt(k / n)), cap)`, basis such as "Table 8 / 2-5 shaft (OH, BB), 2980 r/min"; `None` when speed is missing or not positive.
- `pump/acceptance.py`: `VibrationCriteria.shaft` (default None), filled in `from_table` from the `shaft` sub-table (as `high_speed`); when the shaft table is present and not verified, add a "shaft vibration limits" entry to `AcceptanceCriteria.unverified` following the existing `_VIBRATION_PART` handling (check how overlays merge sub-tables, `_merge_sub`).
- Tests: `tests/test_pump_type_vibration.py` (or a new `tests/test_shaft_displacement.py`, added to the CI Black list if clean).

## Reuse

`pump.vibration._two_significant`, `limit_group`, `HighSpeedRule.from_table` pattern, `pump.acceptance._parse_quantity`, `AcceptanceCriteria.load("api610:N", client=...)`, `_VIBRATION_PART`.

## Tests

- 12th: OH2 at 2980 r/min → 42 µm; OH2 at 1480 → 50 µm (cap; 59 before the cap); OH6 at 10 301 → 22 µm; VS6 at 1780 → 59 µm. 8th: VS6 at 1780 → 60 µm; BB1 at 2980 → 42 µm.
- No pump type → OH/BB table. Missing speed → None.
- 10th criteria list "shaft vibration limits" in `unverified`; 8th/11th/12th do not.
- The housing limits and the high-speed rule are unchanged (existing tests stay green).

## Acceptance

```bash
python -m pytest -q tests/test_pump_type_vibration.py tests/test_acceptance*.py tests/test_shaft_displacement.py
python -m pytest -q --deselect tests/test_pump_type_ui.py::test_keyboard_focus_restored
python -m mypy pump --ignore-missing-imports
python -m pumpflow.export_cli examples/user/P-9001A_MRT_reference.pumpflow --out "$TMPDIR/p9001a"   # same verdicts
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt <edited paths>
git diff --check
```

## Definition of done

`AcceptanceCriteria.load("api610:12").vibration.shaft.limit("OH2", Q_(2980, "rpm"))` gives 42 µm with a clause basis; every edition has its table; 10th flagged unverified; no verdict changes anywhere; one commit.

## Assumes

Sprint 1 committed (`shaft_displacement` role exists). The licensed texts are readable in `../CentrifugalPump-data/standards/` for a last check of the coefficients.
