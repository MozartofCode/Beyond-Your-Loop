<p align="center">
  <img src="docs/assets/banner.svg" alt="Beyond Your Loop: grow your music taste one small step at a time, and understand what you're hearing." width="100%">
</p>

<p align="center">
  <a href="https://github.com/MozartofCode/Beyond-Your-Loop/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/MozartofCode/Beyond-Your-Loop/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-3F6E8C">
  <img alt="Claude plugin" src="https://img.shields.io/badge/Claude-plugin-D9773A">
  <img alt="No API keys" src="https://img.shields.io/badge/API%20keys-none-8C4A7A">
</p>

**Beyond Your Loop** is a free, open-source plugin for Claude that helps you get out of your listening loop without
getting lost. Tell it a song you love and it builds a **bridge**: five tracks that each change just *one* thing (the
rhythm, the instruments, the voice, the mood, the era), with why each one connects and one thing to listen for.
A small file called your **Music Passport** remembers what you liked, so next week you pick up where you left off.

It is not another playlist generator. The explanations are the point.

> Beyond Your Loop is an independent project. It is **not affiliated with, endorsed by, or sponsored by Spotify.**
> It works with or without the Spotify connector in Claude.

---

## What it looks like

```
🧭 Childish Gambino → Bootsy's Rubber Band → Funkadelic → Khruangbin → Altın Gün → Mdou Moctar
   near → mid · start: "Redbone" · changes: era, vocals, era, place/language, structure

**1 · Bootsy's Rubber Band — "I'd Rather Be with You"** · ✓ Spotify
Changes: *era*. Back to 1976: the same slow, falsetto-led funk.
Why it connects: Documented: "Redbone" is widely reported to be built on this song.
🎧 Listen for: the bass sliding between notes under the vocal.
…
```

See full example conversations in [`docs/examples/`](docs/examples).

## The four skills

| Skill | Say something like… | You get |
| --- | --- | --- |
| 🗺️ **taste-map** | *"Map my taste"* (type artists, share Wrapped screenshots, or upload your Spotify data export) | A plain-language taste profile, three gaps worth trying, and your Music Passport |
| 🧭 **bridge** | *"I love 'Redbone'. What should I listen to next?"* | Five tracks, one change at a time, each with why it connects and what to listen for |
| 📚 **genre-guide** | *"What is bossa nova? Where do I start?"* | A two-minute tour: origins, key artists, three entry tracks from easiest to hardest |
| 💿 **weekly-dig** | *"My weekly dig"* | One album a week with context and two questions; next time, your reaction shapes the next pick |

They hand off to each other: **taste-map → bridge → genre-guide → weekly-dig → bridge**.

```mermaid
flowchart LR
  T["🗺️ taste-map<br/>who you are musically"] --> B["🧭 bridge<br/>five small steps out"]
  B --> G["📚 genre-guide<br/>understand where you landed"]
  G --> W["💿 weekly-dig<br/>one album a week"]
  W --> B
  P[("📒 Music Passport<br/>favorites · dislikes · reactions")] -.read & update.- T & B & G & W
```

## Install

You need a Claude account. Plugins in the Claude apps need a **paid plan**. Uploading single skills works on any
plan with **Create and edit files** turned on (Settings → Capabilities).

### Option 1: Claude apps (claude.ai or desktop), recommended

1. Go to **[claude.ai/customize/plugins](https://claude.ai/customize/plugins)** → **Add** → **Add marketplace**.
2. Enter `MozartofCode/Beyond-Your-Loop` and install **beyond-your-loop**.
3. Turn on **Artifacts** and **Create and edit files** (Settings → Capabilities). Skills need it to run their
   scripts (exports and the Passport tool).

### Option 2: Claude Code

```bash
/plugin install beyond-your-loop --marketplace MozartofCode/Beyond-Your-Loop
```

On older versions: `/plugin marketplace add MozartofCode/Beyond-Your-Loop`, then `/plugin install beyond-your-loop@beyond-your-loop`.

### Option 3: Upload single skills (any plan)

1. Download the skill ZIPs from the [latest release](https://github.com/MozartofCode/Beyond-Your-Loop/releases), or
   build them with `python tools/build_zips.py`.
2. claude.ai → **Customize → Skills → Upload skill**, and choose e.g. `bridge.zip`. Each skill works on its own.
3. Make sure **Create and edit files** is on (Settings → Capabilities).

## Your first bridge in 3 minutes

1. Install (above).
2. In a new chat, say: **"I love [a song you love]. What should I listen to next?"**
3. Read the five cards, try one, and say how it landed: *"loved 2, 4 was too much"*. Or say *"make it a playlist"*.
4. Say **"start a Music Passport"** and save the file it gives you.

## The Music Passport

Your Passport is **one small, readable file** (Markdown with a data block) that holds your favorites, dislikes, how
adventurous you like it, what's been recommended, your reactions, and this week's album. Every skill reads it and
gives you back an updated copy.

- **Keep it** in a Claude Project's files, a notes app, or anywhere you like.
- **Bring it back** by attaching or pasting it at the start of a chat.
- **Edit it** freely. It's yours. ([See an example](docs/examples/music-passport.md) · [the schema](shared/passport-schema.md))
- Claude's memory may help too, but the file is what counts. Nothing is stored on any server by this plugin.

## Spotify: with or without

- **With the Spotify connector** (Settings → Connectors → Spotify), Claude checks every pick exists on Spotify and
  links each one. With **Premium** it can also make the playlist. Spotify builds it from a description, so
  Claude always gives you the exact order to check against.
- **Without it**, everything still works. Picks are checked with web search, and you get an ordered list with links
  you can add by hand on any service.
- The connector can show Claude the names of your recent music and your "On Repeat" playlists, but only when you ask,
  and without play counts. For a full, number-based taste map, use your Spotify data export (see below).

## Your data and privacy

Short version: **only summaries go into the chat, private fields are dropped, and nothing leaves Claude.** Read the
full [privacy note](PRIVACY.md).

- **Spotify exports** (`my_spotify_data.zip`) are read by a small script inside Claude's code sandbox. It opens
  only your listening-history and library files, **drops IP addresses, device info, username and country as it
  reads**, and passes Claude a short summary of counts. Your payment, user-data and search files are never opened.
- **Every number** in your taste profile comes from that script or from what's printed on your screenshots. Claude
  never estimates them.
- **Your Passport** contains taste only: no email, username, location or raw history.
- Please check **Spotify's current terms** about using your data with AI tools before uploading an export: the
  [Spotify User Guidelines](https://www.spotify.com/legal/user-guidelines/), [Privacy Policy](https://www.spotify.com/legal/privacy-policy/)
  and, for developers, the [Developer Policy](https://developer.spotify.com/policy/).

## Honest limits

- **Claude can't hear music.** It knows music from descriptions, credits, reviews and history. Listen-for tips are
  phrased that way.
- **It never invents tracks.** Every pick is checked with Spotify search or the web, marked `✓ Spotify` or `✓ web`.
  If nothing can be checked, you'll be told. Found a pick that doesn't exist? Please [open an issue](https://github.com/MozartofCode/Beyond-Your-Loop/issues).
- **Influences vs. resemblance.** Connections are labelled *Documented* (with a source) or *Sounds-like* (Claude's
  own comparison).
- **No lyrics**, ever.
- The small-steps idea comes from research linking liking to familiarity and moderate complexity. It's a design
  heuristic, not a promise about your taste.

## FAQ

**Is it free?** Yes, and open source (MIT). Plugins in the Claude apps need a paid Claude plan; single-skill uploads
work on any plan with Create and edit files turned on.

**Does it need Spotify?** No. It works with any service: you get artist and title for every pick, plus Spotify links
when available.

**Does it work in other languages?** Yes. Write in your language and it answers in it. Music from anywhere is fair
game, and you can tell it which languages you're happy to hear.

**Where is my data stored?** Only in your chats and in the Passport file you choose to keep. This plugin has no server
or database.

**Can I set a weekly reminder?** The weekly-dig skill explains options: a scheduled task in the Claude desktop app
(paid plans), a calendar reminder, or a Claude Project.

## Contributing

Ideas, bug reports (especially picks that don't exist) and pull requests are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md). The repo is plain Markdown and standard-library Python, with no dependencies.

## License

[MIT](LICENSE) © 2026 Bertan Berker. Not affiliated with Spotify. "Spotify" is a trademark of Spotify AB.
