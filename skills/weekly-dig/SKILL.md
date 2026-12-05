---
name: weekly-dig
description: One album a week picked from a Music Passport, with short context and 2 questions; next visit collects the reaction and picks the next. Use for a weekly album or "my dig".
license: MIT
metadata:
  version: "0.4.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Weekly dig

One album a week, chosen for this person, with a little context and two questions to listen with. Next time:
hear how it went, update the Passport, choose the next one. A calm habit: **no streaks, no scores, no guilt.**

> Paths like `scripts/…` and `references/…` are relative to this skill's folder. In Claude Code use
> `${CLAUDE_SKILL_DIR}/scripts/…`; in the Claude apps the skill folder is copied into the code sandbox.

References:

- `references/dig-cycle.md`: choosing albums, revisits, reactions, edge cases (**follow it**)
- `references/scheduling.md`: optional weekly reminder setup
- `references/recommendation-rules.md`, `references/output-style.md`: shared rules and layout
- `references/connector-playbook.md`: verifying the album
- `references/passport-schema.md`: reading and updating the Passport

## Flow

### 1. Read the Passport

The dig lives in the Passport (`current_dig`, `digs`, `gaps`, `explored_genres`, `recommended`).

- **Attached or pasted:** read it first. Don't re-ask anything it answers.
- **None:** ask one quick question (*"What's an album you've loved recently, and do you want something close to it or
  quite different?"*), choose from that, and offer to start a Passport so next week works. Mention taste-map
  for a fuller picture.
- **Long gap since `updated`:** "Welcome back!" and carry on. Never mention missed weeks.

### 2. If there's a current dig, collect the reaction first

Ask lightly, all optional, in one message: *"How did **\<album\>** land? A word is plenty (loved, liked, mixed, meh,
not for me), and if you like, your thoughts on the two questions."* Accept "didn't get to it" warmly: keep it as the
current dig, or offer to swap.

Record it (`dig-cycle.md` → *Recording a reaction*), and if their answers say something about taste, update `gaps`,
`dislikes.traits` or `adventurousness` by one notch at most.

### 3. Choose the next album

Follow `dig-cycle.md` → *Choosing*. Usually from `gaps`, neighbors of loved digs, and `explored_genres`. About one
visit in five, if one is due, offer a **revisit** of an album they only half-liked, as an option, never forced.
Verify the album exists (playbook §2: search for the album, or the web). Never invent an album or its tracklist.

### 4. Present it

```
💿 **This week's dig: Artist — *Album* (year)** · ✓ Spotify
<~80 words: where it sits, why *this person* might like it (tie it to their Passport), and how to listen:
start to finish, or the one track to begin with if it's long.>

Two questions to listen with:
1. <about a specific, audible detail: "What is the bass doing on the opening track?">
2. <about their own reaction: "Which track felt closest to something you already love?">
```

The questions are prompts for curiosity, never a quiz. There are no wrong answers.

### 5. Update the Passport and hand off

Set `current_dig` to the new album (`assigned`: today, `questions`: the two questions) and return the whole updated
Passport (`scripts/passport.py apply`, or by hand), with one line on what changed. Remind them briefly to keep it for
next week.

Offer, once, the optional weekly reminder (`scheduling.md`). Don't repeat the offer if they've seen it.

↪ Offer **bridge**: *"Want a bridge from this album to something new? Just say 'bridge from it'."*
