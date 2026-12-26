/* Storm Chaser v2 (experimental). Shared pieces: dates, numbers, storms, and one line of days for each mountain.
   Every number comes from the same files as the live app (data/app.json, data/radar.json); nothing is forecast here. */
"use strict";
const $ = (s, el = document) => el.querySelector(s),
  $$ = (s, el = document) => [...el.querySelectorAll(s)],
  esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt()};`);
const day = (s) => {
    const [y, m, d] = s.split("-").map(Number);
    return new Date(y, m - 1, d);
  },
  iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`,
  plus = (s, n) => {
    const d = day(s);
    d.setDate(d.getDate() + n);
    return iso(d);
  },
  fmt = (s, o) => day(s).toLocaleDateString("en-US", o),
  wd = (s) => fmt(s, { weekday: "short" }),
  md = (s) => fmt(s, { month: "short", day: "numeric" }),
  num = (s) => String(day(s).getDate()),
  long = (s) => fmt(s, { weekday: "long", month: "long", day: "numeric" }),
  weekend = (s) => [0, 6].includes(day(s).getDay()),
  mt = (t, o = { weekday: "short", hour: "numeric" }) => new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", ...o }),
  mtDay = (t) => new Date(t).toLocaleDateString("en-CA", { timeZone: "America/Denver" }),
  mtHour = (t) => +new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", hour: "numeric", hourCycle: "h23" }),
  /* a model run is named by its start in UTC, as every weather site does */
  zrun = (t) => ((d) => `${String(d.getUTCHours()).padStart(2, "0")}z ${d.getUTCMonth() + 1}/${d.getUTCDate()}`)(new Date(t)),
  span = (a, b) => (a === b ? md(a) : `${md(a)}–${day(a).getMonth() === day(b).getMonth() ? num(b) : md(b)}`),
  g = (x) => String(+(+x).toFixed(1)),
  cap = (s) => s.charAt(0).toUpperCase() + s.slice(1),
  minus = (x) => String(x).replace("-", "−"),
  mean = (v) => v.reduce((a, b) => a + b, 0) / v.length,
  amount = (x) => (x == null ? "n/a" : x < 0.2 ? "None" : x < 1 ? 'Under 1"' : `${Math.round(x)}"`);
const store = {
  get(k) {
    try {
      return localStorage.getItem("sc2-" + k);
    } catch {
      return null;
    }
  },
  set(k, v) {
    try {
      localStorage.setItem("sc2-" + k, v);
    } catch {
      /* private window */
    }
  },
};
/* ---- words ---- */
const inline = (s) =>
  esc(s)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\[([^\]]+)\]\((https:[^)\s]+)\)/g, '<a href="$2">$1</a>');
function words(text) {
  const out = [];
  let list = false;
  for (const l of (text || "").split("\n")) {
    const b = l.match(/^\s*[-*] (.+)/);
    if (b) {
      if (!list) out.push("<ul>");
      list = true;
      out.push(`<li>${inline(b[1])}</li>`);
      continue;
    }
    if (list) out.push("</ul>");
    list = false;
    if (l.trim()) out.push(`<p>${inline(l.trim())}</p>`);
  }
  return out.join("") + (list ? "</ul>" : "");
}
/* ---- pointer notes ---- */
const tip = $("#tip"),
  hideTip = () => (tip.hidden = true),
  showTip = (e, html) => {
    tip.innerHTML = html;
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    tip.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, e.clientX + 14)) + "px";
    tip.style.top = (e.clientY - r.height - 14 < 8 ? e.clientY + 18 : e.clientY - r.height - 14) + "px";
  };
addEventListener("pointermove", (e) => {
  const t = e.target.closest?.("[data-tip]");
  if (t) showTip(e, t.dataset.tip);
  else if (!e.target.closest?.("canvas")) hideTip();
});
addEventListener("scroll", hideTip, { passive: true });

/* ---- the forecast ---- */
let D, R, STORY;
const S = { site: null, day: null }; // the mountain and the day picked: kept from page to page
/* In the order of the drive from Denver. slug: the page's address. pic: the drawn mountain. map: the 3D map's key. x: which part of the picture a narrow screen keeps. */
const MTN = {
  CABTP: { slug: "winter-park", pic: "winterpark", map: "winterpark", x: 58, region: "colorado" },
  SCEC2: { slug: "a-basin", pic: "abasin", map: "abasin", x: 38, region: "colorado" },
  CO070: { slug: "copper", pic: "copper", map: "copper", x: 60, region: "colorado" },
  SMASS: { slug: "snowmass", pic: "snowmass", map: "snowmass", x: 66, region: "colorado" },
  STORM: { slug: "steamboat", pic: "steamboat", map: "steamboat", x: 50, region: "colorado" },
  CLN: { slug: "alta", pic: "altabird", map: "altabird:Alta", x: 62, region: "utah" },
  JHRV: { slug: "jackson", pic: "jackson", map: "jackson", x: 58, region: "wyoming" },
};
const SITES = Object.keys(MTN),
  name = (c) => (c === "CLN" ? "Alta" : D.sites[c].name),
  both = (c) => (c === "CLN" ? "Alta and Snowbird" : D.sites[c].name),
  bySlug = (s) => SITES.find((c) => MTN[c].slug === s);
/* Snow on the ground is one colour scale everywhere, the one the snowfall maps use: a colour always means the same amount. */
const SNOW = [
  [0.2, "#dbe7ee", "#12282b"],
  [1, "#c3d8e6", "#12282b"],
  [3, "#86aecb", "#12282b"],
  [6, "#355985", "#ffffff"],
  [10, "#4a1590", "#ffffff"],
  [15, "#a1259a", "#ffffff"],
  [20, "#e833a3", "#ffffff"],
];
const snowStep = (v) => SNOW.filter((s) => s[0] <= v).at(-1),
  snowStyle = (v) => ((s) => (s ? `background:${s[1]};color:${s[2]}` : ""))(snowStep(v));

/* A storm: every one of our numbers whose mornings overlap, at any mountain. The words for it come from story.json. */
let STORMS = [];
function findStorms() {
  const all = SITES.flatMap((c) => D.sites[c].calls.map((k) => ({ site: c, ...k }))).sort((a, b) => (a.first < b.first ? -1 : 1)),
    out = [];
  for (const k of all) {
    const s = out.at(-1);
    if (s && k.first <= s.last) {
      s.calls.push(k);
      if (k.last > s.last) s.last = k.last;
    } else out.push({ first: k.first, last: k.last, calls: [k] });
  }
  for (const s of out) {
    s.id = `storm-${s.first.slice(5)}`;
    s.calls.sort((a, b) => b.ml - a.ml);
    const w = (STORY.storms || []).find((x) => x.first <= s.last && x.last >= s.first) || {};
    s.w = w;
    s.name = w.name || `${wd(s.first)} storm`;
    s.falls = [plus(s.first, -1), plus(s.last, -1)]; // the days it snows; the reports are the mornings after
    const days = (day(s.falls[0]) - day(D.today)) / 864e5;
    s.stage = days <= 0 ? 3 : days <= 3 ? 2 : days <= 7 ? 1 : 0;
  }
  STORMS = out;
}
const STAGES = ["First hint", "Taking shape", "Dialing in", "Snowing"];

/* The first morning still to come: today's before noon, else tomorrow's. */
const firstMorning = () => (mtHour(D.made) < 12 ? D.today : plus(D.today, 1));
/* The next 15 mornings at one mountain. in: new snow on that morning's 5 am report; show: the same, rounded so a storm's mornings add up to
   its total. src: ours where we have a number, else NBM, else the average of
   the three big ensembles (Alta and Jackson only), else nothing. */
const memo = {};
function line(c) {
  if (memo[c]) return memo[c];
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
    let left = Math.round((k.ml - v.reduce((t, o) => t + (o.show = Math.floor(o.in / unit) * unit), 0)) / unit);
    for (const o of [...v].sort((a, b) => b.in - b.show - (a.in - a.show))) if (left-- > 0) o.show += unit;
    for (const [d, o] of Object.entries(mine)) ours[d] ??= o;
  }
  const start = firstMorning();
  return (memo[c] = Array.from({ length: 15 }, (_, i) => {
    const d = plus(start, i),
      nbm = s.mornings.find((m) => m.d === d)?.nbm,
      wx = (s.days || []).find((x) => x.d === d),
      odds = Object.values(s.wet || {})
        .map((v) => v[plus(d, -1)])
        .filter((v) => v != null),
      wet = odds.length > 1 ? mean(odds) : null,
      e = spread(c, d, d),
      o = ours[d];
    const inches = o ? o.in : (nbm ?? e?.avg ?? null),
      src = o ? "ours" : nbm != null ? "nbm" : e ? "ens" : null,
      sky = wx?.sky ?? (wet == null ? 40 : 18 + 0.75 * wet);
    return { d, i, in: inches, show: o ? o.show : inches == null ? null : Math.round(inches), src, call: o?.k, wx, wet, ens: e, cloud: Math.max(0, Math.min(1, Math.max(sky / 100, inches ? 0.5 + inches / 14 : 0))) };
  }));
}
/* ---- the three ensembles (radar.json), in inches ---- */
const MODELS3 = ["European", "European AI", "American"],
  COLOR = { European: "var(--m1)", "European AI": "var(--m2)", American: "var(--m3)" };
const STEP = 6 * 36e5,
  LAST = 60;
let RUNS = [];
const avgAt = (n, t, c, i) => mean(R.runs[n][t][c].map((m) => m[i])) / 10;
const quant = (v, q) => {
  const s = [...v].sort((a, b) => a - b),
    p = (s.length - 1) * q,
    i = p | 0;
  return s[i] + ((s[i + 1] ?? s[i]) - s[i]) * (p - i);
};
/* Every member's snow over a set of morning reports, 5 am to 5 am. */
function membersFor(c, first, last, t = RUNS[0]) {
  if (!t || !R.runs.European[t]?.[c]) return null;
  const at = Date.parse(t),
    step = (d) => Math.round((Date.parse(`${d}T12:00Z`) - at) / STEP),
    a = Math.max(0, step(plus(first, -1))),
    b = step(last);
  if (b > LAST || b <= a) return null;
  return Object.fromEntries(MODELS3.map((n) => [n, R.runs[n][t][c].map((m) => (m[b] - m[a]) / 10)]));
}
/* Those runs in short: the average, and the middle eight in ten, each model family counted the same. */
function spread(c, first, last) {
  const m = membersFor(c, first, last);
  if (!m) return null;
  const v = Object.values(m),
    of = (f) => mean(v.map(f));
  return { avg: of(mean), lo: of((x) => quant(x, 0.1)), hi: of((x) => quant(x, 0.9)) };
}
/* The mornings a storm's models are read on at one mountain: our own number's, else the storm's, plus the next one where it is still snowing. */
function readOn(c, s) {
  const k = s.calls.find((x) => x.site === c),
    next = STORMS[STORMS.indexOf(s) + 1]?.first || "9999";
  let to = k?.last || s.last;
  if (!k) for (const m of D.sites[c].mornings) if (m.d === plus(to, 1) && m.d < next && m.nbm >= 0.5 && to < plus(s.last, 2)) to = m.d;
  const from = k?.first || s.first;
  return [from < firstMorning() ? firstMorning() : from, to];
}
/* Every model's own number for the same mornings. */
function sameMornings(c, a, b) {
  const s = D.sites[c],
    n = (day(b) - day(a)) / 864e5 + 1,
    sum = (k) => {
      const v = s.mornings.filter((m) => m.d >= a && m.d <= b && m[k] != null);
      return v.length === n ? v.reduce((t, m) => t + m[k], 0) : null;
    },
    fam = (k) => {
      const p = s.cum?.[k]?.[plus(a, -1)],
        q = s.cum?.[k]?.[b];
      return p && q ? Math.max(0, q[0] - p[0]) : null;
    },
    m = membersFor(c, a, b),
    e = (n, k) => (m ? mean(m[n]) : k ? fam(k) : null);
  return { NBM: sum("nbm"), NWS: sum("nws"), European: e("European", "ecmwf"), "European AI": e("European AI"), American: e("American", "gefs") };
}
const SIGN = (c) => `<span class="sign ${c || "none"}">${c || "Ahead"}</span>`;
/* Our call for a storm, if one stands. */
const callFor = (s) =>
  Object.entries(D.decisions)
    .flatMap(([r, v]) => v.map((x) => ({ region: r, ...x })))
    .filter((x) => x.from <= s.last && plus(x.to || x.from, 1) >= s.first)
    .sort((a, b) => "GWS".indexOf(a.call[0]) - "GWS".indexOf(b.call[0]))[0];
