<!-- Synced copy of shared/passport-schema.md. Edit the original, then run: python tools/sync_shared.py -->

# Music Passport (schema v1)

One small Markdown file the person keeps and brings back. A friendly header for people, then **one** `yaml` block:
the only part skills trust (if they disagree, the yaml wins).

## Fields

- `passport_version` (1) · `updated` (YYYY-MM-DD, today on every change)
- `adventurousness` 1–5 (moves at most 1 per session) · `default_distance` `near` / `mid` / `far`
- `favorites`: `artists`, `tracks` (`Artist – Title`), `genres` · `dislikes`: `artists`, `genres`, `traits` (plain
  words: `screamed vocals`)
- `taste_summary` (≤ 3 sentences) · `gaps`: `{area, why}`
- `recommended`: `{track, date, skill, reaction: loved|liked|meh|disliked|unheard}`
- `digs`: `{album: "Artist – Album", week_of, reaction (also mixed), notes}` · `current_dig`: `null` or
  `{album, assigned, questions}`
- `heard_artists`: kept by the script when `recommended` grows past 150

Records are keyed by `track` / `album` / `area`: adding an existing key updates it.

## Rules

1. **One Passport per chat.** If one was attached, pasted, or made earlier in this chat, use its latest version
   automatically. Never ask them to attach it again in the same chat, and never ask what it already answers.
2. Never require it. Without one, work anyway and offer to start one once per chat.
3. When something changes, return the **whole** file plus one line on what changed. Otherwise don't reprint it.
4. Keep any field you don't recognise exactly as it is. Never silently delete the person's data.
5. `passport_version` above 1: read what you can, warn once, keep every field.
6. Tell them once how to keep it: add it to a Claude Project's files, or save it and attach it next time.
7. Taste only: no emails, usernames, locations or raw listening history.

## Updating

**With code execution** (preferred), from this skill's folder:

```bash
python scripts/passport.py new --out music-passport.md
python scripts/passport.py apply music-passport.md changes.json   # merges, dedupes, compacts, re-renders, validates
```

`changes.json`: `{"set": {"adventurousness": 3}, "add": {"recommended": [{"track": "Khruangbin – Maria También",
"date": "2026-12-04", "skill": "bridge", "reaction": "unheard"}]}, "remove": {"dislikes.genres": ["hyperpop"]}}`
(dot paths reach nested fields). A pasted Passport: write it to `music-passport.md` first.

**Without code execution:** edit the yaml by hand (two-space indents, block lists, quote text containing `: ` or
` #`), set `updated`, output the whole file. New-Passport defaults:

```yaml
passport_version: 1
updated: 2026-12-04
adventurousness: 2
default_distance: near
favorites: {artists: [], tracks: [], genres: []}
dislikes: {artists: [], genres: [], traits: []}
taste_summary: ""
gaps: []
recommended: []
digs: []
current_dig: null
heard_artists: []
```
