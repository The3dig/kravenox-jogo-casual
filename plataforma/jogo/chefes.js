'use strict';
// Kravenox Plataforma · os chefes. Cada um é uma ficha em CHEFES com os estados dele; as peças comuns (rugir, correr, pular, golpear, voar) ficam em cima.
const CHEFES = {};
function vai(b, e) { b.e = e; b.tq = 0; b.aviso = 0; b.fraco = 1; b.uk = -1; b.fez = 0; }
function novoChefe(c) { const f = CHEFES[c.quem || 'larvamae'], b = Object.assign({ t: c.quem || 'larvamae', f: c.quem || 'larvamae', chefe: true, pesado: true, x: c.x, y: c.y, y0: c.y, by: c.y, vx: 0, vy: 0, dir: -1, e: 'dorme', tq: 0, te: 0, claro: 0, morto: 0, q: 'parado', k: 0, aviso: 0, fraco: 1, d: BICHOS.larva, fila: [], fase: 1, tonto: 0, ritmo: 1 }, f.ini()); b.max = b.vida; b.ficha = f; J.bichos.push(b); J.chefe = b; return b; }
const olha = b => { b.dir = Math.sign(J.p.x - b.x) || 1; }, entre = (v, a, b) => v >= a && v < b, passou = (b, t, dt) => b.tq >= t && b.tq - dt < t;
// o próximo golpe sai da lista da fase em que ele está; a lista embaralha os combos
function escolhe(b, menu) { if (!b.fila.length) { let m; do m = um(menu); while (menu.length > 1 && m === b.ultimo); b.ultimo = m; b.fila = m.slice(); } vai(b, b.fila.shift()); }
// golpe do corpo dele: uma caixa na frente que fere enquanto dura
function bate(b, dx, dy, w, h, dano) { const p = J.p, x = b.x + b.dir * dx, y = b.y + dy; if (noRet(p, x, y, w, h)) ferirKx(dano, Math.sign(p.x - b.x) || b.dir); }
function zona(o) { J.zonas.push(Object.assign({ t: 0, av: .55, du: .45, dano: 16, w: 1, h: 1.6, tipo: 'espinho' }, o)); }
function brilha(b, cor, dx = 0, dy = 1, e = 3) { clarao(b.x + b.dir * dx, b.y + dy, e, cor, .3); }
// ---- estados que servem para vários
const COMUM = {
  dorme(b, dt) { b.q = 'parado'; b.k = b.te * 6 % 8; if (!b.voa) cai(b, dt); },
  ruge(b, dt) { const f = b.ficha; b.q = f.ruge || 'ergue'; b.k = f.ruge ? b.tq * 10 % 3 : Math.min(2, b.tq * 7); b.vx = 0; if (!b.voa) cai(b, dt); if (passou(b, .3, dt)) { Som.toca('chefe', 1, f.tom || 1); treme(.6); vibra(200); clarao(b.x, b.y + b.h * .7, 7, f.cor || 0x9a50ff, .5); } if (b.tq > .3) J.tremor = Math.max(J.tremor, .12); if (b.tq > 1.35) vai(b, 'parado'); },
  parado(b, dt) { const f = b.ficha; b.q = f.parado || 'parado'; b.k = b.te * 7 % (f.np || 6); if (b.voa) paira(b, dt); else { b.vx = 0; cai(b, dt); } olha(b); if (b.tq > (b.fase === 1 ? f.folga || .8 : (f.folga || .8) * .62)) escolhe(b, f.menu[Math.min(b.fase, f.menu.length) - 1]); },
  tonta(b, dt) { const f = b.ficha; b.q = f.tonta || 'dano'; b.k = b.te * 6 % (f.nt || 1); b.vx *= Math.pow(.02, dt); if (b.voa) { b.y = mist(b.y, J.arena.y0 + .1, 1 - Math.pow(.05, dt)); } else cai(b, dt); b.fraco = 1.5; if (b.tq > (b.dt || (b.fase === 1 ? 2.2 : 1.6))) { b.dt = 0; vai(b, 'parado'); } }
};
function paira(b, dt, x, y) { const A = J.arena, p = J.p, ax = x === undefined ? lim(p.x - b.dir * 5.5, A.x0 + b.hw + .5, A.x1 - b.hw - .5) : x, ay = y === undefined ? A.y0 + (b.alto || 2.6) + Math.sin(b.te * 1.7) * .4 : y; b.x = mist(b.x, ax, 1 - Math.pow(.25, dt)); b.y = mist(b.y, ay, 1 - Math.pow(.08, dt)); }
// corre na direção dele e bate na parede: fica tonto
function investe(b, dt, v, q, n, tonto = 1) { const A = J.arena; b.q = q; b.k = b.te * 14 % n; b.vx = b.dir * v * b.ritmo * Math.min(1, b.tq * 5); const bat = b.voa ? moveX(b, b.vx * dt) : cai(b, dt); if (Math.random() < .5) poeira(b.x - b.dir * b.hw, b.y, 1, b.dir); if (bat || b.x < A.x0 + b.hw + .05 || b.x > A.x1 - b.hw - .05) { b.x = lim(b.x, A.x0 + b.hw + .06, A.x1 - b.hw - .06); if (tonto) { Som.toca('esmagamento'); treme(.6); vibra(90); lascas(b.x + b.dir * b.hw, b.y + 1.4, 18, TEMA.lasca, 1.2); vai(b, 'tonta'); } else vai(b, 'parado'); return true; } }
// pula em cima dele e solta duas ondas no chão
function preparaPulo(b, dt, q, k = 0, alto = 17.5) { b.q = q; b.k = k; b.aviso = b.tq / .55; olha(b); cai(b, dt); if (b.tq > .55 / b.ritmo) { vai(b, 'salta'); b.vy = alto; b.vx = lim((J.p.x - b.x) / (alto / 19), -12, 12); b.chao = false; Som.toca('onda', .7, 1.1); poeira(b.x, b.y, 12); } }
function noPulo(b, dt, q, k1 = 1, k2 = 2, depois = 'pousa', ondas = 1) { const v = b.vx; cai(b, dt); if (!b.chao) b.vx = v; b.q = q; b.k = b.vy > 0 ? k1 : k2; if (b.chao && b.tq > .2) { b.vx = 0; vai(b, depois); Som.toca('esmagamento', 1, .85); treme(.75); vibra(120); poeira(b.x - 1.2, b.y, 10, 1); poeira(b.x + 1.2, b.y, 10, -1); if (ondas) for (const l of [-1, 1]) J.tiros.push({ x: b.x + l * (b.hw * .8), y: b.y, vx: l * 7.4 * b.ritmo, vy: 0, g: 0, t: 0, tipo: 'onda', l }); return true; } }
function pousa(b, dt, q, k = 3) { b.q = q; b.k = k; cai(b, dt); if (b.tq > .5) vai(b, 'parado'); }
// espinhos que andam pelo chão a partir dele
function fileira(b, l, n, passo = 1.25, atraso = .13, o = {}) { for (let i = 0; i < n; i++) { const x = b.x + l * (b.hw + .6 + i * passo), A = J.arena; if (x < A.x0 + .3 || x > A.x1 - .3) break; zona({ x, y: A.y0, w: 1.0, h: 2.0, av: .35 + i * atraso, du: .4, ...o }); } }
function atira(b, o) { J.tiros.push(Object.assign({ x: b.x + b.dir * b.hw, y: b.y + b.h * .6, vx: b.dir * 8, vy: 0, g: 0, t: 0, r: 0, tipo: 'bola', dano: 14, raio: .4, cor: b.ficha.cor || 0x9a50ff }, o)); }
function mira(b, v, dy = .6, dx = 0) { const p = J.p, X = b.x + b.dir * b.hw, Y = b.y + b.h * .6, a = Math.atan2(p.y + dy - Y, p.x + dx - X); return { vx: Math.cos(a) * v, vy: Math.sin(a) * v }; }
function atualizaChefe(b, dt) {
  b.tq += dt; b.te += dt; { const p = J.p; b.noAlto = J.arena && p.y > J.arena.y0 + 1.9 && p.plat ? (b.noAlto || 0) + dt : Math.max(0, (b.noAlto || 0) - dt * 2); } if (b.morto) { b.morto += dt; b.vx = 0; if (b.voa) b.y = Math.max(J.arena.y0, b.y - dt * 2.2); else cai(b, dt); b.q = 'morre'; b.k = Math.min(9, b.morto * 3); return; } b.ritmo = b.fase === 1 ? 1 : b.ficha.pressa || 1.2; const e = b.ficha.est && b.ficha.est[b.e] || COMUM[b.e]; if (e) e(b, dt, J.p, J.arena); else vai(b, 'parado');
}
function chuva(n, tipo = 'pedra') { const A = J.arena; for (let i = 0; i < n; i++) J.tiros.push({ x: sorte(A.x0 + 1, A.x1 - 1), y: A.y1 + sorte(0, 3), vx: 0, vy: -1, g: 20, t: -sorte(0, .5), r: 0, tipo }); if (J.p) J.tiros.push({ x: J.p.x, y: A.y1 + 1, vx: 0, vy: -1, g: 20, t: -.2, r: 0, tipo }); }
function dorChefe(b) {
  // ferido, ele solta Essência: quem ataca se alimenta
  b.sangue = (b.sangue || 0) + (b.antes === undefined ? 0 : b.antes - b.vida); b.antes = b.vida; while (b.sangue >= 5) { b.sangue -= 5; solta(b.x + sorte(-1, 1), b.y + b.h * .6, 1, 5); }
  const cortes = b.ficha.cortes || [.5]; if (b.fase <= cortes.length && b.vida <= b.max * cortes[b.fase - 1]) { b.fase++; b.fila = []; vai(b, 'ruge'); solta(b.x, b.y + b.h * .7, 4, 5); if (b.ficha.virou) b.ficha.virou(b); }
}
function fimChefe(b) { pontos(3000); J.lento = 1.6; J.congela = .22; treme(1); vibra([60, 60, 200]); Som.musica(null); Som.toca('estouro', 1, .6); Som.toca('chefe', .7, .75); J.tiros.length = 0; J.zonas.length = 0; for (const q of J.bichos) if (!q.chefe && !q.morto) mataBicho(q, 1); J.est = 'venceu'; J.tq = 0; }

// ---- fase 1: a Larva-Mãe
CHEFES.larvamae = {
  nome: 'Larva-Mãe', ini: () => ({ hw: 2.1, h: 2.4, vida: 44 }), est: {
    dorme(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'parada'; b.k = (b.te * 5) % 10; },
    ruge(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'ruge'; b.k = b.tq < .3 ? b.tq / .15 : 2 + (b.tq * 12) % 3; b.vx = 0; cai(b, dt); if (b.tq > .3 && b.tq - dt <= .3) { Som.toca('chefe'); treme(.6); vibra(200); } if (b.tq > .3) J.tremor = Math.max(J.tremor, .12); if (b.tq > 1.35) { vai(b, 'parado'); } },
    parado(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'parada'; b.k = (b.te * 9) % 10; b.vx = 0; cai(b, dt); olha(b); if (b.tq > (b.fase === 2 ? .55 : .95)) { if (b.noAlto > 1.6) b.fila = [Math.random() < .55 ? 'salta' : 'cospe']; if (!b.fila.length) b.fila = b.fase === 1 ? um([['corre', 'cospe'], ['salta', 'corre'], ['cospe', 'salta', 'corre']]).slice() : um([['corre', 'corre', 'cospe'], ['salta', 'salta', 'corre'], ['cospe', 'corre', 'salta']]).slice(); const n = b.fila.shift(); vai(b, n === 'cospe' && J.bichos.filter(q => !q.morto && !q.chefe).length > 3 ? 'armaCorre' : n === 'corre' ? 'armaCorre' : n === 'salta' ? 'armaSalta' : 'cospe'); } },
    armaCorre(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'arma'; b.k = Math.min(2, b.tq * 6); olha(b); b.aviso = b.tq / .75; cai(b, dt); if (b.tq > .75 / r2) { vai(b, 'corre'); Som.toca('onda', .8, .8); } },
    corre(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'corre'; b.k = (b.te * 16) % 6; b.vx = b.dir * 11.5 * r2 * Math.min(1, b.tq * 5); const bat = cai(b, dt); if (Math.random() < .5) poeira(b.x - b.dir * 1.6, b.y, 1, b.dir); if (bat || b.x < A.x0 + b.hw + .05 || b.x > A.x1 - b.hw - .05) { b.x = lim(b.x, A.x0 + b.hw + .06, A.x1 - b.hw - .06); vai(b, 'tonta'); Som.toca('esmagamento'); treme(.6); vibra(90); lascas(b.x + b.dir * 2, b.y + 1.4, 18, 0x4a383c, 1.2); if (b.fase === 2) chuva(5); } },
    tonta(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'tonta'; b.k = (b.te * 7) % 6; b.vx = -b.dir * Math.max(0, 3 - b.tq * 8); cai(b, dt); b.fraco = 1.5; if (b.tq > (b.fase === 2 ? 1.7 : 2.3)) vai(b, 'parado'); },
    cospe(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'cospe'; b.vx = 0; cai(b, dt); olha(b); const n = b.fase === 2 ? 4 : 3, k = Math.floor((b.tq - .45) / .24); b.k = b.tq < .45 ? Math.min(1, b.tq * 4) : 2 + (Math.floor(b.tq * 8) % 2); b.aviso = b.tq < .45 ? b.tq / .45 : 0; if (k >= 0 && k < n && k !== b.uk) { b.uk = k; const dx = p.x - b.x + sorte(-2, 2), tv = .95; J.tiros.push({ x: b.x + b.dir * 2.1, y: b.y + 1.9, vx: dx / tv - b.dir * 2.1, vy: 9.5 + lim(p.y - J.arena.y0, 0, 6) / tv, g: 22, t: 0, r: 0, tipo: 'cria' }); Som.toca('corte3', .5, .55); } if (b.tq > .55 + n * .24 + .4) { b.uk = -1; vai(b, 'parado'); } },
    armaSalta(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'salta'; b.k = 0; b.aviso = b.tq / .6; olha(b); cai(b, dt); if (b.tq > .6 / r2) { vai(b, 'salta'); b.vy = 17.5; b.vx = lim((p.x - b.x) / .92, -11, 11); b.chao = false; Som.toca('onda', .7, 1.1); poeira(b.x, b.y, 12); } },
    salta(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; const v = b.vx; cai(b, dt); if (!b.chao) b.vx = v; b.q = 'salta'; b.k = b.vy > 0 ? 1 : 2; if (b.chao && b.tq > .2) { b.vx = 0; vai(b, 'cai'); Som.toca('esmagamento', 1, .85); treme(.75); vibra(120); poeira(b.x - 1.5, b.y, 10, 1); poeira(b.x + 1.5, b.y, 10, -1); for (const l of [-1, 1]) J.tiros.push({ x: b.x + l * 1.8, y: b.y, vx: l * 7.4 * r2, vy: 0, g: 0, t: 0, tipo: 'onda', l }); if (b.fase === 2) chuva(4); } },
    cai(b, dt, p, A) { const r2 = b.fase === 2 ? 1.22 : 1; b.q = 'salta'; b.k = 3; cai(b, dt); if (b.tq > .55) vai(b, 'parado'); }
  }
};
// ---- fase 2: a Sentinela sem Rosto
CHEFES.semrosto = {
  nome: 'Sentinela sem Rosto', ini: () => ({ hw: .8, h: 2.7, vida: 42 }), cor: 0x9a50ff, ruge: 'ergue', tonta: 'crava', folga: .7, pressa: 1.25, tom: .8,
  menu: [[['anda', 'anda'], ['armaPulo', 'anda'], ['crava'], ['anda', 'crava']], [['anda', 'anda', 'armaPulo'], ['crava', 'anda'], ['armaPulo', 'crava'], ['estocada', 'anda']]],
  est: {
    tonta(b, dt) { b.q = 'crava'; b.k = 2; b.vx = 0; cai(b, dt); b.fraco = 1.5; if (b.tq > (b.fase === 1 ? 1.7 : 1.25)) vai(b, 'parado'); },
    anda(b, dt, p) { olha(b); b.q = 'anda'; b.k = b.te * 9 % 8; b.vx = b.dir * 3.6 * b.ritmo; cai(b, dt); if (Math.abs(p.x - b.x) < 3.1 || b.tq > 2.2) vai(b, 'arma'); },
    arma(b, dt) { b.q = 'arma'; b.k = Math.min(2, b.tq * 7); b.vx = 0; cai(b, dt); if (b.tq < .3) olha(b); b.aviso = b.tq / .64; if (b.tq > .64 / b.ritmo) { vai(b, 'corta'); Som.toca('corte3', 1, .7); } },
    corta(b, dt) { b.q = 'golpe'; b.k = Math.min(3, b.tq * 16); b.vx = b.tq < .14 ? b.dir * 4.5 : 0; cai(b, dt); if (!b.fez) { b.fez = 1; fx({ tx: 'rasgo', x: b.x + b.dir * 1.9, y: b.y + 1.3, preso: b, dx: b.dir * 1.9, dy: 1.3, d: .22, e0: 3.6, e1: 4.6, r: -.1 * b.dir, vira: b.dir, cor: 0xb070ff, soma: .9, a: .95 }); } if (entre(b.tq, .04, .2)) bate(b, 1.6, 1.1, 2.4, 2.0, 15); if (b.tq > .62) { if (b.fase === 2 && !b.dobrou) { b.dobrou = 1; vai(b, 'arma'); } else { b.dobrou = 0; vai(b, 'parado'); } } },
    armaPulo(b, dt) { preparaPulo(b, dt, 'salta', 0, 18); }, salta(b, dt) { noPulo(b, dt, 'salta', 1, 2); }, pousa(b, dt) { pousa(b, dt, 'salta', 3); },
    // crava a espada: espinhos roxos correm pelo chão; a espada fica presa um instante
    crava(b, dt) { b.vx = 0; cai(b, dt); if (b.tq < .6) { b.q = 'ergue'; b.k = Math.min(2, b.tq * 6); olha(b); b.aviso = b.tq / .6; } else { b.q = 'crava'; b.k = Math.min(2, (b.tq - .6) * 14); if (passou(b, .7, dt)) { b.aviso = 0; Som.toca('esmagamento', 1, .9); treme(.6); poeira(b.x + b.dir, b.y, 12); for (const l of [-1, 1]) fileira(b, l, b.fase === 1 ? 6 : 9, 1.25, .13, { cor: 0xa050ff, h: 1.7, du: .28, dano: 11 }); } if (b.tq > 1.0) vai(b, 'tonta'); } },
    estocada(b, dt, p, A) { if (b.tq < .55) { b.q = 'arma'; b.k = Math.min(2, b.tq * 6); b.vx = 0; olha(b); cai(b, dt); b.aviso = b.tq / .55; return; } b.aviso = 0; b.q = 'golpe'; b.k = 1; b.vx = b.dir * 15; const bat = cai(b, dt); bate(b, 1.4, 1.1, 2.4, 1.6, 20); if (Math.random() < .6) fx({ tx: 'brilho', x: b.x - b.dir * .6, y: b.y + sorte(.4, 2.2), d: .3, e0: .9, e1: .1, cor: 0x8a40ff, soma: 1, a: .7 }); if (bat || b.x < A.x0 + 1.1 || b.x > A.x1 - 1.1 || b.tq > 1.25) { b.x = lim(b.x, A.x0 + b.hw + .06, A.x1 - b.hw - .06); treme(.4); Som.toca('batida', 1, .7); vai(b, 'parado'); } }
  }
};
// ---- fase 3: o Guardião Branco e a lança
CHEFES.guardiao = {
  nome: 'Guardião Branco', ini: () => ({ hw: .62, h: 2.2, vida: 66 }), cor: 0xfff0c0, ruge: 'conjura', tonta: 'tonta', nt: 4, folga: .65, pressa: 1.2, tom: 1.3,
  menu: [[['anda', 'anda'], ['investe'], ['lancas'], ['anda', 'gira']], [['some', 'anda', 'some'], ['investe', 'investe'], ['cortina', 'anda'], ['gira', 'lancas'], ['some', 'lancas']]],
  est: {
    anda(b, dt, p) { olha(b); b.q = 'anda'; b.k = b.te * 9 % 8; b.vx = b.dir * 4.2 * b.ritmo; cai(b, dt); if (Math.abs(p.x - b.x) < 3.2 || b.tq > 1.8) vai(b, 'arma'); },
    arma(b, dt) { b.q = 'arma'; b.k = Math.min(2, b.tq * 6); b.vx = 0; cai(b, dt); if (b.tq < .3) olha(b); b.aviso = b.tq / .6; if (b.tq > .6 / b.ritmo) { vai(b, 'estoca'); Som.toca('corte3', 1, 1.1); } },
    estoca(b, dt) { b.q = 'estoca'; b.k = Math.min(3, b.tq * 16); b.vx = b.tq < .16 ? b.dir * 9 : 0; cai(b, dt); if (!b.fez) { b.fez = 1; fx({ tx: 'corte', x: b.x, y: b.y, preso: b, dx: b.dir * 1.9, dy: 1.15, d: .2, e0: 2.6, e1: 3.2, r: 0, cor: 0xfff0c0, soma: 1 }); } if (entre(b.tq, .03, .22)) bate(b, 1.8, 1.1, 2.9, .9, 15); if (b.tq > .6) vai(b, 'parado'); },
    // atravessa a arena com a lança na frente: pule por cima ou suba num galho
    investe(b, dt, p, A) { if (b.tq < .7) { b.q = 'arma'; b.k = Math.min(2, b.tq * 5); b.vx = 0; olha(b); cai(b, dt); b.aviso = b.tq / .7; return; } b.aviso = 0; b.q = 'estoca'; b.k = 2; b.vx = b.dir * 14.5 * b.ritmo; const bat = cai(b, dt); bate(b, 1.3, 1.0, 2.2, 1.1, 16); if (Math.random() < .7) fx({ tx: 'brilho', x: b.x - b.dir * .7, y: b.y + sorte(.3, 1.8), d: .3, e0: .8, e1: .1, cor: 0xffe8a0, soma: 1, a: .7 }); if (bat || b.x < A.x0 + 1 || b.x > A.x1 - 1) { b.x = lim(b.x, A.x0 + b.hw + .06, A.x1 - b.hw - .06); treme(.5); Som.toca('esmagamento', .7, 1.1); lascas(b.x + b.dir, b.y + 1, 12, TEMA.lasca); b.dt = 1.5; vai(b, 'tonta'); } },
    gira(b, dt, p) { if (b.tq < .55) { b.q = 'arma'; b.k = 1; olha(b); b.vx = 0; cai(b, dt); b.aviso = b.tq / .55; return; } b.aviso = 0; b.q = 'gira'; b.k = b.te * 16 % 4; if (b.tq < 1.9) { b.vx = Math.sign(p.x - b.x) * 3.4 * b.ritmo; bate(b, 0, 1.1, 3.4, 1.5, 13); if (passou(b, .56, dt) || passou(b, 1.0, dt) || passou(b, 1.45, dt)) Som.toca('corte2', .8, .8); } else { b.dt = 1.3; vai(b, 'tonta'); } cai(b, dt); },
    // três lanças de luz caem onde ele está: ande sem parar
    lancas(b, dt, p, A) { b.q = 'conjura'; b.k = Math.min(3, b.tq * 6); b.vx = 0; cai(b, dt); olha(b); const n = b.fase === 1 ? 3 : 5, k = Math.floor((b.tq - .4) / .42); if (k >= 0 && k < n && k !== b.uk) { b.uk = k; zona({ x: lim(p.x + p.vx * .28, A.x0 + .8, A.x1 - .8), y: A.y0, w: 1.2, h: 10, av: .62, du: .2, dano: 15, tipo: 'luz', cor: 0xffe8a0 }); Som.toca('escudo', .4, 1.6); } if (b.tq > .5 + n * .42 + .4) vai(b, 'parado'); },
    // uma cortina de luz com duas aberturas
    cortina(b, dt, p, A) { b.q = 'conjura'; b.k = Math.min(3, b.tq * 5); b.vx = 0; cai(b, dt); if (passou(b, .4, dt)) { const L = A.x1 - A.x0, f1 = sorte(A.x0 + 2, A.x0 + L * .45), f2 = sorte(A.x0 + L * .55, A.x1 - 2); for (let x = A.x0 + .7; x < A.x1; x += 1.3) if (Math.abs(x - f1) > 1.5 && Math.abs(x - f2) > 1.5) zona({ x, y: A.y0, w: 1.1, h: 10, av: 1.15, du: .25, dano: 15, tipo: 'luz', cor: 0xffe8a0 }); for (const f of [f1, f2]) fx({ tx: 'brilho', x: f, y: A.y0 + .3, d: 1.1, e0: 2.4, e1: 1.2, cor: 0x80ffc0, soma: 1, a: .7 }); Som.toca('raio2', .7, .7); } if (b.tq > 2.1) vai(b, 'parado'); },
    // some em luz e volta atrás dele
    some(b, dt, p, A) { b.etereo = b.tq < .55; b.q = 'conjura'; b.k = 2; b.vx = 0; cai(b, dt); if (!b.fez) { b.fez = 1; clarao(b.x, b.y + 1.1, 4, 0xffe8a0, .3); faiscas(b.x, b.y + 1, 16, 0, 0xffe8a0); Som.toca('escudo', .7, 1.4); } b.some = lim(b.tq < .3 ? b.tq / .3 : (.6 - b.tq) / .25, 0, 1); if (passou(b, .32, dt)) { const l = p.x > (A.x0 + A.x1) / 2 ? -1 : 1; b.x = lim(p.x + l * 3.4, A.x0 + 1, A.x1 - 1); olha(b); clarao(b.x, b.y + 1.1, 4, 0xffe8a0, .3); } if (b.tq > .62) { b.some = 0; b.etereo = false; vai(b, 'arma'); } }
  }
};
// ---- fase 4: a Raiz Negra. Mergulha na pedra, brota debaixo dele, chicoteia; o alto das colunas é seguro por um instante
const embaixo = (b, v) => { b.fundo = lim(v, 0, 1); b.alvo = b.fundo > .6 ? 0 : undefined; b.etereo = b.fundo > .3; };
CHEFES.raiznegra = {
  nome: 'Raiz Negra', ini: () => ({ hw: 1.0, h: 3.9, vida: 74 }), cor: 0xa050ff, ruge: 'ruge', tonta: 'tonta', nt: 4, np: 8, folga: .7, pressa: 1.2, tom: .6,
  menu: [[['chicote'], ['afunda'], ['corredor'], ['chicote', 'afunda'], ['teto']], [['afunda', 'afunda'], ['corredor', 'chicote'], ['teto', 'afunda'], ['cerca'], ['chicote', 'corredor']]], virou(b) { chuva(5); },
  est: {
    chicote(b, dt, p) { b.vx = 0; cai(b, dt); if (b.tq < .62) { b.q = 'arma'; b.k = Math.min(2, b.tq * 5); if (b.tq < .35) olha(b); b.aviso = b.tq / .62; return; } b.aviso = 0; const t = b.tq - .62; b.q = 'golpe'; b.k = Math.min(2, t * 14); if (!b.fez) { b.fez = 1; Som.toca('corte3', 1, .5); treme(.35); fx({ tx: 'rasgo', x: b.x, y: b.y, preso: b, dx: b.dir * 2.6, dy: 1.4, d: .24, e0: 4.2, e1: 5.2, vira: b.dir, cor: 0xb060ff, soma: .9 }); fileira(b, b.dir, b.fase === 1 ? 3 : 5, 1.3, .1, { w: 1.1 }); } if (t < .24) bate(b, 2.2, 1.2, 3.8, 2.2, 18); if (t > .8) vai(b, 'parado'); },
    // some no chão, persegue por baixo e brota onde ele está
    afunda(b, dt, p, A) { const t = b.tq, seg = b.fase === 1 ? 1.5 : 1.15; b.q = 'parado'; b.k = b.te * 9 % 8; if (t < .5) { embaixo(b, t / .5); treme(.12); if (Math.random() < .5) poeira(b.x + sorte(-1, 1), b.y, 2); return; } if (t < .5 + seg) { embaixo(b, 1); b.x = mist(b.x, lim(p.x + p.vx * .15, A.x0 + 1.2, A.x1 - 1.2), 1 - Math.pow(.02, dt)); J.tremor = Math.max(J.tremor, .08); if (Math.random() < .4) { poeira(b.x + sorte(-.8, .8), b.y, 1); lascas(b.x + sorte(-.6, .6), b.y + .1, 1, TEMA.lasca, .5); } return; } const u = t - .5 - seg; if (!b.fez) { b.fez = 1; zona({ x: b.x, y: A.y0, w: 1.9, h: 4.2, av: .5, du: .3, dano: 20 }); Som.toca('onda', .8, .6); } if (u < .5) return; embaixo(b, 1 - (u - .5) * 6); b.q = 'golpe'; b.k = 2; if (u - .5 < dt * 1.5) { treme(.7); Som.toca('esmagamento', 1, .7); lascas(b.x, b.y + .3, 20, TEMA.lasca, 1.3); poeira(b.x, b.y, 16); olha(b); } if (u > .75) { embaixo(b, 0); b.dt = b.fase === 1 ? 1.9 : 1.4; vai(b, 'tonta'); } },
    // espinhos que saem dela para os dois lados
    corredor(b, dt) { b.vx = 0; cai(b, dt); b.q = b.tq < .5 ? 'arma' : 'golpe'; b.k = Math.min(2, b.tq * 5); b.aviso = b.tq < .5 ? b.tq / .5 : 0; if (passou(b, .5, dt)) { for (const l of [-1, 1]) fileira(b, l, 14, 1.2, .1); Som.toca('esmagamento', 1, .8); treme(.5); } if (b.fase > 1 && passou(b, 1.5, dt)) for (const l of [-1, 1]) fileira(b, l, 14, 1.2, .1); if (b.tq > (b.fase > 1 ? 2.3 : 1.4)) vai(b, 'parado'); },
    teto(b, dt) { b.vx = 0; cai(b, dt); b.q = 'ruge'; b.k = b.tq * 8 % 3; if (passou(b, .4, dt)) { chuva(b.fase === 1 ? 6 : 10); Som.toca('chefe', .7, .8); treme(.6); } if (b.tq > 1.3) vai(b, 'parado'); },
    // o chão inteiro vira espinho: é hora de subir
    cerca(b, dt, p, A) { b.vx = 0; cai(b, dt); b.q = 'ruge'; b.k = b.tq * 8 % 3; if (passou(b, .2, dt)) { diz('Suba!', 1.1); for (let x = A.x0 + .6; x < A.x1; x += 1.1) zona({ x, y: A.y0, w: 1.1, h: 1.9, av: 1.35, du: .7, dano: 18 }); Som.toca('chefe', .8, .5); treme(.5); } if (b.tq > 2.4) { b.dt = 1.6; vai(b, 'tonta'); } }
  }
};
// ---- fase 5: a Coisa que Dormia. Pedra, sombra e raízes; apaga a luz da câmara e só o brilho dela aparece
CHEFES.coisa = {
  nome: 'A Coisa que Dormia', ini: () => ({ hw: 1.25, h: 3.1, vida: 92 }), cor: 0x60b0ff, ruge: 'ruge', tonta: 'tonta', nt: 4, folga: .75, pressa: 1.2, tom: .55, cortes: [.6, .3],
  menu: [[['anda'], ['armaPulo'], ['colunas'], ['anda', 'corre']], [['anda', 'armaPulo'], ['colunas', 'corre'], ['bracos'], ['corre', 'anda']], [['bracos', 'corre'], ['colunas', 'armaPulo'], ['apaga', 'anda', 'corre'], ['armaPulo', 'armaPulo']]],
  est: {
    anda(b, dt, p) { olha(b); b.q = 'anda'; b.k = b.te * 9 % 8; b.vx = b.dir * 3.6 * b.ritmo; cai(b, dt); if (Math.abs(p.x - b.x) < 3.4 || b.tq > 2) vai(b, 'arma'); },
    arma(b, dt) { b.q = 'arma'; b.k = Math.min(2, b.tq * 5); b.vx = 0; cai(b, dt); if (b.tq < .35) olha(b); b.aviso = b.tq / .66; if (b.tq > .66 / b.ritmo) vai(b, 'golpe'); },
    golpe(b, dt) { b.q = 'golpe'; b.k = Math.min(2, b.tq * 13); b.vx = b.tq < .14 ? b.dir * 8 : 0; cai(b, dt); if (!b.fez) { b.fez = 1; Som.toca('corte3', 1, .55); treme(.3); fx({ tx: 'rasgo', x: b.x, y: b.y, preso: b, dx: b.dir * 1.9, dy: 1.5, d: .22, e0: 3.6, e1: 4.4, vira: b.dir, cor: 0x70c0ff, soma: .9 }); } if (b.tq < .24) bate(b, 2.0, 1.4, 3.2, 2.7, 19); if (b.tq > .75) vai(b, 'parado'); },
    corre(b, dt) { if (b.tq < .55) { b.q = 'arma'; b.k = 1; olha(b); b.vx = 0; cai(b, dt); b.aviso = b.tq / .55; return; } b.aviso = 0; investe(b, dt, 12.5, 'corre', 6); },
    armaPulo(b, dt) { preparaPulo(b, dt, 'salta', 0, 18.5); }, salta(b, dt) { noPulo(b, dt, 'salta'); }, pousa(b, dt) { pousa(b, dt, 'salta', 3); },
    // colunas de luz que marcham de um lado para o outro
    colunas(b, dt, p, A) { b.q = 'ruge'; b.k = b.tq * 7 % 4; b.vx = 0; cai(b, dt); if (!b.fez && b.tq > .3) { b.fez = 1; const l = p.x > b.x ? 1 : -1, n = Math.ceil((A.x1 - A.x0) / 2.1); for (let i = 0; i < n; i++) zona({ x: l > 0 ? A.x0 + 1 + i * 2.1 : A.x1 - 1 - i * 2.1, y: A.y0, w: 1.3, h: 11, av: .7 + i * .16, du: .2, dano: 15, tipo: 'luz', cor: 0x60c0ff }); Som.toca('raio2', .8, .5); } if (b.tq > 2.2) vai(b, 'parado'); },
    // abre os braços e varre a câmara: duas ondas de cada lado, só pulando
    bracos(b, dt) { b.q = b.tq < .7 ? 'arma' : 'ruge'; b.k = Math.min(3, b.tq * 4); b.vx = 0; cai(b, dt); b.aviso = b.tq < .7 ? b.tq / .7 : 0; for (const t of [.7, 1.35, 2.0].slice(0, b.fase)) if (passou(b, t, dt)) { for (const l of [-1, 1]) J.tiros.push({ x: b.x + l, y: b.y, vx: l * 8.2, vy: 0, g: 0, t: 0, tipo: 'onda', l }); treme(.5); Som.toca('onda', 1, .7); clarao(b.x, b.y + 1.6, 6, 0x60b0ff, .3); } if (b.tq > .9 + b.fase * .6) { b.dt = 1.3; vai(b, 'tonta'); } },
    apaga(b, dt) { b.q = 'ruge'; b.k = b.tq * 7 % 4; b.vx = 0; cai(b, dt); if (passou(b, .4, dt)) { J.breu = 9; Som.toca('chefe', .8, .4); treme(.5); } if (b.tq > 1.2) vai(b, 'parado'); }
  }
};
