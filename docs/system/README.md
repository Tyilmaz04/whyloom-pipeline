# longform-pipeline — SYSTEM v3

**START HERE.** This directory is the single active source of truth for both channels: **Whyloom** and **Clarity Atlas**.

If you are a new ChatGPT or Claude Code session picking up this repo, read in this order:

1. [`00_GLOBAL_MASTER_SYSTEM_v3.md`](00_GLOBAL_MASTER_SYSTEM_v3.md) — mission, philosophy, human gates, source-of-truth rule.
2. The correct channel workflow — [`01_WHYLOOM_WORKFLOW_v3.md`](01_WHYLOOM_WORKFLOW_v3.md) or [`02_CLARITY_ATLAS_WORKFLOW_v3.md`](02_CLARITY_ATLAS_WORKFLOW_v3.md).
3. [`03_BENCHMARK_BLUEPRINTS_v3.md`](03_BENCHMARK_BLUEPRINTS_v3.md) — the two approved production-grammar benchmarks.
4. The relevant specialized engine — [`04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md`](04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md), [`05_VISUAL_GENERATION_QC_ENGINE_v3.md`](05_VISUAL_GENERATION_QC_ENGINE_v3.md), or [`06_PUBLISHING_REPURPOSING_v3.md`](06_PUBLISHING_REPURPOSING_v3.md).
5. The current-video STATUS file inside `projects/Whyloom/<video>/` or `projects/Clarity-atlas/videos/<video>/`.

Do **not** start from `Scroll_Theory_Master_Knowledge_Pack_v1.0/` or `projects/Clarity-atlas/MASTER_SYSTEM.md` — both are superseded (short pointer stubs remain at their original paths; full originals are preserved in `system_archive/pre_v3_benchmark_rebuild_2026-08-17/`).

## Files in this system

| File | Purpose |
|---|---|
| `00_GLOBAL_MASTER_SYSTEM_v3.md` | Mission, operating philosophy, human approval gates, source-of-truth order, motion policy, subtitles, cross-channel promotion, learning labels, what's removed vs preserved from v1/v2. |
| `01_WHYLOOM_WORKFLOW_v3.md` | Whyloom positioning, runtime, script grammar, visual density target, visual identity, framing variety. |
| `02_CLARITY_ATLAS_WORKFLOW_v3.md` | Clarity Atlas positioning, format families, runtime, visual density, visual style. |
| `03_BENCHMARK_BLUEPRINTS_v3.md` | The two approved primary benchmarks (one per channel) and what is/isn't transferable from each. |
| `04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md` | CapCut-first production model, final asset numbering, EDIT_PACKAGE spec, EDIT_SHEET.csv schema, SFX cue system. |
| `05_VISUAL_GENERATION_QC_ENGINE_v3.md` | Research standard, visual planning, prompt generation, lightweight visual QC. |
| `06_PUBLISHING_REPURPOSING_v3.md` | Publishing/SEO, TikTok repurposing, vertical video rule, YT Shorts hold status. |
| `07_ANALYTICS_LEARNING_v3.md` | Analytics loop, diagnosis tree, learning-label discipline. |
| `CHANGELOG_v3.md` | This rebuild's record: what changed and why. |
| `templates/` | Reusable per-video templates (see below). |

## Source-of-truth order (summary — full rule in `00_GLOBAL_MASTER_SYSTEM_v3.md`)

1. Newest explicit user decision
2. `00_GLOBAL_MASTER_SYSTEM_v3.md`
3. Channel-specific workflow (`01_WHYLOOM_WORKFLOW_v3.md` / `02_CLARITY_ATLAS_WORKFLOW_v3.md`)
4. `03_BENCHMARK_BLUEPRINTS_v3.md`
5. Specialized engine (`04`/`05`/`06`/`07`)
6. Current-video files
7. Analytics/postmortems
8. Archived legacy systems (`system_archive/`, and the superseded stub locations) — **never override v3**

## Templates (`templates/`)

- `WHYLOOM_PROJECT_TEMPLATE.md`
- `CLARITY_PROJECT_TEMPLATE.md`
- `VISUAL_PLAN_TEMPLATE.md`
- `PROMPT_HANDOFF_TEMPLATE.md`
- `QC_CONTACT_SHEET_WORKFLOW.md`
- `EDIT_SHEET_TEMPLATE.csv`
- `SFX_CUE_SHEET_TEMPLATE.csv`
- `CAPCUT_IMPORT_ORDER_TEMPLATE.txt`
- `PUBLISHING_PACKAGE_TEMPLATE.md`
- `POSTMORTEM_TEMPLATE.md`

## What still exists outside this system (kept, not deleted)

- `projects/Whyloom/*` and `projects/Clarity-atlas/videos/*` — completed and in-progress video projects. Untouched.
- `projects/Clarity-atlas/templates/*` — prior detailed visual-style/thumbnail/nav-grid specs. Still valid supporting design reference; governed by (subordinate to) this system where they conflict on workflow/density/motion rules.
- `src/*.py`, `run.py` — the original FFmpeg auto-render pipeline. Still functional, now explicitly **optional / non-default** (see `00_GLOBAL_MASTER_SYSTEM_v3.md` → Optional Technical Automation). CapCut manual assembly from an `EDIT_PACKAGE/` is the default final-assembly path.
- `system_archive/pre_v3_benchmark_rebuild_2026-08-17/` — frozen copies of every superseded master/workflow doc, plus the pre-rebuild root `README.md`.

## Reason for this rebuild

See `CHANGELOG_v3.md`. Short version: the old 17-gate, calibration-batch-by-default, full-auto-FFmpeg workflow proved too bureaucratic (Video #3 caught a 938-word/6:44-runtime mismatch only after expensive visual work was already done; 49 visuals for 6:44 felt under-dense). Two new benchmark videos clarified the target visual cadence and grammar per channel. The user prefers manual CapCut final assembly and SFX. This system reflects that.
