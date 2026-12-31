const CACHE_NAME = 'mtg-recorder-20261231-195918';
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon-192.png',
  './icon-512.png'
];

// Cache the whole deck library up front so it works offline. A missing deck
// must not block the install, so failures here are ignored.
async function cacheDecks(cache) {
  try {
    await cache.add('./decks/index.json');
    await cache.add('./decks/best-of-3.json').catch(() => {}); // optional
    const paths = await (await cache.match('./decks/index.json')).json();
    await Promise.allSettled(paths.map(p =>
      cache.add('./decks/' + p.split('/').map(encodeURIComponent).join('/'))));
  } catch (e) { /* no deck library */ }
}

// Install: cache all assets
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(async cache => {
      await cache.addAll(ASSETS);
      await cacheDecks(cache);
    })
  );
  self.skipWaiting();
});

// Activate: clean old caches
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys =>
      Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))
    )
  );
  self.clients.claim();
});

// Fetch
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);

  // Deck library: network-first so new/edited decks show up, cached copy when offline
  if (url.origin === location.origin && url.pathname.includes('/decks/')) {
    event.respondWith(
      fetch(event.request).then(response => {
        if (response.status === 200) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      }).catch(() => caches.match(event.request))
    );
    return;
  }

  // Matchup notes for "What would they do?" change often: never keep a copy
  if (url.pathname.endsWith('/opponent_brains.json')) return;

  // Everything else: cache-first (offline use)
  event.respondWith(
    caches.match(event.request).then(cached => {
      if (cached) return cached;
      return fetch(event.request).then(response => {
        if (response.status === 200) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      });
    }).catch(() => {
      if (event.request.mode === 'navigate') {
        return caches.match('./index.html');
      }
    })
  );
});
