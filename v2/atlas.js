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
    6: ["In shade|#3d528f", "Weak sun|#ec8043", "Full sun|#ffe975"],
    2: ["Under 25°|#e8eef0", "25–30°|#ffe45c", "30–35°|#ff9d2e", "35–40°|#e8302a", "Over 40°|#8e2bd9"],
    0: ["Wind thins it|#e8833f", "Same|#eef2f4", "Wind adds snow|#4f7fe6"],
  };
const clock = (h) => { const m = Math.round(h * 60), H = Math.floor(m / 60) % 24; return m === 720 ? "noon" : `${((H + 11) % 12) + 1}${m % 60 ? `:${String(m % 60).padStart(2, "0")}` : ""} ${H < 12 ? "am" : "pm"}`; };
/* If the 3D map ships on computers first: false here, and a phone's map page is the same plan in words with a still picture of it, and the known jumps and cliffs with their
   videos. Nothing heavy is loaded. Add ?still to the address to see it as it would be. */
const PHONE_MAP = true,
  STILL = () => (!PHONE_MAP || /[?&]still\b/.test(location.search)) && innerWidth < 820 && matchMedia("(pointer: coarse)").matches;
let SKIDAY = null, // {place slug: {days: {date: plan}, base, top, g, stake}}
  KNOWN = null; // the known jumps, cliffs and chutes, from the maps' local.json

const ATLAS = (() => {
  let S = { p: GROUNDS[0], mode: "day", d: null, levels: [], color: 4, sun: null, sunD: "", tool: null, card: null, find: "", h: -1 },
    E = null,
    frame = null,
    live = false,
    plan = null,
    index = [], // every run, lift and area of this map by name, from the map itself
    row = 0, // the line of the search list that Enter opens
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
    weather = (p) => {
      let t = p.forecast.replace(/^[^:]*: /, "").replace(/^[^.]*new snow[^.,]*(?:, with ([^.]*))?\. ?/, (_, w) => (w ? `${cap(w)}. ` : "")).replace(/ ?How hard it blows up top comes from[^.]*\./, ""),
        wind = "";
      /* the map's wind is the steady wind on the ridge tops, the days table's is gusts lower down: said together, or they read as two answers */
      const less = /When the forecast is this windy.*?a fifth less\./.exec(t)?.[0] || "";
      t = t.replace(less, "").replace(/(?:Strong )?wind mostly from the ([\w-]+), about (\d+) mph on top\. ?/i, (_, d, v) => ((wind = `The snow comes in on a wind from the ${d}, about ${v} mph on the ridge tops.`), ""));
      t = t.replace(/Strong wind from the ([\w-]+) while the lifts run, about (\d+) mph\. It can[^.]*\. ?/, (_, d, v) => ((wind = `While the lifts run the wind on the ridge tops is from the ${d} at about ${v} mph${less ? ", though the station at the top of the tram usually measures about a fifth less" : ""}. That can move loose snow and slow or stop lifts.`), ""));
      const x = D.sites[S.p.site]?.days?.find((x) => x.d === p.day);
      return [t.trim(), wind, wind && x?.gust ? `During the day, gusts lower down reach about ${x.gust} mph.` : ""].filter(Boolean).join(" ");
    },
    order1 = (p) => [...(p.first ? [{ name: `First, while the light is flat (${p.first.until})`, tree: 1, areas: [p.first] }] : []), ...p.groups],
    KIND = { jump: "Jump or cliff", line: "Chute", area: "Area" },
    NAMES_ON = () => { try { return localStorage.mapNames !== "0"; } catch { return true; } },
    hourName = (i) => { const h = (16 + i) % 24; return h === 0 ? "midnight" : h === 12 ? "noon" : `${h % 12} ${h < 12 ? "am" : "pm"}`; };

  /* ---- the panel ---- */
  const areaBtn = (a) => STILL() ? `<b>${esc(a.n)}</b>` : `<button class="lk" data-area="${a.i}">${esc(a.n)}</button>`;
  function dayWords() {
    const L = days(),
      p = now();
    if (!L.length) return `<h2>No ski day to plan yet</h2><p>The plan follows the hourly forecast, which reaches a day or two ahead. ${STILL() ? "</p>" : `Until then the ground is here to look over.</p><p><button class="btn" data-mode="scout">Scout ${esc(S.p.name)}</button></p>`}`;
    const chips = L.map((d) => { const x = line(S.p.site).find((x) => x.d === d); return `<button data-d="${d}" aria-pressed="${d === S.d}"><b>${d === D.today ? "Today" : wd(d)} ${num(d)}</b><small>${x?.v >= 0.5 ? `${g(x.src === "ours" ? x.v : Math.round(x.v))}" new` : "No new snow"}</small></button>`; }).join("");
    return `<div class="a-days" role="group" aria-label="Day">${chips}</div>
      ${p ? `<h2>${esc(title(p))}</h2><p>${esc(p.say)}</p>${p.shut?.length ? `<p class="a-shut"><b>Left out, closed on ${p.list === D.today ? "today's" : `${day(p.list).toLocaleDateString("en-US", { weekday: "long" })}'s`} list:</b> ${listed(p.shut.map((a) => ({ i: a.i, n: a.n.split(/, |: /)[0] })).filter((a, i, L) => L.findIndex((b) => b.n === a.n) === i).map((a) => (STILL() ? esc(a.n) : `<button class="lk" data-area="${a.i}">${esc(a.n)}</button>`)))}.</p>` : ""}${hours(p)}
      ${p.first ? `<div class="grp"><h3><i class="t"></i>First, while the light is flat</h3><p>${areaBtn(p.first)}<small>${p.first.mark ? `${esc(cap(p.first.mark))}. ` : ""}Trees to see by, ${esc(p.first.until)}.</small></p></div>` : ""}
      ${p.groups.map(group).join("")}
      ${p.care ? `<p class="small">${esc(p.care)}</p>` : ""}${levels(p)}<p class="small">${esc(weather(p))} From one hourly model.</p><p class="small">The plan knows wind, sun and trees. It hasn't been compared with a day on the hill yet.</p>` : "<p>Working it out.</p>"}`;
  }
  /* What is true of every area in a group is said once, under its name */
  function group(q, i) {
    const L = q.areas.map((a) => a.why.split(/(?<=\.) /)),
      all = L.length > 1 ? L[0].filter((s) => L.every((w) => w.includes(s))) : [],
      they = all.join(" ").replace("The morning sun hits it first.", "The morning sun hits these first.").replace("Gets the least sun, so the powder lasts.", "They get the least sun, so the powder lasts.").replace("It faced the wind while it snowed.", "They faced the wind while it snowed.");
    return `<div class="grp"><h3><i style="background:${esc(q.color)}">${i + 1}</i>${esc(q.name)}</h3>${they ? `<p class="all">${esc(they)}</p>` : ""}${q.areas.map((a, k) => `<p>${areaBtn(a)}<small>${esc([a.mark + ".", ...(a.hope ? ["Closed on the newest list, but may be back."] : a.part ? [`Only ${a.part[0]} of ${a.part[1]} runs open.`] : []), ...L[k].filter((s) => !all.includes(s))].join(" "))}</small></p>`).join("")}</div>`;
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
      ${S.color === 1 ? sunBox() : ""}</div>
      ${phone() ? "" : `<div class="a-tool"><button class="btn" data-measure aria-pressed="${!!S.tool}">${S.tool ? "Stop measuring" : "Measure a drop"}</button>${S.tool ? drop() : ""}</div>`}
      ${norock ? `<p class="small">The real 3D rock is off, because this phone closed the map once. <button class="lk" data-rock>Turn it back on</button></p>` : ""}
      ${hits()}`;
  }
  /* Sun on any date: a day, and a slider through it. The picture is worked out here, so nothing loads */
  const longDay = (d) => day(d).toLocaleDateString("en-US", { month: "long", day: "numeric" }).replace(" ", "\u00a0"),
    sunSay = () => (S.sun == null ? (S.adding ? "Adding up the day's sun" : `Sun added up over ${longDay(S.sunD)}`) : `Sun at ${clock(S.sun)} on ${longDay(S.sunD)}`),
    sunBox = () => `<div class="a-sun a-hours"><label class="a-date"><span>On</span><input type="date" id="a-sund" value="${S.sunD}" min="2026-11-15" max="2027-05-31" required></label><input type="range" min="6" max="20.5" step="0.0833333333" value="${S.sun ?? 12}" id="a-sunat" class="${S.sun == null ? "off" : ""}" aria-label="Time of day" aria-valuetext="${S.sun == null ? "Whole day" : clock(S.sun)}"><div class="ticks" aria-hidden="true">${[8, 10, 12, 14, 16, 18, 20].map((h) => `<span style="left:${((h - 6) / 14.5) * 100}%">${clock(h)}</span>`).join("")}</div><div class="hr"><p id="a-sunsay">${sunSay()}</p><button class="chip" data-whole="sun" aria-pressed="${S.sun == null}">Whole day</button></div><p class="small">On a clear day. Tap a run to see when it gets sun.</p></div>`;
  /* Two clicks on the map: the drop between them, and the snow's shape from the side */
  function drop() {
    const m = S.tool;
    if (!m.side) return `<p>${m.one ? "Now click the landing." : "Click the top of the drop, then the landing. You can turn and zoom in between."}</p>`;
    const xs = m.side.map((q) => q[0]), ys = [...m.side.map((q) => q[1]), m.top, m.foot], x0 = xs[0], x1 = xs.at(-1), y0 = Math.min(...ys), y1 = Math.max(...ys),
      k = Math.min(330 / (x1 - x0), 150 / (y1 - y0 || 1)), X = (v) => ((v - x0) * k + 6).toFixed(1), Y = (v) => ((y1 - v) * k + 8).toFixed(1), W = +X(x1) + 6, H = +Y(y0) + 8;
    return `<p class="big"><b>${ft(m.drop)} ft</b> <span>drop, ${ft(m.out)} ft out</span></p><svg class="a-side1" width="${Math.round(W)}" height="${Math.round(H)}" viewBox="0 0 ${W} ${H}" role="img" aria-label="The snow from the side, same scale up and across"><path d="M${m.side.map((q) => `${X(q[0])} ${Y(q[1])}`).join("L")}L${X(x1)} ${H}L${X(x0)} ${H}Z"/><circle cx="${X(0)}" cy="${Y(m.top)}" r="4.5"/><circle cx="${X(m.out)}" cy="${Y(m.foot)}" r="4.5"/></svg><p>${m.out > 150 ? `It averages ${Math.round(m.angle)}° between the two.` : `The landing is about ${Math.round(m.landing)}° over the next 20 ft.`}</p><p class="small">The snow here is an average February's, so early in the season a real drop can differ by several feet.</p>`;
  }
  /* The sun on one run through a day, in 20-minute bars */
  function runSun(s) {
    const top = 900, H = 40, on = longDay(s.d), half = (h) => clock(Math.round(h * 2) / 2);
    return `<div class="a-runsun"><p>${s.from == null ? `Next to no direct sun on ${on}, so it stays cold.` : `Most of it gets direct sun from about ${half(s.from)} to ${half(s.to)} on ${on}, strongest near ${half(s.best)}, on a clear day.`}</p>${s.from == null ? "" : `<svg viewBox="0 0 264 ${H}" preserveAspectRatio="none" aria-hidden="true">${s.by.map(([h, v]) => (v > 15 ? `<rect x="${((h - 5.5) / 15.5) * 264}" width="4.8" y="${(H - (H * Math.min(top, v)) / top).toFixed(1)}" height="${((H * Math.min(top, v)) / top).toFixed(1)}"/>` : "")).join("")}</svg><div class="ticks" aria-hidden="true">${[8, 10, 12, 14, 16, 18, 20].map((h) => `<span style="left:${((h + 0.17 - 5.5) / 15.5) * 100}%">${clock(h)}</span>`).join("")}</div>`}</div>`;
  }
  /* The jumps, cliffs and chutes known here, to look through */
  function hits() {
    const L = here();
    return L.length ? `<h3>Known jumps, cliffs and chutes</h3><div class="hits">${L.map((l) => `<button data-spot="${known().indexOf(l)}"><b>${esc(spotName(l))}</b><small>${KIND[l.k] || ""}${l.v?.length ? ", video" : ""}</small></button>`).join("")}</div>` : "";
  }

  /* ---- Search, over the map: a run, a lift, a named jump, cliff or chute, or an area. "corbets" finds Corbet's, and one wrong letter is forgiven ---- */
  const plain = (t) => t.normalize("NFD").replace(/[\u0300-\u036f'’.]/g, "").toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").trim(),
    /* is q the start of w, give or take one letter wrong, missing, extra or swapped */
    nearly = (q, w) => {
      let i = 0;
      while (i < q.length && q[i] === w[i]) i++;
      const a = q.slice(i), b = w.slice(i);
      return b.startsWith(a.slice(1)) || b.slice(1).startsWith(a.slice(1)) || b.slice(1).startsWith(a) || (a.length > 1 && a[0] === b[1] && a[1] === b[0] && b.slice(2).startsWith(a.slice(2)));
    };
  /* how well a name answers: -1 it is it, 0 starts with it, 1 a word does, 2 it's inside, 3 nearly; null not at all */
  function fits(q, name) {
    const n = plain(name), one = q.replaceAll(" ", ""), words = n.split(" ");
    if (n === q) return -1;
    if (n.startsWith(q) || n.replaceAll(" ", "").startsWith(one)) return 0;
    if (` ${n}`.includes(` ${q}`)) return 1;
    if (q.split(" ").every((x) => words.some((w) => w.startsWith(x)))) return 1.5;
    if (one.length > 2 && n.replaceAll(" ", "").includes(one)) return 2;
    return one.length > 4 && one[0] !== undefined && (nearly(one, n.replaceAll(" ", "")) || words.some((w) => w[0] === q[0] && nearly(q, w))) ? 3 : null;
  }
  const SIGNS = ["g", "b", "bk", "k", "kk", "x"],
    sign = (l) => (l == null || l < 0 ? "" : `<i class="a-sign" aria-hidden="true">${SIGNS[l] === "x" ? "EX" : [...SIGNS[l]].map((k) => `<i class="${k}"></i>`).join("")}</i>`),
    WHAT = { run: (x) => (x.l == null || x.l < 0 ? "Run" : (["Green", ...Object.values(RATINGS)])[x.l]), lift: (x) => (x.n.toLowerCase().includes(x.t) ? "Lift" : cap(x.t)), area: () => "Area" };
  function found() {
    const q = plain(S.find);
    if (!q) return [];
    const spots = known().map((l, i) => ({ k: "spot", n: spotName(l), i, what: `${KIND[l.k] || "Named spot"}${l.v?.length ? ", video" : ""}`, r: here().includes(l) ? "" : GROUNDS.find((p) => p.key === S.p.key && p !== S.p)?.name || "" }));
    const runs = new Set(index.filter((x) => x.k === "run").map((x) => x.n));
    return [...spots, ...index.filter((x) => x.k !== "area" || !runs.has(x.n))]
      .map((x) => ({ ...x, f: fits(q, x.n) }))
      .filter((x) => x.f != null)
      .sort((a, b) => a.f - b.f || !!a.r - !!b.r || ["spot", "run", "lift", "area"].indexOf(a.k) - ["spot", "run", "lift", "area"].indexOf(b.k) || a.n.length - b.n.length || a.n.localeCompare(b.n))
      .slice(0, phone() ? 6 : 8);
  }
  function list() {
    const L = found(), box = $("#a-list"), t = $("#a-q"), up = !!plain(S.find);
    row = Math.max(0, Math.min(L.length - 1, row));
    box.hidden = !up;
    box.innerHTML = L.length
      ? L.map((x, i) => `<div role="option" id="a-o${i}" aria-selected="${i === row}" data-go="${x.k}" data-at="${esc(x.k === "run" ? x.n : x.i)}"><b>${esc(x.n)}</b><small>${x.k === "run" ? sign(x.l) : ""}${esc(x.what || WHAT[x.k](x))}${x.r ? `, ${esc(x.r)}` : ""}</small></div>`).join("")
      : up ? `<p>${live ? `Nothing at ${esc(S.p.name)} by that name.` : "Search works once the map is up."}</p>` : "";
    t.setAttribute("aria-expanded", up);
    if (L.length && up) t.setAttribute("aria-activedescendant", `a-o${row}`);
    else t.removeAttribute("aria-activedescendant");
    $("#a-count").textContent = up && live ? `${L.length || "No"} match${L.length === 1 ? "" : "es"}` : "";
  }
  const closeFind = () => { S.find = ""; row = 0; $("#a-q").value = ""; list(); E.classList.remove("finding"); };
  function go(o) {
    const { go: k, at } = o.dataset;
    closeFind();
    $("#a-q").blur();
    if (S.tool) (S.tool = null), order({ measure: 0 });
    if (k === "spot") { S.card = { spot: +at }; E.dataset.sheet = 1; paint(); top(); }
    order({ [k]: k === "run" ? at : +at });
  }
  function keys(e) {
    const t = e.target.id === "a-q";
    if (e.key === "/" && !/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) && !e.ctrlKey && !e.metaKey) { e.preventDefault(); return seek(); }
    if (!t) return;
    const n = $("#a-list").querySelectorAll("[data-go]");
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      if (!n.length) return;
      e.preventDefault();
      row = (row + (e.key === "ArrowDown" ? 1 : -1) + n.length) % n.length;
      list();
    } else if (e.key === "Enter") { e.preventDefault(); if (n[row]) go(n[row]); }
    else if (e.key === "Escape") { closeFind(); t && e.target.blur(); }
  }
  const seek = () => { E.classList.add("finding"); $("#a-q").focus(); };
  /* What of the map is under this page's own boxes, so no name is written there */
  const keep = () => {
    const b = E?.isConnected && live && $(".a-map").getBoundingClientRect();
    if (!b) return;
    order({ keep: [...E.querySelectorAll(".a-key, .a-see, .a-search, .a-bar, .a-side")].map((x) => x.getBoundingClientRect()).filter((r) => r.width && r.right > b.left && r.left < b.right && r.bottom > b.top && r.top < b.bottom).map((r) => [r.left - b.left - 4, r.top - b.top - 4, r.right - b.left + 4, r.bottom - b.top + 4].map(Math.round)) });
  };
  /* What was tapped, in the panel's place, with a way back */
  const STATE = { g: "Groomed", p: "Partly groomed", o: "Open, not groomed", h: "Partly open", c: "Closed" },
    ft = (x) => Math.round(x).toLocaleString("en-US");
  function card() {
    const { run: r, area: a, spot: i, lift: c } = S.card,
      back = `<button class="a-back2" data-close>‹ ${S.mode === "day" ? "The day's plan" : STILL() ? "Jumps and cliffs" : `Scout ${esc(S.p.name)}`}</button>`;
    if (r)
      return `${back}<h2>${esc(r.n)}</h2><p class="tagline">${esc(r.mark)}${r.st ? `. ${STATE[r.st] || ""} ${esc(r.when)}${r.back ? `, may be back: ${esc(r.back)}` : ""}` : ""}</p><dl><div><dt>Drop</dt><dd>${ft(r.top - r.foot)} ft</dd></div>${r.len ? `<div><dt>Length</dt><dd>${r.len > 2600 ? `${(r.len / 5280).toFixed(1)} miles` : `${ft(Math.round(r.len / 50) * 50)} ft`}</dd></div>` : ""}${r.steep ? `<div><dt>Steepest 100 ft</dt><dd>${r.steep}°</dd></div>` : ""}<div><dt>Top</dt><dd>${ft(r.top)} ft</dd></div></dl>${r.sun ? runSun(r.sun) : ""}${r.cliff ? `<p>Where its line is striped, the ground falls 20 ft or more at once, up to about ${Math.max(20, Math.round(r.cliff / 5) * 5)} ft.</p>` : ""}${r.osm ? '<p class="small">Rating from OpenStreetMap, not the resort.</p>' : ""}`;
    if (c)
      return `${back}<h2>${esc(c.n)}</h2><p class="tagline">${/lift$/i.test(c.kind) || c.n.toLowerCase().includes(c.kind) ? esc(cap(c.kind)) : `Lift, ${esc(c.kind)}`}</p><dl><div><dt>Climbs</dt><dd>${ft(c.top - c.foot)} ft</dd></div><div><dt>Length</dt><dd>${c.len > 2600 ? `${(c.len / 5280).toFixed(1)} miles` : `${ft(Math.round(c.len / 50) * 50)} ft`}</dd></div><div><dt>Top</dt><dd>${ft(c.top)} ft</dd></div><div><dt>Bottom</dt><dd>${ft(c.foot)} ft</dd></div></dl>`;
    if (a) {
      const w = S.mode === "day" && now()?.groups.flatMap((q) => q.areas).find((x) => x.i === a.i);
      return `${back}<h2>${esc(a.n)}</h2><p class="tagline">${esc(w?.mark || a.mark)}</p>${w ? `<p>${esc(w.why)}</p>` : ""}<dl><div><dt>From</dt><dd>${ft(a.hi)} ft</dd></div><div><dt>Down to</dt><dd>${ft(a.lo)} ft</dd></div><div><dt>Mostly</dt><dd>${a.mean}°</dd></div><div><dt>Steepest</dt><dd>${a.steep}°+</dd></div></dl>${a.sun && !/\bsun from\b/i.test(w?.why) ? `<p>Direct sun from ${esc(a.sun)}, on a clear day.</p>` : ""}<h3>Runs here</h3><div class="hits">${a.runs.map((x) => `<button data-run="${esc(x.n)}"><b>${esc(x.n)}</b><small>${x.back ? "Closed, may be back" : STATE[x.st] || "Not on the resort's list"}</small></button>`).join("")}</div>`;
    }
    const l = known()[i],
      v = l.v?.[0],
      at = v ? Math.max(0, Math.floor(v.s ?? (v.h || 0) - 4)) : 0;
    return `${back}<h2>${esc(spotName(l))}</h2><p class="tagline">${KIND[l.k] || ""}</p>${v ? `<p><a class="btn" href="${esc(v.u)}${/youtu/.test(v.u) ? `&t=${at}s` : ""}" target="_blank" rel="noopener">Watch from ${Math.floor(at / 60)}:${String(at % 60).padStart(2, "0")}</a></p>${v.w ? `<p class="small">${esc(cap(v.w))}.${l.k === "jump" ? " Starts just before takeoff." : ""}</p>` : ""}` : ""}<p>${esc(cap(l.t))}.</p>`;
  }
  const key = () => {
    const k = S.mode === "scout" ? (S.color === 1 && S.sun != null ? 6 : S.color) : S.h >= 0 ? 0 : now()?.shade;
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
    keep();
  }
  const send = (more) => order({ m: S.p.map, view: S.mode === "day" ? "plan" : "scout", ...(S.mode === "day" ? { day: S.d, levels: S.levels, hour: S.h } : { color: S.color, sun: { d: S.sunD, t: S.sun } }), ...more });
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
      if (!NAMES_ON()) order({ names: 0 });
      return paint();
    }
    if ("sunning" in q) { S.adding = !!q.sunning; const p = $("#a-sunsay"); if (p) p.textContent = sunSay(); return; }
    if (q.measure) { if (S.tool) { S.tool = q.measure; if (S.mode === "scout" && !S.card) paint(); } return; }
    if (q.find) { index = q.find; if (S.find) list(); return; }
    if (q.seek) return seek();
    if (q.plan) { plan = q.plan; if (S.card) return; return paint(); }
    if (q.hour) {
      S.said = q.hour.say;
      const p = $("#a-say");
      if (p && S.h >= 0) p.textContent = q.hour.say;
      return;
    }
    if (q.run || q.area || q.lift || q.spot != null) {
      if (q.run && S.card?.run?.n === q.run.n) return (S.card.run = q.run), paint(); // the same run, with more known about it
      S.card = q.run ? { run: q.run } : q.area ? { area: q.area } : q.lift ? { lift: q.lift } : { spot: q.spot };
      paint();
      E.dataset.sheet = 1; // the map stays in view beside what was picked
      top();
    }
  });
  function click(e) {
    const o = e.target.closest("[data-go]");
    if (o) return go(o);
    const b = e.target.closest("button");
    if (!b) return;
    const x = b.dataset;
    if ("seek" in x) return seek();
    if ("names" in x) {
      const on = b.getAttribute("aria-pressed") !== "true";
      b.setAttribute("aria-pressed", on);
      try { localStorage.mapNames = +on; } catch {}
      return order({ names: +on });
    }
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
      Object.assign(S, { mode: x.mode, card: null, h: -1, tool: null });
      history.replaceState(history.state, "", `#map-${S.p.slug}${S.mode === "scout" ? "-scout" : ""}`);
      E.dataset.sheet = rest();
      paint();
      top();
      return send({ none: 1, measure: 0 });
    }
    if (x.d) { Object.assign(S, { d: x.d, h: -1 }); paint(); return send(); }
    if (x.level) {
      const l = +x.level;
      S.levels = S.levels.includes(l) ? S.levels.filter((k) => k !== l) : [...S.levels, l].sort();
      try { localStorage.runsISki = JSON.stringify(S.levels); } catch {}
      return send();
    }
    if (x.color) { S.color = +x.color; if (S.color === 1 && phone()) E.dataset.sheet = 1; paint(); return order({ color: S.color, sun: { d: S.sunD, t: S.sun } }); }
    if ("measure" in x) { S.tool = S.tool ? null : {}; paint(); return order({ measure: +!!S.tool }); }
    if (x.whole) {
      if (x.whole === "h") S.h = -1;
      else S.sun = null;
      paint();
      return order(x.whole === "h" ? { hour: -1 } : { sun: { d: S.sunD, t: null } });
    }
    if ("close" in x) { S.card = null; E.dataset.sheet = rest(); paint(); return order({ none: 1 }); }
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
    if (t.id === "a-sunat") {
      S.sun = +t.value;
      t.className = "";
      t.setAttribute("aria-valuetext", clock(S.sun));
      E.querySelector('[data-whole="sun"]').setAttribute("aria-pressed", "false");
      $("#a-sunsay").textContent = sunSay();
      $(".a-key").innerHTML = live ? key() : "";
      return order({ sun: { d: S.sunD, t: S.sun } });
    }
    if (t.id === "a-sund") {
      if (!t.value || t.value < t.min || t.value > t.max) return;
      S.sunD = t.value;
      $("#a-sunsay").textContent = sunSay();
      return order({ sun: { d: S.sunD, t: S.sun } });
    }
    if (t.id === "a-q") { S.find = t.value; row = 0; list(); }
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
  addEventListener("keydown", (e) => E?.isConnected && !STILL() && keys(e));
  function start() {
    E = $("#atlas");
    E.addEventListener("click", click);
    E.addEventListener("input", input);
    E.addEventListener("click", press);
    E.addEventListener("pointerdown", drag);
    E.addEventListener("pointerdown", (e) => e.target.closest("[data-go]") && e.preventDefault()); // or the box loses its place, and the list closes, before the tap counts
    E.addEventListener("focusout", (e) => e.target.id === "a-q" && setTimeout(() => E?.isConnected && document.activeElement?.id !== "a-q" && closeFind(), 150));
    const ro = new ResizeObserver(keep); // the window, the phone's sheet, the legend
    [".a-map", ".a-side", ".a-key", ".a-search"].forEach((q) => ro.observe($(q)));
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
    index = [];
    norock = false;
    clearTimeout(late);
    let levels = [];
    try { levels = JSON.parse(localStorage.runsISki || "[]"); } catch {}
    if (!Array.isArray(levels)) levels = [];
    S = { p, mode: mode === "scout" ? "scout" : "day", d: null, levels, color: 4, sun: null, sunD: S.sunD || "", tool: null, card: null, find: "", h: -1 };
    S.d = days().find((d) => d === mode) || days()[0] || null;
    S.sunD ||= S.d || D.today;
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
      <div class="a-map"><img class="poster" alt="" src="assets/day-${p.slug}.webp"><p class="wait">Loading the 3D map, about ${phone() ? 12 : 13} MB.</p><div class="a-search"><button data-seek aria-label="Find a run, lift or cliff"></button><input type="search" id="a-q" role="combobox" aria-label="Find a run, lift or cliff" aria-expanded="false" aria-controls="a-list" aria-autocomplete="list" autocomplete="off" autocorrect="off" spellcheck="false" enterkeyhint="go" placeholder="Find a run, lift or cliff"><div id="a-list" role="listbox" aria-label="Matches" hidden></div><span id="a-count" role="status"></span></div><div class="a-key"></div><div class="a-see"><button data-names aria-pressed="${NAMES_ON()}">Names</button><button data-see="home">Whole mountain</button><button data-see="above">From above</button><button class="z" data-see="zoom" data-by="+" aria-label="Zoom in">+</button><button class="z" data-see="zoom" data-by="-" aria-label="Zoom out">−</button></div></div>
      <aside class="a-side"><button class="grab" aria-label="Make this panel taller or shorter"></button><div class="a-txt"></div></aside></section>`;
  }

  /* ---- what other pages show: words and a picture, no map loaded ---- */
  const places = (site) => GROUNDS.filter((p) => p.site === site),
    first = (p) => Object.entries(SKIDAY?.[p.slug]?.days || {}).filter(([d]) => d >= D.today).sort()[0];
  function teaser(site) {
    const P = places(site).map((p) => [p, first(p)]).filter(([, x]) => x);
    if (!P.length) return `<section class="band panel"><h2>Where to ski</h2><p>The plan for a day on the hill follows the hourly forecast, so it comes a day or two ahead.</p></section>`;
    return `<section class="band panel a-tease"><h2>Where to ski ${wd(P[0][1][0]) ? day(P[0][1][0]).toLocaleDateString("en-US", { weekday: "long" }) : ""}</h2><div class="${P.length > 1 ? "two" : "one"}">${P.map(([p, [, x]]) => `<div class="t1"><a href="#map-${p.slug}" class="pic"><img src="assets/day-${p.slug}.webp" alt="${esc(p.name)} from the air, with the areas numbered in the order to ski them" width="1200" height="640" loading="lazy"></a><div>${P.length > 1 ? `<h3>${esc(p.name)}</h3>` : ""}<p>${esc(x.say)}</p><ol>${order1(x).filter((q) => !q.no).slice(0, x.first ? 4 : 3).map((q) => `<li><i${q.tree ? ' class="t"' : ` style="background:${esc(q.color)}"`}></i><b>${esc(listed((q.areas.some((a) => !a.hope) ? q.areas.filter((a) => !a.hope) : q.areas).slice(0, 2).map((a) => a.n)))}</b> <span>${esc(q.name)}${q.areas.every((a) => a.hope) ? ", if the resort opens it" : ""}</span></li>`).join("")}</ol><a class="btn" href="#map-${p.slug}">${STILL() ? "See the whole plan" : "Go through the day on the map"}</a></div></div>`).join("")}</div></section>`;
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
