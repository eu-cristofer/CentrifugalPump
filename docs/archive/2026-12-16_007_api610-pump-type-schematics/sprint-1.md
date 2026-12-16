# Sprint 1 — Technical definitions and source contracts

## Goal

Establish field-level source evidence and renderer contracts; approximately eight hours, no runtime behavior changes.

## Files

Create project-local `source-matrix.md`, `review-contract.md`, planned `pump/design/pump_types/classification.json`, and `tests/test_pump_type_semantics.py`. Extend CI Black paths. Read private source only; keep 006 unchanged.

## Reuse

`pump/pump_types.py`: `get_type`, `catalog`, `_render_svg`; `pump/vibration.py`: `PUMP_TYPES`, `pump_family`, `locations_for`; existing canonical assets/provenance and UI_SPEC §14.

## Work

- Verify all 18 type definitions against §4.2.2, with concise independently paraphrased per-field facts, edition/clause/status. No copied standard table. Ambiguous essential OCR requires PDF confirmation.
- Review definitions of axial/radial split, double casing, multistage and vertical in-line (§3.1.2/.12/.32/.50/.65); VS6/VS7 are not vertical in-line types.
- Review OH2 centreline support, single bearing housing (§4.2.2.3) and prohibited rear housing support (§9.1.1.1); distinguish OH3 bracket/flexible coupling, OH4 rigid coupling, OH5 direct driver shaft, OH6 integral gearbox/output shaft and orientation alternatives.
- BB1 mounting variants (§4.2.2.8), BB4 ring sections, BB5 outer casing versus inner construction (Annex O.2.2); do not assume every BB5 inner element is diffuser-only.
- VS hydraulic forms and discharge routes, VS4 line shaft, VS5 cantilever/no submerged guides (§9.3.12.2), VS6 diffuser and VS7 volute or combined form (§4.2.2.19).
- Verify §6.2/Table 3 considerations for OH1/OH4/OH5/BB4: guidance, not automatic verdicts.
- Define stable feature IDs, required/forbidden drawn features, optional/alternative states, BB1 ephemeral variants and field-scoped source status. Plan UI changes explicitly, not as-built claims.

## Tests

New data-contract tests cover authoritative code membership/order, references/status/edition, feature applicability and no standard-derived coordinates. Existing catalog/vibration tests must stay unchanged in result.

## Acceptance

```bash
python -m pytest tests/test_pump_type_semantics.py tests/test_pump_types.py tests/test_pump_type_vibration.py
python -m black --check tests/test_pump_type_semantics.py
python -m mypy pump --ignore-missing-imports
python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt pump/design/pump_types/classification.json tests/test_pump_type_semantics.py .github/workflows/ci.yml docs/archive/2026-12-16_007_api610-pump-type-schematics
git diff --check
```

## Definition of done

Every required fact has a reviewed field status and reference; essentials resolved or blocked. Renderer/measurement contracts ready; no copied licensed material or engineering/runtime change.

## Assumes

Baseline `f6768ff` includes completed 006 and its catalog/tests. Licensed text readable privately, PDF available when needed. Existing code/assets inspected before designing the new contract.
