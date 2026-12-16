# 008_shaft-displacement-limits — API 610 shaft-displacement limits in the MRT

Let the mechanical running test log proximity-probe readings (shaft displacement, peak-to-peak, X/Y at each radial bearing) and judge them against the API 610 shaft limits of the governing edition: 8th Tables 2-5 / 2-6, 11th and 12th Tables 8 / 9 (10th: 11th values, unverified). The limit is (k/n)^0.5 µm, rounded to two significant figures and capped (50 µm for OH/BB, 100 µm for VS). The same Python serves the desktop and the web. The witness can still override a limit in the MRT Check. Discrete-frequency displacement, the +30 % outside the preferred region and runout subtraction stay out of scope (stated in the docs).

Status: ready to archive · Approved: 2026-12-15 · Branch: feat/mrt-shaft-displacement

Baseline: `fafee28` (main after PR #19). The highest project number found under `docs/changes/` and `docs/archive/` is 007. See [MOTIVATION.md](MOTIVATION.md).

# 008_shaft-displacement-limits — Loop Protocol

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
   Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 008_shaft-displacement-limits` or
   `/sprint-loop run 008_shaft-displacement-limits`: the drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `008_shaft-displacement-limits sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 008_shaft-displacement-limits`.

## Standing scope

- Licensed sources are read privately (`../CentrifugalPump-data/standards/API 610 - 8a. Edition_FULL.md`, `- 11a. EDIÇÃO_FULL.md`, `- 12th_FULL.md`). The public repo quotes clause/table numbers and short phrases only; no copied tables.
- `verified = true` only for values checked against the licensed text (8th, 11th, 12th). The 10th has no text: 11th values, `verified = false`, so its verdicts are provisional.
- Bearing-housing limits, the high-speed rule (Figures 34/35), existing verdicts and fixtures stay unchanged. `examples/user/P-9001A_MRT_reference.pumpflow` keeps its verdicts; `tests/fixtures/v1/expected.json` and the private `expected/` are not regenerated.
- Python only (`pump`, `pumpflow`); the web gets the same behaviour through `webapi` (vendor + parity). No TypeScript computes a limit.
- New strings for reports go into both `.po` catalogs. Design tokens only.

## Gates

Commands run from `CentrifugalPump/` in the `pump` env with `PYTHONNOUSERSITE=1 QT_QPA_PLATFORM=offscreen MPLBACKEND=Agg`. On macOS deselect `tests/test_pump_type_ui.py::test_keyboard_focus_restored` from the full run. Browser-used Python changes need `npm --prefix web run vendor` (with `PYTHON` set) before `parity`. Every sprint runs `git diff --check` and leak-scans its edited public paths against `../CentrifugalPump-data/wordlist.txt`.

Registration authorizes sprint 0 only; a later `next`/`run` authorizes implementation and sprint commits, not push or PR.

## Tracker

- [x] [Sprint 1 — Shaft-displacement channels](sprint-1.md) — done 2026-12-15
- [x] [Sprint 2 — Edition limits: data and library](sprint-2.md) — done 2026-12-15
- [x] [Sprint 3 — Apply the limits in the MRT Check and Annex M; docs and verification](sprint-3.md) — done 2026-12-15
