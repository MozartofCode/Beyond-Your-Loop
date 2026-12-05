#!/usr/bin/env python3
"""Turn genre and era labels for top artists into percentages.

Spotify exports contain no genres. Claude labels the top artists (checking with
web search when unsure) in a small JSON file, and this script does the maths,
so no percentage is ever estimated by the model.

  python genre_shares.py summary.json artist_labels.json [--out shares.json]

artist_labels.json:
  {"Khruangbin": {"genres": ["psychedelic funk", "global groove"], "era": "2010s"},
   "Sade":       {"genres": ["sophisti-pop", "soul"], "era": "1980s"}}

Each artist's plays are split evenly across its genres. Era is the decade the
artist is best known for. Coverage says how much of the counted listening the
labels cover.
"""

import argparse
import collections
import json
import sys


def shares(summary, labels):
    artists = summary.get("top_artists_by_plays") or []
    total = float(sum(a.get("plays", 0) for a in artists)) or 0.0
    all_plays = float((summary.get("music") or {}).get("plays_counted") or total) or 0.0
    norm = {k.strip().casefold(): v for k, v in labels.items()}
    genre = collections.Counter()
    era = collections.Counter()
    labelled = 0.0
    unlabelled = []
    for a in artists:
        name, plays = a.get("artist"), float(a.get("plays", 0))
        lab = norm.get((name or "").strip().casefold())
        if not isinstance(lab, dict):
            unlabelled.append(name)
            continue
        gs = [g.strip().lower() for g in lab.get("genres") or [] if isinstance(g, str) and g.strip()]
        if gs:
            for g in gs:
                genre[g] += plays / len(gs)
        if isinstance(lab.get("era"), str) and lab["era"].strip():
            era[lab["era"].strip()] += plays
        labelled += plays

    def pct(counter, base):
        return [{"label": k, "pct": round(100.0 * v / base, 1)} for k, v in counter.most_common()] if base else []

    return {
        "genres_pct_of_labelled": pct(genre, labelled),
        "eras_pct_of_labelled": pct(era, labelled),
        "coverage": {
            "labelled_artists": len(artists) - len(unlabelled),
            "top_artists": len(artists),
            "pct_of_top_artist_plays": round(100.0 * labelled / total, 1) if total else None,
            "pct_of_all_counted_plays": round(100.0 * labelled / all_plays, 1) if all_plays else None,
        },
        "unlabelled_top_artists": unlabelled,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("summary")
    ap.add_argument("labels")
    ap.add_argument("--out", default="shares.json")
    args = ap.parse_args(argv)
    try:
        with open(args.summary, encoding="utf-8") as fh:
            summary = json.load(fh)
        with open(args.labels, encoding="utf-8") as fh:
            labels = json.load(fh)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": "Could not read input: %s" % exc}))
        return 2
    if not isinstance(labels, dict):
        print(json.dumps({"error": "artist_labels.json must map artist names to {genres, era}."}))
        return 2
    result = shares(summary, labels)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
