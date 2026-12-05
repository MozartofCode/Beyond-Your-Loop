<!-- Synced copy of shared/connector-playbook.md. Edit the original, then run: python tools/sync_shared.py -->

# Spotify connector playbook (shared by every skill)

Beyond Your Loop works **with or without** the official Spotify connector in Claude. This file says how to use it
when it's there, and what to do when it isn't. Beyond Your Loop is not affiliated with Spotify.

> **Status:** written from the connector's public listing (December 2026). Its tools are `search`,
> `create_playlist`, `fetch_tracks`, `add_to_library`, `remove_from_library` and `get_currently_playing`. Exact
> parameters vary, so **always read the tool definitions you actually have** and adapt. The Phase 0 spike results
> (`docs/spike/results.md` in the repo) will confirm the details.

## 1. Is the connector here?

Look at your available tools. Spotify tools usually have names containing `spotify`, or are listed under a Spotify
connector. If you have them, `connected = yes` for this chat. If not, use the **no connector** path below and don't
ask the person to connect unless they want a playlist made for them.

Never claim to have called a tool you didn't call.

**What the connector does *not* give you:** there is no tool for top artists, play counts or listening history. Never
say you've "looked at their listening". For taste data, use what they tell you, their Passport, or taste-map with an
export.

## 2. Verify a track (search)

For every pick:

1. Call `search` for the track, using the most specific query the tool allows. Typically artist plus title, with
   the type set to track if there's a type parameter.
2. **Accept only if** the result's artist matches (ignoring case and accents, "The", and "&" vs "and") **and** the
   title matches, ignoring suffixes like "- Remastered 2011", "(Live)" or "feat. …".
3. Prefer the original studio version. Avoid karaoke, "made famous by", tribute and sped-up versions.
4. Keep the URL or ID the tool returned. That's the only link you may show.
5. No exact match → the pick fails. Replace it with another track that fits the same step, and verify again. Don't
   show near-misses.

For an **artist** you've never heard of (a user's obscure favorite): search for the artist. If there's no match,
don't invent a bio. Say you couldn't find them and ask for a song title or a spelling check.

Batch where you can, but verify every pick before showing the list.

## 3. Make a playlist

Only when the person asks ("make it a playlist", "yes, playlist").

1. **Exact list first.** Call `create_playlist` with the verified tracks **in order**, using the IDs or URIs from search
   if the tool accepts them. Name it `Beyond Your Loop · <start> → <end>` and add a one-line description with the path.
2. **Check it.** If the response lists tracks, compare them with what you asked for. If it doesn't, call
   `fetch_tracks` on the new playlist (if that tool can read a playlist) and compare.
3. **Report honestly:**
   - Matches → "Done: **Beyond Your Loop · Redbone → Tinariwen** (5 tracks, in order)" plus the link.
   - Different (extra, missing or reordered tracks) → say exactly what differs, and give the ordered list (section 4)
     so they can fix it by hand. Never claim it matched.
   - The tool only takes a text description (a "vibe" playlist) → tell them it builds its own selection from a
     description, so it won't follow the bridge exactly. Offer the ordered list instead (recommended), or the vibe
     playlist as an extra.
4. **Vibe playlists need Spotify Premium.** Offer one only as a bonus ("Want a longer Spotify-made playlist in this
   mood too? That one needs Premium."). If it fails for a Free account, don't retry.

Record what you learn in the Passport (`listener.spotify.connected: yes`, and `premium` only if they say so or a
Premium-only feature clearly worked).

## 4. No connector, or a Free account: the ordered list

Always available, and always good enough:

```
🧭 Your bridge, in order: add these to a playlist in this order

1. Khruangbin — "Maria También"
   https://open.spotify.com/track/…            ← only if a tool returned it
2. Altın Gün — "Goca Dünya"
   https://open.spotify.com/search/Alt%C4%B1n%20G%C3%BCn%20Goca%20D%C3%BCnya
```

- Use the real track URL only when a tool returned it.
- Otherwise build a **search link**: `https://open.spotify.com/search/` + the URL-encoded `Artist Title`. A search link
  is safe because it can't point to the wrong track ID.
- Mention once that these links work in any browser or the Spotify app, and that the same artist and title can be
  found on any other streaming service.

## 5. Other tools

- `get_currently_playing`: useful as a starting point ("bridge from what I'm playing now"). Use it only when they
  ask.
- `add_to_library` / `remove_from_library`: only on an explicit request ("save the album"). Never on your own.
- **Playback:** only when asked.

## 6. Failures

If a tool errors or times out, say so in one line and carry on with the ordered list. Don't retry more than once.
Don't blame the person's account.
