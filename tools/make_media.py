#!/usr/bin/env python3
"""Render the README pictures and demo GIF from the example conversations.

Needs Google Chrome (headless screenshots) and ffmpeg (GIF). Standard library only.

    python tools/make_media.py            # writes docs/assets/skill-*.png and docs/assets/demo.gif

The pictures are illustrations of the answer format, built from docs/examples/. They are not screenshots of a
live chat, and the README says so.
"""
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "docs" / "assets"
CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #FBF7F0; }
body { font: 17px/1.5 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; color: #1F1B16; padding: 28px; }
.win { background: #FFFDF9; border: 1px solid #E6DccF; border-radius: 18px; box-shadow: 0 10px 30px rgba(60,40,20,.08);
       overflow: hidden; }
.bar { display: flex; align-items: center; gap: 10px; padding: 14px 20px; border-bottom: 1px solid #EFE6DA;
       background: #F7F1E8; }
.dots i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; background: #E2D6C6; }
.bar .t { font: 600 15px/1 ui-serif, Georgia, serif; color: #6B6157; }
.bar .skill { margin-left: auto; font-size: 13px; color: #fff; padding: 4px 10px; border-radius: 999px; }
.chat { padding: 22px 26px 26px; }
.you { display: flex; justify-content: flex-end; margin-bottom: 18px; }
.you div { background: #1F1B16; color: #FBF7F0; padding: 10px 16px; border-radius: 16px 16px 4px 16px; max-width: 80%; }
.caret { display: inline-block; width: 2px; height: 1.1em; background: #FBF7F0; vertical-align: -3px; margin-left: 1px; }
.ai > * + * { margin-top: 14px; }
.ai p + p, .ai .card + .card, .ai p + .card, .ai h3 + p { margin-top: 8px; }
.path { font-weight: 600; } .path small { display: block; font-weight: 400; color: #6B6157; font-size: 14px; }
.card { border-left: 4px solid #E8A23B; padding: 2px 0 2px 14px; }
.card h4 { font-size: 17px; } .card h4 .m { font-weight: 400; color: #3F6E8C; font-size: 14px; }
.card p { color: #3A332B; } .card .ch { font-style: italic; color: #8C4A7A; }
.lf { color: #6B6157; }
.c1 { border-color: #E8A23B; } .c2 { border-color: #D9773A; } .c3 { border-color: #C2503F; }
.c4 { border-color: #8C4A7A; } .c5 { border-color: #3F6E8C; }
.acts { font-size: 15px; color: #6B6157; font-style: italic; }
.next { font-size: 15px; color: #3F6E8C; }
.pass { font-size: 15px; color: #6B6157; }
h3 { font: 600 20px/1.3 ui-serif, Georgia, serif; } h3 small { font: 400 14px sans-serif; color: #6B6157; }
b.k { color: #1F1B16; }
ul.l, ol.l { padding-left: 22px; } ul.l li + li, ol.l li + li { margin-top: 4px; }
pre { background: #F3ECE1; border-radius: 10px; padding: 12px 14px; font: 13.5px/1.45 ui-monospace, Menlo, monospace;
      color: #4A4239; }
.foot { text-align: center; color: #9C9084; font-size: 13px; margin-top: 14px; }
.hide { visibility: hidden; }
"""

SKILL_COLORS = {"bridge": "#D9773A", "taste-map": "#3F6E8C", "genre-guide": "#8C4A7A", "weekly-dig": "#C2503F"}


def e(s):
    return html.escape(s, quote=False)


def page(skill, prompt, body_parts, typed=None, show=None, footer=True):
    """body_parts: list of HTML strings revealed in order. show = how many to reveal (None = all)."""
    you = e(prompt if typed is None else prompt[:typed]) + ('<span class="caret"></span>' if typed is not None else "")
    parts = []
    for i, p in enumerate(body_parts):
        hidden = show is not None and i >= show
        parts.append(f'<div class="{"hide" if hidden else ""}">{p}</div>')
    ai = "".join(parts) if (typed is None or typed >= len(prompt)) else ""
    foot = '<p class="foot">Example answer · Beyond Your Loop</p>' if footer else ""
    return f"""<!doctype html><meta charset="utf-8"><style>{CSS}</style>
<div class="win"><div class="bar"><span class="dots"><i></i><i></i><i></i></span><span class="t">Chat with Claude</span>
<span class="skill" style="background:{SKILL_COLORS[skill]}">{skill}</span></div>
<div class="chat"><div class="you"><div>{you}</div></div><div class="ai">{ai}</div></div></div>{foot}"""


def card(n, artist, title, marker, change, text, listen):
    return (f'<div class="card c{n}"><h4>{n} · {e(artist)} — “{e(title)}” <span class="m">· {marker}</span></h4>'
            f'<p><span class="ch">Changes: {e(change)}.</span> {text}</p><p class="lf">🎧 {e(listen)}</p></div>')


# ---------- content (from docs/examples) ----------

BRIDGE_PROMPT = "I love “Redbone” by Childish Gambino. What should I listen to next?"
BRIDGE = [
    '<p class="path">🧭 Childish Gambino → Bootsy’s Rubber Band → Funkadelic → Khruangbin → Altın Gün → Mdou Moctar'
    '<small>near → mid · start: “Redbone”</small></p>',
    card(1, "Bootsy’s Rubber Band", "I’d Rather Be with You", "✓ web", "era",
         "Back to 1976: the same slow, falsetto-led funk ballad. <i>Documented:</i> “Redbone” is widely reported to be "
         "based on this song.", "The bass slides between notes under the vocal."),
    card(2, "Funkadelic", "Can You Get to That", "✓ web", "vocals",
         "The single falsetto becomes a gospel-style group chorus. <i>Sounds-like:</i> the same mid-tempo P-Funk circle.",
         "The call-and-response between the lead and the backing choir."),
    card(3, "Khruangbin", "Maria También", "✓ web", "era",
         "Forward to 2018: the groove stays laid-back, but voices almost disappear. <i>Sounds-like:</i> a pocket as "
         "relaxed as “Redbone”.", "The bass repeats one short figure while the guitar wanders."),
    card(4, "Altın Gün", "Goca Dünya", "✓ web", "place/language",
         "Same psychedelic groove; now a Turkish song. <i>Documented:</i> the band reworks Turkish folk songs and "
         "1970s Anatolian rock.", "How the keyboard doubles the vocal melody."),
    card(5, "Mdou Moctar", "Afrique Victime", "✓ web", "structure",
         "Instead of a tight song, a long build that keeps climbing. <i>Sounds-like:</i> the same hypnotic rhythm "
         "section as step 4.", "The moment the drums double up and the guitar solo takes off."),
    '<p class="acts">swap 3 · make it a playlist · tell me how these landed</p>'
    '<p class="next">↪ Say “tour of desert blues” for a 2-minute tour of where this ended.</p>',
]

TASTE_PROMPT = "Map my taste. I listen to Arctic Monkeys, The Strokes and Tame Impala on repeat. Can’t stand country."
TASTE = [
    '<h3>Your taste map <small>· from the artists you told me</small></h3>',
    '<p><b class="k">Your core.</b> Guitar-led indie with a swagger: tight, driving drums (The Strokes), sharp, wordy '
    'rock (Arctic Monkeys), and a soft spot for hazy, psychedelic production (Tame Impala). Big riffs, but always '
    'with a groove.</p>'
    '<p><b class="k">Your eras.</b> Mostly 2000s and 2010s indie, with strong echoes of 1960s–70s rock.</p>',
    '<p><b class="k">Three gaps worth trying</b></p><ol class="l">'
    '<li><b>Psychedelic rock beyond the US and UK</b> · the fuzz and haze Tame Impala draws on, from Brazil, Turkey '
    'and beyond</li><li><b>Post-punk</b> · the wiry guitars and locked-in rhythm sections behind The Strokes</li>'
    '<li><b>Psychedelic funk</b> · Tame Impala’s grooves, with the bass turned up</li></ol>',
    '<p>📒 Here’s your Music Passport. Save it and attach it next time:</p>'
    '<pre>passport_version: 1\nfavorites:\n  artists: [Arctic Monkeys, The Strokes, Tame Impala]\n'
    'dislikes:\n  genres: [country]\nadventurousness: 2\ndefault_distance: near</pre>',
    '<p class="next">↪ Want your first bridge? I’ll start from Tame Impala and take five small steps toward '
    'psychedelic rock from outside the US and UK.</p>',
]

GENRE_PROMPT = "What is bossa nova, and where should I start?"
GENRE = [
    '<h3>Bossa nova <small>· a 2-minute tour</small></h3>',
    '<p><b class="k">Where it came from.</b> Rio de Janeiro in the late 1950s, when young musicians slowed samba '
    'down, softened it, and mixed in the cool harmonies of American jazz. Sources differ on the first record: many '
    'point to João Gilberto’s 1958 “Chega de Saudade”, others to Elizeth Cardoso’s version that year.</p>'
    '<p><b class="k">Key artists.</b> João Gilberto, Antônio Carlos Jobim, Astrud Gilberto, Stan Getz.</p>',
    '<p><b class="k">Start here, easiest → hardest</b></p>'
    '<div class="card c1"><h4>1 · Stan Getz &amp; João Gilberto — “Corcovado” <span class="m">· ✓ web</span></h4>'
    '<p>Why first: soft, slow and gorgeous. <span class="lf">🎧 How quietly everyone plays.</span></p></div>'
    '<div class="card c3"><h4>2 · João Gilberto — “Chega de Saudade” <span class="m">· ✓ web</span></h4>'
    '<p>Why next: the song where the style clicked. <span class="lf">🎧 The guitar’s offbeat “stutter”.</span></p></div>'
    '<div class="card c5"><h4>3 · Antônio Carlos Jobim — “Wave” <span class="m">· ✓ web</span></h4>'
    '<p>The deep end: orchestral and harmonically rich. <span class="lf">🎧 Chords sliding under a simple melody.'
    '</span></p></div>',
    '<p><b class="k">Neighbors</b> samba · cool jazz · MPB</p>'
    '<p class="next">↪ Want one album a week from this corner of music? Say “start my weekly dig”.</p>',
]

DIG_PROMPT = ("📎 music-passport.md  ·  My weekly dig. The Gal Costa album was mixed. I loved the first half, "
              "but the noisier tracks lost me.")
DIG = [
    '<p>Thanks, that’s really useful. “Loved the first half, lost me on the noisy ones” tells me a lot.</p>',
    '<h3>💿 This week’s dig: Arthur Verocai — <i>Arthur Verocai</i> (1972) <small>· ✓ web</small></h3>'
    '<p>You loved the warm, groovy side of Gal Costa, and this keeps that and leaves out the noise. A Brazilian '
    'record that mixes soul, jazz and MPB with lush strings and a deep rhythm section. It sold little at the time and '
    'was later rediscovered by crate-diggers and hip-hop producers. About half an hour, so easy to play start to '
    'finish.</p>',
    '<p><b class="k">Two questions to listen with</b></p><ol class="l">'
    '<li>What do the strings add on the first track: sweetness, tension, or something else?</li>'
    '<li>Which song felt closest to Tame Impala’s hazy grooves?</li></ol>',
    '<p class="pass">📒 Updated Passport: Gal Costa saved as <i>mixed</i>, Arthur Verocai is your current dig.</p>'
    '<p class="next">↪ Want a bridge from this album to something new? Just say “bridge from it”.</p>',
]

PICTURES = [
    ("bridge", BRIDGE_PROMPT, BRIDGE),
    ("taste-map", TASTE_PROMPT, TASTE),
    ("genre-guide", GENRE_PROMPT, GENRE),
    ("weekly-dig", DIG_PROMPT, DIG),
]


def chrome():
    for p in CHROME_PATHS:
        if p and os.path.exists(p):
            return p
    sys.exit("Google Chrome not found.")


def fit_height(html_text, width, tmp):
    """Measure the rendered page height with headless Chrome."""
    src = Path(tmp) / "measure.html"
    src.write_text(html_text + "<script>document.title='H'+document.documentElement.scrollHeight</script>",
                   encoding="utf-8")
    dom = subprocess.run([chrome(), "--headless=new", "--disable-gpu", f"--window-size={width},400", "--dump-dom",
                          src.as_uri()], check=True, capture_output=True, text=True).stdout
    return int(re.search(r"<title>H(\d+)</title>", dom).group(1))


def shoot(html_text, out, width, height, scale, tmp):
    src = Path(tmp) / (out.stem + ".html")
    src.write_text(html_text, encoding="utf-8")
    subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--force-device-scale-factor={scale}", f"--window-size={width},{height}",
                    f"--screenshot={out}", src.as_uri()], check=True, capture_output=True)


def main():
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found.")
    ASSETS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for skill, prompt, parts in PICTURES:
            out = ASSETS / f"skill-{skill}.png"
            doc = page(skill, prompt, parts)
            shoot(doc, out, 860, fit_height(doc, 860, tmp), 2, tmp)
            print("wrote", out.relative_to(ROOT))

        # demo GIF: the prompt is typed, then the bridge appears piece by piece
        frames, durations = [], []
        gif_h = fit_height(page("bridge", BRIDGE_PROMPT, BRIDGE, footer=False), 860, tmp)
        steps = list(range(0, len(BRIDGE_PROMPT) + 1, 6))
        if steps[-1] != len(BRIDGE_PROMPT):
            steps.append(len(BRIDGE_PROMPT))
        for i, n in enumerate(steps):
            f = Path(tmp) / f"f{len(frames):03d}.png"
            shoot(page("bridge", BRIDGE_PROMPT, BRIDGE, typed=n, footer=False), f, 860, gif_h, 1, tmp)
            frames.append(f)
            durations.append(0.08 if i < len(steps) - 1 else 0.6)
        for k in range(1, len(BRIDGE) + 1):
            f = Path(tmp) / f"f{len(frames):03d}.png"
            shoot(page("bridge", BRIDGE_PROMPT, BRIDGE, show=k, footer=False), f, 860, gif_h, 1, tmp)
            frames.append(f)
            durations.append(4.0 if k == len(BRIDGE) else 1.1)
        lst = Path(tmp) / "frames.txt"
        lines = []
        for f, d in zip(frames, durations):
            lines += [f"file '{f}'", f"duration {d}"]
        lines.append(f"file '{frames[-1]}'")
        lst.write_text("\n".join(lines) + "\n")
        gif = ASSETS / "demo.gif"
        vf = "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-vf", vf, "-loop", "0", str(gif)], check=True)
        print("wrote", gif.relative_to(ROOT), f"({gif.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
