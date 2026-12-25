// As conversas no navegador, como num iPhone:  node conversas_web.js URL PASTA [en]
// 1) quem é novo: abertura, página do mundo 1, conversa do capítulo 1 e a primeira loja; 2) quem está no capítulo 21: a conversa inteira, a luta e as Crônicas.
const { chromium } = require('playwright'); const [, , url, pasta, lingua = 'pt'] = process.argv; require('fs').mkdirSync(pasta, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }), errs = [], e = 390 / 480, A = 480 * 844 / 390;
  const abre = async salvo => {
    const cx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, locale: lingua === 'en' ? 'en-US' : 'pt-BR' }), p = await cx.newPage();
    p.on('pageerror', x => errs.push('PAGE ' + x.message)); p.on('console', m => { if (/SCRIPT ERROR|USER ERROR|Invalid (call|access|operands)/.test(m.text())) errs.push(m.text().slice(0, 200)); });
    await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' })); if (salvo) await p.addInitScript(s => { if (!localStorage.getItem('kx_progresso')) localStorage.setItem('kx_progresso', s); }, JSON.stringify(salvo));
    await p.goto(url); await p.waitForFunction(() => !document.getElementById('status'), null, { timeout: 60000 }); await p.waitForTimeout(3000); return p;
  };
  const toque = async (p, x, y, espera = 900) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(espera); }, foto = (p, n) => p.screenshot({ path: `${pasta}/${n}.png` });
  let p = await abre(null); await foto(p, '1-0'); for (let i = 1; i <= 12; i++) { await toque(p, 240, 560, 1300); await foto(p, '1-' + String(i).padStart(2, '0')); } await p.close();
  const feitos = {}; for (let c = 1; c < 21; c++) feitos[c] = true; const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  p = await abre({ liberado: 21, feitos, novidades: nov, tutorial: true, fragmentos: 60, idioma: lingua, paginas: { m6: true }, irmaos_ini: true, irmaos_ini2: true, irmaos: { thornox: { m: 1, f: 3 }, lyra: { m: 1, f: 3 }, seraphyne: { m: 1, f: 3 } }, notas_vistas: 'x', conta_pedida: true, melhorias: { vida: 3, forca: 3 } });
  await foto(p, '2-0'); for (let i = 1; i <= 16; i++) { await toque(p, i < 6 ? 240 : 240, i < 6 ? 640 : 560, 1100); await foto(p, '2-' + String(i).padStart(2, '0')); } await p.close();
  console.log(errs.length ? errs.slice(0, 6).join('\n') : 'nenhum erro'); await b.close();
})().catch(x => { console.error('FALHOU', x.message.slice(0, 300)); process.exit(1); });
