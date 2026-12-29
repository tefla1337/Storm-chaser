/* Storm Chaser v2 (experimental): the pages. One path from broad to specific: the West, then a storm, then a mountain, then the models.
   What changes a decision is open on the page. The charts, tables and maps are the live app's own (charts.js). */
"use strict";
/* slug: the page's address. pic: the drawn mountain. x: which part of the picture a narrow screen keeps. In the order of the tables: trips first, then the drive from Denver. */
const MTN = {
  CLN: { slug: "alta", pic: "altabird", x: 86, region: "utah" },
  JHRV: { slug: "jackson", pic: "jackson", x: 50, region: "wyoming" },
  STORM: { slug: "steamboat", pic: "steamboat", x: 46, region: "colorado" },
  CABTP: { slug: "winter-park", pic: "winterpark", x: 22, region: "colorado" },
  CO070: { slug: "copper", pic: "copper", x: 68, region: "colorado" },
  SCEC2: { slug: "a-basin", pic: "abasin", x: 18, region: "colorado" },
  SMASS: { slug: "highlands", pic: "highlands", x: 82, region: "colorado" },
};
const SITES = Object.keys(MTN),
  mean = (v) => v.reduce((a, b) => a + b, 0) / v.length,
  days2 = (a, b) => (a === b ? md(a) : `${md(a)}–${day(a).getMonth() === day(b).getMonth() ? num(b) : md(b)}`),
  weekend = (d) => [0, 6].includes(day(d).getDay()),
  FELLSTEP = [1, 3, 6, 10, 15, 20], // the member table's colors, s1 to s6: a color means the same amount of snow on every page
  stepOfSnow = (v) => `s${FELLSTEP.filter((x) => x <= v).length}`;
let STORMS = [],
  SEASON = null,
  ALTA = null, // Alta's past storms, from alta.json
  PLUME = null, // the three ensembles, once radar.json is in (farOut)
  FARWORD = null; // the mornings past the end of NBM in a word: active, around average or quiet (far-words.json, pipeline/app_far.py)

/* ---- the storms (pipeline/storms.py): our numbers that share mornings, with the update's few words for each ---- */
/* The days a storm's snow falls on, for its name (Aybars, Dec 28: named by its morning reports it read a day late). Added up over the mountains: what the reports hold,
   then our own number for the mornings still to come, over its days and nights as the boxes show them (split, day_split.py), or evenly where it has no split.
   Days at the ends are left out while they hold under 15% of the snow together: 1" on Friday before 13" on Saturday is a Saturday storm. With no snow in any of it,
   every day it could fall on. A day runs from 5 am to 5 am, like the reports. */
function fallsOn(s) {
  const by = {},
    seen = new Set(), // a mountain's morning counts once, though two of its numbers can be in one storm
    add = (d, v) => (by[d] = (by[d] || 0) + v);
  for (const { site, call: k } of s.calls) {
    const told = new Map(D.sites[site].fell.days.filter((x) => x.in != null).map((x) => [x.d, x.in])),
      left = [];
    for (let m = k.last; m >= s.from; m = plus(m, -1)) {
      if (told.has(m)) seen.has(site + m) || add(plus(m, -1), told.get(m));
      else if (m >= k.first) left.push(plus(m, -1));
      seen.add(site + m);
    }
    if (k.split?.length) k.split.forEach((p) => left.includes(mtDay(p.at)) && add(mtDay(p.at), p.in));
    else for (const d of left) add(d, (stillToCome(k) ?? k.ml) / left.length);
  }
  let a = s.starts,
    b = plus(s.to, -1),
    spare = 0.15 * Object.values(by).reduce((p, q) => p + q, 0);
  while (spare > 0 && a < b) {
    const [p, q] = [by[a] || 0, by[b] || 0];
    if (Math.min(p, q) >= spare) break;
    spare -= Math.min(p, q);
    p <= q ? (a = plus(a, 1)) : (b = plus(b, -1));
  }
  return [a, b];
}
function findStorms() {
  STORMS = ((OLD || D).storms || []).map((s) => ({
    ...s,
    words: s,
    first: s.first,
    last: s.last,
    id: `storm-${s.first.slice(5)}`,
    starts: plus(s.from, -1), // it starts falling the day before its first report
    calls: s.sites
      .flatMap((c) => D.sites[c].calls.filter((k) => k.first <= s.to && k.last >= s.from).map((k) => ({ site: c, call: k, first: k.first, last: k.last })))
      .filter((k) => !(OLD || D).storms.some((o) => o !== s && o.sites.includes(k.site) && shared(k, o) > shared(k, s)))
      .sort((a, b) => b.call.ml - a.call.ml),
  }));
  for (const s of STORMS) {
    s.falls = fallsOn(s);
    s.name ||= `${s.falls[0] === s.falls[1] ? fullDay(s.falls[0]) : days1(s.falls)} storm`;
  }
  for (const s of STORMS.filter((s) => STORMS.some((o) => o !== s && o.name === s.name))) s.name += `, ${days2(...s.falls)}`; // the same days a week later
}
const days1 = ([a, b]) => (a === b ? wd(a) : `${wd(a)}–${wd(b)}`);
/* "Falls Wed to Thu night", and which of those days hold most of it where they aren't all of them. */
const whenFalls = (s) => {
  const [a, b] = [s.starts, plus(s.to, -1)],
    [c, d] = s.falls;
  return `Falls ${a === b ? `${wd(a)} and ${wd(a)} night` : `${wd(a)} to ${wd(b)} night`}${c === a && d === b ? "" : `, most of it ${c === d ? wd(c) : `${wd(c)}${plus(c, 1) === d ? " and " : " to "}${wd(d)}`}`}.`;
};
/* How many mornings two spans have in common. */
const shared = (a, b) => Math.max(0, (Math.min(day(a.last), day(b.last)) - Math.max(day(a.first), day(b.first))) / 864e5 + 1);
/* The places with 3" or more on NBM in these mornings and no number of ours there. */
const unsaid = (s) => SITES.filter((c) => !s.calls.some((k) => k.site === c) && over(c, "nbm", s.from, s.to) >= 3);
/* One model's snow at one place over these mornings; null when one of them is missing. */
function over(c, model, first, last) {
  let sum = 0;
  for (let d = first; d <= last; d = plus(d, 1)) {
    const v = D.sites[c].mornings.find((m) => m.d === d)?.[model];
    if (v == null) return null;
    sum += v;
  }
  return sum;
}
/* The first morning still to come: today's before noon, else tomorrow's. */
const firstMorning = () => (mtHour(D.made) < 12 ? D.today : plus(D.today, 1));

/* The next 15 mornings at one mountain. v: new snow on that morning's 5 am report. ours: our own number, split over its mornings and rounded so that
   they add up to it. fell: this morning's own report, once it is in. Else NBM, else (Alta and Jackson only) the average of the European and American ensembles, else nothing but the chance of snow. */
function line(c) {
  const s = D.sites[c],
    ours = {};
  for (const k of s.calls) {
    const mine = {};
    for (let d = k.first; d <= k.last; d = plus(d, 1)) mine[d] = { in: 0, k };
    /* A storm partly on the ground: only what day_split.left() still has to come. With a report missing it can't say, so the mornings are left to the models. */
    if (k.left?.gap) continue;
    const pieces = k.left ? k.left.split || [] : k.split || [],
      total = k.left ? pieces.reduce((t, x) => t + x.in, 0) : k.ml;
    /* no split: one morning takes it all, several can't be told apart, so those are left to the models too */
    if (!k.left && !pieces.length) {
      if (k.first !== k.last) continue;
      mine[k.first].in = total;
    }
    for (const x of pieces) {
      const o = mine[plus(mtDay(x.at), 1)];
      if (o) o.in += x.in;
    }
    const v = Object.values(mine),
      unit = total % 1 ? 0.5 : 1;
    let left = Math.round((total - v.reduce((t, o) => t + (o.v = Math.floor(o.in / unit) * unit), 0)) / unit);
    for (const o of [...v].sort((a, b) => b.in - b.v - (a.in - a.v))) if (left-- > 0) o.v += unit;
    for (const [d, o] of Object.entries(mine)) ours[d] ??= o;
  }
  const start = firstMorning(),
    t = PLUME?.runs[0];
  return Array.from({ length: 15 }, (_, i) => {
    const d = plus(start, i),
      told = d === D.today ? s.fell.days.find((x) => x.d === d) : null;
    if (told) return { d, v: told.in, src: "fell", wet: null };
    const nbm = s.mornings.find((m) => m.d === d)?.nbm,
      odds = Object.values(s.wet || {})
        .map((v) => v[plus(d, -1)])
        .filter((v) => v != null),
      wet = odds.length > 1 ? mean(odds) : null,
      ens = PLUME?.PLACE[c] && PLUME.over(t, d, d) ? mean(PLUME.MIX.map((n) => PLUME.mid(n, t, c))) : null;
    return ours[d] ? { d, v: ours[d].v, src: "ours", call: ours[d].k, wet } : { d, v: nbm ?? ens, src: nbm != null ? "nbm" : ens != null ? "ens" : null, wet };
  });
}
/* How a morning's box is drawn, by where its number is from. */
const look = (x) => (x.src === "ours" || x.src === "fell" ? x.src : "theirs");
/* One morning of that line: the number every other place on the page shows for it. */
const coming = (c, d) => line(c).find((x) => x.d === d && x.v != null);
/* The biggest of some mornings, [{d, v}]: one, or two when they are within an inch of each other and close in size too. None when there is no such day. */
function biggest(days) {
  const top = Math.max(0, ...days.map((x) => x.v)),
    near = days.filter((x) => x.v >= top - 1 && x.v >= top * 0.75);
  return top >= 1 && near.length < 3 ? near : [];
}
const saidBig = (B, name) => (B.length > 1 && B[0].v !== B[1].v ? B.map((x) => `${name(x.d)}, ${g(x.v)}"`).join(", and ") : `${B.map((x) => name(x.d)).join(" and ")}, ${g(B[0].v)}"${B.length > 1 ? " each" : ""}`);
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
/* Every mountain down, every morning across. On a phone the name stands over its own row, so that all 15 fit without scrolling. */
function matrix() {
  const start = firstMorning(),
    dates = Array.from({ length: 15 }, (_, i) => plus(start, i)),
    at = (d) => dates.indexOf(d);
  const braces = STORMS.map((s) => [s, Math.max(0, at(s.first)), at(s.last)])
    .filter(([s, , b]) => b >= 0 || (s.last > dates.at(-1) && s.first <= dates.at(-1)))
    .map(([s, a, b]) => `<a class="brace" href="#${s.id}" style="--a:${a};--b:${b < 0 ? 14 : b}"><span class="full">${esc(s.name)}</span><span class="tiny"><small>falls</small>${days1(s.falls)}</span></a>`)
    .join("");
  const cell = (c) => (x) => {
    const why =
      x.src === "fell"
        ? c === "SMASS"
          ? "Reported at Snowmass this morning"
          : "Reported this morning"
        : x.src === "ours"
        ? `Our number: ${g(x.call.ml)}" over ${esc(x.call.dates)}`
        : x.src === "nbm"
          ? "NBM. We have no number of our own for this morning"
          : x.src === "ens"
            ? "Average of the European and American ensembles, too far out for NBM"
            : "Too far out for an amount here",
      tip = `<b>${esc(D.sites[c].name)}, ${wd(x.d)} ${md(x.d)} report</b>${x.v == null ? "" : `${x.src === "fell" ? `${g(x.v)}"` : x.v < 0.5 ? "Little or none" : `About ${g(Math.round(x.v * 2) / 2)}"`}<br>`}${why}${x.wet == null ? "" : `<br>${Math.round(x.wet)}% of model runs have snow or rain the day before`}`,
      n = x.v == null ? 0 : x.src === "ours" ? x.v : Math.round(x.v);
    if (x.v == null)
      return `<span class="mc odd" data-tip="${esc(tip)}">${x.wet == null ? "" : `<i style="--h:${Math.round(x.wet)}%"></i>${x.wet >= 15 ? `<small>${Math.round(x.wet)}%</small>` : ""}`}</span>`;
    return `<span class="mc ${look(x)} ${n && x.src !== "fell" ? stepOfSnow(n) : "s0"}" data-tip="${esc(tip)}">${g(n)}<u>"</u></span>`;
  };
  /* The mornings past the end of NBM in a word, and what is behind it opened under the mountain's row by a tap, never a box floating over it (Aybars, Dec 27 2026: no inches in Colorado,
     "just keeping it descriptive"; Alta and Jackson keep each morning's inches under the word). Real buttons, since an iPhone may pass on no tap from a plain box. Returns [the box, what it opens] */
  const told = (c, xs, f) => {
    const id = `far-${MTN[c].slug}`,
      say = f.say || { snowier: "Active", "about usual": "Around average", quieter: "Quiet" }[f.word],
      came = { snowier: "After this word, more than the usual fell about 2 times in 3 in past winters. Any time, it's about 4 in 10.", quieter: "After this word, less than the usual fell about 5 times in 6 in past winters. Any time, it's about 6 in 10." }[f.word],
      /* each ensemble in inches beside the average (Aybars, Dec 27 2026): at Alta and Jackson the two that the boxes above are the middle of, in Colorado its share of its own usual snow, put on the mountain's average */
      by = f.by ? Object.entries(f.by).map(([m, v]) => [m, v * f.avg]) : PLUME.MIX.map((m) => [m, xs.reduce((t, x) => t + (PLUME.over(PLUME.runs[0], x.d, x.d), PLUME.mid(m, PLUME.runs[0], c)), 0)]),
      inches = (v) => (v < 0.75 ? "under 1" : g(Math.round(v))) + '"',
      why = f.why ? [f.avg ? f.why[0].replace(/^[^.]*\.\s*/, "") : f.why[0], ...f.why.slice(1)].filter(Boolean) : [f.leans && f.leans.replace(/^The snow leans/, "Against what is usual for those dates, the snow leans"), came, "Inches this far out, added up over a whole winter, have run as much as two thirds too high or a third too low."].filter(Boolean), // the bars say the first sentence, in inches
      tap = (cls, style = "") => `<button type="button" class="${cls} ${f.word === "about usual" ? "" : f.word}"${style} aria-expanded="false" aria-controls="${id}"><b>${say}${f.lean ? ` <small>leans ${f.lean}</small>` : ""}</b></button>`, // which part of these mornings does better against its own usual, at Alta and Jackson (Aybars, Dec 27 2026)
      span = `grid-column:span ${xs.length}`,
      top = Math.max(f.avg, ...by.map(([, v]) => v)),
      bar = ([m, v], i) => `<dt>${m}</dt><dd${i ? "" : ' class="avg"'}><i style="width:${(v / top) * 78}%"></i><b>${inches(v)}</b></dd>`,
      bars = !f.avg ? "" : `<div><dl>${[["Average", f.avg], ...by].map(bar).join("")}</dl><p class="small">Average is the last six winters at this time of year${c === "SMASS" ? ", at Snowmass's stake" : ""}. ${f.by ? "Both ensembles make too little snow here, so each is scaled up by what it usually misses. That's rough: over a whole winter it came out as much as half too high or a quarter too low." : "The boxes above are the middle of the two ensembles."}</p></div>`;
    return [
      f.why ? tap("mc farsay", ` style="${span}"`) : `<span class="farover" style="${span};--n:${xs.length}">${tap("farsay")}${xs.map(cell(c)).join("")}</span>`,
      `<div class="farwhy" id="${id}" hidden><h3>${say}: ${esc(D.sites[c].name)}, ${md(xs[0].d)} to ${num(xs.at(-1).d)}</h3><div>${bars}<div>${why.map((t) => `<p>${esc(t)}</p>`).join("")}</div></div></div>`,
    ];
  };
  const rows = SITES.map((c) => {
    const L = line(c),
      /* from the first morning that only the ensembles reach, to the last one the word covers */
      open = L.findIndex((x, i) => i && (x.src === "ens" || (x.v == null && FARWORD?.places[c]?.[x.d]?.why)) && L.slice(i).every((y) => y.src === "ens" || y.src == null)), // after noon the strip runs a morning past the ensembles
      said = open > 0 && FARWORD?.places[c]?.[L[open].d],
      end = said ? L.filter((x) => x.d <= said.to).length : 0,
      [box, why] = said ? told(c, L.slice(open, end), said) : [],
      k = L.filter((x) => x.src === "ours"),
      sum = k.reduce((t, x) => t + x.v, 0);
    return `<a class="mr" href="#${MTN[c].slug}"><b>${c === "CLN" ? "Alta/Snowbird" : esc(D.sites[c].name)}</b><small>${sum ? `Ours: ${g(sum)}" more by ${md(k.at(-1).d)}` : k.length ? "Ours: nothing more" : "No number of ours yet"}</small></a>${said ? L.slice(0, open).map(cell(c)).join("") + box + L.slice(end).map(cell(c)).join("") + why : L.map(cell(c)).join("")}`;
  }).join("");
  return `<div class="matrix"><span class="mr none"></span>${braces}<span class="mr none dates"></span>${dates.map((d) => `<span class="md${weekend(d) ? " we" : ""}">${wd(d)[0]}<s>${wd(d).slice(1)}</s><b>${num(d)}</b></span>`).join("")}${rows}</div>
  <p class="mkey"><span><i class="mc ours s3">8<u>"</u></i>Our number</span><span><i class="mc theirs s3">8<u>"</u></i>Models only</span>${SITES.some((c) => line(c)[0].src === "fell") ? '<span><i class="mc fell">4<u>"</u></i>On this morning\'s report</span>' : ""}${/<i style="--h/.test(rows) ? '<span><i class="mc odd"><i style="--h:60%"></i></i>Share of model runs with snow or rain that day, where we have no inches. A fuller box is likelier</span>' : ""}${/mc farsay/.test(rows) ? '<span class="wide"><i class="mc farsay"><b>Quiet</b></i>Too far out for a number each morning in Colorado: those mornings together, against what is usual. Tap it for what the models are showing</span>' : ""}</p>${whereInchesStop()}`;
}
/* Why the inches run further out at Alta and Jackson than in Colorado: it is which models we read there, not how sure they are. */
function whereInchesStop() {
  const last = (c, src) => line(c).filter((x) => (src ? x.src === src : x.v != null)).at(-1)?.d,
    co = SITES.filter((c) => MTN[c].region === "colorado").map((c) => last(c)).sort().at(-1),
    far = ["CLN", "JHRV"].filter((c) => last(c, "ens")).map((c) => last(c)).sort().at(-1);
  if (!co || !far || far <= co) return "";
  if (Object.values(FARWORD?.places || {}).some((x) => Object.values(x).some((y) => y.why)))
    return `<p class="note"><b>Why Colorado gets a word after ${md(co)}.</b> NBM ends there, and only the European and American ensembles are left. They're too rough there for a number on each morning, so those mornings get one word together: is this run showing more or less than the same two ensembles usually do that far ahead? Tap it to see both beside the average.</p>`;
  return `<p class="note"><b>Why Colorado's inches stop at ${md(co)} and Alta's and Jackson's go to ${md(far)}.</b> It isn't about how sure the models are; there's no percentage they have to reach. NBM is where the inches come from when we have no number of our own, and it ends at ${md(co)}. Past that only the European and American ensembles are left, and they make far too little snow in the mountains until they're corrected to a resort's own snow stake. We've done that at Alta and Jackson and not yet in Colorado, so there you get the share of model runs instead of an amount we couldn't stand behind.</p>`;
}

/* ---- Ahead ---- */
/* The update's words on what changed. A second look that rewrites nothing still carries the words of the update before it, about numbers that moved then: those are left out. */
const whyChanged = () => (D.overview.changed && D.overview.changed !== D.updates?.earlier?.[0]?.overview?.changed ? D.overview.changed : "");
/* A storm's calls with something still to come, and what the reports hold where it is over or our number says no more is coming. */
const over1 = (k) => !!k.last && (k.last < firstMorning() || (stillToCome(k) != null && !stillToCome(k))),
  ended = (s) =>
    s.calls
      .filter((k) => over1(k.call))
      .map((k) => {
        const b = k.call.before || k.call,
          told = D.sites[k.site].fell.days.filter((x) => x.in != null && x.d >= b.first && x.d <= b.last),
          got = told.reduce((t, x) => t + x.in, 0),
          due = Math.round((day(b.last < asOf() ? b.last : asOf()) - day(b.first)) / 864e5) + 1; // round: the clocks change in November
        return { site: k.site, ml: b.ml, fell: !told.length ? "no report" : `${told.length < due ? "at least " : ""}${g(Math.round(got))}"` }; // a missing morning is not 0"

      });
const topAll = () => topOf(Math.max(...STORMS.flatMap((s) => s.calls.map((k) => k.call.hi)), 4));
/* "~9"" reads "about 9"" on the page. */
const tidy = (s) => s.replace(/(^|\s)~(?=\d)/g, (_, a, i) => `${a}${i ? "about" : "About"} `);
const fullDay = (d) => day(d).toLocaleDateString("en-US", { weekday: "long" });
const howMany = (n) => ["none", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"][n] || n;
/* The updates sort trips into tiers, a word that means nothing on the page: say what each one is. */
const TIERS = { 1: "longer trip", 2: "short chase", 3: "day trip" };
const plainly = (x) => (typeof x === "string" ? x.replace(/ \((?:under|see|in) (?:Utah|Colorado|Wyoming)\)|[;,] the next 15 days section has more/g, "").replace(/\bTier ([123])\b( trip\b)?/g, (_, n) => TIERS[n]) : Array.isArray(x) ? x.map(plainly) : x && typeof x === "object" ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, plainly(v)])) : x);
/* The update's "Ahead" rows (app.json brief.rows) with their days and places read out of "Thu 12/31 – Sun 1/3" and "Alta, or Jackson".
   open: a trip with paragraphs, still being weighed. Under a SKIP they are its second opinion alone, which stays until the trip is settled (pipeline/SCAN.md, "The second opinion"). */
const WHEREIS = { CLN: /alta|snowbird/i, JHRV: /jackson/i, STORM: /steamboat/i, CABTP: /winter park/i, CO070: /copper/i, SCEC2: /a-basin|arapahoe/i, SMASS: /snowmass|aspen|highlands/i };
function ahead() {
  const near = ([, m, d]) => {
    const y = +asOf().slice(0, 4),
      iso = (n) => `${y + n}-${m.padStart(2, "0")}-${d.padStart(2, "0")}`;
    return [-1, 0, 1].map(iso).sort((a, b) => Math.abs(day(a) - day(asOf())) - Math.abs(day(b) - day(asOf())))[0];
  };
  return (D.brief.rows || [])
    .filter((x) => x.when)
    .map((x) => {
      const days = [...x.when.matchAll(/(\d{1,2})\/(\d{1,2})/g)].map(near);
      return { ...x, first: days[0], last: days.at(-1), sites: Object.keys(WHEREIS).filter((c) => WHEREIS[c].test(x.where)), take: x.take || [x.shoes, x.for, x.against].filter(Boolean), open: !!(x.take?.length || x.for || x.against || x.shoes) };
    })
    .filter((x) => x.first && !(x.call === "SKIP" && x.first <= asOf())); // a trip passed over is no decision any more once its days have begun
}
/* Each storm still ahead with our number everywhere it snows. On Home, and on the storm chasing page (story.js). */
function stormList() {
  const top = topAll(),
    over = [],
    storms = STORMS.map((s) => {
      const open = unsaid(s).map((c) => D.sites[c].name),
        coming1 = s.calls.filter((k) => !over1(k.call)),
        most = coming1.filter((k) => k.call.ml >= 3),
        big = most.length ? most : coming1.slice(0, 1),
        rest = coming1.filter((k) => !big.includes(k)),
        done = ended(s);
      /* one that is over everywhere is a line at the end, not a heading over nothing */
      if (!coming1.length && !open.length) return void (done.length && over.push(`<b>${esc(s.name)}:</b> ${listed(done.map((x, i) => `${esc(graded(x.site))} ${x.fell} (${i ? "" : "we had said "}${g(x.ml)}")`))}`));
      return `<article class="st" id="at-${s.id}"><div class="words"><h3><a href="#${s.id}">${esc(s.name)}</a></h3><p class="when">${whenFalls(s)} On the ${days2(s.from, s.to)} reports.</p>
      ${markdown(s.say || "")}${kinds(s)}
      <a class="btn" href="#${s.id}">Models, map and skiing</a></div>
      <div class="rows">${big.map((k) => row(k.site, k.call, top, [], true)).join("")}${rest.length ? `<p class="small open"><b>Less than 3":</b> ${rest.map((k) => `${esc(D.sites[k.site].name)} ${g(k.call.ml)}"${k.call.left?.got > k.call.ml ? ` (${g(k.call.left.got)}" already reported${k.site === "SMASS" ? " at Snowmass" : ""})` : ""}`).join(", ")}.</p>` : ""}${done.length ? `<p class="small open"><b>${coming1.length ? "Finished elsewhere" : "Finished"}, by the reports:</b> ${listed(done.map((x, i) => `${esc(graded(x.site))} ${x.fell} (${i ? "" : "we had said "}${g(x.ml)}")`))}.</p>` : ""}${open.length ? `<p class="small open"><b>No number from us yet:</b> ${esc(open.join(", "))}. NBM has 3" or more there.</p>` : ""}</div></article>`;
    }).join("");
  return `<section class="band"><h2>Storm by storm</h2><p class="sub">Our numbers for each storm, all on one scale. <span class="kk"><span class="k m"></span> Most likely</span> <span class="kk"><span class="k b"></span> Likely</span> <span class="kk"><span class="k w"></span> Possible</span> A thin line every ${stepOf(top)}", from 0" on the left.</p>${storms || "<p>No storm with a number of ours right now.</p>"}${over.length ? `<p class="small open">Finished, by the reports. ${over.join(". ")}.</p>` : ""}</section>`;
}
/* Home: the story that moves the map. If story.js didn't come or can't draw this update, today's page stands in. */
function home() {
  try {
    return STORY.home();
  } catch (e) {
    console.warn("story.js:", e);
    return plainHome();
  }
}
function plainHome() {
  const O = D.overview,
    rows = ahead(),
    trips = rows.filter((x) => x.open),
    top = topAll();
  const to = (x) => (x.open ? ((n) => `choice${n}" data-jump="choice${n}`)(trips.indexOf(x) || "") : STORMS.find((s) => shared(s, x)) && x.call !== "SKIP" ? STORMS.map((s) => [shared(s, x), s.id]).sort((a, b) => b[0] - a[0])[0][1] : x.sites[0] ? MTN[x.sites[0]].slug : "mountains"),
    dec = rows.length
      ? `<div class="todo">${rows
          .map((x) => {
            const [first] = sentence(tidy(x.text)),
              ask = x.decide || (x.text.match(/[^.;]*\b(?:decide|Decide)\b[^.;]*(?=[.;]|$)/) || [""])[0].trim();
            return `<a href="#${to(x)}">${x.call ? `<span class="sign ${x.call}">${x.call}</span>` : `<span class="sign none">Later</span>`}<span><small>${esc(x.when)}${x.tier ? `, ${esc(x.tier)}` : ""}</small><b>${esc(x.where)}</b><span>${inline(cap(x.call === "SKIP" || !ask ? first : ask.replace(/^.*?(?=\bI decide\b|\bDecide\b)/, "").replace(/, beside.*$/, "") + (/[.]$/.test(ask) ? "" : ".")))}</span>${x.take.length ? `<span class="lean">${inline(sentence(x.take[0])[0])}</span>` : ""}</span></a>`;
          })
          .join("")}</div>`
      : `<div class="calls">${Object.keys(D.regions)
          .flatMap((r) => (calls(r).length ? calls(r) : [undefined]).map((c) => [r, c, callText(r, c)]))
          .map(([r, c, [a, b]]) => `<div>${sign(c)}<span><b>${esc(D.regions[r].name)}: ${esc(a)}</b><small>${esc(b)}</small></span></div>`)
          .join("")}</div>`;
  const long = (O.long || "").split(/\n\s*\n/);
  return `<section class="band hero2 top"><h1>Where things stand</h1>
    <div class="a story">${versions(0)}${oldWords()}${looked()}${markdown(O.overall)}<p class="small">${cap(written())}. The maps and tables run to ${mt(D.made, { hour: "numeric", minute: "2-digit" })}.${D.sample === true && !OLD ? " This longer version is a sample of how the update could read." : ""}</p></div>
    <div class="b">${flowMap("flow-s", ["track", "shape"])}<div class="next"><h2>Decisions ahead</h2>${dec}</div></div></section>
  <section class="band panel" id="days15"><h2>The next 15 mornings</h2><p class="sub">Inches of new snow on each morning's 5 am report, so Saturday's column is what falls from Friday morning on. Storms are named for the days the snow falls, one day before their columns. Highlands uses our Snowmass number. Tap a storm or a mountain to go further in.</p>${matrix()}</section>
  ${changedTable()}
  ${trips.map(trip).join("")}
  ${stormList()}
  ${
    long.length > 1
      ? `<section class="band panel"><h2>Why, and what comes after</h2><div class="cols">${markdown(long.join("\n\n"))}</div><p class="row"><a class="btn" href="#x-maps">See it on the maps</a><a class="btn" href="#x-snow">15 days of snow, member by member</a></p></section>`
      : ""
  }`;
}
/* ---- a shorter front page to hold against today's (design audit, Dec 27): the answer, the 15 mornings, then the story. Everything cut from it is one tap away, the case for the trip on a page
   of its own. To take it out: this block, its two routes, versions() in home() and "the shorter front page" in v2.css. ---- */
const versions = (on) => !D.sample ? "" : `<p class="versions"><span>Compare:</span><a class="chip" href="#home"${on ? "" : ' aria-current="page"'}>Today's</a><a class="chip" href="#short"${on ? ' aria-current="page"' : ""}>Shorter</a></p>`;
function shortHome() {
  const O = D.overview,
    rows = ahead(),
    x = rows.find((x) => x.open && x.call !== "SKIP"),
    sum = (c, a, b) => line(c).filter((m) => m.d >= a && m.d <= b && m.src === "ours").reduce((t, m) => t + m.v, 0);
  let top;
  if (x) {
    const from = firstMorning() > x.first ? firstMorning() : x.first,
      to = plus(x.last, 1), // the morning after the trip too, as the case for it counts them
      home = SITES.filter((c) => MTN[c].region === "colorado").map((c) => [c, sum(c, from, to), Math.max(0, ...D.sites[c].calls.filter((k) => k.first >= from).map((k) => k.ml))]).sort((p, q) => q[1] - p[1] || q[2] - p[2])[0],
      pick = (c, v, n) => `<a href="#${MTN[c].slug}"><b>${v ? `${g(v)}"` : "–"}</b><span>${n}</span></a>`,
      away = x.sites.filter((c) => MTN[c].region !== "colorado").map((c) => pick(c, sum(c, from, to), c === "CLN" ? "Alta" : esc(D.sites[c].name)));
    top = `<p class="due">${x.call ? `<span class="sign ${x.call}">${x.call}</span>` : ""}<span>${esc(x.when)}${x.decide ? `<b>${inline(cap(x.decide.replace(/[.]$/, "")))}</b>` : ""}</span></p>
    <h1>${inline(sentence(x.take[0] || tidy(x.text))[0])}</h1>
    <div class="picks">${away.join("")}${away.length ? pick(home[0], home[1], `Stay home, ${esc(D.sites[home[0]].name)}`) : ""}</div>
    <p class="small">Our inches on the ${days2(from, to)} morning reports.</p><p class="row"><a class="btn" href="#trip">The whole case, both ways</a></p>`;
  } else top = `<h1>${inline(O.headline || "Where things stand")}</h1>`;
  const later = rows.filter((r) => r !== x),
    changed = changedTable(),
    long = (O.long || "").trim();
  return `<section class="band top short">${versions(1)}${oldWords()}${top}${later.length ? `<ul class="then">${later.map((r) => `<li><b>${esc(r.where)}, ${esc(r.when)}.</b> ${inline(sentence(tidy(r.text))[0])}</li>`).join("")}</ul>` : ""}</section>
  <section class="band panel" id="days15"><h2>The next 15 mornings</h2><p class="sub">New snow on each morning's 5 am report. Storms are named for the days the snow falls, one day before their columns. Tap a storm or a mountain to go further in.</p>${matrix().replace(whereInchesStop(), (x) => (x ? `<details><summary>Why Colorado's inches stop first</summary>${x}</details>` : ""))}</section>
  <section class="band two"><div class="story"><h2>Where things stand</h2>${looked()}${markdown(O.overall)}<p class="small">${cap(written())}.</p><p class="row"><a class="btn" href="#x-maps">Watch it on the maps</a></p></div>
  <div><h2>Storm by storm</h2><div class="todo">${STORMS.map((s) => {
    const live = s.calls.filter((k) => !over1(k.call)),
      k = (live.some((k) => k.call.ml >= 3) ? live.filter((k) => k.call.ml >= 3) : live).slice(0, 3);
    return `<a href="#${s.id}"><span class="most">${k[0] ? `${g(stillToCome(k[0].call) ?? k[0].call.ml)}"` : "–"}</span><span><small>${days2(s.from, s.to)} reports</small><b>${esc(s.name)}</b><span>${k.map((k) => `${esc(D.sites[k.site].name)} ${g(stillToCome(k.call) ?? k.call.ml)}"${stillToCome(k.call) == null ? "" : " more"}`).join(", ") || "Finished"}</span></span></a>`;
  }).join("")}</div>${whyChanged() ? `<h2 class="gap">What changed</h2><div class="md">${markdown(whyChanged())}</div>` : ""}</div></section>
  ${changed || long ? `<section class="band folds">${changed ? `<details><summary>Every number that moved</summary>${changed.replace(/<h2>[\s\S]*?<\/h2>/, "").replace(' id="changed"', "")}</details>` : ""}${long ? `<details><summary>Why, and what comes after</summary><div class="cols">${markdown(long)}</div></details>` : ""}</section>` : ""}`;
}
function tripPage() {
  const L = ahead().filter((x) => x.open);
  return L.length ? L.map(trip).join("").replace("<h2>", '<h2 role="heading" aria-level="1">') /* the page's own title, at the size it has on Home */ : `<section class="band head"><h1>No trip on the table</h1><p class="lead">When one is, the whole case for it is here.</p></section>`;
}
/* What moved between the last two written updates: our calls and our snow numbers (save_update.py), one row each, sorted by storm. */
/* Up or down by so much. The same blue for more and brown for less as the maps that show a change. */
const moved = (d) =>
  `<span class="move ${d > 0 ? "up" : "down"}"><i><svg viewBox="0 0 16 16" aria-hidden="true"><path d="${d > 0 ? "M8 13.5V3M3.2 7.6L8 2.8l4.8 4.8" : "M8 2.5V13M3.2 8.4L8 13.2l4.8-4.8"}"/></svg></i><span><b>${g(Math.abs(d))}"</b> ${d > 0 ? "more" : "less"}</span></span>`;
/* Our calls that changed, a line each */
const callMoves = (c) =>
  (c?.calls || []).map(({ region, now, was }) => {
    const x = now || was;
    return `<li>${now ? sign(now) : `<span class="sign none">Off</span>`}<span>${now && !was ? "New: " : ""}<b>${esc(x.site ? code(x.site) : D.regions[region].name)}, ${esc(range(x.from, x.to))}</b>${was && now ? `, was ${esc(was.call)}${was.call === now.call ? ` for ${esc(range(was.from, was.to))}` : ""}` : now ? "" : `, was ${esc(was.call)}`}${now?.best ? `. Best day looks like ${fullDay(now.best)}` : ""}.</span></li>`;
  });
function changedTable() {
  if (OLD) return "";
  const c = D.updates?.changed,
    why = whyChanged();
  if (!c && !why) return newerRuns(SITES) && `<section class="band">${newerRuns(SITES)}</section>`;
  const span = (b) => `${g(b[0])}–${g(b[1])}"`,
    mornings = (k) => esc(k.dates.replace(/ morning reports?$/, "")),
    by = {};
  for (const { site, now, was } of c?.numbers || [])
    for (const k of now.length ? now : was) {
      const old = now.length ? was.find((x) => shared(x, k)) : k,
        s = STORMS.map((x) => [shared({ first: x.from, last: x.to }, k), x]).sort((p, q) => q[0] - p[0])[0],
        d = now.length && old ? k.ml - old.ml : null,
        same = old && old.first === k.first && old.last === k.last,
        fresh = k.rest && old && !old.rest; // its storm began since: a number for what is left, beside the whole storm's
      /* a storm already falling loses its mornings one by one: the number shrank only because of that */
      if (old && !same && !fresh && old.last === k.last && k.first > old.first) continue;
      (by[s?.[0] ? s[1].name : "Other mornings"] ??= []).push(
        `<tr><td><b>${esc(code(site))}</b></td><td>${mornings(k)}</td><td class="n"><b class="said1">${now.length ? `${g(k.ml)}"` : "None now"}</b>${now.length && k.rest ? "<small>still to come</small>" : ""}</td><td class="n">${old ? `${g(old.ml)}"${same ? "" : `<small>for ${mornings(old)}</small>`}` : '<span class="nil">No number</span>'}</td><td>${!now.length ? "Dropped" : !old ? "First number" : fresh ? "Now only what's still to fall" : !same ? "Other mornings" : d === 0 ? (k.band && old.band ? `Same number, likely range now ${span(k.band)}, was ${span(old.band)}` : "Same number, new range") : moved(d)}</td></tr>`,
      );
    }
  const order = [...STORMS.map((s) => s.name), "Other mornings"].filter((n) => by[n]),
    said = callMoves(c);
  return `<section class="band changes" id="changed"><div class="head2"><h2>What we changed${c ? ` since ${mt(c.since)}` : ""}</h2>${why ? `<div class="md">${markdown(why)}</div>` : ""}${newerRuns(SITES)}${said.length ? `<ul class="newcalls">${said.join("")}</ul>` : ""}</div>
  ${order.length ? `<div><p class="sub">Only the places where our own snow number, or the range around it, moved. Everywhere else it stands as it was.</p><div class="scroll"><table class="tbl moves"><thead><tr><th>Mountain</th><th>Morning reports</th><th class="n">Our number now</th><th class="n">Before</th><th>Change</th></tr></thead>${order.map((n) => `<tbody><tr class="grp"><th colspan="5">${esc(n)}</th></tr>${by[n].join("")}</tbody>`).join("")}</table></div></div>` : `<p class="sub">Nothing. Every snow number and call of ours stands as it was.</p>`}</section>`;
}
/* One line a place on how a storm's snow and wind look, so that a smaller, better one isn't passed over for its size. */
function kinds(s) {
  const first = s.from < firstMorning() ? firstMorning() : s.from,
    L = s.calls.filter((k) => ["CLN", "JHRV"].includes(k.site)).map((k) => [k.site, quality(k.site, first, s.to)]);
  return L.length ? `<p class="sorts">${L.map(([c, q]) => `<span><b>${esc(D.sites[c].name)}</b>${q.slr ? `<i class="q ${q.word}">Snow ${q.slr}:1, ${q.word}</i>` : ""}${q.wind == null ? "" : `<i class="q w${q.wind >= 35 ? " strong" : ""}">Wind to ${q.wind} mph, sustained</i>`}</span>`).join("")}</p>` : "";
}
/* What kind of snow and wind, a day at a time. slr: inches of snow to one of water in that morning's snow, the European and American ensembles together
   (Alta and Jackson only), the same sum and words as the 15-day chart. wind: sustained mph near 10,000 ft at 11 AM, the European ensemble's middle; over
   several days, the windiest. gust: NBM's top gust at the resort between 6 am that day and 6 am the next. */
function quality(c, first, last = first) {
  const s = D.sites[c],
    t = PLUME?.runs[0],
    ok = PLUME?.PLACE[c] && PLUME.over(t, first, last),
    fell = ok ? mean(PLUME.MIX.map((n) => PLUME.mid(n, t, c))) : 0,
    water = ok ? PLUME.wet(t, c) : 0,
    slr = fell >= 0.5 && water > 0 ? Math.round(fell / water) : 0,
    noons = {}; // a day's 11 AM step: a ski day is about 9 to 1
  for (const f of s.flow || []) if (mtDay(f.t) >= first && mtDay(f.t) <= last && mtHour(f.t) >= 9 && mtHour(f.t) <= 13) (noons[mtDay(f.t)] ??= []).push(f.kt[1]);
  const v = Object.values(noons).map(mean),
    wind = v.length ? mph5(Math.max(...v)) : null,
    blows = s.mornings.filter((m) => m.d > first && m.d <= plus(last, 1) && m.gust != null).map((m) => m.gust);
  return { slr, word: !slr ? "" : slr <= 11 ? "dense" : slr >= 15 ? "light" : "medium", wind, gust: blows.length ? Math.round(Math.max(...blows) / 5) * 5 : null };
}
/* A place's days, one a column: new snow, how dense, wind. One day more than the storm or the trip, since the good one is often the day after. */
function tripGrid(c, first, last) {
  const L = line(c).filter((x) => x.d >= first && x.d <= plus(last, 1)),
    Q = L.map((x) => quality(c, x.d)),
    mph = (v, hard) => `<span class="q w${v >= hard ? " strong" : ""}">${v == null ? "–" : `<b>${v}</b>mph`}</span>`;
  return `<div class="trip" style="--n:${L.length}"><span class="l"></span>${L.map((x) => `<span class="dd">${wd(x.d)}<b>${num(x.d)}</b></span>`).join("")}
  <span class="l"><b>New snow</b>on the 5 am report</span>${L.map((x) => `<span class="mc ${look(x)} ${x.src === "fell" ? "s0" : stepOfSnow(Math.round(x.v || 0))}">${x.v >= 0.5 ? `${g(look(x) !== "theirs" ? x.v : Math.round(x.v))}"` : x.v == null ? "–" : '0"'}</span>`).join("")}
  ${Q.some((q) => q.slr) ? `<span class="l"><b>Snow density</b>fluffy or heavy</span>${Q.map((q) => `<span class="q ${q.word}">${q.slr ? `<b>${{ dense: "Heavy", medium: "Medium", light: "Fluffy" }[q.word]}</b>${q.slr}:1` : "–"}</span>`).join("")}` : ""}
  <span class="l"><b>Wind up top</b>near 10,000 ft, 11 AM</span>${Q.map((q) => mph(q.wind, 35)).join("")}
  ${Q.some((q) => q.gust != null) ? `<span class="l"><b>${WIND_AT[c] ? "Gusts, lower down" : "Gusts"}</b>${WIND_AT[c] ? `near ${WIND_AT[c][0]} ft` : "at the resort"}</span>${Q.map((q) => mph(q.gust, 40)).join("")}` : ""}</div>`;
}
const GRIDKEY = `Filled boxes are our number; outlined ones are models only. Density is inches of snow to one inch of water: 11:1 or less skis heavy, 15:1 or more is fluffy, and Alta's usual is 13:1. The wind up top is the European ensemble's sustained speed; the gust is NBM's highest from 6 am to the next 6 am.`;
/* Where on the mountain the two winds are: the height NBM's gust stands for (the NWS cell's own ground), and what 10,000 ft is there. */
const WIND_AT = {
  CLN: ["9,400", "At Alta 10,000 ft is near the top of the lifts, so the wind up top is what you'd feel on the open ridges and traverses. Snowbird's tram goes 1,000 ft higher and can be windier. The gust is for mid-mountain, around 9,400 ft. In the trees and lower down you'd feel much less of either."],
  JHRV: ["7,800", "At Jackson 10,000 ft is just under the top of the tram, so the wind up top is what you'd feel on the tram and in Rendezvous Bowl. The gust is for the lower third of the mountain, around 7,800 ft, so expect stronger ones up high. In the trees you'd feel much less of either."],
};
/* The chase that is open: what we would do, the case both ways, each place's days, where our number comes from, and what Colorado gets on the same days.
   Words: the update's own row (for, against, shoes, decide). Numbers: worked out here from what the rest of the page shows. */
function trip(x, i) {
  const from = firstMorning() > x.first ? firstMorning() : x.first,
    parts = STORMS.filter((s) => shared(s, x)),
    ours = (c, a, b) => line(c).filter((m) => m.d >= a && m.d <= b && m.src === "ours").reduce((t, m) => t + m.v, 0),
    away = x.sites.filter((c) => MTN[c].region !== "colorado"),
    side = (c) => `<div class="side"><h3><a href="#${MTN[c].slug}">${c === "CLN" ? "Alta/Snowbird" : esc(D.sites[c].full || D.sites[c].name)}</a></h3>
      <p class="big"><b>${g(ours(c, from, x.last))}"</b> <span>our number, on the ${days2(from, x.last)} reports</span></p>${tripGrid(c, from, x.last)}${WIND_AT[c] ? `<p class="feel"><b>Where you'd feel the wind.</b> ${WIND_AT[c][1]}</p>` : ""}<p class="row">${ATLAS.doors(c, c === "CLN" ? "Alta" : D.sites[c].name, from, x.last)}</p></div>`;
  return `<section class="band trips" id="choice${i || ""}"><div class="on">${x.call ? `<span class="sign ${x.call}">${x.call}</span>` : `<span class="sign none">Open</span>`}<div><h2>${x.call === "SKIP" ? "Still being weighed" : "The chase on the table"}: ${esc(x.where)}</h2><p>${esc(x.when)}${x.tier ? `, ${esc(x.tier)}` : ""}</p></div></div>
  <div class="take cols">${(x.call === "SKIP" ? [tidy(x.text), ...x.take] : x.take).map((p) => `<p>${inline(cap(p))}</p>`).join("")}${x.decide ? `<p><b>${inline(cap(x.decide))}</b></p>` : ""}</div>
  <div class="pick2">${x.sites.map(side).join("")}</div><p class="small">The last day is the one after the trip, in case the good one is then. ${GRIDKEY}</p>
  ${typeof STORY === "undefined" ? "" : STORY.held(away, x)}
  ${away.length ? `<div class="block"><h3 class="big3">Where our number comes from</h3><div class="pick2 why">${away.map((c) => gap(c, parts, from, x.last)).join("")}</div></div>` : ""}
  ${away.length ? colorado(from, x.last) : ""}
  ${seasons(x)}</section>`;
}
/* Our number beside every model's for the same mornings, storm by storm, and why ours sits where it does. */
function gap(c, parts, from, to) {
  const cols = parts.map((s) => ({ name: days2(s.first < from ? from : s.first, s.last > to ? to : s.last), a: s.first < from ? from : s.first, b: s.last > to ? to : s.last })),
    ours = (a, b) => line(c).filter((m) => m.d >= a && m.d <= b && m.src === "ours").reduce((t, m) => t + m.v, 0),
    MODEL = [["ecmwf", "European"], ["ai", "European AI"], ["gefs", "American"], ["nbm", "NBM"]],
    val = Object.fromEntries(MODEL.map(([k]) => [k, cols.map((p) => over(c, k, p.a, p.b))])),
    mine = cols.map((p) => ours(p.a, p.b)),
    sum = (v) => (v.some((n) => n == null) ? null : v.reduce((p, q) => p + q, 0)),
    all = sum(mine),
    high = MODEL.filter(([k]) => k !== "nbm" && sum(val[k]) != null && sum(val[k]) - all >= Math.max(3, all * 0.15)),
    low = MODEL.filter(([k]) => sum(val[k]) != null && all - sum(val[k]) >= Math.max(3, all * 0.15)),
    euro = val.ecmwf,
    where = euro.every((n) => n != null) ? euro.map((n, i) => [n - mine[i], i]).sort((p, q) => q[0] - p[0])[0] : null,
    base = (i) => (val.ecmwf[i] == null || val.gefs[i] == null ? null : Math.round((val.ecmwf[i] + val.gefs[i]) / 2)),
    old = parts.flatMap((s) => s.calls.filter((k) => k.site === c).map((k) => k.call)),
    list = (v) => (v.length < 2 ? v.join("") : `${v.slice(0, -1).join(", ")} and ${v.at(-1)}`),
    cell = (n) => `<td class="n">${n == null ? "–" : `${Math.round(n)}"`}</td>`;
  let say = "";
  if (!all) return "";
  if (all && high.length && where && where[0] >= 2) {
    const i = where[1],
      place = c === "CLN" ? "Alta" : "Jackson",
      rest = MODEL.filter(([k]) => k !== "ecmwf" && val[k][i] != null).map(([k]) => Math.round(val[k][i])),
      [lo, hi] = [Math.min(...rest), Math.max(...rest)],
      utah = old.some((k) => startsAt(c, k) === "utah"),
      nbm = val.nbm[i],
      above = cols.filter((_, j) => j !== i && euro[j] != null && mine[j] - euro[j] >= 2).map((p) => p.name);
    say = `<p>For ${cols[i].name} we say ${g(mine[i])}". The European says ${Math.round(euro[i])}"${rest.length ? `, the others ${lo === hi ? lo : `${lo} to ${hi}`}"` : ""}. ${utah ? `We start from the University of Utah's charts, which run lower at ${place}${nbm != null && Math.abs(nbm - mine[i]) <= Math.max(2, 0.15 * mine[i]) ? `, and NBM is close to them` : ""}.` : "We start midway between the European and the American, then move for NBM, the Weather Service and the forecasters."}${above.length ? ` For ${list(above)} we're above the European.` : ""}</p>${
      c === "CLN" && utah && base(i) - mine[i] >= 2
        ? `<p>If it misses, I'd expect more than ${g(mine[i])}" rather than less: the European and American averaged say ${base(i)}". That's only a lean, since starting from their average did no better over six past winters.</p>`
        : ""
    }`;
  } else if (all && high.length) say = `<p>We're below the ${list(high.map(([, n]) => n))}.</p>`;
  else if (all && low.length) say = `<p>We're above the ${list(low.map(([, n]) => n))}${low.length === 1 ? " and close to the others" : ""}.</p>`;
  else if (all) say = "<p>We're close to all of them.</p>";
  return `<div><h4>${c === "CLN" ? "Alta/Snowbird" : esc(D.sites[c].full || D.sites[c].name)}</h4><table class="tbl gap"><thead><tr><th></th>${cols.map((p) => `<th class="n">${p.name}</th>`).join("")}${cols.length > 1 ? '<th class="n">All</th>' : ""}</tr></thead><tbody><tr class="us"><td>Our number</td>${mine.map((n) => `<td class="n">${n ? `${g(n)}"` : "None"}</td>`).join("")}${cols.length > 1 ? `<td class="n">${g(all)}"</td>` : ""}</tr>${MODEL.map(([k, n]) => `<tr><td>${n}</td>${val[k].map(cell).join("")}${cols.length > 1 ? cell(sum(val[k])) : ""}</tr>`).join("")}</tbody></table>${say}${all && high.length && old.some((k) => startsAt(c, k) === "utah") ? longer(c, all, sum(euro), sum(val.ai), old, parts.filter((s) => PLUME && isWarm(PLUME.runs[0], c, s))) : ""}</div>`;
}
/* One level down: why our number and the models' differ for the same storm. What the tests found is in research/PLAN.md, sections 22, 41, 45 and 46. */
function longer(c, all, euro, ai, calls, hot) {
  const alta = c === "CLN",
    place = alta ? "Alta" : "Jackson",
    wide = [...calls].sort((p, q) => q.hi - p.hi)[0],
    top = calls.filter((k) => !k.left).reduce((t, k) => t + k.hi, 0);
  return `<details class="longer"><summary>Why ours says ${g(all)}" when the European says ${Math.round(euro)}"</summary><dl>
  <dt>It's mostly two ways of counting the same storm</dt><dd>The European, European AI and American in this table are corrected by us. Their grid is too coarse to see the mountain, so on their own they put too little water on it. We multiply that water up to what ${alta ? "Alta's snow stake has caught in past winters, about three times the European's" : "Rendezvous Bowl's stake has caught in past winters, about one and a half times the European's"}. The University of Utah starts from the same two ensembles, spreads the snow over the terrain its own way, and doesn't raise the total to match a stake. So its charts show less snow from the same models.</dd>
  <dt>Why we start from the lower one</dt><dd>${alta ? `I tested both starts on six past winters. On average they were about as close as each other, but the corrected models overshot badly in warm storms, by more than 40%.${hot.length ? ` ${hot.length > 1 ? "These storms look" : `The ${esc(hot[0].name)} looks`} warm, so that counts here.` : ""} For these mornings we start from the middle of Utah's two lines, with a tenth added from January 1, because reports from January to April have tended to beat it. For storms from January 4 on, our Alta number starts midway between the corrected European and American instead, as a trial, except when the storm is warm.` : `I tested both starts on six past winters. The corrected models did about as well as Utah's charts here and worse in warm storms, so our Jackson number still starts from the middle of Utah's two lines.`}</dd>
  <dt>What moves it from there</dt><dd>NBM, the Weather Service and the forecasters. When they lean the same way, our number follows them.${ai != null ? ` The European AI's ${Math.round(ai)}" doesn't pull on it yet: it's too new to have a record at ${place}.` : ""}</dd>
  <dt>What that means for you</dt><dd>Read ${g(all)}" as our best single guess and ${Math.round(euro)}" as what you'd get if the European is right. That's inside our range: ${wide.head ? `for the ${esc(wide.dates.replace(/ morning reports?$/, ""))} reports alone we'd call up to ${g(wide.hi)}" possible` : `up to ${g(top)}" is possible`}.</dd></dl></details>`;
}
/* Staying home is the other choice: what each Colorado mountain gets on the trip's own mornings and the one after. */
function colorado(from, to) {
  const last = plus(to, 1),
    S = SITES.filter((c) => MTN[c].region === "colorado"),
    L = S.map((c) => [c, line(c).filter((m) => m.d >= from && m.d <= last)]),
    total = ([, v]) => v.reduce((t, m) => t + (m.v || 0), 0),
    row1 = ahead().find((x) => /colorado/i.test(x.where) && shared(x, { first: from, last })),
    best = [...L].sort((p, q) => total(q) - total(p)),
    top = best[0];
  return `<div class="block"><h3 class="big3">If you stayed home: Colorado on the same mornings</h3>${row1 ? `<p class="wide">${inline(tidy(row1.text))}</p>` : `<p class="wide">${total(top) < 3 ? "Little or nothing falls here, so a chase gives up no Colorado day." : `The most is at ${esc(D.sites[top[0]].name)}, about ${g(Math.round(total(top)))}".`}</p>`}
  <div class="matrix co" style="--m:${L[0][1].length}"><span class="mr none dates"></span>${L[0][1].map((m) => `<span class="md${weekend(m.d) ? " we" : ""}">${wd(m.d)[0]}<s>${wd(m.d).slice(1)}</s><b>${num(m.d)}</b></span>`).join("")}${best
    .map(([c, v]) => `<a class="mr" href="#${MTN[c].slug}"><b>${esc(D.sites[c].name)}</b><small>About ${g(Math.round(total([c, v])))}" in all${v.some((m) => m.src === "ours") ? "" : ", models only"}</small></a>${v.map((m) => `<span class="mc ${m.src === "ours" ? "ours" : "theirs"} ${m.v >= 0.5 ? stepOfSnow(Math.round(m.v)) : "s0"}">${m.v >= 0.5 ? `${g(m.src === "ours" ? m.v : Math.round(m.v))}<u>"</u>` : m.v == null ? "–" : '0<u>"</u>'}</span>`).join("")}`)
    .join("")}</div></div>`;
}
/* Is this the one? Every storm this size at Alta in the winters we have, by date and by how light its snow was (alta.json, make/alta_storms.py). */
function seasons(C) {
  const k = line("CLN").filter((m) => m.d >= C.first && m.d <= C.last && m.src === "ours").reduce((s, m) => s + m.v, 0);
  if (!ALTA || !C.sites.includes("CLN") || k < 8) return "";
  const W = Object.entries(ALTA).map(([y, v]) => ({ y, total: v.at(-1).total, s: v.slice(0, -1).filter((x) => x.in >= k) })),
    dec = (d) => (day(d) - new Date(day(d).getFullYear() - (day(d).getMonth() < 6 ? 1 : 0), 11, 1)) / 864e5,
    x = (d) => (dec(d) / 151) * 100,
    n = W.map((w) => w.s.length),
    later = W.map((w) => w.s.filter((z) => dec(z.from) > dec(C.last) && z.ratio >= 12).length),
    size = (v) => Math.round(9 + (v - k) * 0.38),
    q = quality("CLN", C.first, C.last),
    good = line("CLN").filter((m) => m.d >= C.first && m.d <= C.last && m.v >= 6 && quality("CLN", m.d).word !== "dense"),
    months = ["Dec", "Jan", "Feb", "Mar", "Apr"].map((m, i) => `<span style="left:${[0, 31, 62, 90, 121][i] / 1.51}%">${m}</span>`).join("");
  const few = Math.min(...later);
  const read =
    few >= 2
      ? `Size alone isn't a reason to use a trip on this. ${g(k)}" in four days is a good Alta storm, not a rare one, and even the poorest of these ${howMany(W.length)} winters still had ${howMany(few)} more this big to come, with fluffier snow. ${
          q.word === "dense" || good.length < 2 ? `${good.length ? `Only ${good.length === 1 ? "one morning here has" : `${howMany(good.length)} mornings here have`} 6" or more that isn't heavy snow, so what I'd be going for is ${good.length === 1 ? fullDay(good[0].d) : "those"}, not the total.` : `None of its mornings has 6" or more that isn't heavy snow, so I'd want more than this to go.`}` : `What it has going for it is ${howMany(good.length)} mornings of 6" or more without heavy snow, and that's worth more than the total.`
        }`
      : `Storms like this run short from here. In at least one of these ${W.length} winters only ${howMany(few)} this big came later with lighter snow${C.call === "SKIP" ? "" : ", so I'd need a real reason to pass on it"}.`;
  return `<div class="winters"><h3>Is this the one to spend a trip on?</h3><p class="lead"><b>My read:</b> ${read}</p>
  <p>Below is every storm at Alta that brought ${g(k)}" or more in four days, winter by winter: ${Math.min(...n)} to ${Math.max(...n)} a winter, about ${Math.round(mean(n))} on average.</p>
  <div class="wt"><span></span><span class="wm">${months}</span>${W.map((w) => `<span class="wy"><b>${w.y.replace("-", "–")}</b><small>${Math.round(w.total)}"</small></span><span class="wl"><i class="now" style="left:${x(C.first)}%"></i>${w.s.map((z) => `<i class="ws${z.ratio >= 12 ? " li" : ""}" style="left:${x(plus(z.from, 1))}%;--s:${size(z.in)}px" data-tip="${esc(`<b>${md(z.from)}–${md(plus(z.from, 3))}, ${day(z.from).getFullYear()}</b>${g(z.in)}" in four days, ${z.ratio} to 1`)}"></i>`).join("")}</span>`).join("")}</div>
  <p class="mkey"><span><i class="ws li"></i>Snow at 12:1 or fluffier</span><span><i class="ws"></i>Heavier than that</span><span>A bigger dot is a bigger storm</span><span><i class="nowk"></i>This trip${q.slr ? `, about ${q.slr}:1` : ""}</span></p>
  <p class="small">From Alta's own daily record, December to April; the inches beside each winter are its snow in those months. It counts inches and how light the snow was, not how the storms skied or whether they could be seen coming.</p></div>`;
}

/* Which chart our number starts from: the row's own word when it says so (start, app_data.py), else the rule. All of Jackson's start from Utah's charts, and Alta's for storms
   first due before January 4 (Aybars, Dec 26). */
const startsAt = (c, k) => k.start || (c !== "CLN" || k.first < "2027-01-04" ? "utah" : "chart");
const utahStart = (c, k) => startsAt(c, k) === "utah";
/* ---- one storm ---- */
function storm(id) {
  const s = STORMS.find((x) => x.id === id) || STORMS[0];
  if (!s) return `<section class="band"><h1>No storm with a number right now</h1></section>`;
  const max = topOf(Math.max(...s.calls.map((k) => k.call.hi))),
    all = s.calls.map((k) => k.call),
    para = (t) => markdown(t || ""),
    [says1, ...more] = (s.say || "").split(/\n\s*\n/), // the first paragraph opens the page, the rest stand by the map
    big = s.calls[0],
    R = D.sites[big.site].rarity || {},
    n = (day(big.call.last) - day(big.call.first)) / 864e5 + 1,
    rare = R[`${n <= 3 ? 3 : n <= 5 ? 5 : 7}-day`],
    regions = Object.keys(D.regions).filter((r) => s.calls.some((k) => MTN[k.site].region === r && k.call.ml >= 3)),
    /* a storm with no words of its own yet: that bullet out of the states' Why */
    fromWhy = (label, title) => {
      const got = regions.map((r) => [r, (D.states?.[r]?.why || "").match(new RegExp(`\\*\\*${label}:\\*\\*\\s*(.+)`))?.[1]]).filter(([, x]) => x);
      return got.length ? `<h3>${title}</h3>${got.map(([r, x]) => `<p><b>${esc(D.regions[r].name)}:</b> ${inline(x)}</p>`).join("")}` : "";
    };
  setTimeout(async () => {
    const region = MTN[s.calls[0].site].region;
    where(region, s);
    if (!PLUME || !$("#violins")) return;
    const draw = () => {
      const el = $("#violins"),
        t = PLUME.runs[0];
      if (!el) return;
      if (!PLUME.over(t, s.from < firstMorning() ? firstMorning() : s.from, s.to)) return void (el.innerHTML = "<p>The ensembles don't reach these mornings.</p>");
      PLUME.inside(el);
      const [low, top, step] = PLUME.reach(t);
      el.innerHTML = `<div class="two">${Object.entries(PLUME.PLACE)
        .map(([c, name]) => {
          const mine = s.calls.filter((x) => x.site === c).map((x) => x.call),
            k = mine[0];
          return `<div class="far"><h3>${name}</h3><p>${k ? `Our number: ${mine.map((k) => `<b>${g(k.ml)}"</b>, likely ${k.band ? `${g(k.band[0])}–${g(k.band[1])}"` : "not given"}${mine.length > 1 ? ` (${days2(k.first, k.last)})` : ""}`).join("; ")}.` : "We have no number here for this storm."} The models: likely <b>${PLUME.end(t, c, 0.25)}–${PLUME.end(t, c, 0.75)}"</b>.${k && utahStart(c, k) ? ` Ours can sit lower: it starts from Utah's charts, which count less snow at ${c === "CLN" ? "Alta" : "Jackson"} than these do.` : ""}</p>${warmStorms(t, c, [s])}${PLUME.bars(t, c, low, top, step)}${PLUME.trends(t, c)}</div>`;
        })
        .join("")}</div>`;
    };
    draws.push(draw);
    draw();
  });
  return `<section class="band head"><nav class="subnav" aria-label="Storms">${STORMS.map((x) => `<a href="#${x.id}"${x === s ? ' aria-current="page"' : ""}><b>${esc(x.name)}</b><small>${days2(...x.falls)}</small></a>`).join("")}</nav>
    <h1>${esc(s.name)}</h1><p class="lead">${inline(says1)}</p><p class="small">${whenFalls(s)} On the ${days2(s.from, s.to)} morning reports.</p></section>
  <section class="band tight"><h2>How much</h2>${newerRuns(s.calls.map((k) => k.site))}<div class="rows">${s.calls.map((k) => row(k.site, k.call, max, all)).join("")}</div>
    <p class="small" style="margin-top:12px">The line: most likely. Bright bar: likely. Darker bar: possible. Boxes: our total, split by when NBM and the NWS have it falling. Odds are estimates.</p>
    ${unsaid(s).length ? `<p><b>No number from us yet for ${esc(unsaid(s).map((c) => D.sites[c].name).join(", "))}.</b> The models for them are in the table further down.</p>` : ""}
    ${rare ? `<h3 class="gap">How big is ${g(big.call.ml)}" for ${esc(D.sites[big.site].name)}?</h3>${ladder(big.call, rare, n <= 3 ? 3 : n <= 5 ? 5 : 7)}` : ""}</section>
  <section class="band panel"><h2>How it should ski</h2><div class="two">${
    ["CLN", "JHRV"]
      .filter((c) => s.calls.some((k) => k.site === c))
      .map((c) => `<div><h3>${c === "CLN" ? "Alta/Snowbird" : "Jackson Hole"}</h3>${tripGrid(c, s.from < firstMorning() ? firstMorning() : s.from, s.to)}</div>`)
      .join("")
  }</div><p class="small">${GRIDKEY}</p></section>
  <section class="band hero2 st2"><div class="a"><h2>What kind of storm</h2>${more.length ? para(more.join("\n\n")) : ""}${regions.map((r) => (D.overview[r] ? `<h3>${esc(D.regions[r].name)}</h3>${para(D.overview[r].replace(/^\s*\*\*[^*]{1,40}\*\*\s*/, ""))}` : "")).join("") || (s.say ? "" : "<p>No words for this storm yet.</p>")}${s.say ? "" : fromWhy("Confidence", "How sure") + fromWhy("What would change it", "What would change it")}</div><div class="b">${flowMap("flow-t", ["track", "shape", "wet", "spread"], `${s.starts}T18:00Z`)}</div></section>
  <section class="band panel"><h2>How far apart the models are</h2><p class="sub">Every dot is one member's snow for this storm's mornings only. The three ensembles, Alta and Jackson on one scale.</p><div id="violins"><p class="small">Loading the members</p></div>
    <details><summary>How to read the dots</summary>${HOWTO}</details></section>
  <section class="band"><h2>Where it falls</h2><p class="sub">Colors are NBM, not our forecast. A number beside a resort is ours. Under the map: the same mornings in every model.</p><div class="chips" role="group" aria-label="State">${Object.entries(D.regions)
    .map(([r, x]) => `<button class="chip" data-where="${r}">${esc(x.name)}</button>`)
    .join("")}</div><div id="snow"></div></section>
  <section class="band panel"><h2>What the forecasters say</h2><p class="sub">Our short notes, newest first. The full posts are theirs.</p><div class="two">${regions.map((r) => `<div><h3>${esc(D.regions[r].name)}</h3>${says((D.experts[r] || []).slice(0, 4))}</div>`).join("")}</div></section>`;
}
function where(r, s) {
  document.querySelectorAll("[data-where]").forEach((b) => {
    b.setAttribute("aria-pressed", b.dataset.where === r);
    b.onclick = () => where(b.dataset.where, s);
  });
  snowMap(r, s && [s.from, s.to]);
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
/* What a mountain reports: snow by morning, base and how much is open. At Highlands that is its own report, while our number is graded at Snowmass's stake. */
function reports(c) {
  const f = D.sites[c].fell,
    H = c === "SMASS" && SEASON?.highlands?.days && SEASON.highlands;
  if (!H || Object.keys(H.days).at(-1) < f.days.at(-1)?.d) return { base: f.base, at: c === "SMASS" ? "Snowmass" : /^[A-Z]/.test(f.stake || "") ? f.stake : "", open: f.open, last: f.days.at(-1) };
  const [d, v] = Object.entries(H.days).at(-1);
  return { base: H.base, open: H.open, last: { d, in: v } };
}
/* The snow on the ground, named by its stake where that isn't the depth the resort leads with: Rendezvous Bowl's 58" beside a resort at 61". */
const depth = (f) => (f.base ? `${g(f.base)}" base${f.at ? ` at ${esc(f.at)}` : ""}` : "");
/* The name our number is graded under. */
const graded = (c) => (c === "SMASS" ? "Snowmass" : D.sites[c].name);
const stillToCome = (k) => (k?.before ? k.ml : k?.left && !k.left.gap ? k.left.in : null);
function card(c) {
  const s = D.sites[c],
    { last, ...f } = reports(c),
    /* the same mornings for every mountain, through the last one we have any number for, so the tiles can be compared */
    end = SITES.flatMap((x) => D.sites[x].calls.map((k) => k.last)).sort().at(-1),
    mine = line(c).filter((x) => x.src === "ours" && x.v),
    all = mine.reduce((t, x) => t + x.v, 0),
    big = [...s.calls].filter((k) => k.last >= firstMorning()).sort((p, q) => (stillToCome(q) ?? q.ml) - (stillToCome(p) ?? p.ml))[0],
    most = big && (stillToCome(big) ?? big.ml);
  return `<a class="card" href="#${MTN[c].slug}"><img src="assets/card-${MTN[c].pic}.webp" alt="" loading="lazy" width="750" height="500"><h3>${c === "CLN" ? "Alta/Snowbird" : esc(s.name)}</h3><p><b>${mine.length ? `${g(all)}"` : "–"}</b> ${mine.length ? `by ${wd(end)}, ${md(end)}` : "no number of ours yet"}</p><small>${mine.length && most < all ? `${g(most)}" of it on the ${days2(big.first, big.last)} reports<br>` : ""}${depth(f)}${f.open ? `, ${g(f.open)}% open` : ""}<br>${last?.in ? `${g(last.in)}" on ${wd(last.d)}'s report` : `Nothing new ${wd(last.d)}`}${c === "SMASS" ? "<br>Our number is at Snowmass" : ""}</small></a>`;
}
function mountains() {
  const d = D.next?.day,
    wide = innerWidth > 760;
  return `<section class="band head"><h1>Mountains</h1><p class="lead">How each one is doing now, which days are good to be out, and the way there. The big number is all the snow we expect, over the same mornings everywhere.</p><div class="cards">${SITES.map(card).join("")}</div></section>
  <section class="band panel"><h2>Good days and bad days to be out</h2><p class="sub">New snow and weather together, for a day you're already there. Not a chase call.</p>${week(wide ? SITES : ["CLN", "JHRV", "CABTP", "STORM", "CO070", "SCEC2", "SMASS"])}${weekNote()}</section>
  ${nextDay(SITES)}
  ${d ? `<section class="band panel two ways"><div><h2>Avalanche danger, backcountry</h2><br>${danger(d, SITES)}</div><div><h2>Getting there</h2><br>${roads()}</div></section>` : ""}`;
}
/* Every model beside our number, a row each and a column a morning, in the same boxes as Home's 15 mornings: down a column is how far apart they are. */
/* A split of a storm can leave a morning a hair under 0. */
const tenths = (v) => Math.max(0, v).toFixed(1);
function byMorning(c) {
  const s = D.sites[c],
    ours = Object.fromEntries(line(c).filter((x) => x.src === "ours").map((x) => [x.d, x])),
    M = s.mornings.filter((m) => m.d >= firstMorning() && SERIES.some(([k]) => m[k] != null)),
    used = SERIES.filter(([k]) => M.some((m) => m[k] != null));
  if (!M.length) return "<p>No current model numbers.</p>";
  const about = (m, k) => (m.about && (k === "gefs" || k === "ecmwf") ? "≈" : ""),
    box = (v, how, tip) => `<span class="mc ${v == null ? "void" : `${how} ${Math.round(v) ? stepOfSnow(Math.round(v)) : "s0"}`}"${tip ? ` data-tip="${esc(tip)}"` : ""}>${v == null ? "" : v >= 0.5 ? `${how === "ours" ? g(v) : Math.round(v)}<u>"</u>` : "<s>0</s>"}</span>`,
    name = (n, small) => `<span class="mr"><b>${n}</b>${small ? `<small>${small}</small>` : ""}</span>`,
    day1 = (m) => `<b>${wd(m.d)} ${md(m.d)} report</b>`,
    spread = M.map((m) => {
      const v = used.filter(([k]) => m[k] != null).map(([k]) => m[k]),
        [lo, hi] = [Math.round(Math.min(...v)), Math.round(Math.max(...v))];
      return { lo, hi, n: v.length, gap: v.length > 1 ? hi - lo : 0 };
    });
  /* the mornings the models are furthest apart on, in inches: the two widest gaps, if they are wide for what is falling */
  for (const x of [...spread].sort((p, q) => q.gap - p.gap).slice(0, 2)) x.far = x.gap >= Math.max(4, 0.4 * x.hi);
  const far = M.filter((_, i) => spread[i].far);
  return `<p class="sub">New snow on each morning's 5 am report. Read down a column to see how far apart they are. ${far.length ? `They're furthest apart on ${listed(far.map((m, i) => [`${wd(m.d)} ${md(m.d)}`, spread[M.indexOf(m)]]).sort((p, q) => q[1].hi - q[1].lo - (p[1].hi - p[1].lo)).slice(0, 2).map(([n, x]) => `${n} (${x.lo} to ${x.hi}")`))}.` : "They're close to each other on every morning."}</p>
  <div class="matrix models" style="--m:${M.length}"><span class="mr none dates"></span>${M.map((m) => `<span class="md${weekend(m.d) ? " we" : ""}">${wd(m.d)[0]}<s>${wd(m.d).slice(1)}</s><b>${num(m.d)}</b></span>`).join("")}
  ${name("Our number")}${M.map((m) => box(ours[m.d]?.v, "ours", ours[m.d] && `${day1(m)}Ours: ${g(ours[m.d].v)}"`)).join("")}
  ${used.map(([k, n]) => name(n.replace(" forecast grid", ""), { ecmwf: "average of 51", ai: "average of 51", gefs: "average of 31" }[k]) + M.map((m) => box(m[k], "theirs", m[k] != null && `${day1(m)}${n}: ${about(m, k)}${tenths(m[k])}"`)).join("")).join("")}
  ${name("Lowest to highest", "of the models")}${spread.map((x) => `<span class="gapc${x.far ? " far" : ""}">${x.hi ? (x.lo === x.hi ? `${x.hi}"` : `${x.lo}–${x.hi}"`) : "–"}</span>`).join("")}</div>
  <p class="small">${s.proxy ? `The European and American are read at ${esc(s.proxy)}, a few miles away. ` : ""}${M.some((m) => m.about) ? "They're read off a chart, good to about an inch. " : ""}An empty box means that model has no number for that morning.</p>
  <details><summary>To the tenth of an inch, with temperature and gusts</summary><div class="scroll"><table class="tbl"><thead><tr><th>Morning</th>${used.map(([, n]) => `<th class="n">${n.replace(" forecast grid", "")}</th>`).join("")}<th class="n">Low / high<br>day before</th><th class="n">Gust<br>day before</th></tr></thead><tbody>${M.map((m) => `<tr><td>${wd(m.d)} ${md(m.d)}</td>${used.map(([k]) => `<td class="n">${m[k] == null ? "–" : about(m, k) + tenths(m[k]) + '"'}</td>`).join("")}<td class="n">${m.lo ?? "–"} / ${m.hi ?? "–"}°</td><td class="n">${m.gust == null ? "–" : `${m.gust} mph`}</td></tr>`).join("")}</tbody></table></div><p class="small">Low, high and gust are NBM's for the 24 hours up to 6 am that morning, so mostly the day before, like the snow. They're from its run of ${D.runs.nbm_temps ? zrun(D.runs.nbm_temps) : "the last day"}; its snow is from the run of ${D.runs.nbm ? zrun(D.runs.nbm.run) : "the last day"}.</p></details>`;
}
/* A storm the 15-day chart is likely to read high on (research/backtest.md, "Where our snow number starts"): -7 C or warmer 400 m above the stake, the line our own start uses (fam_total.py, WARM).
   Alta only, where it was tried on past storms. The temperature is good to about 1.5 C, so no line doesn't mean cold, and the numbers are left as they are. */
const isWarm = (t, c, s) => (PLUME?.heat(t, c, s.from < firstMorning() ? firstMorning() : s.from, s.to) ?? -99) >= -7;
function warmStorms(t, c, list) {
  const hot = list.filter((s) => isWarm(t, c, s));
  return hot.length
    ? `<p class="hot"><b>${list.length > 1 ? `${cap(listed(hot.map((s) => `the ${esc(s.name)}`)))} ${hot.length > 1 ? "are" : "is"} warm.` : "A warm storm."}</b> On six past winters the chart ran high in storms this warm, about 1.3 times what fell from January on and 1.7 times in November and December, so expect less than it shows.</p>`
    : "";
}
const listed = (v) => (v.length < 2 ? v.join("") : `${v.slice(0, -1).join(", ")} and ${v.at(-1)}`);
function mountain(c) {
  const s = D.sites[c],
    r = MTN[c].region,
    P = D.states?.[r] || {},
    { last, ...f } = reports(c),
    own = s.calls.filter((k) => k.last >= firstMorning() || k.last > asOf()),
    max = topOf(Math.max(4, ...own.map((k) => k.hi))),
    /* what is still to fall, for the top of the page */
    ahead1 = own.filter((k) => k.last >= firstMorning() && (!k.left || k.left.gap || k.left.in > 0)).slice(0, 3),
    done = (SEASON?.storms || []).filter((x) => x.site === c);
  setTimeout(() => {
    resort(r, c);
    snowMap(r);
  });
  /* the top: a picture with our snowfall on it where there is one (peak.js), else the photo */
  const ground = `${depth(f)}${f.open ? `, ${g(f.open)}% open` : ""}. ${last?.in ? `${g(last.in)}" new on ${wd(last.d)}'s report.` : `Nothing new on ${wd(last.d)}'s report.`}`,
    photo = `<section class="mhead"><div class="ground"><img src="assets/view-${MTN[c].pic}.webp" srcset="assets/view-${MTN[c].pic}-s.webp 1200w, assets/view-${MTN[c].pic}.webp 2400w" sizes="max(100vw, 720px)" alt="" width="2400" height="1000" style="object-position:${MTN[c].x}% 6%"><p class="in2">${ATLAS.doors(c)}</p></div><div class="in"><div><h1>${c === "SMASS" ? "Aspen Highlands" : esc(both(s))}</h1><p>${ground}</p></div>${ahead1.length ? `<div class="call"><small>Our number, by morning reports</small>${ahead1.map((k) => `<p><b>${g(stillToCome(k) ?? k.ml)}"</b><span>${stillToCome(k) == null ? "" : "more, "}${esc(k.dates.replace(/ morning reports?$/, ""))}</span></p>`).join("")}</div>` : ""}</div></section>${window.STORY?.here(c) || ""}`,
    head = window.PEAK?.top(c, photo, ground) || photo;
  return `${head}
  <section class="band tight">${head === photo ? "" : `<p class="x-doors">${ATLAS.doors(c)}</p>`}<nav class="subnav" aria-label="Mountains">${SITES.map((x) => `<a href="#${MTN[x].slug}"${x === c ? ' aria-current="page"' : ""}><b>${x === "CLN" ? "Alta" : esc(D.sites[x].name)}</b></a>`).join("")}</nav>
  <h2>Our numbers</h2>${c === "SMASS" ? `<p class="sub">Our number is made for and graded at Snowmass's stake, next door, because its report is steadier. It's a fair stand-in: on the 64 mornings since December 2020 when both reported 6" or more, Highlands averaged 8.9" and Snowmass 9.1".</p>` : ""}${own.length ? `<div class="rows">${own.map((k) => row(c, k, max, own)).join("")}</div><p class="small" style="margin-top:12px">The line: most likely. Bright bar: likely. Darker bar: possible.</p><div class="up-high"${head !== photo ? " hidden" : "" /* the picture says it, place by place; back() in peak.js shows this if it can't */}>${ATLAS.height(c, ahead1.map((k) => [stillToCome(k) ?? k.ml, k.dates.replace(/ morning reports?$/, "")]))}</div>` : `<p>We have no number of our own for ${esc(s.name)} right now. The models are below.</p>`}</section>
  ${ATLAS.teaser(c)}
  <section class="band panel"><h2>Which days are good to be out</h2>${week([c])}${weekNote()}</section>
  <section class="band"><h2>What each model says, morning by morning</h2>${byMorning(c)}</section>
  ${P.skiing || P.days ? `<section class="band panel two"><div class="md">${ourWords(P, [c])}</div><div><h2>What the forecasters say</h2><p class="sub">Our short notes, newest first. The full posts are theirs.</p>${says(D.experts[r] || [])}</div></section>` : `<section class="band panel"><div class="md">${dangerNow([c])}</div></section>`}
  ${nextDay([c])}
  <section class="band"><h2>Weather and wind on the mountain</h2><div id="resort"></div></section>
  <section class="band"><h2>Where the snow falls around it</h2><p class="sub">Colors are NBM, not our forecast. A number beside a resort is our most likely call. Tap one morning, then a later one to add up everything between.</p><div id="snow"></div></section>
  ${
    done.length
      ? `<section class="band panel"><h2>How our numbers did here</h2><p class="sub">The last number before each storm began, against what the stake reported.</p>${saidFell(done)}</section>`
      : ""
  }
  <section class="band"><h2>Go deeper</h2><ul class="links">${links(r)
    .map(([n, u]) => `<li><a href="${esc(u)}">${esc(n)}</a></li>`)
    .join("")}</ul></section>`;
}

/* ---- Explore: the tools under the questions they answer, in the order someone back after a few days would ask them ---- */
const TOOLS = {
  "x-maps": ["Maps", "Watch the pattern move. These are the models as they come, for where and when. Pick a layer, a run and how close to look.", "Storm track, total snow, troughs and ridges, jet stream"],
  "x-ai": ["AI against regular", "Where ECMWF's AI ensemble and its regular one part ways, in words and in heights.", "Where ECMWF's two ensembles part ways"],
  "x-compare": ["Compare two runs", "What the newer run took away or added, in color, or both maps next to each other.", "Run minus run, in color"],
  "x-snow": ["15 days of snow", "What the three ensembles bring to Alta/Snowbird and Jackson Hole, every member a dot.", "Every member a dot, model by model, at Alta and Jackson"],
  "x-members": ["Every member, every day", "One row is one member, one column is one morning's report. A stripe of one color down a model is a morning its members agree on.", "Which mornings the members agree on"],
  "x-days": ["Which days have snow", "Share of each ensemble's members with snow or rain that day. It is about timing. It does not say how much.", "Timing at every mountain, all five ensembles"],
  "x-snowmap": ["Snowfall map", "NBM's snow for any mornings you pick, with our number and every model's for the same mornings under it.", "NBM around each resort, any mornings you pick"],
  "x-short": ["Next 24 hours", "The short-range models for the next morning report only.", "The short-range models, up to the next morning's report"],
  "x-talk": ["Forecasters", "What each one says, in our short notes, newest first. The full posts are theirs.", "Our notes on each one, newest first"],
};
const ASKS = [
  ["What's the pattern doing?", ["x-maps", "x-ai"]],
  ["What changed since I last looked?", ["x-compare"]],
  ["How much snow, and how sure are they?", ["x-snow", "x-members", "x-days"]],
  ["Where and when does it fall?", ["x-snowmap", "x-short"]],
  ["What does everyone else say?", ["x-talk"]],
];
const tools = (on) =>
  `<nav class="steps" aria-label="Explore"><a class="up" href="#explore">All of Explore</a>${ASKS.map(([q, ids]) => `<div${ids.includes(on) ? ' class="here"' : ""}><b>${q}</b>${ids.map((k) => `<a href="#${k}"${k === on ? ' aria-current="page"' : ""}>${TOOLS[k][0]}</a>`).join("")}</div>`).join("")}</nav>`;
/* The way in: each question with what it looks like right now, and the tools that go further. */
function exploreHome() {
  const P = PLUME,
    [t, old] = P?.runs || [],
    [flowNew, flowOld] = D.runList.flow || [],
    [totNew, totOld] = D.runList.total || [];
  if (P) P.over(t);
  setTimeout(async () => {
    const still = (id, f) => {
      const cv = $(id);
      if (cv) return f(cv).catch((e) => (console.error(e), cv.remove()));
    };
    const paint = async () => {
      await still("#ex-flow", (cv) => drawFlow(cv, "shape", null, Date.now() + 5 * 864e5));
      if (totOld) await still("#ex-move", (cv) => drawTrack(cv, "near", null, Date.parse(totNew) + 192 * 36e5, "data/", 0, "kuchera", totNew, runFolder("total", totOld)));
    };
    draws.push(paint);
    paint();
  });
  const by = P && old ? Object.entries(P.PLACE).map(([c, n]) => [n, P.against(t, c)]) : [],
    way = ({ here, there }) => (Math.abs(here - there) < Math.max(2, 0.08 * there) ? "is about the same" : `is ${here > there ? "up" : "down"} about ${Math.round(Math.abs(here - there))}"`),
    big = STORMS.flatMap((s) => s.calls.map((k) => [k.site, k]))
      .flatMap(([c]) => line(c).filter((x) => x.src === "ours" && x.v >= 3).map((x) => [c, x.d, x.v]))
      .filter((x, i, a) => a.findIndex((y) => y[0] === x[0] && y[1] === x[1]) === i)
      .sort((x, y) => y[2] - x[2])
      .slice(0, 4),
    notes = Object.values(D.experts || {}).flatMap((l) => l || []),
    all15 = P?.over(t), // single mornings were asked about above; from here on it is all 15 days
    now = [
      [`<a class="look" href="#x-maps"><canvas id="ex-flow" role="img" aria-label="Troughs and ridges five days from now"></canvas><small>${wd(mtDay(Date.now() + 5 * 864e5))} ${md(mtDay(Date.now() + 5 * 864e5))}: blue is a trough, red a ridge</small></a>`, `<p>${esc(sentence((D.overview.long || D.overview.overall || D.headline || "").split(/\n\s*\n/)[0].replace(/\*\*/g, ""))[0] || "")}</p>`],
      [totOld ? `<a class="look" href="#x-compare"><canvas id="ex-move" role="img" aria-label="Change in total snow between the last two runs"></canvas><small>${zrun(totNew)} minus ${zrun(totOld)}, snow through ${wd(mtDay(Date.parse(totNew) + 192 * 36e5))} ${md(mtDay(Date.parse(totNew) + 192 * 36e5))}: blue is more, orange is less</small></a>` : "", by.length ? `<p>Since the ${zrun(old)} run, the ensembles' snow through ${wd(by[0][1].last)} ${md(by[0][1].last)} ${by.map(([n, x]) => `${way(x)} at ${n}`).join(" and ")}. The biggest single move is ${(([n, x]) => `${n} on ${wd(x.days[0][0])} ${md(x.days[0][0])}, ${Math.round(x.days[0][2])}" then and ${Math.round(x.days[0][1])}" now`)([...by].sort((a, b) => Math.abs(b[1].days[0][1] - b[1].days[0][2]) - Math.abs(a[1].days[0][1] - a[1].days[0][2]))[0])}.</p>` : ""],
      [all15 ? `<div class="look figs">${Object.entries(P.PLACE).map(([c, n]) => `<p><b>${P.end(t, c, 0.25)} to ${P.end(t, c, 0.75)}"</b><span>${n}, next 15 days</span></p>`).join("")}</div>` : "", P ? `<p>${P.notice(t, "CLN", P.reach(t)).split(/(?<=\.) (?=The|None)/)[0].replace(/^(The)/, (x) => `At Alta, ${x.toLowerCase()}`)}</p>` : ""],
      [`<div class="look figs">${big.map(([c, d, v]) => `<p><b>${g(v)}"</b><span>${esc(D.sites[c].name)}, ${wd(d)} ${md(d)}'s report</span></p>`).join("")}</div>`, `<p>These are the biggest mornings in our own numbers. The map shows how the snow is spread around each resort.</p>`],
      ["", `<p>${notes.length ? `Notes on ${howMany(notes.length) === String(notes.length) ? notes.length : howMany(notes.length)} forecasters and offices, from the national centers to the local ones.` : "No notes yet today."}</p>`],
    ];
  return `<section class="band head"><h1>Explore</h1><p class="lead">The models themselves, to look through on your own. It runs from the big picture down to one morning, so if it has been a few days, start at the top.</p></section>
  <section class="band tight walk">${ASKS.map(([q, ids], i) => `<div class="leg"><div class="q"><h2>${q}</h2>${now[i][1]}<div class="go">${ids.map((k) => `<a href="#${k}"><b>${TOOLS[k][0]}</b><small>${TOOLS[k][2]}</small></a>`).join("")}</div></div>${now[i][0]}</div>`).join("")}<p class="row to-back"><a class="btn" href="#back">Look back: how we've done</a></p></section>`;
}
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
          .join("")}<p class="small">When all five are bright, the day is likely to have snow. Past day 7, look for a run of bright days, not a single one.</p>`,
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
        `<div class="talk">${[["big", "The national centers"], ...Object.entries(D.regions).map(([r, x]) => [r, x.name])]
          .map(([r, n]) => `<section class="by"><h2>${esc(n)}</h2>${says(D.experts[r] || [])}</section>`)
          .join("")}</div>`,
    }[id]();
  const at = ASKS.findIndex(([, ids]) => ids.includes(id)),
    next = ASKS[at + 1];
  return `<section class="band head explore">${tools(id)}<div class="tool"><h1>${name}</h1><p class="sub">${about}</p>${body}${next ? `<p class="onward"><small>Next question</small><a href="#${next[1][0]}">${next[0]}</a></p>` : ""}</div></section>`;
}
/* The three ensembles at Alta and Jackson: the live app's section, in two tools. */
/* What a run is, when it started, and what is different in it from the newest one (or, for the newest, from the one before). */
function runNote(t) {
  const P = PLUME,
    when = `${mt(t, { weekday: "long", month: "short", day: "numeric" })}, ${mt(t, { hour: "numeric" })} MT`,
    fresh = t === P.runs[0],
    X = Object.entries(P.PLACE).map(([c, n]) => [n, P.against(t, c)]);
  if (!X[0][1]) return `<p>The ${zrun(t)} run started ${when}. It is the only one kept, so there is nothing to hold it against yet.</p>`;
  const than = X[0][1].than,
    told = X.map(([n, x]) => {
      const [now, was] = fresh ? [x.here, x.there] : [x.there, x.here],
        by = Math.round(now) - Math.round(was),
        moved = x.days.filter(([, a, b]) => Math.abs(a - b) >= 2).slice(0, 2).sort((a, b) => a[0].localeCompare(b[0])),
        day1 = moved.map(([d, a, b]) => `${wd(d)} ${md(d)} went from ${Math.round(fresh ? b : a)}" to ${Math.round(fresh ? a : b)}"`).join(" and ");
      return `<li><b>${n}:</b> ${Math.abs(by) < 3 ? `little change in all, ${Math.round(was)}" then and ${Math.round(now)}" now` : `${by > 0 ? "up" : "down"} from ${Math.round(was)}" to ${Math.round(now)}"`}${day1 ? `. ${day1}` : ", and no one morning moved by 2\" or more"}.</li>`;
    });
  return `<p>${fresh ? `This is the newest run, ${zrun(t)}, started ${when}.` : `This is an older run, ${zrun(t)}, started ${when}. It is ${olderBy(t, than)} behind the newest, ${zrun(than)}.`} From the ${fresh ? `${zrun(than)} run to this one` : "run you're looking at to the newest"}, for the mornings both cover in full, ${wd(X[0][1].first)} ${md(X[0][1].first)} to ${wd(X[0][1].last)} ${md(X[0][1].last)}, European and American averaged:</p><ul>${told.join("")}</ul>`;
}
function ens(id) {
  let run = 0,
    only = "",
    own = store.get("own") === "1", // each place on a scale of its own, or both on one
    upto = null; // the step the spread is shown at; null is the end of the run
  const paint = () => {
    const el = $("#ens");
    if (!el || !PLUME) return;
    const P = PLUME,
      t = P.runs[run],
      last = mtDay(Date.parse(t) + P.LAST * 6 * 36e5);
    P.over(t);
    P.inside(el);
    if (id === "x-snow") {
      const span = P.reach(t),
        read = D.overview.plume,
        days = P.daysOf(t),
        to = upto ?? P.LAST,
        /* the slider stops where a morning report falls, and at the run's end */
        stops = [...new Set([...days.map(([i]) => i + 4), P.LAST])],
        till = to === P.LAST ? last : days.find(([i]) => i + 4 === to)[1],
        each = (f) => `<div class="two">${Object.entries(P.PLACE).map(([c, name]) => `<div class="far">${f(c, name)}</div>`).join("")}</div>`;
      el.innerHTML = `<div class="runs"></div>
  ${read && !run ? `<details class="readbar"${store.get("read") === "open" ? " open" : ""}><summary><b>Our read</b><span>${inline(sentence(read.replace(/^#+.*$/gm, "").replace(/^\s*\*\*(My|Our) read\.?\*\*\s*/, "").trim())[0])}</span></summary><div class="cols md">${markdown(read)}</div><p class="small">From the ${written().replace("written", "update written")}.</p></details>` : ""}
  <div class="runnote">${runNote(t)}</div>
  <h2>How much, all 15 days</h2>
  <details class="why how"${store.get("how") === "shut" ? "" : " open"}><summary>How to read the dots</summary>${HOWTO.replace("<h3>How to read the dots</h3>", "").replace("Average, in pink", "Line: average").replace("the pink mark", "the mark in the middle")}</details>
  ${each((c, name) => `<h3 class="place">${name}</h3><p class="lands"><span><b>${P.end(t, c, 0.25)} to ${P.end(t, c, 0.75)}"</b> likely by ${wd(last)}, ${md(last)}</span><span><b>${Math.round(P.all(t, c, P.LAST))}"</b> average</span><span><b>${P.r.places[c].usual}"</b> a normal 15 winter days</span></p><div class="seen"><h4>What stands out</h4><p>${P.notice(t, c, span)}</p>${warmStorms(t, c, STORMS)}</div><h4 class="cap">Each model's 15-day total at ${name}</h4>${P.bars(t, c, ...span)}`)}
  <div class="made"><h3>How these inches are made</h3><dl><dt>One number for the models</dt><dd>It's the European and American ensembles averaged, each counting the same. In past storms the European came about a tenth closer 3 to 5 days out, mostly in Colorado. At Alta neither was shown to be closer, so I don't favor one.</dd><dt>The AI ensemble</dt><dd>It's shown but not averaged in. It's too new for the past winters we test on.</dd><dt>Why the Total snow map differs</dt><dd>Here the models' water is raised to what the stakes at Alta and Rendezvous Bowl catch, then turned into snow with the University of Utah's ratio. The Total snow map uses the model's own water and Kuchera's ratio.</dd></dl></div>
  <h2>How much, morning by morning</h2><p class="sub">New snow on each morning's report, European and American averaged, with the possible range under it.</p>${each((c, name) => `<h3 class="place">${name}<small>${Math.round(P.all(t, c, P.LAST))}" in all</small></h3>${P.boxes(t, c)}`)}
  <h2>How it adds up</h2><p class="sub">The lines are the running total. The curve under them shows how the members are spread on the morning you pick: tall where many agree, wide where they don't.</p><div class="chips only">${["", ...P.names].map((n) => `<button class="chip" data-only="${n}" aria-pressed="${n === only}">${n ? `<i style="background:${P.COLOR[n]}"></i>${n}, every member` : "Average of each"}</button>`).join("")}</div><div class="chips only scale2" role="group" aria-label="Scale"><button class="chip" data-own="0" aria-pressed="${!own}">Same scale for both</button><button class="chip" data-own="1" aria-pressed="${own}">Fit each place</button></div>
  <label class="play upto"><span>Spread by ${wd(till)}, ${md(till)}</span><input type="range" min="0" max="${stops.length - 1}" value="${stops.indexOf(to)}" aria-label="The morning the spread is shown for"></label>
  ${each((c, name) => `<h3 class="place">${name}</h3><h4 class="cap">Running total${only ? `, the ${only}'s ${P.r.members[only]} members` : ""}</h4><div data-add="${c}">${P.adding(t, c, only, to, own)}</div><h4 class="cap">Where ${only ? "they" : "the members"} stand by <span class="till">${wd(till)}, ${md(till)}</span></h4><div data-spread="${c}">${P.spread(t, c, only, to, own)}</div>${P.trends(t, c)}`)}`;
      const slide = el.querySelector(".upto input");
      slide.oninput = () => {
        const v = stops[slide.value],
          d = v === P.LAST ? last : days.find(([i]) => i + 4 === v)[1];
        upto = v === P.LAST ? null : v;
        el.querySelector(".upto span").textContent = `Spread by ${wd(d)}, ${md(d)}`;
        el.querySelectorAll(".till").forEach((x) => (x.textContent = `${wd(d)}, ${md(d)}`));
        el.querySelectorAll("[data-add]").forEach((x) => (x.innerHTML = P.adding(t, x.dataset.add, only, v, own)));
        el.querySelectorAll("[data-spread]").forEach((x) => (x.innerHTML = P.spread(t, x.dataset.spread, only, v, own)));
      };
      const rb = el.querySelector(".readbar");
      if (rb) rb.ontoggle = () => store.set("read", rb.open ? "open" : "shut");
      el.querySelector(".how").ontoggle = (e) => store.set("how", e.target.open ? "open" : "shut");
      el.querySelectorAll("[data-own]").forEach(
        (b) =>
          (b.onclick = () => {
            const y = b.getBoundingClientRect().top;
            own = b.dataset.own === "1";
            store.set("own", own ? "1" : "");
            paint();
            const same = el.querySelector(`[data-own="${b.dataset.own}"]`);
            scrollBy(0, same.getBoundingClientRect().top - y);
            same.focus({ preventScroll: true });
          }),
      );
      el.querySelectorAll("[data-only]").forEach(
        (b) =>
          (b.onclick = () => {
            const y = b.getBoundingClientRect().top;
            only = b.dataset.only;
            paint();
            const same = el.querySelector(`[data-only="${only}"]`);
            scrollBy(0, same.getBoundingClientRect().top - y);
            same.focus({ preventScroll: true });
          }),
      );
    } else {
      const G = Object.entries(P.PLACE).map(([c, name]) => [name, P.grid(t, c)]);
      el.innerHTML = `<div class="runs"></div><p class="small key15">${P.FELL.map((v, i) => `<span><i class="s${i + 1}"></i>${v}${P.FELL[i + 1] ? `–${P.FELL[i + 1]}` : ""}"${P.FELL[i + 1] ? "" : "+"}</span>`).join("")}</p><div class="two level">${G.map(([name, x]) => `<div class="far"><h3 class="place">${name}</h3><div>${x.say}</div>${x.html}</div>`).join("")}</div>`;
    }
    runChips(el, P.runs, run, (i) => {
      run = i;
      upto = null; // another run's mornings fall on other steps
      paint();
    });
  };
  setTimeout(paint);
  draws.push(paint);
  return `<div id="ens"><p class="small">${PLUME ? "Loading the members" : "The members didn't load."}</p></div>`;
}
/* Two runs of the European model over the same hour. "What changed" draws the newer one less the older, in color; "Two maps" puts them next to each other
   (one over the other on a phone); "Slide between them" lays one on the other, cut at a line that can be dragged. withRun: the older run to open on. */
let withRun = null;
const olderBy = (t, than) => {
  const h = Math.round((Date.parse(than) - Date.parse(t)) / 36e5);
  return h % 24 ? `${h} hours` : h === 24 ? "a day" : `${howMany(h / 24)} days`;
};
function compare() {
  const LISTS = { total: D.runList.total || [], track: D.runList.track || [], flow: D.runList.flow || [] },
    NAME = { total: "Total snow", flow: "Troughs and ridges", track: "Storm track" };
  let layer = "total",
    how = "change",
    view = "near",
    cut = 50,
    busy = false,
    again = false,
    b = LISTS.total[0],
    a = LISTS.total.includes(withRun) && withRun !== b ? withRun : LISTS.total[1];
  withRun = null;
  const newest = () => LISTS.total[0],
    start = () => Date.parse(newest()),
    /* the last hour both runs have */
    last = () => Math.min(...[a, b].map((t) => (Date.parse(t) - start()) / 36e5 + 360)),
    step = () => (layer === "flow" ? 12 : 6),
    changing = () => how === "change" && layer !== "track",
    beside = () => how === "beside" || (how === "change" && layer === "track"),
    opt = (v) => LISTS[layer].map((t, i) => `<option value="${t}"${t === v ? " selected" : ""}>${zrun(t)}${i ? "" : " (newest)"}</option>`).join(""),
    /* two different runs this map has, the older one first. kept: the one just picked */
    two = (kept) => {
      const L = LISTS[layer],
        i = L.indexOf(kept);
      if (!L.includes(b)) b = L[0];
      if (!L.includes(a)) a = L[1];
      if (a === b) kept === a && i > 0 ? (b = L[i - 1]) : i === L.length - 1 ? ((a = kept), (b = L[i - 1])) : (a = L[L.indexOf(b) + 1]);
      if (a > b) [a, b] = [b, a];
    };
  const chips = (kind, all, on) => all.map(([k, n]) => `<button class="chip" data-c${kind}="${k}" aria-pressed="${k === on}">${n}</button>`).join(""),
    /* each storm to come, at the hour its last morning report has it all */
    ends = STORMS.map((s) => [s, Math.round((Date.parse(`${s.to}T12:00Z`) - start()) / 36e5 / 12) * 12]).filter(([, h]) => h >= 12);
  /* opens once the last storm we have a number for is through */
  let at = start() + (ends.length ? Math.max(...ends.map(([, h]) => h)) : 192) * 36e5;
  setTimeout(() => {
    const el = $("#cmp");
    if (!el) return;
    if (LISTS.total.length < 2) return void (el.innerHTML = "<p>Only one run is kept right now, so there is nothing to compare.</p>");
    const [under, over] = el.querySelectorAll("canvas"),
      bar = el.querySelector(".cut"),
      box = el.querySelector(".pair"),
      sl = el.querySelector(".hour");
    const place = () => {
      over.style.clipPath = beside() ? "" : `inset(0 0 0 ${cut}%)`;
      bar.style.left = cut + "%";
      bar.setAttribute("aria-valuenow", Math.round(cut));
    };
    const words = (moved) => {
      if (layer === "track") return "";
      if (layer === "flow")
        return changing()
          ? `<p class="small">Blue means the ${zrun(b)} run has lower heights there than ${zrun(a)} did, so more of a trough; orange is higher, more of a ridge. The solid lines are the ${zrun(b)} run and the dashed ones ${zrun(a)}, both the average of 51 members.</p>`
          : `<p class="small">Blue is a trough, red a ridge. Both are the average of the European ensemble's 51 members.</p>`;
      if (!moved) return `<p class="small">Straight from the model, which runs low in the mountains. Use it to compare where the snow falls, not how much.</p>`;
      /* in words, not inches: the raw model runs low at the mountains, so its inches would argue with the corrected ones elsewhere */
      const by = Object.entries(moved).filter(([c]) => MTN[c]).map(([c, [x, y]]) => [D.sites[c].name, y - x, Math.max(1, 0.15 * Math.max(x, y))]),
        list = (f) => by.filter(f).map(([n]) => n),
        join = (l) => (l.length > 1 ? `${l.slice(0, -1).join(", ")} and ${l.at(-1)}` : l[0]),
        than = `the ${zrun(a)} run did`,
        [up, down, same] = [list(([, d, w]) => d >= w), list(([, d, w]) => d <= -w), list(([, d, w]) => Math.abs(d) < w)];
      return `<p>By then the ${zrun(b)} run has ${up.length || down.length ? `${[up.length ? `<b>more snow</b> at ${join(up)}` : "", down.length ? `<b>less${up.length ? "" : " snow"}</b> at ${join(down)}` : ""].filter(Boolean).join(" and ")} than ${than}${same.length ? `, and about the same at ${join(same)}` : ""}` : `about the same snow as ${than} at every mountain here`}.</p><p class="small">This is one single run against another, as the model has it, so a storm that only shifts 50 miles shows up as a blue patch beside an orange one. For the whole ensemble's trend at Alta and Jackson, see <a href="#x-snow">15 days of snow</a>.</p>`;
    };
    const draw = async () => {
      if (busy) return void (again = true);
      busy = true;
      try {
        const total = layer === "total",
          dir = (t) => runFolder(layer, t),
          go = (cv, t, older = null) =>
            layer === "flow" ? drawFlow(cv, "shape", null, at, "phys", dir(t), dir(t), older) : drawTrack(cv, view, null, at, dir(t), 0, total ? "kuchera" : null, newest(), older);
        over.hidden = changing();
        bar.hidden = changing() || beside();
        box.classList.toggle("beside", beside()); // before drawing: a canvas is drawn at the width it has
        const A = changing() ? await go(under, b, dir(a)) : await go(under, a);
        if (!changing()) await go(over, b);
        box.classList.toggle("still", changing());
        el.querySelector(".when").innerHTML = `<b>${changing() ? { total: "Change in total snow", flow: "Change in height, 500 mb" }[layer] : { total: "Total snow, Kuchera ratio", track: "Rain, snow and ice", flow: "Troughs and ridges" }[layer]}<small>${layer === "flow" ? "European ensemble, average" : "European model, high-resolution run"}</small></b><b>${total ? "By " : ""}${mt(A.time, { weekday: "long", month: "short", day: "numeric" })}, ${mt(A.time, { hour: "numeric" })} MT${changing() ? `<small>${zrun(b)} minus ${zrun(a)}</small>` : ""}</b>`;
        el.querySelector(".la").textContent = changing() ? `${zrun(b)} minus ${zrun(a)}` : zrun(a);
        el.querySelector(".lb").textContent = changing() ? "" : zrun(b);
        el.querySelector(".tab").innerHTML = words(A.moved);
        const key = el.querySelector(".key"),
          D2 = LAYERS.diff,
          S = LAYERS.shape;
        key.innerHTML = total ? (changing() ? changeKey() : snowKey()) : layer === "flow" ? (changing() ? D2.stops.map((_, i) => `<span><i style="background:${blend(D2.stops, i)}"></i>${D2.key[i]}</span>`) : S.stops.map((_, i) => `<span><i style="background:${blend(S.stops, i)}"></i>${S.key[i]}</span>`)).join("") : "";
        key.classList.toggle("many", total && !changing());
        el.querySelector(".unitline").textContent = changing() ? (total ? "Inches less or more than the older run" : "Meters lower or higher than the older run") : "";
        el.querySelector(".kinds").innerHTML =
          layer === "track"
            ? `${["Rain", "Snow", "Sleet, freezing rain"].map((n, k) => `<b>${n}</b>${WATER.map((x) => `<i style="background:${x[k + 1]}"></i>`).join("")}`).join("")}<b></b>${WATER.map(([v]) => `<span>${String(v < 0.02 ? 0.02 : v).replace(/^0/, "")}</span>`).join("")}`
            : "";
        el.querySelector('[data-chow="change"]').hidden = layer === "track"; // rain and snow types can't be subtracted
        el.querySelectorAll("[data-chow]").forEach((x) => x.setAttribute("aria-pressed", x.dataset.chow === (changing() ? "change" : beside() ? "beside" : "wipe")));
        el.querySelector(".zoom").hidden = layer === "flow";
        under.onpointermove = (e) => {
          const r = under.getBoundingClientRect(),
            q = changing() && A.read(e.clientX - r.left, e.clientY - r.top);
          if (q) show(e, q);
          else hide();
        };
        under.onpointerdown = under.onpointermove;
        under.onpointerleave = lifted;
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
    /* the slider and the time, kept within what both runs cover and on an hour this map has */
    const settle = () => {
      el.querySelectorAll("select").forEach((s, i) => (s.innerHTML = opt(i ? b : a)));
      sl.step = sl.min = step();
      sl.max = Math.floor(last() / step()) * step();
      sl.value = Math.max(step(), Math.min(+sl.max, Math.round((at - start()) / 36e5 / step()) * step()));
      at = start() + sl.value * 36e5;
      el.querySelectorAll("[data-cend]").forEach((x) => x.setAttribute("aria-pressed", x.dataset.cend === sl.value));
      draw();
    };
    sl.oninput = () => {
      at = start() + sl.value * 36e5;
      settle();
    };
    el.querySelectorAll("select").forEach(
      (s, i) =>
        (s.onchange = () => {
          if (i) b = s.value;
          else a = s.value;
          two(s.value);
          settle();
        }),
    );
    el.querySelectorAll("[data-clayer],[data-cview],[data-chow],[data-cend]").forEach(
      (x) =>
        (x.onclick = () => {
          const d = x.dataset;
          if (d.clayer) {
            layer = d.clayer;
            two();
          }
          else if (d.cview) view = d.cview;
          else if (d.chow) how = d.chow;
          else at = start() + d.cend * 36e5;
          x.parentElement.querySelectorAll("button").forEach((y) => y.setAttribute("aria-pressed", y === x));
          settle();
        }),
    );
    /* The line follows the pointer from the moment it goes down on the picture until it is let go, wherever on the page that happens. A mouse that comes
       back with no button down, or a touch the browser takes over for scrolling, also ends it, so the line can't be left hanging. */
    let held = null;
    const move = (e) => {
      if (e.pointerId !== held) return;
      if (!box.isConnected || (e.pointerType === "mouse" && !e.buttons)) return drop(e);
      const r = box.getBoundingClientRect();
      cut = Math.max(2, Math.min(98, (100 * (e.clientX - r.left)) / r.width));
      place();
    };
    const drop = (e) => {
      if (e.pointerId !== held) return;
      held = null;
      removeEventListener("pointermove", move);
      for (const k of ["pointerup", "pointercancel"]) removeEventListener(k, drop);
    };
    box.onpointerdown = (e) => {
      if (changing() || beside() || e.button > 0) return;
      if (e.pointerType === "mouse") e.preventDefault(); // no text selection or picture drag, either of which would swallow the moves
      if (held != null) drop({ pointerId: held });
      held = e.pointerId;
      addEventListener("pointermove", move);
      for (const k of ["pointerup", "pointercancel"]) addEventListener(k, drop);
      move(e);
    };
    box.ondragstart = () => false;
    bar.onkeydown = (e) => {
      const by = { ArrowLeft: -4, ArrowRight: 4 }[e.key];
      if (!by) return;
      e.preventDefault();
      cut = Math.max(2, Math.min(98, cut + by));
      place();
    };
    draws.push(draw);
    settle();
  });
  return `<div id="cmp"><div class="row pickers"><label>Older run <select>${opt(a)}</select></label><label>Newer run <select>${opt(b)}</select></label></div>
  ${Object.keys(NAME).filter((k) => LISTS[k].length > 1).length > 1 ? `<div class="chips">${chips("layer", Object.entries(NAME).filter(([k]) => LISTS[k].length > 1), layer)}</div>` : ""}<div class="chips hows">${chips("how", [["change", "What changed"], ["beside", "Two maps"], ["wipe", "Slide between them"]], how)}</div>
  <div class="map"><div class="when"></div><div class="pair"><canvas role="img" aria-label="The change between the two runs, or the older run's map"></canvas><canvas role="img" aria-label="The newer run's map"></canvas><span class="la"></span><span class="lb"></span><div class="cut" role="slider" tabindex="0" aria-label="Where one run ends and the other begins" aria-valuemin="0" aria-valuemax="100"></div></div></div>
  <p class="unitline small"></p><div class="key"></div><div class="kinds"></div>
  <label class="play"><span>Time</span><input class="hour" type="range" aria-label="Forecast time"></label>${ends.length ? `<div class="chips scroll"><span class="lead">Through the</span>${ends.map(([s, h]) => `<button class="chip" data-cend="${h}">${esc(s.name)}</button>`).join("")}</div>` : ""}<div class="chips zoom">${chips("view", Object.entries(VIEWS).map(([k, v]) => [k, v.name]), view)}</div><div class="tab"></div></div>`;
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
      return `<div class="sfr"><h3><a href="#${MTN[x.site].slug}">${esc(graded(x.site))}</a><small>${days2(x.first, x.last)}</small></h3>
      <div class="plot" role="img" aria-label="We said ${g(k.ml)} inches, ${g(k.lo)} to ${g(k.hi)}. ${g(x.got)} fell">${ticks.map((t) => `<i class="tick" style="left:${p(t)}"></i><em style="left:${p(t)}">${t}"</em>`).join("")}<i class="w" style="left:${p(k.lo)};width:calc(${p(k.hi)} - ${p(k.lo)})"></i><i class="m" style="left:${p(k.ml)}"></i><i class="fellat" style="left:${p(x.got)}"></i></div>
      <p>Said <b class="said1">${g(k.ml)}"</b>, fell <b>${g(x.got)}"</b><small>${Math.abs(by) < 1 ? "as called" : `${g(Math.abs(by))}" ${by > 0 ? "more" : "less"}`}${out ? ", outside our range" : ""}</small></p></div>`;
    })
    .join("")}</div>`;
}
/* The models our numbers are held against, as each update read them. */
const RIVALS = [
  ["nbm", "NBM", "var(--nbm)"],
  ["nws", "Weather Service", "var(--nws)"],
  ["euro", "European", "var(--ecmwf)"],
  ["amer", "American", "var(--gefs)"],
];
/* The report card: everyone's last number before each storm, beside what fell. NBM read a few miles from the resort (far) is shown but not averaged. */
function reportCard(G) {
  const last = (x) => x.calls.at(-1),
    fair = (x, m) => last(x)[m] != null && !(m === "nbm" && last(x).far),
    off = (list, m) => mean(list.map((x) => Math.abs(last(x)[m] - x.got))),
    say = (v) => `${v.toFixed(1)}"`,
    sum = RIVALS.map(([m, n]) => {
      const L = G.filter((x) => fair(x, m));
      return { m, n, L, them: L.length ? off(L, m) : null, us: L.length ? off(L, "ml") : null, by: L.map((x) => Math.abs(last(x)[m] - x.got) - Math.abs(last(x).ml - x.got)) };
    }),
    cell = (x, m) => {
      const v = m === "ml" ? last(x).ml : last(x)[m];
      if (v == null) return `<td class="n none">–</td>`;
      const shown = m === "ml" ? Math.round(v * 2) / 2 : Math.round(v), // our own come in half inches; the miss is taken from the number shown, so the row adds up
        miss = Math.abs(shown - x.got),
        all = ["ml", ...RIVALS.map(([k]) => k)].filter((k) => k === "ml" || fair(x, k)).map((k) => Math.abs(last(x)[k] - x.got)),
        d = Math.abs(v - x.got),
        best = (m === "ml" || fair(x, m)) && d <= Math.min(...all) + 0.5;
      return `<td class="n${best ? " best" : ""}">${g(shown)}"${m === "nbm" && last(x).far ? "*" : ""}<small>${miss < 0.5 ? "on it" : `off ${g(miss)}`}</small></td>`;
    },
    count = (s) => {
      const [us, them] = [s.by.filter((v) => v > 0.5).length, s.by.filter((v) => v < -0.5).length],
        even = s.by.length - us - them;
      return `We were closer in ${howMany(us)}, ${s.m === "nbm" ? "NBM" : "they were closer"} in ${howMany(them)}${even ? `, and ${howMany(even)} ${even > 1 ? "were" : "was"} a tie` : ""}.`;
    },
    N = sum.find((s) => s.m === "nbm"),
    W = sum.find((s) => s.m === "nws"),
    cycles = Object.entries(Object.groupBy ? Object.groupBy(G, (x) => x.last) : G.reduce((o, x) => ({ ...o, [x.last]: [...(o[x.last] || []), x] }), {})).sort((a, b) => (a[0] < b[0] ? 1 : -1));
  return `<section class="band panel" id="card"><h2>Report card</h2><p>${G.length} storms at our mountains are finished so far, from ${howMany(cycles.length)} rounds of weather. Our last number before each one began missed by ${say(off(G, "ml"))} on average.${N?.L.length ? ` In the ${howMany(N.L.length)} where NBM can be compared fairly, it missed by ${say(N.them)} and we missed by ${say(N.us)}. ${count(N)}` : ""}${W?.L.length ? ` In the ${howMany(W.L.length)} where we saved the Weather Service's number, it missed by ${say(W.them)} and we missed by ${say(W.us)}.` : ""} It's a good start, and it's too few storms to say we're better than anyone yet.</p>
  <div class="scroll"><table class="tbl card5"><thead><tr><th>Mountain</th><th class="n">Fell</th><th class="n us">Ours</th>${RIVALS.map(([, n]) => `<th class="n"><span class="full">${n}</span><span class="tiny">${{ "Weather Service": "NWS", European: "Euro", American: "Amer." }[n] || n}</span></th>`).join("")}</tr></thead>${cycles
    .map(([d, v]) => `<tbody><tr class="grp"><th colspan="7">${days2(v.map((x) => x.first).sort()[0], d)}</th></tr>${[...v].sort((p, q) => q.got - p.got).map((x) => `<tr><td>${esc(graded(x.site))}</td><td class="n"><b>${g(x.got)}"</b></td>${cell(x, "ml")}${RIVALS.map(([m]) => cell(x, m)).join("")}</tr>`).join("")}</tbody>`)
    .join("")}<tbody class="sum"><tr><td>Average miss</td><td></td><td class="n"><b>${say(off(G, "ml"))}</b></td>${sum.map((s) => `<td class="n"><b>${s.them == null ? "–" : say(s.them)}</b></td>`).join("")}</tr><tr><td>Ours, same storms</td><td></td><td></td>${sum.map((s) => `<td class="n">${s.us == null ? "–" : say(s.us)}</td>`).join("")}</tr><tr><td>Storms compared</td><td></td><td class="n">${G.length}</td>${sum.map((s) => `<td class="n">${s.L.length}</td>`).join("")}</tr></tbody></table></div>
  <p class="small">Everyone's last number from before the storm began, against the stake's report. The closest one in each row is shaded, with any other within half an inch of it. ${G.some((x) => last(x).far && last(x).nbm != null) ? "A star means NBM was still being read a few miles from the resort, so it's shown but not counted. " : ""}European and American are the University of Utah's charts as that morning's update read them; in Colorado those are for the nearest pass, not the resort. A dash means no separate number was written down for it.</p></section>`;
}
/* A smooth line through points that never swings past them (monotone cubic), as the part of a path after its first point. */
function smooth(P) {
  const n = P.length,
    d = P.slice(1).map((p, i) => (p[1] - P[i][1]) / (p[0] - P[i][0])),
    m = P.map((_, i) => (!i ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
  return P.slice(1)
    .map((p, i) => {
      const a = P[i],
        h = (p[0] - a[0]) / 3;
      return `C${a[0] + h} ${a[1] + m[i] * h} ${p[0] - h} ${p[1] - m[i + 1] * h} ${p[0]} ${p[1]}`;
    })
    .join("");
}
/* One storm at one mountain, read left to right: our number and range each day we wrote it, the models on the same days, one column naming every line, then a snow
   stake with what it reported piled up a morning at a time. The white line is what fell, back across the forecast. Under it, what moved us.
   Tall figures are only ours and what fell; every other word is one size. (Aybars, Dec 29 2026) */
function closing(x) {
  const id = `cl-${x.site}-${x.first}`,
    has = (k, m) => k[m] != null && !(m === "nbm" && k.far); // NBM read a few miles away is in the tip, not a line
  const draw = () => {
    const el = document.getElementById(id);
    if (!el) return;
    const C = x.calls,
      n = C.length,
      last = C.at(-1),
      W = Math.max(270, el.clientWidth),
      tiny = W < 520, // a phone
      wide = W >= 800,
      most = Math.max(x.got, ...C.flatMap((k) => [k.hi, ...RIVALS.map(([m]) => (has(k, m) ? k[m] : 0))])),
      st = [1, 2, 3, 4, 5, 6, 10, 20].find((s) => most / s <= 6.2) || 30,
      top = Math.max(1, Math.ceil(most / st)) * st,
      tall = tiny ? 250 : wide ? 330 : 290,
      /* the stake, and the snow from foot to foot around it */
      pole = tiny ? 24 : 30,
      side = tiny ? 88 : Math.max(120, Math.min(200, W * 0.2)),
      px = W - side - pole / 2,
      x0 = W - side * 1.37,
      q = (t) => x0 + (W - x0) * t,
      size = Math.min(tiny ? 42 : wide ? 62 : 54, (side - pole / 2 - 9) / (0.42 * (g(x.got).length + 1))), // of what fell, smaller where half an inch makes it long
      /* what fell stands on the snow, and the names at or over it stack up from the white line: a storm near the top of the stake needs room above it for both */
      above = [last.hi, last.ml, last.lo, ...RIVALS.map(([m]) => C.findLast((k) => has(k, m))?.[m])].filter((v) => v != null && v >= x.got).length,
      T = Math.max(26, Math.max(size * 0.85 + 12, above * 20 + 6) - tall * (1 - x.got / top)),
      B = T + tall,
      H = B + 80,
      Y = (v) => B - (tall * v) / top,
      yF = Y(x.got),
      /* the forecast's own part, a slot a day */
      L = wide ? 66 : 0,
      E = x0 + 10 - (tiny ? 84 : wide ? 196 : 174),
      at = (d) => Math.round((day(d) - day(C[0].day)) / 864e5),
      slots = at(last.day) + 1,
      gap = (E - L) / slots,
      X = (k) => L + gap * (at(k.day) + 0.5),
      long = Math.max(3, ...C.map((k) => g(k.ml).length + 1)), // signs in our longest number: a sign is about 0.41 of its size wide
      each = Math.ceil((long * 6.6) / gap),
      fs = Math.round(Math.min(tiny ? 18 : 28, (gap * each * 2.1) / long)),
      room = (k) => X(k) >= fs * 0.21 * (g(k.ml).length + 1),
      told = C.filter((k) => (slots - 1 - at(k.day)) % each === 0 && (each === 1 || room(k))), // a long run of days: every other date, or every third
      line = (f) => C.map((k) => [X(k), Y(f(k))]),
      path = (P) => `M${P[0]}${smooth(P)}`,
      dates = days2(x.first, x.last);
    const hi = line((k) => k.hi),
      lo = line((k) => k.lo).reverse(),
      us = line((k) => k.ml),
      them = RIVALS.map(([m, name, c]) => ({ m, name, c, K: C.filter((k) => has(k, m)) })).filter((r) => r.K.length);
    /* the names and last numbers: one column, each clear of the next and of the white line */
    const col = [
        ...them.map((r) => ({ c: r.c, t: tiny ? { "Weather Service": "NWS", European: "Euro", American: "Amer." }[r.name] || r.name : r.name, k: r.K.at(-1), v: r.K.at(-1)[r.m], s: "n" })),
        { c: "var(--hot)", t: tiny ? "Ours" : "We said", k: last, v: last.ml, s: "o" },
        { c: "var(--soft)", t: tiny ? "High" : "Our high", k: last, v: last.hi, s: "" },
        { c: "var(--soft)", t: tiny ? "Low" : "Our low", k: last, v: last.lo, s: "" },
      ]
        .map((r) => ({ ...r, p: Y(r.v) }))
        .sort((a, b) => a.p - b.p || (a.s === "o" ? -1 : 1)),
      settle = (R, from, to) => {
        R.forEach((r, i) => (r.y = Math.max(r.p, i ? R[i - 1].y + 20 : from)));
        for (let i = R.length - 1; i >= 0; i--) R[i].y = Math.min(R[i].y, i < R.length - 1 ? R[i + 1].y - 20 : to);
      };
    const under = col.filter((r) => r.v < x.got);
    if (yF - 7 + under.length * 20 > B + 5) settle(col, 12, B - 3); // hardly any snow and most of us under it: no room below the white line, so the names share the column and it passes behind them
    else {
      settle(col.filter((r) => r.v >= x.got), 12, yF - 13);
      settle(under, yF + 13, B - 3);
    }
    const a = E + (tiny ? 14 : wide ? 26 : 20),
      inch = (r) => `${r.s === "n" ? Math.round(r.v) : g(r.v)}"`,
      names = col
        .map(
          (r) => `<path d="M${X(r.k)} ${r.p}H${Math.max(X(r.k), E + 2)}L${a - 7} ${r.y}H${a - 3}" fill="none" stroke="${r.c}" stroke-width="1.5" stroke-linejoin="round"${r.k === last ? "" : ' stroke-dasharray="1 4" stroke-linecap="round"'}/><text x="${a + 1}" y="${r.y + 5}" class="nm ${r.s}">${r.t}${tiny ? ` ${inch(r)}` : ""}</text>${tiny ? "" : `<text x="${x0 - 4}" y="${r.y + 5}" text-anchor="end" class="nm ${r.s}">${inch(r)}</text>`}`
        )
        .join("");
    /* the stake's marks, numbered only where the snow leaves them in sight */
    const small = st / (st % 3 === 0 ? 3 : st % 5 === 0 ? 5 : st % 4 === 0 ? 4 : 2),
      marks = Array.from({ length: Math.round(top / small) }, (_, i) => (i + 1) * small)
        .map((v) => {
          const big = Math.abs(v / st - Math.round(v / st)) < 0.01;
          return `<line x1="${big ? px : px + pole - 8}" x2="${px + pole}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--rust)" stroke-width="1.5"/>${big && Y(v) + 17 < yF ? `<text x="${px + pole / 2}" y="${Y(v) + 16}" text-anchor="middle" class="f dk">${g(v)}</text>` : ""}`;
        })
        .join("");
    /* the snow: a layer for each morning that reported some, the newest on top */
    let sum = 0;
    const snow = Object.entries(x.days)
      .filter(([, v]) => v > 0)
      .map(([d, v]) => ({ d, v, a: sum, b: (sum += v) }));
    const drift = [...snow]
        .reverse()
        .map(({ b }, i) => {
          const y = Y(b);
          return `<path d="M${q(0)} ${B}C${q(0.13)} ${B} ${q(0.12)} ${y + 3} ${q(0.27)} ${y}C${q(0.42)} ${y - 3} ${q(0.55)} ${y + 1} ${q(0.68)} ${y + 5}C${q(0.86)} ${y + 11} ${q(0.87)} ${B} ${q(1)} ${B}Z" fill="${i % 2 ? "#dfcbbd" : "var(--ink)"}"/>`;
        })
        .join(""),
      layers = snow.map((z) => (Y(z.a) - Y(z.b) >= 20 ? `<text x="${q(0.5)}" y="${(Y(z.a) + Y(z.b)) / 2 + 7}" text-anchor="middle" class="n dk">${wd(z.d)} ${g(z.v)}"</text>` : "")).join("");
    el.innerHTML = `<svg width="${W}" height="${H}" role="img" aria-label="${C.map((k) => `${md(k.day)}: ${g(k.ml)} inches, ${g(k.lo)} to ${g(k.hi)}`).join("; ")}. What fell: ${g(x.got)} inches">
  ${Array.from({ length: Math.round(top / st) + 1 }, (_, i) => `<line x1="${L}" x2="${E}" y1="${Y(i * st)}" y2="${Y(i * st)}" stroke="var(--line)" opacity="${i ? 0.6 : 1}"/>`).join("")}
  <path d="${path(hi)}L${lo[0]}${smooth(lo)}Z" fill="var(--soft)" opacity=".42"/>
  <line x1="${L}" x2="${px}" y1="${yF}" y2="${yF}" stroke="var(--ink)" stroke-width="2"/>
  ${them.map((r) => { const P = r.K.map((k) => [X(k), Y(k[r.m])]); return `<path d="${path(P)}" fill="none" stroke="${r.c}" stroke-width="2.5" stroke-linecap="round"/><circle cx="${P.at(-1)[0]}" cy="${P.at(-1)[1]}" r="4.5" fill="${r.c}"/>`; }).join("")}
  <path d="${path(us)}" fill="none" stroke="var(--hot)" stroke-width="5" stroke-linecap="round"/><circle cx="${us.at(-1)[0]}" cy="${us.at(-1)[1]}" r="7" fill="var(--hot)"/>
  ${names}
  <line x1="${x0}" x2="${W}" y1="${B}" y2="${B}" stroke="var(--line)"/><rect x="${px}" y="${T - 12}" width="${pole}" height="${tall + 12}" rx="3" fill="#e9d3c4"/>${marks}${drift}${layers}
  <text x="${px + pole + (tiny ? 5 : 9)}" y="${yF - 10}" class="f" style="font-size:${size}px">${g(x.got)}"</text>
  <text x="${q(0.5)}" y="${B + 21}" text-anchor="middle">Fell</text><text x="${q(0.5)}" y="${B + 39}" text-anchor="middle">${dates}</text>
  ${told.map((k) => `<text x="${X(k)}" y="${B + 21}" text-anchor="middle">${gap > 36 ? wd(k.day) : wd(k.day)[0]}</text><text x="${X(k)}" y="${B + 39}" text-anchor="middle">${num(k.day)}</text><text x="${Math.max(X(k), fs * 0.21 * (g(k.ml).length + 1))}" y="${B + 72}" text-anchor="middle" class="f o" style="font-size:${fs}px">${g(k.ml)}"</text>`).join("")}
  <text x="${wide ? 0 : a + 1}" y="${B + 69}" class="o">${tiny ? "Ours" : "We said"}</text>
  ${C.map((k) => `<rect x="${X(k) - gap / 2}" y="${T - 12}" width="${gap}" height="${H - T + 12}" fill="transparent" data-tip="${esc(`<b>${wd(k.day)} ${md(k.day)}'s update</b>Ours: ${g(k.ml)}", range ${g(k.lo)} to ${g(k.hi)}"<br>${RIVALS.filter(([m]) => k[m] != null).map(([m, n]) => `${n}: ${g(Math.round(k[m]))}"${m === "nbm" && k.far ? " (a few miles away)" : ""}`).join("<br>")}`)}"/>`).join("")}</svg>`;
  };
  setTimeout(draw);
  draws.push(draw);
  /* what moved us: each day the number changed, with the models that went the same way since the update before */
  const moves = x.calls.slice(1).flatMap((k, i) => {
      const b = x.calls[i],
        by = k.ml - b.ml;
      if (Math.abs(by) < 1) return [];
      const M = RIVALS.filter(([m]) => k[m] != null && b[m] != null && (k[m] - b[m]) * by > 0 && Math.abs(k[m] - b[m]) >= 0.5 && Math.round(k[m]) !== Math.round(b[m]))
        .sort((p, q) => Math.abs(k[q[0]] - b[q[0]]) - Math.abs(k[p[0]] - b[p[0]]))
        .map(([m, n]) => `${n === "Weather Service" ? "the Weather Service" : n === "NBM" ? n : `the ${n}`} went from ${g(Math.round(b[m]))}" to ${g(Math.round(k[m]))}"${m === "nbm" && (k.far || b.far) ? " (read a few miles away)" : ""}`);
      return [{ k, b, by, M }];
    }),
    k0 = x.calls[0],
    k1 = x.calls.at(-1),
    w = (k) => k.hi - k.lo,
    width = `Our range was ${g(w(k0))}" wide at first (${g(k0.lo)} to ${g(k0.hi)}") and ${g(w(k1))}" wide at the end (${g(k1.lo)} to ${g(k1.hi)}").`,
    big = [...moves].sort((p, q) => Math.abs(q.by) - Math.abs(p.by))[0];
  return `<figure class="cl"><figcaption><b>${esc(graded(x.site))}</b> ${days2(x.first, x.last)}</figcaption><div id="${id}"></div><p>${width}</p>${
    moves.length
      ? `<ul class="moved">${moves.map((m) => `<li><b>${wd(m.k.day)} ${md(m.k.day)}, ${g(m.b.ml)}" to ${g(m.k.ml)}"${m === big && Math.abs(m.by) >= 2 && moves.filter((y) => Math.abs(y.by) === Math.abs(m.by)).length === 1 && moves.length > 1 ? "<em>biggest move</em>" : ""}</b> ${m.M.length ? cap(m.M.join(", and ")) + "." : "None of these models moved much that way, so it came from the local forecasters or our own read."}</li>`).join("")}</ul>`
      : `<p>Our number never moved by an inch or more.</p>`
  }</figure>`;
}
function lookBack() {
  const S = SEASON || { storms: [], fell: {}, skied: [] },
    G = S.storms,
    last = (x) => x.calls.at(-1),
    dates = [...new Set(Object.values(S.fell).flatMap((v) => Object.keys(v)))].sort().slice(-15);
  if (!dates.length) return `<section class="band head"><h1>Look back</h1><p>No morning report of this season is in yet.</p></section>`;
  const long = G.filter((x) => x.calls.length >= 3).sort((p, q) => (p.last < q.last ? 1 : p.last > q.last ? -1 : q.got - p.got));
  const miss = [...G].sort((p, q) => Math.abs(q.got - last(q).ml) - Math.abs(p.got - last(p).ml))[0];
  return `<section class="band head"><h1>Look back</h1>${oldWords()}<p class="lead">${
    G.length
      ? `How the season has gone so far: how our numbers did against the models, what fell, and how each call moved on the way in. The biggest miss was ${esc(graded(miss.site))} on ${days2(miss.first, miss.last)}, where we said ${g(last(miss).ml)}" and ${g(miss.got)}" fell.`
      : "No finished storm to grade yet."
  }</p><p><a class="h-door" href="#how-grading">How the scoring works</a></p></section>
  ${G.length ? reportCard(G) : ""}
  <section class="band"><h2>What fell</h2><p class="sub">Inches on each morning's report at the stake we forecast for. The same table as the next 15 mornings, looking the other way.</p>
  <div class="matrix back" style="--m:${dates.length}"><span class="mr none dates"></span>${dates.map((d) => `<span class="md${weekend(d) ? " we" : ""}">${wd(d)[0]}<s>${wd(d).slice(1)}</s><b>${num(d)}</b></span>`).join("")}${SITES.map((c) => {
    const v = S.fell[c] || {},
      f = D.sites[c].fell;
    return `<a class="mr" href="#${MTN[c].slug}"><b>${esc(graded(c))}</b><small>${Math.round(dates.reduce((t, d) => t + (v[d] || 0), 0))}" since ${md(dates[0])}, ${depth(f)}</small></a>${dates.map((d) => `<span class="mc ours ${v[d] >= 0.5 ? stepOfSnow(v[d]) : "s0"}" data-tip="${esc(`<b>${esc(graded(c))}, ${wd(d)} ${md(d)}</b>${v[d] == null ? "No report read" : `${g(v[d])}" reported`}`)}">${v[d] >= 0.5 ? `${g(Math.round(v[d]))}<u>"</u>` : v[d] == null ? "?" : ""}</span>`).join("")}`;
  }).join("")}</div><p class="small" style="margin-top:12px">Alta is Collins, Jackson is Rendezvous Bowl, Steamboat is the summit. Empty: no new snow. A question mark: no report read.</p></section>
  ${long.length ? `<section class="band panel"><h2>How the number moved as each storm got closer</h2><p class="sub">The thick orange line is our number each day we wrote it, inside our range, and the thin lines are what the models said on the same days. A model's line stops on the last day we saved a number from it, and dots lead from there to its name. The snow around the stake is what it reported, a layer for each morning, and the white line carries that total back across the forecast. The list under each one says which models had moved each time our number did.</p><div class="figs">${long.map(closing).join("")}</div></section>` : ""}
  <section class="band two"><div><h2>Days on snow</h2>${
    S.skied.length
      ? S.skied.filter((x, i, a) => a.findLastIndex((y) => y.day === x.day && y.where === x.where) === i).map((x) => `<div class="says"><h3>${esc(D.sites[x.where]?.name || x.where)}<span>${wd(x.day)} ${md(x.day)}</span></h3><p>${x.worth ? `<b>${esc(x.worth)} of 5.</b> ` : ""}${esc(cap(x.note.split("; ").filter((s) => !/score|not given|overall|better than|side about/.test(s)).join(", ")))}.</p></div>`).join("")
      : "<p>No ski day logged yet.</p>"
  }</div><div>${questions().replace('<section class="band" id="questions">', '<div id="questions">').replace(/<\/section>$/, "</div>")}</div></section>
  ${D.updates?.earlier.length ? `<section class="band panel"><h2>Read an earlier update</h2><p class="sub">Puts that update's words, numbers and calls on every page. Maps and models stay current.</p>${picker()}</section>` : ""}`;
}

/* ---- the design, in words ---- */
/* Every snow number the live app shows, and what became of it here. */
const NUMBERS = [
  ["Our number", "Written twice a day, split over its mornings by when NBM and the NWS have the snow falling", "Yes, by us", "First on every page. Where we have none, the page says none."],
  ["NBM", "Its own snow, from its own ratio", "No", "Kept. It stands in only where we have no number, always outlined. The second NBM amount from another run, under the next ski day, is gone."],
  ["NWS", "The forecast office's own snow", "By the office", "Kept, in the model tables and on each mountain's page."],
  ["European and American averages from Utah's charts", "Utah's snow ratio on the model's water", "No", "Colorado only. At Alta and Jackson they gave a second European and a second American."],
  ["European, European AI and American, 15 days", "Utah's snow ratio, member by member", "Yes, the water is set to what falls there", "The one number for each of them at Alta and Jackson: table, violins, trip and charts."],
  ["European high-resolution run on the violins", "Same as the members", "Yes, the same way", "Kept, inside the European's own row."],
  ["Total snow map and the table under it", "Utah's ratio and Kuchera's, side by side, with a corrected line under each", "Both at once", "One plain Kuchera map, as the model has it, in Explore only. The table is gone."],
  ["HRRR and Utah's RRFS", "HRRR's own snow; Utah's ratio for RRFS", "No", "Next 24 hours only."],
  ["Model amounts quoted in our written words", "Whatever run we read that day", "No", "Left out. They were out of step with the charts within hours."],
];
const thinking = () => `<section class="band head"><h1>What changed in this round</h1></section>
  <section class="band panel two"><div class="md"><h2>Sunday, December 27</h2><ul><li><strong>Two front pages.</strong> A switch at the top of Ahead goes between today's and a shorter one that opens with the decision.</li><li><strong>Colorado past the end of NBM</strong> is one word for the stretch. Tap it for the usual amount beside what the two ensembles have now.</li><li><strong>If Sierra opens late.</strong> Copper's Ski day says where to ski while you wait, on days when a Sierra area may still open or there's 6" or more of new snow.</li></ul></div>
  <div class="md"><h2>&nbsp;</h2><ul><li><strong>Finished storms.</strong> A mountain where the storm is over leaves the list of what's coming and says what fell against what we had said.</li><li><strong>Ski day after 2 pm</strong> plans tomorrow, not the afternoon that's left.</li><li><strong>Mistakes.</strong> I went through every page on a phone, a laptop and a 32-inch screen, light and dark, and fixed what was wrong or clashed.</li></ul></div></section>
  <section class="band panel two"><div class="md"><h2>Overnight, December 27</h2><ul><li><strong>Every mountain has a second page, its 3D map.</strong> You reach it from the mountain's own page, already set to the day you were reading about. A trip links to it too. Home, Explore and Look back don't show it.</li><li><strong>Ski day</strong> follows our forecast: where to start, where to go next and why, with one slider for the hours.</li><li><strong>Scout</strong> is the bare ground: find a run or a jump, color the slopes by steepness, see the sun for any date and time, and measure a drop on a computer.</li></ul></div>
  <div class="md"><h2>&nbsp;</h2><ul><li><strong>Closed terrain is left out of the day's plan.</strong> The maps you use today check a resort's list only on the day itself, so the night before they started Jackson's Sunday at Headwall, which was closed. Here the newest list always counts. A run that was open in the last week stays in, marked "may be back", because wind and patrol close those for a day at a time.</li><li><strong>One reading of the light.</strong> For Alta on Sunday the days table said good light and the map said flat until noon. Now both go by the one we checked against measured sunshine.</li><li><strong>Not here yet:</strong> the ground in midwinter snow, and a page on how the maps work.</li></ul></div></section>
  <section class="band panel two"><div class="md"><h2>From your second notes of December 26</h2><ul><li><strong>Home</strong> shows the next 15 mornings first and what changed under it. Every number has its inch mark, the arrows are big and colored (blue is more, brown is less), and a note says why Colorado's inches stop sooner.</li><li><strong>The trip</strong> says where on each mountain you'd feel the wind, and the box under "Where our number comes from" opens to the full reason ours is lower.</li><li><strong>Mountains</strong> has new pictures, taken from our own 3D maps. Our call is at the top of each page, and the models by morning are now a table of boxes in place of the chart.</li></ul></div>
  <div class="md"><h2>&nbsp;</h2><ul><li><strong>15 days of snow</strong> opens with our read, titles every chart with its place, and has a curve of where the members stand on any morning you slide to.</li><li><strong>Every member, every day</strong> lines up across both places, and the days one model stands apart are a small table.</li><li><strong>Compare two runs</strong> can put both maps next to each other, and the snowfall map's table no longer scrolls in a small box.</li><li><strong>Wide windows</strong> are used in full in Explore, and section titles are always larger than the names under them.</li><li><strong>Good and bad days</strong> now start from the new snow. Jackson's 12" Saturday went from OK to Great, and a powder day with flat light says which trees to ski.</li><li><strong>The writing</strong> for a trip, a storm and the longer range is plain paragraphs now, with no labels like "the case for" or "how sure".</li><li><strong>Warm storms at Alta</strong> are marked on the 15-day chart, because it ran high in them in past winters.</li></ul></div></section>
  <section class="band head"><h2>One model, one number</h2><div class="lead"><p> At any mountain, for the same mornings, each model says the same thing on every page. When two models differ now, it is nearly always the weather they disagree on.</p></div></section>
  <section class="band tight"><h2>Every snow number, and what became of it</h2><div class="scroll"><table class="tbl nums"><thead><tr><th>Number in the live app</th><th>How it becomes inches</th><th>Corrected?</th><th>Here</th></tr></thead><tbody>${NUMBERS.map(([a, b, c, d]) => `<tr><td><b>${a}</b></td><td>${b}</td><td>${c}</td><td>${d}</td></tr>`).join("")}</tbody></table></div></section>
  <section class="band panel two"><div class="md"><h2>What still doesn't line up</h2><ul><li><strong>Our call can sit under the models at Alta and Jackson.</strong> Ours starts from Utah's charts, and the dots are set to what falls at the stakes. For storms due from January 4, Alta's call will start from the dots' own averages, except in warm storms, where they ran far too high in past winters.</li><li><strong>Jackson's dots are now set to Rendezvous Bowl,</strong> not to a gauge on Teton Pass, which left them too low. Cold storms there still read about a fifth low, and mild ones about a fifth high.</li><li><strong>NBM and the NWS bring their own inches.</strong> We can't redo them with the same ratio, so a small part of any gap with them is how they count snow.</li><li><strong>Colorado isn't corrected.</strong> We haven't worked out by how much, so its European and American are as Utah's charts have them.</li></ul></div>
  <div class="md"><h2>Smaller things</h2><ul><li><strong>One clock.</strong> The 15-day charts used to count midnight to midnight. They now count to the 5 am report, like the rest.</li><li><strong>New snow on the week's grid</strong> is our number when we have one. It used to be NBM's.</li><li><strong>A storm already under way</strong> counts what has been reported. Where an update has given a fresh number for what's left, that's the one shown: at Jackson 14" had fallen by Saturday morning, against 10" for the whole storm, and 3" more was due Sunday.</li><li><strong>One color a model.</strong> The NWS and the European AI shared one.</li></ul><h3>Not live yet</h3><p>This is a snapshot of one update. The longer story and the words for each storm are samples, written by hand from the update. If you like this, the written update would have to make them.</p></div></section>`;

/* ---- start ---- */
history.scrollRestoration = "manual";
const PLACE = {}; // how far down each page of this visit was
let LAST = null;
addEventListener("scroll", () => LAST && history.state?.n === LAST.n && (PLACE[LAST.n] = scrollY), { passive: true });
const bySlug = (p) => SITES.find((c) => MTN[c].slug === p);
function route() {
  let p = location.hash.slice(1) || "home";
  const jump = /^(choice\d*|changed|case\d*)$/.test(p) && $(`#main #${CSS.escape(p)}`);
  if (jump) return jump.scrollIntoView();
  draws = [];
  hide();
  p = MOVED[p] || p;
  findStorms();
  const c = bySlug(p),
    onMap = p.startsWith("map-"),
    [html, tab, title] = onMap
      ? [() => ATLAS.page(p.slice(4)), "mountains", "3D map"]
      : c
      ? [() => mountain(c), "mountains", D.sites[c].name]
      : p.startsWith("storm-")
        ? [() => storm(p), "home", STORMS.find((s) => s.id === p)?.name || "Storm"]
        : p in TOOLS
          ? [() => explore(p), "explore", TOOLS[p][0]]
          : { mountains: [mountains, "mountains", "Mountains"], back: [lookBack, "back", "Look back"], explore: [exploreHome, "explore", "Explore"], thinking: [thinking, "", "What changed"], short: [shortHome, "home", ""], trip: [tripPage, "home", "The trip"], go: [go, "", "This morning"], ...window.STORY?.pages, ...window.HOW?.pages }[p] || [home, "home", ""];
  document.documentElement.classList.toggle("on-map", onMap);
  window.STORY?.leave();
  window.PEAK?.leave();
  if (!(p === "go" && goDrawn)) $("#main").innerHTML = (p === "go" || onMap ? "" : goBar() + oldNote()) + html();
  goDrawn = false;
  try {
    window.STORY?.arrive(p);
    window.PEAK?.arrive();
  } catch (e) {
    setTimeout(() => {
      throw e; // the page still reads without its moving map, and the check that opens every page (app_open.py) still hears of it
    });
  }
  askCount();
  const app = D.sample ? "Storm Chaser v2" : "Storm Chaser";
  document.title = title ? `${title} | ${app}` : app;
  document.querySelectorAll("#nav a").forEach((a) => (a.hash === "#" + tab ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
  const on = $(".subnav [aria-current]");
  if (on) on.parentElement.scrollLeft = on.offsetLeft - 40;
  /* Going back lands where you were. An entry made by a link is new and opens at the top; one we have been on carries its number. */
  if (!history.state?.n) history.replaceState({ n: Date.now(), map: onMap, prev: onMap && !!LAST && (!LAST.map || LAST.prev) }, "");
  LAST = history.state;
  const y = PLACE[LAST.n] || 0;
  scrollTo(0, y);
  if (y) requestAnimationFrame(() => scrollTo(0, y));
  if (/^(choice\d*|changed|case\d*)$/.test(p)) $(`#${p}`)?.scrollIntoView();
}
/* What a box or a word says when you point at it or tap it. A finger's pointerover names what it touched. The click after it can name a button nearby
   instead (iPhones do that) or, on a plain box, never come. So the click only counts when no pointerover came, or from the keyboard. */
let pointed = 0,
  under = null;
const tipped = (e) => {
  const t = e.target.closest?.("[data-tip]");
  if (t) show(e, t.dataset.tip);
  else if (!e.target.closest?.("canvas")) hide();
};
addEventListener("pointerover", (e) => {
  pointed = e.timeStamp;
  under = e.target;
  tipped(e);
});
/* A word of the 15 mornings opens what is behind it. A tap on the box beside it can come as a click on the word, so what the finger touched decides. */
addEventListener("click", (e) => {
  const b = e.target.closest?.(".farsay[aria-controls]");
  if (!b || (e.detail && under && !b.contains(under))) return;
  b.setAttribute("aria-expanded", !(document.getElementById(b.getAttribute("aria-controls")).hidden = b.getAttribute("aria-expanded") === "true"));
});
addEventListener("click", (e) => {
  if (e.detail) return e.timeStamp - pointed > 900 && tipped(e);
  const r = e.target.getBoundingClientRect?.();
  if (r) tipped({ target: e.target, clientX: r.left, clientY: r.bottom });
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
  /* the morning's page needs nothing from the rest of the site's data, so it is drawn before that has come, and stays when that fails */
  if (location.hash === "#go") {
    $("#main").innerHTML = go();
    goDrawn = true;
  }
  try {
    const soft = (u) => getJSON(u).catch(() => null),
      [d, f, runs, season, alta, plume, ski, known, words, lows] = await Promise.all([getJSON("data/app.json").then(plainly), soft("data/flow.json"), soft("data/runs.json"), soft("season.json"), soft("alta.json"), farOut().catch(() => null), soft("skiday.json"), soft("maps/local.json"), soft("data/far-words.json"), soft("data/lows.json")]);
    SKIDAY = ski;
    KNOWN = known;
    D = LIVE = d;
    falling(D.sites);
    D.runList = runs || {};
    D.lows = lows && Date.parse(D.made) - Date.parse(lows.run) < 36 * 36e5 ? lows : null; // an old run says nothing about today's fork
    D.flow = f || { run: d.made };
    D.snow = d.snow || {};
    SEASON = season;
    ALTA = alta;
    PLUME = plume;
    FARWORD = words;
    oneNumber();
    Object.assign(D.sites.SMASS, { name: "Highlands", full: "Aspen Highlands" }); // skied at Highlands, graded at Snowmass (Aybars, Dec 26 2026)
    $("#asof").textContent = D.sample ? `Snapshot from ${mt(D.made, { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" })}` : `Updated ${mt(D.made, { weekday: "short", hour: "numeric", minute: "2-digit" })}`;
    $("#foot").innerHTML = `${!D.sample ? runsShown() : `<p>An experiment, not the live app: a snapshot from ${mt(D.made, { weekday: "long", month: "long", day: "numeric", hour: "numeric", minute: "2-digit" })} that doesn't update. <a href="#thinking">What changed in this round</a>. <a href="#go">What a GO morning looks like</a>, with December 22 as the example.</p>`}
    <p>Storm track, total snow and flow maps: ECMWF open data (CC BY 4.0), the 9 km fields by way of <a href="https://open-meteo.com/">Open-Meteo</a>, changed by us: averaged, smoothed or turned into snow, cropped and drawn. Utah snow ratio: <a href="https://doi.org/10.1175/WAF-D-24-0233.1">Veals and others, 2025</a>. The AI ensemble is ECMWF's AIFS. Normals: NOAA PSL. Snow map: NOAA National Blend of Models. Ensembles: Open-Meteo (CC BY 4.0). Utah Snow Ensemble and the hourly chart: University of Utah. Ski-day weather and alerts: National Weather Service. Avalanche danger: avalanche.org. Terrain: AWS Terrain Tiles. Mountain pictures: drawn by us from USGS 3DEP terrain. Lines: Natural Earth. Resort boundaries: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, via OpenSkiMap.</p><p><a class="h-door" href="#how">How it works: the forecast, the maps and the scores</a></p><p>A personal forecast, not an avalanche or road-safety product.</p>`;
    addEventListener("hashchange", route);
    Promise.all(["700 14px NationalPark", "800 30px StakeFigures"].map((f) => document.fonts?.load(f))).then(redraw, redraw); // the maps are drawn, not set, so they need both fonts in hand
    route();
    if (!D.sample) goLive();
  } catch (e) {
    console.error(e);
    if (goDrawn) return;
    if (FRONT && !SET && !location.search && navigator.serviceWorker?.controller) return location.replace("?saved" + location.hash);
    $("#main").innerHTML = `<p class="loading">The forecast didn't load. <a href="${WORDS_AT}">Read our newest words on GitHub</a>.</p>`;
  }
})();
