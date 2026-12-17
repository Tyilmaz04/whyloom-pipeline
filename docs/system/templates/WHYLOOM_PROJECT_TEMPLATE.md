# Whyloom Project Template

Governed by `../01_WHYLOOM_WORKFLOW_v3.md`. Copy this checklist into a new `projects/Whyloom/<video-slug>/STATUS.md` when starting a video.

## Folder layout

```
projects/Whyloom/<video-slug>/
  01_topic_packaging.md      <- topic + title/thumbnail hypotheses (Human Gate 1 + 2)
  02_research.md              <- research backbone, sources, fact-check guardrails
  03_script.md                <- locked narration script (Human Gate 3)
  script.txt                  <- plain-text narration for TTS/voiceover
  voiceover.mp3                <- final narration master
  04_runtime_check.md         <- script + actual-audio runtime sanity check (mandatory)
  05_visual_plan.md            <- see templates/VISUAL_PLAN_TEMPLATE.md
  06_prompt_handoff.txt        <- see templates/PROMPT_HANDOFF_TEMPLATE.md
  input/images/                <- generated images land here
  EDIT_PACKAGE/                <- see 04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md (Human Gate 4 + 5)
  postmortem.md                <- filled after publish, see POSTMORTEM_TEMPLATE.md
```

## Sequence

1. **Topic + packaging** (Human Gate 1 + 2) — topic candidates, title hypotheses, thumbnail hypotheses. Choose one primary pair before scripting.
2. **Research** — academic standard per `01_WHYLOOM_WORKFLOW_v3.md`.
3. **Script** (Human Gate 3) — follow default narrative architecture; hook earns next 10 seconds.
4. **Runtime sanity check** — word_count / estimated_WPM / estimated_runtime. Current target approximately 8–10 min when supported by the topic; do not pad.
5. **Voiceover** — generate, then re-check actual runtime against target before any mass generation.
6. **Visual plan** — target approximately 120–180 meaningful visual states for an 8–10 min video, roughly 3–5 seconds per state with faster opening progression; flag 40–70 as likely under-dense.
7. **Prompt handoff** — one full bulk generation handoff, locked style clause + scene content.
8. **Generation** — bulk, in Google Flow.
9. **Visual QC** (Human Gate 4) — contact sheet, PASS/REGENERATE only.
10. **Edit package** — numbered assets, `EDIT_SHEET.csv`, `SFX_CUE_SHEET.csv`, `CAPCUT_IMPORT_ORDER.txt`.
11. **CapCut edit** — human does final timing, SFX, comedy beats.
12. **Publish** (Human Gate 5) — SEO package, chapters from real audio timing.
13. **Postmortem** — fill in, label lessons per Learning Standard (`07_ANALYTICS_LEARNING_v3.md`).
