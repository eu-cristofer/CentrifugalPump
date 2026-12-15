# Planned interaction contract — project 006

**Planned, not built in sprint 1.** Applies to web and desktop; no new codes, vibration mappings, verdicts, project fields, exact cutaways or app-wide localization.

## Shared boundary

Planned Qt-free `pump/pump_types.py`: `get_type(code, lang='en')` returns known normalized metadata or `None`; `catalog(lang='en')` returns JSON-safe entries covering exactly `PUMP_TYPES`. Expose presentation family separately from authoritative `pump_family()` measurement group. Descriptions, distinctions, generic flag, both SVG views, locations and provenance come from shared packaged sources. Existing `pump_types`/`pump_type_hint` APIs remain compatible; new catalog transport is additive.

## Inline preview and comparison

Below the existing list, automatically update the selected type's code, description, distinctions and figure. Construction is default; measurement view explicit. Show **General configuration; not an exact cutaway** for every generic drawing, including OH6. Existing source notes remain visible. Preview never writes settings.

“Compare pump types” opens a transient draft-selection dialog: OH/BB/VS families, all codes reachable, no automatically selected representative. Choosing a card changes draft/preview only. Confirm invokes the existing write callback once; Cancel/Escape/dismissal writes nothing and reopening resets draft. An explicit clear action, if offered, must differ from an uninitialized draft and preserve existing key omission. Unchanged confirmation does not add settings representation.

Inherited values allow read-only browsing of other types but no Confirm/clear. Effective project value and origin stay visible. “Open documentation” is a separate explicit user action, never automatic fetching; explain external docs may be unavailable offline.

## States

| State | Presentation | Writes |
|---|---|---|
| Known local | Matching generic figure and description | Existing selector or explicit confirm only |
| Empty local | No type selected, no inferred picture | Opening/cancel never implicitly clears/selects |
| Unknown local | Safely rendered unknown value, no guessed picture | Preserve unless explicit valid selection/clear |
| Known inherited | Effective type, picture and Rated Point origin | No local override |
| Empty inherited | No type supplied by Rated Point; ignore stored local | No local override |
| Unknown inherited | Unknown supplied type, no guessed picture | No local override |

Use current `effective_pump_type`/view-source behavior, not new validation. Never exploit DE/NDE default to guess an unknown code. Missing artwork retains text/locations and reports unavailable image; do not substitute another group.

## Accessibility and localization

Accessible dialog name/description, keyboard-operable controls, visible focus, selection/read-only state independent of color. Move focus into dialog, trap while modal, restore trigger on close if present. Escape cancels; preview updates must not steal focus. Provide localized alternative text and textual location legends; small screens remain usable.

Guide-local en/pt control is ephemeral, independent of project/report language. Language changes preserve draft/layer, codes unchanged; unsupported languages fall back to English. Reuse shared bilingual catalog or existing `LocalizationHelper` catalogs, no independently authored frontend descriptions. Existing forms outside guide can remain English.

## Assets and offline deployment

Use independently created original-project assets per sources.md; owner SVGs excluded. Separate construction and measurement overlay; anchors are explanatory, not measurement coordinates. Render safe authored SVG as data images, not arbitrary DOM markup. No scripts/event handlers/external references.

Prefer SVG text returned by catalog: canonical assets in wheel, worker loads them, images use data URIs. Deterministic public derivatives are permitted if needed, never independent copies. `vendor.mjs` uses `PYTHON` or `python3` to rebuild wheel. Set it to verified `pump` interpreter before vendor/parity. `sw-lib.mjs` caches distribution files using relative URLs; test `/app/`, not just root.

After first online cache population, browsing, both languages/views and confirm/cancel must work offline. First-ever offline installation not promised. Verify Node/browser runtimes before integration; recorded Python environment does not prove interactive runtime availability.

## Documentation and tests

Source-derived gallery covers 18 codes and honest limitations/references. TR-04 guide has fictional exercises/answers, including insufficient-image cases. Optional notebook only if useful; current generator rewrites all notebooks, so avoid unrelated churn.

Planned tests: `test_pump_types` coverage/normalization/parity/localization; `test_pump_type_assets` packaged resources/provenance/SVG safety; `test_pump_type_ui` actual Qt-offscreen preview/draft/confirm/cancel/inheritance/focus; `test_pump_type_docs` shared gallery/training; Vitest equivalents plus base URLs/cache inclusion. Existing Qt-free/persistence/token tests remain. Required actual desktop and `/app/` offline browser smoke results must be recorded honestly; missing runtime is a blocker. Final private aggregate regression only, no expected regeneration or private identifiers in public evidence.

Keep the docs/UI_SPEC pointer labeled planned until its corresponding verified UI delivery. Completion requires adopted sources cleared, both interfaces and required smoke tested, shared docs accurate and public safety gates passed.
