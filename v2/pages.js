/* Storm Chaser v2 (experimental): the pages. One path from broad to specific: the West, then a storm, then a mountain, then the models.
   What changes a decision is open on the page. The charts, tables and maps are the live app's own (charts.js). */
"use strict";
/* slug: the page's address. pic: the drawn mountain. x: which part of the picture a narrow screen keeps. In the order of the tables: trips first, then the drive from Denver. */
const MTN = {
  CLN: { slug: "alta", pic: "altabird", x: 62, region: "utah" },
  JHRV: { slug: "jackson", pic: "jackson", x: 58, region: "wyoming" },
  STORM: { slug: "steamboat", pic: "steamboat", x: 50, region: "colorado" },
  CABTP: { slug: "winter-park", pic: "winterpark", x: 58, region: "colorado" },
  CO070: { slug: "copper", pic: "copper", x: 60, region: "colorado" },
  SCEC2: { slug: "a-basin", pic: "abasin", x: 38, region: "colorado" },
  SMASS: { slug: "snowmass", pic: "snowmass", x: 66, region: "colorado" },
};
const SITES = Object.keys(MTN),
  mean = (v) => v.reduce((a, b) => a + b, 0) / v.length,
  days2 = (a, b) => (a === b ? md(a) : `${md(a)}–${day(a).getMonth() === day(b).getMonth() ? num(b) : md(b)}`),
  weekend = (d) => [0, 6].includes(day(d).getDay()),
  FELLSTEP = [1, 3, 6, 10, 15, 20], // the member table's colors, s1 to s6: a color means the same amount of snow on every page
  stepOfSnow = (v) => `s${FELLSTEP.filter((x) => x <= v).length}`;
let STORY = { storms: [] },
  STORMS = [],
  SEASON = null,
  ALTA = null, // Alta's past storms, from alta.json
  PLUME = null; // the three ensembles, once radar.json is in (farOut)

/* ---- the storms: every one of our numbers whose mornings overlap, at any mountain; their words come from story.json ---- */
function findStorms() {
  const out = [];
  for (const k of SITES.flatMap((c) => D.sites[c].calls.map((x) => ({ site: c, call: x, first: x.first, last: x.last }))).sort((a, b) => (a.first < b.first ? -1 : 1))) {
    const s = out.at(-1);
    if (s && k.first <= s.last) {
      s.calls.push(k);
      if (k.last > s.last) s.last = k.last;
    } else out.push({ first: k.first, last: k.last, calls: [k] });
  }
  for (const s of out) {
    s.calls.sort((a, b) => b.call.ml - a.call.ml);
    s.id = `storm-${s.first.slice(5)}`;
    s.w = OLD ? {} : STORY.storms.find((x) => x.first <= s.last && x.last >= s.first) || {}; // an earlier update's page doesn't get today's words
    s.name = s.w.name || `${wd(s.first)} storm`;
    s.short = s.w.short || wd(s.first);
    s.from = plus(s.first, -1); // it starts falling the day before its first report
  }
  STORMS = out;
}
/* The first morning still to come: today's before noon, else tomorrow's. */
const firstMorning = () => (mtHour(D.made) < 12 ? D.today : plus(D.today, 1));

/* The next 15 mornings at one mountain. v: new snow on that morning's 5 am report. ours: our own number, split over its mornings and rounded so that
   they add up to it. Else NBM, else (Alta and Jackson only) the average of the three big ensembles, else nothing but the chance of snow. */
function line(c) {
  const s = D.sites[c],
    ours = {};
  for (const k of s.calls) {
    const mine = {};
    for (let d = k.first; d <= k.last; d = plus(d, 1)) mine[d] = { in: 0, k };
    for (const x of k.split || []) {
      const o = mine[plus(mtDay(x.at), 1)];
      if (o) o.in += x.in;
    }
    const v = Object.values(mine),
      unit = k.ml % 1 ? 0.5 : 1;
    let left = Math.round((k.ml - v.reduce((t, o) => t + (o.v = Math.floor(o.in / unit) * unit), 0)) / unit);
    for (const o of [...v].sort((a, b) => b.in - b.v - (a.in - a.v))) if (left-- > 0) o.v += unit;
    for (const [d, o] of Object.entries(mine)) ours[d] ??= o;
  }
  const start = firstMorning(),
    t = PLUME?.runs[0];
  return Array.from({ length: 15 }, (_, i) => {
    const d = plus(start, i),
      nbm = s.mornings.find((m) => m.d === d)?.nbm,
      odds = Object.values(s.wet || {})
        .map((v) => v[plus(d, -1)])
        .filter((v) => v != null),
      wet = odds.length > 1 ? mean(odds) : null,
      ens = PLUME?.PLACE[c] && PLUME.over(t, d, d) ? mean(PLUME.names.map((n) => PLUME.mid(n, t, c))) : null;
    return ours[d] ? { d, v: ours[d].v, src: "ours", call: ours[d].k, wet } : { d, v: nbm ?? ens, src: nbm != null ? "nbm" : ens != null ? "ens" : null, wet };
  });
}
/* One morning of that line: the number every other place on the page shows for it. */
const coming = (c, d) => line(c).find((x) => x.d === d && x.v != null);
/* One number for one model at one place. Alta and Jackson have the 15-day ensembles, member by member, with their water set to what falls there; their
   averages take the place of the ones read off Utah's chart, which counts snow another way, so every table and chart says what the violins say. */
function oneNumber() {
  if (!PLUME) return;
  const t = PLUME.runs[0],
    names = { ecmwf: "European", ai: "European AI", gefs: "American" };
  for (const c of Object.keys(PLUME.PLACE)) {
    const s = D.sites[c],
      by = Object.fromEntries(s.mornings.map((m) => [m.d, m]));
    for (let i = 0, d = mtDay(Date.parse(t)); i < 17; i++, d = plus(d, 1)) {
      const whole = Date.parse(`${plus(d, -1)}T12:00Z`) >= Date.parse(t) && PLUME.over(t, d, d);
      if (!whole && !by[d]) continue;
      const m = (by[d] ??= { d });
      for (const [k, n] of Object.entries(names)) m[k] = whole ? PLUME.mid(n, t, c) : null;
      m.one = m.about = false;
    }
    s.mornings = Object.values(by).sort((a, b) => (a.d < b.d ? -1 : 1));
  }
}
/* A call that is partly on the ground: the mornings reported so far count as reported, and only what is left of our total is still to fall. */
function restOfCalls() {
  for (const s of SITES.map((c) => D.sites[c]))
    for (const k of s.calls) {
      const got = Object.fromEntries(s.fell.days.filter((x) => x.in != null && x.d >= k.first && x.d <= k.last).map((x) => [x.d, x.in])),
        on = (x) => plus(mtDay(x.at), 1),
        ahead = (k.split || []).filter((x) => got[on(x)] == null),
        all = ahead.reduce((t, x) => t + x.share, 0);
      if (!Object.keys(got).length || !ahead.length || !all) continue;
      const left = Math.max(0, k.ml - Object.values(got).reduce((a, b) => a + b, 0));
      for (const x of k.split) if (got[on(x)] != null) x.in = 0;
      for (const [d, v] of Object.entries(got)) (k.split.findLast((x) => on(x) === d) || {}).in = v;
      let halves = Math.round(left * 2) - ahead.reduce((t, x) => t + (x.in = Math.floor((left * 2 * x.share) / all) / 2) * 2, 0);
      for (const x of [...ahead].sort((p, q) => (left * q.share) / all - q.in - ((left * p.share) / all - p.in))) if (halves-- > 0) x.in += 0.5;
    }
}
/* Every mountain down, every morning across. On a phone the name stands over its own row, so that all 15 fit without scrolling. */
function matrix() {
  const start = firstMorning(),
    dates = Array.from({ length: 15 }, (_, i) => plus(start, i)),
    at = (d) => dates.indexOf(d);
  const braces = STORMS.map((s) => [s, Math.max(0, at(s.first)), at(s.last)])
    .filter(([s, , b]) => b >= 0 || s.last > dates.at(-1))
    .map(([s, a, b]) => `<a class="brace" href="#${s.id}" style="--a:${a};--b:${b < 0 ? 14 : b}"><span>${esc(s.short)}</span></a>`)
    .join("");
  const cell = (c) => (x) => {
    const why =
      x.src === "ours"
        ? `Our number: ${g(x.call.ml)}" over ${esc(x.call.dates)}`
        : x.src === "nbm"
          ? "NBM. We have no number of our own for this morning"
          : x.src === "ens"
            ? "Average of the three big ensembles, too far out for NBM"
            : "Too far out for an amount here",
      tip = `<b>${esc(D.sites[c].name)}, ${wd(x.d)} ${md(x.d)} report</b>${x.v == null ? "" : `${x.v < 0.5 ? "Little or none" : `About ${g(Math.round(x.v * 2) / 2)}"`}<br>`}${why}${x.wet == null ? "" : `<br>${Math.round(x.wet)}% of model runs have snow or rain the day before`}`,
      n = x.v == null ? 0 : x.src === "ours" ? x.v : Math.round(x.v);
    return `<span class="mc ${x.src === "ours" ? "ours" : "theirs"} ${n ? stepOfSnow(n) : "s0"}" data-tip="${esc(tip)}">${n ? g(n) : x.v == null && x.wet >= 15 ? `<i style="--r:${Math.round(4 + x.wet / 10)}px"></i>` : ""}</span>`;
  };
  const rows = SITES.map((c) => {
    const k = D.sites[c].calls.filter((x) => x.last >= start);
    return `<a class="mr" href="#${MTN[c].slug}"><b>${c === "CLN" ? "Alta/Snowbird" : esc(D.sites[c].name)}</b><small>${k.length ? `Ours: ${g(k.reduce((t, x) => t + x.ml, 0))}" by ${md(k.at(-1).last)}` : "No number of ours yet"}</small></a>${line(c).map(cell(c)).join("")}`;
  }).join("");
  return `<div class="matrix"><span class="mr none"></span>${braces}<span class="mr none dates"></span>${dates.map((d) => `<span class="md${weekend(d) ? " we" : ""}">${wd(d)[0]}<s>${wd(d).slice(1)}</s><b>${num(d)}</b></span>`).join("")}${rows}</div>
  <p class="mkey"><span><i class="mc ours s3">8</i>Our number</span><span><i class="mc theirs s3">8</i>Models only</span><span><i class="mc theirs s0"><i style="--r:9px"></i></i>Only a chance this far out; a bigger dot is likelier</span></p>`;
}

/* ---- Ahead ---- */
const say1 = (s) => sentence(s)[0];
const topAll = () => topOf(Math.max(...STORMS.flatMap((s) => s.calls.map((k) => k.call.hi)), 4));
function home() {
  const O = D.overview,
    S = OLD ? [] : STORY.decisions || [],
    top = topAll();
  const dec = S.length
    ? `<div class="todo">${S.map(
        (x) =>
          `<a href="#${x.jump || MTN[x.site]?.slug}"${x.jump ? ` data-jump="${x.jump}"` : ""}><span>${x.call ? `<span class="sign ${x.call}">${x.call}</span>` : `<span class="sign none">${esc(x.sign || "Decide")}</span>`}</span><span><small>${esc(x.when)}</small>${x.title ? `<b>${esc(x.title)}</b>` : ""}<span>${esc(x.say)}</span></span></a>`,
      ).join("")}</div>`
    : `<div class="calls">${Object.keys(D.regions)
        .flatMap((r) => (calls(r).length ? calls(r) : [undefined]).map((c) => [r, c, callText(r, c)]))
        .map(([r, c, [a, b]]) => `<div>${sign(c)}<span><b>${esc(D.regions[r].name)}: ${esc(a)}</b><small>${esc(b)}</small></span></div>`)
        .join("")}</div>`;
  const long = (O.long || "").split(/\n\s*\n/),
    storms = STORMS.map((s) => {
      const open = (s.w.open || []).map((c) => D.sites[c].name),
        most = s.calls.filter((k) => k.call.ml >= 3),
        big = most.length ? most : s.calls.slice(0, 1),
        rest = s.calls.filter((k) => !big.includes(k));
      return `<article class="st" id="at-${s.id}"><div class="words"><h3><a href="#${s.id}">${esc(s.name)}</a></h3><p class="when">Falls ${wd(s.from)} to ${wd(plus(s.last, -1))} night. On the ${days2(s.first, s.last)} reports.</p>
      ${s.w.say ? `<p>${esc(s.w.say)}</p>` : ""}${s.w.sure ? `<p><b>How sure?</b> ${inline(s.w.sure.split("\n")[0].split(/(?<=\.) /).slice(0, 2).join(" "))}</p>` : ""}${kinds(s)}
      <a class="btn" href="#${s.id}">Models, map and skiing</a></div>
      <div class="rows">${big.map((k) => row(k.site, k.call, top, [], true)).join("")}${rest.length ? `<p class="small open"><b>Less than 3":</b> ${rest.map((k) => `${esc(D.sites[k.site].name)} ${g(k.call.ml)}"`).join(", ")}.</p>` : ""}${open.length ? `<p class="small open"><b>No number yet:</b> ${esc(open.join(", "))}.</p>` : ""}</div></article>`;
    }).join("");
  return `<section class="band hero2 top"><h1>${inline((O.headline || opening(O.overall)).replace(/\.\s+(?=[A-Z])/, ".\n")).replace("\n", " ")}</h1><div class="a">${oldWords()}${newerRuns(SITES)}${dec}${changed()}</div>
    <div class="b">${flowMap("flow-s", ["track", "shape"])}</div><div class="c lead">${markdown(O.overall)}<p class="small">${cap(written())}. The maps and tables are newer.</p></div></section>
  <section class="band panel" id="days15"><h2>The next 15 mornings</h2>${OLD || !STORY.picture ? "" : `<p class="lead">${esc(STORY.picture)}</p>`}<p class="sub">Inches of new snow on each morning's 5 am report, so Saturday's column is what falls from Friday morning on. Tap a storm or a mountain to go further in.</p>${matrix()}</section>
  ${OLD || !STORY.choice ? "" : choice()}
  <section class="band"><h2>Storm by storm</h2><p class="sub">Our numbers for each storm, all on one scale. <span class="k m"></span> Most likely <span class="k b"></span> Likely <span class="k w"></span> Possible</p>${storms || "<p>No storm with a number of ours right now.</p>"}</section>
  ${
    long.length > 1
      ? `<section class="band panel"><h2>Why, and what comes after</h2><div class="cols">${markdown(long.filter((x) => !(STORY.picture && !OLD && /^\*\*How sure/.test(x))).join("\n\n"))}</div><p class="row"><a class="btn" href="#x-maps">See it on the maps</a><a class="btn" href="#x-snow">15 days of snow, member by member</a></p></section>`
      : ""
  }`;
}
/* One line a place on how a storm's snow and wind look, so that a smaller, better one isn't passed over for its size. */
function kinds(s) {
  const first = s.first < firstMorning() ? firstMorning() : s.first,
    L = s.calls.filter((k) => ["CLN", "JHRV"].includes(k.site)).map((k) => [k.site, quality(k.site, first, s.last)]);
  return L.length ? `<p class="sorts">${L.map(([c, q]) => `<span><b>${esc(D.sites[c].name)}</b>${q.slr ? `<i class="q ${q.word}">${q.slr}:1 ${q.word}</i>` : ""}${q.wind == null ? "" : `<i class="q w${q.wind >= 35 ? " strong" : ""}">up to ${q.wind} mph</i>`}</span>`).join("")}</p>` : "";
}
/* What kind of snow and wind, a day at a time. slr: inches of snow to one of water in that morning's snow, all three ensembles together (Alta and
   Jackson only), the same sum and words as the 15-day chart. wind: mph near 10,000 ft by day, the European ensemble's middle; over
   several days, the windiest. */
function quality(c, first, last = first) {
  const s = D.sites[c],
    t = PLUME?.runs[0],
    ok = PLUME?.PLACE[c] && PLUME.over(t, first, last),
    fell = ok ? mean(PLUME.names.map((n) => PLUME.mid(n, t, c))) : 0,
    water = ok ? PLUME.wet(t, c) : 0,
    slr = fell >= 0.5 && water > 0 ? Math.round(fell / water) : 0,
    noons = {}; // a day's 11 AM step: a ski day is about 9 to 1
  for (const f of s.flow || []) if (mtDay(f.t) >= first && mtDay(f.t) <= last && mtHour(f.t) >= 9 && mtHour(f.t) <= 13) (noons[mtDay(f.t)] ??= []).push(f.kt[1]);
  const v = Object.values(noons).map(mean),
    wind = v.length ? Math.round((Math.max(...v) * 1.151) / 5) * 5 : null;
  return { slr, word: !slr ? "" : slr <= 11 ? "dense" : slr >= 15 ? "light" : "medium", wind };
}
/* A place's days, one a column: new snow, what kind, wind. One day more than the storm or the trip, since the good one is often the day after. */
function tripGrid(c, first, last) {
  const L = line(c).filter((x) => x.d >= first && x.d <= plus(last, 1)),
    Q = L.map((x) => quality(c, x.d));
  return `<div class="trip" style="--n:${L.length}"><span class="l"></span>${L.map((x) => `<span class="dd">${wd(x.d)}<b>${num(x.d)}</b></span>`).join("")}
  <span class="l">New snow by 5 am</span>${L.map((x) => `<span class="mc ${x.src === "ours" ? "ours" : "theirs"} ${stepOfSnow(Math.round(x.v || 0))}">${x.v >= 0.5 ? `${g(x.src === "ours" ? x.v : Math.round(x.v))}"` : "–"}</span>`).join("")}
  ${Q.some((q) => q.slr) ? `<span class="l">What kind</span>${Q.map((q) => `<span class="q ${q.word}">${q.slr ? `<b>${q.slr}:1</b>${q.word}` : "–"}</span>`).join("")}` : ""}
  <span class="l">Wind that day</span>${Q.map((q) => `<span class="q w${q.wind >= 35 ? " strong" : ""}">${q.wind == null ? "–" : `<b>${q.wind}</b>mph`}</span>`).join("")}</div>`;
}
const GRIDKEY = `Filled boxes are our number; outlined boxes are models only. "What kind" is inches of snow to one of water: 11 or less is dense, 15 or more is light, and Alta's usual is 13. Wind is around 11 AM near 10,000 ft; gusts on the ridges run higher.`;
/* The one decision that is open: each place's days, what kind of snow and wind they bring, and the case both ways. The words come from the
   update's own trip row (for, against, shoes) once it has them. */
function choice() {
  const C = STORY.choice,
    t = PLUME?.runs[0],
    from = firstMorning(),
    side = (c) => {
      const k = D.sites[c].calls.filter((x) => x.first >= C.first && x.last <= C.last),
        until = k.at(-1)?.last,
        sum = k.reduce((s, x) => s + x.ml, 0),
        one = (x) => `<li>${inline(x)}</li>`,
        grid = tripGrid(c, C.first, C.last),
        reach = PLUME?.over(t, C.first, C.last); // after the grid, which counts single mornings
      return `<div class="side"><h3><a href="#${MTN[c].slug}">${c === "CLN" ? "Alta/Snowbird" : esc(D.sites[c].full || D.sites[c].name)}</a></h3>
      <p class="big"><b>${g(sum)}"</b> <span>our number, ${until === C.last ? "all four mornings" : `through ${md(until)}. None yet after that`}</span></p>
      ${grid}
      <div class="cases"><div><h4>The case for</h4><ul>${C.for[c].map(one).join("")}</ul></div><div class="con"><h4>The case against</h4><ul>${C.against[c].map(one).join("")}</ul></div></div>
      ${reach ? `<p class="small">The models for the same four mornings: ${PLUME.names.map((n) => `${n} ${Math.round(PLUME.mid(n, t, c))}"`).join(", ")}.</p>` : ""}</div>`;
    };
  return `<section class="band" id="choice"><h2>${esc(C.title)}</h2><p class="lead">${esc(C.lead)}</p><div class="pick2">${C.sites.map(side).join("")}</div>
  <p class="small">The last day is the one after the trip, in case the good one is then. ${GRIDKEY}</p>
  <div class="tipline">${markdown(C.tip)}</div>${seasons(C)}</section>`;
}
/* Is this the one? Every storm this size at Alta in the winters we have, by date and by how light its snow was (alta.json, make/alta_storms.py). */
function seasons(C) {
  const k = D.sites.CLN.calls.filter((x) => x.first >= C.first && x.last <= C.last).reduce((s, x) => s + x.ml, 0);
  if (!ALTA || !C.sites.includes("CLN") || !k) return "";
  const W = Object.entries(ALTA).map(([y, v]) => ({ y, total: v.at(-1).total, s: v.slice(0, -1).filter((x) => x.in >= k) })),
    dec = (d) => (day(d) - new Date(day(d).getFullYear() - (day(d).getMonth() < 6 ? 1 : 0), 11, 1)) / 864e5,
    x = (d) => (dec(d) / 151) * 100,
    n = W.map((w) => w.s.length),
    later = W.map((w) => w.s.filter((z) => dec(z.from) > dec(C.last) && z.ratio >= 12).length),
    size = (v) => Math.round(9 + (v - k) * 0.38),
    q = quality("CLN", C.first, C.last),
    months = ["Dec", "Jan", "Feb", "Mar", "Apr"].map((m, i) => `<span style="left:${[0, 31, 62, 90, 121][i] / 1.51}%">${m}</span>`).join("");
  return `<div class="winters"><h3>Is this the one to spend a trip on?</h3><p>Every storm at Alta that brought ${g(k)}" or more in four days, winter by winter. That is ${Math.min(...n)} to ${Math.max(...n)} a winter, about ${Math.round(mean(n))} on average. Every winter, the poor ones too, had at least <b>${Math.min(...later)} more with lighter snow</b> after ${md(C.last)}.</p>
  <div class="wt"><span></span><span class="wm">${months}</span>${W.map((w) => `<span class="wy"><b>${w.y.replace("-", "–")}</b><small>${Math.round(w.total)}"</small></span><span class="wl"><i class="now" style="left:${x(C.first)}%"></i>${w.s.map((z) => `<i class="ws${z.ratio >= 12 ? " li" : ""}" style="left:${x(plus(z.from, 1.5 | 0))}%;--s:${size(z.in)}px" data-tip="${esc(`<b>${md(z.from)}–${md(plus(z.from, 3))}, ${day(z.from).getFullYear()}</b>${g(z.in)}" in four days, ${z.ratio} to 1`)}"></i>`).join("")}</span>`).join("")}</div>
  <p class="mkey"><span><i class="ws li"></i>Snow at 12 to 1 or lighter</span><span><i class="ws"></i>Denser than that</span><span>A bigger dot is a bigger storm</span><span><i class="nowk"></i>This trip${q.slr ? `, about ${q.slr} to 1` : ""}</span></p>
  <p class="small">From Alta's own daily record, December to April; the inches beside each winter are its snow in those months. It counts inches and how light the snow was, not how the storms skied or whether they could be seen coming.</p></div>`;
}

/* ---- one storm ---- */
function storm(id) {
  const s = STORMS.find((x) => x.id === id) || STORMS[0];
  if (!s) return `<section class="band"><h1>No storm with a number right now</h1></section>`;
  const W = s.w,
    max = topOf(Math.max(...s.calls.map((k) => k.call.hi))),
    all = s.calls.map((k) => k.call),
    para = (t) => markdown(t || ""),
    big = s.calls[0],
    R = D.sites[big.site].rarity || {},
    n = (day(big.call.last) - day(big.call.first)) / 864e5 + 1,
    rare = R[`${n <= 3 ? 3 : n <= 5 ? 5 : 7}-day`];
  setTimeout(async () => {
    const region = MTN[s.calls[0].site].region;
    where(region, s);
    if (!PLUME || !$("#violins")) return;
    const draw = () => {
      const el = $("#violins"),
        t = PLUME.runs[0];
      if (!el) return;
      if (!PLUME.over(t, s.first < firstMorning() ? firstMorning() : s.first, s.last)) return void (el.innerHTML = "<p>The ensembles don't reach these mornings.</p>");
      PLUME.inside(el);
      const [low, top, step] = PLUME.reach(t);
      el.innerHTML = `<div class="two">${Object.entries(PLUME.PLACE)
        .map(([c, name]) => {
          const k = s.calls.find((x) => x.site === c)?.call;
          return `<div class="far"><h3>${name}</h3><p>${k ? `Our number: <b>${g(k.ml)}"</b>, likely ${k.band ? `${g(k.band[0])}–${g(k.band[1])}"` : "not given"}.` : "We have no number here for this storm."} The models: likely <b>${PLUME.end(t, c, 0.25)}–${PLUME.end(t, c, 0.75)}"</b>.</p>${PLUME.bars(t, c, low, top, step)}${PLUME.trends(t, c)}</div>`;
        })
        .join("")}</div>`;
    };
    draws.push(draw);
    draw();
  });
  return `<section class="band head"><nav class="subnav" aria-label="Storms">${STORMS.map((x) => `<a href="#${x.id}"${x === s ? ' aria-current="page"' : ""}><b>${esc(x.name)}</b><small>${days2(x.first, x.last)}</small></a>`).join("")}</nav>
    <h1>${esc(s.name)}</h1><p class="lead">${esc(W.say || "")}</p><p class="small">Falls ${wd(s.from)} ${md(s.from)} to ${wd(plus(s.last, -1))} night, ${md(plus(s.last, -1))}. On the ${days2(s.first, s.last)} morning reports.</p></section>
  <section class="band tight"><h2>How much</h2>${newerRuns(s.calls.map((k) => k.site))}<div class="rows">${s.calls.map((k) => row(k.site, k.call, max, all)).join("")}</div>
    <p class="small" style="margin-top:12px">Orange line: most likely. Solid bar: likely. Faint bar: possible. Boxes: our total, split by when NBM and the NWS have it falling. Odds are estimates.</p>
    ${W.open?.length ? `<p><b>No number yet for ${esc(W.open.map((c) => D.sites[c].name).join(", "))}.</b> The models for them are in the table further down.</p>` : ""}
    ${rare ? `<h3 class="gap">How big is ${g(big.call.ml)}" for ${esc(D.sites[big.site].name)}?</h3>${ladder(big.call, rare, n <= 3 ? 3 : n <= 5 ? 5 : 7)}` : ""}</section>
  <section class="band panel"><h2>How it should ski</h2><div class="two">${
    ["CLN", "JHRV"]
      .filter((c) => s.calls.some((k) => k.site === c))
      .map((c) => `<div><h3>${c === "CLN" ? "Alta/Snowbird" : "Jackson Hole"}</h3>${tripGrid(c, s.first, s.last)}</div>`)
      .join("")
  }</div><div class="md">${para(W.ski)}</div><p class="small">${GRIDKEY}</p></section>
  <section class="band hero2 st2"><div class="a"><h2>Why it's coming</h2>${para(W.why)}<h3>How sure</h3>${para(W.sure)}<h3>What would change it</h3>${para(W.change)}</div><div class="b">${flowMap("flow-t", ["track", "shape", "wet", "spread"], `${s.from}T18:00Z`)}</div></section>
  <section class="band panel"><h2>How far apart the models are</h2><p class="sub">Every dot is one member's snow for this storm's mornings only. The three ensembles, Alta and Jackson on one scale.</p><div id="violins"><p class="small">Loading the members</p></div>
    <details><summary>How to read the dots</summary>${HOWTO}</details></section>
  <section class="band"><h2>Where it falls</h2><p class="sub">Colors are NBM, not our forecast. A number beside a resort is ours. Under the map: the same mornings in every model.</p><div class="chips" role="group" aria-label="State">${Object.entries(D.regions)
    .map(([r, x]) => `<button class="chip" data-where="${r}">${esc(x.name)}</button>`)
    .join("")}</div><div id="snow"></div></section>
  <section class="band panel"><h2>What the forecasters say</h2><div class="cols">${(W.notes || []).map(([who, what]) => `<div class="says"><h3>${esc(who)}</h3><p>${esc(what)}</p></div>`).join("") || "<p>Nothing noted for this storm.</p>"}</div></section>`;
}
function where(r, s) {
  document.querySelectorAll("[data-where]").forEach((b) => {
    b.setAttribute("aria-pressed", b.dataset.where === r);
    b.onclick = () => where(b.dataset.where, s);
  });
  snowMap(r, s && [s.first, s.last]);
}
/* Our number against this mountain's own past storms of the same length. */
function ladder(k, m, span) {
  const top = Math.max(m["very rare"] * 1.18, k.ml * 1.1),
    p = (v) => `${((100 * v) / top).toFixed(1)}%`,
    steps = [
      [0, m.notable, "Common"],
      [m.notable, m.rare, "Big"],
      [m.rare, m["very rare"], "Rare"],
      [m["very rare"], top, "Very rare"],
    ];
  return `<div class="ladder" role="img" aria-label="${g(k.ml)} inches. For ${span} days here ${g(m.notable)} is big, ${g(m.rare)} rare, ${g(m["very rare"])} very rare">${steps
    .map(([a, b, n], i) => `<i style="left:${p(a)};width:calc(${p(b - a)} - 2px);opacity:${0.22 + i * 0.26}"></i><span style="left:${p(a)}">${n}${a ? `<br>${g(a)}"+` : ""}</span>`)
    .join("")}<i class="at" style="left:${p(k.ml)}"></i><b style="left:${p(k.ml)}">${g(k.ml)}"</b></div><p class="small">Against past ${span}-day totals at this mountain.</p>`;
}

/* ---- Mountains ---- */
const nextCall = (c) => D.sites[c].calls.find((k) => k.last >= firstMorning());
function card(c) {
  const s = D.sites[c],
    f = s.fell,
    k = nextCall(c),
    last = f.days.at(-1);
  return `<a class="card" href="#${MTN[c].slug}"><img src="assets/scene-${MTN[c].pic}.webp" alt="" loading="lazy" style="object-position:${MTN[c].x}% 60%"><h3>${c === "CLN" ? "Alta/Snowbird" : esc(s.name)}</h3><p><b>${k ? `${g(k.ml)}"` : "–"}</b> ${k ? `by ${wd(k.last)}, ${md(k.last)}` : "no number of ours yet"}</p><small>${f.base ? `${g(f.base)}" base` : ""}${f.open ? `, ${g(f.open)}% open` : ""}<br>${last?.in ? `${g(last.in)}" on ${wd(last.d)}'s report` : `Nothing new ${wd(last.d)}`}</small></a>`;
}
function mountains() {
  const d = D.next?.day,
    wide = innerWidth > 760;
  return `<section class="band head"><h1>Mountains</h1><p class="lead">How each one is doing now, which days are good to be out, and the way there.</p><div class="cards">${SITES.map(card).join("")}</div></section>
  <section class="band panel"><h2>Good days and bad days to be out</h2><p class="sub">Sun, wind, cold and new snow at each mountain through the week. Weather, not a chase call.</p>${week(wide ? SITES : ["CLN", "JHRV", "CABTP", "STORM", "CO070", "SCEC2", "SMASS"])}${weekNote()}</section>
  ${nextDay(SITES)}
  ${d ? `<section class="band panel two ways"><div><h2>Avalanche danger, backcountry</h2><br>${danger(d, SITES)}</div><div><h2>Getting there</h2><br>${roads()}</div></section>` : ""}`;
}
function mountain(c) {
  const s = D.sites[c],
    r = MTN[c].region,
    P = D.states?.[r] || {},
    f = s.fell,
    own = s.calls.filter((k) => k.last >= firstMorning() || k.last > asOf()),
    max = topOf(Math.max(4, ...own.map((k) => k.hi))),
    done = (SEASON?.storms || []).filter((x) => x.site === c),
    last = f.days.at(-1);
  setTimeout(() => {
    resort(r, c);
    snowMap(r);
  });
  return `<section class="mhead"><img src="assets/scene-${MTN[c].pic}.webp" alt="" style="object-position:${MTN[c].x}% 55%"><div class="in"><h1>${esc(both(s))}</h1><p>${f.base ? `${g(f.base)}" base` : ""}${f.open ? `, ${g(f.open)}% open` : ""}. ${last?.in ? `${g(last.in)}" new on ${wd(last.d)}'s report.` : `Nothing new on ${wd(last.d)}'s report.`}</p></div></section>
  <section class="band tight"><nav class="subnav" aria-label="Mountains">${SITES.map((x) => `<a href="#${MTN[x].slug}"${x === c ? ' aria-current="page"' : ""}><b>${x === "CLN" ? "Alta" : esc(D.sites[x].name)}</b></a>`).join("")}</nav>
  <h2>What's coming</h2>${own.length ? `<div class="rows">${own.map((k) => row(c, k, max, own)).join("")}</div><p class="small" style="margin-top:12px">Orange line: most likely. Solid bar: likely. Faint bar: possible.</p>` : `<p>We have no number of our own for ${esc(s.name)} right now. The models are below.</p>`}</section>
  <section class="band panel"><h2>Which days are good to be out</h2>${week([c])}${weekNote()}</section>
  ${nextDay([c])}
  ${P.skiing || P.days ? `<section class="band panel two"><div class="md">${ourWords(P)}</div><div><h2>What the forecasters say</h2><p class="sub">Our short notes, newest first. The full posts are theirs.</p>${says(D.experts[r] || [])}</div></section>` : ""}
  <section class="band"><h2>The models here</h2><br><div id="resort"></div></section>
  ${
    done.length
      ? `<section class="band panel"><h2>How our calls did here</h2><p class="sub">The last number before each storm began, against what the stake reported.</p>${saidFell(done)}</section>`
      : ""
  }
  <section class="band"><h2>Where the snow falls around it</h2><p class="sub">Colors are NBM, not our forecast. A number beside a resort is our most likely call. Tap one morning, then a later one to add up everything between.</p><div id="snow"></div></section>
  <section class="band panel"><h2>Go deeper</h2><ul class="links">${links(r)
    .map(([n, u]) => `<li><a href="${esc(u)}">${esc(n)}</a></li>`)
    .join("")}</ul></section>`;
}

/* ---- Explore: each tool open on its own page, the whole list in sight ---- */
const TOOLS = {
  "x-maps": ["Maps", "Watch the pattern move. These are raw models, for where and when. Pick a layer, a run and how close to look."],
  "x-compare": ["Compare two runs", "The same hour in two runs of the European model. Drag the line to wipe from one to the other."],
  "x-snow": ["15 days of snow", "What three ensembles bring to Alta/Snowbird and Jackson Hole, every member a dot."],
  "x-members": ["Every member, every day", "One row is one member, one column is one morning's report. A stripe of one color down a model is a morning its members agree on."],
  "x-days": ["Which days have snow", "Share of each ensemble's members with snow or rain that day. It is about timing. It does not say how much."],
  "x-ai": ["AI against regular", "Where ECMWF's AI ensemble and its regular one part ways, in words and in heights."],
  "x-snowmap": ["Snowfall map", "NBM's snow for any mornings you pick, with our number and every model's for the same mornings under it."],
  "x-short": ["Next 24 hours", "The short-range models for the next morning report only."],
  "x-talk": ["Forecasters", "Our short notes on what each one says, newest first. The full posts are theirs."],
};
const tools = (on) => `<nav class="subnav tools" aria-label="Tools">${Object.entries(TOOLS).map(([k, [n]]) => `<a href="#${k}"${k === on ? ' aria-current="page"' : ""}><b>${n}</b></a>`).join("")}</nav>`;
function explore(id = "x-maps") {
  const [name, about] = TOOLS[id],
    body = {
      "x-maps": () => flowMap("flow-b", ["track", "total", "shape", "diff", "wet", "jet", "spread"]),
      "x-compare": compare,
      "x-snow": () => ens("x-snow"),
      "x-members": () => ens("x-members"),
      "x-days": () =>
        `<h3>All five ensembles together</h3><p class="unit">Percent of members with 0.04" or more of water that day</p>${wetGrid(SITES.map((c) => [D.sites[c].name, siteWet(c)]))}<p class="small">Days run midnight to midnight here, so snow under Friday can land in Friday's or Saturday's report.</p>${SITES.slice(0, 4)
          .map((c) => `<div class="block"><h3>${esc(D.sites[c].name)}, ensemble by ensemble</h3>${wetGrid(Object.entries(D.sites[c].wet || {}).map(([m, v]) => [m, (d) => (v[d] == null ? [null] : [v[d], `${v[d]}% of members`])]))}</div>`)
          .join("")}<p class="small">When all five are dark, the day is likely to have snow. Past day 7, look for a run of shaded days, not a single one.</p>`,
      "x-ai": () => {
        draws.push(versus);
        setTimeout(versus);
        return `<div class="two"><div class="md">${D.overview.ai ? `<p class="small">Written ${wd(D.overview.aiDay)} ${md(D.overview.aiDay)}${D.overview.aiRun ? ` from the ${zrun(D.overview.aiRun)} run` : ""}.</p>${markdown(D.overview.ai)}` : `<p>No written comparison in the last two days. The chart is current.</p>`}</div>
  <div><h3>Upper-level heights over the West, compared with normal</h3><p class="small">Below the line is a trough: storms and colder air. Above it is a ridge: dry and milder. "Match" is how alike the two maps are from Hawaii to the Plains; 100 is the same pattern.</p><p class="unit">Height of the 500 mb level, meters above or below normal</p><svg id="versus" height="300" role="img" aria-label="Height over the West in both ensembles, day by day"></svg><p class="small" id="versusRun"></p></div></div><div class="block"><h3>The difference on the map</h3>${flowMap("flow-d", ["diff", "shape", "spread"])}</div>`;
      },
      "x-snowmap": () => {
        setTimeout(() => where("utah"));
        return `<div class="chips" role="group" aria-label="State">${Object.entries(D.regions)
          .map(([r, x]) => `<button class="chip" data-where="${r}">${esc(x.name)}</button>`)
          .join("")}</div><p class="small">Yellow lines are the resort boundaries. Tap one morning, then a later one to add up everything between.</p><div id="snow"></div>`;
      },
      "x-short": () => shortRange(SITES).replace(/<section class="band"><h2>Short range<\/h2>/, "<div>").replace("</section>", "</div>"),
      "x-talk": () =>
        `<div class="two">${[["big", "The national centers"], ...Object.entries(D.regions).map(([r, x]) => [r, x.name])]
          .map(([r, n]) => `<div><h3>${esc(n)}</h3>${says(D.experts[r] || [])}</div>`)
          .join("")}</div>`,
    }[id]();
  return `<section class="band head"><h1>Explore</h1>${tools(id)}</section><section class="band tight tool"><h2>${name}</h2><p class="sub">${about}</p>${body}</section>`;
}
/* The three ensembles at Alta and Jackson: the live app's section, in two tools. */
function ens(id) {
  let run = 0;
  const paint = () => {
    const el = $("#ens");
    if (!el || !PLUME) return;
    const P = PLUME,
      t = P.runs[run],
      last = mtDay(Date.parse(t) + P.LAST * 6 * 36e5);
    P.over(t);
    P.inside(el);
    if (id === "x-snow") {
      const [low, top, step] = P.reach(t),
        read = D.overview.plume;
      el.innerHTML = `<div class="runs"></div><div class="two">${Object.entries(P.PLACE)
        .map(
          ([c, name]) => `<div class="far"><h3>${name}</h3><p>Likely <b>${P.end(t, c, 0.25)} to ${P.end(t, c, 0.75)}"</b> by ${wd(last)} ${md(last)}, average ${Math.round(P.all(t, c, P.LAST))}". A normal 15 days in winter brings about ${P.r.places[c].usual}".</p>
  <p class="cap">15-day total, model by model</p>${P.bars(t, c, low, top, step)}
  <p class="cap">New snow on each morning's report, average of the three ensembles, possible range below. Adds up to ${Math.round(P.all(t, c, P.LAST))}"</p>${P.boxes(t, c)}
  <p class="cap">When it adds up, average of each ensemble</p>${P.adding(t, c, top, step)}${P.trends(t, c)}</div>`,
        )
        .join("")}</div>${read ? `<div class="block"><h3>Our read</h3><div class="cols">${markdown(read)}</div></div>` : ""}<div class="block">${HOWTO}</div>`;
    } else {
      const G = Object.entries(P.PLACE).map(([c, name]) => [name, P.grid(t, c)]),
        level = Object.fromEntries(P.names.map((n) => [n, Math.max(...G.map(([, x]) => x.high[n]))]));
      el.innerHTML = `<div class="runs"></div><p class="small key15">${P.FELL.map((v, i) => `<span><i class="s${i + 1}"></i>${v}${P.FELL[i + 1] ? `–${P.FELL[i + 1]}` : ""}"${P.FELL[i + 1] ? "" : "+"}</span>`).join("")}</p><div class="two">${G.map(([name, x]) => `<div class="far"><h3>${name}</h3>${x.html(P.abreast() ? level : x.high)}</div>`).join("")}</div>`;
    }
    runChips(el, P.runs, run, (i) => {
      run = i;
      paint();
    });
  };
  setTimeout(paint);
  draws.push(paint);
  return `<div id="ens"><p class="small">${PLUME ? "Loading the members" : "The members didn't load."}</p></div>`;
}
/* Two runs of the high-resolution European model over the same hour, one canvas on the other, cut at a line that can be dragged. */
function compare() {
  let layer = "total",
    view = "near",
    cut = 50,
    busy = false,
    again = false;
  const lists = { total: D.runList.total || [], track: D.runList.track || [] };
  let [a, b] = [lists.total[1], lists.total[0]],
    at = Date.now() + 8 * 864e5;
  const newest = () => lists.total[0],
    start = () => Date.parse(newest()),
    opt = (v) => lists[layer].map((t) => `<option value="${t}"${t === v ? " selected" : ""}>${zrun(t)}${t === newest() ? " (newest)" : ""}</option>`).join("");
  const chips = (kind, all, on) => all.map(([k, n]) => `<button class="chip" data-c${kind}="${k}" aria-pressed="${k === on}">${n}</button>`).join("");
  setTimeout(() => {
    const el = $("#cmp");
    if (!el) return;
    if (lists.total.length < 2) return void (el.innerHTML = "<p>Only one run is kept right now, so there is nothing to compare.</p>");
    const [under, over] = el.querySelectorAll("canvas"),
      bar = el.querySelector(".cut"),
      box = el.querySelector(".pair"),
      sl = el.querySelector(".hour");
    const place = () => {
      over.style.clipPath = `inset(0 0 0 ${cut}%)`;
      bar.style.left = cut + "%";
      bar.setAttribute("aria-valuenow", Math.round(cut));
    };
    const draw = async () => {
      if (busy) return void (again = true);
      busy = true;
      try {
        const go = (cv, t) => drawTrack(cv, view, null, at, runFolder(layer, t), 0, layer === "total" ? "utah" : null, newest()),
          A = await go(under, a),
          B = await go(over, b);
        el.querySelector(".when").innerHTML = `<b>${layer === "total" ? "Total snow, raw model" : "Rain, snow and ice"}<small>European model, high-resolution run</small></b><b>${layer === "total" ? "By " : ""}${mt(A.time, { weekday: "long", month: "short", day: "numeric" })}, ${mt(A.time, { hour: "numeric" })} MT</b>`;
        el.querySelector(".la").textContent = zrun(a);
        el.querySelector(".lb").textContent = zrun(b);
        el.querySelector(".tab").innerHTML =
          layer === "total"
            ? `<p class="small">Both runs exactly as they come, which is too little snow for the mountains. Look at what moved, not at the inches. How each model's amount has changed run by run is under <a href="#x-snow">15 days of snow</a>.</p>`
            : "";
        el.querySelector(".key").innerHTML = layer === "total" ? snowKey() : "";
        el.querySelector(".key").classList.toggle("many", layer === "total");
        el.querySelector(".kinds").innerHTML =
          layer === "track"
            ? `${["Rain", "Snow", "Sleet, freezing rain"].map((n, k) => `<b>${n}</b>${WATER.map((x) => `<i style="background:${x[k + 1]}"></i>`).join("")}`).join("")}<b></b>${WATER.map(([v]) => `<span>${String(v < 0.02 ? 0.02 : v).replace(/^0/, "")}</span>`).join("")}`
            : "";
        place();
      } catch (e) {
        console.error(e);
        el.querySelector(".when").textContent = "One of these runs didn't load";
      }
      busy = false;
      if (again) {
        again = false;
        draw();
      }
    };
    sl.oninput = () => {
      at = start() + sl.value * 36e5;
      draw();
    };
    sl.value = Math.round((at - start()) / 36e5 / 6) * 6;
    at = start() + sl.value * 36e5;
    el.querySelectorAll("select").forEach(
      (s, i) =>
        (s.onchange = () => {
          if (i) b = s.value;
          else a = s.value;
          draw();
        }),
    );
    el.querySelectorAll("[data-clayer],[data-cview]").forEach(
      (x) =>
        (x.onclick = () => {
          if (x.dataset.clayer) layer = x.dataset.clayer;
          else view = x.dataset.cview;
          x.parentElement.querySelectorAll("button").forEach((y) => y.setAttribute("aria-pressed", y === x));
          draw();
        }),
    );
    const move = (e) => {
      const r = box.getBoundingClientRect();
      cut = Math.max(2, Math.min(98, (100 * (e.clientX - r.left)) / r.width));
      place();
    };
    box.onpointerdown = (e) => {
      box.setPointerCapture(e.pointerId);
      move(e);
      box.onpointermove = move;
    };
    box.onpointerup = box.onpointercancel = () => (box.onpointermove = null);
    bar.onkeydown = (e) => {
      const by = { ArrowLeft: -4, ArrowRight: 4 }[e.key];
      if (!by) return;
      e.preventDefault();
      cut = Math.max(2, Math.min(98, cut + by));
      place();
    };
    draws.push(draw);
    draw();
  });
  return `<div id="cmp"><div class="row pickers"><label>Left <select>${opt(a)}</select></label><label>Right <select>${opt(b)}</select></label></div>
  <div class="chips">${chips("layer", [["total", "Total snow"], ["track", "Storm track"]], layer)}</div>
  <div class="map"><div class="when"></div><div class="pair"><canvas role="img" aria-label="The left run's map"></canvas><canvas role="img" aria-label="The right run's map"></canvas><span class="la"></span><span class="lb"></span><div class="cut" role="slider" tabindex="0" aria-label="Where one run ends and the other begins" aria-valuemin="0" aria-valuemax="100"></div></div></div>
  <label class="play"><span>Time</span><input class="hour" type="range" min="6" max="348" step="6" aria-label="Forecast time"></label><div class="chips">${chips("view", Object.entries(VIEWS).map(([k, v]) => [k, v.name]), view)}</div><div class="kinds"></div><div class="key"></div><div class="tab"></div></div>`;
}

/* ---- Look back ---- */
/* What we said last before each storm, and what fell, on the settled range bar. */
function saidFell(list) {
  const top = topOf(Math.max(...list.flatMap((x) => [x.calls.at(-1).hi, x.got]))),
    p = (v) => `${Math.min(100, (100 * v) / top)}%`,
    ticks = Array.from({ length: Math.floor(top / stepOf(top)) + 1 }, (_, i) => i * stepOf(top));
  return `<div class="sf">${list
    .map((x) => {
      const k = x.calls.at(-1),
        by = x.got - k.ml,
        out = x.got > k.hi || x.got < k.lo;
      return `<div class="sfr"><h3><a href="#${MTN[x.site].slug}">${esc(D.sites[x.site].name)}</a><small>${days2(x.first, x.last)}</small></h3>
      <div class="plot" role="img" aria-label="We said ${g(k.ml)} inches, ${g(k.lo)} to ${g(k.hi)}. ${g(x.got)} fell">${ticks.map((t) => `<i class="tick" style="left:${p(t)}"></i><em style="left:${p(t)}">${t}"</em>`).join("")}<i class="w" style="left:${p(k.lo)};width:calc(${p(k.hi)} - ${p(k.lo)})"></i><i class="m" style="left:${p(k.ml)}"></i><i class="fellat" style="left:${p(x.got)}"></i></div>
      <p>Said <b class="said1">${g(k.ml)}"</b>, fell <b>${g(x.got)}"</b><small>${Math.abs(by) < 1 ? "as called" : `${g(Math.abs(by))}" ${by > 0 ? "more" : "less"}`}${out ? ", outside our range" : ""}</small></p></div>`;
    })
    .join("")}</div>`;
}
/* One storm at one mountain: our number and range on each day we wrote it, and the line of what fell. */
function closing(x) {
  const W = 320,
    H = 150,
    [L, T, B, E] = [30, 14, 26, 46],
    n = x.calls.length,
    top = topOf(Math.max(...x.calls.map((k) => k.hi), x.got)),
    X = (i) => L + ((W - L - E) * i) / Math.max(1, n - 1),
    Y = (v) => T + (H - T - B) * (1 - v / top),
    poly = [...x.calls.map((k, i) => `${X(i)},${Y(k.hi)}`), ...x.calls.map((k, i) => `${X(i)},${Y(k.lo)}`).reverse()].join(" "),
    last = x.calls.at(-1),
    close = Math.abs(Y(last.ml) - Y(x.got)) < 15;
  return `<figure><figcaption><b>${esc(D.sites[x.site].name)}</b> ${days2(x.first, x.last)}</figcaption><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${x.calls.map((k) => `${md(k.day)}: ${g(k.ml)}`).join(", ")}. Fell: ${g(x.got)}">
  ${[0, top / 2, top].map((v) => `<line x1="${L}" x2="${W - E}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L - 5}" y="${Y(v) + 4}" text-anchor="end">${g(v)}"</text>`).join("")}
  <polygon points="${poly}" fill="var(--soft)" opacity=".7"/><polyline points="${x.calls.map((k, i) => `${X(i)},${Y(k.ml)}`).join(" ")}" fill="none" stroke="var(--hot)" stroke-width="3" stroke-linejoin="round"/>
  <line x1="${L}" x2="${W - E}" y1="${Y(x.got)}" y2="${Y(x.got)}" stroke="var(--ink)" stroke-width="2.5"/>
  <text class="v" x="${W - E + 5}" y="${Y(x.got) + 4 + (close ? (x.got > last.ml ? -7 : 8) : 0)}">${g(x.got)}" fell</text><text x="${W - E + 5}" y="${Y(last.ml) + 4 + (close ? (x.got > last.ml ? 8 : -7) : 0)}" style="fill:var(--hot)">${g(last.ml)}" said</text>
  <text x="${L}" y="${H - 8}">${md(x.calls[0].day)}</text><text x="${W - E}" y="${H - 8}" text-anchor="end">${md(last.day)}</text></svg></figure>`;
}
function lookBack() {
  const S = SEASON || { storms: [], fell: {}, skied: [] },
    G = S.storms,
    last = (x) => x.calls.at(-1),
    hit = G.filter((x) => x.got >= last(x).lo && x.got <= last(x).hi).length,
    off = G.length ? mean(G.map((x) => Math.abs(last(x).ml - x.got))) : 0,
    dates = [...new Set(Object.values(S.fell).flatMap((v) => Object.keys(v)))].sort().slice(-15),
    cycles = {};
  for (const x of G) (cycles[x.last] ||= []).push(x);
  const groups = Object.entries(cycles).sort((p, q) => (p[0] < q[0] ? 1 : -1)),
    long = G.filter((x) => x.calls.length >= 3).sort((p, q) => (p.last < q.last ? 1 : p.last > q.last ? -1 : q.got - p.got));
  const miss = [...G].sort((p, q) => Math.abs(q.got - last(q).ml) - Math.abs(p.got - last(p).ml))[0];
  return `<section class="band head"><h1>Look back</h1>${oldWords()}<p class="lead">${
    G.length
      ? `${hit} of ${G.length} finished storms landed inside our range this season. Our number was off by about ${g(off)}" on average. The biggest miss: ${esc(D.sites[miss.site].name)}, ${days2(miss.first, miss.last)}, where we said ${g(last(miss).ml)}" and ${g(miss.got)}" fell.`
      : "No finished storm to grade yet."
  }</p>${S.nbm ? `<p class="small">${S.nbm.map((x) => esc(x)).join(" ")}</p>` : ""}</section>
  <section class="band panel"><h2>What fell</h2><p class="sub">Inches on each morning's report at the stake we forecast for. The same table as the next 15 mornings, looking the other way.</p>
  <div class="matrix back" style="--m:${dates.length}"><span class="mr none dates"></span>${dates.map((d) => `<span class="md${weekend(d) ? " we" : ""}">${wd(d)[0]}<s>${wd(d).slice(1)}</s><b>${num(d)}</b></span>`).join("")}${SITES.map((c) => {
    const v = S.fell[c] || {},
      f = D.sites[c].fell;
    return `<a class="mr" href="#${MTN[c].slug}"><b>${esc(D.sites[c].name)}</b><small>${g(dates.reduce((t, d) => t + (v[d] || 0), 0))}" since ${md(dates[0])}, ${f.base ? `${g(f.base)}" base` : ""}</small></a>${dates.map((d) => `<span class="mc ours ${v[d] >= 0.5 ? stepOfSnow(v[d]) : "s0"}" data-tip="${esc(`<b>${esc(D.sites[c].name)}, ${wd(d)} ${md(d)}</b>${v[d] == null ? "No report read" : `${g(v[d])}" reported`}`)}">${v[d] >= 0.5 ? g(Math.round(v[d])) : v[d] == null ? "?" : ""}</span>`).join("")}`;
  }).join("")}</div><p class="small" style="margin-top:12px">Alta is Collins, Jackson is Rendezvous Bowl, Steamboat is the summit. Empty: no new snow. A question mark: no report read.</p></section>
  <section class="band"><h2>What we said, and what fell</h2><p class="sub">Our last number before each storm began. <span class="k m"></span> We said <span class="k w"></span> Our range <span class="k f"></span> What fell</p>${groups
    .map(([d, v]) => {
      const first = v.map((x) => x.first).sort()[0];
      return `<h3 class="gap">${days2(first, d)} reports</h3>${saidFell([...v].sort((p, q) => q.got - p.got))}`;
    })
    .join("")}</section>
  ${long.length ? `<section class="band panel"><h2>How the number moved as each storm got closer</h2><p class="sub">Our number each day we wrote it, with its range, against what fell. A flat orange line near the dark one means we had it early.</p><div class="figs">${long.map(closing).join("")}</div></section>` : ""}
  <section class="band two"><div><h2>Days on snow</h2>${
    S.skied.length
      ? S.skied.map((x) => `<div class="says"><h3>${esc(D.sites[x.where]?.name || x.where)}<span>${wd(x.day)} ${md(x.day)}</span></h3><p>${x.worth ? `<b>${esc(x.worth)} of 5.</b> ` : ""}${esc(cap(x.note.split("; ").slice(2).join(", ") || x.note))}.</p></div>`).join("")
      : "<p>No ski day logged yet.</p>"
  }</div><div>${questions().replace('<section class="band" id="questions">', '<div id="questions">').replace(/<\/section>$/, "</div>")}</div></section>
  ${D.updates?.earlier.length ? `<section class="band panel"><h2>Read an earlier update</h2><p class="sub">Puts that update's words, numbers and calls on every page. Maps and models stay current.</p>${picker()}</section>` : ""}`;
}

/* ---- the design, in words ---- */
/* Every snow number the live app shows, and what became of it here. */
const NUMBERS = [
  ["Our call", "Written twice a day, split over its mornings by when NBM and the NWS have the snow falling", "Yes, by us", "First on every page. Where we have none, the page says none."],
  ["NBM", "Its own snow, from its own ratio", "No", "Kept. It stands in only where we have no number, always outlined. The second NBM amount from another run, under the next ski day, is gone."],
  ["NWS", "The forecast office's own snow", "By the office", "Kept, in the model tables and on each mountain's page."],
  ["European and American averages from Utah's charts", "Utah's snow ratio on the model's water", "No", "Colorado only. At Alta and Jackson they gave a second European and a second American."],
  ["European, European AI and American, 15 days", "Utah's snow ratio, member by member", "Yes, the water is set to what falls at the gauges", "The one number for each of them at Alta and Jackson: table, violins, trip and charts."],
  ["European high-resolution run on the violins", "Same as the members", "Yes, the same way", "Kept, inside the European's own row."],
  ["Total snow map and the table under it", "Utah's ratio and Kuchera's, side by side, with a corrected line under each", "Both at once", "The table and Kuchera are gone. The map is in Explore only, marked as the raw model."],
  ["HRRR and Utah's RRFS", "HRRR's own snow; Utah's ratio for RRFS", "No", "Next 24 hours only."],
  ["Model amounts quoted in our written words", "Whatever run we read that day", "No", "Left out. They were out of step with the charts within hours."],
];
const thinking = () => `<section class="band head"><h1>What changed in this round</h1><div class="lead"><p>One model, one number. At any mountain, for the same mornings, each model says the same thing on every page. When two models differ now, it is nearly always the weather they disagree on.</p></div></section>
  <section class="band tight"><h2>Every snow number, and what became of it</h2><div class="scroll"><table class="tbl nums"><thead><tr><th>Number in the live app</th><th>How it becomes inches</th><th>Corrected?</th><th>Here</th></tr></thead><tbody>${NUMBERS.map(([a, b, c, d]) => `<tr><td><b>${a}</b></td><td>${b}</td><td>${c}</td><td>${d}</td></tr>`).join("")}</tbody></table></div></section>
  <section class="band panel two"><div class="md"><h2>What still doesn't line up</h2><ul><li><strong>Our call and the European start from different places.</strong> Our number is built from Utah's charts, which run low for the European at Alta. The violins are set to what falls there. So on January 2–3 we say 14" and the European says 24", while Utah's chart has that same European at 15". Most of that gap is the method, not the storm.</li><li><strong>NBM and the NWS bring their own inches.</strong> We can't redo them with the same ratio, so a small part of any gap with them is how they count snow.</li><li><strong>Colorado isn't corrected.</strong> We haven't worked out by how much, so its European and American are as Utah's charts have them.</li></ul></div>
  <div class="md"><h2>Smaller things</h2><ul><li><strong>One clock.</strong> The 15-day charts used to count midnight to midnight. They now count to the 5 am report, like the rest.</li><li><strong>New snow on the week's grid</strong> is our number when we have one. It used to be NBM's.</li><li><strong>A storm already under way</strong> counts what has been reported. Jackson's 10" has 2" on the ground and 8" to come; the live app spreads all 10" over the days ahead.</li><li><strong>One color a model.</strong> The NWS and the European AI shared one.</li></ul><h3>Not live yet</h3><p>This is a snapshot of one evening. The short words for each storm were cut by hand from the update. If you like this, the written update would have to make them.</p></div></section>`;

/* ---- start ---- */
const bySlug = (p) => SITES.find((c) => MTN[c].slug === p);
function route() {
  let p = location.hash.slice(1) || "home";
  const jump = $(`#main #${CSS.escape(p)}`) && p === "choice";
  if (jump) return $("#choice").scrollIntoView();
  draws = [];
  hide();
  if (p === "today") p = "home";
  if (p === "explore") p = "x-maps";
  findStorms();
  const c = bySlug(p),
    [html, tab, title] = c
      ? [() => mountain(c), "mountains", D.sites[c].name]
      : p.startsWith("storm-")
        ? [() => storm(p), "home", STORMS.find((s) => s.id === p)?.name || "Storm"]
        : p in TOOLS
          ? [() => explore(p), "explore", TOOLS[p][0]]
          : { mountains: [mountains, "mountains", "Mountains"], back: [lookBack, "back", "Look back"], thinking: [thinking, "", "What changed"], go: [go, "", "This morning"] }[p] || [home, "home", ""];
  $("#main").innerHTML = (p === "go" ? "" : goBar() + oldNote()) + html();
  askCount();
  document.title = title ? `${title} | Storm Chaser v2` : "Storm Chaser v2";
  document.querySelectorAll("#nav a").forEach((a) => ((a.hash === "#x-maps" ? "#explore" : a.hash) === "#" + tab ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
  const on = $(".subnav [aria-current]");
  if (on) on.parentElement.scrollLeft = on.offsetLeft - 40;
  scrollTo(0, 0);
  if (p === "choice") $("#choice")?.scrollIntoView();
}
addEventListener("pointerover", (e) => {
  const t = e.target.closest?.("[data-tip]");
  if (t) show(e, t.dataset.tip);
  else if (!e.target.closest?.("canvas")) hide();
});
addEventListener("scroll", hide, { passive: true });
const redraw = () => {
  draws.forEach((f) => f());
  $("#resort")?.draw?.();
};
let wide = innerWidth,
  later = 0;
addEventListener("resize", () => {
  if (innerWidth === wide) return;
  wide = innerWidth;
  clearTimeout(later);
  later = setTimeout(redraw, 150);
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redraw);
new MutationObserver(redraw).observe(document.documentElement, { attributeFilter: ["data-theme"] });
(async () => {
  try {
    const soft = (u) => getJSON(u).catch(() => null),
      [d, f, runs, story, season, alta, plume] = await Promise.all([getJSON("data/app.json"), soft("data/flow.json"), soft("data/runs.json"), soft("story.json"), soft("season.json"), soft("alta.json"), farOut().catch(() => null)]);
    D = LIVE = d;
    D.runList = runs || {};
    D.flow = f || { run: d.made };
    D.snow = d.snow || {};
    STORY = { storms: [], ...story };
    SEASON = season;
    ALTA = alta;
    PLUME = plume;
    oneNumber();
    restOfCalls();
    $("#asof").textContent = `Snapshot from ${mt(D.made, { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" })}`;
    $("#foot").innerHTML = `<p>An experiment, not the live app: a snapshot from ${mt(D.made, { weekday: "long", month: "long", day: "numeric", hour: "numeric", minute: "2-digit" })} that doesn't update. <a href="#thinking">What changed in this round</a></p>
    <p>Storm track, total snow and flow maps: ECMWF open data (CC BY 4.0), the 9 km fields by way of <a href="https://open-meteo.com/">Open-Meteo</a>, changed by us: averaged, smoothed or turned into snow, cropped and drawn. Utah snow ratio: <a href="https://doi.org/10.1175/WAF-D-24-0233.1">Veals and others, 2025</a>. The AI ensemble is ECMWF's AIFS. Normals: NOAA PSL. Snow map: NOAA National Blend of Models. Ensembles: Open-Meteo (CC BY 4.0). Utah Snow Ensemble and the hourly chart: University of Utah. Ski-day weather and alerts: National Weather Service. Avalanche danger: avalanche.org. Terrain: AWS Terrain Tiles. Mountain pictures: drawn by us from USGS 3DEP terrain. Lines: Natural Earth. Resort boundaries: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, via OpenSkiMap.</p><p>A personal forecast, not an avalanche or road-safety product.</p>`;
    addEventListener("hashchange", route);
    document.fonts?.ready.then(redraw);
    route();
  } catch (e) {
    console.error(e);
    $("#main").innerHTML = `<p class="loading">The forecast didn't load.</p>`;
  }
})();
