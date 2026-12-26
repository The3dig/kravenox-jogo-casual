// node testa_chefe.js FASE [vezes] [forma] : um robô de reflexo humano (0,2 s) luta com o chefe da fase. Diz se dá para vencer, em quanto tempo, quanto apanha e em que golpe.
const { ctx, J, Mando, abre, tique, rb, solido } = require('./robo.js'), N = +process.argv[2], V = +(process.argv[3] || 6), FO = process.argv[4] === undefined ? Math.max(0, N - 1) : +process.argv[4], S = ctx.S; let sm = 5; ctx.Math.random = () => (sm = (sm * 16807) % 2147483647) / 2147483647;
const CALMO = ['parado', 'tonta', 'dorme', 'ruge', 'pousa', 'cai', 'cospe']; let ganhou = 0; const est = {};
for (let v = 0; v < V; v++) {
  S.forma = FO; S.viu = {}; const d = abre(N), c = d.coisas.find(q => q.t === 'chefe'), g = d.coisas.find(q => q.t === 'portao'); S.aliados = []; const p = J.p; p.x = g.x + 3.6; p.y = c.z; p.vida = p.vmax; let h = [], golpes = {}, va = p.vida, t = 0, at = 0, fim = '', vista = new Set();
  for (let i = 0; i < 120 * 200 && !fim; i++) {
    const b = J.chefe; Mando.x = 0; Mando.y = 0; Mando.pulo = false; if (J.est === 'cena') { for (let k = 0; k < 3; k++) if (ctx.Fala.l.length) ctx.Fala.segue(); } h.push(b ? { e: b.e, x: b.x, y: b.y, dir: b.dir, vx: b.vx, hw: b.hw, h: b.h, voa: b.voa, tq: b.tq } : null); if (h.length > 24) h.shift(); const o = h[0]; if (b) vista.add(b.e);
    if (J.est === 'joga' && b && o) {
      t += 1 / 120; const A = J.arena, dx = o.x - p.x, ad = Math.abs(dx) - o.hw, foge = -Math.sign(dx) || 1, canto = p.x < A.x0 + 1.4 ? 1 : p.x > A.x1 - 1.4 ? -1 : 0; const z = J.zonas.find(q => !q.de && q.t < q.av + q.du && Math.abs(q.x - p.x) < q.w / 2 + .9 && q.y < p.y + 1.2 && q.y + q.h > p.y), tiro = J.tiros.find(s => s.t > 0 && s.tipo !== 'lamina' && Math.hypot(s.x - p.x, s.y - p.y - .6) < 2.6 && (s.tipo === 'onda' || (s.vx * (p.x - s.x) + s.vy * (p.y + .6 - s.y)) > 0)); const pula = () => { if (p.chao) Mando.novo.pulo = 1; else if (p.vy < 2 && p.dois) Mando.novo.pulo = 1; Mando.pulo = true; };
      if (z) { if (z.tipo === 'espinho') { pula(); Mando.x = canto || Math.sign(p.x - z.x) || foge; } else Mando.x = canto || Math.sign(p.x - z.x) || foge; } else if (tiro) { if (Math.abs(tiro.vx) > 2) { pula(); } else Mando.x = Math.sign(p.x - tiro.x) || 1; }
      else if (!CALMO.includes(o.e) && ad < 5) { const vem = Math.sign(o.vx) === -Math.sign(dx) && Math.abs(o.vx) > 5; if (vem) { pula(); Mando.x = Math.sign(dx); } else Mando.x = canto ? (ad < 2.2 ? (pula(), canto) : 0) : foge; }
      else if (o.voa && o.y > p.y + 1.6) { Mando.x = Math.abs(dx) > .8 ? Math.sign(dx) : 0; if (ad < 2 && rb.agora > at) { pula(); Mando.novo.golpe = 1; at = rb.agora + .25; } else if (!p.chao) Mando.pulo = true; }
      else { const bom = o.hw + .75; if (Math.abs(dx) > bom + .5) Mando.x = Math.sign(dx); else if (Math.abs(dx) < o.hw * .8) Mando.x = -Math.sign(dx) || 1; else if (rb.agora > at) { p.dir = Math.sign(dx); Mando.novo.golpe = 1; at = rb.agora + .24; } if (FO >= 2 && p.esp <= 0 && Math.abs(dx) < 5) { p.dir = Math.sign(dx); Mando.novo.poder = 1; } }
      if (canto && !Mando.x && !z) Mando.x = canto; }
    tique(); if (p.vida < va - 3 && b) { const k = b.e + (J.tiros.length ? '' : ''); golpes[k] = (golpes[k] || 0) + 1; est[k] = (est[k] || 0) + 1; } va = p.vida; if (J.est === 'morreu') fim = 'morreu'; if (J.est === 'venceu') fim = 'venceu';
  }
  if (fim === 'venceu') ganhou++; console.log(v + 1, fim || 'tempo', t.toFixed(0) + ' s', 'vida', p.vida.toFixed(0) + '/' + p.vmax, J.chefe ? 'chefe ' + J.chefe.vida.toFixed(0) + '/' + J.chefe.max : '', JSON.stringify(golpes), v === V - 1 ? 'estados: ' + [...vista].join(' ') : '');
}
console.log(`fase ${N}: venceu ${ganhou} de ${V}`, JSON.stringify(est));
