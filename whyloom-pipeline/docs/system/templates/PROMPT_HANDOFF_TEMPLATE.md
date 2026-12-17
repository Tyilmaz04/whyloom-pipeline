# Prompt Handoff Template

Governed by `../05_VISUAL_GENERATION_QC_ENGINE_v3.md`. One full bulk handoff per video, not calibration batches (see exceptions in that file). Save as `06_prompt_handoff.txt`.

## Format, one block per visual moment

```
[SEQ 001] filename: 001_modern_alarm.jpg
Scene: <scene-specific content only — subject, pose, props, setting, framing>
Style: <locked channel style clause, verbatim, identical across every prompt in this video>
---
[SEQ 002] filename: 002_worker_waking.jpg
Scene: ...
Style: <same locked clause>
---
```

## Rules

- Scene content and style clause are always separate — style clause never changes within a video.
- No motion language (no "camera pans", "zooms into", "slowly turns") — every prompt describes one static frame.
- Order top-to-bottom matches `global_seq` in the visual plan.
- Whyloom style clause: `01_WHYLOOM_WORKFLOW_v3.md` → Visual Identity.
- Clarity Atlas style clause: `02_CLARITY_ATLAS_WORKFLOW_v3.md` → Visual Style (+ `projects/Clarity-atlas/templates/visual_style.md` for the detailed locked block).
