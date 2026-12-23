// Quanto a tela trava ao abrir cada lugar pela primeira vez, num celular lento simulado (processador 4 vezes mais lento).
const { chromium } = require('playwright'); const [, , url, rotulo] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, locale: 'pt-BR' }); const p = await cx.newPage();
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }));
  const feitos = {}; for (let c = 1; c < 30; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  const compras = {}; for (const s of ['gelo', 'ouro', 'sombrio', 'brasa', 'pioneiro', 'lenda', 'pesadelo', 'abissal', 'soberano', 'musgo', 'prata', 'estelar', 'forja', 'cisma', 'rubro', 'obsidiana', 'aurora', 'eclipse', 'magma', 'essencia', 'galaxia', 'natal']) compras['skin_' + s] = 'bau';
  await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify({ liberado: 30, feitos, fragmentos: 240, melhorias: { vida: 6, forca: 6 }, tutorial: true, conta: 'zz', token: 'x', idioma: 'pt', salvo_em: 9999999999, novidades: nov, notas_vistas: '9999', festa_vista: '2026', compras, vistos: { larva: true, esfera: true, verme: true, sentinela: true }, bonus: {} }));
  await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 });
  const cdp = await cx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.evaluate(() => { window.pior = 0; let u = performance.now(); const f = () => { const a = performance.now(); window.pior = Math.max(window.pior, a - u); u = a; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const e = 390 / 480, alt = 797 / 390 * 480; await p.waitForTimeout(5000);
  const mede = async (nome, x, y, t = 1600) => { await p.evaluate(() => { window.pior = 0; }); await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); console.log(`${rotulo} ${nome}: pior quadro ${Math.round(await p.evaluate(() => window.pior))} ms`); };
  await mede('início', 240, 600, 2500); await mede('Kravenox', 48, 46); await mede('Skins', 49, 405, 3000); await p.touchscreen.tap(34 * e, 34 * e); await p.waitForTimeout(900); await mede('Loja', 270, 38, 2500);
  await mede('Melhorias', 40, alt - 40); await mede('Acampamento', 120, alt - 40); await mede('Modos', 280, alt - 40); await mede('Mundos', 360, alt - 40); await b.close();
})();
