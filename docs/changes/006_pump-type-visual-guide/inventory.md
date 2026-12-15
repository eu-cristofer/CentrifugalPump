# Inventory — 2026-12-03

Sprint 1 specifies future behavior; no catalog, artwork or UI is implemented here. Baseline code: `41682b4`. Descriptions below come from `pump/vibration.py::PUMP_TYPES`, not an independent standards verification.

## Codes, construction families and measurement groups

| Code | Construction family | Measurement group | Construction characteristics | Planned generic asset |
|---|---|---|---|---|
| OH1 | OH | OH | Horizontal, flexibly coupled, foot-mounted | oh.svg |
| OH2 | OH | OH | Horizontal, flexibly coupled, centreline-mounted | oh.svg |
| OH3 | OH | OH_VIL | Vertical in-line, flexibly coupled, bearing bracket | oh_vil.svg |
| OH4 | OH | OH_VIL | Vertical in-line, rigidly coupled | oh_vil.svg |
| OH5 | OH | OH_VIL | Vertical in-line, close-coupled | oh_vil.svg |
| OH6 | OH | OH6 | High-speed, integrally geared | oh6.svg |
| BB1 | BB | BB | 1–2 stage, axially split | bb.svg |
| BB2 | BB | BB | 1–2 stage, radially split | bb.svg |
| BB3 | BB | BB | Multistage, axially split | bb.svg |
| BB4 | BB | BB | Multistage, single casing, radially split | bb.svg |
| BB5 | BB | BB | Multistage, double casing, radially split | bb.svg |
| VS1 | VS | VS | Single casing, diffuser, discharge through column | vs.svg |
| VS2 | VS | VS | Single casing, volute, discharge through column | vs.svg |
| VS3 | VS | VS | Single casing, axial flow, discharge through column | vs.svg |
| VS4 | VS | VS | Single casing, volute, line shaft, separate discharge | vs.svg |
| VS5 | VS | VS | Single casing, cantilever, separate discharge | vs.svg |
| VS6 | VS | VS | Double casing, diffuser | vs.svg |
| VS7 | VS | VS | Double casing, volute | vs.svg |

All five proposed drawings are **generic**, including OH6. Text distinguishes mounting, coupling, stage count, split direction, casing, flow construction and discharge arrangement; shared geometry does not prove a subtype. OH means overhung; BB between bearings; VS vertically suspended.

`pump_family()` supplies measurement groups, not gallery families. `locations_for()` supplies DE/NDE for OH/BB, drv/pbh for OH_VIL, gb for OH6 and tbh for VS. Preserve its DE/NDE fallback; the guide must not use it to guess an unknown type. Existing drv/pbh mapping applies OH3 diagrams to OH4/OH5; this is existing application behavior, not new standards verification.

## Existing consumers

- `pumpflow/nodes/rated_point.py`: existing combo and `pump_type_hint` (location/limit hint).
- `pumpflow/nodes/test_points.py`: `effective_pump_type` and `pump_type_note`. Wired Rated Point wins even when empty; otherwise a known normalized local code supplies the type. Clearing removes the key.
- `web/src/forms/RatedPointForm.tsx`, `TestPointsForm.tsx`: existing selectors; inherited Test Points control disabled by `view.pump_type_source == 'rated'`.
- `web/src/forms/MrtLogForm.tsx`: contextual type from view; no new local override.
- `pumpflow/webapi.py`: existing `pump_types`/`pump_type_hint`; preserve signatures. Additive catalog transport uses `web/src/engine/{types.ts,client.ts,boot.js}`.
- `pumpflow/engine.py`: must remain Qt-free. Persistence/settings codec keep the existing schema.

## Owner files and selected route

Read-only inspected: `docs/_static/pump_types/{oh,bb,oh_vil,oh6,vs}.svg`. Grouped vibration-location schematics, modification date 2026-11-26, Git-untracked, unknown authorship/license. The user's request is not provenance evidence. **Adoption not cleared.** Keep originals untouched/unstaged; create five independently designed original generic configurations from abstract construction facts, not from these SVGs or licensed figures. See [sources.md](sources.md).

## Planned implementation

Qt-free `pump/pump_types.py`: `get_type(code, lang='en')` returns metadata or `None`; `catalog(lang='en')` covers `PUMP_TYPES`. Entries expose code, presentation family, existing measurement group, localized description/distinctions, generic flag, asset ID, construction/measurement SVG, locations and provenance. Package assets under `pump/design/pump_types/` through `pyproject.toml`; load via `importlib.resources`. No engineering rule duplication.

The app has no general UI-language preference. Use an **ephemeral guide-local en/pt control**, independent of report language and project settings, with shared bilingual catalog data and existing `LocalizationHelper` where appropriate. Do not claim broad UI localization.

`web/scripts/vendor.mjs` uses `PYTHON || python3`, builds the project wheel; `sw-lib.mjs` precaches distribution files using relative URLs. Prefer catalog SVG data images (no inline DOM markup): wheel contains canonical assets and is cached. No separately authored web/docs catalog. See [interaction.md](interaction.md).

Commands: `python use_cases/build_notebooks.py` rewrites all generated notebooks unexecuted; avoid unrelated churn. `python -m pytest tests/test_notebooks.py` executes them. TR-04 can be hands-on without a notebook; add one only if useful and generation is safely scoped. Web scripts: `vendor`, `check`, `parity`, `build`; use verified `pump` interpreter for `PYTHON`.

## Evidence and planned tests

Sprint 2 implements the shared catalog, bilingual guide labels, five original
generic templates and provenance. `get_type` exposes both rendered SVG views;
no separate top-level SVG accessor was needed. All 91 catalog/resource/baseline
tests pass, including loading an extracted wheel outside the checkout. Black,
mypy and source safety gates pass. QtSvg rendered a measurement image and the
orchestrator inspected it; this is artwork verification, not a UI smoke claim.

Verified `pump` environment: Python 3.12.16, editable public checkout, PySide6 6.11.3. Baseline acceptance: **76 passed** (`test_design_tokens`, `test_qt_free_engine`, `test_persistence_roundtrip`). Sphinx, leak scan and whitespace gates still apply to final sprint changes. New catalog/assets/UI/docs tests and Vitest coverage are planned, not recorded passes. No expected-verdict regeneration.
