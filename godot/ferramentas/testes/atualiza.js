// Quem já joga a versão antiga: abre a antiga, joga, fecha; o site troca para a nova; abre de novo.
// Confere em quantas aberturas a nova aparece e se o progresso continua igual.
const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const [, , velha, nova, saida] = process.argv; let raiz = velha; const PORTA = 8790;
const tipos = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png', '.m4a': 'audio/mp4', '.json': 'application/json' };
const srv = http.createServer((q, r) => { let f = decodeURIComponent(q.url.split('?')[0]).replace('/quadros/', '/'); if (f.endsWith('/')) f += 'index.html'; const c = path.join(raiz, f); if (!fs.existsSync(c)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': tipos[path.extname(c)] || 'application/octet-stream', 'cache-control': 'max-age=600' }); fs.createReadStream(c).pipe(r); });
(async () => {
  await new Promise(k => srv.listen(PORTA, '127.0.0.1', k)); const url = `http://127.0.0.1:${PORTA}/quadros/`;
  const perfil = fs.mkdtempSync('/tmp/kxup-');
  const abre = async () => { const cx = await chromium.launchPersistentContext(perfil, { args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'], viewport: { width: 390, height: 797 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, locale: 'pt-BR' }); await cx.route('**/*workers.dev/**', r => r.fulfill({ status: 200, contentType: 'application/json', body: '{"erro":"sem internet"}' })); return cx; };
  const feitos = {}; for (let c = 1; c < 7; c++) feitos[c] = true;
  const save = JSON.stringify({ liberado: 7, feitos, fragmentos: 51, melhorias: { vida: 6, forca: 5, essencia: 4 }, tutorial: true, conta: 'zzteste', token: 'x', idioma: 'pt', salvo_em: 1790000000, vistos: { larva: true }, compras: { skin_gelo: 'bau' }, skin: 'gelo', bonus: { 3: true } });
  const erros = []; let n = 0;
  const visita = async (rotulo, planta) => {
    const cx = await abre(); const p = cx.pages()[0] || await cx.newPage(); p.on('pageerror', e => erros.push(rotulo + ' PAGE ' + e.message)); p.on('console', m => { if (/SCRIPT ERROR|USER ERROR/.test(m.text()) || (m.type() === 'error' && !/404|ERR_/.test(m.text()))) erros.push(rotulo + ' ' + m.text().slice(0, 200)); });
    if (planta) { await p.goto(url + 'sw.js'); await p.evaluate(s => localStorage.setItem('kx_progresso', s), save); }
    const t = Date.now(); await p.goto(url); await p.waitForFunction(() => { const s = document.getElementById('status'); return !s || getComputedStyle(s).display === 'none' || s.style.visibility === 'hidden'; }, null, { timeout: 30000 }).catch(() => erros.push(rotulo + ' não abriu'));
    const t1 = ((Date.now() - t) / 1000).toFixed(1); await p.waitForTimeout(2500); for (const y of [488, 520]) { await p.touchscreen.tap(195, y); await p.waitForTimeout(900); }
    await p.waitForTimeout(3500); await p.screenshot({ path: `${saida}/up${++n}.png` });
    const pck = await p.evaluate(() => performance.getEntriesByType('resource').map(e => e.name.split('/').pop()).filter(x => /pck|wasm/.test(x)).join(' '));
    const d = await p.evaluate(() => { try { return JSON.parse(localStorage.getItem('kx_progresso')); } catch (e) { return {}; } });
    console.log(`${rotulo}: abriu em ${t1} s · ${pck} · cap ${d.liberado} · frag ${d.fragmentos} · skin ${d.skin} · vida ${d.melhorias && d.melhorias.vida} · conta ${d.conta} · guardados ${await p.evaluate(async () => { let q = 0; for (const k of await caches.keys()) q += (await (await caches.open(k)).keys()).length; return (await caches.keys()).join(',') + ' ' + q; })}`);
    await cx.close();
  };
  await visita('antiga 1', true); await visita('antiga 2'); raiz = nova; await visita('nova 1'); await visita('nova 2');
  console.log(erros.length ? erros.slice(0, 12).join('\n') : 'nenhum erro'); srv.close(); process.exit(0);
})();
