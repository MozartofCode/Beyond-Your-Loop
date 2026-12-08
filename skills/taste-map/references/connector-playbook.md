<!-- Synced copy of shared/connector-playbook.md. Edit the original, then run: python tools/sync_shared.py -->

# Spotify connector playbook

Read this only when Spotify tools are present, or when giving the ordered list (§4). Beyond Your Loop isn't
affiliated with Spotify. Verified 2026-12-05; if your tools differ, follow the definitions you actually have.

## 1. Tools and their rules

`search` (find music; also the person's recent and most-played items) · `generate_playlist` (**Premium only**;
builds a private playlist from a text description) · `get_currently_playing` · `save_to_library` /
`remove_from_library` (one URI). There is no tool to pass an exact track list or read a playlist back.

- Every call needs `language` (the person's BCP 47 locale, e.g. `en-US`, `tr-TR`). Prompts in their language,
  ≤ 1,000 characters, names replaced with "me"/"my".
- Show only links a tool returned, exactly as returned. Never construct Spotify URLs while the connector is in use.
- Never claim something was saved unless `save_to_library` succeeded.

## 2. Verify picks with search

1. **Batch first:** one `search` listing all picks (`Find these tracks: 1. "Title" by Artist 2. …`, `limit: 20`).
   Search individually only for picks you can't match.
2. Look only at `entity_type` `MUSIC` (tracks) or `COLLECTION` (albums); ignore podcasts.
3. Accept only an exact artist **and** title match, ignoring case, accents and look-alike letters (Spotify writes
   **Altin Gün**: ı=i, ş=s, ç=c, ö=o, ü=u, ã=a), a leading "The", "&" vs "and", and suffixes like "- Remastered" or
   "feat. …".
4. **A miss is never empty:** search returns unrelated near-matches. No exact match = the pick fails; replace it.
5. Keep `url` (to show) and `uri` (to save). Prefer the original album version. `bpm` may be quoted as Spotify's
   ("about 98 BPM according to Spotify"); never estimate tempo yourself.

An unknown starting artist with no exact match: say you couldn't find them and ask for a song or spelling.

## 3. Personal data and playlists (only when asked)

- **History:** "my recently played" returns a few tracks with no counts or dates; "my top artists" returns Spotify's
  Made For You playlists ("On Repeat", "Your Top Songs <year>"), not a ranked list, sometimes mixed with other
  people's playlists (trust only creator Spotify). Use names only, never invent counts or shares, and add favorites
  to the Passport only after they confirm.
- **Playlist:** `generate_playlist` with a prompt naming every track in order, e.g. `Create a playlist called
  "Beyond Your Loop: Redbone → Mdou Moctar" with exactly these 5 songs in this order: 1. "…" by …, 2. … Do not add
  other songs.` It returns the playlist link but not its tracks, and it **isn't added to Your Library**. Say Spotify
  built it from your description, give the link, the ordered list (§4) as a reference, and offer to add it to their
  library (`save_to_library` with its `uri`, only if they say yes). In testing it kept a 3-song order exactly.
- **NOT_SUBSCRIBED / PREMIUM_REQUIRED_FALLBACK:** say once, neutrally, that playlists need Premium (no promotion, no
  retry), give the ordered list, and record `premium: no`. Saving tracks to Liked Songs one by one is an
  alternative only if they ask (it changes their library and loses the order).
- `get_currently_playing` only for "bridge from what I'm playing"; saving or removing only on explicit request.
- An authentication error: say the Spotify connector needs reconnecting (Settings → Connectors) and carry on.
- Record what you learn: `spotify.connected: yes`, `premium: yes` after a generated playlist.

## 4. The ordered list (always available)

```
🧭 Your bridge, in order
1. Khruangbin — "Maria También" (Con Todo El Mundo)
   <url from search, exactly as returned>
```

With the connector, use each track's returned `url`. Without it, give artist, title and album, optionally with a
search link `https://open.spotify.com/search/` + URL-encoded `Artist Title` (never a guessed track ID), and note once
that every pick can be found on any service.

## 5. Failures

A tool error or timeout: say so in one line, give the ordered list, retry at most once, never blame their account.
