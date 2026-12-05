"""Checks that the repository stays installable as a Claude plugin."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_NAME = "beyond-your-loop"


class RepoLayoutTest(unittest.TestCase):
    def load(self, rel):
        with open(ROOT / rel, encoding="utf-8") as fh:
            return json.load(fh)

    def test_plugin_manifest(self):
        manifest = self.load(".claude-plugin/plugin.json")
        self.assertEqual(manifest["name"], PLUGIN_NAME)
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(manifest["license"], "MIT")
        self.assertNotIn("spotify", manifest["name"].lower())

    def test_marketplace_points_at_repo_root(self):
        market = self.load(".claude-plugin/marketplace.json")
        self.assertEqual(len(market["plugins"]), 1)
        entry = market["plugins"][0]
        self.assertEqual(entry["name"], PLUGIN_NAME)
        self.assertEqual(entry["source"], "./")

    def test_only_manifests_inside_claude_plugin_dir(self):
        names = sorted(p.name for p in (ROOT / ".claude-plugin").iterdir())
        self.assertEqual(names, ["marketplace.json", "plugin.json"])

    def test_no_top_level_bin(self):
        # A top-level bin/ blocks installation on claude.ai.
        self.assertFalse((ROOT / "bin").exists())

    def test_license_and_readme(self):
        self.assertTrue((ROOT / "LICENSE").is_file())
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(len(readme.split()), 40)
        self.assertIn("not affiliated", readme.lower())


if __name__ == "__main__":
    unittest.main()
