// The washtub goose race of Omaha, July 1869. Sources: "A Goose Race", quoted from the Omaha Republican in the Pittsburgh Gazette, 27 July 1869
// (archive.org per_pittsburgh-weekly-gazette-895_pittsburgh-weekly-gazette_1869-07-27) and in the Flag of Our Union, 28 Aug 1869
// (sim_flag-of-our-union_1869-08-28_24_35). Both copy one Omaha report. clip.png is the real column of the Gazette, first page.
const HART={coat:'#A8453A',hat:'bowler',hatc:'#4A2E2A',stache:1,hair:'#3A2027'},SUL={coat:'#4D8A5B',hat:'cap',hatc:'#7A4A2E',hair:'#C98E3A',beard:1};
// goose swimming right, waterline at (0, 0), about 230 wide; o: mood 'ok' | 'angry' | 'shock', flap, p, eye (black eye), dive 0..1
const goose=(t,o={})=>{const p=o.p||0,b=5*S(t*7+p),m=o.mood||'ok',n=6*S(t*7+p+1),f=o.flap?S(t*22+p):0,op=m!='ok'||S(t*5+p)>.5;
 return g(0,b,1,(o.dive||0)*52,P('M-118 -52 L-150 -84 L-92 -78 C-40 -112 50 -96 78 -46 C84 -6 40 16 -20 16 C-80 16 -112 -10 -118 -52 Z','#FBF6EA',8)
 +P(`M36 -44 C76 -70 ${50+n} -120 ${64+n} -170 C${72+n} -206 ${122+n} -206 ${124+n} -168 C${122+n} -120 112 -70 82 -24 Z`,'#FBF6EA',8)+E(98+n,-182,38,33,'#FBF6EA',8)+`<path d="M44 -40 C70 -70 ${66+n} -110 ${72+n} -150 L${88+n} -150 C${92+n} -100 90 -70 74 -30 Z" fill="#FBF6EA"/>`
 +P(`M${128+n} -196 Q${166+n} -196 ${182+n} -176 L${128+n} -170 Z`,'#F39A3A',7)+(op?P(`M${128+n} -170 L${172+n} -156 Q${150+n} -148 ${126+n} -158 Z`,'#C9762F',6):'')
 +eye(104+n,-192,15,{open:blink(t,p),lx:.6,p:m=='shock'?.3:.55,lid:m=='angry'?-.9:0,c:'#E4DCCB'})+(o.eye?`<circle cx="${104+n}" cy="-192" r="27" fill="none" stroke="#7A4A86" stroke-width="11" opacity=".85"/>`:'')
 +(o.flap?P(`M-66 -58 C-60 ${-130-70*f} -110 ${-170-110*f} -150 ${-150-130*f} C-140 -90 -100 -40 -10 -36 Z`,'#E9E0CE',8):P('M-78 -56 C-30 -84 30 -72 44 -40 C10 -8 -60 -8 -100 -44 Z','#E9E0CE',7)))};
const tub=(c='#B87842')=>P('M-152 -150 L-128 4 Q0 26 128 4 L152 -150 Q0 -124 -152 -150 Z',c,11)+[-90,-30,30,90].map(q=>`<path d="M${q} -134 L${q*.86} 12" stroke="${O}" stroke-width="5" opacity=".4"/>`).join('')+`<path d="M-144 -104 Q0 -78 144 -104 M-134 -34 Q0 -8 134 -34" stroke="${O}" stroke-width="24" fill="none"/><path d="M-144 -104 Q0 -78 144 -104 M-134 -34 Q0 -8 134 -34" stroke="#9AA6B4" stroke-width="12" fill="none"/>`;
const ripple=(t,x,y,s)=>`<path d="M${x-190*s} ${y+6} q${40*s} ${-16+6*S(t*5)} ${80*s} 0 t${80*s} 0 t${80*s} 0 t${80*s} 0 t${60*s} 0" stroke="#E4F6FB" stroke-width="${10*s+3}" fill="none" stroke-linecap="round" opacity=".85"/>`;
const inTub=(t,x,y,s,who,o={})=>{DEF.ct='<clipPath id="ct"><rect x="-700" y="-1200" width="1400" height="1100"/></clipPath>';return g(x,y+5*S(t*4+(o.p||0)),s,(o.r||0)+3*S(t*3+(o.p||0)),E(0,-146,150,24,'#5B341F',9)+`<g clip-path="url(#ct)">${who}</g>`+tub(o.c))};
const whip=t=>P(`M0 0 L70 -130`,0,17)+`<path d="M0 0 L70 -130" stroke="#8A5232" stroke-width="8"/><path d="M70 -130 Q${170+40*S(t*9)} ${-250+30*S(t*9)} ${250+30*S(t*9)} ${-110+70*S(t*9)}" stroke="${O}" stroke-width="7" fill="none"/>`;
// tub, driver, reins and six pairs of geese; (x, y) = tub on the water, gap = goose spacing, f(i, far) = options of one goose
const team=(t,x,y,s,who,o={})=>{const gs=(o.gs||.62)*s,gap=(o.gap||150)*s,x0=x+(o.x0||250)*s,row=(far)=>[5,4,3,2,1,0].map(i=>g(x0+i*gap+(far?44*s:0),y-(far?62*s:0)+(o.wob||0)*S(t*6+i),gs,0,goose(t,{p:i*1.3+(far?2:0),...(o.f?o.f(i,far):{})}))).join('');
 const rein=q=>`<path d="M${x+60*s} ${y-250*s} Q${x0} ${y-(q?150:70)*s} ${x0+5.2*gap+(q?44*s:0)} ${y-(q?120:58)*s}" stroke="${O}" stroke-width="7" fill="none"/>`;
 return row(1)+rein(1)+inTub(t,x,y,s,person(t,0,10,.95,{noShadow:1,r:[120,-330+26*S(t*9)],l:[60,-230],held:o.nowhip?'':whip(t),mood:'angry',lx:.8,...who}),o)+ripple(t,x,y+8*s,s)+row(0)+rein(0)+[0,2,4].map(i=>ripple(t+i,x0+i*gap+60*s,y+14*s,.8*s)).join('')};
const pond=(t,y,o={})=>{const v=o.v||0;return DAY()+cloud(((240-v*.1)%1500+1500)%1500-180,330,.9)+cloud(((900-v*.1)%1500+1500)%1500-180,520,.6)+hill(y-150,30,'#9CCB70',v*.2+90)+[0,1,2].map(k=>house(((k*520-v*.3+140)%1560+1560)%1560-200,y-70,.52,{r:k%2?'#4F6E9A':'#C2512F'})).join('')+
 `<rect x="-300" y="${y-86}" width="1700" height="120" fill="${G('#7DB65A',1)}" stroke="${O}" stroke-width="8"/>`+(o.nocrowd?'':crowd(t,20,1060,y+4,.46,11,i=>({mood:'happy',jump:16,r:[112,-370+30*S(t*8+i)],noShadow:1,...(o.cf?o.cf(i):{})})))+
 `<rect x="-300" y="${y+12}" width="1700" height="1500" fill="${G('#3F8FB8',1)}" stroke="${O}" stroke-width="9"/>`+Array.from({length:26},(_,i)=>{const x=(((i*173-v*(.6+i/40))%1500)+1500)%1500-200,yy=y+50+i*38;return `<path d="M${x} ${yy} q30 -16 60 0 t60 0" stroke="#CFEFF8" stroke-width="7" fill="none" opacity=".55" stroke-linecap="round"/>`}).join('')};
const reeds=(t,x,y,s,n=9)=>Array.from({length:n},(_,i)=>{const q=(i-n/2)*42,h=230+(i*67)%130,b=12*S(t*2+i);return g(x,y,s,0,P(`M${q-10} 0 Q${q} ${-h/2} ${q+b} ${-h} Q${q+14} ${-h/2} ${q+14} 0 Z`,i%2?'#4D8A3A':'#6FAF52',7)+(i%3==0?P(`M${q+b-12} ${-h+6} V${-h-70} Q${q+b} ${-h-90} ${q+b+12} ${-h-70} V${-h+6} Z`,'#7A4A2E',7):''))}).join('');
const nut=(x,y,s,r=0)=>g(x,y,s,r,P('M-46 0 C-50 -34 -14 -36 0 -20 C16 -38 54 -32 50 2 C52 34 14 36 0 20 C-14 36 -48 32 -46 0 Z','#F6B93B',8)+`<path d="M-30 -10 l14 16 M-34 10 l10 -8 M18 -12 l16 18 M16 10 l12 -14" stroke="${O}" stroke-width="4" opacity=".5"/><path d="M-34 -14 Q-24 -24 -12 -20" stroke="#fff" stroke-width="7" fill="none" stroke-linecap="round"/>`);
const exTub=(t,x,y,s,o={})=>inTub(t,x,y,s,g(0,-215,1,0,explorer(t,0,0,.95,o)),{p:2,c:'#8DA0B5'})+ripple(t,x,y+8*s,s);
// the lantern position comes from inside the tub's own group: put it back on the page
const lampAt=(x,y,s)=>{LAMP=[x+160*s,y-320*s,s]};
const EX=(t,x,y,s,o)=>{const r=exTub(t,x,y,s,o);lampAt(x,y,s);return r};
const splash=(x,y,k,s=1,c='#DDF3FA')=>k<=0||k>=1?'':Array.from({length:12},(_,i)=>{const a=-3.0+i*.26,r=340*k*s*(1+(i%3)*.25);return `<circle cx="${x+Math.cos(a)*r}" cy="${y+S(a)*r+420*k*k*s}" r="${(26-i%4*4)*s*(1-k*.5)}" fill="${c}" stroke="${O}" stroke-width="6"/>`}).join('');

SC.race=(t,D)=>{const v=t*420;let s=pond(t,700,{v});
 s+=team(t,175+22*S(t*2.2),1010,.86,SUL,{gap:128,p:1,c:'#C98E55',wob:5});
 s+=team(t+.6,150-24*S(t*2.2),1330,1.0,HART,{gap:122,wob:6});
 return s+splash(120,1330,(t*1.5)%1,.5)+splash(130,1010,(t*1.5+.5)%1,.45)+EX(t,890,1700,.95,{wide:1,ly:-.8,lx:-.4})};
SC.peanut=(t,D)=>{const k=bk(pr(t,.05,.4));TINT=.3;return cam(1+.03*t,540,760,[[.3,sky('#5A2F78','#C2543A','#FFC46A')+rays(560,760,t*4)],[1,hill(1240,18,'#6B4A3A')]])+g(560,1240,1,0,P('M-190 180 L-150 -60 H150 L190 180 Z','#7A2F3A',11)+P('M-180 -60 H180 V-100 H-180 Z','#C2412F',10))+nut(560,870+14*S(t*3),4.6*k,-14+6*S(t*2))+[0,1,2,3,4,5].map(i=>{const q=(t*.9+i/6)%1,a=i*2.1;return g(560+Math.cos(a)*300,860+S(a)*220,S(q*3.14)*1.2,q*90,P('M0 -40 L9 -9 L40 0 L9 9 L0 40 L-9 9 L-40 0 L-9 -9 Z','#FFF6D0',6))}).join('')
 +explorer(t,190,1280,.85,{wide:1,lx:.9,ly:-.7,up:40})+g(935,1395,.95,0,g(0,0,[-1,1],0,goose(t,{mood:'angry'})))+pop(t,at('ouro',0,1.6),540,540,88,'AMENDOIM DE OURO',-3)};
// the real page (clip.png)
SC.page=(t,D)=>{let s=cam(lerp(1.12,1,ez(t/1.3)),540,760,[[.5,library()],[1,clip(330,.86,mark(342,689,684,pr(t,0.4,0.4+.35))+mark(11,740,999,pr(t,0.7,0.7+.35))+mark(11,790,702,pr(t,1,1+.35)))]])+T(690,1168,46,L('Pittsburgh Gazette, front page','Pittsburgh Gazette, primeira página'),'FellI',CREAM)+explorer(t,lerp(-180,230,ez(t)),1330,.8,{walk:t<1,ly:-.6,lx:.5,up:lerp(0,50,ez((t-.8)/.4))});TINT=.55;return s+pop(t,at('1869',0,1.6),760,1300,170,'1869',-5)};
SC.crowd=(t,D)=>{const w=at(L('two','duas'),0,1.4);let s=DAY()+rays(540,620,t)+cloud(220+t*14,330,.9)+cloud(880+t*10,480,.6)+hill(900,30,'#9CCB70')+house(180,1000,.75)+house(880,990,.68,{r:'#4F6E9A'})+house(520,980,.6,{r:'#7A4A86'});
 s+=`<rect x="-300" y="980" width="1700" height="1300" fill="${G('#7DB65A',1)}" stroke="${O}" stroke-width="8"/>`+bunting(400,t);
 [[1060,.56,11],[1190,.7,9],[1350,.86,7]].forEach(([y,k,n],r)=>s+=crowd(t+r,10,1070,y,k,n,i=>({seed:r,mood:'happy',jump:26,r:[116,-370+30*S(t*8+i+r)]})));
 s+=`<rect x="-300" y="1400" width="1700" height="900" fill="${G('#3F8FB8',1)}" stroke="${O}" stroke-width="9"/>`+[0,1,2,3,4,5].map(i=>ripple(t+i,100+i*190,1600+(i%3)*90,.6)).join('');
 return s+EX(t,880,1700,.9,{dir:-1,lx:.5,ly:-.6,wide:t>w})+(t<w?pop(t,at('omaha',0,.2),540,650,170,'OMAHA',-3):pop(t,w,540,660,L(170,190),L('2,000','2 MIL'),-3))};
// what each man had: tub, whip, six pairs of geese, and the prize
SC.start=(t,D)=>{const a=at(L('tub','tina'),0,1.4),b=at(L('whip','chicote'),0,1),c=at(L('geese','gansos'),0,2.2),d=at('peanut',0,99);let s=pond(t,760,{});
 s+=team(t,180,1270,1.12,{...HART,mood:'ok'},{gap:112,x0:240,gs:.6});
 for(let i=0;i<6;i++)if(t>c-.3+i*.09)s+=g(440+i*108,1040-20*S(cl((t-c+.3-i*.09)*4)*3.14),bk(pr(t,c-.3+i*.09,c-.05+i*.09)),0,TO(0,0,84,String(2*(i+1))));
 s+=pop(t,b,300,480,80,L('1 WHIP','1 CHICOTE'),-5);s+=pop(t,a,790,470,80,L('1 WASHTUB','1 TINA'),4)+pop(t,c+.35,560,650,120,L('12 GEESE','12 GANSOS'),-2);
 if(t>d-.7){const k=bk(pr(t,d-.7,d-.35));s+=`<rect x="-10" y="-10" width="1100" height="1940" fill="#1B0F2E" opacity="${.55*cl(k)}"/>`+g(560,800,k,0,rays(0,0,t*5).replace('opacity=".32"','opacity=".5"'))+nut(560,800,4.4*k,-12+6*S(t*3))+pop(t,d-.1,560,1090,120,'GOLDEN PEANUT',-3)}
 return s+EX(t,890,1700,.95,{lx:-.3,ly:-.7,dir:-1,wide:t>d-.6})};
// Sully's geese bolt for the weeds; Hart takes the lead
SC.weeds=(t,D)=>{const w=at(L('weeds','mato'),0,2.4)-.7,k=ez(pr(t,w,w+1.3)),lead=at('vantagem',0,99);let s=pond(t,700,{v:t*160});
 s+=reeds(t,900,990,1.0,10);s+=g(0,0,1,0,team(t,lerp(110,420,k),lerp(1060,1000,k),.8,{...SUL,mood:k>.2?'shock':'angry',r:[130,-390+20*S(t*13)],l:k>.2?[-130,-390+20*S(t*13)]:[60,-230]},{gap:118,p:1,c:'#C98E55',r:-8*k,f:i=>({flap:k>.1,mood:k>.1?'angry':'ok'})}));s+=reeds(t+1,930,1080,1.15,11);
 s+=team(t,lerp(60,220,ez(t/D)),1370,1,{...HART,mood:'happy'},{gap:122});
 return s+EX(t,900,1720,.9,{dir:-1,wide:t>w,lx:.2,ly:-.9})+(t<lead?pop(t,w+.6,620,560,L(130,150),L('WRONG WAY!','PRO MATO!'),-5,CREAM):pop(t,lead-1.2,540,560,96,'3 CORPOS E MEIO!',-3))};
// close-up: the diving goose kicks the one behind it in the eye
SC.kick=(t,D)=>{const d=at(L('dive','mergulhar'),0,2.4)-.25,k=at(L('kicked','chute'),0,3.2)+.1,q=ez(pr(t,d,k-.1)),hit=t>k;let s=cam(1+.02*t,540,1000,[[1,pond(t,640,{v:t*120})]]);
 s+=[0,1].map(i=>g(250+i*560,900+12*S(t*5+i),1.15,0,goose(t,{p:i*2,mood:hit?'shock':'ok',flap:hit}))).join('');
 s+=g(330-(hit?60*S(pr(t,k,k+.5)*3.14):0),1290,2.0,hit?-10*Math.abs(S(pr(t,k,k+.6)*3.14)):0,goose(t,{mood:hit?'angry':'ok',eye:hit,flap:hit}));
 s+=g(735,1270+40*q,1.9,0,goose(t,{dive:q*1.15,p:1}));
 const L1=lerp(0,1,pr(t,k-.18,k));if(q>.3)s+=P(`M680 1230 Q${lerp(640,600,L1)} ${lerp(1160,1040,L1)} ${lerp(640,560,L1)} ${lerp(1120,930,L1)}`,0,36)+`<path d="M680 1230 Q${lerp(640,600,L1)} ${lerp(1160,1040,L1)} ${lerp(640,560,L1)} ${lerp(1120,930,L1)}" stroke="#F39A3A" stroke-width="20" fill="none" stroke-linecap="round"/>`+g(lerp(640,560,L1),lerp(1120,930,L1),1.5,-20,P('M10 0 L-44 -34 L-34 -4 L-56 18 L-20 22 L-8 46 Z','#F39A3A',7));
 if(hit)s+=g(520,900,bk(pr(t,k,k+.15))*(1-.0*t),t*20,P('M0 -130 L30 -44 L118 -66 L56 0 L118 66 L30 44 L0 130 L-30 44 L-118 66 L-56 0 L-118 -66 L-30 -44 Z','#FFE08A',10),cl(1.6-(t-k)*1.4));
 return s+splash(735,1330,pr(t,d+.2,d+1),.8)+EX(t,190,1720,.85,{wide:hit,ly:-.8,lx:.4})+pop(t,k,560,560,170,L('HONK!','QUÁÁÁ!'),-6,'#FF7B6B')};
// the whole team loses its nerve
SC.panic=(t,D)=>{let s=pond(t,700,{cf:i=>({mood:i%2?'shock':'happy'})});s+=inTub(t,190,1200,1.25,person(t,0,10,.95,{...SUL,noShadow:1,mood:'shock',r:[130,-390+20*S(t*14)],l:[-130,-390+20*S(t*14+2)]}),{c:'#C98E55',r:7*S(t*6)})+ripple(t,190,1210,1.25);
 for(let i=0;i<12;i++){const a=i*2.4+t*.5,r=60+i*19;s+=g(715+Math.cos(a)*r*1.05,1080+S(a)*r*.95+20*S(t*9+i),.72,0,g(0,0,[i%2?1:-1,1],12*S(t*8+i),goose(t,{p:i,flap:1,mood:i%3?'shock':'angry',eye:i==7})))}
 s+=Array.from({length:14},(_,i)=>{const q=(t*.6+i/14)%1;return g(430+(i*149)%600,1000-q*500+q*q*300,.8,q*300+i*40,P('M-26 0 Q0 -20 30 0 Q0 16 -26 0 Z','#fff',5),1-q)}).join('');
 return s+EX(t,300,1720,.85,{wide:1,lx:.8,ly:-.8})+[['QUÁ!',820,560,8],['QUÁ!',330,640,-8],['QUÁÁÁ!',600,480,-2]].map(([l,x,y,r],i)=>pop(t,.3+i*.45,x,y,100+i*14,l,r,CREAM)).join('')};
const flipTub=(t,x,y,s,k,who)=>k<.02?team(t,x,y,s,who,{gap:112}):[5,4,3,2,1,0].map(i=>g(x+(250+i*112)*s,y-(i%2)*62*s,.62*s,0,g(0,0,[i%2?-1:1,1],0,goose(t,{p:i,mood:'angry',flap:i<3})))).join('')+g(x,y-90*s-180*S(k*3.14)*s,s,-165*k,tub())+(k>.5?g(x+30,y+20,s,0,`<g clip-path="url(#ct2)">${person(t,0,150,1,{...who,hat:'none',noShadow:1,mood:'shock',r:[140,-400+20*S(t*14)],l:[-140,-400+20*S(t*14+2)]})}</g>`)+ripple(t,x+20,y+20,s*1.1):g(x+60*k*s,y-160*s-420*S(k*3.14)*s,s,200*k,g(0,200,1,0,person(t,0,0,.95,{...who,noShadow:1,mood:'shock',r:[140,-390],l:[-140,-390]}))));
const clip2=()=>{DEF.ct2='<clipPath id="ct2"><rect x="-700" y="-900" width="1400" height="860"/></clipPath>'};
SC.tip=(t,D,w0)=>{clip2();const w=(w0??at(L('flipped','virou'),0,D-.8))-.15,k=pr(t,w,w+.7);let s=pond(t,700,{v:t<w?t*200:w*200,cf:i=>t>w?{mood:'shock'}:{}});
 s+=reeds(t,960,960,.9,7)+flipTub(t,250,1310,1.15,k,{...HART,mood:'happy'});s+=splash(270,1320,pr(t,w+.35,w+1.2),1.3);
 return s+EX(t,890,1710,.92,{dir:-1,wide:t>w,lx:.4,ly:-.7})+pop(t,w+.15,560,560,180,L('SPLASH!','TCHIBUM!'),-5,CREAM)};
SC.mud=(t,D,w0)=>{const w=(w0??at(L('mud','lama'),0,D-.6))-.55,k=pr(t,w,w+.65);let s=pond(t,700,{cf:()=>({mood:'happy'})});
 s+=`<path d="M-300 1180 Q200 1080 620 1170 Q900 1230 1400 1150 V2300 H-300 Z" fill="${G('#7A5236',1)}" stroke="${O}" stroke-width="10"/>`+[0,1,2,3,4,5].map(i=>E(80+i*190,1290+(i%3)*70,70,18,'#5B3A26',6)).join('')+reeds(t,60,1210,.8,6);
 s+=[5,4,3,2,1,0].map(i=>g(lerp(560,640,k)+(i%3)*150-150*(1-k)*0,960+Math.floor(i/3)*110-k*30,.72,0,goose(t,{p:i,mood:'angry',flap:t>w}))).join('');
 if(k<=0)s+=inTub(t,330,1260,1.2,person(t,0,10,.95,{...SUL,noShadow:1,mood:'happy',tilt:8*S(t*12),r:[120,-250],l:[-60,-300]}),{c:'#C98E55'})+(t>.2?pop(t,.25,340,640,110,L('HA! HA!','HA! HA!'),-8):'');
 else s+=g(lerp(300,190,k),1190,1.2,-70*k,tub('#C98E55'))+g(lerp(330,400,k),1390-430*S(k*3.14)*.8,1.25,95*k,person(t,0,0,1,{...SUL,hat:'none',coat:k>.9?'#6B4A32':SUL.coat,skin:k>.9?'#A5764E':'#F2BE94',noShadow:1,mood:'shock',r:[140,-330],l:[-140,-330]}));
 s+=splash(620,1390,pr(t,w+.5,w+1.3),1.2,'#7A5236');
 return s+explorer(t,180,1660,.8,{wide:t>w,lx:.7,ly:-.7,up:20})+pop(t,w+.6,560,560,170,L('SPLAT!','PLOFT!'),5,'#D9A46A')};
// English: both accidents in one scene; Portuguese has a scene for each
SC.flip=(t,D)=>{const a=at('flipped',0,1.8),b=at('sully',0,3)-.1;return t<b?SC.tip(t,b,a):SC.mud(t-b,D-b,at('mud',0,D-.6)-b)};
SC.end=(t,D)=>{const w=at(L('peanut','amendoim'),0,2.6),q=at(L('which','quem'),0,D-1),walk=t<w-.6;let s=pond(t,740,{});
 s+=`<path d="M-300 1230 Q300 1140 700 1210 Q1000 1250 1400 1180 V2300 H-300 Z" fill="${G('#7DB65A',1)}" stroke="${O}" stroke-width="10"/>`+meadow(1330,18);
 s+=person(t,800,1400,1.15,{...SUL,coat:'#6B4A32',mood:t>q?'ok':'angry',dir:-1,r:[130,-250],torn:1})+person(t,460,1410,1.3,{...HART,hat:'none',mood:'happy',jump:t>w?26:0,run:walk?.4:0,r:t>w-.2?[120,-430]:[120,-240]});
 if(t>w-.2)s+=rays(616,800,t*5)+nut(616,820,2.4*bk(pr(t,w-.2,w+.15)),8*S(t*5));
 s+=[0,1,2,3].map(i=>g(120+i*265,1560-(i%2)*40,.72,0,goose(t,{p:i*2,mood:i==1?'angry':'ok',eye:i==1}))).join('');
 return s+explorer(t,165,1240,.72,{lx:.7,ly:-.2,wink:t>D-1.2&&t<D-.5,up:40})+(t>q?pop(t,q,540,520,L(116,112),L('BOB OR SULLY?','BOB OU SULLY?'),-3):pop(t,w,540,520,L(150,122),L('BOB WINS!','BOB VENCEU!'),-3))};
SC.thumb=()=>{const t=1.52;return pond(t,1000,{v:200})+team(t,190,1450,1.15,{...SUL,mood:'shock'},{gap:118,gs:.7,c:'#C98E55'})+team(t+.4,200,1790,1.45,{...HART},{gap:112,gs:.7,x0:260,f:()=>({mood:'angry'})})+explorer(t,905,1250,.62,{dir:-1,wide:1,up:40})};
