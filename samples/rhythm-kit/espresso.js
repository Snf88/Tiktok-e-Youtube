// "Espresso": the socks need coffee and the giant explorer is the barista behind the counter.
const steam=(t,x,y,s,p=0)=>[0,1].map(i=>{const k=(t*.5+i*.5+p)%1;return `<path d="M${x+(i?16:-16)*s} ${y-90*k*s} q${18*S(t*2+i)} ${-24*s} 0 ${-48*s} q${-18*S(t*2+i)} ${-24*s} 0 ${-48*s}" stroke="#fff" stroke-width="${13*s}" fill="none" stroke-linecap="round" opacity="${.75*(1-k)}"/>`}).join('');
const cup=(t,x,y,s,c='#FF7A3C',r=0,dish=1)=>g(x,y,s,r,P('M58 -84 C120 -96 120 -14 46 -22',0,30)+`<path d="M58 -84 C120 -96 120 -14 46 -22" stroke="${c}" stroke-width="14" fill="none"/>`+P('M-70 -104 H70 C70 -30 44 0 0 0 C-44 0 -70 -30 -70 -104 Z',c,10)+E(0,-104,70,18,'#5A3422',9)+`<path d="M-26 -106 q26 14 52 0" stroke="#E8C49A" stroke-width="8" fill="none" stroke-linecap="round"/>`+(dish?E(0,4,92,14,'#FFF8EC',8):''));
const bean=(x,y,s,a)=>g(x,y,s,a,E(0,0,26,36,'#7A4428',8)+`<path d="M4 -32 C-16 -10 16 10 -4 32" stroke="${O}" stroke-width="6" fill="none"/>`);
const croissant=(x,y,s,a)=>g(x,y,s,a,P('M-74 26 C-70 -50 70 -50 74 26 C50 0 40 10 26 6 C10 2 -10 2 -26 6 C-40 10 -50 0 -74 26 Z','#E8A050',9)+`<path d="M-42 -14 L-30 6 M-12 -28 L-8 2 M20 -26 L14 2 M48 -8 L32 8" stroke="#A8622A" stroke-width="8" stroke-linecap="round"/>`);
const shelf=(t,y,x0,items)=>items.map((f,i)=>f(x0+i*108,y)).join('')+R(x0-70,y,items.length*108+30,22,'#8A5232',6,9);
const plant=(t,x,y,s)=>g(x,y,s,0,[-50,-22,8,40].map((a,i)=>g(0,-60,1,a+4*S(t+i),P('M0 0 Q-34 -70 0 -140 Q34 -70 0 0 Z',i%2?'#4DAA5B':'#2F8A54',8))).join('')+P('M-44 -70 H44 L34 0 H-34 Z','#E8825A',9));
const sign=(t,x,y,w,txt,c)=>R(x-w/2,y-46,w,92,'#3A2430',20,10)+glow(x,y,w*.7,c,.25+.25*dn(t))+T(x,y+19,58,txt,'Fat',mix(c,'#FFFFFF',.45*dn(t)));
const win_=(x,y,w,h,c1,c2)=>R(x,y,w,h,c1,18,11)+`<rect x="${x+8}" y="${y+h*.55}" width="${w-16}" height="${h*.42}" fill="${c2}"/><path d="M${x+w/2} ${y} V${y+h} M${x} ${y+h*.5} H${x+w}" stroke="${O}" stroke-width="10"/>`;
const wall=(c1,c2,c3)=>sky(c1,c1,c2)+Array.from({length:9},(_,i)=>`<rect x="${-60+i*140}" y="-20" width="70" height="1200" fill="${c3}" opacity=".35"/>`).join('');
const jar=c=>(x,y)=>R(x-30,y-84,60,84,c,14,8)+R(x-34,y-98,68,20,'#8A5232',6,7);const mug=c=>(x,y)=>cup(0,x-6,y-8,.52,c);
const pendant=(t,x,l)=>`<path d="M${x} -20 V${l}" stroke="${O}" stroke-width="8"/>`+glow(x,l+60,170,'#FFE0A0',.35+.2*dn(t))+P(`M${x-60} ${l+56} Q${x-50} ${l-10} ${x} ${l-10} Q${x+50} ${l-10} ${x+60} ${l+56} Z`,'#2FB5A8',9);
const K={pairs:[['mugcat','croi'],['mocha','cinnamon'],['berry','matcha']],wood:['#C08A5A','#A86A48','#6E4A5E','#D0A070'],pants:['#5C8AC8','#2B4A7E'],
 bg:[t=>wall('#FFD9B0','#FFEBCB','#FFC48A')+win_(20,330,230,330,'#A8E0F0','#8CCB7A')+win_(830,330,230,330,'#A8E0F0','#8CCB7A')+shelf(t,810,80,[jar('#7A4428'),mug('#FF7A3C')])+shelf(t,810,900,[mug('#2FB5A8'),jar('#E8C49A')])+pendant(t,140,190)+pendant(t,940,190),
  t=>wall('#7ED0C0','#C8F0DC','#5CB8A8')+sign(t,160,330,270,'COFFEE','#FFE27A')+sign(t,920,330,250,'OPEN','#FF8AB0')+shelf(t,560,80,[mug('#FFE27A'),jar('#C8F0FF')])+shelf(t,560,900,[jar('#FF8AB0'),mug('#FF7A3C')])+shelf(t,800,80,[jar('#7A4428'),mug('#8C7BFF')])+shelf(t,800,900,[mug('#E0403A'),jar('#7A4428')]),
  t=>wall('#4A2A5E','#8A3A6E','#6E3A7A')+[[-20,24],[1100,-24],[160,8],[920,-8]].map(([x,a],i)=>beam(x,-60,-a+9*S(t*1.6+i),['#FF8AB0','#FFE27A','#5CC8FF','#8CE07A'][(i+Math.floor(bt(t)))%4],.3)).join('')+sign(t,160,330,290,'TRIPLE','#FF8AB0')+sign(t,920,330,250,'SHOT','#5CC8FF')+Array.from({length:18},(_,i)=>bean((i*233)%1080,((i*317+t*(200+i%5*40))%1100)-60,.8+.2*(i%3),t*120+i*50)).join(''),
  t=>wall('#FFE08A','#FFF3C4','#FFC94F')+rays(540,560,t*6)+pendant(t,140,190)+pendant(t,940,190)],
 mid:(t,lv,done)=>P('M-60 1010 H1140 V2200 H-60 Z',['#8A5232','#6E4A3A','#4A2E4E','#A86A3C'][lv],10)+Array.from({length:9},(_,i)=>`<rect x="${-20+i*130}" y="1060" width="96" height="900" rx="10" fill="${O}" opacity=".13"/>`).join('')+R(-60,985,1200,46,['#F6E6D0','#FFF3E0','#C8A0C0','#FFF8EC'][lv],10,10)
  +cup(t,120,985,1.05,'#2FB5A8')+steam(t,120,860,1)+cup(t,955,985,1.05,'#FF7A3C')+steam(t,955,860,1,.3)+croissant(268,958,.62,0)
  +buddy(t,108,1262,.78,'mugcat',{c:'#2FB5A8',jump:done,p:.4})+buddy(t,972,1262,.78,'cinnamon',{c:'#FF8AB0',off:1,jump:done,p:1.6}),
 over:(t,lv,done)=>done?confetti(t,40,['#FF7A3C','#2FB5A8','#FFE27A','#FF8AB0']):'',
 boss:{body:'#8A4F28',sleeve:'#FFF3D6',cloth:'#2FB5A8',glow:'#FFD27A',
  chest:()=>P('M-96 20 H100 L128 400 H-122 Z','#2F6E68',10)+P('M-60 20 L-84 -70 L-62 -76 L-34 20 Z M70 20 L92 -72 L72 -80 L44 20 Z','#2F6E68',8)+g(4,120,1.05,0,E(0,0,52,52,'#FFF3D6',8)+bean(0,0,.95,20))+P('M-52 -22 L6 4 L-52 30 Z M64 -22 L6 4 L64 30 Z','#E0403A',8)+E(6,4,15,15,'#E0403A',7),
  hat:()=>P('M-120 -186 C-150 -300 -40 -320 -10 -312 C60 -330 160 -280 132 -186 Q6 -228 -120 -186 Z','#C2502F',11)+P('M-122 -196 Q6 -240 134 -196 L130 -160 Q6 -204 -118 -160 Z','#8A2E1E',9)+E(4,-322,16,14,'#8A2E1E',8)+g(6,-246,.72,0,cup(0,-6,44,.9,'#FFF3D6')),
  prop:(m,t)=>m<0?cup(t,-4,-26,1.35,'#FF7A3C',0,0)+steam(t,-4,-190,1.1):g(0,-20,1,14,P('M-12 30 L-9 -60 H9 L12 30 Z','#5A3422',8)+P('M-62 -112 H62 Q56 -50 0 -50 Q-56 -50 -62 -112 Z','#C4CBD8',9)+E(0,-112,62,16,'#5A3422',8))},
 shot:(x,y,s,a)=>bean(x,y,s*1.3,a),
 life:['THE BARISTA','ALL AWAKE!'],hook:['Wake up','your FEET'],hs:110,win:'Wide awake!',ask:'Which socks are yours?',cover:{bg:0,txt:'WAKE UP, FEET!',size:122}};
