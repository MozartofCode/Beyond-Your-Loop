# Contributing

Thanks for helping people hear further. Bug reports, ideas and pull requests are all welcome.

## Most useful right now

- **A pick that doesn't exist** (or is by a different artist): open an issue with the prompt you used and the
  answer. These are the most important bugs.
- **A new export format** the parser doesn't recognise: run `inspect_export.py` on it (it prints field names and
  types only, no values) and paste the output in an issue. Never attach real exports.
- **Answers that miss the tone** (judgy, too long, lyric quotes, made-up numbers): the prompt and the answer, please.

## How the repo works

```
.claude-plugin/        plugin.json + marketplace.json
skills/<name>/         SKILL.md, references/, scripts/: each skill works when uploaded alone
shared/                SOURCE OF TRUTH for files copied into every skill (schema, rules, style, passport.py)
shared/directory/      directory-edition README and script-free export guide
directory/             GENERATED script-free edition for Anthropic's plugin directory (never edit by hand)
tools/                 sync_shared.py, lint_skills.py, build_zips.py, build_directory.py, run_evals.sh, make_media.py
tests/                 unittest suite + synthetic fixtures
evals/                 claude plugin eval cases (one folder per case)
docs/                  examples, testing guide, spike notes, banner, README pictures and GIF
```

**Never edit the copies** in `skills/*/references/{passport-schema,recommendation-rules,output-style,connector-playbook}.md`
or `skills/*/scripts/passport.py`. Edit `shared/`, then run `python tools/sync_shared.py`.

## Checks to run before a pull request

Plain Python 3.9+ and nothing to install:

```bash
python tools/sync_shared.py --check
```

```bash
python tools/lint_skills.py
```

```bash
python -m unittest discover -s tests
```

CI runs the same on every push. If you change a skill's behaviour, also run its evals. They use your own Claude
login and count against your plan's usage, so the runner keeps them cheap (Haiku, one run per case, local report)
and stops if you hit your limit. Run only the cases you touched:

```bash
tools/run_evals.sh bridge-typed-start bridge-with-passport   # named cases
tools/run_evals.sh                                           # all 20 (about $1 at API prices on Haiku)
MODEL=sonnet tools/run_evals.sh                              # a stronger final check before a release
```

On Haiku, a case may occasionally fail because the model answers without calling the skill; rerun it before
treating it as a bug.

…and the relevant rows of [`docs/testing/manual-test-prompts.md`](docs/testing/manual-test-prompts.md) in claude.ai.

## Writing skills

- **SKILL.md stays short** (under 500 lines; ours are about 100). Put detail in `references/` and say in SKILL.md when
  to read it.
- **Descriptions under 200 characters**, with distinct triggers so skills don't compete. `lint_skills.py` checks the
  length.
- **Frontmatter** may only use `name`, `description`, `license`, `allowed-tools`, `compatibility` and `metadata`. Other
  keys fail on claude.ai upload. The skill version lives in `metadata.version` and must match `plugin.json`.
- **Numbers come from scripts**, never from the model.
- Follow `shared/recommendation-rules.md`: never invent music, label Documented vs Sounds-like, no lyrics, never mock
  taste.

## Scripts

Standard library only, Python 3.9+, friendly error messages (no tracebacks for user mistakes), and tests with
synthetic fixtures. Regenerate fixtures with `python tests/fixtures/build_fixtures.py`.

## Directory edition

Anthropic's plugin directory accepts only Markdown, text, JSON, YAML and images from organizations that aren't
Verified, so `directory/beyond-your-loop/` is a script-free copy of the plugin: Claude reads exports with its own
code, following `shared/directory/export-formats.md`, and edits the Passport as text. After changing any skill, run
`python tools/build_directory.py` and commit the result (CI runs it with `--check`). If a rewrite in
`tools/build_directory.py` no longer matches the skill text, the build stops and names it.

## README pictures

`python tools/make_media.py` redraws `docs/assets/skill-*.png` and `docs/assets/demo.gif` from the example
answers inside the script. It needs Google Chrome and ffmpeg. Update the text there if the answer format changes.

## Releasing

1. Bump `version` in `.claude-plugin/plugin.json` and every skill's `metadata.version` (the linter checks they match).
2. Update `CHANGELOG.md`.
3. `python tools/build_zips.py`, then attach `dist/*.zip` to a GitHub release tagged `vX.Y.Z`.

## Code of conduct

Be kind. Never mock anyone's taste, here or in the skills.
