"""Rhythm test videos: the explorer plays the beat with hands and feet, the viewer follows.

    python samples/rhythm/make.py still 1.0 6.2 ...   # contact sheet of those seconds -> /tmp/rhythm/sheet.jpg
    python samples/rhythm/make.py video out.mp4        # about 2 minutes on 4 CPUs
    SONG=hurricane python samples/rhythm/make.py cover out.jpg   # the thumbnail
    SONG=hurricane python samples/rhythm/make.py ...   # English video timed to a real song (see below)
    SONG=hurricane SONG_FILE=song.mp3 python ...       # the same with the recording mixed in, from a file the owner supplies

SONG=hurricane follows "Flower In A Hurricane" (Justice ft. Tame Impala, SZA, King Gizzard & the Lizard Wizard). Only its timing was measured, by
playing the official YouTube video (id 5dPwBWvmcbQ, 224.9 s): 126 BPM, the beat drops at 47.79 s and a new part starts at 64.93 s. The file
has our own drums only; the recording is never downloaded. Second 0 of the video = second 45.885 of the song.

The music of the default video is our own (written below, played with the FluidR3 soundfont, MIT). It is NOT "Pedra Filosofal": that song and
its recording are protected, so the sample only borrows the idea of the title. Needs fluidsynth, fluid-soundfont-gm, pretty_midi.
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from shorts.flat import Toon, _toon_page  # noqa: E402
from shorts.motion import _browser  # noqa: E402

HERE, TMP, FPS = Path(__file__).parent, Path("/tmp/rhythm"), 30
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
SONG = os.environ.get("SONG", "")
SONG_AT = 47.79 - 4 * 60 / 126   # the count-in bar before the drop
BPM = 126 if SONG else 100
B = 60 / BPM
LH, RH, LF, RF = range(4)

# one bar per entry: (beat, limb)
STEP = [(0, LF), (1, RF), (2, LF), (3, RF)]
L1 = [STEP, STEP, [(0, LF), (1, LF), (2, RF), (3, RF)], [(0, LF), (1, RF), (2, LF), (2.5, RF), (3, LF)]]
L2 = [[(0, LF), (1, RH), (2, RF), (3, LH)], [(0, LF), (1, RH), (2, RF), (3, LH)],
      [(0, LF), (1, LH), (1.5, RH), (2, RF), (3, LH), (3.5, RH)], [(0, LF), (0, RF), (1, LH), (1, RH), (2, LF), (2, RF), (3, LH), (3, RH)]]
L3 = [[(0, LF), (.5, RH), (1, RF), (1.5, LH), (2, LF), (2.5, RH), (3, RF), (3.5, LH)],
      [(0, LF), (.5, LH), (1, RF), (1.5, RH), (2, LF), (2.5, LH), (3, RF), (3.5, RH)],
      [(0, LF), (0, RH), (1, RF), (1, LH), (1.5, RH), (2, LF), (2, RH), (3, RF), (3, LH), (3.5, RH)],
      [(0, LF), (.5, RF), (1, LH), (1.5, RH), (2, LF), (2.5, RF), (3, LH), (3.25, RH), (3.5, LH), (3.75, RH)],
      [(0, LF), (0, RH), (.5, LH), (1, RF), (1.5, RH), (2, LF), (2, LH), (2.5, RH), (3, RF), (3.5, LH)],
      [(0, LF), (.5, RF), (1, LF), (1.5, RF), (2, LH), (2.25, RH), (2.5, LH), (2.75, RH), (3, LF), (3.5, RF)]]
if SONG:   # 4 + 5 + 8 bars, so that level 3 opens with the song's new part; a bar is 1.9 s, so nothing is faster than eighth notes
    L2 = [L2[0], L2[1], L2[2], L2[0], L2[3]]
    L3 = [L3[0], L3[1], [(0, LF), (.5, RF), (1, LH), (1.5, RH), (2, LF), (2.5, RF), (3, LH), (3.5, RH)], L3[2], L3[4],
          [(0, LF), (.5, RF), (1, LF), (1.5, RF), (2, LH), (2.5, RH), (3, LH), (3.5, RH)], L3[2],
          [(0, LF), (0, RF), (.5, LH), (1, RH), (1.5, LF), (2, RF), (2.5, LH), (3, LH), (3, RH), (3.5, LF), (3.5, RF)]]
BARS = [[]] + L1 + L2 + L3
FINAL = 4 * len(BARS) * B
NOTES = sorted([[round((4 * i + b) * B, 4), limb] for i, bar in enumerate(BARS) for b, limb in bar]
               + [[FINAL, limb] for limb in range(4)])
END, TOTAL = FINAL, FINAL + 4.2


def _t(bar: int) -> float:
    return round(4 * bar * B - .3, 3)


a, b, c = 1, 1 + len(L1), 1 + len(L1) + len(L2)
LEVELS = [{"a": 0, "b": 4 * B, "bg": 0, "name": "", "sub": ""},
          {"a": 4 * B, "b": _t(b), "bg": 0, "name": "Nível 1", "sub": "só os pés"},
          {"a": _t(b), "b": _t(c), "bg": 1, "name": "Nível 2", "sub": "pés e mãos"},
          {"a": _t(c), "b": END, "bg": 2, "name": "Nível 3", "sub": "boa sorte!"}]

if SONG:
    for lv, (name, sub) in zip(LEVELS[1:], (("Level 1", "feet only"), ("Level 2", "feet + hands"), ("Level 3", "good luck!"))):
        lv.update(name=name, sub=sub)


def drums(out: Path) -> Path:
    """The hits of the video plus a light hi-hat: it stays in time under the real song and has no notes to clash with it."""
    import pretty_midi as pm
    mid, kit = pm.PrettyMIDI(initial_tempo=BPM), pm.Instrument(0, is_drum=True)

    def n(pitch, t, vel):
        kit.notes.append(pm.Note(int(vel), pitch, t, t + .1))
    for q in range(4):
        n(37, q * B, 112)
    for e in range(8, round(FINAL / B * 2)):
        n(46 if e % 8 == 7 else 42, e * B / 2, 58 if e % 2 else 42)
    n(49, 4 * B, 84)
    n(49, FINAL, 100)
    for t, limb in NOTES:
        for p, v in {LF: [(36, 122), (41, 70)], RF: [(36, 112), (45, 84)], LH: [(39, 112), (62, 90)], RH: [(38, 104), (39, 84)]}[limb]:
            n(p, t, v)
    mid.instruments = [kit]
    mid.write(str(TMP / "tune.mid"))
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.7", "-r", "44100", "-F", str(TMP / "tune.wav"), SF2, str(TMP / "tune.mid")], check=True)
    fade, song = f"afade=t=out:st={TOTAL - 1.1}:d=1.1", os.environ.get("SONG_FILE")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(TMP / "tune.wav")]
    if song:
        cmd += ["-ss", str(SONG_AT), "-i", song, "-filter_complex", f"[0]volume=.45[a];[1]volume=.9[b];[a][b]amix=2:normalize=0,loudnorm=I=-14:TP=-1.5,{fade}"]
    else:
        cmd += ["-af", f"loudnorm=I=-16:TP=-1.5,{fade}"]
    subprocess.run([*cmd, "-t", str(TOTAL), "-ar", "44100", str(out)], check=True)
    return out


def music(out: Path) -> Path:
    import pretty_midi as pm
    mid = pm.PrettyMIDI(initial_tempo=BPM)
    ins = {k: pm.Instrument(p) for k, p in {"gtr": 24, "bass": 32, "str": 48, "ptg": 25, "acc": 21}.items()}
    kit = pm.Instrument(0, is_drum=True)

    def n(i, pitch, beat, dur, vel):
        i.notes.append(pm.Note(int(vel), int(pitch), beat * B, (beat + dur) * B))
    am, f, cc, gg, e, dm = (57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62), (52, 56, 59), (50, 57, 65)
    prog = [am, am, f, cc, gg, am, f, cc, e, dm, am, f, gg, dm, e]
    # our own melody (beat, pitch, length), one list per bar, from level 2 on
    tune = {5: [(0, 76, 1.5), (1.5, 72, .5), (2, 74, 1), (3, 71, 1)], 6: [(0, 69, 1), (1, 72, 1), (2, 77, 1.5), (3.5, 76, .5)],
            7: [(0, 79, 1.5), (1.5, 76, .5), (2, 72, 2)], 8: [(0, 71, 1), (1, 74, 1), (2, 80, 1), (3, 76, 1)],
            9: [(0, 77, .5), (.5, 81, .5), (1, 81, 1), (2, 79, .5), (2.5, 77, .5), (3, 74, 1)],
            10: [(0, 76, .5), (.5, 81, .5), (1, 84, 1), (2, 83, .5), (2.5, 81, .5), (3, 76, 1)],
            11: [(0, 77, .5), (.5, 81, .5), (1, 84, 1), (2, 86, .5), (2.5, 84, .5), (3, 81, 1)],
            12: [(0, 83, .5), (.5, 86, .5), (1, 83, .5), (1.5, 79, .5), (2, 83, 1), (3, 79, 1)],
            13: [(0, 81, .5), (.5, 77, .5), (1, 74, .5), (1.5, 77, .5), (2, 81, 1), (3, 86, 1)],
            14: [(0, 88, .5), (.5, 86, .5), (1, 83, .5), (1.5, 80, .5), (2, 83, .5), (2.5, 86, .5), (3, 88, 1)]}
    for i, ch in enumerate(prog):
        o, hi = 4 * i, [ch[0], ch[1] + 12, ch[2] + 12, ch[1] + 24]
        for k in range(8):   # finger-picked guitar
            n(ins["gtr"], hi[[0, 1, 2, 3, 2, 1, 2, 1][k]], o + k / 2, 1.4, (74 if k % 4 == 0 else 58) - (10 if i == 0 else 0))
        if i:
            n(ins["bass"], ch[0] - 12, o, 1.9, 84)
            n(ins["bass"], ch[0] - 5, o + 2, 1.9, 74)
        if i >= 5:
            for p in ch:
                n(ins["str"], p + 12, o, 4, 40 + (12 if i >= 9 else 0))
        if i >= 9:
            for k in (.5, 1.5, 2.5, 3.5):
                for p in ch[1:]:
                    n(ins["acc"], p + 12, o + k, .3, 46)
        for bt, p, d in tune.get(i, []):   # doubled strings, like a Portuguese guitar
            n(ins["ptg"], p, o + bt, d, 96)
            n(ins["ptg"], p - 12, o + bt + .02, d, 62)
    last = 4 * len(prog)
    for p in (45, 57, 61, 64, 69, 73, 76, 81):   # A major: the stone turned to gold
        n(ins["gtr"], p, last, 6, 88)
        n(ins["str"], p, last, 6, 58)
    n(ins["bass"], 45, last, 5, 95)
    n(kit, 49, last, 3, 92)
    for k in range(8):
        n(ins["ptg"], [81, 85, 88, 93][k % 4] + 0, last + .25 + k / 4, 1.5, 84 - k * 5)
    for q in range(4):   # count-in
        n(kit, 37, q, .1, 105)
    for t, limb in NOTES:   # every note the viewer plays is heard
        for p, v in {LF: [(36, 118), (41, 82)], RF: [(36, 104), (45, 96)], LH: [(62, 118), (54, 70)], RH: [(39, 108), (54, 78)]}[limb]:
            n(kit, p, t / B, .12, v)
    mid.instruments = [*ins.values(), kit]
    mid.write(str(TMP / "tune.mid"))
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.6", "-r", "44100", "-F", str(TMP / "tune.wav"), SF2, str(TMP / "tune.mid")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(TMP / "tune.wav"), "-t", str(TOTAL), "-af",
                    f"loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=out:st={TOTAL - 1.1}:d=1.1", "-ar", "44100", str(out)], check=True)
    return out


def _open(p, art: str = "game"):
    br = _browser(p)
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("pageerror", lambda e: print("page:", e, flush=True))
    html = _toon_page(Toon(folder=HERE, art=art, locale="en" if SONG else "pt", brand=""), 1080, 1920)
    consts = "".join(f"const {k}={json.dumps(v)};" for k, v in {
        "NOTES": NOTES, "LEVELS": LEVELS, "BEAT": B, "END": END, "BADGE": "FLOWER IN A HURRICANE" if SONG else "SEMANA DA MÚSICA PORTUGUESA",
        "THEME": "flower" if SONG else "stone"}.items())
    pg.set_content(html.replace("<script>", "<script>" + consts, 1))
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(200)
    return br, pg


def _part(job):
    from playwright.sync_api import sync_playwright
    f0, f1, out = job
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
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
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-i", str((drums if SONG else music)(TMP / "tune-n.wav")),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(out, round(TOTAL, 1), "s")


def still(times: list[float]) -> None:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    sheet = Image.new("RGB", (400 * min(4, len(times)), 711 * -(-len(times) // 4)))
    with sync_playwright() as p:
        br, pg = _open(p)
        for i, t in enumerate(times):
            pg.evaluate(f"draw({t}, {TOTAL})")
            sheet.paste(Image.open(io.BytesIO(pg.screenshot(type="jpeg", quality=88))).resize((400, 711)), (i % 4 * 400, i // 4 * 711))
        br.close()
    sheet.save(TMP / "sheet.jpg", quality=88)


def cover(out: Path) -> None:
    from playwright.sync_api import sync_playwright
    t = next(t for t, limb in NOTES if limb == RH and [t, LF] in NOTES and t > LEVELS[3]["a"])
    with sync_playwright() as p:
        br, pg = _open(p, "cover")
        pg.evaluate(f"draw({t}, {TOTAL})")
        pg.screenshot(path=str(out), type="jpeg", quality=93)
        br.close()


if __name__ == "__main__":
    TMP.mkdir(exist_ok=True)
    if sys.argv[1] == "cover":
        sys.exit(cover(Path(sys.argv[2])))
    still([float(x) for x in sys.argv[2:]]) if sys.argv[1] == "still" else video(Path(sys.argv[2]))
