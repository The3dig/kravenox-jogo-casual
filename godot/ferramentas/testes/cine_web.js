// Abertura animada no navegador, como num iPhone (som só depois do toque): a cena anda junto com a trilha?
// node cine_web.js URL PASTA [novo]
const { chromium } = require('playwright'); const [, , url, pasta, novo] = process.argv; require('fs').mkdirSync(pasta, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=user-gesture-required', '--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: 390, height: 797 }, hasTouch: true, isMobile: true, locale: 'pt-BR' }); const p = await cx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }));
  const feitos = {}; for (let c = 1; c < 22; c++) feitos[c] = true;
  if (!novo) await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify({ liberado: 22, feitos, fragmentos: 240, melhorias: { vida: 6 }, tutorial: true, conta: 'zzteste', token: 'x', notas_vistas: '2099' }));
  const abre = async () => { await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 }); await p.waitForTimeout(5000); };
  await abre(); await p.screenshot({ path: pasta + '/titulo.png' }); const t0 = Date.now(); await p.touchscreen.tap(195, 420);
  const l = []; let k = 0;
  while (Date.now() - t0 < 24000) {
    const a = await p.evaluate(() => ({ p: +window.kxMus.posicao().toFixed(2), ...window.kxMus.estado() })); const r = ((Date.now() - t0) / 1000);
    await p.screenshot({ path: pasta + '/' + String(k).padStart(3, '0') + '.png' }); l.push(r.toFixed(2) + 's trilha ' + a.p + ' ' + a.nome + ' ' + a.contexto); k++; await p.waitForTimeout(450);
  }
  console.log(l.filter((x, i) => i % 3 === 0 || i > l.length - 3).join('\n')); console.log('no fim:', JSON.stringify(await p.evaluate(() => window.kxMus.estado())));
  await abre(); await p.screenshot({ path: pasta + '/de-novo.png' }); await p.touchscreen.tap(195, 420); await p.waitForTimeout(1800); await p.screenshot({ path: pasta + '/direto.png' }); console.log('2ª vez, música:', JSON.stringify(await p.evaluate(() => window.kxMus.estado())));
  console.log(errs.length ? errs.slice(0, 6).join('\n') : 'nenhum erro'); await b.close();
})();
