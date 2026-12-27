/* The mountain in 3D, as one page of its own that every mountain leads to: #map-alta (Ski day) and #map-alta-scout (Scout).
   The forecast says which mountain and which day; this says where on it. Two jobs, one switch: Ski day follows our forecast hour by hour, Scout is the bare ground, always there.
   The map is the storm maps' own page cut down to the map alone (make/stage.py); this file is everything around it. SKIDAY (make/skiday.js) holds each mountain's plan and a
   picture of it, made with the forecast, so the words are here before the map is, and other pages can show them without loading a map at all. */
"use strict";
const GROUNDS = [
    ["alta", "altabird:Alta", "Alta", "CLN"],
    ["snowbird", "altabird:Snowbird", "Snowbird", "CLN"],
    ["jackson", "jackson", "Jackson Hole", "JHRV"],
    ["steamboat", "steamboat", "Steamboat", "STORM"],
    ["winter-park", "winterpark", "Winter Park", "CABTP"],
    ["copper", "copper", "Copper", "CO070"],
    ["a-basin", "abasin", "A-Basin", "SCEC2"],
    ["highlands", "highlands", "Aspen Highlands", "SMASS"],
  ].map(([slug, map, name, site]) => ({ slug, map, name, site, key: map.split(":")[0] })),
  RATINGS = { 1: "Blue", 2: "Blue/black", 3: "Black", 4: "Double black", 5: "Extreme" },
  SHADES = {
    1: ["Least sun|#7683b5", "A little|#a9b7d8", "Medium|#ffe27a", "A lot|#ffa23a", "Most sun|#e4472a"],
    2: ["Under 25°|#e8eef0", "25–30°|#ffe45c", "30–35°|#ff9d2e", "35–40°|#e8302a", "Over 40°|#8e2bd9"],
    0: ["Wind thins it|#e8833f", "Same|#eef2f4", "Wind adds snow|#4f7fe6"],
  };
const SUNAT = ["8 am", "9 am", "10 am", "11 am", "noon", "1 pm", "2 pm", "3 pm", "4 pm"];
/* If the 3D map ships on computers first: false here, and a phone's map page is the same plan in words with a still picture of it, and the known jumps and cliffs with their
   videos. Nothing heavy is loaded. Add ?still to the address to see it as it would be. */
const PHONE_MAP = true,
  STILL = () => (!PHONE_MAP || /[?&]still\b/.test(location.search)) && innerWidth < 820 && matchMedia("(pointer: coarse)").matches;
let SKIDAY = null, // {place slug: {days: {date: plan}, base, top, g, stake}}
  KNOWN = null; // the known jumps, cliffs and chutes, from the maps' local.json

const ATLAS = (() => {
  let S = { p: GROUNDS[0], mode: "day", d: null, levels: [], color: 4, sun: 0, card: null, find: "", h: -1 },
    E = null,
    frame = null,
    live = false,
    plan = null,
    runs = [],
    late = 0,
    norock = false,
    dragged = -1e9;
  const HERE = () => window.MAPS_HERE || GROUNDS.map((p) => p.key), // a private copy holds only some mountains
    baked = () => SKIDAY?.[S.p.slug]?.days || {},
    days = () => Object.keys(baked()).filter((d) => d >= D.today).sort(),
    full = (d) => day(d).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" }),
    now = () => (plan?.day === S.d && plan.of === S.p.map ? plan : live && S.levels.length ? null : baked()[S.d]),
    order = (q) => frame?.contentWindow?.postMessage({ stage: q }, "*"),
    known = () => KNOWN?.[S.p.key] || [],
    here = () => known().filter((_, i) => SKIDAY?.[S.p.slug]?.spots?.includes(i) ?? true),
    spotName = (l) => l.n + (l.g ? "?" : ""),
    phone = () => innerWidth < 820,
    /* the day in a few words. Half a day of flat light belongs in it, or "a sunny day" sits right above "the light is likely flat until noon" */
    title = (p) => {
      const flat = /likely flat (until [^,.]+)/.exec(p.say);
      return flat ? `Flat light ${flat[1]}, then ${/sunny/.test(p.title) ? "sun" : "better light"}` : cap(p.title.replace(/^[^:]*: /, ""));
    },
    /* its weather. How much snow is left out: our own number is on the day's button, and one model's beside it reads as a second forecast */
    weather = (p) => p.forecast.replace(/^[^:]*: /, "").replace(/^[^.]*new snow[^.,]*(?:, with ([^.]*))?\. ?/, (_, w) => (w ? `${cap(w)}. ` : "")).replace(/ ?How hard it blows up top comes from[^.]*\./, ""),
    order1 = (p) => [...(p.first ? [{ name: `First, while the light is flat (${p.first.until})`, tree: 1, areas: [p.first] }] : []), ...p.groups],
    KIND = { jump: "Jump or cliff", line: "Chute", area: "Area" },
    hourName = (i) => { const h = (16 + i) % 24; return h === 0 ? "midnight" : h === 12 ? "noon" : `${h % 12} ${h < 12 ? "am" : "pm"}`; };

  /* ---- the panel ---- */
  const areaBtn = (a) => STILL() ? `<b>${esc(a.n)}</b>` : `<button class="lk" data-area="${a.i}">${esc(a.n)}</button>`;
  function dayWords() {
    const L = days(),
      p = now();
    if (!L.length) return `<h2>No ski day to plan yet</h2><p>The plan follows the hourly forecast, which reaches a day or two ahead. ${STILL() ? "</p>" : `Until then the ground is here to look over.</p><p><button class="btn" data-mode="scout">Scout ${esc(S.p.name)}</button></p>`}`;
    const chips = L.map((d) => { const x = line(S.p.site).find((x) => x.d === d); return `<button data-d="${d}" aria-pressed="${d === S.d}"><b>${d === D.today ? "Today" : wd(d)} ${num(d)}</b><small>${x?.v >= 0.5 ? `${g(x.src === "ours" ? x.v : Math.round(x.v))}" new` : "No new snow"}</small></button>`; }).join("");
    return `<div class="a-days" role="group" aria-label="Day">${chips}</div>
      ${p ? `<h2>${esc(title(p))}</h2><p>${esc(p.say)}</p>${hours(p)}
      ${p.first ? `<div class="grp"><h3><i class="t"></i>First, while the light is flat</h3><p>${areaBtn(p.first)}<small>${p.first.mark ? `${esc(cap(p.first.mark))}. ` : ""}Trees to see by, ${esc(p.first.until)}.</small></p></div>` : ""}
      ${p.groups.map((q, i) => `<div class="grp"><h3><i style="background:${esc(q.color)}">${q.no ? "×" : i + 1}</i>${esc(q.name)}</h3>${q.areas.map((a) => `<p>${areaBtn(a)}<small>${esc(a.mark)}. ${esc(a.why)}</small></p>`).join("")}</div>`).join("")}
      ${p.care ? `<p class="small">${esc(p.care)}</p>` : ""}${levels(p)}<p class="small">${esc(weather(p))} From one hourly model.</p><p class="small">The plan knows wind, sun and trees. It hasn't been compared with a day on the hill yet.</p>` : "<p>Working it out.</p>"}`;
  }
  /* One slider for the whole day, 4 pm the evening before to 4 pm: snow as bars, sun as a yellow ground, lift hours underlined */
  function hours(p) {
    const C = p.col || [];
    if (!C.length) return "";
    const top = Math.max(0.3, ...C.map((x) => x?.snow || 0));
    return `<div class="a-hours"><svg viewBox="0 0 240 34" preserveAspectRatio="none" aria-hidden="true">${C.map((x, i) => (x ? `${x.sun ? `<rect class="sun" x="${i * 10}" width="10" height="34"/>` : ""}${x.snow >= 0.02 ? `<rect class="sn" x="${i * 10 + 1.5}" width="7" y="${31 - (28 * x.snow) / top}" height="${(28 * x.snow) / top}"/>` : ""}` : "")).join("")}<rect class="open" x="170" y="31.5" width="70" height="2.5"/></svg>
      ${STILL() ? "" : `<input type="range" min="0" max="23" step="1" value="${S.h < 0 ? 17 : S.h}" id="a-hour" aria-label="Hour" class="${S.h < 0 ? "off" : ""}" aria-valuetext="${S.h < 0 ? "Whole day" : hourName(S.h)}" ${live ? "" : "disabled"}>`}<div class="ticks" aria-hidden="true">${[0, 4, 8, 12, 16, 20].map((i) => `<span style="left:${((i + 0.5) / 24) * 100}%">${hourName(i)}</span>`).join("")}</div>
      ${STILL() ? `<p class="small">Blue is snow, yellow is sun, the dark line is lift hours.</p></div>` : `<div class="hr"><p id="a-say">${S.h < 0 ? "Blue is snow, yellow is sun, the dark line is lift hours. Slide to see the wind on the slopes." : esc(S.said || "")}</p><button class="chip" data-whole="h" aria-pressed="${S.h < 0}"${live ? "" : " disabled"}>Whole day</button></div></div>`}`;
  }
  const levels = (p) => (live && p.levels ? `<details class="a-lev"${S.levels.length ? " open" : ""}><summary>Runs in the plan: ${S.levels.length ? listed(S.levels.map((l) => RATINGS[l].toLowerCase())) : "every rating"}</summary><div class="chips">${p.levels.map((x) => `<button class="chip" data-level="${x.l}" aria-pressed="${S.levels.includes(x.l)}">${esc(x.n)}</button>`).join("")}</div></details>` : "");
  function scoutWords() {
    const L = here();
    if (STILL()) return L.length ? hits() : `<h2>No known jumps or cliffs listed at ${esc(S.p.name)} yet</h2>`;
    return `<h2>Scout ${esc(S.p.name)}</h2>
      <div class="a-color"><span id="a-cl">Color the slopes by</span><div class="seg3" role="group" aria-labelledby="a-cl">${[[4, "Nothing"], [2, "Steepness"], [1, "Sun"]].map(([k, n]) => `<button data-color="${k}" aria-pressed="${S.color === k}">${n}</button>`).join("")}</div>
      ${S.color === 1 ? `<div class="a-sun a-hours"><input type="range" min="1" max="9" step="1" value="${S.sun || 5}" id="a-sunat" class="${S.sun ? "" : "off"}" aria-label="Sun at" aria-valuetext="${S.sun ? SUNAT[S.sun - 1] : "Whole day"}"><div class="ticks" aria-hidden="true">${[0, 2, 4, 6, 8].map((i) => `<span style="left:${(i / 8) * 100}%">${SUNAT[i]}</span>`).join("")}</div><div class="hr"><p>${S.sun ? `Sun at ${SUNAT[S.sun - 1]}` : "Sun added up over the day"}, late December</p><button class="chip" data-whole="sun" aria-pressed="${!S.sun}">Whole day</button></div></div>` : ""}</div>
      ${norock ? `<p class="small">The real 3D rock is off, because this phone closed the map once. <button class="lk" data-rock>Turn it back on</button></p>` : ""}
      <label class="a-find"><span>Find a run${L.length ? ", chute or jump" : ""}</span><input type="search" id="a-q" value="${esc(S.find)}" autocomplete="off" placeholder="Type a name"></label><div id="a-hits">${hits()}</div>`;
  }
  function hits() {
    const q = S.find.trim().toLowerCase(),
      L = here(),
      spot = (l) => `<button data-spot="${known().indexOf(l)}"><b>${esc(spotName(l))}</b><small>${KIND[l.k] || ""}${l.v?.length ? ", video" : ""}</small></button>`;
    if (!q) return L.length ? `<h3>Known jumps, cliffs and chutes</h3><div class="hits">${L.map(spot).join("")}</div>` : "";
    const A = L.filter((l) => l.n.toLowerCase().includes(q)),
      B = runs.filter((n) => n.toLowerCase().includes(q)).slice(0, 12);
    return A.length + B.length ? `<div class="hits">${A.map(spot).join("")}${B.map((n) => `<button data-run="${esc(n)}"><b>${esc(n)}</b><small>Run</small></button>`).join("")}</div>` : `<p>${live ? "Nothing here by that name." : "Runs can be searched once the map is up."}</p>`;
  }
  /* What was tapped, in the panel's place, with a way back */
  const STATE = { g: "Groomed", p: "Partly groomed", o: "Open, not groomed", h: "Partly open", c: "Closed" },
    ft = (x) => Math.round(x).toLocaleString("en-US");
  function card() {
    const { run: r, area: a, spot: i } = S.card,
      back = `<button class="a-back2" data-close>‹ ${S.mode === "day" ? "The day's plan" : STILL() ? "Jumps and cliffs" : `Scout ${esc(S.p.name)}`}</button>`;
    if (r)
      return `${back}<h2>${esc(r.n)}</h2><p class="tagline">${esc(r.mark)}${r.st ? `. ${STATE[r.st] || ""} ${esc(r.when)}` : ""}</p><dl><div><dt>Drop</dt><dd>${ft(r.top - r.foot)} ft</dd></div>${r.len ? `<div><dt>Length</dt><dd>${r.len > 2600 ? `${(r.len / 5280).toFixed(1)} miles` : `${ft(Math.round(r.len / 50) * 50)} ft`}</dd></div>` : ""}${r.steep ? `<div><dt>Steepest 100 ft</dt><dd>${r.steep}°</dd></div>` : ""}<div><dt>Top</dt><dd>${ft(r.top)} ft</dd></div></dl>${r.sun ? `<p>${r.sun === "none" ? `No direct sun to speak of in ${esc(r.mon)}, so it stays cold.` : `In ${esc(r.mon)} most of it gets direct sun from ${esc(r.sun)}, on a clear day.`}</p>` : ""}${r.osm ? '<p class="small">Rating from OpenStreetMap, not the resort.</p>' : ""}`;
    if (a) {
      const w = S.mode === "day" && now()?.groups.flatMap((q) => q.areas).find((x) => x.i === a.i);
      return `${back}<h2>${esc(a.n)}</h2><p class="tagline">${esc(w?.mark || a.mark)}</p>${w ? `<p>${esc(w.why)}</p>` : ""}<dl><div><dt>From</dt><dd>${ft(a.hi)} ft</dd></div><div><dt>Down to</dt><dd>${ft(a.lo)} ft</dd></div><div><dt>Mostly</dt><dd>${a.mean}°</dd></div><div><dt>Steepest</dt><dd>${a.steep}°+</dd></div></dl>${a.sun ? `<p>Direct sun from ${esc(a.sun)}, on a clear day.</p>` : ""}<h3>Runs here</h3><div class="hits">${a.runs.map((x) => `<button data-run="${esc(x.n)}"><b>${esc(x.n)}</b><small>${STATE[x.st] || "Not on the resort's list"}</small></button>`).join("")}</div>`;
    }
    const l = known()[i],
      v = l.v?.[0],
      at = v ? Math.max(0, Math.floor(v.s ?? (v.h || 0) - 4)) : 0;
    return `${back}<h2>${esc(spotName(l))}</h2><p class="tagline">${KIND[l.k] || ""}</p>${v ? `<p><a class="btn" href="${esc(v.u)}${/youtu/.test(v.u) ? `&t=${at}s` : ""}" target="_blank" rel="noopener">Watch from ${Math.floor(at / 60)}:${String(at % 60).padStart(2, "0")}</a></p>${v.w ? `<p class="small">${esc(cap(v.w))}.${l.k === "jump" ? " Starts just before takeoff." : ""}</p>` : ""}` : ""}<p>${esc(cap(l.t))}.</p>`;
  }
  const key = () => {
    const k = S.mode === "scout" ? S.color : S.h >= 0 ? 0 : now()?.shade;
    return SHADES[k] ? SHADES[k].map((t) => t.split("|")).map(([t, c]) => `<span><i style="background:${c}"></i>${t}</span>`).join("") : "";
  };
  function paint() {
    if (!E?.isConnected) return;
    const f = E.contains(document.activeElement) && document.activeElement,
      was = f && (f.id ? `#${f.id}` : Object.entries(f.dataset).map(([k, v]) => `[data-${k}="${CSS.escape(v)}"]`)[0]);
    E.dataset.mode = S.mode;
    E.querySelectorAll(".a-mode [data-mode]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.mode === S.mode));
    $(".a-txt").innerHTML = S.card ? card() : S.mode === "day" ? dayWords() : scoutWords();
    $(".a-key").innerHTML = live ? key() : "";
    if (STILL()) $(".a-map").hidden = S.mode !== "day" || S.card || !S.d || S.d !== first(S.p)?.[0]; // the picture is of the first day's plan
    if (was && document.activeElement !== f) E.querySelector(was)?.focus({ preventScroll: true });
  }
  const send = (more) => order({ m: S.p.map, view: S.mode === "day" ? "plan" : "scout", ...(S.mode === "day" ? { day: S.d, levels: S.levels, hour: S.h } : { color: S.color, sun: S.sun }), ...more });
  const rest = () => (phone() && S.mode === "scout" ? 0 : 1), // where the phone's sheet sits with nothing picked: low for scouting, so the ground gets the screen
    top = () => { $(".a-side").scrollTop = 0; if (innerWidth > 819 || STILL()) scrollTo(0, 0); };

  function open() {
    if (frame || STILL()) return;
    if (!HERE().includes(S.p.key)) return void (E.querySelector(".wait").innerHTML = `This private copy holds the 3D ground for ${listed([...new Set(GROUNDS.filter((p) => HERE().includes(p.key)).map((p) => p.name))])} only.`);
    E.classList.add("busy");
    frame = document.createElement("iframe");
    frame.title = `3D map of ${S.p.name}`;
    frame.src = `maps/stage.html?${new URLSearchParams({ m: S.p.map, show: "snow", at: Date.parse(D.made) + 6e4 })}`;
    E.querySelector(".a-map").prepend(frame);
    clearTimeout(late);
    late = setTimeout(() => {
      if (live || !E?.isConnected) return;
      E.querySelector(".wait").textContent = "Still loading. A weak signal can take a minute.";
      late = setTimeout(stuck, 40000);
    }, 15000);
  }
  const stuck = () => live || !E?.isConnected || (E.querySelector(".wait").innerHTML = `The 3D map didn't come up. <button class="btn" data-again>Try again</button>`);
  addEventListener("message", (e) => {
    const q = e.data?.stage;
    if (!q || !frame || e.source !== frame.contentWindow) return;
    if (q.ready) return send();
    if (q.failed) return stuck();
    if ("norock" in q) { norock = q.norock; return S.mode === "scout" && !S.card ? paint() : undefined; }
    if (q.drawn) {
      live = true;
      E.classList.add("live");
      E.classList.remove("busy");
      return paint();
    }
    if (q.scout) { runs = q.scout.runs; if (S.mode === "scout" && !S.card && S.find) $("#a-hits").innerHTML = hits(); return; }
    if (q.plan) { plan = q.plan; if (S.card) return; return paint(); }
    if (q.hour) {
      S.said = q.hour.say;
      const p = $("#a-say");
      if (p && S.h >= 0) p.textContent = q.hour.say;
      return;
    }
    if (q.run || q.area || q.spot != null) {
      S.card = q.run ? { run: q.run } : q.area ? { area: q.area } : { spot: q.spot };
      paint();
      E.dataset.sheet = 1; // the map stays in view beside what was picked
      top();
    }
  });
  function click(e) {
    const b = e.target.closest("button");
    if (!b) return;
    const x = b.dataset;
    if ("again" in x) {
      frame.remove();
      frame = null;
      E.querySelector(".wait").textContent = "Loading the 3D map";
      return open();
    }
    if ("rock" in x) { norock = false; paint(); return order({ rock: 1 }); }
    if (b.matches(".grab")) return void (performance.now() - dragged > 300 && (E.dataset.sheet = (+E.dataset.sheet + 1) % 3));
    if (x.see) return order({ [x.see]: x.see === "zoom" ? x.by : 1 });
    if (x.mode) {
      Object.assign(S, { mode: x.mode, card: null, h: -1 });
      history.replaceState(history.state, "", `#map-${S.p.slug}${S.mode === "scout" ? "-scout" : ""}`);
      E.dataset.sheet = rest();
      paint();
      top();
      return send({ none: 1 });
    }
    if (x.d) { Object.assign(S, { d: x.d, h: -1 }); paint(); return send(); }
    if (x.level) {
      const l = +x.level;
      S.levels = S.levels.includes(l) ? S.levels.filter((k) => k !== l) : [...S.levels, l].sort();
      try { localStorage.runsISki = JSON.stringify(S.levels); } catch {}
      return send();
    }
    if (x.color) { S.color = +x.color; S.sun = 0; paint(); return order({ color: S.color, sun: 0 }); }
    if (x.whole) {
      if (x.whole === "h") S.h = -1;
      else S.sun = 0;
      paint();
      return order(x.whole === "h" ? { hour: -1 } : { sun: 0 });
    }
    if ("close" in x) { S.card = null; E.dataset.sheet = S.find ? 1 : rest(); paint(); return order({ none: 1 }); }
    if (x.area) return order({ area: +x.area });
    if (x.run) return order({ run: x.run });
    if (x.spot) { S.card = { spot: +x.spot }; E.dataset.sheet = 1; paint(); top(); return order({ spot: +x.spot }); }
  }
  function input(e) {
    const t = e.target;
    if (t.id === "a-hour") {
      S.h = +t.value;
      t.className = "";
      t.setAttribute("aria-valuetext", hourName(S.h));
      E.querySelector("[data-whole]").setAttribute("aria-pressed", "false");
      $(".a-key").innerHTML = key();
      return order({ hour: S.h });
    }
    if (t.id === "a-sunat") { S.sun = +t.value; paint(); return order({ sun: S.sun }); }
    if (t.id === "a-q") { S.find = t.value; $("#a-hits").innerHTML = hits(); }
  }
  /* A tap on the slider's resting place changes nothing for the browser, but it does ask for that hour */
  const press = (e) => e.target.matches?.("input.off") && input(e);
  /* The sheet on a phone: drag its handle, or tap it */
  function drag(e) {
    const h = e.target.closest(".grab");
    if (!h) return;
    const y0 = e.clientY,
      s0 = +E.dataset.sheet;
    h.setPointerCapture(e.pointerId); // or letting go over the map is never heard
    const up = (q) => { removeEventListener("pointerup", up); const dy = q.clientY - y0; if (Math.abs(dy) > 24) { E.dataset.sheet = Math.max(0, Math.min(2, s0 + (dy < 0 ? 1 : -1))); dragged = performance.now(); } };
    addEventListener("pointerup", up);
  }
  function start() {
    E = $("#atlas");
    E.addEventListener("click", click);
    E.addEventListener("input", input);
    E.addEventListener("click", press);
    E.addEventListener("pointerdown", drag);
    E.addEventListener("focusin", (e) => e.target.id === "a-q" && phone() && (E.dataset.sheet = 2)); // room for the list above the keyboard
    $("#a-place").onchange = (e) => location.replace(`#map-${e.target.value}${S.mode === "scout" ? "-scout" : ""}`); // the way back stays one step
    $(".a-back").onclick = (e) => { 
      if (!history.state?.prev) return;
      e.preventDefault();
      const was = location.hash,
        to = e.currentTarget.hash;
      history.back();
      setTimeout(() => location.hash === was && (location.hash = to), 400); // where a frame won't step back
    };
    paint();
    open();
  }
  /* the page: "alta", "alta-scout", or "alta-2026-12-28" for a day */
  function page(path) {
    const [, slug, mode] = /^(.*?)(?:-(scout|\d{4}-\d\d-\d\d))?$/.exec(path),
      p = GROUNDS.find((x) => x.slug === slug) || GROUNDS[0];
    frame = null;
    live = false;
    plan = null;
    runs = [];
    norock = false;
    clearTimeout(late);
    let levels = [];
    try { levels = JSON.parse(localStorage.runsISki || "[]"); } catch {}
    if (!Array.isArray(levels)) levels = [];
    S = { p, mode: mode === "scout" ? "scout" : "day", d: null, levels, color: 4, sun: 0, card: null, find: "", h: -1 };
    S.d = days().find((d) => d === mode) || days()[0] || null;
    if (S.mode === "day" && !S.d) S.mode = "scout";
    setTimeout(start);
    const back = MTN[p.site];
    if (STILL()) {
      const x = first(p)?.[1];
      return `<section class="atlas still" id="atlas" data-sheet="1"><div class="a-bar"><a class="a-back" href="#${back.slug}"><span aria-hidden="true">‹</span> Forecast</a><select id="a-place" aria-label="Mountain">${GROUNDS.map((x) => `<option value="${x.slug}"${x === p ? " selected" : ""}>${esc(x.name)}</option>`).join("")}</select>
      <div class="a-mode" role="group" aria-label="What to show"><button data-mode="day">Ski day</button><button data-mode="scout">Jumps and cliffs</button></div></div>
      <div class="a-map"><a href="assets/day-${p.slug}.webp" target="_blank" rel="noopener"><img alt="${esc(p.name)} from the air, with the areas numbered in the order to ski them" src="assets/day-${p.slug}.webp" width="1248" height="666"></a><p class="small">Tap the picture to see it larger.${x ? " The 3D map is on the computer." : ""}</p><div class="a-key"></div></div>
      <aside class="a-side"><div class="a-txt"></div></aside></section>`;
    }
    return `<section class="atlas" id="atlas" data-sheet="${rest()}"><div class="a-bar"><a class="a-back" href="#${back.slug}"><span aria-hidden="true">‹</span> Forecast</a><select id="a-place" aria-label="Mountain">${GROUNDS.map((x) => `<option value="${x.slug}"${x === p ? " selected" : ""}>${esc(x.name)}</option>`).join("")}</select>
      <div class="a-mode" role="group" aria-label="What the map is for"><button data-mode="day">Ski day</button><button data-mode="scout">Scout</button></div></div>
      <div class="a-map"><img class="poster" alt="" src="assets/day-${p.slug}.webp"><p class="wait">Loading the 3D map, about ${phone() ? 12 : 13} MB.</p><div class="a-key"></div><div class="a-see"><button data-see="home">Whole mountain</button><button data-see="above">From above</button><button class="z" data-see="zoom" data-by="+" aria-label="Zoom in">+</button><button class="z" data-see="zoom" data-by="-" aria-label="Zoom out">−</button></div></div>
      <aside class="a-side"><button class="grab" aria-label="Make this panel taller or shorter"></button><div class="a-txt"></div></aside></section>`;
  }

  /* ---- what other pages show: words and a picture, no map loaded ---- */
  const places = (site) => GROUNDS.filter((p) => p.site === site),
    first = (p) => Object.entries(SKIDAY?.[p.slug]?.days || {}).filter(([d]) => d >= D.today).sort()[0];
  function teaser(site) {
    const P = places(site).map((p) => [p, first(p)]).filter(([, x]) => x);
    if (!P.length) return `<section class="band panel"><h2>Where to ski</h2><p>The plan for a day on the hill follows the hourly forecast, so it comes a day or two ahead.</p></section>`;
    return `<section class="band panel a-tease"><h2>Where to ski ${wd(P[0][1][0]) ? day(P[0][1][0]).toLocaleDateString("en-US", { weekday: "long" }) : ""}</h2><div class="${P.length > 1 ? "two" : "one"}">${P.map(([p, [, x]]) => `<div class="t1"><a href="#map-${p.slug}" class="pic"><img src="assets/day-${p.slug}.webp" alt="${esc(p.name)} from the air, with the areas numbered in the order to ski them" width="1200" height="640" loading="lazy"></a><div>${P.length > 1 ? `<h3>${esc(p.name)}</h3>` : ""}<p>${esc(x.say)}</p><ol>${order1(x).filter((q) => !q.no).slice(0, x.first ? 4 : 3).map((q) => `<li><i${q.tree ? ' class="t"' : ` style="background:${esc(q.color)}"`}></i><b>${esc(listed(q.areas.slice(0, 2).map((a) => a.n)))}</b> <span>${esc(q.name)}</span></li>`).join("")}</ol><a class="btn" href="#map-${p.slug}">${STILL() ? "See the whole plan" : "Go through the day on the map"}</a></div></div>`).join("")}</div></section>`;
  }
  /* Our number is for the stake. What that makes at the lowest and highest lifts, by how much more that mountain usually gets with height. */
  function height(site, calls) {
    const p = places(site)[0],
      F = SKIDAY?.[p.slug],
      [inches, dates] = calls.sort((a, b) => b[0] - a[0])[0] || [0];
    if (!F?.g || inches < 3) return "";
    const E = (x) => Math.min(1.6, Math.max(0.4, 1 + (F.g * (x - F.ref)) / 1000)),
      at = (x) => Math.round((inches * E(x)) / E(F.stake)),
      [lo, hi] = [at(F.base), at(F.top)];
    return `<p class="a-ht">Our ${g(inches)}" for ${esc(dates)} is at the stake, ${ft(F.stake)} ft. Going by how much more ${esc(p.name)} usually gets higher up, look for about <b>${lo}"</b> at the bottom (${ft(F.base)} ft) and <b>${hi}"</b> at the top (${ft(F.top)} ft).</p>`;
  }
  /* The way in: straight to the day's plan when there is one (for a trip, one that falls inside it), else the bare ground */
  function doors(site, name, from = "", last = "9") {
    const p = places(site)[0],
      d = Object.keys(SKIDAY?.[p.slug]?.days || {}).filter((d) => d >= D.today && d >= from && d <= last).sort()[0],
      plan = d && `<a class="btn" href="#map-${p.slug}${d === first(p)[0] ? "" : `-${d}`}">Where to ski ${day(d).toLocaleDateString("en-US", { weekday: "long" })}</a>`,
      scout = STILL() ? (places(site).some((p) => KNOWN?.[p.key]) && !name ? `<a class="btn" href="#map-${p.slug}-scout">Jumps and cliffs</a>` : "") : `<a class="btn" href="#map-${p.slug}-scout">${name ? `Look over the ground at ${esc(name)}` : "Scout in 3D"}</a>`;
    return name ? plan || scout : (plan || "") + scout;
  }
  return { page, teaser, height, doors, get state() { return S; } };
})();

/* ---- The proposal in words (#proposal) ---- */
const proposal = () => {
  const table = (head, rows) => `<div class="scroll"><table class="tbl nums prop"><thead><tr>${head.map((h) => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((c, i) => `<td>${i ? c : `<b>${c}</b>`}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  return `<section class="band head"><h1>The map and the forecast as one</h1><div class="lead"><p>The forecast answers which mountain and which day. The map answers where on that mountain. So the map becomes the second half of every mountain's page, already set to the day you were reading about, and it stays out of the pages where it has nothing to add.</p></div><p class="row"><a class="btn" href="#map-alta">Alta, Sunday's ski day</a><a class="btn" href="#map-alta-scout">Scout Alta</a><a class="btn" href="#alta">Alta's page</a></p><a class="p-pic" href="#map-alta"><img src="assets/day-alta.webp" width="1200" height="640" alt="Alta in 3D, with the areas numbered in the order to ski them"></a></section>
  <section class="band tight"><h2>Where you meet it</h2>${table(["Page", "What's there", "Why"], [
    ["A mountain's page", "Two buttons on its big picture: where to ski that day, and scout. Under our call, a picture of the day's plan with the first places to ski, in words.", "This is where the question \"where on it?\" comes up. The picture weighs 0.1 to 0.2 MB, the 3D map 7 to 13, so the map loads only when you ask for it."],
    ["A trip, on Home", "One button. Days ahead it says \"Look over the ground at Alta.\" Once the trip is a day or two off, it says where to ski and opens the plan.", "The plan needs an hourly forecast, which reaches a day or two."],
    ["GO morning", "Its \"Where to ski\" opens the same map on today. Not changed in this copy.", "Same plan, same words, one place to fix them."],
    ["Home, Explore, Look back", "No map.", "Home is about which storm. Explore is for models. Neither gets better with a 3D mountain in it."],
  ])}</section>
  <section class="band panel"><h2>Two jobs, one switch</h2><div class="two"><div><h3>Ski day</h3><p>Follows our forecast. Pick the day, slide through the hours, ski the numbers in order. The map picks its own colors: sun on a sunny day, wind when you're on a windy hour.</p></div><div><h3>Scout</h3><p>The bare mountain in full detail, any day of the year. Find a run or a jump, color it by steepness or sun, and tap anything to read about it.</p></div></div><p>Today's map page has 52 links, buttons, lists and sliders showing at Copper, before the names of runs. Here it's 12 on a computer and 9 on a phone.</p></section>
  <section class="band"><h2>What became of every control</h2>${table(["On the map today", "Here", "Why"], [
    ["Mountain", "Kept", "Opens on the mountain you came from."],
    ["Ski plan or Forecast snow", "Became Ski day and Scout", "Spread over the mountain, the forecast snow mostly says there's more higher up. A sentence under our call says that. Which side of a ridge gets more moved it 15% at most and hasn't held up for single storms."],
    ["Whose forecast, which morning", "Gone", "Our number only. The models are on the mountain's page and in Explore."],
    ["Follow our forecast for", "Kept, as the two days", ""],
    ["Pick by hand: kind of day, wind from, how windy, time of year", "Gone", "Four menus for a day that isn't in the forecast. The one I'd bring back if you miss it."],
    ["Show me these runs", "Kept, folded, and remembered", "You set it once."],
    ["Color by wind, sun, steepness, ratings, nothing", "Steepness, sun or nothing in Scout. Automatic in Ski day", "Ratings are already beside every run's name."],
    ["Time of day, hour strip, Play, back to the whole day", "One slider", ""],
    ["Trail map view, From above", "Whole mountain, From above", ""],
    ["Six arrows for zoom, spin and tilt", "Plus and minus on a computer, none on a phone", "Fingers and the mouse do the rest. The arrow keys still work."],
    ["Known jumps, cliffs and chutes", "The list in Scout, with search", ""],
    ["Trees, light on the snow, moving wind", "Automatic", "Trees are always 3D. Clear light for scouting, the day's own light for skiing it. Wind blows only in Ski day."],
    ["Elevation lines", "Gone", "A run's card gives its top, drop and steepest stretch."],
    ["Snow depth", "Two choices in Scout: now, and midwinter", "Not in this copy. The record depth leaves the menu."],
    ["Aerial photo", "Gone", "It's mostly a summer picture, and you scout on snow."],
    ["Show the details", "Gone", "Tap an area and its numbers are on its card."],
    ["Two thousand words under the map", "One page about how the maps work", "Not written in this copy. What bears on a choice stays beside it."],
  ])}</section>
  <section class="band panel"><h2>Paying for detail on the phone</h2><p>You said terrain detail matters more on the phone than effects. The real 3D rock is now live there, and this copy has it at Alta, Snowbird and Jackson. It ran at 38 pictures a second on your iPhone, against 53 before.</p><p>Dropping views doesn't make the map open faster: it's about 12 MB at Alta either way, before the finer ground, and most views load only when picked. What it buys is room on the site, which holds 1 GB.</p>${table(["Coming off, as you agreed", "Frees", "What goes"], [
    ["Close-up aerial photos", "134 MB", "The summer photo, up close"],
    ["Record snow depth, and Alta's thin Christmas 2025", "121 MB", "Seeing cliffs nearly buried in a record year"],
    ["Snowmass", "77 MB", "Its map. Highlands stays, and so does Snowmass's forecast"],
  ])}<p>A short note in the maps' folder says how to bring each one back. On a phone the moving wind should be the first thing to go if it stutters, before any ground or trees.</p></section>
  <section class="band"><h2>Where the new tools go</h2><p>Measure and sun by date were built tonight and you're keeping both. Neither needs a new menu. Ski a run is left out, as you asked.</p>${table(["Tool", "Where it lives"], [
    ["When does this run get sun?", "Already a sentence on the run's card. The chart goes under it."],
    ["Sun by date and time", "Takes the place of the sun slider in Scout. Not in this copy yet."],
    ["Measure a drop", "One quiet button beside From above, on a computer. Not in this copy yet."],
    ["Sharp run lines", "In this copy, and nothing to switch on. They're simply how runs are drawn."],
  ])}</section>
  <section class="band"><h2>What still needs sorting out</h2><p>For Alta on Sunday the days table says good light, and the map says flat until about noon. Both come from the same HRRR run by the same rule, but the table reads it at the resort's own point and the map at a ridge top nearby, where the sun arrives an hour later. Side by side that looks like a mistake. Both should read the same spot before this goes live, and I'd use the resort's own point.</p></section>
  <section class="band panel two"><div><h2>What's real in this copy</h2><p>The 3D ground, the plans, the hours, the run cards and the videos are real, from tonight's forecast. It holds the 3D ground for Alta, Snowbird, Jackson and Copper. The other mountains show their picture and plan. Nothing here is live, and the maps you use today haven't changed.</p></div><div><h2>If you like it</h2><ol><li>The mountain pages and this map go into the new version.</li><li>The hourly build makes each plan's words and picture, so they can't drift from the map.</li><li>The old map page forwards here, so saved links work.</li><li>Measure and sun by date take their places in Scout.</li></ol></div></section>`;
};
