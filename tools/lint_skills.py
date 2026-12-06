#!/usr/bin/env python3
"""Check every skill against claude.ai upload rules and this repo's conventions.

  python tools/lint_skills.py

Checks per skills/<name>/SKILL.md:
  - frontmatter exists and uses only keys claude.ai accepts on upload
  - name: lowercase letters, digits and hyphens, at most 64 characters, equals the folder name
  - description: 40 to 199 characters (claude.ai's documented limit is 200)
  - license is MIT; metadata values are strings; metadata.version matches plugin.json
  - SKILL.md is under 500 lines
  - every references/... or scripts/... path mentioned in SKILL.md exists

Also checks the frontmatter of every evals/*/prompt.md and evals/*/graders/*.md for values strict YAML rejects.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
from passport import PassportError, yaml_load  # noqa: E402

ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "compatibility", "metadata"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PATH_RE = re.compile(r"\b((?:references|scripts|assets)/[A-Za-z0-9_.\-/]+\.[a-z]+)")
MAX_DESCRIPTION = 199
MAX_LINES = 500


def frontmatter(text):
    if not text.startswith("---\n"):
        return None, "SKILL.md must start with a --- frontmatter block."
    end = text.find("\n---", 4)
    if end == -1:
        return None, "Frontmatter is not closed with ---."
    try:
        data = yaml_load(text[4:end])
    except PassportError as exc:
        return None, "Frontmatter could not be read: %s" % exc
    if not isinstance(data, dict):
        return None, "Frontmatter must be key: value pairs."
    return data, None


def strict_yaml_problems(block):
    """Catch values a strict YAML parser rejects but our lenient reader accepts."""
    problems = []
    for line in block.splitlines():
        m = re.match(r"^\s*([\w-]+):\s+(.*)$", line)
        if not m or not m.group(2):
            continue
        key, value = m.group(1), m.group(2).rstrip()
        if value[0] in "\"'":
            close = value.find(value[0], 1)
            while value[0] == "'" and close != -1 and value[close + 1:close + 2] == "'":
                close = value.find("'", close + 2)
            rest = value[close + 1:].strip() if close != -1 else ""
            if close == -1 or (rest and not rest.startswith("#")):
                problems.append("the value of '%s' starts with a quote but has text after the closing quote; quote the whole value" % key)
        elif value[0] not in "[{" and (": " in value or " #" in value):
            problems.append("quote the value of '%s': it contains ': ' or ' #', which strict YAML parsers reject" % key)
    return problems


def lint_evals(root):
    problems = []
    files = sorted((root / "evals").glob("*/prompt.md")) + sorted((root / "evals").glob("*/graders/*.md"))
    for f in files:
        text = f.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            continue
        end = text.find("\n---", 4)
        for p in strict_yaml_problems(text[4:end]):
            problems.append("%s: %s" % (f.relative_to(root), p))
        if re.search(r"^(pattern|input_match):.*\(\?[a-z]+\)", text[4:end], re.M):
            problems.append("%s: inline regex flags like (?s) or (?i) don't work in the JavaScript eval runner; "
                            "use [\\s\\S] or flags: i" % f.relative_to(root))
    return problems


def lint_skill(skill_dir, plugin_version):
    problems = []
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return ["missing SKILL.md"]
    text = md.read_text(encoding="utf-8")
    fm, err = frontmatter(text)
    if err:
        return [err]
    end = text.find("\n---", 4)
    problems.extend(strict_yaml_problems(text[4:end]))
    extra = set(fm) - ALLOWED_KEYS
    if extra:
        problems.append("frontmatter keys not accepted by claude.ai upload: %s" % ", ".join(sorted(extra)))
    name = fm.get("name")
    if not isinstance(name, str) or not NAME_RE.match(name) or len(name) > 64:
        problems.append("name must be lowercase-with-hyphens, at most 64 characters")
    elif name != skill_dir.name:
        problems.append("name '%s' must equal the folder name '%s'" % (name, skill_dir.name))
    desc = fm.get("description")
    if not isinstance(desc, str):
        problems.append("description is required")
    elif not 40 <= len(desc) <= MAX_DESCRIPTION:
        problems.append("description is %d characters; keep it between 40 and %d" % (len(desc), MAX_DESCRIPTION))
    if fm.get("license") != "MIT":
        problems.append("license must be MIT")
    meta = fm.get("metadata") or {}
    if not isinstance(meta, dict) or not all(isinstance(v, str) for v in meta.values()):
        problems.append("metadata must be a map of quoted strings")
    elif meta.get("version") != plugin_version:
        problems.append("metadata.version '%s' must match plugin.json version '%s'" % (meta.get("version"), plugin_version))
    lines = text.count("\n") + 1
    if lines >= MAX_LINES:
        problems.append("SKILL.md has %d lines; keep it under %d and move detail to references/" % (lines, MAX_LINES))
    for rel in sorted(set(PATH_RE.findall(text))):
        if not (skill_dir / rel).exists():
            problems.append("mentions %s but that file is missing" % rel)
    return problems


def main(root=ROOT):
    plugin = json.loads((root / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    skills = sorted(p for p in (root / "skills").iterdir() if p.is_dir())
    failed = 0
    descriptions = {}
    for skill in skills:
        problems = lint_skill(skill, plugin["version"])
        if problems:
            failed += 1
            print("✗ %s" % skill.name)
            for p in problems:
                print("    - " + p)
        else:
            fm, _ = frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
            descriptions[skill.name] = fm["description"]
            print("✓ %s (%d-char description)" % (skill.name, len(fm["description"])))
    eval_problems = lint_evals(root) if (root / "evals").is_dir() else []
    for p in eval_problems:
        print("✗ " + p)
    if failed or eval_problems:
        if failed:
            print("%d skill(s) need fixing." % failed)
        if eval_problems:
            print("%d eval frontmatter problem(s)." % len(eval_problems))
        return 1
    print("All %d skills pass. Eval frontmatter OK." % len(skills))
    return 0


if __name__ == "__main__":
    sys.exit(main())
