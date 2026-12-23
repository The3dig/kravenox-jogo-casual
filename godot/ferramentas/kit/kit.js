// Gera o kit visual do jogo (molduras, botões, ícones) em PNG, a partir de SVG,
// com o Chromium (Playwright). Arte original do projeto.
// Uso: node kit.js [pasta de saída = ../../assets/ui] [só estes nomes...]
// Tudo sai em 3x (1 unidade = 1 ponto da tela de 480 de largura).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const icones = require('./icones.js');
const ESC = 3;

const lin = (id, cores, x2 = 0, y2 = 1) => `<linearGradient id="${id}" x1="0" y1="0" x2="${x2}" y2="${y2}">${cores.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient>`;
const rad = (id, cores, cx = .4, cy = .35, r = .7) => `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r="${r}">${cores.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</radialGradient>`;
const DEFS = `<defs>
${lin('ouro', [[0, '#fff0bd'], [.28, '#eec06a'], [.55, '#b97b2c'], [.8, '#8a5418'], [1, '#d59a48']])}
${lin('ouroCl', [[0, '#fff8dc'], [.4, '#f3cd7c'], [.75, '#bd8233'], [1, '#e6b566']])}
${lin('ouroEsc', [[0, '#c99a54'], [.5, '#8a5a24'], [1, '#5a3512']])}
${lin('bronze', [[0, '#e8bd7c'], [.18, '#b9803e'], [.5, '#7d4f20'], [.82, '#5e3815'], [1, '#a87238']])}
${lin('ferro', [[0, '#6a5f78'], [.5, '#2c2536'], [1, '#120e18']])}
${lin('ferro2', [[0, '#c9c4d4'], [.5, '#7b7488'], [1, '#474054']])}
${lin('aco', [[0, '#ffffff'], [.5, '#b9c3d6'], [1, '#76809a']])}
${lin('pedra', [[0, '#b9acaa'], [.45, '#7a6c70'], [1, '#3d333c']])}
${lin('osso', [[0, '#fff6e2'], [.6, '#dcc7a4'], [1, '#9c8160']])}
${lin('garra', [[0, '#ffe6d4'], [.3, '#ff7a62'], [.65, '#b71f2c'], [1, '#4a070f']], .2, 1)}
${rad('rubi', [[0, '#ff9a8c'], [.35, '#f0323c'], [.8, '#96101e'], [1, '#5a0812']])}
${lin('sangueG', [[0, '#e8414a'], [.5, '#a11522'], [1, '#560911']])}
${lin('raioG', [[0, '#f8e6ff'], [.45, '#c07cff'], [1, '#6a22c9']])}
${lin('rasgoG', [[0, '#ff9db0'], [.5, '#ff1f52'], [1, '#8d0a2c']])}
${lin('verdeG', [[0, '#d3ffd0'], [.4, '#58e07c'], [1, '#127a3c']])}
${rad('verdeEsc', [[0, '#3fae6a'], [1, '#0d3d22']])}
${lin('azulG', [[0, '#cfeaff'], [.4, '#4f9cf0'], [1, '#173f86']])}
${lin('roxoG', [[0, '#eccbff'], [.45, '#a857ff'], [1, '#53179f']])}
${lin('roxoEsc', [[0, '#7d46b4'], [.6, '#44207a'], [1, '#220c44']])}
${rad('vazioG', [[0, '#5b3a92'], [.6, '#2a154e'], [1, '#110722']])}
${rad('ecoG', [[0, '#ffffff'], [.35, '#e3d0ff'], [1, '#8a4dff']])}
${rad('solG', [[0, '#fff3b4'], [.5, '#ffb23c'], [1, '#d9661a']], .5, .5, .6)}
${lin('fogo', [[0, '#ffe07a'], [.45, '#ff8f2a'], [1, '#d3301a']])}
${lin('lava', [[0, '#ffd27a'], [1, '#ff6a20']])}
${lin('papel', [[0, '#f8e8c8'], [1, '#d6b98a']])}${lin('papel2', [[0, '#efdcb8'], [1, '#c6a878']])}
${lin('madeira', [[0, '#b67a45'], [.6, '#7a4a26'], [1, '#4c2b14']])}${lin('madeira2', [[0, '#94602f'], [1, '#4f2d15']])}
${lin('couro', [[0, '#d0633f'], [.6, '#8d3423'], [1, '#521a14']])}
${lin('cinzaG', [[0, '#b5afc0'], [1, '#5e576c']])}
<filter id="relevo" x="-25%" y="-25%" width="150%" height="150%" color-interpolation-filters="sRGB">
  <feMorphology in="SourceAlpha" operator="dilate" radius="1.5" result="gordo"/><feFlood flood-color="#130a12" result="t"/><feComposite in="t" in2="gordo" operator="in" result="contorno"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.25" result="b"/>
  <feSpecularLighting in="b" surfaceScale="3.4" specularConstant=".85" specularExponent="20" lighting-color="#fff4d8" result="e"><feDistantLight azimuth="235" elevation="46"/></feSpecularLighting>
  <feComposite in="e" in2="SourceAlpha" operator="in" result="e2"/>
  <feDiffuseLighting in="b" surfaceScale="2.6" diffuseConstant="1.22" lighting-color="#fff" result="d"><feDistantLight azimuth="235" elevation="56"/></feDiffuseLighting>
  <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.12" k2=".02" result="l"/><feComposite in="l" in2="SourceAlpha" operator="in" result="l2"/>
  <feOffset in="gordo" dy="2" result="so"/><feGaussianBlur in="so" stdDeviation="1.4" result="so2"/><feFlood flood-color="#000" flood-opacity=".6"/><feComposite in2="so2" operator="in" result="sombra"/>
  <feMerge><feMergeNode in="sombra"/><feMergeNode in="contorno"/><feMergeNode in="l2"/><feMergeNode in="e2"/></feMerge>
</filter>
<filter id="metal" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation=".7" result="b"/>
  <feSpecularLighting in="b" surfaceScale="2.4" specularConstant=".9" specularExponent="16" lighting-color="#ffe9b8" result="e"><feDistantLight azimuth="240" elevation="44"/></feSpecularLighting><feComposite in="e" in2="SourceAlpha" operator="in" result="e2"/>
  <feDiffuseLighting in="b" surfaceScale="2" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="240" elevation="54"/></feDiffuseLighting>
  <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.1" k2=".03" result="l"/><feComposite in="l" in2="SourceAlpha" operator="in" result="l2"/>
  <feMerge><feMergeNode in="l2"/><feMergeNode in="e2"/></feMerge>
</filter>
<filter id="pedraF" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
  <feTurbulence type="fractalNoise" baseFrequency=".11 .14" numOctaves="5" seed="8" result="n"/>
  <feDiffuseLighting in="n" surfaceScale="1.7" diffuseConstant="1.15" lighting-color="#fff" result="d"><feDistantLight azimuth="235" elevation="58"/></feDiffuseLighting>
  <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.25" k2="-.02" result="l"/><feComposite in="l" in2="SourceAlpha" operator="in"/>
</filter>
<filter id="bicho" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB">
  <feMorphology in="SourceAlpha" operator="dilate" radius="1.6" result="g"/><feFlood flood-color="#0a0612"/><feComposite in2="g" operator="in" result="fora"/>
  <feTurbulence type="fractalNoise" baseFrequency=".055 .07" numOctaves="4" seed="11" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .75 .75 0 0 -.25" result="na"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="3.4" result="domo"/><feComposite in="domo" in2="na" operator="arithmetic" k2=".58" k3=".46" result="alt"/>
  <feDiffuseLighting in="alt" surfaceScale="13" diffuseConstant="1.15" lighting-color="#fff" result="d"><feDistantLight azimuth="238" elevation="52"/></feDiffuseLighting>
  <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.0" k2="-.03" result="l"/><feComposite in="l" in2="SourceAlpha" operator="in" result="corpo"/>
  <feSpecularLighting in="alt" surfaceScale="9" specularConstant=".55" specularExponent="16" lighting-color="#a874ff" result="r"><feDistantLight azimuth="35" elevation="24"/></feSpecularLighting><feComposite in="r" in2="SourceAlpha" operator="in" result="contraluz"/>
  <feSpecularLighting in="alt" surfaceScale="6" specularConstant=".22" specularExponent="22" lighting-color="#fff" result="e"><feDistantLight azimuth="238" elevation="48"/></feSpecularLighting><feComposite in="e" in2="SourceAlpha" operator="in" result="brilho"/>
  <feMerge><feMergeNode in="fora"/><feMergeNode in="corpo"/><feMergeNode in="contraluz"/><feMergeNode in="brilho"/></feMerge>
</filter>
<filter id="borrar" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="borrar2" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2"/></filter>
</defs>`;

// retângulo de cantos cortados
const corte = (x, y, w, h, c) => `M${x + c} ${y}H${x + w - c}L${x + w} ${y + c}V${y + h - c}L${x + w - c} ${y + h}H${x + c}L${x} ${y + h - c}V${y + c}Z`;
const anel = (x, y, w, h, c, e, fill = 'url(#bronze)', filtro = 'url(#metal)') => `<path fill-rule="evenodd" d="${corte(x, y, w, h, c)}${corte(x + e, y + e, w - 2 * e, h - 2 * e, c - e * .42)}" fill="${fill}" filter="${filtro}"/>`;
const losango = (x, y, r, fill = 'url(#ouro)') => `<path d="M${x} ${y - r}L${x + r} ${y}L${x} ${y + r}L${x - r} ${y}Z" fill="${fill}" filter="url(#metal)"/>`;

function painel(w, h, { c = 11, e = 2.6, centro = ['#231a31', '#0d0a14'], alfa = .97, fino = true, cravos = true, borda = 'url(#bronze)' } = {}) {
  const m = 2;
  return `${lin('cp', [[0, centro[0]], [1, centro[1]]])}
  <path d="${corte(m - 1, m + 1, w - 2 * m + 2, h - 2 * m + 1, c)}" fill="#000" opacity=".5"/>
  <path d="${corte(m, m, w - 2 * m, h - 2 * m, c)}" fill="#0a0610"/>
  <path d="${corte(m + 1.5, m + 1.5, w - 2 * m - 3, h - 2 * m - 3, c - .6)}" fill="url(#cp)" opacity="${alfa}"/>
  ${anel(m + .8, m + .8, w - 2 * m - 1.6, h - 2 * m - 1.6, c - .3, e, borda)}
  <path d="${corte(m + e + 1.4, m + e + 1.4, w - 2 * m - 2 * e - 2.8, h - 2 * m - 2 * e - 2.8, c - 1.8)}" fill="none" stroke="#000" stroke-width="1.6" opacity=".55"/>
  ${fino ? `<path d="${corte(m + e + 3.4, m + e + 3.4, w - 2 * m - 2 * e - 6.8, h - 2 * m - 2 * e - 6.8, c - 2.8)}" fill="none" stroke="#c18a45" stroke-width=".9" opacity=".42"/>` : ''}
  ${cravos ? [[c * .5 + m + .6, c * .5 + m + .6], [w - c * .5 - m - .6, c * .5 + m + .6], [c * .5 + m + .6, h - c * .5 - m - .6], [w - c * .5 - m - .6, h - c * .5 - m - .6]].map(([x, y]) => losango(x, y, 3.1)).join('') : ''}`;
}

const CORES = { // topo, meio, base, brilho da borda
  ouro: ['#c08a3c', '#8a5a20', '#5a3710', 'url(#ouroCl)'], vermelho: ['#c4242c', '#8f121b', '#560810', 'url(#bronze)'], azul: ['#2f6fb0', '#1f4a80', '#122c52', 'url(#bronze)'],
  verde: ['#2f9a55', '#1d6a3a', '#0f3f22', 'url(#bronze)'], roxo: ['#6d3aa8', '#48217a', '#2a1150', 'url(#bronze)'], cinza: ['#4a4454', '#332e3c', '#211d28', 'url(#cinzaG)'], escuro: ['#2b2338', '#1b1526', '#100c18', 'url(#bronze)'],
};
function botao(w, h, cor, { c = 8, e = 2.3 } = {}) {
  const [a, b, d, bo] = CORES[cor], m = 2;
  return `${lin('bt', [[0, a], [.48, b], [.52, b], [1, d]])}${lin('lz', [[0, 'rgba(255,255,255,.34)'], [1, 'rgba(255,255,255,0)']])}
  <path d="${corte(m - 1, m + 2, w - 2 * m + 2, h - 2 * m + 1, c)}" fill="#000" opacity=".55"/>
  <path d="${corte(m, m, w - 2 * m, h - 2 * m, c)}" fill="#0b0609"/>
  <path d="${corte(m + 2, m + 2, w - 2 * m - 4, h - 2 * m - 4, c - .8)}" fill="url(#bt)"/>
  <path d="${corte(m + e + 1.6, m + e + 1.6, w - 2 * m - 2 * e - 3.2, (h - 2 * m) * .40, c - 2.4)}" fill="url(#lz)"/>
  <path d="${corte(m + e + 1.2, m + e + 1.2, w - 2 * m - 2 * e - 2.4, h - 2 * m - 2 * e - 2.4, c - 1.6)}" fill="none" stroke="#000" stroke-width="1.4" opacity=".5"/>
  ${anel(m + .7, m + .7, w - 2 * m - 1.4, h - 2 * m - 1.4, c - .3, e, bo)}`;
}

function comecar(w, h) {
  const m = 16, y0 = 9, a = w - 2 * m, b = h - 2 * y0;
  const ponta = s => { const x = s < 0 ? m : w - m, d = s, cy = h / 2; return `<path d="M${x} ${cy - 22}L${x + d * 13} ${cy}L${x} ${cy + 22}Z" fill="url(#ouro)" filter="url(#metal)"/><path d="M${x + d * 1} ${cy - 11}L${x + d * 8} ${cy}L${x + d * 1} ${cy + 11}Z" fill="url(#rubi)"/>`; };
  const canto = (x, y, sx, sy) => `<g filter="url(#metal)"><g transform="translate(${x} ${y}) scale(${sx} ${sy})"><path d="M-3 24 C-3 8 8 -3 26 -3 L22 2 C11 3 4 10 3 20 Z" fill="url(#ouroCl)"/><circle cx="6.4" cy="6.4" r="3" fill="url(#ouroCl)"/></g></g>`;
  return `${lin('cv', [[0, '#d8323a'], [.45, '#a5141f'], [.55, '#8d0f1a'], [1, '#4c060d']])}${lin('cl', [[0, 'rgba(255,220,200,.42)'], [1, 'rgba(255,220,200,0)']])}${rad('cb', [[0, 'rgba(255,120,80,.55)'], [1, 'rgba(255,60,40,0)']], .5, 1, .75)}
  <path d="${corte(m, y0 + 4, a, b, 12)}" fill="#000" opacity=".6" filter="url(#borrar2)"/>${ponta(-1)}${ponta(1)}
  <path d="${corte(m, y0, a, b, 12)}" fill="#12060a"/><path d="${corte(m + 3, y0 + 3, a - 6, b - 6, 10)}" fill="url(#cv)"/><path d="${corte(m + 3, y0 + 3, a - 6, b - 6, 10)}" fill="url(#cb)"/>
  <path d="${corte(m + 8, y0 + 7, a - 16, b * .36, 6)}" fill="url(#cl)"/>
  <path d="${corte(m + 9, y0 + 8.5, a - 18, b - 17, 7)}" fill="none" stroke="#ffb98a" stroke-width="1" opacity=".5"/>
  ${anel(m + .8, y0 + .8, a - 1.6, b - 1.6, 12, 3.6, 'url(#ouro)')}
  ${canto(m, y0, 1, 1)}${canto(w - m, y0, -1, 1)}${canto(m, h - y0, 1, -1)}${canto(w - m, h - y0, -1, -1)}
  <g transform="translate(${w / 2} ${y0 - 1})"><path d="M-20 2 L-8 -5 L0 -8 L8 -5 L20 2 L8 6 L0 9 L-8 6 Z" fill="url(#ouro)" filter="url(#metal)"/><path d="M0 -4 L6 1 L0 6 L-6 1 Z" fill="url(#rubi)"/></g>
  <g transform="translate(${w / 2} ${h - y0 + 1})"><path d="M-16 -2 L0 -7 L16 -2 L0 6 Z" fill="url(#ouro)" filter="url(#metal)"/></g>`;
}

function lateral(w, h) {
  return painel(w, h, { c: 12, e: 2.8, cravos: false }) + `${lin('fx', [[0, '#1c1322'], [1, '#0a0610']])}<path d="M6.4 ${h - 25} H${w - 6.4} V${h - 14} L${w - 14} ${h - 6.4} H14 L6.4 ${h - 14} Z" fill="url(#fx)" opacity=".95"/><path d="M7 ${h - 25} H${w - 7}" stroke="url(#ouro)" stroke-width="1.1" opacity=".8"/>`;
}

function abas(w, h) {
  let s = `${lin('ab', [[0, '#1b1424'], [.5, '#100b17'], [1, '#07040b']])}<rect x="0" y="5" width="${w}" height="${h - 5}" fill="url(#ab)"/>`;
  s += `<rect x="-4" y="3" width="${w + 8}" height="4.4" fill="url(#bronze)" filter="url(#metal)"/><rect x="0" y="8.6" width="${w}" height="1" fill="#c18a45" opacity=".35"/>`;
  for (let k = 1; k < 6; k++) s += `<rect x="${k * w / 6 - 1.2}" y="8" width="2.4" height="${h - 8}" fill="url(#bronze)" opacity=".75"/><rect x="${k * w / 6 + 1.4}" y="8" width="1" height="${h - 8}" fill="#000" opacity=".6"/>` + losango(k * w / 6, 5.4, 4.2);
  return s;
}
function abaAtiva(w, h) {
  return `${rad('aa', [[0, 'rgba(255,110,50,.55)'], [.5, 'rgba(190,40,30,.30)'], [1, 'rgba(120,10,20,0)']], .5, .95, .95)}${lin('al', [[0, 'rgba(120,16,24,.62)'], [1, 'rgba(60,6,14,.12)']])}<rect x="2" y="7" width="${w - 4}" height="${h - 7}" fill="url(#al)"/><rect x="2" y="7" width="${w - 4}" height="${h - 7}" fill="url(#aa)"/>
  <path d="M${w / 2 - 24} 6 L${w / 2 - 9} 1.6 H${w / 2 + 9} L${w / 2 + 24} 6 L${w / 2 + 9} 10.4 H${w / 2 - 9} Z" fill="url(#ouro)" filter="url(#metal)"/><path d="M${w / 2} 1.6 l6 4.4 l-6 4.4 l-6 -4.4 Z" fill="url(#rubi)"/>`;
}

function pedestal(w, h) {
  const cx = w / 2; let s = `${lin('p1', [[0, '#6c6072'], [1, '#2a2230']])}${lin('p2', [[0, '#4b4152'], [.5, '#2c2433'], [1, '#120d17']])}${rad('p3', [[0, '#8b7c8c'], [.7, '#54485a'], [1, '#3a3040']], .5, .45, .6)}${rad('pg', [[0, 'rgba(255,60,40,.75)'], [1, 'rgba(255,40,30,0)']], .5, .5, .5)}`;
  s += `<ellipse cx="${cx}" cy="${h - 12}" rx="${cx - 2}" ry="11" fill="#000" opacity=".55" filter="url(#borrar2)"/>`;
  const disco = (y, rx, ry, alt, topo) => `<path d="M${cx - rx} ${y} A${rx} ${ry} 0 0 0 ${cx + rx} ${y} V${y + alt} A${rx} ${ry} 0 0 1 ${cx - rx} ${y + alt} Z" fill="url(#p2)" filter="url(#pedraF)"/><ellipse cx="${cx}" cy="${y}" rx="${rx}" ry="${ry}" fill="${topo}" filter="url(#pedraF)"/><ellipse cx="${cx}" cy="${y}" rx="${rx - .8}" ry="${ry - .5}" fill="none" stroke="#b9a6b0" stroke-width="1" opacity=".5"/>`;
  s += disco(h - 34, cx - 6, 20, 13, 'url(#p1)') + disco(h - 50, cx - 26, 17, 12, 'url(#p3)');
  s += `<ellipse cx="${cx}" cy="${h - 50}" rx="${cx - 40}" ry="12.4" fill="none" stroke="url(#ouroEsc)" stroke-width="2"/><ellipse cx="${cx}" cy="${h - 50}" rx="${cx - 52}" ry="9" fill="url(#pg)"/>`;
  for (let k = 0; k < 9; k++) { const a = Math.PI * (.12 + .76 * k / 8), x = cx + (cx - 27) * Math.cos(a), y = h - 50 + 17 * Math.sin(a) + 6; s += `<path d="M${x} ${y - 3} l2 3 l-2 3 l-2 -3 Z" fill="#ff5a3c" opacity=".9"/>`; }
  return s;
}

function laje(w, h, tipo) {
  const m = 3;
  let s = `${lin('la', [[0, '#6f6580'], [.5, '#494056'], [1, '#2b2435']])}${lin('lb', [[0, '#17121e'], [1, '#241d2f']])}${rad('lr', [[0, 'rgba(170,90,255,.26)'], [1, 'rgba(120,50,220,0)']], .5, .5, .5)}
  <path d="${corte(m, m + 3, w - 2 * m, h - 2 * m, 7)}" fill="#000" opacity=".55" filter="url(#borrar2)"/>
  <path d="${corte(m, m, w - 2 * m, h - 2 * m, 7)}" fill="url(#la)" filter="url(#pedraF)"/>
  <path d="${corte(m + .8, m + .8, w - 2 * m - 1.6, h - 2 * m - 1.6, 6.6)}" fill="none" stroke="#a69ab8" stroke-width="1.2" opacity=".5"/>
  <path d="${corte(m + 9, m + 9, w - 2 * m - 18, h - 2 * m - 18, 6)}" fill="url(#lb)"/><path d="${corte(m + 9, m + 9, w - 2 * m - 18, h - 2 * m - 18, 6)}" fill="none" stroke="#000" stroke-width="2" opacity=".6"/>
  <path d="M${m + 15} ${h - m - 9.2} H${w - m - 15}" stroke="#8d80a4" stroke-width="1" opacity=".45"/>
  <path d="M${m + 4} ${h * .33} l7 3 l3 6 M${w - m - 3} ${h * .62} l-6 -2 l-4 4 M${w * .6} ${m + 2} l-2 5 l4 3" stroke="#0e0a14" stroke-width="1.3" fill="none" opacity=".8"/>`;
  s += [[m + 6.4, m + 6.4], [w - m - 6.4, m + 6.4], [m + 6.4, h - m - 6.4], [w - m - 6.4, h - m - 6.4]].map(([x, y]) => losango(x, y, 2.2, 'url(#cinzaG)')).join('');
  if (tipo === 'vazia') s += `<circle cx="${w / 2}" cy="${h / 2}" r="${w * .32}" fill="url(#lr)"/><circle cx="${w / 2}" cy="${h / 2}" r="15" fill="none" stroke="#9a62e8" stroke-width="1.4" opacity=".55" stroke-dasharray="6 3.4"/><path d="M${w / 2 - 7} ${h / 2} h14 M${w / 2} ${h / 2 - 7} v14" stroke="#b98aff" stroke-width="2.2" stroke-linecap="round" opacity=".7"/>`;
  return s;
}

const medalha = (w, tipo) => { const r = w / 2 - 3, c = w / 2, [a, b] = { normal: ['#574a66', '#251d31'], feito: ['#a92530', '#560c16'], atual: ['#ffcf72', '#a8641c'], trancado: ['#3a3444', '#1c1824'] }[tipo];
  return `${lin('m1', [[0, a], [1, b]])}<circle cx="${c}" cy="${c + 1.6}" r="${r}" fill="#000" opacity=".55"/><circle cx="${c}" cy="${c}" r="${r}" fill="${tipo === 'trancado' ? 'url(#cinzaG)' : 'url(#ouro)'}" filter="url(#metal)"/><circle cx="${c}" cy="${c}" r="${r - 3.6}" fill="#0c0710"/><circle cx="${c}" cy="${c}" r="${r - 4.8}" fill="url(#m1)"/><ellipse cx="${c}" cy="${c - r * .34}" rx="${r * .5}" ry="${r * .24}" fill="#fff" opacity=".18"/>`; };

// Letras do título em metal incandescente, com a fonte do jogo (Cinzel, licença OFL).
const FONTE = `<style>@font-face{font-family:Cz;src:url(data:font/ttf;base64,${fs.readFileSync(path.join(__dirname, '../../fontes/cinzel.ttf')).toString('base64')});font-weight:400 900}</style>`;
function logo(w, h, sub = 'QUADROS DO CISMA') {
  const cx = w / 2, y = 78, lado = sub.length > 13 ? 118 : 86;
  // crista de espinhos, como a da cabeça do Kravenox (o enfeite antigo, só em cima do E, parecia acento)
  const crista = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map(i => { const k = Math.abs(i), x = cx + i * 15.5, alt = [22, 18.5, 14.5, 10.5, 7][k], b = 26.5, l = [6.6, 6.1, 5.4, 4.6, 3.8][k], px = x + i * 2.6;
    return `<path d="M${x - l} ${b} Q${x - l * .25} ${b - alt * .42} ${px} ${b - alt} Q${x + l * .25} ${b - alt * .42} ${x + l} ${b} Q${x} ${b - 2.4} ${x - l} ${b} Z" fill="url(#lg)"/>`; }).join('');
  return `${FONTE}${lin('lg', [[0, '#fff0c4'], [.22, '#ffb27a'], [.45, '#f2453a'], [.7, '#a81420'], [1, '#5a0a14']])}${lin('ls', [[0, '#ffe9b0'], [.5, '#d49a48'], [1, '#8a5420']])}${rad('lb', [[0, 'rgba(255,50,30,.55)'], [1, 'rgba(255,20,20,0)']], .5, .5, .5)}
  <filter id="lf" x="-10%" y="-30%" width="120%" height="170%" color-interpolation-filters="sRGB">
    <feMorphology in="SourceAlpha" operator="dilate" radius="2.6" result="g1"/><feFlood flood-color="#1a070c"/><feComposite in2="g1" operator="in" result="fora"/>
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="g2"/><feFlood flood-color="#d79a4a"/><feComposite in2="g2" operator="in" result="aro"/>
    <feGaussianBlur in="SourceAlpha" stdDeviation="1.1" result="b"/><feSpecularLighting in="b" surfaceScale="3.6" specularConstant=".95" specularExponent="22" lighting-color="#fff2d0" result="e"><feDistantLight azimuth="240" elevation="46"/></feSpecularLighting><feComposite in="e" in2="SourceAlpha" operator="in" result="e2"/>
    <feOffset in="g1" dy="4" result="s1"/><feGaussianBlur in="s1" stdDeviation="3" result="s2"/><feFlood flood-color="#000" flood-opacity=".75"/><feComposite in2="s2" operator="in" result="so"/>
    <feMerge><feMergeNode in="so"/><feMergeNode in="fora"/><feMergeNode in="aro"/><feMergeNode in="SourceGraphic"/><feMergeNode in="e2"/></feMerge></filter>
  <g filter="url(#lf)">${crista}
  <text x="${cx}" y="${y}" text-anchor="middle" font-family="Cz" font-weight="900" font-size="66" letter-spacing="1" fill="url(#lg)" textLength="${w - 34}" lengthAdjust="spacingAndGlyphs">KRAVENOX</text></g>
  ${sub ? `<g filter="url(#metal)"><path d="M${cx - 178} 104 L${cx - lado} 101.6 L${cx - lado} 106.4 Z M${cx + 178} 104 L${cx + lado} 101.6 L${cx + lado} 106.4 Z" fill="url(#ls)"/></g><g filter="url(#lf)"><text x="${cx}" y="111" text-anchor="middle" font-family="Cz" font-weight="800" font-size="19.5" letter-spacing="2" fill="url(#ls)">${sub}</text></g>` : ''}`;
}

const PECAS = {
  'logo': [430, 130, logo(430, 130)],
  'logo_en': [430, 130, logo(430, 130, 'SCHISM TILES')],
  // nome: [largura, altura, svg]
  'painel': [84, 84, painel(84, 84)],
  'cartao': [66, 66, painel(66, 66, { c: 9, e: 1.7, centro: ['#1f182b', '#120d1b'], fino: false, cravos: false, borda: 'url(#ouroEsc)' })],
  'cartao_ouro': [66, 66, painel(66, 66, { c: 9, e: 2.4, centro: ['#3a2a18', '#1c130f'], fino: true, cravos: false, borda: 'url(#ouro)' })],
  'cartao_sangue': [66, 66, painel(66, 66, { c: 9, e: 2.2, centro: ['#3a141c', '#1a090f'], fino: false, cravos: false, borda: 'url(#sangueG)' })],
  'cartao_roxo': [66, 66, painel(66, 66, { c: 9, e: 2.2, centro: ['#2a1a44', '#140c24'], fino: false, cravos: false, borda: 'url(#roxoG)' })],
  'encaixe': [48, 48, `${lin('en', [[0, '#07040a'], [1, '#17111f']])}<path d="${corte(1, 1, 46, 46, 7)}" fill="url(#en)" opacity=".94"/><path d="${corte(1.6, 1.6, 44.8, 44.8, 6.6)}" fill="none" stroke="#8a5a2a" stroke-width="1.3"/><path d="M8 46.2 H40" stroke="#e0b070" stroke-width=".9" opacity=".5"/>`],
  'lateral': [76, 78, lateral(76, 78)],
  'avatar': [78, 78, painel(78, 78, { c: 13, e: 3.8, centro: ['#3b1a22', '#120a12'], fino: true, borda: 'url(#ouro)' })],
  'nivel': [36, 30, `${lin('nv', [[0, '#e8424a'], [1, '#7d0f1a']])}<path d="M6 3 H30 L34 14 L27 26 H9 L2 14 Z" fill="url(#ouro)" filter="url(#metal)"/><path d="M8 5.6 H28 L31 14 L25.6 23.4 H10.4 L5 14 Z" fill="url(#nv)"/>`],
  'fita': [120, 40, `${lin('ft', [[0, '#3a2a40'], [1, '#160f1e']])}<path d="M14 5 H106 L117 20 L106 35 H14 L3 20 Z" fill="#000" opacity=".5" transform="translate(0 2)"/><path fill-rule="evenodd" d="M14 4 H106 L117 19 L106 34 H14 L3 19 Z M15.4 7 L6.6 19 L15.4 31 H104.6 L113.4 19 L104.6 7 Z" fill="url(#ouro)" filter="url(#metal)"/><path d="M15 6.6 L6.4 19 L15 31.4 H105 L113.6 19 L105 6.6 Z" fill="url(#ft)"/><path d="M17 9 L10 19 L17 29 H103 L110 19 L103 9 Z" fill="none" stroke="#d9a050" stroke-width=".8" opacity=".5"/>` + losango(3.5, 19, 3.4) + losango(116.5, 19, 3.4)],
  'comecar': [300, 88, comecar(300, 88)],
  'abas': [480, 84, abas(480, 84)],
  'aba_ativa': [80, 84, abaAtiva(80, 84)],
  'pedestal': [250, 96, pedestal(250, 96)],
  'laje': [100, 100, laje(100, 100, 'cheia')],
  'laje_vazia': [100, 100, laje(100, 100, 'vazia')],
  'medalha': [48, 48, medalha(48, 'normal')], 'medalha_feito': [48, 48, medalha(48, 'feito')], 'medalha_atual': [48, 48, medalha(48, 'atual')], 'medalha_trancado': [48, 48, medalha(48, 'trancado')],
  'selo': [26, 26, `<circle cx="13" cy="14" r="11" fill="#000" opacity=".5"/><circle cx="13" cy="13" r="11" fill="url(#ouro)" filter="url(#metal)"/><circle cx="13" cy="13" r="8.8" fill="url(#rubi)"/><path d="M11.3 7 h3.4 l-.7 7.4 h-2 Z" fill="#fff"/><circle cx="13" cy="17.6" r="1.8" fill="#fff"/>`],
  'barra': [60, 30, `${lin('ba', [[0, '#050308'], [1, '#1c1524']])}<path d="${corte(1, 1.6, 58, 27, 7)}" fill="#000" opacity=".5"/><path d="${corte(1, 1, 58, 27, 7)}" fill="url(#ba)"/>${anel(1.4, 1.4, 57.2, 26.2, 6.6, 2, 'url(#bronze)')}`],
  'divisa': [240, 12, `${lin('dv', [[0, 'rgba(200,140,70,0)'], [.5, 'rgba(240,190,110,1)'], [1, 'rgba(200,140,70,0)']], 1, 0)}<rect x="4" y="5" width="232" height="1.8" fill="url(#dv)"/>` + losango(120, 6, 4.6) + losango(108, 6, 2.2) + losango(132, 6, 2.2)],
  'gorro': [110, 84, `${lin('gv', [[0, '#ff5a5a'], [.5, '#c8181f'], [1, '#7a0a12']], .3, 1)}<g filter="url(#metal)"><path d="M14 62 C16 34 34 10 62 8 C84 7 100 18 104 34 C96 30 88 30 82 34 C90 42 96 52 97 62 Z" fill="url(#gv)"/></g><path d="M40 24 C36 36 36 48 40 60 M66 14 C66 30 70 46 78 60" stroke="#5e0810" stroke-width="2" fill="none" opacity=".45"/><circle cx="101" cy="38" r="9" fill="#f6f2ff"/><circle cx="98.500" cy="35.500" r="5" fill="#fff"/><g fill="#f4f0fb">${[10, 24, 38, 52, 66, 80, 94].map((x, k) => `<circle cx="${x + 4}" cy="${66 + (k % 2)}" r="10.500"/>`).join('')}</g><g fill="#fff" opacity=".9">${[14, 31, 49, 66, 84].map(x => `<circle cx="${x + 3}" cy="62" r="6"/>`).join('')}</g><path d="M6 74 Q55 84 104 74" stroke="#b9aed0" stroke-width="2" fill="none" opacity=".6"/>`],
  'coluna': [5, 60, `${lin('co', [[0, '#3c220c'], [.35, '#e8bd7c'], [.6, '#8a5a24'], [1, '#2a1608']], 1, 0)}<rect width="5" height="60" fill="url(#co)"/>`],
  'borda_topo': [480, 8, `<rect x="0" y="3" width="480" height="3.4" fill="url(#bronze)"/><rect x="0" y="6.4" width="480" height="1.4" fill="#000" opacity=".55"/><rect x="0" y="1.2" width="480" height=".8" fill="#c18a45" opacity=".4"/>` + losango(240, 4, 3.6) + losango(228, 4, 1.8) + losango(252, 4, 1.8)],
  'botao_redondo': [48, 48, `<circle cx="24" cy="25.6" r="21.6" fill="#000" opacity=".5"/><circle cx="24" cy="24" r="21.6" fill="url(#bronze)" filter="url(#metal)"/>${lin('br', [[0, '#2f2540'], [1, '#110b1a']])}<circle cx="24" cy="24" r="18" fill="url(#br)"/>`],
};
// ---- cenário dos modos: pisos que se repetem, paredes, portas
const ruido = (id, bf, k, luz, esc = 1.4) => `<filter id="${id}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="${bf}" numOctaves="4" seed="${k}" stitchTiles="stitch" result="n"/><feDiffuseLighting in="n" surfaceScale="${esc}" diffuseConstant="1.15" lighting-color="${luz}" result="d"><feDistantLight azimuth="235" elevation="60"/></feDiffuseLighting><feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.2"/></filter>`;
const pedraLisa = (x, y, w, h, c) => `<path d="${corte(x, y, w, h, 3)}" fill="${c}"/><path d="M${x + 3} ${y + .8}H${x + w - 3}M${x + .8} ${y + 3}V${y + h - 3}" stroke="#fff" stroke-width="1.1" opacity=".22"/><path d="M${x + 3} ${y + h - .8}H${x + w - 3}M${x + w - .8} ${y + 3}V${y + h - 3}" stroke="#000" stroke-width="1.4" opacity=".5"/>`;
Object.assign(PECAS, {
  'piso': [96, 96, `${ruido('rp', '.0416 .0416', 5, '#fff', 2)}<rect width="96" height="96" fill="#0b0810"/><g filter="url(#rp)">${pedraLisa(1, 1, 46, 46, '#4b4357')}${pedraLisa(49, 1, 46, 46, '#423a4e')}${pedraLisa(1, 49, 46, 46, '#3f384b')}${pedraLisa(49, 49, 46, 46, '#4d4459')}</g><path d="M10 6 l5 9 l-3 6 M70 62 l8 4 l2 9 M33 80 l-6 -5" stroke="#120d18" stroke-width="1.2" fill="none" opacity=".8"/>`],
  'assoalho': [100, 84, `${ruido('rm', '.01 .24', 3, '#ffe9d0', 1.5)}<rect width="100" height="84" fill="#1a0f0a"/><g filter="url(#rm)">${[0, 1, 2, 3].map(k => `<rect x="0" y="${k * 21 + .8}" width="100" height="19.4" fill="${['#7a5232', '#6d472b', '#80573a', '#694429'][k]}"/>`).join('')}</g>${[0, 1, 2, 3].map(k => `<path d="M0 ${k * 21 + 1.4}H100" stroke="#ffd9a8" stroke-width=".8" opacity=".22"/><path d="M${[28, 72, 46, 88][k]} ${k * 21 + 1}v19" stroke="#180d07" stroke-width="1.4"/><circle cx="${[24, 68, 42, 84][k]}" cy="${k * 21 + 10}" r="1.1" fill="#1a0f09"/><circle cx="${[32, 76, 50, 92][k]}" cy="${k * 21 + 10}" r="1.1" fill="#1a0f09"/>`).join('')}`],
  'parede': [48, 48, `${ruido('rw', '.06 .06', 9, '#fff', 2.2)}${lin('pw', [[0, '#8a7d98'], [.35, '#5f546d'], [1, '#332b3e']])}<rect width="48" height="48" rx="3" fill="#0a0710"/><g filter="url(#rw)"><rect x="1" y="1" width="46" height="46" rx="2.4" fill="url(#pw)"/></g><rect x="1.6" y="1.6" width="44.8" height="44.8" rx="2" fill="none" stroke="#c6b8d6" stroke-width="1" opacity=".42"/><rect x="5" y="5" width="38" height="38" rx="1.6" fill="none" stroke="#120d18" stroke-width="1.6" opacity=".55"/>`],
  'portal': [92, 74, `${ruido('rq', '.07 .07', 4, '#fff', 2)}<path d="M2 74 V34 C2 12 22 1 46 1 C70 1 90 12 90 34 V74 Z" fill="url(#pedra)" filter="url(#rq)"/><path d="M2 74 V34 C2 12 22 1 46 1 C70 1 90 12 90 34 V74" fill="none" stroke="#d6c9e2" stroke-width="1.2" opacity=".45"/><path d="M14 74 V38 C14 20 28 12 46 12 C64 12 78 20 78 38 V74 Z" fill="#0b0710"/><path d="M17 74 V39 C17 23 30 15 46 15 C62 15 75 23 75 39 V74 Z" fill="url(#madeira2)"/><path d="M46 15 V74 M31 18 V74 M61 18 V74" stroke="#241208" stroke-width="2"/><path d="M17 40 H75 M17 60 H75" stroke="url(#ferro2)" stroke-width="5"/><circle cx="40" cy="50" r="3" fill="url(#ouro)"/><circle cx="52" cy="50" r="3" fill="url(#ouro)"/>`],
  'portal_aberto': [92, 74, `${ruido('rq', '.07 .07', 4, '#fff', 2)}${rad('pa', [[0, '#fffbe0'], [.4, '#ffd36e'], [.8, '#e08a2a'], [1, '#8a3f12']], .5, .6, .7)}<path d="M2 74 V34 C2 12 22 1 46 1 C70 1 90 12 90 34 V74 Z" fill="url(#pedra)" filter="url(#rq)"/><path d="M14 74 V38 C14 20 28 12 46 12 C64 12 78 20 78 38 V74 Z" fill="url(#pa)"/><path d="M14 74 V38 C14 20 28 12 46 12 C64 12 78 20 78 38 V74" fill="none" stroke="#fff3c4" stroke-width="1.6"/>`],
  'porta': [76, 48, `<rect x="1" y="3" width="74" height="44" rx="4" fill="#0c0705"/><g filter="url(#metal)"><rect x="3" y="5" width="34" height="40" rx="2" fill="url(#madeira2)"/><rect x="39" y="5" width="34" height="40" rx="2" fill="url(#madeira2)"/></g><path d="M11.5 5v40M20 5v40M28.5 5v40M47.5 5v40M56 5v40M64.5 5v40" stroke="#2b160a" stroke-width="1.5"/><g filter="url(#metal)"><rect x="2" y="11" width="72" height="5.4" fill="url(#ferro2)"/><rect x="2" y="33" width="72" height="5.4" fill="url(#ferro2)"/></g><circle cx="33" cy="25" r="3" fill="url(#ouro)" filter="url(#metal)"/><circle cx="43" cy="25" r="3" fill="url(#ouro)" filter="url(#metal)"/>`],
  'porta_caida': [76, 48, `<g filter="url(#metal)"><rect x="2" y="30" width="34" height="8" rx="1.5" fill="url(#madeira2)" transform="rotate(14 19 34)"/><rect x="36" y="32" width="36" height="8" rx="1.5" fill="url(#madeira)" transform="rotate(-18 54 36)"/><rect x="20" y="36" width="34" height="7" rx="1.5" fill="url(#madeira2)" transform="rotate(4 37 39)"/><rect x="8" y="18" width="7" height="20" rx="1.5" fill="url(#madeira)" transform="rotate(-30 11 28)"/></g><path d="M50 22 l6 4 M24 24 l-5 -4 M62 40 l6 2" stroke="#b98a5a" stroke-width="2"/>`],
  'tapete': [112, 44, `<ellipse cx="56" cy="23" rx="54" ry="20" fill="#000" opacity=".5"/><ellipse cx="56" cy="21" rx="54" ry="20" fill="url(#ouroEsc)"/><ellipse cx="56" cy="21" rx="50" ry="17.6" fill="url(#sangueG)"/><ellipse cx="56" cy="21" rx="42" ry="13.6" fill="none" stroke="#e9b766" stroke-width="1.4"/><ellipse cx="56" cy="21" rx="24" ry="7.6" fill="#5a0d18"/><path d="M56 14.6 L64 21 L56 27.4 L48 21 Z" fill="#e9b766"/>`],
});
for (const c of Object.keys(CORES)) PECAS['botao_' + c] = [64, 48, botao(64, 48, c)];

(async () => {
  const saida = process.argv[2] || path.join(__dirname, '../../assets/ui'), so = process.argv.slice(3);
  fs.mkdirSync(saida, { recursive: true });
  const b = await chromium.launch(); const p3 = await b.newPage({ deviceScaleFactor: ESC, viewport: { width: 520, height: 520 } });
  const p2 = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 520, height: 520 } });
  const tirar = async (nome, w, h, svg, p = p3) => {
    await p.setContent(`<style>*{margin:0;padding:0}body{background:transparent}svg{display:block}</style><svg id="a" xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${DEFS}${svg}</svg>`);
    await p.locator('#a').screenshot({ path: `${saida}/${nome}.png`, omitBackground: true });
  };
  let n = 0;
  for (const [nome, [w, h, svg]] of Object.entries(PECAS)) if (!so.length || so.includes(nome)) { await tirar(nome, w, h, svg); n++; }
  for (const [nome, ic] of Object.entries(icones)) if (!so.length || so.includes(nome) || so.includes('icones')) { await tirar('ic_' + nome, 72, 72, `<g transform="translate(4 4)" ><g filter="url(#relevo)">${ic.svg}</g></g>`, p2); n++; }
  // monstros: vão para assets/arte, em 2x
  const bichos = require('./monstros.js'), arte = process.env.ARTE || path.join(saida, '../arte');
  for (const [nome, m] of Object.entries(bichos)) if (!so.length || so.includes(nome) || so.includes('monstros')) {
    const f = saida; await p2.setContent(`<style>*{margin:0;padding:0}body{background:transparent}svg{display:block}</style><svg id="a" xmlns="http://www.w3.org/2000/svg" width="${m.w + 16}" height="${m.h + 12}" viewBox="-8 -8 ${m.w + 16} ${m.h + 12}">${DEFS}<defs>${m.defs || ''}</defs>${m.atras || ''}<g filter="url(#bicho)">${m.svg}</g>${m.frente || ''}</svg>`);
    await p2.locator('#a').screenshot({ path: `${arte}/${nome}.png`, omitBackground: true }); n++;
  }
  await b.close(); console.log(n, 'imagens em', saida);
})();
