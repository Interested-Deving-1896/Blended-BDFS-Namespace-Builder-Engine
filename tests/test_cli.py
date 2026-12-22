import json
import unittest
from pathlib import Path

from bdfs_blend.cli import build_plan, validate_manifest

EXAMPLE = Path(__file__).parents[1] / "config" / "blend.example.json"


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_manifest_is_valid(self):
        self.assertEqual(validate_manifest(self.manifest), [])

    def test_rejects_wrong_foundation(self):
        self.manifest["foundation"]["repository"] = "someone/else"
        self.assertTrue(any("foundation.repository" in e for e in validate_manifest(self.manifest)))

    def test_rejects_unknown_capability(self):
        self.manifest["capabilities"].append("BDFS-Blend-Magic")
        self.assertTrue(any("unsupported capability" in e for e in validate_manifest(self.manifest)))

    def test_rejects_privileged_execution(self):
        self.manifest["execution"]["privileged"] = True
        self.assertTrue(any("privileged" in e for e in validate_manifest(self.manifest)))

    def test_rejects_non_plan_execution(self):
        self.manifest["execution"]["mode"] = "isolated-build"
        self.assertTrue(any("only plan-only" in e for e in validate_manifest(self.manifest)))

    def test_plan_has_no_side_effects(self):
        plan = build_plan(self.manifest)
        self.assertFalse(plan["side_effects"])
        self.assertFalse(plan["build_executed"])
        self.assertFalse(plan["ota_published"])
        self.assertEqual(len(plan["steps"]), 4)


if __name__ == "__main__":
    unittest.main()
