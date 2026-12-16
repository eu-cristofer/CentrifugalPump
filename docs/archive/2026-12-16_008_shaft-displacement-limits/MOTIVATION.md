# 008_shaft-displacement-limits — Motivation

## Problem

API 610 says "pumps furnished with proximity probes shall meet both bearing-housing and shaft-vibration limits". The MRT Log could only record bearing-housing velocity (RMS). A witness of a pump with hydrodynamic bearings and proximity probes (often OH6 integrally geared and BB pumps) had nowhere to log peak-to-peak shaft displacement, and no verdict for it. The Annex M test data summary printed its shaft-displacement rows blank.

The roadmap (`docs/changes/NEXT_STEPS.md` §3) held the limits back: "coefficients differ in the local text (8th 6.5e6 vs 11th OCR 6,2e6), confirm before encoding".

## What the licensed texts say (read 2026-12-15)

| Edition | OH / BB | VS | Discrete | Outside POR |
|---|---|---|---|---|
| 8th | Table 2-5: (5.2·10⁶/N)^0.5 µm, ≤ 50 µm | Table 2-6: (6.5·10⁶/N)^0.5 µm, ≤ 100 µm | 75 % Au (f ≥ N), 33 % (f < N); 2-6: 75 % | +30 % |
| 11th | Table 8: (5.2·10⁶/n)^0.5 µm, ≤ 50 µm | Table 9: (6.2·10⁶/n)^0.5 µm, ≤ 100 µm | f < n: 0.33 Au | +30 % |
| 12th | Table 8: as 11th | Table 9: as 11th | as 11th | +30 % |

- Peak-to-peak, µm (mils): 8th 2.8.3.5, 11th 6.9.3.5, 12th 6.9.4.5. Location: shaft of pumps with hydrodynamic bearings and probe provisions (11th 6.9.3.2 b; 12th 6.9.4.2 b, "both X and Y").
- Values calculated from the basic limits are rounded to two significant figures (table notes).
- The 11th Figure 34 / 12th Figure 35 high-energy allowance is for the **bearing housing** only (figure title; in the 11th the note sits in the housing column), so the shaft formula applies at every speed.
- The VS coefficient is a real difference between editions, not OCR noise: the 11th and 12th texts, converted separately, both print 6.2·10⁶; the 8th prints 6.5·10⁶, consistent with its (10 000/N)^0.5 mils (= 6.45·10⁶ µm²·r/min). The printed SI value of each edition is encoded; the mismatch is noted in `source`.
- N-553 rev E adds no shaft rule.

## Approach

1. Channels (sprint 1): role `shaft_displacement`, unit dimension `vibration_displacement` (µm, mm, mil; Pint's `mil` is an angle, so the label maps to `thou`), the MRT Log channel group "Shaft displacement (proximity probes X/Y, peak-to-peak)", a plot panel, and the Annex M rows shown when probes were logged.
2. Limits (sprint 2): `[editions."N".vibration.shaft]` tables, a `ShaftDisplacementRule` in `pump/vibration.py`, `VibrationCriteria.shaft`.
3. Use (sprint 3): `check_mechanical_run` sets the `shaft_displacement` role limit from the Rated Point (pump type, speed); the Annex M rows carry the measured maximum and the limit; docs, training, roadmap.

## Decisions

- 2026-12-15: limits from the licensed texts, per edition as printed; 10th unverified (owner asked to read the API texts and implement the limits).
- 2026-12-15: the speed is the Rated Point speed (the MRT runs at rated speed; the high-speed housing rule uses the same input).
- 2026-12-15: out of scope: discrete-frequency displacement (needs FFT-filtered displacement; the MRT logs overall values), +30 % outside the POR (the MRT runs at rated flow; Test Points has no displacement columns), runout subtraction (12th 6.9.4.9; the vendor's correction).
- 2026-12-15: sprint 1's code was written in the working tree before registration (orchestrator, without a drafter). Sprint 1 reviews it against its spec with a drafter pass before committing.

## Risks

- OCR misreads a coefficient: mitigated by two independent conversions agreeing (11th, 12th) and the mils/µm cross-check; the printed PDF settles any doubt.
- A real private case logged probe readings under another role: `check.sh` shows any verdict move; it is reported, never hidden by regenerating `expected/`.
- Adding `shaft_displacement` to `ROLES` changes the role combo order in both apps: harmless, but checked by the GUI and web tests.
