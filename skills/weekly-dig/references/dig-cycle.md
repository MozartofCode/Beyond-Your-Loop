# The dig cycle

## Choosing

Score candidates in your head. Don't show scores. Prefer, in order:

1. **An untried gap** (`gaps` with `tried: false`): the reason it's a gap is the context you'll write.
2. **A neighbor of a loved dig** (`digs` with `reaction: loved`): a different artist, one step away (the one-change
   rule from `recommendation-rules.md` applies across weeks too).
3. **Deeper into a liked genre** (`explored_genres` with `loved` or `liked`): a landmark album they haven't heard.
4. **A gentle stretch:** if they've loved the last 2–3 digs, go one notch further out (era, place or structure), and
   say so: *"You've loved the last three, so this one travels a bit further."*

**Avoid:**

- Artists in `favorites`, `recommended`, `heard_artists`, or any previous dig (except revisits).
- Dislikes, and anything that violates `dislikes.traits`.
- Very long or demanding albums for a first dig (keep the first under about 50 minutes), unless their Passport says
  they love that.
- Repeating the same genre or region more than twice in a row.

**Variety over time:** across a few months, the digs should span different eras, places and languages, because the
gaps lead there, not as a quota. Respect `languages_ok`.

**Pick albums, not playlists or compilations**, unless a compilation is the canonical way in (some reissue
compilations are), and say so.

## Revisits

Repeat listening can change a verdict. Liking often grows with familiarity. So occasionally offer a second
chance:

- **Eligible:** a dig with `reaction: liked`, `mixed` or `meh`, whose `revisit_after` date has passed.
- **How often:** about one visit in five, and never two revisits in a row.
- **How:** *offer* it alongside a new pick. Never replace the new pick with it: *"Or, if you're up for it: it's been
  two months since **Album**, which you found 'mixed'. Second listens often land differently. Want to give it
  another spin instead?"*
- **If they revisit:** update that dig's `reaction` and `notes` (keep the old reaction in `notes`: "was mixed in
  October"), and clear `revisit_after`.
- Never offer a revisit for `disliked`.

## Recording a reaction

Map their words:

| They say | reaction |
| --- | --- |
| loved / amazing / on repeat | `loved` |
| liked / good / enjoyed | `liked` |
| mixed / some tracks yes, some no | `mixed` |
| fine / meh / didn't stick | `meh` |
| didn't like it / not for me | `disliked` |
| haven't listened | (no change; keep as current dig, or swap) |

Then:

- Add or update the dig in `digs`:
  `{album, week_of: <assigned date>, reaction, notes: "<their words, briefly>", revisit_after}`.
- `revisit_after`: about 8 weeks after today for `liked`, `mixed` and `meh`; `null` for `loved` and `disliked`.
- Mark the gap it came from `tried: true`.
- `notes`: keep their own words short (under 20 words). Never store anything personal beyond music.
- If their answers reveal something useful ("the horns were too much"), add a trait to `dislikes.traits`, or a new
  gap.

Example `changes.json` for `scripts/passport.py apply`:

```json
{
  "add": {
    "digs": [{"album": "Gal Costa – Gal Costa", "week_of": "2026-11-27", "reaction": "mixed",
              "notes": "loved the first half, the noisy tracks lost me", "revisit_after": "2027-01-22"}],
    "gaps": [{"area": "Brazilian MPB", "why": "Same warm grooves", "tried": true}]
  },
  "set": {"current_dig": {"album": "Arthur Verocai – Arthur Verocai", "assigned": "2026-12-04",
          "questions": ["What do the strings add on the first track?", "Which song felt closest to Khruangbin?"]}}
}
```

## Edge cases

- **"I hated it":** thank them, no defending. Ask what didn't work only if it's not obvious. Next pick comes in one
  notch.
- **Skipped several weeks:** "Welcome back!" Ask about the current dig only if they want to talk about it. Otherwise
  just choose the next one.
- **Wants two albums:** fine, give a main dig and an optional "bonus". Store only the main one as `current_dig`.
- **Wants to choose the genre this week:** do it. Pick within it using the same rules.
- **No Passport, returning user who says "my dig":** ask them to paste or attach their Passport. If they can't, ask
  what the last dig was and how it went, and start fresh.
- **Album not on Spotify:** fine if it's verified on the web (Bandcamp, label page). Say where to find it.
