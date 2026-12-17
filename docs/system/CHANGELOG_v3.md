# Changelog v3

## 2026-09-15 — Astra character and packaging asset workflow

**Type:** Explicit user production instruction for V16, recorded as current Whyloom handoff.

- Astra creates original recurring stickman character reference first, then final 16:9 CTR thumbnail and 9:16 covers separately.
- Human approves the character reference before Flow bulk still generation. Flow uses franchise-neutral independent static production prompts and the approved reference where protagonist identity matters.
- Codex prepares research, locked script, beat plan, and later assembly. Production image generation closes after the approved pool is complete.
- V16's filtering thesis, title, and 110-beat count are project-specific, not new global performance rules.

## 2026-09-14 — Franchise-neutral visual prompts and reference resilience

**Type:** Explicit user production decision following V13 generation friction.

### CURRENT BASELINE

- Franchise names belong in research, script, title, and metadata where context requires them.
- AI visual-generation prompts default to franchise-neutral descriptive language while preserving the intended concept.

### OBSERVATION

- V13 generation suffered repeated production friction from franchise-sensitive armor and complex cutaway prompts. This is a workflow observation only; it is not evidence about YouTube performance.

### LOCKED PRODUCTION RULE

- No single complex reference type may be a required dependency for a large share of the visual queue.
- Scientific, body, and physics diagrams should normally use no character reference.
- Visual prompts must remove franchise names, logos, actor likenesses, copied costume details, and avoid relying on transparent anatomy, opened bodies, gore, or medical dissection.

### Files changed

- `00_GLOBAL_MASTER_SYSTEM_v3.md`
- `CHANGELOG_v3.md`
- V14 pre-generation package under `projects/Whyloom/video-14-flash-super-speed/`

## 2026-09-10 — Wolverine/Hulk production baseline and V13 discovery hypotheses

**Type:** Explicit user decision informed by V11 Wolverine and V12 Hulk production experiments. Historical postmortems were not modified.

### LOCKED RULE

- Use the proven Wolverine/Hulk technical pipeline during routine production; do not rebuild working infrastructure unless a genuine blocker requires it.
- Recognizable-IP visuals must be original Whyloom doodle interpretations: no actor likenesses, copied frames, unnecessary logos, or recreated copyrighted artwork/panels.
- Final rendered-master QC must verify SFX audibility and background-bed audibility/non-distraction by listening; timeline/file presence alone does not pass.

### CURRENT BASELINE

- Whyloom long-form defaults to approximately 8–10 minutes when supported by the topic, Aiden-C narration, high visual density, roughly 3–5 seconds per meaningful visual state, faster opening progression, static-first editing, and hard cuts.
- Google Flow bulk generation may produce multiple candidates per beat. Inspect the actual pool and select the strongest semantically correct image; preserve human QC.
- SFX are standard: approximately 18–25 purposeful, varied, event-specific, precisely synchronized, clearly audible cues when justified, subordinate to narration.
- Fictional worlds/characters are a high-priority discovery pillar that supplements the broader channel territory; they are not a permanent Marvel/anime/superhero conversion.

### HYPOTHESIS

- A subtle continuous music bed may improve the viewing experience. Test local `Pulsar` by default and `Event Horizon` when tonally superior; do not download routine replacements.
- One natural 5–7 second engagement CTA around 60–90 seconds may improve engagement without harming retention. Track retention before/during/after it.
- Recognizable fictional IP × simple human question × real science × unexpected consequence may earn broader discovery. It remains unvalidated as a channel-wide rule.

### OBSERVATION

- V12's final QC recorded a 9:00 master, 129 visual states, a 4.187-second average hold, 11 states in the first 30 seconds, static hard cuts, and 20 purposeful SFX. The human reported that technically present but barely audible SFX were insufficient; rendered-master audibility is therefore the operational criterion.

### Files changed

- `00_GLOBAL_MASTER_SYSTEM_v3.md`
- `01_WHYLOOM_WORKFLOW_v3.md`
- `04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md`
- `05_VISUAL_GENERATION_QC_ENGINE_v3.md`
- `07_ANALYTICS_LEARNING_v3.md`
- `templates/WHYLOOM_PROJECT_TEMPLATE.md`
- `templates/VISUAL_PLAN_TEMPLATE.md`
- `CHANGELOG_v3.md`

## 2026-08-20 — Whyloom V5 recorded evidence/hypotheses (no rule changes)

**Type:** Evidence/hypothesis recording only, per Learning-label discipline in `07_ANALYTICS_LEARNING_v3.md`. Nothing below is promoted to LOCKED RULE — no active master-system rule changed by this entry. Full detail lives in `projects/Whyloom/video-5-ancient-sleep/STATUS.md` and `visuals/VISUAL_QC_NOTES.md`.

### OBSERVATION

Direct viewer/community feedback reported on Whyloom V4: (1) narration audio too quiet, (2) noticeable dead air, (3) narration too slow, (4) visual holds too long, (5) selective zoom-in/out might help engagement. Viewer explicitly said experimentation is preferable to blindly following rules.

### EVIDENCE

Whyloom V5 audio production directly implemented and measured against V4:
- Effective pace: 137.79 WPM (V4) → 148.08 WPM (V5), inside the new 145-155 WPM target band.
- Dead-air removed: 32.715s via waveform-measured silence-region capping (239 regions detected, 131 shortened).
- Integrated loudness: raw -20.98 LUFS → mastered -16.63 LUFS (two-pass EBU R128, linear where possible, -1.50 dBTP true peak, zero clipping).
- Script word count (1376) proved too short to reach the 10:00 runtime floor at 145-155 WPM without violating either the pace or dead-air mandates; runtime exception `ACCEPTED_RETENTION_FIRST` (9:17.53 final) recorded as an explicit user decision, not a silent rule break — see the video's STATUS.md.

### HYPOTHESIS (V5 experiments, unvalidated — do not treat as rule until Whyloom analytics supports it)

- 2.5-4.0s meaningful visual resets (tightened from V4's ~3-4s) may improve retention.
- Selective keyframed zooms (~5-10 per video, subtle 100%→105-110% scale, tied to specific high-value reveals rather than evenly spaced) may improve attention at key moments, without abandoning the static-illustration/hard-cut default.
- Somewhat more frequent, functionally-justified SFX (beyond V4's 7 placements) may improve rhythm/engagement.
- Narrative resets (meaningful story progression, ~15-30s guidance) matter more to retention than visual-cut frequency alone — a video can have many images and still be boring if the underlying narrative doesn't progress.

### REINFORCED PRINCIPLE (from external Learn By Leo review, human-pre-filtered, integrated as guidance not a new system)

- Packaging should create clarity + uncertainty ("I understand the problem, but I need to know the answer" — not confusion).
- Proof should appear early (evidence beats over promise-only openings).
- Question → partial answer → complication → evidence → reveal → next question (compatible with/reinforces Whyloom's existing ANSWER→COMPLICATE→REVEAL→NEXT QUESTION grammar).
- Ordinary→extraordinary and counterintuitive-reality packaging remain core to Whyloom's channel promise.

### Asset library addition (factual, not a hypothesis)

New shared asset pack located and indexed: `shared_assets/sfx/learn_by_leo_editing_assets/` (49 files — editorial SFX + Premiere presets), alongside the existing `shared_assets/sfx/sound effects ultimate/` (350 files, proven in V4). Both recorded in `shared_assets/sfx/ASSET_LIBRARY_INDEX.md`. Whyloom is explicitly NOT adopting the Leo pack's Premiere preset templates as a new editing system — only the underlying retention function, recreated with controlled FFmpeg/keyframe editing where useful.

### What changed

- No `SYSTEM_v3/*` file's active rules modified.
- New reference file: `shared_assets/sfx/ASSET_LIBRARY_INDEX.md`.
- This changelog entry only. Promotion to LOCKED RULE (visual hold target, motion-accent usage, SFX frequency) deferred until validated by Whyloom's own analytics on V5's actual performance.

## 2026-08-17 — Governance cleanup: single Clarity Atlas visual-density authority

**Type:** Explicit user decision (follow-up cleanup to the same-day rebuild below).

### Reason

The rebuild below left one open ambiguity: `projects/Clarity-atlas/templates/visual_production_grammar.md` (old LOCKED sentence/clause-level, seconds-per-state grammar) and `02_CLARITY_ATLAS_WORKFLOW_v3.md` (new item-count density target) both spoke to Clarity Atlas visual planning, at different resolutions, without an explicit hierarchy between them.

### What changed

- `02_CLARITY_ATLAS_WORKFLOW_v3.md` gained a new "Granular Visual-State Guidance" section: the compatible principles from the old grammar file (new-meaning→new-state trigger list, visual-state ≠ unique image, rough duration feel, item-transition cadence, cheap-reuse decision order, benchmark alignment), explicitly marked **secondary** to the 8–15-moments/item **primary** target, with an explicit list of things the granular guidance must never do (override the item-level target, force a rigid timer, create filler, require sentence-by-sentence imagery, or become a competing source of truth).
- `projects/Clarity-atlas/templates/visual_production_grammar.md` replaced with a REFERENCE ONLY stub pointing to the new section.
- Full original locked content (including observed reference-benchmark timing data) preserved at `system_archive/pre_v3_benchmark_rebuild_2026-08-17/Clarity-atlas/visual_production_grammar_v1_LOCKED.md` — still valid evidence, no longer an active rule source.
- No other file touched. No video/project production started.

## 2026-08-17 — Major system rebuild: benchmark-driven, CapCut-first production system

**Type:** Explicit user decision (production evidence + user + ChatGPT strategic call).

### Reason

- Video #3 (`projects/Whyloom/video-3-helpless-babies`) proved the old 17-gate workflow too bureaucratic for repeatable use.
- A 938-word script became a ~6:44 actual runtime only after expensive visual work had already happened — caught too late. New rule: mandatory script + actual-audio runtime sanity checks *before* mass image generation (`01_WHYLOOM_WORKFLOW_v3.md`, `02_CLARITY_ATLAS_WORKFLOW_v3.md`).
- 49 visuals for a 6:44 video felt under-dense. New density targets: 150–200 visual moments for a Whyloom 8–12 min video; 8–15 per item (120–220 total) for a Clarity Atlas video.
- User prefers/accepts manual CapCut editing and SFX placement over full automatic FFmpeg rendering. New default: `EDIT_PACKAGE/` + CapCut manual assembly (`04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md`). Full auto-render (`src/*.py`, `run.py`) kept as optional, non-default tooling.
- Two new benchmark videos clarified desired production grammar per channel — see `03_BENCHMARK_BLUEPRINTS_v3.md`:
  - Whyloom: "What Did Ancient Humans Do all Day Before Jobs Existed?"
  - Clarity Atlas: "Every Major Religion & What They Actually Believe Explained"
- TikTok repurposing proved automation is useful when it removes repetitive work without new research (`06_PUBLISHING_REPURPOSING_v3.md`).
- Strategy shifts from automating final render to: benchmark-driven preparation + human creative edit, with human approval kept only at 5 high-leverage gates (`00_GLOBAL_MASTER_SYSTEM_v3.md`).

### What changed

- New canonical system created at `SYSTEM_v3/` (files 00–07, `CHANGELOG_v3.md`, `README.md`, `templates/`).
- `Scroll_Theory_Master_Knowledge_Pack_v1.0/` (old Whyloom master + engine files) superseded — full originals preserved at `system_archive/pre_v3_benchmark_rebuild_2026-08-17/Scroll_Theory_Master_Knowledge_Pack_v1.0/`; short SUPERSEDED stubs left at original paths. Postmortems (`VIDEO_01_POSTMORTEM.md`, `VIDEO_02_POSTMORTEM.md`) left untouched in place — still valid evidence.
- `projects/Clarity-atlas/MASTER_SYSTEM.md` (old Clarity Atlas / "Channel #2" master) superseded — full original preserved at `system_archive/pre_v3_benchmark_rebuild_2026-08-17/Clarity-atlas/MASTER_SYSTEM.md`; short SUPERSEDED stub left at original path. `MIGRATION_LOG.md` left untouched (historical log, not a competing workflow doc).
- Root `README.md` rewritten to point to `SYSTEM_v3/` first and reframe the FFmpeg pipeline as optional/non-default. Original preserved at `system_archive/pre_v3_benchmark_rebuild_2026-08-17/root/README_v1_ffmpeg_pipeline.md`.
- `projects/Clarity-atlas/templates/*` and `tools/build_nav_grid.py` left in place, unmodified — still valid supporting reference/tooling, now explicitly subordinate to `SYSTEM_v3/` where they conflict (see `02_CLARITY_ATLAS_WORKFLOW_v3.md` and `05_VISUAL_GENERATION_QC_ENGINE_v3.md`).
- No production video project (`projects/Whyloom/*`, `projects/Clarity-atlas/videos/*`) modified, moved, or deleted.

### Not started

No new video, no asset generation. This rebuild is a clean baseline only, per explicit user instruction.
