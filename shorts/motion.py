"""Motion graphics overlays (phase 1 of real animation, Dec 2026): animated dates, counters, labels and bars,
drawn as HTML/SVG and rendered frame by frame in headless Chromium (free, no AI video).

A scene may carry `"graphic": {...}` from the script, for example
  {"type": "date", "text": "1947"}
  {"type": "counter", "from": 21, "to": 39, "unit": "°C", "label": "INSIDE THE TANK"}
  {"type": "label", "text": "ALL 23 CREW FOUND DEAD"}
The overlay is a transparent PNG sequence placed on the picture band by render.py. Any error -> no overlay."""
from __future__ import annotations

import html
import json
import os
import shutil
from pathlib import Path

from .config import ROOT

TYPES = {"date", "counter", "label"}

PAGE = """<!doctype html><html><head><style>
@font-face{font-family:Anton;src:url(data:font/ttf;base64,%(font)s)}
html,body{margin:0;background:transparent;width:%(w)dpx;height:%(h)dpx;overflow:hidden;font-family:Anton}
#g{position:absolute;left:0;right:0;top:%(top)dpx;display:flex;flex-direction:column;align-items:center}
.stamp{font-size:150px;color:#F2B632;letter-spacing:6px;padding:0 40px;border:10px solid #F2B632;border-radius:18px;
 background:rgba(14,26,43,.82);text-shadow:0 6px 0 rgba(0,0,0,.35)}
.num{font-size:190px;color:#fff;text-shadow:0 8px 0 rgba(0,0,0,.45)}
.unit{font-size:110px;color:#F2B632}
.cap{font-size:62px;color:#F5ECD7;background:rgba(14,26,43,.85);padding:10px 30px;border-radius:14px;margin-top:10px}
.bar{width:620px;height:38px;border-radius:19px;background:rgba(255,255,255,.18);overflow:hidden;margin-top:18px}
.fill{height:100%%;background:linear-gradient(90deg,#F2B632,#E2552D)}
</style></head><body><div id="g"></div><script>
const S=%(spec)s;
function ease(x){return 1-Math.pow(1-x,3)}
function pop(t){const k=Math.min(1,t/0.35);return 0.6+0.4*ease(k)+0.08*Math.sin(Math.min(1,k)*Math.PI)}
function draw(t,T){const g=document.getElementById('g');const out=Math.max(0,(t-(T-0.35))/0.35);
 const op=Math.min(1,t/0.2)*(1-out);let s=pop(t);
 if(S.type==='date'){g.innerHTML=`<div class=stamp>${S.text}</div>`}
 else if(S.type==='label'){g.innerHTML=`<div class=cap style="font-size:74px">${S.text}</div>`}
 else if(S.type==='counter'){const k=ease(Math.min(1,Math.max(0,(t-0.25)/(T*0.6))));
  const v=S.from+(S.to-S.from)*k;const d=Number.isInteger(S.from)&&Number.isInteger(S.to)?0:1;
  g.innerHTML=`<div><span class=num>${v.toFixed(d)}</span><span class=unit>${S.unit||''}</span></div>`+
   (S.label?`<div class=cap>${S.label}</div>`:'')+`<div class=bar><div class=fill style="width:${(k*100).toFixed(1)}%%"></div></div>`;s=1}
 g.style.opacity=op;g.style.transform=`scale(${s})`;}
</script></body></html>"""


def valid(spec) -> dict | None:
    if not isinstance(spec, dict) or spec.get("type") not in TYPES:
        return None
    clean = {"type": spec["type"]}
    if spec["type"] in ("date", "label"):
        text = str(spec.get("text", "")).strip().upper()[:28]
        if not text:
            return None
        clean["text"] = html.escape(text)
    else:
        try:
            clean["from"], clean["to"] = float(spec["from"]), float(spec["to"])
        except (KeyError, TypeError, ValueError):
            return None
        if clean["from"].is_integer() and clean["to"].is_integer():
            clean["from"], clean["to"] = int(clean["from"]), int(clean["to"])
        clean["unit"] = html.escape(str(spec.get("unit", ""))[:6])
        clean["label"] = html.escape(str(spec.get("label", "")).upper()[:26])
    return clean


def _browser(p):
    exe = os.environ.get("CHROMIUM_PATH") or next((str(x) for x in Path("/opt/pw-browsers").glob(
        "chromium-*/chrome-linux*/chrome")), None)
    return p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()


def render_overlay(spec: dict, seconds: float, cfg: dict, out_dir: Path) -> Path | None:
    """PNG frames (with alpha) of the graphic, sized to the picture band. Returns the frame pattern or None."""
    spec = valid(spec)
    if not spec:
        return None
    from playwright.sync_api import sync_playwright

    v = cfg["video"]
    w, h, fps = v["width"], v.get("image_height", v["height"]), v["fps"]
    dur = min(seconds, float(v.get("graphic_seconds", 2.8)))
    frames = max(1, int(dur * fps))
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True)
    import base64
    font = base64.b64encode((ROOT / "assets/fonts/Anton-Regular.ttf").read_bytes()).decode()
    page_html = PAGE % {"font": font, "w": w, "h": h,
                        "top": int(h * 0.08), "spec": json.dumps(spec)}
    with sync_playwright() as p:
        b = _browser(p)
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.set_content(page_html)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        for f in range(frames):
            pg.evaluate(f"draw({f / fps}, {dur})")
            pg.screenshot(path=str(out_dir / f"g{f:04d}.png"), omit_background=True)
        b.close()
    return out_dir / "g%04d.png"
