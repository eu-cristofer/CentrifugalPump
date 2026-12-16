# Motivation

Approved for registration on 2026-12-03.

## Problem and approach

Type-code lists give limited visual help to trainees or users unsure of the configuration. Five pending SVGs depict grouped vibration locations, not individual construction of all subtypes. A shared guide should improve recognition without guessing equipment types or changing acceptance behavior.

Selecting a code shows a figure, code/name, distinguishing characteristics and links to comparison, measurements and training. Comparison groups OH/BB/VS and requires confirmation. The existing list remains available; inherited values retain precedence.

## Decisions — 2026-12-03

| Decision | Reason |
|---|---|
| API 610-first, existing 18 codes | Align with current inputs; no new engineering taxonomy. |
| Separate construction and measurement groups | Existing `pump_family()` serves vibration behavior, not the gallery. |
| Single packaged catalog and original/cleared sources | Avoid drift across web, desktop, docs and training. |
| Generic diagrams with labels and textual distinctions | Bounded delivery without misleading subtype specificity. |
| Automatic preview; explicit confirmation | Assistance without silent selection changes. |
| Preserve settings, inheritance, calculations and limits | Presentation/education work, not a verdict revision. |
| API/HI-inspired technical organization, no reproduction | Respect licenses; avoid endorsement/equivalence claims. |
| Separate project from `005_documentation-refresh` | That project excludes interface changes and pending SVGs. |

## Provenance

Registration does not adopt owner SVGs. Sprint 1 records public-safe origin/license evidence and a reuse decision. Unknown provenance is not publication permission. Without clearance, use independently created diagrams without consuming owner files. No licensed passages, confidential correspondence or private identifiers in source records.

## Risks and controls

- **Misidentification:** distinguish generic families/exact subtypes; ask users to confirm datasheets/manufacturer documents.
- **Wrong references:** verify editions/clauses; unknowns stay unverified; engineering findings become separate work.
- **Copyright:** approval/clearance gate before adoption; independent-original alternative.
- **Scope growth:** all-code catalog, bounded drawings and verified textual differences first.
- **Platform drift/offline failure:** shared catalog, deterministic derivatives, installed-wheel and `/app/` cache tests.
- **Settings regression:** clearing, inherited-empty states and unchanged round trips explicitly tested.
- **Docs overlap:** coordinate shared pages without modifying project `005`'s tracker or claiming completion.
- **False evidence:** distinguish automation, actual manual checks and pending external feedback; user recruitment is not a release prerequisite.

## Completion

Deliver both interfaces, shared gallery, TR-04 exercises/answers and evaluation checklist. Record limitations honestly; real-case verdicts stay unchanged. Archive only after six verified sprints.
