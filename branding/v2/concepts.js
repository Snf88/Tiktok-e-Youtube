const F = '/home/user/tiktok-e-youtube/assets/fonts/';
const fs=require('fs');const b64=f=>fs.readFileSync(F+f).toString('base64');
const css = `@font-face{font-family:Anton;src:url(data:font/ttf;base64,${b64('Anton-Regular.ttf')})}@font-face{font-family:Cinzel;src:url(data:font/ttf;base64,${b64('Cinzel.ttf')});font-weight:400 900}
body{margin:0}svg{display:block}`;
const NAVY='#0E1A2B', GOLD='#F2B632', CREAM='#F5ECD7', TEAL='#2BB3A3', RED='#B3232D';
exports.concepts = {
// 1. Open book whose spine is a keyhole: "lost" + "ledger"
'1-livro-fechadura': `<svg width="800" height="800" viewBox="0 0 800 800">
 <defs><radialGradient id="g" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="#1B3150"/><stop offset="1" stop-color="${NAVY}"/></radialGradient></defs>
 <rect width="800" height="800" fill="url(#g)"/>
 <path d="M400 250 C330 205 230 200 160 225 L160 560 C230 535 330 540 400 585 Z" fill="${GOLD}"/>
 <path d="M400 250 C470 205 570 200 640 225 L640 560 C570 535 470 540 400 585 Z" fill="#FFCB4D"/>
 <path d="M190 595 C270 570 345 580 400 615 C455 580 530 570 610 595" fill="none" stroke="${GOLD}" stroke-width="18" stroke-linecap="round"/>
 <circle cx="400" cy="370" r="52" fill="${NAVY}"/>
 <path d="M372 395 L428 395 L448 500 L352 500 Z" fill="${NAVY}"/>
</svg>`,
// 2. Bold monogram, torn ledger page
'2-monograma-LL': `<svg width="800" height="800" viewBox="0 0 800 800">
 <rect width="800" height="800" fill="${NAVY}"/>
 <path d="M150 140 L650 140 L650 600 L610 625 L570 600 L530 628 L490 602 L450 630 L410 603 L370 628 L330 600 L290 630 L250 602 L210 628 L150 600 Z" fill="${CREAM}"/>
 <text x="400" y="545" text-anchor="middle" font-family="Anton" font-size="400" fill="${NAVY}" letter-spacing="6">LL</text>
 <rect x="150" y="660" width="500" height="26" rx="13" fill="${GOLD}"/>
</svg>`,
// 3. Red wax seal on parchment (history)
'3-selo-de-cera': `<svg width="800" height="800" viewBox="0 0 800 800">
 <defs><radialGradient id="w" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#D23A43"/><stop offset="1" stop-color="#7E1219"/></radialGradient></defs>
 <rect width="800" height="800" fill="${CREAM}"/>
 <path d="M400 105 C470 100 520 130 570 150 C640 175 690 230 700 300 C715 370 690 420 700 480 C705 560 650 640 570 680 C500 715 450 690 400 705 C330 720 260 700 210 660 C140 610 100 540 110 460 C115 400 90 350 110 290 C135 210 200 150 270 125 C320 108 350 110 400 105 Z" fill="url(#w)"/>
 <circle cx="400" cy="400" r="215" fill="none" stroke="#E8676E" stroke-width="10" opacity=".55"/>
 <circle cx="400" cy="400" r="190" fill="none" stroke="#5E0C12" stroke-width="6" opacity=".5"/>
 <text x="400" y="475" text-anchor="middle" font-family="Cinzel" font-weight="900" font-size="230" fill="#5E0C12" opacity=".55" transform="translate(5 6)">LL</text>
 <text x="400" y="475" text-anchor="middle" font-family="Cinzel" font-weight="900" font-size="230" fill="#F3B0A6">LL</text>
</svg>`,
// 4. Mascot: hooded explorer holding a lantern (flat silhouette)
'4-explorador-lanterna': `<svg width="800" height="800" viewBox="0 0 800 800">
 <defs><linearGradient id="cloak" x1="0" y1="0" x2="1" y2="0.3"><stop offset="0" stop-color="#4A2C17"/><stop offset=".75" stop-color="#7A4A26"/><stop offset="1" stop-color="#A8692F"/></linearGradient><radialGradient id="l" cx="62%" cy="60%" r="45%"><stop offset="0" stop-color="${GOLD}" stop-opacity=".95"/><stop offset=".55" stop-color="${GOLD}" stop-opacity=".35"/><stop offset="1" stop-color="${GOLD}" stop-opacity="0"/></radialGradient></defs>
 <rect width="800" height="800" fill="#16324F"/>
 <rect width="800" height="800" fill="url(#l)"/>
 <path d="M330 175 C250 185 215 270 220 360 C222 420 200 470 170 520 L150 800 L560 800 L540 560 C520 520 470 470 470 400 C475 300 440 180 330 175 Z" fill="url(#cloak)" stroke="#F2B632" stroke-width="6" stroke-opacity=".7"/>
 <path d="M300 250 C265 280 258 340 272 390 C285 430 330 445 365 425 C395 405 410 360 400 310 C390 265 345 225 300 250 Z" fill="#0B0704"/>
 <path d="M420 560 C470 540 500 520 520 500" stroke="#5E381C" stroke-width="42" stroke-linecap="round" fill="none"/>
 <line x1="525" y1="455" x2="525" y2="500" stroke="#050B14" stroke-width="10"/>
 <rect x="490" y="500" width="70" height="20" rx="6" fill="#050B14"/>
 <rect x="497" y="520" width="56" height="80" rx="10" fill="#FFD36B"/>
 <rect x="490" y="598" width="70" height="18" rx="6" fill="#050B14"/>
 <circle cx="525" cy="560" r="16" fill="#FFF3C4"/>
</svg>`
};
exports.css = css;
