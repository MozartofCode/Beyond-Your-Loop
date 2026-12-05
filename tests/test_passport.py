import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

import passport as P  # noqa: E402


def sample():
    d = P.default_passport()
    d["listener"]["nickname"] = "Ada"
    d["listener"]["languages_ok"] = ["en", "tr", "pt"]
    d["favorites"]["artists"] = ["Khruangbin", "Altın Gün", "Childish Gambino"]
    d["favorites"]["tracks"] = ["Childish Gambino – Redbone"]
    d["dislikes"]["traits"] = ["screamed vocals", "songs over 10 minutes"]
    d["taste_summary"] = 'Warm grooves, "retro" sounds: lots of bass.'
    d["listening_habits"] = {"repeat_share": 0.42, "eras": {"1970s": 0.2, "2010s": 0.6}}
    d["gaps"] = [{"area": "Brazilian MPB", "why": "Same warm grooves", "tried": False}]
    d["recommended"] = [
        {"track": "Mdou Moctar – Afrique Victime", "date": "2026-12-04", "skill": "bridge",
         "step_change": "instrumentation", "reaction": "loved"},
    ]
    d["current_dig"] = {"album": "Gal Costa – Gal Costa", "assigned": "2026-12-04",
                        "questions": ["What does the guitar do?", "Which track felt closest?"]}
    d["heard_artists"] = ["1975", "true"]  # strings that look like other types
    return d


class YamlSubsetTest(unittest.TestCase):
    def test_round_trip_builtin_parser(self):
        d = sample()
        text = P.yaml_dump(d)
        self.assertEqual(P.yaml_load(text), d)

    def test_round_trip_full_file(self):
        d = sample()
        self.assertEqual(P.parse_passport_text(P.render_passport(d)), d)

    def test_comments_and_flow(self):
        text = (
            "passport_version: 1  # schema\n"
            "updated: 2026-12-04\n"
            "listener:\n"
            "  languages_ok: [en, \"es\"]   # any\n"
            "  spotify: {connected: yes, premium: unknown}\n"
            "favorites:\n"
            "  artists:\n"
            "  - Sade  # same indent list\n"
            "  - 'Rock #1 Band'\n"
            "current_dig: null\n"
            "tags: []\n"
        )
        d = P.yaml_load(text)
        self.assertEqual(d["listener"]["languages_ok"], ["en", "es"])
        self.assertEqual(d["listener"]["spotify"], {"connected": "yes", "premium": "unknown"})
        self.assertEqual(d["favorites"]["artists"], ["Sade", "Rock #1 Band"])
        self.assertIsNone(d["current_dig"])
        self.assertEqual(d["tags"], [])
        self.assertEqual(d["updated"], "2026-12-04")

    def test_tabs_rejected(self):
        with self.assertRaises(P.PassportError):
            P.yaml_load("a:\n\tb: 1\n")

    def test_block_scalars_rejected_with_help(self):
        with self.assertRaises(P.PassportError) as ctx:
            P.yaml_load("taste_summary: |\n  hi\n")
        self.assertIn("one line", str(ctx.exception))

    def test_unicode_and_dashes(self):
        d = {"recommended": [{"track": "Os Mutantes – A Minha Menina", "reaction": "liked"}]}
        self.assertEqual(P.yaml_load(P.yaml_dump(d)), d)

    def test_quotes_risky_strings(self):
        for s in ["", " lead", "a: b", "- x", "#tag", "null", "yes", "12", "3.5", "x #y", "[x]", "ends:"]:
            self.assertEqual(P.yaml_load(P.yaml_dump({"k": s}))["k"], s, s)


@unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML not installed")
class PyYamlCompatTest(unittest.TestCase):
    """The claude.ai sandbox usually has PyYAML; our output must read the same there."""

    def test_pyyaml_reads_our_output(self):
        import yaml
        d = sample()
        self.assertEqual(P._normalize(yaml.safe_load(P.yaml_dump(d))), d)

    def test_unquoted_yes_becomes_word(self):
        text = "```yaml\npassport_version: 1\nlistener:\n  spotify: {connected: yes, premium: no}\n```"
        d = P.parse_passport_text(text)
        self.assertEqual(d["listener"]["spotify"], {"connected": "yes", "premium": "no"})


class PassportFileTest(unittest.TestCase):
    def test_missing_fence(self):
        with self.assertRaises(P.PassportError):
            P.parse_passport_text("# My passport\nno data here")

    def test_bare_yaml_accepted(self):
        d = P.parse_passport_text(P.yaml_dump(P.default_passport()))
        self.assertEqual(d["passport_version"], 1)

    def test_header_mentions_key_facts(self):
        header = P.render_header(sample())
        self.assertIn("Music Passport · Ada", header)
        self.assertIn("Gal Costa – Gal Costa", header)
        self.assertIn("●●○○○", header)
        self.assertIn("Keep this file", header)


class ValidateTest(unittest.TestCase):
    def test_default_and_sample_valid(self):
        for d in (P.default_passport(), sample()):
            errors, _ = P.validate(d)
            self.assertEqual(errors, [])

    def test_bad_values(self):
        d = sample()
        d["adventurousness"] = 9
        d["default_distance"] = "very far"
        d["recommended"].append({"reaction": "loved"})
        d["recommended"][0]["reaction"] = "obsessed"
        d["favorites"]["artists"] = "Khruangbin"
        errors, _ = P.validate(d)
        text = " ".join(errors)
        for needle in ("adventurousness", "default_distance", "needs a 'track'", "reaction", "favorites.artists"):
            self.assertIn(needle, text)

    def test_newer_version_warns(self):
        d = sample()
        d["passport_version"] = 2
        errors, warnings = P.validate(d)
        self.assertEqual(errors, [])
        self.assertTrue(any("newer" in w for w in warnings))


class ApplyTest(unittest.TestCase):
    def test_set_add_remove_upsert(self):
        d = sample()
        new = P.apply_changes(d, {
            "set": {"adventurousness": 3, "listener.spotify.premium": "yes"},
            "add": {
                "favorites.artists": ["khruangbin", "Tinariwen"],
                "recommended": [
                    {"track": "Mdou Moctar – Afrique Victime", "reaction": "liked"},
                    {"track": "Tinariwen – Cler Achel", "skill": "bridge", "reaction": "unheard"},
                ],
            },
            "remove": {"dislikes.traits": ["SCREAMED VOCALS"], "gaps": ["Brazilian MPB"]},
        })
        self.assertEqual(new["adventurousness"], 3)
        self.assertEqual(new["listener"]["spotify"]["premium"], "yes")
        self.assertEqual(new["favorites"]["artists"], ["Khruangbin", "Altın Gün", "Childish Gambino", "Tinariwen"])
        self.assertEqual(len(new["recommended"]), 2)
        self.assertEqual(new["recommended"][0]["reaction"], "liked")
        self.assertEqual(new["recommended"][0]["step_change"], "instrumentation")
        self.assertEqual(new["dislikes"]["traits"], ["songs over 10 minutes"])
        self.assertEqual(new["gaps"], [])
        self.assertEqual(new["updated"], P.today())
        self.assertEqual(d["adventurousness"], 2, "input must not be mutated")

    def test_compaction(self):
        d = P.default_passport()
        recs = [{"track": "Artist %d – Song" % i, "reaction": "meh"} for i in range(160)]
        new = P.apply_changes(d, {"add": {"recommended": recs}})
        self.assertEqual(len(new["recommended"]), P.RECOMMENDED_CAP)
        self.assertEqual(new["recommended"][0]["track"], "Artist 10 – Song")
        self.assertEqual(new["heard_artists"][:2], ["Artist 0", "Artist 1"])
        self.assertEqual(len(new["heard_artists"]), 10)

    def test_unknown_change_type(self):
        with self.assertRaises(P.PassportError):
            P.apply_changes(P.default_passport(), {"delete": {}})

    def test_migrate_fills_missing(self):
        d = P.migrate({"passport_version": 1, "favorites": {"artists": ["Sade"]}})
        self.assertEqual(d["favorites"]["artists"], ["Sade"])
        self.assertEqual(d["favorites"]["tracks"], [])
        self.assertIn("digs", d)

    def test_artist_of(self):
        self.assertEqual(P.artist_of("Sade – Kiss of Life"), "Sade")
        self.assertEqual(P.artist_of("Sade - Kiss of Life"), "Sade")
        self.assertEqual(P.artist_of("Sade"), "Sade")


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = P.main(list(args))
        return code, buf.getvalue()

    def test_new_apply_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            pp = Path(tmp) / "music-passport.md"
            ch = Path(tmp) / "changes.json"
            code, _ = self.run_cli("new", "--out", str(pp))
            self.assertEqual(code, 0)
            ch.write_text(json.dumps({"add": {"favorites.artists": ["Sade"]}}), encoding="utf-8")
            code, out = self.run_cli("apply", str(pp), str(ch))
            self.assertEqual(code, 0, out)
            code, out = self.run_cli("validate", str(pp))
            self.assertEqual(code, 0, out)
            self.assertIn("OK", out)
            code, out = self.run_cli("show", str(pp))
            self.assertEqual(json.loads(out)["favorites"]["artists"], ["Sade"])

    def test_apply_refuses_invalid_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            pp = Path(tmp) / "p.md"
            ch = Path(tmp) / "c.json"
            self.run_cli("new", "--out", str(pp))
            before = pp.read_text(encoding="utf-8")
            ch.write_text(json.dumps({"set": {"adventurousness": 11}}), encoding="utf-8")
            code, out = self.run_cli("apply", str(pp), str(ch))
            self.assertEqual(code, 1)
            self.assertIn("Nothing was saved", out)
            self.assertEqual(pp.read_text(encoding="utf-8"), before)

    def test_missing_file_is_friendly(self):
        code, out = self.run_cli("validate", "/nope/passport.md")
        self.assertEqual(code, 2)
        self.assertIn("Could not open", out)


if __name__ == "__main__":
    unittest.main()
