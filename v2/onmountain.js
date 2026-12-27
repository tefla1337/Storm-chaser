/* The live 3D map inside v2 (trial, Dec 26 2026): one picture of a mountain that every other number on the page can be put on.
   The map is the storm maps' own page, cut down to the map alone (make/stage.py); this file is the frame around it: which mountain, which morning, what to show, and the words.
   It says our number and nothing else: the map is set so that the stake reads it, and only the shape around the stake is the map's own. */
"use strict";
/* The maps for each place of ours, in the order they are offered */
const ONMAPS = {
    CLN: [["altabird:Alta", "Alta"], ["altabird:Snowbird", "Snowbird"]],
    JHRV: [["jackson", "Jackson Hole"]],
    STORM: [["steamboat", "Steamboat"]],
    CABTP: [["winterpark", "Winter Park"]],
    CO070: [["copper", "Copper"]],
    SCEC2: [["abasin", "A-Basin"]],
    SMASS: [["highlands", "Aspen Highlands"], ["snowmass", "Snowmass"]],
  },
  /* the camera of each mountain's picture (make/views.js), so the live map can start where the picture is */
  FROM = {
    highlands: { az: 205, el: 12, dist: 2350, at: [0.47, 0.78], up: 0 },
    abasin: { az: 155, el: 13, dist: 2150, at: [0.36, 0.5], up: -40 },
    copper: { az: 192, el: 13, dist: 2900, at: [0.6, 0.55], up: 20 },
    altabird: { az: 214, el: 13, dist: 3100, at: [0.7, 0.55], up: 40 },
    winterpark: { az: 235, el: 13, dist: 3100, at: [0.45, 0.5], up: 20 },
    steamboat: { az: 92, el: 13, dist: 3200, at: [0.6, 0.5], up: 20 },
    jackson: { az: 278, el: 13, dist: 2800, at: [0.44, 0.5], up: 20 },
  },
  STAKE = { CLN: "the Collins stake at mid-mountain, 9,662 ft", JHRV: "the Rendezvous Bowl stake, 9,580 ft", STORM: "the summit stake, 10,580 ft", CABTP: "the resort's stake, 10,350 ft", CO070: "the resort's stake, 11,250 ft", SCEC2: "the resort's stake, 11,500 ft", SMASS: "Snowmass's stake, 10,610 ft" },
  SHOWS = { snow: "New snow", plan: "Where to ski", spots: "Jumps and cliffs" },
  LIVEMAP = "https://tefla1337.github.io/Storm-chaser/maps/";
let SPOTS = null; // the known jumps, cliffs and chutes, from the maps' local.json

const ONM = (() => {
  let S = { c: null, m: null, d: null, view: "snow", spot: null }, // what is shown; kept from page to page, so a morning picked on Home is still there on the mountain's own page
    E = null, // the block on the page now
    frame = null,
    live = false, // the map has drawn
    said = {}, // the map's last words, by view
    late = 0;
  const key = () => S.m.split(":")[0],
    /* the mornings that can be shown: ours as far as they go, and a week of NBM's */
    days = (c) => {
      const L = line(c),
        last = Math.max(6, L.findLastIndex((x) => x.src === "ours"));
      return L.slice(0, last + 1).filter((x) => x.v != null && x.src !== "ens" && x.src !== "fell");
    },
    best = (c) => days(c).reduce((a, x) => (x.src === "ours" && x.v > (a?.src === "ours" ? a.v : 0) ? x : a || x), null),
    /* where Home opens: the biggest morning in our own numbers */
    biggest = () =>
      SITES.map((c) => [c, best(c)])
        .filter(([, x]) => x)
        .sort(([, a], [, b]) => (b.src === "ours") - (a.src === "ours") || b.v - a.v)[0]?.[0] || SITES[0],
    order = (q) => frame?.contentWindow.postMessage({ stage: q }, "*"),
    snowOf = () => {
      const x = days(S.c).find((x) => x.d === S.d);
      return x && { v: x.src === "ours" ? x.v : Math.round(x.v), end: `${x.d}T12:00Z`, ft: 10610 };
    },
    inches = (x) => (x.src === "ours" ? x.v : Math.round(x.v)),
    full = (d) => day(d).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" }),
    spotList = () => (SPOTS?.[key()] || []).map((l, i) => ({ i, n: l.n + (l.g ? "?" : ""), k: l.k, t: l.t, video: !!(l.v || []).length })),
    area = (a) => `<button class="ar" data-area="${a.i}">${esc(a.n)}</button>`;

  /* ---- the words beside the map ---- */
  function words() {
    if (S.view === "snow") {
      const x = days(S.c).find((x) => x.d === S.d),
        q = said.snow?.end === `${S.d}T12:00Z` ? said.snow : null,
        v = x ? inches(x) : null,
        mine = x?.src === "ours";
      if (!x) return "<p>No number for this morning yet.</p>";
      return `<p class="big"><b>${v >= 0.5 ? `${g(v)}"` : "None"}</b><span>new on ${full(S.d)}'s report</span></p>
      <p>${mine ? `That's our number, at ${STAKE[S.c]}.` : `That's NBM's number at ${STAKE[S.c]}. We don't have one of our own for this morning.`}${v >= 0.5 ? ` The map spreads it over the ${key() === "highlands" ? "ground at Highlands" : "mountain"} by height and wind.` : ""}</p>
      ${q?.wind ? `<p>Up top it blows about ${q.wind.mph} mph from the ${q.wind.from} while it snows, so the sheltered side of a ridge gets a little more.</p>` : q && !q.lean && v >= 0.5 ? `<p>It's too far out to say how the wind lays it down, so this is height alone.</p>` : ""}
      ${q?.bands && v >= 0.5 ? `<div class="bd">${q.bands.map((b) => `<div><b style="background:${esc(b.c)};color:${esc(b.ink)}">${esc(b.t)}</b><span>${b.areas.map(area).join("")}</span></div>`).join("")}</div>` : ""}
      ${v >= 0.5 ? `<p class="small">More snow higher up is the part to trust. Which side of a ridge does better is a guess that hasn't been checked against snow measured here.</p>` : ""}`;
    }
    if (S.view === "plan") {
      const p = said.plan;
      if (!live) return `<p>Open the map to see where to ski, by the hourly wind, sun and snow.</p>`;
      if (!p) return `<p>Working it out.</p>`;
      if (!p.days.length) return `<p>There's no fresh hourly forecast for this mountain right now, so no plan.</p>`;
      const hour = said.hour;
      return `<h3>${esc(p.title.replace(/^[^:]*: (.)/, (_, a) => a.toUpperCase()))}</h3><p>${esc(p.say)}</p>${p.care ? `<p class="care">${esc(p.care)}</p>` : ""}
      <p class="row"><button class="btn" data-play>${hour?.playing ? "Pause" : "Play the day, hour by hour"}</button></p><p class="small" id="onm-hour">${hour && hour.i >= 0 ? esc(hour.say) : ""}</p>
      ${p.groups.map((q, i) => `<div class="grp"><h4><i style="background:${esc(q.color)}">${q.no ? "×" : i + 1}</i>${esc(q.name)}</h4>${q.areas.map((a) => `<p>${area(a)}<small>${esc(a.mark)}. ${esc(a.why)}</small></p>`).join("")}</div>`).join("")}
      <p class="small">${esc(p.forecast)}</p><p class="small">The plan is an experiment: it hasn't been compared with a day on the hill yet. Ski only what's open.</p>`;
    }
    const L = spotList(),
      n = L.filter((x) => x.video).length;
    if (!SPOTS) return "<p>Getting the list.</p>";
    if (!L.length) return `<p>We haven't placed any known jumps or cliffs here yet.</p>`;
    return `<p>${cap(String(howMany(L.length)))} known jumps, cliffs and chutes${n ? `, ${n === L.length ? "all" : howMany(n)} with a video that starts just before takeoff` : ""}. Pick one to fly there.</p>${S.spot != null && L[S.spot] ? `<p class="told"><b>${esc(L[S.spot].n)}.</b> ${esc(cap(L[S.spot].t))}.</p>` : ""}
    <div class="sp">${L.map((x) => `<button data-spot="${x.i}" aria-pressed="${S.spot === x.i}">${x.video ? '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.5v15l12-7.5z"/></svg>' : '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3l7 7-7 7-7-7z"/></svg>'}<span>${esc(x.n)}<small>${{ jump: "Jump or cliff", line: "Chute", area: "Area" }[x.k] || ""}${x.video ? ", video" : ""}</small></span></button>`).join("")}</div>`;
  }
  /* ---- the block ---- */
  const strip = () => {
      const plan = S.view === "plan" && said.plan?.days,
        L = days(S.c);
      return L.map((x) => {
        const v = inches(x),
          off = plan && !plan.includes(x.d);
        return `<button data-day="${x.d}" aria-pressed="${x.d === S.d}"${off ? " disabled" : ""} aria-label="${full(x.d)}, ${v >= 0.5 ? `${g(v)} inches` : "no new snow"}"><small>${wd(x.d)} <b>${num(x.d)}</b></small><span class="mc ${look(x)} ${v ? stepOfSnow(v) : "s0"}">${v >= 0.5 ? `${g(v)}<u>"</u>` : "0"}</span></button>`;
      }).join("");
    },
    places = () => (E.dataset.home ? SITES.map((c) => [c, ONMAPS[c][0][0], c === "CLN" ? "Alta" : c === "JHRV" ? "Jackson" : D.sites[c].name]) : ONMAPS[S.c].map(([m, n]) => [S.c, m, n]));
  function paint() {
    if (!E?.isConnected) return;
    const P = places(),
      f = E.contains(document.activeElement) && document.activeElement,
      was = f && Object.entries(f.dataset)[0];
    $(".onm-where").innerHTML = P.length > 1 ? P.map(([c, m, n]) => `<button class="chip" data-c="${c}" data-map="${m}" aria-pressed="${E.dataset.home ? c === S.c : m === S.m}">${esc(n)}</button>`).join("") : "";
    $(".onm-days").innerHTML = strip();
    $(".onm-views").innerHTML = Object.entries(SHOWS).map(([k, n]) => `<button data-view="${k}" aria-pressed="${k === S.view}">${n}</button>`).join("");
    $(".onm-txt").innerHTML = words();
    if (E.dataset.home) $(".onm-go").innerHTML = `<a class="btn" href="#${MTN[S.c].slug}">Everything on ${esc(S.c === "CLN" ? "Alta and Snowbird" : D.sites[S.c].full || D.sites[S.c].name)}</a>`;
    const img = E.querySelector(".poster"),
      pic = `assets/view-${key() === "snowmass" ? "highlands" : key()}`;
    if (!live && !img.src.includes(`${pic}.webp`)) Object.assign(img, { srcset: `${pic}-s.webp 1200w, ${pic}.webp 2400w`, sizes: "100vw", src: `${pic}.webp` });
    img.style.objectPosition = { altabird: "80% 0", highlands: "64% 0" }[key()] || ""; // a phone shows only a slice of the picture
    if (was && document.activeElement !== f) E.querySelector(`[data-${was[0].replace(/[A-Z]/g, (x) => `-${x.toLowerCase()}`)}="${was[1]}"]`)?.focus({ preventScroll: true });
  }
  const send = (more) => order({ m: S.m, view: S.view, ...(S.view === "snow" ? { snow: snowOf() } : {}), ...(S.view === "plan" ? { day: S.d } : {}), from: FROM[key()], ...more });
  function open() {
    if (frame) return;
    E.classList.add("busy");
    frame = document.createElement("iframe");
    frame.title = "3D map of the mountain";
    /* a saved copy of the data is read as of when it was saved; the video player only runs on the site itself */
    frame.src = `maps/stage.html?${new URLSearchParams({ m: S.m, show: "snow", at: Date.parse(D.made) + 6e4, ...(location.host.endsWith("github.io") ? {} : { noplay: 1 }) })}`;
    frame.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    E.querySelector(".frame").prepend(frame);
    clearTimeout(late);
    late = setTimeout(() => {
      if (live || !E?.isConnected) return;
      E.querySelector(".wait").innerHTML = `Still loading. If nothing comes, <a href="${LIVEMAP}?m=${encodeURIComponent(S.m)}" target="_blank" rel="noopener">open it on the site</a>.`;
    }, 25000);
  }
  addEventListener("message", (e) => {
    const q = e.data?.stage;
    if (!q || !frame || e.source !== frame.contentWindow) return;
    if (q.ready) return send(S.spot != null && S.view === "spots" ? { spot: S.spot } : {});
    if (q.drawn) {
      live = true;
      E.classList.add("live");
      E.classList.remove("busy");
      return paint();
    }
    if (q.snow) said.snow = q.snow;
    if (q.plan) {
      said.plan = q.plan;
      /* the plan needs hourly wind, so only the next days have one */
      if (q.plan.day) S.d = q.plan.day;
    }
    if (q.hour) {
      const was = said.hour?.playing;
      said.hour = q.hour;
      const p = $("#onm-hour");
      if (p && was === q.hour.playing) return void (p.textContent = q.hour.i >= 0 ? q.hour.say : "");
    }
    if (q.picked != null) return void (E.querySelector(".onm-read").textContent = q.picked);
    paint();
  });
  const phone = () => matchMedia("(pointer: coarse)").matches || innerWidth < 760 || navigator.connection?.saveData;
  function pick(q, look) {
    const m0 = S.m;
    if (q.c && q.c !== S.c) {
      S.c = q.c;
      S.m = ONMAPS[q.c][0][0];
      S.spot = null;
      if (!q.d) S.d = days(S.c).some((x) => x.d === S.d) ? S.d : best(S.c)?.d;
    }
    if (q.m) S.m = q.m;
    if (S.m.split(":")[0] !== m0?.split(":")[0]) said = {};
    if (S.m !== m0) said.plan = null;
    if (q.d) S.d = q.d;
    if (q.view) S.view = q.view;
    if (q.view && q.view !== "spots") S.spot = null;
    if (q.spot != null) S.spot = q.spot;
    paint();
    if (look) E.querySelector(".frame").scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    if (!frame) return (q.spot != null || q.map) && open();
    send(q.spot != null ? { spot: q.spot } : {});
  }
  function big(on) {
    E.classList.toggle("big", on);
    document.documentElement.classList.toggle("onm-big", on);
    E.querySelector(".fill").textContent = on ? "Close" : "Fill the screen";
  }
  addEventListener("keydown", (e) => e.key === "Escape" && E?.classList.contains("big") && big(false));
  addEventListener("click", (e) => {
    const go = e.target.closest?.("[data-onm]");
    if (!go) return;
    /* a number anywhere on the page, put on its mountain: on Home the map below, elsewhere the mountain's own page */
    const [c, d] = go.dataset.onm.split("|");
    if (E?.isConnected && E.dataset.home && !go.closest("a")) {
      pick({ c, d, view: "snow" });
      E.scrollIntoView({ behavior: "smooth", block: "start" });
      if (!frame) open();
    } else {
      S = { c, m: ONMAPS[c][0][0], d, view: "snow", spot: null, asked: true };
    }
  });
  function start() {
    E = $("#onm");
    if (!E) return;
    E.addEventListener("click", (e) => {
      const b = e.target.closest("button, .poster");
      if (!b) return;
      if (b.matches(".poster, .open")) return open();
      if (b.matches(".fill")) return big(!E.classList.contains("big"));
      const x = b.dataset;
      if (x.map) return pick({ c: x.c, m: x.map });
      if (x.day) return pick({ d: x.day });
      if (x.view) {
        /* where to ski opens on the next day that has hourly wind */
        return pick({ view: x.view, d: x.view === "plan" && !said.plan ? days(S.c)[0]?.d : undefined });
      }
      if (x.spot) return pick({ spot: +x.spot }, true);
      if (x.area) {
        E.querySelector(".frame").scrollIntoView({ block: "nearest", behavior: "smooth" });
        return frame ? order({ area: +x.area }) : open();
      }
      if ("play" in x) return order({ play: 1 });
    });
    paint();
    if (!SPOTS)
      getJSON("maps/local.json")
        .then((j) => ((SPOTS = j), paint()))
        .catch(() => ((SPOTS = {}), paint()));
    if (phone()) return;
    const io = new IntersectionObserver((q) => q.some((x) => x.isIntersecting) && (io.disconnect(), E?.isConnected && open()), { rootMargin: "300px" });
    io.observe(E);
  }
  /* c: a mountain's own page. Without it, Home, where the mountain can be changed too. */
  function block(c) {
    frame = null;
    live = false;
    said = {};
    clearTimeout(late);
    document.documentElement.classList.remove("onm-big");
    const asked = S.asked && (!c || S.c === c);
    if (!asked) {
      const at = c || biggest(),
        keep = S.c === at && days(at).some((x) => x.d === S.d);
      S = { c: at, m: S.c === at && S.m ? S.m : ONMAPS[at][0][0], d: keep ? S.d : best(at)?.d, view: "snow", spot: null };
    }
    S.asked = false;
    setTimeout(start);
    const mb = `about ${{ altabird: 11, jackson: 10, abasin: 8 }[key()] || 9} MB`;
    return `<section class="onm" id="onm"${c ? "" : ' data-home="1"'}>
    <div class="onm-top">${c ? "" : `<div><h2>On the mountain</h2><p class="sub">Our number for one morning, laid over the real ground. Tap any number above to put it here.</p></div>`}<div class="onm-where chips" role="group" aria-label="Mountain"></div></div>
    <div class="onm-in"><div class="left"><div class="onm-days" role="group" aria-label="Morning"></div>
    <div class="frame"><img class="poster" alt=""><button class="btn open">Open the live map<small>${mb}</small></button><p class="wait">Loading the live map</p><button class="fill">Fill the screen</button></div><p class="onm-read small" aria-live="polite"></p></div>
    <div class="onm-say"><div class="onm-views" role="group" aria-label="What to show"></div><div class="onm-txt"></div><div class="onm-go"></div></div></div></section>`;
  }
  /* A button that puts one of our mornings on its mountain */
  const link = (c, d, text) => `<a class="btn" href="#${MTN[c].slug}" data-onm="${c}|${d}">${text}</a>`,
    has = (c, d) => days(c).some((x) => x.d === d);
  return { block, link, has, best, get state() { return S; } };
})();
