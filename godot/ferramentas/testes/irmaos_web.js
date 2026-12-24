// A família no navegador, como num iPhone: a tela deles, as cinco abas, a janela do mapa e a luta. Mede engasgos.
// node irmaos_web.js URL PASTA [quem: 0 Thornox, 1 Lyra, 2 Seraphyne, 3 Erya, 4 Mãe]
const { chromium } = require('playwright'); const [, , url, pasta, quem = '2'] = process.argv; const ABA = i => 53 + i * 93.4; require('fs').mkdirSync(pasta, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }); const cx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, locale: 'pt-BR' }); const p = await cx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' }));
  const feitos = {}; for (let c = 1; c < 60; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); const f = requestAnimationFrame.bind(window); window.QD = []; window.requestAnimationFrame = cb => f(t => { const a = performance.now(); cb(t); window.QD.push(performance.now() - a); }); }, JSON.stringify({ liberado: 60, feitos, fragmentos: 900, melhorias: { vida: 20, forca: 20, essencia: 5 }, tutorial: true, conta: 'zz', token: 'x', cine: 1, notas_vistas: '2099', festa_vista: '2026', novidades: nov, presente: new Date().toISOString().slice(0, 10) }));
  await p.goto(url); await p.waitForFunction(() => !document.getElementById('status'), null, { timeout: 40000 }); await p.waitForTimeout(3000); let n = 0; const e = 390 / 480; const foto = async t => { const q = await p.evaluate(() => { const r = window.QD.slice(); window.QD.length = 0; return Math.max(0, ...r); }); await p.screenshot({ path: `${pasta}/${n++}.png` }); console.log(t, 'pior quadro', q.toFixed(0), 'ms'); }; const toque = async (x, y, t = 1500) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); };
  const A = 480 * 844 / 390;
  await foto('título'); await toque(240, 500, 2500); await foto('inicial'); for (let i = 0; i < 5; i++) await toque(240, 700, 400); await foto("inicial 2");
  await toque(428, A - 255, 1800); await foto('irmãos'); for (let i = 0; i < 6; i++) await toque(240, 60, 700); await foto('irmãos, depois das janelas');
  for (const i of [1, 3, 4, 2, 0]) { await toque(ABA(i), 150, 1100); await foto('aba ' + i); }
  await toque(56 + 92 * 3, A - 210, 900); await foto('olhar uma forma'); await toque(ABA(+quem), 150, 1000); await toque(356, A - 117, 1200); await foto('janela do mapa'); await toque(240, A / 2 + 140, 3000); await foto('mapa');
  await toque(91, A - 120, 500); await toque(200, 330, 700); await toque(240, A - 120, 500); await toque(120, 420, 700); await foto('poderes postos'); await toque(370, A - 37, 500); await p.waitForTimeout(9000); await foto('luta no mapa'); await p.waitForTimeout(6000); await foto('luta no mapa 2');
  console.log(errs.length ? errs.slice(0, 6).join('\n') : 'nenhum erro'); await b.close();
})();
