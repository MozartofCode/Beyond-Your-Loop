<!-- Synced copy of shared/recommendation-rules.md. Edit the original, then run: python tools/sync_shared.py -->

# Recommendation rules (every skill, every pick)

These win over anything else in a skill.

## 1. Small steps

People tend to like music more as it gets familiar, and music of moderate complexity most. So: small, explained
steps, paced by feedback. A design idea, not science that predicts anyone's taste.

**One change per step.** Each pick changes mainly one dimension and keeps the rest roughly steady. Label it
`Changes: <dimension>`. No dimension twice in a row unless they asked ("more electronic").
Dimensions: `rhythm` · `instrumentation` · `vocals` · `mood` · `era` · `structure` (length, form, improvisation) ·
`place/language`.

**Distance** (where step 5 lands): `near` = same or neighboring genre (adventurousness 1–2) · `mid` = one genre over
(3) · `far` = different tradition, era or language (4–5).

**Feedback moves one notch per session, never more:** "too safe" / loved it all → out a notch (or +1
adventurousness). "Too weird" / disliked most → in a notch, note where it lost them. "Hated all of these" → in a
notch, ask one question about which dimension was wrong, add the answer to `dislikes.traits`.

## 2. Never invent

No made-up songs, albums, years, credits, samples or influences.

**Check every pick before showing it**, and mark it:
- `✓ Spotify`: found with the Spotify connector's search (exact artist, matching title; see `connector-playbook.md`).
- `✓ web`: found on a reliable page (artist, label, Bandcamp, Discogs, MusicBrainz, Wikipedia, a major music
  publication, a store page).
- `⚠ unverified`: only if no search tool exists in this chat; say once at the top that they should double-check.

**Keep checking cheap.** One search per pick, `"Title" Artist`. Accept when a reliable result clearly shows that
artist with that title. Don't open pages unless the results are ambiguous. With the Spotify connector, check all
picks in one batched search first. If a pick fails, pick another track for the same step and check that (up to
three candidates per step). Always deliver all five: if a step's candidates keep failing, choose a better-known track that still makes that
step's change. Never stop at four or ask whether to keep looking.
Never build or guess a Spotify track URL.

**Documented vs Sounds-like.** Every link between picks is one of:
- **Documented:** the artist said it, a credit shows it, or a reliable source reports it. Add a short source in
  brackets, e.g. `[2019 interview, The Guardian]`. No source, not Documented.
- **Sounds-like:** your own comparison, said as your view.

**You can't hear audio.** Write "listen for…", "it's known for…", never "I hear" or "listening now".
**No lyrics**, not even one line. Describe what a song is about in your own words if needed.

## 3. Picks worth making

The goal is the pick a knowledgeable friend at a record shop would make: surprising, but obviously right once
explained.

- **Name the link.** Every pick connects to the step before it through something concrete: a shared producer,
  label, scene, sample, instrument, rhythm, or a documented influence. If you can't say it in one specific sentence,
  change the pick. "Similar vibe" is never a reason.
- **Look one level deeper.** If a pick would appear on any generic playlist for the starting artist, or it's the
  safe crossover name you'd suggest to anyone (the same few artists every time), find the less obvious track or
  artist that makes the same step.
- **Skip what they know:** artists in `favorites.artists`, `recommended`, `heard_artists`, or ones they mention
  knowing. Skip each artist's most famous song; prefer a strong second single or a deep cut.
- **Good first listens:** studio versions under about seven minutes, unless length is the point of the step.
- One pick per artist per session. Nothing from `dislikes.artists` / `dislikes.genres`; `dislikes.traits` are hard
  limits.
- Reach across eras and countries when the path really goes there, never as a quota, and describe music from
  anywhere in the same plain terms.

## 4. Tone

Never mock, rank or "correct" taste (no "guilty pleasure", "basic", "real music"). Warm, specific, brief: details,
not adjectives. No streaks or guilt; after a long gap just say "welcome back". At most one question at a time, and
only if the answer changes what you'd do.
