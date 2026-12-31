/* "Where to ski" on a mountain's own picture (Aybars, Dec 30 2026): a button by the mountain's name moves the picture closer, lights the day's two or three best laps, shows the lifts to them, and says which
   way to go down. It took the place of the section with a small map on it, which had every run, lodge and lift on it, open or not.
   assets/where/<mountain>.json  made once: areas, the storm maps' ski zones in their order, and laps, each a run or two off one lift. a: its zone. n: its name. r: its runs, all of which must be open. l: the lift.
                                 lv: how hard each run is. ft: its drop. how: the way there or down. top: well known. low: only when there is little else. pic: the picture it shows on, if one does, and there
                                 d: its outlines, box: how far it reaches, at: its middle, parts: where each of two runs lies, way: the traverse to it, s: the lift's name there. All in percent of the picture.
                                 Every lap was checked against the resort's own trail map: /mnt/project-files/app-v2/where-to-ski (README.md, make/)
   skiday.json                   the day's plan (make/skiday.js): which zones are best that day, and why
   maps/status.json              which runs are open and groomed, from the resorts (pipeline/app_runs.py)
   So the laps are chosen again with every plan and every list of open runs, and nothing is drawn ahead. peak.js calls button(), arrive() and left(); styles: look.css. */
"use strict";
window.WHERE = (() => {
const PLACE = { alta: "alta", snowbird: "snowbird", mineral: "snowbird", jackson: "jackson", steamboat: "steamboat", winterpark: "winter-park", vasquez: "winter-park", copper: "copper", copperbowl: "copper", abasin: "a-basin", montezuma: "a-basin", beavers: "a-basin", highlands: "highlands" }, // each picture's mountain
  MAP = (slug) => GROUNDS.find((g) => g.slug === slug).key, // and that mountain's name on the storm maps
  OPEN = new Set(["o", "g", "p"]), // open, groomed, part of it groomed. "h", only part of the run open, doesn't count
  MOVES = 950; // ms, as in look.css
let UP = null; // {one}: it is showing, and the lap picked, by name. Kept while one picture gives way to another

/* Which laps to show: the plan's order (best snow or light first), only laps whose every run is open, each zone's best one, the well-known ones first inside a step of the plan, one for each lift in a step,
   n at most. Fewer than n: a zone's next one, when it is off a lift that isn't in the list yet. A lap marked low (a cat track, a beginner hill) only makes it two when there are fewer.
   seen: those on a picture, or those on none. */
function pick(plan, W, areas, st, n = 3, seen = true) {
  const out = [],
    runs = new Set(),
    open = (r) => OPEN.has(st[r]);
  for (const [low, next] of [[false, false], [false, true], [true, false]])
    for (const [g, group] of plan.groups.entries()) {
      const lifts = new Set(next ? out.map((q) => q.l) : []),
        own = group.areas
          .flatMap((a, at) => W.laps.filter((q) => q.a === areas[a.i] && !!q.low === low && !!q.pic === seen && q.r.every(open) && (q.via || []).every((v) => open(v) || !(v in st))).slice(next ? 1 : 0, next ? 9 : 1).map((q) => ({ ...q, g, at2: at, why: a.why })))
          .sort((a, b) => (b.top || 0) - (a.top || 0) || a.at2 - b.at2);
      for (const q of own) {
        if (out.length >= (low ? 2 : n)) break;
        if (q.r.some((r) => runs.has(r)) || lifts.has(q.l)) continue;
        q.r.forEach((r) => runs.add(r));
        lifts.add(q.l);
        out.push(q);
      }
    }
  return out.sort((a, b) => a.g - b.g);
}
/* The laps to show, and the one well-known lap no picture has (Winter Park's front side, the bottom of Highlands), for a line of words */
function today(plan, W, areas, st) {
  const picks = pick(plan, W, areas, st),
    last = picks.length ? picks.at(-1).g : 9;
  return { picks, also: pick(plan, W, areas, st, 1, false).find((q) => q.top && q.g <= last) || null };
}

/* ---- words ---- */
const lift = (l) => ((s) => (/^(Aerial Tram|Bridger Gondola|Steamboat Gondola)$/.test(s) ? `the ${s}` : s === "The Gondola" ? "the Gondola" : s))(l.replace("Apres", "Après").replace(/ (High Speed Quad|Quad Chair|Lift)$/, "")),
  tagged = (l) => l.replace("Apres", "Après").replace(/ II$/, "").replace(/ (High Speed Quad|Quad Chair|Express|Lift)$/, ""),
  MARKS = { 0: "Green", 1: "Blue", 2: "Blue/black", 3: "Black", 4: "Double black", 5: "Extreme" },
  hard = (q) => q.lv.map((l, i) => (i ? MARKS[l].toLowerCase() : MARKS[l])).join(" and "),
  groomed = (q, st) => (q.r.every((r) => st[r] === "g") ? "groomed" : q.r.some((r) => st[r] === "g" || st[r] === "p") ? "part groomed" : ""),
  quietDay = (p) => /stands? out/.test(p.say) && /^Little new snow/.test(p.say),
  parts = (s) => s.split(/(?<=\.)\s+/).filter(Boolean);
/* the plan's own words, without what names a zone: the laps are named right under it. Where it says which zone has the best snow, that stays when the first lap is in it */
const intro = (p, picks) =>
  parts(p.say)
    .filter((s) => !/^(Start at|May be back|The list below|It[’']s also|For easier runs|If the light gets|Save |Few open areas)/.test(s) && (!/should hold the softest/.test(s) || picks[0]?.g === 0))
    .join(" ");
const back = (p) => ((m) => (m ? `May be back: ${m[1].replace(/,? closed today.*$/, "")}.` : ""))(/May be back: (.*?)\.(?:\s|$)/.exec(p.say));
/* and its reasons for a zone, short: they stand beside a lap. One it doesn't know stays as it is */
const SHORT = [[/^Trees beside the runs? help.*/, "trees beside it"], [/^Some trees, with open.*/, "some trees"], [/^Few trees close by.*/, "few trees, so bumps are hard to see"], [/^Partly out of the wind.*/, "a bit out of the wind"], [/^Out of the wind.*/, "out of the wind, so it may hold extra snow"], [/^Catches some wind.*/, "catches some wind"], [/^Shade keeps old snow.*/, "in the shade, so the snow stays soft"], [/^It can be crusty until.*/, "can be crusty until it warms up"], [/^It can be crusty, and this cold.*/, "can stay crusty in this cold"]];
const why = (q, quiet) =>
  quiet
    ? ""
    : cap(
        parts(q.why || "")
          .filter((s) => !/^Groomed runs/.test(s))
          .map((s) => (SHORT.find(([k]) => k.test(s))?.[1] ?? s.replace(/\.$/, "").replace(/^./, (c) => c.toLowerCase())))
          .join(", "),
      );

/* ---- the button ---- */
const plan = (pic) => ATLAS.first(PLACE[pic]), // [date, plan], or undefined with none ahead
  dayOf = (d) => day(d).toLocaleDateString("en-US", { weekday: "long" });
function button(pic) {
  const x = plan(pic);
  if (!x) return ((UP = null), "");
  return `<div class="x-seg sees" role="group" aria-label="What the picture shows"><button type="button" data-sees="snow" aria-pressed="${!UP}">New snow</button><button type="button" data-sees="ski" aria-pressed="${!!UP}">Where to ski ${dayOf(x[0])}</button></div>`;
}

/* io: pic, pics (all the page's pictures, with what their buttons say), info (the picture's own json), hold() stops the storm, sky(date) puts that day's sky on it (none: the storm's own), redraw(), room() makes the frame as tall as the words need,
   settle() places the snow page's names again, turn(i) shows another picture */
function arrive(box, io) {
  const seg = box.querySelector(".sees");
  if (!seg) return () => {};
  const [date, P] = plan(io.pic),
    slug = PLACE[io.pic],
    quiet = quietDay(P),
    view = box.querySelector(".view"),
    cv = view.querySelector("canvas[role=img]"),
    capt = box.querySelector(".cap"),
    calm = matchMedia("(prefers-reduced-motion: reduce)").matches,
    tall = () => matchMedia("(orientation: portrait), (min-height: 501px)").matches, // of the small ones: the list is under the picture, not beside it
    small = () => matchMedia("(max-width: 1000px) and (orientation: portrait), (max-width: 700px), (max-height: 500px)").matches;
  let L = null, // what is lit and listed: {picks, also, here}
    st = {},
    made = false,
    tags = [],
    pins = [],
    names = [],
    raf = 0,
    done = 0,
    size = ""; // the frame's, when the picture was last placed in it
  view.insertAdjacentHTML("beforeend", `<svg class="lit" viewBox="0 0 1600 900" preserveAspectRatio="none" aria-hidden="true"></svg>`);
  view.insertAdjacentHTML("afterend", `<div class="shade" aria-hidden="true"></div><div class="marks"></div>`);
  (box.querySelector(".turns") || seg).insertAdjacentHTML("afterend", `<p class="heard" role="status"></p><div class="laps" hidden></div>`);
  const svg = view.querySelector(".lit"),
    marks = box.querySelector(".marks"),
    ways = box.querySelector(".laps"),
    told = box.querySelector(".heard"); // for a screen reader: what the press brought
  /* asked for once, on the first press or when the mouse nears the button */
  let coming = null;
  const get = () =>
    (coming ??= Promise.all([getJSON(`assets/where/${slug}.json`), getJSON("maps/status.json")]).then(
      ([W, S]) => {
        st = S[MAP(slug)]?.r || {};
        L = { ...today(P, W, SKIDAY[slug].areas || W.areas, st), list: S[MAP(slug)]?.d };
        L.here = L.picks.filter((q) => q.pic === io.pic);
        made = false; // drawn again after a try that got nothing
      },
      (e) => {
        console.warn("where to ski:", e.message);
        coming = null; // the next press tries again
        L = { picks: [], also: null, here: [], lost: true };
      },
    ));
  const one = () => L.here.find((q) => q.n === UP?.one) || null,
    lit = () => (one() ? [one()] : L.here);

  /* ---- the list ---- */
  function list() {
    const other = (q) => io.pics.find(([pic]) => pic === q.pic)?.[1],
      row = (q, i) => {
        const g = groomed(q, st),
          said = why(q, quiet);
        return `<li${one() && one() !== q ? ' class="dim"' : ""}><button type="button" data-lap="${i}" aria-pressed="${one() === q}">${quiet ? "" : `<i>${i + 1}</i>`}<b>${esc(q.n)}</b><span class="ride">Ride ${esc(lift(q.l))}</span>${q.how ? `<span>${esc(q.how)}</span>` : ""}<span>${[hard(q), g, q.ft ? `${q.ft.toLocaleString("en-US")} ft drop` : ""].filter(Boolean).join(", ")}${said ? `. ${esc(said)}.` : ""}</span>${q.pic === io.pic ? "" : `<span class="there">On the ${esc(other(q))} picture</span>`}</button></li>`;
      };
    const words = intro(P, L.picks);
    told.textContent = L.lost ? "The runs didn't load" : one() ? `${one().n}, on the picture` : `${L.picks.length || "No"} ${L.picks.length === 1 ? "lap" : "laps"} for ${dayOf(date)}`;
    ways.innerHTML = `<h2>${quiet ? `Nothing stands out ${dayOf(date)}` : dayOf(date)}</h2><p>${esc(words)}${L.lost ? " The runs to go with it didn’t load. Press the button again to try once more." : L.picks.length ? "" : " None of the runs we’d send you to is on the resort’s list of open runs yet."}</p>${L.picks.length ? `<ol${quiet ? ' class="even"' : ""}>${L.picks.map(row).join("")}</ol>` : ""}${one() && L.here.length > 1 ? `<button type="button" class="all">${L.picks.length > 2 ? "See them all" : "See both"}</button>` : `${L.also ? `<p class="more">Not on this picture: ${esc(L.also.n)}, off ${esc(lift(L.also.l))}.</p>` : ""}${back(P) ? `<p class="more">${esc(back(P))}</p>` : ""}`}<p class="more">${L.list ? `Open and groomed runs as of ${dayOf(L.list)}. ` : ""}<a href="#map-${slug}">Go through the day on the live map</a></p>`;
  }

  /* ---- the picture ---- */
  const D = (flat) => {
    let s = "";
    for (let i = 0; i < flat.length; i += 2) s += `${i ? "L" : "M"}${(flat[i] * 16).toFixed(1)} ${(flat[i + 1] * 9).toFixed(1)}`;
    return s;
  };
  function draw() {
    made = true;
    const area = (q) => q.d.map((r) => `${D(r)}Z`).join("");
    svg.innerHTML = `<defs><filter id="w-soft" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.2"/></filter><mask id="w-hole" maskUnits="userSpaceOnUse" x="0" y="0" width="1600" height="900"><rect width="1600" height="900" fill="#fff"/><g filter="url(#w-soft)">${L.here.map((q, i) => `<path data-i="${i}" d="${area(q)}" fill="#000"/>`).join("")}</g></mask></defs>
      <rect class="dark" width="1600" height="900" mask="url(#w-hole)"/>${L.here.map((q, i) => `<path class="rim" data-i="${i}" d="${area(q)}"/>${(q.way || []).map((w) => `<path class="way" data-i="${i}" d="${D(w)}"/>`).join("")}`).join("")}
      ${Object.entries(io.info.lifts).map(([n, l]) => `<g data-lift="${esc(n)}">${["under", ""].map((k) => `<path class="${k}" d="${D(l.line.flat())}"/>`).join("")}</g>`).join("")}`;
    marks.innerHTML = "";
    const add = (kind, html, more = {}) => {
      const e = document.createElement(kind === "pin" ? "button" : "div");
      e.className = `w-${kind} gone`;
      if (kind === "pin") e.type = "button";
      else e.setAttribute("aria-hidden", "true");
      e.innerHTML = html;
      marks.append(e);
      return { e, ...more };
    };
    tags = Object.entries(io.info.lifts).map(([n, l]) => add("tag", esc(tagged(n)) + (l.of ? `, ${esc(l.of)}` : ""), { n, l }));
    pins = L.here.map((q, i) => add("pin", `${quiet ? "" : `<i>${L.picks.indexOf(q) + 1}</i>`}<span>${esc(q.n)}</span>`, { q, i }));
    names = L.here.flatMap((q) => (q.parts || []).map(([n, x, y]) => add("part", esc(n), { q, x, y })));
    pins.forEach((p) => (p.e.onclick = () => choose(p.q)));
  }
  /* where the picture sits in the frame: s its width, x and y its corner */
  const rest = () => ({ s: view.offsetWidth, x: view.offsetLeft, y: view.offsetTop }),
    edge = () => capt.offsetLeft + capt.offsetWidth;
  function aim() {
    const r = rest();
    if (!UP || small() || !lit().length) return r; // a phone keeps the whole mountain in view
    const W = box.clientWidth,
      H = box.clientHeight,
      q1 = one(),
      left = edge() + 78,
      b = [100, 100, 0, 0],
      add = (x, y) => ((x = Math.max(0, Math.min(100, x))), (y = Math.max(0, Math.min(100, y))), (b[0] = Math.min(b[0], x)), (b[1] = Math.min(b[1], y)), (b[2] = Math.max(b[2], x)), (b[3] = Math.max(b[3], y)));
    for (const q of lit()) {
      add(q.box[0], q.box[1]);
      add(q.box[2], q.box[3]);
      if (!q1 && q.s) for (const [x, y] of io.info.lifts[q.s].line) add(x, y);
    }
    const [top, low, right] = q1 ? [90, 60, 110] : [74, 34, 60],
      w = W - left - right,
      h = H - top - low,
      s = Math.max(Math.min((w / (b[2] - b[0])) * 100, (h / (((b[3] - b[1]) * 9) / 16)) * 100, W * (q1 ? 2.1 : 1.6)), W - edge() + 40),
      x = left + (w - ((b[2] - b[0]) / 100) * s) / 2 - (b[0] / 100) * s,
      y = top + (h - (((b[3] - b[1]) / 100) * s * 9) / 16) / 2 - ((b[1] / 100) * s * 9) / 16;
    const room = H - (s * 9) / 16; // under a picture that doesn't fill the frame
    return { s, x: Math.min(edge() - 10, Math.max(W - s, x)), y: room > 0 ? 0 : Math.min(0, Math.max(room, y)) };
  }
  const at = (c, x, y) => [c.x + (x / 100) * c.s, c.y + ((y / 100) * c.s * 9) / 16];
  /* names, each in a free place for the view c: the laps' first, then their lifts', then the other lifts' */
  function place(c) {
    const W = box.clientWidth,
      H = small() ? c.y + (c.s * 9) / 16 : box.clientHeight,
      T = small() ? c.y : 6,
      left = small() ? (tall() ? 4 : edge() + 6) : edge() + 40,
      o = box.getBoundingClientRect(),
      full = small() ? [] : [...box.querySelectorAll(".to3d > *")].map((e) => e.getBoundingClientRect()).filter((r) => r.width).map((r) => [r.left - o.left, r.top - o.top, r.right - o.left, r.bottom - o.top]),
      about = (x, y, w, h) => [x - w / 2, y - h / 2, x + w / 2, y + h / 2],
      free = (r, p = 4) => r[0] > left && r[2] < W - 6 && r[1] > T && r[3] < H - 4 && !full.some((q) => r[0] < q[2] + p && r[2] > q[0] - p && r[1] < q[3] + p && r[3] > q[1] - p),
      put = (m, g) => {
        m.e.classList.toggle("gone", !g);
        if (g) m.to = g;
      };
    const lap = small() ? [] : lit().flatMap((q) => q.d.flatMap((d) => d.flatMap((_, i) => (i % 2 ? [] : [at(c, d[i], d[i + 1])])))); // the lit ground, which a name should stay off
    for (const p of pins) {
      const [x, y] = at(c, ...p.q.at),
        w = p.e.offsetWidth,
        h = p.e.offsetHeight,
        others = (one() ? [] : L.here).filter((q) => q !== p.q).map((q) => at(c, ...q.at)),
        mine = [...(p.q.parts || []).map((a) => at(c, a[1], a[2])), [x, y]],
        away = (X, Y, [u, v]) => Math.hypot(Math.max(0, Math.abs(X - u) - w / 2), Math.max(0, Math.abs(Y - v) - h / 2));
      let best = null,
        low = 1e9;
      const up = UP && (!one() || (one() === p.q && !p.q.parts?.length)); // one lap picked: its two runs say their own names
      if (up)
        for (const m of mine)
          for (const dy of small() ? [0, -14, 14, -26, 26] : [0, -34, 34, -62, 62, -92, 92, -124, 124, -160, 160])
            for (const dx of [-1, 1, 0])
              for (const more of small() ? [0, 8, 18] : [26, 60, 100, 150, 210]) {
                if (!dx && !dy && !small()) continue;
                const X = Math.max(left + w / 2 + 1, Math.min(W - w / 2 - 8, m[0] + dx * (w / 2 + more))),
                  Y = m[1] + dy,
                  own = away(X, Y, m),
                  cost = own + Math.abs(dy) * 0.1 + (!small() && lap.some(([u, v]) => Math.abs(X - u) < w / 2 + 4 && Math.abs(Y - v) < h / 2 + 4) ? 70 : 0) + (others.some((u) => away(X, Y, u) < own) ? 160 : 0) + (others.some((u) => away(X, Y, u) < 8) ? 300 : 0);
                if (cost < low && free(about(X, Y, w, h))) ((low = cost), (best = [X - w / 2, Y - h / 2]));
              }
      if (up) best ||= [Math.min(W - w - 10, Math.max(left, x - w / 2)), Math.max(T, Math.min(H - h, y - h / 2))];
      put(p, best);
      if (best) full.push([best[0], best[1], best[0] + w, best[1] + h]);
    }
    for (const t of names) {
      let g = null;
      if (UP && one() === t.q && !small()) {
        const [x, y] = at(c, t.x, t.y),
          w = t.e.offsetWidth,
          h = t.e.offsetHeight,
          to = [[0, 0], [w / 2 + 30, 0], [-w / 2 - 30, 0], [0, -34], [0, 34], [w / 2 + 60, -30], [-w / 2 - 60, 30]].find(([a, b]) => free(about(x + a, y + b, w, h)));
        if (to) ((g = [x + to[0] - w / 2, y + to[1] - h / 2]), full.push([g[0], g[1], g[0] + w, g[1] + h]));
      }
      put(t, g);
    }
    const use = new Set(lit().map((q) => q.s));
    for (const t of [...tags].sort((a, b) => use.has(b.n) - use.has(a.n) || !!a.l.of - !!b.l.of || !!b.l.big - !!a.l.big)) {
      const on = use.has(t.n),
        w = t.e.offsetWidth,
        h = t.e.offsetHeight,
        l = t.l.line;
      t.e.classList.toggle("off", !on);
      let g = null;
      if (UP && (on || (!one() && !small())))
        find: for (const k of [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8, 0.1, 0.9]) {
          const i = Math.min(l.length - 2, Math.floor(k * (l.length - 1))),
            f = k * (l.length - 1) - i,
            [x, y] = at(c, l[i][0] + (l[i + 1][0] - l[i][0]) * f, l[i][1] + (l[i + 1][1] - l[i][1]) * f);
          for (const dx of [0, w * 0.62, -w * 0.62]) {
            const r = about(x + dx, y, w, h);
            if (free(r)) {
              g = [r[0], r[1]];
              full.push(r);
              break find;
            }
          }
        }
      put(t, g);
    }
  }
  const all = () => [...pins, ...names, ...tags],
    set = (m) => m.to && (m.e.style.transform = `translate(${m.to[0].toFixed(1)}px, ${m.to[1].toFixed(1)}px)`);
  /* moves the picture and what is written on it to where aim() says: both by the same curve, so a name stays on its run on the way */
  const now = () => ((v, b) => ({ s: v.width, x: v.left - b.left, y: v.top - b.top }))(view.getBoundingClientRect(), box.getBoundingClientRect()), // where it is this moment, also on its way
    pull = (r, c) => {
      const k = c.s / r.s;
      view.style.transform = Math.abs(k - 1) < 1e-4 && Math.abs(c.x - r.x) < 0.5 && Math.abs(c.y - r.y) < 0.5 ? "" : `translate(${(c.x - r.x).toFixed(2)}px, ${(c.y - r.y).toFixed(2)}px) scale(${k.toFixed(5)})`;
      return k;
    };
  function move(quick, from) {
    quick ||= calm || small();
    io.room(); // first, for the frame's height moves the picture too
    size = `${box.clientWidth} ${box.clientHeight}`;
    const r = rest(),
      to = aim();
    from ||= to;
    svg.querySelectorAll("[data-i]").forEach((e) => e.classList.toggle("gone", !!one() && L.here[+e.dataset.i] !== one()));
    const use = new Set(lit().map((q) => q.s));
    svg.querySelectorAll("[data-lift]").forEach((e) => ((e.className.baseVal = use.has(e.dataset.lift) ? "on" : "off")));
    place(to);
    box.classList.add("still");
    if (!quick) pull(r, from);
    if (!quick)
      for (const m of all()) {
        if (!m.to || m.e.classList.contains("placed")) continue;
        /* a name that wasn't up yet starts where its own spot is now */
        const back = [((m.to[0] - to.x) / to.s) * from.s + from.x, ((m.to[1] - to.y) / to.s) * from.s + from.y];
        m.e.style.transform = `translate(${back[0].toFixed(1)}px, ${back[1].toFixed(1)}px)`;
      }
    void box.offsetWidth;
    if (!quick) box.classList.remove("still");
    all().forEach((m) => (set(m), m.e.classList.toggle("placed", !!m.to && !m.e.classList.contains("gone"))));
    const k = pull(r, to);
    svg.style.setProperty("--k", k);
    svg.classList.toggle("foot", !!UP && (small() || to.y + (to.s * 9) / 16 < box.clientHeight - 1));
    box.style.setProperty("--edge", `${edge()}px`);
    if (quick) requestAnimationFrame(() => box.classList.remove("still"));
    /* the picture's own dark sides go as it comes closer, and once it is there it is drawn as sharp as it is now large */
    cancelAnimationFrame(raf);
    clearTimeout(done);
    const a = cv.bare || 0,
      b = UP && !small() && lit().length ? 1 : 0,
      t0 = performance.now(),
      full = to.y + (to.s * 9) / 16 >= box.clientHeight - 1, // it reaches the bottom of the frame
      end = () => {
        cv.bare = b;
        cv.whole = full;
        cv.near = k;
        io.redraw();
        if (!UP) io.settle();
      };
    if (quick) return end();
    cv.whole = full;
    const step = (t) => {
      const x = Math.min(1, (t - t0) / MOVES);
      cv.bare = a + (b - a) * x;
      io.redraw();
      if (x < 1) raf = requestAnimationFrame(step);
    };
    if (a !== b) raf = requestAnimationFrame(step);
    done = setTimeout(end, MOVES + 60);
  }
  function choose(q) {
    if (q && q.pic !== io.pic) {
      UP.one = q.n;
      return io.turn(io.pics.findIndex(([pic]) => pic === q.pic));
    }
    UP.one = q && one() !== q ? q.n : null;
    show();
  }
  function show(quick, from = now()) {
    if (!made) draw();
    const kept = ways.contains(document.activeElement) ? document.activeElement.dataset.lap || "all" : null;
    list();
    if (kept) (ways.querySelector(`[data-lap="${kept}"]`) || ways.querySelector("button, a"))?.focus({ preventScroll: true });
    move(quick, from);
  }
  async function on(quick) {
    UP ||= { one: null };
    seg.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.sees === "ski"));
    io.hold();
    await get(); // the snow stays up until there is something to put in its place
    if (!box.isConnected || !UP) return;
    /* another side of the mountain shows more of the day's laps: go there. A picture picked by its own button stays */
    if (!quick && !L.here.length && L.picks.length) {
      const n = {};
      L.picks.forEach((q) => (n[q.pic] = (n[q.pic] || 0) + 1));
      const best = L.picks.map((q) => q.pic).reduce((a, b) => (n[b] > n[a] ? b : a)),
        i = io.pics.findIndex(([pic]) => pic === best);
      if (i >= 0) return io.turn(i);
    }
    const from = now();
    box.away = true;
    box.classList.add("where");
    io.sky(date);
    ways.hidden = false;
    show(quick, from);
  }
  function off() {
    if (!UP) return;
    const from = now();
    UP = null;
    told.textContent = "";
    seg.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.sees === "snow"));
    box.classList.remove("where");
    ways.hidden = true;
    io.sky(null);
    if (made) move(false, from);
    else (io.room(), io.settle());
  }
  seg.onclick = (e) => {
    const to = e.target.closest("button")?.dataset.sees;
    if (to === "snow") off();
    else if (to && (!UP || L?.lost)) on();
    else if (to && UP.one) choose(null);
  };
  seg.onpointerenter = (e) => e.pointerType === "mouse" && get();
  ways.onclick = (e) => {
    const b = e.target.closest("button");
    if (b) choose(b.dataset.lap ? L.picks[+b.dataset.lap] : null);
  };
  const esc1 = (e) => e.key === "Escape" && UP?.one && !box.matches(".open, .waiting") && choose(null);
  document.addEventListener("keydown", esc1);
  const look = new ResizeObserver(() => {
    if (UP && made && size !== `${box.clientWidth} ${box.clientHeight}`) requestAnimationFrame(() => box.isConnected && UP && move(true));
  });
  look.observe(box);
  if (UP) on(true);
  return () => {
    document.removeEventListener("keydown", esc1);
    look.disconnect();
    cancelAnimationFrame(raf);
    clearTimeout(done);
  };
}
/* the page is being left, or (keep) one of its pictures is giving way to another */
const left = (keep) => keep || (UP = null);
return { button, arrive, left, up: () => !!UP, mountains: [...new Set(Object.values(PLACE))] }; // mountains: what live.js saves on a phone
})();
