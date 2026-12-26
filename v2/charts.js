/* Charts shared by the pages. */
"use strict";
const roundTop = (x) => [4, 6, 8, 10, 12, 16, 20, 24, 30, 36, 48, 60, 80, 100, 120, 160].find((v) => v >= x) || Math.ceil(x / 20) * 20,
  tickStep = (m) => (m <= 6 ? 1 : m <= 12 ? 2 : m <= 24 ? 4 : m <= 36 ? 6 : m <= 60 ? 10 : 20);
/* Our range for one storm: most likely, likely, possible. Our number stands alone here, never with model marks on it. */
function rangeBar(k, max) {
  const p = (v) => Math.max(0, Math.min(100, (100 * v) / max)),
    ticks = Array.from({ length: Math.floor(max / tickStep(max)) + 1 }, (_, i) => i * tickStep(max)),
    got = D.sites[k.site].fell.days.filter((x) => x.in != null && x.d >= k.first && x.d <= k.last),
    sum = got.reduce((t, x) => t + x.in, 0);
  return `<div class="rb" role="img" aria-label="Most likely ${g(k.ml)} inches, possible ${g(k.lo)} to ${g(k.hi)}">${ticks.map((t) => `<i class="t" style="left:${p(t)}%"></i><em style="left:${p(t)}%">${t}"</em>`).join("")}<i class="w" style="left:${p(k.lo)}%;width:${p(k.hi) - p(k.lo)}%"></i>${k.band ? `<i class="b" style="left:${p(k.band[0])}%;width:${p(k.band[1]) - p(k.band[0])}%"></i>` : ""}${sum ? `<i class="got" style="left:0;width:${p(sum)}%"></i>` : ""}<i class="m" style="left:${p(k.ml)}%"></i></div>
  <dl class="pairs">${k.band ? `<div><dt><i style="background:var(--likely)"></i>Likely </dt><dd>${g(k.band[0])}–${g(k.band[1])}"</dd></div>` : ""}<div><dt><i style="background:var(--possible)"></i>Possible </dt><dd>${g(k.lo)}–${g(k.hi)}"</dd></div>${k.odds.map(([t, q]) => `<div><dt>Chance of ${t}"+ </dt><dd>${Math.round(q * 100)}%</dd></div>`).join("")}${sum ? `<div><dt><i style="background:var(--ink)"></i>Of which already on the ground </dt><dd>${g(sum)}"</dd></div>` : ""}</dl>`;
}
/* When it falls: a box for each part of the storm, dry ends cut off. */
function fallBoxes(k) {
  if (!k.split) return "";
  const v = [...k.split];
  while (v.length && !v[0].in) v.shift();
  while (v.length && !v.at(-1).in) v.pop();
  if (!v.length) return "";
  return `<div class="falls" role="img" aria-label="When it falls: ${v.map((x) => `${x.label} ${g(x.in)} inches`).join(", ")}">${v.map((x) => `<div style="${snowStyle(x.in)}"><b>${x.in ? g(x.in) + '"' : "–"}</b>${esc(x.steps === 4 ? `${wd(plus(mtDay(x.at), 1))} morning` : x.label)}</div>`).join("")}</div>`;
}
/* Every member of an ensemble as a dot, over a pale shape of the same members, with its own scale under it. */
function dotPlot(el, values, color, top) {
  const draw = () => {
    const W = el.clientWidth,
      left = 6,
      right = 14,
      x = (v) => left + ((W - left - right) * Math.min(v, top)) / top,
      r = W < 520 ? 4.2 : 5,
      bins = Math.floor((W - left - right) / (2 * r + 1.4)),
      w = top / bins,
      at = {};
    for (const v of [...values].sort((a, b) => a - b)) (at[Math.min(bins - 1, (v / w) | 0)] ??= []).push(v);
    const high = Math.max(...Object.values(at).map((v) => v.length)),
      row = Math.min(2 * r + 1, 96 / high),
      h = Math.max(34, high * row + 6),
      base = h + 2,
      lo = quant(values, 0.25),
      hi = quant(values, 0.75),
      a = mean(values),
      step = tickStep(top);
    el.setAttribute("height", base + 44);
    el.innerHTML = `${Array.from({ length: Math.floor(top / step) + 1 }, (_, i) => i * step)
      .map((t) => `<line x1="${x(t)}" x2="${x(t)}" y1="0" y2="${base + 16}" stroke="var(--line)"/><text x="${x(t)}" y="${base + 34}" text-anchor="${t ? "middle" : "start"}">${t}"</text>`)
      .join("")}
    <rect x="${x(lo)}" y="${base + 5}" width="${Math.max(2, x(hi) - x(lo))}" height="9" rx="2" fill="${color}" opacity=".35"/><rect x="${x(a) - 2}" y="${base + 1}" width="4" height="17" rx="1.5" fill="${color}"/>
    ${Object.entries(at)
      .flatMap(([k, v]) => v.map((q, i) => `<circle cx="${x((+k + 0.5) * w).toFixed(1)}" cy="${(base - r - 2 - i * row).toFixed(1)}" r="${r}" fill="${color}" stroke="var(--bg)" stroke-width="1" data-tip="${q >= top ? "Off the scale: " : ""}${q.toFixed(1)}&quot; in this run"/>`))
      .join("")}`;
  };
  new ResizeObserver(draw).observe(el.parentElement);
  draw();
}
/* How unusual a storm this size is at this mountain. */
function ladder(c, k) {
  const n = (day(k.last) - day(k.first)) / 864e5 + 1,
    days = n <= 3 ? 3 : n <= 5 ? 5 : 7,
    r = D.sites[c].rarity?.[`${days}-day`];
  if (!r) return "";
  const top = r["very rare"] * 1.12,
    p = (v) => (100 * Math.min(v, top)) / top,
    parts = [
      ["Most storms", 0, r.notable, "var(--sheet)"],
      ["Big", r.notable, r.rare, "#86aecb"],
      ["Rare", r.rare, r["very rare"], "#355985"],
      ["Very rare", r["very rare"], top, "#4a1590"],
    ];
  return `<div class="ladder" role="img" aria-label="${g(k.ml)} inches on a scale where ${r.notable} is notable, ${r.rare} rare and ${r["very rare"]} very rare">${parts.map(([l, a, b, c]) => `<i style="left:${p(a)}%;width:calc(${p(b) - p(a)}% - 2px);background:${c};${a ? "" : "outline:1px solid var(--line)"}"></i><span style="${l === "Very rare" ? "right:0;text-align:right" : `left:${p(a)}%`}">${l}<br>${a ? `${g(a)}"+` : `under ${g(b)}"`}</span>`).join("")}<i class="at" style="left:${p(k.ml)}%"></i><b style="left:${Math.max(9, p(k.ml))}%">Ours, ${g(k.ml)}"</b></div>`;
}
/* The high-resolution European run over one stretch of time, from maps.js. */
function stormMap(el, { from, to, at, view = "west", play = "Play the storm" }) {
  el.innerHTML = `<div class="cap"><div><b class="t">Loading the map</b><small>Rain and snow, 6 hours up to then</small></div><small class="run"></small></div><div class="frame"><canvas role="img" aria-label="Map of rain and snow over the West from the European model"></canvas></div>
  <div class="play"><button class="btn go">${play}</button><input type="range" id="map-time" disabled aria-label="Time on the map"></div>
  <div class="keyline"><em>Snow</em><span>${WATER.map((x) => `<i style="background:${x[2]}"></i>`).join("")}</span><em>Rain</em><span>${WATER.map((x) => `<i style="background:${x[1]}"></i>`).join("")}</span><em></em><span style="display:flex;justify-content:space-between"><em>Light</em><em>Inches of water: 0.5" in the middle</em><em>2"</em></span></div><p class="small" style="font-size:14px">White lines: pressure. Dashed lines: blue where the air is colder, red where it is milder.</p>`;
  const cv = $("canvas", el),
    sl = $("input", el),
    btn = $(".go", el);
  let now,
    busy = false,
    want = null,
    playing = null;
  const say = () => {
    $(".t", el).textContent = `${mt(now.time, { weekday: "short", month: "short", day: "numeric", hour: "numeric" })}`;
    $(".run", el).textContent = `European model, ${zrun(now.run)} run, hour ${now.hour}`;
  };
  const draw = async (k, t, between = 0) => {
    if (busy) return void (want = [k, t]);
    busy = true;
    try {
      now = await drawTrack(cv, view, k, t, "data/", between);
      say();
    } catch (e) {
      if (!el.isConnected) return; // the page changed while it was drawing
      $(".t", el).textContent = "This map didn't load";
      console.error(e);
    }
    busy = false;
    if (want) {
      const w = want;
      want = null;
      await draw(...w);
    }
  };
  (async () => {
    await draw(0, at);
    if (!now) return;
    const hs = now.hours,
      run = Date.parse(now.run),
      idx = (t) => {
        const i = hs.findIndex((h) => run + h * 36e5 >= t);
        return i < 0 ? hs.length - 1 : i;
      };
    sl.min = Math.max(now.first || 0, idx(from));
    sl.max = idx(to);
    sl.value = now.k;
    sl.disabled = false;
    cv.dataset.drawn = "1";
    sl.oninput = () => {
      stop();
      draw(+sl.value);
    };
    const stop = () => {
      playing = null;
      btn.textContent = play;
    };
    btn.onclick = async () => {
      if (playing) return stop();
      const mine = (playing = {});
      btn.textContent = "Pause";
      let clock = +sl.value >= +sl.max ? hs[sl.min] : hs[sl.value],
        last = 0;
      while (playing === mine && el.isConnected) {
        const t = await new Promise(requestAnimationFrame);
        clock += last ? Math.min(60, t - last) / 110 : 0;
        last = t;
        if (clock >= hs[sl.max]) return stop();
        const k = Math.max(+sl.min, hs.findLastIndex((h) => h <= clock));
        await draw(k, null, (clock - hs[k]) / (hs[k + 1] - hs[k]));
        sl.value = k;
      }
    };
    new ResizeObserver(() => cv.clientWidth && !playing && draw(now.k)).observe(el);
  })();
  cv.onpointermove = (e) => {
    const r = cv.getBoundingClientRect(),
      q = now?.read(e.clientX - r.left, e.clientY - r.top);
    q ? showTip(e, q) : hideTip();
  };
  cv.onpointerdown = cv.onpointermove;
  cv.onpointerleave = (e) => e.pointerType === "mouse" && hideTip();
}
