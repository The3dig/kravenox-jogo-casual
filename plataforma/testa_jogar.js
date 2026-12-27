// O botão Jogar com jogo salvo de todo tipo: node testa_jogar.js PASTA_DO_JOGO. Para cada fase, com e sem ponto, chefe vencido, formas e aliados de quem chegou ali: toca em Jogar ou Continuar e vê se o jogo começa.
const { liga } = require('./olho.js'), fs = require('fs'), RAIZ = (process.argv[2] || __dirname + '/build').replace(/\/*$/, '/'), dorme = ms => new Promise(r => setTimeout(r, ms));
const FO = [0, 1, 2, 3, 3, 4, 4, 5, 5, 6, 7, 7, 8, 8, 8, 9, 9, 9], ALI = { 3: ['lira'], 4: ['thornox'], 7: ['lyra'], 8: ['mae'], 10: ['seraphyne'] }; let mau = 0, n = 0;
(async () => {
  const fases = fs.readdirSync(RAIZ + '/fases').filter(f => /^\d+\.json$/.test(f)).map(f => parseInt(f)).sort((a, b) => a - b), L = [[null, 'visita nova', 1]];
  for (const f of fases) {
    const d = JSON.parse(fs.readFileSync(`${RAIZ}/fases/${f}.json`)), ali = []; for (let i = 1; i < f; i++) for (const a of ALI[i] || []) ali.push(a); if (ali.includes('lyra') && ali.includes('lira')) ali.splice(ali.indexOf('lira'), 1);
    const base = { v: 2, fase: f, forma: FO[f - 1], ponto: null, mem: [], moedas: 90, aliados: ali, ali: ali[0] || '', viu: { abre: 1, dicas: 1 }, tempos: Object.fromEntries([...Array(f - 1)].map((_, i) => [i + 1, 300])), up: { vigor: 1, garra: 1, casca: 0, passo: 1, lamina: 0 } };
    L.push([base, `fase ${f} do começo`, f]); L.push([{ ...base, viu: { ...base.viu, ['abre' + f]: 1 } }, `fase ${f} já vista`, f]);
    const P = d.coisas.filter(c => c.t === 'ponto'); if (P.length) { const u = P[P.length - 1]; L.push([{ ...base, viu: { ...base.viu, ['abre' + f]: 1 }, ponto: { fase: f, x: u.x, y: u.z }, pegas: ['m1-1', 'x'] }, `fase ${f} no cristal`, f]); }
    const s = d.coisas.find(c => c.t === 'saida'), c = d.coisas.find(q => q.t === 'chefe'); if (!c) continue; L.push([{ ...base, forma: FO[f], viu: { ...base.viu, ['abre' + f]: 1, ['c' + f]: 1, ['d' + f]: 1 }, ponto: { fase: f, x: c.x, y: c.z, venceu: true } }, `fase ${f} com o chefe vencido`, f]);
  }
  const u = fases[fases.length - 1]; L.push([{ v: 2, fase: u, forma: FO[u], ponto: null, aliados: ['thornox'], ali: 'thornox', tempos: Object.fromEntries([...Array(u)].map((_, i) => [i + 1, 300])), viu: { abre: 1 } }, 'terminou tudo o que há', u]); L.push([{ v: 2, fase: 40, forma: 5, ponto: null }, 'fase que ainda não existe', 0]); L.push([{ v: 2, fase: 2, ponto: { fase: 40, x: 5, y: 5 } }, 'ponto de fase que não existe', 2]); L.push([{ fase: 1 }, 'jogo salvo pela metade', 1]);
  const de = +(process.argv[3] || 0), cada = +(process.argv[4] || 1);
  for (let i = de; i < L.length; i += cada) { const [sv, nome, f] = L[i]; n++; let est = '', erro = '';
    try { const g = await liga({ w: 390, h: 844, topo: 47, pe: 34, dpr: 1, raiz: RAIZ, guardado: sv ? { kx_plataforma_nova: JSON.stringify(sv) } : {} }), X = g.X; g.passa(.4); const b = X.UI.areas.find(a => a.id === 'comeca' || a.id === 'continua'); if (!b) throw new Error('sem botão: ' + X.UI.areas.map(a => a.id)); g.bt(b.id); for (let k = 0; k < 120 && X.J.est === 'menu'; k++) { await dorme(25); g.passa(.1); } g.passa(.5); est = X.J.est; erro = [...new Set(g.erros)].slice(0, 3).join(' | '); if ((est !== 'joga' && est !== 'cena') || (f && X.J.fase.n !== f) || erro) { mau++; console.log('RUIM', nome, '→', est, 'fase', X.J.fase && X.J.fase.n, 'abrindo', X.J.abrindo, erro); } } catch (e) { mau++; console.log('CAIU', nome, String(e.stack).split('\n').slice(0, 3).join(' ')); } }
  console.log(`${n} jogos salvos, ${mau} ruins`); process.exit(mau ? 1 : 0);
})();
