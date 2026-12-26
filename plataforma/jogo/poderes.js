'use strict';
// Kravenox Plataforma · o que cada forma traz, e os aliados que ele encontra pelo caminho
const PODE = { parede: 1, espinhos: 2, avanco: 3, esmaga: 4, carga: 5, fome: 6, asas: 7, terrivel: 8, soberano: 9 };
GOLPES.garrao = { d: .46, a: [.07, .22], n: 9, dano: 5, cx: 1.35, cy: .8, w: 3.2, h: 2.3, imp: 8.5, som: 'corte3', rasgo: [1.3, .85, 3.5, -.1, 1] };
const forcaKx = p => (p.nivel >= PODE.soberano ? 1.6 : p.nivel >= PODE.terrivel ? 1.4 : p.nivel >= PODE.fome ? 1.2 : 1);
function chaoPerto(x, y) { const X = Math.floor(x); for (const d of [0, 1, -1, -2, 2]) { const z = Math.floor(y + .05) + d; if (solido(X, z - 1) && !solido(X, z) && !essencia(X, z - 1)) return z; } return null; }
function espinhosVorazes(p) {
  const forte = p.nivel >= PODE.terrivel, n = forte ? 8 : 5; p.esp = forte ? 1.0 : 1.4; p.g = null; p.pose = .34; anim(p, 'golpe3'); p.vx = 0; Som.toca('onda', .8, 1.3); Som.toca('corte3', .6, .7); treme(.25); vibra(30); let y = p.y; const ac = new Set();      // cada leva de espinhos fere um bicho uma vez só
  for (const l of forte ? [p.dir, -p.dir] : [p.dir]) { y = p.y; for (let i = 0; i < n; i++) { const x = p.x + l * (1.1 + i * 1.05), z = chaoPerto(x, y); if (z === null) break; y = z; J.zonas.push({ de: 'kx', ac, x, y: z, w: 1.05, h: 1.9, av: .06 + i * .055, du: .3, dano: forte ? 4 : 3, t: 0, tipo: 'espinho', cor: 0xff4a3a }); } }
}
// devolve true quando o poder manda no corpo dele neste instante
function poderes(p, dt) {
  const M = Mando, F = FIS; p.esp = (p.esp || 0) - dt; p.avt = (p.avt || 0) - dt; p.pose = (p.pose || 0) - dt; if (M.pega('aliado')) chama(); if (M.pega('poder')) p.gpo = .2; if (M.pega('avanco')) p.gav = .16; p.gpo = (p.gpo || 0) - dt; p.gav = (p.gav || 0) - dt;
  // avanço: atravessa golpe e bicho
  if (p.av > 0) { p.av -= dt; p.vx = p.avd * 18; p.vy = 0; const bat = moveX(p, p.vx * dt); anim(p, 'avanca'); if (Math.random() < .8) fx({ tx: 'brilho', x: p.x - p.avd * .3, y: p.y + sorte(.2, 1.1), d: .3, e0: .8, e1: .1, cor: 0xff3a24, soma: 1, a: .6 }); if (bat || p.av <= 0) { p.av = 0; p.vx = p.avd * F.v; p.inv = Math.max(p.inv, .1); } p.chao = false; p.plat = null; if (essencia(Math.floor(p.x), Math.floor(p.y + .3))) { p.av = 0; queima(p); } return true; }
  if (p.gav > 0 && p.nivel >= PODE.avanco && p.avt <= 0 && p.tomb <= 0 && (p.chao || p.avar !== 0) && !p.esm) { p.gav = 0; p.av = .20; p.avt = .55; p.avar = p.chao ? 1 : 0; p.avd = M.x ? Math.sign(M.x) : p.agarra ? -p.agarra : p.dir; p.dir = p.avd; p.g = null; Som.toca('corte2', .7, .6); Som.toca('escudo', .4, 1.7); poeira(p.x, p.y, 6, p.avd); return true; } if (p.chao) p.avar = 1;
  // esmagamento: no ar, para baixo e garras
  if (p.esm) { p.vy = -27; p.vx = 0; anim(p, 'esmaga'); p.kq = 1; const r = moveY(p, p.vy * dt); if (Math.random() < .7) fx({ tx: 'brilho', x: p.x + sorte(-.3, .3), y: p.y + 1.1, d: .3, e0: .7, e1: .1, cor: 0xff4a24, soma: 1, a: .7 }); if (essencia(Math.floor(p.x), Math.floor(p.y + .3))) { p.esm = 0; queima(p); return true; } if (r === 'chao') { p.esm = 0; p.chao = true; p.vy = 0; p.dois = true; p.pose = .26; p.kq = 2; Som.toca('esmagamento', 1, .9); treme(.6); vibra(70); poeira(p.x - .8, p.y, 9, 1); poeira(p.x + .8, p.y, 9, -1); lascas(p.x, p.y + .1, 14, TEMA.lasca, 1); fx({ tx: 'aro', x: p.x, y: p.y + .1, d: .3, e0: .6, e1: 5.6, cor: 0xff5a34, soma: 1, a: .9, chato: .25 }); const g = { n: 'golpe3' }; for (const b of J.bichos) if (!b.morto && b.alvo !== 0 && b.e !== 'dorme' && Math.abs(b.x - p.x) < 2.5 + b.hw && b.y < p.y + 1.7 && b.y + b.h > p.y - 1) ferirBicho(b, 3, Math.sign(b.x - p.x) || 1, p, g); for (const c of J.coisas) if (c.quebra && !c.foi && Math.abs(c.x - p.x) < 1.5 && Math.abs(c.y - p.y) < 3.2) c.quebra(c, p); } return true; }
  if (p.nivel >= PODE.esmaga && !p.chao && M.y < 0 && p.gg > 0 && p.tomb <= 0 && !p.agarra) { p.gg = 0; p.esm = 1; p.g = null; p.ta = 0; Som.toca('corte3', .7, .5); return true; }
  if (p.gpo > 0 && p.nivel >= PODE.espinhos && p.esp <= 0 && p.chao && p.tomb <= 0) { p.gpo = 0; espinhosVorazes(p); }
  // garra carregada: segura e solta
  if (p.nivel >= PODE.carga) { if (M.bot.golpe && p.tomb <= 0) { p.cg = (p.cg || 0) + dt; if (p.cg > .5 && p.cg - dt <= .5) { Som.toca('nivel', .4, 1.5); clarao(p.x, p.y + .7, 2.6, 0xff5a34, .3); } if (p.cg > .2 && Math.random() < dt * 40) { const a = sorte(0, 6.28); fx({ tx: 'risco', x: p.x + Math.cos(a) * 1.4, y: p.y + .7 + Math.sin(a) * 1.4, vx: -Math.cos(a) * 6, vy: -Math.sin(a) * 6, d: .22, e0: .12, e1: .02, cor: 0xff6a3a, soma: 1, segue: 1 }); } } else { if (p.cg > .5 && p.tomb <= 0) { comecaGolpe(p, 'garrao'); J.tiros.push({ tipo: 'lamina', x: p.x + p.dir, y: p.y + .7, vx: p.dir * 15, l: p.dir, t: 0, dano: 3, e: 1.7 }); treme(.3); } p.cg = 0; } }
  if (p.pose > 0) { p.vx *= Math.pow(.0005, dt); } return false;
}
// ---- os aliados: a barra enche batendo; chamado, ele aparece um instante e ajuda
const ALIADOS = {
  lira: { nome: 'Lira', fig: 'g_lira', cor: 0xffd890, faz(p) { p.vida = Math.min(p.vmax, p.vida + 30); p.farto = 9; p.maldito = 0; Som.toca('cura'); } },
  lyra: { nome: 'Lyra', fig: 'lyra', mov: 'conjura', cor: 0xffc860, faz(p) { p.vida = Math.min(p.vmax, p.vida + 60); p.farto = 14; p.maldito = 0; p.escudo = 1; Som.toca('cura'); Som.toca('nivel', .5); } },
  thornox: { nome: 'Thornox', fig: 'thornox', mov: 'conjura', cor: 0x80b0ff, faz(p) { const l = J.bichos.filter(b => !b.morto && b.e !== 'dorme' && b.alvo !== 0 && Math.abs(b.x - J.cam.x) < J.cam.larg * .6 && Math.abs(b.y - J.cam.y) < J.cam.alt * .7).slice(0, 7); l.forEach((b, i) => J.zonas.push({ de: 'kx', ac: new Set(), segue: b, x: b.x, y: b.y - .2, w: 1.5, h: 9, av: .25 + i * .07, du: .22, dano: b.chefe ? 5 : 6, t: 0, tipo: 'luz', cor: 0x90c0ff })); } },
  mae: { nome: 'A Mãe', fig: 'mae', mov: 'conjura', cor: 0xe0c0ff, faz() { for (const b of J.bichos) if (!b.morto && !b.chefe) { b.tonto = 5; b.preso = 5; } J.tiros = J.tiros.filter(s => s.tipo === 'lamina'); J.zonas = J.zonas.filter(z => z.de); if (J.chefe && !J.chefe.morto && J.chefe.e !== 'dorme') { vai(J.chefe, 'tonta'); J.chefe.dt = 3; } J.flash = .4; Som.toca('escudo', 1, .6); } },
  seraphyne: { nome: 'Seraphyne', fig: 'seraphyne', mov: 'ataca', cor: 0xff60c0, faz(p) { p.inv = Math.max(p.inv, 2.2); for (let i = 0; i < 9; i++) J.tiros.push({ tipo: 'lamina', x: p.x + p.dir * .6, y: p.y + .2 + (i % 3) * .55, vx: p.dir * (13 + i % 3), l: p.dir, t: -i * .07, dano: 1.4, e: 1.1 }); } }
};
function ganhaAliado(id, troca) { if (troca) S.aliados = S.aliados.filter(a => a !== troca); if (!S.aliados.includes(id)) S.aliados.push(id); S.ali = id; J.carga = 1; folha(ALIADOS[id].fig); guarda(); diz(ALIADOS[id].nome + ' está com você\n' + (Mando.toque ? 'Toque no retrato' : 'Aperte E') + ' para chamar quando brilhar', 5); }
function enche(k) { if (S.aliados.length) { const a = J.carga || 0; J.carga = Math.min(1, a + k); if (a < 1 && J.carga >= 1) Som.toca('nivel', .4, 1.6); } }
function chama() { const a = ALIADOS[S.ali], p = J.p; if (!a || (J.carga || 0) < 1 || p.morto || J.est !== 'joga') return; J.carga = 0; J.visita = { a, x: p.x - p.dir * 1.3, y: p.y, dir: p.dir, t: 0 }; clarao(p.x - p.dir * 1.3, p.y + .8, 4.5, a.cor, .5); faiscas(p.x - p.dir * 1.3, p.y + .8, 18, 0, a.cor); a.faz(p); const l = S.aliados; S.ali = l[(l.indexOf(S.ali) + 1) % l.length]; folha(ALIADOS[S.ali].fig); }
// a conversa com quem ele encontra; o que a pessoa dá vem em e.da
function conversa(o, e, k) {
  const p = J.p; J.est = 'cena'; p.vx = 0; p.dir = Math.sign(o.x - p.x) || 1; p.g = null; anim(p, 'parado'); J.foco = { x: (o.x + p.x) / 2, y: o.y + 1.7 }; Mando.zera(); if (e.musica) Som.musica(e.musica);
  Fala.comeca(e.fala, () => { J.foco = null; J.est = 'joga'; o.ja = 1; S.viu[k] = 1; if (e.some) o.vai = 1; if (e.junta) { o.foi = 1; junta(e.junta); diz(ALIADOS[e.junta].nome + ' luta ao seu lado', 3); } if (e.musica) Som.musica(J.fase.musica); guarda(); if (e.da) e.da(o); }, e.em);
}
