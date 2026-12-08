---
name: weekly-dig
description: One album a week from a Music Passport, with short context and 2 questions; the next visit takes the reaction and picks the next. Use for "my weekly dig", a weekly album, or dig reactions.
license: MIT
metadata:
  version: "1.0.0"
  passport_version: "1"
  plugin: beyond-your-loop
---

# Weekly dig

One album a week, chosen for this person, with a little context and two questions to listen with. Next time: hear
how it went, update the Passport, choose the next one. A calm habit: **no streaks, no scores, no guilt.**

**Read only what this chat needs** (paths relative to this skill's folder; `${CLAUDE_SKILL_DIR}` in Claude Code),
read them **all in one step** (one command or several reads at once), and don't reread files already
read in this chat:
- Always: `references/dig-cycle.md`, `references/recommendation-rules.md`, `references/output-style.md`,
  `references/passport-schema.md`.
- Spotify tools present: `references/connector-playbook.md`.
- Only if they ask about reminders: `references/scheduling.md`.

## Flow

1. **Read the Passport** (attached, or from earlier in this chat). Ask nothing it answers. Long gap since
   `updated`? Just "Welcome back!"
   - No Passport: ask one question (*"What's an album you've loved recently, and should this one be close to it or
     quite different?"*), pick from that, and offer to start a Passport so next week works.
2. **If there's a `current_dig`, collect the reaction first**, lightly and all optional: *"How did **\<album\>**
   land? A word is plenty (loved, liked, mixed, meh, not for me)."* "Didn't get to it" is fine: keep it, or swap.
   Record it (`dig-cycle.md` → *Recording a reaction*); adjust `gaps`, `dislikes.traits` or `adventurousness` by one
   notch at most if their words say something about taste.
3. **Choose the next album** (`dig-cycle.md` → *Choosing*): their last reaction decides the direction before any
   gap does. Verify it exists with one search. Never invent an album or its tracklist.
4. **Present it** in about 100 words:

   ```
   💿 **This week's dig: Artist — *Album* (year)** · ✓ Spotify
   <2–3 sentences: where it sits, why *this person* might like it (tie it to their Passport), and where to start
   if it's long.>

   Two questions to listen with:
   1. <a specific, audible detail: "What is the bass doing on the opening track?">
   2. <their own reaction: "Which track felt closest to something you already love?">
   ```

   The questions are prompts for curiosity, never a quiz.
5. **Passport and next step.** Set `current_dig` (`assigned`: today, `questions`: the two questions), return the
   whole file with one line on what changed, and remind them once to keep it for next week. End with the ↪ bridge
   line from `output-style.md`.
