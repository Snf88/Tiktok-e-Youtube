const {chromium}=require('playwright');const {concepts,css}=require('./concepts.js');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2560,height:1440}});
const icon='data:image/png;base64,'+fs.readFileSync('out/4-explorador-lanterna.png').toString('base64');
await p.setContent(`<style>${css}
body{width:2560px;height:1440px;background:radial-gradient(ellipse at 58% 50%,#3a3a2a 0%,#16324F 35%,#0E1A2B 75%);display:flex;align-items:center;justify-content:center;overflow:hidden;position:relative}
.safe{width:1546px;height:423px;display:flex;align-items:center;gap:60px;justify-content:center}
img{width:330px;height:330px;border-radius:50%;box-shadow:0 0 80px rgba(242,182,50,.45);border:6px solid #F2B632}
h1{font-family:Cinzel;font-weight:900;font-size:124px;color:#F5ECD7;margin:0;letter-spacing:6px;white-space:nowrap;line-height:1}
p{font-family:Anton;font-size:56px;color:#F2B632;margin:18px 0 0;letter-spacing:6px}
.stars{position:absolute;inset:0;background-image:radial-gradient(#F5ECD7 1px,transparent 1.5px);background-size:90px 90px;opacity:.12}
</style><div class=stars></div><div class=safe><img src="${icon}"><div><h1>LOST LEDGER</h1><p>HISTORY'S FORGOTTEN MYSTERIES</p></div></div>`);
await p.waitForTimeout(400);await p.screenshot({path:'out/banner-youtube.png'});
await p.setViewportSize({width:800,height:800});await p.setContent(`<img src="${icon}" style="width:800px">`);
await b.close();})();
