// Shared pieces of the "toon" look (owner's choice, 24 Dec 2026): full-screen cartoon, thick dark outline, light-to-shade colours,
// and the hooded explorer with the lantern in every scene. A video has one art.js with SC.<name> = (t, T) => svg markup;
// shorts/flat.py calls draw(t, T) for the scene's `art`. All pieces are drawn again on every frame, so nothing keeps state.
// A long video (16:9, W > H) uses the same pieces: backgrounds reach XR instead of 1400, and the ground is near y = 850.
// From flat.py: IMG ({name: [uri, w, h]}, the scene's "img" pictures), ART (scene name), LOCALE, SERIES ('' or 'HISTÓRIAS ABSURDAS #N'), BRAND, WORDS ([[text, start, end], ...]), CLIP, CW, CH.
const O='#24141C',GOLD='#F6B93B',CREAM='#FFF3D6';let DEF={};
const WIDE=W>H,XR=WIDE?2250:1400;
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,ez=x=>{x=cl(x);return x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2},bk=x=>{x=cl(x);const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)},pr=(t,a,b)=>cl((t-a)/(b-a)),S=Math.sin;
const mix=(h,to,k)=>{const p=x=>[1,3,5].map(i=>parseInt(x.slice(i,i+2),16)),a=p(h),b=p(to);return'#'+a.map((v,i)=>Math.round(lerp(v,b[i],k)).toString(16).padStart(2,'0')).join('')};
// every colour becomes a soft light-to-shade gradient
const G=(c,v)=>{const id='g'+c.slice(1)+(v?'v':'');DEF[id]=`<linearGradient id="${id}" x1="${v?0:.15}" y1="0" x2="${v?0:.85}" y2="1"><stop offset="0" stop-color="${mix(c,'#FFF2CC',.32)}"/><stop offset=".45" stop-color="${c}"/><stop offset="1" stop-color="${mix(c,'#2A1238',.42)}"/></linearGradient>`;return`url(#${id})`};
const g=(x,y,s,r,c,o=1)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${Array.isArray(s)?s.join(' '):s})" opacity="${o}">${c}</g>`;
const P=(d,f,w=10,e='')=>`<path d="${d}" fill="${f?(f[0]=='#'?G(f):f):'none'}" stroke="${O}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${e}/>`;
const F=(d,c,o=1)=>`<path d="${d}" fill="${c}" opacity="${o}"/>`;
const E=(x,y,a,b,f,w=10,e='')=>`<ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="${f?(f[0]=='#'?G(f):f):'none'}" stroke="${O}" stroke-width="${w}" ${e}/>`;
const R=(x,y,w,h,f,r=0,sw=8)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${G(f)}" stroke="${O}" stroke-width="${sw}"/>`;
const T=(x,y,s,t,f='Fat',c=O,a='middle',e='')=>`<text x="${x}" y="${y}" font-size="${s}" font-family="${f}" fill="${c}" text-anchor="${a}" ${e}>${t}</text>`;
const TO=(x,y,s,t,c=GOLD)=>T(x,y,s,t,'Fat',c,'middle',`stroke="${O}" stroke-width="${s*.24}" paint-order="stroke" stroke-linejoin="round"`);
const shadow=(x,y,w,h=22,o=.32)=>`<ellipse cx="${x+w*.35}" cy="${y}" rx="${w}" ry="${h}" fill="#1B0F2E" opacity="${o}"/>`;
// eye: open 0..1, look x/y, lid tilt (positive = smug/angry)
const eye=(x,y,r,o={})=>{const op=o.open??1,lx=(o.lx||0)*r*.34,ly=(o.ly||0)*r*.34;if(op<.12)return P(`M${x-r} ${y} Q${x} ${y+r*.7} ${x+r} ${y}`,0,8);
 return `<g>${E(x,y,r,r*1.12,'#FFFFFF',7)}<circle cx="${x+lx}" cy="${y+ly}" r="${r*(o.p||.52)}" fill="${O}"/><circle cx="${x+lx-r*.17}" cy="${y+ly-r*.2}" r="${r*.18}" fill="#fff"/>${o.lid?P(`M${x-r*1.15} ${y-r*(.35+o.lid*.35)} Q${x} ${y-r*1.9} ${x+r*1.15} ${y-r*(.35-o.lid*.35)} Z`,o.c||'#8D9AAA',7):''}</g>`};
const blink=(t,p=0)=>((t+p)%2.9)<.12?0:1;
function bee(t,o={}){const f=S(t*75+(o.p||0)),c=o.fl?'#FFF6E4':'#F7B22C',st=o.fl?'#D9C7AE':'#3A2027',b=blink(t,o.p||0);
 const wing=(x,r,a)=>`<g transform="translate(${x} -52) rotate(${r+f*24})"><path d="M0 0 C-70 -60 -66 -170 0 -178 C62 -170 58 -56 0 0 Z" fill="#E8F6FF" fill-opacity=".82" stroke="${O}" stroke-width="7"/><path d="M0 -14 Q-14 -90 2 -150" stroke="#9CC4DA" stroke-width="5" fill="none"/></g>`;
 return `${wing(-34,-34,1)}${P('M-122 6 L-158 12 L-122 30 Z','#3A2027',7)}${P('M-128 10 C-130 -72 -40 -92 20 -76 C76 -60 78 66 14 80 C-50 94 -126 78 -128 10 Z',c)}
 <path d="M-84 -56 Q-108 6 -84 66 L-54 78 Q-80 6 -54 -74 Z M-26 -80 Q-52 0 -26 84 L8 82 Q-18 0 8 -78 Z" fill="${st}"/>${wing(4,6,1)}
 ${P('M46 -84 Q58 -142 100 -140 M88 -84 Q104 -130 142 -118',0,8)}<circle cx="102" cy="-140" r="11" fill="${O}"/><circle cx="144" cy="-117" r="11" fill="${O}"/>
 ${E(72,-14,78,76,c)}${eye(52,-22,27,{open:o.sleep?0:b,lx:.7,ly:o.ly||0,lid:o.det?.9:0,c})}${eye(108,-22,25,{open:o.sleep?0:b,lx:.7,ly:o.ly||0,lid:o.det?-.9:0,c})}
 <ellipse cx="30" cy="16" rx="15" ry="9" fill="#F0685A" opacity=".5"/><ellipse cx="126" cy="16" rx="12" ry="8" fill="#F0685A" opacity=".5"/>
 ${o.happy?P('M56 18 Q82 62 110 18 Z','#8E2B3A',7):o.det?P('M64 32 Q84 20 104 30',0,8):P('M64 24 Q84 42 104 24',0,8)}
 ${o.fl?[[-90,-30],[-20,-60],[-60,50],[30,60],[100,-60]].map(([x,y],i)=>`<circle cx="${x}" cy="${y}" r="${7+i%3*4}" fill="#fff"/>`).join(''):''}
 ${o.crown?g(66,-84,1,-6,P('M-48 0 L-56 -62 L-24 -34 L0 -76 L24 -34 L56 -62 L48 0 Z','#F6B93B',8)+'<circle cx="0" cy="-20" r="9" fill="#E0483E"/>'):''}`}
function pigeon(t,o={}){const f=o.still?0:S(t*14+(o.p||0)),b=blink(t,1),w=o.wide?1:0;
 const wing=`<g transform="translate(-30 -40)">${o.still?P('M70 10 C20 -60 -120 -40 -210 60 C-150 84 -40 90 40 60 Z','#6E7F95')+P('M-150 52 Q-90 20 -30 24 M-110 68 Q-50 44 10 46',0,6):P(`M70 20 C40 ${-60-150*f} -60 ${-110-230*f} -190 ${-70-210*f} C-170 ${-30-120*f} -150 ${-10-60*f} -110 40 C-60 70 30 70 70 20 Z`,'#6E7F95')+P(`M-120 ${-46-140*f} Q-70 ${-30-70*f} -40 30 M-60 ${-62-130*f} Q-20 ${-30-60*f} 0 36`,0,6)}</g>`;
 return `${P('M-190 20 L-330 -20 L-306 26 L-340 62 L-180 74 Z','#56667C')}${P('M-214 34 C-190 -60 -60 -100 40 -76 C110 -60 130 30 60 88 C-20 140 -190 120 -214 34 Z','#9DB0C6')}<path d="M-190 60 C-120 128 10 124 70 66 C20 92 -90 100 -190 60 Z" fill="#fff" opacity=".22"/>
 ${P('M20 -70 C10 -10 40 60 90 60 C150 40 170 -40 160 -90 Z','#3E9C86')}<path d="M40 -10 Q90 40 150 -10" stroke="#8C5BB0" stroke-width="16" fill="none" opacity=".7"/>
 ${E(104,-120,86,82,'#A9BBD0')}${P('M168 -128 L244 -98 L172 -78 Q152 -100 168 -128 Z','#F39A3A',8)}${o.pant?P('M176 -76 L226 -62 L170 -58 Z','#C9462F',7):''}<ellipse cx="172" cy="-130" rx="17" ry="13" fill="#fff" stroke="${O}" stroke-width="6"/>
 ${eye(78,-138,32,{open:b,lx:.6,ly:o.ly||0,p:w?.3:.52,lid:o.smug?.9:0,c:'#A9BBD0'})}${eye(142,-140,28,{open:b,lx:.6,ly:o.ly||0,p:w?.3:.52,lid:o.smug?-.9:0,c:'#A9BBD0'})}${wing}
 ${o.sweat?[[20,-220,0],[-14,-180,.4],[60,-240,.7]].map(([x,y,p])=>{const k=(t*1.6+p)%1;return g(x-k*70,y-k*40,1-k*.4,-30,`<path d="M0 -24 Q20 6 0 14 Q-20 6 0 -24" fill="#8FD8F5" stroke="${O}" stroke-width="5"/>`,1-k)}).join(''):''}`}
let LAMP=null;
let CLOAK=['#8A4F28','#6B3A1E'];   // the explorer's cloak: body, sleeve
function explorer(t,x,y,s,o={}){const w=o.walk?S(t*9)*4:S(t*2)*1.4,bob=(o.walk?Math.abs(S(t*9))*12:4*S(t*2))+(o.jump||0),d=o.dir||1,b=blink(t,.7),up=o.up||0,sw=12*S(t*2.6),lx=x+d*s*168,ly=y-s*(168+bob+up);LAMP=[lx,ly+s*100,s];
 const c=o.dusty?'#F1E6D2':CLOAK[0],c2=o.dusty?'#DCCDB4':CLOAK[1],e=o.wide?1.25:1;
 return shadow(x,y+206*s,150*s,24*s)+g(x,y-bob*s,[d*s,s],0,`<g transform="rotate(${w-3})">${P(`M-52 176 L-60 206 L-10 206 L-8 176 Z M20 176 L18 206 L74 206 L64 176 Z`,'#3A2430',8)}
 ${P('M-150 186 C-128 80 -112 30 -112 -50 C-122 -220 -40 -262 6 -258 C98 -252 122 -170 118 -70 C124 20 146 90 166 186 Q130 206 96 188 Q60 208 20 190 Q-24 208 -62 190 Q-108 208 -150 186 Z',c,11)}
 <path d="M-136 170 C-112 70 -98 30 -98 -50 C-104 -180 -58 -230 -20 -244 C-60 -190 -70 -110 -66 -30 C-64 60 -84 130 -92 184 Z" fill="#fff" opacity=".13"/><path d="M118 -70 C124 20 146 90 166 186 Q130 206 96 188 C104 90 100 10 118 -70 Z" fill="#1B0F2E" opacity=".22"/>
 ${P('M-96 -14 Q0 50 112 -20 Q116 20 96 34 Q0 84 -86 32 Q-100 14 -96 -14 Z','#C2412F',9)}${P('M-60 38 L-84 128 L-40 116 L-26 52 Z','#C2412F',8)}
 ${P('M0 -222 C-70 -214 -84 -150 -74 -96 C-62 -34 74 -30 90 -100 C98 -170 70 -226 0 -222 Z','#1A0E16',10)}
 ${[[-24,1],[42,1]].map(([q],i)=>{const ex=q+(o.lx||0)*14,ey=-124+(o.ly||0)*14,op=o.wink&&i?0:b;return op?`<ellipse cx="${ex}" cy="${ey}" rx="${34*e}" ry="${40*e}" fill="${GOLD}" opacity=".18"/><ellipse cx="${ex}" cy="${ey}" rx="${20*e}" ry="${27*e}" fill="${GOLD}"/><ellipse cx="${ex-4}" cy="${ey-8}" rx="${8*e}" ry="${11*e}" fill="#FFF6D0"/>`:`<path d="M${ex-20} ${ey} Q${ex} ${ey-22} ${ex+20} ${ey}" stroke="${GOLD}" stroke-width="10" fill="none" stroke-linecap="round"/>`}).join('')}</g>
 ${P(`M74 20 Q130 10 168 ${-150-up}`,0,64)}<path d="M74 20 Q130 10 168 ${-150-up}" stroke="${G(c2)}" stroke-width="46" fill="none" stroke-linecap="round"/><path d="M74 20 Q130 10 168 ${-150-up}" stroke="${c2}" stroke-width="44" fill="none" stroke-linecap="round"/>${E(168,-160-up,28,26,'#3A2430',8)}
 <g transform="translate(168 ${-150-up}) rotate(${sw})">${P('M-30 46 Q0 -10 30 46',0,7)}${P('M-42 64 L-26 42 L26 42 L42 64 Z','#6E5A3C',8)}<rect x="-32" y="64" width="64" height="82" rx="8" fill="#FFD874" stroke="${O}" stroke-width="8"/><path d="M0 78 Q24 108 0 136 Q-24 108 0 78" fill="#FF9A3C"/><path d="M0 98 Q12 116 0 132 Q-12 116 0 98" fill="#FFF8DC"/>${P('M-42 146 H42 V162 H-42 Z','#6E5A3C',8)}</g>`)}
// village man: big nose, moustache, blue work smock (our own people design)
function man(t,x,y,s,o={}){const b=blink(t,1.6),j=o.shock||0;return shadow(x,y+4,120*s,20*s)+g(x,y,[(o.dir||1)*s,s],0,`${P('M-54 -110 L-58 -8 L-6 -8 L0 -100 L6 -8 L58 -8 L54 -110 Z','#4A3A4E')}${P('M-70 -10 Q-40 -34 -4 -10 L-4 6 L-70 6 Z M4 -10 Q40 -34 72 -10 L72 6 L4 6 Z','#7A4A26',8)}
 ${P('M-82 -96 C-90 -200 -70 -280 0 -284 C72 -280 92 -200 84 -96 Q0 -70 -82 -96 Z','#3C6EA8')}${P('M0 -276 L0 -96',0,6)}${[-230,-180,-130].map(q=>`<circle cx="14" cy="${q}" r="7" fill="${CREAM}"/>`).join('')}
 ${P('M-38 -280 L44 -280 L6 -230 Z','#C2412F',8)}<g transform="translate(0 ${-j*10}) rotate(${2*S(t*2)} 0 -300)">${P('M-76 -330 C-84 -430 84 -430 80 -330 C80 -260 -72 -260 -76 -330 Z','#F2BE94')}${eye(4,-352,21,{open:b,lx:.4,ly:o.ly||0,p:j?.3:.5})}${eye(56,-352,19,{open:b,lx:.4,ly:o.ly||0,p:j?.3:.5})}
 ${j?E(30,-276,20,26,'#7A2433',7):''}${P('M-30 -300 Q0 -326 30 -312 Q62 -326 92 -298 Q58 -286 30 -296 Q0 -284 -30 -300 Z','#6B3A1E',7)}${E(40,-326,30,22,'#E89A78',8)}${P('M-88 -376 C-80 -452 66 -462 84 -384 L132 -372 Q100 -356 70 -366 Q-20 -352 -88 -376 Z','#4A3A4E')}</g>
 ${P(j?'M-76 -240 Q-150 -300 -112 -376':'M-76 -236 Q-128 -180 -96 -130',0,46)}<path d="${j?'M-76 -240 Q-150 -300 -112 -376':'M-76 -236 Q-128 -180 -96 -130'}" stroke="#335F92" stroke-width="28" fill="none" stroke-linecap="round"/>${P(j?'M78 -240 Q150 -300 118 -376':`M78 -236 Q140 -210 156 ${-240+6*S(t*4)}`,0,46)}<path d="${j?'M78 -240 Q150 -300 118 -376':`M78 -236 Q140 -210 156 ${-240+6*S(t*4)}`}" stroke="#335F92" stroke-width="28" fill="none" stroke-linecap="round"/>`)}
// half-timbered house
const house=(x,y,s,o={})=>shadow(x+40*s,y,250*s,26*s,.25)+g(x,y,[(o.f||1)*s,s],0,`${R(-190,-300,380,300,o.c||'#F6E7C8')}${['M-190 -150 H190','M-60 -300 V0','M70 -300 V0','M-190 -300 L-60 -150','M190 -300 L70 -150'].map(d=>`<path d="${d}" stroke="${O}" stroke-width="30"/><path d="${d}" stroke="#7A4A2E" stroke-width="17"/>`).join('')}
 ${R(-36,-128,82,128,'#8A3F2A',8)}<circle cx="30" cy="-60" r="7" fill="${GOLD}"/>${[[-166,-120],[94,-120],[-36,-268]].map(([a,b])=>`<rect x="${a}" y="${b}" width="76" height="80" rx="6" fill="${o.n?'#FFD874':'#8CC6E0'}" stroke="${O}" stroke-width="9"/><path d="M${a+38} ${b} V${b+80} M${a} ${b+40} H${a+76}" stroke="${O}" stroke-width="6"/><path d="M${a+10} ${b+30} L${a+30} ${b+8}" stroke="#fff" stroke-width="7" opacity=".7"/>`).join('')}
 ${P('M-240 -286 L-130 -480 L130 -480 L240 -286 Z',o.r||'#C2512F',11)}${[-440,-395,-345].map((q,i)=>`<path d="M${-150-i*28} ${q} H${150+i*28}" stroke="${O}" stroke-width="5" opacity=".45" stroke-dasharray="34 12"/>`).join('')}${R(70,-560,54,110,'#A5523C',0,8)}`);
const tree=(x,y,s,c='#3F8F4E')=>shadow(x+20*s,y,100*s,16*s,.25)+g(x,y,s,0,P('M-20 0 L-14 -130 L14 -130 L22 0 Z','#7A4A2E')+P('M-110 -170 C-150 -240 -90 -300 -70 -300 C-60 -380 60 -390 74 -308 C130 -300 140 -210 104 -170 C70 -120 -70 -120 -110 -170 Z',c)+`<path d="M-70 -270 q24 -34 60 -30 M10 -220 q34 -20 58 6 M-60 -190 q26 -18 50 0" stroke="#fff" stroke-width="8" fill="none" opacity=".25" stroke-linecap="round"/>`);
const cloud=(x,y,s,o=.95)=>g(x,y,s,0,`<path d="M-150 40 C-210 30 -190 -40 -130 -36 C-120 -110 -10 -120 10 -60 C60 -110 150 -70 130 -14 C190 -10 180 44 130 42 Z" fill="#fff" stroke="${O}" stroke-width="7" stroke-opacity=".5"/><path d="M-150 40 C-120 20 60 30 130 42 Z" fill="#8FB3D6" opacity=".5"/>`,o);
const tuft=(x,y,s=1,c='#3E7F35')=>`<path d="M${x-16*s} ${y} q-4 -22 -14 -32 M${x} ${y} v${-42*s} M${x+16*s} ${y} q4 -22 14 -32" stroke="${c}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
const flower=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="9" fill="${c}"/><circle cx="${x}" cy="${y}" r="4" fill="#FFF3B0"/>`;
const sky=(a,b,c)=>{DEF['s'+a.slice(1)]=`<linearGradient id="s${a.slice(1)}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${a}"/><stop offset=".45" stop-color="${b}"/><stop offset=".75" stop-color="${c}"/></linearGradient>`;return `<rect x="-300" y="-300" width="${XR+300}" height="2500" fill="url(#s${a.slice(1)})"/>`};
const hill=(y,a,c,sh=0,w=8)=>{let d=`M-300 2300 L-300 ${y}`;for(let x=-300;x<=XR;x+=40)d+=` L${x} ${(y-a*S((x+sh)/210)-a*.35*S((x+sh)/83)).toFixed(1)}`;return `<path d="${d} L${XR} 2300 Z" fill="${G(c,1)}" stroke="${O}" stroke-width="${w}"/>`};
const meadow=(y,n,sh=0)=>Array.from({length:n},(_,i)=>{const x=((i*271-sh)%XR+XR)%XR-150,yy=y+(i*97)%420;return i%3?tuft(x,yy,.8+yy/3000):flower(x,yy,['#FF7B6B','#FFFFFF','#FFD24A'][i%9/3|0])}).join('');
const rays=(x,y,t,c='#FFF2B8')=>`<g transform="translate(${x} ${y}) rotate(${t*3})" opacity=".32">${Array.from({length:14},(_,i)=>`<path d="M0 0 L-70 -1500 L70 -1500 Z" fill="${c}" transform="rotate(${i*360/14})"/>`).join('')}</g>`;
const sun=(x,y)=>`<circle cx="${x}" cy="${y}" r="190" fill="#FFF2B8" opacity=".35"/><circle cx="${x}" cy="${y}" r="110" fill="#FFF0A8" stroke="${O}" stroke-width="7" stroke-opacity=".5"/>`;
const library=()=>{const c=['#A8453A','#3C6EA8','#4D8A5B','#C28A34','#7A4A86','#C2683C'];return (WIDE?'<g transform="translate(0 -480)">':'')+`<rect x="-300" y="-300" width="${XR+300}" height="2500" fill="${G('#4A2C3A',1)}"/>`+[0,1,2,3,4,5].map(r=>{const y=230+r*250;return `<rect x="-300" y="${y-232}" width="${XR+300}" height="232" fill="#1E101E" opacity=".55"/>`+Array.from({length:WIDE?41:26},(_,k)=>{const h=130+(k*53+r*31)%80,w=38+(k*17+r)%18,x=-160+k*56;return `<rect x="${x}" y="${y-h}" width="${w}" height="${h}" rx="5" fill="${G(c[(k*5+r*3)%6])}" stroke="${O}" stroke-width="6" transform="rotate(${(k*7+r)%9==0?7:0} ${x} ${y})"/><path d="M${x+7} ${y-h+24} h${w-14} M${x+7} ${y-h+36} h${w-14}" stroke="${GOLD}" stroke-width="5" opacity=".7"/>`}).join('')+`<rect x="-300" y="${y}" width="${XR+300}" height="26" fill="${G('#8A5232',1)}" stroke="${O}" stroke-width="7"/>`}).join('')+`<rect x="-300" y="1290" width="${XR+300}" height="1000" fill="${G('#7A4629',1)}" stroke="${O}" stroke-width="9"/>`+[1390,1500,1640,1810].map(y=>`<path d="M-300 ${y} H${XR}" stroke="${O}" stroke-width="5" opacity=".4"/>`).join('')+(WIDE?'</g>':'')};
// the scanned page (clip.png of the video folder; CLIP, CW, CH come from flat.py), pinned to the wall; hl = mark(...) boxes in scan pixels
const clip=(y,s,hl='',x=W/2)=>`<g transform="translate(${x-CW/2*s} ${y}) scale(${s})"><rect x="-4" y="-14" width="${CW+40}" height="${CH+80}" fill="#1B0F2E" opacity=".45"/><path d="M-28 -40 L${CW/2} -34 L${CW+28} -42 L${CW+22} ${CH*.5} L${CW+30} ${CH+42} L${CW*.52} ${CH+36} L-26 ${CH+44} L-20 ${CH*.47} Z" fill="${G('#FBEFD0')}" stroke="${O}" stroke-width="11" stroke-linejoin="round"/>${hl}<image href="${CLIP}" width="${CW}" height="${CH}" style="mix-blend-mode:multiply"/>${[[-4,-18],[CW+4,-18]].map(([a,b])=>`<circle cx="${a}" cy="${b}" r="17" fill="${G('#E0483E')}" stroke="${O}" stroke-width="7"/>`).join('')}</g>`;
// a real photo or page (IMG) as a print with a cream border: (x, y) = centre, w = width of the picture
const photo=(n,x,y,w,rot=0,o={})=>{const [u,iw,ih]=IMG[n]||['',4,3],h=w*ih/iw,b=o.b??16;return g(x,y,o.s??1,rot,`<rect x="${-w/2-b+12}" y="${-h/2-b+16}" width="${w+2*b}" height="${h+2*b}" fill="#1B0F2E" opacity=".4"/><rect x="${-w/2-b}" y="${-h/2-b}" width="${w+2*b}" height="${h+2*b}" rx="5" fill="#FBF0D6" stroke="${O}" stroke-width="8"/><svg x="${-w/2}" y="${-h/2}" width="${w}" height="${h}" viewBox="0 0 ${iw} ${ih}">${o.hl||''}<image href="${u}" width="${iw}" height="${ih}" style="mix-blend-mode:multiply"/></svg>`,o.o??1)};
const mark=(x,y,w,k)=>`<rect x="${x}" y="${y}" width="${w*cl(k)}" height="46" rx="8" fill="#FFC93C"/>`;
// puff of flour or smoke, k = 0..1
const poof=(x,y,k,s=1)=>k<=0||k>=1?'':Array.from({length:14},(_,i)=>{const a=i/14*6.28,r=(90+i%4*40)*Math.sqrt(k)*s;return `<circle cx="${x+Math.cos(a)*r*1.35}" cy="${y+S(a)*r-60*k}" r="${(44+i%3*16)*(1-k*.45)*s}" fill="#FFF9EC" stroke="${O}" stroke-width="6" stroke-opacity="${.55*(1-k)}" opacity="${1-k*k}"/>`}).join('');
const cam=(z,fx,fy,layers)=>layers.map(([k,c])=>{const s=1+(z-1)*k;return `<g transform="translate(${fx} ${fy}) scale(${s}) translate(${-fx} ${-fy})">${c}</g>`}).join('');
// ---- text and voice sync ----
const L=(en,pt)=>LOCALE.startsWith('pt')?pt:en;
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]/g,'');
// second at which the narrator says the n-th word that starts with w (no accents needed); d = fallback without timings
const at=(w,n=0,d=0)=>{const h=WORDS.filter(x=>norm(x[0]).startsWith(norm(w)));return h.length>n?h[n][1]:d};
// big word that pops in at second a
const pop=(t,a,x,y,s,txt,r=-3,c=GOLD)=>{const k=bk(pr(t,a-.05,a+.25));return k>0?g(x,y,k,r,TO(0,0,s,txt,c)):''};
const stamp=(t,a,x,y,txt,s=122,kw=.24)=>{const k=pr(t,a,a+.17),w=txt.length*s*kw+50;return k>0?g(x,y,lerp(1.9,1,ez(k)),-7,`<rect x="${-w}" y="-108" width="${2*w}" height="196" rx="14" fill="${G('#D8362E')}" stroke="${O}" stroke-width="11"/><rect x="${17-w}" y="-91" width="${2*w-34}" height="162" rx="8" fill="none" stroke="${CREAM}" stroke-width="6"/>`+T(0,36,s,txt,'Fat',CREAM),k):''};
const bubble=(x,y,w,h,c,o={})=>g(x,y,o.s??1,o.r||0,P(`M${-w/2} ${-h/2} Q0 ${-h/2-26} ${w/2} ${-h/2} Q${w/2+30} 0 ${w/2} ${h/2} L${(o.tx||0)+44} ${h/2+8} L${(o.tx||0)+(o.lean||-30)} ${h/2+84} L${(o.tx||0)-16} ${h/2+12} L${-w/2} ${h/2} Q${-w/2-30} 0 ${-w/2} ${-h/2} Z`,o.c||'#FFF9EC',10)+c);

// ---- people: feet at (x, y), about 440 tall at s = 1, facing right (dir = -1: left) ----
// o: coat, legs, skin, hat ('cap' | 'top' | 'bowler' | 'bonnet' | 'police' | 'none'), hatc, hair, stache, beard, dress, torn, scarf,
//    mood ('ok' | 'happy' | 'angry' | 'shock'), l / r = hand positions [x, y] (default: hanging), run, jump, tilt, p = phase, held = svg drawn at the right hand
function person(t,x,y,s,o={}){const p=o.p||0,m=o.mood||'ok',b=blink(t,p),d=o.dir||1,c=o.coat||'#3C6EA8',sk=o.skin||'#F2BE94',hc=o.hatc||'#4A3A4E',hr=o.hair||'#6B3A1E';
 const run=o.run?S(t*13+p):0,bob=(o.jump?Math.abs(S(t*8+p))*o.jump:0)+(o.run?Math.abs(run)*14:2*S(t*2+p)),ln=o.run?8:0;
 const leg=(q,k)=>`<path d="M${q} -104 Q${q+k*34} -60 ${q+k*62} ${-14-Math.max(0,-k)*46}" stroke="${O}" stroke-width="58" fill="none" stroke-linecap="round"/><path d="M${q} -104 Q${q+k*34} -60 ${q+k*62} ${-14-Math.max(0,-k)*46}" stroke="${o.legs||'#4A3A4E'}" stroke-width="40" fill="none" stroke-linecap="round"/>`+g(q+k*62,-14-Math.max(0,-k)*46,1,k*-16,P('M-30 -8 Q0 -30 40 -8 L42 14 L-30 14 Z','#5B341F',8));
 const arm=(sx,h)=>{const ex=(sx+h[0])/2+(sx<0?-34:34),ey=(-236+h[1])/2+16,q=`M${sx} -236 Q${ex} ${ey} ${h[0]} ${h[1]}`;return `<path d="${q}" stroke="${O}" stroke-width="48" fill="none" stroke-linecap="round"/><path d="${q}" stroke="${mix(c,'#2A1238',.2)}" stroke-width="30" fill="none" stroke-linecap="round"/>`+E(h[0],h[1],22,21,sk,8)};
 const L0=o.l||[-104+run*30,-128],R0=o.r||[106-run*30,-128],br=m=='angry'?1:m=='shock'?-1:0;
 const face=eye(4,-352,21,{open:b,lx:o.lx??.4,ly:o.ly||0,p:m=='shock'?.3:.5})+eye(56,-352,19,{open:b,lx:o.lx??.4,ly:o.ly||0,p:m=='shock'?.3:.5})
  +(br?P(`M-24 ${-384-br*8} L22 ${-384+br*10} M38 ${-384+br*10} L80 ${-384-br*8}`,0,10):'')
  +(m=='shock'?E(30,-278,20,26,'#7A2433',7):m=='angry'?P('M0 -272 Q32 -298 66 -272 Q32 -262 0 -272 Z','#7A2433',7):m=='happy'?P('M-4 -290 Q30 -246 70 -290 Z','#7A2433',7):P('M6 -278 Q32 -266 58 -280',0,8))
  +(o.beard?P('M-72 -330 C-76 -230 90 -230 78 -318 Q60 -300 30 -300 Q-30 -296 -72 -330 Z',hr,8)+(m=='ok'?'':P('M8 -276 Q32 -262 58 -278 Q32 -290 8 -276 Z','#7A2433',6)):'')
  +(o.stache?P('M-26 -298 Q0 -324 30 -310 Q62 -324 88 -296 Q58 -284 30 -294 Q0 -282 -26 -298 Z',hr,7):'')+E(36,-324,24,19,mix(sk,'#C2412F',.22),8);
 const hat={cap:P('M-88 -376 C-80 -452 66 -462 84 -384 L132 -372 Q100 -356 70 -366 Q-20 -352 -88 -376 Z',hc),
  top:P('M-60 -384 L-70 -540 Q0 -562 74 -540 L64 -384 Z',hc)+`<path d="M-62 -410 Q0 -396 66 -410" stroke="#C2412F" stroke-width="22" fill="none"/>`+P('M-112 -384 Q0 -418 116 -384 Q0 -350 -112 -384 Z',hc),
  bowler:P('M-74 -380 C-80 -486 80 -490 78 -380 Z',hc)+P('M-112 -384 Q-60 -372 0 -376 Q70 -372 116 -388 Q90 -352 0 -354 Q-90 -350 -112 -384 Z',hc),
  police:P('M-66 -384 L-62 -508 Q0 -526 66 -508 L70 -384 Z','#26365E')+E(8,-446,20,24,GOLD,7)+P('M-96 -384 Q0 -414 104 -384 Q0 -354 -96 -384 Z','#26365E'),
  bonnet:P('M-92 -340 C-110 -470 70 -480 84 -392 Q60 -420 -10 -404 Q-60 -380 -58 -300 Q-84 -300 -92 -340 Z',hc)+P('M-58 -300 Q-60 -262 -20 -254',0,8),
  none:P('M-80 -350 C-90 -450 80 -460 82 -366 Q50 -400 -20 -396 Q-50 -390 -80 -350 Z',hr)}[o.hat||'cap'];
 return (o.noShadow?'':shadow(x,y+4,110*s,18*s))+g(x,y-bob*s,[d*s,s],(ln+(o.tilt||0))*d,`${o.dress?P('M-60 -190 Q-110 -60 -126 -4 Q0 22 126 -4 Q110 -60 62 -190 Z',c):o.run?leg(-22,-run)+leg(24,run):P('M-54 -110 L-58 -8 L-6 -8 L0 -100 L6 -8 L58 -8 L54 -110 Z',o.legs||'#4A3A4E')+P('M-70 -10 Q-40 -34 -4 -10 L-4 6 L-70 6 Z M4 -10 Q40 -34 72 -10 L72 6 L4 6 Z','#5B341F',8)}
 ${arm(-72,L0)}${o.torn?P('M-82 -96 C-90 -200 -70 -280 0 -284 C72 -280 92 -200 84 -96 L58 -128 L40 -82 L14 -124 L-8 -80 L-36 -122 L-54 -78 Z',c)+P('M-50 -210 L-18 -190 L-44 -168 L-10 -150 M44 -240 L66 -212 L38 -196',0,6):P('M-82 -96 C-90 -200 -70 -280 0 -284 C72 -280 92 -200 84 -96 Q0 -70 -82 -96 Z',c)}
 ${o.dress?P('M-40 -236 Q0 -190 46 -236 L30 -110 L-30 -110 Z','#FFF3D6',7):P('M6 -270 L6 -100',0,6)+[-226,-180,-134].map(q=>`<circle cx="22" cy="${q}" r="7" fill="${GOLD}"/>`).join('')}${P('M-40 -282 L44 -282 L6 -236 Z',o.scarf||'#C2412F',8)}
 <g transform="rotate(${2*S(t*2+p)+(m=='angry'?3*S(t*16+p):0)} 0 -300)">${P('M-76 -330 C-84 -430 84 -430 80 -330 C80 -256 -72 -256 -76 -330 Z',sk)}${face}${hat}</g>${o.held?g(R0[0],R0[1],1,0,o.held):''}${arm(76,R0)}`)}
const LOOKS=[{coat:'#3C6EA8',stache:1},{coat:'#A8453A',hat:'bowler',hatc:'#4A2E2A',beard:1,hair:'#3A2027'},{coat:'#D9A441',hat:'bonnet',hatc:'#FFF3D6',dress:1},{coat:'#4D8A5B',hat:'cap',hatc:'#7A4A2E',hair:'#C98E3A',stache:1},{coat:'#7A4A86',hat:'top',hatc:'#2F2A3E'},{coat:'#C2683C',hat:'none',hair:'#8A3F1E'},{coat:'#8DB6C9',hat:'bonnet',hatc:'#C2412F',dress:1,skin:'#E3A678'},{coat:'#5B6B3A',hat:'bowler',hatc:'#3E4A2A',stache:1,skin:'#E3A678'}];
// n people side by side, feet around y; f(i) may return extra options for person i
const crowd=(t,x0,x1,y,s,n,f=()=>({}))=>Array.from({length:n},(_,i)=>{const e=f(i);return person(t,lerp(x0,x1,n>1?i/(n-1):.5),y+(i%2)*26*s,s,{...LOOKS[(i*3+(e.seed||0))%8],p:i*1.7,dir:i%2?1:-1,...e})}).join('');
const FIST=(t,i)=>({mood:'angry',r:[120,-380+26*S(t*11+i)],jump:26});

// ---- gas balloon: (x, y) = middle of the envelope, 330 high above and below it; basket floor at y + 640*s ----
// o: a, b = stripe colours, flat = 0..1 (0 full, 1 collapsed), tilt, basket = false to hide it, inside = svg drawn in the basket
function balloon(t,x,y,s,o={}){const f=o.flat||0,top=lerp(-350,170,f),w=lerp(300,380,f),a=o.a||'#D8452F',b=o.b||'#FFE3A0',sag=f?18*S(t*9)*f*(1-f)*4:0,neck=330;
 const side=k=>`${w*k*1.32+sag*(1-k*k)} ${lerp(top-10,150,f*.6)} ${w*k*1.36} ${lerp(110,250,f)} ${34*k} ${neck}`;
 const gore=(k0,k1,c)=>`<path d="M0 ${top} C${side(k0)} L${34*k1} ${neck} C${w*k1*1.36} ${lerp(110,250,f)} ${w*k1*1.32+sag*(1-k1*k1)} ${lerp(top-10,150,f*.6)} 0 ${top} Z" fill="${G(c)}" stroke="${O}" stroke-width="6"/>`;
 const K=[-1,-.66,-.33,0,.33,.66,1];
 return g(x,y,s,(o.tilt||0)+1.2*S(t*1.3),`${K.slice(0,6).map((k,i)=>gore(k,K[i+1],i%2?b:a)).join('')}<path d="M0 ${top} C${side(-1)} L34 ${neck} C${w*1.36} ${lerp(110,250,f)} ${w*1.32} ${lerp(top-10,150,f*.6)} 0 ${top} Z" fill="none" stroke="${O}" stroke-width="12"/>
 <path d="M${-w*.62} ${lerp(-160,220,f)} Q${-w*.5} ${lerp(-270,190,f)} ${-w*.2} ${lerp(-300,185,f)}" stroke="#fff" stroke-width="26" opacity=".45" fill="none" stroke-linecap="round"/>
 ${f<.1?[-200,-90,20,130].map((q,i)=>{const r=[205,285,285,205][i]*(1-f*.3);return `<path d="M${-r} ${q} Q0 ${q+74} ${r} ${q}" stroke="${O}" stroke-width="5" opacity=".4" fill="none"/>`}).join(''):''}
 ${o.basket===false?'':P(`M-52 ${neck+44} L-92 496 M52 ${neck+44} L92 496 M-18 ${neck+44} L-30 496 M18 ${neck+44} L30 496`,0,7)}${P(`M-34 ${neck} L-52 ${neck+40} H52 L34 ${neck} Z`,'#C98E3A',9)}${o.basket===false?'':(o.inside||'')+basket(0,640,1)}`)}
// wicker basket, bottom at (x, y)
const basket=(x,y,s,c='#C08A45')=>g(x,y,s,0,P('M-112 -150 Q0 -128 112 -150 L92 0 Q0 18 -92 0 Z',c,11)+[0,1,2,3].map(r=>`<path d="M${-104+r*5} ${-122+r*32} q26 16 52 0 t52 0 t52 0 t${52-r*10} 0" stroke="${O}" stroke-width="6" fill="none" opacity=".5"/>`).join('')+P('M-122 -156 Q0 -132 122 -156',0,28)+`<path d="M-122 -156 Q0 -132 122 -156" stroke="#E0B06A" stroke-width="13" fill="none" stroke-linecap="round"/>`);
const flame=(t,x,y,s,p=0)=>g(x,y,s,0,[[1,'#E0483E'],[.7,'#FF9A3C'],[.4,'#FFE08A']].map(([k,c])=>{const w=14*S(t*13+p+k*3),h=220*k*(1+.16*S(t*17+p));return `<path d="M${-70*k} 0 C${-96*k} ${-h*.45} ${-26*k+w} ${-h*.5} ${w} ${-h} C${30*k+w} ${-h*.55} ${98*k} ${-h*.4} ${70*k} 0 Q0 ${22*k} ${-70*k} 0 Z" fill="${c}" ${k==1?`stroke="${O}" stroke-width="9"`:''}/>`}).join(''));
// soft light of a fire
const glow=(x,y,r,c='#FF9A3C',o=.6)=>{DEF['gl'+c.slice(1)]=`<radialGradient id="gl${c.slice(1)}"><stop offset="0" stop-color="${c}" stop-opacity="${o}"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`;return `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#gl${c.slice(1)})" style="mix-blend-mode:screen"/>`};
// torn piece of balloon cloth
const shred=(x,y,s,r,c='#D8452F')=>g(x,y,s,r,P('M-46 -30 L-10 -44 L6 -30 L44 -38 L36 0 L50 30 L12 24 L-8 42 L-22 20 L-50 26 L-36 0 Z',c,8)+`<path d="M-24 -34 L-16 30" stroke="#FFE3A0" stroke-width="13" opacity=".9"/>`);
const tent=(x,y,s,c='#C2412F')=>shadow(x+20*s,y,180*s,20*s,.25)+g(x,y,s,0,P('M-160 0 L-140 -170 L140 -170 L160 0 Z','#FFF3D6')+[-100,-20,60].map(q=>`<path d="M${q} -168 L${q*1.12-4} -4 h46 L${q+40} -168 Z" fill="${G(c)}"/>`).join('')+P('M-176 -160 L0 -300 L176 -160 Z',c)+P('M0 -300 V-360 L54 -340 L0 -322',GOLD,7));
const bunting=(y,t)=>`<path d="M-20 ${y} Q270 ${y+90} 540 ${y+10} Q810 ${y+90} 1100 ${y}" stroke="${O}" stroke-width="7" fill="none"/>`+Array.from({length:12},(_,i)=>{const x=40+i*91,yy=y+(x<540?S(x/540*3.14):S((x-540)/540*3.14))*48+4;return g(x,yy,1,5*S(t*4+i),P('M-26 0 L26 0 L0 54 Z',['#E0483E','#FFC93C','#3C6EA8','#4DAA6B'][i%4],7))}).join('');
const DAY=()=>sky('#4FA3DC','#9BD6EE','#FFE9B0');
const NIGHT=t=>sky('#141B4A','#3A2F78','#8A4F8A')+Array.from({length:50},(_,j)=>`<circle cx="${(j*197)%1150-20}" cy="${(j*89)%900+60}" r="${2+j%3}" fill="#fff" opacity="${.4+.6*Math.abs(S(t*1.5+j))}"/>`).join('');

// ---- parrot facing right, feet at (0, 0), about 330 tall; hx, hy = how far the head stretches out, open = beak 0..1,
//      mood 'ok' | 'happy' | 'angry', puff (raised feathers), flap. The tip of the beak is at PTIP(o).
const PTIP=(o={})=>[146+(o.hx||0),-202+(o.hy||0)];
function parrot(t,o={}){const hx=34+(o.hx||0),hy=-238+(o.hy||0)+(o.hx?0:4*S(t*3)),op=o.open||0,m=o.mood||'ok',f=o.flap?S(t*22):0,c='#46B05F',b=blink(t,o.p||0);
 return `${P('M-58 -70 C-90 20 -100 90 -116 170 L-78 148 L-58 182 C-40 100 -20 30 4 -20 Z','#2F7FB8',9)}${P('M-70 -150 C-92 -40 -44 24 12 22 C70 18 94 -60 78 -130 C70 -182 -50 -210 -70 -150 Z',c)}
 ${P(`M-64 -130 C-62 -200 ${hx-72} ${hy+20} ${hx-60} ${hy-4} L${hx+48} ${hy+44} C${hx+40} ${hy+84} 92 -180 80 -118`,c)}<path d="M-50 -136 Q10 -100 70 -124 L60 -90 Q10 -60 -50 -96 Z" fill="${c}"/><path d="M10 -120 C60 -120 70 -40 24 4 C70 -10 86 -70 72 -120 Z" fill="#F6D04D" opacity=".85"/>
 ${o.puff?[-70,-40,-10,20].map((a,i)=>g(hx-46+i*6,hy-30+i*36,1,a-60,P('M-14 0 L0 -52 L14 0 Z',c,7))).join(''):''}${E(hx,hy,76,70,c)}${P(`M${hx-20} ${hy-66} Q${hx+20} ${hy-84} ${hx+56} ${hy-46} Q${hx+62} ${hy-20} ${hx+48} ${hy-22} Q${hx+10} ${hy-54} ${hx-20} ${hy-66} Z`,'#F6D04D',6)}
 ${P(`M${hx+40} ${hy+16} Q${hx+80} ${hy+20} ${hx+88} ${hy+34+46*op} Q${hx+60} ${hy+56+34*op} ${hx+34} ${hy+42} Z`,'#8A7A66',8)}${P(`M${hx+44} ${hy-32} C${hx+104} ${hy-48} ${hx+136} ${hy} ${hx+112} ${hy+42} C${hx+100} ${hy+18} ${hx+74} ${hy+18} ${hx+44} ${hy+20} Z`,'#F3E3B8',9)}
 ${E(hx+14,hy-14,37,37,'#FFF6E0',6)}${eye(hx+18,hy-14,24,{open:m=='happy'?0:b,lx:.6,ly:o.ly||0,lid:m=='angry'?.9:0,c,p:m=='angry'?.38:.52})}
 ${o.flap?P(`M-50 -140 C${-90} ${-190-90*f} ${-170} ${-200-150*f} ${-230} ${-150-150*f} C-190 -90 -130 -40 -20 -60 Z`,'#2F8A4A'):P('M-66 -140 C-114 -60 -86 20 -44 52 C2 0 32 -60 10 -130 C-10 -164 -50 -164 -66 -140 Z','#2F8A4A')+`<path d="M-62 -122 Q-20 -150 8 -112 L6 -84 Q-24 -114 -72 -88 Z" fill="#E0483E"/><path d="M-70 -50 q24 14 60 4 M-58 -8 q18 8 36 -2" stroke="${O}" stroke-width="6" fill="none" opacity=".5"/>`}
 ${P('M-14 16 Q-18 36 -34 38 M-14 16 Q-10 36 -4 40 M34 14 Q28 36 16 38 M34 14 Q40 34 50 38',0,12)}`}
const note=(x,y,s,r=0,c='#FFF6D0')=>g(x,y,s,r,P('M-10 30 V-60 L52 -76 V16',0,20)+`<path d="M-10 30 V-60 L52 -76 V16" stroke="${c}" stroke-width="9" fill="none"/>`+E(-26,32,20,15,c,7)+E(36,18,20,15,c,7));
// notes that rise from (x, y)
const tune=(t,x,y,s=1)=>[0,1,2,3].map(i=>{const q=(t*.7+i/4)%1;return `<g opacity="${S(q*3.14)}">${note(x+q*170*s+30*S(q*7+i),y-q*330*s,.7*s+q*.5,14*S(t*4+i),['#FFF6D0','#FFC93C','#8FD8F5'][i%3])}</g>`}).join('');

// ---- cat facing right, about 300 tall; o: c (fur), st (stripes), pose 'sit' | 'run' | 'flat', open = mouth 0..1,
//      mood 'ok' | 'shock' | 'angry' | 'sleep' | 'happy', wire (harness), bow, p = phase
function cat(t,o={}){const p=o.p||0,c=o.c||'#E8963A',st=o.st||mix(c,'#2A1238',.4),m=o.mood||'ok',op=o.open||0,b=m=='sleep'||m=='happy'?0:blink(t,p),run=o.pose=='run',flat=o.pose=='flat',q=S(t*(o.v||15)+p),tl=S(t*2.6+p);
 const wire=(d)=>P(d,0,13)+`<path d="${d}" stroke="#C9D3DE" stroke-width="6" fill="none" stroke-linecap="round"/>`;
 const head=(x,y,r=0)=>g(x,y+(run?6*q:2*S(t*2.2+p)),1,r,P('M-70 -34 L-78 -112 L-22 -74 Z M70 -34 L78 -112 L22 -74 Z',c)+F('M-62 -52 L-66 -92 L-36 -72 Z M62 -52 L66 -92 L36 -72 Z','#F0A7A0')+E(0,0,92,78,c)+`<path d="M-12 -74 V-44 M12 -74 V-44 M-88 -2 h26 M-84 20 h24 M88 -2 h-26 M84 20 h-24" stroke="${st}" stroke-width="10" stroke-linecap="round"/>`
  +E(8,34+op*8,44,28+op*14,'#FFF6E8',0)+eye(-28,-10,25,{open:b,lx:o.lx??.3,ly:o.ly||0,p:m=='shock'?.28:.62,lid:m=='angry'?.9:o.bored?.01:0,c})+eye(40,-10,25,{open:b,lx:o.lx??.3,ly:o.ly||0,p:m=='shock'?.28:.62,lid:m=='angry'?-.9:0,c})+(o.bored&&b?P('M-56 -16 Q-28 -46 0 -16 Z M12 -16 Q40 -46 68 -16 Z',c,7):'')
  +(op>.08?E(8,44+op*10,12+16*op,6+28*op,'#7A2433',7)+E(8,52+op*24,8+8*op,4+9*op,'#F0857A',0):P('M-14 34 Q-2 44 8 32 Q18 44 30 34',0,7))+P('M-3 18 H19 L8 30 Z','#F0857A',6)+`<path d="M-34 32 L-104 22 M-34 42 L-102 50 M50 32 L118 22 M50 42 L116 50" stroke="${O}" stroke-width="5" stroke-linecap="round" opacity=".8"/>`
  +(o.bow?g(60,-84,1,18,P('M0 0 L-44 -28 L-44 28 Z M0 0 L44 -28 L44 28 Z','#E0483E',8)+E(0,0,13,14,'#E0483E',7)):''));
 if(run||flat){const y=flat?-62:-122+8*q,leg=(x,k)=>flat?'':P(`M${x} ${y+30} Q${x+k*30} ${y+70} ${x+k*78} -10`,0,44)+`<path d="M${x} ${y+30} Q${x+k*30} ${y+70} ${x+k*78} -10" stroke="${G(c)}" stroke-width="26" fill="none" stroke-linecap="round"/>`+`<path d="M${x} ${y+30} Q${x+k*30} ${y+70} ${x+k*78} -10" stroke="${c}" stroke-width="25" fill="none" stroke-linecap="round"/>`;
  const tail=flat?`M-140 ${y+30} Q-220 ${y+50} ${-250} ${y+10+20*tl}`:`M-140 ${y-10} Q-210 ${y-30} ${-236} ${y-120+30*q}`;
  return P(tail,0,42)+`<path d="${tail}" stroke="${c}" stroke-width="24" fill="none" stroke-linecap="round"/>`+leg(-104,q)+leg(74,-q)+E(-20,y,146,flat?56:66,c)+[-90,-50,-10,30].map(x=>`<path d="M${x} ${y-(flat?48:58)} q-10 26 0 50" stroke="${st}" stroke-width="13" fill="none" stroke-linecap="round"/>`).join('')+(flat?E(60,-14,36,16,c,8)+E(120,-14,36,16,c,8):'')+leg(-70,-q)+leg(106,q)
   +(o.wire?wire(`M-70 ${y-64} Q-100 ${y} -64 ${y+62} M44 ${y-62} Q74 ${y} 40 ${y+62} M-74 ${y-60} L46 ${y-60}`):'')+head(134,y-(flat?22:70),run?-4:4)}
 const tail=`M-70 -26 Q-170 -10 -172 ${-80-30*tl} Q-174 ${-130-30*tl} -140 ${-140-34*tl}`;
 return P(tail,0,42)+`<path d="${tail}" stroke="${c}" stroke-width="24" fill="none" stroke-linecap="round"/>`+P('M-62 -190 C-120 -110 -128 -10 -84 0 L84 0 C104 -30 84 -130 52 -190 Z',c)+`<path d="M-86 -120 q26 2 40 16 M-98 -84 q28 0 44 14 M-104 -48 q28 -2 42 10" stroke="${st}" stroke-width="12" fill="none" stroke-linecap="round"/>`+P('M-6 -150 C-20 -90 -20 -40 -18 -4 H22 L26 -110 M26 -110 L32 -4 H72 C70 -60 70 -110 50 -160',c,9)+E(4,-8,32,17,'#FFF6E8',8)+E(56,-8,32,17,'#FFF6E8',8)
  +(o.wire?wire('M-92 -128 Q-10 -84 70 -130 M-106 -66 Q-20 -24 84 -74 M-50 -176 L-66 -46'):'')+head(6,-226,o.tilt||0)}

// ---- the page ----
const SC={};
// The cover (SC.thumb) is drawn 240 px higher, so characters around y 1700 stay inside TikTok's 3:4 cover window.
let TINT=0;   // 0 = daylight, about .6 = dark room lit by the lantern; a scene sets it
function draw(t,T0){DEF={};LAMP=null;TINT=0;const s=SC[ART](t,T0),CX=W/2,CY=WIDE?540:900,Q=LAMP||[CX,CY,1],fl=1+.05*S(t*17),cover=ART=='thumb';
 document.getElementById('root').innerHTML=`<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${Object.values(DEF).join('')}
 <radialGradient id="dark" gradientUnits="userSpaceOnUse" cx="${Q[0]}" cy="${Q[1]}" r="1300"><stop offset=".12" stop-color="#150A2A" stop-opacity="0"/><stop offset=".5" stop-color="#150A2A" stop-opacity="${TINT*.55}"/><stop offset="1" stop-color="#150A2A" stop-opacity="${TINT*1.25}"/></radialGradient>
 <radialGradient id="glow"><stop offset="0" stop-color="#FFE39A" stop-opacity="${.45+TINT*.5}"/><stop offset=".35" stop-color="#FFC24D" stop-opacity="${.16+TINT*.32}"/><stop offset="1" stop-color="#FFC24D" stop-opacity="0"/></radialGradient>
 <radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#1B0F2E" stop-opacity="0"/><stop offset="1" stop-color="#1B0F2E" stop-opacity=".5"/></radialGradient></defs>
 <g transform="${cover?(WIDE?'':'translate(0 -240)'):`translate(${CX} ${CY}) scale(${1+.05*(1-ez(t/.22))}) translate(${-CX} ${-CY})`}">${s}</g><rect width="${W}" height="${H}" fill="url(#dark)"/>${LAMP?`<circle cx="${Q[0]}" cy="${Q[1]}" r="${(300+TINT*330)*Q[2]*fl}" fill="url(#glow)" style="mix-blend-mode:screen"/>`:''}<rect width="${W}" height="${H}" fill="url(#vig)"/>
 ${cover?'':WIDE?T(1880,58,28,BRAND,'Fat','#fff','end','opacity=".6" letter-spacing="4"'):T(540,1640,34,BRAND,'Fat','#fff','middle','opacity=".65" letter-spacing="5"')}${SERIES&&!cover?`<g transform="translate(540 210)"><rect x="-300" y="-46" width="600" height="68" rx="34" fill="${O}" opacity=".82"/>${T(0,2,38,SERIES,'Fat',GOLD,'middle','letter-spacing="1"')}</g>`:''}</svg>`}
