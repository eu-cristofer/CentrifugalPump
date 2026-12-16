# 009_web-performance-explorer — Performance Explorer in the web, resizable side panel

Two web improvements:
- **The Performance Explorer works in the browser like in the desktop.** It shows three linked panes (Q×H, Q×P, Q×η) with every wired fit, the measured, corrected and ad-hoc points, the rated flow and a readout. The readout gives each model's values at a chosen flow, with Δ % against the first model.
- **The right side panel can be resized**, by dragging or with the keyboard, and the width is remembered.

The Explorer's data comes from one Qt-free Python source, used by both the desktop dialog and `webapi`. TypeScript only draws.

Status: archived 2026-12-16 (PR #24) · Approved: 2026-12-16 · Branch: feat/web-performance-explorer

Baseline: `2c95d28` (main after PR #23). The highest project number found under `docs/changes/` and `docs/archive/` is 008. See [MOTIVATION.md](MOTIVATION.md).

# 009_web-performance-explorer — Loop Protocol

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
   Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 009_web-performance-explorer` or
   `/sprint-loop run 009_web-performance-explorer`: the drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `009_web-performance-explorer sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 009_web-performance-explorer`.

## Gates

Commands run from `CentrifugalPump/`:
- **Environment:** the `pump` env with `PYTHONNOUSERSITE=1 QT_QPA_PLATFORM=offscreen MPLBACKEND=Agg`. On macOS, deselect `tests/test_pump_type_ui.py::test_keyboard_focus_restored` from the full run and run it alone.
- **Web:** Python used by the browser needs `npm --prefix web run vendor` (with `PYTHON` set) before `parity`.
- **Black:** check **every** file listed in the "Black" step of `.github/workflows/ci.yml` that the sprint touches. In 008, `pumpflow/binding/summary.py` was missed, and CI failed.
- **Every sprint:** run `git diff --check`, and leak-scan the edited public paths against `../CentrifugalPump-data/wordlist.txt`.

Registration authorizes sprint 0 only. A later `next`/`run` authorizes implementation and sprint commits, not a push or a PR.

## Tracker

- [x] [Sprint 1 — Resizable side panel](sprint-1.md) — done 2026-12-16
- [x] [Sprint 2 — Explorer data: one Qt-free source, readout flow setting, webapi view](sprint-2.md) — done 2026-12-16
- [x] [Sprint 3 — Explorer form and chart in the web](sprint-3.md) — done 2026-12-16
- [x] [Sprint 4 — Docs, roadmap and visual verification](sprint-4.md) — done 2026-12-16
