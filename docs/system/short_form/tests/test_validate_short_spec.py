"""Gate 1 acceptance tests. No media is rendered."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

import sys

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent
sys.path.insert(0, str(ENGINE))

from validate_short_spec import validate_spec  # noqa: E402


class ShortSpecValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.template_path = ENGINE / "SHORT_SPEC_V1.template.json"
        self.schema_path = ENGINE / "SHORT_SPEC_V1.schema.json"
        self.valid = json.loads(self.template_path.read_text(encoding="utf-8-sig"))

    def test_valid_dummy_passes(self) -> None:
        report = validate_spec(self.template_path, self.schema_path)
        self.assertTrue(report.passed, "\n".join(report.errors))

    def test_invalid_dummy_detects_required_failures(self) -> None:
        invalid = copy.deepcopy(self.valid)
        invalid["scenes"][1]["start_sec"] = 3.5
        invalid["scenes"][1]["source"] = {
            "type": "original_image",
            "asset_path": "SYSTEM_v3/short_form/tests/DOES_NOT_EXIST.png",
            "mp4_range": None,
            "generation_brief": None,
            "component_assets": [],
        }
        invalid["scenes"][1]["captions"][0]["style"]["position_box"] = {
            "x": 0.78, "y": 0.58, "width": 0.20, "height": 0.12,
        }
        with tempfile.TemporaryDirectory(prefix="whyloom_gate1_") as temp_dir:
            invalid_path = Path(temp_dir) / "invalid_dummy_spec.json"
            invalid_path.write_text(json.dumps(invalid, indent=2), encoding="utf-8")
            report = validate_spec(invalid_path, self.schema_path)
        self.assertFalse(report.passed)
        joined = "\n".join(report.errors)
        self.assertIn("timeline gap", joined)
        self.assertIn("referenced local asset does not exist", joined)
        self.assertIn("caption position is outside caption_safe_box", joined)


if __name__ == "__main__":
    unittest.main(verbosity=2)
