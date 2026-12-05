#!/usr/bin/env python3
"""List what a Spotify export contains: file names, row counts, field names and
value TYPES only. It never prints values, so the output is safe to share.

  python inspect_export.py PATH [PATH ...] [--all]

By default only listening-history and library files are opened. --all also
lists the names (not contents) of every other file in the export.
"""

import argparse
import collections
import json
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_export import HISTORY_NAME, LIBRARY_NAME, load_json  # noqa: E402


def _type(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        return "float"
    if isinstance(v, str):
        return "str"
    if isinstance(v, list):
        return "list"
    return "object"


def describe(name, raw):
    try:
        data = load_json(raw)
    except ValueError:
        return {"file": name, "error": "empty or not valid JSON"}
    info = {"file": name, "bytes": len(raw), "top_level": _type(data)}
    rows = data if isinstance(data, list) else None
    if isinstance(data, dict):
        info["keys"] = {k: _type(v) + ("[%d]" % len(v) if isinstance(v, list) else "") for k, v in data.items()}
        rows = next((v for v in data.values() if isinstance(v, list) and v and isinstance(v[0], dict)), None)
    if rows is not None:
        info["rows"] = len(rows)
        fields = collections.OrderedDict()
        for r in rows:
            if not isinstance(r, dict):
                continue
            for k, v in r.items():
                fields.setdefault(k, collections.Counter())[_type(v)] += 1
        info["fields"] = {k: dict(c) for k, c in fields.items()}
    return info


def entries(path, show_all):
    def wanted(n):
        base = n.replace("\\", "/").split("/")[-1]
        return bool(HISTORY_NAME.search(base) or LIBRARY_NAME.search("/" + base))

    if os.path.isdir(path):
        for d, _s, files in os.walk(path):
            for f in sorted(files):
                full = os.path.join(d, f)
                rel = os.path.relpath(full, path)
                if f.lower().endswith(".zip"):
                    yield from entries(full, show_all)
                elif wanted(rel):
                    with open(full, "rb") as fh:
                        yield rel, fh.read()
                elif show_all:
                    yield rel, None
    elif path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as zf:
            for i in zf.infolist():
                if i.is_dir():
                    continue
                if wanted(i.filename):
                    yield i.filename, zf.read(i.filename)
                elif show_all:
                    yield i.filename, None
    elif os.path.isfile(path):
        with open(path, "rb") as fh:
            yield os.path.basename(path), fh.read()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--all", action="store_true", help="also list other file names (contents are never read)")
    args = ap.parse_args(argv)
    out = {"history_and_library_files": [], "other_files": []}
    for p in args.paths:
        try:
            for name, raw in entries(p, args.all):
                if raw is None:
                    out["other_files"].append(name)
                else:
                    out["history_and_library_files"].append(describe(name, raw))
        except (zipfile.BadZipFile, OSError) as exc:
            out.setdefault("problems", []).append("%s: %s" % (os.path.basename(p), exc.__class__.__name__))
    if not args.all:
        del out["other_files"]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0 if out["history_and_library_files"] else 3


if __name__ == "__main__":
    sys.exit(main())
