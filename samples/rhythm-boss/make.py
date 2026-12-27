"""Rhythm video 2: two lanes, only the feet, and the explorer as a pirate boss at the end of the ship's deck.

    python samples/rhythm-boss/make.py still 1.0 6.2 ...   # contact sheet -> /tmp/rhythm-boss/sheet.jpg
    python samples/rhythm-boss/make.py audio out.wav
    python samples/rhythm-boss/make.py cover out.jpg
    python samples/rhythm-boss/make.py video out.mp4        # about 2 minutes on 4 CPUs

Tune: "Drunken Sailor", a traditional shanty (Roud 322, in print since the 19th century), so nobody owns the melody. The arrangement is ours,
played with the FluidR3 soundfont (MIT) plus drums made here. Needs fluidsynth, fluid-soundfont-gm, pretty_midi, numpy.

    TUNE=ciao python samples/rhythm-boss/make.py ...   # same video with "Bella ciao"
"Bella ciao": anonymous Italian folk song; the notes follow the score "Volkslied aus Italien" on Wikimedia Commons (File:BellaCiao_Accordion.png).
Dance beat, bass and chords are ours and do not copy any of the 2018 remixes.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from shorts.flat import Toon, _toon_page  # noqa: E402
from shorts.motion import _browser  # noqa: E402

HERE, TMP, FPS, SR = Path(__file__).parent, Path("/tmp/rhythm-boss"), 30, 44100
ARTS = [HERE / "art.js"]   # drawings loaded after samples/rhythm/art.js, in order (samples/rhythm-jungle adds its own)
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
LF, RF = 2, 3
LEAD_S = 2.0     # seconds a note travels
CIAO = os.environ.get("TUNE") == "ciao"
PARTS = [(1, 112), (8, 112), (8, 120), (7, 128)] if CIAO else [(1, 108), (4, 108), (8, 118), (8, 128)]   # (bars, BPM): count-in and three levels, a little faster each time

BEATS = [0.0]
for bars, bpm in PARTS:
    for _ in range(4 * bars):
        BEATS.append(BEATS[-1] + 60 / bpm)
BEATS += [BEATS[-1] + 60 / 128 * k for k in range(1, 12)]


def at(beat: float) -> float:
    i = int(beat)
    return BEATS[i] + (beat - i) * (BEATS[i + 1] - BEATS[i])


SLOW, WALK = [(0, LF), (2, RF)], [(0, LF), (1, RF), (2, LF), (3, RF)]
JUMP = [(0, LF), (1, RF), (2, LF), (2, RF)]                                 # ends on both feet, then a rest
DOUBLE = [(0, LF), (0, RF), (2, LF), (2, RF)]
ROLL = [(0, LF), (1, RF), (2, LF), (2.5, RF), (3, LF)]
CHART = [[], SLOW, SLOW, WALK, WALK,
         WALK, WALK, WALK, JUMP, DOUBLE, WALK, DOUBLE, JUMP,
         WALK, ROLL, WALK, ROLL, DOUBLE, ROLL, DOUBLE, ROLL]
if CIAO:   # the "ciao, ciao, ciao" (4th bar of the verse) is stamped by both feet from level 2 on
    CHART = [[], SLOW, SLOW, SLOW, [(0, LF), (1, RF), (2, LF)], WALK, WALK, WALK, SLOW,
             WALK, WALK, WALK, [(0, LF), (0, RF), (1, LF), (1, RF), (2, LF), (2, RF)], WALK, WALK, JUMP, DOUBLE,
             WALK, WALK, ROLL, [(0, LF), (0, RF), (1, LF), (1, RF), (2, LF), (2, RF)], ROLL, WALK, ROLL]
LAST = 4 * len(CHART)
NOTES = sorted([[round(at(4 * i + b), 4), limb] for i, bar in enumerate(CHART) for b, limb in bar] + [[round(at(LAST), 4), x] for x in (LF, RF)])
END, TOTAL = round(at(LAST), 4), round(at(LAST) + 4.4, 2)
_b = [0, 4, 36, 68, LAST] if CIAO else [0, 4, 20, 52, LAST]
LEVELS = [{"a": 0 if i == 0 else round(at(_b[i]) - (.25 if i > 1 else 0), 3), "b": round(at(_b[i + 1]) - (.25 if 0 < i < 3 else 0), 3), "bg": max(0, i - 1), "n": _b[i + 1],
           "name": n, "sub": s} for i, (n, s) in enumerate([("", ""), ("Level 1", "nice and slow"), ("Level 2", "gold bar = both feet"), ("Level 3", "storm mode!")])]

# one bar = one line of the song: (beat, pitch, length); D dorian
VERSE = [[(0, 69, .5), (.5, 69, .25), (.75, 69, .25), (1, 69, .5), (1.5, 69, .25), (1.75, 69, .25), (2, 69, .5), (2.5, 62, .5), (3, 65, .5), (3.5, 69, .5)],
         [(0, 67, .5), (.5, 67, .25), (.75, 67, .25), (1, 67, .5), (1.5, 67, .25), (1.75, 67, .25), (2, 67, .5), (2.5, 60, .5), (3, 64, .5), (3.5, 67, .5)],
         [(0, 69, .5), (.5, 69, .25), (.75, 69, .25), (1, 69, .5), (1.5, 69, .25), (1.75, 69, .25), (2, 69, .5), (2.5, 71, .5), (3, 72, .5), (3.5, 74, .5)],
         [(0, 72, .5), (.5, 69, .5), (1, 67, .5), (1.5, 64, .5), (2, 62, 1), (3, 62, 1)]]
CHORUS = [[(0, 69, 1), (1, 69, .75), (1.75, 69, .25), (2, 69, .5), (2.5, 62, .5), (3, 65, .5), (3.5, 69, .5)],
          [(0, 67, 1), (1, 67, .75), (1.75, 67, .25), (2, 67, .5), (2.5, 60, .5), (3, 64, .5), (3.5, 67, .5)],
          [(0, 69, 1), (1, 69, .75), (1.75, 69, .25), (2, 69, .5), (2.5, 71, .5), (3, 72, .5), (3.5, 74, .5)], VERSE[3]]
TUNE = [[]] + VERSE + VERSE + CHORUS + VERSE + CHORUS
DM, CC = (50, 57, 62, 65), (48, 55, 60, 64)
ROOTS = [[DM, DM]] + 5 * [[DM, DM], [CC, CC], [DM, DM], [CC, DM]]


def _drum(kind: str) -> np.ndarray:
    n = np.arange(int(SR * {"kick": .32, "clap": .22, "stomp": .3}[kind])) / SR
    rng = np.random.default_rng(7)
    if kind == "clap":
        x = np.diff(rng.standard_normal(len(n) + 1)) * np.exp(-n * 26)
        for d in (.011, .023):
            k = int(d * SR)
            x[k:] += .7 * x[:-k]
        return .33 * x / np.abs(x).max() * 1.6
    f0, f1, dec = (150, 47, 9) if kind == "kick" else (95, 62, 13)
    ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-n * 34)) / SR
    x = np.sin(ph) * np.exp(-n * dec)
    if kind == "stomp":    # a boot on wood
        knock = np.convolve(rng.standard_normal(len(n)), np.ones(14) / 14, "same") * np.exp(-n * 55)
        x = .6 * x + 1.5 * knock
    return x / np.abs(x).max()


def _master(ins: dict, kit, dry: np.ndarray, out: Path, vol: dict, band: float, drums: float) -> Path:
    import pretty_midi as pm
    mid = pm.PrettyMIDI()
    mid.instruments = [*ins.values(), kit]
    for k, v in vol.items():
        ins[k].control_changes.append(pm.ControlChange(7, v, 0))
    mid.write(str(TMP / "t.mid"))
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.55", "-r", str(SR), "-F", str(TMP / "band.wav"), SF2, str(TMP / "t.mid")], check=True)
    with wave.open(str(TMP / "dry.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes((np.tanh(dry * .8) * 30000).astype("<i2").tobytes())
    # one fixed gain for the whole song (a moving loudness filter made the loud levels quieter than the first one)
    pre = str(TMP / "pre.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(TMP / "band.wav"), "-i", str(TMP / "dry.wav"), "-filter_complex",
                    f"[0]volume={band}[a];[1]aformat=channel_layouts=stereo,volume={drums}[b];[a][b]amix=2:normalize=0:duration=longest,"
                    "acompressor=threshold=-14dB:ratio=2:attack=12:release=150", "-t", str(TOTAL), "-ar", str(SR), "-c:a", "pcm_f32le", pre], check=True)
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain = -13.5 - float(log.rsplit("I:", 1)[1].split("LUFS")[0])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pre, "-af", f"volume={gain:.2f}dB,alimiter=limit=.84:attack=4:release=60:level=0,"
                    f"afade=t=out:st={TOTAL - 1.2}:d=1.2", "-ar", str(SR), str(out)], check=True)
    return out


PICKUP = [(2.5, 69, .5), (3, 74, .5), (3.5, 76, .5)]
CIAO_VERSE = [[(0, 77, .5), (.5, 74, 1.9), *PICKUP], [(0, 77, .5), (.5, 74, 1.9), *PICKUP],
              [(0, 77, 1), (1, 76, .5), (1.5, 74, .5), (2, 77, 1), (3, 76, .5), (3.5, 74, .5)],
              [(0, 81, 1), (1, 81, 1), (2, 81, .5), (2.5, 81, .5), (3, 79, .5), (3.5, 81, .5)],
              [(0, 82, .5), (.5, 82, 1.9), (2.5, 82, .5), (3, 81, .5), (3.5, 79, .5)],
              [(0, 82, .5), (.5, 81, 1.9), (2.5, 81, .5), (3, 79, .5), (3.5, 77, .5)],
              [(0, 76, 1), (1, 81, 1), (2, 77, 1), (3, 76, 1)], [(0, 74, 2.4), *PICKUP]]
CIAO_TUNE = [PICKUP] + (CIAO_VERSE * 3)[:23]


def music_ciao(out: Path) -> Path:
    """The melody in front (piano, then a synth lead) over a light dance beat."""
    import pretty_midi as pm
    prog = {"pno": 0, "mar": 12, "lead": 81, "acc": 21, "whi": 78, "bass": 38, "chd": 4, "pad": 89}
    ins = {k: pm.Instrument(p) for k, p in prog.items()}
    kit = pm.Instrument(0, is_drum=True)
    dry = np.zeros(int((TOTAL + 1) * SR))

    def n(i, pitch, beat, dur, vel):
        i.notes.append(pm.Note(int(vel), int(pitch), at(beat), at(beat + dur * .95)))

    def hit(kind, t, gain):
        x, i = _drum(kind) * gain, int(t * SR)
        dry[i:i + len(x)] += x
    dm, gm, a7 = (38, 62, 65, 69), (43, 62, 67, 70), (45, 61, 64, 67)
    chords = [dm, dm, dm, dm, gm, dm, a7, dm]
    for q in range(4):
        n(kit, 37, q, .1, 116)
        hit("stomp", at(q), .5)
    for i, bar in enumerate(CIAO_TUNE):
        o, lv = 4 * i, 0 if i == 0 else 1 if i < 9 else 2 if i < 17 else 3
        for b, p, d in bar:
            n(ins["pno"], p, o + b, d, 112)
            n(ins["pno"], p - 12, o + b, d, 84)
            n(ins["mar"], p, o + b, min(d, .5), 100)
            if lv >= 2 or i == 8 and b >= 2.5:
                n(ins["lead"], p, o + b, d, 92)
            if lv == 3 or i == 16 and b >= 2.5:
                n(ins["whi"], p + 12, o + b, d, 84)
                n(ins["acc"], p, o + b, d, 96)
        if not lv:
            continue
        c = chords[(i - 1) % 8]
        for p in c[1:]:
            n(ins["pad"], p - 12, o, 4, 50)
        for k in range(8):   # bass on the off-beats, chords stabbing with it
            if lv == 1:
                if k in (0, 4):
                    n(ins["bass"], c[0], o + k / 2, 1.5, 84)
            elif k % 2:
                n(ins["bass"], c[0] + (12 if k == 7 else 0), o + k / 2, .42, 104)
                for p in c[1:]:
                    n(ins["chd"], p, o + k / 2, .3, 78)
        stop = i in (12, 20)   # the band leaves room for the three "ciao"
        for q in range(4):
            if lv >= 2 and not stop:
                hit("kick", at(o + q), .8)
                n(kit, 42, o + q + .25, .1, 42)
                n(kit, 46 if lv == 3 else 42, o + q + .5, .2, 76)
                n(kit, 42, o + q + .75, .1, 42)
            elif lv == 1:
                n(kit, 70, o + q + .5, .1, 70)
            if q % 2 and not stop:
                hit("clap", at(o + q), .5 if lv == 1 else .72)
        if i in (8, 16, 23):
            for k in range(8):
                n(kit, 38, o + 2 + k / 4, .1, 52 + 8 * k)
        if i in (9, 17):
            n(kit, 49, o, 1, 106)
    for p in (38, 50, 62, 65, 69, 74):
        for k in ("pno", "acc", "pad", "lead"):
            n(ins[k], p, LAST, 3.5, 92)
    n(kit, 49, LAST, 2, 118)
    hit("kick", END, 1)
    for t, limb in NOTES:
        hit("stomp", t, .85 if limb == LF else .72)
    return _master(ins, kit, dry, out, {"pno": 122, "mar": 86, "lead": 88, "acc": 82, "whi": 58, "bass": 92, "chd": 66, "pad": 58}, 1.5, .62)


def music(out: Path) -> Path:
    if CIAO:
        return music_ciao(out)
    import pretty_midi as pm
    prog = {"acc": 21, "fid": 40, "tin": 74, "bass": 33, "saw": 38, "gtr": 29, "cho": 52, "brs": 61, "str": 48}
    ins = {k: pm.Instrument(p) for k, p in prog.items()}
    kit = pm.Instrument(16, is_drum=True)   # power kit

    def n(i, pitch, beat, dur, vel):
        i.notes.append(pm.Note(int(vel), int(pitch), at(beat), at(beat + dur * .94)))
    dry = np.zeros(int((TOTAL + 1) * SR))

    def hit(kind, t, gain):
        x, i = _drum(kind) * gain, int(t * SR)
        dry[i:i + len(x)] += x
    for q in range(4):
        n(kit, 37, q, .1, 118)
        hit("stomp", at(q), .5)
    for i, bar in enumerate(TUNE):
        o, lv = 4 * i, 0 if i == 0 else 1 if i < 5 else 2 if i < 13 else 3
        if not lv:
            n(ins["str"], 50, 0, 4, 46)
            n(ins["str"], 57, 0, 4, 40)
            continue
        ch = CHORUS is not None and (9 <= i <= 12 or i >= 17)
        for b, p, d in bar:
            n(ins["acc"], p, o + b, d, 104 if b % 1 == 0 else 90)
            if lv >= 2:
                n(ins["fid"], p + 12, o + b, d, 88)
            if ch:
                n(ins["cho"], p, o + b, d, 92)
                n(ins["cho"], p - 12, o + b, d, 100)
                n(ins["brs"], p, o + b, d, 74)
            if lv == 3:
                n(ins["tin"], p + 12, o + b, d, 84)
        for h, c in enumerate(ROOTS[i]):
            r = c[0]
            for k in range(4):   # oom-pah: bass on the beat, chord off the beat
                b = o + 2 * h + k / 2
                if k % 2 == 0:
                    n(ins["bass"], (r if k == 0 else r + 7) - 12, b, .45, 108)
                else:
                    for p in c[1:]:
                        n(ins["acc"], p, b, .28, 60)
                if lv >= 2:
                    n(ins["saw"], r - 12, b, .4, 92 if k else 66)
            if lv == 3:   # pirate rock for the storm
                for k in range(4):
                    for p in (r - 12, r - 5, r):
                        n(ins["gtr"], p, o + 2 * h + k / 2, .42, 74 if k % 2 else 88)
        for q in range(4):
            if lv >= 2:
                hit("kick", at(o + q), .8)
                n(kit, 46 if lv == 3 else 42, o + q + .5, .2, 74)
                n(kit, 42, o + q + .25, .1, 40)
                n(kit, 42, o + q + .75, .1, 40)
            if q % 2:
                hit("clap", at(o + q), .55 if lv == 1 else .8)
                if lv >= 2:
                    n(kit, 38, o + q, .2, 96)
        if i in (4, 8, 12, 16):   # fill into the next part
            for k, p in enumerate((45, 45, 43, 43, 41, 41, 38, 38)):
                n(kit, p, o + 3 + k / 8, .1, 78 + 5 * k)
        if i in (5, 9, 13, 17):
            n(kit, 49, o, 1, 104)
    for p in (38, 50, 57, 62, 66, 69, 74):   # the last chord turns to major
        for k in ("acc", "str", "cho", "brs"):
            n(ins[k], p, LAST, 3.5, 88)
    for k, p in enumerate((74, 78, 81, 86)):
        n(ins["fid"], p, LAST + k / 4, 3.4 - k / 4 if k == 3 else .25, 100)
    n(kit, 49, LAST, 2, 118)
    n(kit, 57, LAST, 2, 110)
    hit("kick", END, 1)
    for t, limb in NOTES:   # the player's feet
        hit("stomp", t, .95 if limb == LF else .8)
    return _master(ins, kit, dry, out, {"acc": 100, "fid": 78, "tin": 62, "bass": 104, "saw": 78, "gtr": 62, "cho": 96, "brs": 66, "str": 70}, 1.6, .55)


def _open(p, art: str = "game"):
    br = _browser(p)
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("pageerror", lambda e: print("page:", e, flush=True))
    html = _toon_page(Toon(folder=ROOT / "samples" / "rhythm", art=art, locale="en", brand=""), 1080, 1920)
    consts = "".join(f"const {k}={json.dumps(v)};" for k, v in {
        "NOTES": NOTES, "LEVELS": LEVELS, "BEATS": BEATS, "BEAT": 60 / 118, "END": END, "LEAD_S": LEAD_S, "BADGE": ""}.items())
    head, tail = html.rsplit("</script>", 1)
    pg.set_content(head.replace("<script>", "<script>" + consts, 1) + "\n" + "\n".join(a.read_text(encoding="utf-8") for a in ARTS) + "</script>" + tail)
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    return br, pg


def _part(job):
    from playwright.sync_api import sync_playwright
    f0, f1, out = job
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "23", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        br, pg = _open(p)
        for f in range(f0, f1):
            pg.evaluate(f"draw({f / FPS}, {TOTAL})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        br.close()
    ff.stdin.close()
    assert ff.wait() == 0
    return out


def video(out: Path) -> None:
    n, w = round(TOTAL * FPS), 4
    with ProcessPoolExecutor(w) as ex:
        parts = list(ex.map(_part, [(n * i // w, n * (i + 1) // w, str(TMP / f"p{i}.mp4")) for i in range(w)]))
    (TMP / "list.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-i", str(music(TMP / "mix.wav")),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)


def still(times: list[float], art: str = "game", out: Path | None = None) -> None:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    sheet = Image.new("RGB", (400 * min(4, len(times)), 711 * -(-len(times) // 4)))
    with sync_playwright() as p:
        br, pg = _open(p, art)
        for i, t in enumerate(times):
            pg.evaluate(f"draw({t}, {TOTAL})")
            shot = pg.screenshot(type="jpeg", quality=93)
            if out:
                out.write_bytes(shot)
            sheet.paste(Image.open(io.BytesIO(shot)).resize((400, 711)), (i % 4 * 400, i // 4 * 711))
        br.close()
    sheet.save(TMP / "sheet.jpg", quality=88)


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    what, args = sys.argv[1], sys.argv[2:]
    if what == "still":
        still([float(x) for x in args])
    elif what == "cover":
        still([at(56.9)], "cover", Path(args[0]))
    else:
        {"audio": music, "video": video}[what](Path(args[0]))
