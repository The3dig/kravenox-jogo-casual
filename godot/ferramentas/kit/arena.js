// Arena da Horda e do Duelo: praça de pedra com runas, vista de cima e um pouco inclinada.
// Uso: node arena.js ../../assets/ui   (gera arena.png, 960 x 800, com transparência nas bordas)
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const saida = process.argv[2] || '../../assets/ui'; let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, entre = (a, b) => a + (b - a) * rnd();
const W = 960, H = 800, cx = W / 2, cy = H / 2, K = 0.80; // K achata o círculo
const pt = (r, a) => [(cx + Math.cos(a) * r).toFixed(1), (cy + Math.sin(a) * r * K).toFixed(1)];
const setor = (r0, r1, a0, a1, n = 5) => { const p = []; for (let i = 0; i <= n; i++) p.push(pt(r1, a0 + (a1 - a0) * i / n)); for (let i = n; i >= 0; i--) p.push(pt(r0, a0 + (a1 - a0) * i / n)); return 'M' + p.map(q => q.join(' ')).join('L') + 'Z'; };
let pedras = '', luz = '', racha = '';
const aneis = [[0, 62, 1], [68, 128, 9], [134, 196, 15], [214, 280, 20], [286, 350, 26], [356, 418, 30], [424, 474, 34]];
aneis.forEach(([r0, r1, n], k) => { const giro = rnd() * 6; for (let i = 0; i < n; i++) {
  if (k >= 5 && rnd() < (k === 5 ? 0.10 : 0.34)) continue; // beira quebrada
  const folga = n === 1 ? 0 : 3.2 / ((r0 + r1) / 2), a0 = giro + i * 2 * Math.PI / n + folga, a1 = giro + (i + 1) * 2 * Math.PI / n - folga, v = entre(-9, 11) + (k % 2) * 4;
  const cor = `rgb(${Math.round(74 + v)},${Math.round(66 + v)},${Math.round(92 + v)})`, d = n === 1 ? setor(0, r1, 0, 2 * Math.PI, 40) : setor(r0 + entre(0, 2), r1 - entre(0, 2.5), a0, a1);
  pedras += `<path d="${d}" fill="${cor}"/>`;
  luz += `<path d="${d}" fill="none" stroke="rgba(190,178,220,.30)" stroke-width="2" transform="translate(0,1.6)" clip-path="none"/><path d="${d}" fill="none" stroke="rgba(8,4,16,.75)" stroke-width="2.4"/>`;
  if (rnd() < 0.24) { let [x, y] = pt(entre(r0 + 8, r1 - 8), entre(a0, a1)).map(Number), p = `M${x} ${y}`; for (let j = 0; j < 4; j++) { x += entre(-15, 15); y += entre(-10, 10); p += `L${x.toFixed(1)} ${y.toFixed(1)}`; } racha += `<path d="${p}" fill="none" stroke="rgba(10,5,18,.7)" stroke-width="2"/>`; }
} });
// círculo de runas
let runas = ''; const R = 205; for (let i = 0; i < 24; i++) { const a = i * 2 * Math.PI / 24, [x, y] = pt(R, a).map(Number), g = [['M-5 -7L5 7M5 -7L-5 7'], ['M0 -8L0 8M-5 -3L5 3'], ['M-5 7L0 -8L5 7M-3 2L3 2'], ['M-5 -7L5 -7L-5 7L5 7'], ['M-5 -7L-5 7M-5 0L5 -7M-5 0L5 7'], ['M0 -8L5 0L0 8L-5 0Z']][i % 6][0]; runas += `<path d="${g}" transform="translate(${x} ${y}) scale(1 ${K}) rotate(${(a * 180 / Math.PI + 90).toFixed(0)})"/>`; }
const el = (r, w) => `<ellipse cx="${cx}" cy="${cy}" rx="${r}" ry="${r * K}" fill="none" stroke-width="${w}"/>`;
// no centro, a coroa de espinhos do Kravenox e o olho
let estrela = ''; { const p = []; const n = 14; for (let i = 0; i < n * 2; i++) p.push(pt(i % 2 ? 74 : (i % 4 ? 112 : 130), -Math.PI / 2 + i * Math.PI / n)); estrela += `<path d="M${p.map(q => q.join(' ')).join('L')}Z" fill="none"/>`; }
estrela += `<path d="M${cx - 44} ${cy}Q${cx} ${cy - 40} ${cx + 44} ${cy}Q${cx} ${cy + 40} ${cx - 44} ${cy}Z" fill="none"/><path d="M${cx} ${cy - 17}L${cx + 7} ${cy}L${cx} ${cy + 17}L${cx - 7} ${cy}Z" fill="none"/>`;
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>
<radialGradient id="borda" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#fff"/><stop offset=".80" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="m"><rect width="${W}" height="${H}" fill="url(#borda)"/></mask>
<radialGradient id="claro" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="rgba(150,96,255,.34)"/><stop offset=".55" stop-color="rgba(90,50,170,.14)"/><stop offset="1" stop-color="rgba(0,0,0,0)"/></radialGradient>
<radialGradient id="escuro" cx="50%" cy="50%" r="50%"><stop offset=".45" stop-color="rgba(6,2,14,0)"/><stop offset="1" stop-color="rgba(6,2,14,.62)"/></radialGradient>
<filter id="textura" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".09 .12" numOctaves="5" seed="3"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 .02  0 0 0 -1.5 1.02"/><feComposite in2="SourceGraphic" operator="in"/></filter>
<filter id="brilho" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter></defs>
<g mask="url(#m)"><ellipse cx="${cx}" cy="${cy}" rx="478" ry="${478 * K}" fill="rgb(22,16,32)"/>${pedras}<g filter="url(#textura)" opacity=".5">${pedras}</g>${luz}${racha}
<ellipse cx="${cx}" cy="${cy}" rx="478" ry="${478 * K}" fill="url(#claro)"/>
<g stroke="#a45cff" stroke-width="7" filter="url(#brilho)" fill="none" opacity=".95">${el(R + 14, 6)}${el(R - 14, 5)}${runas}${estrela}</g>
<g stroke="#d9b4ff" stroke-width="2.6" fill="none" stroke-linecap="round">${el(R + 14, 2.6)}${el(R - 14, 2)}${runas}<g opacity=".55">${estrela}</g></g>
<ellipse cx="${cx}" cy="${cy}" rx="478" ry="${478 * K}" fill="url(#escuro)"/></g></svg>`;
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: W, height: H } }); await p.setContent(`<body style="margin:0;background:transparent">${svg}</body>`); await p.screenshot({ path: path.join(saida, 'arena.png'), omitBackground: true }); await b.close(); console.log('arena.png', Math.round(fs.statSync(path.join(saida, 'arena.png')).size / 1024), 'KB'); })();
