<!-- Synced copy of shared/passport-schema.md. Edit the original, then run: python tools/sync_shared.py -->

# Music Passport (schema v1)

One small Markdown file the person keeps and brings back. A friendly header for people, then **one** `yaml` block:
the only part skills trust (if they disagree, the yaml wins).

## Fields

- `passport_version` (1) · `updated` (YYYY-MM-DD, today on every change)
- `listener`: `nickname` (only if offered) · `languages_ok` (list; empty = any) · `spotify.connected` and
  `spotify.premium` (`yes` / `no` / `unknown`; premium only if known, never guessed)
- `adventurousness` 1–5 (moves at most 1 per session) · `default_distance` `near` / `mid` / `far`
- `favorites` and `dislikes`: `artists`, `genres`, plus `favorites.tracks` (`Artist – Title`) and `dislikes.traits`
  (plain words: `screamed vocals`)
- `taste_summary` (≤ 3 sentences) · `listening_habits` (**script-computed numbers only**, never estimated)
- `gaps`: `{area, why, tried}` · `explored_genres`: `{genre, date, verdict: loved|liked|mixed|not_for_me}`
- `recommended`: `{track, date, skill, step_change, reaction: loved|liked|meh|disliked|unheard}`
- `digs`: `{album: "Artist – Album", week_of, reaction (also mixed), notes, revisit_after}` · `current_dig`: `null` or
  `{album, assigned, questions}` · `heard_artists` (list)

Records are keyed by `track` / `album` / `genre` / `area`: adding an existing key updates it.

## Rules

1. Read it first if attached or pasted; never ask what it already answers. Never require it.
2. When something changes, return the **whole** file plus one line on what changed. Otherwise don't reprint it.
3. Keep unknown keys. Never silently delete the person's data.
4. Keep `recommended` to the newest 150; older artists move to `heard_artists` (the script does this).
5. `passport_version` above 1: read what you can, warn once, keep every field. Missing fields: use the defaults.
6. Tell them once how to keep it: in a Claude Project's files, or save it and attach it next time.
7. Taste only: no emails, usernames, locations or raw history.

## Updating

**With code execution** (preferred), from this skill's folder:

```bash
python scripts/passport.py new --out music-passport.md
python scripts/passport.py apply music-passport.md changes.json   # merges, dedupes, compacts, re-renders, validates
```

`changes.json`: `{"set": {"adventurousness": 3}, "add": {"recommended": [{"track": "Khruangbin – Maria También",
"date": "2026-12-04", "skill": "bridge", "step_change": "place/language", "reaction": "unheard"}]},
"remove": {"dislikes.genres": ["hyperpop"]}}` (dot paths reach nested fields). A pasted Passport: write it to
`music-passport.md` first.

**Without code execution:** edit the yaml by hand (two-space indents, block lists, quote text containing `: ` or
` #`), set `updated`, output the whole file. New-Passport defaults:

```yaml
passport_version: 1
updated: 2026-12-04
listener: {nickname: "", languages_ok: [], spotify: {connected: unknown, premium: unknown}}
adventurousness: 2
default_distance: near
favorites: {artists: [], tracks: [], genres: []}
dislikes: {artists: [], genres: [], traits: []}
taste_summary: ""
listening_habits: {}
gaps: []
explored_genres: []
recommended: []
digs: []
current_dig: null
heard_artists: []
```
