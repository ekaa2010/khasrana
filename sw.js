/* Khasrana service worker — v140 hotfix candidate.
   Purpose: after one successful online load, the game shell is cached so
   an offline reload still opens the game and local (computer) play works
   for a visitor whose session is already saved on the device.

   Hard rules:
   - version.json is NEVER intercepted (the in-app update check must
     always hit the network; a cached copy could block updates forever).
   - The APK is NEVER intercepted or cached.
   - Cross-origin requests (Supabase account API, the game server /
     WebSocket, Metered TURN, Google Fonts) are NEVER intercepted —
     the handler simply does not call respondWith for them.
   - Non-GET requests are NEVER intercepted.
   - Game-shell navigations are network-first (a new release is never blocked by
     the cache while online) with the cached shell as the offline
     fallback. Pre-cached shell assets are cache-first.
   The cache name carries the app version; on activate every older
   cache is deleted, so an upgrade can never serve a stale shell. */
var CACHE = "khasrana-v140-hotfix-sw1";
var SHELL = [
  "/",
  "/index.html",
  "/manifest.webmanifest",
  "/icon-192.png",
  "/icon-512.png",
  "/maskable-512.png",
  "/assets/basra/basra-overlay.js"
];

self.addEventListener("install", function (e) {
  e.waitUntil(
    caches.open(CACHE)
      .then(function (c) { return c.addAll(SHELL); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys()
      .then(function (keys) {
        return Promise.all(keys.map(function (k) {
          if (k !== CACHE && k.indexOf("khasrana-") === 0) return caches.delete(k);
        }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;                       // non-GET: untouched
  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  if (url.origin !== self.location.origin) return;        // cross-origin: untouched
  if (url.pathname === "/version.json") return;            // update checks: network only
  if (/\.apk$/i.test(url.pathname)) return;                // all APK versions: untouched

  if (req.mode === "navigate") {
    // Never turn the privacy policy, a missing route, or an APK into the
    // offline game. Only the canonical game-shell URLs can update it.
    if (url.pathname !== "/" && url.pathname !== "/index.html") return;
    function fallback() {
      return caches.open(CACHE).then(function (c) {
        return c.match("/index.html").then(function (m) {
          return m || c.match("/");
        });
      });
    }
    e.respondWith(
      fetch(req).then(function (res) {
        if (res.status >= 500) {
          return fallback().then(function (m) { return m || res; });
        }
        if (!res.ok || !/^text\/html(?:\s*;|$)/i.test(res.headers.get("content-type") || "")) {
          return res;
        }
        // Clone each response BEFORE cache.put consumes its body. Await
        // the writes, but never turn a healthy online navigation into
        // an error just because cache storage is unavailable.
        var indexCopy = res.clone(), rootCopy = res.clone();
        return caches.open(CACHE).then(function (c) {
          return Promise.all([c.put("/index.html", indexCopy), c.put("/", rootCopy)]);
        }).catch(function () {}).then(function () { return res; });
      }).catch(function () {
        return fallback().then(function (m) { return m || Response.error(); });
      })
    );
    return;
  }

  if (SHELL.indexOf(url.pathname) !== -1) {
    // Pre-cached shell assets: cache-first (they only change with a
    // release, and a release bumps the cache name above).
    e.respondWith(
      caches.match(req, { ignoreSearch: true }).then(function (m) {
        return m || fetch(req).then(function (res) {
          if (!res.ok) return res;
          var copy = res.clone();
          return caches.open(CACHE).then(function (c) {
            return c.put(url.pathname, copy);
          }).catch(function () {}).then(function () { return res; });
        });
      })
    );
  }
  // Any other same-origin GET: not intercepted — straight to network.
});
