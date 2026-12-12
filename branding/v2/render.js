const {chromium}=require('playwright');const {concepts,css}=require('./concepts.js');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:800,height:800}});
fs.mkdirSync('out',{recursive:true});
for(const [k,svg] of Object.entries(concepts)){await p.setContent(`<style>${css}</style>${svg}`);await p.waitForTimeout(300);await p.screenshot({path:`out/${k}.png`});}
// comparison sheet: big circle + small sizes, dark and light
const names=Object.keys(concepts);
const cell=k=>{const d='data:image/png;base64,'+fs.readFileSync(`out/${k}.png`).toString('base64');return `<div class=c><img src="${d}" class=big><div class=row><img src="${d}" class=s1><img src="${d}" class=s2><span>${k.split('-').slice(1).join(' ')}</span></div></div>`};
await p.setViewportSize({width:1600,height:560});
await p.setContent(`<style>${css} body{background:#0f0f0f;font:22px Arial;color:#ddd;display:flex;gap:30px;padding:30px}.c{width:360px}.big{width:340px;height:340px;border-radius:50%}.row{display:flex;align-items:center;gap:14px;margin-top:20px;background:#fff;color:#111;padding:10px;border-radius:12px}.s1{width:72px;border-radius:50%}.s2{width:36px;border-radius:50%}</style>${names.map(cell).join('')}`);
await p.waitForTimeout(300);await p.screenshot({path:'out/comparacao.png'});await b.close();})();
