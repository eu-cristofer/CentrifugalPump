# 006_pump-type-visual-guide — construction and measurement guidance

Provide an original, shared visual guide to API 610 pump-type codes in the Python library, PumpFlow web and desktop, documentation, and training. Selecting a type immediately shows its illustration and distinguishing characteristics; a comparison dialog helps users who do not know the code. This is construction identification, not hydraulic selection for a service.

Status: ready to archive · Approved: 2026-12-03 · Branch: feat/pump-type-visual-guide

Code baseline: `41682b4`. Registration starts from `docs/documentation-refresh`, which contains project `005`'s registration. Its implementation is not a prerequisite. Coordinate overlapping documentation without changing that project's scope or tracker.

See [MOTIVATION.md](MOTIVATION.md) for decisions and risks.

# 006_pump-type-visual-guide — Loop Protocol

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
    Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 006_pump-type-visual-guide` or
   `/sprint-loop run 006_pump-type-visual-guide`: the hosted drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `006_pump-type-visual-guide sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 006_pump-type-visual-guide`.

## Standing rules

- Cover OH1–OH6, BB1–BB5, VS1–VS7. API 610-first; optional HI descriptions require verified references, not automatic equivalence or a full second taxonomy.
- Preserve `pump/vibration.py`: `PUMP_TYPES` supplies codes; `locations_for()`, `vibration_keys()` and `LOCATIONS` supply measurements. `pump_family()` returns measurement groups OH/OH_VIL/OH6/BB/VS, not gallery families OH/BB/VS; do not change it.
- No physics, verdict, limit, classification-validation, report-template or schema changes. Route technical discoveries separately. Do not regenerate expected verdicts.
- One presentation catalog and canonical packaged artwork. Deterministic web/docs derivatives are allowed; independently maintained copies are not.
- Original or appropriately licensed drawings only; no copying/tracing standard figures, licensed passages, endorsement claims, new branding or legal policies. Unknown references remain unverified.
- Separate **construction** and **measurement** views. Label generic diagrams per code. Prefer bounded artwork plus textual distinctions over 18 bespoke drawings in one sprint.
- Keep the list and update only the preview automatically. Comparison requires explicit confirmation. Empty/unknown states never auto-select or add validation.
- Preserve existing `pump_type`, omitted cleared values and wired Rated Point precedence, including inherited-empty Test Points states. Show origin, keep inherited control read-only; no asset paths in saved projects.
- Keep library/engine Qt-free. Use existing tokens and localization mechanisms; never manually edit generated `web/src/tokens.css`.
- Six bounded runs, approximately eight hours each; leave each delivery shippable.

## Owner artwork

Untracked `docs/_static/pump_types/{bb,oh,oh_vil,oh6,vs}.svg` remains untouched and unstaged during registration. Sprint 1 inventories it read-only. Adoption requires documented owner approval and cleared origin/license; otherwise create independent original artwork without copying/tracing those files. Project `005`'s prohibition remains in force for its own runs.

## Verification conventions

Commands run from `CentrifugalPump/` unless stated otherwise. Use `pump`, Python 3.12+, editable `.[dev,gui,docs]`, preferably Node 22; use `mamba-env` on missing dependencies. New paths/functions in sprint specs are planned, not claims of existing APIs.

Every sprint runs `git diff --check` and scans explicit edited public paths with `python tools/leak_scan.py --words ../CentrifugalPump-data/wordlist.txt <paths>`. Never copy private cases/word-list contents. Black-check new clean Python and add paths to CI's existing check; do not indiscriminately reformat legacy files. Refresh web `vendor` before `parity` whenever browser-used Python changes. Required GUI tests must execute, not silently skip; manual results must reflect checks actually performed.

Registration authorized sprint 0; the subsequent `/sprint-loop run` invocation
authorizes implementation and one commit per sprint, not push.

## Tracker

- [x] [Sprint 1 — Inventory, sources and interaction specification](sprint-1.md) — done 2026-12-03
- [x] [Sprint 2 — Shared catalog, original artwork and packaging](sprint-2.md) — done 2026-12-03
- [x] [Sprint 3 — Web preview and visual comparison](sprint-3.md) — done 2026-12-03
- [x] [Sprint 4 — Desktop preview and visual comparison](sprint-4.md) — done 2026-12-03
- [x] [Sprint 5 — Documentation gallery and training](sprint-5.md) — done 2026-12-03
- [x] [Sprint 6 — Regression, offline checks and delivery review](sprint-6.md) — done 2026-12-03

Final evidence: [verification.md](verification.md). External user feedback is
pending; the prepared [evaluation protocol](evaluation.md) does not claim results.
