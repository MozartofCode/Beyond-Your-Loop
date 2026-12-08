---
name: bridge
description: Five tracks stepping from a song you like toward new music, one change at a time, or why you love a song. Use for what to listen to next, reactions to picks, or "why do I love this".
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
- They ask why they love a song, or what makes it work: `references/song-breakdown.md`.
- Spotify tools present, or they want a playlist or list: `references/connector-playbook.md`.
- A Passport attached, or they want one: `references/passport-schema.md`.

Read them **all in one step** (one command or several reads at once), and don't reread a file already read in
this chat.

## Flow

**"Why do I love \<song\>?"** Follow `song-breakdown.md` instead of steps 1–4: a short breakdown of what makes the
song work, the quality they probably love, and an offer to bridge from it while keeping that quality.

1. **Start point, fast.**
   - A Passport (attached, or from earlier in this chat): use its latest yaml; use favorites, dislikes,
     `default_distance` and `adventurousness`; skip everything in `recommended` and `heard_artists`. Ask nothing it
     answers.
   - A song or artist named: that's the start. Distance from their words ("a little different", "far"), else the
     Passport's, else `near`.
   - Nothing: ask one question, *"Give me one song or artist you love, and should we stay close or go somewhere
     quite different?"*
   - An artist you don't know or that might not exist: check it first. Never invent a bio; if you can't find it,
     say so and ask for a song or spelling.
2. **Plan** the five steps silently (`bridge-method.md`). For each, be able to name the concrete link to the step
   before (rules §3); if a pick is the obvious playlist choice, look one level deeper.
3. **Verify** every pick cheaply (rules §2): with Spotify, one batched search; otherwise one web search per pick.
   Replace failures with another candidate for the same step until you have five. Mark `✓ Spotify` / `✓ web` (or
   `⚠ unverified` only with no search tool at all).
4. **Show it** (`output-style.md`): the 🧭 path line, five three-line cards, then quick actions (*swap 3 · make it a
   playlist · tell me how these landed*). About 180 words, no intro paragraph.
5. **Follow-ups:** a swap re-shows only the new card and path line. A playlist or list follows playbook §3 / §4, and
   says honestly what the connector did. Reactions follow `bridge-method.md`.
6. **Passport and next step.**
   - With a Passport (or if they want one): add the five picks to `recommended` (`skill: bridge`,
     `reaction: unheard`), plus any reactions, distance change or new dislikes. Use `scripts/passport.py apply` if
     you can run code, else edit by hand. Return the whole file and one line on what changed.
   - Without one: offer once per chat, *"📒 Want me to start a Music Passport so next time I remember what you
     liked?"*
   - End with the ↪ line from `output-style.md`, naming the genre where the path ended.
