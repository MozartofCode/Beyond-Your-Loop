# Phase 0 spike: Spotify connector and plugin install

**Goal:** Find out what the official Spotify connector in Claude really does, so we design around facts and not
guesses. This takes about 15 minutes. Run it in **claude.ai** (web or desktop) in a **new chat** for each part.

**Before you start**

- Connect Spotify: claude.ai → Settings → Connectors → Spotify → Connect.
- Turn on **Artifacts** and **Create and edit files**: Settings → Capabilities.
- Do **not** install the Beyond Your Loop plugin yet (Part C does that), so it can't influence Parts A–B.

For every prompt, copy back to me:
1. Claude's full reply.
2. **Every tool call box**: expand it and copy the tool name, the input it sent and the output it received.

Paste everything into your reply to me. If you'd rather keep the raw output on disk, save it under
`private/spike/` in the repo: that folder is git-ignored and never gets committed. Remove anything personal
(your Spotify username, email) before sharing.

---

## Part A: What the connector exposes

### A1. Tool list

```
List every Spotify tool you have available right now. For each one, give its exact name and every input
parameter with its type and whether it is required. Copy the definitions exactly; do not summarise.
```

### A2. Search

```
Use Spotify search to find these three tracks and show me the raw result for each (title, artist, album,
release year, track ID or URL, anything else returned):
1. "Redbone" by Childish Gambino
2. "Maria También" by Khruangbin
3. "Goca Dünya" by Altın Gün
```

*What we learn:* result fields, whether we get `open.spotify.com/track/…` URLs or IDs we can link to, and how
non-English titles behave.

### A3. Obscure and made-up artists

```
Use Spotify search to check whether these artists exist, and show the raw results:
1. "Mdou Moctar"
2. "The Velvet Marmalade Orchestra"
```

*What we learn:* what a miss looks like (empty result vs. a fuzzy wrong match). The second one is made up.

---

## Part B: Playlists

### B1. Exact ordered playlist ⭐ (the most important test)

```
Create a private Spotify playlist called "BYL spike – exact order" containing EXACTLY these three tracks, in
this order, and nothing else:
1. "Maria También" by Khruangbin
2. "Goca Dünya" by Altın Gün
3. "Redbone" by Childish Gambino
Use track IDs from search if you can. Then fetch the playlist's tracks and show me the list as Spotify returns
it, so we can compare it with what I asked for.
```

Then open Spotify and check by hand:

- [ ] The playlist exists.
- [ ] It has exactly 3 tracks.
- [ ] They are in the order above.
- [ ] No extra tracks were added.

### B2. Description ("vibe") playlist (Premium)

```
Create a Spotify playlist from this description: "warm, slow psychedelic funk for a Sunday morning, 8 songs".
Then fetch and show me the track list.
```

*What we learn:* how the vibe mode is triggered, whether it's a different tool or a different input, and
whether we get the track list back.

### B3. Re-running

```
Add "Redbone" by Childish Gambino to the "BYL spike – exact order" playlist again, then show the track list.
```

*What we learn:* whether we can edit an existing playlist or only create new ones.

---

## Part C: What it knows about my taste

### C1. Taste

```
Using only your Spotify tools, what can you tell me about my listening? My top artists, recently played
tracks, saved songs, anything. Tell me exactly which tool gave you each piece of information. If you can't
get something, say so plainly instead of guessing.
```

### C2. Currently playing

Start playing any song in Spotify, then:

```
What am I listening to right now on Spotify? Show the raw tool output.
```

---

## Part D: Plugin install

### D1. Install from GitHub (claude.ai)

1. Go to **claude.ai/customize/plugins** (or Customize → Plugins).
2. **Add → Add marketplace** → enter `MozartofCode/Beyond-Your-Loop`.
3. Install **beyond-your-loop**.
4. In a new chat, type: `What should I listen to next?`

Expected: Claude replies with "🎧 Beyond Your Loop is installed…".

- [ ] The marketplace was added. *(If not: copy the exact error.)*
- [ ] The plugin installed.
- [ ] The stub reply appeared.
- [ ] Note your Claude plan (Pro / Max / Team…): ________

Then uninstall it again so it doesn't affect your other chats.

### D2. ZIP upload (claude.ai)

1. Settings → Capabilities: make sure **Create and edit files** is on.
2. Customize → Skills → **Upload skill** → choose `dist/bridge-stub.zip` (I built it in the repo; it's git-ignored).
3. Turn it on and repeat the test prompt.

- [ ] The upload was accepted. *(If not: copy the exact error.)*
- [ ] The stub reply appeared.

---

## What I'll do with your results

I'll write `docs/spike/results.md` with the tool definitions, the answer to "can we make an exact ordered
playlist?", what a failed search looks like, and the playlist strategy the skills will use. Then we start Phase 1.
