// App-Dateien: Netz zuerst (immer aktuell), offline aus dem Cache.
// Daten (9 MB): Cache zuerst, damit nur einmal geladen wird. Bei neuen Daten DATA-Version erhöhen.
const APP = "galaxie-app-v1", DATA = "galaxie-data-v1";
const SHELL = ["./", "index.html", "manifest.webmanifest", "icon-180.png", "icon-192.png", "icon-512.png"];
const DATAFILES = ["data/words.txt", "data/aliases.txt", "data/puzzles.json", "data/families.txt", "data/vec.bin"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(APP).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("galaxie-") && k !== APP && k !== DATA).map(k => caches.delete(k))))
    .then(() => self.clients.claim())
    .then(() => warmData()));
});
// Daten im Hintergrund für den Offline-Betrieb sichern (kommt meist aus dem Browser-Cache, kein zweiter Download)
async function warmData() {
  const c = await caches.open(DATA);
  for (const f of DATAFILES) { if (!(await c.match(f))) { try { await c.add(f); } catch (e) {} } }
}
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.pathname.includes("/data/")) {
    e.respondWith(caches.open(DATA).then(async c => {
      const hit = await c.match(e.request, { ignoreSearch: true });
      if (hit) return hit;
      const r = await fetch(e.request);
      if (r.ok) c.put(e.request, r.clone());
      return r;
    }));
    return;
  }
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(APP).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true })));
});
