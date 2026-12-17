"""Stage 3: match generated images (input/images/) to NEW shots in shot_plan.json.

Google Flow images are generated ONE AT A TIME, in the exact top-to-bottom
order of generate_list.txt. This stage recovers that generation order from
the dropped-in files:

  1. If every image filename has a leading number (e.g. "001.png",
     "shot_2.png", "12 - forest.png"), sort by that number. Duplicate
     numbers fail loudly.
  2. Otherwise, fall back to file creation/modified time (Windows creation
     time via os.path.getctime), which matches the order files were saved
     from Google Flow.

The Nth image in that order is assigned to the Nth "NEW" shot in the plan.
REUSE shots are assigned whatever image their original NEW shot got.

Fails loudly (does not silently shift anything) if the number of images
found does not exactly match the number of NEW shots required.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ProjectPaths, PipelineError, fail, load_json, save_json, setup_logging

log = setup_logging("match_beats")

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
LEADING_NUMBER_RE = re.compile(r"^\D*(\d+)")


def _order_images(images_dir: Path) -> list[Path]:
    files = sorted(p for p in images_dir.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    if not files:
        return []

    numbered: list[tuple[int, Path]] = []
    all_numbered = True
    for p in files:
        m = LEADING_NUMBER_RE.match(p.stem)
        if m:
            numbered.append((int(m.group(1)), p))
        else:
            all_numbered = False
            break

    if all_numbered:
        numbers = [n for n, _ in numbered]
        if len(set(numbers)) != len(numbers):
            dupes = sorted({n for n in numbers if numbers.count(n) > 1})
            raise PipelineError(
                f"multiple images in {images_dir} share the same leading number: {dupes}. "
                "Rename so each generated image has a unique order number."
            )
        numbered.sort(key=lambda t: t[0])
        log.info("ordered %d images by filename number", len(numbered))
        return [p for _, p in numbered]

    log.warning(
        "not all filenames start with a number -- falling back to file creation time order. "
        "This is fragile: copying/re-saving images can change their timestamps."
    )
    files_by_ctime = sorted(files, key=lambda p: p.stat().st_ctime)
    return files_by_ctime


def match_beats(project_dir: Path) -> None:
    paths = ProjectPaths(project_dir)
    paths.ensure_work_dirs()

    if not paths.shot_plan_json.exists():
        raise PipelineError(
            f"{paths.shot_plan_json} not found. Run plan_shots.py first: "
            f"python src/plan_shots.py \"{project_dir}\""
        )
    plan = load_json(paths.shot_plan_json)
    shots = plan["shots"]
    new_shots = [s for s in shots if s["status"] == "NEW"]

    ordered_images = _order_images(paths.images_dir)

    required = len(new_shots)
    found = len(ordered_images)
    if required != found:
        if found < required:
            missing = required - found
            next_needed = shots_preview(new_shots[found:found + 5])
            raise PipelineError(
                f"plan requires {required} NEW images but only {found} exist in {paths.images_dir}. "
                f"Missing {missing} image(s). Generate the remaining images in Google Flow following "
                f"generate_list.txt, starting at SHOT {new_shots[found]['id']:03d}.\n"
                f"Next needed:\n{next_needed}"
            )
        else:
            extra = found - required
            raise PipelineError(
                f"plan requires only {required} NEW images but {found} exist in {paths.images_dir} "
                f"({extra} extra). Remove the extra file(s) or re-check generate_list.txt -- "
                "the pipeline will not guess which images to drop."
            )

    image_map = {}
    id_to_image: dict[int, str] = {}
    for shot, img in zip(new_shots, ordered_images):
        id_to_image[shot["id"]] = str(img.resolve())

    preview_rows = []
    for shot in shots:
        if shot["status"] == "NEW":
            image_path = id_to_image[shot["id"]]
        else:
            image_path = id_to_image[shot["reuse_of"]]
        image_map[str(shot["id"])] = image_path
        preview_rows.append((shot["id"], shot["status"], shot.get("reuse_of"), Path(image_path).name, shot["narration"]))

    save_json(paths.image_map_json, {"project": str(project_dir), "image_map": image_map})
    _write_preview(paths.mapping_preview_txt, preview_rows)

    log.info("matched %d NEW images to %d NEW shots. wrote %s", found, required, paths.image_map_json)
    log.info("review the human-readable mapping before rendering: %s", paths.mapping_preview_txt)


def shots_preview(shots: list[dict]) -> str:
    lines = []
    for s in shots:
        lines.append(f"  SHOT {s['id']:03d}: {s['narration'][:70]}")
    return "\n".join(lines)


def _write_preview(path: Path, rows) -> None:
    lines = [f"{'SHOT':>4}  {'STATUS':<7}  {'IMAGE FILE':<24}  NARRATION"]
    lines.append("-" * 100)
    for shot_id, status, reuse_of, image_name, narration in rows:
        status_label = status if status == "NEW" else f"REUSE<-{reuse_of:03d}"
        lines.append(f"{shot_id:>4}  {status_label:<7}  {image_name:<24}  {narration[:70]}")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Match input/images/ to NEW shots in shot_plan.json.")
    parser.add_argument("project_dir", type=Path)
    args = parser.parse_args()
    try:
        match_beats(args.project_dir)
    except PipelineError:
        sys.exit(1)


if __name__ == "__main__":
    main()
