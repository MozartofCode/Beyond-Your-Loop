#!/usr/bin/env python3
"""Build upload-ready ZIPs into dist/.

  python tools/build_zips.py

Creates:
  dist/<skill>.zip               one per skill, with <skill>/SKILL.md at the top level
                                 (claude.ai → Customize → Skills → Upload skill; code execution on)
  dist/beyond-your-loop-plugin.zip   the whole plugin (claude.ai → Customize → Plugins → Upload plugin)

Refuses to build if shared files are out of sync or a skill fails the lint.
Timestamps are fixed so the same source gives the same bytes.
"""

import contextlib
import io
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import lint_skills  # noqa: E402
import sync_shared  # noqa: E402

EXCLUDE_PARTS = {"__pycache__", ".DS_Store", ".pytest_cache"}
FIXED_TIME = (2026, 1, 1, 0, 0, 0)
PLUGIN_FILES = [".claude-plugin/plugin.json", "assets/icon.png", "README.md", "LICENSE", "PRIVACY.md"]


def _files(folder):
    for p in sorted(folder.rglob("*")):
        if p.is_file() and not (set(p.parts) & EXCLUDE_PARTS) and not p.name.endswith(".pyc"):
            yield p


def _write(zf, path, arcname):
    info = zipfile.ZipInfo(arcname, date_time=FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o755 if path.suffix == ".py" else 0o644) << 16
    zf.writestr(info, path.read_bytes())


def build(root=ROOT, out=None):
    out = out or root / "dist"
    out.mkdir(parents=True, exist_ok=True)
    built = []
    skills = sorted(p for p in (root / "skills").iterdir() if p.is_dir())
    for skill in skills:
        target = out / ("%s.zip" % skill.name)
        with zipfile.ZipFile(target, "w") as zf:
            for f in _files(skill):
                _write(zf, f, "%s/%s" % (skill.name, f.relative_to(skill).as_posix()))
        built.append(target)
    plugin = out / "beyond-your-loop-plugin.zip"
    with zipfile.ZipFile(plugin, "w") as zf:
        for rel in PLUGIN_FILES:
            if (root / rel).is_file():
                _write(zf, root / rel, rel)
        for skill in skills:
            for f in _files(skill):
                _write(zf, f, f.relative_to(root).as_posix())
    built.append(plugin)
    return built


def main():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        sync_code = sync_shared.main(["--check"])
        lint_code = lint_skills.main()
    if sync_code or lint_code:
        print(buf.getvalue())
        print("Not building: fix the problems above first.")
        return 1
    for path in build():
        print("built %s (%.1f KB)" % (path.relative_to(ROOT), path.stat().st_size / 1024.0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
