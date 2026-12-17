"""Stage 1: transcribe voiceover.mp3 with faster-whisper, word-level timestamps.

Writes work/transcript.json:
{
  "duration": <float seconds>,
  "words": [{"word": str, "start": float, "end": float}, ...],
  "suggested_avg_shot_seconds": 2.5,
  "suggested_beat_count": int   # duration / 2.5, rounded -- a starting point
                                 # to hand to Claude when writing beats.json
}
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ProjectPaths, PipelineError, fail, save_json, setup_logging

TARGET_AVG_SHOT_SECONDS = 2.5

log = setup_logging("transcribe")


def transcribe(project_dir: Path, model_size: str, device: str, compute_type: str) -> None:
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()

    if not paths.voiceover_mp3.exists():
        fail(log, f"voiceover.mp3 not found at {paths.voiceover_mp3}")

    try:
        from faster_whisper import WhisperModel
    except ImportError as e:
        raise PipelineError(
            "faster-whisper is not installed. Run: pip install -r requirements.txt"
        ) from e

    log.info("loading faster-whisper model '%s' (device=%s, compute_type=%s)...", model_size, device, compute_type)
    model = WhisperModel(model_size, device=device, compute_type=compute_type)

    log.info("transcribing %s ...", paths.voiceover_mp3)
    segments, info = model.transcribe(
        str(paths.voiceover_mp3),
        word_timestamps=True,
        vad_filter=False,
    )

    words = []
    last_end = 0.0
    for segment in segments:
        if not segment.words:
            continue
        for w in segment.words:
            if w.start is None or w.end is None:
                continue
            words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
            last_end = max(last_end, w.end)

    if not words:
        fail(log, "faster-whisper returned zero words. Check voiceover.mp3 has audible speech.")

    duration = max(last_end, getattr(info, "duration", last_end))
    suggested_beat_count = max(1, round(duration / TARGET_AVG_SHOT_SECONDS))

    data = {
        "duration": round(duration, 3),
        "words": words,
        "suggested_avg_shot_seconds": TARGET_AVG_SHOT_SECONDS,
        "suggested_beat_count": suggested_beat_count,
    }
    save_json(paths.transcript_json, data)
    log.info(
        "done. duration=%.2fs, words=%d, suggested_beat_count=~%d (~%.1fs/shot). wrote %s",
        duration, len(words), suggested_beat_count, TARGET_AVG_SHOT_SECONDS, paths.transcript_json,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe voiceover.mp3 with word-level timestamps.")
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--model", default="small.en", help="faster-whisper model size (default: small.en)")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--compute-type", default="int8", help="ctranslate2 compute type (default: int8)")
    args = parser.parse_args()

    try:
        transcribe(args.project_dir, args.model, args.device, args.compute_type)
    except PipelineError:
        sys.exit(1)


if __name__ == "__main__":
    main()
