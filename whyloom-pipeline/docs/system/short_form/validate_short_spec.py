#!/usr/bin/env python3
"""Dry-run validator for Whyloom SHORT_SPEC_V1.

No media is generated or modified. The validator uses only Python's standard
library. Paths may be absolute or relative to validation.workspace_root.
Exit code 0 means no errors (warnings may remain); exit code 1 means invalid.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable


SCENE_TYPES = {
    "existing_longform_mp4", "original_image", "existing_motion", "new_image",
    "generated_motion", "graphic/text", "composite",
}
NARRATIVE_PURPOSES = {
    "HOOK", "CONTEXT", "QUESTION", "CONTRADICTION", "ESCALATION", "EVIDENCE",
    "EXPLANATION", "DANGER", "REVEAL", "PAYOFF", "BRIDGE",
}
VISUAL_CHANGES = {
    "CUT", "STATIC", "REFRAME", "PUSH_IN", "PULL_OUT", "PAN", "FREEZE",
    "HIGHLIGHT", "ARROW", "CIRCLE", "TEXT_CARD", "MOTION_ASSET", "GENERATED_MOTION",
}
ACTIVE_MOTION_TYPES = {
    "REFRAME", "PUSH_IN", "PULL_OUT", "PAN", "FREEZE", "MOTION_ASSET", "GENERATED_MOTION",
}
CAPTION_ANIMATIONS = {"POP", "SCALE", "COLOR_CHANGE", "NONE"}
SFX_FUNCTIONS = {
    "HOOK_IMPACT", "REVEAL", "TENSION", "DANGER", "PAYOFF", "TRANSITION", "WHOOSH",
    "POP_UI", "COMEDIC_BEAT", "ERROR_CONTRADICTION", "AMBIENCE", "HIT", "RISER", "DROP",
}
SFX_CATEGORIES = {
    "HOOK_IMPACT_HIT", "REVEAL_HIT", "TENSION_DANGER", "PAYOFF", "WHOOSH_TRANSITION",
    "POP_UI", "COMEDIC_BEAT", "ERROR_CONTRADICTION", "AMBIENCE", "OBJECT_MECHANISM",
    "RISER", "DROP", "HIT",
}
MAP_FUNCTION_TO_CATEGORY = {
    "HOOK IMPACT / HIT": "HOOK_IMPACT_HIT", "REVEAL / HIT": "REVEAL_HIT",
    "TENSION / DANGER": "TENSION_DANGER", "PAYOFF": "PAYOFF",
    "WHOOSH / TRANSITION": "WHOOSH_TRANSITION", "POP / UI": "POP_UI",
    "COMEDIC BEAT": "COMEDIC_BEAT", "ERROR / CONTRADICTION": "ERROR_CONTRADICTION",
    "AMBIENCE": "AMBIENCE", "OBJECT / MECHANISM": "OBJECT_MECHANISM",
    "RISER": "RISER", "DROP": "DROP", "HIT": "HIT",
}
EPSILON = 1e-6


@dataclass
class Report:
    spec_path: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    info: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.errors

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": "PASS" if self.passed else "FAIL",
            "spec": self.spec_path,
            "errors": self.errors,
            "warnings": self.warnings,
            "info": self.info,
        }


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def json_type_matches(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(expected, True)


def resolve_ref(schema_root: dict[str, Any], ref: str) -> dict[str, Any]:
    if not ref.startswith("#/"):
        raise ValueError(f"Only local schema refs are supported: {ref}")
    node: Any = schema_root
    for part in ref[2:].split("/"):
        node = node[part.replace("~1", "/").replace("~0", "~")]
    return node


def validate_schema_subset(
    value: Any, schema: dict[str, Any], schema_root: dict[str, Any], path: str, report: Report
) -> None:
    """Validate the schema keywords used by SHORT_SPEC_V1 without jsonschema."""
    if "$ref" in schema:
        validate_schema_subset(value, resolve_ref(schema_root, schema["$ref"]), schema_root, path, report)
        return
    if "oneOf" in schema:
        probes: list[Report] = []
        for option in schema["oneOf"]:
            probe = Report(report.spec_path)
            validate_schema_subset(value, option, schema_root, path, probe)
            probes.append(probe)
        if sum(1 for probe in probes if probe.passed) != 1:
            report.error(f"{path}: value does not match exactly one allowed shape")
        return
    expected = schema.get("type")
    if expected:
        allowed = expected if isinstance(expected, list) else [expected]
        if not any(json_type_matches(value, item) for item in allowed):
            report.error(f"{path}: expected {' or '.join(allowed)}, got {type(value).__name__}")
            return
    if "const" in schema and value != schema["const"]:
        report.error(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        report.error(f"{path}: unsupported value {value!r}; allowed={schema['enum']}")
    if isinstance(value, dict):
        required = schema.get("required", [])
        for key in required:
            if key not in value:
                report.error(f"{path}.{key}: required field is missing")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    report.error(f"{path}.{key}: unknown field")
        for key, item in value.items():
            if key in properties:
                validate_schema_subset(item, properties[key], schema_root, f"{path}.{key}", report)
    elif isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            report.error(f"{path}: requires at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems"):
            serialized = [json.dumps(item, sort_keys=True) for item in value]
            if len(serialized) != len(set(serialized)):
                report.error(f"{path}: duplicate array items are not allowed")
        item_schema = schema.get("items")
        if item_schema:
            for index, item in enumerate(value):
                validate_schema_subset(item, item_schema, schema_root, f"{path}[{index}]", report)
    elif isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            report.error(f"{path}: must not be empty")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            report.error(f"{path}: does not match required pattern {schema['pattern']}")
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        if not math.isfinite(float(value)):
            report.error(f"{path}: must be finite")
            return
        if "minimum" in schema and value < schema["minimum"]:
            report.error(f"{path}: must be >= {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            report.error(f"{path}: must be <= {schema['maximum']}")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            report.error(f"{path}: must be > {schema['exclusiveMinimum']}")


def box_end(box: dict[str, float]) -> tuple[float, float]:
    return float(box["x"]) + float(box["width"]), float(box["y"]) + float(box["height"])


def box_inside(inner: dict[str, float], outer: dict[str, float]) -> bool:
    inner_x2, inner_y2 = box_end(inner)
    outer_x2, outer_y2 = box_end(outer)
    return (
        inner["x"] >= outer["x"] - EPSILON and inner["y"] >= outer["y"] - EPSILON
        and inner_x2 <= outer_x2 + EPSILON and inner_y2 <= outer_y2 + EPSILON
    )


def boxes_overlap(left: dict[str, float], right: dict[str, float]) -> bool:
    left_x2, left_y2 = box_end(left)
    right_x2, right_y2 = box_end(right)
    return not (
        left_x2 <= right["x"] + EPSILON or right_x2 <= left["x"] + EPSILON
        or left_y2 <= right["y"] + EPSILON or right_y2 <= left["y"] + EPSILON
    )


def resolve_asset(raw_path: str | None, workspace_root: Path, spec_dir: Path) -> Path | None:
    if not raw_path:
        return None
    candidate = Path(raw_path)
    if candidate.is_absolute():
        return candidate
    workspace_candidate = workspace_root / candidate
    return workspace_candidate if workspace_candidate.exists() else spec_dir / candidate


def find_ffprobe(workspace_root: Path) -> Path | None:
    candidates = [
        workspace_root / "projects/Whyloom/.tools/ffmpeg/ffprobe.exe",
        workspace_root / "projects/Whyloom/video-5-ancient-sleep/.tools/ffmpeg/ffprobe.exe",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    command = shutil.which("ffprobe")
    return Path(command) if command else None


def media_duration(path: Path, ffprobe: Path | None, report: Report) -> float | None:
    if not ffprobe:
        report.warn(f"Cannot probe media duration because ffprobe was not found: {path}")
        return None
    try:
        result = subprocess.run(
            [str(ffprobe), "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            check=True, capture_output=True, text=True, timeout=30,
        )
        return float(result.stdout.strip().splitlines()[0])
    except (subprocess.SubprocessError, ValueError, IndexError) as exc:
        report.error(f"Unable to probe media duration for {path}: {exc}")
        return None


def load_sfx_map(workspace_root: Path) -> dict[str, str]:
    map_path = workspace_root / "SYSTEM_v3/SOUND_EFFECTS_ULTIMATE_MAP.md"
    if not map_path.exists():
        return {}
    result: dict[str, str] = {}
    pattern = re.compile(r"^\| `([^`]+)` \| .*? \| .*? \| .*? \| ([^|]+) \|")
    for line in map_path.read_text(encoding="utf-8-sig").splitlines():
        match = pattern.match(line)
        if match:
            rel, function = match.groups()
            result[rel.replace("\\", "/").lower()] = MAP_FUNCTION_TO_CATEGORY.get(function.strip(), "")
    return result


def validate_range(value: dict[str, Any] | None, label: str, report: Report) -> None:
    if value is not None and value["end_sec"] <= value["start_sec"] + EPSILON:
        report.error(f"{label}: end_sec must be greater than start_sec")


def normalized_category_for_sfx_file(path: Path, canonical_root: Path, sfx_map: dict[str, str]) -> str | None:
    try:
        relative = path.resolve().relative_to(canonical_root.resolve()).as_posix().lower()
    except ValueError:
        return None
    return sfx_map.get(relative)


def semantic_validate(spec: dict[str, Any], spec_path: Path, report: Report) -> None:
    workspace_root = Path(spec["validation"]["workspace_root"])
    if not workspace_root.exists():
        report.error(f"validation.workspace_root does not exist: {workspace_root}")
    ffprobe = find_ffprobe(workspace_root)
    sfx_map = load_sfx_map(workspace_root)
    canonical_sfx = workspace_root / "shared_assets/sfx/sound effects ultimate"
    output = spec["output"]
    target_duration = float(spec["identity"]["target_duration_sec"])
    tolerance = float(output["timeline_tolerance_sec"])

    if (output["width"], output["height"]) != (1080, 1920):
        report.error("output: V1 production target must be exactly 1080x1920")
    if output["fps"] not in {24, 25, 30, 50, 60}:
        report.error(f"output.fps: unsupported fps {output['fps']}")
    if output["fps"] != 30:
        report.warn("output.fps: 30 fps is the Whyloom V1 default; override requires renderer support review")

    narration = spec["audio"]["narration"]
    narration_file = resolve_asset(narration["exact_audio_file"], workspace_root, spec_path.parent)
    if narration["mode"] in {"EXISTING_LONGFORM_SEGMENT", "EXACT_AUDIO_FILE"}:
        if narration_file is None:
            report.error(f"audio.narration.exact_audio_file is required for mode {narration['mode']}")
        elif not narration_file.is_file():
            report.error(f"audio narration file does not exist: {narration_file}")
    if narration["mode"] == "NEW_AIDEN_C" and narration["generation_status"] not in {"PLANNED", "EXISTS"}:
        report.error("audio.narration: NEW_AIDEN_C must be PLANNED or EXISTS")
    if narration["generation_status"] == "EXISTS" and (narration_file is None or not narration_file.is_file()):
        report.error("audio.narration: generation_status EXISTS requires a real exact_audio_file")
    validate_range(narration.get("source_range"), "audio.narration.source_range", report)

    music = spec["audio"]["music"]
    music_file = resolve_asset(music["exact_file"], workspace_root, spec_path.parent)
    if music["enabled"] and (music_file is None or not music_file.is_file()):
        report.error("audio.music: enabled music requires an existing exact_file")
    if not music["enabled"] and music["exact_file"]:
        report.warn("audio.music: exact_file is supplied while music is disabled")

    safe = spec["safe_areas"]
    for label in ("caption_safe_box", "subject_safe_box"):
        box = safe[label]
        x2, y2 = box_end(box)
        if x2 > 1 + EPSILON or y2 > 1 + EPSILON:
            report.error(f"safe_areas.{label}: box extends outside the frame")
    for index, region in enumerate(safe["forbidden_regions"]):
        x2, y2 = box_end(region["box"])
        if x2 > 1 + EPSILON or y2 > 1 + EPSILON:
            report.error(f"safe_areas.forbidden_regions[{index}]: box extends outside the frame")

    scenes = spec["scenes"]
    seen_ids: set[str] = set()
    caption_ids: set[str] = set()
    previous_end = 0.0
    selected_sfx = 0
    active_motion = 0
    caption_char_seconds: list[tuple[str, float]] = []
    composition_signatures: list[str] = []

    for index, scene in enumerate(scenes):
        label = f"scenes[{index}]({scene.get('id', '?')})"
        scene_id = scene["id"]
        if scene_id in seen_ids:
            report.error(f"{label}: duplicate scene id {scene_id!r}")
        seen_ids.add(scene_id)
        start, end = float(scene["start_sec"]), float(scene["end_sec"])
        if end <= start + EPSILON:
            report.error(f"{label}: end_sec must be greater than start_sec")
        if index == 0 and abs(start) > tolerance:
            report.error(f"{label}: timeline must begin at 0.0; starts at {start:.3f}")
        if index > 0:
            delta = start - previous_end
            if delta > tolerance:
                report.error(f"{label}: timeline gap of {delta:.3f}s after scene {scenes[index-1]['id']}")
            elif delta < -tolerance:
                report.error(f"{label}: timeline overlap of {-delta:.3f}s with scene {scenes[index-1]['id']}")
        previous_end = end

        source = scene["source"]
        if source["type"] not in SCENE_TYPES:
            report.error(f"{label}.source.type: unsupported source type")
        asset = resolve_asset(source["asset_path"], workspace_root, spec_path.parent)
        needs_existing = source["type"] in {"existing_longform_mp4", "original_image", "existing_motion"}
        if needs_existing and (asset is None or not asset.is_file()):
            report.error(f"{label}.source.asset_path: referenced local asset does not exist: {asset}")
        if source["type"] in {"new_image", "generated_motion"} and not source["generation_brief"]:
            report.error(f"{label}.source.generation_brief: required for planned generated media")
        if source["type"] == "composite" and not source.get("component_assets"):
            report.error(f"{label}.source.component_assets: composite requires at least one component")
        mp4_range = source["mp4_range"]
        validate_range(mp4_range, f"{label}.source.mp4_range", report)
        if source["type"] == "existing_longform_mp4":
            if mp4_range is None:
                report.error(f"{label}.source.mp4_range: required for existing_longform_mp4")
            elif asset and asset.is_file():
                duration = media_duration(asset, ffprobe, report)
                if duration is not None and mp4_range["end_sec"] > duration + tolerance:
                    report.error(f"{label}.source.mp4_range: end {mp4_range['end_sec']:.3f}s exceeds source duration {duration:.3f}s")
        elif mp4_range is not None:
            report.error(f"{label}.source.mp4_range: only valid for existing_longform_mp4")

        crop = scene["crop"]
        if crop["mode"] == "CUSTOM_NORMALIZED" and crop["coordinates"] is None:
            report.error(f"{label}.crop.coordinates: required for CUSTOM_NORMALIZED")
        for box_name in ("coordinates", "subject_position"):
            box = crop.get(box_name)
            if box and (box_end(box)[0] > 1 + EPSILON or box_end(box)[1] > 1 + EPSILON):
                report.error(f"{label}.crop.{box_name}: box extends outside the frame")
        subject_box = crop.get("subject_position")
        if subject_box:
            if not box_inside(subject_box, safe["subject_safe_box"]):
                report.error(f"{label}: primary subject is outside subject_safe_box")
            for region in safe["forbidden_regions"]:
                if "PRIMARY_SUBJECT" in region["applies_to"] and boxes_overlap(subject_box, region["box"]):
                    message = f"{label}: primary subject overlaps {region['id']} ({region['severity']})"
                    report.error(message) if region["severity"] == "SEVERE" else report.warn(message)

        visual_change = scene["visual_change"]
        motion = scene["motion"]
        if visual_change in ACTIVE_MOTION_TYPES:
            active_motion += 1
            if motion is None:
                report.error(f"{label}.motion: explicit motion specification required for {visual_change}")
        if motion:
            if motion["type"] != visual_change and visual_change not in {"CUT", "STATIC"}:
                report.error(f"{label}.motion.type must match visual_change")
            if motion["end_sec"] <= motion["start_sec"] + EPSILON:
                report.error(f"{label}.motion: end_sec must be greater than start_sec")
            if motion["start_sec"] < start - tolerance or motion["end_sec"] > end + tolerance:
                report.error(f"{label}.motion: timing must stay inside its scene")

        signature = json.dumps({
            "source_type": source["type"], "asset": source["asset_path"], "crop": crop["mode"],
            "crop_coordinates": crop["coordinates"], "subject": crop["subject_position"],
            "visual_change": visual_change,
        }, sort_keys=True)
        composition_signatures.append(signature)

        for cap_index, caption in enumerate(scene["captions"]):
            cap_label = f"{label}.captions[{cap_index}]({caption.get('id', '?')})"
            if caption["id"] in caption_ids:
                report.error(f"{cap_label}: duplicate caption id")
            caption_ids.add(caption["id"])
            cap_start, cap_end = float(caption["start_sec"]), float(caption["end_sec"])
            if cap_end <= cap_start + EPSILON:
                report.error(f"{cap_label}: end_sec must be greater than start_sec")
            if cap_start < start - tolerance or cap_end > end + tolerance:
                report.error(f"{cap_label}: timing must stay inside its scene")
            if cap_end > target_duration + tolerance:
                report.error(f"{cap_label}: extends past target Short duration")
            lines = caption["text"].count("\n") + 1
            if lines > caption["style"]["max_lines"]:
                report.error(f"{cap_label}: {lines} explicit lines exceeds max_lines={caption['style']['max_lines']}")
            lower_text = caption["text"].lower()
            for word in caption["emphasized_words"]:
                if word.lower() not in lower_text:
                    report.error(f"{cap_label}: emphasized word {word!r} is not present in caption text")
            position = caption["style"]["position_box"]
            if box_end(position)[0] > 1 + EPSILON or box_end(position)[1] > 1 + EPSILON:
                report.error(f"{cap_label}: caption position extends outside frame")
            if caption["style"]["safe_area_required"] and not box_inside(position, safe["caption_safe_box"]):
                report.error(f"{cap_label}: caption position is outside caption_safe_box")
            for region in safe["forbidden_regions"]:
                if "CAPTION" in region["applies_to"] and boxes_overlap(position, region["box"]):
                    message = f"{cap_label}: caption overlaps {region['id']} ({region['severity']})"
                    report.error(message) if region["severity"] == "SEVERE" else report.warn(message)
            cps = len(caption["text"].replace("\n", " ")) / max(cap_end - cap_start, EPSILON)
            caption_char_seconds.append((cap_label, cps))

        cue = scene["sfx"]
        if cue:
            if cue["purpose"] not in SFX_FUNCTIONS or cue["preferred_category"] not in SFX_CATEGORIES:
                report.error(f"{label}.sfx: invalid function/category")
            if cue["timing_sec"] < start - tolerance or cue["timing_sec"] > end + tolerance:
                report.error(f"{label}.sfx.timing_sec: cue must occur inside its scene")
            validate_range(cue["trim"], f"{label}.sfx.trim", report)
            exact_sfx = resolve_asset(cue["exact_file"], workspace_root, spec_path.parent)
            if cue["decision"] == "SELECTED":
                selected_sfx += 1
                if exact_sfx is None or not exact_sfx.is_file():
                    report.error(f"{label}.sfx.exact_file: SELECTED cue requires an existing file")
                elif cue["library"] == "SOUND_EFFECTS_ULTIMATE":
                    mapped = normalized_category_for_sfx_file(exact_sfx, canonical_sfx, sfx_map)
                    if not mapped:
                        report.error(f"{label}.sfx.exact_file: selected file is not in the approved Sound Effects Ultimate map")
                    elif mapped != cue["preferred_category"]:
                        report.error(f"{label}.sfx: file routes to {mapped}, not requested {cue['preferred_category']}")
            elif cue["decision"] == "SILENCE" and cue["exact_file"] is not None:
                report.error(f"{label}.sfx: SILENCE must not specify exact_file")
            elif cue["decision"] == "REJECTED":
                rejected = [item for item in cue["selection_log"] if item["decision"] == "REJECTED"]
                if not rejected or any(not item["rejection_reason"] for item in rejected):
                    report.error(f"{label}.sfx: REJECTED requires logged candidate(s) and rejection reason(s)")

        for overlay_index, overlay in enumerate(scene["overlays"]):
            overlay_label = f"{label}.overlays[{overlay_index}]"
            if overlay["end_sec"] <= overlay["start_sec"] + EPSILON:
                report.error(f"{overlay_label}: end_sec must be greater than start_sec")
            if overlay["start_sec"] < start - tolerance or overlay["end_sec"] > end + tolerance:
                report.error(f"{overlay_label}: timing must stay inside its scene")
            if box_end(overlay["box"])[0] > 1 + EPSILON or box_end(overlay["box"])[1] > 1 + EPSILON:
                report.error(f"{overlay_label}: box extends outside frame")
            for region in safe["forbidden_regions"]:
                if "OVERLAY" in region["applies_to"] and boxes_overlap(overlay["box"], region["box"]):
                    message = f"{overlay_label}: overlaps {region['id']} ({region['severity']})"
                    report.error(message) if region["severity"] == "SEVERE" else report.warn(message)

    if scenes:
        final_duration = float(scenes[-1]["end_sec"])
        if abs(final_duration - target_duration) > tolerance:
            report.error(f"timeline: final duration {final_duration:.3f}s does not match target {target_duration:.3f}s ± {tolerance:.3f}s")

    thresholds = spec["validation"]["warning_thresholds"]
    first_scene = scenes[0] if scenes else None
    if first_scene and first_scene["start_sec"] > thresholds["first_visual_max_delay_sec"]:
        report.warn("creative: first meaningful visual starts later than configured hook threshold")
    hook_words = len(spec["narrative"]["hook"].split())
    if hook_words > thresholds["hook_context_word_count"]:
        report.warn(f"creative: hook contains {hook_words} words and may be a long context section")
    max_run = int(thresholds["identical_composition_run"])
    run = 1
    for index in range(1, len(composition_signatures)):
        run = run + 1 if composition_signatures[index] == composition_signatures[index - 1] else 1
        if run >= max_run:
            report.warn(f"creative: {run} consecutive scenes use identical composition at scene {scenes[index]['id']}")
            break
    sfx_density = selected_sfx / max(target_duration / 10.0, EPSILON)
    if sfx_density > thresholds["sfx_per_10_sec"]:
        report.warn(f"creative: selected SFX density is {sfx_density:.2f} per 10 seconds")
    motion_ratio = active_motion / max(len(scenes), 1)
    if motion_ratio > thresholds["motion_scene_ratio"]:
        report.warn(f"creative: explicit motion density is {motion_ratio:.0%} of scenes")
    for cap_label, cps in caption_char_seconds:
        if cps > thresholds["caption_chars_per_sec"]:
            report.warn(f"creative: {cap_label} caption density is high at {cps:.1f} chars/sec")
    if not spec["narrative"].get("payoff") or not any(scene["narrative_purpose"] == "PAYOFF" for scene in scenes):
        report.warn("creative: no defined narrative payoff and/or PAYOFF scene")

    report.info.extend([
        f"Validated {len(scenes)} scene(s) across {target_duration:.3f}s.",
        f"Selected SFX: {selected_sfx}; explicit active-motion scenes: {active_motion}.",
        "No media was rendered or modified.",
    ])


def validate_spec(spec_path: Path, schema_path: Path | None = None) -> Report:
    report = Report(str(spec_path))
    if not spec_path.is_file():
        report.error(f"Specification file does not exist: {spec_path}")
        return report
    try:
        spec = load_json(spec_path)
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"Cannot read specification JSON: {exc}")
        return report
    schema_path = schema_path or Path(__file__).with_name("SHORT_SPEC_V1.schema.json")
    try:
        schema = load_json(schema_path)
    except (OSError, json.JSONDecodeError) as exc:
        report.error(f"Cannot read schema JSON: {exc}")
        return report
    validate_schema_subset(spec, schema, schema, "$", report)
    if report.errors:
        return report
    semantic_validate(spec, spec_path, report)
    return report


def print_human(report: Report) -> None:
    print(f"SHORT_SPEC VALIDATION: {'PASS' if report.passed else 'FAIL'}")
    print(f"SPEC: {report.spec_path}")
    print(f"ERRORS: {len(report.errors)}")
    for item in report.errors:
        print(f"  ERROR: {item}")
    print(f"WARNINGS: {len(report.warnings)}")
    for item in report.warnings:
        print(f"  WARNING: {item}")
    for item in report.info:
        print(f"  INFO: {item}")


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path, help="SHORT_SPEC_V1 JSON file")
    parser.add_argument("--schema", type=Path, default=None, help="Override schema path")
    parser.add_argument("--json", action="store_true", dest="json_output", help="Print machine-readable report")
    args = parser.parse_args(list(argv) if argv is not None else None)
    report = validate_spec(args.spec.resolve(), args.schema.resolve() if args.schema else None)
    if args.json_output:
        print(json.dumps(report.as_dict(), indent=2, ensure_ascii=False))
    else:
        print_human(report)
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
