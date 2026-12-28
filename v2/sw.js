/* Opens the last forecast this phone saved when there is no signal. live.js saves it: one complete set per build of the site (a cache named "storm-chaser
   <build>" that holds a "done" entry), so pages, scripts and data always belong together. This worker touches three things only:
     opening the page: the network, and the saved page when that fails or isn't all here in 5 seconds; "?saved" (index.html) goes to the saved page at once
     a file asked for with "?set=<cache>": from that set, never the network. The saved page asks for everything that way.
     a picture of a mountain (assets/, asked for by an <img>): the network, and the saved one when that fails (live.js, PICTURES).
   Every other request goes to the network as if this file weren't here.
   To switch it off everywhere, publish a sw.js that only runs:
     skipWaiting(); caches.keys().then((k) => k.filter((n) => n.startsWith("storm-chaser ")).forEach((n) => caches.delete(n))); registration.unregister(); */
const OURS = "storm-chaser ",
  FRAMES = OURS + "frames",
  WAIT = 5000;

addEventListener("install", () => skipWaiting());
addEventListener("activate", (e) => e.waitUntil(clients.claim()));

addEventListener("fetch", (e) => {
  const u = new URL(e.request.url),
    home = new URL(registration.scope),
    set = u.searchParams.get("set") || (e.request.referrer && new URL(e.request.referrer).searchParams.get("set")); // the font: asked for by the saved app.css
  if (u.origin !== home.origin || e.request.method !== "GET") return;
  if (e.request.mode === "navigate") {
    if ([home.pathname, home.pathname + "index.html"].includes(u.pathname)) e.respondWith(open(e.request, u.searchParams.has("saved")));
  } else if (set?.startsWith(OURS)) e.respondWith(from(set, u.origin + u.pathname));
  else if (e.request.destination === "image" && u.pathname.startsWith(home.pathname + "assets/")) e.respondWith(picture(e.request, u.origin + u.pathname));
});

async function picture(req, url) {
  try {
    return await fetch(req);
  } catch {
    return (await caches.match(url)) || (await caches.match(url.replace(/\.webp$/, "-s.webp"))) || Response.error(); // the small one of a large picture
  }
}

async function from(set, url) {
  const r = (await caches.match(url, { cacheName: set })) || (await caches.match(url, { cacheName: FRAMES }));
  return r ? new Response(r.body, { headers: r.headers }) : Response.error(); // a new one, so app.css keeps its "?set=" and the font it asks for is found
}

/* The newest complete set's page, with every file it names asked for from that set; null when there is none. A set whose page names a script or style it doesn't hold
   (one app's page saved with the other's files) would never open, so it is passed over. */
async function saved() {
  for (const set of (await caches.keys())
    .filter((n) => n.startsWith(OURS) && n !== FRAMES)
    .sort()
    .reverse()) {
    if (!(await caches.match("done", { cacheName: set }))) continue;
    const html = await (await caches.match("./", { cacheName: set })).text(),
      names = [...html.matchAll(/ (?:src|href)="([\w.-]+\.(?:js|css))"/g)].map((m) => m[1]),
      held = await Promise.all(names.map((n) => caches.match(n, { cacheName: set }))),
      q = `?set=${encodeURIComponent(set)}`;
    if (held.some((r) => !r)) continue;
    return new Response(html.replace("<html", `<html data-set="${set}"`).replace(/ (src|href)="(?!#|https?:)([^"]+)"/g, ` $1="$2${q}"`), {
      headers: { "content-type": "text/html; charset=utf-8" },
    });
  }
  return null;
}

async function open(req, at_once) {
  const copy = await saved().catch(() => null); // a phone whose storage fails just uses the network
  if (!copy) return fetch(req);
  if (at_once) return copy;
  const stop = new AbortController(),
    timer = setTimeout(() => stop.abort(), WAIT);
  try {
    const r = await fetch(req, { signal: stop.signal }),
      body = await r.arrayBuffer(); // all of it, not only its start
    return r.ok ? new Response(body, { headers: { "content-type": "text/html; charset=utf-8" } }) : copy;
  } catch {
    return copy;
  } finally {
    clearTimeout(timer);
  }
}
