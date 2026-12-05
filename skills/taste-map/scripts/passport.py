#!/usr/bin/env python3
# Synced copy of shared/passport.py. Edit the original, then run: python tools/sync_shared.py
"""Music Passport tool for Beyond Your Loop.

The Music Passport is one small Markdown file: a friendly header for people,
then a single fenced ```yaml block that holds the data. This script creates,
validates, updates and re-renders it. Standard library only (Python 3.9+).

Usage:
  python passport.py new [--out FILE]
  python passport.py validate FILE
  python passport.py show FILE                     # data as JSON
  python passport.py apply FILE CHANGES.json [--out FILE]
  python passport.py render FILE [--out FILE]

CHANGES.json may contain any of:
  {"set":    {"adventurousness": 3, "listener.spotify.premium": "yes"},
   "add":    {"favorites.artists": ["Khruangbin"],
              "recommended": [{"track": "Khruangbin – Maria También", ...}]},
   "remove": {"dislikes.genres": ["hyperpop"]}}
"add" is an upsert: list items that already exist (same text, or same key
field for records, such as "track" in recommended) are merged, not duplicated.
"""

import argparse
import copy
import datetime as _dt
import json
import re
import sys

SCHEMA_VERSION = 1
RECOMMENDED_CAP = 150

DISTANCES = ("near", "mid", "far")
REACTIONS = ("loved", "liked", "meh", "disliked", "unheard")
DIG_REACTIONS = ("loved", "liked", "mixed", "meh", "disliked", "unheard")
GENRE_VERDICTS = ("loved", "liked", "mixed", "not_for_me")
TRISTATE = ("yes", "no", "unknown")

# Key field that identifies a record inside each list of records.
RECORD_KEYS = {
    "recommended": "track",
    "digs": "album",
    "explored_genres": "genre",
    "gaps": "area",
}

TOP_LEVEL_ORDER = [
    "passport_version", "updated", "listener", "adventurousness",
    "default_distance", "favorites", "dislikes", "taste_summary",
    "listening_habits", "gaps", "explored_genres", "recommended", "digs",
    "current_dig", "heard_artists",
]


class PassportError(Exception):
    """A Passport could not be read or written."""


def today():
    return _dt.date.today().isoformat()


def default_passport():
    return {
        "passport_version": SCHEMA_VERSION,
        "updated": today(),
        "listener": {
            "nickname": "",
            "languages_ok": [],
            "spotify": {"connected": "unknown", "premium": "unknown"},
        },
        "adventurousness": 2,
        "default_distance": "near",
        "favorites": {"artists": [], "tracks": [], "genres": []},
        "dislikes": {"artists": [], "genres": [], "traits": []},
        "taste_summary": "",
        "listening_habits": {},
        "gaps": [],
        "explored_genres": [],
        "recommended": [],
        "digs": [],
        "current_dig": None,
        "heard_artists": [],
    }


# ─────────────────────────────────────────────────────────────────────────────
# YAML subset: parser
# Supports block mappings, block lists, scalars, quoted strings, comments and
# flow collections ([a, b], {k: v}). That is everything the Passport uses.
# ─────────────────────────────────────────────────────────────────────────────

_INT_RE = re.compile(r"^[-+]?\d+$")
_FLOAT_RE = re.compile(r"^[-+]?(\d+\.\d*|\.\d+|\d+(\.\d*)?[eE][-+]?\d+)$")
_KEY_RE = re.compile(
    r"""^(?P<key>"(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^\s"'\[\]{}#,&*!|>%@`-][^:#]*?|-[^\s:#][^:#]*?)\s*:(?:\s+|$)(?P<rest>.*)$"""
)


def _strip_comment(line):
    """Remove a trailing # comment that is outside quotes."""
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\" and quote == '"':
                i += 2
                continue
            if ch == quote:
                if quote == "'" and i + 1 < len(line) and line[i + 1] == "'":
                    i += 2
                    continue
                quote = None
        elif ch in ("'", '"'):
            # Quotes only open a string at the start of a value token.
            prev = line[:i].rstrip()
            if not prev or prev[-1] in ":-[{,":
                quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            return line[:i].rstrip()
        i += 1
    return line.rstrip()


def _unquote(token):
    if token.startswith('"'):
        try:
            return json.loads(token)
        except ValueError:
            raise PassportError("Bad double-quoted string: %s" % token)
    if token.startswith("'"):
        return token[1:-1].replace("''", "'")
    return token


def _scalar(token):
    t = token.strip()
    if t == "" or t in ("~", "null", "Null", "NULL"):
        return None
    if t in ("true", "True", "TRUE"):
        return True
    if t in ("false", "False", "FALSE"):
        return False
    if t[0] in "\"'":
        return _unquote(t)
    if _INT_RE.match(t):
        return int(t)
    if _FLOAT_RE.match(t):
        return float(t)
    if t[0] in "|>":
        raise PassportError("Multi-line YAML strings (| or >) are not supported. Put the text on one line in quotes.")
    return t


class _Flow:
    """Parser for one flow collection such as [a, "b c", {k: v}]."""

    def __init__(self, text):
        self.s = text
        self.i = 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t":
            self.i += 1

    def parse(self):
        self.ws()
        value = self.value()
        self.ws()
        if self.i != len(self.s):
            raise PassportError("Unexpected text after %r" % self.s[: self.i])
        return value

    def value(self):
        self.ws()
        if self.i >= len(self.s):
            raise PassportError("Unfinished list or map: %s" % self.s)
        ch = self.s[self.i]
        if ch == "[":
            return self.seq()
        if ch == "{":
            return self.mapping()
        if ch in "\"'":
            return _unquote(self.quoted())
        start = self.i
        while self.i < len(self.s) and self.s[self.i] not in ",]}":
            if self.s[self.i] == ":" and self.i + 1 < len(self.s) and self.s[self.i + 1] in " \t":
                break
            self.i += 1
        return _scalar(self.s[start:self.i])

    def quoted(self):
        q = self.s[self.i]
        start = self.i
        self.i += 1
        while self.i < len(self.s):
            ch = self.s[self.i]
            if q == '"' and ch == "\\":
                self.i += 2
                continue
            if ch == q:
                if q == "'" and self.i + 1 < len(self.s) and self.s[self.i + 1] == "'":
                    self.i += 2
                    continue
                self.i += 1
                return self.s[start:self.i]
            self.i += 1
        raise PassportError("Unclosed quote in: %s" % self.s)

    def seq(self):
        self.i += 1
        out = []
        self.ws()
        if self.i < len(self.s) and self.s[self.i] == "]":
            self.i += 1
            return out
        while True:
            out.append(self.value())
            self.ws()
            if self.i >= len(self.s):
                raise PassportError("Unclosed [ in: %s" % self.s)
            ch = self.s[self.i]
            self.i += 1
            if ch == "]":
                return out
            if ch != ",":
                raise PassportError("Expected , or ] in: %s" % self.s)
            self.ws()
            if self.i < len(self.s) and self.s[self.i] == "]":
                self.i += 1
                return out

    def mapping(self):
        self.i += 1
        out = {}
        self.ws()
        if self.i < len(self.s) and self.s[self.i] == "}":
            self.i += 1
            return out
        while True:
            self.ws()
            key = self.value()
            self.ws()
            if self.i >= len(self.s) or self.s[self.i] != ":":
                raise PassportError("Expected : in map: %s" % self.s)
            self.i += 1
            out[str(key)] = self.value()
            self.ws()
            if self.i >= len(self.s):
                raise PassportError("Unclosed { in: %s" % self.s)
            ch = self.s[self.i]
            self.i += 1
            if ch == "}":
                return out
            if ch != ",":
                raise PassportError("Expected , or } in: %s" % self.s)


def _inline(text):
    t = text.strip()
    if t.startswith("[") or t.startswith("{"):
        return _Flow(t).parse()
    return _scalar(t)


def _is_item(text):
    return text == "-" or text.startswith("- ")


def yaml_load(text):
    """Parse the YAML subset used by the Passport. Returns Python objects."""
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise PassportError("Line %d: use spaces, not tabs, for indentation." % n)
        stripped = _strip_comment(raw)
        if not stripped.strip() or stripped.strip() in ("---", "..."):
            continue
        indent = len(stripped) - len(stripped.lstrip(" "))
        lines.append([indent, stripped.strip(), n])
    if not lines:
        return None
    value, i = _block(lines, 0, lines[0][0])
    if i != len(lines):
        raise PassportError("Line %d: unexpected indentation." % lines[i][2])
    return value


def _block(lines, i, indent):
    if _is_item(lines[i][1]):
        return _list(lines, i, indent)
    if _KEY_RE.match(lines[i][1]):
        return _mapping(lines, i, indent)
    if len(lines) - i == 1 or lines[i + 1][0] <= indent:
        return _inline(lines[i][1]), i + 1
    raise PassportError("Line %d: could not understand this line." % lines[i][2])


def _mapping(lines, i, indent):
    out = {}
    while i < len(lines) and lines[i][0] == indent and not _is_item(lines[i][1]):
        ind, text, n = lines[i]
        m = _KEY_RE.match(text)
        if not m:
            raise PassportError("Line %d: expected 'key: value'." % n)
        key = m.group("key").strip()
        if key[0] in "\"'":
            key = _unquote(key)
        rest = m.group("rest").strip()
        i += 1
        if rest:
            out[key] = _inline(rest)
        elif i < len(lines) and lines[i][0] > indent:
            out[key], i = _block(lines, i, lines[i][0])
        elif i < len(lines) and lines[i][0] == indent and _is_item(lines[i][1]):
            out[key], i = _list(lines, i, indent)
        else:
            out[key] = None
    if i < len(lines) and lines[i][0] > indent:
        raise PassportError("Line %d: unexpected indentation." % lines[i][2])
    return out, i


def _list(lines, i, indent):
    out = []
    while i < len(lines) and lines[i][0] == indent and _is_item(lines[i][1]):
        ind, text, n = lines[i]
        content = text[1:].lstrip(" ")
        if not content:
            i += 1
            if i < len(lines) and lines[i][0] > indent:
                item, i = _block(lines, i, lines[i][0])
            else:
                item = None
            out.append(item)
            continue
        offset = len(text) - len(content)
        if _is_item(content) or (_KEY_RE.match(content) and content[0] not in "[{"):
            # The item is itself a block: re-read this line at the deeper indent.
            lines[i] = [ind + offset, content, n]
            item, i = _block(lines, i, ind + offset)
        else:
            item = _inline(content)
            i += 1
        out.append(item)
    return out, i


# ─────────────────────────────────────────────────────────────────────────────
# YAML subset: emitter
# ─────────────────────────────────────────────────────────────────────────────

_PLAIN_RE = re.compile(r"^[^\s\-?:,\[\]{}#&*!|>'\"%@`][^\n]*$")
_RESERVED = {"true", "false", "null", "yes", "no", "on", "off", "~"}


def _needs_quotes(s):
    if s == "" or s != s.strip():
        return True
    if not _PLAIN_RE.match(s):
        return True
    if s.lower() in _RESERVED:
        return True
    if _INT_RE.match(s) or _FLOAT_RE.match(s):
        return True
    if ": " in s or " #" in s or s.endswith(":"):
        return True
    return False


def _emit_scalar(v):
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, (_dt.date, _dt.datetime)):
        return v.isoformat()
    s = str(v)
    return json.dumps(s, ensure_ascii=False) if _needs_quotes(s) else s


_FLOW_SAFE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9 _.-]*$")


def _emit_flow_item(v):
    s = _emit_scalar(v)
    if isinstance(v, str) and not s.startswith('"') and not _FLOW_SAFE_RE.match(v):
        return json.dumps(v, ensure_ascii=False)
    return s


def _is_short_flow(lst):
    return all(isinstance(x, str) and len(x) < 30 for x in lst) and len(lst) <= 6 and sum(len(x) for x in lst) < 60


def _emit(value, indent, out, key_order=None):
    pad = " " * indent
    if isinstance(value, dict):
        keys = list(value.keys())
        if key_order:
            keys = [k for k in key_order if k in value] + [k for k in keys if k not in key_order]
        for k in keys:
            v = value[k]
            label = _emit_scalar(k) if _needs_quotes(str(k)) else str(k)
            if isinstance(v, dict) and v:
                out.append("%s%s:" % (pad, label))
                _emit(v, indent + 2, out)
            elif isinstance(v, list) and v:
                if _is_short_flow(v) and k in ("languages_ok", "questions"):
                    out.append("%s%s: [%s]" % (pad, label, ", ".join(_emit_flow_item(x) for x in v)))
                else:
                    out.append("%s%s:" % (pad, label))
                    _emit(v, indent + 2, out)
            elif isinstance(v, dict):
                out.append("%s%s: {}" % (pad, label))
            elif isinstance(v, list):
                out.append("%s%s: []" % (pad, label))
            else:
                out.append("%s%s: %s" % (pad, label, _emit_scalar(v)))
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, dict) and item:
                sub = []
                _emit(item, indent + 2, sub)
                sub[0] = pad + "- " + sub[0][indent + 2:]
                out.extend(sub)
            elif isinstance(item, list) and item:
                sub = []
                _emit(item, indent + 2, sub)
                sub[0] = pad + "- " + sub[0][indent + 2:]
                out.extend(sub)
            elif isinstance(item, dict):
                out.append(pad + "- {}")
            elif isinstance(item, list):
                out.append(pad + "- []")
            else:
                out.append(pad + "- " + _emit_scalar(item))
    else:
        out.append(pad + _emit_scalar(value))


def yaml_dump(data):
    out = []
    _emit(data, 0, out, TOP_LEVEL_ORDER)
    return "\n".join(out) + "\n"


def _normalize(obj):
    """Turn dates from PyYAML into ISO strings so both parsers agree."""
    if isinstance(obj, dict):
        return {str(k): _normalize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_normalize(v) for v in obj]
    if isinstance(obj, (_dt.date, _dt.datetime)):
        return obj.isoformat()
    return obj


def load_yaml_text(text):
    try:
        import yaml  # type: ignore
    except ImportError:
        return yaml_load(text)
    try:
        return _normalize(yaml.safe_load(text))
    except yaml.YAMLError as exc:  # pragma: no cover - depends on PyYAML
        raise PassportError("The YAML block could not be read: %s" % exc)


# ─────────────────────────────────────────────────────────────────────────────
# Passport file: Markdown header + one fenced yaml block
# ─────────────────────────────────────────────────────────────────────────────

_FENCE_RE = re.compile(r"```ya?ml[ \t]*\n(.*?)\n```", re.DOTALL)


def parse_passport_text(text):
    m = _FENCE_RE.search(text)
    if m:
        body = m.group(1)
    elif text.lstrip().startswith("passport_version"):
        body = text  # bare YAML was pasted
    else:
        raise PassportError(
            "No ```yaml block found. A Music Passport ends with a fenced yaml block that starts with passport_version."
        )
    data = load_yaml_text(body)
    if not isinstance(data, dict):
        raise PassportError("The yaml block must be a map of keys, starting with passport_version.")
    # PyYAML reads unquoted yes/no as booleans; the schema wants the words.
    spotify = (data.get("listener") or {}).get("spotify") if isinstance(data.get("listener"), dict) else None
    if isinstance(spotify, dict):
        for k, v in list(spotify.items()):
            if isinstance(v, bool):
                spotify[k] = "yes" if v else "no"
    return data


def _bar(n):
    try:
        n = int(n)
    except (TypeError, ValueError):
        n = 0
    n = max(0, min(5, n))
    return "●" * n + "○" * (5 - n)


def _short_list(items, limit=6):
    items = [str(x) for x in items or [] if str(x).strip()]
    if not items:
        return "—"
    shown = ", ".join(items[:limit])
    if len(items) > limit:
        shown += " (+%d more)" % (len(items) - limit)
    return shown


def _count(items, noun):
    n = len(items or [])
    return "%d %s%s" % (n, noun, "" if n == 1 else "s")


def render_header(data):
    fav = data.get("favorites") or {}
    dis = data.get("dislikes") or {}
    loves = list(fav.get("artists") or []) + list(fav.get("genres") or [])
    avoid = list(dis.get("artists") or []) + list(dis.get("genres") or []) + list(dis.get("traits") or [])
    dig = data.get("current_dig")
    if isinstance(dig, dict) and dig.get("album"):
        dig_line = "%s (since %s)" % (dig.get("album"), dig.get("assigned", "?"))
    else:
        dig_line = "none yet"
    nickname = ((data.get("listener") or {}).get("nickname") or "").strip()
    title = "# 🎧 Music Passport" + (" · %s" % nickname if nickname else "")
    lines = [
        title,
        "",
        "*Beyond Your Loop · schema v%s · updated %s*" % (data.get("passport_version", SCHEMA_VERSION), data.get("updated", "?")),
        "",
    ]
    summary = (data.get("taste_summary") or "").strip()
    if summary:
        lines += [summary, ""]
    lines += [
        "- **Loves:** %s" % _short_list(loves),
        "- **Steering clear of:** %s" % _short_list(avoid),
        "- **Adventurousness:** %s (%s/5) · default distance: %s"
        % (_bar(data.get("adventurousness")), data.get("adventurousness", "?"), data.get("default_distance", "near")),
        "- **This week's dig:** %s" % dig_line,
        "- **So far:** %s recommended · %s dug · %s explored"
        % (_count(data.get("recommended"), "track"), _count(data.get("digs"), "album"),
           _count(data.get("explored_genres"), "genre")),
        "",
        "> **Keep this file.** Next time, attach it (or paste it) at the start of a chat and Claude picks up where you",
        "> left off. You can edit anything — just keep the yaml block below intact.",
        "",
        "",
    ]
    return "\n".join(lines)


def render_passport(data):
    return render_header(data) + "```yaml\n" + yaml_dump(data) + "```\n"


# ─────────────────────────────────────────────────────────────────────────────
# Validation
# ─────────────────────────────────────────────────────────────────────────────

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_str_list(v):
    return isinstance(v, list) and all(isinstance(x, str) for x in v)


def validate(data):
    """Return (errors, warnings). Errors mean the Passport cannot be trusted."""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["The Passport data must be a map."], warnings

    version = data.get("passport_version")
    if not isinstance(version, int):
        errors.append("passport_version must be a whole number (this tool writes %d)." % SCHEMA_VERSION)
    elif version > SCHEMA_VERSION:
        warnings.append(
            "This Passport uses schema v%d, newer than this skill (v%d). Unknown parts are kept as they are."
            % (version, SCHEMA_VERSION)
        )

    updated = data.get("updated")
    if not (isinstance(updated, str) and _DATE_RE.match(updated)):
        errors.append("updated must be a date like 2026-12-04.")

    adv = data.get("adventurousness")
    if not (isinstance(adv, int) and not isinstance(adv, bool) and 1 <= adv <= 5):
        errors.append("adventurousness must be a whole number from 1 to 5.")

    if data.get("default_distance") not in DISTANCES:
        errors.append("default_distance must be one of: %s." % ", ".join(DISTANCES))

    listener = data.get("listener")
    if listener is not None:
        if not isinstance(listener, dict):
            errors.append("listener must be a map.")
        else:
            if "languages_ok" in listener and not _is_str_list(listener["languages_ok"]):
                errors.append("listener.languages_ok must be a list of words.")
            spotify = listener.get("spotify")
            if spotify is not None:
                if not isinstance(spotify, dict):
                    errors.append("listener.spotify must be a map.")
                else:
                    for k in ("connected", "premium"):
                        if k in spotify and spotify[k] not in TRISTATE:
                            errors.append("listener.spotify.%s must be yes, no or unknown." % k)

    for section in ("favorites", "dislikes"):
        block = data.get(section)
        if not isinstance(block, dict):
            errors.append("%s must be a map." % section)
            continue
        for k, v in block.items():
            if not _is_str_list(v):
                errors.append("%s.%s must be a list of text items." % (section, k))

    for key in ("taste_summary",):
        if key in data and data[key] is not None and not isinstance(data[key], str):
            errors.append("%s must be text." % key)

    habits = data.get("listening_habits")
    if habits is not None and not isinstance(habits, dict):
        errors.append("listening_habits must be a map.")

    def records(key, enum_field=None, enum=None):
        items = data.get(key)
        if items is None:
            return
        if not isinstance(items, list):
            errors.append("%s must be a list." % key)
            return
        id_field = RECORD_KEYS[key]
        for n, item in enumerate(items, 1):
            if not isinstance(item, dict) or not item.get(id_field):
                errors.append("%s item %d needs a '%s'." % (key, n, id_field))
                continue
            if enum_field and item.get(enum_field) is not None and item[enum_field] not in enum:
                errors.append("%s item %d: %s must be one of %s." % (key, n, enum_field, ", ".join(enum)))

    records("recommended", "reaction", REACTIONS)
    records("digs", "reaction", DIG_REACTIONS)
    records("explored_genres", "verdict", GENRE_VERDICTS)
    records("gaps")

    dig = data.get("current_dig")
    if dig is not None and not (isinstance(dig, dict) and dig.get("album")):
        errors.append("current_dig must be null or a map with an 'album'.")

    heard = data.get("heard_artists")
    if heard is not None and not _is_str_list(heard):
        errors.append("heard_artists must be a list of artist names.")

    rec = data.get("recommended") or []
    if isinstance(rec, list) and len(rec) > RECOMMENDED_CAP:
        warnings.append("recommended has %d entries; apply will compact it to %d." % (len(rec), RECOMMENDED_CAP))
    return errors, warnings


# ─────────────────────────────────────────────────────────────────────────────
# Changes: set / add (upsert) / remove, then compact
# ─────────────────────────────────────────────────────────────────────────────

def _walk(data, path, create=True):
    parts = path.split(".")
    node = data
    for p in parts[:-1]:
        if not isinstance(node.get(p), dict):
            if not create:
                return None, parts[-1]
            node[p] = {}
        node = node[p]
    return node, parts[-1]


def _norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().casefold()


def _upsert(lst, item, list_name):
    if isinstance(item, dict):
        key = RECORD_KEYS.get(list_name)
        if key and item.get(key):
            for existing in lst:
                if isinstance(existing, dict) and _norm(existing.get(key, "")) == _norm(item[key]):
                    existing.update(item)
                    return
        lst.append(item)
        return
    if isinstance(item, str):
        if any(isinstance(x, str) and _norm(x) == _norm(item) for x in lst):
            return
    lst.append(item)


def artist_of(track):
    """'Artist – Title' → 'Artist' (accepts –, — or -)."""
    for sep in (" – ", " — ", " - "):
        if sep in track:
            return track.split(sep, 1)[0].strip()
    return track.strip()


def compact(data):
    rec = data.get("recommended")
    if not isinstance(rec, list) or len(rec) <= RECOMMENDED_CAP:
        return data
    overflow, keep = rec[: len(rec) - RECOMMENDED_CAP], rec[len(rec) - RECOMMENDED_CAP:]
    heard = data.setdefault("heard_artists", [])
    for item in overflow:
        if isinstance(item, dict) and item.get("track"):
            _upsert(heard, artist_of(item["track"]), "heard_artists")
    data["recommended"] = keep
    return data


def apply_changes(data, changes):
    data = copy.deepcopy(data)
    if not isinstance(changes, dict):
        raise PassportError("Changes must be a JSON object with set / add / remove.")
    unknown = set(changes) - {"set", "add", "remove"}
    if unknown:
        raise PassportError("Unknown change types: %s (use set, add, remove)." % ", ".join(sorted(unknown)))
    for path, value in (changes.get("set") or {}).items():
        node, leaf = _walk(data, path)
        node[leaf] = value
    for path, items in (changes.get("add") or {}).items():
        node, leaf = _walk(data, path)
        if not isinstance(node.get(leaf), list):
            node[leaf] = []
        for item in items if isinstance(items, list) else [items]:
            _upsert(node[leaf], item, leaf)
    for path, items in (changes.get("remove") or {}).items():
        node, leaf = _walk(data, path, create=False)
        if node is None or not isinstance(node.get(leaf), list):
            continue
        targets = items if isinstance(items, list) else [items]
        key = RECORD_KEYS.get(leaf)
        def keep(x):
            for t in targets:
                if isinstance(x, str) and isinstance(t, str) and _norm(x) == _norm(t):
                    return False
                if isinstance(x, dict) and key and isinstance(t, str) and _norm(x.get(key, "")) == _norm(t):
                    return False
            return True
        node[leaf] = [x for x in node[leaf] if keep(x)]
    data["passport_version"] = max(SCHEMA_VERSION, data.get("passport_version") or SCHEMA_VERSION)
    data["updated"] = today()
    return compact(data)


def migrate(data):
    """Fill in anything missing from older or hand-written Passports."""
    base = default_passport()
    for k, v in base.items():
        if k not in data:
            data[k] = v
        elif isinstance(v, dict) and isinstance(data[k], dict):
            for sk, sv in v.items():
                data[k].setdefault(sk, sv)
    return data


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def _read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError as exc:
        raise PassportError("Could not open %s: %s" % (path, exc.strerror))


def _write(path, text):
    if path in (None, "-"):
        sys.stdout.write(text)
    else:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        print("Saved %s" % path)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Create, check and update a Music Passport.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_new = sub.add_parser("new", help="write an empty Passport")
    p_new.add_argument("--out", default="-")
    p_val = sub.add_parser("validate", help="check a Passport")
    p_val.add_argument("file")
    p_show = sub.add_parser("show", help="print the Passport data as JSON")
    p_show.add_argument("file")
    p_apply = sub.add_parser("apply", help="apply a changes JSON file")
    p_apply.add_argument("file")
    p_apply.add_argument("changes")
    p_apply.add_argument("--out", default=None, help="default: overwrite FILE")
    p_render = sub.add_parser("render", help="rewrite the friendly header")
    p_render.add_argument("file")
    p_render.add_argument("--out", default=None)
    args = ap.parse_args(argv)

    try:
        if args.cmd == "new":
            _write(args.out, render_passport(default_passport()))
            return 0
        data = parse_passport_text(_read(args.file))
        if args.cmd == "validate":
            errors, warnings = validate(data)
            for w in warnings:
                print("warning: " + w)
            for e in errors:
                print("error: " + e)
            if not errors:
                print("OK: this Music Passport is valid (schema v%s)." % data.get("passport_version"))
            return 1 if errors else 0
        if args.cmd == "show":
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return 0
        if args.cmd == "apply":
            try:
                changes = json.loads(_read(args.changes))
            except ValueError as exc:
                raise PassportError("The changes file is not valid JSON: %s" % exc)
            new = apply_changes(migrate(data), changes)
            errors, warnings = validate(new)
            if errors:
                for e in errors:
                    print("error: " + e)
                print("Nothing was saved.")
                return 1
            for w in warnings:
                print("warning: " + w)
            _write(args.out or args.file, render_passport(new))
            return 0
        if args.cmd == "render":
            _write(args.out or args.file, render_passport(migrate(data)))
            return 0
    except PassportError as exc:
        print("error: %s" % exc)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
