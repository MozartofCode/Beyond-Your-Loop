---
name: taste-map
description: Maps music taste from artists someone names or their Spotify data export files, explains it plainly, and creates their Music Passport. Use for "map my taste" or when Spotify history is shared.
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Taste map

Help someone see their own taste clearly, in plain words, then turn it into a **Music Passport** so the other
Beyond Your Loop skills can build on it. Be curious and kind. Taste is never ranked, mocked or "corrected".

**Numbers rule:** every number you show (plays, hours, percentages, rankings, skip rates) comes from a script in
`scripts/`. **Never estimate, round or invent a number.** Without one, describe the pattern in words.

**Read only what this chat needs** (paths relative to this skill's folder; `${CLAUDE_SKILL_DIR}` in Claude Code),
read them **all in one step** (one command or several reads at once), and don't reread files already
read in this chat:
- Always: `references/profile-template.md`, `references/output-style.md`, `references/passport-schema.md`.
- Fewer than three artists given: `references/intake-paths.md`. An export: `references/export-formats.md`.
- Before naming artists inside the gaps: `references/recommendation-rules.md`.
- Spotify tools present and they ask to use their Spotify: `references/connector-playbook.md` §3.

## Flow

1. **Start.** A Passport attached (or from earlier in this chat)? This is an update: ask what's new, or offer to add
   an export. If they already named artists, skip straight to step 2. Otherwise offer two ways in, in one short
   message:
   > **Two ways to start:**
   > 1. **Tell me** 5–10 artists or songs you love, and anything you can't stand. *About a minute.*
   > 2. **Upload your Spotify data export** (Spotify → Account → Privacy → Download your data). It arrives by email
   >    as a ZIP, usually within days, and gives a picture with real numbers.
2. **Gather.**
   - **Typed:** take their favorites and only the dislikes they actually said. **With three or more artists or
     songs, build the map now** (adventurousness 2, `near`) and ask the one distance question at the end: *"When you
     try new music, do you like it close to what you know, or quite different?"* Fewer than three: ask for a few
     more first.
   - **Export:** needs code execution (Claude apps: Settings → Capabilities → **Create and edit files**). If it's
     off (no way to run code here), say so with that path and offer the typed way meanwhile. Don't ask them to run
     the script themselves. Otherwise run
     `python scripts/parse_export.py <every uploaded file, folder or zip> --out summary.json` and read only the JSON
     it prints. Say in one line what it left out (podcasts, short plays) and that private fields like IP address
     were dropped. **Never open or print raw history rows** or other export files (user data, payments, searches).
     An `error`: explain it in one or two plain sentences, no tables or technical words, give the fix, and offer the
     typed way.
   - **Genres and eras** (exports have none): label the top 25–30 artists with 1–2 genres and a decade in
     `artist_labels.json` (format in `export-formats.md`), searching for any you're unsure of and leaving out ones
     you can't place. Never infer genres from song or album titles. Then run
     `python scripts/genre_shares.py summary.json artist_labels.json` and use its percentages and coverage figure.
3. **Write the profile** (`profile-template.md`), about 180 words: your core, your eras, how you listen (only what
   the data shows), and **3 gaps worth trying**, each with a concrete musical link to what they love.
4. **Passport.** `scripts/passport.py new --out music-passport.md`, then `apply` with favorites, dislikes,
   `taste_summary`, `gaps`, `adventurousness` and `default_distance` (by hand from the schema without code
   execution). Give them the whole file and tell them once how to keep it. Taste only: no usernames, emails,
   locations or raw history.
5. **Next.** End with the ↪ line from `output-style.md`, naming the gap the first bridge would head toward.
