#!/usr/bin/env python3
"""Summarise a Spotify data export for Beyond Your Loop's taste-map skill.

All counting happens here, so the model never has to estimate a number.

  python parse_export.py PATH [PATH ...] [--out summary.json] [--min-seconds 30] [--top 25]

PATH can be ZIP files, folders, or JSON files, in any mix. Supported:
  - Extended streaming history: Streaming_History_Audio_*.json (older: endsong_*.json)
  - Account data: StreamingHistory_music_*.json, StreamingHistory_podcast_*.json,
    StreamingHistory*.json (older), YourLibrary.json
Other files in the export (user data, payments, search queries, inferences...) are
never opened. Private fields (IP address, user agent, username, country,
platform) are dropped as rows are read and never stored or printed.

Prints a compact JSON summary (a few KB) and writes it to --out.
Exit codes: 0 ok, 3 no listening history found, 4 nothing could be read.
"""

import argparse
import collections
import io
import json
import os
import re
import sys
import zipfile

HISTORY_NAME = re.compile(r"(?i)(streaming_?history|endsong)[^/\\]*\.json$")
LIBRARY_NAME = re.compile(r"(?i)(^|[/\\])yourlibrary\.json$")
VIDEO_NAME = re.compile(r"(?i)streaming_history_video")

# Fields we never keep. Listed only so the summary can say they were dropped.
PRIVATE_FIELDS = {
    "ip_addr", "ip_addr_decrypted", "user_agent", "user_agent_decrypted", "username",
    "conn_country", "platform", "offline_timestamp",
}

class ExportError(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


# ─────────────────────────────────────────────────────────────────────────────
# Finding files
# ─────────────────────────────────────────────────────────────────────────────

def iter_sources(paths, report):
    """Yield (display_name, read_bytes) for every relevant JSON file."""
    for path in paths:
        if os.path.isdir(path):
            for dirpath, _dirs, files in os.walk(path):
                for f in sorted(files):
                    full = os.path.join(dirpath, f)
                    yield from _from_file(full, os.path.relpath(full, path), report)
        elif os.path.isfile(path):
            yield from _from_file(path, os.path.basename(path), report)
        else:
            report["problems"].append("Not found: %s" % os.path.basename(path))


def _from_file(full, name, report):
    lower = name.lower()
    if lower.endswith(".zip"):
        try:
            zf = zipfile.ZipFile(full)
        except (zipfile.BadZipFile, OSError):
            report["problems"].append("%s is not a readable ZIP file." % name)
            return
        with zf:
            for info in sorted(zf.infolist(), key=lambda i: i.filename):
                if info.is_dir():
                    continue
                member = info.filename
                label = "%s › %s" % (name, member)
                if _wanted(member, report, label):
                    yield label, (lambda zf=zf, member=member: zf.read(member))
        return
    if lower.endswith(".json") and _wanted(name, report, name):
        yield name, (lambda full=full: _read_file(full))
    elif not lower.endswith(".json") and not lower.endswith(".zip"):
        if not os.path.basename(lower).startswith("."):
            report["ignored_files"] += 1


def _read_file(path):
    with open(path, "rb") as fh:
        return fh.read()


def _wanted(name, report, label):
    base = name.replace("\\", "/").split("/")[-1]
    if base.startswith(".") or "__MACOSX" in name:
        return False
    if VIDEO_NAME.search(base):
        report["ignored_files"] += 1
        report["notes"].add("Video streaming history was skipped.")
        return False
    if HISTORY_NAME.search(base) or LIBRARY_NAME.search("/" + base):
        return True
    report["ignored_files"] += 1
    return False


# ─────────────────────────────────────────────────────────────────────────────
# Reading rows
# ─────────────────────────────────────────────────────────────────────────────

def _text(v):
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return None


def normalise(row, source_kind, dropped):
    """Reduce one raw row to the few fields we need. Returns a tuple or None."""
    if not isinstance(row, dict):
        return None
    for k in row:
        if k in PRIVATE_FIELDS:
            dropped.add(k)
    if "ts" in row or "ms_played" in row:  # extended history
        ts = _text(row.get("ts"))
        ms = row.get("ms_played")
        artist = _text(row.get("master_metadata_album_artist_name"))
        track = _text(row.get("master_metadata_track_name"))
        album = _text(row.get("master_metadata_album_album_name"))
        if _text(row.get("episode_name")) or _text(row.get("spotify_episode_uri")) or _text(row.get("episode_show_name")):
            kind = "podcast"
        elif _text(row.get("audiobook_title")) or _text(row.get("audiobook_uri")):
            kind = "audiobook"
        elif artist and track:
            kind = "music"
        else:
            kind = "unknown"
        skipped = row.get("skipped") if isinstance(row.get("skipped"), bool) else None
        reason_end = _text(row.get("reason_end"))
        fmt = "extended"
    elif "endTime" in row or "msPlayed" in row:  # account data
        ts = _text(row.get("endTime"))
        ms = row.get("msPlayed")
        artist = _text(row.get("artistName"))
        track = _text(row.get("trackName"))
        album = None
        if _text(row.get("podcastName")) or _text(row.get("episodeName")) or source_kind == "podcast":
            kind = "podcast"
        elif artist and track:
            kind = "music"
        else:
            kind = "unknown"
        skipped, reason_end = None, None
        fmt = "account"
    else:
        return None
    if not isinstance(ms, (int, float)) or isinstance(ms, bool) or ms < 0:
        ms = 0
    return (ts or "", artist, track, album, int(ms), kind, skipped, reason_end, fmt)


def _year_month_hour(ts):
    # "2021-03-04T12:34:56Z" or "2021-03-04 12:34"
    if len(ts) >= 13 and ts[4] == "-" and ts[7] == "-":
        try:
            return ts[:4], ts[:7], int(ts[11:13])
        except ValueError:
            return ts[:4], ts[:7], None
    return None, None, None


# ─────────────────────────────────────────────────────────────────────────────
# Counting
# ─────────────────────────────────────────────────────────────────────────────

class Counter:
    def __init__(self, min_ms):
        self.min_ms = min_ms
        self.seen = set()
        self.dropped = set()
        self.formats = collections.Counter()
        self.rows = 0
        self.duplicates = 0
        self.kinds = collections.Counter()
        self.kind_ms = collections.Counter()
        self.short_plays = 0
        self.unknown_metadata = 0
        self.artist_plays = collections.Counter()
        self.artist_ms = collections.Counter()
        self.track_plays = collections.Counter()
        self.track_ms = collections.Counter()
        self.album_plays = collections.Counter()
        self.year_plays = collections.Counter()
        self.year_ms = collections.Counter()
        self.hour_plays = collections.Counter()
        self.artist_first = {}
        self.months = set()
        self.skip_known = 0
        self.skip_true = 0
        self.fwd_known = 0
        self.fwd_true = 0
        self.artist_skip_known = collections.Counter()
        self.artist_skip_true = collections.Counter()
        self.first_ts = None
        self.last_ts = None
        self.library = None

    def add(self, rec):
        ts, artist, track, album, ms, kind, skipped, reason_end, fmt = rec
        key = (ts, artist, track, ms, kind)
        if key in self.seen:
            self.duplicates += 1
            return
        self.seen.add(key)
        self.rows += 1
        self.formats[fmt] += 1
        self.kinds[kind] += 1
        self.kind_ms[kind] += ms
        if kind == "unknown":
            self.unknown_metadata += 1
            return
        if kind != "music":
            return
        if ts:
            if self.first_ts is None or ts < self.first_ts:
                self.first_ts = ts
            if self.last_ts is None or ts > self.last_ts:
                self.last_ts = ts
        # Skips use every music row, including short ones.
        if skipped is not None:
            self.skip_known += 1
            self.artist_skip_known[artist] += 1
            if skipped:
                self.skip_true += 1
                self.artist_skip_true[artist] += 1
        if reason_end is not None:
            self.fwd_known += 1
            if reason_end == "fwdbtn":
                self.fwd_true += 1
        if ms < self.min_ms:
            self.short_plays += 1
            return
        year, month, hour = _year_month_hour(ts)
        self.artist_plays[artist] += 1
        self.artist_ms[artist] += ms
        tkey = "%s – %s" % (artist, track)
        self.track_plays[tkey] += 1
        self.track_ms[tkey] += ms
        if album:
            self.album_plays["%s – %s" % (artist, album)] += 1
        if year:
            self.year_plays[year] += 1
            self.year_ms[year] += ms
            self.months.add(month)
            first = self.artist_first.get(artist)
            if first is None or month < first:
                self.artist_first[artist] = month
        if hour is not None:
            self.hour_plays[hour] += 1


def read_library(data):
    if not isinstance(data, dict):
        return None
    tracks = data.get("tracks") if isinstance(data.get("tracks"), list) else []
    artists = collections.Counter()
    for t in tracks:
        if isinstance(t, dict) and _text(t.get("artist")):
            artists[_text(t.get("artist"))] += 1
    return {
        "saved_tracks": len(tracks),
        "saved_albums": len(data.get("albums") or []) if isinstance(data.get("albums"), list) else 0,
        "followed_artists": len(data.get("artists") or []) if isinstance(data.get("artists"), list) else 0,
        "top_saved_artists": [{"artist": a, "saved_tracks": n} for a, n in artists.most_common(10)],
    }


def load_json(raw):
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    if not text.strip():
        raise ValueError("empty")
    return json.loads(text)


def collect(paths, min_seconds=30):
    report = {"problems": [], "ignored_files": 0, "notes": set(), "files_read": 0}
    counter = Counter(int(min_seconds * 1000))
    for label, read in iter_sources(paths, report):
        base = label.replace("\\", "/").split("/")[-1].split("›")[-1].strip()
        try:
            data = load_json(read())
        except ValueError as exc:
            reason = "is empty" if str(exc) == "empty" else "is not valid JSON"
            report["problems"].append("%s %s." % (base, reason))
            continue
        except (OSError, zipfile.BadZipFile, RuntimeError):
            report["problems"].append("%s could not be read." % base)
            continue
        report["files_read"] += 1
        if LIBRARY_NAME.search("/" + base):
            lib = read_library(data)
            if lib is None:
                report["problems"].append("%s has an unexpected shape." % base)
            else:
                counter.library = lib
            continue
        if not isinstance(data, list):
            report["problems"].append("%s is not a list of plays." % base)
            continue
        source_kind = "podcast" if "podcast" in base.lower() else "music"
        usable = 0
        for row in data:
            rec = normalise(row, source_kind, counter.dropped)
            if rec is not None:
                counter.add(rec)
                usable += 1
        if data and not usable:
            report["problems"].append("%s has no rows in a known format." % base)
    return counter, report


# ─────────────────────────────────────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────────────────────────────────────

def _hours(ms):
    return round(ms / 3600000.0, 1)


def _pct(part, whole):
    return round(100.0 * part / whole, 1) if whole else None


def summarise(counter, report, top=25):
    music_plays = sum(counter.artist_plays.values())
    music_ms = sum(counter.artist_ms.values())
    top10 = counter.artist_plays.most_common(10)
    months = sorted(counter.months)
    new_per_month = collections.Counter(counter.artist_first.values())

    hour_buckets = collections.OrderedDict([("night 00–06", 0), ("morning 06–12", 0), ("afternoon 12–18", 0), ("evening 18–24", 0)])
    names = list(hour_buckets)
    for h, n in counter.hour_plays.items():
        hour_buckets[names[min(h // 6, 3)]] += n

    skips = None
    if counter.skip_known:
        skips = {"method": "skipped flag", "skip_rate_pct": _pct(counter.skip_true, counter.skip_known)}
    elif counter.fwd_known:
        skips = {"method": "ended by the next button", "skip_rate_pct": _pct(counter.fwd_true, counter.fwd_known)}
    if skips is not None and counter.skip_known:
        rated = [(a, counter.artist_skip_true[a] / float(n), n) for a, n in counter.artist_skip_known.items() if n >= 10]
        rated.sort(key=lambda x: (-x[1], -x[2]))
        skips["most_skipped_artists"] = [
            {"artist": a, "skip_rate_pct": round(r * 100, 1), "plays": n} for a, r, n in rated[:5] if r > 0
        ]
        rated.sort(key=lambda x: (x[1], -x[2]))
        skips["least_skipped_artists"] = [
            {"artist": a, "skip_rate_pct": round(r * 100, 1), "plays": n} for a, r, n in rated[:5]
        ]

    first_year = {}
    for a, _ in counter.artist_plays.most_common(top):
        m = counter.artist_first.get(a)
        if m:
            first_year[a] = m[:4]

    summary = collections.OrderedDict()
    summary["summary_version"] = 1
    summary["date_range_utc"] = {"first": (counter.first_ts or "")[:10] or None, "last": (counter.last_ts or "")[:10] or None}
    summary["formats_found"] = dict(counter.formats)
    summary["music"] = {
        "plays_counted": music_plays,
        "hours": _hours(music_ms),
        "unique_artists": len(counter.artist_plays),
        "unique_tracks": len(counter.track_plays),
        "min_seconds_to_count": counter.min_ms // 1000,
    }
    summary["top_artists_by_plays"] = [{"artist": a, "plays": n, "hours": _hours(counter.artist_ms[a])} for a, n in counter.artist_plays.most_common(top)]
    summary["top_artists_by_time"] = [{"artist": a, "hours": _hours(ms)} for a, ms in counter.artist_ms.most_common(10)]
    summary["top_tracks_by_plays"] = [{"track": t, "plays": n} for t, n in counter.track_plays.most_common(top)]
    summary["top_tracks_by_time"] = [{"track": t, "hours": _hours(ms)} for t, ms in counter.track_ms.most_common(10)]
    summary["top_albums_by_plays"] = [{"album": a, "plays": n} for a, n in counter.album_plays.most_common(10)]
    summary["plays_by_year"] = {y: {"plays": counter.year_plays[y], "hours": _hours(counter.year_ms[y])} for y in sorted(counter.year_plays)}
    summary["first_heard_year_top_artists"] = first_year
    summary["habits"] = {
        "repeat_share_top10_artists_pct": _pct(sum(n for _, n in top10), music_plays),
        "plays_per_unique_track": round(music_plays / float(len(counter.track_plays)), 2) if counter.track_plays else None,
        "months_with_listening": len(months),
        "new_artists_per_month_avg": round(sum(new_per_month.values()) / float(len(months)), 1) if months else None,
        "new_artists_last_12_months": sum(n for m, n in new_per_month.items() if months and m >= months[max(0, len(months) - 12)]),
        "time_of_day_utc_pct": {k: _pct(v, music_plays) for k, v in hour_buckets.items()},
        "skips": skips,
    }
    summary["excluded"] = {
        "short_plays_under_min_seconds": counter.short_plays,
        "podcast_plays": counter.kinds.get("podcast", 0),
        "podcast_hours": _hours(counter.kind_ms.get("podcast", 0)),
        "audiobook_plays": counter.kinds.get("audiobook", 0),
        "rows_missing_track_or_artist": counter.unknown_metadata,
        "duplicate_rows_removed": counter.duplicates,
    }
    summary["library"] = counter.library
    summary["privacy"] = {
        "private_fields_found_and_dropped": sorted(counter.dropped),
        "other_export_files_not_opened": report["ignored_files"],
    }
    summary["files_read"] = report["files_read"]
    summary["problems"] = report["problems"]
    summary["notes"] = sorted(report["notes"]) + ["Times are UTC, as Spotify records them."]
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description="Summarise a Spotify data export (counts only).")
    ap.add_argument("paths", nargs="+", help="ZIP files, folders or JSON files")
    ap.add_argument("--out", default="summary.json")
    ap.add_argument("--min-seconds", type=float, default=30, help="plays shorter than this are 'short plays' (default 30)")
    ap.add_argument("--top", type=int, default=25)
    args = ap.parse_args(argv)
    try:
        counter, report = collect(args.paths, args.min_seconds)
        if report["files_read"] == 0:
            msg = ("I couldn't find any Spotify listening history in what was uploaded. Look for files named like "
                   "Streaming_History_Audio_2023_0.json or StreamingHistory_music_0.json (or the ZIP Spotify emailed).")
            if report["problems"]:
                msg += " Problems: " + "; ".join(report["problems"])
            raise ExportError(msg, 3 if not report["problems"] else 4)
        if counter.rows == 0 and counter.library is None:
            raise ExportError("The files were read but contained no plays. " + "; ".join(report["problems"]), 3)
        summary = summarise(counter, report, args.top)
    except ExportError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return exc.code
    text = json.dumps(summary, ensure_ascii=False, indent=1)
    with io.open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
