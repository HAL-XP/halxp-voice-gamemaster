/* The table as an installed app (Alex, 17 Dec 2026: « On peut supporter le web app pour installer ? »). Nothing is cached: the screens'
   code changes often and is always fetched fresh (web/ is served live). Only a small page answers when the network is gone, instead of
   the browser's own error. */
const OFFLINE = "/static/offline.html";
self.addEventListener("install", e => { e.waitUntil(caches.open("mj-offline").then(c => c.add(OFFLINE))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(self.clients.claim()); });
self.addEventListener("fetch", e => {
  if (e.request.mode !== "navigate") return;          // everything else goes to the network as usual
  e.respondWith(fetch(e.request).catch(() => caches.match(OFFLINE)));
});
