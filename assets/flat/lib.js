// Shared pieces for style B (flat 2D vector) scenes. Every scene defines draw(t, T).
// W and H (page size) are defined before this file runs.
const $ = id => document.getElementById(id);
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = x => { x = clamp(x); return x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; };
const back = x => { x = clamp(x); const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const fade = (t, a, d = .35) => clamp((t - a) / d);           // 0 -> 1 starting at a
const span = (t, a, b, d = .35) => fade(t, a, d) * (1 - fade(t, b, d)); // in at a, out at b
const lerp = (a, b, k) => a + (b - a) * k;
const svg = (w = W, h = H) => `<svg id="svgroot" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg">`;
const PAL = { ink: '#0E1A2B', gold: '#F2B632', red: '#E2552D', cream: '#F5ECD7', skin: '#F0C9A0', skin2: '#C98E62', blue: '#2D5D8C' };

// Wavy band (sea, hills). Returns a path d string.
function wave(y, amp, len, ph, w = W, h = H) {
  let d = `M0 ${h} L0 ${y}`;
  for (let x = 0; x <= w; x += 20) d += ` L${x} ${(y + amp * Math.sin(x / len * 2 * Math.PI + ph)).toFixed(1)}`;
  return d + ` L${w} ${h} Z`;
}
function stars(n = 40, maxY = 500) {
  let s = '';
  for (let i = 0; i < n; i++) s += `<circle class="st" data-p="${i}" cx="${(i * 277) % W}" cy="${(i * 131) % maxY}" r="${1 + i % 3}" fill="${PAL.cream}"/>`;
  return s;
}
function twinkle(t) { document.querySelectorAll('.st').forEach(s => s.setAttribute('opacity', .35 + .65 * Math.abs(Math.sin(t * 1.5 + +s.dataset.p)))); }

// A person. o: {coat, trousers, skin, hat: 'none'|'cap'|'top'|'crown'|'bonnet'|'hood'|'hair', hatColor, hair, dress, scale}
//   Props that move with the body (20 Dec 2026): hold = svg in the front hand (drawn with the hand at 0,0 and the arm hanging along +y,
//   so raising the arm swings it), back = svg behind the body (a bow across the back), front = svg over the body under the front arm
//   (bagpipes under the arm), helmet: 'helmet' hat.
function person(id, o = {}) {
  const c = Object.assign({ coat: '#3E4C5E', trousers: '#22262F', skin: PAL.skin, hat: 'hair', hatColor: '#2B2B2B', hair: '#3A2A1E', dress: false }, o);
  const legs = c.dress ? '' : `<g class="legL"><path class="lp" data-x="-6" d="M-6 0 L-6 25 L-6 50" stroke="${c.trousers}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g>
    <g class="legR"><path class="lp" data-x="6" d="M6 0 L6 25 L6 50" stroke="${c.trousers}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g>`;
  const body = c.dress ? `<path d="M-20 -72 Q0 -80 20 -72 L34 50 L-34 50 Z" fill="${c.coat}"/>`
                       : `<rect x="-22" y="-74" width="44" height="80" rx="15" fill="${c.coat}"/>`;
  const hats = {
    none: '', hair: `<path d="M-23 -96 Q-22 -124 0 -124 Q22 -124 23 -96 Q12 -110 -23 -96 Z" fill="${c.hair}"/>`,
    cap: `<path d="M-24 -106 Q0 -132 24 -106 Z" fill="${c.hatColor}"/><rect x="-24" y="-109" width="52" height="7" rx="3" fill="${c.hatColor}"/>`,
    top: `<rect x="-17" y="-160" width="34" height="48" rx="3" fill="${c.hatColor}"/><rect x="-28" y="-116" width="56" height="8" rx="4" fill="${c.hatColor}"/>`,
    crown: `<path d="M-20 -112 L-20 -140 L-10 -126 L0 -144 L10 -126 L20 -140 L20 -112 Z" fill="${PAL.gold}"/>`,
    bonnet: `<path d="M-28 -92 Q-28 -132 0 -132 Q28 -132 28 -92 Q14 -118 -28 -92 Z" fill="${c.hatColor}"/>`,
    mitre: `<path d="M-20 -114 L-20 -150 Q0 -176 20 -150 L20 -114 Z" fill="${PAL.cream}"/><rect x="-4" y="-160" width="8" height="46" fill="${PAL.gold}"/>`,
    helmet: `<path d="M-30 -100 Q-28 -132 0 -132 Q28 -132 30 -100 Z" fill="${c.hatColor}"/><rect x="-36" y="-104" width="72" height="8" rx="4" fill="${c.hatColor}"/>`,
    beret: `<path d="M-26 -108 Q-30 -128 2 -130 Q30 -128 26 -110 Q0 -102 -26 -108 Z" fill="${c.hatColor}"/>`,
    hood: `<path d="M-30 -70 Q-34 -134 0 -136 Q34 -134 30 -70 Q20 -112 0 -114 Q-20 -112 -30 -70 Z" fill="${c.hatColor}"/>`,
  };
  return `<g id="${id}">${c.back ? `<g class="back">${c.back}</g>` : ''}${legs}
    <g class="armB"><line x1="0" y1="-62" x2="0" y2="-18" stroke="${c.coat}" stroke-width="12" stroke-linecap="round" opacity=".75"/></g>
    ${body}${c.front ? `<g class="front">${c.front}</g>` : ''}
    <g class="armF"><line x1="0" y1="-62" x2="0" y2="-18" stroke="${c.coat}" stroke-width="12" stroke-linecap="round"/>${c.hold ? `<g class="held" transform="translate(0 -14)">${c.hold}</g>` : ''}<circle cx="0" cy="-14" r="7" fill="${c.skin}"/></g>
    <g class="head"><circle cx="0" cy="-96" r="23" fill="${c.skin}"/>${hats[c.hat] || ''}
      <path class="brow" d="M4 -106 L16 -107" stroke="#1B1B1B" stroke-width="3.5" stroke-linecap="round" opacity="0"/><circle class="eye" cx="10" cy="-96" r="3.5" fill="#1B1B1B"/><path class="mouth" d="M6 -84 Q11 -82 15 -85" stroke="#1B1B1B" stroke-width="2.5" fill="none"/></g></g>`;
}
// Pose a person. p: {x, y, dir (1 right / -1 left), scale, walk (steps per second, 0 = stand), phase, point (0..1 raises front arm), look (deg), shock (0..1),
//   crouch (0..1: knees bend forward and the body drops, feet stay on the same ground line y + 50*scale)}
function pose(id, t, p) {
  const g = $(id); if (!g) return;
  const q = Object.assign({ dir: 1, scale: 1, walk: 0, phase: 0, point: 0, look: 0, shock: 0, crouch: 0 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? 26 * Math.sin(c) : 0;
  const breathe = 1.5 * Math.sin(t * 2.2 + q.phase), drop = 22 * clamp(q.crouch);
  g.setAttribute('transform', `translate(${q.x} ${q.y + drop * q.scale - (q.walk ? 3 * Math.abs(Math.sin(c)) : 0)}) scale(${q.dir * q.scale} ${q.scale})`);
  const L = 50 - drop, knee = Math.sqrt(Math.max(0, 625 - L * L / 4)); // two 25-long segments, hip to foot = L
  g.querySelectorAll('.lp').forEach(e => { const x = +e.dataset.x; e.setAttribute('d', `M${x} 0 L${(x + knee).toFixed(1)} ${(L / 2).toFixed(1)} L${x} ${L.toFixed(1)}`); });
  const set = (cls, tr) => { const e = g.querySelector('.' + cls); if (e) e.setAttribute('transform', tr); };
  set('legL', `rotate(${sw})`); set('legR', `rotate(${-sw})`);
  const arm = -sw * .8 - q.point * 120 - q.shock * 150;
  set('armF', `rotate(${arm} 0 -62)`); set('armB', `rotate(${sw * .8 + q.shock * 150} 0 -62)`);
  set('head', `rotate(${q.look + breathe + 2 * Math.sin(c / 2)} 0 -96) translate(0 ${-q.shock * 4})`);
  const eye = g.querySelector('.eye'); if (eye) eye.setAttribute('r', (Math.floor(t * 10 + q.phase * 7) % 41 === 0) ? .8 : 3.5 + q.shock * 1.5);
  const m = g.querySelector('.mouth'); if (m) m.setAttribute('d', q.shock > .3 ? 'M7 -86 Q11 -78 15 -86 Q11 -82 7 -86' : 'M6 -84 Q11 -82 15 -85');
  // Expressive faces (`const EXPRESSIVE = true` in a scene): brows that rise with shock and drop with anger, a mouth that
  // talks (p.talk 0..1) or smiles (p.smile 0..1), and bigger eyes. Scenes without EXPRESSIVE look exactly as before.
  if (typeof EXPRESSIVE !== 'undefined' && EXPRESSIVE) {
    const b = g.querySelector('.brow'), up = 6 * q.shock - 4 * (q.angry || 0);
    if (b) { b.setAttribute('opacity', 1); b.setAttribute('d', `M3 ${-106 - up + 3 * (q.angry || 0)} L17 ${-107 - up - 3 * (q.angry || 0)}`); }
    if (eye && eye.getAttribute('r') !== '0.8') eye.setAttribute('r', 4.5 + q.shock * 2);
    if (m && q.shock <= .3) { const o = (q.talk || 0) * Math.abs(Math.sin(t * 11 + q.phase)) * 7, sm = (q.smile || 0) * 5;
      m.setAttribute('d', o > .5 ? `M6 -85 Q11 ${-85 + o * 1.4} 16 -85 Q11 ${-85 + o * .4} 6 -85` : `M5 -85 Q11 ${-82 + sm} 16 ${-86}`); }
  }
}
// Big date or label that pops in (y = centre). Returns svg; animate with popLabel.
function label(id, text, x, y, size = 110, color = PAL.gold, box = true) {
  size = Math.min(size, (W - 140) / (text.length * .52));  // longer translated labels shrink to fit the width
  const w = text.length * size * .52 + 80, h = size * 1.3;
  return `<g id="${id}" opacity="0">${box ? `<rect x="${x - w / 2}" y="${y - h / 2}" width="${w}" height="${h}" rx="20" fill="${PAL.ink}" stroke="${color}" stroke-width="9"/>` : ''}
    <text x="${x}" y="${y + size * .36}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="${color}" ${box ? '' : `stroke="${PAL.ink}" stroke-width="7" paint-order="stroke"`}>${text}</text></g>`;
}
function popLabel(id, t, a, b = 1e9) {
  const g = $(id); if (!g) return; const k = span(t, a, b, .3);
  const bb = g.getBBox(), cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2, s = .6 + .4 * back(fade(t, a, .4));
  g.setAttribute('opacity', k); g.setAttribute('transform', `translate(${cx} ${cy}) scale(${s}) translate(${-cx} ${-cy})`);
}
// Counter text that runs from a to b between t0 and t1.
function count(id, t, t0, t1, a, b, fmt = v => Math.round(v).toLocaleString(typeof LOCALE === 'undefined' ? 'en-US' : LOCALE)) { const e = $(id); if (e) e.textContent = fmt(lerp(a, b, ease((t - t0) / (t1 - t0)))); }
// Gentle camera: wrap the scene in <g id="cam"> and call cam(t,T,{zoom, x, y}).
function cam(t, T, o = {}) { const g = $('cam'); if (!g) return; const k = ease(t / T), r = recut(t, T), z = (1 + (o.zoom || .06) * k) * r.z;
  g.setAttribute('transform', `translate(${W / 2 + (o.x || 0) * k + r.x} ${H / 2 + (o.y || 0) * k + r.y}) scale(${z}) translate(${-W / 2} ${-H / 2})`); }
// Faster cuts (20 Dec 2026, owner approved "improve the animation"): with `const RECUT = true` in a scene, the camera
// reframes every ~2.4 s (wide, close on the left, close on the right...), a quick 0.15 s move, so the picture changes
// every 2-3 s instead of every ~6 s. Only the art inside #cam moves; labels stay put. Scenes without RECUT are unchanged.
const RECUT_SHOTS = [{ z: 1, x: 0, y: 0 }, { z: 1.22, x: 120, y: 60 }, { z: 1.14, x: -110, y: -30 }, { z: 1.28, x: -40, y: 110 }];
function recut(t, T) {
  if (typeof RECUT === 'undefined' || !RECUT) return { z: 1, x: 0, y: 0 };
  const L = typeof RECUT === 'number' ? RECUT : 2.4, i = Math.floor(t / L), k = ease(clamp((t - i * L) / .15));
  const a = RECUT_SHOTS[Math.max(0, i - 1) % RECUT_SHOTS.length], b = RECUT_SHOTS[i % RECUT_SHOTS.length];
  const pick = (T && t > T - .6) ? RECUT_SHOTS[0] : null;  // the last 0.6 s go back wide, so the next cut (and the loop seam) match
  const e = pick ? ease(clamp((t - (T - .6)) / .15)) : 0, w = (p, q) => i === 0 ? b[p] : lerp(a[p], b[p], k);
  return { z: lerp(w('z'), 1, e), x: lerp(w('x'), 0, e), y: lerp(w('y'), 0, e) };
}
// Sparkle on a gem: returns svg of 4-point star; animate with opacity/scale.
const sparkle = (id, x, y, r = 30, color = '#FFFFFF') => `<path id="${id}" d="M${x} ${y - r} Q${x + r * .15} ${y - r * .15} ${x + r} ${y} Q${x + r * .15} ${y + r * .15} ${x} ${y + r} Q${x - r * .15} ${y + r * .15} ${x - r} ${y} Q${x - r * .15} ${y - r * .15} ${x} ${y - r} Z" fill="${color}"/>`;
function twinkleAt(id, t, ph = 0) { const e = $(id); if (!e) return; const b = e.getBBox(), cx = b.x + b.width / 2, cy = b.y + b.height / 2, s = Math.max(0, Math.sin(t * 3 + ph));
  e.setAttribute('transform', `translate(${cx} ${cy}) scale(${s}) rotate(${t * 40}) translate(${-cx} ${-cy})`); }
// The Hope Diamond style gem (deep blue cushion cut) centred at x,y with radius r.
function gem(id, x, y, r = 120, c1 = '#1F4FA8', c2 = '#3D7BE0', c3 = '#0C2A63') {
  return `<g id="${id}"><path d="M${x - r} ${y - r * .2} L${x - r * .55} ${y - r * .75} L${x + r * .55} ${y - r * .75} L${x + r} ${y - r * .2} L${x} ${y + r} Z" fill="${c1}"/>
    <path d="M${x - r * .55} ${y - r * .75} L${x - r * .2} ${y - r * .2} L${x + r * .2} ${y - r * .2} L${x + r * .55} ${y - r * .75} Z" fill="${c2}"/>
    <path d="M${x - r} ${y - r * .2} L${x - r * .2} ${y - r * .2} L${x} ${y + r} Z" fill="${c3}"/>
    <path d="M${x + r} ${y - r * .2} L${x + r * .2} ${y - r * .2} L${x} ${y + r} Z" fill="${c2}" opacity=".8"/>
    <path d="M${x - r * .2} ${y - r * .2} L${x + r * .2} ${y - r * .2} L${x} ${y + r} Z" fill="#5A96F0" opacity=".7"/></g>`;
}
// Medieval house row (timber frame). Returns svg. y = ground line.
function houses(y = 1000, colors = ['#C9A27A', '#B98F68', '#D4B48C', '#A97F5A']) {
  let s = '';
  for (let i = 0; i < 6; i++) { const x = i * 190 - 20, top = y - 420 - (i % 3) * 60;
    s += `<rect x="${x}" y="${top}" width="180" height="${y - top}" fill="${colors[i % colors.length]}"/>
      <path d="M${x - 10} ${top} L${x + 90} ${top - 110} L${x + 190} ${top} Z" fill="#6B3F27"/>
      <path d="M${x} ${top + 120} L${x + 180} ${top + 120} M${x + 60} ${top} L${x + 60} ${y} M${x + 120} ${top} L${x + 120} ${y} M${x} ${top} L${x + 60} ${top + 120} M${x + 180} ${top} L${x + 120} ${top + 120}" stroke="#4A2E1A" stroke-width="10"/>
      <rect x="${x + 70}" y="${y - 130}" width="40" height="130" rx="18" fill="#4A2E1A"/><rect class="hw" data-p="${i}" x="${x + 18}" y="${top + 160}" width="34" height="46" fill="#F2C14E"/>`; }
  return s;
}
// Pipe for a piper: draw near the head of a person scaled k at (x,y).
const pipe = (id) => `<g id="${id}"><rect x="0" y="-6" width="90" height="12" rx="6" fill="#6B3F27"/><circle cx="30" cy="0" r="3" fill="#2A1A10"/><circle cx="50" cy="0" r="3" fill="#2A1A10"/><circle cx="70" cy="0" r="3" fill="#2A1A10"/></g>`;
// Music notes floating up from (x,y); call notes(t) to animate class .note
function noteSvg(n = 6) { let s = ''; for (let i = 0; i < n; i++) s += `<g class="note" data-p="${i}"><circle cx="0" cy="0" r="11" fill="#F5ECD7"/><rect x="8" y="-44" width="5" height="44" fill="#F5ECD7"/><path d="M13 -44 Q30 -36 26 -20" stroke="#F5ECD7" stroke-width="5" fill="none"/></g>`; return s; }
function notes(t, x, y) { document.querySelectorAll('.note').forEach(e => { const i = +e.dataset.p, k = ((t * .5 + i / 6) % 1);
  e.setAttribute('transform', `translate(${x + 40 * Math.sin(k * 6 + i) + k * 60} ${y - k * 320}) scale(${.6 + k * .6})`); e.setAttribute('opacity', Math.sin(k * Math.PI)); }); }
// A pig (side view, facing right). o: {jacket: colour or '', trousers: colour or ''}
function pig(id, o = {}) {
  const legs = [-55, -25, 30, 60].map((x, i) => `<g class="pl${i % 2}"><rect x="${x - 9}" y="20" width="18" height="${o.trousers && i < 2 ? 0 : 52}" rx="8" fill="#E79AA8"/></g>`).join('');
  const tr = o.trousers ? `<g class="pl0"><rect x="-70" y="10" width="40" height="62" rx="8" fill="${o.trousers}"/></g>` : '';
  return `<g id="${id}">${legs}${tr}<ellipse cx="0" cy="0" rx="95" ry="58" fill="#F2B3BE"/>
    ${o.jacket ? `<path d="M-10 -56 Q40 -60 70 -30 L70 40 Q30 58 -10 56 Z" fill="${o.jacket}"/><circle cx="35" cy="-10" r="5" fill="${PAL.gold}"/><circle cx="35" cy="15" r="5" fill="${PAL.gold}"/>` : ''}
    <circle cx="85" cy="-20" r="42" fill="#F2B3BE"/><path d="M70 -58 L88 -84 L96 -52 Z" fill="#E79AA8"/>
    <ellipse cx="124" cy="-12" rx="16" ry="20" fill="#E79AA8"/><circle cx="120" cy="-16" r="3" fill="#8A4A55"/><circle cx="128" cy="-8" r="3" fill="#8A4A55"/>
    <circle class="peye" cx="96" cy="-32" r="5" fill="#1B1B1B"/><path class="ptail" d="M-95 -10 q-20 -10 -12 -24 q10 -8 6 8" stroke="#E79AA8" stroke-width="6" fill="none"/></g>`;
}
function posePig(id, t, p) {
  const g = $(id); if (!g) return; const q = Object.assign({ dir: 1, scale: 1, walk: 0, phase: 0 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? 18 * Math.sin(c) : 0;
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.walk ? 3 * Math.abs(Math.sin(c)) : 0)}) scale(${q.dir * q.scale} ${q.scale})`);
  g.querySelectorAll('.pl0').forEach(e => e.setAttribute('transform', `rotate(${sw} 0 20)`)); g.querySelectorAll('.pl1').forEach(e => e.setAttribute('transform', `rotate(${-sw} 0 20)`));
  const e = g.querySelector('.peye'); if (e) e.setAttribute('r', Math.floor(t * 10 + q.phase * 5) % 37 === 0 ? 1 : 5);
  const tl = g.querySelector('.ptail'); if (tl) tl.setAttribute('transform', `rotate(${12 * Math.sin(t * 8)} -95 -10)`);
}
// Guard/soldier with a spear: person + spear group id+'sp' (pose it with spear(id,t,x,y,k)).
const spearSvg = id => `<g id="${id}"><rect x="-4" y="-300" width="8" height="320" fill="#6B3F27"/><path d="M0 -340 L14 -296 L-14 -296 Z" fill="#B8C2CC"/></g>`;
// Banner on a pole with a red cross; animate with banner(id,t).
const bannerSvg = id => `<g id="${id}"><rect x="-4" y="-260" width="8" height="260" fill="#6B3F27"/><path class="bf" fill="#F5ECD7"/><path class="bc" stroke="#C0392B" stroke-width="10" fill="none"/></g>`;
function banner(id, t, x, y, ph = 0) {
  const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y})`);
  const w = i => 6 * Math.sin(t * 5 + i * .7 + ph); let d = 'M4 -255'; for (let i = 0; i <= 6; i++) d += ` L${4 + i * 14} ${-255 + w(i)}`;
  for (let i = 6; i >= 0; i--) d += ` L${4 + i * 14} ${-185 + w(i)}`; g.querySelector('.bf').setAttribute('d', d + 'Z');
  g.querySelector('.bc').setAttribute('d', `M46 ${-245 + w(3)} L46 ${-195 + w(3)} M22 ${-222 + w(1.5)} L70 ${-222 + w(4.5)}`);
}
const KID = i => ({ coat: ['#E2552D', '#2D5D8C', '#5E7A3B', '#F2B632', '#7A2E4A', '#3E8E8E', '#B5462E', '#8A6A45'][i % 8], trousers: '#4A3A2A', hat: ['hair', 'hood', 'hair', 'cap'][i % 4], hatColor: '#5A4A3A', hair: ['#3A2A1E', '#C98E62', '#111', '#8A5A2A'][i % 4], dress: i % 3 === 2 });
// A long-dead pope on a throne: skull face, mitre, robes. Wobbles with corpse(id,t).
const corpseSvg = id => `<g id="${id}"><path d="M-60 0 L-40 -150 Q0 -170 40 -150 L60 0 Z" fill="#C9A15F"/><path d="M-12 -160 L12 -160 L8 0 L-8 0 Z" fill="${PAL.cream}"/>
  <g class="hd"><circle cx="0" cy="-190" r="34" fill="#E8E2D0"/><circle cx="-12" cy="-194" r="9" fill="#2A2A2A"/><circle cx="12" cy="-194" r="9" fill="#2A2A2A"/><path d="M-4 -180 L0 -172 L4 -180 Z" fill="#2A2A2A"/>
  <path d="M-14 -166 L14 -166" stroke="#2A2A2A" stroke-width="4" stroke-dasharray="3 3"/><path d="M-24 -218 L-24 -260 Q0 -290 24 -260 L24 -218 Z" fill="${PAL.cream}"/><rect x="-4" y="-272" width="8" height="54" fill="${PAL.gold}"/></g></g>`;
function corpse(id, t, x, y, s = 1) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) scale(${s}) rotate(${2 * Math.sin(t * 1.3)})`);
  g.querySelector('.hd').setAttribute('transform', `rotate(${-8 + 6 * Math.sin(t * .9)} 0 -160)`); }
const throneSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-100" y="-320" width="200" height="340" rx="16" fill="#7A2E2E"/><path d="M-100 -320 Q0 -400 100 -320 Z" fill="${PAL.gold}"/><rect x="-120" y="-20" width="240" height="40" rx="8" fill="${PAL.gold}"/></g>`;
// Glass shine over a person at (x,y) scale k: diagonal highlights; returns svg group with id.
const shineSvg = id => `<g id="${id}" opacity=".7"><path d="M-14 -60 L-4 -60 L-18 -10 L-28 -10 Z" fill="#FFFFFF"/><path d="M8 -128 L16 -124 L6 -104 L-2 -108 Z" fill="#FFFFFF"/><path d="M2 -40 L8 -40 L0 -20 L-6 -20 Z" fill="#FFFFFF"/></g>`;
const GLASS = { coat: '#A8D8F0', trousers: '#8CC4E4', skin: '#D2EEFA', hat: 'crown' };
// Comet with a flickering tail; head at (0,0), tail points along -x. Animate with comet(id,t,x,y,angleDeg,scale).
const cometSvg = id => `<g id="${id}"><path class="ct" fill="#F5ECD7" opacity=".35"/><path class="ct2" fill="#FFF3C4" opacity=".75"/>
  <circle r="26" fill="#FFF3C4"/><circle r="14" fill="#FFFFFF"/></g>`;
function comet(id, t, x, y, ang = 20, s = 1) {
  const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) rotate(${ang}) scale(${s})`);
  const L = 420 + 30 * Math.sin(t * 3), f = 6 * Math.sin(t * 7);
  g.querySelector('.ct').setAttribute('d', `M0 -30 Q${-L * .5} ${-60 + f} ${-L} ${-80 + f} Q${-L * .6} 0 ${-L} ${80 - f} Q${-L * .5} ${60 - f} 0 30 Z`);
  g.querySelector('.ct2').setAttribute('d', `M0 -16 Q${-L * .4} ${-24 + f} ${-L * .7} ${-26} Q${-L * .45} 0 ${-L * .7} 26 Q${-L * .4} ${24 - f} 0 16 Z`);
}
// Norman longship with a striped square sail, facing right; bob it with ship(id,t,x,y,s,ph).
const shipSvg = (id, c1 = PAL.red, c2 = PAL.cream) => `<g id="${id}"><rect x="-6" y="-260" width="12" height="250" fill="#4A2E1A"/>
  ${[0, 1, 2, 3, 4].map(i => `<rect x="${-90 + i * 36}" y="-240" width="36" height="170" fill="${i % 2 ? c2 : c1}"/>`).join('')}
  <path d="M-200 -20 L200 -20 Q190 40 120 50 L-120 50 Q-190 40 -200 -20 Z" fill="#6B3F27"/>
  <path d="M200 -20 Q230 -60 220 -110 Q245 -70 214 -12 Z" fill="#6B3F27"/><path d="M-200 -20 Q-230 -60 -220 -100 Q-245 -60 -214 -12 Z" fill="#6B3F27"/>
  ${[0, 1, 2, 3, 4, 5].map(i => `<circle cx="${-150 + i * 60}" cy="-14" r="18" fill="${i % 2 ? PAL.gold : PAL.blue}"/>`).join('')}</g>`;
function ship(id, t, x, y, s = 1, ph = 0) { const g = $(id); if (!g) return;
  g.setAttribute('transform', `translate(${x} ${y + 8 * Math.sin(t * 2 + ph)}) rotate(${2.5 * Math.sin(t * 1.6 + ph)}) scale(${s})`); }
// Linen strip in tapestry style (cream band with stitched red/green borders). Returns svg; y = top, h = height.
function linen(y, h, w = W * 3) {
  let s = `<rect x="0" y="${y}" width="${w}" height="${h}" fill="#EADFC4"/><rect x="0" y="${y}" width="${w}" height="${h * .14}" fill="#DCCDA8"/><rect x="0" y="${y + h * .86}" width="${w}" height="${h * .14}" fill="#DCCDA8"/>`;
  for (let x = 0; x < w; x += 70) s += `<path d="M${x} ${y + h * .02} L${x + 35} ${y + h * .12} L${x + 70} ${y + h * .02}" stroke="#8A3A2A" stroke-width="6" fill="none"/><path d="M${x} ${y + h * .98} L${x + 35} ${y + h * .88} L${x + 70} ${y + h * .98}" stroke="#4E6B3A" stroke-width="6" fill="none"/>`;
  return s;
}
// Scene transition: a quick punch-in at the start of every scene (opt out with `const NO_INTRO = true`).
// flat.py calls frame(t, T) when it exists; it runs the scene's draw and then the intro.
function frame(t, T) {
  draw(t, T);
  seriesBadge();
  const r = $('root'); if (!r || (typeof NO_INTRO !== 'undefined' && NO_INTRO)) return;
  const k = ease(t / .35), s = 1.08 - .08 * k;
  // Loop seam (set `const LOOP_OUT = true` in the last scene): the final 0.35 s mirrors the intro punch-in
  // (scale up to 1.08, brighten to 1.25), so the cut from the end back to the first frame of scene 1 reads as one move.
  const lo = (typeof LOOP_OUT !== 'undefined' && LOOP_OUT && T) ? ease(clamp((t - (T - .35)) / .35)) : 0;
  const sc = k < 1 ? s : 1 + .08 * lo, br = k < 1 ? 1.25 - .25 * k : 1 + .25 * lo;
  r.style.transformOrigin = '50% 45%'; r.style.transform = sc !== 1 ? `scale(${sc.toFixed(4)})` : '';
  r.style.filter = br !== 1 ? `brightness(${br.toFixed(3)})` : '';
}
// Voice sync: when is a word spoken in this scene? at('glass') -> start second of the first word that starts
// with "glass" (case and punctuation ignored); n picks a later match; d is the fallback when timings are missing.
// Example: popLabel('date', t, at('1392', 0, .2)). WORDS comes from flat.py ([[text, start, end], ...]).
function at(w, n = 0, d = 0) {
  const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9']/g, '');
  const k = norm(w);  // accents dropped, so at('nao') finds "não" in a Portuguese voice
  const hits = (typeof WORDS === 'undefined' ? [] : WORDS).filter(x => norm(x[0]).startsWith(k));
  return hits.length > n ? hits[n][1] : d;
}
// 1840s three-masted sailing ship (black hull, yellow stripe), facing right. barque(id,t,x,y,s,ph,tilt) bobs it.
const barqueSvg = (id, sail = '#F2EAD8', masts = 3) => `<g id="${id}">
  ${(masts === 2 ? [-80, 80] : [-110, 0, 110]).map((mx, i) => `<rect x="${mx - 5}" y="${-330 + i * 20}" width="10" height="${310 - i * 20}" fill="#3A2A1E"/>
    <path d="M${mx - 70} ${-300 + i * 20} Q${mx} ${-280 + i * 20} ${mx + 70} ${-300 + i * 20} L${mx + 62} ${-200 + i * 20} Q${mx} ${-186 + i * 20} ${mx - 62} ${-200 + i * 20} Z" fill="${sail}"/>
    <path d="M${mx - 60} ${-180 + i * 10} Q${mx} ${-162 + i * 10} ${mx + 60} ${-180 + i * 10} L${mx + 54} ${-90} Q${mx} ${-78} ${mx - 54} ${-90} Z" fill="${sail}"/>`).join('')}
  <path d="M-230 -40 L240 -40 Q230 30 160 44 L-170 44 Q-226 30 -230 -40 Z" fill="#1C1E24"/><rect x="-226" y="-30" width="460" height="12" fill="${PAL.gold}"/>
  <line x1="240" y1="-40" x2="330" y2="-110" stroke="#3A2A1E" stroke-width="8"/></g>`;
function barque(id, t, x, y, s = 1, ph = 0, tilt = 0) { const g = $(id); if (!g) return;
  g.setAttribute('transform', `translate(${x} ${y + 6 * Math.sin(t * 1.8 + ph)}) rotate(${tilt + 2 * Math.sin(t * 1.4 + ph)}) scale(${s})`); }
// Ice floe (flat white slab with a blue edge). x, y = top-left.
const floe = (x, y, w, h = 40, c = '#EAF4FA') => `<path d="M${x} ${y + h * .3} L${x + w * .2} ${y} L${x + w * .8} ${y + h * .1} L${x + w} ${y + h * .4} L${x + w * .9} ${y + h} L${x + w * .1} ${y + h} Z" fill="${c}"/><path d="M${x + w * .1} ${y + h} L${x + w * .9} ${y + h} L${x + w * .85} ${y + h + 14} L${x + w * .15} ${y + h + 14} Z" fill="#9CC3DA"/>`;
// Falling snow: snowSvg(n) once, then snow(t) every frame (wind = sideways drift in px/s).
function snowSvg(n = 70) { let s = ''; for (let i = 0; i < n; i++) s += `<circle class="sn" data-x="${(i * 137) % W}" data-p="${(i * 61) % 100 / 100}" r="${3 + (i % 4) * 2}" fill="#FFFFFF" opacity=".85"/>`; return s; }
function snow(t, wind = -40, speed = 160) { document.querySelectorAll('.sn').forEach(e => { const p = +e.dataset.p, y = ((t * speed + p * H) % H);
  e.setAttribute('cx', ((+e.dataset.x + wind * t + 30 * Math.sin(t + p * 9)) % W + W) % W); e.setAttribute('cy', y); }); }
// Emu facing right; feet at (0,0). poseEmu(id,t,{x,y,s,dir,run (strides/s),phase,peck (0..1)}).
const emuSvg = id => `<g id="${id}"><g class="lL"><line x1="-6" y1="-90" x2="-6" y2="0" stroke="#7A6A4A" stroke-width="7" stroke-linecap="round"/><path d="M-6 0 l18 0" stroke="#7A6A4A" stroke-width="6" stroke-linecap="round"/></g>
  <g class="lR"><line x1="6" y1="-90" x2="6" y2="0" stroke="#6A5A3A" stroke-width="7" stroke-linecap="round"/><path d="M6 0 l18 0" stroke="#6A5A3A" stroke-width="6" stroke-linecap="round"/></g>
  <path d="M-70 -110 Q-60 -170 10 -160 Q60 -150 50 -110 Q30 -80 -30 -84 Q-66 -88 -70 -110 Z" fill="#4A3C2C"/><path d="M-60 -120 Q-30 -150 20 -140" stroke="#5E4D3A" stroke-width="6" fill="none"/>
  <g class="nk"><path d="M30 -150 Q46 -200 40 -250" stroke="#5A6A7A" stroke-width="14" fill="none" stroke-linecap="round"/><circle cx="42" cy="-256" r="14" fill="#3A3A3A"/><path d="M54 -258 L74 -254 L54 -250 Z" fill="#2A2A2A"/><circle cx="46" cy="-260" r="3" fill="#F2B632"/></g></g>`;
function poseEmu(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, run: 0, phase: 0, peck: 0 }, p);
  const c = t * 2 * Math.PI * q.run + q.phase, sw = q.run ? 30 * Math.sin(c) : 0, bob = q.run ? 6 * Math.abs(Math.sin(c)) : 1.5 * Math.sin(t * 2 + q.phase);
  g.setAttribute('transform', `translate(${q.x} ${q.y - bob}) scale(${q.dir * q.s} ${q.s})`);
  g.querySelector('.lL').setAttribute('transform', `rotate(${sw} -6 -90)`); g.querySelector('.lR').setAttribute('transform', `rotate(${-sw} 6 -90)`);
  g.querySelector('.nk').setAttribute('transform', `rotate(${q.peck * 95 + (q.run ? 12 : 3 * Math.sin(t * 1.7 + q.phase))} 30 -150)`); }
// 1930s army truck facing right, wheels on y = 0.
const truckSvg = id => `<g id="${id}"><rect x="-170" y="-120" width="200" height="80" fill="#5E6B3A"/><path d="M30 -150 L110 -150 L140 -100 L150 -40 L30 -40 Z" fill="#6E7B46"/><rect x="50" y="-140" width="50" height="40" fill="#BFD6E2"/>
  <rect x="-180" y="-46" width="340" height="16" fill="#3A3A2A"/><g class="wh"><circle cx="-110" cy="-16" r="30" fill="#222"/><circle cx="-110" cy="-16" r="10" fill="#888"/></g><g class="wh2"><circle cx="90" cy="-16" r="30" fill="#222"/><circle cx="90" cy="-16" r="10" fill="#888"/></g></g>`;
// Machine gun on a tripod, muzzle to the right; feet at (0,0).
const mgSvg = id => `<g id="${id}"><line x1="0" y1="-60" x2="-40" y2="0" stroke="#3A3A3A" stroke-width="7"/><line x1="0" y1="-60" x2="40" y2="0" stroke="#3A3A3A" stroke-width="7"/>
  <rect x="-50" y="-80" width="150" height="20" rx="6" fill="#2E2E2E"/><rect x="-20" y="-92" width="70" height="44" rx="10" fill="#4A4A40"/><circle cx="20" cy="-100" r="22" fill="#2E2E2E"/><path class="fl" d="M104 -70 l40 -16 l-10 16 l10 16 Z" fill="#F2B632" opacity="0"/></g>`;
// Palm tree; trunk base at (0,0). Sway it with sway(id,t,x,y,s,ph).
const palmSvg = (id, h = 520, c = '#2F6B3A') => `<g id="${id}"><path d="M-14 0 Q-30 ${-h * .5} 10 ${-h} L24 ${-h} Q-10 ${-h * .5} 14 0 Z" fill="#7A5A3A"/>
  <g class="fr">${[-150, -110, -60, -10, 40, 90, 140].map((a, i) => `<path d="M17 ${-h} q${70 * Math.cos(a * Math.PI / 180) * 2.2} ${-60 + 50 * Math.abs(Math.sin(a * Math.PI / 180))} ${150 * Math.cos(a * Math.PI / 180) * 1.5} ${40 + 30 * (i % 2)} q${-40 * Math.cos(a * Math.PI / 180)} ${-30} ${-150 * Math.cos(a * Math.PI / 180) * 1.5} ${-40 - 30 * (i % 2)} Z" fill="${c}"/>`).join('')}</g></g>`;
function sway(id, t, x, y, s = 1, ph = 0) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) scale(${s}) rotate(${1.2 * Math.sin(t * 1.1 + ph)})`);
  const f = g.querySelector('.fr'); if (f) { const b = f.getBBox(); f.setAttribute('transform', `rotate(${3 * Math.sin(t * 1.7 + ph)} ${b.x + b.width / 2} ${b.y + b.height / 2})`); } }
// Big jungle leaves framing the picture (foreground). side: 1 left edge, -1 right edge.
const leafSvg = (id, x, y, s = 1, side = 1, c = '#1F5230') => `<g id="${id}" transform="translate(${x} ${y}) scale(${side * s} ${s})"><path d="M0 0 Q120 -90 260 -40 Q160 40 0 0 Z" fill="${c}"/><path d="M0 0 Q130 -40 250 -40" stroke="#163D23" stroke-width="5" fill="none"/></g>`;
// Falling papers (leaflets): paperSvg(n) once, papers(t, t0) every frame; they tumble down from t0 and settle on the ground at y = floor.
function paperSvg(n = 14, text = '') { let s = ''; for (let i = 0; i < n; i++) s += `<g class="pp" data-p="${i}"><rect x="-34" y="-24" width="68" height="48" rx="3" fill="#F7F1E1" stroke="#C9BFA6" stroke-width="2"/><path d="M-22 -8 L22 -8 M-22 4 L16 4 M-22 14 L10 14" stroke="#8A7F6A" stroke-width="4"/></g>`; return s; }
function papers(t, t0 = 0, floor = 1250) { document.querySelectorAll('.pp').forEach(e => { const i = +e.dataset.p, k = t - t0 - (i % 7) * .18;
  const x = (i * 157 + 60) % W + 60 * Math.sin(k * 1.8 + i), y = Math.min(floor - (i % 3) * 30, -80 + k * 260);
  const rot = y >= floor - (i % 3) * 30 ? (i * 37) % 60 - 30 : 40 * Math.sin(k * 3 + i);
  e.setAttribute('transform', `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${rot.toFixed(1)}) scale(1 ${(.55 + .45 * Math.abs(Math.cos(k * 2.5 + i))).toFixed(3)})`);
  e.setAttribute('opacity', k > 0 ? 1 : 0); }); }
// Wooden post with a carved word (letters appear one by one with carve(id,t,a,b)). Base at (0,0).
const postSvg = (id, word, h = 620) => `<g id="${id}"><rect x="-80" y="${-h}" width="160" height="${h}" fill="#9A7850"/><rect x="-80" y="${-h}" width="24" height="${h}" fill="#6F5235"/>
  <path d="M-80 ${-h} L0 ${-h - 44} L80 ${-h} Z" fill="#6F5235"/>${[...word].map((ch, i) => `<text class="cv" data-p="${i}" x="10" y="${-h + 92 + i * 84}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="82" fill="#24160A" opacity="0">${ch}</text>`).join('')}</g>`;
function carve(id, t, a, b) { const g = $(id); if (!g) return; const L = g.querySelectorAll('.cv'); L.forEach(e => e.setAttribute('opacity', fade(t, a + (b - a) * +e.dataset.p / L.length, .12))); }
// Rifle (bolt-action), muzzle to the right, centred on its grip.
const rifleSvg = id => `<g id="${id}"><rect x="-70" y="-6" width="200" height="10" rx="3" fill="#2E2E2E"/><path d="M-120 -8 L-60 -8 L-50 6 L-70 22 L-124 14 Z" fill="#6B4A2A"/><rect x="-60" y="-10" width="120" height="16" rx="5" fill="#7A5A3A"/></g>`;
// Thatched English cottage (1580s), door centre at (0,0) on the ground.
const cottageSvg = (id, w = 260) => `<g id="${id}"><rect x="${-w / 2}" y="-170" width="${w}" height="170" fill="#C9B28A"/><path d="M${-w / 2 - 30} -160 L0 -300 L${w / 2 + 30} -160 Z" fill="#B08A4A"/>
  <path d="M${-w / 2 - 30} -160 L${w / 2 + 30} -160" stroke="#8A6A35" stroke-width="10"/><rect x="-28" y="-110" width="56" height="110" fill="#5A3E26"/><rect x="${w / 2 - 70}" y="-130" width="40" height="40" fill="#F2C14E" class="cw"/></g>`;
// Jungle backdrop: misty layered greens with trunks and palms; ground at y. Returns svg (call sway() on 'jp0'..'jp3' to move the palms).
function jungle(y = 1080, night = false) {
  const c = night ? ['#0F1F24', '#16302A', '#1C3B2C', '#0B1612'] : ['#9CC9A0', '#5E9A62', '#3C7A45', '#2A5A33'];
  let s = `<rect width="${W}" height="${H}" fill="${c[0]}"/><path d="${wave(y - 420, 40, 380, 0)}" fill="${c[1]}"/>`;
  for (let i = 0; i < 4; i++) s += palmSvg('jp' + i, 560 + (i % 2) * 120, night ? '#1E3A2A' : '#2F6B3A');
  s += `<path d="${wave(y - 160, 30, 260, 2)}" fill="${c[2]}"/><rect y="${y}" width="${W}" height="${H - y}" fill="${c[3]}"/>`;
  return s;
}
function jungleSway(t, y = 1080) { [[120, .9], [420, .7], [760, .8], [1000, 1]].forEach(([x, s], i) => sway('jp' + i, t, x, y - 120, s, i)); }

// --- 15 Dec 2026: Mary Celeste, Voynich, Tunguska pieces ---
// Wooden barrel standing on its base (x, y = bottom centre).
const barrelSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-34 0 Q-44 -50 -34 -100 L34 -100 Q44 -50 34 0 Z" fill="#9A6A3A"/>
  <rect x="-40" y="-82" width="80" height="8" fill="#4A3A2A"/><rect x="-40" y="-26" width="80" height="8" fill="#4A3A2A"/><ellipse cx="0" cy="-100" rx="34" ry="8" fill="#7A5230"/></g>`;
// Small rowing boat (lifeboat), x, y = keel centre.
const rowboatSvg = id => `<g id="${id}"><path d="M-120 -30 L120 -30 Q100 20 60 24 L-60 24 Q-100 20 -120 -30 Z" fill="#8A5A32"/><rect x="-118" y="-36" width="236" height="10" rx="4" fill="#C9A15F"/>
  <line x1="-40" y1="-30" x2="-40" y2="16" stroke="#6B3F27" stroke-width="6"/><line x1="40" y1="-30" x2="40" y2="16" stroke="#6B3F27" stroke-width="6"/></g>`;
// Slate with chalk lines (a ship's log). Lines with class "lg" are written in by writeLines(id, t, a, b).
const slateSvg = (id, n = 5) => `<g id="${id}"><rect x="-200" y="-140" width="400" height="280" rx="12" fill="#7A5A3A"/><rect x="-180" y="-120" width="360" height="240" rx="6" fill="#2F3A3A"/>
  ${Array.from({ length: n }, (_, i) => `<path class="lg" data-p="${i}" d="M-150 ${-80 + i * 42} ${Array.from({ length: 9 }, (_, j) => `q${12} ${j % 2 ? 10 : -10} ${30} 0`).join(' ')}" stroke="#EDEDE4" stroke-width="5" fill="none" stroke-linecap="round"/>`).join('')}</g>`;
function writeLines(id, t, a, b, cls = '.lg') { const g = $(id); if (!g) return; const L = g.querySelectorAll(cls);
  L.forEach(e => { const i = +e.dataset.p, len = e.getTotalLength ? e.getTotalLength() : 300, k = clamp((t - a - (b - a) * i / L.length) / ((b - a) / L.length));
    e.setAttribute('stroke-dasharray', len); e.setAttribute('stroke-dashoffset', len * (1 - k)); }); }
// Open manuscript: left page a strange plant, right page rows of unknown curly letters (class "gl", ink them with writeLines(id,t,a,b,'.gl')).
function codexSvg(id, rows = 9) {
  const glyph = (x, y, k) => ['o', 'c', '9', '8', 'q'][k % 5] === 'o' ? `a7 7 0 1 0 14 0 a7 7 0 1 0 -14 0 m22 0` : ['', 'q-10 -12 0 -14 m12 14', 'a7 7 0 1 1 10 -4 l-2 18 m16 -14', 'a6 6 0 1 1 0 -12 a6 6 0 1 1 0 12 m16 0', 'a7 7 0 1 1 12 0 l0 14 m10 -14'][k % 5];
  let rowsSvg = '';
  for (let r = 0; r < rows; r++) { let d = `M40 ${-300 + r * 62}`; for (let j = 0; j < 11; j++) d += ' ' + glyph(0, 0, (r * 7 + j * 3) % 5) + (j % 4 === 3 ? ' m16 0' : ' m4 0');
    rowsSvg += `<path class="gl" data-p="${r}" d="${d}" stroke="#4A3220" stroke-width="4" fill="none" stroke-linecap="round"/>`; }
  return `<g id="${id}"><path d="M-420 -380 Q-210 -410 0 -370 Q210 -410 420 -380 L420 380 Q210 350 0 390 Q-210 350 -420 380 Z" fill="#6B3F27"/>
    <path d="M-400 -360 Q-200 -390 0 -352 L0 370 Q-200 334 -400 362 Z" fill="#EFE2C2"/><path d="M400 -360 Q200 -390 0 -352 L0 370 Q200 334 400 362 Z" fill="#F3E8CC"/>
    <g transform="translate(-200 40)"><path d="M0 220 Q-10 60 6 -160" stroke="#4E6B3A" stroke-width="10" fill="none"/>
      ${[-120, -40, 40, 120].map((y, i) => `<path d="M2 ${y} Q${i % 2 ? 120 : -120} ${y - 60} ${i % 2 ? 150 : -150} ${y + 10} Q${i % 2 ? 60 : -60} ${y + 20} 2 ${y} Z" fill="#7FA35A"/>`).join('')}
      <circle cx="6" cy="-190" r="44" fill="#3D7BE0"/><circle cx="6" cy="-190" r="20" fill="#E2552D"/>
      ${[-60, -20, 20, 60].map(x => `<path d="M0 220 Q${x} 250 ${x * 1.6} 300" stroke="#8A5A32" stroke-width="7" fill="none"/>`).join('')}</g>
    <g transform="translate(0 0)">${rowsSvg}</g></g>`;
}
// Simple conifer (x, y = base), class "tr" so blast(t, t0, cx, cy) can knock trees flat away from a centre point.
const conifer = (i, x, y, s = 1, c = '#2F5A3A') => `<g class="tr" data-x="${x}" data-y="${y}" data-s="${s}" transform="translate(${x} ${y}) scale(${s})"><rect x="-7" y="-40" width="14" height="40" fill="#5A3A22"/>
  <path d="M0 -200 L46 -110 L26 -110 L60 -40 L-60 -40 L-26 -110 L-46 -110 Z" fill="${c}"/></g>`;
function taiga(y, n = 14, s = 1, seed = 0, c) { let o = ''; for (let i = 0; i < n; i++) o += conifer(i, ((i * 173 + seed * 97) % (W + 120)) - 60, y + (i * 37 % 60), s * (.8 + (i * 13 % 5) / 10), c); return o; }
// Knock every .tr tree flat, pointing away from (cx), starting at t0; stripped = trees right under the blast stay up but lose needles.
function blast(t, t0, cx, d = .5) { document.querySelectorAll('.tr').forEach(e => { const x = +e.dataset.x, y = +e.dataset.y, s = +e.dataset.s, dx = x - cx;
  const k = ease(clamp((t - t0 - Math.abs(dx) / 2500) / d)), ang = (Math.abs(dx) < 60 ? 0 : Math.sign(dx) * 86) * k;
  e.setAttribute('transform', `translate(${x} ${y}) rotate(${ang}) scale(${s})`); if (Math.abs(dx) < 60) e.setAttribute('opacity', 1); }); }
// Full-picture flash: <rect id="flash"> in the svg, flash(t, t0) brightens it for ~0.6 s.
const flashSvg = (id = 'flash', c = '#FFF6D8') => `<rect id="${id}" width="${W}" height="${H}" fill="${c}" opacity="0"/>`;
function flash(t, t0, id = 'flash', d = .6) { const e = $(id); if (e) e.setAttribute('opacity', t < t0 ? 0 : Math.max(0, 1 - (t - t0) / d)); }

// --- 20 Dec 2026: Molasses Flood, Acoustic Kitty, Mad Jack Churchill, Dyatlov Pass pieces ---
// Props for person({hold, back, front}). Hand at (0,0); the arm hangs along +y.
const swordSvg = (c = '#D6DEE6') => `<g transform="rotate(-25)"><rect x="-4" y="-26" width="8" height="30" rx="3" fill="#5A3A22"/><path d="M-20 4 Q0 -6 20 4 L20 12 Q0 2 -20 12 Z" fill="${PAL.gold}"/>
  <path d="M-6 12 L6 12 L4 128 L0 142 L-4 128 Z" fill="${c}"/><line x1="0" y1="16" x2="0" y2="126" stroke="#FFFFFF" stroke-width="2" opacity=".7"/></g>`;
const bowBackSvg = `<path d="M-46 -150 Q-2 -70 -40 20" stroke="#7A4A22" stroke-width="7" fill="none" stroke-linecap="round"/><line x1="-46" y1="-150" x2="-40" y2="20" stroke="#E8E0CC" stroke-width="2"/>`;
const bowHoldSvg = `<g transform="rotate(90)"><path d="M-6 -90 Q46 0 -6 90" stroke="#7A4A22" stroke-width="7" fill="none" stroke-linecap="round"/><line class="bstr" x1="-6" y1="-90" x2="-6" y2="90" stroke="#E8E0CC" stroke-width="2"/></g>`;
const pipesSvg = (bag = '#2F6B3A', tartan = '#B5462E') => `<g transform="translate(8 -40)"><ellipse cx="0" cy="0" rx="30" ry="22" fill="${bag}"/><path d="M-26 -6 L26 -6 M-24 8 L24 8 M-8 -20 L-8 20 M10 -20 L10 20" stroke="${tartan}" stroke-width="4"/>
  ${[-14, 0, 14].map((x, i) => `<rect x="${x - 3}" y="${-90 + i * 12}" width="6" height="${80 - i * 12}" fill="#2A1A10"/><rect x="${x - 6}" y="${-96 + i * 12}" width="12" height="10" rx="3" fill="#E8E0CC"/>`).join('')}
  <path d="M-18 14 L-30 60" stroke="#2A1A10" stroke-width="7" stroke-linecap="round"/><path d="M20 -10 Q36 -30 28 -56" stroke="#2A1A10" stroke-width="4" fill="none"/></g>`;
// 1919 brick city block: buildings on ground line y (windows class "bw").
function bricks(y = 1000, c = ['#8C3B2A', '#A0482F', '#7A3426', '#93412C']) { let s = '';
  for (let i = 0; i < 6; i++) { const x = i * 190 - 20, top = y - 380 - (i % 3) * 70;
    s += `<rect x="${x}" y="${top}" width="186" height="${y - top}" fill="${c[i % 4]}"/><rect x="${x - 4}" y="${top - 14}" width="194" height="16" fill="#5A2A1E"/>`;
    for (let r = 0; r < 4; r++) for (let k = 0; k < 3; k++) if (top + 40 + r * 90 < y - 80) s += `<rect class="bw" x="${x + 24 + k * 54}" y="${top + 40 + r * 90}" width="30" height="50" fill="#F2D58A" opacity=".85"/>`;
    s += `<rect x="${x + 70}" y="${y - 100}" width="46" height="100" fill="#3A1E14"/>`; }
  return s; }
// Riveted steel tank (x = centre, y = ground). Cracks class "ck" can be drawn in with writeLines(id, t, a, b, '.ck').
const tankSvg = (id, w = 420, h = 520) => `<g id="${id}"><rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="#6E7378"/><rect x="${-w / 2}" y="${-h}" width="${w * .18}" height="${h}" fill="#5A5E63"/>
  ${[1, 2, 3, 4].map(i => `<line x1="${-w / 2}" y1="${-h + i * h / 5}" x2="${w / 2}" y2="${-h + i * h / 5}" stroke="#4E5257" stroke-width="5" stroke-dasharray="3 14"/>`).join('')}
  <ellipse cx="0" cy="${-h}" rx="${w / 2}" ry="30" fill="#83898E"/>
  ${[0, 1, 2].map(i => `<path class="ck" data-p="${i}" d="M${-60 + i * 60} ${-h * .25} l${14 - i * 10} -40 l-18 -34 l22 -46 l-12 -40" stroke="#1E1A16" stroke-width="7" fill="none" stroke-linecap="round"/>`).join('')}</g>`;
// Syrup wave: <path id> filled dark brown; syrup(id, t, front, ground, h) shapes it so its front edge reaches x = front with a curling crest h tall.
const syrupSvg = id => `<g id="${id}g"><path id="${id}" fill="#4A230E"/><path id="${id}in" fill="#2E1406"/><path id="${id}hl" fill="none" stroke="#9A5A24" stroke-width="12" stroke-linecap="round"/>
  ${[0, 1, 2, 3, 4].map(i => `<ellipse class="${id}dr" data-p="${i}" rx="9" ry="14" fill="#4A230E"/>`).join('')}</g>`;
function syrup(id, t, front, ground, h) { const e = $(id); if (!e) return; const top = ground - h, f = 8 * Math.sin(t * 3), back = ground - h * .45;
  // body rises from the back to a crest that curls forward over a hollow, then a bulging front foot on the ground
  let d = `M-80 ${ground + 400} L-80 ${back}`; for (let x = -80; x < front - h * .55; x += 40) { const k = (x + 80) / Math.max(1, front - h * .55 + 80);
    d += ` L${x} ${(back - (back - top - h * .08) * k * k + 10 * Math.sin(x / 60 + t * 2.5)).toFixed(1)}`; }
  const cx = front - h * .2;
  d += ` Q${cx - h * .2} ${top - 20 + f} ${cx + h * .12} ${top + 10} Q${cx + h * .3} ${top + h * .14} ${cx + h * .14} ${top + h * .26}`;
  d += ` Q${cx + h * .02} ${top + h * .16} ${cx - h * .06} ${top + h * .28} Q${cx - h * .08} ${top + h * .55} ${front} ${ground - h * .22} Q${front + h * .14} ${ground - h * .06} ${front + h * .08} ${ground} L${front + h * .08} ${ground + 400} Z`;
  e.setAttribute('d', d);
  $(id + 'in').setAttribute('d', `M${cx + h * .1} ${top + h * .2} Q${cx - h * .02} ${top + h * .17} ${cx - h * .05} ${top + h * .3} Q${cx + h * .02} ${top + h * .24} ${cx + h * .1} ${top + h * .2} Z`);
  $(id + 'hl').setAttribute('d', `M${Math.max(-80, front - h * 1.3)} ${top + h * .2} Q${cx - h * .3} ${top + h * .02 + f} ${cx + h * .08} ${top + h * .04}`);
  document.querySelectorAll('.' + id + 'dr').forEach(r => { const i = +r.dataset.p, q = (t * 1.2 + i / 5) % 1;
    r.setAttribute('cx', cx + h * (.06 + .04 * i)); r.setAttribute('cy', top + h * .2 + q * h * .35); r.setAttribute('opacity', 1 - q); }); }
// Cat (side view, facing right), feet at (0,0). o: {fur, belly, wire (spy antenna along the back to the tail), mic (dot in the ear)}.
// poseCat(id, t, {x, y, s, dir, walk (strides/s), phase, tail (0 down .. 1 up), look (deg)}).
function cat(id, o = {}) { const c = Object.assign({ fur: '#8A8F98', belly: '#C9CDD3', wire: false, mic: false }, o);
  const leg = (x, cl) => `<g class="${cl}"><rect x="${x - 7}" y="-34" width="14" height="36" rx="7" fill="${c.fur}"/></g>`;
  return `<g id="${id}">${leg(-48, 'cl0')}${leg(34, 'cl1')}<g class="ctl"><path d="M-62 -40 Q-110 -60 -100 -120" stroke="${c.fur}" stroke-width="14" fill="none" stroke-linecap="round"/></g>
    <ellipse cx="-8" cy="-48" rx="66" ry="30" fill="${c.fur}"/><ellipse cx="-4" cy="-36" rx="44" ry="14" fill="${c.belly}"/>${leg(-34, 'cl1')}${leg(48, 'cl0')}
    ${c.wire ? `<path class="cw" d="M50 -78 Q0 -86 -50 -72 Q-96 -64 -100 -120" stroke="#E2552D" stroke-width="3" fill="none" stroke-dasharray="6 5"/>` : ''}
    <g class="chd"><circle cx="58" cy="-82" r="30" fill="${c.fur}"/><path d="M36 -100 L40 -132 L60 -110 Z" fill="${c.fur}"/><path d="M66 -110 L84 -134 L86 -100 Z" fill="${c.fur}"/>
      <path d="M42 -104 L44 -122 L54 -110 Z" fill="#E7A0A8"/>${c.mic ? `<circle cx="46" cy="-106" r="6" fill="#E2552D"/>` : ''}
      <ellipse class="cey" cx="70" cy="-88" rx="5" ry="7" fill="#1B1B1B"/><path d="M84 -76 l4 4 l-6 2 Z" fill="#E7A0A8"/>
      <path d="M80 -72 L108 -78 M80 -70 L108 -66" stroke="#2B2B2B" stroke-width="2"/></g></g>`; }
function poseCat(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, walk: 0, phase: 0, tail: .5, look: 0 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? 22 * Math.sin(c) : 0;
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.walk ? 3 * Math.abs(Math.sin(c)) : 0)}) scale(${q.dir * q.s} ${q.s})`);
  g.querySelectorAll('.cl0').forEach(e => e.setAttribute('transform', `rotate(${sw} ${e.firstChild.getAttribute('x') * 1 + 7} -34)`));
  g.querySelectorAll('.cl1').forEach(e => e.setAttribute('transform', `rotate(${-sw} ${e.firstChild.getAttribute('x') * 1 + 7} -34)`));
  g.querySelector('.ctl').setAttribute('transform', `rotate(${lerp(40, -10, q.tail) + 8 * Math.sin(t * 2.6 + q.phase)} -62 -40)`);
  g.querySelector('.chd').setAttribute('transform', `rotate(${q.look + 2 * Math.sin(t * 1.9)} 58 -70)`);
  const e = g.querySelector('.cey'); if (e) e.setAttribute('ry', Math.floor(t * 10 + q.phase * 5) % 43 === 0 ? 1 : 7); }
// 1960s car facing right, wheels on y = 0 (wheels class "wh"/"wh2" like truckSvg).
const carSvg = (id, c = '#F2B632') => `<g id="${id}"><path d="M-190 -40 L-180 -90 L-80 -96 L-40 -150 L80 -150 L120 -96 L190 -86 L196 -40 Z" fill="${c}"/><path d="M-30 -140 L20 -140 L20 -100 L-62 -100 Z M34 -140 L74 -140 L104 -100 L34 -100 Z" fill="#BFD6E2"/>
  <rect x="-196" y="-46" width="398" height="12" rx="4" fill="#C9CDD3"/><rect x="-20" y="-170" width="60" height="20" rx="4" fill="${PAL.ink}"/><circle cx="190" cy="-70" r="10" fill="#FFF3C4"/>
  <g class="wh"><circle cx="-110" cy="-16" r="28" fill="#222"/><circle cx="-110" cy="-16" r="10" fill="#999"/></g><g class="wh2"><circle cx="110" cy="-16" r="28" fill="#222"/><circle cx="110" cy="-16" r="10" fill="#999"/></g></g>`;
// Park bench (x, y = ground, centre).
const benchSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-130" y="-60" width="260" height="14" rx="4" fill="#8A5A32"/><rect x="-130" y="-110" width="260" height="12" rx="4" fill="#8A5A32"/><rect x="-130" y="-90" width="260" height="12" rx="4" fill="#8A5A32"/>
  <rect x="-116" y="-60" width="10" height="60" fill="#2B2B2B"/><rect x="106" y="-60" width="10" height="60" fill="#2B2B2B"/></g>`;
// Round tree (park), base at (x, y).
const roundTree = (x, y, s = 1, c = '#3C7A45') => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-14" y="-160" width="28" height="160" fill="#6B4A2A"/><circle cx="0" cy="-230" r="110" fill="${c}"/><circle cx="-70" cy="-180" r="70" fill="${c}"/><circle cx="70" cy="-180" r="70" fill="${c}"/></g>`;
// Rubber-stamp text (rotated, red outline). Animate like a label with popLabel.
function stamp(id, text, x, y, size = 110, color = PAL.red, rot = -8) { const w = text.length * size * .56 + 60, h = size * 1.35;
  return `<g id="${id}" opacity="0"><g transform="rotate(${rot} ${x} ${y})"><rect x="${x - w / 2}" y="${y - h / 2}" width="${w}" height="${h}" rx="10" fill="none" stroke="${color}" stroke-width="10"/>
    <text x="${x}" y="${y + size * .36}" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${size}" fill="${color}">${text}</text></g></g>`; }
// WWII landing craft facing right, waterline y = 0; the front ramp (class "rp") drops with ramp(id, k).
const landingSvg = id => `<g id="${id}"><path d="M-260 -90 L180 -90 L200 0 L-250 0 Z" fill="#6E7B6A"/><rect x="-260" y="-110" width="440" height="22" fill="#5A6656"/>
  <g class="rp"><rect x="180" y="-130" width="26" height="130" fill="#59654F"/></g></g>`;
function ramp(id, k) { const g = $(id); if (!g) return; const r = g.querySelector('.rp'); if (r) r.setAttribute('transform', `rotate(${80 * ease(k)} 193 0)`); }
// Archery target on a stand (x, y = ground).
const targetSvg = (x, y, r = 90) => `<g transform="translate(${x} ${y})"><path d="M-50 0 L0 ${-r * 2.2} L50 0" stroke="#6B4A2A" stroke-width="10" fill="none"/>
  ${[1, .8, .6, .4, .2].map((k, i) => `<circle cx="0" cy="${-r * 1.6}" r="${r * k}" fill="${['#F5ECD7', '#2B2B2B', '#2D5D8C', '#E2552D', PAL.gold][i]}"/>`).join('')}</g>`;
// Arrow flying from (x0,y0) to (x1,y1) between t0 and t1: <g id> made by arrowSvg, moved by arrow(id,t,...).
const arrowSvg = id => `<g id="${id}" opacity="0"><line x1="-70" y1="0" x2="0" y2="0" stroke="#7A4A22" stroke-width="5"/><path d="M0 0 L-16 -8 L-16 8 Z" fill="#B8C2CC"/><path d="M-70 0 l-14 -10 M-70 0 l-14 10 M-62 0 l-14 -10 M-62 0 l-14 10" stroke="${PAL.red}" stroke-width="4"/></g>`;
function arrow(id, t, t0, t1, x0, y0, x1, y1, arc = 60, s = 1) { const g = $(id); if (!g) return; const k = clamp((t - t0) / (t1 - t0));
  const x = lerp(x0, x1, k), y = lerp(y0, y1, k) - arc * Math.sin(k * Math.PI), a = Math.atan2(y1 - y0 - arc * Math.PI * Math.cos(k * Math.PI), x1 - x0) * 180 / Math.PI;
  g.setAttribute('opacity', t >= t0 ? 1 : 0); g.setAttribute('transform', `translate(${x} ${y}) rotate(${a}) scale(${s})`); }
// Ridge of snowy mountains: returns a path d (fill it), peaks every ~step px.
function ridge(y, amp = 260, step = 240, seed = 0) { let d = `M-40 ${H} L-40 ${y}`;
  for (let x = -40, i = 0; x <= W + 280; x += step / 2, i++) d += ` L${x} ${y - (i % 2 ? amp * (.6 + ((i * 7 + seed) % 5) / 10) : 0)}`; return d + ` L${W + 280} ${H} Z`; }
// Ridge tent (side view), x, y = ground centre; cuts (class "cut") are slashed in with writeLines(id, t, a, b, '.cut').
const tentSvg = (id, w = 520, h = 230, c = '#D9CFA8', cuts = 0) => `<g id="${id}"><path d="M${-w / 2} 0 L${-w / 2 + 40} ${-h} L${w / 2 - 40} ${-h} L${w / 2} 0 Z" fill="${c}"/>
  <path d="M${-w / 2 + 40} ${-h} L${w / 2 - 40} ${-h}" stroke="#8A7F5A" stroke-width="8"/><path d="M${-w / 2} 0 L${w / 2} 0" stroke="#8A7F5A" stroke-width="6"/>
  ${Array.from({ length: cuts }, (_, i) => `<path class="cut" data-p="${i}" d="M${-w / 4 + i * w / 4} ${-h + 40} L${-w / 4 + i * w / 4 + 16} ${-30}" stroke="#0E1A2B" stroke-width="12" fill="none" stroke-linecap="round"/>`).join('')}</g>`;
// Small campfire (x, y = ground); fire(id, t) flickers the flames.
const fireSvg = id => `<g id="${id}"><path d="M-50 0 L40 -14 M-40 -14 L50 0" stroke="#5A3A22" stroke-width="12" stroke-linecap="round"/>
  <path class="fl1" d="M-30 -6 Q-40 -60 0 -110 Q40 -60 30 -6 Z" fill="${PAL.red}"/><path class="fl2" d="M-16 -6 Q-20 -40 0 -70 Q20 -40 16 -6 Z" fill="${PAL.gold}"/></g>`;
function fire(id, t) { const g = $(id); if (!g) return; const a = 1 + .12 * Math.sin(t * 13), b = 1 + .18 * Math.sin(t * 17 + 1);
  g.querySelector('.fl1').setAttribute('transform', `scale(${2 - a} ${a})`); g.querySelector('.fl2').setAttribute('transform', `scale(${2 - b} ${b})`); }
// Footprints across snow: n prints from (x0,y0) to (x1,y1), revealed in order between t0 and t1 (class "fp").
const prints = (n, x0, y0, x1, y1) => Array.from({ length: n }, (_, i) => `<ellipse class="fp" data-p="${i}" cx="${lerp(x0, x1, i / (n - 1)) + (i % 2 ? 14 : -14)}" cy="${lerp(y0, y1, i / (n - 1))}" rx="${lerp(18, 9, i / n)}" ry="${lerp(9, 5, i / n)}" fill="#5A7290" opacity="0"/>`).join('');
function stepPrints(t, t0, t1) { const L = document.querySelectorAll('.fp'); L.forEach(e => e.setAttribute('opacity', fade(t, lerp(t0, t1, +e.dataset.p / L.length), .1))); }
// --- 20 Dec 2026: Molasses Flood and Acoustic Kitty pieces ---
// Cat facing right, paws on y = 0. poseCat2(id,t,{x,y,s,dir,walk (steps/s),phase,sit (0..1),ears (0..1 flat)}).
const catSvg = (id, c = '#8A8F99', c2 = '#5E636C') => `<g id="${id}"><path class="ctl" d="M-70 -50 Q-120 -70 -110 -140" stroke="${c}" stroke-width="14" stroke-linecap="round" fill="none"/>
  ${[-50, -30, 30, 50].map((x, i) => `<g class="cl${i % 2}"><rect x="${x - 7}" y="-40" width="14" height="40" rx="7" fill="${i < 2 ? c2 : c}"/></g>`).join('')}
  <ellipse class="cb" cx="0" cy="-58" rx="78" ry="34" fill="${c}"/>
  <g class="ch"><circle cx="70" cy="-96" r="34" fill="${c}"/><path class="ce1" d="M48 -118 L54 -150 L72 -126 Z" fill="${c}"/><path class="ce2" d="M78 -126 L96 -150 L100 -116 Z" fill="${c}"/>
  <path d="M82 -127 L94 -142 L96 -121 Z" fill="#E8A0A8"/><ellipse class="cey" cx="84" cy="-100" rx="5" ry="7" fill="#1B1B1B"/><path d="M98 -88 l6 4 l-6 2 Z" fill="#E8A0A8"/>
  <path d="M100 -84 L130 -90 M100 -82 L130 -78" stroke="#EDEDED" stroke-width="2"/></g></g>`;
function poseCat2(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, walk: 0, phase: 0, sit: 0, ears: 0 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? 22 * Math.sin(c) : 0, sit = clamp(q.sit);
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.walk ? 3 * Math.abs(Math.sin(c)) : 0)}) scale(${q.dir * q.s} ${q.s})`);
  g.querySelectorAll('.cl0').forEach(e => e.setAttribute('transform', `rotate(${sw} 0 -40)`)); g.querySelectorAll('.cl1').forEach(e => e.setAttribute('transform', `rotate(${-sw} 0 -40)`));
  g.querySelector('.cb').setAttribute('transform', `rotate(${-24 * sit} 60 -58)`);
  g.querySelector('.ch').setAttribute('transform', `translate(${-8 * sit} ${-22 * sit}) rotate(${3 * Math.sin(t * 1.5 + q.phase)} 70 -96)`);
  g.querySelector('.ctl').setAttribute('d', `M-70 -50 Q${-120 + 20 * Math.sin(t * 2.4 + q.phase)} -70 ${-110 + 30 * Math.sin(t * 2 + q.phase)} -140`);
  const ear = q.ears * 40; g.querySelector('.ce1').setAttribute('transform', `rotate(${-ear} 60 -122)`); g.querySelector('.ce2').setAttribute('transform', `rotate(${ear} 88 -122)`);
  g.querySelector('.cey').setAttribute('ry', Math.floor(t * 10 + q.phase * 7) % 37 === 0 ? 1 : 7); }
// 1960s yellow taxi facing right, wheels on y = 0; spin the wheels with taxi(id,t,x,y,s).
const taxiSvg = id => `<g id="${id}"><path d="M-200 -40 L-190 -90 L-90 -96 L-50 -150 L80 -150 L130 -96 L200 -86 L210 -40 Z" fill="#F2B632"/>
  <path d="M-40 -140 L-80 -98 L10 -98 L10 -140 Z M24 -140 L24 -98 L110 -98 L74 -140 Z" fill="#BFD6E2"/><rect x="-30" y="-170" width="60" height="20" rx="4" fill="#E2552D"/>
  <rect x="-200" y="-60" width="410" height="12" fill="#1B1B1B" opacity=".5"/><g class="tw"><circle cx="-120" cy="-30" r="32" fill="#222"/><circle cx="-120" cy="-30" r="12" fill="#AAA"/></g>
  <g class="tw"><circle cx="130" cy="-30" r="32" fill="#222"/><circle cx="130" cy="-30" r="12" fill="#AAA"/></g><circle cx="205" cy="-70" r="8" fill="#FFF3C4"/></g>`;
function taxi(id, t, x, y, s = 1) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y + 1.5 * Math.sin(t * 20)}) scale(${s})`); }
// Riveted steel storage tank (1919), base centre at (0,0); w wide, h tall. Cracks appear with tankCrack(id,t,a).
const tankSvg2 = (id, w = 420, h = 360, c = '#7A4A2A') => `<g id="${id}"><rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" fill="${c}"/><ellipse cx="0" cy="${-h}" rx="${w / 2}" ry="${w * .09}" fill="#8F5A34"/>
  ${[1, 2, 3, 4].map(i => `<line x1="${-w / 2}" y1="${-h * i / 5}" x2="${w / 2}" y2="${-h * i / 5}" stroke="#5A341C" stroke-width="5"/>`).join('')}
  ${[-1, 1].map(s => `<rect x="${s * w / 2 - (s > 0 ? w * .16 : 0)}" y="${-h}" width="${w * .16}" height="${h}" fill="#000" opacity=".14"/>`).join('')}
  <path class="tc" d="M-30 ${-h * .6} L-10 ${-h * .45} L-34 ${-h * .3} L-6 ${-h * .1} M20 ${-h * .55} L42 ${-h * .35} L18 ${-h * .2}" stroke="#1B1B1B" stroke-width="7" fill="none" opacity="0"/></g>`;
function tankCrack(id, t, a) { const g = $(id); if (g) g.querySelector('.tc').setAttribute('opacity', fade(t, a, .25)); }
// Brown syrup wave sweeping right: front edge at fx, height hgt above ground y. Returns a path d string.
function syrupWave(fx, y, hgt, t) { let d = `M-40 ${y + 40} L-40 ${y - hgt * .55}`;
  for (let x = -40; x <= fx; x += 30) { const k = clamp((x + 40) / (fx + 40)); d += ` L${x} ${(y - hgt * (.55 + .45 * Math.pow(k, 3)) + 10 * Math.sin(x / 60 + t * 6)).toFixed(1)}`; }
  return d + ` Q${fx + hgt * .55} ${y - hgt * .95} ${fx + hgt * .35} ${y - hgt * .2} L${fx + hgt * .5} ${y + 40} Z`; }
// Boston street, 1919: brick buildings and the elevated railway on steel legs; ground at y. Returns svg.
function bostonStreet(y = 1060, rail = true) {
  let s = `<rect width="${W}" height="${H}" fill="#B8CBD6"/>${clouds(4, 200)}`;
  const c = ['#9A4E36', '#B5633F', '#8A4430', '#A85A3C', '#7E3E2C'];
  for (let i = 0; i < 6; i++) { const x = i * 200 - 30, top = y - 860 + (i % 3) * 90;
    s += `<rect x="${x}" y="${top}" width="190" height="${y - top}" fill="${c[i % 5]}"/><rect x="${x - 6}" y="${top - 16}" width="202" height="18" fill="#5A2E20"/>`;
    for (let r = 0; r < 8; r++) for (let k = 0; k < 3; k++) if (top + 40 + r * 100 < y - 380) s += `<rect x="${x + 22 + k * 56}" y="${top + 40 + r * 100}" width="36" height="56" fill="#F3E3B8" opacity=".85"/>`;
    s += `<rect x="${x + 70}" y="${y - 110}" width="50" height="110" fill="#3E2418"/>`; }
  if (rail) { s += `<rect x="0" y="${y - 330}" width="${W}" height="34" fill="#4A5560"/><rect x="0" y="${y - 296}" width="${W}" height="10" fill="#36404A"/>`;
    for (let x = 60; x < W; x += 240) s += `<rect x="${x}" y="${y - 296}" width="16" height="296" fill="#4A5560"/><path d="M${x - 30} ${y - 296} L${x + 8} ${y - 250} L${x + 46} ${y - 296}" stroke="#4A5560" stroke-width="8" fill="none"/>`; }
  return s + `<rect y="${y}" width="${W}" height="${H - y}" fill="#6E6A64"/><rect y="${y}" width="${W}" height="14" fill="#8A857E"/>`;
}
// Series badge (20 Dec 2026, TikTok series test): `const SERIES = 'DESASTRES ABSURDOS #1'` in a scene puts a fixed tag in
// the top-left corner of every frame, outside the camera, so a viewer knows it is an episode and follows for the next.
function seriesBadge() {
  if (typeof SERIES === 'undefined' || !SERIES || document.getElementById('series')) return;
  const d = document.createElement('div'); d.id = 'series'; d.textContent = SERIES;
  d.style.cssText = 'position:fixed;left:28px;top:28px;padding:10px 20px;background:#0E1A2B;color:#F2B632;border:5px solid #F2B632;' +
    'border-radius:14px;font:44px Anton, Impact, sans-serif;letter-spacing:1px;z-index:9';
  document.body.appendChild(d);
}
// Glossy molasses wave (20 Dec 2026 redo: the flat brown blob read as mud). syrupSvg2(id) once, then syrup2(id, fx, y, hgt, t):
// amber body with a darker base, a light gloss ribbon along the crest, and drops flying off the front.
const syrupSvg2 = id => `<g id="${id}"><defs><linearGradient id="${id}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B8611E"/><stop offset=".45" stop-color="#7A3A10"/><stop offset="1" stop-color="#3A1806"/></linearGradient></defs>
  <path class="sb" fill="url(#${id}g)"/><path class="sg" fill="none" stroke="#F0A75A" stroke-width="12" stroke-linecap="round" opacity=".85"/><path class="sg2" fill="none" stroke="#FFE2B0" stroke-width="5" stroke-linecap="round" opacity=".8"/>
  ${[...Array(9)].map((_, i) => `<ellipse class="sd" data-p="${i}" rx="${9 + i % 3 * 5}" ry="${12 + i % 3 * 6}" fill="#8A4512"/>`).join('')}</g>`;
function syrup2(id, fx, y, hgt, t) {
  const g = $(id); if (!g) return; if (hgt <= 0) { g.setAttribute('opacity', 0); return; } g.setAttribute('opacity', 1);
  const top = x => { const k = clamp((x + 40) / (fx + 40)); return y - hgt * (.5 + .5 * Math.pow(k, 2.2)) + 12 * Math.sin(x / 70 + t * 5); };
  let d = `M-40 ${y + 60} L-40 ${top(-40)}`, gl = '';
  for (let x = -40; x <= fx; x += 24) { d += ` L${x} ${top(x).toFixed(1)}`; gl += `${gl ? ' L' : 'M'}${x} ${(top(x) + 16).toFixed(1)}`; }
  const cx = fx + hgt * .28, cy = y - hgt * 1.02;  // the curling crest
  d += ` C${fx + hgt * .2} ${y - hgt * 1.05} ${cx + hgt * .12} ${cy + hgt * .1} ${cx} ${y - hgt * .62} Q${fx + hgt * .45} ${y - hgt * .3} ${fx + hgt * .55} ${y + 60} Z`;
  g.querySelector('.sb').setAttribute('d', d); g.querySelector('.sg').setAttribute('d', gl);
  g.querySelector('.sg2').setAttribute('d', `M${fx - hgt * .3} ${top(fx - hgt * .3) + 30} Q${fx} ${y - hgt * .95} ${fx + hgt * .2} ${y - hgt * .9}`);
  g.querySelectorAll('.sd').forEach(e => { const i = +e.dataset.p, k = (t * 1.3 + i / 9) % 1;
    e.setAttribute('cx', fx + hgt * .2 + 40 * i % 160 + 200 * k); e.setAttribute('cy', y - hgt * (.9 - .1 * (i % 4)) + 420 * k * k - 120 * k);
    e.setAttribute('opacity', 1 - k); });
}
// Soft flat clouds drifting in the sky band (0..maxY). clouds(n) once, drift(t) every frame.
function clouds(n = 4, maxY = 360) { let s = ''; for (let i = 0; i < n; i++) s += `<g class="cl" data-p="${i}" data-y="${60 + (i * 97) % maxY}" transform="translate(${(i * 330) % W} ${60 + (i * 97) % maxY}) scale(${.8 + (i % 3) * .2})" opacity=".9"><ellipse cx="0" cy="0" rx="110" ry="38" fill="#F4F7FA"/><ellipse cx="-50" cy="-22" rx="60" ry="36" fill="#F4F7FA"/><ellipse cx="45" cy="-28" rx="70" ry="44" fill="#F4F7FA"/></g>`; return s; }
function drift(t) { document.querySelectorAll('.cl').forEach(e => { const i = +e.dataset.p; e.setAttribute('transform', `translate(${((i * 330 + t * 18) % (W + 300)) - 150} ${e.dataset.y}) scale(${.8 + (i % 3) * .2})`); }); }

// --- 22 Dec 2026: 1904 Olympic marathon and Mike the Headless Chicken pieces ---
// Rooster facing right, feet at (0,0), about 350 tall. head: false draws a clean feathered neck instead (never blood).
// poseRooster(id, t, {x, y, s, dir, walk (steps/s), flap (0..1), peck (0..1), phase}).
const roosterSvg = (id, head = true) => `<g id="${id}">
  ${[[-10, 'rl0', '#C98A1E'], [28, 'rl1', PAL.gold]].map(([x, k, c]) => `<g class="${k}" data-x="${x}"><path d="M${x} -120 L${x} -6 M${x} -6 L${x + 34} 0 M${x} -6 L${x + 20} 8 M${x} -6 L${x - 18} 2" stroke="${c}" stroke-width="11" stroke-linecap="round" fill="none"/></g>`).join('')}
  <g class="rtl"><path d="M-80 -190 Q-190 -220 -170 -340 Q-130 -270 -60 -240 Z" fill="#23303F"/><path d="M-80 -180 Q-220 -170 -230 -280 Q-160 -230 -70 -220 Z" fill="#31445A"/><path d="M-70 -210 Q-140 -280 -100 -370 Q-80 -290 -30 -240 Z" fill="#31445A"/></g>
  <g class="rnk"><path d="M-20 -150 Q50 -200 50 -300 L98 -300 Q130 -220 112 -150 Z" fill="#F5ECD7"/><path d="M50 -300 Q62 -240 40 -196 M72 -300 Q82 -240 70 -180 M96 -300 Q108 -240 100 -180" stroke="#D9C9A0" stroke-width="7" fill="none" stroke-linecap="round"/>
    ${head ? `<path d="M50 -340 Q40 -384 62 -372 Q66 -400 82 -376 Q100 -396 102 -368 Q120 -372 108 -338 Z" fill="${PAL.red}"/><circle cx="78" cy="-322" r="36" fill="#F5ECD7"/><path d="M108 -334 L146 -318 L108 -306 Z" fill="${PAL.gold}"/><path d="M96 -300 Q100 -262 114 -276 Q122 -290 110 -304 Z" fill="${PAL.red}"/><circle class="rey" cx="90" cy="-330" r="6" fill="#1B1B1B"/>`
           : `<ellipse cx="74" cy="-300" rx="25" ry="11" fill="#E59A8C"/><ellipse cx="74" cy="-300" rx="10" ry="5" fill="#8A3F3A"/><path d="M48 -300 l-10 22 l18 -8 l4 22 l14 -16 l12 18 l6 -22 l18 8 l-10 -24" fill="#F5ECD7" stroke="#D9C9A0" stroke-width="4" stroke-linejoin="round"/>`}</g>
  <path d="M-110 -210 Q-90 -90 20 -96 Q122 -100 116 -190 Q60 -220 0 -218 Q-60 -216 -110 -210 Z" fill="#F5ECD7"/>
  <g class="rwg"><path d="M-70 -196 Q0 -216 60 -186 Q40 -120 -30 -126 Q-66 -140 -70 -196 Z" fill="#E3D3AC"/><path d="M-50 -176 Q0 -190 40 -172 M-42 -156 Q0 -168 26 -152" stroke="#BFA873" stroke-width="7" fill="none" stroke-linecap="round"/></g></g>`;
function poseRooster(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, walk: 0, phase: 0, flap: 0, peck: 0 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? 24 * Math.sin(c) : 0;
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.walk ? 7 * Math.abs(Math.sin(c)) : 0) - q.flap * 12 * Math.abs(Math.sin(t * 14))}) scale(${q.dir * q.s} ${q.s})`);
  ['rl0', 'rl1'].forEach((k, i) => { const e = g.querySelector('.' + k); e.setAttribute('transform', `rotate(${i ? -sw : sw} ${e.dataset.x} -120)`); });
  g.querySelector('.rnk').setAttribute('transform', `rotate(${q.peck * 62 + (q.walk ? 5 * Math.sin(c * 2) : 2.5 * Math.sin(t * 2.4 + q.phase))} 40 -170)`);
  g.querySelector('.rwg').setAttribute('transform', `rotate(${q.flap * (35 + 35 * Math.sin(t * 22))} 40 -186)`);
  g.querySelector('.rtl').setAttribute('transform', `rotate(${4 * Math.sin(t * 3 + q.phase)} -70 -200)`); }
// Dog facing right, paws at (0,0). poseDog(id, t, {x, y, s, dir, run, phase}).
const dogSvg = (id, c = '#8A5A32', c2 = '#6B4424') => `<g id="${id}">${[[-62, 'd0', c2], [44, 'd1', c2], [-44, 'd1', c], [62, 'd0', c]].map(([x, k, f]) => `<g class="${k}" data-x="${x}"><rect x="${x - 8}" y="-62" width="16" height="62" rx="8" fill="${f}"/></g>`).join('')}
  <g class="dt"><path d="M-78 -86 Q-120 -110 -116 -150" stroke="${c}" stroke-width="15" stroke-linecap="round" fill="none"/></g><rect x="-90" y="-112" width="172" height="62" rx="31" fill="${c}"/>
  <g class="dh"><path d="M56 -90 L76 -150 L112 -130 L96 -78 Z" fill="${c}"/><circle cx="98" cy="-140" r="33" fill="${c}"/><path d="M106 -160 L158 -146 L156 -134 L108 -126 Z" fill="${c}"/><circle cx="157" cy="-144" r="8" fill="#1B1B1B"/>
  <path class="dj" d="M108 -128 L148 -128 L142 -114 L110 -114 Z" fill="${c2}"/><path d="M112 -128 l6 9 l6 -9 l6 9 l6 -9 l6 9 l4 -9 Z" fill="#FFF"/><path d="M78 -164 L66 -206 L102 -174 Z" fill="${c2}"/><circle cx="110" cy="-150" r="5" fill="#1B1B1B"/><path d="M100 -162 L118 -156" stroke="#1B1B1B" stroke-width="5"/></g></g>`;
function poseDog(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, run: 0, phase: 0 }, p), c = t * 2 * Math.PI * q.run + q.phase, sw = q.run ? 38 * Math.sin(c) : 0;
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.run ? 16 * Math.abs(Math.sin(c)) : 0)}) scale(${q.dir * q.s} ${q.s}) rotate(${q.run ? 5 * Math.sin(c) : 0})`);
  g.querySelectorAll('.d0,.d1').forEach(e => e.setAttribute('transform', `rotate(${e.classList.contains('d0') ? sw : -sw} ${e.dataset.x} -62)`));
  g.querySelector('.dt').setAttribute('transform', `rotate(${14 * Math.sin(t * 12)} -78 -86)`); g.querySelector('.dj').setAttribute('transform', `rotate(${10 + 10 * Math.sin(t * 16)} 108 -128)`); }
// Marathon runner clothes for person(o): o = Object.assign({trousers: skin}, {front: bibSvg('20')}).
const bibSvg = (n, shorts = '#2D5D8C') => `<path d="M-23 -10 L23 -10 L25 24 L3 24 L0 10 L-3 24 L-25 24 Z" fill="${shorts}"/><rect x="-16" y="-58" width="32" height="26" rx="3" fill="#FFFFFF"/><text x="0" y="-38" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="20" fill="#0E1A2B">${n}</text>`;
const RUNNER = (n, coat = '#F5ECD7', o = {}) => Object.assign({ coat, trousers: o.skin || PAL.skin, front: bibSvg(n, o.shorts) }, o);
// Hot country road that scrolls: countrySvg() once, country(t, speed px/s) every frame. Road surface from y = 960 down.
const countrySvg = (sky = ['#F2B66A', '#FBE6B8']) => `<defs><linearGradient id="csky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sky[0]}"/><stop offset="1" stop-color="${sky[1]}"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#csky)"/>
  <g id="csun"><circle cx="850" cy="400" r="150" fill="#FFF3C4" opacity=".45"/><circle cx="850" cy="400" r="105" fill="#FFF3C4"/></g><path d="${wave(800, 45, 700, 1)}" fill="#C9A95A"/><path d="${wave(880, 24, 460, 3)}" fill="#A88F45"/><rect y="960" width="${W}" height="${H - 960}" fill="#D9B27C"/><rect y="960" width="${W}" height="14" fill="#B98F58"/>
  ${[0, 1, 2, 3, 4, 5].map(i => `<g class="cpost" data-p="${i}"><rect x="-9" y="840" width="18" height="124" fill="#7A5A3A"/><rect x="0" y="864" width="232" height="12" fill="#8A6A45"/><rect x="0" y="908" width="232" height="12" fill="#8A6A45"/></g>`).join('')}
  ${[...Array(9)].map((_, i) => `<ellipse class="cpeb" data-p="${i}" cy="${1010 + (i * 83) % 310}" rx="${16 + i % 3 * 10}" ry="${5 + i % 3 * 2}" fill="#B98F58"/>`).join('')}`;
function country(t, v = 260) { const m = (a, n) => ((a % n) + n) % n;
  document.querySelectorAll('.cpost').forEach(e => e.setAttribute('transform', `translate(${m(+e.dataset.p * 232 - t * v * .7, 1392) - 240} 0)`));
  document.querySelectorAll('.cpeb').forEach(e => e.setAttribute('cx', m(+e.dataset.p * 167 - t * v, 1300) - 100));
  const s = $('csun'); if (s) s.setAttribute('transform', `translate(850 400) scale(${1 + .04 * Math.sin(t * 3)}) translate(-850 -400)`); }
// Dust puffs behind something at (x, y): dustSvg(n) once, dust(t, x, y).
const dustSvg = (n = 8) => [...Array(n)].map((_, i) => `<circle class="dst" data-p="${i / n}" r="40" fill="#E9CFA0"/>`).join('');
function dust(t, x, y, s = 1) { document.querySelectorAll('.dst').forEach((e, i) => { const k = (t * 1.1 + +e.dataset.p) % 1; e.setAttribute('cx', x - 300 * k * s); e.setAttribute('cy', y - 70 * k * s - (i % 3) * 14); e.setAttribute('r', (18 + 60 * k) * s); e.setAttribute('opacity', .7 * (1 - k)); }); }
// 1904 open motor car facing right, wheels at y = 0; draw passengers before it. autoCar(id, t, x, y, s, speed).
const autoSvg = (id, c = '#B5332A') => `<g id="${id}"><path d="M-210 -80 L-210 -190 Q-206 -214 -176 -210 L-150 -118 L20 -118 L36 -160 L176 -160 L196 -80 Z" fill="${c}"/><rect x="-220" y="-88" width="430" height="20" rx="8" fill="#2A1A10"/><path d="M36 -160 L176 -160 L180 -146 L32 -146 Z" fill="#E2B93B"/>
  <path d="M30 -118 L-6 -196" stroke="#2A1A10" stroke-width="9"/><path d="M-34 -188 L20 -204" stroke="#2A1A10" stroke-width="11" stroke-linecap="round"/><circle cx="196" cy="-132" r="17" fill="#E2B93B"/><circle cx="202" cy="-132" r="9" fill="#FFF3C4"/>
  ${[-138, 128].map(x => `<g class="aw" data-x="${x}"><circle cx="${x}" cy="-54" r="54" fill="#1B1B1B"/><circle cx="${x}" cy="-54" r="42" fill="#D9B27C"/>${[0, 45, 90, 135].map(a => `<line x1="${x - 42}" y1="-54" x2="${x + 42}" y2="-54" stroke="#6B3F27" stroke-width="7" transform="rotate(${a} ${x} -54)"/>`).join('')}<circle cx="${x}" cy="-54" r="12" fill="#1B1B1B"/></g>`).join('')}</g>`;
function autoCar(id, t, x, y, s = 1, v = 260) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y + 4 * Math.sin(t * 23)}) scale(${s})`); g.querySelectorAll('.aw').forEach(e => e.setAttribute('transform', `rotate(${t * v} ${e.dataset.x} -54)`)); }
// Cheering crowd: rows of heads with arms, ground of the last row at y. crowdSvg(y, rows) once, crowd(t, energy).
const crowdSvg = (y = 900, rows = 3, n = 11) => { let s = ''; const c = ['#7A2E4A', '#2D5D8C', '#5E7A3B', '#8A6A45', '#3E4C5E', '#B5462E'], hats = ['#3A2A1E', '#E8D9B4', '#2B2B2B'];
  for (let r = 0; r < rows; r++) for (let i = 0; i < n; i++) { const x = i * (1180 / n) - 20 + (r % 2) * 50, b = y - (rows - 1 - r) * 78, k = r * 7 + i;
    s += `<g class="cw" data-p="${k}"><line x1="${x + 20}" y1="${b - 70}" x2="${x + 44}" y2="${b - 150}" stroke="${c[k % 6]}" stroke-width="15" stroke-linecap="round"/><path d="M${x - 36} ${b} L${x - 32} ${b - 74} Q${x} ${b - 100} ${x + 32} ${b - 74} L${x + 36} ${b} Z" fill="${c[k % 6]}"/><circle cx="${x}" cy="${b - 112}" r="27" fill="${k % 4 === 3 ? PAL.skin2 : PAL.skin}"/><path d="M${x - 40} ${b - 126} L${x + 40} ${b - 126} L${x + 24} ${b - 134} L${x + 20} ${b - 156} L${x - 20} ${b - 156} L${x - 24} ${b - 134} Z" fill="${hats[k % 3]}"/><circle cx="${x + 8}" cy="${b - 112}" r="3.5" fill="#1B1B1B"/></g>`; }
  return s; };
function crowd(t, e = 1) { document.querySelectorAll('.cw').forEach(g => g.setAttribute('transform', `translate(0 ${-14 * e * Math.abs(Math.sin(t * 5 + +g.dataset.p * 1.7))})`)); }
// Glass bottle with a label, base centre at (0,0), about 210 tall. skull: true adds the poison mark.
const bottleSvg = (id, c = '#4E7A4A', text = '', skull = false) => `<g id="${id}"><rect x="-17" y="-206" width="34" height="26" rx="5" fill="#8A5A32"/><path d="M-15 -184 L15 -184 L17 -140 Q50 -126 50 -96 L50 -10 Q50 0 40 0 L-40 0 Q-50 0 -50 -10 L-50 -96 Q-50 -126 -17 -140 Z" fill="${c}"/><path d="M-36 -98 L-36 -20" stroke="#FFFFFF" stroke-width="8" opacity=".35" stroke-linecap="round"/><rect x="-50" y="-98" width="100" height="76" fill="#F5ECD7"/>
  ${skull ? `<circle cx="0" cy="-66" r="22" fill="#1B1B1B"/><rect x="-13" y="-52" width="26" height="18" rx="4" fill="#1B1B1B"/><circle cx="-8" cy="-66" r="6" fill="#F5ECD7"/><circle cx="8" cy="-66" r="6" fill="#F5ECD7"/><path d="M-5 -46 L-5 -36 M5 -46 L5 -36" stroke="#F5ECD7" stroke-width="3"/>` : `<text x="0" y="-48" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="${Math.min(34, 170 / Math.max(1, text.length))}" fill="#1B1B1B">${text}</text>`}</g>`;
const eggSvg = id => `<g id="${id}"><path d="M0 -130 Q52 -90 52 -44 Q50 0 0 0 Q-50 0 -52 -44 Q-52 -90 0 -130 Z" fill="#FFF8E8"/><path d="M-26 -80 Q-30 -50 -24 -34" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" fill="none"/><path d="M20 -8 Q44 -24 42 -54" stroke="#E3D3AC" stroke-width="8" stroke-linecap="round" fill="none"/></g>`;
const appleSvg = (x, y, s = 1, bad = true) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0 -44 Q-46 -60 -44 -16 Q-36 26 0 16 Q36 26 44 -16 Q46 -60 0 -44 Z" fill="${bad ? '#A8472E' : '#D63B2F'}"/><path d="M0 -44 Q2 -62 12 -70" stroke="#4A2E1A" stroke-width="6" fill="none"/>${bad ? '<ellipse cx="18" cy="-14" rx="15" ry="12" fill="#5A3A1E"/><circle cx="-16" cy="-2" r="7" fill="#5A3A1E"/><path d="M20 -16 q12 -16 22 -4 q8 10 18 0" stroke="#9CC36A" stroke-width="8" fill="none" stroke-linecap="round"/>' : ''}</g>`;
const medalSvg = id => `<g id="${id}"><path d="M-46 -150 L-14 -30 L14 -30 L46 -150 Z" fill="${PAL.red}"/><path d="M-20 -150 L-4 -34 L4 -34 L20 -150 Z" fill="#F5ECD7"/><circle r="70" cy="20" fill="#C98A1E"/><circle r="56" cy="20" fill="${PAL.gold}"/><text x="0" y="50" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="84" fill="#8A5A10">1</text></g>`;
// Pop a prop in at (x, y): scale 0 -> s from t0, then float.
function popAt(id, t, t0, x, y, s = 1, b = 1e9) { const g = $(id); if (!g) return; const k = back(fade(t, t0, .35)); g.setAttribute('opacity', span(t, t0, b, .2)); g.setAttribute('transform', `translate(${x} ${y + 8 * Math.sin(t * 3 + x)}) rotate(${5 * Math.sin(t * 2.2 + y)}) scale(${Math.max(.01, s * k)})`); }
// 1940s farmyard: barn, fence, grass, chopping block optional. Ground at y = 960.
const farmSvg = (night = false) => { const c = night ? ['#1B2A4A', '#4A4A78', '#3A3A4E', '#5A2A30', '#2E4A3A', '#6E5A48'] : ['#7FB8DA', '#E6F1EE', '#8FAF6A', '#B03A2E', '#6E9A52', '#C9A36B'];
  return `<defs><linearGradient id="fsky${+night}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${c[0]}"/><stop offset="1" stop-color="${c[1]}"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#fsky${+night})"/>${night ? stars(40, 500) : clouds(3, 200)}
  <path d="${wave(820, 50, 800, 2)}" fill="${c[2]}"/><g><path d="M60 970 L60 620 L130 500 L290 430 L450 500 L520 620 L520 970 Z" fill="${c[3]}"/><path d="M40 632 L126 488 L290 414 L454 488 L540 632" stroke="#F5ECD7" stroke-width="18" fill="none" stroke-linejoin="round"/><rect x="190" y="720" width="200" height="250" fill="#7A241C"/><path d="M190 720 L390 970 M390 720 L190 970 M190 720 L390 720 L390 970 L190 970 Z" stroke="#F5ECD7" stroke-width="12" fill="none"/><rect x="245" y="540" width="90" height="90" fill="#7A241C" stroke="#F5ECD7" stroke-width="10"/></g>
  ${[0, 1, 2, 3, 4].map(i => `<rect x="${570 + i * 120}" y="820" width="20" height="150" rx="6" fill="#F5ECD7"/>`).join('')}<rect x="560" y="850" width="540" height="18" fill="#F5ECD7"/><rect x="560" y="910" width="540" height="18" fill="#F5ECD7"/>
  <rect y="960" width="${W}" height="${H - 960}" fill="${c[4]}"/><path d="M0 1050 Q540 990 1080 1060 L1080 1350 L0 1350 Z" fill="${c[5]}"/>`; };
const blockSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-80" y="-120" width="160" height="120" rx="10" fill="#7A5230"/><ellipse cx="0" cy="-120" rx="80" ry="22" fill="#D9B27C"/><ellipse cx="0" cy="-120" rx="48" ry="12" fill="none" stroke="#A97F4A" stroke-width="5"/></g>`;
// Props for person({hold}): axe and eyedropper, hand at (0,0).
const axeSvg = `<g><rect x="-4" y="-20" width="8" height="112" rx="4" fill="#8A5A32"/><path d="M2 68 L38 56 Q48 78 38 100 L2 90 Z" fill="#B8C2CC"/><path d="M38 56 Q48 78 38 100" stroke="#F1F5F8" stroke-width="5" fill="none"/></g>`;
const dropperSvg = `<g><ellipse cx="0" cy="-6" rx="9" ry="14" fill="${PAL.red}"/><path d="M-6 6 L6 6 L5 44 L1 60 L-1 60 L-5 44 Z" fill="#DCEFF7" stroke="#7FA8BC" stroke-width="2"/><path d="M-4 22 L4 22 L4 44 L1 56 L-1 56 L-4 44 Z" fill="#FFFFFF"/></g>`;
// Striped sideshow tent, base centre at (0,0), 760 wide.
const showTent = (x, y, s = 1, c1 = '#C0392B', c2 = '#F5ECD7') => `<g transform="translate(${x} ${y}) scale(${s})">${[...Array(8)].map((_, i) => `<path d="M${-380 + i * 95} 0 L${-380 + i * 95} -330 L${-285 + i * 95} -330 L${-285 + i * 95} 0 Z" fill="${i % 2 ? c2 : c1}"/><path d="M${-420 + i * 105} -320 L0 -640 L${-315 + i * 105} -320 Q${-367 + i * 105} -276 ${-420 + i * 105} -320 Z" fill="${i % 2 ? c1 : c2}"/>`).join('')}<path d="M-90 0 L-60 -230 L60 -230 L90 0 Z" fill="#2A1420"/><rect x="-5" y="-720" width="10" height="90" fill="#4A2E1A"/><path d="M5 -718 L80 -695 L5 -670 Z" fill="${PAL.gold}"/></g>`;

// --- 23 Dec 2026: Eggnog Riot (West Point, 1826) and Frank Hayes (Belmont Park, 1923) pieces ---
// Race horse with a jockey, facing right, hooves on y = 0, about 330 tall without the rider. o: {c, c2, mane, silk, silk2, rider}.
// poseHorse(id, t, {x, y, s, dir, run (strides/s), phase, rot (deg, for jumps), tuck (0..1 legs folded), slump (0..1 rider collapses on the neck), shock}).
const HLEG = (k, x, c) => `<g class="hl" data-k="${k}" data-x="${x}"><path d="M0 0 L0 74" stroke="${c}" stroke-width="30" stroke-linecap="round"/><g class="hk"><path d="M0 0 L0 74" stroke="${c}" stroke-width="18" stroke-linecap="round"/><path d="M-11 68 L15 68 L19 88 L-11 88 Z" fill="#2A1A10"/></g></g>`;
function horseSvg(id, o = {}) { const c = Object.assign({ c: '#8A4B26', c2: '#6E3A1C', mane: '#2E1A10', silk: '#2D5D8C', silk2: PAL.gold, rider: true, n: '' }, o);
  return `<g id="${id}">${HLEG(0, -98, c.c2)}${HLEG(2, 88, c.c2)}<g class="htl"><path d="M-138 -214 Q-230 -240 -262 -150 Q-216 -186 -128 -186 Z" fill="${c.mane}"/></g>
  <path d="M-146 -196 Q-150 -262 -70 -258 Q0 -240 70 -256 Q140 -256 134 -190 Q120 -134 40 -138 Q-40 -122 -96 -134 Q-142 -146 -146 -196 Z" fill="${c.c}"/>${HLEG(1, -104, c.c)}${HLEG(3, 96, c.c)}
  <g class="hn"><path d="M58 -244 Q120 -330 168 -372 L214 -338 Q176 -270 136 -178 Z" fill="${c.c}"/><path d="M56 -250 Q110 -340 166 -384 L176 -362 Q128 -316 88 -238 Z" fill="${c.mane}"/>
    <path d="M160 -386 Q196 -398 214 -376 L282 -318 Q290 -292 262 -290 L200 -320 Q164 -340 160 -386 Z" fill="${c.c}"/><path d="M166 -382 L166 -424 L190 -390 Z" fill="${c.c2}"/><path d="M212 -376 L236 -354 L222 -318 L200 -334 Z" fill="#F5ECD7" opacity=".9"/><circle class="hey" cx="204" cy="-364" r="6.5" fill="#1B1B1B"/><circle cx="270" cy="-306" r="4" fill="#2A1A10"/>
    <path d="M250 -334 L240 -298 M246 -316 L196 -352" stroke="#2A1A10" stroke-width="6" fill="none"/></g>
  ${c.rider ? `<path d="M-46 -262 L44 -258 L36 -206 L-38 -206 Z" fill="${c.silk2}"/>${c.n ? `<text x="-2" y="-214" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="40" fill="#0E1A2B">${c.n}</text>` : ''}
  <path d="M-10 -276 L44 -236 L12 -186" stroke="#F5ECD7" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" fill="none"/><path d="M16 -196 L6 -170 L36 -166" stroke="#1B1B1B" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <g class="jt"><rect x="-26" y="-372" width="52" height="104" rx="22" fill="${c.silk}"/><path d="M-26 -336 L26 -336 L26 -308 L-26 -308 Z" fill="${c.silk2}"/>
    <g class="jh"><circle cx="8" cy="-398" r="31" fill="${PAL.skin}"/><path d="M-26 -404 Q-22 -442 10 -442 Q40 -440 42 -408 L62 -402 L-26 -402 Z" fill="${c.silk2}"/><circle class="jey" cx="24" cy="-394" r="5" fill="#1B1B1B"/><path class="jcl" d="M16 -394 q8 6 16 0" stroke="#1B1B1B" stroke-width="4" fill="none" opacity="0"/><path class="jbr" d="M15 -408 L32 -410" stroke="#1B1B1B" stroke-width="4" stroke-linecap="round"/><path class="jm" d="M18 -380 Q26 -376 32 -381" stroke="#1B1B1B" stroke-width="3.5" fill="none"/></g>
    <g class="ja"><path d="M4 -352 L4 -286" stroke="${c.silk}" stroke-width="20" stroke-linecap="round"/><circle cx="4" cy="-278" r="11" fill="${PAL.skin}"/></g></g>` : ''}</g>`; }
function poseHorse(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, run: 0, phase: 0, rot: 0, tuck: 0, slump: 0, shock: 0 }, p);
  const c = t * 2 * Math.PI * q.run + q.phase, on = q.run ? 1 : 0, b = on * Math.sin(c), u = clamp(q.slump);
  g.setAttribute('transform', `translate(${q.x} ${q.y - on * 16 * Math.abs(Math.sin(c / 2 + .6))}) scale(${q.dir * q.s} ${q.s}) rotate(${q.rot + 3 * b} 0 -190)`);
  g.querySelectorAll('.hl').forEach(e => { const k = +e.dataset.k, f = k > 1, ph = c + (f ? Math.PI : 0) + (k % 2) * .6;
    const up = lerp(on * 46 * Math.sin(ph), f ? -62 : 48, q.tuck), kn = lerp(on * 74 * Math.max(0, Math.cos(ph)), f ? 112 : 34, q.tuck);
    e.setAttribute('transform', `translate(${e.dataset.x} -162) rotate(${up})`); e.querySelector('.hk').setAttribute('transform', `translate(0 74) rotate(${kn})`); });
  g.querySelector('.hn').setAttribute('transform', `rotate(${on * 7 * Math.sin(c + .8) + 2 * Math.sin(t * 1.7 + q.phase)} 96 -210)`);
  g.querySelector('.htl').setAttribute('transform', `rotate(${on * 16 * Math.sin(c + 2) + 6 * Math.sin(t * 2.3) + (on ? 14 : -26)} -136 -206)`);
  const j = g.querySelector('.jt'); if (!j) return;
  j.setAttribute('transform', `rotate(${lerp(on ? 34 + 5 * b : 6 + 2 * Math.sin(t * 2), 66 + 5 * b, ease(u))} 0 -276)`);
  g.querySelector('.jh').setAttribute('transform', `rotate(${lerp(on ? -30 : -4, 28 + 9 * b, u)} 4 -372)`);
  g.querySelector('.ja').setAttribute('transform', `rotate(${lerp(on ? -72 + 10 * b : -50, -58 + 20 * b, u)} 4 -352)`);
  g.querySelector('.jey').setAttribute('opacity', u > .5 ? 0 : 1); g.querySelector('.jey').setAttribute('r', 5 + 3 * q.shock); g.querySelector('.jcl').setAttribute('opacity', u > .5 ? 1 : 0);
  g.querySelector('.jbr').setAttribute('transform', `translate(0 ${-7 * q.shock})`); g.querySelector('.jm').setAttribute('d', q.shock > .4 ? 'M19 -382 Q26 -368 32 -382 Q26 -386 19 -382' : u > .5 ? 'M18 -379 L31 -379' : 'M18 -380 Q26 -375 32 -382'); }
// Race course: grandstand, crowd, scrolling white rails and striped turf (running surface from y = 960). track(t, speed) every frame.
const trackSvg = (rows = 4) => `<rect width="${W}" height="${H}" fill="#9FD0EA"/>${clouds(4, 240)}<rect y="470" width="${W}" height="380" fill="#B9835A"/><path d="M-20 480 L-20 400 L1100 400 L1100 480 Z" fill="#7A2E2E"/>${[0, 1, 2, 3, 4, 5].map(i => `<rect x="${40 + i * 195}" y="470" width="14" height="300" fill="#F5ECD7"/><path d="M${47 + i * 195} 400 L${47 + i * 195} 330 L${107 + i * 195} 350 L${47 + i * 195} 370" fill="${i % 2 ? PAL.gold : PAL.red}" stroke="#F5ECD7" stroke-width="5"/>`).join('')}${crowdSvg(850, rows)}
  <rect y="845" width="${W}" height="${H - 845}" fill="#5E9A4A"/>${[...Array(8)].map((_, i) => `<path class="tst" data-p="${i}" d="M0 960 L90 960 L10 1350 L-110 1350 Z" fill="#6FAE57"/>`).join('')}<rect y="952" width="${W}" height="8" fill="#4C8240"/>
  ${[...Array(8)].map((_, i) => `<g class="trl" data-p="${i}"><rect x="-8" y="868" width="16" height="92" fill="#FFFFFF"/></g>`).join('')}<rect y="862" width="${W}" height="18" fill="#FFFFFF"/>`;
function track(t, v = 420) { const m = (a, n) => ((a % n) + n) % n; drift(t);
  document.querySelectorAll('.trl').forEach(e => e.setAttribute('transform', `translate(${m(+e.dataset.p * 170 - t * v * .8, 1360) - 120} 0)`));
  document.querySelectorAll('.tst').forEach(e => e.setAttribute('transform', `translate(${m(+e.dataset.p * 180 - t * v, 1440) - 140} 0)`)); }
// Brush fence for the steeplechase, base centre at (0,0); move the group with a transform.
const hedgeSvg = id => `<g id="${id}"><rect x="-74" y="-64" width="148" height="64" fill="#8A5A32"/><path d="M-80 -60 ${[...Array(9)].map((_, i) => `L${-76 + i * 19} ${i % 2 ? -150 : -172}`).join(' ')} L80 -60 Z" fill="#2F6B3A"/><path d="M-50 -70 L-54 -140 M-16 -70 L-14 -146 M20 -70 L18 -140 M52 -70 L56 -140" stroke="#4C8A50" stroke-width="7"/><rect x="-86" y="-190" width="14" height="190" fill="#FFFFFF"/><rect x="72" y="-190" width="14" height="190" fill="#FFFFFF"/></g>`;
// Winning post, base at (0,0).
const winPostSvg = (id, text = 'FINISH') => `<g id="${id}"><rect x="-10" y="-640" width="20" height="640" fill="#FFFFFF"/>${[0, 1, 2, 3].map(i => `<rect x="-10" y="${-600 + i * 150}" width="20" height="70" fill="${PAL.red}"/>`).join('')}<circle cx="0" cy="-660" r="46" fill="${PAL.red}" stroke="#FFF" stroke-width="10"/><rect x="${-text.length * 19 - 20}" y="-590" width="${text.length * 38 + 40}" height="92" rx="8" fill="#FFFFFF" stroke="${PAL.red}" stroke-width="8"/><text x="0" y="-520" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="70" fill="${PAL.red}">${text}</text></g>`;
// West Point cadet and officer clothes for person(o).
const CADET = (i = 0, o = {}) => Object.assign({ coat: '#8792A2', trousers: '#EDEFF2', hat: 'hair', hair: ['#3A2A1E', '#8A5A2A', '#111', '#C98E62', '#5A3A22'][i % 5], front: `<path d="M-20 -66 L20 -14 M20 -66 L-20 -14" stroke="#FFFFFF" stroke-width="7"/><circle cx="0" cy="-40" r="5.5" fill="${PAL.gold}"/><path d="M-12 -73 L12 -73" stroke="#1B1B1B" stroke-width="7"/>` }, o);
const OFFICER = (o = {}) => Object.assign({ coat: '#1F3A5F', trousers: '#EDEFF2', hat: 'cap', hatColor: '#16263C', front: `<path d="M0 -70 L0 2" stroke="${PAL.gold}" stroke-width="3"/>${[-58, -40, -22, -4].map(y => `<circle cx="-7" cy="${y}" r="3" fill="${PAL.gold}"/><circle cx="7" cy="${y}" r="3" fill="${PAL.gold}"/>`).join('')}<rect x="-27" y="-73" width="17" height="9" rx="4" fill="${PAL.gold}"/><rect x="10" y="-73" width="17" height="9" rx="4" fill="${PAL.gold}"/>` }, o);
// Props for person({hold}), hand at (0,0), arm along +y: mug of eggnog, sword, log, playing cards.
const mugSvg = `<g transform="rotate(100)"><path d="M10 -6 Q28 -6 26 10 Q24 22 9 20" stroke="#C9CDD3" stroke-width="5" fill="none"/><rect x="-13" y="-16" width="26" height="40" rx="4" fill="#C9CDD3"/><ellipse cx="0" cy="-17" rx="16" ry="8" fill="#FBEFC2"/><circle cx="-4" cy="-19" r="2" fill="#8A4A1E"/><circle cx="5" cy="-17" r="2" fill="#8A4A1E"/></g>`;
const sabreSvg = `<g><rect x="-14" y="8" width="28" height="6" rx="3" fill="${PAL.gold}"/><path d="M-4 14 L4 14 L3 112 L0 122 L-3 112 Z" fill="#DDE4EA" stroke="#8E9AA6" stroke-width="1.5"/></g>`;
const logSvg = `<g transform="rotate(70)"><rect x="-38" y="-9" width="76" height="20" rx="9" fill="#7A5230"/><ellipse cx="38" cy="1" rx="6" ry="10" fill="#D9B27C"/></g>`;
// Barracks room at night (floor from y = 960): stone wall, snowy windows (class "bwin"), lantern. broken: true draws smashed panes.
const roomSvg = (broken = false, wall = '#5B6474') => `<rect width="${W}" height="${H}" fill="${wall}"/>${[...Array(9)].map((_, r) => [...Array(7)].map((_, k) => `<rect x="${k * 180 - (r % 2) * 90}" y="${r * 108}" width="172" height="100" rx="8" fill="#FFFFFF" opacity="${.03 + ((r * 3 + k * 5) % 4) * .018}"/>`).join('')).join('')}
  ${[150, 690].map((x, i) => `<g class="bwin"><rect x="${x}" y="330" width="240" height="330" rx="6" fill="#16263C"/>${[...Array(12)].map((_, k) => `<circle class="wsn" data-p="${k / 12}" data-x="${x + 12 + (k * 67) % 216}" r="6" fill="#FFFFFF"/>`).join('')}${broken ? `<path d="M${x + 30} 350 L${x + 104} 430 L${x + 150} 344 L${x + 160} 470 L${x + 226} 500 L${x + 140} 540 L${x + 120} 640 L${x + 90} 540 L${x + 14} 520 L${x + 74} 460 Z" fill="#07101C"/><path d="M${x + 30} 350 L${x + 104} 430 L${x + 150} 344 L${x + 160} 470 L${x + 226} 500 L${x + 140} 540 L${x + 120} 640 L${x + 90} 540 L${x + 14} 520 L${x + 74} 460 Z" fill="none" stroke="#BFD6E2" stroke-width="6"/>` : ''}<path d="M${x + 120} 330 L${x + 120} 660 M${x} 495 L${x + 240} 495" stroke="#D9CBB0" stroke-width="${broken ? 0 : 12}"/><rect x="${x}" y="330" width="240" height="330" rx="6" fill="none" stroke="#D9CBB0" stroke-width="16"/><rect x="${x - 20}" y="655" width="280" height="24" fill="#D9CBB0"/><path d="M${x - 10} 656 Q${x + 60} 630 ${x + 130} 648 Q${x + 200} 636 ${x + 250} 656 Z" fill="#FFFFFF"/></g>`).join('')}
  <rect y="960" width="${W}" height="${H - 960}" fill="#7A5230"/>${[0, 1, 2, 3].map(i => `<rect y="${1040 + i * 84}" width="${W}" height="5" fill="#5E3C20"/>`).join('')}<rect y="936" width="${W}" height="28" fill="#4A2E1A"/>
  <circle class="lmp" cx="540" cy="430" r="190" fill="#FFD98A" opacity=".22"/><path d="M540 0 L540 350" stroke="#2A1A10" stroke-width="7"/><path d="M506 350 L574 350 L590 450 L490 450 Z" fill="#FFE3A0" stroke="#2A1A10" stroke-width="9"/>`;
function room(t) { document.querySelectorAll('.wsn').forEach(e => { const k = (t * .35 + +e.dataset.p * 1.7) % 1; e.setAttribute('cx', +e.dataset.x + 10 * Math.sin(t * 2 + k * 9)); e.setAttribute('cy', 344 + k * 300); });
  document.querySelectorAll('.lmp').forEach(e => e.setAttribute('opacity', .2 + .05 * Math.sin(t * 9))); }
// Punch bowl of eggnog with foam, base centre at (0,0). steam: class "stm" rises with bowl(id, t, x, y, s).
const bowlSvg = id => `<g id="${id}">${[0, 1, 2].map(i => `<path class="stm" data-p="${i}" d="M${-50 + i * 50} -190 q22 -30 0 -60 q-22 -30 0 -60" stroke="#FFFFFF" stroke-width="10" fill="none" stroke-linecap="round"/>`).join('')}<path d="M-46 0 L46 0 L30 -28 L-30 -28 Z" fill="#9AA5B1"/><path d="M-150 -150 Q-140 -24 0 -22 Q140 -24 150 -150 Z" fill="#C9D2DB"/><path d="M-118 -130 Q-104 -54 -40 -44" stroke="#FFFFFF" stroke-width="12" fill="none" stroke-linecap="round" opacity=".7"/><ellipse cx="0" cy="-150" rx="150" ry="38" fill="#FBEFC2" stroke="#E4EAF0" stroke-width="9"/>
  ${[[-80, -156, 24], [-30, -168, 30], [36, -160, 34], [90, -152, 22], [0, -144, 24]].map(a => `<ellipse cx="${a[0]}" cy="${a[1]}" rx="${a[2]}" ry="${a[2] * .5}" fill="#FFFFFF"/>`).join('')}${[[-60, -148], [10, -158], [60, -150], [-10, -138]].map(a => `<circle cx="${a[0]}" cy="${a[1]}" r="4" fill="#8A4A1E"/>`).join('')}</g>`;
function bowl(id, t, x, y, s = 1) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) scale(${s})`); g.querySelectorAll('.stm').forEach(e => { const i = +e.dataset.p, k = (t * .5 + i / 3) % 1; e.setAttribute('transform', `translate(${8 * Math.sin(t * 2 + i)} ${-50 * k})`); e.setAttribute('opacity', .6 * Math.sin(k * Math.PI)); }); }
const tableSvg = (x, y, w = 560) => `<g transform="translate(${x} ${y})"><rect x="${-w / 2 + 30}" y="-150" width="26" height="150" fill="#4A2E1A"/><rect x="${w / 2 - 56}" y="-150" width="26" height="150" fill="#4A2E1A"/><rect x="${-w / 2}" y="-172" width="${w}" height="34" rx="8" fill="#8A5A32"/></g>`;
// Snowy fort-like academy at night, ground from y = 960.
const academySvg = () => `<defs><linearGradient id="acs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101E38"/><stop offset="1" stop-color="#3B4C78"/></linearGradient></defs><rect width="${W}" height="${H}" fill="url(#acs)"/>${stars(40, 420)}<path d="${wave(760, 60, 800, 1)}" fill="#2A3858"/>
  ${[[90, 520, 900, 450]].map(([x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#8A8F9C"/>${[...Array(12)].map((_, i) => `<rect x="${x + i * 77}" y="${y - 40}" width="46" height="42" fill="#8A8F9C"/><rect x="${x + i * 77 - 3}" y="${y - 52}" width="52" height="16" rx="7" fill="#FFFFFF"/>`).join('')}${[...Array(3)].map((_, r) => [...Array(8)].map((_, k) => (r === 2 && (k === 3 || k === 4)) ? '' : `<rect class="aw" data-p="${r * 8 + k}" x="${x + 40 + k * 108}" y="${y + 50 + r * 130}" width="56" height="78" rx="4" fill="#FFD98A"/>`).join('')).join('')}`).join('')}<path d="M470 970 L470 830 Q540 760 610 830 L610 970 Z" fill="#4A2E1A"/>
  <path d="M0 970 Q300 930 560 962 Q820 940 1080 970 L1080 1350 L0 1350 Z" fill="#E8EFF7"/><path d="M0 1130 Q500 1080 1080 1140 L1080 1350 L0 1350 Z" fill="#FFFFFF"/>`;
// Rowing boat facing right, waterline y = 0; put people before it. Barrels in the stern.
const nightBoatSvg = id => `<g id="${id}"><path d="M-330 -84 L330 -84 Q300 30 210 40 L-230 40 Q-310 24 -330 -84 Z" fill="#7A5230"/><path d="M-330 -84 L330 -84 L324 -62 L-324 -62 Z" fill="#A9733F"/><path class="oar" d="M40 -90 L-90 90" stroke="#D9B27C" stroke-width="15" stroke-linecap="round"/></g>`;
const kegSvg = (x, y, s = 1, text = '') => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-60 -140 Q-84 -70 -60 0 L60 0 Q84 -70 60 -140 Z" fill="#8A5A32"/><path d="M-71 -106 L71 -106 M-71 -34 L71 -34" stroke="#3A3A3A" stroke-width="10"/><ellipse cx="0" cy="-140" rx="60" ry="15" fill="#B98F58"/><text x="0" y="-54" text-anchor="middle" font-family="Anton, Impact, sans-serif" font-size="38" fill="#F5ECD7">${text}</text></g>`;
// "Forbidden" ring around something drawn at (0,0), radius 120. Pop it with popAt.
const banSvg = (id, inner) => `<g id="${id}"><circle r="120" fill="#F5ECD7"/>${inner}<circle r="112" fill="none" stroke="${PAL.red}" stroke-width="24"/><path d="M-78 -78 L78 78" stroke="${PAL.red}" stroke-width="24"/></g>`;

// --- 24 Dec 2026: Kentucky Meat Shower and Wojtek the soldier bear pieces ---
// Chunk of meat, about 70 px wide, centred at (0,0).
const meatChunk = (i = 0) => `<path d="${['M-34 -6 Q-30 -30 -4 -26 Q26 -32 34 -8 Q40 18 14 24 Q-12 32 -30 18 Q-40 8 -34 -6 Z', 'M-30 -18 Q-6 -34 20 -24 Q40 -10 30 12 Q12 30 -14 24 Q-40 12 -30 -18 Z', 'M-24 -24 Q10 -30 30 -14 Q32 10 20 26 Q-10 28 -28 14 Q-38 -8 -24 -24 Z'][i % 3]}" fill="${['#C23B3B', '#A92F35', '#D2504A'][i % 3]}" stroke="#7E1F28" stroke-width="5"/><path d="M-18 -8 Q0 -18 18 -6 M-14 10 Q2 2 16 12" stroke="#F3C9BC" stroke-width="6" fill="none" stroke-linecap="round"/>`;
// Meat rain: meatSvg(n) once, then meatRain(t, y0, y1, o) every frame. Chunks are already falling at t = 0, land between y0 and y1 with a
// small bounce and stay. o: {start (s), every (s between chunks), size}.
const meatSvg = (n = 40) => [...Array(n)].map((_, i) => `<g class="mt" data-p="${i}">${meatChunk(i)}</g>`).join('');
function meatRain(t, y0, y1, o = {}) { const q = Object.assign({ start: -.9, every: .11, size: 1 }, o);
  document.querySelectorAll('.mt').forEach(e => { const i = +e.dataset.p, k = t - q.start - i * q.every, x = 40 + (i * 379) % (W - 80), y = lerp(y0, y1, (i * 53 % 100) / 100), f = .75;
    const u = k / f, b = u > 1 ? 34 * Math.max(0, 1 - (u - 1) / .4) * Math.abs(Math.sin((u - 1) / .4 * Math.PI)) : 0, s = q.size * (.8 + (i % 4) * .15) * lerp(.75, 1.05, (y - y0) / (y1 - y0 + 1));
    e.setAttribute('opacity', k > 0 ? 1 : 0); e.setAttribute('transform', `translate(${x} ${u < 1 ? lerp(-120, y, u) : y - b}) rotate(${u < 1 ? i * 40 + k * 420 : i * 40 + 315}) scale(${s} ${u > 1 ? s * .8 : s})`); }); }
// Turkey vulture flying right, centred on its body. vulture(id, t, x, y, s, dir, ph).
const vultureSvg = id => `<g id="${id}"><g class="vb"><path d="M-10 -10 Q-60 -150 -210 -150 L-190 -118 L-226 -112 L-190 -88 L-214 -74 Q-120 -50 -50 14 Z" fill="#1E1A1C"/></g><path d="M-70 4 L-150 -16 L-156 14 L-140 34 L-66 22 Z" fill="#2B2527"/><ellipse cx="0" cy="8" rx="84" ry="36" fill="#2B2527"/><path d="M62 0 Q96 -8 104 -30 L122 -16 Q112 18 70 24 Z" fill="#D9C9B8"/>
  <circle cx="122" cy="-30" r="22" fill="#C23B3B"/><path d="M138 -40 Q170 -36 164 -10 Q152 -20 136 -20 Z" fill="#F5ECD7"/><circle cx="126" cy="-36" r="5" fill="#1B1B1B"/><g class="vf"><path d="M20 -8 Q0 -170 -150 -210 L-140 -172 L-176 -172 L-146 -140 L-178 -126 Q-90 -80 -44 14 Z" fill="#3A3235"/></g></g>`;
function vulture(id, t, x, y, s = 1, dir = 1, ph = 0) { const g = $(id); if (!g) return; const a = Math.sin(t * 6 + ph); g.setAttribute('transform', `translate(${x} ${y - 10 * a}) scale(${dir * s} ${s})`);
  g.querySelector('.vf').setAttribute('transform', `translate(0 4) scale(1 ${.55 + .6 * a})`); g.querySelector('.vb').setAttribute('transform', `translate(0 4) scale(1 ${.5 + .55 * a})`); }
// Iron kettle over a fire (soap making), ground at y = 0; bubbles class "kb". kettle(id, t, x, y, s).
const kettleSvg = id => `<g id="${id}"><g transform="translate(0 4) scale(1.3)">${fireSvg(id + 'f')}</g><path d="M-120 -170 Q-130 -40 0 -36 Q130 -40 120 -170 Z" fill="#2E3138"/><ellipse cx="0" cy="-170" rx="122" ry="28" fill="#1C1E23"/><ellipse cx="0" cy="-168" rx="104" ry="20" fill="#EFE3B8"/>${[0, 1, 2, 3, 4].map(i => `<circle class="kb" data-p="${i}" r="13" fill="#FFF8E0"/>`).join('')}<path d="M-96 -50 L-120 0 M96 -50 L120 0" stroke="#1C1E23" stroke-width="14" stroke-linecap="round"/></g>`;
function kettle(id, t, x, y, s = 1) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) scale(${s})`); fire(id + 'f', t);
  g.querySelectorAll('.kb').forEach(e => { const i = +e.dataset.p, k = (t * .8 + i * .23) % 1; e.setAttribute('cx', -70 + i * 35); e.setAttribute('cy', -170 - 60 * k); e.setAttribute('opacity', 1 - k); }); }
// Glass museum jar with a chunk of meat inside, base at (0,0), about 420 tall.
const jarSvg = (id, text = '1876') => `<g id="${id}"><rect x="-120" y="-370" width="240" height="370" rx="44" fill="#DCEFF7" opacity=".55"/><path d="M-112 -270 Q0 -254 112 -270 L112 -44 Q112 -8 76 -8 L-76 -8 Q-112 -8 -112 -44 Z" fill="#E8D9A0" opacity=".8"/><g class="jm">${meatChunk(1)}</g><rect x="-120" y="-370" width="240" height="370" rx="44" fill="none" stroke="#7FA8BC" stroke-width="10"/><rect x="-100" y="-424" width="200" height="66" rx="14" fill="#8A5A32"/><rect x="-78" y="-104" width="156" height="70" rx="8" fill="#F5ECD7"/><text x="0" y="-50" text-anchor="middle" font-family="Anton" font-size="54" fill="#0E1A2B">${text}</text><path d="M-88 -320 L-88 -130" stroke="#FFFFFF" stroke-width="12" stroke-linecap="round" opacity=".8"/></g>`;
function jar(id, t, x, y, s = 1) { const g = $(id); if (!g) return; g.setAttribute('transform', `translate(${x} ${y}) scale(${s})`); g.querySelector('.jm').setAttribute('transform', `translate(0 ${-185 + 10 * Math.sin(t * 2)}) rotate(${12 * Math.sin(t * 1.3)}) scale(2)`); }
// Brass microscope, base at (0,0), about 470 tall, eyepiece up left.
const microscopeSvg = (x, y, s = 1) => `<g transform="translate(${x} ${y}) scale(${s})"><rect x="-130" y="-30" width="270" height="30" rx="12" fill="#3E4C5E"/><path d="M80 -30 Q190 -220 40 -350" stroke="#3E4C5E" stroke-width="34" fill="none" stroke-linecap="round"/><rect x="-110" y="-150" width="210" height="20" rx="6" fill="#22262F"/><g transform="rotate(-18 0 -290)"><rect x="-32" y="-430" width="64" height="220" rx="12" fill="${PAL.gold}"/><rect x="-22" y="-478" width="44" height="54" rx="8" fill="#22262F"/><rect x="-20" y="-212" width="40" height="44" rx="6" fill="#B8862A"/></g></g>`;
// Brown bear standing on his hind legs, facing right, feet at (0,0), about 400 tall. o: {c, c2 (muzzle, belly), cap (beret colour or ''), strap, hold}.
// hold = svg between his front paws, centred at (0,0). poseBear(id, t, {x, y, s, dir, walk (steps/s), armF, armB (degrees, 0 hangs, 90 forward,
// 150 up), look, talk (0..1), phase}). A cub is the same bear at a small scale with head: 1.35.
const bearSvg = (id, o = {}) => { const c = Object.assign({ c: '#7A4A28', c3: '#5F3719', c2: '#C9985F', cap: '', strap: false, hold: '', head: 1 }, o);
  const arm = (k, x, col) => `<g class="${k}" data-x="${x}"><path d="M0 0 Q14 50 4 108" stroke="${col}" stroke-width="50" fill="none" stroke-linecap="round"/><path d="M-12 124 l-3 14 M4 128 l0 14 M20 124 l4 13" stroke="#2A1A10" stroke-width="6" stroke-linecap="round"/></g>`;
  const leg = (k, x, col) => `<g class="${k}" data-x="${x}"><path d="M${x} -90 L${x} -26" stroke="${col}" stroke-width="66" stroke-linecap="round"/><ellipse cx="${x + 16}" cy="-14" rx="48" ry="19" fill="${col}"/></g>`;
  return `<g id="${id}">${arm('ba', 34, c.c3)}${leg('bl0', 34, c.c3)}${leg('bl1', -34, c.c)}<path d="M-92 -120 Q-104 -270 0 -282 Q100 -272 94 -130 Q84 -52 0 -52 Q-84 -52 -92 -120 Z" fill="${c.c}"/><ellipse cx="26" cy="-146" rx="54" ry="78" fill="${c.c2}" opacity=".75"/>
  ${c.strap ? `<path d="M-72 -250 L84 -110" stroke="#5E6B3A" stroke-width="20"/><rect x="50" y="-140" width="46" height="42" rx="6" fill="#4C5730"/>` : ''}
  <g class="bh"><g transform="translate(8 -318) scale(${c.head})"><circle cx="-44" cy="-50" r="24" fill="${c.c}"/><circle cx="-44" cy="-50" r="12" fill="${c.c2}"/><circle cx="36" cy="-56" r="24" fill="${c.c}"/><circle cx="36" cy="-56" r="12" fill="${c.c2}"/><ellipse cx="0" cy="0" rx="72" ry="64" fill="${c.c}"/>
    <ellipse cx="40" cy="20" rx="42" ry="32" fill="${c.c2}"/><ellipse cx="60" cy="4" rx="17" ry="12" fill="#1B1B1B"/><path class="bm" stroke="#1B1B1B" stroke-width="5" fill="#7E1F28" stroke-linecap="round"/><circle cx="8" cy="-14" r="8" fill="#1B1B1B"/><circle cx="50" cy="-18" r="8" fill="#1B1B1B"/><circle cx="11" cy="-17" r="2.6" fill="#fff"/><circle cx="53" cy="-21" r="2.6" fill="#fff"/>
    ${c.cap ? `<path d="M-62 -42 Q-84 -98 0 -100 Q74 -98 62 -46 Q0 -66 -62 -42 Z" fill="${c.cap}"/><path d="M-62 -40 Q0 -64 62 -44" stroke="#22262F" stroke-width="10" fill="none"/><circle cx="34" cy="-68" r="10" fill="${PAL.gold}"/>` : ''}</g></g>
  ${c.hold ? `<g class="bo">${c.hold}</g>` : ''}${arm('bf', -46, c.c)}</g>`; };
function poseBear(id, t, p) { const g = $(id); if (!g) return; const q = Object.assign({ s: 1, dir: 1, walk: 0, phase: 0, armF: 8, armB: 8, look: 0, talk: 0, hx: 104, hy: -190 }, p);
  const c = t * 2 * Math.PI * q.walk + q.phase, sw = q.walk ? Math.sin(c) : 0, br = 2 * Math.sin(t * 2.2 + q.phase);
  g.setAttribute('transform', `translate(${q.x} ${q.y - (q.walk ? 8 * Math.abs(Math.sin(c)) : 0) * q.s}) scale(${q.dir * q.s} ${q.s}) rotate(${3 * sw})`);
  ['bl0', 'bl1'].forEach((k, i) => { const e = g.querySelector('.' + k); e.setAttribute('transform', `rotate(${(i ? 18 : -18) * sw} ${e.dataset.x} -110)`); });
  g.querySelector('.ba').setAttribute('transform', `translate(40 -226) rotate(${-q.armB + br})`); g.querySelector('.bf').setAttribute('transform', `translate(-52 -226) rotate(${-q.armF - br})`);
  g.querySelector('.bh').setAttribute('transform', `rotate(${q.look + 1.5 * br} 0 -270)`); const o = q.talk * Math.abs(Math.sin(t * 9)) * 16; g.querySelector('.bm').setAttribute('d', `M34 34 Q48 ${40 + o} 66 32 Q48 ${38 + o * .2} 34 34 Z`);
  const h = g.querySelector('.bo'); if (h) h.setAttribute('transform', `translate(${q.hx} ${q.hy + 2 * br})`); }
// Polish soldier (British-style battledress, 1942-45), for person().
const POLE = (i = 0, o = {}) => Object.assign({ coat: '#7A7346', trousers: '#6A6440', hat: 'beret', hatColor: '#4A4A30', hair: '#5A3A22', front: `<path d="M0 -70 L0 0" stroke="#5E5834" stroke-width="4"/><rect x="-22" y="-8" width="44" height="9" fill="#4C4628"/><rect x="-17" y="-52" width="12" height="13" fill="#6A6440"/><rect x="6" y="-52" width="12" height="13" fill="#6A6440"/><rect x="-22" y="-66" width="9" height="7" fill="${PAL.red}"/>` }, o);
// Ammunition crate and artillery shell, both centred at (0,0).
const crateSvg = (w = 190, h = 120) => `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="6" fill="#8A7A42" stroke="#4C4628" stroke-width="8"/><path d="M${-w / 2} ${-h / 6} L${w / 2} ${-h / 6} M${-w / 2} ${h / 6} L${w / 2} ${h / 6}" stroke="#6A5E30" stroke-width="6"/><path d="M${-w / 2 + 28} ${-h / 2} L${-w / 2 + 28} ${h / 2} M${w / 2 - 28} ${-h / 2} L${w / 2 - 28} ${h / 2}" stroke="#4C4628" stroke-width="10"/>`;
const shellSvg = `<path d="M-26 90 L-26 -20 Q-24 -80 0 -104 Q24 -80 26 -20 L26 90 Z" fill="${PAL.gold}" stroke="#8A6414" stroke-width="6"/><path d="M-26 -16 Q-24 -80 0 -104 Q24 -80 26 -16 Z" fill="#8E9AA6"/><rect x="-28" y="56" width="56" height="16" fill="#B5462E"/>`;
// Backdrops: sandy hills (Iran, 1942), army camp at night, Monte Cassino under fire.
const desertSvg = () => `<rect width="${W}" height="${H}" fill="#8CC4E4"/>${clouds(3, 200)}<path d="${ridge(760, 260, 260, 3)}" fill="#B98F68"/><path d="${wave(860, 40, 700, 1)}" fill="#D4A86A"/><path d="${wave(1000, 24, 520, 3)}" fill="#E3BE82"/>`;
const campSvg = () => `<rect width="${W}" height="${H}" fill="#1B2A4A"/>${stars(50, 600)}<circle cx="880" cy="380" r="60" fill="#F5ECD7"/><path d="${wave(800, 40, 700, 1)}" fill="#26385C"/><rect y="940" width="${W}" height="420" fill="#4A4630"/><path d="${wave(1080, 16, 500, 2)}" fill="#575238"/>`;
const cassinoSvg = () => `<rect width="${W}" height="${H}" fill="#C98A5A"/><rect width="${W}" height="420" fill="#8A5A50" opacity=".5"/><path d="M-20 1000 L240 640 L420 500 L660 480 L860 640 L1100 900 L1100 1360 L-20 1360 Z" fill="#7A5A42"/><path d="M420 500 L420 400 L456 400 L456 360 L500 390 L520 350 L560 380 L590 340 L620 400 L660 420 L660 484 Z" fill="#D9C9A0"/>${[0, 1, 2, 3].map(i => `<rect x="${446 + i * 50}" y="430" width="20" height="34" fill="#5A4030"/>`).join('')}${[0, 1, 2, 3, 4, 5].map(i => `<circle class="csm" data-p="${i}" r="60" fill="#4A3A38"/>`).join('')}<circle id="cfl" r="90" fill="#FFE9A8" opacity="0"/><path d="${wave(1010, 26, 460, 2)}" fill="#5E4A34"/>`;
function cassino(t) { document.querySelectorAll('.csm').forEach(e => { const i = +e.dataset.p, k = (t * .22 + i / 6) % 1; e.setAttribute('cx', 180 + (i * 317) % 800 + 60 * k); e.setAttribute('cy', 660 - 330 * k); e.setAttribute('r', 40 + 90 * k); e.setAttribute('opacity', .6 * (1 - k)); });
  const n = Math.floor(t / .9), k = t / .9 - n, f = $('cfl'); f.setAttribute('cx', 160 + (n * 389) % 780); f.setAttribute('cy', 720 - (n * 97) % 160); f.setAttribute('opacity', k < .25 ? 1 - k * 4 : 0); f.setAttribute('r', 50 + 260 * k); }
// Grey troop ship moored at a quay, facing right, waterline y = 0, about 900 wide.
const troopShipSvg = id => `<g id="${id}"><path d="M-470 -150 L470 -190 L410 30 L-420 30 Z" fill="#6E7B88"/><path d="M-440 -40 L432 -50 L410 30 L-420 30 Z" fill="#8C3B2A"/><rect x="-250" y="-290" width="440" height="130" fill="#B8C2CC"/><rect x="-150" y="-390" width="240" height="104" fill="#D6DEE6"/>${[0, 1, 2, 3, 4, 5].map(i => `<circle cx="${-210 + i * 72}" cy="-226" r="17" fill="#2A3A5A"/>`).join('')}<rect x="-70" y="-520" width="88" height="134" fill="#3E4C5E"/><rect x="-70" y="-496" width="88" height="26" fill="${PAL.red}"/><path d="M-400 -150 L-400 -440 M380 -186 L380 -440" stroke="#3E4C5E" stroke-width="12"/></g>`;
const pawSvg = (c = '#7A4A28') => `<ellipse cx="0" cy="24" rx="40" ry="32" fill="${c}"/>${[[-46, -14], [-17, -40], [17, -40], [46, -14]].map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="14" ry="19" fill="${c}"/>`).join('')}`;
