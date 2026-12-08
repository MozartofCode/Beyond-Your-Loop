# Privacy note

Beyond Your Loop is a set of instructions (plus, in the GitHub version, small scripts) that run **inside Claude**. It has **no server, no
database, no analytics and no API keys**. The plugin's authors never see your data.

## What data is used, and where it goes

| Data | When | Where it's processed | What reaches the conversation |
| --- | --- | --- | --- |
| Artists and songs you type | Always | In your chat | What you typed |
| Spotify data export (ZIP or JSON) | If you upload it | Code in Claude's **code sandbox** ("Create and edit files") | A short summary of counts (top artists, hours, years, skip rate). Never your raw history |
| Spotify connector | If you've connected it | Spotify's connector, called by Claude | Search results for tracks Claude checks; your recent or top music **only if you ask**; playlists you ask for |
| Your Music Passport | If you attach or paste it | In your chat | Its contents (taste only) |

Your chats, uploads and connector use are covered by **Anthropic's** privacy policy and settings, and your Spotify data
by **Spotify's**. This plugin adds no other place your data goes.

## What the export reader does

There are two versions, and both follow the same rules:

- **Installed from GitHub:** a bundled script, `skills/taste-map/scripts/parse_export.py`, short and readable.
- **Installed from Claude's plugin directory:** no bundled script. Claude writes that code itself in its sandbox,
  following the written rules in `directory/beyond-your-loop/skills/taste-map/references/export-formats.md`.

In summary:

- It **opens only** listening-history files (`Streaming_History_Audio_*.json`, `StreamingHistory_*.json`,
  `endsong_*.json`) and `YourLibrary.json`. Other files in your export (user data, payments, search queries,
  inferences, voice input, messages) are **never opened**.
- As it reads each play, it keeps only time, artist, track, album, duration and skip info. It **drops** `ip_addr` /
  `ip_addr_decrypted`, `user_agent_decrypted`, `username`, `conn_country`, `platform` and `offline_timestamp`
  immediately, and never stores or prints them. The summary lists which of these it found and dropped.
- It outputs **counts only** (a few kilobytes), and Claude is instructed never to print raw rows.
- The bundled script is tested with synthetic data, including checks that no private value ever appears in its
  output (`tests/test_parse_export.py`).

## What the Passport holds

Favorites, dislikes, adventurousness, recommended tracks and your reactions, genres explored, and your weekly album.
It must never contain your email, username, location or raw listening history. Open it in any text editor to see
exactly what's there.

## Before you upload an export

Your Spotify export is your personal data. Please read Spotify's current terms and policies about using your data
with AI tools, and decide for yourself:

- [Spotify Privacy Policy](https://www.spotify.com/legal/privacy-policy/)
- [Spotify User Guidelines](https://www.spotify.com/legal/user-guidelines/)
- [Understanding your data (Spotify support)](https://support.spotify.com/article/understanding-your-data/)
- For developers: [Spotify Developer Policy](https://developer.spotify.com/policy/)

You can always use Beyond Your Loop **without** an export by typing a few artists instead.

## For contributors

- **Never commit real listening data.** `.gitignore` blocks common export file names and `private/`. Test fixtures
  must be synthetic: made-up names, documentation-range IP addresses (`192.0.2.x`, `198.51.100.x`, `203.0.113.x`),
  and `.invalid` emails. A test enforces this.
- To check a new export format, use `inspect_export.py`, which prints field names and value *types*, never values.
