# 011_uat-web — Loop Protocol

A user acceptance testing (UAT) guideline, in Portuguese, for the web app: an inspection
engineer follows it to accept or reject a published version, without programming.  Why:
[MOTIVATION.md](MOTIVATION.md).

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
   Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 011_uat-web` or
   `/sprint-loop run 011_uat-web`: the drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `011_uat-web sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 011_uat-web`.

## Tracker

- [x] [Sprint 1 — roteiro de UAT do PumpFlow web](sprint-1.md) (`docs/uat-web`) — done 2026-12-16

Status: ready to archive
