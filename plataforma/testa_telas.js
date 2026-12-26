// node testa_telas.js PASTA [pe|deitado] : passa por todas as telas com o dedo de mentira e fotografa cada uma
const { liga } = require('./olho.js'), P = process.argv[2] || '/tmp/telas', pe = process.argv[3] !== 'deitado';
(async () => {
  const g = await liga(pe ? { w: 430, h: 932, dpr: 1, topo: 59, pe: 34 } : { w: 932, h: 430, dpr: 1, esq: 59, dir: 59, pe: 21 }), J = g.J, X = g.X, f = n => g.foto(`${P}/${n}.jpg`); X.S.br = 1;
  g.passa(3); await f('1-menu'); g.bt('comeca'); await g.espera(() => { g.tique(); return J.est === 'cena'; }); g.passa(2.4); await f('2-abre'); while (X.Fala.i < 3) g.toca(g.w / 2, g.h / 2); g.passa(1.4); await f('3-fala'); g.bt('pular'); g.passa(.5); await f('4-joga');
  g.ponto('pointerdown', 80, g.h - 150, 1); g.ponto('pointermove', 126, g.h - 150, 1); g.passa(.6); await f('5-corre'); const b = X.UI.areas.find(a => a.id === 'pulo'); g.ponto('pointerdown', b.x + b.w / 2, b.y + b.h / 2, 2); g.passa(.2); await f('6-pula'); g.ponto('pointerup', b.x + b.w / 2, b.y + b.h / 2, 2); g.ponto('pointerup', 126, g.h - 150, 1); g.passa(.8); if (J.est !== 'joga') throw new Error('não está jogando: ' + J.est);
  J.p.luz = 5; J.p.maldito = 6; J.p.lamina = 1; X.S.moedas = 128; g.passa(.2); await f('7-poderes'); J.p.maldito = 0; g.bt('pausa'); await f('8-pausa'); g.bt('volta'); if (J.est !== 'joga') throw new Error('a pausa não voltou'); J.tempo = 312; J.pts = 14210; X.fimDaFase(); await f('9-fim'); g.bt('loja'); await f('10-loja'); g.bt('compra:garra'); await f('11-comprou'); if (X.S.up.garra !== 1) throw new Error('não comprou'); g.bt('saiLoja'); g.bt('sai'); g.passa(2); await f('12-menu');
  console.log('erros:', g.erros.length ? g.erros.join(', ') : 'nenhum', '· est', J.est);
})().catch(e => { console.error(e); process.exit(1); });
