// Kidtropy service worker: makes the app work offline from the first visit.
//
// On install it saves everything in /precache.json (written by the build: the
// page, its scripts and styles, icons, pictures, clay and sounds). Voice clips are
// saved on request from the Grown-ups page into their own cache ("kidtropy-voice"),
// which survives app updates. The page itself is network-first, so an update
// reaches people as soon as they are online; everything else comes from the cache
// when it is there.
const CACHE = "kidtropy-v5";
const VOICE_CACHE = "kidtropy-voice";

// A missing file is answered with the page itself (HTML, and "200 OK"). In the minute an update is
// going live that can happen to a picture or a sound, and keeping the answer would leave it broken on
// this device. So only the page is ever kept as HTML.
const keepable = (path, res) => res.ok && (path === "/" || !(res.headers.get("content-type") || "").includes("text/html"));

self.addEventListener("install", (e) => {
  e.waitUntil(
    (async () => {
      const c = await caches.open(CACHE);
      let files = ["/", "/manifest.webmanifest", "/icons/icon.svg"];
      try {
        const r = await fetch("/precache.json", { cache: "no-cache" });
        if (r.ok) files = await r.json();
      } catch {
        /* offline while installing: keep the basics */
      }
      // A few at a time: all at once (some 600) they would hold up the pictures the child is waiting for.
      // One by one, so a single missing file doesn't stop the rest.
      const next = async () => {
        for (let f = files.shift(); f; f = files.shift()) {
          try {
            const res = await fetch(new Request(f, { cache: "reload" }));
            if (keepable(f, res)) await c.put(f, res);
          } catch {
            /* offline, or gone: the rest still count */
          }
        }
      };
      await Promise.all([next(), next(), next(), next()]);
    })(),
  );
  self.skipWaiting();
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE && k !== VOICE_CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;

  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put("/", copy));
          return res;
        })
        .catch(() => caches.match("/")),
    );
    return;
  }

  // caches.match looks in every cache, the saved voice included. ignoreVary: a picture used
  // as a CSS mask is asked for in another way than an <img>, but it is the same file.
  e.respondWith(
    caches.match(req, { ignoreVary: true }).then(
      (hit) =>
        hit ||
        fetch(req).then((res) => {
          if (keepable(url.pathname, res)) {
            const copy = res.clone();
            caches.open(CACHE).then((c) => c.put(req, copy));
          }
          return res;
        }),
    ),
  );
});
