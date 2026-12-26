// O robô que joga: serve no Node (testa_caminho.js, testa_chefe.js) e dentro da página (filma.js). Bot(J, Mando, solido) devolve { novo, decide, lutaChefe }.
(function (raiz) { const Bot = (J, Mando, solido) => { const rb = { agora: 0, ataque: 0 };
const CAMINHO = [[12, 5], [16, 6], [24.4, 6], [29, 6], [34, 8], [38.5, 8], [40.5, 6], [44, 8], [49, 10], [53.5, 7], [57.6, 7], [62.5, 7], [65, 10], [58.2, 13], [64.6, 16], [58.2, 19], [64.6, 22], [70, 22], [74.3, 22], [84, 22], [91.2, 22], [98.8, 20], [103.2, 20], [105, 17], [109.3, 17], [111.5, 14], [117.2, 14], [118.5, 13], [119.4, 11], { l: 0 }, [126.6, 11], { l: 1 }, [135.6, 13], { l: 2 }, [144.5, 13], [151, 13], [157, 11]];
const chao = (x, y) => solido(Math.floor(x), Math.floor(y - .1)) || J.plats.some(q => q.viva && Math.abs(q.x - x) < q.w / 2 && Math.abs(q.y - y) < .25), lousas = () => J.plats.filter(q => q.t === 'lousa');
// h = como o chefe estava há um instante (o reflexo)
function lutaChefe(h, b, p) {
  if (h && J.est === 'joga') {
      const dx = h.x - p.x, ad = Math.abs(dx), onda = J.tiros.find(s => s.tipo === 'onda' && Math.abs(s.x - p.x) < 2.3 && Math.sign(p.x - s.x) === Math.sign(s.vx)), cai = J.tiros.find(s => s.tipo !== 'onda' && s.t > 0 && Math.abs(s.x - p.x) < 1.1 && s.y - p.y < 6), larva = J.bichos.find(q => !q.chefe && !q.morto && Math.abs(q.x - p.x) < 1.9 && Math.abs(q.y - p.y) < 1);
      if (onda && p.chao) { Mando.novo.pulo = 1; Mando.pulo = true; } else if (!p.chao && p.vy > 0) Mando.pulo = true;
      if (h.e === 'corre' && Math.sign(dx) === -h.dir && ad < 6.5) { if (p.chao) { Mando.novo.pulo = 1; } else if (p.vy < 3 && p.dois && ad < 4) Mando.novo.pulo = 1; Mando.pulo = true; Mando.x = Math.sign(dx); }
      else if (h.e === 'salta' || h.e === 'armaSalta') { Mando.x = ad < 4.5 ? -Math.sign(dx) || 1 : 0; const A = J.arena; if (A && (p.x < A.x0 + 1.2 || p.x > A.x1 - 1.2)) Mando.x = Math.sign(dx); }
      else if (cai) Mando.x = p.x < cai.x ? -1 : 1; else if (larva && rb.agora > rb.ataque) { p.dir = Math.sign(larva.x - p.x) || 1; Mando.x = p.dir * .1; Mando.novo.golpe = 1; rb.ataque = rb.agora + .27; }
      else if (h.e === 'tonta' || h.e === 'parada' || h.e === 'cospe') { const bom = 2.75; if (ad > bom + .25) Mando.x = Math.sign(dx); else if (ad < 2.2) Mando.x = -Math.sign(dx); else if (rb.agora > rb.ataque) { p.dir = Math.sign(dx); Mando.x = 0; Mando.novo.golpe = 1; rb.ataque = rb.agora + .24; } }
      else if (h.e === 'armaCorre') { Mando.x = ad < 6 ? -Math.sign(dx) : 0; const A = J.arena; if (A && (p.x < A.x0 + 1.5 || p.x > A.x1 - 1.5)) Mando.x = 0; }
    }
}
// um instante de decisão; st = { k, preso, hist, morto }
function decide(st) {
    const p = J.p, b = J.chefe; rb.agora += 1 / 120; Mando.x = 0; Mando.y = 0; Mando.pulo = false; st.hist.push(b ? { e: b.e, x: b.x, y: b.y, dir: b.dir } : null); if (st.hist.length > 24) st.hist.shift(); if (J.est === 'morreu' || J.est === 'queimou') st.morto = J.est; else if (st.morto) { st.morto = ''; st.k = CAMINHO.findIndex(w => w.l === undefined && w[0] > p.x - .5); if (st.k < 0) st.k = CAMINHO.length - 1; while (st.k > 0 && CAMINHO[st.k - 1].l !== undefined) st.k--; }
    if (J.est === 'joga' && b) lutaChefe(st.hist[0], b, p); else if (J.est === 'joga' && J.venceu) {      // sobe a fenda com as garras: de uma parede para a outra
      Mando.pulo = true; if ((p.x < 179.5 && p.y < 13.6) || p.y > 21.9) Mando.x = 1; else { st.lado = st.lado || 1; Mando.x = st.lado; Mando.pulo = true; if (p.chao) { Mando.novo.pulo = 1; st.lado = 1; } else if (p.par > 0 && p.pl === st.lado && p.vy < 4) { Mando.novo.pulo = 1; st.lado *= -1; } }
    } else if (J.est === 'joga') {
      let w = CAMINHO[Math.min(st.k, CAMINHO.length - 1)], alvo; if (w.l !== undefined) { const q = lousas()[w.l]; alvo = [q.x, q.y]; if (p.plat === q) { st.k++; return; } if (p.chao && (Math.abs(q.x - p.x) > 5.2 || q.y - p.y > 3.6)) { return; } } else { alvo = w; if (Math.abs(p.x - w[0]) < .45 && Math.abs(p.y - w[1]) < .6 && p.chao) { st.k++; st.preso = 0; return; } }
      const dx = alvo[0] - p.x, s = Math.sign(dx), al = alvo[1] - p.y; Mando.x = Math.abs(dx) > .15 ? s : 0; const e = J.bichos.find(q => !q.morto && !q.chefe && Math.abs(q.x - p.x) < 1.9 && Math.abs(q.y - p.y) < 1.5); if (e && rb.agora > rb.ataque) { if (Math.abs(e.x - p.x) > .3) p.dir = Math.sign(e.x - p.x); Mando.novo.golpe = 1; rb.ataque = rb.agora + .26; if (p.chao && Math.abs(e.x - p.x) < 1.2 && !e.voa) Mando.x = 0; }
      const vao = p.chao && !chao(p.x + s * .75, p.y) && al > -2.6, muro = p.chao && (solido(Math.floor(p.x + s * .55), Math.floor(p.y + .1)) && Math.abs(dx) > .6), sobe = p.chao && al > .5 && Math.abs(dx) < 5.6;
      if (p.chao && (vao || muro || sobe)) { Mando.novo.pulo = 1; Mando.pulo = true; } else if (!p.chao) { Mando.pulo = true; if (p.dois && p.vy < 2.5 && (al > -.35 || (Math.abs(dx) > 2.4 && al > -1.8))) Mando.novo.pulo = 1; if (w.l === undefined && !p.dois && p.vy < 0 && Math.abs(dx) < .3) Mando.x = 0; } st.preso += 1 / 120;
    }
}
return { rb, lutaChefe, decide, CAMINHO, novo: k => ({ k: k || 0, preso: 0, hist: [], morto: '' }) }; };
if (typeof module !== 'undefined') module.exports = Bot; else raiz.Bot = Bot; })(typeof window !== 'undefined' ? window : this);
