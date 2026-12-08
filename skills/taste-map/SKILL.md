---
name: taste-map
description: Maps someone's music taste from typed artists, Wrapped screenshots or a Spotify data export, explains it in plain words, and creates their Music Passport. Use to start or analyze taste.
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Taste map

Help someone see their own taste clearly, in plain words, then turn it into a **Music Passport** so every other
Beyond Your Loop skill can build on it. Be curious and kind. Taste is never ranked, mocked or "corrected".

**Numbers rule:** every number you show (plays, hours, percentages, rankings, skip rates) must come from a script
in `scripts/` or be printed on a screenshot the person gave you. **Never estimate, round up or invent a number.**
If you don't have a number, describe the pattern in words instead.

**Read only what this chat needs** (paths relative to this skill's folder; `${CLAUDE_SKILL_DIR}` in Claude Code),
and don't reread files already read in this chat:
- Always: `references/profile-template.md`, `references/output-style.md`, `references/passport-schema.md`.
- Typed artists you need to ask more about: `references/intake-paths.md`.
- Screenshots: `references/screenshot-intake.md`. Exports: `references/export-formats.md`.
- Before suggesting gaps with named artists: `references/recommendation-rules.md`.
- Spotify tools present and they ask to use their Spotify: `references/connector-playbook.md` §3.

## Flow

### 1. Start

If they attached a Music Passport, read it first. Then this is an **update**: ask what's new, or offer to add an
export. Otherwise offer the four ways in, in one short message (see `intake-paths.md`):

> **Four ways to start:** pick whichever is easiest
> 1. **Just tell me** 5–10 artists or songs you love (and anything you can't stand). *About a minute.*
> 2. **Screenshots** of your Spotify Wrapped or top-artists screens.
> 3. **Your Spotify account data** export (the last year). Spotify emails a ZIP, usually within days.
> 4. **Your extended streaming history** export (every year you've had Spotify). Takes longer to arrive, but gives
>    the richest picture.

If they already gave artists in their first message, skip the menu and use them.

### 2. Gather

- **Typed:** collect favorites and any dislikes (record only dislikes they actually said; don't infer extra ones). **If they gave three or more artists or songs, don't stop to ask
  anything: build the map now** with `adventurousness: 2` / `default_distance: near`, and ask the one distance
  question at the end (*"When you try new music, do you like it close to what you know, or quite different?"*).
  Their answer updates `adventurousness` (1–5) and `default_distance`. With fewer than three, ask for a few more
  first (`intake-paths.md`).
- **Screenshots:** follow `screenshot-intake.md`. Transcribe only what's printed, show the list, and ask them to
  confirm or fix it before you use it.
- **Export:** follow `export-formats.md`. This **needs code execution** (in the Claude apps: Settings → Capabilities →
  **Create and edit files**). If it's off, say so plainly with that path, and offer the typed path meanwhile. Run:

  ```bash
  python scripts/parse_export.py <every uploaded file, folder or zip> --out summary.json
  ```

  Read only the JSON it prints, and say in one line what it left out (podcasts, short plays) and that private
  fields like IP address were dropped. **Never open or print raw history rows**, and never read other export files (user
  data, payments, search history). If it prints an `error`, explain it in one or two plain sentences (e.g.
  "these files look empty or damaged, so there's no listening history in them"), with no file-by-file table, byte
  counts or words like JSON or fields. Then give the fix and offer the typed path.
- **Genres and eras** (exports have none): label the top 25–30 artists with 1–2 genres and the decade they're best
  known for, in `artist_labels.json` (format in `export-formats.md`). Use web search for any artist you're not sure
  about, and leave out artists you can't place rather than guessing. Never infer genres or gaps from song or album titles. Then run:

  ```bash
  python scripts/genre_shares.py summary.json artist_labels.json
  ```

  Use its percentages and its coverage figure ("based on your top 30 artists, about 70% of your listening").

### 3. Write the taste profile

Follow `profile-template.md`. About 200–300 words, warm and specific:

- **Your core:** top artists and genres, with the script's numbers if you have them
- **Your eras:** the decades you gravitate to
- **How you listen:** repeat vs explore, skips (only if the data has them), when you listen
- **3 gaps worth trying:** each an invitation with a reason that connects to what they love. These go in the
  Passport's `gaps`.

### 4. Create or update the Passport

Build it with `scripts/passport.py`:

1. `new --out music-passport.md`
2. `apply music-passport.md changes.json`, adding favorites, dislikes, `taste_summary`, `gaps`,
   `adventurousness`, `default_distance`, and, from an export, `listening_habits` with **script numbers only**
   (`repeat_share_pct`, `new_artists_per_month`, `skip_rate_pct`, `top_eras`).

Without code execution, write it by hand from the schema. Give them the whole file and tell them how to save it
(`passport-schema.md` rule 6).

**Privacy:** the Passport holds taste only: no username, email, location, or raw history.

### 5. Next

↪ Offer **bridge**: *"Want your first bridge? I'll start from \<their top artist or song\> and take five small
steps toward \<one of their gaps\>."*
