// Filma a tela de carregamento virando a tela de título: a barra continua? alguma coisa pula?
// node carrega.js URL PASTA [largura altura topo baixo] [idioma]
const { chromium } = require('playwright'); const [, , url, pasta, L = 430, A = 932, T = 59, B = 34, lg = 'pt-BR'] = process.argv; require('fs').mkdirSync(pasta, { recursive: true });
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const cx = await b.newContext({ viewport: { width: +L, height: +A }, hasTouch: true, isMobile: +L < 700, locale: lg }); const p = await cx.newPage(); const errs = [];
  p.on('pageerror', e => errs.push('PAGE ' + e.message)); p.on('console', m => { if (m.type() === 'error' || /SCRIPT ERROR|USER ERROR/.test(m.text())) errs.push(m.text().slice(0, 200)); });
  await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{}' }));
  await p.addInitScript(() => localStorage.setItem('kx_progresso', JSON.stringify({ liberado: 9, feitos: { 1: true, 2: true, 3: true }, fragmentos: 5, melhorias: {}, skin: 'galaxia', compras: { skin_galaxia: 'bau' }, cine: 1, conta: 'zz', token: 'x' })));
  const c = await cx.newCDPSession(p); await c.send('Emulation.setSafeAreaInsetsOverride', { insets: { top: +T, topMax: +T, bottom: +B, bottomMax: +B } }).catch(e => console.log('sem entalhe:', e.message.slice(0, 80)));
  const t0 = Date.now(); p.goto(url).catch(() => {}); let n = 0, jogo = 0; const l = [];
  while (Date.now() - t0 < 30000) {
    const r = await p.evaluate(() => { const s = document.getElementById('status'); return { b: window.kxBarra ? +window.kxBarra().toFixed(2) : -1, o: s ? +getComputedStyle(s).opacity : -1 }; }).catch(() => ({ b: -2, o: -2 }));
    if (r.b >= 0) { await p.screenshot({ path: `${pasta}/${String(n).padStart(3, '0')}.png` }).catch(() => {}); l.push(`${((Date.now() - t0) / 1000).toFixed(2)}s barra ${r.b} véu ${r.o}`); n++; }
    if (r.o === -1 && r.b >= 0 && ++jogo > 8) break; await p.waitForTimeout(r.o < 1 ? 20 : 120);
  }
  console.log(l.join(' | ')); console.log(n, 'fotos ·', errs.length ? errs.slice(0, 5).join('\n') : 'nenhum erro'); await b.close();
})();
