// Kravenox Plataforma: abre sem internet e não baixa duas vezes a mesma coisa. A página e os .js vêm da internet quando dá (2,5 s de prazo); arte e som ficam guardados.
const V = 'VERSAO_AQUI', FIXO = 'kx-plat-arte-' + V, PAG = 'kx-plat-pagina-' + V, P = ['./', 'index.html', 'base.js', 'mundo.js', 'jogo.js', 'manifest.webmanifest'];
self.addEventListener('install', e => { e.waitUntil(caches.open(PAG).then(c => Promise.all(P.map(u => fetch(u, { cache: 'no-store' }).then(r => r.ok && c.put(u, r)).catch(() => { }))))); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('kx-plat-') && k !== FIXO && k !== PAG) await caches.delete(k); await self.clients.claim(); })()));
const prazo = (p, ms) => Promise.race([p, new Promise(r => setTimeout(() => r(null), ms))]);
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return; const pag = e.request.mode === 'navigate' || /\.(js|html|webmanifest)$/.test(u.pathname) || u.pathname.endsWith('/');
  if (pag) e.respondWith((async () => { const c = await caches.open(PAG), v = await c.match(e.request, { ignoreSearch: true }), n = fetch(e.request, { cache: 'no-store' }).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => null); return (v ? await prazo(n, 2500) : await n) || v || (await c.match('index.html')) || Response.error(); })());
  else e.respondWith((async () => { const c = await caches.open(FIXO), v = await c.match(e.request, { ignoreSearch: true }); if (v) return v; const r = await fetch(e.request); if (r.ok && r.status === 200) c.put(e.request, r.clone()); return r; })());
});
