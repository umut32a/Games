// Alter Hub-Worker: entfernt sich selbst und seine Caches.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("spiele-")).map(k => caches.delete(k))))
    .then(() => self.registration.unregister()));
});
