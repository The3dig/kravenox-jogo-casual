// Kravenox Plataforma no aparelho: abre na hora pela cópia guardada, com ou sem internet. Quando sai versão nova, ela é baixada inteira por trás e só então troca.
// CODIGO troca todo de uma vez; em ARTE cada arquivo leva a marca do que tem dentro: o que não mudou nunca é baixado de novo.
const V = 'VERSAO_AQUI', CODIGO = [/*CODIGO_AQUI*/], ARTE = {/*ARTE_AQUI*/}, PAG = 'kx-plat-pagina-' + V, FIXO = 'kx-plat-arte', RAIZ = new URL('./', location.href);
const nome = u => decodeURIComponent(u.pathname.startsWith(RAIZ.pathname) ? u.pathname.slice(RAIZ.pathname.length) : ''), chave = n => new URL(n + '?h=' + ARTE[n], RAIZ).href;
self.addEventListener('install', e => { e.waitUntil((async () => { const c = await caches.open(PAG); await Promise.all(CODIGO.map(async n => { const r = await fetch(new URL(n + '?v=' + V, RAIZ), { cache: 'no-store' }); if (!r.ok) throw new Error(n); await c.put(new URL(n, RAIZ).href, r); })); await self.skipWaiting(); })()); });
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if ((k.startsWith('kx-plat-') && k !== PAG && k !== FIXO) || k.startsWith('kravenox-plataforma-')) await caches.delete(k);
  const c = await caches.open(FIXO), bons = new Set(Object.keys(ARTE).map(chave)); for (const q of await c.keys()) if (!bons.has(q.url)) await c.delete(q); await self.clients.claim();
})()));
async function arte(n) { const c = await caches.open(FIXO), k = chave(n), v = await c.match(k); if (v) return v; const r = await fetch(k); if (r.ok && r.status === 200) await c.put(k, r.clone()); return r; }
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin || !u.pathname.startsWith(RAIZ.pathname)) return; const n = nome(u);
  if (n === '__versao') { e.respondWith(new Response(V)); return; } if (n === 'version.json') return;
  if (n === '' || CODIGO.includes(n)) e.respondWith((async () => { const c = await caches.open(PAG); return (await c.match(new URL(n || 'index.html', RAIZ).href)) || fetch(e.request); })()); else if (ARTE[n]) e.respondWith(arte(n));
});
// a página pede para guardar o que falta, uma coisa por vez, para a fase abrir sem internet
self.addEventListener('message', e => { const l = e.data && e.data.guarda; if (l) e.waitUntil((async () => { for (const n in ARTE) if (l.some(p => n.startsWith(p))) { try { await arte(n); } catch (x) { return; } } })()); });
