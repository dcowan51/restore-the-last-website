// Caches the offline scorer so it opens with no signal. Bump comes from the page hash: 96923790
const C = 'uss-scorer-96923790';
self.addEventListener('install', e => { e.waitUntil(caches.open(C).then(c => Promise.allSettled(['./', './index.html', './manifest.webmanifest'].map(u => c.add(u)))).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  // network first (fresh bracket when online), cache when offline
  e.respondWith(fetch(e.request).then(r => { const cp = r.clone(); caches.open(C).then(c => c.put(e.request, cp)); return r; }).catch(() => caches.match(e.request, {ignoreSearch: true}).then(r => r || caches.match('./') || caches.match('./index.html')).then(r => r || caches.match('./index.html'))));
});
