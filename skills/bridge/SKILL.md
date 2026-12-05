---
name: bridge
description: Recommends 5 tracks stepping from a song or artist you like toward new music, one change at a time, with why and what to listen for. Use for "what should I listen to next".
license: MIT
metadata:
  version: "0.4.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Bridge

Build a five-track **bridge** from music someone already loves toward something new. Each step changes mainly
**one thing**, explains why it connects, and gives **one thing to listen for**. This is not a playlist generator.
The explanations are the product.

Read these before your first answer in a chat. They're short and they're the rules:

- `references/recommendation-rules.md`: one-change rule, distance, verification, novelty, tone (**must follow**)
- `references/output-style.md`: card layout and endings
- `references/bridge-method.md`: how to plan a path, swaps, reactions, edge cases
- `references/connector-playbook.md`: Spotify search, playlists, and the no-connector list
- `references/passport-schema.md`: when a Music Passport is attached, or when you update one

> Paths like `scripts/…` and `references/…` are relative to this skill's folder. In Claude Code use
> `${CLAUDE_SKILL_DIR}/scripts/…`; in the Claude apps the skill folder is copied into the code sandbox.

## Flow

### 1. Get a starting point (fast: aim for a first bridge within a minute or two)

- **A Music Passport is attached or pasted:** read its yaml block first. Use `favorites`, `dislikes`,
  `default_distance`, `adventurousness`, `languages_ok`, and skip everything in `recommended` and `heard_artists`.
  Don't ask for anything it already answers.
- **They named a song or artist:** that's the start. If they gave a distance (near / mid / far, or words like "a
  little different", "really different"), use it. Otherwise use the Passport's `default_distance`, or `near`.
- **Nothing to go on:** ask **one** question: *"Give me one song or artist you love, and should we stay close or
  go somewhere quite different?"*

If the start is an artist you don't know well, or one that might not exist, verify it first (playbook §2). Never
invent a biography. If you can't find it, say so and ask for a song title or spelling.

### 2. Plan the path (silently)

Follow `references/bridge-method.md`: pick an end point that fits the distance, then five steps, each changing mainly
one dimension, with no dimension twice in a row. Apply every rule in `recommendation-rules.md`: skip known artists
and the obvious picks, one pick per artist, respect dislikes and languages.

### 3. Verify every track

Use the Spotify connector's search if you have it, otherwise web search (playbook §2). Replace any pick that
fails. Mark each with `✓ Spotify` or `✓ web`. Only if no search tool exists at all, mark `⚠ unverified` and say so
once at the top.

### 4. Show the bridge

Use the exact layout from `output-style.md`:

1. A one-sentence intro naming the start and where the path goes.
2. The 🧭 path line.
3. Five pick cards (`Changes:` / `Why it connects:` with Documented or Sounds-like / 🎧 Listen for).
4. Quick actions: *swap a pick (e.g. "swap 3, less electronic") · make it a playlist · go further out · tell me how
   these landed*.

Keep it around 250 words.

### 5. Follow-ups

- **Swap:** replace only that pick, keeping the one-change rule with its neighbors. Re-show only the changed card
  and the updated path line.
- **Playlist or list:** follow playbook §3 (connector) or §4 (ordered list with links). Be honest about what the
  connector actually did.
- **Reactions** ("loved 2, 4 was too much", "hated all of these"): follow the feedback table in
  `recommendation-rules.md` §1 and `bridge-method.md`. Offer a new bridge if useful.

### 6. Passport and next step

- **If they have a Passport, or want one:** add the five picks to `recommended` (`skill: bridge`, `step_change`,
  `reaction: unheard` until they say otherwise). Record reactions, and any distance or adventurousness change, and
  any new dislikes. Use `scripts/passport.py apply` when code execution is available, otherwise edit by hand per the
  schema. Then return the whole file and one line on what changed.
- **No Passport:** after the bridge, offer one line: *"📒 Want me to start a Music Passport so next time I remember
  what you liked?"* If yes, create it (`scripts/passport.py new`, then apply what you learned) and remind them to
  save it.
- End with ↪ an offer of **genre-guide** for the genre where the path ended.
