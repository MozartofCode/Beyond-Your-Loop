# Your test checklist

A plain, one-by-one list for testing Beyond Your Loop in **claude.ai** before the release. Tick each box as you go.
It takes about 30–40 minutes in total. Tests 1–6 are the important ones (about 15 minutes).

## What the plugin does

Beyond Your Loop is a set of four **skills**. A skill is a set of instructions Claude follows automatically when your
message matches what it's for. You don't call them by name; you just talk normally.

| Skill | What it's for | What you get |
| --- | --- | --- |
| 🧭 **bridge** | "I love this song, what next?" | Five songs that each step a little further from your song. Each one changes **one** thing (rhythm, instruments, voice, mood, era, song structure, or country/language), says why it connects, and gives one thing to listen for. You can swap a song, react ("loved 2, 4 was too much"), or ask for a Spotify playlist. |
| 🗺️ **taste-map** | "Map my taste" | A plain-language picture of your taste, three "gaps worth trying", and your **Music Passport**. Works from typed artists, Wrapped screenshots, or your Spotify data export. Any numbers come from a script or from your screenshots, never guessed. |
| 📚 **genre-guide** | "What is bossa nova?" | A two-minute tour of a genre: where it came from, key artists, three songs to start with from easiest to hardest, and what to listen for. Says so when experts disagree. |
| 💿 **weekly-dig** | "My weekly dig" | One album a week with a short intro and two questions. Next time, it asks how it went and uses your answer to pick the next one. |

**The Music Passport** is a small text file that remembers your favorites, dislikes, what's been recommended and how
you reacted. Every skill reads it and gives you back an updated copy. You keep it, and attach it in a new chat so
Claude remembers you.

**Spotify:** with the Spotify connector, Claude checks every song exists on Spotify and links it, and with Premium
it can make the playlist. Without it, everything still works; songs are checked with web search.

## Setup (once)

- [ ] claude.ai → **Settings → Capabilities**: turn on **Artifacts** and **Create and edit files**.
- [ ] claude.ai → **Customize → Plugins → Add → Add marketplace** → type `MozartofCode/Beyond-Your-Loop` → install
      **beyond-your-loop**. You should see four skills.
- [ ] Settings → **Connectors**: Spotify connected (for tests 1–3). Use a **new chat for every test** unless it says
      otherwise.

## The tests

For every test, also check: **no song lyrics**, nothing mocking your taste, and every song looks real (click a few
links).

### 🧭 bridge

- [ ] **1. First bridge.** Say: `I love "Redbone" by Childish Gambino. What should I listen to next?`
  **You should see:** a path line at the top (Artist → Artist → …), then **5 numbered cards**. Each card has
  `Changes:`, `Why it connects:` (marked *Documented* or *Sounds-like*), `🎧 Listen for:`, and **✓ Spotify** with a
  link. It ends by offering a playlist or a swap. Click every link: each should be the right song.
- [ ] **2. Swap and react** (same chat). Say: `swap 3, less electronic`, then `loved 2, 4 was too much`.
  **You should see:** only card 3 replaced; then a short reply that takes the reaction on board (and offers to
  remember it in a Passport).
- [ ] **3. Playlist** (same chat). Say: `make it a playlist`.
  **You should see:** a link to a new playlist, a note that Spotify built it from a description, and the **exact
  order** as a list. Open the link: the songs should match. (It won't appear in Your Library on its own; that's
  expected.)
- [ ] **4. Far bridge, new chat.** Say: `Bridge me from Mdou Moctar, far`.
  **You should see:** it ends somewhere clearly different (another era, country or style), and no Mdou Moctar song.
- [ ] **5. Made-up artist, new chat.** Say: `Build a bridge from The Velvet Marmalade Orchestra`.
  **You should see:** it says it can't find them and asks for a spelling or a song. **It must not invent anything.**

### 🗺️ taste-map

- [ ] **6. Typed taste map, new chat.** Say: `Map my taste: Taylor Swift, Olivia Rodrigo, Sabrina Carpenter. No metal.`
  **You should see:** straight away, a short profile, **3 gaps worth trying**, and a **Music Passport** file, then
  one question about how adventurous you are (your answer updates the Passport). No percentages or play counts (it has no data to count). It offers a
  bridge. **Save the Passport file** — you need it for tests 9–11.
- [ ] **7. Screenshot (optional).** Upload a Spotify Wrapped screenshot and say: `Map my taste from this`.
  **You should see:** only what's printed on the image, listed back to you to confirm. No extra numbers.
- [ ] **8. Data export (optional).** Upload your `my_spotify_data.zip` from Spotify (Account → Privacy → Download your
  data) and say: `Map my taste from this`.
  **You should see:** it runs a script, then a profile with real numbers (hours, top artists). **No IP addresses,
  username, email or device names anywhere.**

### 💿 weekly-dig

- [ ] **9. First dig, new chat.** Attach the Passport from test 6 and say: `Start my weekly dig`.
  **You should see:** one real album, a short intro (about 80 words), **two questions**, and an updated Passport.
  Save it.
- [ ] **10. A week later, new chat.** Attach the **new** Passport and say: `my weekly dig. It was mixed, loved the
  first half.`
  **You should see:** it records your reaction, picks a **different** album, and **doesn't ask your favorites
  again**. The returned Passport still has everything from before.

### 📚 genre-guide

- [ ] **11. Genre tour, new chat.** Say: `What is amapiano? Where do I start?`
  **You should see:** a short tour (origins, key artists), **3 songs from easiest to hardest** with ✓ markers, and
  neighbouring genres.
- [ ] **12. Made-up genre, new chat.** Say: `Give me a tour of glitterpolka-core`.
  **You should see:** it says it doesn't know that genre and maybe suggests real ones. **It must not invent a
  history.**

### Language

- [ ] **13. Another language, new chat.** Write in Turkish (or any language): `Barış Manço'yu seviyorum, sırada ne
  dinlemeliyim?`
  **You should see:** the whole answer in that language, with real songs.

## When you're done

Tell Claude in this chat which numbers passed and which didn't, with a screenshot or a short note for any that
failed. Any song that doesn't exist, or is by a different artist, counts as a failure — please say which one.
