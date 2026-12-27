// "Beat the captain with your feet": two lanes in perspective (the ship's deck), only left and right foot, and the explorer as a giant
// pirate captain at the end of the deck, throwing the notes. Every hit is a cannonball back at him, until his life bar is empty.
// Loaded after samples/rhythm/art.js (notes helpers, sea, rain). From make.py: NOTES, LEVELS, BEATS (time of every beat), LEAD_S, END.
const HZ=800,HY=1330,LN=205,FLY=.34;
const sc=p=>1/(1+(1-p)*6.5),yy=s=>HZ+(HY-HZ)*s,xx=(u,s)=>540+u*s;
const quad=(u0,u1,s0,s1)=>`M${xx(u0,s0)} ${yy(s0)} L${xx(u1,s0)} ${yy(s0)} L${xx(u1,s1)} ${yy(s1)} L${xx(u0,s1)} ${yy(s1)} Z`;
const side=l=>l==2?-1:1;
// position inside the beat, 0 = on it; works while the tempo rises
const beatAt=t=>{let i=0;while(i<BEATS.length-1&&BEATS[i+1]<=t)i++;const d=(BEATS[i+1]||BEATS[i]+.5)-BEATS[i];return i+Math.min(1,(t-BEATS[i])/d)};
const HITS=NOTES.map(n=>n[0]+FLY),lifeAt=t=>1-HITS.filter(h=>h<=t).length/HITS.length;
const flinch=t=>{let r=9;for(const h of HITS)if(h<=t)r=t-h;return Math.max(0,1-r/.22)};
const toss=(l,t)=>{let v=0;for(const n of NOTES)if(n[1]==l){const a=t-(n[0]-LEAD_S);if(a>-.26&&a<.3)v=a<0?-ez((a+.26)/.26):1-ez(a/.3)}return v};   // -1 = arm up, 1 = thrown
const seas=[
 t=>sky('#3B2F7A','#E8705A','#FFC476')+`<circle cx="540" cy="640" r="330" fill="${G('#FFC94F',1)}" opacity=".95"/>`+cloud(120+12*S(t*.4),330,.8,.55)+cloud(980-12*S(t*.4),470,.7,.55),
 t=>NIGHT(t)+`<circle cx="860" cy="400" r="120" fill="${G('#FFF3C4')}" stroke="${O}" stroke-width="8"/><circle cx="820" cy="370" r="20" fill="#D9C68E"/><circle cx="890" cy="430" r="28" fill="#D9C68E"/>`+dark(110+20*S(t*.5),420,.9,'#4A4A82')+dark(990,610,.8,'#4A4A82'),
 t=>{const b=Math.floor(beatAt(t)/4),a=t-(BEATS[b*4]||0),o=a<.1?1:a<.22?.4:0;return sky('#16203E','#30506E','#6E8E9E')+(o?`<rect x="-300" y="-300" width="1700" height="2500" fill="#DDF" opacity="${o*.3}"/>`+g(b%2?110:950,230,1,0,P('M40 0 L-60 220 L10 200 L-50 480 L120 160 L40 180 L110 0 Z','#FFF3A8',9),o):'')+[[60,300,1.1],[540,210,1.3],[1010,320,1.1]].map(([x,y,s],i)=>dark(x+24*S(t*.9+i),y,s,'#3E4668')).join('')},
 t=>sky('#3FA0E0','#9BE0F0','#FFF3C4')+rays(540,620,t*4)+cloud(120,360,1)+cloud(960,430,.9)];
const TIDE=[['#C2688A','#7A4A8A'],['#3A4A9A','#2A3478'],['#3A7A96','#234F70'],['#5CB6D6','#3A93C2']],WOOD=['#A86A3C','#7A5264','#6E6A72','#C08A50'];
// a tentacle rising beside the deck in the last level
const tent8=(t,x,m,k)=>k<=0?'':g(x,lerp(1500,1010,ez(k)),[m*1.15,1.15],6*S(t*2.4+x),P('M-60 560 C-90 300 -20 180 -40 40 C-54 -60 30 -130 84 -80 C120 -40 90 10 54 -6 C30 -20 40 40 46 90 C60 240 40 340 70 560 Z','#8C4A9A',11)+[[4,440,22],[-2,340,20],[2,240,18],[4,150,15],[6,70,12]].map(([a,b,r])=>E(a+14,b,r,r*.8,'#E8A0C8',6)).join(''));
const HAT='M-190 -196 C-170 -262 -110 -250 -86 -300 C-60 -372 70 -376 100 -300 C120 -250 180 -262 204 -196 C120 -232 60 -190 6 -188 C-60 -190 -110 -232 -190 -196 Z';
const skull=()=>g(6,-272,.62,0,P('M-44 -8 C-50 -66 50 -66 44 -8 C44 12 26 12 24 28 L-24 28 C-26 12 -44 12 -44 -8 Z',CREAM,9)+`<circle cx="-17" cy="-10" r="12" fill="${O}"/><circle cx="17" cy="-10" r="12" fill="${O}"/>`);
function captain(t,done,cover){const f=done||cover?0:flinch(t),q=done?t-END-FLY:0,B4=beatAt(t),bob=done?Math.min(150,q*110):14*Math.abs(S(B4*Math.PI/2)),X=540+(f?S(t*90)*16*f:7*S(B4*Math.PI/2)),Y=695+bob,s=1.42;
 const arm=(l,m)=>{const v=done?-.9:toss(l,t),up=Math.max(0,-v),dn=Math.max(0,v),hx=lerp(lerp(540+m*330,540+m*372,up),540+m*150,dn),hy=lerp(lerp(735,520,up),825,dn)+bob*(done?1:.4),d=`M${X+m*120} ${Y-20} Q${X+m*lerp(330,250,dn)} ${Y+lerp(90,-10,up)} ${hx} ${hy+26}`;
  return `<path d="${d}" stroke="${O}" stroke-width="88" fill="none" stroke-linecap="round"/><path d="${d}" stroke="${CLOAK[1]}" stroke-width="66" fill="none" stroke-linecap="round"/>`+(m<0?g(hx,hy,[1.35,1.35],-10,E(0,18,34,24,'#6E5A3C',8)+P('M0 4 V-40 C0 -62 62 -48 60 -92 C58 -134 -4 -130 -4 -92',0,30)+`<path d="M0 4 V-40 C0 -62 62 -48 60 -92 C58 -134 -4 -130 -4 -92" stroke="#D5DCE6" stroke-width="14" fill="none" stroke-linecap="round"/>`)
   :g(hx,hy,[1.5,1.5],8,g(0,0,1.16,0,handIcon(O))+handIcon('#FFF3D6')+(done?g(0,40,.8,12+10*S(t*5),P('M0 30 V-190',0,18)+P(`M6 -186 Q60 ${-206+12*S(t*8)} 130 -180 L130 -100 Q60 ${-120+12*S(t*8)} 6 -100 Z`,'#FFFFFF',9)):''))) };
 const eyes=[-32,42].map((e,i)=>done?`<path d="M${e-18} -142 L${e+18} -106 M${e+18} -142 L${e-18} -106" stroke="${GOLD}" stroke-width="12" stroke-linecap="round"/>`
   :`<ellipse cx="${e}" cy="-122" rx="40" ry="44" fill="#FF9A3C" opacity=".22"/><ellipse cx="${e}" cy="-122" rx="25" ry="${f>.2?10:29}" fill="${GOLD}"/><ellipse cx="${e}" cy="-114" rx="9" ry="${f>.2?6:13}" fill="#7A1E14"/><path d="M${e-40} ${i?-116:-164} L${e+40} ${i?-164:-116} L${e+40} -184 L${e-40} -184 Z" fill="#1A0E16"/>`).join('');
 return glow(540,540,520,f>.3?'#FFFFFF':'#FF9A3C',done?.1:.28+.3*f)+g(X,Y,[s*(1+.05*f),s*(1-.05*f)],done?5*S(t*3):3*S(B4*Math.PI/2)+(cover?-3:0),`${P('M-150 186 C-128 80 -112 30 -112 -50 C-122 -220 -40 -262 6 -258 C98 -252 122 -170 118 -70 C124 20 146 90 166 186 L160 400 L-150 400 Z',CLOAK[0],10)}
 <path d="M118 -70 C124 20 146 90 166 186 L160 400 L110 400 C104 90 100 10 118 -70 Z" fill="#1B0F2E" opacity=".22"/>${P('M-96 -14 Q0 50 112 -20 Q116 20 96 34 Q0 84 -86 32 Q-100 14 -96 -14 Z','#C2412F',8)}
 ${P('M4 -222 C-70 -214 -84 -150 -74 -96 C-62 -34 74 -30 86 -100 C94 -170 70 -226 4 -222 Z','#1A0E16',9)}${eyes}
 ${done?'':P(f>.2?'M-22 -66 Q8 -86 38 -66':'M-26 -76 Q6 -50 42 -78',0,0)+`<path d="${f>.2?'M-20 -62 Q8 -82 36 -62':'M-28 -78 L-12 -64 L4 -74 L20 -64 L40 -78'}" stroke="${GOLD}" stroke-width="7" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`}
 ${g(done?30*Math.min(1,q*2):0,done?-70*Math.abs(S(Math.min(1,q*1.6)*Math.PI)):-10*f,1,done?Math.min(24,q*60):0,P(HAT,'#2B2438',11)+`<path d="M-176 -204 C-150 -240 -100 -240 -76 -290 C-50 -350 60 -354 88 -290 C110 -240 164 -240 190 -204" stroke="${GOLD}" stroke-width="10" fill="none"/>`+skull())}
 ${done?[0,1,2,3,4].map(i=>{const a=t*4+i*1.257;return g(6+Math.cos(a)*150,-300+S(a)*34,1.1,a*40,`<path d="M0 -26 L8 -8 L26 0 L8 8 L0 26 L-8 8 L-26 0 L-8 -8 Z" fill="#FFE27A" stroke="${O}" stroke-width="5"/>`)}).join(''):''}`)
 +(f>.25?poof(540+S(HITS.length*9+Math.floor(t*4))*70,775,1-f,.55):'')+arm(2,-1)+arm(3,1)}
// the deck: planks and rails run towards the viewer at the speed of the notes
const deck=(t,lv)=>{const mv=n=>Array.from({length:n},(_,i)=>(t/LEAD_S+i*1.085/n)%1.085).sort((a,b)=>a-b),W0=430;
 const rail=m=>{const h=165;return `<path d="M${xx(m*W0,.1)} ${yy(.1)-h*.1} L${xx(m*W0,2.15)} ${yy(2.15)-h*2.15}" stroke="${O}" stroke-width="30"/><path d="M${xx(m*W0,.1)} ${yy(.1)-h*.1} L${xx(m*W0,2.15)} ${yy(2.15)-h*2.15}" stroke="#D9A45E" stroke-width="16"/>`};
 return `<path d="${quad(-W0,W0,.1,2.2)}" fill="${G(WOOD[lv],1)}" stroke="${O}" stroke-width="12"/>`+[-322,-215,-108,108,215,322].map(u=>`<path d="M${xx(u,.1)} ${yy(.1)} L${xx(u,2.2)} ${yy(2.2)}" stroke="${O}" stroke-width="4" opacity=".35"/>`).join('')
 +mv(9).map(p=>{const s=sc(p);return `<path d="M${xx(-W0,s)} ${yy(s)} H${xx(W0,s)}" stroke="${O}" stroke-width="${7*s}" opacity=".3"/>`}).join('')
 +[-1,1].map(m=>`<path d="${quad(m*LN-172,m*LN+172,.1,1.14)}" fill="${COL[m<0?2:3]}" opacity=".2"/>`).join('')+`<path d="M540 ${yy(.1)} L540 ${yy(1.14)}" stroke="${CREAM}" stroke-width="6" opacity=".45" stroke-dasharray="26 20"/>`
 +mv(6).map((p,i)=>{const s=sc(p);return [-1,1].map(m=>g(xx(m*W0,s),yy(s),s,0,P('M-15 6 L-11 -170 H11 L15 6 Z','#8A5232',9)+E(0,-176,20,16,GOLD,8))).join('')}).join('')+[-1,1].map(rail).join('')};
const tile=(l,p)=>{const m=side(l),s0=sc(p-.05),s1=sc(Math.min(1.1,p+.035)),s=sc(p),u0=m*LN-150,u1=m*LN+150,c=COL[l],h=30*s1;
 return `<path d="M${xx(u0,s1)} ${yy(s1)} L${xx(u1,s1)} ${yy(s1)} l0 ${h} L${xx(u0,s1)} ${yy(s1)+h} Z" fill="${mix(c,'#1B0F2E',.45)}" stroke="${O}" stroke-width="${10*s}" stroke-linejoin="round"/><path d="${quad(u0,u1,s0,s1)}" fill="${G(c)}" stroke="${O}" stroke-width="${10*s}" stroke-linejoin="round"/><path d="${quad(u0+18,u1-18,lerp(s0,s1,.1),lerp(s0,s1,.88))}" fill="none" stroke="#fff" stroke-width="${6*s}" opacity=".75" stroke-linejoin="round"/>`+g(xx(m*LN,s),yy(s),[1.25*s,.8*s],0,footIcon('#fff',l==2))};
const target=(l,t)=>{const m=side(l),h=Math.max(0,1-last(l,t)/.22),n=next(l,t),x=540+m*LN;return `<path d="${quad(m*LN-168,m*LN+168,.9,1.13)}" fill="${h>.05?mix(COL[l],'#FFFFFF',.35+h*.5):'#1B0F2E'}" fill-opacity="${.55+.4*h}" stroke="${O}" stroke-width="22" stroke-linejoin="round"/><path d="${quad(m*LN-168,m*LN+168,.9,1.13)}" fill="none" stroke="${mix(COL[l],'#FFFFFF',.25)}" stroke-width="11" stroke-linejoin="round"/>`};
// a bare foot seen from above, toes on the target; it lifts before the beat and stamps on it
const barefoot=(l,t,done)=>{const m=side(l),v=done?-.6*Math.abs(S(t*7+l)):press(l,t),up=Math.max(0,-v),h=Math.max(0,v),x=540+m*(LN+6),y=1392-up*70-(done?0:0);
 return `<ellipse cx="${x}" cy="1590" rx="${112-up*24}" ry="${190}" fill="#1B0F2E" opacity="${.38-.12*up}"/>`+g(x,y,[m*(1.02+.07*up),(1.02+.07*up)*(1-.05*h)],m*3,P('M-74 60 C-92 10 -40 -8 0 -6 C56 -4 92 20 84 76 C76 150 56 200 58 270 C60 350 -52 350 -58 270 C-60 200 -62 130 -74 60 Z','#F2BE94',11)
  +[[-54,2,33,40],[-8,-16,23,32],[29,-11,20,28],[59,4,18,25],[81,28,15,20]].map(([a,b,r,q])=>E(a,b-h*3,r,q-h*7,'#F2BE94',10)+`<ellipse cx="${a}" cy="${b-q*.42}" rx="${r*.55}" ry="${q*.34}" fill="${COL[l]}" stroke="${O}" stroke-width="5"/>`).join('')
  +`<ellipse cx="6" cy="22" rx="66" ry="14" fill="#F2BE94"/><path d="M-20 90 q26 -14 56 0" stroke="${O}" stroke-width="5" fill="none" opacity=".3"/>`+P('M-74 300 H74 L92 560 H-92 Z','#3E4A7A',11)+P('M-82 290 H82 V334 H-82 Z','#C2412F',9))};
const boom=(l,t)=>{const a=last(l,t);if(a>.36)return'';const k=a/.36,x=540+side(l)*LN;return `<ellipse cx="${x}" cy="${HY}" rx="${lerp(120,270,ez(k))}" ry="${lerp(40,110,ez(k))}" fill="none" stroke="#fff" stroke-width="${16*(1-k)}" opacity="${1-k}"/>`+[0,1,2,3,4,5,6].map(i=>{const q=3.3+i*.45,r=lerp(80,250,ez(k));return g(x+Math.cos(q)*r,HY+S(q)*r*.75,(1-k)*1.05,i*40+a*300,`<path d="M0 -26 L8 -8 L26 0 L8 8 L0 26 L-8 8 L-26 0 L-8 -8 Z" fill="${i%2?'#FFE27A':COL[l]}" stroke="${O}" stroke-width="4"/>`)}).join('')};
const cannon=t=>NOTES.filter(n=>t>=n[0]&&t<n[0]+FLY).map(([a,l])=>{const k=(t-a)/FLY,x0=540+side(l)*LN,x=lerp(x0,540,k),y=lerp(HY-30,700,k)-S(k*Math.PI)*150,r=lerp(46,26,k);return `<circle cx="${x}" cy="${y}" r="${r*1.9}" fill="#FFB52E" opacity=".35"/>`+E(x,y,r,r,'#3A3448',9)+`<circle cx="${x-r*.3}" cy="${y-r*.35}" r="${r*.22}" fill="#fff" opacity=".8"/>`}).join('');
const life=(t,done,label)=>{const k=lifeAt(t),w=716*k,f=flinch(t);return g(540+(f?S(t*80)*7*f:0),150,1,0,`<rect x="-374" y="-42" width="748" height="84" rx="42" fill="${O}"/><rect x="-360" y="-28" width="720" height="56" rx="28" fill="#4A2A3A"/>${w>20?`<rect x="-358" y="-26" width="${w}" height="52" rx="26" fill="${G(k>.5?'#4DAA6B':k>.22?'#F6B93B':'#E0483E',1)}"/>`:''}`+TO(0,13,38,label,CREAM))};
SC.game=(t,T0)=>{let i=LEVELS.findIndex(l=>t<l.b);if(i<0)i=LEVELS.length-1;const L0=LEVELS[i],done=t>=END+FLY,q=t-END-FLY,lv=done?3:L0.bg,intro=t-L0.a;LAMP=null;TINT=0;
 const sceneAt=v=>seas[v](t),since=done?q:intro,open=(done||i>1)&&since<.45,prev=done?2:LEVELS[i-1]?.bg??0;let bg=sceneAt(lv);
 if(open){DEF.iris=`<clipPath id="iris"><circle cx="540" cy="620" r="${1500*ez(since/.45)}"/></clipPath>`;bg=sceneAt(prev)+`<g clip-path="url(#iris)">${bg}</g>`}
 const big=lv==2?30:14,shake=t-END>0&&t-END-FLY<.5?S(t*70)*14*(1-cl((t-END-FLY)/.5)):0,left=Math.round(LEVELS[0].n-Math.floor(beatAt(t)+.001));
 const fly=NOTES.filter(n=>n[0]>t&&n[0]-t<LEAD_S).sort((a,b)=>b[0]-a[0]),pairs=fly.filter(n=>n[1]==2&&fly.some(m=>m[1]==3&&m[0]==n[0]));
 return `<g transform="translate(${shake} 0)">`+bg+swell(t,775,big*.5,TIDE[lv][0],1.6,1)+captain(t,done)+swell(t,850,big,TIDE[lv][1],2.2,0)+(lv==2?tent8(t,40,1,intro/.8)+tent8(t,1040,-1,intro/.8-.2):'')+deck(t,lv)
 +[2,3].map(l=>target(l,t)).join('')+pairs.map(([a])=>{const s=sc(1-(a-t)/LEAD_S);return `<path d="M${xx(-LN,s)} ${yy(s)} H${xx(LN,s)}" stroke="${O}" stroke-width="${40*s}"/><path d="M${xx(-LN,s)} ${yy(s)} H${xx(LN,s)}" stroke="${GOLD}" stroke-width="${22*s}"/>`}).join('')+fly.map(([a,l])=>tile(l,1-(a-t)/LEAD_S)).join('')
 +[2,3].map(l=>barefoot(l,t,done)).join('')+[2,3].map(l=>boom(l,t)).join('')+cannon(t)+(lv==2?rain(t,46,.7):'')+'</g>'
 +life(t,done,done?'DEFEATED':'THE CAPTAIN')
 +(i==0?g(540,980,1,0,TO(0,0,92,'Beat the captain',CREAM)+TO(0,104,92,'with your FEET',GOLD))+pop(t,.2,540-LN-6,1560,58,'LEFT',0,'#fff')+pop(t,.35,540+LN+6,1560,58,'RIGHT',0,'#fff')+(left>0&&left<4?TO(540,1390,210,String(left),'#fff'):'')
  :done?pop(t,END+FLY+.15,540,1010,96,'You beat him!',-3)+pop(t,END+FLY+.9,540,1150,62,'How many did you miss?',0,'#fff')
  :intro<1.5?g(540,980,bk(intro/.25)*(1-ez((intro-1.25)/.25)),-3,TO(0,0,120,L0.name,GOLD)+TO(0,88,60,L0.sub,'#fff')):'')};
// the cover (inside TikTok's 3:4 window, y 240 to 1680)
SC.cover=t=>{LAMP=null;return seas[2](t)+g(0,200,1,0,swell(t,775,15,TIDE[2][0],1.6,1)+captain(t,false,true)+swell(t,850,26,TIDE[2][1],2.2,0)+tent8(t,40,1,1)+tent8(t,1040,-1,1)+deck(t,2)+[2,3].map(l=>target(l,t)).join('')+[[3,.66],[2,.9]].map(([l,p])=>tile(l,p)).join('')+[2,3].map(l=>barefoot(l,t)).join(''))+rain(t,40,.7)+g(540,372,1,-3,TO(0,0,158,'NO HANDS!',GOLD))};
