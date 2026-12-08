# Beyond Your Loop

Grow your music taste one small step at a time, and understand what you're hearing.

Tell Claude a song you love and it builds a **bridge**: five tracks that each change just one thing (the rhythm, the
instruments, the voice, the mood, the era), with why each one connects and one thing to listen for. A small file
called your **Music Passport** remembers what you liked, so next time you pick up where you left off.

## Four skills

- **taste-map:** say "Map my taste" and name a few artists, or upload your Spotify data export. You get a
  plain-language taste profile, three gaps worth trying, and your Music Passport.
- **bridge:** say "I love 'Redbone'. What should I listen to next?" for five tracks, one change at a time. Or ask
  "Why do I love 'Redbone'?" for a short breakdown of what makes a song work.
- **genre-guide:** say "What is neo-soul? Where do I start?" for a two-minute tour with three entry tracks, from
  easiest to hardest.
- **weekly-dig:** say "My weekly dig" for one album a week. Your reaction shapes the next pick.

## Good to know

- In Claude Code: `/plugin install beyond-your-loop --marketplace MozartofCode/Beyond-Your-Loop`
- Turn on **Create and edit files** (Settings → Capabilities) so Claude can save your Passport and read exports.
- Works with or without the Spotify connector. With it, every pick is checked on Spotify and linked; without it,
  picks are checked with web search.
- Claude can't hear music. It never invents tracks: every pick is marked as checked on Spotify or the web.
- Spotify exports are read inside Claude's code sandbox. Only a summary of counts reaches the chat, and private
  fields such as IP address are dropped as they're read.
- Your Passport holds taste only. Nothing is stored on any server by this plugin.

Full documentation, examples and privacy notes: https://github.com/MozartofCode/Beyond-Your-Loop

Not affiliated with, endorsed by, or sponsored by Spotify. MIT licensed.
