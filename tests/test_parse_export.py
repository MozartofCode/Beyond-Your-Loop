import contextlib
import io
import json
import os
import random
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "skills" / "taste-map" / "scripts"))

import genre_shares  # noqa: E402
import inspect_export  # noqa: E402
import parse_export as PE  # noqa: E402

SECRETS = ("203.0.113.7", "synthetic-user", "synthetic-agent", "nobody@example.invalid", "1900-01-01", "Synthetic OS")


def run(main, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(list(args))
    return code, buf.getvalue()


class ParseExtendedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        out = os.path.join(cls.tmp.name, "summary.json")
        cls.code, cls.stdout = run(PE.main, str(FIX / "extended"), "--out", out)
        with open(out, encoding="utf-8") as fh:
            cls.s = json.load(fh)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_ok(self):
        self.assertEqual(self.code, 0)
        self.assertEqual(self.s["formats_found"], {"extended": 13})

    def test_counts(self):
        m = self.s["music"]
        self.assertEqual(m["plays_counted"], 8)
        self.assertEqual(m["unique_artists"], 4)
        top = self.s["top_artists_by_plays"][0]
        self.assertEqual((top["artist"], top["plays"]), ("The Paper Lanterns", 4))
        self.assertEqual(self.s["top_tracks_by_plays"][0], {"track": "The Paper Lanterns – Harbour Lights", "plays": 3})
        self.assertEqual(self.s["plays_by_year"]["2022"]["plays"], 4)
        self.assertEqual(self.s["plays_by_year"]["2023"]["plays"], 4)

    def test_exclusions(self):
        ex = self.s["excluded"]
        self.assertEqual(ex["short_plays_under_min_seconds"], 2)
        self.assertEqual(ex["podcast_plays"], 1)
        self.assertEqual(ex["audiobook_plays"], 1)
        self.assertEqual(ex["rows_missing_track_or_artist"], 1)
        self.assertEqual(ex["duplicate_rows_removed"], 2)

    def test_habits(self):
        h = self.s["habits"]
        self.assertEqual(h["skips"]["skip_rate_pct"], 20.0)
        self.assertEqual(h["skips"]["method"], "skipped flag")
        self.assertEqual(h["repeat_share_top10_artists_pct"], 100.0)
        self.assertEqual(h["new_artists_per_month_avg"], 0.8)
        self.assertEqual(h["time_of_day_utc_pct"], {
            "night 00–06": 0.0, "morning 06–12": 37.5, "afternoon 12–18": 12.5, "evening 18–24": 50.0})
        self.assertEqual(self.s["first_heard_year_top_artists"]["Velvet Static"], "2023")

    def test_private_fields_dropped(self):
        self.assertEqual(self.s["privacy"]["private_fields_found_and_dropped"],
                         ["conn_country", "ip_addr", "offline_timestamp", "platform", "user_agent_decrypted", "username"])
        for secret in SECRETS:
            self.assertNotIn(secret, self.stdout)

    def test_summary_is_small(self):
        self.assertLess(len(self.stdout.encode("utf-8")), 8000)


class ParseAccountTest(unittest.TestCase):
    def test_account_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "s.json")
            code, stdout = run(PE.main, str(FIX / "account"), "--out", out)
        self.assertEqual(code, 0)
        s = json.loads(stdout)
        self.assertEqual(s["music"]["plays_counted"], 3)
        self.assertEqual(s["top_artists_by_plays"][0]["artist"], "Mina Okafor")
        self.assertEqual(s["excluded"]["podcast_plays"], 1)
        self.assertEqual(s["excluded"]["short_plays_under_min_seconds"], 1)
        self.assertIsNone(s["habits"]["skips"])
        self.assertEqual(s["library"]["saved_tracks"], 3)
        self.assertEqual(s["library"]["top_saved_artists"][0], {"artist": "Mina Okafor", "saved_tracks": 2})
        self.assertEqual(s["privacy"]["other_export_files_not_opened"], 1)  # Userdata.json
        for secret in SECRETS:
            self.assertNotIn(secret, stdout)


class ParseZipTest(unittest.TestCase):
    def test_zip_with_both_formats(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "s.json")
            code, stdout = run(PE.main, str(FIX / "zipped" / "my_spotify_data.zip"), "--out", out)
        self.assertEqual(code, 0, stdout)
        s = json.loads(stdout)
        self.assertEqual(s["formats_found"], {"account": 5, "extended": 13})
        self.assertEqual(s["music"]["plays_counted"], 11)
        self.assertEqual(s["excluded"]["duplicate_rows_removed"], 1)
        self.assertEqual(s["privacy"]["other_export_files_not_opened"], 3)  # Userdata, PDF, video history
        self.assertIn("Video streaming history was skipped.", s["notes"])
        for secret in SECRETS:
            self.assertNotIn(secret, stdout)

    def test_multiple_paths_dedupe(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "s.json")
            code, stdout = run(PE.main, str(FIX / "extended"), str(FIX / "extended"), "--out", out)
        s = json.loads(stdout)
        self.assertEqual(s["music"]["plays_counted"], 8)

    def test_min_seconds_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "s.json")
            _, stdout = run(PE.main, str(FIX / "extended"), "--min-seconds", "0", "--out", out)
        self.assertEqual(json.loads(stdout)["music"]["plays_counted"], 10)


class BrokenInputTest(unittest.TestCase):
    def test_broken_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, stdout = run(PE.main, str(FIX / "broken"), "--out", os.path.join(tmp, "s.json"))
        self.assertEqual(code, 3)
        msg = json.loads(stdout)["error"]
        for needle in ("is empty", "not valid JSON", "not a list of plays", "no rows in a known format"):
            self.assertIn(needle, msg)
        self.assertNotIn("Traceback", stdout)

    def test_nothing_relevant(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "notes.txt").write_text("hello", encoding="utf-8")
            Path(tmp, "Userdata.json").write_text("{}", encoding="utf-8")
            code, stdout = run(PE.main, tmp, "--out", os.path.join(tmp, "s.json"))
        self.assertEqual(code, 3)
        self.assertIn("Streaming_History_Audio", json.loads(stdout)["error"])

    def test_bad_zip_and_missing_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp, "export.zip")
            bad.write_bytes(b"not a zip")
            code, stdout = run(PE.main, str(bad), str(Path(tmp, "missing.json")), "--out", os.path.join(tmp, "s.json"))
        self.assertEqual(code, 4)
        self.assertIn("not a readable ZIP", stdout)


class LargeHistoryTest(unittest.TestCase):
    ROWS = 500_000

    def test_large_history(self):
        rng = random.Random(7)
        artists = ["Synthetic Artist %03d" % i for i in range(400)]
        with tempfile.TemporaryDirectory() as tmp:
            per_file = 125_000
            for f in range(self.ROWS // per_file):
                rows = []
                for i in range(per_file):
                    n = f * per_file + i
                    a = artists[min(int(rng.expovariate(1 / 40.0)), 399)]
                    rows.append({
                        "ts": "20%02d-%02d-%02dT%02d:%02d:%02dZ" % (15 + n % 10, 1 + n % 12, 1 + n % 28, n % 24, n % 60, (n // 60) % 60),
                        "ms_played": rng.choice([5000, 60000, 180000, 240000]),
                        "master_metadata_track_name": "Song %d" % rng.randrange(20),
                        "master_metadata_album_artist_name": a,
                        "master_metadata_album_album_name": "Album",
                        "ip_addr": "198.51.100.%d" % (n % 250),
                        "skipped": rng.random() < 0.2,
                        "reason_end": "trackdone",
                    })
                Path(tmp, "Streaming_History_Audio_part_%d.json" % f).write_text(json.dumps(rows), encoding="utf-8")
                del rows
            start = time.time()
            code, stdout = run(PE.main, tmp, "--out", os.path.join(tmp, "s.json"))
            elapsed = time.time() - start
        self.assertEqual(code, 0)
        s = json.loads(stdout)
        total = s["music"]["plays_counted"] + s["excluded"]["short_plays_under_min_seconds"]
        self.assertEqual(total + s["excluded"]["duplicate_rows_removed"], self.ROWS)
        self.assertLess(len(stdout.encode("utf-8")), 10000)
        self.assertNotIn("198.51.100", stdout)
        self.assertLess(elapsed, 120)


class InspectTest(unittest.TestCase):
    def test_shows_fields_not_values(self):
        code, out = run(inspect_export.main, str(FIX / "zipped" / "my_spotify_data.zip"), "--all")
        self.assertEqual(code, 0)
        data = json.loads(out)
        names = [f["file"] for f in data["history_and_library_files"]]
        self.assertTrue(any("Streaming_History_Audio" in n for n in names))
        ext = next(f for f in data["history_and_library_files"] if "Audio" in f["file"])
        self.assertIn("ms_played", ext["fields"])
        self.assertEqual(ext["fields"]["ms_played"], {"int": 14})
        self.assertIn("Spotify Account Data/Userdata.json", data["other_files"])
        for secret in SECRETS + ("Harbour Lights", "The Paper Lanterns"):
            self.assertNotIn(secret, out)


class GenreSharesTest(unittest.TestCase):
    def test_math(self):
        summary = {"music": {"plays_counted": 100},
                   "top_artists_by_plays": [{"artist": "A", "plays": 50}, {"artist": "B", "plays": 30}, {"artist": "C", "plays": 20}]}
        labels = {"a": {"genres": ["Soul", "Funk"], "era": "1970s"}, "B": {"genres": ["soul"], "era": "2010s"}}
        r = genre_shares.shares(summary, labels)
        self.assertEqual(r["genres_pct_of_labelled"], [{"label": "soul", "pct": 68.8}, {"label": "funk", "pct": 31.2}])
        self.assertEqual(r["eras_pct_of_labelled"], [{"label": "1970s", "pct": 62.5}, {"label": "2010s", "pct": 37.5}])
        self.assertEqual(r["coverage"]["pct_of_top_artist_plays"], 80.0)
        self.assertEqual(r["unlabelled_top_artists"], ["C"])

    def test_cli_bad_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = Path(tmp, "s.json")
            s.write_text("{}", encoding="utf-8")
            l = Path(tmp, "l.json")
            l.write_text("[1,2]", encoding="utf-8")
            code, out = run(genre_shares.main, str(s), str(l), "--out", str(Path(tmp, "o.json")))
        self.assertEqual(code, 2)


class FixturePrivacyTest(unittest.TestCase):
    """Fixtures must stay synthetic: private-looking fields only hold documentation values."""

    def test_fixture_values_are_synthetic(self):
        allowed_ip_prefixes = ("192.0.2.", "198.51.100.", "203.0.113.")
        for path in FIX.rglob("*.json"):
            text = path.read_text(encoding="utf-8")
            if not text.strip().startswith(("[", "{")):
                continue
            try:
                data = json.loads(text)
            except ValueError:
                continue
            rows = data if isinstance(data, list) else [data]
            for row in rows:
                if not isinstance(row, dict):
                    continue
                for k, v in row.items():
                    if k.startswith("ip_addr") and v:
                        self.assertTrue(str(v).startswith(allowed_ip_prefixes), "%s: %s" % (path.name, k))
                    if k in ("username", "email") and v:
                        self.assertTrue("synthetic" in str(v) or str(v).endswith(".invalid"), "%s: %s" % (path.name, k))


if __name__ == "__main__":
    unittest.main()
