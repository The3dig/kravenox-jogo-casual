// O final visto por quem fecha o jogo no meio: depois da fase 16, no meio do passeio, no meio dos créditos e depois do Fim; e rever o final e uma fase pelo mapa. node --expose-gc testa_final.js
const { liga } = require('./olho.js'), dorme = ms => new Promise(r => setTimeout(r, ms)); let mau = 0; const ok = (v, t) => { if (!v) mau++; console.log(v ? 'ok  ' : 'RUIM', t); };
(async () => {
  let sv = JSON.stringify({ v: 2, fase: 16, forma: 9, ponto: null, moedas: 80, aliados: ['thornox', 'lyra', 'mae', 'seraphyne'], ali: 'thornox', viu: { abre: 1, abre16: 1 }, tempos: Object.fromEntries([...Array(15)].map((_, i) => [i + 1, 260])), mem: ['1-1', '2-2', '3-1'], recorde: 21000 });
  let g, X, J, S; const erros = [], abre = async () => { if (g) { erros.push(...g.erros); sv = g.guardado.kx_plataforma_nova || sv; g = X = J = S = null; await dorme(30); if (global.gc) { gc(); await dorme(30); gc(); } } g = await liga({ w: 390, h: 844, topo: 47, pe: 34, dpr: 1, guardado: { kx_plataforma_nova: sv } }); X = g.X; J = X.J; S = X.S; g.passa(.4); };
  const vai = s => { for (let i = 0; i < s * 60; i++) g.tique(1 / 60, true); };      // anda no tempo sem desenhar
  const entra = async (b, n) => { g.bt(b); for (let k = 0; k < 400 && !(J.fase && J.fase.n === n && (J.est === 'cena' || J.est === 'joga')); k++) { await dorme(10); g.passa(.05); } for (let k = 0; k < 300 && !J.folga; k++) { await dorme(8); g.passa(.02); if (k % 40 === 0 && global.gc) gc(); } return J.fase && J.fase.n === n; };
  const cena = async () => { let q = 0; while (J.est === 'cena' && q++ < 150) { vai(.6); g.toca(g.w / 2, g.h * .35); g.toca(g.w / 2, g.h * .35); g.passa(.1); if (q % 4 === 0 && global.gc) gc(); await dorme(1); } return q; };
  const anda = async (x, est) => { g.tecla('ArrowRight', true); let q = 0; while (J.p.x < x && J.est !== est && J.est !== 'cena' && q++ < 600) { vai(.1); if (J.p.vx < .5) { g.tecla('KeyZ', true); vai(.2); g.tecla('KeyZ', false); } if (q % 8 === 0) { if (global.gc) gc(); await dorme(1); } } g.tecla('ArrowRight', false); };
  // 1. vence a fase 16 e fecha no painel do fim
  await abre(); ok(await entra('comeca', 16), 'abre a fase 16'); await cena(); J.bichos = []; J.est = 'saindo'; J.tq = 0; for (let k = 0; k < 120 && J.est !== 'fim'; k++) vai(.05); vai(1.5); X.UI.suja = true; g.passa(.1);
  const bs = X.UI.areas.map(a => a.id); ok(J.est === 'fim' && bs.includes('proxima'), 'fim da 16 com botão para o final: ' + bs.join(' ')); ok(JSON.parse(g.guardado.kx_plataforma_nova).fase === 17, 'guardou que falta o final');
  // 2. volta pelo menu e fecha no meio do passeio
  await abre(); ok(await entra('comeca', 17), 'quem fechou no painel volta direto no final'); ok(await cena() > 1, 'a chegada conversa'); await anda(40); await cena(); await anda(56); await cena(); ok(J.est === 'joga', 'passeando em x ' + J.p.x.toFixed(0));
  await abre(); ok(await entra('comeca', 17), 'quem fechou no meio do passeio volta no passeio, em x ' + (J.p ? J.p.x.toFixed(0) : '?')); await cena();
  let q = 0; while (J.est !== 'creditos' && q++ < 40) { await anda(999, 'creditos'); await cena(); } ok(J.est === 'creditos', 'anda até os créditos');
  // 3. fecha no meio dos créditos
  vai(8); await abre(); ok(S.viu.fim && S.fase === 1 && S.forma === 9, `quem fechou nos créditos terminou o jogo: fase ${S.fase}, forma ${S.forma}`);
  X.UI.suja = true; g.passa(.1); console.log('     botões do menu:', X.UI.areas.map(a => a.id).join(' ')); g.bt('mapa'); g.passa(.5); X.UI.suja = true; g.passa(.1); const m = X.UI.areas.map(a => a.id); ok([...Array(17)].every((_, i) => m.includes('fase:' + (i + 1))), 'no mapa dá para rever as 16 fases e o final: ' + m.length + ' botões');
  // 4. revê o final pelo mapa, com as conversas, pula os créditos
  ok(await entra('fase:17', 17), 'revê o final'); ok(await cena() > 1, 'as conversas voltam'); J.p.x = J.saida.x - 2; J.p.y = J.saida.y + .02; q = 0; while (J.est !== 'creditos' && q++ < 10) { await anda(999, 'creditos'); await cena(); } ok(J.est === 'creditos', 'chega aos créditos de novo'); g.passa(3); g.bt('pulaCred'); g.passa(2.5); X.UI.suja = true; g.passa(.1); ok(X.UI.areas.some(a => a.id === 'mapa'), 'Pular leva ao Fim'); g.bt('mapa'); g.passa(.4);
  // 5. joga outra fase pelo mapa, do Fim, com os poderes todos
  ok(await entra('fase:7', 7), 'do Fim abre a fase 7'); await cena(); ok(J.est === 'joga' && S.forma === 9 && S.aliados.length === 4, `joga com a forma ${S.forma} e ${S.aliados.length} aliados`); vai(1); ok(J.est === 'joga', 'fase 7 anda: ' + J.est);
  await abre(); ok(S.viu.fim, 'reabre e o fim continua guardado'); ok(await entra('comeca', S.fase), 'Jogar abre a fase ' + S.fase);
  erros.push(...g.erros); console.log('erros', JSON.stringify([...new Set(erros)].slice(0, 6))); console.log(mau || erros.length ? 'RUIM' : 'TUDO CERTO', 'no final'); process.exit(mau ? 1 : 0);
})().catch(e => { console.log('CAIU', e.stack.split('\n').slice(0, 5).join('\n')); process.exit(1); });
