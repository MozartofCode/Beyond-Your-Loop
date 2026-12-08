# Spotify data exports

Not affiliated with Spotify. Exports are the person's own data; suggest they check Spotify's current terms before
sharing it with any AI tool.

## How to request one (tell the person)

1. spotify.com in a browser → log in → **Account** → **Privacy settings**.
2. Under **Download your data**, tick **Account data** (about the last year), **Extended streaming history** (all
   years), or both. Technical log information isn't needed.
3. Confirm the email. Spotify later emails a link to a ZIP: account data often within days, extended history can
   take weeks. The ZIP can be uploaded as-is.

## What the parser reads

- Extended history: `Streaming_History_Audio_*.json` (older: `endsong_*.json`). Video files are skipped.
- Account data: `StreamingHistory_music_*.json`, `StreamingHistory_podcast_*.json` (older: `StreamingHistory*.json`),
  `YourLibrary.json`.
- Podcasts and audiobooks are counted but kept out of music stats. IP address, device, username, country and
  platform are dropped on read. Everything else in the ZIP is never opened.

## Running it

Save every uploaded file in the working directory and pass them all at once (ZIPs, folders and JSON can be mixed):

```bash
python scripts/parse_export.py my_spotify_data.zip --out summary.json
```

Options: `--min-seconds 30` (shorter plays are left out of top lists), `--top 25`.

`summary.json` keys: `date_range_utc`, `music.plays_counted`, `music.hours`, `top_artists_by_plays`,
`top_tracks_by_plays`, `top_albums_by_plays`, `plays_by_year`, `first_heard_year_top_artists`,
`habits.repeat_share_top10_artists_pct`, `habits.new_artists_per_month_avg`, `habits.new_artists_last_12_months`,
`habits.skips` (extended history only), `habits.time_of_day_utc_pct` (UTC, may be shifted from local time),
`excluded` (short plays, podcasts, audiobooks, no-metadata rows, duplicates), `privacy` (fields found and dropped).

**Errors** come back as `{"error": "…"}` with exit code 3 (no history found) or 4 (unreadable). Explain in one or
two plain sentences, with no technical words (JSON, fields, keys). Usual causes: the wrong file (such as
`Userdata.json`), an empty file, or a ZIP that didn't finish downloading.

Unknown format: `python scripts/inspect_export.py <files>` lists names, row counts and field types (no values), so
it's safe to show. If a big upload fails, suggest uploading the history files a few at a time; the parser merges
and dedupes them.

## Genre and era labels

Write `artist_labels.json` for the top artists:

```json
{"Khruangbin": {"genres": ["psychedelic funk"], "era": "2010s"}, "Sade": {"genres": ["sophisti-pop", "soul"], "era": "1980s"}}
```

Plain genre names; `era` is the decade they're best known for. **Skip artists you can't place** even after a search.
Then `python scripts/genre_shares.py summary.json artist_labels.json` prints genre and era shares plus coverage.
