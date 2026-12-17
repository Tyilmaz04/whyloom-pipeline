# QC Contact Sheet Workflow

Governed by `../05_VISUAL_GENERATION_QC_ENGINE_v3.md` → Visual QC.

1. Assemble generated images into contact sheets (grid, ~20–40 per sheet, filename visible under each thumbnail) for fast scan.
2. Inspect each image for: semantic match to prompt, composition, style consistency, historical/cultural correctness, technology/era accuracy, modern contamination, artifacts, pseudo-text, semantic reversal, wrong subjects, ugly/failed generations.
3. Mark each image **PASS** or **REGENERATE** directly on the sheet or in the visual plan's `qc_state` column. No other categories, no per-image written report unless a failure needs a note for the regeneration prompt.
4. For every `REGENERATE`, write one targeted regeneration prompt (reuse the original scene description, fix only the specific failure). Do not regenerate the whole batch.
5. Re-run steps 1–4 only on the regenerated subset until all images are `PASS`.
6. Once all `PASS`, proceed to `04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md` → Final Asset Numbering.
