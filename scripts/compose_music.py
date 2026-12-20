"""Original background tracks in the style the owner picked (20 Dec 2026): two reference TikToks measured at
136 BPM, D major, bright tonal sounds (plucks, bells, piano), light drums, a busy eighth-note groove (~4.5 notes/s)
and a quiet first ~4 s under the hook before the music kicks in. Melodies and arrangements here are our own.

    python scripts/compose_music.py     # needs fluidsynth + the FluidR3 GM soundfont (MIT); writes assets/music-lib/*.mp3
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pretty_midi as pm

ROOT = Path(__file__).resolve().parents[1]
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
BPM = 136
BEAT = 60 / BPM
BAR = 4 * BEAT
D = 62  # D4
# I - V - vi - IV in D major: D, A, Bm, G (root offsets from D, chord tones)
PROG = [(0, [0, 4, 7]), (7, [7, 11, 14]), (9, [9, 12, 16]), (5, [5, 9, 12])]
SCALE = [0, 2, 4, 5, 7, 9, 11]


def note(inst, pitch, start, dur, vel):
    inst.notes.append(pm.Note(velocity=int(max(1, min(127, vel))), pitch=int(pitch), start=start, end=start + dur))


def drums(inst, bar0, bars, style, intro_bars):
    for b in range(bar0, bar0 + bars):
        t0 = b * BAR
        if b < intro_bars:  # hook: only a soft shaker so the narrator owns the first seconds
            for e in range(8):
                note(inst, 70, t0 + e * BEAT / 2, .05, 22 + 10 * (e % 2))
            continue
        for q in range(4):
            note(inst, 36, t0 + q * BEAT, .1, 100 if q in (0, 2) else 80)  # four-on-the-floor kick
            if q in (1, 3):
                note(inst, 39 if style % 2 else 38, t0 + q * BEAT, .1, 92)  # clap or snare
        for e in range(8):
            note(inst, 42, t0 + e * BEAT / 2 + (0.02 if e % 2 else 0), .05, 70 if e % 2 else 55)  # hats, light swing
        if b % 4 == 3:
            for s in range(4):
                note(inst, 45 + s * 2, t0 + 3 * BEAT + s * BEAT / 4, .1, 70 + s * 8)  # tom fill into the next phrase


def motif(seed: int) -> list[tuple[float, int, float]]:
    """A one-bar eighth-note hook as (beat offset, scale degree, length in beats). Each track gets its own."""
    shapes = {
        0: [(0, 4, .5), (.5, 4, .5), (1, 2, .5), (1.5, 4, .5), (2, 7, .75), (3, 6, .5), (3.5, 4, .5)],
        1: [(0, 0, .5), (.5, 2, .5), (1, 4, .5), (1.5, 2, .25), (1.75, 4, .25), (2, 5, .5), (2.5, 4, .5), (3, 2, 1)],
        2: [(0, 7, .25), (.25, 6, .25), (.5, 4, .5), (1, 4, .5), (1.5, 5, .5), (2, 4, .5), (2.5, 2, .5), (3, 4, .5), (3.5, 0, .5)],
        3: [(0, 2, .5), (.5, 4, .5), (1, 7, .5), (1.5, 4, .5), (2.5, 5, .5), (3, 4, .5), (3.5, 2, .5)],
    }
    return shapes[seed]


def deg(d: int, root_shift: int = 0) -> int:
    o, i = divmod(d, 7)
    return D + 12 * o + SCALE[i] + root_shift


def track(name: str, seed: int, lead_prog: int, chord_prog: int, bass_prog: int, extra_prog: int | None, bars: int = 40,
          intro_bars: int = 2) -> Path:
    mid = pm.PrettyMIDI(initial_tempo=BPM)
    lead, chords, bass = pm.Instrument(lead_prog), pm.Instrument(chord_prog), pm.Instrument(bass_prog)
    sub = pm.Instrument(38)  # the references carry ~12% of their energy under 60 Hz: an 808-style sub on each beat
    kit = pm.Instrument(0, is_drum=True)
    extra = pm.Instrument(extra_prog) if extra_prog is not None else None
    m = motif(seed)
    for b in range(bars):
        t0 = b * BAR
        root, tones = PROG[b % 4]
        # chords: offbeat stabs (bouncy) after the intro, a soft held chord during it
        if b < intro_bars:
            for t in tones:
                note(chords, D - 12 + t + 12, t0, BAR * .95, 28)
        else:
            for e in range(8):
                if e % 2:
                    for t in tones:
                        note(chords, D - 12 + t + 12, t0 + e * BEAT / 2, BEAT * .35, 62)
        # bass: root on the beat, octave on the off-beat
        if b >= intro_bars:
            for e in range(8):
                note(bass, D - 24 + root + (12 if e % 2 else 0), t0 + e * BEAT / 2, BEAT * .4, 92 if e % 2 == 0 else 70)
            for q in (0, 2):
                note(sub, D - 36 + root, t0 + q * BEAT, BEAT * 1.6, 110)
        # lead: the motif follows the chord (shifted to the chord's scale step), answer phrase every 2nd bar
        if b >= intro_bars:
            shift = {0: 0, 7: 4, 9: 5, 5: 3}[root]
            phrase = m if (b // 2) % 2 == 0 else [(o, d + (1 if i % 3 == 0 else 0), l) for i, (o, d, l) in enumerate(m)]
            for o, d, l in phrase:
                if b % 8 == 7 and o >= 2:  # leave air at the end of each 8-bar section
                    continue
                note(lead, deg(d + shift) + (12 if seed in (0, 2) else 0), t0 + o * BEAT, l * BEAT * .9, 98)
            if extra is not None and b % 2 == 1:  # counter-melody: bells answering the lead
                for k, d in enumerate([4, 2, 0, 2]):
                    note(extra, deg(d + shift) + 24, t0 + (2 + k * .5) * BEAT, BEAT * .45, 70)
        elif extra is not None:  # intro: a light bell arpeggio teases the hook
            for k, d in enumerate([0, 2, 4, 7]):
                note(extra, deg(d) + 12, t0 + k * BEAT, BEAT * .9, 40)
    drums(kit, 0, bars, seed, intro_bars)
    mid.instruments += [lead, chords, bass, sub, kit] + ([extra] if extra is not None else [])
    out = ROOT / "assets" / "music-lib" / f"{name}.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    midi, wav = Path(f"/tmp/{name}.mid"), Path(f"/tmp/{name}.wav")
    mid.write(str(midi))
    subprocess.run(["fluidsynth", "-ni", "-g", "0.8", "-r", "44100", "-F", str(wav), SF2, str(midi)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af",
                    "highpass=f=30,acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=7",
                    "-ar", "44100", "-b:a", "160k", str(out)], check=True)
    print("wrote", out.name)
    return out


TRACKS = [  # GM programs (0-based): 12 marimba, 45 pizzicato, 33 finger bass, 9 glockenspiel, 80 square lead,
            # 4 electric piano, 38 synth bass, 114 steel drums, 24 nylon guitar, 78 whistle, 11 vibraphone
    ("ritmo-1-marimba", 0, 12, 45, 33, 9),
    ("ritmo-2-pluck", 1, 80, 4, 38, 11),
    ("ritmo-3-steel", 2, 114, 24, 33, 9),
    ("ritmo-4-whistle", 3, 78, 12, 38, 11),
]


def main() -> int:
    for t in TRACKS:
        track(*t)
    return 0


if __name__ == "__main__":
    sys.exit(main())
