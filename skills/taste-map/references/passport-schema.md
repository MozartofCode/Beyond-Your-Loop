<!-- Synced copy of shared/passport-schema.md. Edit the original, then run: python tools/sync_shared.py -->

# Music Passport — schema v1

The Music Passport is how Beyond Your Loop remembers someone between chats. It is **one small Markdown file**
the person keeps (in a Claude Project, a notes app, or anywhere) and brings back next time.

Every skill in this plugin reads it, and returns an updated copy whenever something changes.

## File shape

```
# 🎧 Music Passport · <nickname>          ← friendly header for people (rewritten on every update)
*Beyond Your Loop · schema v1 · updated 2026-12-04*
- **Loves:** …
- **This week's dig:** …
> Keep this file…

```yaml                                    ← the data: the ONLY part skills trust
passport_version: 1
…
```
```

The header is a summary for humans. If the header and the yaml block disagree, **the yaml block wins**.

## Fields

| Field | Type | Meaning |
| --- | --- | --- |
| `passport_version` | whole number | Schema version. This is v**1**. |
| `updated` | date `YYYY-MM-DD` | Last change. Set to today on every update. |
| `listener.nickname` | text | Optional. Only if they offer one. |
| `listener.languages_ok` | list | Languages they're happy to hear (`en`, `tr`, `pt`…). **Empty = any language.** |
| `listener.spotify.connected` | `yes` / `no` / `unknown` | Whether the Spotify connector worked in a chat. |
| `listener.spotify.premium` | `yes` / `no` / `unknown` | Only if they say so. Never guess. |
| `adventurousness` | 1–5 | 1 = stay close, 5 = surprise me. Moves by at most 1 per session, from feedback. |
| `default_distance` | `near` / `mid` / `far` | Starting distance for bridges. |
| `favorites.artists` / `.tracks` / `.genres` | lists of text | Tracks are written `Artist – Title`. |
| `dislikes.artists` / `.genres` / `.traits` | lists of text | Traits are plain words: `screamed vocals`, `very long songs`. |
| `taste_summary` | text, ≤ 3 sentences | Plain-language summary from taste-map. One line. |
| `listening_habits` | map | **Only numbers produced by a script** (taste-map's parser): `repeat_share`, `new_artists_per_month`, `skip_rate`, `top_eras`… Never estimated. |
| `gaps` | list of `{area, why, tried}` | Areas worth trying, from taste-map and reactions. |
| `explored_genres` | list of `{genre, date, verdict}` | `verdict`: `loved` / `liked` / `mixed` / `not_for_me`. |
| `recommended` | list of `{track, date, skill, step_change, reaction}` | Every track ever recommended. `reaction`: `loved` / `liked` / `meh` / `disliked` / `unheard`. |
| `digs` | list of `{album, week_of, reaction, notes, revisit_after}` | Weekly-dig history. `album` is `Artist – Album`. `reaction` also allows `mixed`. |
| `current_dig` | `null` or `{album, assigned, questions}` | The album they're listening to this week. |
| `heard_artists` | list of text | Artists from older recommendations, kept after compaction. |

Records are identified by their key field: `track` (recommended), `album` (digs), `genre` (explored_genres) and
`area` (gaps). Adding a record whose key already exists **updates** it instead of duplicating it.

## Rules for every skill

1. **Read it if it's there.** If the person attached or pasted a Passport, read the yaml block before anything else.
   Don't ask for anything it already answers.
2. **Never require it.** No Passport? Work anyway, and offer to start one at the end.
3. **Return the whole file when something changes.** Give the complete updated Passport in one code block the person
   can copy or download, then one line saying what changed (for example *"Added 5 recommendations and your reaction
   to Gal Costa"*). If nothing changed, say so and don't reprint it.
4. **Keep what you don't understand.** Unknown keys and fields stay exactly as they are. Never delete the person's data
   silently. Remove things only when they ask, or when compaction moves them.
5. **Compaction.** Keep `recommended` to the newest **150** entries. Move the artists of older entries into
   `heard_artists`. This keeps the file small (under about 15 KB).
6. **Versions.** If `passport_version` is higher than 1, read what you can, warn once, and keep every field. If fields
   are missing, fill them with the defaults below.
7. **Saving it.** Tell the person once, briefly:
   - **In a Claude Project:** add the file to the Project's files (or paste it at the start of each chat).
   - **Anywhere else:** save the file, and attach or paste it next time.
   - If Claude's memory is on it may help too, but the file is what counts.
8. **Privacy.** The Passport holds taste only. Never put emails, usernames, locations, or raw listening history in it.

## How to update it

**With code execution on** (preferred), use the script bundled in this skill:

```bash
python scripts/passport.py new --out music-passport.md          # empty Passport
python scripts/passport.py validate music-passport.md           # check it
python scripts/passport.py show music-passport.md               # data as JSON
python scripts/passport.py apply music-passport.md changes.json # update + re-render + validate
```

`changes.json` uses three verbs (dot paths reach nested fields):

```json
{
  "set":    {"adventurousness": 3, "listener.spotify.connected": "yes"},
  "add":    {"favorites.artists": ["Khruangbin"],
             "recommended": [{"track": "Khruangbin – Maria También", "date": "2026-12-04",
                              "skill": "bridge", "step_change": "place/language", "reaction": "unheard"}]},
  "remove": {"dislikes.genres": ["hyperpop"]}
}
```

`apply` dedupes, compacts, bumps `updated`, rewrites the header, validates, and refuses to save an invalid result.
If a pasted Passport isn't a file yet, write it to `music-passport.md` first.

**Without code execution**, edit the yaml block by hand following this schema:
- Two-space indentation, no tabs.
- Quote any text that contains `: `, ` #`, or starts with a symbol.
- Keep lists in block style (`- item`).
- Set `updated` to today.

Then output the whole file.

## Defaults (a new Passport)

```yaml
passport_version: 1
updated: 2026-12-04
listener:
  nickname: ""
  languages_ok: []
  spotify:
    connected: unknown
    premium: unknown
adventurousness: 2
default_distance: near
favorites:
  artists: []
  tracks: []
  genres: []
dislikes:
  artists: []
  genres: []
  traits: []
taste_summary: ""
listening_habits: {}
gaps: []
explored_genres: []
recommended: []
digs: []
current_dig: null
heard_artists: []
```
