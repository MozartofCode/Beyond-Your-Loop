import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_zips  # noqa: E402
import lint_skills  # noqa: E402
import sync_shared  # noqa: E402


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = fn(*a, **kw)
    return code, buf.getvalue()


class SyncTest(unittest.TestCase):
    def test_repo_is_in_sync(self):
        code, out = quiet(sync_shared.main, ["--check"])
        self.assertEqual(code, 0, out)

    def test_detects_and_fixes_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "shared").mkdir()
            (root / "skills" / "demo").mkdir(parents=True)
            (root / "shared" / "rules.md").write_text("# Rules\n", encoding="utf-8")
            (root / "shared" / "tool.py").write_text("#!/usr/bin/env python3\nprint(1)\n", encoding="utf-8")
            (root / "shared" / "sync-manifest.json").write_text(json.dumps({"files": {
                "rules.md": {"dest": "references/rules.md", "skills": ["demo", "not-built-yet"]},
                "tool.py": {"dest": "scripts/tool.py", "skills": ["demo"]},
            }}), encoding="utf-8")
            code, out = quiet(sync_shared.main, ["--check"], root=root)
            self.assertEqual(code, 1)
            self.assertIn("references/rules.md", out)
            code, _ = quiet(sync_shared.main, [], root=root)
            self.assertEqual(code, 0)
            code, _ = quiet(sync_shared.main, ["--check"], root=root)
            self.assertEqual(code, 0)
            copy = (root / "skills/demo/scripts/tool.py").read_text(encoding="utf-8")
            self.assertTrue(copy.startswith("#!/usr/bin/env python3\n# Synced copy"))
            (root / "skills/demo/references/rules.md").write_text("edited", encoding="utf-8")
            code, _ = quiet(sync_shared.main, ["--check"], root=root)
            self.assertEqual(code, 1)


class LintTest(unittest.TestCase):
    def test_repo_skills_pass(self):
        code, out = quiet(lint_skills.main)
        self.assertEqual(code, 0, out)

    def make_skill(self, root, frontmatter, body="Body\n"):
        d = root / "skills" / "demo"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\n" + frontmatter + "---\n\n" + body, encoding="utf-8")
        return d

    def test_catches_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self.make_skill(Path(tmp), (
                "name: Demo_Skill\n"
                "description: short\n"
                "version: 1.0\n"
                "metadata:\n  version: \"0.0.1\"\n"
            ), body="See references/missing.md\n" + "x\n" * 600)
            problems = " | ".join(lint_skills.lint_skill(d, "1.0.0"))
            for needle in ("not accepted", "lowercase", "description is 5", "license", "must match",
                           "under 500", "references/missing.md"):
                self.assertIn(needle, problems)

    def test_good_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self.make_skill(Path(tmp), (
                "name: demo\n"
                "description: A demo skill that does one thing well. Use when testing the linter.\n"
                "license: MIT\n"
                "metadata:\n  version: \"1.0.0\"\n"
            ))
            self.assertEqual(lint_skills.lint_skill(d, "1.0.0"), [])

    def test_unquoted_colon_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self.make_skill(Path(tmp), (
                "name: demo\n"
                "description: A tour of a genre: origins, artists and tracks. Use when asked about genres.\n"
                "license: MIT\n"
                "metadata:\n  version: \"1.0.0\"\n"
            ))
            self.assertTrue(any("quote the value" in p for p in lint_skills.lint_skill(d, "1.0.0")))

    def test_description_over_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = self.make_skill(Path(tmp), (
                "name: demo\n"
                "description: " + "x" * 200 + "\n"
                "license: MIT\n"
                "metadata:\n  version: \"1.0.0\"\n"
            ))
            self.assertTrue(any("200 characters" in p for p in lint_skills.lint_skill(d, "1.0.0")))

    def test_lint_flags_text_after_closing_quote(self):
        bad = lint_skills.strict_yaml_problems("description: 'I hated all of these' feedback")
        self.assertTrue(any("closing quote" in p for p in bad))
        good = "description: \"'I hated all of these' feedback\"\nother: 'it''s fine'\nplain: hello"
        self.assertEqual(lint_skills.strict_yaml_problems(good), [])


class BuildZipsTest(unittest.TestCase):
    def test_zip_layout(self):
        import zipfile
        with tempfile.TemporaryDirectory() as tmp:
            built = build_zips.build(out=Path(tmp))
            names = {p.name for p in built}
            skills = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
            self.assertEqual(names, {"%s.zip" % s for s in skills} | {"beyond-your-loop-plugin.zip"})
            for s in skills:
                with zipfile.ZipFile(Path(tmp) / ("%s.zip" % s)) as zf:
                    members = zf.namelist()
                    self.assertIn("%s/SKILL.md" % s, members)
                    self.assertTrue(all(m.startswith(s + "/") for m in members))
                    self.assertIn("%s/references/passport-schema.md" % s, members)
                    self.assertIn("%s/scripts/passport.py" % s, members)
                    self.assertFalse(any("__pycache__" in m for m in members))
            with zipfile.ZipFile(Path(tmp) / "beyond-your-loop-plugin.zip") as zf:
                members = zf.namelist()
                self.assertIn(".claude-plugin/plugin.json", members)
                self.assertIn("skills/bridge/SKILL.md", members)
                self.assertFalse(any(m.startswith(("tests/", "evals/", "bin/")) for m in members))

    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            first = [p.read_bytes() for p in build_zips.build(out=Path(a))]
            second = [p.read_bytes() for p in build_zips.build(out=Path(b))]
            self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
