#!/usr/bin/env python3
"""Build the SYNTHETIC Spotify-export fixtures used by the tests.

Every artist, track, user and address here is made up. IP addresses come from
the documentation-only ranges (RFC 5737), so nothing resembles a real person.

  python tests/fixtures/build_fixtures.py      # rewrites tests/fixtures/*
"""

import json
import os
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent

ARTISTS = {
    "The Paper Lanterns": ("Glow Season", ["Harbour Lights", "Slow Tide", "Kite Weather"]),
    "Mina Okafor": ("Lagos to Leeds", ["Brass Morning", "Red Earth"]),
    "Los Relámpagos": ("Tormenta", ["Lluvia de Neón"]),
    "Velvet Static": ("Fuzz Garden", ["Orange Hum", "Satellite Bloom"]),
}


def ext_row(ts, artist, track, album, ms, skipped=False, reason_end="trackdone", **extra):
    row = {
        "ts": ts,
        "username": "synthetic-user",
        "platform": "Synthetic OS 1.0",
        "ms_played": ms,
        "conn_country": "ZZ",
        "ip_addr": "203.0.113.7",
        "user_agent_decrypted": "synthetic-agent/1.0",
        "master_metadata_track_name": track,
        "master_metadata_album_artist_name": artist,
        "master_metadata_album_album_name": album,
        "spotify_track_uri": "spotify:track:SYNTHETIC%04d" % (zlib.crc32(("%s|%s" % (artist, track)).encode("utf-8")) % 10000) if track else None,
        "episode_name": None,
        "episode_show_name": None,
        "spotify_episode_uri": None,
        "reason_start": "trackdone",
        "reason_end": reason_end,
        "shuffle": False,
        "skipped": skipped,
        "offline": False,
        "offline_timestamp": 0,
        "incognito_mode": False,
    }
    row.update(extra)
    return row


def extended_rows():
    """14 rows with known answers (see tests/test_parse_export.py)."""
    A, B, C, D = list(ARTISTS)
    rows = [
        ext_row("2022-01-05T08:00:00Z", A, "Harbour Lights", "Glow Season", 200000),
        ext_row("2022-01-05T08:04:00Z", A, "Harbour Lights", "Glow Season", 200000),
        ext_row("2022-01-06T19:00:00Z", A, "Slow Tide", "Glow Season", 180000),
        ext_row("2022-02-10T13:00:00Z", B, "Brass Morning", "Lagos to Leeds", 240000),
        ext_row("2022-02-10T13:05:00Z", B, "Red Earth", "Lagos to Leeds", 10000, skipped=True, reason_end="fwdbtn"),
        ext_row("2023-03-01T23:30:00Z", C, "Lluvia de Neón", "Tormenta", 210000),
        ext_row("2023-03-02T02:00:00Z", A, "Kite Weather", "Glow Season", 5000, skipped=True, reason_end="fwdbtn"),
        ext_row("2023-04-01T10:00:00Z", D, "Orange Hum", "Fuzz Garden", 300000),
        # missing metadata (track removed from Spotify)
        ext_row("2023-04-02T10:00:00Z", None, None, None, 120000, skipped=None, reason_end="trackdone"),
        # podcast
        ext_row("2023-04-03T07:00:00Z", None, None, None, 1800000, episode_name="Episode 12: Synthetic Talk",
                episode_show_name="The Made-Up Podcast", spotify_episode_uri="spotify:episode:SYNTH"),
        # audiobook
        ext_row("2023-04-04T21:00:00Z", None, None, None, 900000, audiobook_title="A Synthetic Novel",
                audiobook_uri="spotify:audiobook:SYNTH"),
        ext_row("2023-05-01T18:00:00Z", D, "Satellite Bloom", "Fuzz Garden", 250000),
        ext_row("2023-05-01T18:05:00Z", A, "Harbour Lights", "Glow Season", 200000),
        # duplicate of the row above (overlapping export files)
        ext_row("2023-05-01T18:05:00Z", A, "Harbour Lights", "Glow Season", 200000),
    ]
    return rows


def account_music():
    return [
        {"endTime": "2024-06-01 09:00", "artistName": "Mina Okafor", "trackName": "Brass Morning", "msPlayed": 230000},
        {"endTime": "2024-06-01 09:05", "artistName": "Mina Okafor", "trackName": "Red Earth", "msPlayed": 190000},
        {"endTime": "2024-06-02 22:10", "artistName": "Velvet Static", "trackName": "Orange Hum", "msPlayed": 15000},
        {"endTime": "2024-07-15 16:40", "artistName": "Los Relámpagos", "trackName": "Lluvia de Neón", "msPlayed": 205000},
    ]


def account_podcast():
    return [
        {"endTime": "2024-06-03 07:30", "podcastName": "The Made-Up Podcast", "episodeName": "Episode 13", "msPlayed": 1500000},
    ]


def library():
    return {
        "tracks": [
            {"artist": "Mina Okafor", "album": "Lagos to Leeds", "track": "Brass Morning", "uri": "spotify:track:SYNTH1"},
            {"artist": "Mina Okafor", "album": "Lagos to Leeds", "track": "Red Earth", "uri": "spotify:track:SYNTH2"},
            {"artist": "Velvet Static", "album": "Fuzz Garden", "track": "Orange Hum", "uri": "spotify:track:SYNTH3"},
        ],
        "albums": [{"artist": "Mina Okafor", "album": "Lagos to Leeds", "uri": "spotify:album:SYNTH"}],
        "artists": [{"name": "Mina Okafor", "uri": "spotify:artist:SYNTH"}],
        "shows": [],
    }


def userdata():
    # Must NEVER be opened by the parser. Values are fake.
    return {"username": "synthetic-user", "email": "nobody@example.invalid", "country": "ZZ",
            "birthdate": "1900-01-01", "postalCode": "00000"}


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    rows = extended_rows()
    dump(HERE / "extended" / "Streaming_History_Audio_2022-2023_0.json", rows[:7])
    dump(HERE / "extended" / "Streaming_History_Audio_2023_1.json", rows[6:])  # row 6 overlaps on purpose
    dump(HERE / "account" / "StreamingHistory_music_0.json", account_music())
    dump(HERE / "account" / "StreamingHistory_podcast_0.json", account_podcast())
    dump(HERE / "account" / "YourLibrary.json", library())
    dump(HERE / "account" / "Userdata.json", userdata())
    broken = HERE / "broken"
    broken.mkdir(parents=True, exist_ok=True)
    (broken / "StreamingHistory_music_0.json").write_text("", encoding="utf-8")
    (broken / "StreamingHistory_music_1.json").write_text("{not json", encoding="utf-8")
    dump(broken / "Streaming_History_Audio_2020_0.json", {"oops": "not a list"})
    dump(broken / "Streaming_History_Audio_2021_0.json", [{"foo": 1}, "bar"])
    z = HERE / "zipped" / "my_spotify_data.zip"
    z.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        def put(name, data):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # fixed time: reproducible bytes
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, data)
        put("Spotify Account Data/StreamingHistory_music_0.json", json.dumps(account_music()))
        put("Spotify Account Data/StreamingHistory_podcast_0.json", json.dumps(account_podcast()))
        put("Spotify Account Data/Userdata.json", json.dumps(userdata()))
        put("Spotify Account Data/Read Me First.pdf", b"%PDF-synthetic")
        put("__MACOSX/Spotify Account Data/._StreamingHistory_music_0.json", b"\x00\x05junk")
        put("Spotify Extended Streaming History/Streaming_History_Audio_2022-2023_0.json", json.dumps(extended_rows()))
        put("Spotify Extended Streaming History/Streaming_History_Video_2023.json", json.dumps([]))
    print("Fixtures written to %s" % HERE)


if __name__ == "__main__":
    os.chdir(HERE)
    main()
