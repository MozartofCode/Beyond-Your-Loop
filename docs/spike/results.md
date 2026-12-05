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

## Part B: playlists ✅ (2026-12-05)

- **B1 (exact order through a description):** `generate_playlist` with "Create a playlist called … with exactly these
  3 songs in this order and no other songs: 1. "Maria También" by Khruangbin, 2. "Goca Dünya" by Altin Gün,
  3. "Redbone" by Childish Gambino." **Succeeded** on Premium. It returned one playlist entity
  (`entity_type: COLLECTION`, its own name "BYL Spike Exact Order" rather than the requested one, `url`, `uri`,
  `is_ai_playlist: true`, `can_edit_items: true`, a generated cover). **It does not return the tracks**, so whether
  it kept exactly those songs in that order can only be checked by opening it in the Spotify app.
- **Checked in the Spotify app: exact match.** The 3 songs, in the requested order, nothing added. One 3-song test
  doesn't prove longer lists always survive, so the reference list stays.
- **The new playlist does not appear in Your Library**, and `search` ("my playlist BYL Spike Exact Order") didn't
  find it either. It opens fine from the returned link. Skills now tell people to open it from the link and offer
  `save_to_library` to add it.
- B2 (a vibe description): expected to work on Premium; same call shape as B1.
- B3 (editing a playlist): **not possible.** No tool for it, even though `can_edit_items` is true (the person can
  edit it in the app).

## Part C: listening history ✅ (2026-12-05)

| Query | What came back |
| --- | --- |
| "my recently played tracks" | 7 tracks (`MUSIC`) with `duration_ms` and `bpm`. **No play counts, no timestamps.** Some items were filtered out for licensing (reported in `explanations`). |
| "my top artists" / "my most played songs" | **Not ranked artists.** Spotify's Made For You playlists ("Your Top Songs 2026", "On Repeat", "Repeat Rewind", mood mixes), whose descriptions carry genre hints ("Also try pop, alternative, indie…"). It can also mix in other users' public playlists with the same name. |

Catalog search worked before signing in; the personal queries needed the connector to be authenticated.

**Conclusion:** the connector gives **names without numbers**. Every number in taste-map still comes from the export
parser or from what's printed on a screenshot. The connector can, with consent, supply names (recent tracks) and point
the person to their "On Repeat" / "Your Top Songs" playlists.

## Part D: plugin install ✅ in Claude Code · ⏳ in claude.ai

- Claude Code: `marketplace add MozartofCode/Beyond-Your-Loop` plus install works; v1.0.0 shows all four skills.
- claude.ai: to be tested by the user.

## Decisions taken

1. Playlists go through `generate_playlist`, with the exact order written into the prompt. The **ordered list with
   search links is always shown as the reference**, because we can't verify what Spotify built.
2. Free accounts get a single neutral "needs Premium" line plus the ordered list.
3. Strict matching rules, including Turkish and other look-alike letters, are in `shared/connector-playbook.md` §2.
4. `bpm` from search may be quoted (attributed to Spotify) on rhythm steps.
5. Listening history via `search` is used only when the person asks, as names only. It returns no counts, and "top
   artists" comes back as Made For You playlists, not a ranked list.
6. `generate_playlist` returns the playlist but not its tracks, so the exact-order reference list stays mandatory.
