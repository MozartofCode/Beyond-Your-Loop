#!/usr/bin/env python3
"""Copy shared files into every skill folder, so each skill works on its own.

  python tools/sync_shared.py          # write the copies
  python tools/sync_shared.py --check  # exit 1 if any copy is missing or different

Each copy starts with a short banner saying where the original lives.
Skills whose folder does not exist yet are skipped.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def banner(src_name, dest):
    note = "Synced copy of shared/%s. Edit the original, then run: python tools/sync_shared.py" % src_name
    if dest.endswith(".py"):
        return "# " + note + "\n"
    return "<!-- " + note + " -->\n\n"


def expected_copies(root=ROOT):
    manifest = json.loads((root / "shared" / "sync-manifest.json").read_text(encoding="utf-8"))
    out = []
    for src_name, spec in manifest["files"].items():
        src = root / "shared" / src_name
        text = src.read_text(encoding="utf-8")
        for skill in spec["skills"]:
            skill_dir = root / "skills" / skill
            if not skill_dir.is_dir():
                continue
            dest = skill_dir / spec["dest"]
            if text.startswith("#!"):
                first, rest = text.split("\n", 1)
                content = first + "\n" + banner(src_name, spec["dest"]) + rest
            else:
                content = banner(src_name, spec["dest"]) + text
            out.append((dest, content))
    return out


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="report drift without writing")
    args = ap.parse_args(argv)
    drift = []
    for dest, content in expected_copies(root):
        current = dest.read_text(encoding="utf-8") if dest.exists() else None
        if current == content:
            continue
        rel = dest.relative_to(root)
        if args.check:
            drift.append(str(rel))
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            print("synced %s" % rel)
    if args.check:
        if drift:
            print("Out of sync (run python tools/sync_shared.py):")
            for d in drift:
                print("  " + d)
            return 1
        print("All shared copies are in sync.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
