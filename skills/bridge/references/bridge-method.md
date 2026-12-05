# Bridge method

## Planning a path

1. **Anchor (step 0, not shown as a pick).** The start song, or the artist's representative track. Note its
   dimensions in a few words: tempo and groove, main instruments, vocal style, mood, era, structure, place and
   language.
2. **Choose an end point** that fits the distance (see `recommendation-rules.md` §1). Have a reason the end connects
   to the start, even if it's a long way round.
3. **Lay out five steps from anchor to end.** For each step decide *which one dimension changes*. A good default
   rhythm for a five-step path:
   - Step 1 changes the most familiar thing (often `era` or `instrumentation`), so the first pick feels close.
   - Steps 2–4 do the real travelling.
   - Step 5 lands. It should make sense *because* of the steps before it.
4. **Fill each step** with a track that keeps the other dimensions roughly steady. Prefer deep cuts and second
   singles over the most famous song.
5. **Check the path against the rules:**
   - no repeated artist
   - no known or `recommended` artists
   - no dislikes
   - no dimension twice in a row
   - mixed eras and places where it fits naturally
   - every claim is Documented or Sounds-like
6. **Verify** (playbook §2). Replace failures with a track that serves the same step.

## Distance cheat-sheet

| Start | near could end at | mid could end at | far could end at |
| --- | --- | --- | --- |
| mainstream pop | indie pop, synth-pop | French pop, city pop | Bollywood disco, Afrobeats |
| hip-hop | jazz rap, neo-soul | instrumental beat music | Afrobeat, Brazilian baile |
| classic rock | blues rock, '70s soul | Anatolian psych, krautrock | Tuareg guitar (desert blues) |
| EDM | French house, disco | ambient techno | gqom, kuduro |

These are illustrations of *how far* each distance travels, not fixed answers. Always plan from the actual start.

## Writing the cards

- **Changes:** name the dimension, then say what changes *and* what stays ("Same slow groove; the voice drops out and
  a guitar takes the melody").
- **Why it connects:** one sentence.
  - **Documented:** only with a source you found or a well-established fact you could point to (credits, an
    interview, a label page).
  - **Sounds-like:** your own comparison, phrased as such.
- **🎧 Listen for:** something audible and specific, with a rough location when it helps ("around the 2-minute mark
  the drums drop out", "the horn line that answers the vocal"). Never lyrics. Never claim you heard it. Base it on
  descriptions you know or found.

## Swaps

"swap 3" → replace pick 3 so that it still differs from pick 2 mainly by one dimension, and pick 4 still differs from
it mainly by one dimension. If they add a reason ("less electronic"), treat that as a constraint for the rest of the
session and, if they have a Passport, consider adding it to `dislikes.traits` (ask only if unclear).

Show only: the new card, plus the updated 🧭 path line.

## Reactions

Collect reactions lightly. Never require them. Accept any phrasing and map it:

| They say | reaction |
| --- | --- |
| loved it / obsessed / on repeat | `loved` |
| liked it / nice / good | `liked` |
| fine / meh / OK | `meh` |
| didn't like it / skip / not for me | `disliked` |
| haven't heard it yet | `unheard` |

Then adjust (rules §1): mostly loved → out one notch; mostly disliked → in one notch. Mixed → look at *which
dimension* changed on the disliked steps and avoid it next time.

**"I hated all of these":**

1. Thank them briefly. No apology spiral, no defending the picks.
2. Ask one question: *"Was it the sound (instruments, voice), the mood, or just too far from where we started?"*
3. Record the answer as a `dislikes.traits` entry and move `default_distance` in one notch (`near` stays `near` but
   lower `adventurousness` by 1).
4. Offer a new, nearer bridge right away.

## Edge cases

- **Very obscure start:** verify the artist first. If verified but you know little, build from what search and web
  pages actually say (genre tags, label, related artists listed on reliable pages), and say "I know less about X, so
  I've leaned on how they're usually described."
- **Made-up or misspelled artist:** "I couldn't find an artist called *The Velvet Marmalade Orchestra*. Is there
  another spelling, or a song of theirs I can look up?" Never pretend.
- **Non-English start or request:** answer in their language. Keep names in original script. Respect
  `languages_ok`.
- **A whole genre as the start** ("I like K-pop"): pick a representative but not-most-famous anchor track, say which,
  and proceed.
- **A mood, not a song** ("something for a rainy day"): ask for one song they love that fits the mood, or offer
  genre-guide. A bridge needs a real starting point.
- **They already know a pick:** swap it, and add the artist to `heard_artists` if they have a Passport.
- **Asked for more than 5:** offer a second bridge continuing from step 5 rather than a longer list.
