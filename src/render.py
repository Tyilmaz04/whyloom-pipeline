"""Stage 5: render timeline.json + voiceover.mp3 into output/final_longform_16x9.mp4.

Two-phase render, chosen for robustness with 150-250+ shots and easy
per-shot debugging (rather than one giant ffmpeg filter graph):

  1. Each clip is rendered to its own silent MP4: cover-crop the image to
     16:9, apply a subtle Ken Burns zoom/pan over the clip's exact frame
     count (video only, no audio yet).
  2. All clips are concatenated with the lossless concat demuxer (`-c copy`)
     -- this is what gives frame-accurate HARD CUTS with zero re-encoding
     artifacts at the cut points.
  3. The voiceover is muxed onto the concatenated video.

Frame counts are assigned with cumulative rounding (running frame-boundary
rounding, not per-shot rounding) so per-shot rounding error cannot
accumulate into audio/video drift across a long video.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ProjectPaths, PipelineError, load_json, setup_logging

log = setup_logging("render")

PAN_TARGETS = {
    "center": ("iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    "top_left": ("0", "0"),
    "bottom_right": ("iw-iw/zoom", "ih-ih/zoom"),
    "top_right": ("iw-iw/zoom", "0"),
}


def _check_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise PipelineError(
            "ffmpeg not found on PATH. Install it (e.g. `winget install Gyan.FFmpeg`) "
            "and make sure the 'ffmpeg' command works in a new terminal."
        )


def _run_ffmpeg(args: list[str], context: str) -> None:
    proc = subprocess.run(["ffmpeg", "-y", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-40:])
        raise PipelineError(f"ffmpeg failed during {context} (exit {proc.returncode}):\n{tail}")


def _assign_frame_counts(clips: list[dict], fps: int) -> list[int]:
    cum_frames = 0
    counts = []
    for clip in clips:
        target_cum = round(clip["end"] * fps)
        d = target_cum - cum_frames
        if d <= 0:
            raise PipelineError(
                f"shot {clip['id']:03d} rounds to {d} frames at {fps}fps (duration {clip['duration']:.3f}s). "
                "Shot is too short for this frame rate -- merge it with a neighbour in beats.json."
            )
        counts.append(d)
        cum_frames = target_cum
    return counts


def _render_clip(clip: dict, frames: int, fps: int, width: int, height: int, out_path: Path) -> None:
    zf = clip["ken_burns"]["zoom_from"]
    zt = clip["ken_burns"]["zoom_to"]
    x_expr, y_expr = PAN_TARGETS[clip["ken_burns"]["pan"]]
    prescale_w, prescale_h = width * 2, height * 2

    z_expr = f"{zf}+({zt}-{zf})*on/{frames}"
    vf = (
        f"scale={prescale_w}:{prescale_h}:force_original_aspect_ratio=increase,"
        f"crop={prescale_w}:{prescale_h},"
        f"zoompan=z='{z_expr}':d={frames}:s={width}x{height}:fps={fps}:x='{x_expr}':y='{y_expr}',"
        f"format=yuv420p"
    )

    _run_ffmpeg([
        "-framerate", str(fps),
        "-loop", "1",
        "-i", clip["image_path"],
        "-vf", vf,
        "-frames:v", str(frames),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        str(out_path),
    ], context=f"rendering shot {clip['id']:03d}")


def _write_concat_list(path: Path, clip_paths: list[Path]) -> None:
    lines = []
    for p in clip_paths:
        escaped = str(p.resolve()).replace("'", "'\\''")
        lines.append(f"file '{escaped}'")
    path.write_text("\n".join(lines), encoding="utf-8")


def render(project_dir: Path, fps: int, width: int, height: int) -> None:
    _check_ffmpeg()
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()

    if not paths.timeline_json.exists():
        raise PipelineError(f"{paths.timeline_json} not found. Run build_timeline.py first.")
    if not paths.voiceover_mp3.exists():
        raise PipelineError(f"voiceover.mp3 not found at {paths.voiceover_mp3}")

    timeline = load_json(paths.timeline_json)
    clips = timeline["clips"]
    frame_counts = _assign_frame_counts(clips, fps)

    clip_paths = []
    for clip, frames in zip(clips, frame_counts):
        out_path = paths.render_dir / f"shot_{clip['id']:04d}.mp4"
        log.info("rendering shot %03d/%d (%s, %d frames)...", clip["id"], len(clips), clip["status"], frames)
        _render_clip(clip, frames, fps, width, height, out_path)
        clip_paths.append(out_path)

    concat_list = paths.render_dir / "concat_list.txt"
    _write_concat_list(concat_list, clip_paths)

    concat_video = paths.render_dir / "concat_video.mp4"
    log.info("concatenating %d clips (hard cuts, stream copy)...", len(clip_paths))
    _run_ffmpeg([
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c", "copy",
        str(concat_video),
    ], context="concatenating clips")

    log.info("muxing voiceover...")
    _run_ffmpeg([
        "-i", str(concat_video),
        "-i", str(paths.voiceover_mp3),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(paths.final_video),
    ], context="muxing voiceover")

    log.info("done. wrote %s", paths.final_video)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render timeline.json + voiceover.mp3 to final MP4.")
    parser.add_argument("project_dir", type=Path)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()
    try:
        render(args.project_dir, args.fps, args.width, args.height)
    except PipelineError:
        sys.exit(1)


if __name__ == "__main__":
    main()
