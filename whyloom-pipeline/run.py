"""Orchestrator for the longform pipeline.

Usage:
    python run.py --init PROJECT_DIR
    python run.py PROJECT_DIR [--step all|transcribe|plan|match|timeline|render] [options]

See README.md for the full workflow.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from common import ProjectPaths, PipelineError, setup_logging
import transcribe as transcribe_mod
import plan_shots as plan_shots_mod
import match_beats as match_beats_mod
import build_timeline as build_timeline_mod
import render as render_mod

log = setup_logging("run")

BEATS_TEMPLATE = """{
  "beats": [
    {
      "narration": "EXACT verbatim text copied from script.txt for this beat",
      "concept": "short-reusable-slug-for-the-visual-idea",
      "image_prompt": "Plain description of the scene/pose/props for this beat. Do NOT add art-style keywords -- the pipeline adds those automatically."
    }
  ]
}
"""


def cmd_init(project_dir: Path) -> None:
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()
    if not paths.beats_json.exists():
        paths.beats_json.write_text(BEATS_TEMPLATE, encoding="utf-8")
    log.info("initialized project at %s", project_dir)
    log.info("put script.txt and voiceover.mp3 directly in that folder")
    log.info("put Google Flow images in %s once generated", paths.images_dir)
    log.info("wrote a beats.json template at %s -- replace it with Claude's output", paths.beats_json)


def cmd_run(args: argparse.Namespace) -> None:
    project_dir: Path = args.project_dir
    steps = ["transcribe", "plan", "match", "timeline", "render"] if args.step == "all" else [args.step]

    total = len(steps)
    for i, step in enumerate(steps, start=1):
        log.info("[%d/%d] %s", i, total, step)
        if step == "transcribe":
            transcribe_mod.transcribe(project_dir, args.whisper_model, args.device, args.compute_type)
        elif step == "plan":
            plan_shots_mod.plan_shots(project_dir)
        elif step == "match":
            match_beats_mod.match_beats(project_dir)
        elif step == "timeline":
            build_timeline_mod.build_timeline(project_dir)
        elif step == "render":
            render_mod.render(project_dir, args.fps, args.width, args.height)
        else:
            raise PipelineError(f"unknown step: {step}")

    log.info("all steps complete")


def main() -> None:
    parser = argparse.ArgumentParser(description="Longform YouTube video pipeline.")
    parser.add_argument("project_dir", type=Path, nargs="?", help="path to the project folder")
    parser.add_argument("--init", action="store_true", help="scaffold a new project folder and exit")
    parser.add_argument(
        "--step",
        default="all",
        choices=["all", "transcribe", "plan", "match", "timeline", "render"],
    )
    parser.add_argument("--whisper-model", default="small.en")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    args = parser.parse_args()

    if args.project_dir is None:
        parser.error("project_dir is required")

    try:
        if args.init:
            cmd_init(args.project_dir)
        else:
            cmd_run(args)
    except PipelineError as e:
        log.error(str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
