// A loja no navegador, como num iPhone:  node loja_web.js URL PASTA [pt|en] [vezes mais lento]
// Passa pelas cinco abas, rola, abre fichas, vê o Passe e a história em sequência. Diz os erros e o pior quadro de cada passo.
const { chromium } = require('playwright'); const [, , url, pasta, lingua = 'pt', lento = '1'] = process.argv; require('fs').mkdirSync(pasta, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }), errs = [], e = 390 / 480, A = 480 * 844 / 390;
  const cx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, locale: lingua === 'en' ? 'en-US' : 'pt-BR' }), p = await cx.newPage();
  p.on('pageerror', x => errs.push('PAGE ' + x.message)); p.on('console', m => { if (/SCRIPT ERROR|USER ERROR|Invalid (call|access|operands)/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' })); const feitos = {}, nov = {}, compras = {}; for (let c = 1; c < 21; c++) feitos[c] = true; for (const s of ['gelo', 'prata', 'magma', 'lenda']) compras['skin_' + s] = 'codigo';
  for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos', 'irmaos', 'memorias']) nov[n] = true;
  const salvo = { liberado: 21, feitos, compras, skin: 'prata', novidades: nov, tutorial: true, fragmentos: 60, idioma: lingua, irmaos_ini: true, irmaos_ini2: true, notas_vistas: '9999', convite_historia: true, conta: 'zz', token: 'x', irmaos: { thornox: { m: 1, f: 3 } }, irmao: 'thornox', cine: 99, festa_vista: 2026 };
  await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify(salvo));
  await p.goto(url); await p.waitForFunction(() => !document.getElementById('status'), null, { timeout: 60000 }); await p.waitForTimeout(2500); let n = 0;
  if (+lento > 1) await (await cx.newCDPSession(p)).send('Emulation.setCPUThrottlingRate', { rate: +lento });
  await p.evaluate(() => { window.pior = 0; let u = performance.now(); const f = () => { const a = performance.now(); window.pior = Math.max(window.pior, a - u); u = a; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const passo = async (nome, faz, espera = 900) => { await p.evaluate(() => { window.pior = 0; }); await faz(); await p.waitForTimeout(espera); console.log(`${lingua} ${nome}: pior quadro ${Math.round(await p.evaluate(() => window.pior))} ms`); await p.screenshot({ path: `${pasta}/${String(++n).padStart(2, '0')}-${nome}.png` }); };
  const toque = (x, y) => () => p.touchscreen.tap(x * e, y * e), arrasta = dy => async () => { const s = await cx.newCDPSession(p); const y0 = dy < 0 ? 640 : 300; await s.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 195, y: y0 }] }); for (let k = 1; k <= 8; k++) { await s.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: 195, y: y0 + dy * k / 8 }] }); await p.waitForTimeout(16); } await s.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); };
  for (let i = 0; i < 3; i++) await toque(240, 600)().then(() => p.waitForTimeout(900));      // a abertura e o que estiver na frente
  await passo('inicio', toque(240, 300)); await passo('vitrine', toque(270, 38), 1500); await passo('vitrine-rolada', arrasta(-300));
  await passo('skins', toque(145, 141), 1800); await passo('skins-roladas', arrasta(-360)); await passo('skins-fim', arrasta(-360)); await passo('familia', toque(237, 141), 1200); await passo('mascotes', toque(329, 141), 1200); await passo('ficha-mascote', toque(80, 260), 1200); await passo('voltar', toque(34, 34)); await passo('mais', toque(421, 141), 1200);
  await passo('sai', toque(34, 34)); await passo('passe', toque(360, 114), 1500); await passo('sai2', toque(34, 34)); await b.close();
  console.log(errs.length ? errs.slice(0, 6).join('\n') : 'nenhum erro');
})().catch(x => { console.error('FALHOU', x.message.slice(0, 300)); process.exit(1); });
