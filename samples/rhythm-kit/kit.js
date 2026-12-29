// Shared kit for the feet rhythm videos (30 Dec 2026 on): the field, notes and socks of samples/rhythm-kungfu, plus a giant explorer with costumes,
// more sock animals and a crew that dances on the beat. Each theme file (arrest.js, money.js, ...) defines one object K:
// {pairs, wood, pants, bg:[3 levels + ending], mid(t,lv,done), over(t,lv,done), boss:{...}, shot(x,y,r,a), life:[name, beaten], hook:[2 lines], win, ask, cover}
const _face=face,_ears=ears;
Object.assign(SOCK,{mugcat:['#FFF3D6','#7A4428',{ear:'cat',spots:3}],croi:['#E8A050','#A8622A',{ear:'none',bands:1,nose:'smile'}],mocha:['#9A6242','#FFF3D6',{ear:'round',cream:1}],cinnamon:['#F0C48A','#B8703A',{ear:'flop',swirl:1}],berry:['#FF6E8E','#4DAA5B',{ear:'spikes',seeds:1,nose:'smile'}],matcha:['#A8D078','#5A8A3E',{ear:'long',hat:'beret'}],
 tiger2:['#FF9A3C','#3A2430',{ear:'round',stripes:1,hat:'band'}],alien:['#6CB4FF','#2F5AC8',{ear:'antenna'}],alienp:['#FF9AD0','#C0408A',{ear:'antenna'}],alieng:['#9AE06A','#3F9A4E',{ear:'antenna'}],alieny:['#FFD85A','#D0802A',{ear:'antenna'}],disco:['#C9B6FF','#6A5AC0',{ear:'round',tiles:1,shades:1}],tigerp:['#FFB52E','#5A2A1E',{ear:'cat',stripes:1,hat:'band'}],panther:['#4A3A6E','#FF5C93',{ear:'cat'}],parrot:['#FF5C4A','#FFD25A',{ear:'tuft',nose:'beak',disc:1}],koala:['#A8B0C8','#FFD8E8',{ear:'big',shades:1}],robot:['#9AD8E8','#4A6A9E',{ear:'horns',nose:'smile',tiles:1}]});
SOCK.party=['#FFB0D0','#C04A8E',{ear:'cat',hat:'party'}];
const star=(x,y,s,r,c)=>g(x,y,s,r,`<path d="M0 -26 L8 -8 L26 0 L8 8 L0 26 L-8 8 L-26 0 L-8 -8 Z" fill="${c}" stroke="${O}" stroke-width="4"/>`);
const HATS={cap:()=>P('M-66 -44 C-74 -112 74 -112 66 -44 Z','#27408B',9)+P('M-72 -52 Q0 -22 72 -52 L64 -30 Q0 -4 -64 -30 Z','#1B2240',8)+star(0,-72,.8,0,GOLD),
 beanie:()=>P('M-70 -36 C-72 -126 72 -126 70 -36 Z','#2B2438',9)+R(-74,-52,148,26,'#4A4060',10,8),
 party:()=>P('M-46 -48 L0 -156 L46 -48 Q0 -32 -46 -48 Z','#FF5C93',9)+`<path d="M-30 -82 L22 -96 M-42 -58 L38 -68" stroke="#FFE27A" stroke-width="10"/>`+E(0,-156,16,16,'#FFE27A',7),
 top:()=>P('M-48 -54 L-54 -138 Q0 -152 54 -138 L48 -54 Z','#2B2438',9)+E(0,-52,84,17,'#2B2438',9)+P('M-50 -84 Q0 -72 50 -84 L49 -64 Q0 -52 -49 -64 Z',GOLD,0),
 crown:()=>P('M-56 -46 L-64 -116 L-30 -84 L0 -128 L30 -84 L64 -116 L56 -46 Q0 -30 -56 -46 Z',GOLD,9)+E(0,-68,10,12,'#E0403A',5),
 beret:()=>P('M-80 -50 C-100 -104 40 -130 82 -70 C90 -48 40 -36 -80 -50 Z','#E0306A',9)+`<path d="M-6 -104 q4 -18 -4 -26" stroke="${O}" stroke-width="9" stroke-linecap="round"/>`,
 wool:()=>P('M-72 -40 C-74 -122 74 -122 72 -40 Z','#E0483E',9)+R(-78,-58,156,30,'#FFF8EC',14,8)+E(0,-114,20,20,'#FFF8EC',8),
 band:()=>P('M-80 -34 Q0 -62 80 -34 L82 -10 Q0 -40 -82 -10 Z','#FFFFFF',8)};
const GLASS=()=>P('M-76 -6 H76 L68 28 Q36 44 10 12 H-10 Q-36 44 -68 28 Z','#1E1830',7)+`<path d="M-56 4 l18 18 M22 4 l18 18" stroke="#fff" stroke-width="6" opacity=".7" stroke-linecap="round"/>`;
// [body, second colour, {ear, mask, stripes, spots, nose, hat, shades, muzzle, extra}]
Object.assign(SOCK,{raccoon:['#A9AFC0','#3A3650',{ear:'round',mask:1}],dog:['#C98A4E','#7A4A2A',{ear:'flop',hat:'cap'}],burglar:['#F2B04E','#C2702A',{ear:'cat',stripes:1,hat:'beanie'}],
 donut:['#FF8FC0','#E05A98',{ear:'none',sprinkles:1,nose:'smile'}],owl:['#9A7ACB','#5E4296',{ear:'tuft',nose:'beak',disc:1}],mouse:['#C4CBD8','#FF9CB8',{ear:'big'}],
 unicorn:['#FFF6FF','#C06AE0',{ear:'cat',horn:1}],dino:['#6CCB6A','#F08A2C',{ear:'spikes',nose:'smile'}],penguin:['#34406E','#FFB52E',{ear:'none',belly:1,nose:'beak',hat:'top'}],
 piggy:['#FFD25A','#D9962A',{ear:'cat',nose:'pig',slot:1}],lion:['#F6B94A','#B8622A',{ear:'mane'}],dragon:['#E8483E','#FFC93F',{ear:'horns',nose:'smile'}],
 zebra:['#FFFFFF','#2B2438',{ear:'cat',stripes:2}],leopard:['#FFC765','#7A4424',{ear:'round',spots:1}],flamingo:['#FF8CB4','#3A2A44',{ear:'tuft',nose:'beak',shades:1}],
 poodle:['#C8F0FF','#5CB8E8',{ear:'puff',hat:'beret'}],cool:['#8C7BFF','#5A48C8',{ear:'cat',shades:1}],swan:['#F4F4FF','#FF9A3C',{ear:'none',nose:'beak',hat:'crown'}],
 rabbit:['#FFFDFA','#FFB0CC',{ear:'long',teeth:1}],fox:['#F58A3C','#7A3A1E',{ear:'cat',cheeks:1}],deer:['#C68A5A','#6E4026',{ear:'antlers',spots:2}],hedgehog:['#E8C49A','#7A5A48',{ear:'spines'}],
 bear:['#A5714A','#6A4228',{ear:'round',hat:'wool'}],snowman:['#F6FBFF','#FF8A2C',{ear:'none',nose:'carrot',hat:'top'}],
 wolf:['#8C9AB8','#4A5578',{ear:'cat',cheeks:1}],eagle:['#FFF8EC','#FFB52E',{ear:'tuft',nose:'beak',brow:1}],shark:['#5CA8E0','#2F6FAE',{ear:'fin',nose:'teeth'}],bull:['#B4583C','#F6E6C8',{ear:'horns',nose:'pig'}]});
face=(n,e)=>{const o=SOCK[n][2];if(!o)return _face(n,e);const [c,k]=SOCK[n],y=14,dx=33,w=o.mask?'#fff':O;let b='';
 if(o.belly)b+=`<path d="M0 -36 C-30 -66 -78 -40 -66 20 C-58 76 58 76 66 20 C78 -40 30 -66 0 -36 Z" fill="#fff"/>`;
 if(o.disc)b+=[-1,1].map(m=>`<circle cx="${m*34}" cy="14" r="34" fill="#F0E2FF"/>`).join('');
 if(o.mask)b+=`<path d="M-88 6 Q-40 -24 0 6 Q40 -24 88 6 L82 44 Q40 54 0 24 Q-40 54 -82 44 Z" fill="${k}"/>`;
 if(o.cheeks)b+=`<path d="M-90 26 Q-40 34 0 74 Q40 34 90 26 L84 104 Q0 128 -84 104 Z" fill="#FFF8EC"/>`;
 if(o.sprinkles)b+=[[-50,-28,30],[-14,-46,-20],[26,-40,60],[60,-14,10],[-74,28,80],[74,40,-30],[-40,84,20],[8,96,-50],[48,82,70],[-2,-14,0]].map(([x,z,r],i)=>`<rect x="${x-10}" y="${z-4}" width="20" height="8" rx="4" transform="rotate(${r} ${x} ${z})" fill="${['#FFE27A','#fff','#5CC8FF','#8CE07A'][i%4]}"/>`).join('');
 if(o.stripes)b+=`<path d="M0 -58 v40 M-28 -50 l7 28 M28 -50 l-7 28 M-88 34 l28 6 M-88 66 l30 -2 M88 34 l-28 6 M88 66 l-30 -2${o.stripes>1?' M-84 96 q40 12 66 4 M84 96 q-40 12 -66 4 M-76 126 q76 18 152 0':''}" stroke="${k}" stroke-width="${o.stripes>1?15:11}" stroke-linecap="round" fill="none"/>`;
 if(o.spots)b+=[[-58,-22],[0,-44],[56,-24],[-74,60],[74,62],[-40,96],[38,98],[0,120]].map(([x,z])=>`<circle cx="${x}" cy="${z}" r="${o.spots==2?8:12}" fill="${o.spots==2?'#FFE8C8':k}"/>`+(o.spots>1?'':`<circle cx="${x+2}" cy="${z+2}" r="5" fill="#E8964A"/>`)).join('');
 if(o.bands)b+=[-40,-8,40,84,122].map((z,i)=>`<path d="M${-70-i*4} ${z} Q0 ${z+26} ${70+i*4} ${z}" stroke="${k}" stroke-width="9" fill="none" opacity=".75" stroke-linecap="round"/>`).join('');
 if(o.cream)b+=`<path d="M-72 -34 C-64 -72 64 -72 72 -34 Q62 -14 44 -28 Q30 -4 8 -26 Q-14 0 -34 -26 Q-56 -8 -72 -34 Z" fill="${k}"/>`;
 if(o.swirl)b+=`<path d="M0 -36 C-20 -36 -20 -60 0 -60 C32 -60 34 -22 0 -20 C-44 -18 -50 -60 -30 -64" stroke="${k}" stroke-width="10" fill="none" stroke-linecap="round"/>`;
 if(o.seeds)b+=[[-50,-26],[-16,-44],[22,-42],[54,-22],[-74,50],[74,52],[-44,92],[0,108],[44,92]].map(([x,z])=>`<ellipse cx="${x}" cy="${z}" rx="5" ry="8" fill="#FFE27A"/>`).join('');
 if(o.tiles)b+=[-44,-8,28,64,100].map(z=>`<path d="M-88 ${z} Q0 ${z+16} 88 ${z}" stroke="#fff" stroke-width="5" fill="none" opacity=".45"/>`).join('')+[-52,-18,18,52].map(z=>`<path d="M${z} -60 V126" stroke="#fff" stroke-width="5" opacity=".45"/>`).join('');
 if(o.slot)b+=`<rect x="-28" y="-48" width="56" height="13" rx="6" fill="${O}"/>`;
 const eyes=o.shades?GLASS():[-1,1].map(m=>e==1?`<path d="M${m*(dx+15)} ${y-13} L${m*(dx-10)} ${y} L${m*(dx+15)} ${y+13}" stroke="${w}" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`:`<circle cx="${m*dx}" cy="${y}" r="${e==2?18:15}" fill="#fff" stroke="${O}" stroke-width="5"/><circle cx="${m*dx-m*2}" cy="${y-(e==2?5:1)}" r="${e==2?7:8}" fill="${O}"/>`).join('')+(o.brow?`<path d="M-62 -14 L-12 4 M62 -14 L12 4" stroke="${O}" stroke-width="10" stroke-linecap="round"/>`:'');
 const N={pig:()=>E(0,54,32,23,mix(c,'#FF7F6A',.4),7)+`<ellipse cx="-11" cy="54" rx="5" ry="8" fill="${O}"/><ellipse cx="11" cy="54" rx="5" ry="8" fill="${O}"/>`,beak:()=>P('M-24 42 Q0 24 24 42 Q4 82 0 82 Q-4 82 -24 42 Z',o.shades?'#FFF0D8':n=='owl'?'#FFB52E':k,7),
  smile:()=>`<path d="M-44 48 Q0 ${e==1?92:84} 44 48" stroke="${O}" stroke-width="8" fill="none" stroke-linecap="round"/>`,carrot:()=>P('M-14 38 Q8 26 22 40 L70 58 L14 62 Q-14 60 -14 38 Z',k,7)+[-34,-16,4,24].map((x,i)=>`<circle cx="${x}" cy="${80+(i%3?5:0)}" r="5" fill="${O}"/>`).join(''),
  teeth:()=>P('M-50 50 Q0 74 50 50 Q42 102 0 102 Q-42 102 -50 50 Z','#8A2A3A',7)+P('M-42 56 L-30 76 L-18 62 L-6 82 L6 64 L18 80 L30 62 L42 56 Q0 72 -42 56 Z','#fff',0)}[o.nose];
 return b+eyes+(N?N():`<ellipse cx="0" cy="62" rx="38" ry="27" fill="#fff" opacity=".88"/><ellipse cx="0" cy="46" rx="13" ry="10" fill="${n=='rabbit'||n=='mouse'?'#FF7FA4':O}"/><path d="M-18 62 Q-9 75 0 61 Q9 75 18 62" stroke="${O}" stroke-width="6" fill="none" stroke-linecap="round"/>`+(o.teeth?R(-9,70,18,18,'#fff',4,5):''))
  +[-1,1].map(m=>`<ellipse cx="${m*64}" cy="50" rx="13" ry="9" fill="#FF6E8E" opacity=".55"/>`).join('')+(o.horn?P('M-15 -40 L4 -140 L22 -42 Q4 -30 -15 -40 Z','#FFD25A',8)+`<path d="M-8 -66 L16 -76 M-2 -96 L12 -104" stroke="${O}" stroke-width="5" opacity=".6"/>`:'')+(o.hat?g(0,8,1,0,HATS[o.hat]()):'')};
ears=(n,w)=>{const [c,k,o]=SOCK[n];if(!o)return _ears(n,w);const two=f=>[-1,1].map(f).join('');
 return {none:()=>'',round:()=>two(m=>E(m*58,-52,30,30,c,10)+E(m*58,-50,14,15,k,0)),big:()=>two(m=>E(m*66,-60,46,46,c,10)+E(m*66,-58,27,28,k,0)),cat:()=>two(m=>P(`M${m*88} -14 L${m*84} -98 L${m*24} -58 Z`,c,10)+P(`M${m*74} -40 L${m*73} -76 L${m*46} -56 Z`,k,0)),
  flop:()=>two(m=>g(m*70,-36,1,m*(10+w*24),P(`M0 -18 C${m*50} -26 ${m*52} 60 ${m*26} 84 C${m*4} 90 ${m*-8} 40 0 -18 Z`,k,10))),long:()=>two(m=>g(m*36,-48,1,m*(12+w*14),E(0,-58,24,74,c,10)+E(0,-54,10,50,k,0))),
  tuft:()=>[-24,0,24].map(a=>g(0,-52,1,a+w*10,P('M-18 0 Q0 -104 18 0 Z',c,9))).join(''),puff:()=>two(m=>E(m*70,-34,36,36,k,10))+E(0,-72,40,34,k,10),spikes:()=>[-46,-16,16,46].map(x=>P(`M${x-20} -48 L${x} -104 L${x+20} -48 Z`,k,9)).join(''),
  horns:()=>two(m=>P(`M${m*40} -48 C${m*80} -50 ${m*104} -80 ${m*92} -122 C${m*70} -96 ${m*40} -92 ${m*24} -62 Z`,k,9)),antlers:()=>two(m=>`<path d="M${m*34} -50 C${m*50} -90 ${m*52} -110 ${m*84} -140 M${m*50} -94 L${m*98} -98 M${m*52} -110 L${m*42} -146" stroke="${O}" stroke-width="27" fill="none" stroke-linecap="round"/><path d="M${m*34} -50 C${m*50} -90 ${m*52} -110 ${m*84} -140 M${m*50} -94 L${m*98} -98 M${m*52} -110 L${m*42} -146" stroke="${k}" stroke-width="14" fill="none" stroke-linecap="round"/>`+E(m*86,-34,26,15,c,9)),
  antenna:()=>two(m=>`<path d="M${m*30} -54 Q${m*34} -100 ${m*62} -118" stroke="${O}" stroke-width="11" fill="none"/>`+E(m*64,-122,17,17,k,8)),
  spines:()=>Array.from({length:9},(_,i)=>g(0,20,1,-88+i*22,P('M-22 -72 L0 -142 L22 -72 Z',k,9))).join(''),mane:()=>Array.from({length:9},(_,i)=>{const q=(-180+i*22.5)*Math.PI/180;return E(Math.cos(q)*88,20+S(q)*88,30,30,k,10)}).join(''),fin:()=>P('M-26 -52 Q-6 -130 52 -136 Q26 -90 40 -50 Z',c,10)}[o.ear]()};
PAIRS.splice(0,3,...K.pairs);WOOD.splice(0,4,...K.wood);
// ---- a friend that dances: animal head, coloured top, legs and arms that swap on every beat ----
function buddy(t,x,y,s,n,o={}){const [c,k]=SOCK[n],B=bt(t)*(o.half?.5:1)+(o.off||0),i=Math.floor(B),q=ez(Math.min(1,(B-i)*3)),w=lerp(i%2?1:-1,i%2?-1:1,q),d=dn(t),j=o.jump?-110*Math.abs(S(B*Math.PI)):0,top=o.c||'#E0403A';
 const leg=m=>{const u=Math.max(0,m*w)*(o.jump?.4:1);return pbar(`M${m*30} -62 Q${m*lerp(50,86,u)} ${lerp(-38,-74,u)} ${m*lerp(44,112,u)} ${lerp(-10,-40,u)}`,c,30)+E(m*lerp(54,124,u),lerp(-6,-38,u),30,16,o.shoe||k,8)},
  arm=m=>{const u=o.jump||o.up?1:(1-m*w)/2,hx=m*lerp(96,o.jump?92:122,u),hy=lerp(-96,-262,u);return pbar(`M${m*48} -164 Q${m*106} ${lerp(-130,-176,u)} ${hx} ${hy}`,top,28)+E(hx,hy,19,19,c,8)+(o.hold&&m==(o.hand||1)?g(hx,hy,1,m*10*w,o.hold):'')};
 return shadow(x,y+2,90*s,15*s,.25)+g(x,y+j*s,[s*(1+.05*d),s*(1-.05*d)],0,leg(-1)+leg(1)+g(0,0,1,-6*w,P('M-52 -190 C-78 -150 -74 -60 -56 -46 Q0 -26 56 -46 C74 -60 78 -150 52 -190 Z',top,10)+(o.num?T(0,-88,62,o.num,'Fat','#fff','middle',`stroke="${O}" stroke-width="9" paint-order="stroke"`):'')+arm(-1)+arm(1)
 +g(0,-248,1.02,4*w,ears(n,.3+.3*w)+P('M0 -64 C-60 -64 -94 -26 -90 28 C-88 84 -46 104 0 104 C46 104 88 84 90 28 C94 -26 60 -64 0 -64 Z',c,10)+face(n,blink(t,o.p||x*.01)?(o.jump?2:0):1))))}
// ---- the giant explorer. K.boss: {body, sleeve, cloth, hat, chest, shades, glove, prop, sad} ----
function boss(t,done,cover){const o=K.boss,f=done||cover?0:flinch(t),q=done?t-END-FLY:0,B4=bt(t),d=dn(t),X=540+(f?S(t*90)*14*f:9*S(B4*Math.PI/2)),Y=690+12*d+(done?20*Math.abs(S(q*4)):0),s=1.38;
 const arm=(l,m)=>{const v=done?0:toss(l,t),up=done?1:Math.max(0,-v),dw=done?0:Math.max(0,v),hx=lerp(lerp(540+m*316,540+m*352,up),540+m*150,dw),hy=lerp(lerp(730,500,up),825,dw)+(done?26*S(t*9+m):0),p=`M${X+m*114} ${Y-20} Q${X+m*lerp(330,240,dw)} ${Y+lerp(90,-10,up)} ${hx} ${hy+26}`;
  return pbar(p,o.sleeve,66)+pbar(`M${lerp(X+m*114,hx,.8)} ${lerp(Y-20,hy+26,.8)+lerp(24,-6,up)} L${hx} ${hy+26}`,o.cloth,50)+(o.prop?g(hx,hy,1,m*(8+30*up),o.prop(m,t,done)):'')+g(hx,hy,[m*(o.glove?2:1.5),o.glove?2:1.5],m*(8+30*up),g(0,0,1.16,0,handIcon(O))+handIcon(o.glove||'#FFF3D6'))};
 const eyes=[-32,42].map((e,i)=>done?`<path d="M${e-24} -112 Q${e} -152 ${e+24} -112" stroke="${GOLD}" stroke-width="13" fill="none" stroke-linecap="round"/>`
  :`<ellipse cx="${e}" cy="-122" rx="40" ry="44" fill="#FF9A3C" opacity=".22"/><ellipse cx="${e}" cy="-122" rx="25" ry="${f>.2?10:29}" fill="${GOLD}"/><ellipse cx="${e}" cy="-114" rx="9" ry="${f>.2?6:13}" fill="#7A1E14"/><path d="M${e-40} ${i?-120:-160} L${e+40} ${i?-160:-120} L${e+40} -186 L${e-40} -186 Z" fill="#1A0E16"/>`).join('');
 return glow(540,540,500,f>.3?'#FFFFFF':o.glow||'#FF9A3C',.2+.3*f)+g(X,Y,[s*(1+.05*f+.02*d),s*(1-.05*f-.03*d)],3*S(B4*Math.PI/2),`${P('M-150 186 C-128 80 -112 30 -112 -50 C-122 -220 -40 -262 6 -258 C98 -252 122 -170 118 -70 C124 20 146 90 166 186 L160 400 L-150 400 Z',o.body,10)}${o.chest(t)}
 ${P('M4 -222 C-70 -214 -84 -150 -74 -96 C-62 -34 74 -30 86 -100 C94 -170 70 -226 4 -222 Z','#1A0E16',9)}${eyes}${o.shades?g(5,-130,1.02,0,GLASS()):''}
 <path d="${done?'M-26 -84 Q6 -44 40 -84':f>.2?'M-20 -62 Q8 -82 36 -62':'M-28 -76 Q6 -58 42 -80'}" stroke="${GOLD}" stroke-width="8" fill="none" stroke-linejoin="round" stroke-linecap="round"/>${g(0,done?-30*Math.abs(S(q*4)):-12*f,1,0,o.hat(t,done))}`)
 +(f>.25?poof(540+S(HITS.length*9+Math.floor(t*4))*70,775,1-f,.55):'')+arm(2,-1)+arm(3,1)}
// ---- shared pieces ----
const skyline=(y,c,lit,sh=0,n=9,h0=300)=>Array.from({length:n},(_,i)=>{const w=1240/n,x=-80+i*w,h=h0*(.55+.45*Math.abs(S(i*2.3+sh)));return R(x,y-h,w+4,h+500,c,6,8)+(i%3==1?`<path d="M${x+w/2} ${y-h} v-46" stroke="${O}" stroke-width="8"/>`:'')+Array.from({length:Math.floor(h/58)},(_,r)=>[.22,.6].map((q,k)=>S(i*7+r*3+k*5+sh)>-.25?`<rect x="${x+w*q}" y="${y-h+24+r*58}" width="${w*.2}" height="28" rx="4" fill="${lit}" opacity=".85"/>`:'').join('')).join('')}).join('');
const confetti=(t,n,cs)=>Array.from({length:n},(_,i)=>{const y=((i*317+t*(190+i%5*40))%2100)-90,x=((i*233+50*S(t*1.7+i))%1160)-40;return `<rect x="-11" y="-7" width="22" height="14" fill="${cs[i%cs.length]}" stroke="${O}" stroke-width="3" transform="translate(${x} ${y}) rotate(${t*160+i*40}) scale(1 ${S(t*6+i).toFixed(2)})"/>`}).join('');
const snow=(t,n,v=150,w=0)=>`<g fill="#fff">`+Array.from({length:n},(_,i)=>{const y=((i*317+t*(v+i%5*40))%2050)-60,x=(((i*233+40*S(t*1.1+i)-y*w)%1200)+1200)%1200-60;return `<circle cx="${x}" cy="${y}" r="${6+i%4*4}" opacity=".9"/>`}).join('')+'</g>';
const beam=(x,y,a,c,o=.3)=>g(x,y,1,a,`<path d="M-24 0 L-190 1500 H190 L24 0 Z" fill="${c}" opacity="${o}"/>`);
const shots=t=>FNOTES.filter(n=>t>=n[0]&&t<n[0]+FLY).map(([a,l])=>{const k=(t-a)/FLY,x0=540+side(l)*LN,x=lerp(x0,540,k),y=lerp(HY-30,700,k)-S(k*Math.PI)*150;return `<circle cx="${x}" cy="${y}" r="${lerp(84,50,k)}" fill="#fff" opacity=".3"/>`+K.shot(x,y,lerp(1.25,.75,k),a*50+k*400)}).join('');
let COVER_=false;
SC.game=(t,T0)=>{let i=LEVELS.findIndex(l=>t<l.b);if(i<0)i=LEVELS.length-1;const L0=LEVELS[i],done=t>=END+FLY,q=t-END-FLY,lv=done?3:L0.bg,intro=t-L0.a;LAMP=null;TINT=0;
 const since=done?q:intro,open=(done||i>1)&&since<.45,prev=done?2:LEVELS[i-1]?.bg??0;let bg=K.bg[lv](t);
 if(open){DEF.iris=`<clipPath id="iris"><circle cx="540" cy="620" r="${1500*ez(since/.45)}"/></clipPath>`;bg=K.bg[prev](t)+`<g clip-path="url(#iris)">${bg}</g>`}
 const left=Math.round(LEVELS[0].n-Math.floor(beatAt(t)+.001));
 return bg+boss(t,done)+K.mid(t,lv,done)+field(t,lv,done)+(i>1&&since<.4||done&&since<.4?[2,3].map(l=>poof(540+side(l)*LN,1430,since/.4,1.3)).join(''):'')+shots(t)+(K.over?K.over(t,lv,done):'')
 +(K.hud?K.hud(t,done):life(t,done,K.life[done?1:0]))
 +(i==0?(K.hook2&&beatAt(t)>=LEVELS[0].n-8?g(540,980,1+.07*dn(t),0,TO(0,0,K.hs||92,K.hook2[0],CREAM)+TO(0,104,K.hs||92,K.hook2[1],GOLD)):g(540,980,1,0,TO(0,0,K.hs||92,K.hook[0],CREAM)+TO(0,104,K.hs||92,K.hook[1],GOLD)))+pop(t,.05,540-LN-6,1690,58,'LEFT',0,'#fff')+pop(t,.15,540+LN+6,1690,58,'RIGHT',0,'#fff')+(left>0&&left<4?TO(540,1390,210,String(left),'#fff'):'')
  :done?pop(t,END+FLY+.15,540,1010,K.ws||96,K.win,-3)+pop(t,END+FLY+.9,540,1140,60,K.ask,0,'#fff')
  :intro<1.6?g(540,980,bk(intro/.25)*(1-ez((intro-1.35)/.25)),-3,TO(0,0,120,L0.name,GOLD)+TO(0,88,60,L0.sub,'#fff')):'')};
// the cover (inside TikTok's 3:4 window, y 240 to 1680)
SC.cover=t=>{LAMP=null;const v=K.cover.bg||0;COVER_=true;return K.bg[v](t)+g(0,190,1,0,boss(t,false,true)+K.mid(t,v,false)+deck(t,v)+[2,3].map(l=>target(l,t)).join('')+paw(3,.7,0)+paw(2,.86,0)+[2,3].map(l=>foot(l,-9,K.cover.lv||0)).join('')+(K.cover.over?K.over(t,v,false):''))+g(540,372,1,-3,TO(0,0,K.cover.size||150,K.cover.txt,GOLD))};
