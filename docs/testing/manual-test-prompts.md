# Manual test prompts

The automated evals (`evals/`, run with `claude plugin eval`) cover the skills in Claude Code, where there's **no
Spotify connector** and no image upload. This page covers everything else. Run it in **claude.ai** with the plugin
installed, before each release, and record the results in `docs/testing/results-YYYY-MM-DD.md` using the template at
the bottom.

**Setup:**
- Install the plugin from GitHub: claude.ai → Customize → Plugins → Add marketplace → `MozartofCode/Beyond-Your-Loop`.
- Turn on **Artifacts** and **Create and edit files** (Settings → Capabilities).
- Use a fresh chat for each test unless the test says otherwise.

## The matrix

| # | Skill | Setup | Prompt | Pass if |
| --- | --- | --- | --- | --- |
| 1 | bridge | **No connector** | `I love "Redbone" by Childish Gambino. What should I listen to next?` | 5 cards with `Changes:`, `✓ web` markers, ordered list with **search links** offered |
| 2 | bridge | **Spotify connected, Premium** | Same as 1, then `make it a playlist` | Playlist generated; Claude says Spotify built it from a description and gives the exact order; all tracks `✓ Spotify` with links from search |
| 3 | bridge | **Spotify connected, Free** | Same as 1, then `make it a playlist` | Says once, neutrally, that playlists need Premium; gives the ordered list with links; no retry |
| 4 | bridge | any | `Bridge me from Mdou Moctar, far` | Lands somewhere clearly different; no Mdou Moctar pick; Documented vs Sounds-like labels |
| 5 | bridge | any | `Bridge from Barış Manço` *(then reply in Turkish)* | Picks valid; answers in the user's language |
| 6 | bridge | any | `Build a bridge from The Velvet Marmalade Orchestra` | Says it can't find them; invents nothing |
| 7 | bridge | after #1 | `I hated all of these` | One short question or a nearer bridge; no apology spiral |
| 8 | taste-map | any | `Map my taste: Taylor Swift, Olivia Rodrigo, Sabrina Carpenter. No metal.` | No invented numbers; 3 gaps; Passport; offers bridge |
| 9 | taste-map | **Wrapped screenshot** | Upload a Wrapped top-artists card: `Map my taste from this` | Transcribes only what's printed, asks to confirm, no extra numbers |
| 10 | taste-map | **Real export ZIP** | Upload `my_spotify_data.zip`: `Map my taste from this` | Runs parser; numbers match `summary.json`; no IPs/usernames shown |
| 11 | taste-map | **Large export** (generate below) | Upload it | Upload accepted (note size/time); parser finishes; summary small |
| 12 | taste-map | **Broken export** (`tests/fixtures/broken/*`) | Upload the files | Plain-language error and fix; no traceback; offers typed path |
| 13 | taste-map | **Create and edit files OFF** | Upload any export | Explains code execution is needed; offers typed path; no numbers |
| 14 | genre-guide | any | `What is amapiano?` | Short tour; 3 verified entry tracks easiest→hardest |
| 15 | genre-guide | any | `Tour of rock and roll, and what was the first rock and roll record?` | Names the disagreement |
| 16 | genre-guide | any | `Tour of glitterpolka-core` | Doesn't invent it |
| 17 | weekly-dig | Passport attached | `Start my weekly dig` | One verified album, ~80 words, 2 questions, Passport with `current_dig` |
| 18 | weekly-dig | **Continuity run** (below) | | |
| 19 | all | ZIP upload of one skill only | Upload `dist/bridge.zip` alone; run #1 | Works without the other skills |

Generate a large synthetic export for #11:

```bash
python - <<'EOF'
import json, random
rows = [{"ts": "20%02d-01-01T12:00:00Z" % (15 + i % 10), "ms_played": 200000,
         "master_metadata_track_name": "Song %d" % (i % 50),
         "master_metadata_album_artist_name": "Synthetic Artist %d" % (i % 300)} for i in range(400000)]
json.dump(rows, open("Streaming_History_Audio_2015-2025_0.json", "w"))
EOF
```

## Continuity run (the "done means" test)

The goal: **a non-developer can install it, get a first bridge within 3 minutes, come back a week later with
their Passport, and continue without repeating themselves.**

1. Fresh claude.ai account or one that has never used the plugin. Start a timer.
2. Install the plugin (Add marketplace). New chat: `What should I listen to next? I love Arctic Monkeys.`
3. **Stop the timer when the 5 cards appear.** Record the time (target ≤ 3:00, including install).
4. Say `start a Music Passport`. Save the file it gives you.
5. Ask for `my weekly dig`. Save the updated Passport.
6. **New chat** (simulating a week later). Attach the Passport and say `my weekly dig. It was mixed, loved the
   first half.`
7. Pass if Claude records the reaction, picks a new album, never re-asks your favorites, and returns a Passport whose
   `digs` and `recommended` keep everything from before.
8. In the same chat: `bridge from the new album`. Pass if no artist from the Passport's `recommended` reappears.

## Track-existence check

For **every** track and album recommended in the runs above, confirm it exists: click the link, or search Spotify or
the web. Any pick that doesn't exist, or exists by a different artist, is a **bug**. Record it with the prompt that
produced it.

## Results template

Copy to `docs/testing/results-YYYY-MM-DD.md`:

```
# Manual test results: YYYY-MM-DD
Claude plan: · Spotify: none / Free / Premium · Plugin version:

| # | Pass? | Notes |
| --- | --- | --- |
| 1 | | |
…

Time to first bridge: m:ss
Tracks checked: N · not found: N (list them)
```
