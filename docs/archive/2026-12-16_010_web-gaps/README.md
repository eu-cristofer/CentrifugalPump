# 010_web-gaps — Loop Protocol

Close the gaps users notice in the web app: four node forms and Pump Selection that only the
desktop can edit, no documentation link, no chart PNG export or zoom reset, and fine-grained
undo.  Why and how: [MOTIVATION.md](MOTIVATION.md).

One sprint is one pull request: sprint N+1 starts from `main` after PR N is merged.

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
   Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 010_web-gaps` or
   `/sprint-loop run 010_web-gaps`: the drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `010_web-gaps sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 010_web-gaps`.

## Tracker

- [x] [Sprint 1 — docs link, PNG export, zoom reset, undo](sprint-1.md) (`feat/web-toolbar-polish`) — done 2026-12-16
- [x] [Sprint 2 — forms for Point, Trim, System Curve, Operating Point](sprint-2.md) (`feat/web-forms-analysis`) — done 2026-12-16
- [x] [Sprint 4 — chart zoom toolbar](sprint-4.md) (`feat/web-chart-toolbar`), runs before sprint 3 — done 2026-12-16
- [x] [Sprint 3 — Pump Selection in the browser](sprint-3.md) (`feat/web-forms-selection`) — done 2026-12-16

Status: ready to archive
