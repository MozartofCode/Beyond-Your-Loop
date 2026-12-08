#!/usr/bin/env python3
"""Build the script-free directory edition in directory/beyond-your-loop/.

Anthropic's plugin directory accepts only Markdown, text, JSON, YAML and images from organizations that aren't
Verified. This copies the plugin's skills as Markdown only, rewrites the few steps that call bundled scripts so
Claude does that work itself, and adds the manifest, icon, README and license.

    python tools/build_directory.py           # (re)build the folder
    python tools/build_directory.py --check   # exit 1 if the folder is out of date or breaks a directory rule

Submit the directory/beyond-your-loop folder at claude.ai/directory/manage.
"""
import filecmp
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "directory" / "beyond-your-loop"
SRC = ROOT / "shared" / "directory"
ALLOWED = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
FORBIDDEN = [
    (re.compile(r"scripts/"), "mentions a scripts/ folder"),
    (re.compile(r"\.py\b"), "names a Python file"),
    (re.compile(r"\bpython3?\b", re.I), "names an interpreter"),
    (re.compile(r"```(?:bash|sh|shell|zsh|python|py)\b"), "has a shell or code block"),
    (re.compile(r"\$\{?[A-Z_]{3,}"), "has an environment variable"),
    (re.compile(r"(?<!`)@\w"), "has a bare @"),
    (re.compile(r"\bpip install|\bnpm i|\bbrew install|\bcurl\b"), "has an install or download command"),
]

SYNC_COMMENT = re.compile(r"\A<!-- Synced copy[^\n]*-->\n")

# (file relative to skills/, pattern, replacement). Each pattern must match exactly once.
EDITS = [
    ("taste-map/SKILL.md",
     r"comes from a script in\n`scripts/`\.",
     "comes from code you run on\ntheir files."),
    ("taste-map/SKILL.md",
     r"   - \*\*Export:\*\*.*?(?=3\. \*\*Write the profile\*\*)",
     "   - **Export:** needs code execution (Claude apps: Settings → Capabilities → **Create and edit files**). If it's\n"
     "     off, say so with that path and offer the typed way meanwhile. Otherwise follow `export-formats.md`: open\n"
     "     only the history and library files, drop private fields as you read, and print only the summary. Say in\n"
     "     one line what was left out (podcasts, short plays) and that private fields like IP address were dropped.\n"
     "     **Never open or print raw history rows** or other export files. Nothing readable: explain it in one or two\n"
     "     plain sentences, give the fix, and offer the typed way.\n"
     "   - **Genres and eras** (exports have none): label the top artists and compute the shares as\n"
     "     `export-formats.md` says, searching for any you're unsure of and leaving out ones you can't place. Never\n"
     "     infer genres from song or album titles.\n"),
    ("taste-map/SKILL.md",
     r"4\. \*\*Passport\.\*\*.*?(?=5\. \*\*Next\.\*\*)",
     "4. **Passport.** Write `music-passport.md` from the schema's defaults with favorites, dislikes, `taste_summary`,\n"
     "   `gaps`, `adventurousness` and `default_distance`. Give them the whole file and tell them once how to keep it.\n"
     "   Taste only: no usernames, emails, locations or raw history.\n"),
    ("taste-map/references/profile-template.md", r"with script numbers where available", "with computed numbers where available"),
    ("taste-map/references/profile-template.md", r"From genre_shares or", "From the computed genre shares or"),
    ("taste-map/references/profile-template.md", r"\| Script value \|", "| Computed value |"),
    ("bridge/SKILL.md",
     r"Use `scripts/passport\.py apply` if\n\s*you can run code, else edit by hand\.",
     "Edit it following the\n     schema."),
    ("weekly-dig/references/dig-cycle.md",
     r"Example `changes\.json` for `scripts/passport\.py apply`:\n\n```json\n.*?\n```\n\n",
     ""),
]
PASSPORT_EDITS = [
    (r"\*\*With code execution\*\* \(preferred\).*?\*\*Without code execution:\*\* edit the yaml by hand \(",
     "Edit the yaml directly and save it with your file tools when you can. Use "),
    (r"` #`\), set `updated`", "` #`; set `updated`"),
    (r"kept by the script when `recommended` grows past 150",
     "when `recommended` grows past 150 entries, move the oldest entries' artists here"),
]
EVERY_SKILL_EDITS = [
    (r" \(paths (?:are )?relative to this skill's folder; `\$\{CLAUDE_SKILL_DIR\}` in\s+Claude\s+Code\)",
     " (paths relative to this skill's folder)"),
]


def sub_once(text, pattern, repl, where):
    new, n = re.subn(pattern, lambda _m: repl, text, flags=re.S)
    if n != 1:
        sys.exit(f"build_directory: expected one match in {where} for {pattern[:60]!r}, found {n}. Update EDITS.")
    return new


def build(dest):
    if dest.exists():
        shutil.rmtree(dest)
    (dest / ".claude-plugin").mkdir(parents=True)

    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["icon"] = ".claude-plugin/icon.png"
    (dest / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
                                                         encoding="utf-8")
    shutil.copyfile(ROOT / "assets" / "icon.png", dest / ".claude-plugin" / "icon.png")
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
    shutil.copyfile(SRC / "README.md", dest / "README.md")

    edits = {}
    for rel, pat, repl in EDITS:
        edits.setdefault(rel, []).append((pat, repl))

    for md in sorted((ROOT / "skills").rglob("*.md")):
        rel = md.relative_to(ROOT / "skills").as_posix()
        if "/scripts/" in f"/{rel}":
            continue
        text = SYNC_COMMENT.sub("", md.read_text(encoding="utf-8"))
        if rel == "taste-map/references/export-formats.md":
            text = (SRC / "export-formats.md").read_text(encoding="utf-8")
        if rel.endswith("references/passport-schema.md"):
            for pat, repl in PASSPORT_EDITS:
                text = sub_once(text, pat, repl, rel)
        if rel.endswith("/SKILL.md"):
            for pat, repl in EVERY_SKILL_EDITS:
                text = sub_once(text, pat, repl, rel)
        for pat, repl in edits.get(rel, []):
            text = sub_once(text, pat, repl, rel)
        out = dest / "skills" / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")


def problems(dest):
    found, text_bytes = [], 0
    for f in sorted(p for p in dest.rglob("*") if p.is_file()):
        rel = f.relative_to(dest).as_posix()
        ext = f.suffix.lower()
        if f.name != "LICENSE" and ext not in ALLOWED:
            found.append(f"{rel}: file type not accepted")
            continue
        if ext in IMAGES:
            continue
        data = f.read_bytes()
        text_bytes += len(data)
        if data.startswith(b"#!") or b"\0" in data:
            found.append(f"{rel}: starts with #! or has NUL bytes")
        text = data.decode("utf-8")
        for pat, why in FORBIDDEN:
            m = pat.search(text)
            if m:
                line = text[: m.start()].count("\n") + 1
                found.append(f"{rel}:{line}: {why}")
    if text_bytes > 500 * 1024:
        found.append(f"text files total {text_bytes} bytes (limit 500 KiB)")
    return found


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return False
    _, mismatch, errors = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    return not mismatch and not errors and all(same_tree(a / d, b / d) for d in cmp.common_dirs)


def main():
    check = "--check" in sys.argv[1:]
    if check:
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / "beyond-your-loop"
            build(fresh)
            issues = problems(fresh)
            if not OUT.exists() or not same_tree(fresh, OUT):
                issues.append("directory/beyond-your-loop is out of date: run python tools/build_directory.py")
    else:
        build(OUT)
        issues = problems(OUT)
    for i in issues:
        print("✗", i)
    if issues:
        sys.exit(1)
    print("Directory edition " + ("is up to date" if check else f"built in {OUT.relative_to(ROOT)}") +
          " and passes the directory file rules.")


if __name__ == "__main__":
    main()
