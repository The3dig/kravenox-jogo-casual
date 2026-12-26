// node testa_caminho.js [vezes] : joga a fase inteira, do começo à saída, com bichos, lajes, lousas e chefe. Conta quedas, mortes e tempo.
const { ctx, J, Mando, abre, tique, rb, lutaChefe, solido } = require('./robo.js'), VEZES = +(process.argv[2] || 4); let semente = 11; ctx.Math.random = () => (semente = (semente * 16807) % 2147483647) / 2147483647;
const CAMINHO = [[12, 5], [16, 6], [24.4, 6], [29, 6], [34, 8], [38.5, 8], [40.5, 6], [44, 8], [49, 10], [53.5, 7], [57.6, 7], [62.5, 7], [65, 10], [58.2, 13], [64.6, 16], [58.2, 19], [64.6, 22], [70, 22], [74.3, 22], [84, 22], [91.2, 22], [98.8, 20], [103.2, 20], [105, 17], [109.3, 17], [111.5, 14], [117.2, 14], [118.5, 13], [119.4, 11], { l: 0 }, [126.6, 11], { l: 1 }, [135.6, 13], { l: 2 }, [144.5, 13], [151, 13], [157, 11]];
const chao = (x, y) => solido(Math.floor(x), Math.floor(y - .1)) || J.plats.some(q => q.viva && Math.abs(q.x - x) < q.w / 2 && Math.abs(q.y - y) < .25), L = [];
for (let v = 0; v < VEZES; v++) {
  abre(1); let k = 0, preso = 0, ux = 0, fim = '', morto = false, espera = 0; const hist = [], ruins = {}; const lousas = () => J.plats.filter(q => q.t === 'lousa');
  while (rb.agora < 420 && !fim) {
    const p = J.p, b = J.chefe; Mando.x = 0; Mando.y = 0; Mando.pulo = false; hist.push(b ? { e: b.e, x: b.x, y: b.y, dir: b.dir } : null); if (hist.length > 24) hist.shift();
    if (J.est === 'morreu') { if (!morto) { morto = true; const w = b ? 'chefe' : k; ruins[w] = (ruins[w] || 0) + 1; } } else if (morto) { morto = false; k = CAMINHO.findIndex(w => !w.l && w.l !== 0 && w[0] > p.x - .5); if (k < 0) k = CAMINHO.length - 1; }
    if (J.est === 'joga' && b) lutaChefe(hist[0], b, p); else if (J.est === 'joga' && J.venceu) Mando.x = 1; else if (J.est === 'joga') {
      let w = CAMINHO[Math.min(k, CAMINHO.length - 1)], alvo; if (w.l !== undefined) { const q = lousas()[w.l]; alvo = [q.x, q.y]; if (p.plat === q) { k++; continue; } if (p.chao && (Math.abs(q.x - p.x) > 5.2 || q.y - p.y > 3.6)) { espera += 1 / 120; tique(); continue; } } else { alvo = w; if (Math.abs(p.x - w[0]) < .45 && Math.abs(p.y - w[1]) < .6 && p.chao) { k++; preso = 0; continue; } }
      const dx = alvo[0] - p.x, s = Math.sign(dx), al = alvo[1] - p.y; Mando.x = Math.abs(dx) > .15 ? s : 0; const e = J.bichos.find(q => !q.morto && !q.chefe && Math.abs(q.x - p.x) < 1.9 && Math.abs(q.y - p.y) < 1.5); if (e && rb.agora > rb.ataque) { if (Math.abs(e.x - p.x) > .3) p.dir = Math.sign(e.x - p.x); Mando.novo.golpe = 1; rb.ataque = rb.agora + .26; if (p.chao && Math.abs(e.x - p.x) < 1.2 && !e.voa) Mando.x = 0; }
      const vao = p.chao && !chao(p.x + s * .75, p.y) && al > -2.6, muro = p.chao && (solido(Math.floor(p.x + s * .55), Math.floor(p.y + .1)) && Math.abs(dx) > .6), sobe = p.chao && al > .5 && Math.abs(dx) < 5.6;
      if (p.chao && (vao || muro || sobe)) { Mando.novo.pulo = 1; Mando.pulo = true; } else if (!p.chao) { Mando.pulo = true; if (p.dois && p.vy < 2.5 && (al > -.35 || (Math.abs(dx) > 2.4 && al > -1.8))) Mando.novo.pulo = 1; if (w.l === undefined && !p.dois && p.vy < 0 && Math.abs(dx) < .3) Mando.x = 0; } preso += 1 / 120; if (preso > 14) { fim = 'preso'; }
    }
    tique(); if (J.est === 'fim') fim = 'chegou';
  }
  L.push(fim); console.log(`${v + 1}: ${fim || 'tempo'} em ${rb.agora.toFixed(0)} s (joga ${J.tempo.toFixed(0)}) · mortes ${J.mortes} em ${JSON.stringify(ruins)} · quedas ${J.quedas} · fragmentos ${J.frags} · parou em ${k} ${JSON.stringify(CAMINHO[Math.min(k, CAMINHO.length - 1)])} x ${J.p.x.toFixed(1)} y ${J.p.y.toFixed(1)}`);
}
console.log(`chegou ${L.filter(x => x === 'chegou').length} de ${VEZES}`);
