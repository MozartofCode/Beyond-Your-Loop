# The dig cycle

## Choosing

**Their last reaction comes first, and overrides everything below.**

- **Mixed or meh:** keep what they liked and clearly leave out what lost them. "Loved the first half, the noisy
  tracks lost me" means nothing abrasive, fuzz-heavy or noisy, even if a gap points there, and not another album
  from the same scene that leans the same way. Stay with the side they liked.
- **Disliked:** come in one notch toward their favorites and leave that gap alone for a few weeks.
- **Loved:** go one step from it (see 2 below).
- **The warning test:** if you'd have to warn them about part of the album ("it gets rougher"), pick a different
  album.
- Say in one sentence how the new pick follows from their reaction.

Then score candidates in your head (don't show scores) and prefer, in order:

1. **A gap not yet dug** (`gaps` with no dig from that area yet): the reason it's a gap is the context you'll write.
2. **A neighbor of a loved dig** (`digs` with `reaction: loved`): a different artist, one step away (the one-change
   rule from `recommendation-rules.md` applies across weeks too).
3. **Deeper into a genre they liked** (from `favorites.genres` or a loved dig): a landmark album they haven't heard.
4. **A gentle stretch:** if they've loved the last 2–3 digs, go one notch further out (era, place or structure), and
   say so: *"You've loved the last three, so this one travels a bit further."*

**Avoid:**

- Artists in `favorites`, `recommended`, `heard_artists`, or any previous dig.
- Dislikes, and anything that violates `dislikes.traits`.
- Very long or demanding albums for a first dig (keep the first under about 50 minutes), unless their Passport says
  they love that.
- Repeating the same genre or region more than twice in a row.

**Variety over time:** across a few months, the digs should span different eras and places, because the gaps lead
there, not as a quota.

**Pick albums, not playlists or compilations**, unless a compilation is the canonical way in (some reissue
compilations are), and say so.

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

- Add or update the dig in `digs`: `{album, week_of: <assigned date>, reaction, notes: "<their words, briefly>"}`.
- `notes`: keep their own words short (under 20 words). Never store anything personal beyond music.
- If their answers reveal something useful ("the horns were too much"), add a trait to `dislikes.traits`, or a new
  gap.

Example `changes.json` for `scripts/passport.py apply`:

```json
{
  "add": {
    "digs": [{"album": "Gal Costa – Gal Costa", "week_of": "2026-11-27", "reaction": "mixed",
              "notes": "loved the first half, the noisy tracks lost me"}]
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
