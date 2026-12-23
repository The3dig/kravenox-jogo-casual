// Instalar como aplicativo: o manifesto vale para o Chrome? As janelas do Android e do iPhone aparecem certas?
const { chromium } = require('playwright'); const [, , url, pasta] = process.argv;
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1';
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }); const errs = [];
  const feitos = {}; for (let c = 1; c < 9; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  const abre = async (nome, ua, extra, chrome) => {
    const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, locale: 'pt-BR', ...(ua ? { userAgent: ua } : {}) }); const p = await cx.newPage();
    p.on('pageerror', e => errs.push(nome + ' PAGE ' + e.message)); p.on('console', m => { if (/SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(nome + ' ' + m.text().slice(0, 200)); });
    await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }));
    await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify({ liberado: 9, feitos, fragmentos: 77, melhorias: { vida: 4 }, tutorial: true, idioma: 'pt', salvo_em: 9999999999, novidades: nov, notas_vistas: '9999', festa_vista: '2026', vistos: {}, bonus: {}, conta_em: 9999999999, conta_cap: 99, ...extra }));
    await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 }); await p.waitForTimeout(3600);
    if (chrome) await p.evaluate(() => { const e = new Event('beforeinstallprompt', { cancelable: true }); e.prompt = () => { window.pediu = (window.pediu || 0) + 1; window.ok({ outcome: 'accepted' }); }; e.userChoice = new Promise(r => { window.ok = r; }); window.dispatchEvent(e); });
    const e = 390 / 480; p.toque = async (x, y, t = 900) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); }; p.janela = () => p.evaluate(() => { const f = document.getElementById('kx-janela'); return f ? f.innerText.replace(/\n+/g, ' | ') : null; }); return p;
  };
  const alt = 797 / 390 * 480; let p;
  if (process.argv[4] === 'chrome') {
    p = await abre('android', null, {}, true); const cdp = await p.context().newCDPSession(p); const m = await cdp.send('Page.getAppManifest'); const er = await cdp.send('Page.getInstallabilityErrors');
    console.log('manifesto:', m.url.split('/').pop(), 'erros', m.errors.length, '· impede instalar:', er.installabilityErrors.map(x => x.errorId).join(',') || 'nada');
    await p.toque(240, 600, 1600); console.log('android, sugestão no início:', await p.janela()); await p.screenshot({ path: pasta + '/i1.png' }); await p.click('#kx-janela button:has-text("Instalar")'); await p.waitForTimeout(900); console.log('chamou o Chrome:', await p.evaluate(() => window.pediu)); await p.screenshot({ path: pasta + '/i2.png' });
  } else {
    p = await abre('iphone', IPHONE, {}); await p.toque(240, 600, 1500); console.log('iphone sem conta, no início:', await p.janela()); await p.toque(440, alt - 40, 1100); await p.screenshot({ path: pasta + '/i3.png' }); await p.toque(240, alt - 114, 1000); console.log('iphone sem conta:', await p.janela()); await p.screenshot({ path: pasta + '/i4.png' }); await p.context().close();
    p = await abre('iphone2', IPHONE, { conta: 'Ludi', token: 'x' }); await p.toque(240, 600, 1700); console.log('iphone com conta, no início:', await p.janela()); await p.screenshot({ path: pasta + '/i5.png' });
  }
  console.log(errs.length ? errs.slice(0, 8).join('\n') : 'nenhum erro'); await b.close();
})();
