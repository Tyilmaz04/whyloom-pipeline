# 01 — Whyloom Workflow v3

Governed by `00_GLOBAL_MASTER_SYSTEM_v3.md` (source-of-truth order applies). Benchmark detail: `03_BENCHMARK_BLUEPRINTS_v3.md` → Benchmark 1.

## Positioning

Whyloom creates illustrated narrative long-form videos about: ancient humans, human evolution, anthropology, human behaviour, psychology where appropriate, survival, origins of modern life, historical/evolutionary explanations for ordinary human experiences.

### Fictional-science discovery pillar

**CURRENT BASELINE (2026-09-10):** Recognizable fictional worlds and characters are a high-priority discovery pillar, not a permanent channel conversion. Candidate universes include Marvel, DC, anime, Star Wars, and other widely recognized fictional worlds.

Core framing: `RECOGNIZABLE CHARACTER / POWER / WORLD × SIMPLE HUMAN QUESTION × REAL SCIENCE / BIOLOGY / PHYSICS / PSYCHOLOGY / SURVIVAL × UNEXPECTED CONSEQUENCE`.

The fictional property is the doorway; the educational/scientific analysis is the substance. This pillar supplements rather than deletes the broader Whyloom territory above.

**HYPOTHESIS:** Recognizable fictional IP paired with a universal body/survival question can earn broader initial distribution. Do not promote this to a locked topic rule without repeated channel evidence.

Desired viewer response: *"I thought the answer was obvious, but apparently it isn't."*

## Research standard

High academic/research standard. Prefer peer-reviewed research, primary sources, reputable institutions, academic reviews/books, archaeology/historical institutions.

## Default runtime

**CURRENT BASELINE (2026-09-10):** Default natural target: **approximately 8–10 minutes when the topic supports it.** This is not a rigid floor or permission to use filler.

### Script runtime sanity check — mandatory, before visual production

Calculate: `word_count`, `estimated_WPM`, `estimated_runtime`.

- Normal narration assumption: ~145–155 WPM unless actual voice data says otherwise.
- Typical script range: ~1,250–1,800 words.

### Actual audio runtime check — mandatory, after voiceover

No large-scale image generation if the actual voiceover unexpectedly misses the intended runtime by a meaningful amount.

> This specifically prevents the Video #3 failure where a 938-word script became ~6:44 only after expensive visual work had already happened.

Order is: script final → runtime estimate → voiceover → actual runtime validation → visual plan → generation. See `00_GLOBAL_MASTER_SYSTEM_v3.md` → Voiceover Order.

## Script grammar

Default narrative architecture (strong default, not mandatory formula):

1. Familiar modern/human situation
2. Contradiction
3. Central question
4. Evidence / reconstruction
5. Mechanism or day-in-the-life
6. Complication
7. Transformation
8. Modern consequence
9. Human-level payoff / callback

Hook must earn the next 10 seconds. Every section must answer, complicate, reveal, escalate, or naturally open the next question.

### Engagement CTA experiment

**HYPOTHESIS (2026-09-10):** Include one short engagement CTA after meaningful value, normally around 60–90 seconds at the first natural mini-payoff or transition. Do not interrupt an open loop to hit an exact timestamp.

- Target duration: approximately 5–7 seconds.
- General baseline: "If you're enjoying this, like and subscribe — and tell me in the comments what character or question I should investigate next."
- Fictional-character baseline: "If you want more videos like this, like and subscribe — and tell me which character I should put to the test next."
- Adapt naturally to the topic and use one simple matching 2D doodle visual. Do not stop the story for a long subscribe animation.

## Visual density — new rule

The user explicitly wants much higher visual density than the old workflow produced.

**Default planning target: approximately 120–180 meaningful visual states for a normal 8–10 minute Whyloom long-form, usually averaging roughly 3–5 seconds per state.** The opening 30 seconds should progress especially quickly. This cadence is a current production baseline derived from Wolverine/Hulk execution, not a rigid timer.

Do not mechanically force a meaningless count. But if a normal 8–10 minute video produces only 40–70 visual states, **flag it as likely under-dense** and require explicit creative justification.

Diagnostic: `runtime_seconds / visual_count`. Benchmark-inspired desired feel: frequent meaningful visual changes, often in the rough few-seconds range.

Visual moments can include: scene, reaction, object, environment, comparison, diagram, close detail, text card, simple visual joke, evidence illustration, historical reconstruction. Simple, fast-reading, narration-specific images are encouraged — not every image needs to be a complex masterpiece.

## Visual identity

### Current Astra → Flow production handoff (2026-09-15)

For fictional-science stickman episodes, Astra supplies the original recurring character reference before bulk Flow generation, plus the later 16:9 YouTube thumbnail and 9:16 Shorts/TikTok covers. Human approval of the Astra character reference precedes Flow bulk stills. Flow creates the franchise-neutral static long-form production images using the approved reference where character identity matters. Codex handles research, script, beat planning, and post-generation assembly. Once the approved production image pool is complete, generation is closed for that video. This records the current asset workflow; V16's scientific conclusions and beat count remain project-specific.

**Baseline:**

- High-quality 2D hand-drawn stickman illustration
- Clean black linework
- Round/simple heads, minimal faces
- Thin/simple limbs where appropriate
- Contextual historically appropriate clothing
- Natural clean colors
- Muted backgrounds, light cream/off-white family
- Restrained contextual accent colors
- Educational/elegant rather than childish

**Strictly avoid:** photorealism, 3D, Pixar/anime, generic glossy AI aesthetic, blanket orange/yellow cinematic filter, modern objects in prehistoric scenes, wrong-era technology, pseudo-text unless text is intentionally generated separately.

### Recognizable-IP visual rule

**LOCKED RULE (2026-09-10):** When covering recognizable fictional IP, create original explanatory doodle interpretations in Whyloom's own 2D identity. Avoid actor likenesses, copied film/anime frames, unnecessary logos, and recreated copyrighted artwork or comic panels. Use only the visual characteristics needed to communicate the concept.

Prompts describe **one static frame** — no motion language in static prompts (see `04_CAPCUT_EDIT_PACKAGE_ENGINE_v3.md` and `05_VISUAL_GENERATION_QC_ENGINE_v3.md` → Prompt Generation).

## Framing variety

Actively rotate: wide, medium, close-up, profile, interaction, group, environment, object detail, conceptual, comparison, diagram, text card, reaction/gag.

Avoid repeated "centered stickman looking at an icon."

## Narration baseline — Aiden C

**LOCKED RULE (2026-08-28):** The default Whyloom narration baseline is the approved **Aiden C** configuration.

- Model: `Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice`
- Approved model snapshot: `85e237c12c027371202489a0ec509ded67b5e4b5`
- Voice/speaker: `aiden`
- Language: English
- Inference: CPU, float32, sampling enabled
- Seed: `83`
- `top_k`: `65`
- `top_p`: `0.98`
- Temperature: `0.98`
- Repetition penalty: `1.06`
- `max_new_tokens`: `4096`
- Natural-language instruction: none relied upon

Model limitation: in the installed Qwen3-TTS implementation, the 0.6B CustomVoice path explicitly disables `instruct` conditioning. Do not claim that a style prompt controls delivery, and do not rely on one. Reproduce Aiden C through the exact inference/sampling configuration above.

Desired perceptual result: an energetic, curious, conversational educational storyteller with confident forward momentum and natural emphasis, without fake excitement, sales delivery, childishness, shouting, game-show energy, or melodrama.
