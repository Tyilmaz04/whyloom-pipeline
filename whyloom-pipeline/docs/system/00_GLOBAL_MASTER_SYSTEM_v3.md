# 00 — Global Master System v3

**Effective:** 2026-08-17
**Applies to:** Whyloom and Clarity Atlas (both channels).

This file is the top of the active source-of-truth stack (see `README.md`). It defines what is true for both channels; channel-specific rules live in `01_WHYLOOM_WORKFLOW_v3.md` and `02_CLARITY_ATLAS_WORKFLOW_v3.md`.

## Source-of-truth order

1. Newest explicit user decision
2. This file (`00_GLOBAL_MASTER_SYSTEM_v3.md`)
3. Channel-specific workflow
4. `03_BENCHMARK_BLUEPRINTS_v3.md`
5. Specialized engine (`04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md`, `05_VISUAL_GENERATION_QC_ENGINE_v3.md`, `06_PUBLISHING_REPURPOSING_v3.md`, `07_ANALYTICS_LEARNING_v3.md`)
6. Current-video files
7. Analytics/postmortems
8. Archived legacy systems (`system_archive/`, superseded stubs)

Archived v1/v2 files must never override v3.

## Global mission

Both channels optimize:

**TOPIC → IMPRESSION → CLICK → WATCH → SATISFACTION → RETURN → MONETIZATION**

Actual YouTube results outrank: vidIQ score, SEO score, technical complexity, automation novelty, number of generated assets, production sophistication.

## New operating philosophy

The old system optimized too heavily for complete automatic rendering. The new system optimizes for:

**AI/CC automates preparation + human does high-leverage CapCut editing.**

We are not trying to eliminate CapCut. The user enjoys/accepts doing manually: final cut timing, soundboard SFX, comedy timing, small creative edits, final editorial feel. Automate everything repetitive *before* CapCut.

## Human approval gates — only high leverage

Keep only these major human gates:

1. Final topic greenlight
2. Final title + thumbnail hypothesis
3. Final script approval
4. Final visual batch QC
5. Final video / publish approval

Routine internal technical steps do **not** require a human stop if validation passes. Claude Code should fail loudly only for real blockers. Do not produce large approval reports for normal deterministic work.

## Packaging-first (both channels)

Before script: create multiple title hypotheses + multiple thumbnail hypotheses. Choose one primary pair.

- Title = context/question/mystery.
- Thumbnail = visual contradiction/evidence/emotion/consequence.
- Do not simply repeat the title in the thumbnail text.
- Mobile readability mandatory.
- If packaging is weak, reconsider the topic before production.

## Voiceover order — new

After script lock, voiceover comes **before** expensive mass image generation:

```
script final → runtime estimate → voiceover → actual runtime validation → visual plan → generation
```

Voiceover determines real edit timing. Do not discover runtime only after hundreds of visuals are generated. (See channel workflow files for the exact runtime-sanity-check mechanics and the Video #3 incident this rule exists to prevent.)

## Motion policy

**Baseline: static images + hard cuts.**

No automatic: Ken Burns, zoom, zoompan, push-in, pan, crossfade, decorative transitions.

Generated motion is optional only when explicitly approved for an important moment. Do not use motion to compensate for insufficient visual density — if an image overstays, prefer a new meaningful visual instead.

## Subtitles

- **Long-form:** no automatic burned-in subtitles.
- **Short-form/TikTok:** burned-in captions are allowed/preferred.

## Cross-channel promotion

Whyloom and Clarity Atlas may feature each other only when topic/audience adjacency is real (e.g. Whyloom "Why Did Ancient Humans Believe in Gods?" ↔ Clarity Atlas "Every Major Religion Explained"). Cross-promote via end screen, pinned comment, description, community post, or optional contextual CTA. Do not blanket-promote the other channel on unrelated videos. Track whether cross-channel referrals produce meaningful viewers.

## System learning labels

Every conclusion must remain one of: **HYPOTHESIS, OBSERVATION, EVIDENCE, LOCKED RULE, REJECTED.** Do not make a viral reference into a universal rule. The two benchmarks in `03_BENCHMARK_BLUEPRINTS_v3.md` are approved primary benchmarks, but exact numeric cadence learned from them stays a benchmark target/hypothesis until supported by own-channel analytics. Full detail: `07_ANALYTICS_LEARNING_v3.md`.

## Research standard (shared principle)

- **Whyloom:** high academic/research standard — peer-reviewed research, primary sources, reputable institutions, academic reviews/books, archaeology/historical institutions. See `01_WHYLOOM_WORKFLOW_v3.md`.
- **Clarity Atlas:** still factual and defensible, but efficiently scoped — definition, key idea, distinction, memorable example, necessary caveat, sources per item. See `02_CLARITY_ATLAS_WORKFLOW_v3.md`.
- Both: never fabricate citations. For religion/belief/politics topics, represent views neutrally and accurately.

## Production time philosophy

The optimization target is now **low human friction**. Track where useful: strategy time, generation time, QC time, CapCut edit time, packaging time, publish time. Automation is successful when it removes repetitive human work without damaging topic quality, packaging, story, visual QC, creative editing, or viewer satisfaction.

**LOCKED RULE (2026-09-10):** Normal video production must use the proven Wolverine/Hulk technical pipeline. Do not rebuild, refactor, or optimize working infrastructure during production unless a genuine blocker requires it. Infrastructure work is a separate task and must not become a production dependency by preference alone.

**LOCKED RULE (2026-09-14):** Franchise names may appear in research, script, title, and metadata. AI visual-generation prompts default to franchise-neutral descriptive language that preserves the concept without names, logos, actor likenesses, or copied costume details. No single complex reference type may be a required dependency for a large share of a visual queue; scientific/body/physics diagrams should normally remain reference-free.

## Remove / supersede these defaults

These are **no longer** default requirements:

- 17 visible manual production gates for every video
- Calibration batch for every project
- Repeated human approval between normal technical stages
- Full automatic FFmpeg final render as the default assembly path
- Heavy asset-library-lock bureaucracy
- Mandatory complex timeline JSON before CapCut
- Automatic movement experimentation
- Per-image technical reports when batch QC suffices
- Burned long-form subtitle workflow
- Mandatory 4K upscale
- Huge Claude Code reports when validation simply passes

Historical implementations of the above remain archived in `system_archive/pre_v3_benchmark_rebuild_2026-08-17/` — not deleted, just no longer active defaults.

## Do not remove these core principles

Preserve:

- Packaging before expensive production
- Data-first topic selection
- Credible research
- Title/thumbnail complement
- Strong hook (where applicable per channel/format)
- Retention-driven script
- Runtime sanity **before** image generation
- Actual visual inspection
- Targeted regeneration
- High visual density
- Static/hard-cut baseline
- No automatic zoom/pan/Ken Burns
- Narration clarity
- Human final edit taste
- Human publish authority
- Analytics feedback
- Actual YouTube performance > tool scores

## Optional technical automation

Existing Python/FFmpeg tools (`src/*.py`, `run.py`) remain available and are not deleted. They are not the default workflow:

- **`AUTO_RENDER` = OPTIONAL / NON-DEFAULT.**
- **`CAPCUT_EDIT_PACKAGE` = DEFAULT.**

Legacy code paths that force Ken Burns/zoompan must never be invoked as part of the default workflow — if the automated renderer is used at all (e.g. for a quick preview), its Ken Burns/zoom behavior must be disabled or the output treated as non-final.

## Final decision test

For every meaningful decision ask: **does this increase the probability that someone sees the video, clicks, keeps watching, feels satisfied, and wants another video from this channel?**
