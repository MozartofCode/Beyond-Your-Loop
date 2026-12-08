# Spotify data exports

Not affiliated with Spotify. Exports are the person's own data; suggest they check Spotify's current terms before
sharing it with any AI tool.

## How to request one (tell the person)

1. spotify.com in a browser → log in → **Account** → **Privacy settings**.
2. Under **Download your data**, tick **Account data** (about the last year), **Extended streaming history** (all
   years), or both. Technical log information isn't needed.
3. Confirm the email. Spotify later emails a link to a ZIP: account data often within days, extended history can
   take weeks. The ZIP can be uploaded as-is.

## Which files to open

Open only listening-history and library files, including inside ZIPs. Never open anything else in the export (user
data, payments, search queries, inferences, voice input).

- Extended history: `Streaming_History_Audio_*.json` (older: `endsong_*.json`). Skip `Streaming_History_Video_*`.
  Each file is a list of plays with `ts` (UTC end time), `ms_played`, `master_metadata_track_name`,
  `master_metadata_album_artist_name`, `master_metadata_album_album_name`, `skipped`, `reason_end`, and podcast or
  audiobook fields (`episode_name`, `episode_show_name`, `audiobook_title`).
- Account data: `StreamingHistory_music_*.json`, `StreamingHistory_podcast_*.json` (older: `StreamingHistory*.json`),
  with `endTime`, `artistName`, `trackName`, `msPlayed`. Also `YourLibrary.json`.
- **Private fields:** `ip_addr`, `ip_addr_decrypted`, `user_agent_decrypted`, `username`, `conn_country`,
  `platform`, `offline_timestamp`. Drop them as you read each row. Never print, store or mention their values; only note that they were
  present and left out.

## What to compute

Use code execution to read the files and print **only a short summary**, never raw rows. Read one file at a time
and keep running counts, so years of history fit.

- An export can hold **both** formats: read every history file of both kinds and merge them.
- What a row is, by format:
  - Extended history, checked in this order: **podcast** if `episode_name`, `spotify_episode_uri` or
    `episode_show_name` has a value; else **audiobook** if `audiobook_title` or `audiobook_uri` has a value; else
    **music** if both `master_metadata_track_name` and `master_metadata_album_artist_name` have values; else
    unknown. Empty means missing, `null` or `""`: a field that is present but empty doesn't count.
  - Account data: rows from `StreamingHistory_podcast_*` are podcasts; rows from `StreamingHistory_music_*` (or
    older `StreamingHistory*`) are music if `artistName` and `trackName` have values.
- Skip duplicate rows (same time, track and milliseconds played).
- Podcasts and audiobooks: count them, but keep them out of every music figure.
- Plays under 30 seconds are short plays: report how many, but leave them out of every music figure (plays
  counted, hours, top lists, shares). "Music plays counted" means music plays of 30 seconds or more, without
  duplicates.
- Rows with no artist or track: count them as unknown.
- Skip rate: the share of music rows with a `skipped` value of true, out of all music rows that have a true or
  false `skipped` value, short plays included (that's where most skips happen).
- Then report: date range; music plays counted and hours; top 25 artists and top 25 tracks by plays; top 10 albums;
  plays per year; first year each top artist appears; share of plays from the top 10 artists; new artists per
  month and in the last 12 months; skip rate and most-skipped artists (extended history only); share of plays by
  time of day in UTC (it may be shifted from their local time); what was left out and how many; which private
  fields were present and dropped.

Every number you show comes from this code. A small export still gets a map: say plainly that it's thin and build
it from what's there. If nothing readable is found, say so plainly in one or two sentences,
with no technical words. Usual causes: the wrong file (such as `Userdata.json`), an empty file, or a ZIP that
didn't finish downloading. If a big upload fails, suggest uploading the history files a few at a time.

## Genre and era labels

Exports have no genres. Label the top 25–30 artists with 1–2 plain genre names and the decade they're best known
for, searching for any you're unsure of. **Leave out artists you can't place**; never infer a genre from song or
album titles. Then compute, with code, each genre's and decade's share of the labelled artists' plays, and the
coverage (the share of music plays that had a label). Show coverage with the shares.
