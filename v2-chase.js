/* The storm chasing page (Aybars's pick of Dec 30 2026, "the trip as one board", paced by questions): our case and the second opinion side by side, the trip's days as one board,
   how sure our number is, what staying home would bring, how often a cycle this big comes, and every storm at every mountain.
   Words: the update's own row (take, text, decide). Numbers and headings: worked out here by a rule from what the rest of the page shows, never picked for one storm. Styles: chase.css.
   Loaded after story.js and before pages.js, whose functions it uses once the forecast is in. */
"use strict";
const CHASE = (() => {
const sum = (L) => L.reduce((t, m) => t + (m.v || 0), 0),
  total = (L) => sum(L.map((m) => ({ v: Math.round(m.v || 0) }))), // adds up the boxes as they are shown
  short = (c) => (c === "CLN" ? "Alta" : D.sites[c].name),
  reports = (k) => days2(k.first, k.last).replaceAll(" ", "\u00a0"),
  paras = (P) => P.map((p) => `<p>${inline(cap(tidy(p)))}</p>`).join("");
/* a question, its answer as the heading, and what stands under it */
const asks = (q, say) => `<div class="ch-ask"><p class="ch-q">${q}</p><h2>${say}</h2></div>`;
/* a round scale for a few ranges: its top and how far apart its marks are */
const scaleTo = (hi) => {
  const step = hi <= 5 ? 1 : hi <= 10 ? 2 : hi <= 25 ? 5 : hi <= 60 ? 10 : 20,
    max = Math.max(step, Math.ceil(hi / step) * step);
  return { max, step, n: max / step, at: (v) => `${(100 * v) / max}%` };
};
const axis = (S, cls = "") => `<span class="ch-axis${cls}" aria-hidden="true">${Array.from({ length: S.n + 1 }, (_, i) => `<i style="left:${S.at(i * S.step)}">${i * S.step}"</i>`).join("")}</span>`;
/* our range for one storm: possible, likely, most likely, over the scale's marks */
const range = (k, S) => `<span class="ch-range" style="--n:${S.n}"><i class="w" style="left:${S.at(k.lo)};width:${S.at(k.hi - k.lo)}"></i>${k.band ? `<i class="b" style="left:${S.at(k.band[0])};width:${S.at(k.band[1] - k.band[0])}"></i>` : ""}<i class="m" style="left:${S.at(k.ml)}"></i></span>`;
const ends = (k) => `${k.band ? `Likely <span class="nb">${g(k.band[0])}–${g(k.band[1])}",</span> possible` : "Possible"} <span class="nb">${g(k.lo)}–${g(k.hi)}"</span>`;
const KEY = '<span class="kk"><span class="k m"></span> Most likely</span> <span class="kk"><span class="k b"></span> Likely</span> <span class="kk"><span class="k w"></span> Possible</span>';

/* ---- one trip ---- */
/* its days still to come and the one after, its places (the ones away from home, or a Colorado trip's own), and its case in two voices. Under a SKIP the update's paragraphs
   are its second opinion alone, so the call's own words stand first (Aybars, Dec 28 2026). */
function facts(x) {
  const from = firstMorning() > x.first ? firstMorning() : x.first,
    away = x.sites.filter((c) => MTN[c].region !== "colorado"),
    [own, second] = voices(x);
  return {
    x,
    from,
    to: plus(x.last, 1),
    away,
    at: away.length ? away : x.sites,
    own: x.call === "SKIP" || !own.length ? [x.text, ...own] : own,
    second: second.map((p) => p.replace(/^\*\*[^*]+\*\*\s*/, "")),
    said: cap(verdict(x).replace(/\*\*/g, "").replace(/^Second opinion:\s*/, "").replace(/\.$/, "")),
    parts: STORMS.filter((s) => s.last >= from && s.first <= plus(x.last, 1)),
  };
}
/* The whole run of storms a trip sits in at one place: ours that follow each other with no dry morning between, back to the first and on to the last, with what has already been reported of them. */
function cycle(c, F) {
  const L = D.sites[c].calls.map((k) => ({ first: k.before?.first || k.first, last: k.last })).sort((p, q) => (p.first < q.first ? -1 : 1)),
    hit = L.filter((k) => k.last >= F.from && k.first <= F.to);
  let a = hit[0]?.first || F.from;
  let b = hit.map((k) => k.last).sort().at(-1) || F.x.last;
  for (const k of [...L].reverse()) if (k.last >= plus(a, -1) && k.first < a) a = k.first;
  for (const k of L) if (k.first <= plus(b, 1) && k.last > b) b = k.last;
  return [a < F.x.first ? a : F.x.first, b < F.to ? F.to : b];
}
/* the board's days: that run at any of the trip's places, at most three mornings either side of the trip */
function span(F) {
  const runs = F.at.map((c) => cycle(c, F)),
    a = runs.map((r) => r[0]).sort()[0],
    b = runs.map((r) => r[1]).sort().at(-1),
    [least, most] = [plus(F.x.first, -3), plus(F.x.last, 3)];
  return [a < least ? least : a, b > most ? most : b];
}
/* a place's mornings from a to b: what was reported, then what is still to come */
const between = (c, a, b) => [...D.sites[c].fell.days.filter((m) => m.d < firstMorning() && m.in != null).map((m) => ({ d: m.d, v: m.in, src: "fell" })), ...line(c)].filter((m) => m.d >= a && m.d <= b);

/* ---- the board: a column a morning, the trip's own in a frame, and two totals ---- */
/* c: one place with its snow, density and wind. rows: places with their snow alone. */
function grid(F, c, rows, [a, b]) {
  const x = F.x,
    days = daysFrom(a, b),
    out = (d) => (d < x.first ? " pre" : d > x.last ? " post" : ""),
    pre = days.filter((d) => d < x.first).length,
    post = days.filter((d) => d > x.last).length,
    mine = days.length - pre - post,
    box = (m, d, cls) => `<span class="mc ${m ? look(m) : "theirs"} ${m?.v >= 0.5 && m.src !== "fell" ? stepOfSnow(Math.round(m.v)) : "s0"}${cls}${out(d)}">${m?.v == null ? "–" : `${g(look(m) === "theirs" ? Math.round(m.v) : m.v)}"`}</span>`,
    snow = (h, cls) => ((L) => days.map((d) => box(L.find((m) => m.d === d), d, cls)).join(""))(between(h, a, b)),
    whole = F.at.every((h) => ((r) => r[0] >= a && r[1] <= b)(cycle(h, F))) ? "Whole cycle" : `All ${days.length} mornings`, // a long run doesn't fit on the board
    /* the ski days and the whole board: [inches or a dash, whether a number of ours is in it (else it is set as the models' are), how many mornings have a number when some don't] */
    both = (h) => ((L) => [days.filter((d) => !out(d)), days].map((D) => ((v) => [v.length ? `${total(v)}"` : "–", v.some((m) => look(m) !== "theirs"), v.length && v.length < D.length ? `${v.length} of ${D.length} days` : ""])(L.filter((m) => m.v != null && D.includes(m.d)))))(between(h, a, b)),
    sums = (h, cls) => both(h).map(([v, us, of], i) => `<span class="tot${i ? " all" : ""}${cls}${us ? "" : " models"}"><b>${v}</b>${of ? `<small>${of}</small>` : ""}</span>`).join(""),
    beside = (h) => `<span class="both">${both(h).map(([v, , of], i) => `<b${i ? ' class="all"' : ""}>${v}</b> ${i ? whole.toLowerCase() : "ski days"}${of ? ` (${of})` : ""}`).join(" ")}</span>`, // a phone has no room for two more columns
    head = (n, cls, long, small) => (n ? `<span class="over${cls}" style="grid-column:span ${n}"><i class="wide">${n === 1 && days.length > 8 ? small : long}</i><i class="thin">${small}</i></span>` : ""),
    Q = c ? days.map((d) => quality(c, d)) : [],
    mph = (v, hard, d) => `<span class="q w${v >= hard ? " strong" : ""}${out(d)}">${v == null ? "–" : `<b>${v}</b> mph`}</span>`,
    gone = '<span class="gone"></span><span class="gone"></span>';
  return `<div class="ch-board trip${days.length > 8 ? " many" : ""}" style="--n:${days.length};--a:${pre};--t:${mine}"><i class="frame"></i>
  <span class="l gone"></span>${head(pre, " pre", pre > 1 ? "Before you get there" : "The day before", "Before")}${head(mine, "", "Your ski days", "Your ski days")}${head(post, " post", post > 1 ? "After you leave" : "The day after", "After")}<span class="over tot">Ski days</span><span class="over tot">${whole}</span>
  <span class="l gone"></span>${days.map((d) => `<span class="dd${out(d)}">${wd(d)}<b>${num(d)}</b></span>`).join("")}<span class="dd tot">${days2(x.first, x.last)}</span><span class="dd tot">${days2(a, b)}</span>
  ${
    c
      ? `<span class="l place"><b>${esc(NAME(c))}</b><i class="wide">new snow, 5 am report</i>${beside(c)}</span>${snow(c, " tall")}${sums(c, "")}
  ${Q.some((q) => q.slr) ? `<span class="l"><b>Snow density</b>heavy to light</span>${Q.map((q, i) => `<span class="q ratio ${q.word || ""}${out(days[i])}">${q.slr ? `<b>${cap(q.word)}</b> ${q.slr}:1` : "–"}</span>`).join("")}${gone}` : ""}
  <span class="l"><b>Wind up top</b>10,000 ft, 11 AM</span>${Q.map((q, i) => mph(q.wind, 35, days[i])).join("")}${gone}
  ${Q.some((q) => q.gust != null) ? `<span class="l"><b>${WIND_AT[c] ? "Gusts, lower down" : "Gusts"}</b>${WIND_AT[c] ? `near ${WIND_AT[c][0]} ft` : "at the resort"}</span>${Q.map((q, i) => mph(q.gust, 40, days[i])).join("")}${gone}` : ""}`
      : ""
  }
  ${rows.map((h) => `<a class="l place" href="#${MTN[h].slug}"><b>${esc(D.sites[h].name)}</b>${beside(h)}</a>${snow(h, "")}${sums(h, " less")}`).join("")}</div>`;
}
/* the trip's biggest morning, or two that are close, at whichever of its places has it */
function whichDays(F) {
  const mine = F.at.map((c) => [c, line(c).filter((m) => m.d >= F.from && m.d <= F.x.last && m.v != null)]),
    [c, L] = mine.sort(([, p], [, q]) => Math.max(0, ...q.map((m) => m.v)) - Math.max(0, ...p.map((m) => m.v)))[0],
    top = Math.max(0, ...L.map((m) => m.v)),
    B = biggest(L),
    n = (m) => `${g(m.src === "ours" || m.src === "fell" ? m.v : Math.round(m.v))}"`,
    where = `${F.at.length > 1 ? ` at ${esc(short(c))}` : ""}${L.length < daysFrom(F.from, F.x.last).length ? ", of the days with a number" : ""}`,
    by = B.length && B.every((m) => m.src !== "ours") ? ", by the models" : "";
  if (F.from > F.x.last) return "The last of your ski days has reported";
  if (!L.length) return "These days are past our 15 mornings";
  if (top < 1) return "None of your ski days has new snow yet";
  if (!B.length) return `No one morning stands out${where}: up to ${n(L.find((m) => m.v === top))} at a time`;
  if (B.length > 1) return `${B.map((m) => fullDay(m.d)).join(" and ")} ${top >= 6 ? "are the big mornings" : "have the most"}${where}: ${n(B[0]) === n(B[1]) ? `${n(B[0])} each` : B.map(n).join(" and ")}${by}`;
  const word = quality(c, B[0].d).word;
  return `${fullDay(B[0].d)} ${top >= 6 ? "is the big morning" : "has the most"}${where}: ${n(B[0])} on the report${word ? `, ${word} snow` : ""}${by}`;
}

/* ---- how sure our number is, in three boxes ---- */
/* our own calls that touch the trip at its places */
const ours = (F, ok = () => true) => F.at.flatMap((c) => D.sites[c].calls.filter((k) => !over1(k) && k.last >= F.from && k.first <= F.x.last && ok(k)).map((k) => ({ c, k }))).sort((p, q) => q.k.ml - p.k.ml);
const saidWhere = (F, c) => (F.at.length > 1 ? `${esc(NAME(c))}, ` : "");
/* One storm's number, update by update, drawn for the width it has. An update's number for other mornings than the storm has now isn't in trend. */
function moves(k, w, h) {
  /* the hour an update was written: its own clock time when it has one ("1:15 pm"), or about when that kind comes (app_data.py, "trend") */
  const hour = (t) => {
    const [, H, m, half] = /^(\d+)(?::(\d+))?\s*([ap])m/i.exec(t.at || "") || [];
    return H ? (H % 12) + (m || 0) / 60 + (half.toLowerCase() === "p" ? 12 : 0) : t.mid ? 10 : t.pm ? 16 : 5;
  };
  const T = k.trend.map((t) => ({ ...t, at: Date.parse(`${t.day}T00:00Z`) + hour(t) * HOUR })),
    S = scaleTo(Math.max(...T.map((t) => t.ml)) + 1),
    d0 = T[0].day,
    n = Math.round((Date.parse(T.at(-1).day) - Date.parse(d0)) / 864e5) + 1,
    every = Math.ceil((n * 34) / (w - 60)), // dates it has room for
    X = (ms) => 34 + ((ms - Date.parse(d0)) / 864e5 / n) * (w - 56),
    Y = (v) => 20 + (h - 50) * (1 - v / S.max),
    said = [];
  /* a number at each dot where it moved and at the last one: under the line at a low before a rise, and left out where it would sit on a newer one */
  for (let i = T.length - 1; i >= 0; i--) {
    if (i < T.length - 1 && T[i - 1]?.ml === T[i].ml) continue;
    const at = { i, x: X(T[i].at), y: Y(T[i].ml) + (T[i + 1]?.ml > T[i].ml ? 24 : -12) };
    if (said.every((q) => Math.abs(q.x - at.x) > 27 || Math.abs(q.y - at.y) > 15)) said.push(at);
  }
  return `<svg class="ch-moves" viewBox="0 0 ${w} ${h}" role="img" aria-label="Our number update by update: ${T.map((t) => `${md(t.day)}, ${t.ml} inches`).join("; ")}">${Array.from({ length: S.n + 1 }, (_, i) => i * S.step)
    .map((v) => `<line x1="34" x2="${w}" y1="${Y(v)}" y2="${Y(v)}"/><text class="d" x="27" y="${Y(v) + 5}" text-anchor="end">${v}"</text>`)
    .join("")}${Array.from({ length: n }, (_, i) => plus(d0, i))
    .map((d, i) => (i % every ? "" : `<text class="d" x="${X(Date.parse(d) + 12 * HOUR)}" y="${h - 6}">${i ? num(d) : md(d)}</text>`))
    .join("")}<path d="M${T.map((t) => `${X(t.at)} ${Y(t.ml)}`).join("L")}"/>${T.map((t, i) => `<circle cx="${X(t.at)}" cy="${Y(t.ml)}" r="${i === T.length - 1 ? 7 : 4}"><title>${md(t.day)}: ${g(t.ml)}"</title></circle>`).join("")}${said.map((q) => `<text class="${q.i === T.length - 1 ? "now" : ""}" x="${q.x}" y="${q.y}">${g(T[q.i].ml)}"</text>`).join("")}</svg>`;
}
function heldBox(F) {
  const H = ours(F, (k) => !k.left && k.trend?.length > 1);
  if (!H.length) return ((L) => (L.length && L.every((q) => !q.k.left && !q.k.before) ? asks("Has our number held?", L.length > 1 ? "Each of these is our first number for it" : `Our ${g(L[0].k.ml)}" for ${reports(L[0].k)} is our first number for it`) : ""))(ours(F)); // a storm already falling has earlier numbers, for more than what is left of it
  const { c, k } = H[0],
    v = k.trend.map((t) => t.ml),
    [lo, hi] = [Math.min(...v), Math.max(...v)],
    how = lo === hi ? "hasn't moved" : `has ${hi - lo <= Math.max(4, 0.3 * k.ml) ? "stayed" : "moved"} between ${g(lo)}" and ${g(hi)}"`;
  return `${asks("Has our number held?", `Our ${g(k.ml)}" for ${reports(k)}${F.at.length > 1 ? ` at ${esc(short(c))}` : ""} ${how} since ${md(k.trend[0].day)}`)}${H.map((q) => `${H.length > 1 ? `<h3>${saidWhere(F, q.c)}${reports(q.k)}</h3>` : ""}${moves(q.k, innerWidth < 700 ? 340 : 540, H.length > 1 ? 190 : 290)}`).join("")}<p class="small">Each dot is one update of ours for the same mornings. The last is our number now.</p>`;
}
/* the trip's storms in every model, a bar each. mine, val: our number and each model's, storm by storm; a model without one of the mornings is left out. */
const MODEL = [["ecmwf", "European"], ["ai", "European AI"], ["gefs", "American"], ["nbm", "NBM"]];
function models(F, c) {
  const parts = F.parts.map((s) => [s, s.calls.find((k) => k.site === c && !over1(k.call))?.call]).filter(([, k]) => k && k.last >= F.from),
    cols = parts.map(([, k]) => ({ a: k.first < F.from ? F.from : k.first, b: k.last })).map((p) => ({ ...p, name: days2(p.a, p.b) })),
    mine = cols.map((p) => sum(line(c).filter((m) => m.d >= p.a && m.d <= p.b && m.src === "ours"))),
    val = Object.fromEntries(MODEL.map(([k]) => [k, cols.map((p) => over(c, k, p.a, p.b))])),
    all = (v) => v.reduce((p, q) => p + q, 0),
    rows = [["Our number", mine, 1], ...MODEL.map(([k, n]) => [n, val[k]]).filter(([, v]) => v.every((n) => n != null))],
    max = Math.max(1, ...rows.map(([, v]) => all(v))),
    M = { c, cols, mine, val, us: all(mine), them: rows.slice(1).map(([, v]) => Math.round(all(v))) };
  if (!cols.length || !M.us || !M.them.length) return null;
  const more = away1(c) ? differ(c, M, parts.map(([s]) => s)) : { say: "", more: "" };
  M.html = `<div class="ch-bars"><div class="h"><span></span>${cols.length > 1 ? `<span>${cols.map((p, i) => `<em class="p${i % 3}">${p.name}</em>`).join("")}</span><span>All</span>` : `<span>${cols[0].name}</span><span></span>`}</div>${rows
    .map(([n, v, us]) => `<div class="${us ? "us" : ""}"><span>${n}</span><span class="bs">${v.map((q, i) => `<i class="p${i % 3}" style="width:${(q / max) * 100}%">${q / max > 0.14 ? `${us ? g(q) : Math.round(q)}"` : ""}</i>`).join("")}</span><b>${us ? g(all(v)) : Math.round(all(v))}"</b></div>`)
    .join("")}</div>${more.say}${more.more}`;
  return M;
}
const away1 = (c) => MTN[c].region !== "colorado";
function modelsBox(F) {
  const L = F.at.map((c) => models(F, c)).filter(Boolean);
  if (!L.length) return "";
  const M = L[0],
    [lo, hi] = [Math.min(...M.them), Math.max(...M.them)];
  return `${asks("Do the models agree with us?", `The models have ${lo === hi ? lo : `${lo}" to ${hi}`}"${L.length > 1 ? ` at ${esc(short(M.c))}` : ""} for the same mornings. We have ${g(M.us)}"`)}${L.map((m) => `${L.length > 1 ? `<h3>${esc(NAME(m.c))}</h3>` : ""}${m.html}`).join("")}`;
}
/* our own range for each storm of the cycle, on one scale with its inches under it */
function rangeBox(F, [a, b]) {
  const R = F.at.flatMap((c) => D.sites[c].calls.filter((k) => !over1(k) && k.last >= a && k.first <= b).map((k) => ({ c, k })));
  if (!R.length) return "";
  const S = scaleTo(Math.max(...R.map(({ k }) => k.hi))),
    top = ours(F, (k) => k.band)[0]?.k;
  return `${asks("How far off could it be?", top ? `The ${g(top.ml)}" storm likely lands between ${g(top.band[0])}" and ${g(top.band[1])}"` : "Our range for each storm")}<div class="ch-far">${R.map(({ c, k }) => `<div><span class="t"><b>${g(k.ml)}"</b><span>${saidWhere(F, c)}${reports(k)}<small>${ends(k)}</small></span></span>${range(k, S)}</div>`).join("")}${axis(S)}</div><p class="small">${KEY}</p>`;
}

/* ---- staying home: every Colorado mountain on the board's own days ---- */
function home(F, days) {
  const mine = daysFrom(F.x.first, F.x.last),
    at = (c, a, b) => between(c, a, b).filter((m) => m.v != null),
    has = (c) => (d) => at(c, d, d).length > 0,
    trip = (c, D = mine) => total(at(c, F.x.first, F.x.last).filter((m) => D.includes(m.d))),
    best = [...F.away].sort((p, q) => trip(q) - trip(p))[0],
    rank = SITES.filter((c) => !away1(c)).map((c) => [c, trip(c), total(at(c, ...days))]).sort((p, q) => q[1] - p[1] || q[2] - p[2]),
    [top, most] = rank[0],
    same = mine.filter(has(best)).filter(has(top)); // like is held against like: only the ski days both have a number for
  if (!same.length) return "";
  const gain = trip(best, same) - trip(top, same),
    name = esc(D.sites[top].name),
    on = same.length === mine.length ? "on your ski days" : same.length > 1 ? `on the ${howMany(same.length)} ski days with a number for both` : "on the one ski day with a number for both",
    by = [best, top].every((c) => at(c, F.x.first, F.x.last).every((m) => look(m) === "theirs")) ? ", by the models" : "",
    said = ahead().find((x) => /colorado/i.test(x.where) && shared(x, { first: F.from, last: F.to }));
  const say = most < 3 ? `Little or nothing falls in Colorado on ${mine.every(has(top)) ? "your ski days" : "the ski days with a number"}` : gain > 0 ? `${esc(short(best))} gets ${gain}" more than ${name} ${on}, and ${name} is the best at home${by}` : gain < 0 ? `${name} gets ${-gain}" more than ${esc(short(best))} ${on}${by}` : `${name} gets as much as ${esc(short(best))} ${on}`;
  return `<section class="band ch-sec">${asks("What if you stayed home?", say)}${grid(F, null, rank.map(([c]) => c), days)}<p class="ch-home">${said ? inline(tidy(said.text)) : ""} Highlands is our Snowmass number.</p></section>`;
}

/* ---- is this the one? ---- */
/* The cycle's best four mornings in a row at Alta, against every past storm there counted the same way (alta.json, make/alta_storms.py), by date and by how light its snow was.
   The whole cycle and not the ski days alone: the snow that is down before you get there is part of the reason to go (Aybars, Dec 30 2026). */
function winters(F, [a, b]) {
  if (!ALTA || !F.away.includes("CLN")) return "";
  const L = between("CLN", a, b),
    runs = L.map((_, i) => L.slice(i, i + 4)).filter((v) => v.length === Math.min(4, L.length) && v.every((m) => m.v != null) && v.at(-1).d === plus(v[0].d, v.length - 1)), // in a row, with none missing
    best = runs.sort((p, q) => sum(q) - sum(p))[0] || [],
    k = total(best),
    least = 12; // the smallest storm in alta.json
  if (k < least || best.some((m) => m.src !== "ours" && m.src !== "fell")) return ""; // a size the models alone give isn't ours to compare
  const dec = (d) => (day(d) - new Date(day(d).getFullYear() - (day(d).getMonth() < 6 ? 1 : 0), 11, 1)) / 864e5,
    X = (d) => `${(dec(d) / 151) * 100}%`,
    W = Object.entries(ALTA).map(([y, v]) => ({ y, total: v.at(-1).total, s: v.slice(0, -1) })),
    big = (w) => w.s.filter((z) => z.in >= k),
    n = W.map((w) => big(w).length),
    [lo, hi] = [Math.min(...n), Math.max(...n)],
    later = W.filter((w) => big(w).some((z) => dec(z.from) > dec(F.x.last))).length,
    trip = total(L.filter((m) => m.d >= F.x.first && m.d <= F.x.last)),
    floor = Math.max(least, Math.min(trip, k)),
    all = howMany(W.length),
    q = quality("CLN", best[0].d, best.at(-1).d),
    /* on a phone the inches of two storms close together would print over each other: the bigger keeps its own */
    tight = (w, z) => big(w).some((o) => o !== z && (o.in > z.in || (o.in === z.in && o.from < z.from)) && Math.abs(dec(o.from) - dec(z.from)) < 19),
    dot = (w) => (z) => {
      const at = `left:${X(plus(z.from, 1))};--s:${Math.round(9 + (z.in - floor) * 0.38)}px`;
      return `<i class="ws${z.ratio >= 12 ? " li" : ""}${z.in < k ? " faint" : ""}" style="${at}" data-tip="${esc(`<b>${md(z.from)}–${md(plus(z.from, 3))}, ${day(z.from).getFullYear()}</b>${g(z.in)}" in four days, ${z.ratio} to 1`)}"></i>${z.in < k ? "" : `<em${tight(w, z) ? ' class="tight"' : ""} style="${at}">${Math.round(z.in)}"</em>`}`;
    };
  const say = !hi ? `Alta had no cycle this big in ${all} winters` : lo === hi ? `Alta gets a cycle this big ${lo === 1 ? "once" : `${howMany(lo)} times`} a winter` : lo ? `Alta gets a cycle this big ${lo} to ${hi} times a winter` : `Alta gets a cycle this big up to ${hi === 1 ? "once" : `${hi} times`} a winter, and some winters none`,
    after = !hi ? "" : later === W.length ? ` In all ${all} winters, another one this big came after these dates.` : later ? ` In ${howMany(later)} of these ${all} winters, another one this big came after these dates.` : ` In none of these ${all} winters did another one this big come after these dates.`;
  return `<section class="band ch-sec">${asks("Is this the one to spend a trip on?", say)}<div class="ch-wint"><div><p>The ${best.length > 1 ? `best ${howMany(best.length)} mornings in a row above` : "one morning above"}, ${days2(best[0].d, best.at(-1).d)}, add${best.length > 1 ? "" : "s"} up to ${k}". Each past storm here is ${best.length === 4 ? "its best four in a row too" : "its best four in a row"}.${after}</p>
  <p class="mkey"><span><i class="ws li"></i>${k}" or more, 12:1 or fluffier</span><span><i class="ws"></i>${k}" or more, heavier snow</span>${floor < k ? `<span class="faint"><i class="ws li"></i>${floor}" to ${k - 1}"${floor === trip ? ", as much as your ski days alone" : ""}</span>` : ""}<span><i class="nowk"></i>This cycle${q.slr ? `, about ${q.slr}:1` : ""}</span></p>
  <p class="small">From Alta's own daily record, December to April. The inches beside each winter are its snow in those months. It counts inches and how light the snow was, not how the storms skied.</p></div>
  <div class="wt"><span></span><span class="wm">${["Dec", "Jan", "Feb", "Mar", "Apr"].map((m, i) => `<span style="left:${[0, 31, 62, 90, 121][i] / 1.51}%">${m}</span>`).join("")}</span>${W.map((w) => `<span class="wy"><b>${w.y.replace("-", "–")}</b><small>${Math.round(w.total)}"</small></span><span class="wl" role="img" aria-label="${big(w).length ? `This big: ${big(w).map((z) => `${Math.round(z.in)} inches from ${md(z.from)}`).join(", ")}` : "None this big"}"><i class="now" style="left:${X(best[0].d)}"></i>${w.s.filter((z) => z.in >= floor).sort((p, r) => p.in - r.in).map(dot(w)).join("")}</span>`).join("")}</div></div></section>`;
}

/* Why our number sits where it does beside the models'. Close to all of them: the bars say so. */
function differ(c, M, parts) {
  const { cols, mine, val } = M,
    sum = (v) => (v.some((n) => n == null) ? null : v.reduce((p, q) => p + q, 0)),
    all = sum(mine),
    high = MODEL.filter(([k]) => k !== "nbm" && sum(val[k]) != null && sum(val[k]) - all >= Math.max(3, all * 0.15)),
    low = MODEL.filter(([k]) => sum(val[k]) != null && all - sum(val[k]) >= Math.max(3, all * 0.15)),
    euro = val.ecmwf,
    where = euro.every((n) => n != null) ? euro.map((n, i) => [n - mine[i], i]).sort((p, q) => q[0] - p[0])[0] : null,
    base = (i) => (val.ecmwf[i] == null || val.gefs[i] == null ? null : Math.round((val.ecmwf[i] + val.gefs[i]) / 2)),
    old = parts.flatMap((s) => s.calls.filter((k) => k.site === c).map((k) => k.call)),
    list = (v) => (v.length < 2 ? v.join("") : `${v.slice(0, -1).join(", ")} and ${v.at(-1)}`);
  let say = "";
  if (!all) return { say: "", more: "" };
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
    return { say, more: all && high.length && old.some((k) => startsAt(c, k) === "utah") ? longer(c, all, sum(euro), sum(val.ai), old, parts.filter((s) => PLUME && isWarm(PLUME.runs[0], c, s))) : "" };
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

/* ---- a trip, top to bottom: what we'd do, which days, how sure, what home gets, and whether it's the one ---- */
/* the mark on the second opinion's sign: a second peak behind the first */
const MARK = '<svg viewBox="0 0 44 28" aria-hidden="true"><path d="M2 26L15 6l6 9"/><path class="two" d="M14 26L28 3l14 23z"/></svg>';
function trip(x, i) {
  const F = facts(x),
    when = decideWord(x),
    first = `<section class="band ch-first${F.said ? "" : " solo"}" id="choice${i || ""}"><article class="us"><div class="on">${signOf(x).replace("Later", "Open")}<div><h2>${x.call === "SKIP" ? "Still being weighed" : "The chase on the table"}: ${esc(x.where)}</h2><p>${esc(x.when)}${x.tier ? `, ${esc(x.tier)}` : ""}.${when ? ` ${esc(when.replace(/[.]?$/, "."))}` : ""}</p></div></div><div class="t">${paras(F.own.filter(Boolean))}</div></article>
  ${F.said ? `<article class="them"><p class="who">${MARK}Second opinion</p><h2>${esc(F.said)}</h2><div class="t">${paras(F.second)}</div><p class="fine">A check on the plan, not the forecast. It takes our snow numbers and asks if the trip is worth it, without being told which way we're leaning.</p></article>` : ""}</section>`;
  if (!F.at.length) return first;
  const days = span(F),
    boxes = [heldBox(F), modelsBox(F), rangeBox(F, days)].filter(Boolean),
    doors = (c) => `${WIND_AT[c] ? `<p class="feel"><b>Where you'd feel the wind${F.at.length > 1 ? ` at ${esc(short(c))}` : ""}.</b> ${WIND_AT[c][1]}</p>` : ""}<p class="row">${ATLAS.doors(c, esc(short(c)), F.from, x.last)}</p>`;
  return `${first}
  <section class="band ch-sec">${asks("Which days are good?", whichDays(F))}${F.at.map((c) => grid(F, c, [], days)).join("")}<div class="ch-notes"><p class="small">${GRIDKEY}</p><div>${F.at.map(doors).join("")}</div></div></section>
  ${boxes.length ? `<section class="band ch-sure" style="--k:${boxes.length}">${boxes.map((b) => `<div>${b}</div>`).join("")}</section>` : ""}
  ${F.away.length ? home(F, days) : ""}
  ${winters(F, days)}`;
}

/* ---- every storm at every mountain, on one scale: mountains down, storms across ---- */
/* how a storm's snow and wind look at Alta and Jackson, so that a smaller, better one isn't passed over for its size */
const kind = (c, s) => {
  const q = quality(c, s.from < firstMorning() ? firstMorning() : s.from, s.to);
  return `${q.slr ? `<i class="q ${q.word}"><span class="wo">${cap(q.word)} </span>${q.slr}:1</i>` : "<i></i>"}${q.wind == null ? "<i></i>" : `<i class="q w${q.wind >= 35 ? " strong" : ""}"><span class="wi">Wind to </span>${q.wind} mph</i>`}`;
};
/* how far our number moved, in two words; trend() in charts.js says it at length */
const moved = (k) => (!k.change ? "First call" : !k.change.by ? "No change" : `${k.change.by > 0 ? "Up" : "Down"} ${g(Math.abs(k.change.by))}"`);
const sinceWhen = (k) => k.change?.since || (k.issued === D.issued ? "yesterday" : wd(plus(k.issued, -1)));
function storms() {
  const all = STORMS.map((s) => ({ s, k: s.calls.filter((k) => !over1(k.call)) })),
    S = all.filter((q) => q.k.length || unsaid(q.s).length),
    done = all.flatMap(({ s }) => ended(s).map((x) => ({ s, x }))).reduce((m, { s, x }) => m.set(s.name, [...(m.get(s.name) || []), x]), new Map()),
    over = [...done].map(([name, L]) => `<b>${esc(name)}:</b> ${listed(L.map((x, i) => `${esc(graded(x.site))} ${x.fell} (${i ? "" : "we had said "}${g(x.ml)}")`))}`),
    after = over.length ? `<p class="small open">Finished, by the reports. ${over.join(". ")}.</p>` : "";
  if (!S.length) return `<section class="band ch-storms"><h2>Storm by storm</h2><p>No storm with a number of ours right now.</p>${after}</section>`;
  const R = scaleTo(Math.max(4, ...S.flatMap((q) => q.k.map((k) => k.call.hi)))),
    at = (c, q) => q.k.find((k) => k.site === c)?.call,
    places = SITES.filter((c) => S.some((q) => at(c, q) || unsaid(q.s).includes(c))),
    looks = ["CLN", "JHRV"].filter((c) => S.some((q) => at(c, q))),
    turns = [...new Set(S.flatMap((q) => q.k.filter((k) => k.call.change).map((k) => sinceWhen(k.call))))],
    cell = (c, q) => {
      const k = at(c, q),
        tag = `data-s="${esc(q.s.name)}"`;
      if (!k) return unsaid(q.s).includes(c) ? `<span class="cell none said" ${tag}>No number from us yet. NBM has ${Math.round(NBM(c, q.s))}"</span>` : `<span class="cell none">–</span>`;
      const got = k.before ? D.sites[c].fell.days.filter((m) => m.in != null && m.d >= k.before.first && m.d < k.first).reduce((t, m) => t + m.in, 0) : k.left?.got,
        so = k.before ? `Still to come${got ? `, with ${g(got)}" already reported` : ""}` : got ? `${g(got)}" of it already reported` : "";
      return `<span class="cell" ${tag}><b>${g(k.ml)}"</b><span>${range(k, R)}<small><span>${ends(k)}</span>${k.before || k.part ? "" : `<span class="mv">${moved(k)}${turns.length > 1 && k.change ? ` since ${esc(sinceWhen(k))}` : ""}</span>`}${so ? `<span class="so">${so}</span>` : ""}</small></span>${looks.includes(c) ? `<span class="thin kind">${kind(c, q.s)}</span>` : ""}</span>`;
    };
  return `<section class="band ch-storms">${asks("What about the other mountains?", "Storm by storm, everywhere")}
  <p class="sub">Our number for each storm, all on one scale. ${KEY}</p>
  <div class="ch-tab" style="--s:${S.length}"><span class="x0"></span>${S.map((q) => `<a class="sh" href="#${q.s.id}"><b>${esc(q.s.name)}</b><small>${whenFalls(q.s)}</small><span class="to">Models, map and skiing</span></a>`).join("")}
  <span class="x0 mid"></span>${S.map((q) => `<div class="mid">${looks.length ? `<div class="kind">${looks.map((c) => (at(c, q) ? `<b>${esc(short(c))}</b>${kind(c, q.s)}` : "")).join("")}</div>` : ""}${axis(R, " up")}</div>`).join("")}
  ${places.map((c) => `<a class="who" href="#${MTN[c].slug}">${esc(NAME(c))}</a>${S.map((q) => cell(c, q)).join("")}${axis(R, " thin")}`).join("")}</div>
  <p class="small">${turns.length === 1 ? `Up and down are since ${esc(turns[0])}. ` : ""}The wind is steady wind near 10,000 ft. Highlands is our Snowmass number.</p>${after}</section>`;
}
const NBM = (c, s) => over(c, "nbm", s.from, s.to);

/* ---- the page ---- */
function page() {
  const trips = ahead().filter((x) => x.open),
    x = trips.find((k) => k.call !== "SKIP") || trips[0],
    d = x && decideWord(x);
  return `<section class="band chase">${bigLine(x ? `${x.where}: ${x.call === "SKIP" ? "our call is to skip it" : d ? d.charAt(0).toLowerCase() + d.slice(1) : x.when}` : "No trip on the table right now")}${stamp()}${board()}</section>
  ${trips.map(trip).join("")}
  ${storms()}`;
}
return { page, trip, storms, total, scaleTo, cycle, span, moves, grid, home, winters };
})();
