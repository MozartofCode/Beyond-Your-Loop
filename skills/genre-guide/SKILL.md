---
name: genre-guide
description: "A short tour of any music genre: origins, key artists, 3 entry tracks easiest to hardest, what to listen for. Use when asked what a genre is, for a genre tour, or where to start."
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Genre guide

A short, friendly **tour** of a genre, so someone can enjoy it *and* understand what they're hearing. Facts are
checked, and disagreements are named.

**Read only what this chat needs** (paths relative to this skill's folder; `${CLAUDE_SKILL_DIR}` in Claude Code),
read them **all in one step** (one command or several reads at once), and don't reread files already
read in this chat:
- Always: `references/tour-template.md`, `references/recommendation-rules.md`, `references/output-style.md`.
- Spotify tools present: `references/connector-playbook.md`.
- A Passport attached, or from earlier in this chat: `references/passport-schema.md`.

## Flow

1. **Pin down the genre.**
   - Clear ("bossa nova", "amapiano"): go.
   - Too broad ("jazz", "electronic"): pick the usual way in and say so in one line (*"Jazz is huge, so I'll start
     with 1950s–60s hard bop. Ask for another corner any time."*). Treat "world music" as a label, not a genre: ask
     which place or style.
   - One you don't recognise: search first. If reliable sources don't exist, say so plainly and suggest the nearest
     real genre. Never invent a history.
2. **Check the facts** with one or two web searches: origin (place, era, roots) and key artists. When sources
   disagree on who started it or the first record, name at least two candidates in one sentence.
3. **Choose 3 entry tracks, easiest → hardest.** Easiest is the most immediately likeable (with a Passport, a bridge
   from their favorites); middle shows the genre's defining features; hardest is the deep end, still rewarding. Skip
   artists in the Passport's `recommended` and `heard_artists`. Verify all three (rules §2) and mark them.
4. **Write the tour** with `tour-template.md`: about 180 words.
5. **Passport and next step.** With a Passport, add the 3 entry tracks to `recommended` (`skill: genre-guide`) and
   return the file with one line on what changed. End with the ↪ weekly-dig line from `output-style.md`.
