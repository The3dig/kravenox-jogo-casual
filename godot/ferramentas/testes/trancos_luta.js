// Quanto a tela trava ao começar um capítulo e no meio da luta, num celular lento simulado. URL ROTULO
const { chromium } = require('playwright'); const [, , url, rotulo] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, locale: 'pt-BR' }); const p = await cx.newPage(); const errs = [];
  p.on('console', m => { if (/SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }));
  const feitos = {}; for (let c = 1; c < 45; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  const q = n => ({ id: ['garras', 'espinhos', 'raio', 'esmagamento'][n % 4], nv: 3, lend: false }), quadros = Array.from({ length: 14 }, (_, i) => q(i));
  await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify({ liberado: 45, feitos, fragmentos: 0, melhorias: { vida: 20, forca: 10, defesa: 5 }, tutorial: true, idioma: 'pt', salvo_em: 9999999999, novidades: nov, notas_vistas: '9999', festa_vista: '2026', vistos: {}, bonus: {}, conta_em: 9999999999, conta_cap: 99, instalar_visto: true, paginas: { 11: true, 12: true }, temp_vista: 99 }));
  await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 });
  const cdp = await cx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.evaluate(() => { window.q = []; let u = performance.now(); const f = () => { const a = performance.now(); window.q.push(a - u); u = a; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const e = 390 / 480, alt = 797 / 390 * 480, toque = async (x, y, t) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); };
  const mede = async (nome, f) => { await p.evaluate(() => { window.q = []; }); await f(); const v = (await p.evaluate(() => window.q)).sort((a, b) => b - a); console.log(`${rotulo} ${nome}: piores quadros ${v.slice(0, 4).map(Math.round).join(', ')} ms · médio ${Math.round(v.reduce((s, x) => s + x, 0) / v.length)} ms`); };
  await p.waitForTimeout(5000); await toque(240, 600, 2500);
  await mede('Começar o capítulo', async () => { await toque(240, alt * 0.826, 6000); });
  await p.screenshot({ path: '/tmp/kxweb/tl_' + rotulo + '.png' }); console.log(errs.length ? errs[0] : 'nenhum erro'); await b.close();
})();
