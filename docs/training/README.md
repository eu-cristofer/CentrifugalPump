---
myst:
  html_meta:
    "description lang=en": "Self-paced training modules for engineers who witness API 610 pump Factory Acceptance Tests, with guides, notebooks and exercises."
---

# Training

Self-paced training for engineers who witness API 610 pump Factory Acceptance Tests with
`centrifugal-pump`.  Each module has three parts:
- a **guide** (this folder): what to check and why, with clause references;
- a **worked notebook** in [`use_cases/`](https://github.com/eu-cristofer/CentrifugalPump/tree/main/use_cases) that runs the checks with the
  `pump` library and asserts the answers;
- **exercises** with answers at the end of the guide.

## Learning path

| Order | Module | You will be able to | Read first (concepts) | Time |
|---|---|---|---|---|
| 1 | [TR-01](TR-01-witness-performance-test.md) | Witness an API 610 performance test: which tolerances apply, how to judge head, power, shut-off, efficiency, NPSH and vibration, and the traps | {doc}`../concepts/head-components`, {doc}`../concepts/affinity`, {doc}`../concepts/acceptance-tolerances`, {doc}`../concepts/npsh`, {doc}`../concepts/mechanical-run`, {doc}`../concepts/vibration` | about 2 h |
| 2 | [TR-02](TR-02-witness-with-the-browser.md) | Witness with the browser version: install once, work offline at the bench, export the reports | {doc}`TR-01-witness-performance-test` | about 30 min |
| 3 | [TR-03](TR-03-canonical-case-vendor-record-to-report.md) | Work the **canonical case** P-9001B: from a scanned vendor test record to a traceable report; six lessons from the first draft (governing edition, rated-data drift, NPSH fit degree, unverified limits, missing data, shut-off and rising curve) | {doc}`TR-01-witness-performance-test`, {doc}`../concepts/acceptance-tolerances`, {doc}`../concepts/npsh` | about 1.5 h |

Notebooks: TR-01 has [`TR-01_witness_training.ipynb`](https://github.com/eu-cristofer/CentrifugalPump/blob/main/use_cases/TR-01_witness_training.ipynb);
TR-02 has none (hands-on); TR-03 has none (hands-on, workbench + `export_cli`).

## Before you start

[TR-04 — Pump types and measurement locations](TR-04-pump-types-and-measurement-locations.md)
adds a 30–45 minute hands-on guide with exercises and answers (no notebook), using
the shared [visual gallery](../concepts/pump-types.md). It covers construction,
generic-image limitations, measurement lookup and selection/inheritance.

Read these concept pages first, or keep them open:
- {doc}`../concepts/affinity`: correcting the test to rated speed;
- {doc}`../concepts/head-components`: how head is computed from the gauges;
- {doc}`../concepts/npsh`: NPSHa, NPSH3 and the two NPSH rules;
- {doc}`../concepts/viscosity`: HI 9.6.7 correction of a water curve for a viscous liquid;
- {doc}`../concepts/acceptance-tolerances`: the tolerance tables, edition by edition;
- {doc}`../concepts/system-curve`: system curve and operating point;
- {doc}`../concepts/mechanical-run`: the running test and vibration in RMS;
- {doc}`../concepts/vibration`: limits by pump type and the high-speed chart.

The use-case notebooks (UC-02 performance verification, UC-05 NPSH, UC-11 mechanical
run) are the worked examples behind each step.

## Sources

The tolerance values were checked on 2026-11-16 against the owner's licensed copies of
API 610 8th, 11th and 12th editions and Petrobras N-553 rev D and rev E.  Those texts are
**not** in the repository.  The training quotes clause numbers and short phrases only:
consult your own copy of the standard for the full text.

The shut-off test-point rules (TR-01 §4.1: API 610 8th 4.3.3.2.1, 11th 8.3.3.3 a),
12th 8.3.3.4 power density, N-553 rev D 9.14 / rev E 9.13 and 6.1.11) were checked on
2026-11-25 against the same copies, on an anonymised real FAT.
