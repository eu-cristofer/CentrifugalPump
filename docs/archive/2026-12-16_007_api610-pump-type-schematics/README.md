# 007_api610-pump-type-schematics — original, technically reviewed schematics

Build on the completed visual guide with original subtype-specific engineering schematics for OH1–OH6, BB1–BB5 and VS1–VS7, including BB1-A/BB1-B presentation variants. Verify defining features, special considerations and measurement guidance against API 610, 12th edition, then share them across web, desktop, documentation and training. Classification is not proof of full equipment compliance; drawings are independently designed, not traced or reproduced API figures.

Status: ready to archive · Approved: 2026-12-03 · Branch: feat/api610-pump-type-schematics

Baseline: `f6768ff`, parent `feat/pump-type-visual-guide`. The highest active/archive number found is 006. Keep [006](../2026-12-16_006_pump-type-visual-guide/README.md) and its completed tracker/evidence unchanged. See [MOTIVATION.md](MOTIVATION.md).

# 007_api610-pump-type-schematics — Loop Protocol

Each run MUST:
1. Read this README top to bottom. Pick the FIRST sprint whose checkbox is `[ ]`.
    Never skip ahead; never start a sprint whose predecessor is unchecked.
2. Open its sprint-N.md and verify the "Assumes" line against the code. If an
   assumption fails, fix forward only if trivial; otherwise write
   `BLOCKED: <reason>` under the tracker line and STOP (do not tick).
3. Implement exactly the sprint's scope (via `/sprint-loop next 007_api610-pump-type-schematics` or
   `/sprint-loop run 007_api610-pump-type-schematics`: the hosted drafter drafts, the orchestrator
   reviews/applies). Resist scope creep.
4. Run the sprint's Acceptance commands — all must pass.
5. Update the changelog (one bullet per user-visible change).
6. Tick the checkbox `[x]` and append `— done YYYY-MM-DD`.
7. Commit in one commit: `007_api610-pump-type-schematics sprint N: <title>`.
8. When all sprints are checked, mark the project `Status: ready to archive` and
   archive it later with `/sprint-loop archive 007_api610-pump-type-schematics`.

## Standing scope

- Five bounded autonomous runs, about eight hours each. Use independently designed parametric geometry and semantic feature variants, not 18 manufacturing cutaways. If complete artwork/review cannot fit sprint 2, stop and request an approved split; never silently reduce coverage.
- Guide verification is edition 12 only. Show that scope explicitly without changing the selected acceptance edition or implying verification of older editions.
- Licensed source: private sibling `standards/API 610 - 12th_FULL.md`, read for verification only. Consult the original PDF for ambiguous OCR/figures; do not invent unreadable details. Essential unresolved facts block dependent work; optional alternatives may remain explicitly unresolved.
- Public deliverables contain concise original explanations, feature records and clause references, not copied tables, passages, standard figures, traced geometry, layout imitation or private identifiers. Source figures may inform factual checking, never geometry generation.
- Distinguish classification verification, measurement verification and original-artwork provenance. No blanket verified/compliant badge. OH1/OH4/OH5/BB4 conditions explain purchaser specification and manufacturer experience, not automatic rejection.
- Preserve physics, acceptance/limits, existing code membership, `pump_family`, `locations_for`, `vibration_keys`, project schema and report templates. Description corrections are permitted after source review, with regression. A measurement discrepancy becomes separate scoped guidance and an issue, not an unapproved engine change. No expected-verdict regeneration.
- BB1-A/BB1-B are ephemeral presentation variants of stored BB1, not new engine codes or saved fields. Language and variant choices never mutate project/report settings.
- Reuse shared catalog, packaged assets, tokens and existing interfaces. Keep unknown/empty, clearing omission, inherited-empty read-only and explicit confirm/cancel semantics. Qt UI helpers stay outside the engine import path.
- Preserve existing owner SVGs and unrelated working-copy changes. Public code works independently of private sources; no private edits unless necessary and separately authorized under their repo instructions.

## Gates and authorization

Commands below run from `CentrifugalPump/` in `pump`, Python 3.12+, editable `.[dev,gui,docs]`, preferably Node 22. Use `mamba-env` if needed. Browser-used Python changes require `vendor` before `parity`, with `PYTHON` set to the verified interpreter. On this Windows/Git Bash checkout, use `MSYS_NO_PATHCONV=1 PUMPFLOW_BASE=/app/` for the production-base build.

Every sprint runs `git diff --check` and leak-scans all actual edited public paths with the private word list. Never publish private scan matches/case logs. Black-check new clean helpers and add them to the CI allowlist; avoid unrelated formatting. Required GUI checks execute, not silently skip; long-running tests need sufficient timeout/background execution. Real-case check runs from workspace root with the verified interpreter; aggregate evidence only.

Registration authorized sprint 0; the subsequent run invocation authorizes implementation and sprint commits, not push. New test/helper paths in specs are planned deliverables. Root README/changelog and Sphinx planning-folder exclusion are registration integration, not completed functionality.

## Tracker

- [x] [Sprint 1 — Technical definitions and source contracts](sprint-1.md) — done 2026-12-03
- [x] [Sprint 2 — Original parametric construction schematics](sprint-2.md) — done 2026-12-04
- [x] [Sprint 3 — Measurement-view verification](sprint-3.md) — done 2026-12-05
  Source-access blocker resolved 2026-12-05: owner provided the licensed PDF; Figures 32–34 privately inspected. No source images or geometry are published.
- [x] [Sprint 4 — Shared guide, documentation and training](sprint-4.md) — done 2026-12-05
- [x] [Sprint 5 — Technical and software regression evaluation](sprint-5.md) — done 2026-12-05

Evidence: [verification.md](verification.md). External feedback remains pending;
[evaluation.md](evaluation.md) is a prepared protocol, not participant results.
