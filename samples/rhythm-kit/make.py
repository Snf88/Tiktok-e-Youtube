"""Feet rhythm videos with one shared kit (kit.js) and one theme file per song.

    python samples/rhythm-kit/make.py uptown still 1.0 6.2 ...   # contact sheet -> /tmp/rhythm-uptown/sheet.jpg
    python samples/rhythm-kit/make.py uptown audio|cover|video <out>

The video has only a guide beat made here: neither the recording nor its melody is in it. The owner adds the official sound in TikTok.
Second 0 of the video = second 0 of the TikTok sound. Tempo and phase were measured in each sound on 29 Dec 2026 (strongest rises in four bands).
Choose a sound whose kick is strong from the first second (the owner rejected "Blue": its kick only comes in at 11 s). If it comes later, no steps before it ("intro").
Rules learned from the owner's corrections: every step on a beat, a step on 1 and 3 of every bar, and long notes start and end on a beat.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rhythm_boss_make", HERE.parent / "rhythm-boss" / "make.py")
g = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = g      # the render workers find it by name
spec.loader.exec_module(g)
LF, RF = g.LF, g.RF


def both(*beats, hold=0):
    return [(b, x, hold) for b in beats for x in (LF, RF)]


def hold(foot, beats, *taps):
    return [(0, foot, beats), *((b, LF + RF - foot, 0) for b in taps)]


def mix(first, *rest):
    """One foot first, then a stomp with both feet on 3."""
    return [(0, first, 0), (1, LF + RF - first, 0), *both(2), *rest]


SLOW, WALK = [(0, LF, 0), (2, RF, 0)], [(0, LF, 0), (1, RF, 0), (2, LF, 0), (3, RF, 0)]
WALK2 = [(b, LF + RF - x, d) for b, x, d in WALK]
STOMP, SKIP, SKIP2 = both(0, 2), [(0, LF, 0), (1, RF, 0), (2, LF, 0)], [(0, RF, 0), (1, LF, 0), (2, RF, 0)]
HL, HR = hold(LF, 2, 2), hold(RF, 2, 2)
HL3, HR3 = hold(LF, 3, 1, 2, 3), hold(RF, 3, 1, 2, 3)
ALL = both(0, 1, 2, 3)
LH, RH = 0, 1     # the hands (only in "royal"): balls to catch at the sides of the screen
CATCH, SAVE2 = [(0, LH, 0), (2, RH, 0)], [(b, x, 0) for b in (0, 2) for x in (LH, RH)]
RELAY, RELAY2 = [(0, LF, 0), (1, LH, 0), (2, RF, 0), (3, RH, 0)], [(0, RF, 0), (1, RH, 0), (2, LF, 0), (3, LH, 0)]
FEET_HANDS, CROSS = [*both(0), (2, LH, 0), (2, RH, 0)], [(0, LF, 0), (0, RH, 0), (2, RF, 0), (2, LH, 0)]
HL_SAVE, HR_SAVE = [(0, LF, 3), (1, LH, 0), (2, RH, 0), (3, LH, 0)], [(0, RF, 3), (1, RH, 0), (2, LH, 0), (3, RH, 0)]
FINAL = [*both(0), (1, LH, 0), (1, RH, 0), *both(2), (3, LH, 0), (3, RH, 0)]

# bpm, ph: beat b sounds at ph + b * 60 / bpm. levels: bars of each level after the two bars of the hook. end: the beat of the last hit.
SONGS = {
    # tiktok.com/music/StayinAlive-6740534232386373634 (60 s, a strong kick on every single beat from 0.18 s to the end: the model for new songs)
    "alive": dict(bpm=103.7, ph=.18, col=("#2FB58A", "#FF6A3C"), end=80, subs=("wake up, dino!", "press and HOLD!", "meteors!"), levels=[
        [SLOW, WALK, WALK2, STOMP, WALK],
        [WALK, STOMP, HL, HR, HL3, HR3, STOMP],
        [mix(LF), WALK, mix(RF), HL3, HR3, ALL]]),
    # tiktok.com/music/Blue-Da-Ba-Dee-Gabry-Ponte-Ice-Pop-Radio-6738435302177654786 (60 s, the full beat from 11.4 s, the chorus from beat 56)
    "blue": dict(bpm=128.03, ph=.207, col=("#FF4FA3", "#FFB01F"), end=84, subs=("moon walk", "press and HOLD!", "full colour!"), levels=[
        [SLOW, SLOW, SLOW, STOMP, WALK],
        [WALK, STOMP, HL, HR, WALK2, HL3, HR3],
        [mix(LF), WALK, mix(RF), WALK2, HL3, STOMP, ALL]]),
    # tiktok.com/music/Uptown-Funk-feat-Bruno-Mars-222447581480501248 (30 s, full band from beat 20)
    "uptown": dict(bpm=115.0, ph=.294, col=("#3F8CFF", "#FF4D5E"), end=48, tail=4.5, cover=9.6, subs=("sneak out", "press and HOLD!", "RUN!"), levels=[
        [SLOW, WALK, STOMP],
        [WALK, HL, HR, STOMP],
        [mix(LF), WALK, ALL]]),
    # tiktok.com/music/I-Gotta-Feeling-222488563148566528 (30 s, the kick comes in on beat 32)
    "feeling": dict(bpm=128.0, ph=.0305, col=("#19B26B", "#FF4FA3"), end=56, tail=3.6, subs=("get ready", "press and HOLD!", "midnight!"), levels=[
        [SLOW, WALK, STOMP],
        [HL, HR, STOMP],
        [WALK, STOMP, mix(LF), WALK2, mix(RF), ALL]]),
    # tiktok.com/music/Espresso-7364498342501435408 (60 s)
    "espresso": dict(bpm=104.0, ph=.150, col=("#2FB5A8", "#FF7A3C"), end=80, subs=("first sip", "press and HOLD!", "triple shot!"), levels=[
        [SLOW, SLOW, WALK, WALK, STOMP],
        [WALK, STOMP, HL, HR, HL3, HR3, STOMP],
        [mix(LF), WALK, mix(RF), HL3, HR3, ALL]]),
    # tiktok.com/music/CAN'T-STOP-THE-FEELING-6716394412970084353 (60 s, "CAN'T STOP THE FEELING!", the big part starts on beat 72)
    "stop": dict(bpm=113.0, ph=.045, col=("#8C5BFF", "#FF9A1F"), end=96, subs=("warm up", "press and HOLD!", "dance, dance, dance!"), levels=[
        [SLOW, SLOW, WALK, WALK, STOMP, STOMP],
        [WALK, STOMP, HL, HR, WALK2, STOMP, HL3, HR3, WALK, STOMP],
        [mix(LF), WALK, mix(RF), HL3, HR3, ALL]]),
    # tiktok.com/music/x-7693178966001633332 (60 s, drop on beat 16)
    "royal": dict(bpm=130.0, ph=.091, col=("#2F7BFF", "#FF5A2C"), end=104, intro=16, subs=("feet only", "now use your HANDS!", "hands + feet!"), levels=[
        [STOMP, WALK, WALK2, STOMP, WALK, STOMP],
        [CATCH, CATCH, SAVE2, RELAY, RELAY2, FEET_HANDS, RELAY, FEET_HANDS],
        [RELAY, FEET_HANDS, RELAY2, CROSS, FEET_HANDS, HL_SAVE, HR_SAVE, FINAL]]),
}
NAME = sys.argv[1]
C = SONGS[NAME]
INTRO = C.get("intro", 8)      # no steps before this beat: it must be where the song's kick comes in
g.BEATS = [round(C["ph"] + i * 60 / C["bpm"], 4) for i in range(C["end"] + 16)]
at, LAST = g.at, C["end"]
CHART = [bar for lv in C["levels"] for bar in lv]
assert INTRO + 4 * (len(CHART) - 1) < LAST <= INTRO + 4 * len(CHART), (INTRO + 4 * len(CHART), LAST)
g.NOTES = sorted([[round(at(INTRO + 4 * i + b), 4), x, round(d * 60 / C["bpm"], 4)] for i, bar in enumerate(CHART) for b, x, d in bar]
                 + [[round(at(LAST), 4), x, 0] for x in (LF, RF)])
g.END, g.TOTAL = round(at(LAST), 4), round(at(LAST) + C.get("tail", 4.6), 2)
_b = [0, INTRO]
for lv in C["levels"]:
    _b.append(_b[-1] + 4 * len(lv))
_b[-1] = LAST
g.LEVELS = [{"a": 0 if i == 0 else round(at(_b[i]) - (.25 if i > 1 else 0), 3), "b": round(at(_b[i + 1]) - (.25 if 0 < i < 3 else 0), 3), "bg": max(0, i - 1), "n": _b[i + 1],
             "name": n, "sub": s} for i, (n, s) in enumerate([("", ""), *((f"Level {k + 1}", x) for k, x in enumerate(C["subs"]))])]
g.TMP = Path(f"/tmp/rhythm-{NAME}")
g.TMP.mkdir(exist_ok=True)


def _arts() -> list[Path]:
    """The kung fu drawings with this theme's colours and first beat, then the theme and the kit."""
    s = (HERE.parent / "rhythm-kungfu" / "art.js").read_text(encoding="utf-8")
    for a, b in [("COL[2]='#19BFA6';COL[3]='#FF5C93'", f"COL[2]='{C['col'][0]}';COL[3]='{C['col'][1]}'"), ("const BAR3=3", "const BAR3=0"), ("const face=", "let face="), ("const ears=", "let ears="), ("const foot=", "let foot="), ("const paw=", "let paw="),
                 ("L92 392 Q0 414 -92 392 Z','#3A3244'", "L92 392 Q0 414 -92 392 Z',K.pants[1]"), ("L112 640 H-112 Z','#FFF8EC'", "L112 640 H-112 Z',K.pants[0]")]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    base = g.TMP / "base.js"
    base.write_text(s, encoding="utf-8")
    boss = g.TMP / "boss.js"      # hands (limbs 0 and 1) have their own pads: the deck, the shots and the life bar only follow the feet
    b = g.ARTS[0].read_text(encoding="utf-8")
    for x, y in [("const deck=", "let deck="), ("const HITS=NOTES.map", "const FNOTES=NOTES.filter(n=>n[1]>1),HITS=FNOTES.map"), ("if(n[1]==l){const a=t-(n[0]-LEAD_S)", "if(n[1]%2==l%2){const a=t-(n[0]-LEAD_S)")]:
        assert b.count(x) == 1, x
        b = b.replace(x, y)
    boss.write_text(b, encoding="utf-8")
    head, tail = s.split("const crack=", 1)
    head, fld = head.rsplit("const trail=", 1)
    base.write_text(head + "const trail=" + fld + "const crack=" + tail.replace("NOTES", "FNOTES"), encoding="utf-8")
    return [boss, base, HERE / f"{NAME}.js", HERE / "kit.js", HERE / "feet.js"]


def music(out: Path) -> Path:
    """Guide only: light drums on the beat, a stomp for every step and a roll while a foot is held."""
    import pretty_midi as pm
    kit = pm.Instrument(0, is_drum=True)
    dry = np.zeros(int((g.TOTAL + 1) * g.SR))

    def n(pitch, beat, vel):
        kit.notes.append(pm.Note(int(vel), pitch, at(beat), at(beat) + .1))

    def hit(kind, t, gain):
        x, i = g._drum(kind) * gain, int(t * g.SR)
        dry[i:i + len(x)] += x
    for q in range(INTRO):
        if q % 2 == 0 or q >= INTRO - 4:
            n(76, q, 118)
    for b in range(INTRO, LAST):
        q = b % 4
        hit("clap", at(b), .5) if q % 2 else hit("kick", at(b), .7)
        n(42, b, 80), n(42, b + .5, 62)
    n(49, LAST, 110)
    hit("kick", g.END, 1)
    for t, x, d in g.NOTES:
        hit("stomp" if x > 1 else "clap", t, .9 if x == LF else .78)
        for k in range(1, int(d / .075)):
            kit.notes.append(pm.Note(58 + min(40, k), 70, t + k * .075, t + k * .075 + .05))
    loud = g._master({}, kit, dry, g.TMP / "loud.wav", {}, 1.5, .62)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(loud), "-af", "volume=-4dB", str(out)], check=True)   # room for the AAC encoder
    return out


g.music = music

if __name__ == "__main__":
    g.ARTS = _arts()
    what, args = sys.argv[2], sys.argv[3:]
    if what == "still":
        g.still([float(x) for x in args])
    elif what == "cover":
        g.still([at(C.get("cover", 12))], "cover", Path(args[0]))
    else:
        {"audio": music, "video": g.video}[what](Path(args[0]))
