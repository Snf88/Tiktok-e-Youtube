// Pieces shared by the scenes of "In 1951, Priests Burned Santa" (16:9, 1920x1080). Loaded after assets/flat/lib.js.
const EXPRESSIVE = true;
const GROUND = 900;  // feet line used by most street scenes; captions sit below ~960

// ---------- small helpers ----------
const addHead = (s, extra) => s.replace(/<\/g><\/g>$/, extra + '</g></g>');      // draw into a person's head group
const grad = (id, a, b, vertical = true) => `<defs><linearGradient id="${id}" x1="0" y1="0" x2="${vertical ? 0 : 1}" y2="${vertical ? 1 : 0}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient></defs>`;
const sky = (a = '#1B2A4A', b = '#5A6F95', id = 'skyg') => grad(id, a, b) + `<rect width="${W}" height="${H}" fill="url(#${id})"/>`;
const ground = (y = GROUND, c = '#E9EEF2', c2 = '#C9D3DC') => `<rect y="${y}" width="${W}" height="${H - y + 800}" fill="${c}"/><rect y="${y}" width="${W}" height="14" fill="${c2}"/>`;
function place(id, x, y, s = 1, r = 0) { const g = $(id); if (g) g.setAttribute('transform', `translate(${x} ${y}) rotate(${r}) scale(${s})`); }
function opa(id, v) { const g = $(id); if (g) g.setAttribute('opacity', clamp(v)); }
// Slide-in: from (x0,y0) to (x1,y1) between a and a+d with an overshoot.
function slide(id, t, a, x0, y0, x1, y1, s = 1, d = .5) { const k = back(clamp((t - a) / d)); place(id, lerp(x0, x1, k), lerp(y0, y1, k), s); }
// Pop-in by scale around a point (the group is drawn around 0,0).
function pop(id, t, a, x, y, s = 1, r = 0) { const k = back(clamp((t - a) / .4)); const g = $(id); if (!g) return;
  g.setAttribute('opacity', clamp((t - a) / .15)); g.setAttribute('transform', `translate(${x} ${y}) rotate(${r}) scale(${(s * Math.max(.001, k)).toFixed(3)})`); }
// Path drawing: give the path pathLength="1" stroke-dasharray="1" and call draw(id,k).
function ink(id, k) { const e = $(id); if (e) e.setAttribute('stroke-dashoffset', 1 - clamp(k)); }
const glassesSvg = `<circle cx="10" cy="-96" r="8" fill="none" stroke="#1B1B1B" stroke-width="2.5"/><line x1="2" y1="-97" x2="-18" y2="-100" stroke="#1B1B1B" stroke-width="2.5"/>`;

// ---------- people ----------
const SANTA_HAT = `<path d="M-24 -110 Q-6 -158 30 -146 Q52 -138 50 -106 Q20 -118 -24 -110 Z" fill="#C8202A"/><circle cx="50" cy="-104" r="9" fill="#FFFFFF"/><rect x="-27" y="-116" width="54" height="13" rx="6" fill="#FFFFFF"/>`;
const BEARD = `<path d="M-10 -92 Q-16 -60 6 -50 Q26 -56 26 -90 Q22 -80 14 -80 Q6 -78 -10 -92 Z" fill="#FFFFFF"/><path d="M4 -84 Q11 -88 20 -84" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>`;
function santa(id, o = {}) {
  const belt = `<rect x="-23" y="-34" width="46" height="9" fill="#222"/><rect x="-6" y="-35" width="12" height="11" fill="none" stroke="${PAL.gold}" stroke-width="3"/><rect x="-3" y="-74" width="6" height="40" fill="#FFFFFF"/>`;
  return addHead(person(id, Object.assign({ coat: '#C8202A', trousers: '#A51A22', hat: 'none', front: belt }, o)), SANTA_HAT + BEARD);
}
// A priest in a black cassock with a white collar. o.glasses, o.hair, o.sash (tricolour), o.hat.
function priest(id, o = {}) {
  const collar = `<rect x="-8" y="-76" width="16" height="7" fill="#FFFFFF"/>` + (o.sash ? `<path d="M-22 -70 L22 -20 L22 -6 L-22 -56 Z" fill="#FFFFFF"/><path d="M-22 -70 L-8 -54 L-22 -40 Z" fill="#2D5DA8"/><path d="M22 -20 L22 -6 L8 -22 Z" fill="#D7263D"/>` : '') +
    [0, 1, 2, 3].map(i => `<circle cx="0" cy="${-60 + i * 22}" r="2.5" fill="#55555F"/>`).join('');
  const s = person(id, Object.assign({ coat: '#1E1F26', trousers: '#1E1F26', dress: true, hat: 'hair', hair: '#3A2A1E', front: collar }, o));
  return o.glasses ? addHead(s, glassesSvg) : s;
}
const kir = id => priest(id, { hair: '#ECECEC', glasses: true, sash: true, skin: '#EDC6A2' });
const nourissat = id => priest(id, { hair: '#2A1E16', glasses: true });
const bishop = (id, c = '#6A2A6E') => person(id, { coat: c, trousers: c, dress: true, hat: 'mitre', front: `<path d="M-6 -72 L6 -72 L4 6 L-4 6 Z" fill="${PAL.gold}"/>` });
const kidO = i => KID(i);
// A crowd of children (ids id0..idN-1) on a row; crowdPose bobs them, raises arms by `cheer` (0..1) and turns heads by `look`.
function crowd(id, n, x0, x1, y, s = 1.4, seed = 0) { let o = ''; for (let i = 0; i < n; i++) o += person(id + i, kidO(i + seed)); return o; }
function crowdPose(id, n, t, x0, x1, y, s = 1.4, o = {}) {
  for (let i = 0; i < n; i++) { const ph = i * 1.7, ch = o.cheer ? clamp(o.cheer * (.6 + .4 * Math.sin(t * 5 + ph))) : 0;
    pose(id + i, t, { x: lerp(x0, x1, n === 1 ? .5 : i / (n - 1)) + (i % 2 ? 12 : -12), y: y + (i % 3) * 16, scale: s * (1 - (i % 3) * .05), dir: o.dir ? o.dir : (i % 2 ? -1 : 1),
      walk: o.walk || 0, phase: ph, point: ch, look: (o.look || 0) + 4 * Math.sin(t * 1.3 + ph), shock: o.shock ? o.shock * (.7 + .3 * Math.sin(ph)) : 0,
      talk: o.talk ? .8 : 0, smile: o.smile || 0, angry: o.angry || 0 }); }
}

// ---------- the straw effigy and fire ----------
// Eight-foot straw Father Christmas, feet at (0,0), about 430 px tall at scale 1. burn(id,k) chars it.
const straw = (x, y, n = 5, len = 26, a0 = 0) => Array.from({ length: n }, (_, i) => { const a = (a0 + (i - n / 2) * 22) * Math.PI / 180;
  return `<line x1="${x}" y1="${y}" x2="${(x + len * Math.sin(a)).toFixed(1)}" y2="${(y + len * Math.cos(a)).toFixed(1)}" stroke="#E2C25A" stroke-width="5" stroke-linecap="round"/>`; }).join('');
const effigySvg = id => `<g id="${id}"><g class="ef">
  ${straw(-34, -4, 5, 24, 180)}${straw(34, -4, 5, 24, 180)}
  <rect class="ec" x="-52" y="-160" width="40" height="150" rx="14" fill="#B71F27"/><rect class="ec" x="12" y="-160" width="40" height="150" rx="14" fill="#B71F27"/>
  <path class="ec" d="M-80 -330 Q0 -360 80 -330 L92 -150 Q0 -128 -92 -150 Z" fill="#C8202A"/>
  <rect x="-92" y="-196" width="184" height="20" fill="#2A2020"/><rect class="et" x="-10" y="-330" width="20" height="134" fill="#F3EEE4"/>
  <g class="arm"><path class="ec" d="M-78 -318 L-170 -250 L-150 -226 L-70 -280 Z" fill="#C8202A"/>${straw(-160, -238, 6, 26, 230)}</g>
  <g class="arm"><path class="ec" d="M78 -318 L170 -250 L150 -226 L70 -280 Z" fill="#C8202A"/>${straw(160, -238, 6, 26, 130)}</g>
  ${straw(-20, -336, 6, 22, 0)}
  <circle cx="0" cy="-385" r="52" fill="#E8D2A8"/><path d="M-30 -394 l12 6 m-12 0 l12 -6 M18 -394 l12 6 m-12 0 l12 -6" stroke="#5A3A22" stroke-width="4"/>
  <circle cx="0" cy="-372" r="9" fill="#D9776A"/>
  <path class="eb" d="M-54 -380 Q-60 -300 0 -282 Q60 -300 54 -380 Q30 -350 0 -352 Q-30 -350 -54 -380 Z" fill="#FFFFFF"/>
  <path class="ec" d="M-56 -412 Q-20 -480 40 -470 Q86 -460 96 -404 Q30 -430 -56 -412 Z" fill="#C8202A"/><circle class="eb" cx="96" cy="-400" r="16" fill="#FFFFFF"/>
  <rect class="et" x="-60" y="-424" width="120" height="22" rx="11" fill="#F3EEE4"/></g></g>`;
function burn(id, k) { const g = $(id); if (!g) return; k = clamp(k);
  const mix = (a, b) => { const p = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16)); const A = p(a), B = p(b);
    return '#' + A.map((v, i) => Math.round(lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); };
  g.querySelectorAll('.ec').forEach(e => e.setAttribute('fill', mix('#C8202A', '#1A1414')));
  g.querySelectorAll('.eb,.et').forEach(e => e.setAttribute('opacity', 1 - k)); g.setAttribute('opacity', 1 - clamp((k - .85) / .15) * .85); }
// Flames: flamesSvg(id, n) once, flames(id, t, x, y, w, h) every frame (h = 0 hides them).
const flamesSvg = (id, n = 9) => `<g id="${id}">${Array.from({ length: n }, (_, i) => `<path class="fo" data-p="${i}" fill="${['#E2552D', '#F07A2A', '#C8202A'][i % 3]}"/>`).join('')}
  ${Array.from({ length: n }, (_, i) => `<path class="fi" data-p="${i}" fill="${i % 2 ? '#F2B632' : '#FFE08A'}"/>`).join('')}
  ${Array.from({ length: 18 }, (_, i) => `<circle class="emb" data-p="${i}" r="${3 + i % 3}" fill="#FFC24A"/>`).join('')}</g>`;
function flames(id, t, x, y, w, h) { const g = $(id); if (!g) return; const n = g.querySelectorAll('.fo').length;
  const tongue = (cx, hh, ww) => `M${cx - ww} ${y} Q${cx - ww * .9} ${y - hh * .55} ${cx + ww * .2 * Math.sin(t * 9 + cx)} ${y - hh} Q${cx + ww * .9} ${y - hh * .5} ${cx + ww} ${y} Z`;
  g.querySelectorAll('.fo').forEach(e => { const i = +e.dataset.p, cx = x - w / 2 + w * (i + .5) / n, f = .75 + .25 * Math.sin(t * 11 + i * 2.1) + .1 * Math.sin(t * 23 + i);
    e.setAttribute('d', h > 1 ? tongue(cx, h * f * (1 - .35 * Math.abs(i - (n - 1) / 2) / n), w / n * .9) : ''); });
  g.querySelectorAll('.fi').forEach(e => { const i = +e.dataset.p, cx = x - w / 2 + w * (i + .5) / n, f = .7 + .3 * Math.sin(t * 13 + i * 1.3);
    e.setAttribute('d', h > 1 ? tongue(cx, h * .55 * f, w / n * .5) : ''); });
  g.querySelectorAll('.emb').forEach(e => { const i = +e.dataset.p, k = (t * .7 + i / 18) % 1;
    e.setAttribute('cx', x + (((i * 97) % w) - w / 2) * .8 + 30 * Math.sin(t * 2 + i)); e.setAttribute('cy', y - h * .3 - k * h * 1.4); e.setAttribute('opacity', h > 1 ? (1 - k) : 0); }); }
// Smoke puffs rising from (x, y); k = amount 0..1.
const smokeSvg = (n = 12) => Array.from({ length: n }, (_, i) => `<circle class="sm" data-p="${i}" fill="${i % 2 ? '#3A3A42' : '#55555E'}"/>`).join('');
function smoke(t, x, y, k = 1, spread = 120) { const L = document.querySelectorAll('.sm'); L.forEach(e => { const i = +e.dataset.p, p = (t * .25 + i / L.length) % 1;
  e.setAttribute('cx', x + (((i * 53) % spread) - spread / 2) + p * 90 * Math.sin(i)); e.setAttribute('cy', y - p * 700); e.setAttribute('r', 30 + p * 110); e.setAttribute('opacity', k * .55 * (1 - p)); }); }

// ---------- places ----------
// Saint-Bénigne Cathedral, Dijon: Gothic front, two towers, and the tall spire of glazed Burgundy tiles. Base centre at (0,0).
const tiles = (x, y, w, h, c = ['#C9A23A', '#2F5E3A', '#8A2A22', '#1E1E24']) => { let s = ''; const d = 28;
  for (let r = 0; r * d < h; r++) for (let q = 0; q * d < w; q++) s += `<path d="M${x + q * d + d / 2} ${y + r * d} l${d / 2} ${d / 2} l${-d / 2} ${d / 2} l${-d / 2} ${-d / 2} Z" fill="${c[(q + r * 2) % 4]}"/>`; return s; };
const cathedralSvg = (id, stone = '#CDB892') => `<g id="${id}">
  <defs><clipPath id="${id}sp"><path d="M-46 -560 L0 -1010 L46 -560 Z"/></clipPath><clipPath id="${id}rf"><path d="M-270 -520 L0 -700 L270 -520 Z"/></clipPath></defs>
  <g clip-path="url(#${id}sp)">${tiles(-50, -1020, 100, 470)}</g><rect x="-50" y="-600" width="100" height="60" fill="#8E7A58"/>
  <path d="M-270 -520 L0 -700 L270 -520 Z" fill="#3E4250"/><g clip-path="url(#${id}rf)" opacity=".85">${tiles(-270, -700, 540, 180)}</g>
  <rect x="-260" y="-520" width="520" height="520" fill="${stone}"/>
  <rect x="-360" y="-700" width="170" height="700" fill="${stone}"/><rect x="190" y="-700" width="170" height="700" fill="${stone}"/>
  <rect x="-360" y="-700" width="170" height="700" fill="#000" opacity=".07"/>
  <path d="M-372 -700 L-275 -860 L-178 -700 Z" fill="#3E4250"/><path d="M178 -700 L275 -860 L372 -700 Z" fill="#3E4250"/>
  ${[-300, -250, 250, 300].map(x => `<path d="M${x - 16} -470 L${x - 16} -580 Q${x} -610 ${x + 16} -580 L${x + 16} -470 Z" fill="#2A2C38"/>`).join('')}
  <circle cx="0" cy="-390" r="86" fill="#8E7A58"/><circle cx="0" cy="-390" r="72" fill="#2A3C6A"/>
  ${Array.from({ length: 12 }, (_, i) => `<path class="rose" d="M0 -390 L${(70 * Math.cos(i * Math.PI / 6)).toFixed(1)} ${(-390 + 70 * Math.sin(i * Math.PI / 6)).toFixed(1)}" stroke="#8E7A58" stroke-width="6"/>`).join('')}
  <circle cx="0" cy="-390" r="22" fill="#C9A23A"/>
  <path d="M-130 0 L-130 -170 Q0 -310 130 -170 L130 0 Z" fill="#8E7A58"/><path d="M-100 0 L-100 -160 Q0 -270 100 -160 L100 0 Z" fill="#4A2E1E"/>
  <line x1="0" y1="-230" x2="0" y2="0" stroke="#2E1C12" stroke-width="6"/>
  ${[-200, 200].map(x => `<path d="M${x - 30} 0 L${x - 30} -120 Q${x} -170 ${x + 30} -120 L${x + 30} 0 Z" fill="#8E7A58"/>`).join('')}</g>`;
// Iron railings (spear tips) from x0 to x1, standing on y, height h.
const railings = (x0, x1, y, h = 150, c = '#1E2028') => { let s = `<rect x="${x0}" y="${y - h + 18}" width="${x1 - x0}" height="8" fill="${c}"/><rect x="${x0}" y="${y - 30}" width="${x1 - x0}" height="8" fill="${c}"/>`;
  for (let x = x0; x <= x1; x += 26) s += `<rect x="${x - 3}" y="${y - h}" width="6" height="${h}" fill="${c}"/><path d="M${x - 8} ${y - h} L${x} ${y - h - 20} L${x + 8} ${y - h} Z" fill="${c}"/>`; return s; };
// Dijon skyline with glazed-tile roofs and church spires, ground at y.
function dijon(y = GROUND, night = false) { let s = ''; const wall = night ? ['#59506A', '#4E4860', '#625874'] : ['#D8C3A0', '#CBB08A', '#E2CFAE'];
  for (let i = 0; i < 9; i++) { const x = i * 230 - 40, top = y - 300 - (i * 53 % 120);
    s += `<rect x="${x}" y="${top}" width="220" height="${y - top}" fill="${wall[i % 3]}"/><defs><clipPath id="rf${i}"><path d="M${x - 14} ${top} L${x + 110} ${top - 150} L${x + 234} ${top} Z"/></clipPath></defs>
      <path d="M${x - 14} ${top} L${x + 110} ${top - 150} L${x + 234} ${top} Z" fill="#3E4250"/>${i % 2 ? `<g clip-path="url(#rf${i})">${tiles(x - 14, top - 150, 250, 150)}</g>` : ''}
      ${[0, 1, 2].map(q => `<rect class="hw" data-p="${i * 3 + q}" x="${x + 26 + q * 66}" y="${top + 60}" width="40" height="60" fill="${night ? '#F2C14E' : '#5A6F8A'}"/>`).join('')}
      <rect x="${x + 90}" y="${y - 110}" width="44" height="110" rx="20" fill="#5A3A22"/>`; }
  s += `<path d="M1500 ${y - 520} L1530 ${y - 900} L1560 ${y - 520} Z" fill="#3E4250"/><rect x="1480" y="${y - 520}" width="100" height="220" fill="${wall[1]}"/>
    <path d="M300 ${y - 470} L320 ${y - 760} L340 ${y - 470} Z" fill="#3E4250"/><rect x="285" y="${y - 470}" width="70" height="170" fill="${wall[2]}"/>`;
  return s; }
// Dijon town hall (the old Palace of the Dukes): long stone front and the tall square tower. Base centre (0,0).
const townHallSvg = id => `<g id="${id}"><rect x="-150" y="-860" width="200" height="860" fill="#D2BE98"/><rect x="-170" y="-880" width="240" height="30" fill="#BCA57C"/>
  ${Array.from({ length: 8 }, (_, i) => `<rect x="${-166 + i * 30}" y="-910" width="18" height="34" fill="#BCA57C"/>`).join('')}
  ${[0, 1, 2, 3].map(i => `<rect x="-80" y="${-800 + i * 170}" width="60" height="90" rx="28" fill="#4A5670"/>`).join('')}
  <rect x="-760" y="-420" width="1520" height="420" fill="#E0CDA8"/><path d="M-790 -420 L-700 -560 L700 -560 L790 -420 Z" fill="#4A4E5C"/>
  ${Array.from({ length: 12 }, (_, i) => `<rect x="${-720 + i * 122}" y="-360" width="64" height="110" rx="4" fill="#4A5670"/><rect x="${-720 + i * 122}" y="-190" width="64" height="120" rx="4" fill="#4A5670"/>`).join('')}
  ${Array.from({ length: 7 }, (_, i) => `<rect x="${-640 + i * 200}" y="-600" width="60" height="60" fill="#E0CDA8"/><path d="M${-650 + i * 200} -600 L${-610 + i * 200} -640 L${-570 + i * 200} -600 Z" fill="#4A4E5C"/>`).join('')}
  <path d="M-110 0 L-110 -150 Q0 -230 110 -150 L110 0 Z" fill="#5A3A22"/><rect x="-30" y="-310" width="60" height="40" fill="#1E3A8A"/><rect x="-10" y="-310" width="20" height="40" fill="#F5F5F5"/><rect x="10" y="-310" width="20" height="40" fill="#D7263D"/></g>`;
// Shop window with a striped awning; inner = svg drawn inside (window spans x..x+w, y..y+h).
const shopWindow = (x, y, w, h, inner = '', c = '#2D5D8C') => `<rect x="${x - 20}" y="${y - 60}" width="${w + 40}" height="${h + 100}" fill="#E7D9BC"/>
  <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#FFF3CF"/>${inner}<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="#5A3A22" stroke-width="12"/>
  ${Array.from({ length: Math.ceil((w + 40) / 60) }, (_, i) => `<path d="M${x - 20 + i * 60} ${y - 60} l60 0 l0 40 q-30 22 -60 0 Z" fill="${i % 2 ? '#F5ECD7' : c}"/>`).join('')}`;
// Christmas tree, base at (0,0); lights twinkle with lights(t).
const treeSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-14" y="-40" width="28" height="40" fill="#6B4A2A"/>
  ${[0, 1, 2].map(i => `<path d="M${-120 + i * 26} ${-30 - i * 90} L0 ${-170 - i * 90} L${120 - i * 26} ${-30 - i * 90} Z" fill="${['#2E6B3A', '#357A42', '#3C8A4A'][i]}"/>`).join('')}
  <path d="M0 -330 l10 22 l24 2 l-18 16 l6 24 l-22 -12 l-22 12 l6 -24 l-18 -16 l24 -2 Z" fill="${PAL.gold}"/>
  ${Array.from({ length: 14 }, (_, i) => `<circle class="lt" data-p="${i}" cx="${((i * 53) % 160) - 80}" cy="${-60 - (i * 37) % 220}" r="8" fill="${['#E2552D', '#F2B632', '#5AB4E6', '#F5ECD7'][i % 4]}"/>`).join('')}</g>`;
function lights(t) { document.querySelectorAll('.lt').forEach(e => e.setAttribute('opacity', .35 + .65 * (Math.sin(t * 4 + +e.dataset.p * 1.9) > 0 ? 1 : .2))); }
// Nativity: stable, manger, baby with a halo. Centre base (0,0).
const nativitySvg = id => `<g id="${id}"><path d="M-260 0 L-260 -260 L0 -380 L260 -260 L260 0 Z" fill="#8A6A45"/><path d="M-290 -250 L0 -400 L290 -250" stroke="#5A3A22" stroke-width="26" fill="none" stroke-linecap="round"/>
  <path d="M-200 0 L-200 -230 L200 -230 L200 0 Z" fill="#3E2C1E"/><path d="M-120 -10 L-90 -90 L90 -90 L120 -10 Z" fill="#B08A4A"/>${straw(-60, -92, 7, 30, 180)}${straw(50, -92, 7, 30, 180)}
  <circle class="halo" cx="0" cy="-118" r="44" fill="#F2B632" opacity=".55"/><ellipse cx="0" cy="-100" rx="54" ry="22" fill="#F5ECD7"/><circle cx="-34" cy="-110" r="20" fill="${PAL.skin}"/>
  <path d="M0 -560 l14 34 l36 3 l-27 24 l8 36 l-31 -19 l-31 19 l8 -36 l-27 -24 l36 -3 Z" fill="${PAL.gold}"/></g>`;
// Newspaper front page, centred on (0,0). lines = headline lines (big type).
const newspaperSvg = (id, mast, lines, w = 900, h = 640, size = 62) => `<g id="${id}"><rect x="${-w / 2 + 14}" y="${-h / 2 + 14}" width="${w}" height="${h}" fill="#000" opacity=".25"/>
  <rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" fill="#F4EEDD"/><text x="0" y="${-h / 2 + 92}" text-anchor="middle" font-family="Georgia, serif" font-weight="bold" font-size="84" fill="#1B1B1B">${mast}</text>
  <rect x="${-w / 2 + 30}" y="${-h / 2 + 116}" width="${w - 60}" height="6" fill="#1B1B1B"/>
  ${lines.map((l, i) => `<text x="0" y="${-h / 2 + 200 + i * (size * 1.1)}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="#1B1B1B">${l}</text>`).join('')}
  ${Array.from({ length: 9 }, (_, i) => `<rect x="${-w / 2 + 40 + (i % 3) * (w - 80) / 3}" y="${-h / 2 + 230 + lines.length * size * 1.1 + Math.floor(i / 3) * 36}" width="${(w - 80) / 3 - 30}" height="12" fill="#9A9488"/>`).join('')}</g>`;
// Spin-in for a newspaper (classic film effect): from small and turning to full size between a and a+d.
function spinIn(id, t, a, x, y, s = 1, d = .8) { const k = ease(clamp((t - a) / d)); const g = $(id); if (!g) return;
  g.setAttribute('opacity', clamp((t - a) / .1)); g.setAttribute('transform', `translate(${x} ${y}) rotate(${(1 - k) * 720 + 3 * Math.sin(t)}) scale(${(.05 + .95 * k) * s})`); }
// Speech bubble with text, tail pointing down-left to (0,0); pop it with pop(id, t, a, x, y).
const bubbleSvg = (id, text, size = 54, c = '#FFFFFF') => { const w = text.length * size * .52 + 70, h = size * 1.7;
  return `<g id="${id}" opacity="0"><path d="M0 0 L40 -40 L${-w / 2 + 40} -40 Q${-w / 2 + 10} -40 ${-w / 2 + 10} ${-40 - h / 2} L${-w / 2 + 10} ${-40 - h} L${w / 2} ${-40 - h} L${w / 2} -40 L70 -40 Z" fill="${c}" stroke="${PAL.ink}" stroke-width="6" stroke-linejoin="round" transform="translate(${w / 2 - 60} 0)"/>
  <text x="${w / 2 - 60 + 60 - 25}" y="${-40 - h / 2 + size * .36}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="${PAL.ink}">${text}</text></g>`; };
// Map of the North Atlantic: America on the left, Europe on the right (flat shapes, not to scale).
const atlanticSvg = (id, sea = '#2E6E9E', land = '#E3D3A8') => `<g id="${id}"><rect width="${W}" height="${H}" fill="${sea}"/>
  ${Array.from({ length: 8 }, (_, i) => `<path d="M${i * 260 - 60} ${200 + (i * 131) % 600} q40 -16 80 0 q40 16 80 0" stroke="#5A93C0" stroke-width="5" fill="none"/>`).join('')}
  <path d="M-40 60 L380 40 Q470 140 420 260 L520 330 Q470 420 380 430 L330 560 Q260 660 300 760 L240 900 Q150 1000 -40 1080 Z" fill="${land}"/>
  <path d="M1960 40 L1500 60 Q1420 120 1460 200 L1380 240 Q1340 330 1420 380 L1360 470 Q1300 560 1400 620 L1480 600 L1520 700 Q1600 760 1700 700 L1960 720 Z" fill="${land}"/>
  <path d="M1250 120 Q1300 70 1370 110 Q1360 200 1300 230 Q1240 200 1250 120 Z" fill="${land}"/>
  <text x="170" y="350" font-family="Anton, Impact, sans-serif" font-size="70" fill="#8A7A52">USA</text><text x="1580" y="470" font-family="Anton, Impact, sans-serif" font-size="70" fill="#8A7A52">FRANCE</text></g>`;
// Cargo crate with stencil text, base centre (0,0).
const crateSvg = (txt, c = '#B08A4A') => `<rect x="-70" y="-120" width="140" height="120" fill="${c}"/><path d="M-70 -120 L70 0 M70 -120 L-70 0" stroke="#7A5A32" stroke-width="8"/><rect x="-70" y="-120" width="140" height="120" fill="none" stroke="#7A5A32" stroke-width="8"/>
  <rect x="-50" y="-78" width="100" height="36" fill="${c}"/><text x="0" y="-48" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="34" fill="#2A1E12">${txt}</text>`;
// A generic cola bottle (no brand), base (0,0).
const bottleSvg = (s = 1) => `<g transform="scale(${s})"><path d="M-14 -200 L14 -200 L16 -150 Q34 -120 30 -60 Q36 -30 30 0 L-30 0 Q-36 -30 -30 -60 Q-34 -120 -16 -150 Z" fill="#3A1A10"/><rect x="-16" y="-212" width="32" height="14" rx="3" fill="#C8202A"/>
  <rect x="-31" y="-92" width="62" height="34" fill="#C8202A"/><path d="M-22 -78 Q0 -90 22 -74" stroke="#FFFFFF" stroke-width="5" fill="none"/><path d="M-6 -190 L-6 -150" stroke="#FFFFFF" stroke-width="5" opacity=".35"/></g>`;
// Reindeer (facing right, hooves at 0,0) and sleigh. sleighTeam(t, x, y, s) flies the whole team.
const reindeerSvg = (id, nose = '#3A2A1E') => `<g id="${id}"><g class="rl1"><rect x="-56" y="-60" width="10" height="62" rx="5" fill="#6B4A2A"/></g><g class="rl2"><rect x="36" y="-60" width="10" height="62" rx="5" fill="#6B4A2A"/></g>
  <ellipse cx="0" cy="-80" rx="70" ry="34" fill="#8A6040"/><path d="M50 -96 L76 -150 L96 -140 L76 -90 Z" fill="#8A6040"/><ellipse cx="96" cy="-152" rx="28" ry="18" fill="#8A6040"/><circle cx="120" cy="-150" r="7" fill="${nose}"/>
  <path d="M84 -166 L72 -210 M78 -192 L60 -200 M92 -168 L100 -214 M98 -196 L114 -206" stroke="#5A3A22" stroke-width="6" stroke-linecap="round"/><circle cx="100" cy="-158" r="3.5" fill="#1B1B1B"/></g>`;
const sleighSvg = id => `<g id="${id}"><path d="M-130 -30 L-140 -140 Q-120 -150 -100 -130 L-90 -80 L90 -80 Q130 -80 130 -30 Z" fill="#B71F27"/><path d="M-150 0 L140 0 Q170 0 170 -30" stroke="${PAL.gold}" stroke-width="10" fill="none"/>
  <path d="M-110 -30 L-110 0 M100 -30 L100 0" stroke="${PAL.gold}" stroke-width="8"/><path d="M-90 -80 Q-60 -150 10 -130 L40 -80 Z" fill="#8A5A2A"/></g>`;
function sleighTeam(t, x, y, s = 1, n = 4) {
  place('sleigh', x, y, s, -4 + 2 * Math.sin(t * 3));
  for (let i = 0; i < n; i++) { const g = $('rd' + i); if (!g) continue; const bob = 10 * Math.sin(t * 8 + i);
    g.setAttribute('transform', `translate(${x + (220 + i * 170) * s} ${y - 30 * s + bob - i * 22 * s}) scale(${s})`);
    g.querySelector('.rl1').setAttribute('transform', `rotate(${30 * Math.sin(t * 8 + i)} -51 -60)`); g.querySelector('.rl2').setAttribute('transform', `rotate(${-30 * Math.sin(t * 8 + i)} 41 -60)`); } }
// Desk with a typewriter (front view, base centre 0,0).
const deskSvg = id => `<g id="${id}"><rect x="-320" y="-200" width="640" height="34" fill="#6B4A2A"/><rect x="-300" y="-166" width="40" height="166" fill="#5A3A22"/><rect x="260" y="-166" width="40" height="166" fill="#5A3A22"/>
  <path d="M-110 -200 L110 -200 L90 -290 L-90 -290 Z" fill="#2E3238"/><rect x="-70" y="-340" width="140" height="70" fill="#F4EEDD"/><g class="tw">${Array.from({ length: 4 }, (_, i) => `<rect class="tl" data-p="${i}" x="-56" y="${-330 + i * 14}" width="${70 + (i * 23) % 40}" height="6" fill="#5A5A5A"/>`).join('')}</g>
  ${Array.from({ length: 10 }, (_, i) => `<circle class="key" data-p="${i}" cx="${-80 + i * 18}" cy="${-230 + (i % 2) * 18}" r="7" fill="#C9C2B0"/>`).join('')}</g>`;
function typing(t) { document.querySelectorAll('.key').forEach(e => { const i = +e.dataset.p; e.setAttribute('transform', `translate(0 ${Math.floor(t * 9 + i * 3.3) % 5 === 0 ? 5 : 0})`); });
  document.querySelectorAll('.tl').forEach(e => e.setAttribute('opacity', fade(t, +e.dataset.p * .8, .2))); }
// Stack of books, base (0,0).
const booksSvg = (x, y) => `<g transform="translate(${x} ${y})">${['#8A2A22', '#2D5D8C', '#2F5E3A', '#C9A23A', '#5A3A6A'].map((c, i) => `<rect x="${-80 + (i % 2) * 10}" y="${-30 - i * 30}" width="${160 - (i % 3) * 14}" height="28" rx="4" fill="${c}"/>`).join('')}</g>`;
// Big question mark that wobbles, centred (0,0).
const qmarkSvg = (id, c = PAL.gold) => `<g id="${id}"><text x="0" y="110" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="320" fill="${c}" stroke="${PAL.ink}" stroke-width="12" paint-order="stroke">?</text></g>`;
// Spotlight cone from the top at x, to a pool of light on the ground.
const spotSvg = (id, x, y = GROUND, w = 300) => `<g id="${id}"><path d="M${x - 40} -20 L${x + 40} -20 L${x + w / 2} ${y} L${x - w / 2} ${y} Z" fill="#FFF3C4" opacity=".22"/><ellipse cx="${x}" cy="${y}" rx="${w / 2}" ry="34" fill="#FFF3C4" opacity=".35"/></g>`;
// Confetti burst: confettiSvg(n) once, confetti(t, t0, x, y) every frame.
const confettiSvg = (n = 40) => Array.from({ length: n }, (_, i) => `<rect class="cf" data-p="${i}" width="16" height="10" fill="${['#E2552D', '#F2B632', '#5AB4E6', '#F5ECD7', '#3C8A4A'][i % 5]}"/>`).join('');
function confetti(t, t0, x, y) { document.querySelectorAll('.cf').forEach(e => { const i = +e.dataset.p, k = Math.max(0, t - t0), a = i * 2.39, v = 500 + (i * 37) % 400;
  e.setAttribute('transform', `translate(${x + Math.cos(a) * v * k * .9} ${y + Math.sin(a) * v * k * .6 - 600 * k + 520 * k * k}) rotate(${k * 400 + i * 30})`); e.setAttribute('opacity', t < t0 ? 0 : clamp(2.5 - k)); }); }
// Calendar page (flip with calFlip): shows `top` (e.g. SUN) above a big number.
const calendarSvg = (id, mon, day, col = '#C8202A') => `<g id="${id}"><rect x="-150" y="-180" width="300" height="340" rx="16" fill="#F5ECD7"/><rect x="-150" y="-180" width="300" height="90" rx="16" fill="${col}"/>
  <text x="0" y="-115" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="60" fill="#FFFFFF">${mon}</text><text x="0" y="100" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="180" fill="${PAL.ink}">${day}</text></g>`;
// Wine glass with kir (white wine + blackcurrant): fill k 0..1 goes from pale gold to deep pink-purple.
const kirGlassSvg = id => `<g id="${id}"><defs><clipPath id="${id}c"><path d="M-60 -260 L60 -260 Q64 -170 0 -140 Q-64 -170 -60 -260 Z"/></clipPath></defs>
  <g clip-path="url(#${id}c)"><rect class="liq" x="-70" y="-230" width="140" height="100" fill="#E9D27A"/></g>
  <path d="M-60 -260 L60 -260 Q64 -170 0 -140 Q-64 -170 -60 -260 Z" fill="#FFFFFF" fill-opacity=".18" stroke="#FFFFFF" stroke-width="5"/><rect x="-4" y="-140" width="8" height="120" fill="#FFFFFF" opacity=".8"/><ellipse cx="0" cy="-18" rx="50" ry="10" fill="#FFFFFF" opacity=".8"/></g>`;
function kirFill(id, k, level = 1) { const e = document.querySelector(`#${id} .liq`); if (!e) return; const c = k < .5 ? lerp(0, 1, k * 2) : 1;
  const A = [233, 210, 122], B = [140, 30, 70]; e.setAttribute('fill', `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], ease(k)))).join(',')})`);
  e.setAttribute('y', -150 - 100 * level); e.setAttribute('height', 100 * level + 10); }
// Old wooden radio, base (0,0).
const radioSvg = id => `<g id="${id}"><rect x="-150" y="-200" width="300" height="200" rx="40" fill="#8A5A2A"/><rect x="-120" y="-170" width="150" height="140" rx="20" fill="#D9C08A"/>
  ${[0, 1, 2, 3, 4].map(i => `<rect x="-110" y="${-160 + i * 26}" width="130" height="6" fill="#8A6A3A"/>`).join('')}<circle cx="80" cy="-140" r="24" fill="#5A3A1A"/><circle cx="80" cy="-70" r="24" fill="#5A3A1A"/></g>`;
// Teleprinter (news wire), base (0,0); paper grows with k.
const teletypeSvg = id => `<g id="${id}"><rect x="-180" y="-170" width="360" height="170" rx="18" fill="#5E6B6E"/><rect x="-200" y="-40" width="400" height="40" rx="10" fill="#4A5558"/>
  <rect class="tape" x="-90" y="-170" width="180" height="0" fill="#F4EEDD"/>${Array.from({ length: 6 }, (_, i) => `<rect class="tline" data-p="${i}" x="-74" width="${100 + (i * 29) % 50}" height="8" fill="#6A6A6A"/>`).join('')}
  <text x="0" y="-80" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="44" fill="#F2B632">AP</text></g>`;
function teletype(id, t, k) { const g = $(id); if (!g) return; const h = 420 * clamp(k); const tp = g.querySelector('.tape'); tp.setAttribute('y', -170 - h); tp.setAttribute('height', h);
  g.querySelectorAll('.tline').forEach(e => { const i = +e.dataset.p, y = -190 - i * 50; e.setAttribute('y', y); e.setAttribute('opacity', -y - 170 < h - 10 ? 1 : 0); }); }
// Television set (1950s), base (0,0); screen content via id+'s' group drawn inside a 240x180 screen at (-150,-250).
const tvSvg = (id, inner = '') => `<g id="${id}"><rect x="-190" y="-290" width="380" height="270" rx="30" fill="#6B4A2A"/><rect x="-160" y="-260" width="260" height="200" rx="24" fill="#22303A"/>
  <g clip-path="inset(0)">${inner}</g><circle cx="140" cy="-220" r="16" fill="#C9A23A"/><circle cx="140" cy="-160" r="16" fill="#C9A23A"/><path d="M-60 -290 L-110 -380 M40 -290 L90 -380" stroke="#2A2A2A" stroke-width="6"/><rect x="-150" y="-20" width="20" height="20" fill="#4A3A2A"/><rect x="130" y="-20" width="20" height="20" fill="#4A3A2A"/></g>`;
// A firefighter's brass helmet (1950s French sapeur-pompier style), drawn on the head.
const FIRE_HELMET = `<path d="M-26 -104 Q-26 -140 0 -142 Q26 -140 26 -104 Z" fill="#D9A93A"/><path d="M-4 -150 Q0 -160 4 -150 L4 -104 L-4 -104 Z" fill="#B8862A"/><rect x="-32" y="-108" width="64" height="8" rx="4" fill="#B8862A"/>`;
const firefighter = id => addHead(person(id, { coat: '#1E2A4A', trousers: '#1E2A4A', hat: 'none', front: `<rect x="-22" y="-40" width="44" height="8" fill="#C8202A"/>` }), FIRE_HELMET);
// Generic simple mask (not a copy of any real sacred design): a coloured rounded board with eyes, for the katchina comparison.
const maskSvg = (c1, c2) => `<rect x="-30" y="-150" width="60" height="70" rx="14" fill="${c1}"/><rect x="-30" y="-122" width="60" height="12" fill="${c2}"/><rect x="-18" y="-138" width="12" height="8" fill="#1B1B1B"/><rect x="6" y="-138" width="12" height="8" fill="#1B1B1B"/>
  <path d="M-30 -150 L-44 -170 M30 -150 L44 -170 M0 -150 L0 -176" stroke="${c2}" stroke-width="6" stroke-linecap="round"/>`;
const masked = (id, c1, c2, coat) => addHead(person(id, { coat, trousers: '#5A3A22', hat: 'none' }), maskSvg(c1, c2));
// Sunbeams behind something important (rotate slowly with rays(id,t)).
const raysSvg = (id, x, y, n = 16, r = 900, c = '#FFF3C4', o = .18) => `<g id="${id}" transform="translate(${x} ${y})">${Array.from({ length: n }, (_, i) => { const a = i * 2 * Math.PI / n, b = a + Math.PI / n * .6;
  return `<path d="M0 0 L${(r * Math.cos(a)).toFixed(0)} ${(r * Math.sin(a)).toFixed(0)} L${(r * Math.cos(b)).toFixed(0)} ${(r * Math.sin(b)).toFixed(0)} Z" fill="${c}" opacity="${o}"/>`; }).join('')}</g>`;
function rays(id, t, x, y) { const g = $(id); if (g) g.setAttribute('transform', `translate(${x} ${y}) rotate(${t * 8})`); }
// Interior wall with a window and floor, for indoor scenes.
const room = (wall = '#C9B79A', floor = '#8A6A45', y = 820) => `<rect width="${W}" height="${y}" fill="${wall}"/><rect y="${y}" width="${W}" height="${H - y}" fill="${floor}"/><rect y="${y - 16}" width="${W}" height="16" fill="#6B4A2A"/>`;
// Card with a quote, centred (0,0).
const quoteSvg = (id, lines, who = '', size = 66, w = 1400) => { const h = lines.length * size * 1.25 + (who ? 140 : 90);
  return `<g id="${id}" opacity="0"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="22" fill="${PAL.cream}" stroke="${PAL.ink}" stroke-width="10"/>
  <text x="${-w / 2 + 40}" y="${-h / 2 + 120}" font-family="Georgia, serif" font-size="180" fill="${PAL.red}" opacity=".5">“</text>
  ${lines.map((l, i) => `<text x="0" y="${-h / 2 + 90 + i * size * 1.25}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="${PAL.ink}">${l}</text>`).join('')}
  ${who ? `<text x="${w / 2 - 50}" y="${h / 2 - 40}" text-anchor="end" font-family="Georgia, serif" font-style="italic" font-size="40" fill="#5A4A3A">${who}</text>` : ''}</g>`; };
