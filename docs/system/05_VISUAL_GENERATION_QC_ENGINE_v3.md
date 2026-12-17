# 05 — Visual Generation & QC Engine v3

Governed by `00_GLOBAL_MASTER_SYSTEM_v3.md`. Per-channel density targets and visual identity: `01_WHYLOOM_WORKFLOW_v3.md`, `02_CLARITY_ATLAS_WORKFLOW_v3.md`. `projects/Clarity-atlas/templates/visual_production_grammar.md` and `visual_style.md` remain valid supporting detail, subordinate to this file.

## Visual planning

Claude Code / ChatGPT converts the script into high-density visual moments. Visual changes should be meaningfully related to narration, but visual density must be explicitly sanity-checked (see per-channel density targets and the `runtime_seconds / visual_count` diagnostic in `01_WHYLOOM_WORKFLOW_v3.md`).

For every visual record, capture:

- Global sequence
- Section/item
- Narration excerpt
- Visual concept
- Framing
- Prompt
- Generation filename
- Approximate timing from voiceover
- Visual purpose
- Optional SFX opportunity
- Optional text overlay
- QC state

Template: `templates/VISUAL_PLAN_TEMPLATE.md`.

## Prompt generation

**CURRENT BASELINE (2026-09-10):** Google Flow bulk image generation is preferred. Multiple candidates may exist for one beat. Do not default to calibration batches unless:

- A new visual model/style is being established
- A major style change is being tested
- Generation consistency is genuinely uncertain

Otherwise: prepare **one full generation handoff.**

Each prompt = scene-specific content + locked channel style clause. No motion language in static prompts.

Template: `templates/PROMPT_HANDOFF_TEMPLATE.md`.

## Visual QC — lightweight but real

Actual visual inspection remains mandatory. Use contact sheets for speed (`templates/QC_CONTACT_SHEET_WORKFLOW.md`).

Inspect the actual image pool, not filenames or nominal IDs alone. Choose the strongest semantically correct candidate for each beat; the manifest serves the edit, and cross-ID substitution is allowed when it improves narrative fit.

Inspect for: semantic match, composition, style consistency, historical/cultural correctness, technology/era, modern contamination, artifacts, pseudo-text, semantic reversal, wrong subjects, ugly/failed generations.

Decision only: **PASS** or **REGENERATE.** Targeted regeneration only. Do not produce bureaucratic per-image reports unless useful.
