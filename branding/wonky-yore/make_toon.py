"""Profile picture and banners in the toon look (proposal of 24 Dec 2026): python branding/wonky-yore/make_toon.py

Draws with the same explorer as the videos (assets/toon/lib.js). Writes toon-perfil.png (both channels), toon-banner-wonky-yore.jpg,
toon-banner-torto-no-tempo.jpg and toon-comparar.png (old and new, also at the small sizes of the feed).
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from playwright.sync_api import sync_playwright  # noqa: E402

from shorts.config import ROOT  # noqa: E402
from shorts.motion import _browser  # noqa: E402

JS = r"""
const wrap=(w,h,body)=>{document.body.innerHTML=`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="display:block"><defs>${Object.values(DEF).join('')}</defs>${body}</svg>`};
const stars=(w,h,n)=>Array.from({length:n},(_,j)=>`<circle cx="${(Math.abs(S(j*12.9898+1)*43758.5)%1)*w}" cy="${(Math.abs(S(j*78.233+2)*24634.6)%1)*h}" r="${2+j%3*1.4}" fill="#fff" opacity="${.35+(j%5)*.13}"/>`).join('');
function avatar(){DEF={};const body=`<defs><radialGradient id="nv" cx=".72" cy=".55" r=".95"><stop offset="0" stop-color="#6A4FB0"/><stop offset=".5" stop-color="#2E2A70"/><stop offset="1" stop-color="#12143A"/></radialGradient></defs><rect width="800" height="800" fill="url(#nv)"/>${stars(470,300,16)}`+glow(655,520,430,'#FFC24D',.85)+explorer(.5,322,640,1.98,{lx:.35,ly:0,up:-6})+glow(655,545,180,'#FFE39A',.55);wrap(800,800,body)}
function title(txt,x,y,s){const A=[-5,3,-3,5,-4,0,4,-5,3,-4,5,-3,4,-2,3];let cx=x;return [...txt].map((c,i)=>{if(c==' '){cx+=s*.3;return ''}const w=WID(c,s),q=g(cx+w/2,y+(i%2?-1:1)*s*.035,1,A[i%15],T(0,0,s,c,'Fat','#FFF3D6','middle',`stroke="${O}" stroke-width="${s*.17}" paint-order="stroke" stroke-linejoin="round"`));cx+=w+s*.035;return q}).join('')}
const cv=document.createElement('canvas').getContext('2d');const WID=(c,s)=>{cv.font=`${s}px Fat`;return cv.measureText(c).width};
const LEN=(txt,s)=>[...txt].reduce((a,c)=>a+(c==' '?s*.3:WID(c,s)+s*.035),0);
function banner(name,tag,s){DEF={};const w=2560,base=1010;let b=`<defs><linearGradient id="nt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10123A"/><stop offset=".5" stop-color="#3A2F78"/><stop offset=".78" stop-color="#8A4F8A"/></linearGradient></defs><rect width="2560" height="1440" fill="url(#nt)"/>`+stars(w,820,150)+`<circle cx="2150" cy="330" r="230" fill="#FFF2C8" opacity=".13"/><circle cx="2150" cy="330" r="130" fill="#FFF2C8" stroke="${O}" stroke-width="8"/><circle cx="2115" cy="295" r="24" fill="#E3D2A0"/><circle cx="2185" cy="365" r="32" fill="#E3D2A0"/>`;
 const hl=(y,a,c,sh)=>{let d=`M-20 1500 L-20 ${y}`;for(let x=-20;x<=2600;x+=40)d+=` L${x} ${(y-a*S((x+sh)/230)-a*.35*S((x+sh)/91)).toFixed(1)}`;return `<path d="${d} L2600 1500 Z" fill="${G(c,1)}" stroke="${O}" stroke-width="9"/>`};
 b+=hl(930,40,'#3A4A7A',60)+[[90,960,.62,'#5A3A5E'],[300,985,.7,'#3A4A7A'],[2290,985,.72,'#6B3A4E'],[2480,965,.6,'#3A4A7A']].map(([x,y,k,r])=>house(x,y,k,{n:1,c:'#A79FC0',r})).join('')+hl(base+10,16,'#2F6B5A',0)+tree(445,1050,.7,'#2F7A5C')+tree(2130,1050,.75,'#2F7A5C');
 b+=balloon(1,255,560,.5,{tilt:-5})+g(2385,650,.62,0,g(0,0,[-1,1],0,pigeon(1.05,{wide:1})))+g(2150,690,.5,-6,bee(1.52,{fl:1,happy:1}));
 const tw=LEN(name,s),x0=1280-(tw+300)/2+300;b+=glow(x0-40,700,520,'#FFC24D',.75)+explorer(.5,x0-172,738,.85,{lx:.5,ly:-.1,up:10})+title(name,x0+6,752,s)+T(x0+tw/2,858,58,tag,'Fat',GOLD,'middle',`stroke="${O}" stroke-width="14" paint-order="stroke" stroke-linejoin="round" letter-spacing="4"`);
 b+=Array.from({length:46},(_,i)=>tuft(i*57+20,1110+(i*83)%260,1.1,'#24523F')).join('');wrap(w,1440,b)}
"""


def b64(p: Path) -> str:
    return base64.b64encode(p.read_bytes()).decode()


def main() -> None:
    font = b64(ROOT / "assets/fonts/AbrilFatface-Regular.ttf")
    lib = (ROOT / "assets/toon/lib.js").read_text(encoding="utf-8")
    page = (f"<!doctype html><meta charset=utf-8><style>@font-face{{font-family:Fat;src:url(data:font/ttf;base64,{font})}}"
            "body{margin:0}</style><body><script>const ART='',LOCALE='en',SERIES='',BRAND='',WORDS=[],CLIP='',CW=1,CH=1;"
            f"{lib}\n{JS}</script>")
    with sync_playwright() as p:
        b = _browser(p)
        pg = b.new_page()
        pg.on("pageerror", lambda e: print(e))
        pg.set_content(page)
        pg.evaluate("document.fonts.load('40px Fat')")

        def shot(call: str, w: int, h: int, name: str) -> None:
            pg.set_viewport_size({"width": w, "height": h})
            pg.evaluate(call)
            pg.wait_for_timeout(200)
            kind = {"type": "jpeg", "quality": 92} if name.endswith("jpg") else {}
            pg.screenshot(path=str(HERE / name), **kind)

        shot("avatar()", 800, 800, "toon-perfil.png")
        shot("CLOAK=['#2F7A72','#23605A'];avatar()", 800, 800, "toon-perfil-verde.png")
        pg.evaluate("CLOAK=['#8A4F28','#6B3A1E']")
        shot("banner('WONKY YORE','Weird true history',166)", 2560, 1440, "toon-banner-wonky-yore.jpg")
        shot("banner('TORTO NO TEMPO','Histórias absurdas e reais',124)", 2560, 1440, "toon-banner-torto-no-tempo.jpg")
        old, new, green = (f"data:image/{k};base64,{b64(HERE / n)}" for k, n in (("jpeg", "perfil.jpg"), ("png", "toon-perfil.png"), ("png", "toon-perfil-verde.png")))

        def row(src: str, label: str) -> str:
            return (f"<div style='display:flex;align-items:center;gap:44px'><b style='width:170px;font:34px Fat'>{label}</b>"
                    + "".join(f"<img src='{src}' style='width:{s}px;height:{s}px;border-radius:50%'>" for s in (300, 98, 48, 36)) + "</div>")
        pg.set_viewport_size({"width": 900, "height": 1070})
        pg.evaluate("h=>{document.body.innerHTML=h}", "<div style='background:#fff;padding:36px;height:998px;display:flex;flex-direction:column;"
                    f"justify-content:space-between'>{row(old, 'Atual')}{row(new, 'Castanho')}{row(green, 'Verde')}</div>")
        pg.wait_for_timeout(300)
        pg.screenshot(path=str(HERE / "toon-comparar.png"))
        b.close()


if __name__ == "__main__":
    main()
