// Celular novo: "Já tenho conta" na abertura, progresso alto chega da nuvem, e a tela Melhorias abre inteira.
const { chromium } = require('playwright'); const [, , url, pasta] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] }); const errs = [];
  const cx = await b.newContext({ viewport: { width: 390, height: 797 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, locale: 'pt-BR' }); const p = await cx.newPage();
  p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  const feitos = {}, max = { vida: 20, essencia: 20, forca: 20, passo: 5, sorte: 2, defesa: 10, critico: 10, maestria: 6 }; for (let c = 1; c <= 60; c++) feitos[c] = true;
  const nov = {}; for (const n of ['bencaos', 'sinergias', 'encruzilhada', 'acampamento', 'furia', 'elites', 'terreno', 'abismo', 'desafio', 'modos', 'pesadelo', 'pactos']) nov[n] = true;
  const nuvem = JSON.stringify({ liberado: 61, feitos, fragmentos: 1500, melhorias: max, vistos: {}, bonus: {}, tutorial: true, novidades: nov, notas_vistas: '9999', festa_vista: '2026', salvo_em: 1790000000 });
  let senha = 0; await cx.route('**/*workers.dev/**', r => { const u = r.request().url(), c = JSON.parse(r.request().postData() || '{}'); const ok = o => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(o) });
    if (/conta\/entrar/.test(u)) return c.senha === 'certa123' ? ok({ nome: 'Ludi', token: 't', id: 'idL' }) : (senha++, ok({ erro: 'Usuário ou senha errados.' }));
    if (/save\/carregar/.test(u)) return ok({ save: nuvem }); return ok({ erro: 'sem internet' }); });
  await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 40000 }); await p.waitForTimeout(4500);
  const e = 390 / 480, alt = 797 / 390 * 480, toque = async (x, y, t = 900) => { await p.touchscreen.tap(x * e, y * e); await p.waitForTimeout(t); };
  for (const s of ['errada', 'certa123']) { await toque(240, alt - 70, 900); await p.fill('#kx-janela input >> nth=0', 'Ludi'); await p.fill('#kx-janela input >> nth=1', s); await p.click('#kx-janela button:has-text("Entrar")'); await p.waitForTimeout(1500); await p.screenshot({ path: `${pasta}/n${s === 'errada' ? 1 : 2}.png` }); await toque(240, alt / 2, 700); }
  await toque(240, alt / 2, 2200); await p.screenshot({ path: pasta + '/n3.png' }); await toque(40, alt - 40, 1300); await p.screenshot({ path: pasta + '/n4.png' });
  const sv = await p.evaluate(() => JSON.parse(localStorage.getItem('kx_progresso') || '{}')); console.log('senha errada recusada:', senha === 1, '· progresso: cap', sv.liberado, 'frag', sv.fragmentos, 'maestria', sv.melhorias && sv.melhorias.maestria, 'conta', sv.conta);
  console.log(errs.length ? errs.slice(0, 8).join('\n') : 'nenhum erro'); await b.close();
})();
