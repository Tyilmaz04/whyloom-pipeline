"""Shared helpers for the longform pipeline: paths, JSON I/O, logging, text matching.

Kept in one module because every stage (transcribe/plan/match/timeline/render)
needs the same project layout, the same "fail loud" error type, and the same
text-normalization rules for matching beat narration against transcript words.
"""
from __future__ import annotations

import json
import logging
import re
import sys
from dataclasses import dataclass
from pathlib import Path


class PipelineError(Exception):
    """Raised for any condition the pipeline refuses to silently paper over."""


def setup_logging(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("[%(name)s] %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


def fail(logger: logging.Logger, message: str) -> "NoReturn":
    logger.error("FAILED: %s", message)
    raise PipelineError(message)


# ---------------------------------------------------------------------------
# Project layout
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ProjectPaths:
    root: Path

    @property
    def script_txt(self) -> Path:
        return self.root / "script.txt"

    @property
    def voiceover_mp3(self) -> Path:
        return self.root / "voiceover.mp3"

    @property
    def images_dir(self) -> Path:
        return self.root / "input" / "images"

    @property
    def work_dir(self) -> Path:
        return self.root / "work"

    @property
    def render_dir(self) -> Path:
        return self.root / "work" / "render"

    @property
    def output_dir(self) -> Path:
        return self.root / "output"

    @property
    def transcript_json(self) -> Path:
        return self.work_dir / "transcript.json"

    @property
    def beats_json(self) -> Path:
        return self.work_dir / "beats.json"

    @property
    def shot_plan_json(self) -> Path:
        return self.work_dir / "shot_plan.json"

    @property
    def generate_list_txt(self) -> Path:
        return self.work_dir / "generate_list.txt"

    @property
    def image_map_json(self) -> Path:
        return self.work_dir / "image_map.json"

    @property
    def mapping_preview_txt(self) -> Path:
        return self.work_dir / "mapping_preview.txt"

    @property
    def timeline_json(self) -> Path:
        return self.work_dir / "timeline.json"

    @property
    def final_video(self) -> Path:
        return self.output_dir / "final_longform_16x9.mp4"

    def ensure_work_dirs(self) -> None:
        self.work_dir.mkdir(parents=True, exist_ok=True)
        self.render_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.images_dir.mkdir(parents=True, exist_ok=True)


def load_json(path: Path):
    if not path.exists():
        raise PipelineError(f"required file missing: {path}")
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError as e:
            raise PipelineError(f"invalid JSON in {path}: {e}") from e


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Text normalization / matching (used by plan_shots.py to align beat
# narration text against faster-whisper word timestamps)
# ---------------------------------------------------------------------------

_PUNCT_RE = re.compile(r"[^\w\s']", re.UNICODE)
_WS_RE = re.compile(r"\s+")


def normalize_token(word: str) -> str:
    word = word.lower().strip()
    word = _PUNCT_RE.sub("", word)
    return word


def normalize_text_to_tokens(text: str) -> list[str]:
    text = _WS_RE.sub(" ", text.strip())
    return [normalize_token(w) for w in text.split(" ") if normalize_token(w)]


# ---------------------------------------------------------------------------
# Visual style enforcement (image prompts)
# ---------------------------------------------------------------------------

STYLE_SUFFIX = (
    "hand-drawn 2D stickman illustration, very thin black arms and legs, "
    "hands and feet shown as small solid black circular or oval shapes "
    "rather than detailed hands or feet, simple round white or cream heads "
    "with minimal expressive facial features, clothing drawn to fit the "
    "historical, social, and environmental context of the scene using "
    "simple hand-drawn shapes with muted but noticeable colors, simple "
    "hair, head coverings, tools, bags, or walking sticks where relevant, "
    "rich contextual environments and backgrounds rather than empty space, "
    "warm illustrated color palette with muted earthy greens, yellows, "
    "browns, and oranges for natural scenes and muted blues, grays, and "
    "creams for scientific or modern scenes, restrained orange or red "
    "accents for stress or conflict, a slightly imperfect hand-drawn "
    "illustrated quality rather than sterile vector graphics, characters "
    "interacting with their environment and each other rather than simply "
    "standing, thin black linework as the visual anchor, elegant "
    "documentary-style educational illustration, no thick comic outlines, "
    "no Pixar or Disney or anime aesthetics, no photorealism, no realistic "
    "human anatomy, no 3D, no mixed art styles, no readable text, letters, "
    "words, captions, subtitles, labels, or UI elements unless a diagram is "
    "explicitly described, 16:9 widescreen composition, main subject "
    "clearly visible and fully framed within the shot."
)


def build_image_prompt(scene_description: str) -> str:
    scene_description = scene_description.strip().rstrip(".")
    return f"{scene_description}. {STYLE_SUFFIX}"
