"""Stage 4: combine shot_plan.json + image_map.json into a render-ready timeline.

Assigns each shot a deterministic Ken Burns move (subtle zoom + pan, varied
by shot index so it doesn't look identical every time) and validates that
the shots exactly cover the full audio duration with no gaps or overlaps
before anything gets rendered.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ProjectPaths, PipelineError, load_json, save_json, setup_logging

log = setup_logging("build_timeline")

# subtle: 4% zoom over the shot, alternating direction/corner by index
KEN_BURNS_VARIANTS = [
    {"zoom_from": 1.00, "zoom_to": 1.045, "pan": "center"},
    {"zoom_from": 1.045, "zoom_to": 1.00, "pan": "top_left"},
    {"zoom_from": 1.00, "zoom_to": 1.045, "pan": "bottom_right"},
    {"zoom_from": 1.045, "zoom_to": 1.00, "pan": "top_right"},
]

DURATION_TOLERANCE = 0.05


def build_timeline(project_dir: Path) -> None:
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()

    if not paths.shot_plan_json.exists():
        raise PipelineError(f"{paths.shot_plan_json} not found. Run plan_shots.py first.")
    if not paths.image_map_json.exists():
        raise PipelineError(f"{paths.image_map_json} not found. Run match_beats.py first.")

    plan = load_json(paths.shot_plan_json)
    image_map = load_json(paths.image_map_json)["image_map"]
    shots = plan["shots"]

    clips = []
    prev_end = 0.0
    for shot in shots:
        if shot["start"] + DURATION_TOLERANCE < prev_end:
            raise PipelineError(
                f"shot {shot['id']:03d} starts at {shot['start']:.3f}s, before the previous shot "
                f"ends at {prev_end:.3f}s. Timeline is not chronological -- re-run plan_shots.py."
            )
        if shot["start"] - prev_end > DURATION_TOLERANCE:
            raise PipelineError(
                f"gap of {shot['start'] - prev_end:.3f}s before shot {shot['id']:03d} "
                f"(previous shot ends {prev_end:.3f}s, this one starts {shot['start']:.3f}s). "
                "Every moment of narration must be covered by exactly one shot."
            )

        image_path = image_map.get(str(shot["id"]))
        if not image_path or not Path(image_path).exists():
            raise PipelineError(f"shot {shot['id']:03d} has no valid mapped image ({image_path}). Run match_beats.py.")

        variant = KEN_BURNS_VARIANTS[shot["id"] % len(KEN_BURNS_VARIANTS)]
        clips.append({
            "id": shot["id"],
            "status": shot["status"],
            "image_path": image_path,
            "start": shot["start"],
            "end": shot["end"],
            "duration": round(shot["end"] - shot["start"], 3),
            "ken_burns": variant,
        })
        prev_end = shot["end"]

    total_duration = plan["total_duration"]
    if abs(prev_end - total_duration) > DURATION_TOLERANCE:
        raise PipelineError(
            f"timeline ends at {prev_end:.3f}s but audio duration is {total_duration:.3f}s "
            f"(diff {prev_end - total_duration:+.3f}s). Re-run plan_shots.py / transcribe.py."
        )

    save_json(paths.timeline_json, {
        "project": str(project_dir),
        "total_duration": total_duration,
        "clip_count": len(clips),
        "clips": clips,
    })
    log.info("wrote %s: %d clips covering %.2fs, no gaps/overlaps", paths.timeline_json, len(clips), total_duration)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build timeline.json from shot_plan.json + image_map.json.")
    parser.add_argument("project_dir", type=Path)
    args = parser.parse_args()
    try:
        build_timeline(args.project_dir)
    except PipelineError:
        sys.exit(1)


if __name__ == "__main__":
    main()
