'use strict';
// Kravenox Plataforma · o caminho do jogo: abertura, fase, morte, evolução, fim da fase, loja e o laço
function nasce(p) { J.p = novoKx(p.x, p.y); J.vv = 1; J.cam.ay = undefined; J.cam.ox = 1; J.foco = null; camera(.016, true); }
function abertura() {
  J.est = 'cena'; J.escondido = true; nasce(J.inicio); J.p.dir = 1; J.casulo.e = 0; poeTela(); J.foco = { x: Math.max(J.cam.larg / 2, J.casulo.x + 2), y: J.casulo.y + J.cam.alt * .13 }; camera(.016, true);
  const racha = f => { Som.toca('batida', .8, .7); Som.toca('raio2', .4, .6); treme(f); clarao(J.casulo.x, J.casulo.y + 1.7, 5 * f + 2, 0xff3a18, .5); faiscas(J.casulo.x, J.casulo.y + 1.8, 14, 0, 0xff5a2a); };
  Fala.comeca(J.fase.abre, () => { J.foco = null; J.escondido = false; J.casulo.e = 1; J.levanta = 0; J.p.an = 'parado'; J.est = 'joga'; S.viu.abre = 1; guarda(); dicas(); }, i => {
    if (i === 1) { racha(.35); setTimeout(() => { if (Fala.i === 1) racha(.5); }, 1100); } if (i === 2) { J.casulo.e = 1; J.escondido = false; J.p.x = J.casulo.x + 1.7; anim(J.p, 'desperta'); J.p.kq = 0; J.flash = .8; Som.toca('estouro', 1, .7); Som.toca('esmagamento', .8); treme(.9); vibra(120); lascas(J.casulo.x, J.casulo.y + 1.8, 34, 0x1a1220, 1.4); faiscas(J.casulo.x, J.casulo.y + 1.8, 30, 0, 0xff4a20, 1.3); poeira(J.casulo.x + 1, J.casulo.y, 14); } if (i === 4) J.levanta = J.t; if (i === 5) { J.p.an = 'parado'; J.levanta = 0; J.foco = { x: 15.5, y: J.casulo.y + J.cam.alt * .13 }; }
  });
}
function dicas() { if (S.viu.dicas) return; if (Mando.toque) J.dica = .001; else diz('← →  andar     Z  pular (2x no ar)     X  garras', 7); }
// comeca('tudo') = jogo novo; comeca('fase') = a fase de novo, com o que já ganhou; comeca() = do último cristal
async function comeca(zero) {
  if (J.abrindo) return; J.abrindo = true; Som.liga(); if (zero) { S.ponto = null; S.pegas = []; J.pegas = new Set(); if (zero === 'tudo') { S.viu = {}; S.moedas = 0; S.forma = 0; S.mem = []; S.up = { vigor: 0, garra: 0, casca: 0, passo: 0, lamina: 0 }; } guarda(); }
  J.G = J.G0.slice(); J.pegas = new Set(S.pegas); J.ev = null; J.branco = 0; J.foco = null; J.zoom = 1; J.frags = 0; J.pts = 0; J.quedas = J.mortes = 0; J.tempo = 0; J.ponto = S.ponto && S.ponto.fase === J.fase.n ? { x: S.ponto.x, y: S.ponto.y, venceu: S.ponto.venceu } : null; J.portao = null; J.arena = null; UI.chefe = ''; povoa(J.pegas); prepara();
  { const q = J.ponto || J.inicio; await espera(q.x, q.y); } J.abrindo = false; Som.musica(J.fase.musica); if (!J.ponto && !S.viu.abre) abertura(); else { J.casulo.e = 1; J.escondido = false; J.est = 'joga'; poeTela(); nasce(J.ponto || J.inicio); J.pano = 1; diz(J.fase.nome, 2.2); }
}
function prepara() { J.venceu = !!(J.ponto && J.ponto.venceu); if (J.venceu) { J.lugarChefe = null; abreFenda(true); } }      // quem já derrubou o chefe não luta de novo
function renasce() { const v = J.p.vmax; J.G = J.G.slice(); const pg = J.pegas; povoa(pg); prepara(); J.segura = performance.now(); if (J.portao) { J.portao.fecha = false; J.portao.f = 0; } UI.chefe = ''; Som.musica(J.fase.musica, true); nasce(J.ponto || J.inicio); J.p.vida = v; J.p.inv = 1.2; J.est = 'joga'; J.pano = 1; if (J.G0) for (const c of J.coisas) if (c.t === 'rachada' && !solido(Math.floor(c.x), c.y)) c.foi = 1; }
function menu() { J.est = 'menu'; J.t = 0; J.pano = 1; J.certo = 0; J.dica = 0; UI.avisos = UI.forma = null; Mando.zera(); poeTela(); Som.musica('title'); }
function pausa(v) { if (v && J.est === 'joga') { J.est = 'pausa'; Mando.zera(); guarda(); } else if (!v && J.est === 'pausa') J.est = 'joga'; }
function mostraMemoria(n) { J.est = 'lendo'; J.memo = n; J.leu = performance.now(); Mando.zera(); }
function fimDaFase() {
  J.est = 'fim'; const n = J.fase.n, k = S.tempos[n]; if (!k || J.tempo < k) S.tempos[n] = J.tempo; pontos(Math.max(0, 6000 - Math.floor(J.tempo) * 10)); const novo = J.pts > S.recorde; if (novo) S.recorde = J.pts; S.ponto = null; S.pegas = []; J.pegas = new Set(); guarda();
  J.res = { tempo: `${Math.floor(J.tempo / 60)}:${String(Math.floor(J.tempo % 60)).padStart(2, '0')}`, moedas: J.frags, mem: `${contaMem()} de 3`, mortes: J.mortes, pontos: J.pts, novo }; Mando.zera(); Som.toca('nivel');
}
function abreLoja() { J.volta = J.est; J.est = 'loja'; J.dizLoja = VENDEDORA.chega; Mando.zera(); poeTela(); Som.musica('title'); }
function compra(id) { const q = LOJA.find(l => l.id === id), nv = S.up[id], pr = q.preco[nv]; if (pr === undefined) return; if (S.moedas < pr) { J.dizLoja = VENDEDORA.pobre; Som.toca('batida', .5); UI.suja = true; return; } S.moedas -= pr; S.up[id]++; J.dizLoja = um(VENDEDORA.compra); guarda(); Som.toca('nivel', .8); UI.suja = true; }
function mexe(id, u) { if (id === 'vm') S.vm = Som.vol.m = u; else if (id === 've') S.ve = Som.vol.e = u; else { S.br = .8 + .9 * u; tela.luz(S.br); } Som.ajusta(); UI.suja = true; J.mexeu = 1; }
// tudo o que se toca nos menus passa por aqui
function aoTocar(id) {
  if (id !== 'fala') Som.toca('gema', .5); if (J.mexeu) { J.mexeu = 0; guarda(); } if (id.startsWith('compra:')) return compra(id.slice(7));
  ({ comeca: () => comeca('fase'), continua: () => comeca(), novo: () => { if (J.certo > performance.now()) comeca('tudo'); else { J.certo = performance.now() + 3500; UI.suja = true; setTimeout(() => { UI.suja = true; }, 3600); } }, loja: abreLoja, saiLoja: () => { if (J.volta === 'fim') { J.est = 'fim'; poeTela(); Som.musica(J.fase.musica); } else menu(); }, pausa: () => pausa(true), volta: () => pausa(false), refaz: () => renasce(), sai: menu, denovo: () => comeca('fase'), mudo: () => { S.mudo = Som.mudo = !S.mudo; Som.ajusta(); guarda(); }, fala: toqueCena, pular: () => { if (J.est === 'cena' && Fala.l.length) { Fala.i = 99; Fala.fim(); } } }[id] || (() => { }))();
}
function toqueCena() { if (J.est === 'cena') Fala.toque(); else if (J.est === 'lendo' && performance.now() - J.leu > 450) { J.est = 'joga'; Mando.zera(); } }      // o dedo ainda estava na tela quando a memória abriu
function passo(dt) {
  J.t += dt; const p = J.p; if (J.segura) { if (perto_de(p.x, p.y).every(q => !q || q.ok) || performance.now() - J.segura > 4000) J.segura = 0; else { J.pano = 1; return; } } if (J.est === 'pausa' || J.est === 'lendo' || J.est === 'fim' || J.est === 'loja' || J.est === 'menu') return; J.tq = (J.tq || 0) + dt; if (J.congela > 0) { J.congela -= dt; return; } if (J.lento > 0) { J.lento -= dt; dt *= .35; } if (J.est === 'joga') J.tempo += dt; J.rel += dt;
  if (J.levanta) p.kq = lim((J.t - J.levanta) * 3.2, 0, 8); if (J.est === 'evolui') evolui(p, dt); else if (J.est === 'saindo') saindo(p, dt); else atualizaKx(p, dt); atualizaBichos(dt); atualizaTiros(dt); atualizaCoisas(dt);
  if (J.est === 'queimou') { J.pano = lim(J.tq * 4, 0, 1); if (J.tq > .34) { p.x = p.seg.x; p.y = p.seg.y; p.vx = p.vy = 0; p.inv = 1.4; p.g = null; J.est = 'joga'; } } else if (J.est === 'morreu') { J.pano = lim((J.tq - .9) * 1.6, 0, 1); if (J.tq > 1.7) renasce(); } else if (J.est === 'venceu') { const b = J.chefe; if (Math.random() < .25 && J.tq < 2.6) { clarao(b.x + sorte(-2, 2), b.y + sorte(.3, 2.2), sorte(1, 2.6), 0xc060ff, .25); lascas(b.x + sorte(-2, 2), b.y + 1, 2, 0x54406a); } if (J.tq > 2.7 && !J.venceu) { J.venceu = true; clarao(b.x, b.y + 1, 9, 0xd080ff, .7); J.flash = .5; Som.toca('estouro', 1, .55); treme(.8); solta(b.x, b.y + 1.2, 26, 5); J.bichos = J.bichos.filter(q => q !== b); J.chefe = null; UI.chefe = ''; J.lugarChefe = null; J.portao.fecha = false; if (S.forma < J.fase.forma) comecaEvoluir(); else { abreFenda(); marcaVitoria(p); J.est = 'joga'; Som.musica(J.fase.musica); } } }
  if (J.est === 'joga') { J.pano = Math.max(0, (J.pano || 0) - dt * 2.6); if (p.vida < p.vmax * .55 && !S.viu.fome && !J.chefe) { S.viu.fome = 1; guarda(); diz('A vitalidade cai sem parar\nPegue cristais azuis ou derrube para se alimentar', 5); } if (J.dica) { J.dica += dt; if (J.dica > 9) { J.dica = 0; S.viu.dicas = 1; guarda(); } } }
}
// ---- a evolução: a Essência da chefe entra nele, a casca racha e ele muda de forma
function marcaVitoria(p) { J.ponto = { x: p.x, y: p.y, venceu: 1 }; S.ponto = { fase: J.fase.n, x: p.x, y: p.y, venceu: 1 }; guarda(); }
function comecaEvoluir() { const p = J.p; J.est = 'evolui'; J.tq = 0; J.ev = { y0: p.y, de: p.nivel, para: p.nivel + 1, mostra: p.nivel, f: 0, luz: 0, som: 0 }; p.g = null; p.vx = p.vy = 0; p.tomb = 0; p.inv = 0; kxF(J.ev.para); Som.musica(null); Som.toca('raio2', .9, .5); Mando.zera(); }
function evolui(p, dt) {
  const e = J.ev, t = J.tq, ALTO = 1.3; J.foco = { x: p.x, y: e.y0 + 1.25 }; J.zoom = mist(J.zoom || 1, t < 4.7 ? 1.75 : 1, 1 - Math.pow(.16, dt)); p.ta += dt; p.claro = Math.max(0, p.claro - dt * 3);
  if (t < 1.2) { anim(p, 'desperta'); p.kq = lim(8 - t * 7.5, 1, 8); e.luz = t / 1.2 * .4; }
  else if (t < 3.1) {
    const u = (t - 1.2) / 1.9; p.y = e.y0 + ALTO * suave(u); anim(p, 'topo'); e.luz = .4 + .6 * u; J.tremor = Math.max(J.tremor, .08 + .34 * u); e.f += dt * (7 + u * u * 60); e.mostra = Math.sin(e.f) > .35 - u * .7 ? e.para : e.de; p.claro = Math.max(p.claro, .25 + .6 * u * Math.abs(Math.sin(e.f * .5)));
    if (Math.random() < dt * (20 + 50 * u)) fx({ tx: 'lasca', x: p.x + sorte(-3, 3), y: e.y0 + .1, vx: sorte(-.4, .4), vy: sorte(1.5, 5), g: -1.5, d: sorte(.6, 1.2), e0: sorte(.10, .28), e1: .04, cor: 0x3a2c30, vr: sorte(-6, 6), r: sorte(0, 6) }); if (Math.random() < dt * 50) { const a = sorte(0, 6.28), r = sorte(2.4, 4); fx({ tx: 'risco', x: p.x + Math.cos(a) * r, y: p.y + .7 + Math.sin(a) * r, vx: -Math.cos(a) * r * 3.4, vy: -Math.sin(a) * r * 3.4, d: .28, e0: .14, e1: .03, cor: 0xc060ff, soma: 1, segue: 1 }); } if (t - e.som > .34 - .2 * u) { e.som = t; Som.toca('batida', .35 + .6 * u, .55 + u * .5, .02); vibra(14 + 30 * u); }
  } else if (!e.feito) {
    e.feito = 1; e.mostra = e.para; e.luz = 1; S.forma = e.para; p.nivel = e.para; p.vmax = vmaxDe(); p.vida = p.vmax; J.flash = 1; treme(1); vibra([90, 40, 280]); Som.toca('estouro', 1, .5); Som.toca('esmagamento', 1, .7); Som.toca('chefe', .7, 1.4); clarao(p.x, p.y + .7, 9, 0xff6a30, .7); clarao(p.x, p.y + .7, 4, 0xffe0c0, .4); for (let i = 0; i < 3; i++) fx({ tx: 'aro', x: p.x, y: p.y + .7, d: .55 + i * .2, e0: .6, e1: 7 + i * 3, cor: i ? 0xff4a20 : 0xffc090, soma: 1, a: .9, atraso: i * .09 }); lascas(p.x, p.y + .7, 40, 0x141016, 1.6); faiscas(p.x, p.y + .7, 44, 0, 0xff6a2a, 1.5); abreFenda();
    UI.forma = { a: FORMA_N[e.para], b: FORMAS[e.para], t: 0, d: 2.6 }; marcaVitoria({ x: p.x, y: e.y0 });
  } else if (t < 5.3) { p.y = e.y0 + ALTO + .05 * Math.sin(t * 3); anim(p, 'giro'); p.tg = 0; e.luz = Math.max(.35, e.luz - dt * .5); if (Math.random() < dt * 40) { const a = J.t * 5 + sorte(0, 1), r = sorte(.8, 1.5); fx({ tx: 'brilho', x: p.x + Math.cos(a) * r, y: p.y + .2 + sorte(0, 1.1), vy: sorte(.8, 2.4), d: .6, e0: .22, e1: .02, cor: 0xff5a24, soma: 1 }); } }
  else if (t < 5.7) { const u = (t - 5.3) / .4; p.y = e.y0 + ALTO * (1 - u * u); anim(p, 'cai'); }
  else { p.y = e.y0; p.vy = 0; p.chao = true; anim(p, 'pousa'); p.tp = .2; poeira(p.x, p.y, 14); lascas(p.x, p.y + .1, 10, 0x3a2c30, .7); treme(.4); Som.toca('esmagamento', .6, 1.1); J.ev = null; J.foco = null; J.cam.ay = undefined; J.est = 'joga'; p.inv = 1; Som.musica(J.fase.musica); const q = PODERES[p.nivel]; UI.forma = null; if (q) diz(q.join('\n'), 6); }
}
function saindo(p, dt) { p.vx = 5; p.x += 5 * dt; p.dir = 1; anim(p, 'corre'); p.passo += 5 * dt / 2.7; J.branco = lim(J.tq * .95, 0, 1); if (J.tq > 1.35) { J.branco = 0; J.pano = 1; fimDaFase(); } }
let ant = 0, sobra = 0; const PASSO = 1 / 120;
function quadro(ts) {
  requestAnimationFrame(quadro); const dt = Math.min(.05, (ts - ant) / 1000 || 0); ant = ts; anda(dt); desenha(dt); UI.desenha(dt);
}
function anda(dt) {
  UI.tempo(dt); Mando.le(); if (Mando.pega('pausa')) { if (J.est === 'joga') pausa(true); else pausa(false); } if (J.est === 'cena' || J.est === 'lendo') { if (Mando.pega('pulo') || Mando.pega('golpe') || Mando.pega('ok')) toqueCena(); } else if (J.est === 'menu' || J.est === 'pausa' || J.est === 'fim' || J.est === 'loja') { const e = J.est, d = [['esq', -1, 0], ['dir', 1, 0], ['cima', 0, -1], ['baixo', 0, 1]].find(q => Mando.pega(q[0])); if (d) UI.move(d[1], d[2]); if (Mando.pega('ok') || Mando.pega('pulo')) { Mando.novo = {}; const a = UI.itens().find(q => q.id === UI.foco); if (a && !a.desliza) aoTocar(a.id); else if (!a) UI.move(0, 0); if (J.est !== e) UI.foco = null; } } if (!J.fase) return;
  if (J.est === 'menu') J.pano = Math.max(0, (J.pano || 0) - dt * 2); if (J.est === 'cena') Fala.passa(dt); sobra += dt; while (sobra >= PASSO) { passo(PASSO); sobra -= PASSO; } if (J.p && J.est !== 'menu' && J.est !== 'loja') { camera(dt); const k = J.p.vida / J.p.vmax; J.vv = mist(J.vv === undefined ? k : J.vv, k, 1 - Math.pow(k < J.vv ? .12 : .00001, dt)); } J.flash = Math.max(0, (J.flash || 0) - dt * 2.4);
}
async function liga() {
  try { tela = new Tela($('#c')); } catch (e) { $('#carga').textContent = 'Este aparelho não tem WebGL.'; return; } Som.mudo = S.mudo; Som.vol = { m: S.vm, e: S.ve }; UI.inicia($('#u')); pinturas(); tela.luz(S.br); J.est = 'menu'; mede(); addEventListener('resize', mede); addEventListener('orientationchange', () => setTimeout(mede, 250)); Mando.inicia($('#u')); F.titulo = tela.img('arte/titulo.webp'); F.soberano = tela.img('arte/soberano.webp', { mip: true });
  try { const fo = [['Cinzel', 'arte/cinzel.ttf', '400 900'], ['Alegreya', 'arte/alegreya.ttf', '700']].map(([n, u, w]) => new FontFace(n, `url(${u})`, { weight: w }).load().then(f => document.fonts.add(f))); await Promise.race([Promise.all(fo), new Promise(r => setTimeout(r, 4000))]); } catch (e) { }
  document.addEventListener('visibilitychange', () => { if (document.hidden) { pausa(true); if (Som.ac) Som.ac.suspend().catch(() => { }); } else if (Som.ac) Som.ac.resume().catch(() => { }); });
  const t0 = performance.now(); while (!(UI.pronta() && F.titulo.ok && F.soberano.ok) && performance.now() - t0 < 12000) { $('#cargaB').style.transform = `scaleX(${.1 + .9 * UI.ARTE.filter(n => UI.im[n].ok).length / UI.ARTE.length})`; await new Promise(r => setTimeout(r, 50)); }
  await abreFase(1); menu(); $('#carga').classList.add('foi'); requestAnimationFrame(quadro); kxF(S.forma); for (const n of ['larva', 'longa', 'eco', 'larvamae', 'obj']) F[n] = new Folha(tela, 'arte/' + n); setTimeout(adianta, 2500); if ('serviceWorker' in navigator && location.protocol === 'https:' && location.hostname.endsWith('github.io')) navigator.serviceWorker.register('sw.js').catch(() => { });
}
addEventListener('DOMContentLoaded', liga);
