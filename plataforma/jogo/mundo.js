'use strict';
// Kravenox Plataforma · o mundo: fase, corpo, golpes, bichos e chefe
const J = { est: 'menu', t: 0, rel: 0, fase: null, G: [], W: 0, H: 0, bichos: [], coisas: [], plats: [], orbes: [], fx: [], tiros: [], tremor: 0, congela: 0, lento: 0, cam: { x: 10, y: 8, ox: 0, larg: 16, alt: 9 }, chefe: null, tempo: 0, quedas: 0, mortes: 0 };
const GASTA = 2.0;
const FIS = { g: 42, cai: 47, v: 6.9, ac: 78, ar: 50, para: 92, pulo: 15.6, pulo2: 13.6, max: -21, corta: .42, coiote: .10, guarda: .14, parede: 3.2 };
const ESC = { kx: 1.45 / 156, larva: .0096, longa: .0096, eco: .0118, larvamae: .0165, obj: 1 / 104 };
const GOLPES = {
  golpe1: { d: .28, a: [.05, .15], n: 7, dano: 1, cx: .92, cy: .72, w: 1.7, h: 1.45, imp: 3.4, som: 'corte1', rasgo: [.85, .80, 1.75, -.35, 1] }, golpe2: { d: .28, a: [.05, .15], n: 7, dano: 1, cx: .92, cy: .80, w: 1.7, h: 1.5, imp: 3.4, som: 'corte2', rasgo: [.85, .85, 1.75, .45, -1] },
  golpe3: { d: .44, a: [.13, .25], n: 9, dano: 2, cx: 1.05, cy: .70, w: 2.0, h: 1.7, imp: 6.2, som: 'corte3', rasgo: [1.0, .75, 2.3, -.1, 1] }, giro: { d: .34, a: [.03, .28], n: 6, dano: 1, cx: 0, cy: .66, w: 2.5, h: 1.7, imp: 0, som: 'corte2', rasgo: null }
};
const solido = (x, z) => { if (x < 0 || x >= J.W || z < 0) return true; if (z >= J.H) return true; const c = J.G[z][x]; return c === '#' || c === 'Q'; }, essencia = (x, z) => z >= 0 && z < J.H && x >= 0 && x < J.W && J.G[z][x] === '~';
const toca = (a, b) => Math.abs(a.x - b.x) < a.hw + b.hw && a.y < b.y + b.h && b.y < a.y + a.h, noRet = (a, x, y, w, h) => Math.abs(a.x - x) < a.hw + w / 2 && a.y < y + h / 2 && a.y + a.h > y - h / 2;

// ---- corpo contra a pedra
function moveX(c, dx) { const s = Math.sign(dx); if (!s) return false; const nx = c.x + dx, cx = Math.floor(nx + s * c.hw), z1 = Math.floor(c.y + c.h - .002); for (let z = Math.floor(c.y + .002); z <= z1; z++) if (solido(cx, z)) { c.x = s > 0 ? cx - c.hw - .001 : cx + 1 + c.hw + .001; return true; } c.x = nx; return false; }
function moveY(c, dy, atravessa) {
  const x0 = Math.floor(c.x - c.hw + .002), x1 = Math.floor(c.x + c.hw - .002);
  if (dy > 0) { const z = Math.floor(c.y + c.h + dy); for (let x = x0; x <= x1; x++) if (solido(x, z)) { // bateu a quina da cabeça? escorrega para o lado livre
      if (c.kx) for (const e of [.12, .24, .34]) for (const l of [1, -1]) { const a = Math.floor(c.x + l * e - c.hw + .002), b = Math.floor(c.x + l * e + c.hw - .002); let livre = true; for (let q = a; q <= b; q++) if (solido(q, z) || solido(q, z - 1)) livre = false; if (livre) { c.x += l * e; c.y += dy; return ''; } } c.y = z - c.h - .001; return 'teto'; } c.y += dy; return ''; }
  const ny = c.y + dy, z = Math.floor(ny); if (!atravessa) for (const p of J.plats) if (p.viva && Math.abs(c.x - p.x) < p.w / 2 + c.hw - .06 && c.y >= p.y0 - .03 && ny <= p.y + .001) { c.y = p.y; c.plat = p; return 'chao'; }
  for (let x = x0; x <= x1; x++) if (solido(x, z)) { c.y = z + 1; return 'chao'; } c.y = ny; return '';
}

// ---- efeitos
const fx = (o) => { if (J.fx.length < 420) J.fx.push(Object.assign({ t: 0, d: .5, vx: 0, vy: 0, g: 0, r: 0, vr: 0, e0: 1, e1: 0, a: 1, cor: 0xffffff, soma: 0, tx: 'po' }, o)); };
function poeira(x, y, n = 6, dir = 0) { for (let i = 0; i < n; i++) fx({ tx: 'fumo', x: x + sorte(-.25, .25), y: y + sorte(0, .12), vx: dir * sorte(-1.6, -.2) + sorte(-.9, .9), vy: sorte(.2, 1.1), d: sorte(.35, .7), e0: sorte(.18, .32), e1: sorte(.5, .8), cor: 0x9a7f78, a: .32, vr: sorte(-2, 2), r: sorte(0, 6) }); }
function faiscas(x, y, n, dir = 0, cor = 0xff6a3a, f = 1) { for (let i = 0; i < n; i++) { const a = dir ? sorte(-1.0, 1.0) + (dir > 0 ? 0 : Math.PI) : sorte(0, 6.28), v = sorte(3, 11) * f; fx({ tx: 'risco', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v + 1.5, g: 16, d: sorte(.18, .42), e0: sorte(.10, .22), e1: .02, cor, soma: 1, segue: 1 }); } }
function lascas(x, y, n, cor = 0x3a2c30, f = 1) { for (let i = 0; i < n; i++) fx({ tx: 'lasca', x: x + sorte(-.3, .3), y: y + sorte(-.3, .3), vx: sorte(-5, 5) * f, vy: sorte(2, 9) * f, g: 30, d: sorte(.5, 1.0), e0: sorte(.10, .26), e1: .08, cor, vr: sorte(-12, 12), r: sorte(0, 6) }); }
function clarao(x, y, e, cor, d = .22, a = .9) { fx({ tx: 'brilho', x, y, d, e0: e, e1: e * 1.35, cor, a, soma: 1 }); }
function solta(x, y, n, v = 1, ouro = 0) { for (let i = 0; i < n; i++) J.orbes.push({ ouro, x, y, vx: sorte(-4, 4), vy: sorte(2, 7), t: -sorte(.12, .4), v }); }
const treme = f => { J.tremor = Math.max(J.tremor, f); }, vibra = ms => { if (S.vibra && navigator.vibrate) try { navigator.vibrate(ms); } catch (e) { } };

// ---- o Kravenox
const vmaxDe = () => 100 + 12 * (S.forma || 0) + 20 * S.up.vigor;
function novoKx(x, y) { return { lamina: S.up.lamina ? 1 : 0, tl: 0, luz: 0, maldito: 0, kx: true, x, y, x0: x, y0: y, vx: 0, vy: 0, hw: .30, h: 1.26, dir: 1, chao: true, plat: null, coi: 0, gp: 0, gg: 0, dois: true, inv: 0, vmax: vmaxDe(), vida: vmaxDe(), par: 0, pl: 0, trava: 0, agarra: 0, an: 'parado', ta: 0, g: null, tg: 0, combo: 0, tc: 0, tomb: 0, passo: 0, seg: { x, y }, tseg: 0, morto: 0, desce: 0, claro: 0, estica: 0, nivel: S.forma || 0, para: 0 }; }
function anim(p, n) { if (p.an !== n) { p.an = n; p.ta = 0; } }
function comecaGolpe(p, n) { const g = GOLPES[n]; p.g = { n, d: g, ac: new Set() }; p.tg = 0; anim(p, n); if (Mando.x) p.dir = Math.sign(Mando.x); if (p.chao) p.vx = p.dir * g.imp; else if (n === 'giro') p.vy = Math.max(p.vy, 2.2); Som.toca(g.som, .8); if (p.lamina && p.tl <= 0) { p.tl = .38; J.tiros.push({ tipo: 'lamina', x: p.x + p.dir * .7, y: p.y + .62, vx: p.dir * 13.5, l: p.dir, t: 0 }); Som.toca('raio1', .5, 1.5); } if (g.rasgo) { const [cx, cy, e, r, v] = g.rasgo; fx({ tx: 'rasgo', x: p.x + p.dir * cx, y: p.y + cy, preso: p, dx: p.dir * cx, dy: cy, d: .17, e0: e * .82, e1: e * 1.08, r: r * p.dir, vira: p.dir, viraY: v, cor: 0xff7a5a, soma: .85, a: .95, atraso: g.a[0] * .55 }); } else fx({ tx: 'roda', x: p.x, y: p.y + .66, preso: p, dx: 0, dy: .66, d: .30, e0: 2.0, e1: 2.7, vr: -16 * p.dir, cor: 0xff7a5a, soma: .85, a: .8 }); }
function atualizaKx(p, dt) {
  const M = Mando, F = FIS; p.ta += dt; p.x0 = p.x; p.y0 = p.y; p.inv = Math.max(0, p.inv - dt); p.tl -= dt; p.luz = Math.max(0, p.luz - dt); p.maldito = Math.max(0, p.maldito - dt); p.claro = Math.max(0, p.claro - dt * 6); p.estica *= Math.pow(.0004, dt); p.tc -= dt; if (p.tc <= 0) p.combo = 0;
  if (p.morto) { p.morto += dt; p.vx *= Math.pow(.02, dt); p.vy = Math.max(F.max, p.vy - F.cai * dt); moveX(p, p.vx * dt); if (moveY(p, p.vy * dt)) p.vy = 0; anim(p, 'morre'); return; }
  if (J.est !== 'joga') { p.vx *= Math.pow(.0001, dt); p.vy = Math.max(F.max, p.vy - F.cai * dt); if (moveY(p, p.vy * dt) === 'chao') p.vy = 0; return; }
  if (M.pega('pulo')) p.gp = F.guarda; if (M.pega('golpe')) p.gg = .22; p.gp -= dt; p.gg -= dt; if (poderes(p, dt)) return; p.tomb -= dt; p.desce -= dt; const ax = p.tomb > 0 ? 0 : M.x; p.trava = Math.max(0, p.trava - dt);
  // plataforma que se move leva junto
  if (p.chao && p.plat && p.plat.viva) { p.x += p.plat.dx; p.y = p.plat.y; }
  // golpe em andamento
  if (p.g) {
    p.tg += dt; const g = p.g.d; if (p.tg >= g.a[0] && p.tg <= g.a[1]) acerta(p, p.g); const pode = p.tg > g.a[1] + .02; if (pode && p.gg > 0 && p.g.n !== 'giro' && p.chao) { const n = ['golpe1', 'golpe2', 'golpe3'][p.combo % 3]; p.gg = 0; p.combo++; p.tc = .62; comecaGolpe(p, n); } else if (p.tg >= g.d || (pode && (p.gp > 0 || (Math.abs(ax) > .5 && p.g.n !== 'golpe3' && p.tg > g.a[1] + .07)))) p.g = null; if (p.g && p.g.n === 'giro' && p.chao && p.tg > .1) p.g = null;
  } else if (p.gg > 0 && p.tomb <= 0) { p.gg = 0; if (p.chao) { const n = ['golpe1', 'golpe2', 'golpe3'][p.combo % 3]; p.combo++; p.tc = .62; comecaGolpe(p, n); } else comecaGolpe(p, 'giro'); }
  // andar
  const preso = p.g && p.chao && p.g.n !== 'giro', alvo = p.trava > 0 ? p.vx : ax * F.v * (1 + .05 * S.up.passo) * (preso ? .22 : 1), ac = p.chao ? (Math.abs(alvo) < .1 || Math.sign(alvo) !== Math.sign(p.vx) ? F.para : F.ac) : F.ar; if (p.tomb <= 0) p.vx += lim(alvo - p.vx, -ac * dt * (preso ? .35 : 1), ac * dt * (preso ? .35 : 1)); if (ax && !p.g && !p.trava) p.dir = Math.sign(ax);
  // garras na pedra (da segunda forma em diante): encosta na parede, escorrega devagar e pula para o outro lado
  p.par -= dt; p.agarra = 0; if (p.nivel >= 1 && !p.chao && p.tomb <= 0 && !p.trava && Math.abs(ax) > .3) { const s = Math.sign(ax), q = Math.floor(p.x + s * (p.hw + .07)); if (solido(q, Math.floor(p.y + .30)) && solido(q, Math.floor(p.y + .95))) { p.par = .13; p.pl = s; p.dois = true; if (p.vy < 1) { p.agarra = s; if (p.g) p.g = null; } } }
  // pular
  p.coi = p.chao ? F.coiote : p.coi - dt; if (p.gp > 0 && p.tomb <= 0) {
    if (M.y < 0 && p.chao && p.plat) { p.desce = .18; p.gp = 0; p.chao = false; p.plat = null; p.y -= .06; }
    else if (p.coi > 0) { p.vy = F.pulo * (1 + .045 * S.up.passo); p.gp = 0; p.coi = 0; p.chao = false; p.plat = null; p.pulou = 1; p.estica = .18; poeira(p.x, p.y, 5, p.dir); Som.toca('colocar', .35, 1.25); }
    else if (p.par > 0) { p.vy = F.pulo * .94; p.vx = -p.pl * F.v * 1.12; p.trava = .17; p.par = 0; p.agarra = 0; p.gp = 0; p.dir = -p.pl; p.pulou = 1; p.estica = .16; p.g = null; const x = p.x + p.pl * p.hw; lascas(x, p.y + .5, 4, 0x4a383c, .5); poeira(x, p.y + .4, 4, -p.pl); faiscas(x, p.y + .8, 6, -p.pl, 0xff8a4a, .6); Som.toca('colocar', .4, 1.1); }
    else if (p.dois) { p.vy = F.pulo2; p.gp = 0; p.dois = false; p.pulou = 1; p.estica = .16; p.g = null; for (let i = 0; i < 9; i++) fx({ tx: 'brilho', x: p.x + sorte(-.3, .3), y: p.y + .1, vx: sorte(-2, 2), vy: sorte(-4, -1), d: .3, e0: .28, e1: .05, cor: 0xff4a2a, soma: 1, a: .8 }); fx({ tx: 'aro', x: p.x, y: p.y + .05, d: .28, e0: .5, e1: 1.7, cor: 0xff5a34, soma: 1, a: .8, chato: .32 }); Som.toca('escudo', .35, 1.5); }
  }
  if (p.pulou && !M.pulo && p.vy > 0) { p.vy *= F.corta; p.pulou = 0; } if (p.vy <= 0) p.pulou = 0;
  p.vy = Math.max(F.max, p.vy - (p.vy > 0 ? F.g : F.cai) * (Math.abs(p.vy) < 2 && M.pulo ? .62 : 1) * dt); p.plana = p.nivel >= PODE.asas && !p.chao && !p.agarra && M.pulo && p.vy < -2.6 && p.tomb <= 0; if (p.plana) { p.vy = mist(p.vy, -2.6, 1 - Math.pow(.0001, dt)); if (Math.random() < dt * 18) fx({ tx: 'brilho', x: p.x - p.dir * sorte(.3, .9), y: p.y + sorte(.7, 1.2), d: .5, e0: .3, e1: .02, cor: 0xff4a3a, soma: 1, a: .6 }); } if (p.agarra && p.vy < -F.parede) { p.vy = mist(p.vy, -F.parede, 1 - Math.pow(.00001, dt)); if (Math.random() < dt * 26) { const x = p.x + p.agarra * p.hw; fx({ tx: 'risco', x, y: p.y + sorte(.7, 1.15), vx: -p.agarra * sorte(.5, 2), vy: sorte(1, 4), g: 12, d: .28, e0: .10, e1: .02, cor: 0xff9a5a, soma: 1, segue: 1 }); poeira(x, p.y + .2, 1, -p.agarra); } Som.toca('batida', .07, 2.1, .13); }
  const bateu = moveX(p, p.vx * dt); if (bateu) p.vx = 0; const antes = p.chao, vq = p.vy; p.plat = null; const r = moveY(p, p.vy * dt, p.desce > 0); p.chao = r === 'chao'; if (r === 'teto') p.vy = Math.min(p.vy, 0);
  if (p.chao) { p.vy = p.plat ? 0 : -1; p.dois = true; if (!antes) { p.estica = -Math.min(.24, Math.abs(vq) * .013); if (vq < -9) { poeira(p.x, p.y, 7); Som.toca('batida', .30, 1.3); } if (vq < -17) treme(.10); if (!p.g) { anim(p, 'pousa'); p.tp = .12; } } }
  // último lugar firme, para voltar se cair na Essência
  p.tseg += dt; if (p.chao && !p.plat && p.tseg > .15 && solido(Math.floor(p.x - .8), Math.floor(p.y) - 1) && solido(Math.floor(p.x + .8), Math.floor(p.y) - 1)) { p.seg = { x: p.x, y: p.y }; p.tseg = 0; }
  if (essencia(Math.floor(p.x), Math.floor(p.y + .30))) { queima(p); return; }
  if (J.G[Math.max(0, Math.floor(p.y + .1))][Math.floor(p.x)] === '^') ferirKx(16, Math.sign(p.seg.x - p.x) || -p.dir);
  // a vitalidade cai sem parar (o jogo do Rone): cristal recarrega e quem ele derruba alimenta. Maldito, cai muito mais depressa
  p.farto = Math.max(0, (p.farto || 0) - dt); if (!J.semFome && !J.chefe && p.luz <= 0 && p.farto <= 0) { p.vida -= dt * GASTA * (p.maldito > 0 ? 3.6 : 1); if (p.vida <= 0) { p.vida = 0; diz('A fome venceu', 1.6); morre(p); return; } } else if (p.maldito > 0 && !J.semFome) p.vida = Math.max(1, p.vida - dt * GASTA * 2);
  // figura
  p.tp = (p.tp || 0) - dt; if (p.tomb > 0) anim(p, 'dano'); else if (p.pose > 0) anim(p, p.an === 'esmaga' ? 'esmaga' : 'golpe3'); else if (p.g) anim(p, p.g.n); else if (p.agarra && !p.chao) { p.dir = p.agarra; anim(p, 'parede'); } else if (!p.chao) anim(p, p.vy > 4 ? 'sobe' : p.vy > -3 ? 'topo' : 'cai'); else if (Math.abs(p.vx) > .6) { anim(p, 'corre'); const q = p.passo; p.passo += Math.abs(p.vx) * dt / 2.7; if (Math.floor(q * 2) !== Math.floor(p.passo * 2)) { poeira(p.x - p.dir * .2, p.y, 1, p.dir); Som.toca('batida', .10, 1.9, .12); } } else if (p.tp > 0) anim(p, 'pousa'); else anim(p, 'parado');
}
function queima(p) { p.vida -= 18; Som.toca('dano'); vibra(60); treme(.3); clarao(p.x, p.y + .4, 3.2, 0xff4a20, .4); faiscas(p.x, p.y + .5, 22, 0, 0xff5a20, 1.1); J.quedas++; if (p.vida <= 0) { p.vida = 0; morre(p); return; } J.est = 'queimou'; J.tq = 0; }
function ferirKx(d, dx) { const p = J.p; if (!p || p.inv > 0 || p.luz > 0 || p.morto || p.av > 0 || J.est !== 'joga') return false; if (p.escudo) { p.escudo = 0; p.inv = 1; Som.toca('escudo'); clarao(p.x, p.y + .7, 3.4, 0xffd070, .3); return false; } p.esm = 0; p.cg = 0; d *= [1, .78, .6][S.up.casca]; p.vida -= d; p.inv = 1.15; p.tomb = .26; p.g = null; p.vx = dx * 7.5; p.vy = 7.2; p.chao = false; p.claro = 1; J.congela = .08; treme(.30); vibra(45); Som.toca('dano'); faiscas(p.x, p.y + .7, 10, dx, 0xff3a2a); if (p.vida <= 0) { p.vida = 0; morre(p); } return true; }
function morre(p) { p.luz = p.maldito = 0; p.morto = .001; p.g = null; J.mortes++; J.lento = .5; Som.toca('estouro', .8, .7); Som.musica('gameover'); J.est = 'morreu'; J.tq = 0; }
function acerta(p, g) {
  const d = g.d, x = p.x + p.dir * d.cx, y = p.y + d.cy; for (const b of J.bichos) if (!b.morto && !g.ac.has(b) && b.alvo !== 0 && noRet(b, x, y, d.w, d.h)) { g.ac.add(b); ferirBicho(b, d.dano, p.dir || 1, p, g); }
  for (const c of J.coisas) if (c.quebra && !c.foi && !g.ac.has(c) && Math.abs(c.x - x) < c.w / 2 + d.w / 2 && Math.abs(c.y + c.h / 2 - y) < c.h / 2 + d.h / 2) { g.ac.add(c); c.quebra(c, p); }
}
function ferirBicho(b, dano, dir, p, g) {
  const forte = g && (g.n === 'golpe3' || g.n === 'garrao'); b.vida -= dano * (b.fraco || 1) * (g && g.n === 'lamina' ? 1 : 1 + .5 * S.up.garra) * forcaKx(p); if (p.nivel >= PODE.fome && !p.morto) p.vida = Math.min(p.vmax, p.vida + 1.2); enche(b.chefe ? .035 : .05); b.claro = 1; b.apanhou = .3; J.congela = Math.max(J.congela, forte ? .10 : .05); treme(forte ? .22 : .10); vibra(forte ? 25 : 12); Som.toca(um(['acerto1', 'acerto2', 'acerto3']), forte ? 1 : .8); const mx = mist(p.x, b.x, .72), my = lim(p.y + .7, b.y + .2, b.y + b.h); faiscas(mx, my, forte ? 16 : 9, dir, 0xffa06a); clarao(mx, my, forte ? 2.0 : 1.3, 0xff8a5a, .14); fx({ tx: 'corte', x: mx, y: my, d: .13, e0: forte ? 1.9 : 1.3, e1: forte ? 2.3 : 1.6, r: sorte(-.7, .7), cor: 0xffe0d0, soma: 1 });
  if (!b.pesado) { b.vx = dir * (forte ? 9 : 5); if (b.voa) b.vy = 2; else b.vy = forte ? 6 : 3; b.tonto = forte ? .5 : .26; } if (g && g.n === 'giro' && p.vy < 6) { p.vy = 7.4; p.dois = true; } if (b.vida <= 0) mataBicho(b, dir); else if (b.dor) b.dor(b);
}
function mataBicho(b, dir) { b.morto = .001; b.vdir = dir; if (b.chefe) { fimChefe(b); return; } S.mortos++; pontos(100); enche(.07); solta(b.x, b.y + b.h / 2, 1 + (b.d.vida > 2 ? 1 : 0), 0, 1); Som.toca('estouro', .55, sorte(1, 1.25)); clarao(b.x, b.y + b.h / 2, 2.6, 0xb050ff, .3); lascas(b.x, b.y + b.h / 2, 8, 0x54406a); faiscas(b.x, b.y + b.h / 2, 10, 0, 0xc070ff); solta(b.x, b.y + b.h / 2, b.da || 3, 3); }

// ---- os bichos
const chaoEm = (b, x) => solido(Math.floor(x), Math.floor(b.y - .1)); function cai(b, dt) { b.vy = Math.max(-20, b.vy - 40 * dt); const bat = moveX(b, b.vx * dt); b.y0 = b.y; const r = moveY(b, b.vy * dt, b.chefe); b.chao = r === 'chao'; if (r) b.vy = 0; return bat; }
const perto = (b, dx, dy) => J.p && !J.p.morto && Math.abs(J.p.x - b.x) < dx && Math.abs(J.p.y - b.y) < dy;
const BICHOS = {
  larva: { f: 'larva', hw: .55, h: .62, vida: 2, da: 3, dano: 12, ini(b) { b.v = sorte(.8, 1.1); }, faz(b, dt) { if (b.tonto > 0) { b.vx *= Math.pow(.01, dt); cai(b, dt); return; } b.vx = b.dir * b.v; const bat = cai(b, dt); if (b.chao && (bat || !chaoEm(b, b.x + b.dir * .7))) b.dir *= -1; b.k = (b.te * 9) % 8; } },
  longa: {
    f: 'longa', hw: .72, h: .70, vida: 3, da: 4, dano: 16, ini(b) { b.v = 1.3; b.e = 'anda'; }, faz(b, dt) {
      if (b.tonto > 0 && b.e !== 'bote') { b.vx *= Math.pow(.01, dt); cai(b, dt); b.e = 'anda'; b.esp = .5; return; } b.esp = (b.esp || 0) - dt; if (b.e === 'anda') { b.vx = b.dir * b.v; const bat = cai(b, dt); if (b.chao && (bat || !chaoEm(b, b.x + b.dir * .9))) b.dir *= -1; b.q = 'anda'; b.k = (b.te * 8) % 8; if (b.chao && b.esp <= 0 && perto(b, 5.6, 2.4)) { b.e = 'arma'; b.tq = 0; b.dir = Math.sign(J.p.x - b.x) || 1; Som.toca('raio1', .25, 1.7); } }
      else if (b.e === 'arma') { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'arma'; b.k = Math.min(2, b.tq / .16); b.aviso = b.tq / .55; if (b.tq > .55) { b.e = 'bote'; b.tq = 0; b.vx = b.dir * 9.2; b.vy = 8.4; b.aviso = 0; b.chao = false; poeira(b.x, b.y, 5, b.dir); } }
      else if (b.e === 'bote') { b.tq += dt; const v = b.vx; cai(b, dt); if (!b.chao) b.vx = v; b.q = 'bote'; b.k = b.vy > 0 ? 0 : 1; if (b.chao && b.tq > .1) { b.e = 'cansa'; b.tq = 0; b.vx = 0; poeira(b.x, b.y, 6); } } else { b.tq += dt; b.vx = 0; cai(b, dt); b.q = 'dano'; b.k = 1; if (b.tq > .75) { b.e = 'anda'; b.esp = 1.1; } }
    }
  },
  eco: {
    f: 'eco', hw: .42, h: 1.2, vida: 2, da: 4, dano: 14, voa: 1, ini(b) { b.bx = b.x; b.by = b.y; b.e = 'ronda'; b.esp = 1; }, faz(b, dt) {
      b.esp -= dt; const p = J.p; if (b.tonto > 0) { b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= Math.pow(.02, dt); b.vy *= Math.pow(.02, dt); b.q = 'dano'; b.k = 0; return; } b.q = 'anda'; b.k = (b.te * 7) % 8;
      if (b.e === 'ronda') { const v = perto(b, 7.5, 5) ? 1 : 0, ax = v ? p.x - Math.sign(p.x - b.x) * 2.6 : b.bx + Math.sin(b.te * .8) * 1.4, ay = (v ? p.y + 1.1 : b.by) + Math.sin(b.te * 2.1) * .35; b.vx += lim(ax - b.x, -1, 1) * 9 * dt; b.vy += lim(ay - b.y, -1, 1) * 11 * dt; b.vx *= Math.pow(.12, dt); b.vy *= Math.pow(.10, dt); if (Math.abs(b.vx) > .2 || v) b.dir = v ? Math.sign(p.x - b.x) || 1 : Math.sign(b.vx); if (v && b.esp <= 0 && perto(b, 4.2, 2.6)) { b.e = 'arma'; b.tq = 0; Som.toca('raio2', .22, .7); } }
      else if (b.e === 'arma') { b.tq += dt; b.vx *= Math.pow(.001, dt); b.vy *= Math.pow(.001, dt); b.x -= b.dir * dt * .8; b.q = 'arma'; b.k = 1; b.aviso = b.tq / .55; if (b.tq > .55) { b.e = 'bote'; b.tq = 0; b.aviso = 0; const a = Math.atan2(p.y + .5 - b.y - .5, p.x - b.x); b.vx = Math.cos(a) * 10.5; b.vy = Math.sin(a) * 10.5; b.dir = Math.sign(b.vx) || 1; } }
      else { b.tq += dt; b.q = 'bote'; b.k = Math.min(2, b.tq * 10); if (b.tq > .5) { b.vx *= Math.pow(.004, dt); b.vy *= Math.pow(.004, dt); } if (b.tq > .95) { b.e = 'ronda'; b.esp = sorte(1.2, 2); } } b.x += b.vx * dt; b.y += b.vy * dt;
    }
  }
};
function novoBicho(t, x, y, o) { const d = BICHOS[t], b = Object.assign({ t, d, x, y, y0: y, hw: d.hw, h: d.h, vx: 0, vy: 0, dir: Math.random() < .5 ? -1 : 1, vida: d.vida, da: d.da, voa: d.voa, te: sorte(0, 5), claro: 0, tonto: 0, morto: 0, q: 'anda', k: 0, aviso: 0 }, o); d.ini(b); J.bichos.push(b); return b; }

function atualizaTiros(dt) {
  const p = J.p; for (const s of J.tiros) {
    s.t += dt; if (s.t < 0) continue; if (s.tipo === 'lamina') {
      s.x += s.vx * dt; if (Math.random() < .7) fx({ tx: 'brilho', x: s.x - s.l * .4, y: s.y + sorte(-.1, .1), vx: -s.l * 2, d: .22, e0: .4, e1: .05, cor: 0xa050ff, soma: 1, a: .8 }); if (s.t > .75 || solido(Math.floor(s.x + s.l * .5), Math.floor(s.y))) { s.fim = 1; faiscas(s.x + s.l * .4, s.y, 7, -s.l, 0xb070ff, .7); continue; }
      for (const b of J.bichos) if (!b.morto && b.e !== 'dorme' && Math.abs(b.x - s.x) < b.hw + .5 && s.y > b.y - .2 && s.y < b.y + b.h + .3) { ferirBicho(b, s.dano || 1, s.l, p, { n: 'lamina' }); s.fim = 1; break; } if (!s.fim) for (const c of J.coisas) if (c.quebra && !c.foi && Math.abs(c.x - s.x) < c.w / 2 + .4 && s.y > c.y - .2 && s.y < c.y + c.h + .2) { c.quebra(c, p); s.fim = 1; break; } continue; } if (s.tipo === 'onda') { s.x += s.vx * dt; const x = Math.floor(s.x + s.l * .3); if (solido(x, Math.floor(s.y + .2)) || !solido(x, Math.floor(s.y - .2)) || s.t > 2.4) s.fim = 1; if (Math.random() < .6) lascas(s.x, s.y + .1, 1, 0x5a464a, .5); if (Math.abs(p.x - s.x) < .55 && p.y < s.y + .75) ferirKx(18, Math.sign(s.vx)); continue; }
    s.vy -= s.g * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.r += dt * (s.tipo === 'machado' ? 14 : 6); if (s.t > 5 || s.y < -2) { s.fim = 1; continue; } if (s.tipo === 'bola' && Math.random() < .5) fx({ tx: 'brilho', x: s.x, y: s.y, d: .3, e0: s.raio * 1.6, e1: .05, cor: s.cor, soma: 1, a: .7 }); if (!s.passa && solido(Math.floor(s.x), Math.floor(s.y))) { s.fim = 1; if (s.tipo === 'bola') { faiscas(s.x, s.y, 8, 0, s.cor, .6); clarao(s.x, s.y, s.raio * 4, s.cor, .18); continue; } if (s.tipo === 'cria') { const y = Math.floor(s.y) + 1; if (!solido(Math.floor(s.x), y)) { const b = novoBicho('larva', s.x, y, { vida: 1, da: 2 }); b.v = 1.7; b.dir = Math.sign(p.x - s.x) || 1; } clarao(s.x, s.y + .4, 1.6, 0xa040ff); Som.toca('acerto2', .4, .8); } else { lascas(s.x, s.y + .3, 9); poeira(s.x, s.y + .2, 5); Som.toca('batida', .5, .9); treme(.08); } continue; }
    if (Math.abs(p.x - s.x) < (s.raio || .3) + .25 && Math.abs(p.y + .6 - s.y) < (s.raio || .3) + .55) { if (ferirKx(s.dano || (s.tipo === 'cria' ? 12 : 16), Math.sign(s.vx) || (p.x < s.x ? -1 : 1))) s.fim = 1; }
  } J.tiros = J.tiros.filter(s => !s.fim);
}
// lugares que ferem por um instante: avisam (av), acendem (du) e somem. de: 'kx' = os espinhos dele, que ferem os outros
function atualizaZonas(dt) {
  const p = J.p; for (const z of J.zonas) {
    z.t += dt; if (z.t < z.av) { if (!z.de && Math.random() < dt * 14) fx({ tx: 'brilho', x: z.x + sorte(-.5, .5) * z.w, y: z.y + .1, vy: sorte(.6, 2), d: .4, e0: .18, e1: .02, cor: z.cor || 0xff5030, soma: 1 }); continue; } if (!z.ja) { z.ja = 1; if (z.tipo === 'espinho') { Som.toca('esmagamento', z.de ? .35 : .4, 1.5 + (z.x % 3) * .1); lascas(z.x, z.y + .1, 4, TEMA.lasca, .6); } else Som.toca('raio1', .5, .8); } if (z.t > z.av + z.du + .25) { z.fim = 1; continue; } if (z.t > z.av + z.du) continue;
    if (z.de) { for (const b of J.bichos) if (!b.morto && b.e !== 'dorme' && b.alvo !== 0 && !z.ac.has(b) && Math.abs(b.x - z.x) < b.hw + z.w / 2 && b.y < z.y + z.h && b.y + b.h > z.y) { z.ac.add(b); ferirBicho(b, z.dano, Math.sign(b.x - p.x) || 1, p, { n: 'espinho' }); } for (const c of J.coisas) if (c.quebra && !c.foi && !z.ac.has(c) && Math.abs(c.x - z.x) < c.w / 2 + z.w / 2 && c.y < z.y + z.h && c.y + c.h > z.y) { z.ac.add(c); c.quebra(c, p); } }
    else if (Math.abs(p.x - z.x) < p.hw + z.w * .42 && p.y < z.y + z.h * .9 && p.y + p.h > z.y) ferirKx(z.dano, Math.sign(p.x - z.x) || -p.dir);
  } J.zonas = J.zonas.filter(z => !z.fim);
}
function atualizaBichos(dt) {
  for (const b of J.bichos) {
    b.claro = Math.max(0, b.claro - dt * 7); if (b.chefe) { atualizaChefe(b, dt); if (!b.morto) { if (!b.dor) { b.dor = dorChefe; b.antes = b.vida; } if (b.e !== 'dorme' && b.e !== 'tonta' && b.e !== 'ruge' && !b.etereo && toca(J.p, { x: b.x, y: b.y + .15, hw: b.hw * .82, h: b.h * .78 })) ferirKx(b.e === 'corre' || b.e === 'salta' ? 20 : 12, Math.sign(J.p.x - b.x) || 1); } continue; }
    if (b.morto) { b.morto += dt; b.x += (b.vdir || 0) * dt * 3 * Math.max(0, 1 - b.morto * 4); continue; } if (Math.abs(b.x - J.cam.x) > J.cam.larg * .5 + 9 || Math.abs(b.y - J.cam.y) > J.cam.alt * .5 + 9) continue;
    b.te += dt; b.tonto -= dt; if (b.preso > 0) { b.preso -= dt; b.vx = 0; if (!b.voa) cai(b, dt); if (Math.random() < dt * 8) fx({ tx: 'brilho', x: b.x + sorte(-.5, .5), y: b.y + sorte(0, b.h), d: .5, e0: .2, e1: .02, cor: 0xe0c0ff, soma: 1 }); continue; } b.d.faz(b, dt); if (b.tonto > 0 && (b.d.f === 'larva' || b.d.f === 'longa')) { b.q = 'dano'; b.k = b.tonto > .14 ? 0 : 1; } else if (b.t === 'larva') b.q = 'anda'; if (essencia(Math.floor(b.x), Math.floor(b.y + .2)) && !b.voa) { faiscas(b.x, b.y + .3, 8, 0, 0xff5a20); mataBicho(b, 0); continue; } if (b.y < -3) b.morto = 9; if (J.p.luz > 0 && toca(J.p, b)) { ferirBicho(b, 9, Math.sign(b.x - J.p.x) || 1, J.p); continue; } if (b.tonto <= 0 && b.alvo !== 0 && toca(J.p, b)) ferirKx(b.d.dano, Math.sign(J.p.x - b.x) || 1);
  } J.bichos = J.bichos.filter(b => b.chefe || !b.morto || b.morto < .4);
}

// ---- o que mora na fase
const ganha = n => { S.moedas += n; J.frags += n; pontos(10 * n); Som.toca('gema', .8, 1 + (J.escada = J.t - (J.tesc || 0) < .8 ? Math.min(8, (J.escada || 0) + 1) : 0) * .06, .02); J.tesc = J.t; };
const pontos = n => { J.pts = (J.pts || 0) + n; };
function pegaCristal(o, p) { const n = o.g ? 60 : 24; p.vida = Math.min(p.vmax, p.vida + n); p.maldito = 0; pontos(20); Som.toca('cura', .8, o.g ? .9 : 1.2); clarao(o.x, o.y + .4, o.g ? 4 : 2.4, 0x50e0ff, .35); faiscas(o.x, o.y + .4, o.g ? 24 : 12, 0, 0x90f0ff, .8); fx({ tx: 'aro', x: p.x, y: p.y + .6, preso: p, dx: 0, dy: .6, d: .4, e0: .5, e1: 2.2, cor: 0x60e0ff, soma: 1, a: .7 }); }
// o que sai do ovo sobe, fica boiando e some depois de um tempo. A maldição é a única que persegue
const PODER = { lamina: 'Lâmina de sombra', centelha: 'Centelha dourada', maldicao: 'Maldição!', cristal: '', moedas: '' };
function soltaPoder(o) {
  if (o.dentro === 'moedas') { solta(o.x, o.y + .5, 8, 0, 1); return; }
  J.coisas.push({ t: 'poder', q: o.dentro, x: o.x, y: o.y + .3, by: o.y + 1.2, w: .8, h: .9, tq: 0, vx: 0, vy: 0, faz(c, dt) {
    const p = J.p; c.tq += dt; if (c.q === 'maldicao') { if (c.tq > .7) { const dx = p.x - c.x, dy = p.y + .5 - c.y, d = Math.hypot(dx, dy) || 1; c.vx = mist(c.vx, dx / d * 3.4, dt * 2.2); c.vy = mist(c.vy, dy / d * 3.0, dt * 2.2); c.x += c.vx * dt; c.y += c.vy * dt; } else c.y = mist(c.y, c.by, dt * 5); if (c.tq > 6.5) { c.foi = 1; faiscas(c.x, c.y + .3, 10, 0, 0xb050ff, .6); } } else { c.y = mist(c.y, c.by + Math.sin(c.tq * 2.4) * .10, dt * 5); if (c.tq > 14) c.foi = 1; }
  }, passa(c, p) { if (c.tq < .35) return; c.foi = 1; const n = PODER[c.q]; if (n) diz(n, 1.5);
    if (c.q === 'lamina') { p.lamina = 1; Som.toca('nivel', .8); clarao(c.x, c.y + .3, 3, 0xa050ff, .4); } else if (c.q === 'centelha') { p.luz = 8; p.maldito = 0; p.vida = Math.min(p.vmax, p.vida + 30); Som.toca('nivel'); Som.toca('cura', .8, 1.4); clarao(c.x, c.y + .3, 5, 0xffd060, .6); } else if (c.q === 'cristal') pegaCristal({ g: 1, x: c.x, y: c.y }, p); else if (p.luz <= 0) { p.maldito = 9; Som.toca('chefe', .5, 1.7); vibra(80); treme(.2); clarao(c.x, c.y + .3, 3.4, 0x9030ff, .5); } } });
}
const COISAS = {
  moeda(c, e) { const n = c.n || 1; for (let i = 0; i < n; i++) J.coisas.push({ t: 'moeda', id: e + '-' + i, x: c.x + (i - (n - 1) / 2) * .8, y: c.z + (c.arco ? .7 * Math.sin(Math.PI * (i + .5) / n) : 0), w: .6, h: .6, f: i, passa(o) { o.foi = 1; ganha(1); clarao(o.x, o.y, .9, 0xffc040, .2); faiscas(o.x, o.y, 5, 0, 0xffd070, .5); } }); },
  cristal(c) { J.coisas.push({ t: 'cristal', g: c.g ? 1 : 0, x: c.x, y: c.z, w: c.g ? 1.4 : .9, h: c.g ? 1.2 : .8, passa(o, p) { if (p.vida > p.vmax - 2 && !p.maldito) return; o.foi = 1; pegaCristal(o, p); } }); },
  // ovo de poder: quebra com a garra e solta o que tem dentro
  ovo(c, i) { J.coisas.push({ t: 'ovo', x: c.x, y: c.z, w: .9, h: 1.0, dentro: c.d || 'lamina', claro: 0, quebra(o) { o.foi = 1; Som.toca('acerto3'); Som.toca('batida', .7, 1.3); treme(.14); lascas(o.x, o.y + .5, 14, 0xcdb89a); clarao(o.x, o.y + .5, 2.6, 0xffa040, .3); J.coisas.push({ t: 'casca', x: o.x, y: o.y, w: 0, h: 0 }); soltaPoder(o); } }); },
  memoria(c) { const k = J.fase.n + '-' + c.n; J.coisas.push({ t: 'memoria', x: c.x, y: c.z + .5, w: 1, h: 1, n: c.n, tem: S.mem.includes(k), passa(o) { o.foi = 1; if (!o.tem) { S.mem.push(k); pontos(500); guarda(); } Som.toca('nivel'); clarao(o.x, o.y + .4, 4, 0xffc080, .7); faiscas(o.x, o.y + .4, 24, 0, 0xffd0a0, .8); mostraMemoria(o.n); } }); },
  ponto(c) { J.coisas.push({ t: 'ponto', x: c.x, y: c.z, w: 1.4, h: 1.6, aceso: J.ponto && Math.abs(J.ponto.x - c.x) < .1, passa(o, p) { if (o.aceso) return; J.coisas.forEach(q => { if (q.t === 'ponto') q.aceso = false; }); o.aceso = true; o.quando = J.t; J.ponto = { x: c.x, y: c.z }; S.ponto = { fase: J.fase.n, x: c.x, y: c.z }; p.vida = Math.min(p.vmax, p.vida + 35); guarda(); Som.toca('cura'); clarao(o.x, o.y + .9, 3.6, 0xff5a30, .6); faiscas(o.x, o.y + .8, 18, 0, 0xff7a40, .8); diz('O cristal guarda o caminho', 1.6); } }); },
  laje(c) { const p = { t: 'laje', x: c.x, y: c.z, y0: c.z, by: c.z, w: 1, viva: true, dx: 0, e: 0, tq: 0, tr: 0 }; J.plats.push(p); }, tabua(c, i) { J.plats.push({ t: 'tabua', x: c.x, y: c.z, y0: c.z, w: 2.9, viva: true, dx: 0, f: i % 2 }); }, mola(c) { J.coisas.push({ t: 'mola', x: c.x, y: c.z, w: 1.1, h: .8, k: 0, faz(o, dt) { o.k = Math.max(0, o.k - dt * 3); const p = J.p; if (!p.morto && p.vy < 1 && Math.abs(p.x - o.x) < .85 && p.y < o.y + .75 && p.y > o.y - .2 && J.est === 'joga') { p.vy = c.v || 21; p.chao = false; p.plat = null; p.dois = true; p.pulou = 0; p.coi = 0; p.g = null; p.estica = .25; o.k = 1; Som.toca('escudo', .7, 1.2); Som.toca('gema', .6, .7); clarao(o.x, o.y + .5, 2.6, TEMA.vivo, .3); faiscas(o.x, o.y + .5, 12, 0, TEMA.vivo, .8); } } }); },
  // alguém no caminho: quando ele chega perto, os dois conversam (FASES[n].enc[id])
  encontro(c) { const e = J.fase.enc && J.fase.enc[c.id]; if (!e) return; const k = 'e' + J.fase.n + c.id, ja = S.viu[k]; if (ja && e.some) return; J.coisas.push({ t: 'encontro', id: c.id, fig: e.fig, x: c.x, y: c.z, w: 1, h: 1.6, dir: -1, fig0: e.q || 'parado', a: 1, ja, faz(o, dt) { const p = J.p; o.te = (o.te || 0) + dt; if (o.vai) { o.a = Math.max(0, o.a - dt * 1.4); if (Math.random() < dt * 30) fx({ tx: 'brilho', x: o.x + sorte(-.4, .4), y: o.y + sorte(0, 1.6), vy: sorte(.6, 2), d: .8, e0: .24, e1: .02, cor: e.cor || 0xc0a0ff, soma: 1 }); if (o.a <= 0) o.foi = 1; return; } o.dir = Math.sign(p.x - o.x) || -1; if (e.loja) { const q = o.ja && Math.abs(p.x - o.x) < 2.4 && Math.abs(p.y - o.y) < 1.5 && !p.morto; if (q) { J.pertoLoja = J.t; if (J.est === 'joga' && Mando.pega('cima')) abreLoja(); } else if (J.pertoLoja) J.pertoLoja = 0; } if (!o.ja && J.est === 'joga' && !p.morto && p.chao && Math.abs(p.x - o.x) < (e.perto || 2.6) && Math.abs(p.y - o.y) < 1.5) conversa(o, e, k); } }); },
  lousa(c, i) { J.plats.push({ t: 'lousa', x: c.x, y: c.z, y0: c.z, bx: c.x, by: c.z, ax: c.dx || 0, az: c.dz || 0, v: c.v || 1, w: 2.9, viva: true, dx: 0, f: i }); },
  estaca(c) { J.coisas.push({ t: 'estaca', x: c.x, y: c.z, by: c.z, w: .7, h: 1.6, e: 0, tq: 0, vy: 0, faz(o, dt) { const p = J.p; if (o.e === 0 && Math.abs(p.x - o.x) < 1.6 && p.y < o.y && p.y > o.y - 9) { o.e = 1; o.tq = 0; Som.toca('batida', .35, 1.6); poeira(o.x, o.y - .2, 5); } else if (o.e === 1) { o.tq += dt; if (o.tq > .45) { o.e = 2; o.vy = 0; } } else if (o.e === 2) { o.vy -= 34 * dt; o.y += o.vy * dt; const pt = o.y - 1.5; if (Math.abs(p.x - o.x) < .55 && p.y < o.y && p.y + p.h > pt) ferirKx(20, p.x < o.x ? -1 : 1); for (const b of J.bichos) if (!b.morto && !b.chefe && Math.abs(b.x - o.x) < b.hw + .3 && b.y < o.y && b.y + b.h > pt) mataBicho(b, 0); if (solido(Math.floor(o.x), Math.floor(pt)) || pt < -1) { o.foi = 1; lascas(o.x, pt + .5, 16); poeira(o.x, pt + .1, 9); Som.toca('esmagamento', .5, 1.4); treme(.2); } } } }); },
  rachada(c) { J.coisas.push({ t: 'rachada', x: c.x + .5, y: c.z, w: 1, h: c.h, vida: 3, claro: 0, so: c.so, gx: c.x, quebra(o, p) { if (o.so && !J.venceu) { Som.toca('batida', .5, 1.1); return; } o.vida--; o.claro = 1; J.congela = .05; treme(.2); Som.toca('batida', .9, .8); lascas(o.x, p.y + .7, 10); if (o.vida <= 0) abreParede(o); } }); },
  luz(c) { J.coisas.push({ t: 'luz', x: c.x, y: c.z, w: 0, h: 0, f: 0 }); },
  portao(c) { J.portao = { x: c.x, z: c.z, h: c.h, f: 0, fecha: false, x1: c.x1 }; }, casulo(c) { J.casulo = { x: c.x, y: c.z, e: 0, t: 0 }; }, inicio(c) { J.inicio = { x: c.x, y: c.z }; }, chefe(c) { J.lugarChefe = c; }, saida(c) { J.saida = { x: c.x, y: c.z }; }
};
function abreParede(o, calado) { o.foi = 1; for (let z = o.y; z < o.y + o.h; z++) J.G[z] = J.G[z].slice(0, o.gx) + '.' + J.G[z].slice(o.gx + 1); if (calado) return; for (let z = 0; z < o.h; z++) { lascas(o.x, o.y + z + .5, 12, 0x4a383c, 1.2); poeira(o.x, o.y + z + .3, 6); } Som.toca('esmagamento', .9); treme(.5); }
const abreFenda = calado => { for (const c of J.coisas) if (c.so && !c.foi) abreParede(c, calado); };
function povoa(sabe) { J.bichos = []; J.coisas = []; J.plats = []; J.orbes = []; J.tiros = []; J.zonas = []; J.pertoLoja = 0; J.fx = []; J.chefe = null; J.arena = null; J.portao = J.saida = J.casulo = null; J.fase.d.coisas.forEach((c, i) => { const q = { ...c }; if (BICHOS[c.t]) novoBicho(c.t, c.x, c.z, { dir: -1 }); else if (COISAS[c.t]) COISAS[c.t](q, i); }); J.coisas = J.coisas.filter(c => !(c.t === 'moeda' && sabe && sabe.has(c.id))); }
function atualizaCoisas(dt) {
  const p = J.p; for (const c of J.coisas) { if (c.foi) continue; c.claro = Math.max(0, (c.claro || 0) - dt * 6); if (c.faz) c.faz(c, dt); if (c.passa && !p.morto && J.est === 'joga' && Math.abs(p.x - c.x) < c.w / 2 + p.hw && p.y < c.y + c.h * .7 && p.y + p.h > c.y - c.h * .3) { c.passa(c, p); if (c.t === 'moeda') J.pegas.add(c.id); } } J.coisas = J.coisas.filter(c => !c.foi);
  for (const q of J.plats) {
    q.y0 = q.y; if (q.t === 'tabua') continue; if (q.t === 'lousa') { const x = q.bx + q.ax * Math.sin(J.rel * q.v + q.f), y = q.by + q.az * Math.sin(J.rel * q.v + q.f); q.dx = x - q.x; q.x = x; q.y = y; continue; } q.dx = 0;
    if (q.e === 0 && p.plat === q && p.chao) { q.e = 1; q.tq = 0; Som.toca('batida', .3, 1.7); poeira(q.x, q.y - .3, 3); } else if (q.e === 1) { q.tq += dt; q.tr = q.tq; if (q.tq > .55) { q.e = 2; q.vy = 0; q.viva = false; lascas(q.x, q.y - .2, 5); } } else if (q.e === 2) { q.vy -= 30 * dt; q.y += q.vy * dt; q.tq += dt; if (q.tq > 3.4) { q.e = 3; q.tq = 0; } } else if (q.e === 3) { q.tq += dt; q.y = q.by; q.surge = Math.min(1, q.tq / .5); if (q.tq > .5) { q.e = 0; q.viva = true; q.surge = 0; } }
  }
  // a Essência solta voa para ele: é assim que ele se alimenta
  for (const o of J.orbes) { o.t += dt; if (o.t < 0) { o.x += o.vx * dt; o.y += o.vy * dt; o.vx *= Math.pow(.02, dt); o.vy *= Math.pow(.02, dt); continue; } const dx = p.x - o.x, dy = p.y + .7 - o.y, d = Math.hypot(dx, dy) || 1, v = 5 + o.t * 26; o.vx = mist(o.vx, dx / d * v, lim(dt * 9, 0, 1)); o.vy = mist(o.vy, dy / d * v, lim(dt * 9, 0, 1)); o.x += o.vx * dt; o.y += o.vy * dt; if (d < .5) { o.foi = 1; if (o.ouro) { ganha(1); continue; } if (!p.morto) p.vida = Math.min(p.vmax, p.vida + o.v); S.ess += 1; clarao(p.x, p.y + .7, 1.1, 0xd070ff, .16, .6); Som.toca('gema', .35, .8, .04); } } J.orbes = J.orbes.filter(o => !o.foi);
  const g = J.portao; if (g) { g.f = lim(g.f + (g.fecha ? 4 : -1.2) * dt, 0, 1); } if (!J.chefe && J.lugarChefe && J.est === 'joga' && g && p.x > g.x + 3.2) entraArena();
  if (J.arena && g && g.fecha) p.x = lim(p.x, g.x + 1 + p.hw, J.arena.x1 - p.hw); if (J.saida && J.venceu && p.x > J.saida.x - 1 && p.y > J.saida.y - 1 && J.est === 'joga') { J.est = 'saindo'; J.tq = 0; Som.toca('cura', .8, .7); }
}
// a arena fecha; quem espera lá dentro fala (o texto é do livro), ruge e a luta começa
function entraArena() {
  const c = J.lugarChefe, g = J.portao, f = J.fase; J.arena = { x0: g.x + 1, x1: g.x1 || J.W - 1, y0: c.z, y1: c.z + 11 }; g.fecha = true; Som.toca('esmagamento', .8); treme(.4); const b = novoChefe({ x: c.x, y: c.z, quem: c.quem }); vai(b, 'dorme'); olha(b); J.est = 'cena'; Som.musica(f.musicaChefe || 'chefe'); kxF(J.p.nivel + 1);
  const luta = () => { if (J.chefe !== b) return; J.est = 'cena'; vai(b, 'ruge'); UI.chefe = b.ficha.nome; setTimeout(() => { if (J.chefe === b && J.est === 'cena') J.est = 'joga'; }, 1500); }, k = 'c' + f.n;
  setTimeout(() => { if (J.chefe !== b) return; if (f.antes && !S.viu[k]) { S.viu[k] = 1; J.foco = { x: (J.p.x + b.x) / 2, y: c.z + 2.6 }; Fala.comeca(f.antes, () => { J.foco = null; luta(); }); } else luta(); }, 700);
}
