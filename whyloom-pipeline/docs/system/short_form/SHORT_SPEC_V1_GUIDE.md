# Whyloom SHORT_SPEC_V1 Guide

## Purpose

`SHORT_SPEC_V1` is the creative-to-execution contract for one native Short. ChatGPT/creative planning supplies every consequential choice; Codex validates and later executes those choices. Validation never adds motion, SFX, captions, assets, transitions, or crop decisions.

Gate 1 contains specification and dry-run validation only. It does not render media.

## Files

- `SHORT_SPEC_V1.schema.json` — JSON Schema Draft 2020-12 contract.
- `SHORT_SPEC_V1.template.json` — valid, fictional six-second dummy; not a production Short.
- `validate_short_spec.py` — standard-library structural, timeline, asset, safe-area and creative-warning validator.
- `tests/test_validate_short_spec.py` — valid and intentionally invalid acceptance tests; invalid JSON is created only in a temporary directory and is not retained.
- `tests/run_fixture_smoke_test.js` — environment fallback for fixture smoke tests when Python is unavailable. It is not the production validator.

## Authoring rules

### Paths

Paths may be absolute or relative to `validation.workspace_root`. Existing local media must exist at validation time. Planned `new_image` and `generated_motion` sources may have a null asset path only when they include an explicit `generation_brief` and `asset_policy` allows planned generation.

### Timeline

- Use seconds as numbers, not timecode strings.
- The first scene starts at `0.0`.
- Scene intervals are contiguous and non-overlapping within `output.timeline_tolerance_sec`.
- Each caption, overlay, motion and scene-local SFX cue stays inside its scene.
- The last scene end equals `identity.target_duration_sec` within tolerance.
- Scene IDs and caption IDs are globally unique.

### Narrative purpose

Allowed scene purposes:

`HOOK`, `CONTEXT`, `QUESTION`, `CONTRADICTION`, `ESCALATION`, `EVIDENCE`, `EXPLANATION`, `DANGER`, `REVEAL`, `PAYOFF`, `BRIDGE`.

The enum describes why the beat exists. It does not force an effect.

### Sources

Allowed source types:

- `existing_longform_mp4` — requires an existing MP4 and valid `mp4_range` inside its probed duration.
- `original_image` — requires an existing local image.
- `existing_motion` — requires an existing local motion/video asset.
- `new_image` — requires a generation brief; asset may be planned.
- `generated_motion` — requires a generation brief; asset may be planned.
- `graphic/text` — deterministic graphic or text card; may be asset-free if fully described.
- `composite` — requires explicit component paths.

Scenes may intentionally reuse the same source. Reuse is not an error; excessive consecutive identical composition is only a warning.

### Vertical composition

V1 production output is 1080x1920, square pixels, normally 30 fps. Every source specifies crop mode, focal point and primary-subject position. `CUSTOM_NORMALIZED` requires explicit crop coordinates. The renderer must not infer center crop.

All points/boxes use `NORMALIZED_TOP_LEFT`: `(0,0)` is the upper-left and `(1,1)` is the lower-right. A box is `{x, y, width, height}`.

### Visual changes and motion

Allowed visual changes:

`CUT`, `STATIC`, `REFRAME`, `PUSH_IN`, `PULL_OUT`, `PAN`, `FREEZE`, `HIGHLIGHT`, `ARROW`, `CIRCLE`, `TEXT_CARD`, `MOTION_ASSET`, `GENERATED_MOTION`.

Movement is never automatic. Active movement types require a `motion` object with timing, parameters and a written justification. `STATIC` is a valid deliberate choice.

### Captions

Captions are phrase-level events with exact timing. Default template styling is white text, yellow selective emphasis, thick black outline and a mobile-safe normalized box. Supported emphasis animation is `POP`, `SCALE`, `COLOR_CHANGE`, or `NONE`.

The validator checks:

- event duration and scene/Short bounds;
- explicit line count against `max_lines`;
- caption box inside frame and configured caption safe box;
- intersection with platform risk regions;
- emphasized words actually occur in the phrase;
- high character-per-second density as a warning.

It does not estimate font glyph geometry. Gate 2 needs rendered-frame text measurement for pixel-accurate bounds.

### Safe areas

The template's top, bottom and right risk boxes are conservative starting profiles—not claims about permanent platform UI coordinates. They are deliberately data, not hardcoded validator constants. Before production, confirm/update profiles for current YouTube Shorts and TikTok interfaces.

`SEVERE` overlap is an error; `WARNING` overlap is a warning. Primary subjects must fit the configured `subject_safe_box`; captions that require safety must fit `caption_safe_box`.

### SFX

Choose by narrative function first. Supported functions include hook impact, reveal, tension/danger, payoff, transition/whoosh, UI, comedy, contradiction/error, ambience, hit, riser and drop.

Every cue has one decision:

- `SILENCE` — explicit and valid; no file.
- `CANDIDATE` — approved functional route, exact file not yet selected.
- `SELECTED` — exact existing file required.
- `REJECTED` — selection log requires candidate and reason.

For `SOUND_EFFECTS_ULTIMATE`, a selected file must exist in `SOUND_EFFECTS_ULTIMATE_MAP.md` and match `preferred_category`. Candidate selection must be logged later. No cue is required at every cut.

### Audio

Narration modes support existing long-form segments, exact files, planned/new Aiden-C, and intentional no-narration. Existing/exact modes require real files. Music defaults OFF and requires a real file when enabled. Mixing requires narration dominance, LUFS target, true-peak target, limiter choice and clipping validation.

The template preserves the proven V5/V6 direction: narration dominant, approximately -16 LUFS integrated, -1.5 dBTP, limiting and clipping validation. Exact SFX trim/fade/gain remain per cue.

## Validation behavior

Errors fail validation:

- schema/enum/required-field defects;
- duplicate IDs, gaps, overlaps, invalid durations or target mismatch;
- missing existing assets or invalid MP4 source ranges;
- caption timing, line or safe-area violations;
- severe subject/overlay UI conflicts;
- selected SFX missing or routed to the wrong approved category;
- unsupported dimensions/fps or missing required narration/music.

Warnings never make creative decisions:

- delayed first meaningful visual;
- long hook context;
- repeated identical composition;
- excessive selected-SFX or explicit-motion density;
- extreme caption density;
- no narrative payoff.

Thresholds live in each spec under `validation.warning_thresholds` and are therefore visible and reviewable.

## Commands

When a working Python 3.10+ interpreter is available:

```powershell
python SYSTEM_v3\short_form\validate_short_spec.py SYSTEM_v3\short_form\SHORT_SPEC_V1.template.json
python -m unittest SYSTEM_v3.short_form.tests.test_validate_short_spec -v
```

Machine-readable report:

```powershell
python SYSTEM_v3\short_form\validate_short_spec.py SYSTEM_v3\short_form\SHORT_SPEC_V1.template.json --json
```

Current-machine fallback fixture check (does not replace Python validation):

```powershell
node SYSTEM_v3\short_form\tests\run_fixture_smoke_test.js
```

## Gate 2 handoff

Before Gate 2, restore a supported Python interpreter and run the Python acceptance tests directly. Then build the deterministic asset resolver/caption writer/FFmpeg renderer against this contract, starting with a creative spec that a human approves before any pilot render.
