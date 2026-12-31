/* What makes v2 the app and not a saved copy of one: it says when it is old, brings in a new forecast by itself, and opens with no signal. The rules are app/app.js's own, so a
   phone goes from one app to the other and back without a wrong page in between. pages.js calls it once the forecast is in.
   A copy for Aybars to look at (D.sample, make/snapshot.py) does none of this: it is meant to stand still. */
"use strict";
const WORDS_AT = "https://github.com/tefla1337/Storm-chaser/blob/main/live/overview.md", // every update writes it
  /* only the page people open is saved for no signal, never the one beside it (v2.html, old.html): the two share an address space, and a set holds one app whole */
  FRONT = /\/(index\.html)?$/.test(location.pathname),
  /* the addresses of the app before this one, for a link or a bookmark that still has them */
  MOVED = { today: "home", days: "mountains", outlook: "explore", farout: "x-snow", colorado: "mountains", utah: "alta", wyoming: "jackson", questions: "back" };
const SAVED = () => [
  "./",
  ...[...document.querySelectorAll('script[src], link[rel="stylesheet"]')].map((x) => x.getAttribute("src") || x.getAttribute("href")),
  ...["400", "500", "500i", "600", "700", "semi-500", "semi-600", "semi-700"].map((x) => `assets/barlow-${x}.woff2`),
  ...["assets/outline.json", "assets/normal500.json", "assets/national-park.woff2", "assets/stake-figures.woff2"],
  ...["wide", "near", "colorado", "utah", "wyoming"].flatMap((x) => ["night", "shade"].map((t) => `assets/terrain-${x}-${t}.webp`)),
  ...["app", "flow", "runs", "compare", "radar", "total", ...["height", "jet", "spread", "wet"].flatMap((x) => ["flow-" + x, "flow-ai-" + x]), ...["colorado", "utah", "wyoming"].map((x) => "snow-" + x)].map((x) => `data/${x}.json`),
];
/* Files the page draws without when the site has none: a part of the hourly job that failed must not cost the whole saved copy. */
const PAINTED = () => window.PEAK?.pics || [], // the mountains with a picture that takes our snowfall (peak.js)
  MAYBE = () => ["season.json", "alta.json", "skiday.json", "data/far-words.json", "data/hours/head.json", "data/bands.json", "data/lows.json", ...PAINTED().map((x) => `assets/peak/${x}.json`), "maps/status.json", ...(window.WHERE?.mountains || []).map((x) => `assets/where/${x}.json`)];
/* Pictures a saved page can do without, but looks bare without: the mountains, small, and each one's plan. sw.js hands them out when the network doesn't. */
const PICTURES = () => [...Object.values(MTN).flatMap((m) => [`assets/view-${m.pic}-s.webp`, `assets/card-${m.pic}.webp`]), ...PAINTED().flatMap((x) => ["mountain", "share", "cloudy"].map((k) => `assets/peak/${x}-${k}-s.webp`)), ...(window.PEAK?.buttons || []).map((x) => `assets/peak/${x}-t.webp`), ...Object.keys(SKIDAY || {}).map((k) => `assets/day-${k}.webp`)];

/* Saves a build whole for sw.js to open with no signal. "done" goes in last, and only if the site was still on that build at the end, so a set is never half one build and half the
   next. One tab saves at a time. made: the build the site is on. True once that set can be opened. */
async function save(made) {
  if (!FRONT || !navigator.serviceWorker || navigator.connection?.saveData) return false;
  await navigator.serviceWorker.register("sw.js");
  const name = "storm-chaser " + made,
    finished = async () => Boolean((await caches.match("done", { cacheName: name })) && (await caches.match("v2-live.js", { cacheName: name }))), // and with this app's own files
    get = async (u, how) => {
      const r = await fetch(u, { cache: how });
      if (!ours(u, r)) throw Error(u);
      return r;
    };
  const bare = (u) => u.split("?")[0]; // a page opened from a set names its files with ?set=
  const run = async () => {
    const page = (await finished()) ? null : await get("./", "no-cache");
    if (page && !/ src="v2-live\.js"/.test(await page.clone().text())) return false; // another app is up in this one's place: its own page saves it, with its own files
    const c = await caches.open(name);
    if (page)
      try {
        await c.delete("done");
        await c.put("./", page);
        for (const u of SAVED().slice(1).map(bare)) await c.put(u, await get(u, u.startsWith("assets/") && !u.includes("/day-") ? "force-cache" : "no-cache"));
        for (const u of MAYBE()) {
          const r = await fetch(u, { cache: "no-cache" });
          if (ours(u, r)) await c.put(u, r);
          else if (u.includes("hours")) await c.put("data/track.json", await get("data/track.json", "no-cache"));
        }
        for (const r of [await c.match("data/app.json"), await get("data/app.json", "no-store")]) if ((await r.json()).made !== made) throw Error("a newer build came out");
        await c.put("done", new Response(made));
      } catch (e) {
        if (!(await finished())) await caches.delete(name);
        throw e;
      }
    await extras(c).catch(() => {}); // a set without them still opens
    for (const n of await caches.keys()) if (n.startsWith("storm-chaser ") && ![name, FRAMES, SET].includes(n)) await caches.delete(n);
    return true;
  };
  if (!(await (navigator.locks ? navigator.locks.request("storm-chaser save", run) : run()))) return false;
  if (made === D.made) file.set = name;
  return true;
}
/* The storm track's next two days and the hour each storm's page opens on, so those maps aren't blank, then the pictures. */
async function extras(c) {
  const g = await ((await c.match("data/hours/head.json")) || (await c.match("data/track.json"))).json(),
    from = Date.now() - 6 * 36e5,
    put = async (u, how) => {
      if (await c.match(u)) return;
      const r = (u.startsWith("data/") && (await caches.match(u))) || (await fetch(u, { cache: how, signal: AbortSignal.timeout(20000) }));
      if (ours(u, r)) await c.put(u, r);
    };
  const opens = STORMS.map((x) => g.frames[pickFrame(g, null, Date.parse(`${x.starts}T18:00Z`))]);
  for (const x of g.frames) {
    const t = Date.parse(g.run) + x.h * 36e5;
    if ((t >= from && t <= from + 54 * 36e5) || opens.includes(x)) for (const u of [x.at, x.img]) if (u) await put("data/" + u, "default");
  }
  for (const u of PICTURES()) await put(u, u.includes("/day-") ? "no-cache" : "force-cache");
}
/* A page opened from the saved copy: when the signal turns out to be only slow, fetch the newer build whole, then offer it. */
async function catchUp() {
  const now = await (await fetch("data/app.json", { cache: "no-cache" })).json();
  if (!(now.made > D.made) || !(await save(now.made))) return;
  $("#stale").innerHTML = `A newer forecast has come in, from ${mt(now.made, { weekday: "long", hour: "numeric", minute: "2-digit" })}. <a href="./?saved=new${location.hash}">Open it</a>`;
}
/* The banner over a page that is old or opened from the saved copy. */
function ageNote() {
  const old = (Date.now() - Date.parse(D.made)) / 36e5;
  if (!(old > 8 || SET)) return;
  const from = mt(D.made, { weekday: "long", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
  $("#stale").hidden = false;
  $("#stale").innerHTML = `${SET ? `${location.search === "?saved=new" ? "The signal is slow" : "Little or no signal"}, so this is the saved forecast from ${from}.` : `This page was last updated ${ago(D.made)}.`}${old > 8 ? ` Check <a href="${WORDS_AT}">our newest words</a> before you drive.` : ""}${SET ? ` <a href="./">Try again</a>` : ""}`;
}
/* Which run of each model the page holds, and what is missing right now. */
function runsShown() {
  const R = D.runs,
    run = (n, t) => (t ? `${n} ${zrun(t)}` : null);
  return `<p>Model runs shown: ${[run("European ensemble", R.ens?.European), run("flow maps", D.flow?.run), run("storm track", D.track), run("total snow", D.runList.total?.[0]), run("NBM", R.nbm?.run), run("Utah Snow Ensemble", R.utah?.JHRV || R.utah?.CLN), run("short-range ensemble", R.rrfs?.JHRV || R.rrfs?.CLN)].filter(Boolean).join(", ")}.${D.problems.length ? ` Missing right now: ${D.problems.map((p) => esc(p.what)).join(", ")}.` : ""}${FRONT ? ' <a href="old.html">Open the app before this one</a>.' : ""}</p>`;
}
/* The app before this one, a tap away for as long as it is kept (old.html, on the same data): at the page with the same things on it. */
const WAS = { home: "today", back: "today", mountains: "days", explore: "outlook", chase: "today", long: "outlook", alta: "utah", jackson: "wyoming", go: "go" };
function wasLink() {
  if (!FRONT || SET) return; // it isn't in the saved copy
  const a = document.createElement("a");
  Object.assign(a, { className: "was", href: "old.html", textContent: "Old app" });
  a.onclick = () => {
    const at = location.hash.slice(1).replace(/^map-|-(?:scout|\d{4}-\d\d-\d\d)$/g, "") || "home",
      p = MOVED[at] || at;
    a.href = `old.html#${WAS[p] || (p.startsWith("x-") ? "outlook" : SITES.some((c) => MTN[c].slug === p) ? "colorado" : "today")}`;
  };
  $("header .bar").append(a);
}
/* Once the page is drawn. */
function goLive() {
  wasLink();
  goLook(); // on a GO morning every page says so at the top
  ageNote();
  const newer = async () => {
    if (document.hidden || (!SET && Date.now() - Date.parse(D.made) < 36e5)) return;
    const now = await fetch("data/app.json", { cache: "no-cache", signal: AbortSignal.timeout(10000) })
      .then((r) => r.json())
      .catch(() => null);
    if (now && (SET || now.made !== D.made)) location.reload();
    else if (!$("#stale a[href*='saved=new']")) ageNote(); // the page may have been open for hours; catchUp()'s offer stays
  };
  document.addEventListener("visibilitychange", newer);
  if (SET) addEventListener("online", newer);
  if (location.search) history.replaceState(history.state, "", location.pathname + location.hash); // so opening it again asks the network
  setTimeout(() => (SET ? catchUp() : save(D.made)).catch(() => {}), 3000); // the page works without it
}
