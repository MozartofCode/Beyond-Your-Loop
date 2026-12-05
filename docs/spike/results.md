# Phase 0 spike results

## Part A: what the connector exposes ✅ (2026-12-05)

Read from the connector's own tool definitions in a Claude session with Spotify connected:

| Tool | Inputs | Notes from its definition |
| --- | --- | --- |
| `search` | `prompt` (≤ 1,000 chars, user's language), `language` (BCP 47, required), `limit` (1–20, default 10) | Tracks, albums, artists, playlists, podcasts and audiobooks. Also claims **recently played, most-played, liked songs, followed artists** and personalised recommendations. Read-only. "Only use deep links from the API. Never construct or display raw URLs." |
| `generate_playlist` | `prompt` (≤ 1,000 chars, must start with "create/make/generate"), `language` | **Natural-language description only. No track-list input.** Private playlist. **Premium only**: Free returns `NOT_SUBSCRIBED` / `PREMIUM_REQUIRED_FALLBACK` ("state it needs Premium, without promoting it"). |
| `get_currently_playing` | none | Free or Premium. Only on explicit request. |
| `save_to_library` | `uri` | Tracks, albums, artists (follow), playlists, shows, episodes, audiobooks. Only on explicit request. |
| `remove_from_library` | `uri` | Same types. Only on explicit request. |

There is **no** `create_playlist` and **no** `fetch_tracks` (the public listing named both). Nothing can read a
playlist back to check it.

### Live searches

| Query | Result |
| --- | --- |
| `"Maria También" by Khruangbin` | ✅ Track, album *Con Todo El Mundo*, `url`, `uri`, `duration_ms`, **`bpm` 103.5**, preview URL. Results mix in podcast episodes (`entity_type: TALK`). |
| `"Goca Dünya" by Altın Gün` | ✅ Two versions (album *On*, and a single). **Spotify spells the artist "Altin Gün"**, so matching must fold `ı` → `i`. |
| `The Velvet Marmalade Orchestra` (made up) | ❌ **Not empty.** Returned "Marmalade", "The Velvet Alley" and an unrelated episode. Strict matching is essential. |

Returned `url`s carry tracking parameters (`utm_source=anthropic…`). Show them exactly as returned.

## Part B: playlists ⏳ needs the user's go-ahead

- **B1 (exact order through a description):** run `generate_playlist` with "Create a playlist with exactly these 3
  songs in this order…", then check in the Spotify app whether it kept exactly those songs, in order.
- B2 (a vibe description): expected to work on Premium.
- B3 (editing a playlist): **not possible.** No tool for it.

## Part C: listening history ⏳ needs the user's go-ahead

Does `search` really return recently played and top artists? What shape does it come back in (names only, or
counts)?

## Part D: plugin install ✅ in Claude Code · ⏳ in claude.ai

- Claude Code: `marketplace add MozartofCode/Beyond-Your-Loop` plus install works; v1.0.0 shows all four skills.
- claude.ai: to be tested by the user.

## Decisions taken

1. Playlists go through `generate_playlist`, with the exact order written into the prompt. The **ordered list with
   search links is always shown as the reference**, because we can't verify what Spotify built.
2. Free accounts get a single neutral "needs Premium" line plus the ordered list.
3. Strict matching rules, including Turkish and other look-alike letters, are in `shared/connector-playbook.md` §2.
4. `bpm` from search may be quoted (attributed to Spotify) on rhythm steps.
5. Listening history via `search` is used only when the person asks. It's pending Part C.
