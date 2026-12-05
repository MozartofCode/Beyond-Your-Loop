<!-- Synced copy of shared/connector-playbook.md. Edit the original, then run: python tools/sync_shared.py -->

# Spotify connector playbook (shared by every skill)

Beyond Your Loop works **with or without** the official Spotify connector in Claude. This file says how to use it
when it's there, and what to do when it isn't. Beyond Your Loop is not affiliated with Spotify.

> **Verified 2026-12-05** from the connector's own tool definitions and live searches (see `docs/spike/results.md` in
> the repo). If the tools you see differ, **follow the definitions you actually have** and adapt.

## 1. The tools

| Tool | What it does | Account |
| --- | --- | --- |
| `search` | Finds tracks, albums, artists, playlists, podcasts. Can also return the person's recently played, most-played and liked items, and recommendations | Free or Premium |
| `generate_playlist` | Makes a **private playlist from a text description**. There is **no** way to pass an exact track list, and no tool to read a playlist back | **Premium only** |
| `get_currently_playing` | What's playing right now | Free or Premium |
| `save_to_library` / `remove_from_library` | Save or remove one item by its Spotify URI | Free or Premium |

The connector's own rules, which you must follow:

- **Every call needs `language`:** the person's BCP 47 locale (`en-US`, `tr-TR`, `pt-BR`…).
- Write prompts **in the person's language**, at most 1,000 characters.
- Replace names or usernames with "me" or "my".
- **Only show links the tool returned. Never construct Spotify URLs while the connector is in use.**
- Never fabricate or alter names, metadata or links. Don't claim something was saved unless `save_to_library`
  succeeded.

If no Spotify tools are present, `connected = unknown` for this chat. Use the **no connector** path (§5), and don't
ask the person to connect unless they want a playlist made for them.

## 2. Verify a track or album (search)

For every pick:

1. Call `search` with `prompt: "\"<Title>\" by <Artist>"` and `limit: 3`–`5`. For an album: `"<Album>" album by
   <Artist>`.
2. Look only at results with `entity_type: "MUSIC"` (tracks) or `"COLLECTION"` (albums). Ignore podcast episodes.
3. **Accept only if** the artist matches **and** the title matches. When comparing:
   - Ignore case, accents and look-alike letters: Spotify writes **Altin Gün** for Altın Gün (`ı` = `i`, `ş` = `s`,
     `ç` = `c`, `ö` = `o`, `ü` = `u`, `ã` = `a`…).
   - Ignore a leading "The", and treat "&" and "and" as the same.
   - Ignore suffixes like "- Remastered 2011", "(Live)" or "feat. …".
4. **A miss does not come back empty.** Search returns the nearest unrelated things (for a made-up band it returned
   "Marmalade" and "The Velvet Alley"). If nothing matches exactly, the pick **fails**: replace it and verify the
   replacement.
5. Prefer the original album version over a single, remaster or compilation when there's a choice. Note the
   `parent.name` (album).
6. Keep the result's `url` (the link to show, exactly as returned) and `uri` (for saving).
7. Results also include `duration_ms` and sometimes `bpm`. You may use these numbers, attributed to Spotify ("about
   98 BPM according to Spotify"), for example on a `rhythm` step. Never estimate a tempo yourself.

To save calls, you may search several picks at once ("Find these tracks: 1. … 2. …", `limit: 20`). Then verify each
one strictly as above, and search individually for any you can't match.

**Unknown or obscure artist** (a user's favorite): search for the artist. No exact match → don't invent anything.
Say you couldn't find them and ask for a song title or spelling.

## 3. Listening history (only when asked)

Use this **only** when the person asks ("use my Spotify", "what have I been playing?") or agrees to it in taste-map.
Say what you're fetching before you do it. What `search` actually returns (tested 2026-12-05):

- **"my recently played tracks"** → a handful of tracks (names, artists, `duration_ms`, `bpm`). **No play counts and
  no timestamps.**
- **"my top artists" / "my most played"** → **not a ranked list.** Spotify's Made For You playlists ("Your Top Songs
  <year>", "On Repeat", "Repeat Rewind", mood mixes). Their descriptions may hint at genres. Results can also include
  *other users'* public playlists with the same name: only trust items whose creator is Spotify.

So:

- Use what comes back as **names only**. Never invent play counts, ranks or percentages. Never turn a playlist
  description's genre hints into shares.
- You may link the person's "On Repeat" or "Your Top Songs" playlist (the `url` as returned) and ask them to tell you
  which artists in it they love.
- Don't put raw history in the Passport. Add favorites only after the person confirms them.
- If personal queries fail with an authentication error, say the Spotify connector needs reconnecting
  (Settings → Connectors) and carry on without it.

## 4. Make a playlist (Premium only)

Only when the person asks ("make it a playlist").

1. Call `generate_playlist` with a prompt in their language that names every track in order. For example:
   `Create a playlist called "Beyond Your Loop: Redbone → Mdou Moctar" with exactly these 5 songs in this order:
   1. "I'd Rather Be with You" by Bootsy's Rubber Band, 2. … Do not add other songs.`
2. **Be honest about the limits.** Spotify builds generated playlists itself. In testing it kept an exact 3-song list
   in order, but that isn't guaranteed for every list, and it may give the playlist its own name. The response is the playlist (`name`, `url`, `uri`) **without its tracks**, and
   there's no tool to read it back. Show the link it returned and say:
   *"Spotify made this from my description, so give it a quick look. Here's the exact order as a reference:"*,
   followed by the ordered list (§5).
   **The playlist is not added to Your Library**, and `search` can't find it afterwards. Tell the person to open it
   from the link. Offer to add it to their library with `save_to_library` (the playlist's `uri`), and do it only if
   they say yes.
3. If the response says **NOT_SUBSCRIBED** or **PREMIUM_REQUIRED_FALLBACK** (a Free account):
   - Say once, neutrally, that making playlists needs Spotify Premium. Don't promote it, and don't retry.
   - Give the ordered list.
   - Record `listener.spotify.premium: no` if they have a Passport.
4. **Exact alternative, only on request:** you can save each verified track to their **Liked Songs** with
   `save_to_library`, one URI at a time. Say that this changes their library and won't keep the order. Never do it
   unprompted.

Record what you learn in the Passport: `listener.spotify.connected: yes`, and `premium: yes` once a playlist was
generated, or `no` after NOT_SUBSCRIBED.

## 5. The ordered list (always available)

```
🧭 Your bridge, in order: add these to a playlist in this order
1. Khruangbin — "Maria También" (Con Todo El Mundo)
   https://open.spotify.com/track/…          ← with the connector: the url exactly as search returned it
2. Altın Gün — "Goca Dünya" (On)
```

- **With the connector:** use each track's `url` from search, exactly as returned.
- **Without the connector:** give artist, title and album. You may add a Spotify search link built from the artist
  and title (`https://open.spotify.com/search/` + URL-encoded `Artist Title`). It can't point to the wrong track. Never
  guess a track ID.
- Mention once that each artist and title can be found on any streaming service.

## 6. Other tools

- `get_currently_playing`: for "bridge from what I'm playing now". Only when asked. Say "This is playing on
  Spotify".
- `save_to_library` / `remove_from_library`: only on an explicit request ("save the album").

## 7. Failures

If a tool errors or times out, say so in one line and carry on with the ordered list. Don't retry more than once.
Don't blame the person's account.
