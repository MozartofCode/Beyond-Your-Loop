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

<p align="center">
  <img src="docs/assets/demo.gif" alt="A chat: someone asks what to listen to after Redbone, and five cards appear, each changing one thing and naming what to listen for." width="720">
</p>

One skill per job. Click a picture to see it full size.

<table>
  <tr>
    <td width="50%" valign="top"><b>🗺️ taste-map</b>: who you are musically, and your Passport<br><img src="docs/assets/skill-taste-map.png" alt="taste-map example: a plain-language taste profile, three gaps worth trying and a Music Passport"></td>
    <td width="50%" valign="top"><b>🧭 bridge</b>: five small steps out from a song you love<br><img src="docs/assets/skill-bridge.png" alt="bridge example: five cards from Redbone to Mdou Moctar, each with what changes and what to listen for"></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><b>📚 genre-guide</b>: a two-minute tour of any genre<br><img src="docs/assets/skill-genre-guide.png" alt="genre-guide example: a bossa nova tour with origins, key artists and three entry tracks"></td>
    <td width="50%" valign="top"><b>💿 weekly-dig</b>: one album a week that learns from your reactions<br><img src="docs/assets/skill-weekly-dig.png" alt="weekly-dig example: a reaction to last week's album shapes this week's pick and two questions"></td>
  </tr>
</table>

<sub>These pictures are illustrations of the answer format, drawn from the
[example conversations](docs/examples). Real answers vary from chat to chat.</sub>

## The four skills

| Skill | Say something like… | You get |
| --- | --- | --- |
| 🗺️ **taste-map** | *"Map my taste"* (name a few artists, or upload your Spotify data export) | A plain-language taste profile, three gaps worth trying, and your Music Passport |
| 🧭 **bridge** | *"I love 'Redbone'. What should I listen to next?"* or *"Why do I love 'Redbone'?"* | Five tracks, one change at a time, each with why it connects and what to listen for. Or a short breakdown of what makes a song work, then a bridge that keeps that quality |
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

You need a Claude account, with **Create and edit files** turned on (Settings → Capabilities). The skills use it to
make your Passport file and read Spotify exports.

### Option 1: Claude apps (claude.ai or desktop), recommended

1. Open **[claude.ai/plugins](https://claude.ai/plugins)** (the **Plugins** menu in the sidebar; called
   **Customize** on some accounts) → **Add** → **Add marketplace** → **Add from a repository**.
2. Enter `MozartofCode/Beyond-Your-Loop`.
3. In **Discover**, find **Beyond Your Loop** and click **Add**.
4. Open a new chat and type **/**: you should see bridge, taste-map, genre-guide and weekly-dig.

### Option 2: Claude Code

```bash
/plugin install beyond-your-loop --marketplace MozartofCode/Beyond-Your-Loop
```

On older versions: `/plugin marketplace add MozartofCode/Beyond-Your-Loop`, then `/plugin install beyond-your-loop@beyond-your-loop`.

### Option 3: Upload single skills

1. Build the skill ZIPs with `python tools/build_zips.py` (they land in `dist/`), or download them from the
   [releases page](https://github.com/MozartofCode/Beyond-Your-Loop/releases) once a release is published.
2. In claude.ai's **Plugins** (or **Customize**) page, upload a skill ZIP such as `bridge.zip`. Each skill works on
   its own.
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
- **Every number** in your taste profile comes from that script. Claude never estimates them.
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

**Is it free?** Yes, and open source (MIT). It runs inside your own Claude plan; there's nothing else to pay for.

**Does it need Spotify?** No. It works with any service: you get artist and title for every pick, plus Spotify links
when available.

**Where is my data stored?** Only in your chats and in the Passport file you choose to keep. This plugin has no server
or database.

**Can I set a weekly reminder?** The weekly-dig skill explains options: a scheduled task in the Claude desktop app
(paid plans), a calendar reminder, or a Claude Project.

## Contributing

Ideas, bug reports (especially picks that don't exist) and pull requests are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md). The repo is plain Markdown and standard-library Python, with no dependencies.

## License

[MIT](LICENSE) © 2026 Bertan Berker. Not affiliated with Spotify. "Spotify" is a trademark of Spotify AB.
