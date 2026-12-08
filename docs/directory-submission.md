# Directory submission checklist

Anthropic's plugin directory is the public listing in the Claude apps. Submissions go through
**claude.ai/directory/manage** (a paid plan is required).

**Submit the `directory/beyond-your-loop` folder, not the repository root.** The directory accepts only Markdown,
text, JSON, YAML and images from organizations that aren't Verified, so the root (with its Python scripts, tests and
tools) is refused. `python tools/build_directory.py --check` confirms the folder is current and follows those rules.

Each version is validated automatically and security-scanned, and new listings are reviewed by a person. Self-hosted install via
`MozartofCode/Beyond-Your-Loop` keeps working either way.

## Before submitting

- [ ] `python tools/sync_shared.py --check`, `python tools/lint_skills.py`, `python -m unittest discover -s tests` all pass
- [ ] `claude plugin validate . --strict` passes
- [ ] `claude plugin eval . --allow-tools Bash Write WebFetch WebSearch` reviewed (see CONTRIBUTING)
- [ ] Manual matrix run in claude.ai and results committed (`docs/testing/results-YYYY-MM-DD.md`), including:
  - [ ] Spotify connector: Free and Premium
  - [ ] the timed continuity run (first bridge ≤ 3 minutes)
  - [ ] every recommended track checked to exist
- [ ] Phase 0 spike results recorded in `docs/spike/results.md`, and `shared/connector-playbook.md` updated to match
- [ ] Versions bumped together (`plugin.json` + each skill's `metadata.version`), and `CHANGELOG.md` updated
- [ ] `python tools/build_zips.py`; ZIPs attached to a GitHub release
- [ ] README: at least 40 words ✓, LICENSE (MIT) ✓, "not affiliated with Spotify" ✓, privacy note ✓
- [ ] No `bin/` at the top level ✓; no hooks, agents or local MCP servers ✓ (skills only)
- [ ] Under 5,000 files and 200 MB ✓

## Listing copy (draft)

**Name:** Beyond Your Loop

**Short description:** Grow your music taste one small step at a time, and understand what you're hearing.

**Long description:** Tell Claude a song you love and get a bridge of five tracks that each change just one thing,
with why each connects and one thing to listen for. Map your taste from artists or your
Spotify data export. Take quick genre tours, and get one album a week that adapts to your reactions. A small Music
Passport file remembers what you liked. Works with or without the Spotify connector. No API keys, no server.
Not affiliated with Spotify.

**Category:** Lifestyle / Learning (choose the closest available)
