// As janelas de texto no navegador: jogador novo, conta, copiar e colar o progresso.
const { chromium } = require('playwright');
const url = process.argv[2], pasta = process.argv[3];
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const errs = []; let chamadas = [];
  const abre = async (save) => {
    const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, locale: 'pt-BR', permissions: ['clipboard-read', 'clipboard-write'] });
    const p = await cx.newPage();
    p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 300)); });
    await cx.route('**/*workers.dev/**', r => { const u = r.request().url(), c = r.request().postData() || ''; chamadas.push(u.split('.dev')[1] + ' ' + c.slice(0, 60));
      if (/conta\/criar/.test(u)) return r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ nome: JSON.parse(c).usuario, token: 'tok1', id: 'idx1' }) });
      return r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' }); });
    if (save) await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify(save));
    await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 }).catch(() => errs.push('não abriu'));
    await p.waitForTimeout(3500); const e = 390 / 480; p.toque = async (x, y, t = 700) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); }; return p;
  };
  // 1. jogador novo
  let p = await abre(null); await p.toque(240, 600, 2500); await p.screenshot({ path: pasta + '/j1.png' }); await p.toque(240, 600, 900); await p.toque(240, 600, 1500); await p.screenshot({ path: pasta + '/j2.png' });
  await p.context().close();
  // 2. com progresso e sem conta: a janela da conta abre sozinha
  const feitos = {}; for (let c = 1; c < 7; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  const save = { liberado: 7, feitos, fragmentos: 77, melhorias: { vida: 2 }, tutorial: true, idioma: 'pt', salvo_em: 9999999999, novidades: nov, notas_vistas: '9999', festa_vista: '2026', vistos: { larva: true }, bonus: {} };
  p = await abre(save); await p.toque(240, 600, 1800); await p.screenshot({ path: pasta + '/j3.png' });
  const texto = await p.evaluate(() => { const f = document.getElementById('kx-janela'); return f ? f.innerText.replace(/\n+/g, ' | ') : null; }); console.log('conta:', texto);
  if (texto) { await p.fill('#kx-janela input >> nth=0', 'ZeTeste'); await p.fill('#kx-janela input >> nth=1', 'segredo1'); await p.click('text=Criar conta'); await p.waitForTimeout(1800); await p.screenshot({ path: pasta + '/j4.png' }); }
  console.log('chamadas:', chamadas.filter(x => /conta/.test(x)).join(' ; ')); await p.toque(240, 760, 800);
  // 3. copiar
  const altL = 797 / 390 * 480; await p.toque(440, altL - 40, 900); await p.screenshot({ path: pasta + '/j5.png' });
  await p.toque(129, 362 + 8 + 54 + 8 + 23 + 4, 1200); await p.screenshot({ path: pasta + '/j6.png' });
  const cod = await p.evaluate(() => { const t = document.querySelector('#kx-janela textarea'); return t ? t.value : null; });
  if (cod) { await p.click('text=Copiar'); await p.waitForTimeout(400); console.log('copiado igual:', (await p.evaluate(() => navigator.clipboard.readText())) === cod, cod.length, 'botão:', await p.evaluate(() => [...document.querySelectorAll('#kx-janela button')].map(b => b.textContent).join('/'))); await p.click('text=Fechar'); await p.waitForTimeout(500); } else console.log('não achei a janela de copiar');
  // 4. colar noutro celular
  await p.context().close(); p = await abre({ ...save, liberado: 2, feitos: { 1: true }, fragmentos: 1, conta_em: 9999999999, conta_cap: 1 }); await p.toque(240, 600, 1500); await p.screenshot({ path: pasta + '/j7.png' });
  await p.evaluate(() => { const f = document.getElementById('kx-janela'); if (f) [...f.querySelectorAll('button')].pop().click(); }); await p.waitForTimeout(600);
  await p.toque(440, altL - 40, 900); await p.toque(351, 362 + 8 + 54 + 8 + 23 + 4, 1000); const ha = await p.evaluate(() => !!document.querySelector('#kx-janela input')); console.log('janela de colar:', ha);
  if (ha && cod) { await p.fill('#kx-janela input', cod); await p.screenshot({ path: pasta + '/j8.png' }); await p.press('#kx-janela input', 'Enter'); await p.waitForTimeout(900); await p.screenshot({ path: pasta + '/j9.png' }); }
  console.log(errs.length ? errs.slice(0, 12).join('\n') : 'nenhum erro'); await b.close();
})();
