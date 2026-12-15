---
myst:
  html_meta:
    "description lang=en": "Canonical training case: turning a scanned vendor test record into a report with every verdict traced to record, clause and code."
---

# TR-03 · Canonical case: from the vendor test record to the report

**Goal.** Take a vendor's factory-test record (a scanned PDF) and turn it into a report
whose every verdict can be traced to a page of the record, a clause of the governing
standard and a line of code.  The case is **P-9001B**, the canonical case of this
training: a Vendor A Model M1 (OH6, integrally geared), witnessed by a third-party
inspector, with the same rating as TR-01 (9.8 m³/h, 333.8 m).

This module is about **judgement on a real record**: what was wrong in the first draft
and how it was found.  TR-01 is the prerequisite (tolerances, NPSH, vibration).

**Companion material.** No new notebook: the checks run in the workbench (or headless
with `python -m pumpflow.export_cli`) and in a small calculation script you write for the
report (section 7).  The UC-05 notebook covers the NPSH fit.

---

## 1 · The record

| Item | P-9001B |
|---|---|
| Record | scanned PDF, 73 pages, no text layer |
| Content | datasheet (as built), test data and curves, NPSH table, 23 vibration spectra, noise, hydrostatic test, teardown, ITP, material certificates, PMI, hardness, PT, RT, wall thickness |
| Tests | performance + NPSH, 4 h mechanical run, hydrostatic, post-test inspection |
| Witness | third-party inspector stamps on each sheet (witnessed / reviewed) |

**First job: a page map.**  For every value you will use, write down the page.  The
report cites it, the calculation script carries it as a comment (`# p.2`), and anyone
can check the number against the scan.

Things the page map surfaced on P-9001B:
- the hydrostatic sheet carries the **other unit's tag** (P-9001A) for this serial number;
- the ITP promises a mechanical-run data sheet that is **not** in the record: only the
  spectra are;
- the final-inspection witness point of the ITP is **unsigned**;
- the NDE summary exists in **two versions** with different methods for the same part.

None of these changes the test result; all of them block release.  They become numbered
comments: title, fact with the page, *required action*.

## 2 · Lesson 1: which edition governs?

Two documents disagreed.  The vendor's as-built specification sheet said the **12th
edition** governs; the purchaser's certified data sheet (an earlier revision) named the
**8th edition** with the client spec at an older revision.  The first workbench project
was set to the **11th**, which neither document named.

- Read **both** the purchaser's data sheet and the vendor's sheet **before** entering
  anything; also read the purchaser sheet's notes for extra acceptance rules (here, an
  NPSH margin of at least 0.6 m up to 110 % of rated flow).
- When they disagree on the edition, the choice is the purchaser's.  The canonical case
  adopted the 12th edition with N-553 rev E and stated the divergence in the report.
- In **Rated Point**, set *Standard / edition* and *Client overlay* to match, and cite
  clauses of that edition in the report.

## 3 · Lesson 2: rated data typed twice drift apart

| | Datasheet | First project |
|---|---|---|
| Rated head | 333.8 m | 322.8 m |
| Rated speed | 10 211 r/min | 10 201 r/min |

The Annex M chart header printed 322.8 m.  The head verdict did not change (the corrected
head at rated flow was 333.9 m), but a report that prints a rated head different from
the datasheet is not defensible.

- Compare the Annex M header and the node status lines with the datasheet.
- A difference is a **finding to resolve**, not something to fix silently in one place.

## 4 · Lesson 3: the NPSH curve fit

Concept: {doc}`../concepts/npsh`.

API 610 fixes the fit for **head and power** only: least squares, "typically, not less
than a third order" (12th 8.3.3.4; the 11th says third or fourth order).  The NPSH3-vs-flow
curve is left to HI 14.6 / ISO 9906, and HI 14.6 (14.6.3.4) asks only for a "best-fit"
curve, "smoothly fitted" through the measured points, with no polynomial order.  The
degree is an engineering choice: justify it.  The first project fitted NPSH with degree 2:

| Fit | NPSHr at rated flow | R² | Largest residual | Note |
|---|---|---|---|---|
| Degree 2 | 1.12 m | 0.80 | 0.75 m | negative between 6 and 8 m³/h |
| **Degree 3** | **0.75 m** | **0.985** | 0.23 m | adopted |
| Linear interpolation of the neighbouring points | 0.83 m | | | |
| Vendor, at rated flow | 0.8 m | | | |

The degree-2 parabola was pulled by the run-out point (3.83 m at 11.8 m³/h) and the
low-flow point.  "1.12 m, a conservative estimate" was the wrong reading: it was a fitting
artefact.

Practice:
- set the **NPSH node degree to 3** unless the data say otherwise;
- compare degrees (R², residuals, sign of the curve, value at rated flow against the
  interpolation of the neighbouring points) and state the choice;
- plot the measured points, the fit, NPSHa and a **control line** at the vendor's NPSHr at
  rated flow; where the fit waves between sparse points, the measured points govern.

With 6 points, a degree-4 fit passes almost through every point (R² = 1.000): it is
over-fitted and tells you nothing new.

The verdict did not depend on the fit: margin 2.4 − 0.8 = 1.60 m and ratio 3.0 against
N-553 rev E 7.3 (≥ 0.8 m and ≥ 1.15).

## 5 · Lesson 4: a limit the tool marks *unverified*

Concept: {doc}`../concepts/vibration`.

P-9001B runs at about 10 200 r/min, so the 12th edition's high-speed rule (Figure 35)
raises the vibration limit above the basic 3.0 / 2.0 mm/s of Table 8.  The tool computed
4.1 mm/s overall and 2.7 mm/s discrete, but marks the 12th-edition vibration table as
**unverified**: the equation of Figure 35 could not be checked against the licensed text.

- Do not quote an unverified limit as the basis of a verdict.
- Judge against the **verified** basic limit when the measurement allows it: P-9001B
  measured at most about 1.0 mm/s overall and 0.33 mm/s discrete, below even 3.0 / 2.0.
- Show the tool's value as "not verified" and say why.

Also note the frequency band: the vendor's overall value covered 0-10 kHz, wider than the
5-1000 Hz of 12th 6.9.4.2, so the comparison errs on the safe side.

## 6 · Lesson 5: what is missing is a finding

Concept: {doc}`../concepts/mechanical-run`.

The mechanical run had pressurized lubrication but **no oil or bearing temperatures**.
The oil-rise rule exists in every edition:

| Source | Clause | Pressurized lubrication |
|---|---|---|
| API 610 8th | 2.9.2.3 a | bearing oil temperature rise ≤ 28 °C during shop testing |
| API 610 11th | 6.10.2.4 a) | rise ≤ 28 K |
| API 610 12th | 6.10.2.7 a) | rise ≤ 28 K; temperature stabilization only "if specified" (8.3.4.2) |
| N-553 rev E | 9.20 | run until oil and bearing temperatures stabilize (≤ 2 K in 30 min) |

The workbench shows this honestly: the MRT Check reports **PASSED (not fully assessed)**
because the oil-rise rule could not be evaluated.  The report says the same and asks for
the data sheet.

## 7 · Lesson 6: shut-off and the rising curve

- **Shut-off not tested.**  The 12th edition (8.3.3.4) accepts that integrally geared,
  high-energy or multistage pumps may not be tested at shut-off, because of the fast
  temperature rise there.  The Compliance node reports "shut-off not tested"; record the
  waiver.
- **Rising curve.**  P-9001B's head at 3.4 m³/h was lower than at 6.6 m³/h.  A
  continuously rising curve is required only if it is specified, or with parallel
  operation without individual flow control (TR-01 §4).  Ask the purchaser to confirm
  the A/B pumps do not run in parallel, and ask the vendor for a stability assessment.

## 8 · Reproducibility: numbers from code, charts from the project

Two rules make the report checkable:

1. **Every computed number in the text comes from a calculation script** that carries
   the page of each input and uses only the standard library (so anyone can rerun it):
   deviations at rated flow, the NPSH fits and margins, hydrostatic pressures, run
   duration, noise.  The script and its output go into an appendix.
2. **Charts come from the project, headless**:

   ```bash
   python -m pumpflow.export_cli P-9001B.pumpflow --formats tex --lang pt --summary --out out/
   ```

   The export writes the performance, NPSH and mechanical-run charts and the Annex M
   test curve, test-points/vibration and high-speed-limit charts.  Look at every chart
   before using it: fits that wave or go negative are commented in the text.

Report structure used for the canonical case: **summary** (unnumbered, own page, with
the verdict and the open points) · introduction · references · one subsection per test,
each ending in a verdict · numbered comments · conclusion · calculation appendix ·
workbench appendix (node status lines and charts) · the vendor record as an annex.

---

## Exercises

1. The datasheet says "API 610 12th edition governs"; the project is set to the 11th.
   Which two things do you change, and which clause would you cite for the head and
   power fit?
2. NPSH3 at rated flow: vendor 0.8 m; NPSHa 2.4 m.  Check N-553 rev E 7.3.  Then a
   degree-2 fit gives 1.12 m: does the verdict change?
3. A pump at 10 200 r/min reads 1.0 mm/s overall and 0.33 mm/s discrete.  The tool shows
   a 4.1 mm/s limit marked unverified.  What do you write as the basis of the verdict?
4. The mechanical-run record has no oil temperatures; lubrication is pressurized.  Which
   clauses do you cite under the 12th edition with N-553 rev E, and what do you ask for?
5. The shut-off point was not tested on an integrally geared pump.  Pass, fail or
   waiver?  Which clause?
6. The head at minimum flow is 3 m below the head at 6.6 m³/h.  When is that a defect?

## Answers

1. *Standard / edition* = API 610 12th and the client overlay (N-553 rev E) on the Rated
   Point; cite 12th **8.3.3.4** ("typically, not less than a third order").
2. Margin 2.4 − 0.8 = **1.60 m ≥ 0.8** ✓; ratio 2.4/0.8 = **3.0 ≥ 1.15** ✓.  With 1.12 m:
   margin 1.28 m, ratio 2.13: still passes, but report the fit degree you used and why
   (degree 2 was a poor fit here).
3. The **verified basic limits** of 12th Table 8 (3.0 mm/s overall, 2.0 mm/s discrete):
   the readings are below them, so the verdict does not need the unverified 4.1 mm/s.
   Mention the tool's value as not verified.
4. 12th **6.10.2.7 a)** (bearing-oil temperature rise ≤ 28 K) and N-553 rev E **9.20**
   (stabilization, ≤ 2 K in 30 min).  Ask for the mechanical-run data sheet with oil
   inlet/outlet and bearing temperatures through the run.
5. **Waiver**, recorded in the report: 12th **8.3.3.4** accepts that integrally geared
   pumps may not be tested at shut-off.  The Compliance node shows "shut-off not tested".
6. Only if a rising curve is specified or parallel operation without individual flow
   control is specified (TR-01 §4).  Otherwise it is a comment: confirm the operating
   mode and ask the vendor about stability.

## See also

- Other modules: {doc}`TR-01-witness-performance-test`,
  {doc}`TR-02-witness-with-the-browser`.
- Concepts: {doc}`../concepts/acceptance-tolerances`, {doc}`../concepts/npsh`,
  {doc}`../concepts/vibration`, {doc}`../concepts/mechanical-run`.
