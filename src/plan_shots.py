"""Stage 2: turn Claude-authored beats.json + transcript.json into shot_plan.json.

Alignment strategy (deterministic, fail-loud):

1. beats.json narration, concatenated in order, must reconstruct script.txt
   EXACTLY (same normalized tokens, same order, nothing dropped/added). This
   is checked with a strict token-by-token comparison -- any mismatch fails
   loudly with the exact position and surrounding context. This guarantees
   beats cover the full narration with no silent gaps.

2. Because (1) holds, every beat maps to an exact, contiguous, non-overlapping
   range of script tokens -- no fuzzy substring search needed.

3. To get real timestamps, we align script tokens to faster-whisper's word
   tokens with difflib.SequenceMatcher (handles minor ASR wording
   differences). Script token positions that land in a matched block get an
   exact timestamp; everything else is linearly interpolated between the
   nearest matched neighbours. A beat's start/end are the interpolated
   boundary times of its first and one-past-its-last script token, so
   adjacent beats always share an exact boundary (no gaps, no overlaps).

Concept dedup: the first beat to use a given `concept` slug is NEW and gets a
fully styled image prompt; every later beat with the same concept is REUSE
and points at that first shot.
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (
    ProjectPaths,
    PipelineError,
    fail,
    load_json,
    save_json,
    setup_logging,
    normalize_text_to_tokens,
    normalize_token,
    build_image_prompt,
)

log = setup_logging("plan_shots")

MIN_SANE_SHOT_SECONDS = 0.3
MAX_SANE_SHOT_SECONDS = 12.0
TARGET_AVG_SHOT_SECONDS = 2.5


def _read_script_tokens(script_path: Path) -> list[str]:
    if not script_path.exists():
        raise PipelineError(f"script.txt not found at {script_path}")
    text = script_path.read_text(encoding="utf-8")
    tokens = normalize_text_to_tokens(text)
    if not tokens:
        raise PipelineError(f"script.txt at {script_path} contains no words")
    return tokens


def _load_beats(beats_path: Path) -> list[dict]:
    if not beats_path.exists():
        raise PipelineError(
            f"beats.json not found at {beats_path}.\n"
            "This file is produced by pasting your script into Claude and asking it "
            "to split it into chronological visual beats. See README.md for the "
            "exact prompt template and JSON schema."
        )
    data = load_json(beats_path)
    beats = data.get("beats") if isinstance(data, dict) else None
    if not isinstance(beats, list) or not beats:
        raise PipelineError(f"{beats_path} must contain a top-level object with a non-empty 'beats' array")

    for i, b in enumerate(beats, start=1):
        for field in ("narration", "concept", "image_prompt"):
            if not isinstance(b.get(field), str) or not b.get(field).strip():
                raise PipelineError(f"beats.json entry #{i} is missing a non-empty '{field}' field")
    return beats


def _verify_reconstruction(script_tokens: list[str], beats: list[dict]) -> list[tuple[int, int]]:
    """Return per-beat [start, end) script-token ranges, or fail loudly on mismatch."""
    ranges: list[tuple[int, int]] = []
    cursor = 0
    beat_token_lists = [normalize_text_to_tokens(b["narration"]) for b in beats]

    for i, toks in enumerate(beat_token_lists, start=1):
        if not toks:
            raise PipelineError(f"beats.json entry #{i} has empty narration after normalization")
        end = cursor + len(toks)
        ranges.append((cursor, end))
        cursor = end

    reconstructed = [t for toks in beat_token_lists for t in toks]

    if len(reconstructed) != len(script_tokens):
        raise PipelineError(
            "beats.json does not reconstruct script.txt: token count mismatch "
            f"(script has {len(script_tokens)} words, beats reconstruct {len(reconstructed)}). "
            "Every word in script.txt must appear in exactly one beat's narration, in order, "
            "with nothing dropped, added, or reordered."
        )

    for idx, (a, b) in enumerate(zip(script_tokens, reconstructed)):
        if a != b:
            lo, hi = max(0, idx - 6), idx + 6
            script_ctx = " ".join(script_tokens[lo:hi])
            beat_ctx = " ".join(reconstructed[lo:hi])
            raise PipelineError(
                f"beats.json does not reconstruct script.txt: mismatch at word #{idx + 1} "
                f"(script has '{a}', beats have '{b}').\n"
                f"  script.txt around here:  ...{script_ctx}...\n"
                f"  beats.json around here:  ...{beat_ctx}...\n"
                "Fix the beat boundaries/text so narration is copied verbatim from script.txt."
            )

    return ranges


def _build_boundary_time_fn(script_tokens: list[str], words: list[dict], duration: float):
    whisper_tokens = [normalize_token(w["word"]) for w in words]
    sm = difflib.SequenceMatcher(a=script_tokens, b=whisper_tokens, autojunk=False)

    anchor_time: dict[int, float] = {}
    for a_start, b_start, size in sm.get_matching_blocks():
        for i in range(size):
            anchor_time[a_start + i] = words[b_start + i]["start"]

    S = len(script_tokens)
    anchor_keys = sorted(anchor_time.keys())

    def boundary_time(k: int) -> float:
        if k >= S:
            return duration
        if k in anchor_time:
            return anchor_time[k]
        # nearest anchor at/after k
        import bisect
        pos = bisect.bisect_left(anchor_keys, k)
        hi_k, hi_t = (anchor_keys[pos], anchor_time[anchor_keys[pos]]) if pos < len(anchor_keys) else (S, duration)
        lo_k, lo_t = (anchor_keys[pos - 1], anchor_time[anchor_keys[pos - 1]]) if pos > 0 else (-1, 0.0)
        if hi_k == lo_k:
            return lo_t
        frac = (k - lo_k) / (hi_k - lo_k)
        return lo_t + (hi_t - lo_t) * frac

    matched_fraction = len(anchor_time) / S if S else 0.0
    return boundary_time, matched_fraction


def plan_shots(project_dir: Path) -> None:
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()

    script_tokens = _read_script_tokens(paths.script_txt)
    beats = _load_beats(paths.beats_json)
    transcript = load_json(paths.transcript_json) if paths.transcript_json.exists() else None
    if transcript is None:
        raise PipelineError(
            f"{paths.transcript_json} not found. Run transcribe.py first: "
            f"python src/transcribe.py \"{project_dir}\""
        )

    ranges = _verify_reconstruction(script_tokens, beats)
    boundary_time, matched_fraction = _build_boundary_time_fn(
        script_tokens, transcript["words"], transcript["duration"]
    )
    if matched_fraction < 0.5:
        log.warning(
            "only %.0f%% of script words matched directly to whisper output; "
            "timings for the rest are interpolated and may drift. Check that "
            "script.txt and the actual voiceover narration are the same text.",
            matched_fraction * 100,
        )

    concept_to_shot_id: dict[str, int] = {}
    shots = []
    durations = []
    for i, (beat, (s, e)) in enumerate(zip(beats, ranges), start=1):
        start = boundary_time(s)
        end = boundary_time(e)
        if end <= start:
            raise PipelineError(f"beat #{i} ('{beat['concept']}') resolved to non-positive duration ({end - start:.3f}s)")
        duration = end - start
        durations.append(duration)

        concept = beat["concept"].strip()
        is_new = concept not in concept_to_shot_id
        if is_new:
            concept_to_shot_id[concept] = i

        shot = {
            "id": i,
            "concept": concept,
            "narration": beat["narration"].strip(),
            "status": "NEW" if is_new else "REUSE",
            "reuse_of": None if is_new else concept_to_shot_id[concept],
            "image_prompt": build_image_prompt(beat["image_prompt"]) if is_new else None,
            "start": round(start, 3),
            "end": round(end, 3),
            "duration": round(duration, 3),
        }
        shots.append(shot)

        if duration < MIN_SANE_SHOT_SECONDS:
            log.warning("shot %03d is very short (%.2fs): '%s'", i, duration, beat["narration"][:60])
        if duration > MAX_SANE_SHOT_SECONDS:
            log.warning("shot %03d is very long (%.2fs): '%s'", i, duration, beat["narration"][:60])

    new_count = sum(1 for s in shots if s["status"] == "NEW")
    reuse_count = len(shots) - new_count
    avg_duration = sum(durations) / len(durations)

    save_json(paths.shot_plan_json, {
        "project": str(project_dir),
        "total_duration": round(transcript["duration"], 3),
        "shot_count": len(shots),
        "new_image_count": new_count,
        "reuse_count": reuse_count,
        "avg_shot_seconds": round(avg_duration, 3),
        "shots": shots,
    })

    _write_generate_list(paths.generate_list_txt, shots)

    log.info(
        "wrote %s: %d shots (%d NEW, %d REUSE), avg %.2fs/shot over %.1fs total",
        paths.shot_plan_json, len(shots), new_count, reuse_count, avg_duration, transcript["duration"],
    )
    log.info("wrote %s -- generate these %d NEW images in Google Flow, top to bottom", paths.generate_list_txt, new_count)


def _write_generate_list(path: Path, shots: list[dict]) -> None:
    lines = []
    for s in shots:
        if s["status"] == "NEW":
            lines.append(f"SHOT {s['id']:03d} -- NEW")
            lines.append(f"Narration: {s['narration']}")
            lines.append(f"Image prompt: {s['image_prompt']}")
        else:
            lines.append(f"SHOT {s['id']:03d} -- REUSE IMAGE {s['reuse_of']:03d}")
            lines.append(f"Narration: {s['narration']}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build shot_plan.json from beats.json + transcript.json.")
    parser.add_argument("project_dir", type=Path)
    args = parser.parse_args()
    try:
        plan_shots(args.project_dir)
    except PipelineError:
        sys.exit(1)


if __name__ == "__main__":
    main()
