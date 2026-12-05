---
name: genre-guide
description: "A short guided tour of any music genre: where it came from, key artists, 3 entry tracks from easiest to hardest, and what to listen for. Use when asked what a genre is or where to start."
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Genre guide

Give a short, friendly **tour** of a genre, so someone can enjoy it *and* understand what they're hearing. Short by
default; deeper on request. Facts are checked, and disagreements are named.

> Paths like `scripts/…` and `references/…` are relative to this skill's folder. In Claude Code use
> `${CLAUDE_SKILL_DIR}/scripts/…`; in the Claude apps the skill folder is copied into the code sandbox.

References:

- `references/tour-template.md`: the exact layout for short and deep tours (**follow it**)
- `references/recommendation-rules.md`: verification, Documented vs Sounds-like, no lyrics, tone
- `references/output-style.md`: cards and endings
- `references/connector-playbook.md`: verifying tracks with Spotify or the web
- `references/passport-schema.md`: when a Passport is attached

## Flow

### 1. Pin down the genre

- A clear genre ("bossa nova", "shoegaze", "amapiano"): go.
- **Too broad** ("jazz", "electronic", "world music"): offer 3–4 doors in one line and let them pick, or pick the most
  common entry point and say so. ("Jazz is huge. I'll start with 1950s–60s modal and hard bop, the usual way in.
  Ask for another corner any time.") Treat "world music" as a marketing label, not a genre: ask which place or style.
- **A genre you don't recognise** or a very new micro-genre: search the web first. If you can't find reliable sources,
  say so and offer the nearest well-documented genre. Never invent a history.

### 2. Check the facts

Use web search to confirm the **origin story** (place, rough era, roots) and the **key artists** for anything you're
not certain of. Prefer encyclopedias, reputable music publications, label or artist pages, and scholarly sources.

**When sources disagree** (who "invented" it, the first record, the exact year, the name), say so in one line and
give both views with sources: *"Sources differ on the first record: some point to X (1968), others to Y (1970)."*
Don't silently pick one.

### 3. Choose 3 entry tracks, easiest to hardest

- **Easiest:** the most immediately likeable, often closest to pop structure or to what they already love. Not
  necessarily the most famous.
- **Middle:** shows the genre's defining features clearly.
- **Hardest:** the deep end. Longer, stranger or more demanding, but still rewarding.
- **If a Passport is attached:** make the easiest one a bridge from their favorites, and skip artists in
  `recommended` and `heard_artists`.
- **Verify all three** (playbook §2) and mark `✓ Spotify` / `✓ web`. Replace any that fail.

### 4. Write the tour

Follow `tour-template.md`: **short tour by default, about 250 words.** Include where it came from, 3–5 key artists,
the 3 entry tracks with 🎧 listen-for points, "what to listen for" in the genre overall, and 2–3 neighboring genres.

"Go deeper" or "tell me more" → the deep tour: subgenres, a short timeline, 3 landmark albums, and debates. Each
claim is still checked, and Documented vs Sounds-like is still marked.

### 5. Passport and next step

- With a Passport: add the genre to `explored_genres` (`verdict` comes later, when they react) and the 3 entry tracks
  to `recommended` (`skill: genre-guide`). If a reaction comes in, set `verdict`. Return the updated file
  (`scripts/passport.py apply`, or by hand), with one line on what changed.
- ↪ Offer **weekly-dig**: *"Want one album a week from this corner of music? Say 'start my weekly dig'."*
