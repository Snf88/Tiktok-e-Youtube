"""Gets one vertical image per scene from free sources, with a fallback that never fails."""
from __future__ import annotations

import hashlib
import io
import os
import random
import urllib.parse
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter

TIMEOUT = 90


def _cover(img: Image.Image, w: int, h: int) -> Image.Image:
    img = img.convert("RGB")
    scale = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * scale + 0.5), int(img.height * scale + 0.5)), Image.LANCZOS)
    left, top = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((left, top, left + w, top + h))


def _pollinations(prompt: str, w: int, h: int, seed: int) -> bytes:
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
           f"?width={w}&height={h}&nologo=true&seed={seed}&model=flux")
    r = requests.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return r.content


def _pexels(query: str, w: int, h: int, seed: int) -> bytes:
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        raise RuntimeError("PEXELS_API_KEY not set")
    r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": key},
                     params={"query": query, "orientation": "portrait", "per_page": 10}, timeout=30)
    r.raise_for_status()
    photos = r.json().get("photos", [])
    if not photos:
        raise RuntimeError(f"no pexels results for {query!r}")
    photo = random.Random(seed).choice(photos)
    img = requests.get(photo["src"]["portrait"], timeout=TIMEOUT)
    img.raise_for_status()
    return img.content


def placeholder(w: int, h: int, seed: int) -> Image.Image:
    """Abstract gradient background, used when every real image source fails."""
    rnd = random.Random(seed)
    c1 = tuple(rnd.randint(10, 70) for _ in range(3))
    c2 = tuple(rnd.randint(80, 160) for _ in range(3))
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    for _ in range(25):
        x, y, r = rnd.randint(0, w), rnd.randint(0, h), rnd.randint(40, 260)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 40), width=3)
    img = img.filter(ImageFilter.GaussianBlur(2))
    return img


PROVIDERS = {"pollinations": _pollinations, "pexels": _pexels}


def fetch_image(scene: dict, cfg: dict, out: Path, index: int) -> str:
    """Saves a JPEG at `out` and returns the provider name that produced it."""
    w, h = cfg["video"]["width"], cfg["video"]["height"]
    prompt = f'{scene["image_prompt"]}, {cfg["images"].get("style_suffix", "")}'.strip(", ")
    seed = int(hashlib.sha1(prompt.encode()).hexdigest()[:8], 16) + index
    for name in cfg["images"]["providers"]:
        try:
            if name == "placeholder":
                img = placeholder(w, h, seed)
            else:
                query = scene.get("stock_query") or " ".join(scene["image_prompt"].split()[:4])
                data = PROVIDERS[name](prompt if name == "pollinations" else query, w, h, seed)
                img = _cover(Image.open(io.BytesIO(data)), w, h)
            img.save(out, "JPEG", quality=92)
            return name
        except Exception as e:
            print(f"  image provider {name} failed: {e}")
    raise RuntimeError("no image provider succeeded")
