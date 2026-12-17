# Whyloom – AI-assisted video production pipeline

A personal project in which I designed and built, from scratch, a production system for an educational YouTube channel. I worked with AI coding assistants (Claude Code, ChatGPT/Codex) and Python, and treated the channel as a small production process: clear stages, quality gates, human approval points and a feedback loop based on analytics.

**Period:** July – October 2026 · **Result:** 80+ uploads (incl. 60 Shorts) and almost 39,000 views in three months · **Status:** paused to focus on my MSc

> **Nederlandse samenvatting** – Eigen project waarin ik met AI-assistenten (Claude Code, ChatGPT/Codex) en Python een productiesysteem bouwde voor een educatief YouTube-kanaal: van onderwerpkeuze en bronnen-onderbouwde scripts tot voice-over, beeldplanning, ondertiteling en publicatie, met kwaliteitscontroles, menselijke goedkeuringsmomenten en een analyticsloop. Resultaat: 80+ uploads en bijna 39.000 weergaven in drie maanden.

---

## Why I built it

I wanted to find out how far a single person can get with AI assistants when building a real, repeatable workflow from their own desk, and to learn by doing: process design, automation, quality control and data-driven iteration.

## How the process works

```mermaid
flowchart LR
    A[Topic research<br/>vidIQ] --> B[Script<br/>peer-reviewed sources]
    B --> C{Runtime check}
    C -->|ok| D[Voice-over]
    D --> E{Actual audio<br/>runtime check}
    E -->|ok| F[Visual plan<br/>& image prompts]
    F --> G[Image generation<br/>+ visual QC]
    G --> H[Edit package<br/>or auto-render]
    H --> I[Human review<br/>& final edit]
    I --> J[Publish<br/>title, thumbnail, tags]
    J --> K[Shorts<br/>repurposing]
    J --> L[Analytics &<br/>postmortem]
    L -.->|lessons| A
```

| Stage | What happens |
|---|---|
| **Topic & script** | Topic ideas based on vidIQ data. Scripts follow a fixed narrative structure and are grounded in peer-reviewed research; claims are traced back to sources. |
| **Gates before expensive work** | Word count and estimated runtime are checked before the voice-over, and the real audio length is checked before any images are generated. This gate was added after an early video turned out too short only *after* all visuals had been made. |
| **Visuals** | A visual plan with a target visual density, image prompts per beat, and a lightweight visual QC step. |
| **Assembly** | Default: an `EDIT_PACKAGE` (numbered images, narration, edit sheet, sound-effect cue sheet) for a final human edit. Optional: a fully automatic FFmpeg render (`run.py`). |
| **Publishing & reuse** | Title, description, tags and thumbnail per video; long videos are cut into vertical Shorts with captions and technical QC (resolution, loudness, silence detection). |
| **Learning loop** | Impressions → CTR → retention → subscribers. Every conclusion is labelled *hypothesis*, *observation*, *evidence* or *locked rule*, and only repeated evidence changes the system (recorded in a changelog). |

## Repository contents

```
docs/system/        The process documentation (v3): master system, channel workflow,
                    edit-package spec, visual QC, publishing, analytics, changelog, templates
docs/system/short_form/
                    Spec, JSON schema and validator for Shorts, with tests
src/                Automatic render pipeline (Python)
run.py              Entry point of the render pipeline
```

### The automatic render pipeline (`run.py`)

```
transcribe  →  plan  →  match  →  timeline  →  render
```

1. **transcribe** – word-level timestamps of the voice-over with `faster-whisper`
2. **plan** – checks that the planned beats reconstruct the script exactly, then aligns script and transcript to get timings per beat
3. **match** – assigns the generated images to the planned shots, in generation order
4. **timeline** – builds a render-ready timeline and checks that the shots cover the full audio with no gaps or overlaps
5. **render** – renders each shot, joins them with frame-accurate hard cuts and adds the voice-over (FFmpeg)

```bash
pip install -r requirements.txt          # requires ffmpeg on PATH
python run.py --init projects/my-video   # creates a project folder
# add script.txt and voiceover.mp3, then:
python run.py projects/my-video          # runs all steps
python run.py projects/my-video --step plan   # or one step at a time
```

Validator tests for the Shorts spec:

```bash
cd docs/system/short_form
python -m unittest discover -s tests
```

## What I learned

- **Put the checks before the expensive steps.** Most waste came from finding problems too late.
- **AI speeds up building, but the process needs a human owner.** I decided the requirements, the structure and the quality bar; the assistants wrote most of the code and documents with me.
- **Short-form reuse paid off most.** Most of the views came from Shorts made from existing long videos.
- **Label what you know.** Separating hypotheses from evidence kept me from over-reacting to single results.

## Notes

- This is a cleaned showcase version. Videos, generated images, sound effects, API settings and per-video working files are not included.
- The documentation also mentions a second sister channel that was planned but not pursued.
- Built with AI-assisted development (Claude Code, ChatGPT/Codex); design, decisions and testing by me.
