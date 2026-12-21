"""Gets one vertical image per scene from free sources, with a fallback that never fails."""
from __future__ import annotations

import hashlib
import io
import os
import random
import time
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


_last_pollinations = 0.0


def _pollinations(prompt: str, w: int, h: int, seed: int) -> bytes:
    """Free AI images. Anonymous use: max 768x768 area, 1 image per ~45 s per IP, small logo.
    A free key from enter.pollinations.ai (secret POLLINATIONS_API_KEY) removes the logo and the wait."""
    global _last_pollinations
    key = os.environ.get("POLLINATIONS_API_KEY")
    if not key:  # keep 9:16 inside the 768x768 anonymous area
        w, h = 576, 1024
        wait = 46 - (time.monotonic() - _last_pollinations)
        if _last_pollinations and wait > 0:
            time.sleep(wait)
    url = (f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
           f"?width={w}&height={h}&seed={seed % 1_000_000}&nologo=true")  # big seeds gave HTTP 400
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    for attempt in range(2):
        r = requests.get(url, headers=headers, timeout=TIMEOUT)
        _last_pollinations = time.monotonic()
        if r.status_code in (402, 429, 500, 502, 503) and attempt == 0:
            time.sleep(min(int(r.headers.get("Retry-After", 46)), 90))
            continue
        r.raise_for_status()
        if not r.headers.get("content-type", "").startswith("image"):
            raise RuntimeError(f"not an image: {r.headers.get('content-type')}")
        data = r.content
        if not key:  # trim the bottom strip where the free-tier logo sits
            img = Image.open(io.BytesIO(data))
            img = img.crop((0, 0, img.width, int(img.height * 0.94)))
            buf = io.BytesIO()
            img.convert("RGB").save(buf, "JPEG", quality=95)
            data = buf.getvalue()
        return data
    raise RuntimeError("pollinations rate limited")


def _cloudflare(prompt: str, w: int, h: int, seed: int) -> bytes:
    """Cloudflare Workers AI, FLUX.2 klein. Free plan: 10,000 neurons/day (~1,500 per video), no card needed."""
    acc, tok = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
    if not (acc and tok):
        raise RuntimeError("CLOUDFLARE_ACCOUNT_ID / CLOUDFLARE_API_TOKEN not set")
    url = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-2-klein-4b"
    form = {"prompt": (None, prompt[:2000]), "width": (None, str(min(w, 1920))),
            "height": (None, str(min(h, 1920))), "seed": (None, str(seed % 2**31))}
    r = requests.post(url, headers={"Authorization": f"Bearer {tok}"}, files=form, timeout=TIMEOUT)
    if r.headers.get("content-type", "").startswith("image"):
        return r.content
    body = r.json()
    if not r.ok or not body.get("success", True):
        raise RuntimeError(f"cloudflare {r.status_code}: {str(body.get('errors'))[:200]}")
    import base64
    return base64.b64decode(body["result"]["image"])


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


PROVIDERS = {"cloudflare": _cloudflare, "pollinations": _pollinations, "pexels": _pexels}


def fetch_image(scene: dict, cfg: dict, out: Path, index: int) -> str:
    """Saves a JPEG at `out` and returns the provider name that produced it."""
    w = cfg["video"]["width"]
    h = cfg["video"].get("image_height", cfg["video"]["height"])
    if scene.get("_full_frame"):
        h = cfg["video"]["height"]
    im = cfg["images"]
    prompt = f'{im.get("style_prefix", "").strip()} {scene["image_prompt"]}, {im.get("style_suffix", "").strip()}'.strip(", ")
    seed = scene.get("_seed") or int(hashlib.sha1(prompt.encode()).hexdigest()[:8], 16) + index
    rw, rh = im.get("request_size") or (w, h)  # long videos ask for a smaller picture (free quota), then upscale
    for name in cfg["images"]["providers"]:
        try:
            if name == "placeholder":
                img = placeholder(w, h, seed)
            else:
                query = scene.get("stock_query") or " ".join(scene["image_prompt"].split()[:4])
                data = PROVIDERS[name](query if name == "pexels" else prompt, rw, rh, seed)
                img = _cover(Image.open(io.BytesIO(data)), w, h)
            img.save(out, "JPEG", quality=92)
            return name
        except Exception as e:
            print(f"  image provider {name} failed: {e}")
    raise RuntimeError("no image provider succeeded")
