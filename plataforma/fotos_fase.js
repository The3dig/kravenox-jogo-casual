// Fotos de uma fase como se visse no celular: node fotos_fase.js N PASTA x,y[,forma] ... [deitado]. Põe o Kravenox no lugar, espera e fotografa.
const { liga } = require('./olho.js'); const N = +process.argv[2], D = process.argv[3], L = process.argv.slice(4).filter(q => q.includes(',')), dei = process.argv.includes('deitado');
(async () => {
  const f0 = N === 1 ? 0 : N, g = await liga({ w: dei ? 844 : 390, h: dei ? 390 : 844, topo: dei ? 0 : 47, pe: dei ? 21 : 34, dpr: 1.5, guardado: { kx_plataforma_nova: JSON.stringify({ v: 2, forma: Math.min(9, N - 1), fase: N, ponto: null, tempos: Object.fromEntries([...Array(N - 1)].map((_, i) => [i + 1, 300])), viu: { ['a' + N]: 1 } }) } });
  const X = g.X, J = X.J; X.S.fase = N; await X.comeca('fase'); await new Promise(r => setTimeout(r, 1500)); g.passa(1); let i = 0;
  for (const q of L) {
    const [x, y, fo] = q.split(',').map(Number); if (J.est === 'cena' || J.est === 'fala') for (let k = 0; k < 60 && (J.est === 'cena' || J.est === 'fala'); k++) { g.toca(g.w / 2, g.h * .4); g.passa(.2); }
    const p = J.p; p.x = x; p.y = y; p.vx = p.vy = 0; p.vida = 90; p.inv = 9; if (!isNaN(fo)) p.nivel = fo; g.passa(.9); await new Promise(r => setTimeout(r, 900)); g.passa(.6); await new Promise(r => setTimeout(r, 300)); await g.foto(`${D}/${String(i++).padStart(2, '0')}.jpg`); console.log(i - 1, q, J.est, p.x.toFixed(1), p.y.toFixed(1));
  } console.log('erros', [...new Set(g.erros)].slice(0, 12)); process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
