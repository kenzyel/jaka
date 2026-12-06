/* JAKA PWA Service Worker — safe network-first shell with zero API/media interception */
const CACHE_NAME = 'jaka-shell-v1';
const SHELL_ASSETS = [
  '/assets/logo-app.png',
  '/assets/icon-192.png',
  '/assets/icon-512.png',
  '/assets/local-video-logo.svg',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => cache.addAll(SHELL_ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Never intercept API calls, uploads, or media streams
  if (
    url.pathname.startsWith('/api/') ||
    url.pathname.startsWith('/media-vault/') ||
    url.pathname.startsWith('/output/') ||
    url.pathname.startsWith('/brand-assets/')
  ) {
    return;
  }
  event.respondWith(
    fetch(req).catch(() => caches.match(req))
  );
});
