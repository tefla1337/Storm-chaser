/* Keeps the last forecast on the phone, so the app opens with no signal. The network always comes first: a saved copy is used only when it fails or
   doesn't answer in 4 seconds, and is marked ("x-saved") so the page can say so. After one such miss the rest of that page comes from the saved copy at
   once, for 15 seconds; opening the page again always asks the network. Older model runs are never kept; the last 60 map pictures looked at are.
   To switch this off everywhere, publish a sw.js that only runs: caches.keys().then((k) => k.forEach((n) => caches.delete(n))); registration.unregister(). */
const KEEP = "forecast",
  MAPS = "maps",
  SHELL = ["./", "app.css", "bands.js", "maps.js", "app.js", "data/app.json", "assets/overpass.woff2"],
  WAIT = 4000,
  REST = 15000,
  MOST = 60;
let missed = 0; // when the network last failed us

addEventListener("install", (e) => e.waitUntil(caches.open(KEEP).then((c) => c.addAll(SHELL).then(skipWaiting))));
addEventListener("activate", (e) => e.waitUntil(clients.claim()));

async function keep(name, req, res) {
  const c = await caches.open(name);
  await c.put(req, res);
  if (name === MAPS) for (const old of (await c.keys()).slice(0, -MOST)) await c.delete(old);
}

async function saved(req) {
  const r = await caches.match(req, { ignoreSearch: true });
  if (!r) return null;
  const h = new Headers(r.headers);
  h.set("x-saved", "1");
  return new Response(r.body, { status: r.status, headers: h });
}

addEventListener("fetch", (e) => {
  const u = new URL(e.request.url),
    home = new URL(registration.scope),
    path = u.pathname.slice(home.pathname.length);
  if (e.request.method !== "GET" || u.origin !== home.origin || path.startsWith("data/runs/")) return;
  const name = path.startsWith("data/") && path.endsWith(".webp") ? MAPS : KEEP;
  let kept = () => {};
  e.waitUntil(new Promise((done) => (kept = done)));
  e.respondWith(answer(e.request, name, kept));
});

/* The network's answer, or the saved copy. kept() is called once there is nothing left to store. */
async function answer(req, name, kept) {
  const copy = await saved(req),
    stop = new AbortController();
  if (copy && req.mode !== "navigate" && Date.now() - missed < REST) return (kept(), copy);
  const timer = copy && setTimeout(() => stop.abort(), WAIT);
  try {
    const r = await fetch(req, { signal: stop.signal });
    clearTimeout(timer);
    if (r.ok)
      keep(name, req, r.clone())
        .catch(() => {})
        .then(kept);
    else kept();
    if (req.mode === "navigate") missed = 0;
    return r.ok ? r : copy || r;
  } catch (err) {
    kept();
    if (!copy) throw err;
    missed = Date.now();
    return copy;
  }
}
