// The Leicester balloon riot, 11 July 1864. Source: Henry Coxwell, My Life and Balloon Experiences (1889), pp. 230-236: his letter to
// The Times of 12 July 1864 and a second letter by "A visitor to the fete" (archive.org mylifeandballoo01coxwgoog, page image n259 = p. 233).
const COX={coat:'#2F4F86',hat:'none',hair:'#5A3A22',beard:1,scarf:'#F2B632'};   // Coxwell, the pilot
const park=(t,z=1,far='')=>cam(z,540,900,[[.3,DAY()+cloud(220+t*14,330,.9)+cloud(860+t*10,520,.6)],[.6,hill(1010,34,'#9CCB70',90)+far+tree(60,1070,.8)+tree(1010,1060,.9)],[1,hill(1130,12,'#6FAF52',40)+meadow(1230,18)]]);
const rag=(t,a,n,x,y)=>Array.from({length:n},(_,i)=>{const q=((t*.5+i/n+a)%1),an=i*2.4;return shred(x+Math.cos(an)*(120+q*420),y+S(an)*120-q*260+q*q*420,.55+(i%3)*.2,t*90+i*50,['#D8452F','#FFE3A0'][i%2])}).join('');
// the crowd pulls the collapsed balloon apart, one man already sells the pieces
SC.mob=(t,D)=>{const w=at(L('sold','vendeu'),0,1.8);let s=park(t,1.02+.03*t);
 s+=crowd(t,60,1020,1130,.62,8,i=>({...FIST(t,i)}));
 s+=balloon(t,540,820,1.3,{flat:.42+.12*S(t*5),basket:false,tilt:7*S(t*3.4)});
 s+=person(t,190,1300,1.0,{...LOOKS[1],mood:'angry',r:[150+20*S(t*7),-350],l:[60,-330],tilt:-10+5*S(t*7)})+person(t,900,1300,1.0,{...LOOKS[3],dir:-1,mood:'angry',r:[150+20*S(t*7+2),-350],l:[60,-330],tilt:-10+5*S(t*7+2)});
 s+=rag(t,0,12,540,820);
 const k=bk(pr(t,w-.15,w+.15));
 s+=person(t,630,1420,.98,{...LOOKS[0],mood:'happy',r:[120,-300+16*S(t*6)],held:k>0?g(30,-40,k,-6,P('M-10 120 L-6 -60 L8 -60 L12 120 Z','#7A4A2E',8)+P('M-150 -200 L160 -208 L156 -52 L-146 -48 Z','#FBEFD0',10)+T(4,-136,54,L('PIECES','PEDAÇOS'))+T(4,-78,50,L('FOR SALE','À VENDA'),'Fat','#C2322B')):shred(30,-40,1.1,20*S(t*8))});
 return s+explorer(t,235,1240,.74,{wide:1,lx:.8,ly:-.4,up:30})};
SC.page=(t,D)=>{const z=lerp(1.12,1,ez(t/1.4));let s=cam(z,540,760,[[.5,library()],[1,clip(420,.9,mark(312,190,696,pr(t,.4,1))+mark(6,243,490,pr(t,1,1.4))+mark(550,502,452,pr(t,.1,.5)))]])+explorer(t,lerp(-180,330,ez(t)),1230,1.02,{walk:t<1,ly:-.6,lx:.5,up:lerp(0,50,ez((t-.8)/.4))});TINT=.62;return s+pop(t,at('1864',0,1.4),790,1190,170,'1864',-5)};
SC.fair=(t,D)=>{const w=at(L('fifty','cinquenta'),0,1.2),up=at(L('henry','henry'),0,3);let s=park(t,1.05-.015*t,tent(260,1090,.7)+tent(880,1090,.62,'#3C6EA8'));
 s+=bunting(420,t)+balloon(t,560,700,.74,{inside:person(t,0,560,.62,{...COX,mood:'happy',noShadow:1,p:2,r:[150,-400+30*S(t*7)],l:[-90,-170]})});
 s+=crowd(t,40,1040,1420,.58,10,i=>({mood:'happy',r:[118,-370+30*S(t*7+i)],jump:22}))+explorer(t,190,1290,.72,{lx:.6,ly:-.6,up:40});
 return s+(t<w?pop(t,.15,540,370,110,'LEICESTER',-3):pop(t,w,540,385,L(150,130),L('50,000','50 MIL'),-3))};
// someone spreads that this is not the big balloon
SC.rumor=(t,D)=>{const w=at(L('biggest','maior'),0,2.2),a=pr(t,w+.1,w+.5);let s=park(t,1.02+.02*t)+balloon(t,800,560,.62,{});
 s+=crowd(t,60,1020,1190,.7,7,i=>a>i*.12?FIST(t,i):{mood:i%2?'shock':'ok',lx:-.6});
 s+=person(t,360,1420,1.2,{...LOOKS[4],mood:'ok',lx:.9,r:[104,-318],tilt:7})+person(t,700,1420,1.2,{...LOOKS[1],dir:-1,mood:a>.2?'angry':'shock',lx:.8,...(a>.2?{r:[120,-390+20*S(t*12)]}:{})});
 const k=bk(pr(t,.35,.65));if(k>0)s+=bubble(290,560,430,330,balloon(t,-110,-20,.17,{})+T(-110,140,42,L('THIS','ESTE'))+balloon(t,95,-24,.3,{a:'#3C6EA8'})+T(95,146,42,L('NEWEST','O MAIOR'))+(t>w?P('M-180 -110 L-40 90 M-40 -110 L-180 90','',0)+`<path d="M-180 -100 L-44 88 M-44 -100 L-180 88" stroke="#D8362E" stroke-width="20" stroke-linecap="round"/>`:''),{s:k,tx:40});
 return s+explorer(t,900,1300,.62,{dir:-1,wide:a>.2,lx:.7,ly:-.2,up:20})};
// eight policemen (the pilot's count) against the crowd; a visitor counted five
SC.police=(t,D)=>{const w=at(L('eight','oito'),0,.9),five=LOCALE.startsWith('pt')?at('cinco',0,99):99,n=t>five-.05?5:8,seen=Math.floor(cl((t-Math.max(.1,w-.65))/.65)*8+.01);
 let s=park(t,1.02+.02*t)+crowd(t,-20,1100,1060,.6,11,i=>FIST(t,i))+crowd(t,20,1060,1170,.72,9,i=>({...FIST(t,i+4),seed:2}));
 for(let i=0;i<8;i++){const on=i<seen,gone=i>=n;if(on)s+=person(t,335+i*98,1400+(i%2)*34,.8,{coat:'#26365E',legs:'#26365E',hat:'police',stache:i%2,hair:['#6B3A1E','#3A2027','#C98E3A'][i%3],mood:'shock',lx:i<4?-.6:.6,p:i,scarf:'#26365E',skin:gone?'#B9B2C6':'#F2BE94',l:[-104,-140],r:[106,-140]}).replace('<g ',gone?'<g opacity=".28" ':'<g ')}
 return s+explorer(t,135,1300,.72,{wide:1,lx:.8,ly:-.3,up:30})+pop(t,w,540,520,300,n==5?'5?':'8',-4,n==5?'#FF7B6B':GOLD)};
// fences down, people hang from the net, a bottle flies
SC.net=(t,D)=>{const f=at('cercas',0,.4),n=at('rede',0,2),b=at('garrafa',0,3.6);let s=park(t,1.02+.02*t);const q=ez(pr(t,f,f+.5)),sw=5*S(t*4);
 s+=balloon(t,540,700,1.12,{tilt:sw,inside:person(t,0,560,.62,{...COX,mood:'shock',noShadow:1,p:2,r:[130,-390+18*S(t*14)],l:[-120,-390+18*S(t*14+2)]})});
 [[250,900,-1],[330,1010,1],[840,890,1],[760,1020,-1]].forEach(([x,y,d],i)=>{if(t>n-.6+i*.18)s+=person(t,x+sw*6,y+120,.6,{...LOOKS[(i*3+1)%8],noShadow:1,dir:-d,mood:'happy',r:[60,-470],l:[10,-470],tilt:10*S(t*4+i),p:i,run:1})});
 s+=Array.from({length:7},(_,i)=>g(70+i*157,1330,1,(i%2?1:-1)*lerp(0,78,q),R(-64,-190,58,200,'#B87842',4)+R(2,-200,58,210,'#C98E55',4)+R(-72,-140,140,30,'#8A5232',4))).join('');
 s+=crowd(t,60,1020,1430,.74,7,i=>({...FIST(t,i),run:q>0&&q<1}));
 const k=pr(t,b-.3,b+.55);if(k>0&&k<1)s+=g(lerp(1000,600,k),lerp(1200,640,k)-240*S(k*3.14),1.3,t*700,P('M-20 60 L-20 -10 L-9 -34 L-9 -70 L9 -70 L9 -34 L20 -10 L20 60 Z','#4D8A5B',8));if(t>b+.5)s+=pop(t,b+.5,650,560,120,'CRAC!',6);
 return s+explorer(t,190,1270,.66,{wide:1,lx:.7,ly:-.8,up:20})};
// he pulls the valve cord; the balloon sinks
SC.gas=(t,D)=>{const last=LOCALE.startsWith('pt')?at('soltou',0,D-1):at('did',0,D-.8),yell=at(L('insults','xingamento'),0,2.6),w=last-.1,f=.75*ez(pr(t,w,w+1.1));let s=park(t,1.02+.015*t);
 s+=crowd(t,30,1050,1180,.66,9,i=>FIST(t,i));
 s+=[0,1,2,3,4,5,6,7].map(i=>{const q=(t*1.1+i/8)%1;return t>w?`<circle cx="${620+S(i*2.3)*70*q*3}" cy="${330-q*330}" r="${50+q*110}" fill="#FFF9EC" stroke="${O}" stroke-width="6" stroke-opacity=".3" opacity="${.85*(1-q)}"/>`:''}).join('');
 s+=balloon(t,620,720,1.18,{flat:f,tilt:4*S(t*3),basket:false})+P(`M620 ${1105} L620 1160`,0,9);
 s+=basket(620,1480,1.5).replace('<g ','<g data-b="" ');
 const pull=t>w?1:0;s=s.replace('<g data-b=""',person(t,620,1440,1.12,{...COX,noShadow:1,mood:t<w&&t>yell?'shock':'angry',r:[40,-520+90*pull],l:t<w?[-170,-330+10*S(t*9)]:[-110,-170]})+'<g data-b=""');
 if(t>yell-.1&&t<w)s+=bubble(250,820,350,170,T(0,26,88,'#@%&!','Fat','#D8362E'),{s:bk(pr(t,yell-.1,yell+.2)),r:-5});
 s+=t>w?pop(t,w+.1,345,540,120,'PSSSHH!',-9,CREAM):'';
 return s+explorer(t,205,1300,.7,{wide:t>w,lx:.7,ly:-.5,up:30})};
SC.chase=(t,D)=>{const w=at(L('finish','acaba'),0,2),v=t*560;let s=cam(1.04,540,900,[[.3,sky('#E8683A','#FFA64D','#FFE08A')+cloud(700-t*40,360,.8)],[.6,hill(1010,40,'#B7A24A',v*.2)+[0,1,2].map(k=>house(((k*620-v*.35)%1860+1860)%1860-300,1080,.62,{r:k%2?'#4F6E9A':'#C2512F'})).join('')],[1,hill(1170,10,'#8A9A48',v)+meadow(1290,24,v)]]);
 s+=[0,1,2,3,4,5].map(i=>person(t,40+i*72-60+20*S(t*3+i),1210+(i%3)*44,.84,{...LOOKS[(i*3+1)%8],p:i*1.3,run:1,mood:'angry',r:[120,-380+30*S(t*9+i)]})).join('');
 s+=person(t,690+18*S(t*4),1400,1.22,{...COX,run:1,torn:1,mood:'shock',lx:-.7,r:[130,-330+20*S(t*12)],l:[-130,-300-20*S(t*12)]})+[0,1,2,3].map(i=>{const q=(t*1.3+i/4)%1;return shred(600-q*420,1130-q*120+i*40,.36*(1-q*.4),q*400+i*70,'#2F4F86')}).join('');
 s+=explorer(t,925,1270,.6,{walk:1,wide:1,lx:-.5,ly:0,up:30});return s+pop(t,w,540,520,L(130,104),L('FINISH HIM!','ACABA COM ELE!'),-4,'#FF7B6B')};
// "I was knocked down thrice myself simply for endeavouring to defend him"
SC.helper=(t,D)=>{const h=at('chapeu',0,1.2),a=at('tentou',0,D-2.8)+.5,b=D-.25,q=cl((t-a)/(b-a))*3,n=Math.min(3,Math.floor(q)+(t>a&&q%1>.5?1:0)),ph=q%1,down=t>a&&q<3?S(cl(ph*1.35)*3.14):q>=3?1:0;let s=park(t,1.02+.02*t);
 s+=crowd(t,520,1090,1200,.78,6,i=>({...FIST(t,i),dir:-1}));
 s+=person(t,250,1410,1.12,{...COX,torn:1,mood:t>h?'happy':'shock',lx:.8});
 const hk=ez(pr(t,h-.3,h+.1));s+=g(lerp(600,256,hk),lerp(960,970,hk)-160*S(hk*3.14),1.12,lerp(20,0,hk),`<g transform="translate(0 384)">${P('M-60 -384 L-70 -540 Q0 -562 74 -540 L64 -384 Z','#2F2A3E')+`<path d="M-62 -410 Q0 -396 66 -410" stroke="#C2412F" stroke-width="22" fill="none"/>`+P('M-112 -384 Q0 -418 116 -384 Q0 -350 -112 -384 Z','#2F2A3E')}</g>`);
 s+=person(t,600,1420,1.1,{coat:'#4D8A5B',hat:'none',hair:'#8A3F1E',stache:1,mood:down>.3?'shock':'angry',lx:.8,l:[-150,-300],r:[140,-310],tilt:-82*down});
 if(t>a)[0,1,2].forEach(i=>{if(i<n)s+=pop(t,a+(i+.5)/3*(b-a),330+i*210,500,190,i+1+'',i*6-6,'#FF7B6B')});
 return s+explorer(t,930,1330,.6,{dir:-1,wide:down>.3,lx:.8,ly:.1,up:20})};
SC.fire=(t,D)=>{const w=at(L('hoop','aro'),0,2.4),x=lerp(1300,640,ez(pr(t,w-.7,w+.3)));let s=cam(1.02+.02*t,540,900,[[.3,NIGHT(t)],[.6,hill(1030,40,'#3A4A7A',60)+[130,470,820].map((q,i)=>house(q,1110,.72,{n:1,c:'#8C86A8',r:['#5A3A5E','#3A4A7A','#6B3A4E'][i]})).join('')],[1,hill(1170,10,'#3A5A56',0)]]);
 s+=glow(330,1200,640+25*S(t*13))+crowd(t,60,620,1210,.62,5,i=>({mood:'happy',r:[118,-370+30*S(t*8+i)],jump:30}));
 s+=shadow(320,1395,230)+flame(t,230,1380,1.7,1)+flame(t,410,1380,1.6,3)+basket(320,1390,1.6,'#8A5232')+flame(t,320,1400,1.75,0)+flame(t,190,1410,.9,2)+flame(t,450,1410,.95,4);
 s+=[0,1,2,3,4,5,6,7,8].map(i=>{const q=(t*.6+i/9)%1;return `<circle cx="${320+S(i*3+t*2)*150}" cy="${1200-q*700}" r="${8*(1-q)+2}" fill="#FFD874" opacity="${1-q}"/>`}).join('');
 if(t>w-.7){const yy=1000+8*S(t*13);s+=person(t,x-10,1430,1.0,{...LOOKS[1],run:1,mood:'happy',dir:-1,r:[40,-470],l:[-20,-470]})+person(t,x+270,1430,1.0,{...LOOKS[5],run:1,p:2,mood:'happy',dir:-1,r:[40,-470],l:[-20,-470]})+g(x+130,yy-70,1,-4+3*S(t*9),`<ellipse rx="240" ry="70" fill="none" stroke="${O}" stroke-width="44"/><ellipse rx="240" ry="70" fill="none" stroke="#C98E3A" stroke-width="25"/>`)}
 TINT=.3;return s+explorer(t,925,1190,.6,{dir:-1,wide:1,lx:.6,ly:.2,up:20})};
// money from the town, and a new balloon
SC.pay=(t,D)=>{const m=at('libras',0,2.6),b=at('balao',0,4.4),up=ez(pr(t,b-1,b+.6));let s=cam(1.03-.01*t,540,900,[[.3,DAY()+rays(560,700,t)+cloud(200+t*14,330,.9)],[.6,hill(1040,34,'#9CCB70',90)+[150,880].map((q,i)=>house(q,1110,.75,{r:i?'#4F6E9A':'#C2512F'})).join('')],[1,hill(1170,12,'#6FAF52',40)+meadow(1290,18)]]);
 if(up>0)s+=balloon(t,560,lerp(1700,690,up),.92,{a:'#3C6EA8',b:'#FFF3D6',inside:person(t,0,560,.62,{...COX,mood:'happy',noShadow:1,p:2,r:[150,-400+30*S(t*7)],l:[-90,-170]})});
 s+=crowd(t,440,1040,1390,.8,5,i=>({mood:'happy',r:[110,-350+24*S(t*6+i)]}));
 if(t<b-.6){s+=P('M330 1330 L322 1190 Q440 1160 560 1190 L550 1330 Z','#2F2A3E')+P('M270 1190 Q440 1130 610 1190 Q440 1240 270 1190 Z','#2F2A3E');for(let i=0;i<14;i++){const q=(t*1.5+i/14)%1;s+=E(440+S(i*2.7)*170*(1-q),760+q*430,22,22*Math.abs(Math.cos(t*8+i))+5,'#F6B93B',7)}}
 return s+explorer(t,205,1290,.78,{lx:.7,ly:-.6,up:40})+(t<b?pop(t,m-.5,560,520,190,'£500'):'')};
SC.proof=(t,D)=>{const k=at(L('page','pagina'),0,.1)+.3;let s=cam(1.06-.02*t,540,760,[[.5,library()],[1,clip(420,.9,mark(925,6,84,1)+mark(312,190,696,pr(t,.1,.5))+mark(6,243,490,pr(t,.5,.8)))]])+explorer(t,235,1230,1.0,{lx:.5,ly:-.3,wink:t>D-1.3&&t<D-.5,up:lerp(0,50,ez(t/.4))});TINT=.62;
 const o=at(L('bought','compraria'),0,99);return s+stamp(t,k,740,1105,L('PAGE 233','PÁGINA 233'),L(122,100))+(t>k?T(740,1250,40,'My Life and Balloon Experiences','FellI',CREAM)+T(740,1298,40,'Henry Coxwell, 1889','FellI',CREAM):'')+(t>o-.3?shred(505,1010,1.1*bk(pr(t,o-.3,o)),12*S(t*5)):'')};
SC.thumb=()=>{const t=1.52;return cam(1,540,900,[[1,sky('#3A2F78','#C2543A','#FFC46A')+hill(1420,30,'#5F7A48')+hill(1560,12,'#4A6A40')]])+g(0,190,1,0,balloon(t,560,1000,1.18,{flat:.3,basket:false,tilt:-8})+rag(t,.2,9,560,1040)+crowd(t,60,1020,1500,.8,7,i=>FIST(t,i))+person(t,640,1700,1.35,{...COX,torn:1,mood:'shock',r:[130,-390],l:[-130,-390]})+explorer(t,235,1470,.85,{lx:.8,ly:-.4,wide:1,up:40}))};
