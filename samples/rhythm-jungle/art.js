// "Dance Monkey" in the jungle: the two-lane feet game of samples/rhythm-boss on a wooden bridge, with a troop of monkeys that dance on the
// beat and the explorer as the giant king of the jungle, throwing the steps. Every hit sends a coconut back at him.
// Loaded after samples/rhythm/art.js and samples/rhythm-boss/art.js.
const bt=t=>beatAt(t),dn=t=>Math.pow(1-((bt(t)%1+1)%1),2);                    // dn: 1 on the beat, then falls
WOOD.splice(0,4,'#B87A44','#A8663E','#6A5668','#C08A50');
const LEAF=[['#2F7A44','#4DAA5B','#1F5C3A'],['#5A7A34','#93A63C','#3E5A2C'],['#1F4A52','#2E6A5E','#16343F'],['#2F7A44','#5CBF62','#1F5C3A']];
const bush=(y,n,r,c,sh=0)=>{let d=`M-80 2300 L-80 ${y}`;const w=1240/n;for(let i=0;i<n;i++)d+=` a${w/2} ${r*(1+.35*S(i*2.3+sh))} 0 0 1 ${w} 0`;return P(d+' L1160 2300 Z',c,10)};
const leafy=(x,y,s,r,c)=>g(x,y,s,r,P('M0 0 C40 -90 150 -150 300 -120 C260 -100 250 -96 238 -78 C214 -78 204 -70 196 -52 C172 -54 160 -44 150 -26 C124 -34 108 -20 96 -4 C70 -14 40 -4 0 0 Z',c,8)+`<path d="M8 -6 C70 -70 160 -112 280 -118" stroke="${O}" stroke-width="5" fill="none" opacity=".45"/>`);
const fan=(t,x,y,s,c,m=1)=>g(x,y,[m*s,s],0,[-62,-28,8,42].map((r,i)=>leafy(0,0,1,r+3*S(t*1.3+i),i%2?c:mix(c,'#1B0F2E',.18))).join(''));
const trunk=(x,w,c)=>P(`M${x-w} 1200 C${x-w*.6} 800 ${x-w*.8} 400 ${x-w*.7} -60 H${x+w*.7} C${x+w*.7} 400 ${x+w*.5} 800 ${x+w} 1200 Z`,c,10)+[240,470,700].map((y,i)=>`<path d="M${x-w*.3} ${y} q${w*.3} ${20+i*6} ${w*.5} 0" stroke="${O}" stroke-width="6" fill="none" opacity=".35"/>`).join('');
const vine=(x,l,t,c)=>{const w=16*S(t*1.4+x);return `<path d="M${x} -40 Q${x+30} ${l*.5} ${x+w} ${l}" stroke="${O}" stroke-width="20" fill="none" stroke-linecap="round"/><path d="M${x} -40 Q${x+30} ${l*.5} ${x+w} ${l}" stroke="${c}" stroke-width="10" fill="none" stroke-linecap="round"/>`};
const fire=(t,n)=>Array.from({length:n},(_,i)=>{const x=(i*263)%1080+40*S(t*.7+i),y=260+(i*397)%860+30*S(t*1.1+i*2),o=.4+.6*Math.abs(S(t*2+i*1.7));return `<circle cx="${x}" cy="${y}" r="16" fill="#FFF3A8" opacity="${o*.25}"/><circle cx="${x}" cy="${y}" r="6" fill="#FFF3A8" opacity="${o}"/>`}).join('');
const wild=[
 t=>sky('#5CC0DC','#A8E6C8','#F4F2B0')+rays(860,120,t*3),
 t=>sky('#7A3F7A','#F07A52','#FFD070')+`<circle cx="540" cy="560" r="300" fill="${G('#FFC94F',1)}"/>`,
 t=>NIGHT(t)+`<circle cx="540" cy="520" r="290" fill="${G('#FFF3C4')}" stroke="${O}" stroke-width="9"/><circle cx="380" cy="440" r="34" fill="#D9C68E"/><circle cx="700" cy="600" r="44" fill="#D9C68E"/>`,
 t=>sky('#5CC0DC','#A8E6C8','#F4F2B0')+rays(540,620,t*5)];
const TRUNK=['#8A5A36','#6E4030','#3A3048','#8A5A36'];
const back=(t,v)=>{const [a,b,c]=LEAF[v];return wild[v](t)+bush(760,7,120,mix(c,v==2?'#3A4A9A':'#CFE8B0',.28),1)+trunk(60,74,TRUNK[v])+trunk(1020,74,TRUNK[v])+bush(860,6,110,c,3)
 +vine(236,270,t,b)+vine(850,230,t+2,b)+fan(t,-30,250,1.25,a)+fan(t+1,1110,250,1.25,a,-1)+fan(t+2,-40,40,1.5,b)+fan(t+3,1120,40,1.5,b,-1)};
const front=(t,v)=>{const [a,b,c]=LEAF[v];return bush(985,8,64,a,2)+bush(1130,7,60,mix(a,c,.5),5)+fan(t+.5,-20,1300,1.1,b)+fan(t+1.5,1100,1300,1.1,b,-1)};
const banana=(x,y,s,r)=>g(x,y,s,r,P('M-44 -20 C-30 30 30 34 50 -14 L58 -22 L50 -32 L40 -24 C20 2 -16 0 -34 -28 Z','#FFD23F',8));
const coconut=(x,y,r,a)=>g(x,y,r/30,a,E(0,0,30,30,'#7A4A2E',9)+`<circle cx="-9" cy="-8" r="4.5" fill="${O}"/><circle cx="8" cy="-10" r="4.5" fill="${O}"/><circle cx="0" cy="5" r="4.5" fill="${O}"/>`);
const limb=(d,c,w=30)=>`<path d="${d}" stroke="${O}" stroke-width="${w+15}" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" stroke="${c}" stroke-width="${w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
const mhead=(t,o)=>{const c=o.c||'#9A5C34',f='#F6CFA0',b=blink(t,o.p||0),q=o.wow;return E(-74,-6,28,30,c,9)+E(-74,-6,14,16,f,0)+E(74,-6,28,30,c,9)+E(74,-6,14,16,f,0)
 +P('M0 -84 C-60 -84 -82 -40 -76 6 C-70 60 -30 76 0 76 C30 76 70 60 76 6 C82 -40 60 -84 0 -84 Z',c,10)+P('M-12 -86 Q-6 -116 14 -112 Q6 -100 14 -86',c,8)
 +`<path d="M0 -36 C-20 -62 -62 -48 -56 -8 C-54 8 -60 20 -54 36 C-44 66 44 66 54 36 C60 20 54 8 56 -8 C62 -48 20 -62 0 -36 Z" fill="${f}"/>`
 +(b?`<ellipse cx="-26" cy="-10" rx="13" ry="17" fill="${O}"/><ellipse cx="26" cy="-10" rx="13" ry="17" fill="${O}"/><circle cx="-22" cy="-16" r="5" fill="#fff"/><circle cx="30" cy="-16" r="5" fill="#fff"/>`:`<path d="M-38 -8 q12 10 24 0 M14 -8 q12 10 24 0" stroke="${O}" stroke-width="7" fill="none" stroke-linecap="round"/>`)
 +`<path d="M-6 10 h12" stroke="${O}" stroke-width="7" stroke-linecap="round"/>`+(q?E(0,38,17,15,'#A8322E',7):P('M-28 24 Q0 34 28 24 Q22 54 0 54 Q-22 54 -28 24 Z','#A8322E',7))
 +(o.hat=='phones'?`<path d="M-78 -20 C-84 -124 84 -124 78 -20" stroke="${O}" stroke-width="24" fill="none"/><path d="M-78 -20 C-84 -124 84 -124 78 -20" stroke="#E0483E" stroke-width="11" fill="none"/>`+R(-98,-36,34,60,'#E0483E',14)+R(64,-36,34,60,'#E0483E',14):'')
 +(o.hat=='shades'?P('M-52 -28 H52 L46 6 Q26 14 10 -6 H-10 Q-26 14 -46 6 Z','#2B2438',7)+`<path d="M-38 -18 l14 14 M20 -18 l14 14" stroke="#fff" stroke-width="5" opacity=".7"/>`:'')
 +(o.hat=='flower'?[0,72,144,216,288].map(a=>g(46,-70,1,a,E(0,-16,11,15,'#FF8AB0',6))).join('')+E(46,-70,9,9,'#FFE27A',5):'')};
// a monkey that dances: arms swap on every beat, knees bend on it
function monkey(t,x,y,s,o={}){const c=o.c||'#9A5C34',B=bt(t)+(o.off||0),i=Math.floor(B),k=ez(Math.min(1,(B-i)*2.6)),w=lerp(i%2?1:-1,i%2?-1:1,k),d=dn(t),j=o.jump?-120*Math.abs(S(B*Math.PI)):0,sq=.07*d;
 const up=m=>o.jump?1:(1+m*w)/2,arm=m=>{const u=up(m),hx=m*lerp(96,104,u),hy=lerp(-96,-292,u);return limb(`M${m*44} -160 Q${m*112} ${lerp(-150,-190,u)} ${hx} ${hy}`,c,24)+E(hx,hy,18,18,'#F6CFA0',8)+(o.hold=='maraca'?g(hx,hy,1,m*20+w*18,limb('M0 0 V-34','#7A4A2E',9)+E(0,-58,24,28,m<0?'#E0483E':'#4DAA6B',8)):o.hold=='banana'&&m>0?banana(hx,hy-26,.95,-30+w*20):'')};
 return shadow(x,y+4,86*s,15*s,.3)+g(x,y+j*s,[s*(1+sq),s*(1-sq)],0,limb(`M34 -60 C130 -40 170 -120 130 -170 C104 -200 72 -168 98 -146`,c,13)
 +limb(`M-28 -60 Q${-62-14*d} -34 -46 -8`,c,28)+limb(`M28 -60 Q${62+14*d} -34 46 -8`,c,28)+E(-54,-4,30,15,'#F6CFA0',8)+E(54,-4,30,15,'#F6CFA0',8)
 +g(7*w,0,1,3.5*w,P('M0 -196 C-52 -196 -66 -120 -58 -74 C-50 -36 50 -36 58 -74 C66 -120 52 -196 0 -196 Z',c,10)+`<ellipse cx="0" cy="-98" rx="36" ry="46" fill="#F6CFA0"/>`+(o.hold=='drum'?'':arm(-1)+arm(1))+g(0,-238,1,7*w,mhead(t,o)))
 +(o.hold=='drum'?[-1,1].map(m=>{const h=m<0?Math.max(0,-w):Math.max(0,w),hy=lerp(-176,-104,h);return P(m<0?'M-86 -92 L-72 6 H-16 L-4 -92 Z':'M4 -92 L16 6 H72 L86 -92 Z',m<0?'#E0483E':'#F6B93B',9)+E(m*45,-92,41,15,'#FFF3D6',8)+limb(`M${m*46} -160 Q${m*104} -150 ${m*56} ${hy}`,c,24)+E(m*56,hy,18,16,'#F6CFA0',8)}).join(''):''))}
// hanging by the tail from a vine, clapping on the beat
const hanger=(t,x,y,s,o={})=>{const c=o.c||'#9A5C34',a=15*S((bt(t)+(o.off||0))*Math.PI/2),d=dn(t);return `<g transform="translate(${x} -30) rotate(${a*.6})">`+limb(`M0 -20 V${y}`,'#4D8A4B',9)+g(0,y,s,a*.5,limb('M0 -30 C-44 -20 -40 30 0 20 C30 10 14 60 0 90',c,14)+limb('M-22 120 Q-60 80 -40 50',c,26)+limb('M22 120 Q60 80 40 50',c,26)+P('M0 90 C52 90 62 160 56 206 C50 240 -50 240 -56 206 C-62 160 -52 90 0 90 Z',c,10)+`<ellipse cx="0" cy="166" rx="34" ry="42" fill="#F6CFA0"/>`
 +[-1,1].map(m=>{const hx=m*lerp(74,12,d),hy=lerp(372,400,d);return limb(`M${m*42} 206 Q${m*112} 290 ${hx} ${hy}`,c,24)+E(hx,hy,18,18,'#F6CFA0',8)}).join('')+g(0,276,1,0,mhead(t,o)))+'</g>'};
const troop=(t,lv,done)=>{const j=done?1:0;return monkey(t,300,1010,.62,{c:'#B8743C',off:1,hold:'maraca',jump:j,p:.4})+monkey(t,780,1010,.62,{c:'#7E4C3A',hold:'banana',jump:j,p:1.1})
 +monkey(t,128,1165,.95,{c:'#9A5C34',hold:j?'':'drum',hat:lv==2?'phones':'',jump:j,p:.8})+monkey(t,952,1165,.95,{c:'#A8673A',off:1,hat:lv==1?'flower':'shades',jump:j,p:1.9})};
const CROWN='M-150 -190 L-176 -330 L-96 -262 L-50 -372 L6 -276 L62 -372 L108 -262 L188 -330 L164 -190 Q6 -150 -150 -190 Z';
function king(t,done,cover){const f=done||cover?0:flinch(t),q=done?t-END-FLY:0,B4=bt(t),d=dn(t),X=540+(f?S(t*90)*14*f:8*S(B4*Math.PI/2)),Y=700+(done?26*d:12*d),s=1.36;
 const arm=(l,m)=>{const v=done?-1:toss(l,t),up=Math.max(0,-v),dw=Math.max(0,v),hx=lerp(lerp(540+m*318,540+m*346,up),540+m*150,dw)+(done?m*20*S(B4*Math.PI):0),hy=lerp(lerp(740,540,up),825,dw)+(done?40*d:0),p=`M${X+m*114} ${Y-20} Q${X+m*lerp(320,240,dw)} ${Y+lerp(90,-10,up)} ${hx} ${hy+26}`;
  return limb(p,CLOAK[1],66)+(m<0?g(hx,hy,[1.35,1.35],-10,limb('M0 60 V-64','#7A4A2E',15)+flame(t,0,-64,.42)+E(0,14,30,24,'#6E5A3C',8)):g(hx,hy,[1.5,1.5],8,banana(6,-52,1.15,-40)+g(0,0,1.16,0,handIcon(O))+handIcon('#FFF3D6')))};
 const eyes=[-32,42].map((e,i)=>done?`<path d="M${e-24} -112 Q${e} -152 ${e+24} -112" stroke="${GOLD}" stroke-width="13" fill="none" stroke-linecap="round"/>`
  :`<ellipse cx="${e}" cy="-122" rx="40" ry="44" fill="#FF9A3C" opacity=".22"/><ellipse cx="${e}" cy="-122" rx="25" ry="${f>.2?10:29}" fill="${GOLD}"/><ellipse cx="${e}" cy="-114" rx="9" ry="${f>.2?6:13}" fill="#7A1E14"/><path d="M${e-40} ${i?-120:-164} L${e+40} ${i?-164:-120} L${e+40} -184 L${e-40} -184 Z" fill="#1A0E16"/>`).join('');
 return glow(540,560,500,f>.3?'#FFFFFF':'#FF9A3C',.22+.3*f)+g(X,Y,[s*(1+.05*f+.02*d),s*(1-.05*f-.03*d)],(done?5:3)*S(B4*Math.PI/2),`${P('M-150 186 C-128 80 -112 30 -112 -50 C-122 -220 -40 -262 6 -258 C98 -252 122 -170 118 -70 C124 20 146 90 166 186 L160 400 L-150 400 Z',CLOAK[0],10)}
 ${[-96,-60,-22,18,56,94].map((x,i)=>g(x,6+[0,18,28,28,18,0][i],.42,150+i*12-30,leafy(-10,0,1,60,i%2?'#4DAA5B':'#2F7A44'))).join('')}
 ${P('M4 -222 C-70 -214 -84 -150 -74 -96 C-62 -34 74 -30 86 -100 C94 -170 70 -226 4 -222 Z','#1A0E16',9)}${eyes}
 <path d="${done?'M-26 -84 Q6 -44 40 -84':f>.2?'M-20 -62 Q8 -82 36 -62':'M-28 -78 L-12 -64 L4 -74 L20 -64 L40 -78'}" stroke="${GOLD}" stroke-width="8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>
 ${g(0,-10*f-8*d,1,0,P(CROWN,'#F6B93B',11)+[[-98,-236,'#E0483E'],[6,-232,'#4DAA6B'],[110,-236,'#3C9AE0']].map(([a,b,c])=>E(a,b,19,21,c,7)).join('')+[[-176,-330],[-50,-372],[62,-372],[188,-330]].map(([a,b])=>E(a,b,16,16,'#FFE27A',7)).join(''))}`)
 +(f>.25?poof(540+S(HITS.length*9+Math.floor(t*4))*70,775,1-f,.55):'')+arm(2,-1)+arm(3,1)}
const nuts=t=>NOTES.filter(n=>t>=n[0]&&t<n[0]+FLY).map(([a,l])=>{const k=(t-a)/FLY,x0=540+side(l)*LN;return coconut(lerp(x0,540,k),lerp(HY-30,700,k)-S(k*Math.PI)*150,lerp(48,28,k),t*900)}).join('');
const party=t=>Array.from({length:16},(_,i)=>{const y=((i*337+t*(260+i%4*60))%2300)-150;return banana((i*211)%1080+30*S(t*2+i),y,.8,t*120+i*50)}).join('');
SC.game=(t,T0)=>{let i=LEVELS.findIndex(l=>t<l.b);if(i<0)i=LEVELS.length-1;const L0=LEVELS[i],done=t>=END+FLY,q=t-END-FLY,lv=done?3:L0.bg,intro=t-L0.a;LAMP=null;TINT=0;
 const since=done?q:intro,open=(done||i>1)&&since<.45,prev=done?2:LEVELS[i-1]?.bg??0;let bg=back(t,lv);
 if(open){DEF.iris=`<clipPath id="iris"><circle cx="540" cy="620" r="${1500*ez(since/.45)}"/></clipPath>`;bg=back(t,prev)+`<g clip-path="url(#iris)">${bg}</g>`}
 const left=Math.round(LEVELS[0].n-Math.floor(bt(t)+.001)),fly=NOTES.filter(n=>n[0]>t&&n[0]-t<LEAD_S).sort((a,b)=>b[0]-a[0]),pairs=fly.filter(n=>n[1]==2&&fly.some(m=>m[1]==3&&m[0]==n[0]));
 return bg+king(t,done)+hanger(t,112,270,.72,{c:'#7E4C3A',p:.3})+hanger(t,968,270,.72,{c:'#B8743C',off:1,p:1.4})+front(t,lv)+troop(t,lv,done)+(lv==2?fire(t,22):'')+deck(t,lv)
 +[2,3].map(l=>target(l,t)).join('')+pairs.map(([a])=>{const s=sc(1-(a-t)/LEAD_S);return `<path d="M${xx(-LN,s)} ${yy(s)} H${xx(LN,s)}" stroke="${O}" stroke-width="${40*s}"/><path d="M${xx(-LN,s)} ${yy(s)} H${xx(LN,s)}" stroke="${GOLD}" stroke-width="${22*s}"/>`}).join('')+fly.map(([a,l])=>tile(l,1-(a-t)/LEAD_S)).join('')
 +[2,3].map(l=>barefoot(l,t,done)).join('')+[2,3].map(l=>boom(l,t)).join('')+nuts(t)+(done?party(t):'')
 +life(t,done,done?'YOU WIN!':'JUNGLE KING')
 +(i==0?g(540,980,1,0,TO(0,0,92,'Out-dance the king',CREAM)+TO(0,104,92,'with your FEET',GOLD))+pop(t,.2,540-LN-6,1560,58,'LEFT',0,'#fff')+pop(t,.35,540+LN+6,1560,58,'RIGHT',0,'#fff')+(left>0&&left<4?TO(540,1390,210,String(left),'#fff'):'')
  :done?pop(t,END+FLY+.15,540,1010,96,'Monkey approved!',-3)+pop(t,END+FLY+.9,540,1150,62,'How many did you miss?',0,'#fff')
  :intro<1.5?g(540,980,bk(intro/.25)*(1-ez((intro-1.25)/.25)),-3,TO(0,0,120,L0.name,GOLD)+TO(0,88,60,L0.sub,'#fff')):'')};
// the cover (inside TikTok's 3:4 window, y 240 to 1680)
SC.cover=t=>{LAMP=null;return back(t,1)+g(0,200,1,0,king(t,false,true)+front(t,1)+troop(t,1,0)+deck(t,1)+[2,3].map(l=>target(l,t)).join('')+[[3,.66],[2,.9]].map(([l,p])=>tile(l,p)).join('')+[2,3].map(l=>barefoot(l,t)).join(''))+g(540,352,1,-3,TO(0,0,146,'FEET ONLY!',GOLD))};
