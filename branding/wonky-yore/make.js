// Wonky Yore branding (Dec 2026): logo options + YouTube banner. Run: node make.js (Playwright, Chromium).
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const F=path.resolve(__dirname,'../../assets/fonts')+'/';const b64=f=>fs.readFileSync(F+f).toString('base64');
const css=`@font-face{font-family:Anton;src:url(data:font/ttf;base64,${b64('Anton-Regular.ttf')})}@font-face{font-family:Cinzel;src:url(data:font/ttf;base64,${b64('Cinzel.ttf')});font-weight:400 900}body{margin:0}svg{display:block}`;
const NAVY='#0E1A2B',NAVY2='#16324F',GOLD='#F2B632',CREAM='#F5ECD7';
// A: the owner's explorer with lantern, tilted (wonky) and swinging lantern
const explorer=`<svg width="800" height="800" viewBox="0 0 800 800">
<defs><linearGradient id="cloak" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#4A2C17"/><stop offset=".75" stop-color="#7A4A26"/><stop offset="1" stop-color="#A8692F"/></linearGradient>
<radialGradient id="l" cx="66%" cy="62%" r="45%"><stop offset="0" stop-color="${GOLD}" stop-opacity=".95"/><stop offset=".55" stop-color="${GOLD}" stop-opacity=".35"/><stop offset="1" stop-color="${GOLD}" stop-opacity="0"/></radialGradient></defs>
<rect width="800" height="800" fill="${NAVY2}"/><rect width="800" height="800" fill="url(#l)"/>
<g transform="rotate(-9 400 520)">
<path d="M330 175 C250 185 215 270 220 360 C222 420 200 470 170 520 L150 860 L560 860 L540 560 C520 520 470 470 470 400 C475 300 440 180 330 175 Z" fill="url(#cloak)" stroke="${GOLD}" stroke-width="6" stroke-opacity=".7"/>
<path d="M300 250 C265 280 258 340 272 390 C285 430 330 445 365 425 C395 405 410 360 400 310 C390 265 345 225 300 250 Z" fill="#0B0704"/>
<path d="M420 560 C470 540 500 520 520 500" stroke="#5E381C" stroke-width="42" stroke-linecap="round" fill="none"/></g>
<g transform="rotate(16 545 470)"><line x1="545" y1="440" x2="545" y2="490" stroke="#050B14" stroke-width="10"/>
<rect x="510" y="490" width="70" height="20" rx="6" fill="#050B14"/><rect x="517" y="510" width="56" height="80" rx="10" fill="#FFD36B"/>
<rect x="510" y="588" width="70" height="18" rx="6" fill="#050B14"/><circle cx="545" cy="550" r="16" fill="#FFF3C4"/></g></svg>`;
// B: one bold symbol: a crooked hourglass (time gone wonky)
const hourglass=`<svg width="800" height="800" viewBox="0 0 800 800">
<defs><radialGradient id="g" cx="50%" cy="45%" r="65%"><stop offset="0" stop-color="#1F3D60"/><stop offset="1" stop-color="${NAVY}"/></radialGradient></defs>
<rect width="800" height="800" fill="url(#g)"/>
<g transform="rotate(-14 400 400)">
<rect x="210" y="150" width="380" height="54" rx="20" fill="#A8692F"/><rect x="210" y="596" width="380" height="54" rx="20" fill="#A8692F"/>
<path d="M255 204 L545 204 C545 300 450 350 418 400 C450 450 545 500 545 596 L255 596 C255 500 350 450 382 400 C350 350 255 300 255 204 Z" fill="${CREAM}" stroke="${GOLD}" stroke-width="14" stroke-linejoin="round"/>
<path d="M300 250 L500 250 C490 300 430 340 400 370 C370 340 310 300 300 250 Z" fill="${GOLD}"/>
<path d="M396 372 L404 372 L404 520 L396 520 Z" fill="${GOLD}"/>
<path d="M290 590 C320 530 370 510 400 505 C430 510 480 530 510 590 Z" fill="${GOLD}"/></g></svg>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:800,height:800}});
const shots={};for(const [k,svg] of Object.entries({'logo-A-explorador':explorer,'logo-B-ampulheta':hourglass})){await p.setContent(`<style>${css}</style>${svg}`);await p.waitForTimeout(200);await p.screenshot({path:`${k}.png`});shots[k]='data:image/png;base64,'+fs.readFileSync(`${k}.png`).toString('base64');}
// feed-size check sheet
await p.setViewportSize({width:1000,height:520});
await p.setContent(`<style>body{background:#0f0f0f;font:22px Arial;color:#ddd;display:flex;gap:40px;padding:30px}.big{width:340px;border-radius:50%}.row{display:flex;gap:14px;align-items:center;background:#fff;color:#111;padding:10px;border-radius:12px;margin-top:16px}.s1{width:72px;border-radius:50%}.s2{width:36px;border-radius:50%}</style>`+Object.entries(shots).map(([k,d])=>`<div><img class=big src="${d}"><div class=row><img class=s1 src="${d}"><img class=s2 src="${d}"><span>${k.replace('logo-','')}</span></div></div>`).join(''));
await p.waitForTimeout(200);await p.screenshot({path:'comparar-logos.png'});
// banner 2560x1440, everything inside the 1546x423 safe area
const icon=shots['logo-A-explorador'];
const letters='WONKY YORE'.split('').map((c,i)=>c===' '?'<span style="width:44px;display:inline-block"></span>':`<span style="display:inline-block;transform:rotate(${[-6,4,-3,7,-5,0,5,-7,3,-4][i]}deg) translateY(${[4,-6,3,-4,6,0,-5,4,-3,5][i]}px)">${c}</span>`).join('');
await p.setViewportSize({width:2560,height:1440});
await p.setContent(`<style>${css}
body{width:2560px;height:1440px;background:radial-gradient(ellipse at 42% 50%,#3a3a2a 0%,${NAVY2} 35%,${NAVY} 75%);display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative}
.stars{position:absolute;inset:0;background-image:radial-gradient(${CREAM} 1px,transparent 1.5px);background-size:90px 90px;opacity:.12}
.safe{width:1546px;height:423px;display:flex;align-items:center;gap:64px;justify-content:center;position:relative}
img{width:330px;height:330px;border-radius:50%;box-shadow:0 0 80px rgba(242,182,50,.45);border:6px solid ${GOLD}}
h1{font-family:Anton;font-size:178px;color:${CREAM};margin:0;letter-spacing:8px;line-height:1;white-space:nowrap}
p{font-family:Cinzel;font-weight:800;font-size:50px;color:${GOLD};margin:22px 0 0 6px;letter-spacing:5px}
</style><div class=stars></div><div class=safe><img src="${icon}"><div><h1>${letters}</h1><p>WEIRD TRUE HISTORY</p></div></div>`);
await p.waitForTimeout(400);await p.screenshot({path:'banner-youtube.png'});
await p.screenshot({path:'banner-safe-area.png',clip:{x:507,y:508,width:1546,height:423}});
await b.close();})();
