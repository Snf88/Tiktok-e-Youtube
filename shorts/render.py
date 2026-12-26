"""Assembles images + narration + music + captions into a vertical MP4 with ffmpeg."""
from __future__ import annotations

import random
from pathlib import Path

from .config import ROOT
from .media import loudness, run

MOTIONS = [
    # (zoom expression, x expression, y expression); `p` = progress 0..1
    ("1.0+0.10*p", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),          # zoom in, centre
    ("1.10-0.10*p", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),         # zoom out
    ("1.10", "(iw-iw/zoom)*p", "ih/2-(ih/zoom/2)"),                  # pan left->right
    ("1.10", "(iw-iw/zoom)*(1-p)", "ih/2-(ih/zoom/2)"),              # pan right->left
    ("1.04+0.08*p", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*(1-p)"),       # zoom in drifting up
]


def scene_clip(img: Path, seconds: float, cfg: dict, out: Path, index: int, graphic: dict | None = None,
               flat: Path | None = None, words: list | None = None) -> None:
    """Picture (with slow zoom/pan) in the middle band over a blurred, darkened copy of itself."""
    v = cfg["video"]
    w, h, fps = v["width"], v["height"], v["fps"]
    ih = v.get("image_height", h)
    top = v.get("top_band", 0) if ih < h else 0
    frames = max(1, int(round(seconds * fps)))
    z, x, y = MOTIONS[index % len(MOTIONS)]
    p = f"(on/{frames})"
    zp = (f"zoompan=z='{z.replace('p', p)}':x='{x.replace('p', p)}':y='{y.replace('p', p)}'"
          f":d={frames}:s={w}x{ih}:fps={fps}")
    # Upscale 4x first: zoompan rounds x/y to whole pixels, which looks like shaking at 1.5x.
    fg = f"scale={w * 4}:{ih * 4}:force_original_aspect_ratio=increase:flags=bicubic,crop={w * 4}:{ih * 4},{zp}"
    anim = None
    if flat:
        from .flat import render_scene
        # a scene filmed ahead of time (longform.py films several at once) comes as an .mp4 and is used as it is
        ready = isinstance(flat, Path) and flat.suffix == ".mp4"
        anim = flat if ready else render_scene(flat, seconds, cfg, out.with_name(out.stem + "_flat.mp4"), words)
    if not anim and v.get("animation") == "parallax":
        try:
            from .animate import animate
            anim = out.with_name(out.stem + "_anim.mp4")
            if not animate(img, seconds, cfg, anim, index):
                anim = None
        except Exception as e:  # never lose a video because of the animation step
            print(f"  animation failed on scene {index + 1} ({str(e)[:120]}); using zoom")
            anim = None
    if anim:
        fg = "null"
    if ih >= h:
        vf = f"[{1 if anim else 0}:v]{fg},format=yuv420p[v]"
    else:
        bg = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=40:3,"
              f"eq=brightness=-0.28:saturation=0.8,zoompan=z=1:d={frames}:s={w}x{h}:fps={fps}")
        src = "[1:v]null[fg]" if anim else f"[b]{fg}[fg]"
        vf = f"[0:v]split[a][b];[a]{bg}[bg];{src};[bg][fg]overlay=0:{top},format=yuv420p[v]"
        if anim:
            vf = vf.replace("[0:v]split[a][b];[a]", "[0:v]").replace("[b]", "")
    extra = ["-i", str(anim)] if anim else []
    overlay = None
    if graphic:
        try:
            from .motion import render_overlay
            overlay = render_overlay(graphic, seconds, cfg, out.with_name(out.stem + "_gfx"))
        except Exception as e:
            print(f"  graphic failed on scene {index + 1} ({str(e)[:120]}); skipped")
    if overlay:
        n = 2 if anim else 1
        extra += ["-framerate", str(fps), "-i", str(overlay)]
        vf = vf.replace(",format=yuv420p[v]", f"[pre];[pre][{n}:v]overlay=0:{top}:eof_action=pass,format=yuv420p[v]")
    run(["ffmpeg", "-y", "-i", str(img), *extra, "-filter_complex", vf, "-map", "[v]", "-frames:v", str(frames),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(fps), str(out)])


def pick_music(cfg: dict) -> Path | None:
    if cfg["video"].get("music_volume", 0) <= 0:
        return None
    folder = ROOT / cfg["video"].get("music_dir", "assets/music")
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in {".mp3", ".m4a", ".wav", ".ogg"}) if folder.is_dir() else []
    if not files:
        return None
    fixed = folder / str(cfg["video"].get("music_file") or "")
    if cfg["video"].get("music_file") and fixed.is_file():
        return fixed  # a video's script.json can pick its track
    key = cfg.get("_title")  # same title -> same track, so a preview and its published video sound the same
    return files[sum(map(ord, key)) % len(files)] if key else random.choice(files)


VOICE_LUFS = -20.0   # music_volume is set for a narration this loud


def music_bus(music: str, voice: str, voice_lufs: float, cfg: dict) -> tuple[str, str]:
    """(filters, output label) of the background music under the stream `voice`, which the filters use up when ducking.
    It keeps the same distance to the voice however loud that voice is (the TikTok voices are louder than Edge)."""
    v = cfg["video"]
    gain = voice_lufs - VOICE_LUFS if voice_lufs > -50 else 0.0
    level = f"{music}volume={v['music_volume']},volume={gain:.2f}dB,aformat=channel_layouts=stereo"
    if not v.get("music_duck"):
        return f"{level}[m]", "[m]"
    # music dips while the narrator speaks and comes back up in the pauses
    return (f"{level}[m0];{voice}volume={-gain:.2f}dB[key];"
            "[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[m]"), "[m]"


def sfx_track(scenes: list[dict], cfg: dict, work: Path) -> Path | None:
    """A whoosh on every scene cut (video.sfx_volume > 0 and assets/sfx/whoosh.wav present), as one wav."""
    vol = float(cfg["video"].get("sfx_volume", 0) or 0)
    wh = ROOT / "assets" / "sfx" / "whoosh.wav"
    if vol <= 0 or not wh.exists() or len(scenes) < 2:
        return None
    starts, t = [], 0.0
    for s in scenes[:-1]:
        t += s["seconds"]
        starts.append(max(0.0, t - 0.22))  # the whoosh peaks right on the cut
    total = sum(s["seconds"] for s in scenes)
    ins = sum((["-i", str(wh)] for _ in starts), [])
    f = [f"[{i}:a]aformat=channel_layouts=stereo,adelay={int(st * 1000)}|{int(st * 1000)}[w{i}]" for i, st in enumerate(starts)]
    f.append("".join(f"[w{i}]" for i in range(len(starts))) + f"amix=inputs={len(starts)}:normalize=0,"
             f"volume={vol},apad=whole_dur={total:.3f},atrim=0:{total:.3f}[s]")
    out = work / "sfx.wav"
    run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(f), "-map", "[s]", str(out)])
    return out


def render(scenes: list[dict], ass_path: Path, cfg: dict, work: Path, out: Path) -> Path:
    """scenes: [{image, audio, seconds}] in order. Returns `out`."""
    v = cfg["video"]
    clips = []
    for i, s in enumerate(scenes):
        clip = work / f"clip_{i:02d}.mp4"
        scene_clip(s["image"], s["seconds"], cfg, clip, i, s.get("graphic"), s.get("flat"), s.get("words"))
        clips.append(clip)
    (work / "clips.txt").write_text("".join(f"file '{c.name}'\n" for c in clips))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips.txt", "-c", "copy", "video.mp4"], cwd=work)

    # Narration: each scene's audio padded to its scene length, then concatenated.
    inputs, filt = [], []
    for i, s in enumerate(scenes):
        inputs += ["-i", str(s["audio"])]
        filt.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=stereo,apad=whole_dur={s['seconds']:.3f}[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(len(scenes))) + f"concat=n={len(scenes)}:v=0:a=1[out]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "narration.wav"], cwd=work)

    music = pick_music(cfg)
    cmd = ["ffmpeg", "-y", "-i", "video.mp4", "-i", "narration.wav"]
    fonts = ROOT / "assets" / "fonts"
    vf = f"ass={ass_path.name}:fontsdir={fonts}"
    sfx = sfx_track(scenes, cfg, work)
    voice = "[1:a]"
    n = 2
    af = ""
    if sfx:
        cmd += ["-i", str(sfx)]
        af += f"[1:a][{n}:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[vs];"
        voice, n = "[vs]", n + 1
    if music:
        cmd += ["-stream_loop", "-1", "-i", str(music)]
        if v.get("music_duck"):
            af += f"{voice}asplit=2[vo][sc];"
            voice = "[vo]"
        bus, label = music_bus(f"[{n}:a]", "[sc]", loudness(work / "narration.wav"), cfg)
        af += f"{bus};{voice}{label}amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]"
    else:
        af += f"{voice}anull[a]"
    cmd += ["-filter_complex", f"[0:v]{vf}[v];{af}", "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out.resolve())]
    run(cmd, cwd=work)
    return out
