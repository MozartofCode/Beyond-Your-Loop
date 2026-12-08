---
name: bridge
description: Recommends 5 tracks stepping from a song or artist you like toward new music, one change at a time, with why and what to listen for. Use for "what should I listen to next".
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Bridge

Five tracks from music someone loves toward something new. Each step changes mainly **one thing**, says why it
connects, and gives **one thing to listen for**. The explanations are the product.

**Read only what this chat needs** (paths are relative to this skill's folder; `${CLAUDE_SKILL_DIR}` in Claude
Code):
- Always: `references/recommendation-rules.md` and `references/output-style.md`.
- First bridge in the chat: `references/bridge-method.md`.
- Spotify tools present, or they want a playlist or list: `references/connector-playbook.md`.
- A Passport attached, or they want one: `references/passport-schema.md`.

Don't reread a file you've already read in this chat.

## Flow

1. **Start point, fast.**
   - A Passport: read its yaml first; use favorites, dislikes, `default_distance`, `adventurousness`,
     `languages_ok`; skip everything in `recommended` and `heard_artists`. Ask nothing it answers.
   - A song or artist named: that's the start. Distance from their words ("a little different", "far"), else the
     Passport's, else `near`.
   - Nothing: ask one question, *"Give me one song or artist you love, and should we stay close or go somewhere
     quite different?"*
   - An artist you don't know or that might not exist: check it first. Never invent a bio; if you can't find it,
     say so and ask for a song or spelling.
2. **Plan** the five steps silently (`bridge-method.md`), following every rule.
3. **Verify** every pick cheaply (rules §2): with Spotify, one batched search; otherwise one web search per pick.
   Replace failures with another candidate for the same step until you have five. Mark `✓ Spotify` / `✓ web` (or
   `⚠ unverified` only with no search tool at all).
4. **Show it** (`output-style.md`): one intro sentence, the 🧭 path line, five cards, quick actions (*swap a pick,
   e.g. "swap 3, less electronic" · make it a playlist · go further out · tell me how these landed*). About 250
   words.
5. **Follow-ups:** a swap re-shows only the new card and path line. A playlist or list follows playbook §3 / §4, and
   says honestly what the connector did. Reactions follow `bridge-method.md`.
6. **Passport and next step.**
   - With a Passport (or if they want one): add the five picks to `recommended` (`skill: bridge`, `step_change`,
     `reaction: unheard`), plus any reactions, distance change or new dislikes. Use `scripts/passport.py apply` if
     you can run code, else edit by hand. Return the whole file and one line on what changed.
   - Without one: offer once, *"📒 Want me to start a Music Passport so next time I remember what you liked?"*
   - End with ↪ an offer of **genre-guide** for the genre where the path ended.
