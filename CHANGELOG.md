# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org/).

## [1.0.0] — 2026-12-07

First public release.

### Added
- **taste-map**: typed artists, and Spotify account or extended-history exports. A plain-language
  profile with three gaps worth trying, and creates the Music Passport. Every number comes from a script.
- **bridge**: five verified tracks, one change at a time, at near / mid / far distance, with Documented vs
  Sounds-like connections and a listen-for point each. Swaps, playlists (with honest checking), reactions.
- **genre-guide**: short genre tours with three entry tracks from easiest to hardest, fact-checked origins, and
  named disagreements.
- **weekly-dig**: one album a week, reactions that shape the next pick, optional reminders.
- **Music Passport** schema v1 and `passport.py` (new / validate / show / apply / render), standard library only.
- `parse_export.py`, `inspect_export.py` and `genre_shares.py`, with privacy-first parsing (private fields dropped on
  read; unrelated export files never opened).
- A script-free **directory edition** in `directory/beyond-your-loop/` for Anthropic's plugin directory, built by
  `tools/build_directory.py` and checked in CI.
- README demo GIF and one picture per skill, drawn by `tools/make_media.py`.
- Tooling: `sync_shared.py`, `lint_skills.py`, `build_zips.py`. CI, unit tests, synthetic fixtures, 19
  `claude plugin eval` cases, and a manual test matrix.

### Changed (after the connector spike)
- The connector playbook now matches the connector's real tools (`search`, `generate_playlist`,
  `get_currently_playing`, `save_to_library`, `remove_from_library`). Playlists are generated from a description
  (Premium only) with the exact order always shown as a reference. Matching is strict, with look-alike letters
  folded (Spotify writes "Altin Gün"). See `docs/spike/results.md`.
- Listening history from the connector is names only (no counts); "top artists" returns Made For You playlists.
  The playbook says so, and taste-map's numbers still come only from exports.
- The settings name is now "Create and edit files" (Settings → Capabilities).
- `generate_playlist` kept an exact 3-song list in order (checked in the Spotify app). Generated playlists aren't
  added to Your Library, so skills point people to the link.

### Changed (focus pass, before release)
- Four focused skills: removed Wrapped screenshot reading, album revisits, the long "go deeper" genre tour, and the
  reply-in-your-language rules.
- Sharper picks: every pick must name a concrete link to the step before, and look past the obvious playlist choice.
- Shorter answers: three-line cards; a bridge or tour is about 180 words, a weekly dig about 100.
- Smoother hand-offs: each skill ends with a ready-to-say next step, and a Passport made earlier in a chat is used
  automatically.
- Simpler Passport: dropped `listener`, `listening_habits`, `explored_genres`, `step_change`, `revisit_after` and
  `tried`. Older Passports still work; unknown fields are kept.
- **bridge** can explain why you love a song (groove, sound, voice, the moment, the story) and then build a bridge
  that keeps that quality on every step.
- Leaner skills load each reference only when needed; evals run cheaply on Haiku with `tools/run_evals.sh`.

### Pending confirmation
- Export field names follow public descriptions and are confirmed against a real export with `inspect_export.py`.
