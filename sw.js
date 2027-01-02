/* Opens the last forecast this phone saved when there is no signal. live.js saves it: one complete set per build of the site (a cache named "storm-chaser
   <build>" that holds a "done" entry), so pages, scripts and data always belong together. This worker touches four things only:
     opening the page: the network, and the saved page when that fails or isn't all here in 5 seconds; "?saved" (index.html) goes to the saved page at once
     a file asked for with "?set=<cache>": from that set, never the network. The saved page asks for everything that way.
     a file of assets/ this phone already holds, unchanged (ART, below): the held one, with no download.
     any other picture of a mountain (assets/, asked for by an <img>): the network, and the saved one when that fails (live.js, PICTURES).
   Every other request goes to the network as if this file weren't here.
   To switch it off everywhere, publish a sw.js that only runs:
     skipWaiting(); caches.keys().then((k) => k.filter((n) => n.startsWith("storm-chaser")).forEach((n) => caches.delete(n))); registration.unregister(); */
const OURS = "storm-chaser ",
  FRAMES = OURS + "frames",
  WAIT = 5000,
  /* The pictures, fonts and outlines of assets/ rarely change, but every build gives them a new date, so a phone fetched the same megabyte again after each one. The build writes
     what each holds here (pipeline/app_v2.py: the start of its SHA-256), and the page's <meta name="art"> says which list it was made with. A file is kept only if it is what
     the list says, so one that came from an old cache on the way is never held as the new one. Its cache has no space in its name: live.js clears the others with each build. */
  ART = {"assets/barlow-400.woff2":"b0a8ad37ac45f5fb","assets/barlow-500.woff2":"cd759df8ef9efc98","assets/barlow-500i.woff2":"15fff91140576edd","assets/barlow-600.woff2":"4b52ddd4836b592d","assets/barlow-700.woff2":"2d797dd8b35dcb34","assets/barlow-OFL.txt":"186d750eb496a4c1","assets/barlow-semi-500.woff2":"0d7513795eaf8fda","assets/barlow-semi-600.woff2":"f158417e9207b536","assets/barlow-semi-700.woff2":"fb958c8c20a05552","assets/card-abasin.webp":"d687d6d33ce8cd5d","assets/card-altabird.webp":"7ae0053281c67066","assets/card-copper.webp":"13e55f914915f36e","assets/card-highlands.webp":"9498675c4ad45b13","assets/card-jackson.webp":"329950a4744a1d9b","assets/card-steamboat.webp":"95b94a19ca80287c","assets/card-winterpark.webp":"3db22bd545f0f42b","assets/drive-dec22.json":"6723fb6c355f5598","assets/go-dec22-copper.webp":"0670fe07354c89c4","assets/go-dec22-winterpark.webp":"e3184ba1f003382d","assets/go-dec22.json":"b33b214a036a7fa6","assets/how-app-back.webp":"279a5869497e1ec3","assets/how-app-home.webp":"37e23ca59dce8b66","assets/how-app-map.webp":"8d9fb9bdf6693d03","assets/how-app-mountain.webp":"71c1c6da059d4cc6","assets/how-baldy-0.webp":"0491bd2518d6eee4","assets/how-baldy-1.webp":"cb0650ee559cd2ac","assets/how-baldy-2.webp":"5508eaf543b5c3ab","assets/how-baldy-3.webp":"b4350f28e4cd69c3","assets/how-ch-forecast.webp":"33377095ed9db248","assets/how-ch-grading.webp":"415cf9acea84ea08","assets/how-ch-machine.webp":"03cca0bb283036e5","assets/how-ch-maps.webp":"3cc653f15971bc9e","assets/how-ch-models.webp":"dec714d77198cff0","assets/how-ch-others.webp":"a53dce106313d508","assets/how-ch-ski.webp":"0aafa38bb72acae2","assets/how-ch-tests.webp":"20183f972ea702b0","assets/how-ch-words.webp":"0f9ad2b9dbf1d20e","assets/how-copper-live.webp":"f59512b0e1a987e0","assets/how-copper-picture.webp":"99ea3b515d08b131","assets/how-corbets-a.webp":"0ec36c7f41287f84","assets/how-corbets-b.webp":"19ca01360cffc947","assets/how-ground-a.webp":"b4b539cc78ccdeeb","assets/how-ground-b.webp":"6431f4c72d29369a","assets/how-haze-a.webp":"c8084646071bacb2","assets/how-haze-b.webp":"774e2efcbe4e8271","assets/how-spring-a.webp":"bcf0cef14aa7b98a","assets/how-spring-b.webp":"5d8ab465a45a56ea","assets/how-wp-no.webp":"d4fb82c3bf1c45a7","assets/how-wp-yes.webp":"433ad3f68909cf27","assets/how3d/diving-bare.webp":"505c2c31125c00aa","assets/how3d/diving-drop.webp":"85388f76c5f79398","assets/how3d/diving-photo.webp":"c9261bf460799db6","assets/how3d/diving-snow.webp":"f049a56426730b5b","assets/how3d/diving-wide.webp":"71c356426d5765ab","assets/how3d/diving.bin":"af12ec543cc4bae7","assets/how3d/map-1223.webp":"a05e5e04f66eec2c","assets/how3d/map-1224.webp":"0d9d1d4f35813f57","assets/how3d/map-1225.webp":"e2a4ffcca228fdff","assets/how3d/map-1225n.webp":"09e71cad761d556a","assets/how3d/map-1226.webp":"335a21767e88d5e4","assets/how3d/map-flight.mp4":"e622644bf5c5ea85","assets/how3d/map-now.webp":"5d4fbc26a6411a30","assets/how3d/step-1.webp":"5160baed05516be6","assets/how3d/step-10.webp":"bd73654f22e91773","assets/how3d/step-11.webp":"f69abffedf63d192","assets/how3d/step-12.webp":"fe7b9c69c367a5a6","assets/how3d/step-13.webp":"169e4bba19d89b41","assets/how3d/step-2.webp":"4437c9e8a224dfaa","assets/how3d/step-3.webp":"82c75a16ef3d88b5","assets/how3d/step-5.webp":"0d684dbade0d5d7b","assets/how3d/step-7.webp":"7e97e5d2090fd496","assets/how3d/step-8.webp":"f1a19ccd701bebcd","assets/how3d/step-9.webp":"a35c28e6f018359d","assets/icon.png":"c3bd489dd0f8f479","assets/national-park-OFL.txt":"81c6c71d83b5b45d","assets/national-park.woff2":"2189b4ec541a2539","assets/normal500.json":"0ab7fce044dc6947","assets/outline.json":"d0a5e0a1d81a110d","assets/overpass-OFL.txt":"86e5ff25c701ec44","assets/overpass.woff2":"3d4945e84023b8c3","assets/peak/abasin-cloudy-s.webp":"dd8bea0cdcc79677","assets/peak/abasin-cloudy.webp":"4eb84d460e2db976","assets/peak/abasin-mountain-s.webp":"973d57f2bb80ffaf","assets/peak/abasin-mountain.webp":"734dac08bab01431","assets/peak/abasin-share-s.webp":"9dfd547a588328ed","assets/peak/abasin-share.webp":"11cfc3dd0c969763","assets/peak/abasin-t.webp":"1ed6aeb0894f33c3","assets/peak/abasin.json":"fb89f5b04244c8ff","assets/peak/alta-cloudy-s.webp":"2fe52acbf04b5405","assets/peak/alta-cloudy.webp":"bc3b93d2667810cb","assets/peak/alta-mountain-s.webp":"96646396be8f1180","assets/peak/alta-mountain.webp":"5199fa27d5c00780","assets/peak/alta-share-s.webp":"4ef9c83b4df0dbbc","assets/peak/alta-share.webp":"7904b89a128ff425","assets/peak/alta-t.webp":"d8352c5035a24f94","assets/peak/alta.json":"048de1175cfa2b85","assets/peak/beavers-cloudy-s.webp":"3ef79549a1659779","assets/peak/beavers-cloudy.webp":"89cfd380bd307001","assets/peak/beavers-mountain-s.webp":"683bba20afd5c003","assets/peak/beavers-mountain.webp":"64a90d6d290c70b1","assets/peak/beavers-share-s.webp":"0613502c78c02bbe","assets/peak/beavers-share.webp":"e34cc9932521d25b","assets/peak/beavers-t.webp":"9093a903ea07ef97","assets/peak/beavers.json":"e53082d4504a9da4","assets/peak/copper-cloudy-s.webp":"ab3506c53c29b8ed","assets/peak/copper-cloudy.webp":"b01f68147f36fab6","assets/peak/copper-mountain-s.webp":"239cbc4bfd09ac3c","assets/peak/copper-mountain.webp":"e9e3c24bb3a4525c","assets/peak/copper-share-s.webp":"1aafdd1839f7d4ac","assets/peak/copper-share.webp":"7e29eae4f5d6ebab","assets/peak/copper-t.webp":"b5bc4ef610befa08","assets/peak/copper.json":"40624a92c11fb03f","assets/peak/copperbowl-cloudy-s.webp":"9e51f53339a6e651","assets/peak/copperbowl-cloudy.webp":"77c233e8a69339c6","assets/peak/copperbowl-mountain-s.webp":"70d9cdd65bcde0a3","assets/peak/copperbowl-mountain.webp":"e8b786a1d6f5f91f","assets/peak/copperbowl-share-s.webp":"8160c49b815f075a","assets/peak/copperbowl-share.webp":"8e50dbdb2bab848f","assets/peak/copperbowl-t.webp":"8184729031243839","assets/peak/copperbowl.json":"f5ecc271bf7f6e7f","assets/peak/highlands-cloudy-s.webp":"e0b149f1b501d3ee","assets/peak/highlands-cloudy.webp":"548eb38404b53078","assets/peak/highlands-mountain-s.webp":"ec8f208f933ec818","assets/peak/highlands-mountain.webp":"57574c6bea7632d1","assets/peak/highlands-share-s.webp":"ed31f8d9173294e6","assets/peak/highlands-share.webp":"a6418bc43c3d9d71","assets/peak/highlands-t.webp":"6fd9528b654fa5a2","assets/peak/highlands.json":"c4ee2c170e5340fd","assets/peak/jackson-cloudy-s.webp":"6cbf47f6c2d1b6d3","assets/peak/jackson-cloudy.webp":"4203d56208675b2f","assets/peak/jackson-mountain-s.webp":"f9fab69f4ac7422b","assets/peak/jackson-mountain.webp":"7bab305d0cdd432b","assets/peak/jackson-share-s.webp":"2cb2307e43be1030","assets/peak/jackson-share.webp":"5f8d9e154d4c7768","assets/peak/jackson.json":"95c1decb0ec98ee4","assets/peak/mineral-cloudy-s.webp":"8d6e7163b5e2d643","assets/peak/mineral-cloudy.webp":"ee50186c783ccbff","assets/peak/mineral-mountain-s.webp":"d3902ce9db1a0965","assets/peak/mineral-mountain.webp":"3bedec173b51664f","assets/peak/mineral-share-s.webp":"3db68d7b9f449304","assets/peak/mineral-share.webp":"c07e945bafa05b60","assets/peak/mineral-t.webp":"760ffbe6894b48cb","assets/peak/mineral.json":"be18d1696957c8ef","assets/peak/montezuma-cloudy-s.webp":"748c60e7f1b15b69","assets/peak/montezuma-cloudy.webp":"6ee9cfc2da4e119b","assets/peak/montezuma-mountain-s.webp":"5d3bde23f4daa0af","assets/peak/montezuma-mountain.webp":"5601e3e5bfaec06a","assets/peak/montezuma-share-s.webp":"72cca436c86daf4e","assets/peak/montezuma-share.webp":"770bb7e346429059","assets/peak/montezuma-t.webp":"9425afa72cc813aa","assets/peak/montezuma.json":"2804ac6ed279791a","assets/peak/snowbird-cloudy-s.webp":"0d469eb82d8e2d45","assets/peak/snowbird-cloudy.webp":"010c83a954dca0d2","assets/peak/snowbird-mountain-s.webp":"6a52b03561591302","assets/peak/snowbird-mountain.webp":"e74c1005b38365eb","assets/peak/snowbird-share-s.webp":"7205b5e41da304a5","assets/peak/snowbird-share.webp":"500fca1c58afb2ec","assets/peak/snowbird-t.webp":"d47bedd2fefcdace","assets/peak/snowbird.json":"6073cc151d7c13ea","assets/peak/steamboat-cloudy-s.webp":"45cb59510129eebc","assets/peak/steamboat-cloudy.webp":"ab22b8b0c68da58b","assets/peak/steamboat-mountain-s.webp":"8453180d069e8fc0","assets/peak/steamboat-mountain.webp":"a04d10ebeb55effc","assets/peak/steamboat-share-s.webp":"ad90a003fd16494f","assets/peak/steamboat-share.webp":"aef7d15a074ebc7a","assets/peak/steamboat-t.webp":"42f2bede415e338e","assets/peak/steamboat.json":"5541051413a51d55","assets/peak/vasquez-cloudy-s.webp":"ea3180bf356ade5b","assets/peak/vasquez-cloudy.webp":"97247990f0261301","assets/peak/vasquez-mountain-s.webp":"4c7d9d4c14759581","assets/peak/vasquez-mountain.webp":"d74adb080b80a0f1","assets/peak/vasquez-share-s.webp":"00c1a0faff93650f","assets/peak/vasquez-share.webp":"a1198443b8737af8","assets/peak/vasquez-t.webp":"e9caa1360df30a13","assets/peak/vasquez.json":"dddea8278df42757","assets/peak/winterpark-cloudy-s.webp":"d3c17289fbfc51f6","assets/peak/winterpark-cloudy.webp":"39b04022e3ea24dc","assets/peak/winterpark-mountain-s.webp":"37c934de546adfba","assets/peak/winterpark-mountain.webp":"0101c6f11245ef13","assets/peak/winterpark-share-s.webp":"ed25239bd387609e","assets/peak/winterpark-share.webp":"bdd335b6e2ab9d9e","assets/peak/winterpark-t.webp":"32738ce7bd563848","assets/peak/winterpark.json":"a100a3f5da8f30a0","assets/schibsted.woff2":"3d16eed58406f52a","assets/stake-figures-OFL.txt":"fbc746aabf0eb184","assets/stake-figures.woff2":"56064f5f6e36f7d4","assets/terrain-colorado-night.webp":"34305ff99547c481","assets/terrain-colorado-shade.webp":"787b2afcb9c88dce","assets/terrain-near-night.webp":"6031965560dc8459","assets/terrain-near-shade.webp":"8007d0b55d349f8e","assets/terrain-utah-night.webp":"cff9d8762e531b3b","assets/terrain-utah-shade.webp":"3c67a4069ecdbd8f","assets/terrain-wide-night.webp":"7573cd8a94522c53","assets/terrain-wide-shade.webp":"fadbd9c77ba03a3a","assets/terrain-wyoming-night.webp":"40fa09f5d22aa78b","assets/terrain-wyoming-shade.webp":"c9e6289bf5bbe058","assets/view-abasin-s.webp":"be2c16df26c86ec3","assets/view-abasin.webp":"a9366599850b3928","assets/view-altabird-s.webp":"79126e3500d37b78","assets/view-altabird.webp":"038e348048650176","assets/view-copper-s.webp":"2d50a45b21a3011d","assets/view-copper.webp":"0b2190a9af7ca6dd","assets/view-highlands-s.webp":"ad6c9b273009a939","assets/view-highlands.webp":"7f5613b4e8d7a74e","assets/view-jackson-s.webp":"4be1c42f3957dfae","assets/view-jackson.webp":"2b2d2913e1c05f15","assets/view-steamboat-s.webp":"0874692e2fb5ed60","assets/view-steamboat.webp":"432204aad86256e8","assets/view-winterpark-s.webp":"5ebea56947f5847f","assets/view-winterpark.webp":"b10c269d52e26ff2","assets/where/a-basin.json":"3c71ba300848d8b3","assets/where/alta.json":"9f44e5ef832702de","assets/where/copper.json":"7dbc6bd8ffbe8051","assets/where/highlands.json":"742dacbfc6c63468","assets/where/jackson.json":"d23335c8d141e763","assets/where/snowbird.json":"98b02cebde553015","assets/where/steamboat.json":"72db469c91df11e8","assets/where/winter-park.json":"1bf5240d08863581"},
  ART_OF = "6f4e3aa1cfc95110",
  HELD = "storm-chaser-art";
let behind = false; // the page is from a build with other pictures than this worker knows: until the new worker is in, everything comes from the network

addEventListener("install", () => skipWaiting());
addEventListener("activate", (e) => e.waitUntil(Promise.all([clients.claim(), tidy().catch(() => {})])));

/* Files that have changed or gone since */
async function tidy() {
  if (!ART_OF || !(await caches.has(HELD))) return;
  const c = await caches.open(HELD);
  for (const q of await c.keys()) {
    const u = new URL(q.url);
    if (ART[inScope(u)] !== u.searchParams.get("h")) await c.delete(q);
  }
}
const inScope = (u) => decodeURIComponent(u.pathname.slice(new URL(registration.scope).pathname.length));

addEventListener("fetch", (e) => {
  const u = new URL(e.request.url),
    home = new URL(registration.scope),
    set = u.searchParams.get("set") || (e.request.referrer && new URL(e.request.referrer).searchParams.get("set")); // the font: asked for by the saved app.css
  if (u.origin !== home.origin || e.request.method !== "GET" || e.request.headers.has("range")) return; // a film is asked for in pieces, and Safari won't play it from a whole held file
  if (e.request.mode === "navigate") {
    if ([home.pathname, home.pathname + "index.html"].includes(u.pathname)) e.respondWith(open(e.request, u.searchParams.has("saved")).then(marked));
  } else if (set?.startsWith(OURS)) e.respondWith(from(set, u.origin + u.pathname));
  else if (!behind && ART[inScope(u)]) e.respondWith(held(e, u.origin + u.pathname, ART[inScope(u)]));
  else if (e.request.destination === "image" && u.pathname.startsWith(home.pathname + "assets/")) e.respondWith(picture(e.request, u.origin + u.pathname));
});

/* The page on its way: which list of pictures it was made with, before it asks for any */
async function marked(r) {
  behind = ((await r.clone().text()).match(/<meta name="art" content="(\w*)"/)?.[1] ?? "") !== ART_OF;
  return r;
}

async function held(e, url, hash) {
  const c = await caches.open(HELD).catch(() => null),
    key = `${url}?h=${hash}`,
    got = await c?.match(key).catch(() => null);
  if (got) return got;
  const r = await picture(e.request, url);
  if (!c || !r.ok || r.redirected) return r;
  const right = keep(c, key, hash, r.clone()).catch(() => null); // null: no telling, a phone whose storage is full, say
  if (e.request.cache !== "force-cache") return (e.waitUntil(right), r);
  /* live.js saving the set for no signal takes whatever the browser has, however old: here is where an old one is noticed */
  return (await right) === false ? fetch(url, { cache: "reload" }) : r;
}
async function keep(c, key, hash, r) {
  const body = await r.arrayBuffer(),
    is = [...new Uint8Array(await crypto.subtle.digest("SHA-256", body))].map((b) => b.toString(16).padStart(2, "0")).join("");
  if (!is.startsWith(hash)) return false;
  await c.put(key, new Response(body, { headers: { "content-type": r.headers.get("content-type") || "" } }));
  return true;
}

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
