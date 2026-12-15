# Sources and artwork clearance — 2026-12-03

## Evidence categories

**Implementation facts:** code inventory, normalization, groups, locations and inheritance are checked against the public source. **Code-recorded standards references:** bibliographic leads, not independently verified in this sprint. **Planned artwork:** not yet created or reviewed; no claim of clearance until actual provenance is recorded.

| Source | Use | Limitation |
|---|---|---|
| `pump/vibration.py::PUMP_TYPES` | Supported codes and current descriptions | Not independent standards validation |
| `pump_family`, `locations_for`, `LOCATIONS` | Existing measurement mapping | Not construction taxonomy; unknown fallback does not classify |
| drv/pbh source docstrings | Existing OH3 mapping applied to OH4/OH5 | Not newly verified endorsement |
| Rated Point/Test Points source | Hints, source precedence and omission behavior | Preserve, not new engineering rules |
| Existing gettext/report localization | Available en/pt mechanism | No app-wide UI language setting |
| Read-only owner SVG inspection | Names/titles/dates and unresolved origin | No adoption/redistribution rights established |

Code comments identify API 610 8th Table 1-1, 11th/12th Table 1 for types; 8th Figures 2-8A/B, 11th Figures 31–33 and 12th Figures 32–34 for locations. **Not independently checked here.** Refer to them as source-recorded references; no invented clauses or licensed text/figures. No verified HI crosswalk is available; defer it rather than asserting equivalence.

## Owner files

`docs/_static/pump_types/{oh,bb,oh_vil,oh6,vs}.svg`: grouped measurement schematics, modification date 2026-11-26, untracked, unknown author/license. **Not cleared for adoption.** User interest in using drawings does not establish rights. Preserve untouched/unstaged; do not trace/redraw their geometry.

## Original-project route

Create five new generic configurations in `pump/design/pump_types/`: oh, oh_vil, oh6, bb, vs. Independently choose geometric primitives from abstract construction facts; no owner/external standard figure, screenshot or private report input. All are general configuration diagrams, not exact cutaways. Measurement overlays use authoritative location keys and documented explanatory anchors, not engineering coordinates or new location rules.

Before adoption, record for each asset: identity/path, actual creator/generator, creation date/method, implementation facts used, explicit no-owner/no-external-figure inputs, applicable license and basis, supported codes/generic limitations, actual safety/provenance review and deterministic derivative route. Do not invent unknown identities, rights or review results. Existing repository licensing may govern original project contributions only after checking the actual license; no new legal policy.

Canonical SVGs/metadata travel in the wheel via package-data and `importlib.resources`. Web data images and documentation derivatives consume those sources, retain provenance links and are not separately authored. Reject scripts, event attributes, external references and active embedded content. No unsafe inline SVG DOM insertion.

## Gates

Sprint 2 adds independent original templates and per-asset metadata at
`pump/design/pump_types/provenance.json`. The orchestrator reviewed the actual
existing Apache-2.0 LICENSE and the source-only drafting route on 2026-12-03.
No owner geometry or external figures were inputs. Each diagram remains generic;
automated safety and wheel-resource checks are required before closing sprint 2.
The artifact check extracts a wheel and imports it independently of the checkout,
matching normal installation; direct ZIP imports are not a new supported runtime.

Review source evidence category, 18-code coverage and actual clearance for every adopted asset. Confirm owner files untouched. Leak-scan only explicit public deliverables with the private word list, never copy its contents. Build Sphinx with warnings as errors and run `git diff --check`. Independent standard verification, external artwork adoption and HI taxonomy expansion are outside this delivery.
