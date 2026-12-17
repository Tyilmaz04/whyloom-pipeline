# 04 — CapCut Edit Package Engine v3

Governed by `00_GLOBAL_MASTER_SYSTEM_v3.md`. Motion policy detail lives there — this file assumes static images + hard cuts as baseline and does not repeat it except where directly relevant.

## CapCut-first production

**Default final assembly is now human CapCut editing.** Full automatic FFmpeg rendering is not the primary workflow (see `00_GLOBAL_MASTER_SYSTEM_v3.md` → Optional Technical Automation).

Claude Code's job is to **prepare the edit**. Human QC and final editorial judgment remain mandatory even when the proven Wolverine/Hulk assembly pipeline is used.

## Final asset numbering

All approved final assets **must** be copied/staged into the edit package with deterministic sequence filenames. Global numeric sequence is authoritative — never require the user to interpret random Flow filenames.

**Whyloom example:**

```
001_modern_alarm.jpg
002_worker_waking.jpg
003_commute.jpg
004_ancient_camp.jpg
...
```

**Clarity example:**

```
001_01_item_intro.jpg
002_01_core_belief.jpg
003_01_example.jpg
...
014_02_item_intro.jpg
```

## Edit package — required output

Each production creates:

```
EDIT_PACKAGE/
  images/                    <- only approved finals, deterministically numbered
  audio/                     <- final narration master
  EDIT_SHEET.csv
  SFX_CUE_SHEET.csv
  CAPCUT_IMPORT_ORDER.txt
  README_EDIT.txt
```

Templates: `templates/EDIT_SHEET_TEMPLATE.csv`, `templates/SFX_CUE_SHEET_TEMPLATE.csv`, `templates/CAPCUT_IMPORT_ORDER_TEMPLATE.txt`.

## EDIT_SHEET.csv schema

Required columns:

| Column | Notes |
|---|---|
| `sequence` | Global numeric order, matches asset filename prefix |
| `asset_filename` | Matches `images/` |
| `section_or_item` | Whyloom section name / Clarity item id |
| `narration_start` | From actual voiceover, not draft TTS |
| `narration_end` | " |
| `duration` | " |
| `narration_excerpt` | Short quote for human scanning |
| `visual_purpose` | Why this visual, one phrase |
| `cut_type` | Default `HARD_CUT` — do not recommend transitions by default |
| `text_overlay` | If any |
| `sfx_opportunity` | Suggestion only, see SFX Cue System below |
| `editor_note` | Anything the human editor should know |

## SFX cue system

**CURRENT BASELINE (2026-09-10):** SFX are a standard part of Whyloom long-form videos. Target approximately **18–25 purposeful cues when editorially justified**. Use the established local royalty-free library under `shared_assets/sfx/`.

Examples: impact, pop, click, error, ding, paper, fire, footsteps, animal, crowd, comic sting, intentional silence. Cues must be event-specific, varied, precisely synchronized, clearly audible at normal listening volume, and subordinate to narration. Do not place generic whooshes on every cut or use excessive trailer-style sound design.

**LOCKED QC RULE:** Final QC must verify SFX audibility in the rendered MP4 by listening; timeline presence or cue-file existence is not sufficient.

Do not fill every cut with sound. SFX should improve: reveal, humor, emphasis, rhythm, comprehension.

## Background music bed

**HYPOTHESIS (2026-09-10):** A continuous, subtle background-music bed may improve the Whyloom long-form viewing experience. It is now the production baseline to test, not a validated retention rule.

- Primary/default: `shared_assets/background/Pulsar - The Grey Room _ Density & Time.mp3`.
- Secondary: `shared_assets/background/Event Horizon - The Grey Room _ Density & Time.mp3`; use when the video's tone clearly fits it better.
- Run through most/all of the video where appropriate; keep softly but genuinely audible, below Aiden-C narration and important SFX.
- Loop with smooth overlap/crossfading when needed; duck for narration, important reveals, or SFX; never expose an obvious loop discontinuity.
- Do not download new music during routine production unless explicitly requested.

**LOCKED QC RULE:** Listen to the rendered master and confirm the music is audible but non-distracting. File/timeline presence is not sufficient.
