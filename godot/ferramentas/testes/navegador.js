// Abre o jogo como um iPhone, joga um pouco, confere erros, música, memória e o modo sem internet.
const { chromium } = require('playwright');
const url = process.argv[2], pasta = process.argv[3] || '/tmp/kxweb';
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, locale: 'pt-BR' });
  const p = await cx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 300)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }));
  const feitos = {}; for (let c = 1; c < 22; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify({ liberado: 22, feitos, fragmentos: 240, melhorias: { vida: 6, forca: 6, essencia: 5 }, tutorial: true, conta: 'zzteste', token: 'x', idioma: 'pt', salvo_em: 9999999999, novidades: nov, vistos: { larva: true, esfera: true }, bonus: {} }));
  const t0 = Date.now(); await p.goto(url);
  await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 }).catch(() => errs.push('não abriu em 40 s'));
  console.log('abriu em', ((Date.now() - t0) / 1000).toFixed(1), 's'); await p.waitForTimeout(2500); await p.screenshot({ path: pasta + '/w1.png' });
  const e = 390 / 480, toque = async (x, y, t = 700) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); };
  await toque(240, 600, 1500); for (let i = 0; i < 4; i++) await toque(240, 700, 500);
  await p.screenshot({ path: pasta + '/w2.png' });
  console.log('música', JSON.stringify(await p.evaluate(() => window.kxMus.estado())), 'aquecida', JSON.stringify(await p.evaluate(() => performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) + ' MB js' : '')));
  console.log('ALT lógico', await p.evaluate(() => innerHeight / innerWidth * 480));
  const caches1 = await p.evaluate(async () => { const r = []; for (const k of await caches.keys()) { const c = await caches.open(k); for (const q of await c.keys()) r.push(q.url.split('/').pop()); } return r; });
  console.log('guardados', caches1.length, caches1.filter(x => x.startsWith('mus')).length, 'músicas');
  // recarrega sem internet
  await cx.setOffline(true); const errs2 = errs.length; await p.reload().catch(x => errs.push('reload ' + x.message)); await p.waitForTimeout(7000); await toque(240, 600, 1500);
  await p.screenshot({ path: pasta + '/w3.png' }); console.log('sem internet: música', JSON.stringify(await p.evaluate(() => window.kxMus ? window.kxMus.estado() : null)), 'erros novos', errs.length - errs2);
  console.log(errs.length ? errs.slice(0, 12).join('\n') : 'nenhum erro'); await b.close();
})();
