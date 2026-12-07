# Spotify data exports

Beyond Your Loop is not affiliated with Spotify. Exports are the person's own data, which Spotify provides on
request. Suggest they check Spotify's current terms before sharing their data with any AI tool.

## How to request one (tell the person)

1. Open spotify.com in a browser → log in → **Account** → **Privacy settings** (sometimes labelled "Account privacy").
2. Under **Download your data**, tick **Account data** (about the last year), **Extended streaming history** (all
   years), or both. **Technical log information** isn't needed.
3. Confirm with the email Spotify sends. When it's ready, Spotify emails a link to a ZIP file.

Spotify doesn't promise exact times. Account data often arrives within days, and extended history can take weeks.
The ZIP can be uploaded as-is. No need to unzip.

## What's inside (verified from public descriptions; confirm against real files)

**Extended streaming history:** files named `Streaming_History_Audio_<years>_<n>.json` (older exports:
`endsong_<n>.json`). There may also be a `Streaming_History_Video_…` file, which we skip. Each file is a list of
plays with fields such as:

| Field | Used for |
| --- | --- |
| `ts` | when the play ended (UTC) → years, months, time of day |
| `ms_played` | how long it played → hours, short plays |
| `master_metadata_track_name`, `master_metadata_album_artist_name`, `master_metadata_album_album_name` | track, artist, album |
| `episode_name`, `episode_show_name`, `spotify_episode_uri` | podcasts (counted, but kept out of music stats) |
| `audiobook_title`, `audiobook_uri` (if present) | audiobooks (counted, kept out of music stats) |
| `skipped`, `reason_end` | skip rate |
| `ip_addr` / `ip_addr_decrypted`, `user_agent_decrypted`, `username`, `conn_country`, `platform` | **dropped on read, never used** |

**Account data:**
- `StreamingHistory_music_<n>.json` and `StreamingHistory_podcast_<n>.json` (older exports: `StreamingHistory<n>.json`),
  with `endTime`, `artistName`, `trackName`, `msPlayed`.
- `YourLibrary.json` (saved tracks, albums, followed artists).

Everything else in the ZIP (user data, payments, search queries, inferences, voice input…) is **never opened** by
the parser.

## Running the parser

Save every uploaded file into the working directory, then pass them all at once. ZIPs, folders and JSON files can
be mixed:

```bash
python scripts/parse_export.py my_spotify_data.zip --out summary.json
python scripts/parse_export.py Streaming_History_Audio_2019-2021_0.json Streaming_History_Audio_2021-2023_1.json
```

Options:
- `--min-seconds 30`: plays shorter than this are "short plays" and are left out of top lists (default 30).
- `--top 25`: how many top artists and tracks to list.

Key outputs in `summary.json`:

| Key | Meaning |
| --- | --- |
| `date_range_utc`, `music.plays_counted`, `music.hours` | the size of the picture |
| `top_artists_by_plays`, `top_tracks_by_plays`, `top_albums_by_plays` | the core |
| `plays_by_year`, `first_heard_year_top_artists` | how taste moved over time |
| `habits.repeat_share_top10_artists_pct` | share of plays from their top 10 artists (higher = more repeat) |
| `habits.new_artists_per_month_avg`, `habits.new_artists_last_12_months` | exploring |
| `habits.skips` | skip rate and most- and least-skipped artists (extended history only) |
| `habits.time_of_day_utc_pct` | listening by time of day (UTC, so it may be shifted from their local time) |
| `excluded` | short plays, podcasts, audiobooks, rows with no metadata, duplicates |
| `privacy` | which private fields were found and dropped |

**Errors** come back as `{"error": "…"}` with exit code 3 (no history found) or 4 (files unreadable). Explain them
in one or two plain sentences, without tables, byte counts or technical words (JSON, fields, keys). Common causes: they uploaded the wrong file (such as `Userdata.json`), an empty file, or a ZIP that
didn't finish downloading.

**Inspecting a new format:** `python scripts/inspect_export.py <files>` lists file names, row counts and field names
with value *types* only (no values), so it's safe to show if the parser doesn't recognise something.

**Big histories:** the parser streams file by file and keeps only counts, so years of history are fine. Chat uploads
can be large, but if an upload fails, suggest uploading the files from the extended-history folder a few at a time.
The parser merges and dedupes them.

## Genre and era labels

Write `artist_labels.json` for the top artists in `summary.json`:

```json
{
  "Khruangbin": {"genres": ["psychedelic funk", "global groove"], "era": "2010s"},
  "Sade": {"genres": ["sophisti-pop", "soul"], "era": "1980s"}
}
```

- Use common, plain genre names (prefer "soul" over invented micro-genres). Lowercase is fine.
- `era` is the decade the artist is best known for.
- **Skip artists you can't place**, even after a web search, rather than guess. `genre_shares.py` reports coverage.

Then `python scripts/genre_shares.py summary.json artist_labels.json` prints genre and era percentages plus coverage.
