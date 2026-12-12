"""2.5D animation for still scenes, free and on CPU (owner asked for real animation, Dec 2026).

AI image-to-video models are paid (e.g. Cloudflare's video models bill per second), so each picture is split into
two layers instead: the subject (cut out with rembg's small U2-Net, a free model from GitHub releases) and the
background (the hole behind the subject filled with OpenCV inpainting). The layers move at different speeds
(parallax), the subject "breathes" slightly, and drifting dust plus a soft light flicker make the scene feel alive.
Frames are drawn with sub-pixel warps, so nothing shakes. Any failure falls back to the plain zoom in render.py."""
from __future__ import annotations

import math
import random
import subprocess
from pathlib import Path

import numpy as np

_SESSION = None

# (background zoom from->to, foreground zoom from->to, bg dx, fg dx, bg dy, fg dy) in px at output scale
PATHS = [
    (1.00, 1.05, 1.02, 1.12, 0, 0, 0, 0),          # push in, subject comes closer
    (1.04, 1.04, 1.08, 1.08, -18, -55, 0, 0),      # truck right
    (1.04, 1.04, 1.08, 1.08, 18, 55, 0, 0),        # truck left
    (1.05, 1.00, 1.12, 1.03, 0, 0, 0, 0),          # pull out
    (1.03, 1.06, 1.06, 1.12, 0, 0, 14, 40),        # rise up
]


def _session():
    global _SESSION
    if _SESSION is None:
        from rembg import new_session
        _SESSION = new_session("u2netp")
    return _SESSION


def layers(img: np.ndarray) -> tuple[np.ndarray, np.ndarray] | None:
    """Returns (background RGB, foreground alpha 0..1) or None when there is no clear subject."""
    import cv2
    from PIL import Image
    from rembg import remove

    h, w = img.shape[:2]
    small = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    mask = np.array(remove(Image.fromarray(small), session=_session(), only_mask=True), dtype=np.float32) / 255
    area = float((mask > 0.5).mean())
    if not 0.04 <= area <= 0.6:
        return None
    hard = (mask > 0.35).astype(np.uint8) * 255
    hole = cv2.dilate(hard, np.ones((15, 15), np.uint8))
    bg_small = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), hole, 9, cv2.INPAINT_TELEA)
    bg = cv2.cvtColor(cv2.resize(bg_small, (w, h), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB)
    alpha = cv2.GaussianBlur(cv2.resize(mask, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.5)
    keep = cv2.resize(hole, (w, h)) == 0          # outside the subject keep the original pixels
    bg[keep] = img[keep]
    return bg, np.clip(alpha, 0, 1)


def _warp(a: np.ndarray, zoom: float, dx: float, dy: float, size: tuple[int, int]) -> np.ndarray:
    import cv2
    w, h = size
    ih, iw = a.shape[:2]
    s = zoom * max(w / iw, h / ih)
    m = np.float32([[s, 0, w / 2 - s * iw / 2 + dx], [0, s, h / 2 - s * ih / 2 + dy]])
    return cv2.warpAffine(a, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def _ease(t: float) -> float:
    return t * t * (3 - 2 * t)


def animate(image: Path, seconds: float, cfg: dict, out: Path, index: int) -> bool:
    """Writes an animated clip (width x image_height) to `out`. Returns False if it could not."""
    import cv2

    v = cfg["video"]
    w, h, fps = v["width"], v.get("image_height", v["height"]), v["fps"]
    frames = max(1, int(round(seconds * fps)))
    img = cv2.cvtColor(cv2.imread(str(image)), cv2.COLOR_BGR2RGB)
    split = layers(img)
    rng = random.Random(index)
    bz0, bz1, fz0, fz1, bdx, fdx, bdy, fdy = PATHS[index % len(PATHS)]
    # dust motes: x, y, radius, speed, phase
    motes = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(1.5, 4.5), rng.uniform(8, 25), rng.uniform(0, 6.3))
             for _ in range(int(v.get("dust", 45)))]
    yy, xx = np.mgrid[0:h, 0:w]
    vignette = (1 - 0.35 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)).clip(0.55, 1)
    vignette = vignette[..., None].astype(np.float32)

    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                             "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                             "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    try:
        for f in range(frames):
            t = _ease(f / max(1, frames - 1))
            bz, fz = bz0 + (bz1 - bz0) * t, fz0 + (fz1 - fz0) * t
            if split:
                bg, alpha = split
                breathe = 1 + 0.006 * math.sin(2 * math.pi * f / (fps * 3.2))
                back = _warp(bg, bz, bdx * (2 * t - 1), bdy * (2 * t - 1), (w, h)).astype(np.float32)
                front = _warp(img, fz * breathe, fdx * (2 * t - 1), fdy * (2 * t - 1), (w, h)).astype(np.float32)
                a = _warp(alpha, fz * breathe, fdx * (2 * t - 1), fdy * (2 * t - 1), (w, h))[..., None]
                frame = back * (1 - a) + front * a
            else:
                frame = _warp(img, bz, bdx * (2 * t - 1), bdy * (2 * t - 1), (w, h)).astype(np.float32)
            frame *= vignette * (1 + 0.025 * math.sin(2 * math.pi * f / (fps * 1.7)) * math.sin(f / 7.0))
            glow = np.zeros((h, w), np.float32)
            for x, y, r, sp, ph in motes:
                px = (x + 12 * math.sin(ph + f / (fps * 2))) % w
                py = (y - sp * f / fps) % h
                cv2.circle(glow, (int(px), int(py)), int(r), 0.5 + 0.5 * math.sin(ph + f / 9), -1, cv2.LINE_AA)
            glow = cv2.GaussianBlur(glow, (0, 0), 2.2)[..., None]
            frame += glow * np.float32([255, 225, 170]) * 0.55
            proc.stdin.write(frame.clip(0, 255).astype(np.uint8).tobytes())
        proc.stdin.close()
        return proc.wait() == 0
    except Exception:
        proc.kill()
        raise
