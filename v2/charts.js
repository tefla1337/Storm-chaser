/* v2 (experimental): the live app's own charts, tables and maps, taken from app/app.js, with its page layouts left out (v2/pages.js has the new ones).
   Every number comes from data/app.json (pipeline/app_data.py) or the map grids; nothing is forecast here. */
"use strict";
const $ = (s) => document.querySelector(s),
  esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt()};`);
const day = (s) => {
  const [y, m, d] = s.split("-").map(Number);
  return new Date(y, m - 1, d);
};
const fmt = (d, o) => d.toLocaleDateString("en-US", o),
  wd = (s) => fmt(day(s), { weekday: "short" }),
  md = (s) => fmt(day(s), { month: "short", day: "numeric" }),
  num = (s) => String(day(s).getDate());
const mt = (t, o = { weekday: "short", hour: "numeric" }) => new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", ...o });
/* A model run by its start in UTC, as every weather site names it: "12z 12/24". Times a forecast is for stay in Mountain time. */
const zrun = (t) => ((d) => `${String(d.getUTCHours()).padStart(2, "0")}z ${d.getUTCMonth() + 1}/${d.getUTCDate()}`)(new Date(t));
const mtDay = (t) => new Date(t).toLocaleDateString("en-CA", { timeZone: "America/Denver" }),
  mtHour = (t) => +new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", hour: "numeric", hourCycle: "h23" });
const plus = (s, n) => {
  const d = day(s);
  d.setDate(d.getDate() + n);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
const inch = (x) => (x == null ? "–" : x > 0 && x < 0.5 ? "<1" : String(Math.round(x))),
  g = (x) => String(+(+x).toFixed(1));
const ago = (t) => {
  const h = (Date.now() - Date.parse(t)) / 36e5;
  return h < 1 ? "under an hour ago" : h < 36 ? `${Math.round(h)} h ago` : `${Math.round(h / 24)} days ago`;
};
const store = {
  get: (k) => {
    try {
      return localStorage.getItem("sc2-" + k);
    } catch {
      return null;
    }
  },
  set: (k, v) => {
    try {
      localStorage.setItem("sc2-" + k, v);
    } catch {
      /* private window */
    }
  },
};
const tip = $("#tip"),
  show = (e, html) => {
    tip.innerHTML = html;
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    tip.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, e.clientX + 14)) + "px";
    tip.style.top = (e.clientY - r.height - 14 < 8 ? e.clientY + 18 : e.clientY - r.height - 14) + "px";
  },
  hide = () => {
    tip.hidden = true;
  },
  lifted = (e) => e.pointerType === "touch" || hide(); // a finger that lifts leaves the words up: a tap elsewhere or a scroll takes them away
let D,
  LIVE, // the newest data; D is the same, or an earlier written update put into it
  OLD = null, // that earlier update
  draws = [];

/* ---- the brief's own words ---- */
const inline = (s) =>
  esc(s.replace(/ · /g, ", "))
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, "$1<em>$2</em>")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\[([^\]]+)\]\((https:[^)\s]+)\)/g, '<a href="$2">$1</a>');
function markdown(text) {
  const out = [],
    lines = (text || "").split("\n");
  let para = [],
    depth = [];
  const flush = () => {
      if (para.length) out.push(`<p>${inline(para.join(" "))}</p>`);
      para = [];
    },
    close = (n) => {
      while (depth.length && depth.at(-1) >= n) {
        out.push("</li></ul>");
        depth.pop();
      }
    };
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i],
      b = l.match(/^(\s*)[-*] (.+)/);
    if (/^\s*<\/?(picture|img|source)/.test(l)) continue;
    if (b) {
      flush();
      const n = b[1].length;
      if (depth.length && depth.at(-1) === n) out.push("</li><li>");
      else if (!depth.length || n > depth.at(-1)) {
        out.push("<ul><li>");
        depth.push(n);
      } else {
        close(n + 1);
        out.push("</li><li>");
      }
      out.push(inline(b[2]));
    } else if (l.startsWith("|")) {
      flush();
      close(0);
      const t = [];
      while (lines[i]?.startsWith("|"))
        t.push(
          lines[i++]
            .split("|")
            .slice(1, -1)
            .map((c) => inline(c.trim())),
        );
      i--;
      out.push(
        `<div class="scroll"><table><thead><tr>${t[0].map((c) => `<th>${c}</th>`).join("")}</tr></thead><tbody>${t
          .slice(2)
          .map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`)
          .join("")}</tbody></table></div>`,
      );
    } else if (/^#+ /.test(l)) {
      flush();
      close(0);
      out.push(`<h3>${inline(l.replace(/^#+ /, ""))}</h3>`);
    } else if (!l.trim()) {
      flush();
      if (!/^\s*[-*] |^\s{2,}\S/.test(lines[i + 1] || "")) close(0);
    } else if (depth.length && /^\s/.test(l)) out.push(" " + inline(l.trim()));
    else {
      close(0);
      para.push(l.trim());
    }
  }
  flush();
  close(0);
  return out.join("");
}
const sentence = (s) => {
  const m = (s || "").match(/^((?:\b[ap]\.m\.|.)+?[.!?])(?:\s+|$)([\s\S]*)/);
  return m ? [m[1], m[2]] : [s || "", ""];
};

/* ---- shared pieces ---- */
/* A legend step, running into the next one as the map's colours do. */
const blend = (stops, i) => {
  const [a, b] = [stops[i][1], stops[i + 1]?.[1]];
  return a ? (b ? `linear-gradient(to right,${a},${b})` : a) : "var(--line)";
};
/* Every call still standing for a region, GO first and SKIP last, so an early SKIP can't hide a later GO. */
const calls = (r) => [...(D.decisions[r] || [])].sort((a, b) => "GWS".indexOf(a.call[0]) - "GWS".indexOf(b.call[0]) || (a.from < b.from ? -1 : 1));
const sign = (c) => `<span class="sign ${c ? esc(c.call) : "none"}">${c ? esc(c.call) : "No call"}</span>`;
const range = (a, b) =>
  a === b ? `${wd(a)} ${md(a)}` : `${wd(a)} to ${wd(b)}, ${md(a)}–${day(a).getMonth() === day(b).getMonth() ? num(b) : md(b)}`;
const code = (c) => D.sites[c]?.name || c,
  asOf = () => (OLD ? mtDay(OLD.at) : D.today); // the day the words and numbers on the page were current
function callText(r, c) {
  const s = D.regions[r].sites
    .flatMap((x) => D.sites[x].calls.map((k) => ({ x, ...k })))
    .sort((a, b) => (a.first < b.first ? -1 : a.first > b.first ? 1 : b.ml - a.ml));
  /* An amount goes beside a call only if it is for the same days (reports run to the morning after), and the same resort if one is named.
     A call can span two storms: the one that holds its best day goes first. */
  const same = c && s.filter((k) => (!c.site || k.x === c.site) && k.last >= c.from && k.first <= plus(c.to || c.from, 1)),
    top = c ? same.find((k) => k.first <= c.best && k.last >= c.best) || same[0] : s.find((k) => k.last > asOf());
  const amt = top
    ? `${code(top.x)}: ${top.before ? "still to come, " : ""}most likely ${g(top.ml)}", ${g(top.lo)}–${g(top.hi)}" for the ${top.dates}${top.issued !== D.issued ? ` (${wd(top.issued)}'s call)` : ""}`
    : "No snow range logged";
  return c
    ? [
        `${c.site ? code(c.site) : "Every resort"}, ${c.best ? range(c.best, c.best) : range(c.from, c.to || c.from)}`,
        `${amt}. ${c.call === "SKIP" ? "Not worth the trip. How the day itself looks, for anyone already there, is below." : `${c.conf[0].toUpperCase() + c.conf.slice(1)} confidence.`}`,
      ]
    : [top ? "Watching the numbers only" : "Nothing in play", amt + "."];
}
/* The ensemble's wind to the nearest 5 mph, the same on every page. */
const mph5 = (kt) => Math.round((kt * 1.151) / 5) * 5;
const ramp = (p) =>
  p == null
    ? ""
    : `background:color-mix(in oklab, var(--indigo) ${Math.round(p * 0.9)}%, light-dark(#efedf6,#2e1c13));color:${p > 85 ? "light-dark(#fff,#1d110b)" : p > 58 ? "light-dark(#12282b,#1d110b)" : "inherit"}`; // whichever reads better on that shade
function wetGrid(rowsOf) {
  const days = Array.from({ length: 15 }, (_, i) => plus(D.today, i));
  return `<div class="scroll"><div class="grid wet15"><span class="r"></span>${days.map((d) => `<span class="d ${[0, 6].includes(day(d).getDay()) ? "we" : ""}">${wd(d)[0]}<s>${wd(d).slice(1)}</s><br>${num(d)}</span>`).join("")}${rowsOf
    .map(
      ([name, f]) =>
        `<span class="r">${esc(name)}</span>${days
          .map((d) => {
            const [p, why] = f(d);
            return p == null
              ? `<span class="d">–</span>`
              : `<span style="${ramp(p)}" data-tip="${esc(`<b>${esc(name)}, ${wd(d)} ${md(d)}</b>${why}`)}">${Math.round(p)}</span>`;
          })
          .join("")}`,
    )
    .join("")}</div></div>`;
}
const siteWet = (c) => (d) => {
  const e = Object.entries(D.sites[c].wet || {}).filter(([, v]) => v[d] != null),
    v = e.map((x) => x[1][d]);
  return v.length < 2 ? [null] : [v.reduce((a, b) => a + b) / v.length, e.map(([n, x]) => `${esc(n)}: ${x[d]}%`).join("<br>")];
};

/* The runs a map can show, newest first (data/runs.json); the newest sits in data/, the others in data/runs/. */
const runFolder = (kind, t) => (t && t !== D.runList[kind]?.[0] ? `data/runs/${t.replace(/\D/g, "").slice(0, 10)}/` : "data/");
/* All of a flow map's runs, newest first. The single run's 06z and 18z runs stop at day 6, so the map opens on the newest that goes to day 15. */
const runsOf = (kind) => [...(D.runList[kind] || []), ...(D.runList.short?.[kind] || [])].sort().reverse();
const lasts = (kind) => (D.runList.short?.[kind]?.length ? (t) => (D.runList.short[kind].includes(t) ? "6 days" : "15 days") : null);
function runChips(el, list, on, pick, lasts) {
  const box = el.querySelector(".runs");
  box.hidden = !(list?.length > 1);
  if (box.hidden) return;
  box.innerHTML = `<span>Model run</span>${list.map((t, i) => `<button class="chip" data-run="${i}" aria-pressed="${i === on}">${zrun(t)}${i && !lasts ? "" : `<em${lasts ? ` class="lasts"` : ""}> (${[i ? "" : "newest", lasts?.(t)].filter(Boolean).join(", ")})</em>`}</button>`).join("")}`;
  box.querySelectorAll("button").forEach((b) => (b.onclick = () => pick(+b.dataset.run)));
}

/* v2: at, a time to open on in place of now. */
function flowMap(id, names, at = null) {
  const ai = names.includes("diff");
  let layer = names[0],
    model = "phys",
    run = null, // the start of the run picked; null, or one this map doesn't have: the run it opens on
    view = store.get("view") in VIEWS ? store.get("view") : "west";
  const chips = (kind, all, on) =>
    all.map(([k, l]) => `<button class="chip" data-${kind}="${k}" aria-pressed="${k === on}">${l.name}</button>`).join("");
  setTimeout(() => {
    const el = $("#" + id);
    if (!el) return;
    const cv = el.querySelector("canvas"),
      sl = el.querySelector("input"),
      wh = el.querySelector(".when"),
      pl = el.querySelector(".go");
    let now = null,
      busy = false,
      again = false,
      timer = 0,
      hold = at ? Math.max(Date.now(), Date.parse(at)) : Date.now(), // the time last asked for: it stays put while runs and maps change under it
      want = hold, // the time to show on the first draw and after a change of layer; then the slider's number counts
      jump = null; // {from, to}: the total snow map opens five days ahead, and leaving it goes back
    const single = () => layer === "track" || layer === "total", // the high-resolution run's maps
      kind = () => (single() ? layer : layer === "diff" || model === "ai" ? "ai" : "flow"),
      shown = () => (runsOf(kind()).includes(run) ? run : D.runList[kind()]?.[0]),
      from = () => runFolder(kind(), shown()),
      regular = () => runFolder("flow", shown()),
      paint = (k, t, between) => drawTrack(cv, view, k, t, from(), between, layer === "total" ? "kuchera" : null, runsOf("total")[0]);
    const tell = () => {
      const t = now.time,
        total = layer === "total",
        what = total ? `Inches of new snow since ${mt(now.since)}` : LAYERS[layer].what;
      wh.innerHTML = `<b>${LAYERS[layer].title}<small>${LAYERS[layer].from || MODELS[model].from}</small><small>${what}</small></b><b>${total ? "By " : ""}${mt(t, { weekday: "long", month: "short", day: "numeric" })}, ${mt(t, { hour: "numeric" })} MT<small>Hour ${now.hour} of the ${zrun(now.run)} run${now.hour < 360 && now.k === now.count - 1 ? ", where it ends" : ""}</small></b>`;
    };
    const draw = async () => {
      if (busy) {
        again = true;
        return;
      }
      busy = true;
      try {
        const track = layer === "track",
          total = layer === "total";
        now = await (single() ? paint(+sl.value, want) : drawFlow(cv, layer, +sl.value, want, model, from(), regular()));
        sl.min = now.first || 0;
        sl.max = now.count - 1;
        sl.disabled = false;
        /* Unless something was tapped while this was drawing: then its own time or slider number goes next. */
        if (!again) {
          if (want == null) hold = +now.time;
          want = null;
          sl.value = now.k;
        }
        tell();
        const runs = runsOf(kind());
        runChips(
          el,
          runs,
          runs.indexOf(shown()),
          (i) => {
            if (timer) stop();
            run = runs[i] === D.runList[kind()][0] ? null : runs[i];
            want = hold;
            draw();
          },
          lasts(kind()),
        );
        const L = LAYERS[layer];
        el.querySelector(".key").innerHTML = track
          ? ""
          : total
            ? snowKey()
            : L.stops.map((x, i) => `<span><i style="background:${blend(L.stops, i)}"></i>${L.key[i]}</span>`).join("");
        el.querySelector(".key").classList.toggle("many", total);
        el.querySelector(".kinds").innerHTML = track
          ? `${["Rain", "Snow", "Sleet, freezing rain"].map((n, k) => `<b>${n}</b>${WATER.map((x) => `<i style="background:${x[k + 1]}"></i>`).join("")}`).join("")}<b></b>${WATER.map(([v]) => `<span>${String(v < 0.02 ? 0.02 : v).replace(/^0/, "")}</span>`).join("")}`
          : "";
        el.querySelector(".views").hidden = !single();
        el.querySelector(".models").hidden = !ai || single() || layer === "diff";
        el.querySelector(".says").textContent =
          (shown() !== runsOf(kind())[0] ? `This is an older run, ${olderBy(shown(), runsOf(kind())[0])} behind the newest. ` : "") + L.says + (now.partial ? " This run is still coming in: sleet, freezing rain and the thickness lines are added about an hour after the rest." : "");
        sl.setAttribute("aria-valuetext", wh.textContent);
        if (!again) cv.dataset.drawn = layer; // pipeline/app_open.py --maps waits for it
      } catch (e) {
        wh.textContent = SET ? "Not saved on this phone" : "This map didn't load";
        console.error(e);
      }
      busy = false;
      if (again) {
        again = false;
        draw();
      }
    };
    /* The storm track and the total snow play as one moving picture, 10 forecast hours a second, sliding from each hour to the next. */
    const roll = async () => {
      const mine = (timer = {}),
        alive = () => timer === mine && el.isConnected;
      let clock = null,
        last = 0;
      while (alive()) {
        const at = await new Promise(requestAnimationFrame);
        if (busy || !alive()) continue;
        const hs = now.hours,
          end = hs.at(-1);
        clock ??= now.k === hs.length - 1 ? hs[now.first || 0] : now.hour;
        clock += last ? Math.min(60, at - last) / 100 : 0;
        last = at;
        if (clock > end + 10) clock = hs[now.first || 0];
        const k = Math.max(
          0,
          hs.findLastIndex((h) => h <= clock),
        );
        busy = true;
        try {
          now = await paint(k, null, k + 1 < hs.length ? (clock - hs[k]) / (hs[k + 1] - hs[k]) : 0);
          sl.value = now.k;
          hold = +now.time;
          tell();
          ahead(k);
        } catch (e) {
          console.error(e);
          if (alive()) stop();
        }
        busy = false;
        if (again) {
          again = false;
          want = +now.time;
          await draw();
        }
      }
    };
    const ahead = async (k) => {
      const g = await (layer === "track" ? trackOf(from()) : getJSON(`${from()}${layer}.json`));
      for (let i = k + 1; i < Math.min(k + 9, g.frames.length); i++) for (const f of [rainPicture(g, i), hourLines(g.frames[i])]) f.catch(() => {});
    };
    const stop = () => {
      if (typeof timer === "number") clearInterval(timer);
      timer = 0;
      pl.textContent = "Play";
    };
    sl.oninput = () => {
      stop();
      want = null;
      draw();
    };
    pl.onclick = () => {
      if (timer) return stop();
      pl.textContent = "Pause";
      if (single() && !matchMedia("(prefers-reduced-motion: reduce)").matches) return roll();
      timer = setInterval(() => {
        if (!el.isConnected) return stop();
        if (busy) return;
        sl.value = (+sl.value + 1) % (+sl.max + 1);
        draw();
      }, 420);
    };
    el.querySelectorAll("[data-layer]").forEach(
      (b) =>
        (b.onclick = () => {
          if (timer) stop();
          if (jump && hold === jump.to) hold = jump.from;
          jump = null;
          layer = b.dataset.layer;
          /* At this moment a run's total is close to nothing, so open it where there is something to see. */
          if (layer === "total" && !at && hold < Date.now() + 5 * 864e5) hold = (jump = { from: hold, to: Date.now() + 5 * 864e5 }).to;
          want = hold;
          el.querySelectorAll("[data-layer]").forEach((x) => x.setAttribute("aria-pressed", x === b));
          draw();
        }),
    );
    el.querySelectorAll("[data-model]").forEach(
      (b) =>
        (b.onclick = () => {
          model = b.dataset.model;
          want = hold;
          el.querySelectorAll("[data-model]").forEach((x) => x.setAttribute("aria-pressed", x === b));
          draw();
        }),
    );
    el.querySelectorAll("[data-view]").forEach(
      (b) =>
        (b.onclick = () => {
          store.set("view", (view = b.dataset.view));
          el.querySelectorAll("[data-view]").forEach((x) => x.setAttribute("aria-pressed", x === b));
          draw();
        }),
    );
    cv.onpointermove = (e) => {
      const r = cv.getBoundingClientRect(),
        q = now?.read(e.clientX - r.left, e.clientY - r.top);
      if (!q) return hide();
      show(e, q);
    };
    cv.onpointerdown = cv.onpointermove; // a tap needn't move
  cv.onpointerleave = lifted;
    draws.push(draw);
    draw();
  });
  return `<div id="${id}"><div class="chips scroll">${chips(
    "layer",
    names.map((k) => [k, LAYERS[k]]),
    layer,
  )}</div><div class="map"><div class="when"></div><canvas role="img" aria-label="Weather map from the European model; the words below it say what it shows"></canvas></div>
  <div class="play"><button class="btn go">Play</button><input type="range" min="0" max="30" value="0" disabled aria-label="Forecast time"></div><div class="chips scroll runs"></div><div class="chips scroll models" hidden>${chips("model", Object.entries(MODELS).filter(([, m]) => !m.alone), model)}</div><div class="chips scroll views" hidden>${chips("view", Object.entries(VIEWS), view)}</div><div class="kinds"></div><div class="key"></div><p class="small says" style="border:0;padding:8px 0 0"></p></div>`;
}

const snowKey = () =>
  LOOK.snow.map(([v, c]) => `<span><i style="background:${c}"></i>${v % 1 && v > 1 ? "" : v < 1 ? "TR" : v + '"'}</span>`).join("");
/* ---- pages ---- */
/* ---- the next ski day and the week (app_days.py) ---- */
const minus = (x) => String(x).replace("-", "−"),
  cap = (s) => s.charAt(0).toUpperCase() + s.slice(1),
  TAG = { great: "Great", good: "Good", nice: "Good", ok: "OK", rough: "Rough" },
  dayName = (s) => fmt(day(s), { weekday: "long", month: "short", day: "numeric" }),
  /* "0–1"": the lowest and highest of the models that have every hour of a window; null when none does. */
  spread = (v) => {
    const n = v.filter((x) => x != null);
    if (!n.length) return null;
    const [a, b] = [Math.min(...n), Math.max(...n)].map((x) => (x < 0.05 ? 0 : Math.round(x * 2) / 2 || "tr"));
    if (a === 0 && b === "tr") return "Trace";
    return a === b ? `${a === "tr" ? "Trace" : a + '"'}` : `${a === "tr" ? "TR" : a}–${b === "tr" ? "TR" : b + '"'}`;
  };
function nextDay(list) {
  const d = D.next?.day;
  if (!d) return "";
  const S = D.next.snow,
    part = (c, i) => spread(Object.values(S[c] || {}).map((v) => v[i])),
    sum = (c, ...i) => spread(Object.values(S[c] || {}).map((v) => (i.some((k) => v[k] == null) ? null : i.reduce((t, k) => t + v[k], 0))));
  const on = Object.keys(D.regions).filter((r) => list.length > 1 || MTN[list[0]].region === r).flatMap((r) =>
    calls(r)
      .filter((c) => c.from <= d && (c.to || c.from) >= d)
      .map((c) => [r, c]),
  );
  const say = on.length
    ? `<div class="calls">${on
        .map(([r, c]) => [r, c, callText(r, c)])
        .map(([r, c, [a, b]]) => `<a href="#${MTN[c.site]?.slug || "mountains"}">${sign(c)}<span><b>${esc(D.regions[r].name)}: ${esc(a)}</b><small>${esc(b)}</small></span></a>`)
        .join("")}</div>`
    : `<p class="sub"><strong>No GO or WATCH for this day.</strong> These are the models and the NWS forecast, not a recommendation.</p>`;
  /* A dry stretch is one quiet word, not a row of zeros; a trace has no smaller print. */
  const NONE = '0"',
    snow = (x, none) => (x === NONE ? `<b class="dry">${none}</b>` : `<b${x === "Trace" ? ` class="dry"` : ""}>${x || "–"}</b>`),
    small = (...x) =>
      x
        .filter(Boolean)
        .map((y) => `<small>${y}</small>`)
        .join(""),
    /* Two windows as one amount, and how it splits at the hour between them. Zero only when every model has both windows and none has snow in them. */
    stretch = (c, i, j, by) => {
      const v = Object.values(S[c] || {}),
        none = (k) => v.every((x) => x[k] != null && x[k] < 0.05),
        most = (k, other) => v.every((x) => x[k] >= 4 * x[other]),
        all = sum(c, i, j),
        [early, late] = [part(c, i), part(c, j)];
      if (!v.length || v.some((x) => x[i] == null || x[j] == null))
        return {
          is: all === NONE ? null : all,
          note: early && early !== NONE ? `${early} by ${by}` : late && late !== NONE ? `${late} after ${by}` : "",
        };
      const split = none(j)
        ? `all by ${by}`
        : none(i)
          ? `all after ${by}`
          : most(i, j)
            ? `mostly by ${by}`
            : most(j, i)
              ? `mostly after ${by}`
              : early === all
                ? `some of it after ${by}`
                : `${early} by ${by}`;
      return { is: all, note: [NONE, "Trace"].includes(all) ? "" : split };
    };
  let wet = false;
  const rows = list
    .map((c) => {
      const s = D.sites[c],
        w = (s.days || []).find((x) => x.d === d),
        own = s.calls.find((k) => k.first === d && k.last === d) || s.calls.map((k) => k.alone).find((k) => k?.day === d),
        t = D.timing.find((x) => x.site === c && x.day === d),
        got = s.fell.days.find((x) => x.d === d && x.in != null),
        total = got
          ? got.in > 0 && `${g(got.in)}" reported (24 h)`
          : own?.ml > 0
            ? `${g(own.ml)}" on the report, our number`
            : !own && coming(c, d)?.v >= 0.5 && `about ${Math.round(coming(c, d).v)}" on the report, ${coming(c, d).src === "ours" ? "our number" : "NBM"}`,
        /* To first chair, so nothing between the 5 am report and the lifts drops out; then the part the report itself can hold. */
        since = t
          ? { is: `${g(t.inches[0])}"`, note: `our split${t.report != null ? `, ${g(t.report)}" of it by 5 am` : ""}` }
          : stretch(c, 0, 1, "5 am"),
        lifts = t ? { is: `${g(t.inches[1])}"`, note: "our split of the day" } : stretch(c, 2, 3, "noon");
      /* The resort's own amount so far, in place of the models' when they have less for the whole stretch. */
      const models = Math.max(0, ...Object.values(S[c] || {}).map((x) => (x[0] == null || x[1] == null ? 0 : x[0] + x[1]))),
        more = part(c, 1);
      if (got?.since > (t ? t.inches[0] : models))
        Object.assign(since, {
          is: `${g(got.since)}"`,
          note: `reported by 5 am${more && more !== NONE && more !== "Trace" ? `, ${more} more before 9 in the models` : ""}`,
        });
      else if (got?.since > 0) since.note = `${g(got.since)}" of it reported by 5 am`;
      const dry = since.is === NONE && lifts.is === NONE && !total;
      wet ||= !dry;
      return `<div class="nx"><h3>${esc(s.name)}</h3>${dry ? `<p class="both">${snow(NONE, "Dry")}</p>` : `<p>${snow(since.is, "None")}${small(since.is !== NONE && since.note, total)}</p><p>${snow(lifts.is, "None")}${small(lifts.is !== NONE && lifts.note)}</p>`}<div class="wx">${
        w
          ? `<span class="tag ${w.tag}">${TAG[w.tag]}</span><span>${esc(cap(whyDay(c, d, w).join(", ")))}</span><small>${minus(w.lo)} to ${minus(w.hi)}°, feels ${minus(w.feel)}° midday, gusts ${w.gust} mph${w.ski ? `. ${esc(w.ski)}` : ""}</small>`
          : `<small>No full NWS forecast for this day.</small>`
      }</div><div class="sun">${lightHours(w?.light)}</div></div>`;
    })
    .join("");
  /* The update's own words for the day, by state: the early check's on a GO morning in the open, the evening's under a line to tap. Not in a copy to look at (D.sample). */
  const near = Object.keys(D.regions).filter((r) => list.some((c) => MTN[c].region === r)),
    P = (r) => D.states?.[r] || {},
    who = (r) => (near.length > 1 ? `${esc(D.regions[r].name)}: ` : ""),
    ownWords = D.sample
      ? ""
      : near.map((r) => (P(r).check ? `<div class="md"><h3>${who(r)}${who(r) ? "early check" : "Early check"}${P(r).checkAt ? `, ${esc(P(r).checkAt)}` : ""}</h3>${markdown(P(r).check)}</div>` : "")).join("") +
        near.map((r) => (P(r).next ? `<details class="why"><summary>${who(r)}${who(r) ? "our" : "Our"} words for the next ski day${P(r).nextDay ? `, ${esc(P(r).nextDay)}` : ""}</summary><div class="md">${markdown(P(r).next)}</div></details>` : "")).join("");
  const R = D.next.runs,
    runs = [R.hrrr && `HRRR ${zrun(R.hrrr)}`, R.nbm && `NBM ${zrun(R.nbm)}`].filter(Boolean).join(" and ");
  return `<section class="band" id="next"><h2>${esc(dayName(d))}</h2>${say}${wet ? "" : `<p class="sub">${list.length > 1 ? "Dry everywhere" : "Dry"}: no new snow in the forecast.</p>`}${ownWords}
  <div class="nexts${wet ? "" : " nosnow"}"><div class="nx head"><span></span>${wet ? "<span>New since lifts closed</span><span>While lifts run</span>" : ""}<span>What it's like outside</span><span>Sun by the hour, 9 am to 3 pm</span></div>${rows}</div>
  ${list.some((c) => (D.sites[c].days || []).find((x) => x.d === d)?.light) ? `<p class="small suns-key"><span class="suns"><i class="good"></i></span> sun <span class="suns"><i class="soft"></i></span> some shadow <span class="suns"><i class="flat"></i></span> flat light</p>` : ""}<details class="how"><summary>How to read this</summary><p class="small">${
    runs
      ? `Snow ranges run from the lower to the higher of two short-range models (${runs}). New since lifts closed runs from 4 pm ${wd(plus(d, -1))} to first chair, about 9 am ${wd(d)}; the 24-hour number stops at the morning report, about 5 am. Lifts run 9 am to 4 pm. TR is a trace, under a quarter inch.`
      : "The short-range models aren't in right now, so there is no split of the snow by time of day."
  }</p>
  ${list.some((c) => (D.sites[c].days || []).find((x) => x.d === d)?.light) ? `<p class="small">The sun dots are direct sun in the HRRR model (${zrun(D.runs.light)} run). Trust an empty dot more than a sunny one: at two mountain weather stations, Nov 15 to Dec 21, hours it called flat were flat about 5 times in 6, but hours it gave sun were still flat about 1 time in 3.</p>` : ""}</details></section>`;
}
/* Seven small suns, 9 am to 3 pm: full for good light, half for some shadow, empty for flat (app_light.py). */
const lightHours = (h) =>
  h
    ? `<span class="suns" role="img" aria-label="${h.map((x, i) => `${((i + 8) % 12) + 1} ${i < 3 ? "am" : "pm"} ${{ good: "sun", soft: "some shadow", flat: "flat light" }[x]}`).join(", ")}">${h.map((x, i) => `<i class="${x}" data-tip="${esc(`<b>${((i + 8) % 12) + 1} ${i < 3 ? "am" : "pm"}</b>${{ good: "Good light expected", soft: "Some shadow expected", flat: "Flat: little or no direct sun expected" }[x]}`)}"></i>`).join("")}</span>`
    : "";
/* One line per danger level, the resorts it covers together. The rating for the day shown when it is out, else today's, and the line says so. */
function danger(d, list) {
  if (!D.avalanche) return `<p>The avalanche feed didn't load. Read ${links3()} yourself.</p>`;
  const noon = Date.parse(`${d}T19:00:00Z`),
    groups = {};
  for (const c of list) {
    const a = D.avalanche[c];
    if (!a) continue;
    const now = a.level && Date.parse(a.start) <= noon && noon < Date.parse(a.until),
      x = now ? a : a.next?.d === d ? a.next : a.level ? a : null,
      id = `${x ? `${x.level}|${x.word}` : `0|${a.why}`}|${x && x === a && !now ? a.until : ""}`;
    (groups[id] ||= []).push([c, a]);
  }
  return `<ul class="danger">${Object.entries(groups)
    .sort((p, q) => q[0][0] - p[0][0])
    .map(([id, v]) => {
      const [n, word, old] = id.split("|"),
        why = [...new Set(v.map(([, a]) => a.problem).filter(Boolean))],
        warn = v.filter(([, a]) => a.warn);
      return `<li><span class="lv l${n}">${+n || "?"}</span><div><b>${+n ? `${cap(word)}, ${n} of 5` : "No rating"}</b>: ${v
        .map(([c, a]) => `<a href="${esc(a.link)}">${esc(D.sites[c].name)}</a>`)
        .join(
          ", ",
        )}<small>${[+n ? "" : cap(word) + ".", why.length ? `Main problem: ${why.join(", ")}.` : "", old ? `This is the latest rating, ${Date.parse(old) < Date.now() ? "which ended" : "good until"} ${mt(old, { weekday: "long", hour: "numeric" })}; the next one isn't out.` : "", warn.length ? `The feed also shows an avalanche ${warn[0][1].warn} at ${warn.map(([c]) => D.sites[c].name).join(", ")}: read it.` : ""].filter(Boolean).join(" ")}</small></div></li>`;
    })
    .join("")}</ul><p class="small">For the backcountry zone around each resort, not the resort's own runs. From avalanche.org.</p>`;
}
const links3 = () =>
  `<a href="https://avalanche.state.co.us">CAIC</a>, <a href="https://utahavalanchecenter.org">UAC</a> or <a href="https://bridgertetonavalanchecenter.org">BTAC</a>`;
/* NWS alerts on each drive, then the official page for the road itself, which we can't read from here. */
function roads() {
  const span = (x) => {
    const a = Math.max(Date.parse(x.from), Date.now());
    return `${Date.parse(x.from) <= Date.now() ? "now" : `from ${mt(a)}`} until ${mt(x.to)}`;
  };
  return `<ul class="danger">${Object.entries(D.routes || {})
    .map(([r, v]) => {
      const got = (D.alerts || []).filter((x) => x.region === r),
        silent = D.alertsMissed?.[r] === true,
        missed = silent ? [] : (D.alertsMissed?.[r] || []).map((x) => D.sites[x]?.name || x);
      return `<li><div><b>${esc(v.name)}</b>: ${
        !D.alerts || silent
          ? "weather alerts didn't load"
          : got.length
            ? got
                .map(
                  (x) =>
                    `<strong class="alert">${esc(x.event)}</strong> ${span(x)} (${esc([...x.on, ...x.at.map((c) => D.sites[c].name)].join(", "))})`,
                )
                .join("; ")
            : `no weather alerts${missed.length ? " at the places that answered" : ""}`
      }${missed.length ? ` (${esc(missed.join(", "))} didn't load)` : ""}. <a href="${esc(v.status[1])}">Road status on ${esc(v.status[0])}</a></div></li>`;
    })
    .join("")}</ul><p class="small">Alerts are the National Weather Service's, for ${Object.values(D.routes || {})
    .flatMap((v) => v.places)
    .filter((x) => x !== "the canyon")
    .join(", ")}, Little Cottonwood and the resorts. This list is weather alerts only, not closures.</p>`;
}
/* A row a mountain, a column a day. On a phone one or two mountains have their days below each other; the full list turns into miniWeek(). */
function week(list) {
  const days = [...new Set(list.flatMap((c) => (D.sites[c].days || []).map((x) => x.d)))].sort();
  if (!days.length) return `<p>No current NWS grid, so the days can't be read.</p>`;
  return `<div class="scroll${list.length > 2 ? " bigweek" : ""}"><div class="week" style="--days:${days.length};--sites:${list.length}"><span class="d"></span>${days.map((d) => `<span class="d ${[0, 6].includes(day(d).getDay()) ? "we" : ""}"><b>${wd(d)}</b> ${num(d)}</span>`).join("")}${list
    .map(
      (c) =>
        `<b class="r">${esc(D.sites[c].name)}</b>${days
          .map((d) => {
            const x = dayAt(c, d);
            return x ? `<span class="cell ${x.tag}" tabindex="0" data-tip="${esc(x.tip)}"><b>${TAG[x.tag]}</b><small>${esc(x.why.join(", "))}</small>${x.more ? `<em>${x.more}</em>` : ""}</span>` : `<span class="cell">–</span>`;
          })
          .join("")}`,
    )
    .join("")}</div></div>${list.length > 2 ? miniWeek(list, days) : ""}${whereTo(list)}`;
}
/* One mountain's day: its word, the reasons, and the new snow where the reasons don't already say it. */
function dayAt(c, d) {
  const w = (D.sites[c].days || []).find((x) => x.d === d);
  if (!w) return null;
  const got = D.sites[c].fell.days.find((x) => x.d === d)?.in,
    next = coming(c, d),
    n = got ?? w.new?.in ?? next?.v,
    from = w.new ? w.new.from : next?.src;
  return {
    tag: w.tag,
    why: whyDay(c, d, w),
    n: n ?? 0,
    inches: inchesOf(w.why, n),
    more: n >= 1 && !w.why.some((x) => x.includes('" new')) ? `${Math.round(n)}" new` : "",
    tip: `<b>${esc(D.sites[c].name)}, ${wd(d)} ${md(d)}</b>${minus(w.lo)} to ${minus(w.hi)}°, feels ${minus(w.feel)}° midday<br>Gusts ${w.gust} mph<br>Cloud ${w.sky}%${n == null ? "" : `<br>On the morning report: ${got == null ? `${amount(n)} (${from === "ours" ? "our number" : "NBM"})` : `${g(got)}"`}`}`,
  };
}
/* The table at a phone's width, to scan: days down, mountains across, each box its word, the new snow and its reasons in a word each. */
/* 6+2" is 6" on the 5 am report and 2" more by 11 am, as the reasons say it. */
function inchesOf(why, n) {
  const [, had, by11, more] = (why.find((x) => x.includes('" new')) || "").match(/^([\d.]+)" new( by 11 am)?(?:, (\d+)" more)?/) || [];
  return by11 ? `+${had}"` : had ? `${had}${more ? `+${more}` : ""}"` : n >= 1 ? `${Math.round(n)}"` : "";
}
const BRIEF = [[/" new on /, (x) => x.match(/on [\d.]+"/)[0]], [/" new/, ""], [/^flat light until/, "flat early"], [/^flat light after/, "flat late"], [/^flat light/, "flat light"], ["medium-density snow", "medium snow"], ["light, dry snow", "dry snow"], ["partly sunny", "part sun"], ["mostly cloudy", "cloudy"]];
const brief = (x) => {
  const to = (BRIEF.find(([k]) => (k.test ? k.test(x) : k === x)) || [, x])[1];
  return to.call ? to(x) : to;
};
function miniWeek(list, days) {
  const all = days.flatMap((d) => list.map((c) => dayAt(c, d))).filter(Boolean),
    note = [all.some((x) => x.inches.includes("+")) && `6+2" means 6" on the 5 am report and 2" more by 11 am.`, all.some((x) => x.why.some((t) => t.includes('" new on '))) && `4" on 6" means 6" the day before.`].filter(Boolean);
  return `<div class="mini7" style="--sites:${list.length}"><span></span>${list.map((c) => `<b class="r">${esc(D.sites[c].name)}</b>`).join("")}${days
    .map(
      (d) =>
        `<span class="d"><b>${wd(d)}</b>${num(d)}</span>${list
          .map((c) => {
            const x = dayAt(c, d);
            return x ? `<span class="cell ${x.tag}" tabindex="0" data-tip="${esc(x.tip)}"><b>${TAG[x.tag]}</b>${x.inches ? `<em>${x.inches}</em>` : ""}${x.why.map(brief).filter(Boolean).map((t) => `<small>${esc(t)}</small>`).join("")}</span>` : `<span class="cell">–</span>`;
          })
          .join("")}`,
    )
    .join("")}</div>${note.length ? `<p class="small mini7note">${note.join(" ")}</p>` : ""}`;
}
/* What we call snow by its ratio, a whole number: the word from this many inches to one of water up. The one place in v2; SNOW_KEY says it in words, and
   pipeline/app_days.py (DENSITY) is the same for the updates and the day's reasons (a test holds them together). */
const SNOW_IS = [[20, "blower"], [15, "light"], [12, "medium"], [10, "dense"], [0, "heavy"]],
  SNOW_KEY = "9:1 or less is heavy, 10 or 11 dense, 12 to 14 medium, 15 to 19 light, 20 or more blower.",
  snowIs = (slr) => (slr ? SNOW_IS.find(([from]) => slr >= from)[1] : "");
/* A powder day's reasons. Until a report has measured the water, app_days.py says "heavy snow" or "dry snow" from the air's temperature. At Alta and Jackson the page has a ratio for the same morning (the
   one before, under less than 3" new), so its word goes there. A day marked down for warmth though the ratio is medium or better had a milder storm; a thaw by 11 am stays heavy. What a report
   measured stands. FELT: app_days.py's, the words where "light snow" would read as a forecast of it. */
const FELT = { heavy: "heavy snow", dense: "dense snow", medium: "medium-density snow", light: "light, dry snow", blower: "blower snow" };
const whyDay = (c, d, w) => {
  if (!PLUME?.PLACE[c]) return w.why;
  const below = w.new?.in < 3 && w.why.some((x) => x.endsWith("the day before")),
    word = w.new?.measured ? "" : quality(c, below ? plus(d, -1) : d).word;
  return w.why.flatMap((x) =>
    x === "dry snow" ? FELT[word] || [] : x !== "heavy snow" || !word || w.new?.thaw ? x : ["heavy", "dense"].includes(word) ? FELT[word] : "milder storm",
  );
};
/* Powder days with flat light or wind: what to ski, one line for the days a place says the same thing. */
function whereTo(list) {
  const lines = [];
  for (const c of list)
    for (const x of (D.sites[c].days || []).filter((x) => x.ski)) {
      const same = lines.find((y) => y.c === c && y.ski === x.ski);
      if (same) same.days.push(x.d);
      else lines.push({ c, days: [x.d], ski: x.ski });
    }
  lines.sort((a, b) => a.days[0].localeCompare(b.days[0]));
  return lines.length ? `<div class="trees"><h3>Powder days that need the trees</h3><ul>${lines.map((x) => `<li><b>${esc(D.sites[x.c].name)}, ${listed(x.days.map((d) => `${wd(d)} ${md(d)}`))}.</b> ${esc(x.ski)}</li>`).join("")}</ul></div>` : "";
}
/* The table stops where the Weather Service's mountain forecasts do. A trip on the table that runs longer: say so, and when its last days come in. */
const beyond = () => {
  const end = SITES.flatMap((c) => (D.sites[c].days || []).map((x) => x.d)).sort().at(-1),
    x = ahead().filter((x) => x.open && end && x.last > end)[0];
  return x ? ` The Weather Service's mountain forecasts stop at ${fullDay(end)}, ${md(end)}, so ${plus(end, 1) === x.last ? "" : "the days to "}${fullDay(x.last)}, ${md(x.last)} ${plus(end, 1) === x.last ? "comes in tomorrow" : "come in one a day"}.` : "";
};
const weekNote = () =>
  `<p class="small">How good the skiing should be if you're there. Deep new snow counts first; with less than 6" the weather decides. Past the third day it's a first look.${beyond()}</p>
  <details class="why"><summary>How a day gets its word</summary><p>With 6" or more of new snow by 11 am, or 10" on two reports together, a day starts at Great. It drops a step for each of these: flat light, gusts of 35 mph or more, a feel of 0° or colder, and heavy or dense snow (under 11 inches to one of water, a mild storm where nobody has measured the water, or a thaw by 11 am). When the only thing against the snow is how mild the storm is, that one reads "milder storm". Gusts of 45 or a feel of −18° cost two steps, and then OK is the best it can do. Ten inches or more that isn't heavy or dense earns one step back and keeps the day at OK or better, but only a day with no trouble is Great.</p><p>With less snow, Good means some sun, gusts under 30 and a feel of 5° or warmer. Rough means gusts of 45, a feel of −18°, or flat light together with wind or cold. Rain is Rough whatever fell.</p><p>On 95 past days with a write-up, Great was the only word that clearly held up, so don't read much into Good against OK. It can't see a thin base, a closed lift or snow the wind has moved.</p><p>The weather is the National Weather Service's for each mountain.${D.runs.light ? " For the first day or two the light comes from HRRR's direct sun; after that it's our reading of the clouds." : " The light is our reading of the clouds."} The inches are the morning report's once it's in, then our number, then NBM's.</p></details>`;
const written = () => {
  const at = OLD?.at || D.updates?.at, // an early check is saved too, but it leaves the words as they were
    from = D.written || D.brief.day;
  return at && (OLD || mtDay(at) === from) ? `written ${mt(at)}` : `written ${wd(from)} ${md(from)}`;
};
/* ---- the written updates kept in live/updates/ (pipeline/save_update.py) ---- */
/* A storm under way whose newest number is for the mornings left (app_data.py, rests()): that number everywhere, and the one from before it began kept as `before`. */
const toCome = (k) => (k.rest ? { ...k, ...k.rest, rest: null, left: null, change: null, before: { first: k.first, last: k.last, ml: k.ml } } : k);
const falling = (sites) => Object.values(sites).forEach((s) => (s.calls = s.calls.map(toCome)));
/* An earlier one is the same page with that update's words, snow numbers and calls put in; everything a machine makes stays current. */
function openUpdate(i) {
  const u = D.updates.earlier[i];
  OLD = u || null;
  D = u
    ? {
        ...LIVE,
        overview: u.overview,
        written: u.written,
        states: u.states || {},
        brief: { ...u.brief, picture: u.brief.pmLead || u.brief.lead, rows: u.brief.rows?.map((x) => ({ ...x, ask: "" })), regions: null },
        issued: u.issued,
        timing: u.timing,
        decisions: u.decisions,
        sites: Object.fromEntries(Object.entries(LIVE.sites).map(([c, s]) => [c, { ...s, calls: (u.calls[c] || []).map(toCome) }])),
      }
    : LIVE;
  route();
}
addEventListener("click", (e) => {
  const b = e.target.closest?.("[data-update]");
  if (!b) return;
  history.replaceState(null, "", "#home");
  openUpdate(b.dataset.update);
});
const picker = () =>
  D.updates?.earlier.length
    ? `<div class="chips updates scroll" role="group" aria-label="Written updates">${[D.updates, ...D.updates.earlier]
        .map(
          (u, i) =>
            `<button type="button" class="chip" data-update="${i - 1}" aria-pressed="${OLD ? OLD.at === u.at : !i}">${i ? mt(u.at) : u.at ? `${mt(u.at)} (newest)` : "Newest"}</button>`,
        )
        .join("")}</div>`
    : "";
/* Words newer than the last brief have no brief of their own: app_data.py words() then leaves its link and text out. */
const thatBrief = () => (D.brief.url ? `<p><a href="${esc(D.brief.url)}">Read the ${md(D.brief.day)} brief</a></p>` : `<p>This update has no words here.</p>`),
  paper = () => (D.brief.url ? "brief" : "update");
const oldNote = () =>
  OLD
    ? `<div class="band old"><p class="late" role="status"><b>You're reading the update from ${mt(OLD.at, { weekday: "long", hour: "numeric", minute: "2-digit" })}.</b> Its words, snow numbers and calls are old. Everything else here is current: maps, model tables, weather, snow reports and forecasters' notes. <button type="button" class="btn" data-update="-1">Back to the newest</button></p></div>`
    : "";
/* What is different from the update before: our calls, then our snow numbers, worked out by save_update.py, under the written sentence on why. */
function changed() {
  if (OLD) return "";
  const c = D.updates?.changed,
    why = D.overview.changed;
  if (!c && !why) return "";
  const mornings = (k) => k.dates.replace(/ morning reports?$/, ""),
    likely = (k) => (k.band ? `${g(k.band[0])}–${g(k.band[1])}"` : "without a range"),
    arrow = (by) =>
      `<svg viewBox="0 0 16 16" width="16" height="16" role="img" aria-label="${by > 0 ? "up" : "down"}" style="transform:rotate(${by > 0 ? 0 : 180}deg)"><path d="M8 14V3M3 8l5-5 5 5"/></svg>`,
    place = (x) => (x.site ? code(x.site) : "every resort"),
    best = (x) => (x.best ? `best day ${wd(x.best)}` : "no best day"),
    said = (c?.calls || []).map(({ region, now, was }) => {
      const x = now || was,
        diff =
          now && was
            ? [
                was.call !== now.call && was.call,
                was.site !== now.site && place(was),
                (was.from !== now.from || was.to !== now.to) && range(was.from, was.to),
                was.best !== now.best && was.best && best(was),
                was.conf !== now.conf && `${was.conf || "no"} confidence`,
              ].filter(Boolean)
            : [],
        note = [
          now && was?.best !== now.best && now.best && best(now),
          now && was && was.conf !== now.conf && `${now.conf || "no"} confidence`,
        ].filter(Boolean);
      return `${now ? sign(now) : `<span class="sign none">Off</span>`}<span><b>${esc(D.regions[region].name)}: ${esc(place(x))}, ${esc(range(x.from, x.to))}</b><small>${esc(cap(`${note.length ? note.join(", ") + "; " : ""}${!was ? "new" : !now ? `was ${was.call}` : `was ${diff.join(", ")}`}`))}</small></span>`;
    });
  const first = {}, // a storm's first numbers go on one line
    nums = [],
    list = (v) => v.map((k) => `<b>${g(k.ml)}"</b> for ${mornings(k)}`).join(" and ");
  for (const { site, now, was } of c?.numbers || []) {
    const name = esc(code(site)),
      [n, w] = [now[0], was[0]];
    if (!w) for (const k of now) (first[mornings(k)] ||= []).push(`${name} <b>${g(k.ml)}"</b>`);
    else if (!n) nums.push(`${name}: no number now <small>was ${list(was).replace(/<\/?b>/g, "")}</small>`);
    else if (now.length > 1 || was.length > 1) nums.push(`${name}: ${list(now)} <small>was ${list(was).replace(/<\/?b>/g, "")}</small>`);
    else if (mornings(n) === mornings(w) && n.ml === w.ml)
      nums.push(`${name}, ${mornings(n)}: still <b>${g(n.ml)}"</b> <small>likely ${likely(n)}, was ${likely(w)}</small>`);
    else
      nums.push(
        `${name}, ${mornings(n)}: ${n.ml === w.ml ? "" : arrow(n.ml - w.ml)}<b>${g(n.ml)}"</b> <small>was ${g(w.ml)}"${mornings(n) === mornings(w) ? "" : ` for ${mornings(w)}`}</small>`,
      );
  }
  nums.push(...Object.entries(first).map(([k, v]) => `First numbers for ${k}: ${v.join(", ")}`));
  if (!nums.length && !said.length && !why) return `<p class="small same">Our snow numbers and calls are the same as ${mt(c.since)}.</p>`;
  return `<div class="changed"><h2>What changed${c ? ` since ${mt(c.since)}` : ""}</h2>${why ? markdown(why) : ""}${said.length ? `<div class="calls">${said.map((x) => `<div>${x}</div>`).join("")}</div>` : ""}${nums.length ? `<ul>${nums.map((x) => `<li>${x}</li>`).join("")}</ul>` : ""}</div>`;
}
/* Storms where newer model runs have moved a lot since the words were written; how much counts is fixed in save_update.py. */
const newerRuns = (sites) =>
  OLD
    ? ""
    : (D.updates?.moved || [])
        .filter((x) => sites.includes(x.site))
        .slice(0, 3)
        .map(
          (x) =>
            `<p class="late">Newer model runs are <b>${x.now > x.was ? "snowier" : "drier"}</b> for ${esc(code(x.site))}, ${range(x.first, x.last)}, than when this was written: ${amount(x.now)} on average now, ${amount(x.was)} then. Our number comes with the next update.</p>`,
        )
        .join("");
/* On a day with no written title, the overview's own first sentence, or its first clause when that is long. */
const opening = (text) => {
  const plain = (text || "")
      .replace(/\*\*/g, "")
      .replace(/\[([^\]]*)\]\([^)]*\)/g, "$1")
      .trim()
      .split("\n")[0]
      .replace(/\b([ap])\.m\./g, "$1m")
      .replace(/\bU\.S\./g, "US")
      .replace(/\b(Jan|Feb|Aug|Sept?|Oct|Nov|Dec)\. (?=\d)/g, "$1 ")
      .replace(/\b(Mt|St|Ft)\. /g, (_, x) => ({ Mt: "Mount ", St: "Saint ", Ft: "Fort " })[x]),
    first = sentence(plain)[0];
  return (first.length > 90 ? first.split(/[:;] /)[0] : first).replace(/[.:;]$/, "") || "Across the West";
};
/* The brief's questions wait at the end of the page, and a count of them stays in the header until each is dealt with. The page can't
   take an answer itself (it is only files), so it hands over the question ready to answer in the forecast chat. */
const askKey = (x) => `asked-${D.brief.day}-${x.when}`,
  /* "Did you ski" has its own form below, so the brief's copy of that question isn't asked twice. */
  asks = () => (D.brief.rows || []).filter((x) => x.ask && !/^did you ski/i.test(x.ask) && !store.get(askKey(x))),
  skied = () => (D.asks || []).filter((x) => !store.get(`skied-${x.day}`));
function questions() {
  if (OLD) return "";
  const Q = asks(),
    K = skied(),
    n = Q.length + K.length;
  return `<section class="band" id="questions"><h2>${n ? `Before you go: ${n === 1 ? "one question" : `${n} questions`}` : "Skied lately?"}</h2>${K.map(
    (x) =>
      `<div class="ask"><h3>Did you ski ${esc(dayName(x.day))}?</h3><p class="small">${
        x.call
          ? `Our call was ${esc(x.call)}${x.site ? ` at ${esc(code(x.site))}` : ""}.`
          : `We had no call, and ${x.inches.map(([c, v]) => `${esc(code(c))} reported ${g(v)}"`).join(", ")}.`
      }</p>${skiForm(x.day)}</div>`,
  ).join("")}${Q.map(
    (x) =>
      `<div class="ask"><p class="small">${esc(x.where)}, ${esc(x.when)}</p><p>${inline(x.ask.charAt(0).toUpperCase() + x.ask.slice(1))}</p><div class="row"><button class="btn" data-copy="${esc(x.when)}">Copy it to answer in chat</button><button class="btn" data-done="${esc(x.when)}">Done, hide it</button><span class="small" role="status"></span></div></div>`,
  ).join(
    "",
  )}<details class="ask"${n ? "" : " open"}><summary>Log ${K.length ? "another" : "a"} ski day</summary><br>${skiForm("")}</details></section>`;
}
/* The answer goes to our own log as a GitHub issue the reader sends (answers.yml files it): the page is only files and can't write. */
const SKI_PLACES = [
  ["CABTP", "Colorado"],
  ["SCEC2", "Colorado"],
  ["CO070", "Colorado"],
  ["SMASS", "Colorado"],
  ["STORM", "Colorado"],
  ["CLN", "Utah"],
  ["JHRV", "Jackson"],
];
const skiForm = (d) =>
  `<form class="ski" data-day="${d}">${d ? "" : `<label>Day<input type="date" name="day" required max="${D.today}" value="${D.today}"></label>`}<label>Where<select name="where"><option value="">Pick a resort</option>${SKI_PLACES.map(([c]) => `<option value="${c}">${esc(D.sites[c].name)}</option>`).join("")}<option value="Snowbird|Utah">Snowbird</option><option value="Other|Colorado">Somewhere else in Colorado</option><option value="Other|Utah">Somewhere else in Utah</option><option value="Other|Jackson">Somewhere else in Wyoming</option><option value="no">${d ? "I didn't ski" : "I didn't ski that day"}</option></select></label><fieldset><legend>Worth it? 1 is no, 5 is yes</legend>${[1, 2, 3, 4, 5].map((n) => `<label class="chip"><input type="radio" name="worth" value="${n}">${n}</label>`).join("")}</fieldset><label class="wide">Anything to remember<textarea name="note" rows="2" maxlength="350" placeholder="Snow, light, wind, crowds"></textarea></label><div class="row wide"><button class="btn">Send it</button><span class="small" role="status">Opens GitHub with your answer filled in. Press Create there and it goes in the log, which is public.</span></div></form>`;
addEventListener("submit", (e) => {
  const f = e.target.closest?.("form.ski");
  if (!f) return;
  e.preventDefault();
  const v = Object.fromEntries(new FormData(f)),
    say = f.querySelector("[role=status]"),
    d = f.dataset.day || v.day;
  if (!v.where) return void (say.textContent = "Pick where you skied, or that you didn't.");
  const [where, region] = v.where.split("|"),
    no = where === "no",
    asked = (D.asks || []).find((x) => x.day === d);
  const lines = [
    `did: ${no ? "not" : "skied"}`,
    `where: ${no ? "" : where}`,
    `region: ${region || SKI_PLACES.find(([c]) => c === where)?.[1] || asked?.region || "Colorado"}`,
    `worth: ${no ? "" : v.worth || ""}`,
    `note: ${v.note.replace(/\s+/g, " ").trim()}`,
  ];
  open(
    `https://github.com/tefla1337/Storm-chaser/issues/new?title=${encodeURIComponent(`Ski day ${d}`)}&body=${encodeURIComponent(lines.join("\n"))}`,
    "_blank",
    "noopener",
  );
  say.innerHTML = `Press Create on the GitHub page that opened. The question goes away here once it's filed, within the hour. ${f.dataset.day ? `<button type="button" class="btn" data-skied="${d}">Hide it now</button>` : ""}`;
});
/* What the newest short update saw (live/overview.md, "Latest look"), until the next main one. */
const looked = () => {
  const L = D.overview.look;
  return L && !OLD ? `<p class="looked"><b>Looked again ${L.day === mtDay(new Date().toISOString()) ? "" : `${wd(L.day)} `}at ${esc(L.at)}.</b> ${inline(L.text)}</p>` : "";
};
/* Say plainly when the written part is behind: before 1 pm Mountain yesterday's is normal, after that today's should be in. Once there are several
   updates a day (D.twice, set by the scorer's STANDING_START; the same hours as its UPDATE_DUE), the overnight one should be in by 7 am, the morning one by 1 pm and the
   afternoon one by 8 pm. v2's sample copy (make/snapshot.py) is meant to be old. */
function oldWords() {
  if (OLD || D.sample) return "";
  const now = new Date().toISOString(),
    today = mtDay(now),
    hour = mtHour(now),
    U = D.twice,
    from = D.written || D.brief.day,
    wrote = U?.last?.[0] || from;
  /* A saved copy can't know what has come in since, and nothing on it is still updating. */
  if (SET) return wrote < today ? `<p class="late"><b>These words are from ${dayName(wrote)}.</b></p>` : "";
  const want = hour >= (today < "2026-12-28" ? 20 : 16) ? [today, "pm"] : hour >= 13 ? [today, "mid"] : hour >= 7 ? [today, "am"] : [plus(today, -1), "pm"]; // am, mid, pm: their order as text too
  if (U && want[0] >= U.start) {
    if (U.last && U.last.join() >= want.join()) return "";
    const name = (s) => ({ am: "overnight", mid: "morning", pm: "afternoon" })[s],
      old = U.last && Math.round(((day(today) - day(U.last[0])) / 864e5) * 24 + hour - { am: 5, mid: 10, pm: 14 }[U.last[1]]);
    return `<p class="late"><b>The ${name(want[1])} update hasn't come in.</b> Our words, snow numbers and calls below are from ${U.last ? `the ${name(U.last[1])} update on ${dayName(U.last[0])}, about ${old} hours ago` : `${wd(from)} ${md(from)}`}.</p>`;
  }
  const due = hour >= 13 ? today : plus(today, -1),
    late = Math.round((day(due) - day(from)) / 864e5);
  return late > 0
    ? `<p class="late"><b>These words are old.</b> They are from ${wd(from)} ${md(from)}${late > 1 ? `, ${late} days behind` : `, and ${due === today ? "today" : "yesterday"}'s haven't come in`}. The maps, tables and ski-day weather are still updating.</p>`
    : "";
}
function askCount() {
  if (OLD) return;
  const n = asks().length + skied().length,
    el = $("#asks");
  el.hidden = !n;
  el.textContent = n === 1 ? "1 question" : `${n} questions`;
}
addEventListener("click", async (e) => {
  const b = e.target.closest?.("[data-copy],[data-done],[data-questions],[data-skied]");
  if (!b) return;
  if (b.dataset.skied) {
    store.set(`skied-${b.dataset.skied}`, "1");
    $("#questions").outerHTML = questions();
    return askCount();
  }
  if (b.dataset.questions != null) {
    e.preventDefault();
    if (!$("#questions")) {
      location.hash = "back";
      await new Promise((ok) => setTimeout(ok, 60));
    }
    $("#questions")?.scrollIntoView({ behavior: "smooth" });
    return;
  }
  const x = D.brief.rows.find((q) => q.ask && q.when === (b.dataset.copy || b.dataset.done));
  if (b.dataset.done) {
    store.set(askKey(x), "1");
    const box = $("#questions");
    box.outerHTML = questions();
    return askCount();
  }
  const said = b.parentElement.querySelector("[role=status]");
  try {
    await navigator.clipboard.writeText(`About the ${md(D.brief.day)} ${paper()}, ${x.where}, ${x.when}: ${x.ask.replace(/\*\*/g, "")}\n\nMy answer: `);
    said.textContent = "Copied. Paste it in your forecast chat and finish the last line.";
  } catch {
    said.textContent = "Your browser blocked copying. Select the question above instead.";
  }
});
/* Snow for the next 15 days at Alta/Snowbird and Jackson, model by model (radar.json; how the snow is worked out: pipeline/app_radar.py): each
   ensemble's members as dots with their range under them, snow by day in boxes, one line a model for when it adds up, and every member's snow day by day. Averages, not middles, so that the
   days add up to the total. It shows the newest run all three ensembles have, so that none is
   newer than another. Both places share one scale. The three ensembles weigh alike, though the American has fewer members.
   The deterministic run (once HRES) has been the ensemble's control run too since ECMWF's May 2026 upgrade, so it is one of the 51, at 9 km. */
/* v2: the same charts as pieces, so that a storm's page can draw one for its own mornings. win: the first and last 6 h step counted in the totals;
   el: the box the charts are drawn in, for their width. */
async function farOut() {
  const r = await getJSON("data/radar.json");
  let el = null,
    win = [0, 60];
  const names = Object.keys(r.members),
    runs = Object.keys(r.runs[names[0]] || {}).filter((t) => names.every((n) => r.runs[n]?.[t]));
  if (!runs.length) throw Error("no run with all three ensembles");
  const COLOR = { European: "var(--ecmwf)", "European AI": "var(--ai)", American: "var(--gefs)" },
    PLACE = { CLN: "Alta/Snowbird", JHRV: "Jackson Hole" },
    STEP = 6 * 36e5,
    LAST = 60,
    /* what one number for "the models" is made of. Our tests on past winters cover these two; the AI ensemble is too new to have been in them, so it is shown beside, not averaged in. */
    MIX = ["European", "American"],
    DET = "European deterministic";
  const mean = (v) => v.reduce((a, b) => a + b, 0) / v.length;
  /* one member's snow in the window, in inches */
  const within = (m) => (m[win[1]] - m[win[0]]) / 10;
  /* the value a share q of all runs stay under: values is one list a model */
  const share = (values, q) => {
    const all = values.flatMap((v) => v.map((x) => [x, 1 / v.length / values.length])).sort((a, b) => a[0] - b[0]);
    let sum = 0;
    return all.find(([, w]) => (sum += w) >= q - 1e-9)[0];
  };
  const inches = (t, c, i, from = 0) => MIX.map((n) => r.runs[n][t][c].map((m) => (m[i] - (from == null ? 0 : m[from])) / 10));
  const range = (q, unit = '"') => `${Math.round(q[0])}–${Math.round(q[1])}${unit}`;
  /* the newest deterministic run, beside an ensemble run within 12 hours of it (older ones start too far back), counted from that run's start */
  const lone = (t, c) => {
    const off = r.single ? (Date.parse(t) - Date.parse(r.single.run)) / STEP : 9,
      sum = r.single?.sum[c];
    if (Math.abs(off) > 2 || !sum) return [];
    return Array.from({ length: LAST + 1 }, (_, i) => [i, sum[i + off] - (off > 0 ? sum[off] : 0)]).filter(([, v]) => !isNaN(v));
  };
  /* the average of one ensemble, or of the three, in inches after i steps */
  const avg = (n, t, c, i) => mean(r.runs[n][t][c].map((m) => m[i])) / 10,
    all = (t, c, i) => mean(MIX.map((n) => avg(n, t, c, i)));
  /* the ensembles' average water, in inches after i steps */
  const rain = (t, c, i) => mean(MIX.map((n) => r.water[n][t][c][i])) / 100;
  /* the two places side by side, as app.css puts them: a model's charts then start and end level in both */
  const abreast = () => innerWidth > 860;
  /* how wide one place's charts are, in pixels */
  const roomy = () => {
    const wide = abreast(),
      pad = getComputedStyle(el),
      room = el.clientWidth - parseFloat(pad.paddingLeft) - parseFloat(pad.paddingRight);
    return Math.max(280, (room - (wide ? 48 : 0)) / (wide ? 2 : 1));
  };
  /* The most members within half a tick of the scale (two bins), as [[bin, members]], and a second such group only where the members between the two are at
     most a third of the smaller one: then the model holds two different forecasts. */
  const clusters = (m, low, top, bin) => {
    const size = {},
      count = Math.round((top - low) / bin);
    for (const v of m) {
      const k = Math.min(Math.floor((v - low) / bin), count - 1);
      size[k] = (size[k] || 0) + 1;
    }
    const pairs = Array.from({ length: count - 1 }, (_, k) => [k, (size[k] || 0) + (size[k + 1] || 0)]),
      more = (x, y) => (y[1] > x[1] ? y : x),
      first = pairs.reduce(more),
      second = pairs
        .filter(([k, v]) => Math.abs(k - first[0]) > 2 && v >= Math.max(5, m.length / 10))
        .filter(([k, v]) => pairs.some(([j, w]) => j > Math.min(k, first[0]) && j < Math.max(k, first[0]) && w <= v / 3))
        .reduce((x, y) => (x ? more(x, y) : y), null);
    return [first, second].filter(Boolean).sort((x, y) => x[0] - y[0]);
  };
  /* What the dots show, in a sentence: each model's groups in a place. */
  const notice = (t, c, [low, top, step]) => {
    const bin = step / 4,
      G = names.map((n) => [n, clusters(r.runs[n][t][c].map(within), low, top, bin), r.members[n]]),
      at = ([k, v]) => `${v} members near ${g(low + k * bin)} to ${g(low + (k + 2) * bin)}"`,
      /* two groups, and hardly anyone near the average between them */
      two = G.filter(([n, x]) => {
        if (x.length < 2) return false;
        const v = r.runs[n][t][c].map(within),
          m = mean(v);
        return v.filter((y) => Math.abs(y - m) <= bin).length <= Math.min(x[0][1], x[1][1]) / 2;
      }),
      mids = names.map((n) => mean(r.runs[n][t][c].map(within))),
      far = Math.max(...mids) - Math.min(...mids),
      hi = names[mids.indexOf(Math.max(...mids))],
      lo = names[mids.indexOf(Math.min(...mids))];
    return `${far >= Math.max(5, 0.2 * mean(mids)) ? `The ${hi} is the snowiest and the ${lo} the driest, ${Math.round(far)}" apart on average.` : `The three averages are within ${Math.max(1, Math.round(far))}" of each other.`} ${
      two.length
        ? two.map(([n, x]) => `The ${n} holds two different forecasts, ${at(x[0])} and ${at(x[1])}, so its average falls where few of its members do.`).join(" ")
        : "None of the three splits into two separate forecasts, so the averages are fair to use."
    }`;
  };
  /* ours: our own number for the window, a line through all three (the story's "What it hangs on") */
  const bars = (t, c, low, top, step, ours = null) => {
    const p = (v) => Math.max(0, Math.min(100, (100 * (v - low)) / (top - low))),
      /* the deterministic run only where it covers the whole window */
      one = ((v) => (win[0] === 0 && win[1] === LAST ? v : v.some(([i]) => i === win[0]) && v.some(([i]) => i === win[1]) ? [[LAST, v.find(([i]) => i === win[1])[1] - v.find(([i]) => i === win[0])[1]]] : []))(lone(t, c)),
      total = Object.fromEntries(names.map((n) => [n, r.runs[n][t][c].map(within)])),
      /* Every member is a dot, stacked with the others in its step of a quarter of a tick, on a pale violin: the same members smoothed over that step. */
      bin = step / 4,
      steps = Array.from({ length: 141 }, (_, i) => low + ((top - low) * i) / 140),
      crowd = (m, v) => m.reduce((s, x) => s + Math.exp(-0.5 * ((v - x) / bin) ** 2), 0) / Math.sqrt(2 * Math.PI),
      stacks = (m) => {
        const at = {};
        for (const v of [...m].sort((x, y) => x - y)) (at[Math.min(Math.floor((v - low) / bin), Math.round((top - low) / bin) - 1)] ??= []).push(v);
        return Object.entries(at);
      },
      /* How crowded it is around each dot sets its shade, on one scale for all models. The most members within half a tick are bracketed and counted. */
      dots = (n) => {
        const m = total[n],
          all = stacks(m),
          level = abreast() ? Object.keys(PLACE).flatMap((x) => stacks(r.runs[n][t][x].map(within))) : all,
          rows = Math.max(3, ...level.map(([, v]) => v.length)) + 1,
          edge = steps.map((v) => [p(v).toFixed(1), Math.min(rows, crowd(m, v) + 0.8 * (1 - Math.exp(-5 * crowd(m, v)))) / 2]),
          size = Object.fromEntries(all.map(([k, v]) => [k, v.length])),
          near = (k, by) => by.reduce((x, d) => x + (size[+k + d] || 0), 0),
          groups = clusters(m, low, top, bin),
          /* a count reads away from the other cluster, or toward it where the plot ends; two that would meet go one above the other */
          long = (100 * 122) / (roomy() - 20),
          spots = groups.map(([k, v], i) => {
            const [x0, x1] = [low + k * bin, low + (k + 2) * bin],
              left = groups[1] && !i ? p(x1) < long : p(x0) + long <= 100;
            return { v, x0, x1, left, from: left ? p(x0) : p(x1) - long };
          }),
          meet = spots[1] && spots[0].from + long > spots[1].from,
          most = spots
            .map(
              ({ v, x0, x1, left }, i) =>
                `<p class="most${meet && !i ? " up" : ""}" style="${left ? `left:${p(x0)}%` : `right:${100 - p(x1)}%`}"><b>${v} of ${m.length}</b> at ${g(x0)}–${g(x1)}"</p><i class="span" style="left:${p(x0)}%;width:${p(x1) - p(x0)}%"></i>`,
            )
            .join(""),
          shade = (k) => Math.round(18 + 82 * Math.min(1, near(k, [-1, 0, 1]) / m.length / 0.45));
        return [
          rows,
          `<svg viewBox="0 0 100 ${rows}" preserveAspectRatio="none" aria-hidden="true"><path d="M${edge.map(([x, h]) => `${x} ${(rows / 2 - h).toFixed(2)}`).join("L")}L${edge
            .reverse()
            .map(([x, h]) => `${x} ${(rows / 2 + h).toFixed(2)}`)
            .join("L")}Z"/></svg>${most}`,
          all
            .flatMap(([k, v]) => v.map((_, i) => `<i class="dot" style="left:${p(low + (+k + 0.5) * bin).toFixed(1)}%;--k:${i - (v.length - 1) / 2};--q:${shade(k)}%"></i>`))
            .join(""),
        ];
      },
      ticks = Array.from({ length: Math.round((top - low) / step) + 1 }, (_, i) => low + i * step),
      /* the deterministic run is the European ensemble's control member: a third line in that ensemble's key, and a black mark on its range */
      single = () => {
        const [end, v] = one.at(-1),
          when = (ms, o) => `${wd(mtDay(ms))}${o ? ` ${mt(new Date(ms), o)}` : ` ${md(mtDay(ms))}`}`,
          /* the hours before it began, or after it stops, are missing */
          gap = Date.parse(r.single.run) > Date.parse(t) ? `, from ${when(Date.parse(r.single.run), { hour: "numeric" })}` : end < LAST ? `, through ${when(Date.parse(t) + end * STEP)}` : "";
        return [
          `<div><dt class="r">Deterministic</dt><dd>${Math.round(v)}"</dd></div>`,
          `<i class="r" style="left:${p(v)}%"></i>`,
          gap || r.single.run !== t ? `<small>Deterministic: ${zrun(r.single.run)}${gap}</small>` : "",
        ];
      };
    const us = ours == null ? "" : `<i class="us" style="left:${p(ours)}%"></i>`;
    return `<div class="ranges">${names
      .map((n) => {
        const [a, b, d, e] = [0.1, 0.25, 0.75, 0.9].map((q) => share([total[n]], q)),
          mid = mean(total[n]),
          [rows, violin, members] = dots(n),
          [line, mark, note] = n === "European" && one.length ? single() : ["", "", ""];
        const early = n === "European" && t === r.early ? "<small>Our own early read of ECMWF's files, until the usual copy is in</small>" : "";
        return `<div class="who"><h4><i style="background:${COLOR[n]}"></i>${n}</h4><small>${r.members[n]} members, ${zrun(t).replace(" ", "&nbsp;")}</small>${early}${note}</div><div class="mid"><b>${Math.round(mid)}"</b><small>average</small></div>
<dl class="facts"><div><dt class="b">Likely</dt><dd>${range([b, d])}</dd></div><div><dt class="w">Possible</dt><dd>${range([a, e])}</dd></div>${line}</dl>
<div class="plot" style="--rows:${rows}">${ticks.map((v) => `<i class="tick" style="left:${p(v)}%"></i>`).join("")}${violin}${members}${us}</div>
<div class="plot strip">${ticks.map((v) => `<i class="tick" style="left:${p(v)}%"></i>`).join("")}<i class="w" style="left:${p(a)}%;width:${p(e) - p(a)}%"></i><i class="b" style="left:${p(b)}%;width:${p(d) - p(b)}%"></i>${mark}<i class="m" style="left:${p(mid)}%"></i>${us}</div>
<div class="axis">${ticks.map((v) => `<em style="left:${p(v)}%">${v}"</em>`).join("")}</div>`;
      })
      .join("")}</div>`;
  };
  /* v2: the days of a run are morning reports, four 6 h steps to about 5 am, named by the report they land on, as everywhere else */
  const daysOf = (t) => {
    const at = Date.parse(t),
      first = [0, 1, 2, 3].find((i) => [5, 6].includes(mtHour(at + i * STEP))),
      out = [];
    for (let i = first; i + 4 <= LAST; i += 4) out.push([i, mtDay(at + (i + 4) * STEP)]);
    return out;
  };
  /* the report the snow up to this step is on */
  const report = (t, to) => mtDay(Date.parse(t) + to * STEP + 18 * 36e5);
  /* the same days with the run's first and last hours, as [first step, last step] */
  const cutsOf = (t) => {
    const cuts = daysOf(t).map(([i]) => i),
      ends = [0, ...cuts, cuts.at(-1) + 4, LAST];
    return ends.slice(1).map((to, k) => [ends[k], to]).filter(([a, b]) => b > a);
  };
  /* how dark a day's snow is drawn, in percent */
  const tint = (v) => Math.round(v > 8 ? Math.min(100, 34 + v * 4) : 8 + v * 5.5);
  /* The run's first and last hours get a box too, and the rounding is carried along, so that the boxes add up to the 15-day average. */
  const boxes = (t, c) => {
    return `<div class="boxes" style="--n:8">${cutsOf(t)
      .map(([from, to]) => {
        const d = report(t, to),
          snow = Math.round(all(t, c, to)) - Math.round(all(t, c, from)),
          [lo, hi] = [0.1, 0.9].map((q) => share(inches(t, c, to, from), q)),
          wet = snow > 0 || Math.round(hi) >= 1,
          /* inches of snow to one of water, and a word when it is off the middle */
          fell = all(t, c, to) - all(t, c, from),
          water = rain(t, c, to) - rain(t, c, from),
          slr = snow > 0 && fell >= 0.5 && water > 0 ? Math.round(fell / water) : 0;
        return `<div${wet ? ` class="wet${snow > 8 ? " deep" : ""}" style="--q:${tint(snow)}%"` : ""}>${wd(d)} ${num(d)}${to - from < 4 ? `<i class="part">${(to - from) * 6} h</i>` : ""}<b>${wet ? `${snow}"` : `0"`}</b>${wet ? `<small>${range([lo, hi])}</small>` : ""}${slr ? `<em>${snowIs(slr) === "medium" ? "" : `${snowIs(slr)} `}<span>${slr}:1</span></em>` : ""}</div>`;
      })
      .join("")}</div><p class="sub">${cutsOf(t).some(([a, b]) => b - a < 4) ? "The first and last boxes hold only the hours marked, where the run starts and stops. " : ""}The bottom line is the snow ratio, inches of snow to one of water: ${SNOW_KEY} Alta's usual is about 13:1.</p>`;
  };
  /* The three ensembles member by member on the same days: a row a member, snowiest first, under a row of averages, in steps of color (FELL).
     Under each, how many members have 3" or more that day. Bracketed and said on the spot: the days one ensemble's average is well apart from the other two. */
  const FELL = [1, 3, 6, 10, 15, 20]; // a color each in app.css, from s1 on; under an inch stays blank
  const grid = (t, c) => {
    const days = cutsOf(t),
      date = days.map(([, to]) => report(t, to)),
      fell = (m) => days.map(([from, to]) => (m[to] - m[from]) / 10), // whole tenths until here, so that 3.0" counts as 3"
      by = Object.fromEntries(names.map((n) => [n, [...r.runs[n][t][c]].sort((x, y) => y[LAST] - x[LAST]).map(fell)])),
      ave = Object.fromEntries(names.map((n) => [n, days.map((_, k) => +mean(by[n].map((m) => m[k])).toFixed(3))])),
      apart = days
        .map((_, k) => {
          const all = names.map((n) => ({ n, k, v: ave[n][k], rest: mean(names.filter((o) => o !== n).map((o) => ave[o][k])) }));
          return all.sort((x, y) => Math.abs(y.v - y.rest) - Math.abs(x.v - x.rest))[0];
        })
        .filter(({ v, rest }) => Math.abs(v - rest) >= Math.max(4, 0.4 * Math.max(v, rest)))
        .sort((x, y) => Math.abs(y.v - y.rest) - Math.abs(x.v - x.rest))
        .slice(0, 3)
        .sort((x, y) => x.k - y.k),
      we = (d) => ([0, 6].includes(day(d).getDay()) ? ' class="we"' : ""),
      months = Object.entries(date.reduce((o, d) => ({ ...o, [md(d).split(" ")[0]]: (o[md(d).split(" ")[0]] || 0) + 1 }), {})),
      dates = `<div class="d days">${date.map((d) => `<span${we(d)}>${wd(d)[0]}<s>${wd(d).slice(1)}</s><b>${num(d)}</b></span>`).join("")}</div>`,
      month = `<div class="d month">${months.map(([m, k]) => `<span style="grid-column:span ${k}">${m}</span>`).join("")}</div>`,
      step = (v) => `s${FELL.filter((x) => x <= v).length}`,
      cells = (m, i) => m.map((v, k) => (v >= FELL[0] ? `<rect class="${step(v)}" x="${k + 0.03}" y="${i}" width=".94" height=".86"/>` : "")).join(""),
      /* the averages, each colored by the number it shows */
      row = (n) => `<div class="d avg">${ave[n].map((v, k) => `<b class="${step(Math.round(v))}${apart.some((x) => x.n === n && x.k === k) ? " apart" : ""}">${Math.round(v) ? `${Math.round(v)}"` : ""}</b>`).join("")}</div>`,
      /* v2: only an outline sits in the column; what it says is a row each in a small table over the chart */
      say = apart.length
        ? `<h4>Where one model stands apart</h4><p class="small">Outlined in the rows below.</p><table class="tbl odd1"><thead><tr><th>Report</th><th>Model</th><th class="n">Its average</th><th class="n">The other two</th></tr></thead><tbody>${apart
            .map(({ n, k, v, rest }) => `<tr><td><b>${wd(date[k])}, ${md(date[k])}</b></td><td><span><i style="background:${COLOR[n]}"></i>${n}</span></td><td class="n"><b>${Math.round(v)}"</b> ${v > rest ? "snowier" : "drier"}</td><td class="n">${Math.round(rest)}"</td></tr>`)
            .join("")}</tbody></table>`
        : `<h4>Where one model stands apart</h4><p class="small">Nowhere. All three are close on every single day.</p>`;
    const html = `<div class="grid15" style="--k:${days.length}">${month}${dates}${names
      .map((n) => {
        return `<h4 class="m15"><i style="background:${COLOR[n]}"></i>${n}<small>${r.members[n]} members, ${zrun(t)}. The top row is their average</small></h4>
${row(n)}
<svg viewBox="0 0 ${days.length} ${by[n].length}" preserveAspectRatio="none" role="img" aria-label="Snow each day in each of the ${r.members[n]} members of the ${n} ensemble">${by[n].map(cells).join("")}</svg>
<div class="d n">${days
  .map((_, k) => by[n].filter((m) => m[k] >= 3).length)
  .map((v) => `<b${v ? "" : ' class="none"'}>${v}</b>`)
  .join("")}</div><p class="n15">Members with 3" or more, of ${r.members[n]}</p>`;
      })
      .join("")}${dates}${month}</div>`;
    return { html, say };
  };
  /* running totals: thick = [{n, c, m: [[step, inches]], dash}], each named at its right end */
  /* thin, v2: one model's members, drawn faint under its average. The scale fits what is drawn, whole ticks up to just past the highest line. */
  const scale = (most) => {
    const step = [1, 2, 5, 10, 20, 50].find((v) => most / v <= 6) || 100;
    return [Math.max(step * 2, step * Math.ceil((most * 1.02) / step)), step];
  };
  const lines = (t, c, [top, step], thick, thin = [], upto = LAST) => {
    const W = roomy(),
      L = 34,
      R = 114,
      H = thin.length ? 300 : 250,
      x = (i) => L + ((W - L - R) * i) / LAST,
      y = (v) => 10 + (H - 10) * (1 - v / top),
      path = (m) => m.map(([i, v], k) => `${k ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`).join(""),
      ends = thick.map((e) => ({ ...e, v: e.m.at(-1)[1] }));
    ends.sort((p, q) => q.v - p.v).forEach((e, i, a) => (e.y = i ? Math.max(y(e.v), a[i - 1].y + 27) : y(e.v)));
    const over = Math.max(0, ends.at(-1).y + 13 - H);
    return `<svg width="${W}" height="${H + 44}" role="img" aria-label="Running snow total for 15 days, one line a model">
${Array.from({ length: Math.floor(top / step) + 1 }, (_, k) => k * step)
  .map((v) => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}"</text>`)
  .join("")}
${upto < LAST ? `<line x1="${x(upto)}" x2="${x(upto)}" y1="0" y2="${H}" stroke="var(--ink)" stroke-dasharray="3 4"/>` : ""}
${thin.map((m) => `<path d="${path(m.map((v, i) => [i, v / 10]))}" fill="none" stroke="${thick[0].c}" stroke-width="1" opacity=".38"/>`).join("")}
${thick.map((e) => `<path d="${path(e.m)}" fill="none" stroke="var(--bg)" stroke-width="6" stroke-linejoin="round"/><path d="${path(e.m)}" fill="none" stroke="${e.c}" stroke-width="${e.dash ? 2 : 3}"${e.dash ? ' stroke-dasharray="5 4"' : ""} stroke-linejoin="round"/>`).join("")}
${ends.map((e) => `<g transform="translate(${W - R + 4} ${e.y - over})"><line x2="10" y1="0" y2="0" stroke="${e.c}" stroke-width="3"${e.dash ? ' stroke-dasharray="4 2"' : ""}/><text x="14" y="4" class="v">${e.short || e.n}</text><text x="14" y="16">${zrun(e.run)}</text></g>`).join("")}
${daysOf(t)
  .map(([i, d], k) => {
    const w = x(4) - x(0),
      named = w > 19 || k % 2 === 0, // every other day on a phone
      mid = x(i) + w / 2,
      bold = [0, 6].includes(day(d).getDay()) ? ' class="v"' : "";
    return `${named ? `<text x="${mid}" y="${H + 20}" text-anchor="middle"${bold}>${wd(d)[0]}</text><text x="${mid}" y="${H + 35}" text-anchor="middle"${bold}>${num(d)}</text>` : ""}
<rect x="${x(i)}" width="${w}" y="0" height="${H + 40}" fill="transparent" data-tip="${esc(
  `<b>Total by ${wd(d)} ${md(d)}'s report</b>${thick
    .flatMap((e) => e.m.filter(([j]) => j === i + 4).map(([, v]) => `${e.n}: ${Math.round(v)}"`))
    .join("<br>")}${thin.length ? `<br>Members: ${((v) => `${v[Math.floor(v.length * 0.1)]} to ${v[Math.ceil(v.length * 0.9) - 1]}" for 8 in 10`)(thin.map((m) => Math.round(m[i + 4] / 10)).sort((a, b) => a - b))}` : ""}`,
)}"/>`;
  })
  .join("")}</svg>`;
  };
  const line = (n, t, c) => Array.from({ length: LAST + 1 }, (_, i) => [i, avg(n, t, c, i)]);
  /* Where the members stand on one morning of the plume: how many are near each amount, as a curve, and under each tick the share that gets at least that.
     One model: its curve, the middle half dark. All: a curve each, and the share is the European's and American's, each counting the same. */
  const spread = (t, c, only, i, own = false) => {
    const places = own ? [c] : Object.keys(PLACE),
      all = places.flatMap((x) => (only ? [only] : names).flatMap((n) => r.runs[n][t][x].map((m) => m[i] / 10))).sort((a, b) => a - b),
      most = Math.max(4, all[Math.floor(all.length * 0.985)]),
      W = roomy(),
      step = [1, 2, 5, 10, 20, 25].find((v) => most / v <= (W < 330 ? 5 : 6)) || 50,
      top = step * Math.ceil((most * 1.02) / step),
      L = 40,
      R = 18,
      H = 128,
      x = (v) => L + ((W - L - R) * v) / top,
      at = Array.from({ length: 121 }, (_, k) => (top * k) / 120),
      of = (n, x = c) => r.runs[n][t][x].map((m) => m[i] / 10),
      /* a curve's height is the share of a model's runs near an amount: near is half a tick either way, and each run is spread a little so 31 or 51 of them draw a smooth line. Below 0 folds back up */
      near = step / 2,
      wide = 0.6 * near,
      below = (z) => 1 / (1 + Math.exp(-1.702 * z)), // the normal curve's running share, to a hundredth
      curve = (m) => at.map((v) => ((a, b) => (100 * m.reduce((s, y) => s + below((b - y) / wide) - below((a - y) / wide) + below((-a - y) / wide) - below((-b - y) / wide), 0)) / m.length)(Math.max(0, v - near), v + near)),
      set = (only ? [only] : names).map((n) => ({ n, m: of(n), d: curve(of(n)) })),
      high = Math.max(...places.flatMap((x) => (only ? [only] : names).flatMap((n) => curve(of(n, x))))), // the two places share this side as well, on one scale
      up1 = [5, 10, 20, 25].find((v) => high / v <= 4) || 50,
      ups = Array.from({ length: Math.floor(high / up1) + 1 }, (_, k) => k * up1),
      y = (d) => 24 + H * (1 - d / high),
      path = (d, a = 0, b = top) => at.map((v, k) => [v, d[k]]).filter(([v]) => v >= a && v <= b).map(([v, q], k) => `${k ? "L" : "M"}${x(v).toFixed(1)} ${y(q).toFixed(1)}`).join(""),
      ticks = Array.from({ length: Math.round(top / step) + 1 }, (_, k) => k * step),
      pool = only ? [of(only)] : MIX.map((n) => of(n)),
      reach1 = (v) => Math.round(100 * mean(pool.map((m) => m.filter((y) => Math.round(y) >= v).length / m.length))),
      [lo, q1, q3, hi] = [0.1, 0.25, 0.75, 0.9].map((q) => share(pool, q)),
      base = y(0);
    const inner = only
      ? `<path d="${path(set[0].d)}L${x(top)} ${base}L${x(0)} ${base}Z" fill="${COLOR[only]}" opacity=".22"/><path d="M${x(q1)} ${base}${path(set[0].d, q1, q3).replace("M", "L")}L${x(q3)} ${base}Z" fill="${COLOR[only]}" opacity=".5"/><path d="${path(set[0].d)}" fill="none" stroke="${COLOR[only]}" stroke-width="2.5"/>${set[0].m.map((v) => `<line x1="${x(Math.min(v, top))}" x2="${x(Math.min(v, top))}" y1="${base}" y2="${base + 7}" stroke="var(--ink)" opacity=".55"/>`).join("")}`
      : set.map((s) => `<path d="${path(s.d)}" fill="none" stroke="${COLOR[s.n]}" stroke-width="3" stroke-linejoin="round"/>`).join("") +
        set
          .map((s) => ({ s, k: s.d.indexOf(Math.max(...s.d)) }))
          .sort((p, q) => p.k - q.k)
          .map(({ s, k }, j, a) => ({ s, k, px: Math.max(L + 8 + 4 * s.n.length, Math.min(W - 50, x(at[k]))), j }))
          .reduce((o, e) => {
            /* each name over its curve's peak, or the nearest height where it runs into no other name */
            const at = y(e.s.d[e.k]) - 8,
              clear = (v) => v >= 12 && !o.some((p) => Math.abs(p.px - e.px) < 4 * (p.s.n.length + e.s.n.length) + 8 && Math.abs(p.at - v) < 16);
            return [...o, { ...e, at: [0, -15, -30, 26, 42, 58].map((v) => Math.max(12, at) + v).find(clear) ?? at }];
          }, [])
          .map((e) => `<text x="${e.px}" y="${e.at}" text-anchor="middle" class="v halo" style="fill:color-mix(in oklab, ${COLOR[e.s.n]} 72%, var(--ink))">${e.s.n}</text>`)
          .join("");
    return `<p class="lands"><span><b>${Math.round(q1)} to ${Math.round(q3)}"</b> half of the members</span><span><b>${Math.round(lo)} to ${Math.round(hi)}"</b> 8 in 10 of them</span></p>
<svg class="spread" width="${W}" height="${H + 78}" role="img" aria-label="How many members are near each amount: half between ${Math.round(q1)} and ${Math.round(q3)} inches">
${ups.map((v) => ((yy) => `<line x1="${L}" x2="${x(top)}" y1="${yy}" y2="${yy}" stroke="var(--line)"/><text x="${L - 6}" y="${yy + 4}" text-anchor="end">${v}%</text>`)(y(v))).join("")}<line x1="${x(0)}" x2="${x(top)}" y1="${base}" y2="${base}" stroke="var(--dim)"/>${inner}
${ticks.map((v) => `<text x="${x(v)}" y="${base + 22}" text-anchor="${v ? (v === top ? "end" : "middle") : "start"}" class="v">${v}"</text>${v ? `<text x="${x(v)}" y="${base + 40}" text-anchor="${v === top ? "end" : "middle"}">${reach1(v)}%</text>` : ""}`).join("")}</svg><p class="small">Up the side: the share of a model's runs within ${g(near)}" of an amount, smoothed a little. Under each amount: the share of ${only ? `the ${only}'s members` : "European and American members"} that get at least that much.</p>`;
  };
  /* the shared scale of a row of charts: [lowest tick, highest, step]. Every member fits, the wildest too; the curves start at the lowest one, not at 0. */
  const reach = (t) => {
      const ends = Object.keys(PLACE).flatMap((c) => [...names.flatMap((n) => r.runs[n][t][c].map(within)), ...(win[1] === LAST && !win[0] ? lone(t, c).slice(-1).map(([, v]) => v) : [])]),
        far = Math.max(...ends),
        step = [1, 2, 5, 10, 20, 50].find((v) => far / v <= 8) || 100,
        top = Math.max(step * 2, step * Math.ceil(far / step));
      return [Math.max(0, Math.min(step * Math.floor(Math.min(...ends) / step), top - 2 * step)), top, step]; // a member a hair under 0 is rounding, not a colder axis
    },
    /* each ensemble's average for the window's own mornings, or for the 15 days, in this run and the two before it */
    trends = (t, c) => {
      const back = runs.slice(runs.indexOf(t), runs.indexOf(t) + 3).reverse();
      if (back.length < 2) return `<p class="cap">Trend</p><p class="small" style="margin:0">${runs.length > 1 ? "This is the oldest run kept." : "Starts with the next run."}</p>`;
      const whole = !win[0] && win[1] === LAST,
        until = whole ? Date.parse(back[0]) + LAST * STEP : Date.parse(t) + win[1] * STEP,
        from = Date.parse(t) + win[0] * STEP,
        at = (b, ms) => Math.min(LAST, (ms - Date.parse(b)) / STEP),
        total = (n, b) => Math.round(avg(n, b, c, at(b, until)) - avg(n, b, c, at(b, from)));
      return `<p class="cap">Trend: the same days in the last ${back.length} runs${whole ? `, through ${wd(mtDay(until))} ${md(mtDay(until))}` : ""}</p>
<table class="tbl trends"><thead><tr><th></th>${back.map((b) => `<th class="n">${zrun(b)}</th>`).join("")}<th class="n">Change</th></tr></thead><tbody>${names
        .map((n) => {
          const v = back.map((b) => total(n, b)),
            by = v.at(-1) - v[0],
            least = Math.max(2, 0.1 * Math.max(...v)), // under a tenth is no trend
            still = Math.max(...v) - Math.min(...v) < least ? "Steady" : Math.abs(by) < least ? "Up and down" : "";
          return `<tr><td><i style="background:${COLOR[n]}"></i>${n}</td>${v.map((x) => `<td class="n">${x}"</td>`).join("")}<td class="n"><b>${still || `${by > 0 ? "↑ Up" : "↓ Down"} ${Math.abs(by)}"`}</b></td></tr>`;
        })
        .join("")}</tbody></table>`;
    },
    end = (t, c, q) => Math.round(share(MIX.map((n) => r.runs[n][t][c].map(within)), q));
  return {
    r, runs, names, MIX, PLACE, daysOf, COLOR, FELL, LAST, bars, boxes, grid, trends, reach, end, lone, all, abreast,
    /* only: one model, with its members; without it, the average of each. Both places share the scale. */
    spread,
    adding: (t, c, only = "", upto = LAST, own = false) => {
      const places = own ? [c] : Object.keys(PLACE),
        beside = (x) => (!only || only === "European" ? lone(t, x) : []),
        most = Math.max(...places.flatMap((x) => [...(only ? r.runs[only][t][x].map((m) => m[LAST] / 10) : names.map((n) => avg(n, t, x, LAST))), ...beside(x).map(([, v]) => v)]));
      return lines(
        t,
        c,
        scale(most),
        [
          ...names.filter((n) => !only || n === only).map((n) => ({ n: only ? `${n} average` : n, short: only ? "Average" : n, run: t, c: COLOR[n], m: line(n, t, c) })),
          ...(beside(c).length ? [{ n: DET, short: "Deterministic", run: r.single.run, c: "var(--ink)", m: beside(c), dash: true }] : []),
        ],
        only ? r.runs[only][t][c] : [],
        upto,
      );
    },
    notice,
    /* this run against the newest (or, for the newest, against the one before): the same mornings, European and American averaged, as
       {than, last, was, is, days: [[morning, inches here less inches there]]} */
    against(t, c) {
      const than = t === runs[0] ? runs[1] : runs[0];
      if (!than) return null;
      const mine = Object.fromEntries(daysOf(t).map(([i, d]) => [d, all(t, c, i + 4) - all(t, c, i)])),
        its = Object.fromEntries(daysOf(than).map(([i, d]) => [d, all(than, c, i + 4) - all(than, c, i)])),
        both = Object.keys(mine).filter((d) => d in its),
        sum = (o) => both.reduce((x, d) => x + o[d], 0);
      return { than, first: both[0], last: both.at(-1), here: sum(mine), there: sum(its), days: both.map((d) => [d, mine[d], its[d]]).sort((x, y) => Math.abs(y[1] - y[2]) - Math.abs(x[1] - x[2])) };
    },
    /* count only these morning reports, 5 am to 5 am; false when this run doesn't reach them. No mornings: all 15 days. */
    over(t, first, last) {
      if (!first) return (win = [0, LAST]) && true;
      const step = (d) => Math.round((Date.parse(`${d}T12:00Z`) - Date.parse(t)) / STEP),
        [a, b] = [Math.max(0, step(plus(first, -1))), step(last)];
      if (b > LAST || b <= a) return false;
      win = [a, b];
      return true;
    },
    /* C 400 m above the stake over these mornings, averaged by water over the two ensembles, or null: only where radar.json has a temperature (app_radar.py, WARM_AT). */
    heat(t, c, first, last) {
      const step = (d) => Math.round((Date.parse(`${d}T12:00Z`) - Date.parse(t)) / STEP),
        [a, b] = [Math.max(0, step(plus(first, -1))), step(last)];
      let wet = 0,
        sum = 0;
      if (b > LAST || b <= a) return null;
      for (const n of MIX) {
        const at = r.warm?.[n]?.[t]?.[c],
          water = r.water[n][t][c];
        if (!at) return null;
        for (let i = a; i < b; i++) {
          wet += water[i + 1] - water[i];
          sum += (water[i + 1] - water[i]) * at[i];
        }
      }
      return wet ? sum / wet : null;
    },
    inside: (x) => (el = x),
    /* one model's average for the window, in inches */
    mid: (n, t, c) => mean(r.runs[n][t][c].map(within)),
    /* the three models' average water for the window, in inches */
    wet: (t, c) => rain(t, c, win[1]) - rain(t, c, win[0]),
  };
}
const HOWTO = `<div class="howto"><div><h3>How to read the dots</h3><p>Each model is run many times, from slightly different starts. Every one of those runs is a member, and every member is a dot.</p><p><b>Bold dots, piled up:</b> many members agree on that amount. The bracket counts the biggest cluster, and a second one marks a separate group. <b>Faint dots, spread out:</b> they don't agree. <b>Clusters in line:</b> the models agree with each other.</p></div>
<svg viewBox="0 0 440 206" role="img" aria-label="A sample: each dot is a member, bolder where more of them land. On the bar below, the pink mark is the average, the solid part holds half of the members, the whole bar eight in ten"><text class="v" x="160" y="13" text-anchor="middle">Biggest cluster</text><path d="M141 26v-6h38v6"/><path class="shape" d="M60 75L70 73L80 65L90 62L100 59L110 55L120 51L130 48L140 44L150 41L160 40L170 40L180 43L190 46L200 50L210 54L220 57L230 59L240 60L250 60L260 59L270 58L280 58L290 60L300 62L310 64L320 65L330 66L340 67L350 74L360 75L360 77L350 78L340 85L330 86L320 87L310 88L300 90L290 92L280 94L270 94L260 93L250 92L240 92L230 93L220 95L210 98L200 102L190 106L180 109L170 112L160 112L150 111L140 108L130 104L120 101L110 97L100 93L90 90L80 87L70 79L60 77Z"/><circle class="dot" cx="90" cy="76" r="6.5" style="--q:38%"/><circle class="dot" cx="110" cy="68.5" r="6.5" style="--q:58%"/><circle class="dot" cx="110" cy="83.5" r="6.5" style="--q:58%"/><circle class="dot" cx="130" cy="61" r="6.5" style="--q:79%"/><circle class="dot" cx="130" cy="76" r="6.5" style="--q:79%"/><circle class="dot" cx="130" cy="91" r="6.5" style="--q:79%"/><circle class="dot" cx="150" cy="53.5" r="6.5" style="--q:99%"/><circle class="dot" cx="150" cy="68.5" r="6.5" style="--q:99%"/><circle class="dot" cx="150" cy="83.5" r="6.5" style="--q:99%"/><circle class="dot" cx="150" cy="98.5" r="6.5" style="--q:99%"/><circle class="dot" cx="170" cy="46" r="6.5" style="--q:99%"/><circle class="dot" cx="170" cy="61" r="6.5" style="--q:99%"/><circle class="dot" cx="170" cy="76" r="6.5" style="--q:99%"/><circle class="dot" cx="170" cy="91" r="6.5" style="--q:99%"/><circle class="dot" cx="170" cy="106" r="6.5" style="--q:99%"/><circle class="dot" cx="190" cy="61" r="6.5" style="--q:85%"/><circle class="dot" cx="190" cy="76" r="6.5" style="--q:85%"/><circle class="dot" cx="190" cy="91" r="6.5" style="--q:85%"/><circle class="dot" cx="210" cy="68.5" r="6.5" style="--q:58%"/><circle class="dot" cx="210" cy="83.5" r="6.5" style="--q:58%"/><circle class="dot" cx="230" cy="76" r="6.5" style="--q:45%"/><circle class="dot" cx="250" cy="76" r="6.5" style="--q:45%"/><circle class="dot" cx="270" cy="68.5" r="6.5" style="--q:52%"/><circle class="dot" cx="270" cy="83.5" r="6.5" style="--q:52%"/><circle class="dot" cx="290" cy="68.5" r="6.5" style="--q:45%"/><circle class="dot" cx="290" cy="83.5" r="6.5" style="--q:45%"/><circle class="dot" cx="330" cy="76" r="6.5" style="--q:25%"/>
<rect class="w" x="100" y="133" width="200" height="8" rx="3"/><rect class="b" x="140" y="130" width="100" height="14" rx="3"/><rect x="184" y="125" width="8" height="24" fill="var(--panel)"/><rect x="186" y="126" width="4" height="22" rx="2" fill="var(--hot)"/><text class="v" x="308" y="142">Average, in pink</text>
<path d="M140 152v6H240v-6"/><text x="190" y="172" text-anchor="middle"><tspan class="v">Likely:</tspan> half of them</text><path d="M100 150v30H300v-30"/><text x="200" y="197" text-anchor="middle"><tspan class="v">Possible:</tspan> 8 in 10 of them</text></svg></div>`;
/* The two European ensembles over the West, day by day (compare.json). Solid is the regular one and dashed the AI, as on the map. */
async function versus() {
  const el = $("#versus");
  if (!el) return;
  let c;
  try {
    c = await getJSON("data/compare.json");
  } catch (e) {
    $("#versusRun").textContent = "This chart didn't load.";
    return;
  }
  /* the times are UTC: 00z is 5 pm the day before here */
  const utc = (d) => (/Z$/.test(d.t) ? d.t : `${d.t}Z`),
    dayOf = (d) => (/^\d{4}-/.test(d.day || "") ? d.day : mtDay(utc(d)));
  const W = el.clientWidth,
    n = c.days.length,
    L = 44,
    w = (W - L) / n,
    each = (px) => (w < px ? 2 : 1), // on a phone every other day has its words; a tap gives the rest
    all = c.days.flatMap((d) => d.west),
    top = Math.ceil(Math.max(50, ...all) / 50) * 50,
    low = Math.floor(Math.min(-50, ...all) / 50) * 50,
    y = (v) => 14 + ((top - v) / (top - low)) * 196,
    x = (i) => L + w * (i + 0.5),
    path = (k) => c.days.map((d, i) => `${i ? "L" : "M"}${x(i).toFixed(1)} ${y(d.west[k]).toFixed(1)}`).join(""),
    lines = [];
  for (let v = low; v <= top; v += 50) lines.push(v);
  const m = (v) => (v === 0 ? "normal" : `${Math.abs(v)} m ${v < 0 ? "below" : "above"} normal`);
  el.innerHTML = `${lines.map((v) => `<line x1="${L}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--${v ? "line" : "dim"})"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v)}${v ? " m" : ""}</text>`).join("")}
  ${c.days.map((d, i) => (d.clear ? `<rect x="${x(i) - 5}" width="10" y="${y(Math.max(...d.west))}" height="${Math.max(1, Math.abs(y(d.west[0]) - y(d.west[1])))}" fill="var(--soft)"/>` : "")).join("")}
  <path d="${path(0)}" fill="none" stroke="var(--indigo)" stroke-width="3" stroke-linejoin="round"/><path d="${path(1)}" fill="none" stroke="var(--hot)" stroke-width="3" stroke-dasharray="7 5" stroke-linejoin="round"/>
  ${c.days
    .map(
      (d, i) =>
        `<text x="${x(i)}" y="232" text-anchor="middle">${i % each(18) ? "" : w < 46 ? num(dayOf(d)) : md(dayOf(d))}</text><text class="v" x="${x(i)}" y="256" text-anchor="middle">${i % each(27) ? "" : d.match}</text><rect x="${x(i) - w / 2}" y="8" width="${w}" height="252" fill="transparent" data-tip="${esc(
          `<b>${wd(dayOf(d))} ${md(dayOf(d))}, ${mt(utc(d), { hour: "numeric" })}</b>Regular: ${m(d.west[0])}<br>AI: ${m(d.west[1])}<br>${d.clear ? "A real gap between the two averages" : "Too close to call apart"}<br>Pattern match ${d.match}${Object.entries(
            d.wet || {},
          )
            .map(
              ([s, [p, q]], j) => `${j ? "" : '<br>Members with 0.2" of water by then, in 24 h (regular, AI)'}<br>${D.sites[s].name} ${p}%, ${q}%`,
            )
            .join("")}`,
        )}"/>`,
    )
    .join("")}
  <text x="${L - 6}" y="256" text-anchor="end">Match</text>
  <g transform="translate(${W < 330 ? 0 : L} 286)"><line x1="0" x2="28" y1="-4" y2="-4" stroke="var(--indigo)" stroke-width="3"/><text x="36" y="0">Regular ensemble</text><line x1="166" x2="194" y1="-4" y2="-4" stroke="var(--hot)" stroke-width="3" stroke-dasharray="7 5"/><text x="202" y="0">AI ensemble</text></g>`;
  $("#versusRun").textContent =
    `Averages of 51 members each, ${zrun(c.run)} run. A shaded bar marks a real gap, larger than the spread of the members explains.${D.overview.aiRun && D.overview.aiRun !== c.run ? " The notes were written from an earlier run." : ""}`;
}
const says = (list) =>
  list.length
    ? list
        .map(
          (x) =>
            `<div class="says"><h4>${esc(x.who)}<span>${x.exact ? "" : "read "}${mt(x.posted, { weekday: "short", hour: "numeric", minute: "2-digit" })}</span></h4>${x.says.filter((s) => !/^[^:]+: 0" or more/.test(s)).map((s) => `<p>${esc(s.replace(/ \(logged under the [^)]*\)/, ""))}</p>`).join("")}<p><a href="${esc(x.url)}">Open the original</a></p></div>`,
        )
        .join("")
    : `<p class="sub">Nothing logged in the last 48 hours.</p>`;

/* How far our number moved since the look before, in words and arrows. Slightly: an inch or less, or under 15%. Sharply: 2" or
   more and at least a third. The arrows say it again: slanted, upright, double. */
function trend(k) {
  const c = k.change;
  if (!c) return `<span class="trend">First call</span>`;
  const by = Math.abs(c.by),
    share = by / Math.max(2, k.ml - c.by),
    since = c.since || (k.issued === D.issued ? "yesterday" : `${wd(plus(k.issued, -1))}`),
    how = by === 0 ? 0 : by >= 2 && share >= 1 / 3 ? 3 : by <= 1 || share < 0.15 ? 1 : 2,
    one = `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" style="transform:rotate(${c.by > 0 ? (how === 1 ? 45 : 0) : how === 1 ? 135 : 180}deg)"><path d="M8 14V3M3 8l5-5 5 5"/></svg>`,
    sign =
      how === 0
        ? `<svg viewBox="0 0 16 16" width="16" height="16" aria-hidden="true"><path d="M3 6h10M3 10.5h10"/></svg>`
        : how === 3
          ? one + one
          : one,
    word = ["No change", "slightly", "", "sharply"][how],
    text = how === 0 ? word : `${c.by > 0 ? "Up" : "Down"} ${word ? word + ", " : ""}${g(by)}"`,
    past = k.trend.map((t) => `${wd(t.day)}${t.at ? ` ${t.at}` : t.pm ? " pm" : t.mid ? " morning" : ""} ${g(t.ml)}"`).join(", ");
  return `<span class="trend s${how}" tabindex="0" data-tip="${esc(`<b>Our calls so far</b>${past}`)}">${sign}<span>${text}<small>since ${since}</small></span></span>`;
}
/* A round top for a group's scale, so its biggest range nearly fills the line. */
const topOf = (x) => [4, 6, 8, 10, 12, 16, 20, 24, 30, 36, 48, 60, 80].find((v) => v >= x) || Math.ceil(x / 20) * 20,
  stepOf = (m) => (m <= 6 ? 1 : m <= 12 ? 2 : m <= 24 ? 4 : m <= 36 ? 6 : 12);
/* The 12 h "day" of the boxes in clock time: 5 AM to 5 PM, an hour later in summer time. */
const dayHours = (d) => [12, 24].map((h) => mt(new Date(Date.parse(`${d}T00:00Z`) + h * 36e5), { hour: "numeric" })).join(" to ");
/* When our total falls: one box per day and night (whole days for a long or distant storm), darker for more, from day_split.py. all: every number on the page,
   so storms that share days line up under each other. Days dry at every resort are cut from both ends. */
function whenItFalls(k, all) {
  /* Once mornings are reported, only what is left of our total is boxed (k.left, day_split.left()). */
  const shown = (y) => (y.left ? y.left.split : y.split),
    l = k.left,
    mine = shown(k);
  if (!k.ml) return "";
  if (l && l.gap) return `<p class="cap when">A morning's report is missing, so how much of the ${g(k.ml)}" is left isn't known</p>`;
  if (l && l.over) return `<p class="cap when">Every morning of this storm is reported: ${g(l.got)}" against our ${g(k.ml)}"</p>`;
  if (l && !l.in) return `<p class="cap when">The ${g(l.got)}" reported ${l.got >= k.ml ? "has reached" : "is about all of"} our ${g(k.ml)}"</p>`;
  const so = l ? `${g(l.got)}" of our ${g(k.ml)}" is reported. ` : "";
  if (!mine) return l ? `<p class="cap when">${so}${l.dry ? "Our day-by-day split puts none of the rest on mornings not yet reported" : `The other ${g(l.in)}" is not in a report yet`}</p>` : "";
  const ahead = mine.reduce((t, x) => t + x.in, 0),
    head = !l || (!l.got && ahead >= l.in) ? `When that ${g(k.ml)}" falls` : ahead < l.in ? `${so}Our day-by-day split has only ${g(ahead)}" on mornings not yet reported` : `${so}The other ${g(l.in)}", not in a report yet`;
  const near = all.filter((y) => {
      const s = shown(y);
      return s && s[0].steps === mine[0].steps && s[0].at <= mine.at(-1).at && s.at(-1).at >= mine[0].at;
    }),
    wet = near.flatMap((y) => shown(y).filter((x) => x.in).map((x) => x.at)).sort(),
    cols = [...new Map(near.flatMap(shown).map((x) => [x.at, x.label]))]
      .filter(([at]) => at >= wet[0] && at <= wet.at(-1))
      .sort((p, q) => (p[0] < q[0] ? -1 : 1));
  if (cols.length > 8 && all.length > 1) return whenItFalls(k, [k]); // too many to read: this storm's own days only
  return `<p class="cap when">${head}</p><div class="boxes" style="--n:${cols.length}">${cols
    .map(([at, label]) => {
      const x = mine.find((y) => y.at === at);
      return x ? `<div${x.in ? ` class="wet" style="--q:${Math.min(100, Math.round(18 + x.in * 23))}%"` : ""}><b>${g(x.in)}"</b>${label}</div>` : '<div class="out"></div>';
    })
    .join("")}</div>`;
}
/* One resort's line in a storm group. max: the group's shared scale. all: every number on the page. */
/* v2: lite, the number and its range only, for the front page. */
/* A storm under way, beside what is still to come: what the reports hold, and where that leaves the number we gave before it began. */
function soFar(k, got, sum) {
  const b = k.before,
    out = Array.from({ length: (day(k.first) - day(b.first)) / 864e5 }, (_, i) => plus(b.first, i)).filter((d) => !got.some((x) => x.d === d)),
    gone = out.filter((d) => d < asOf()),
    late = out.length > gone.length ? fullDay(asOf()) : "", // today's, not in yet
    near = Math.round(sum + k.ml),
    grew = k.last > b.last ? ` for ${days2(b.first, b.last)}` : "",
    called = `We called ${g(b.ml)}"${grew} before it started.`,
    why = [gone.length && `${gone.map((d) => `${fullDay(d)}'s`).join(" and ")} report${gone.length > 1 ? "s are" : " is"} missing`, late && `${late}'s ${gone.length ? "" : "report "}isn't in yet`].filter(Boolean);
  if (why.length) return `${sum ? `${g(sum)}" reported so far, but ` : "No snow is reported so far: "}${why.join(" and ")}${gone.length || sum ? ", so the storm's total isn't known" : ""}. ${called}`;
  if (!sum) return `No snow is reported so far. ${called}`;
  return `${g(sum)}" reported so far. That would put the storm near ${near}"${k.last < b.last ? " by then" : ""}, ${Math.abs(near - b.ml) < 1 ? "about what" : `against the ${g(b.ml)}"`} we called${grew} before it started.`;
}
function row(c, k, max, all, lite) {
  const s = D.sites[c],
    p = (v) => Math.max(0, Math.min(100, (100 * v) / max)),
    n = (day(k.last) - day(k.first)) / 864e5 + 1,
    span = n <= 3 ? 3 : n <= 5 ? 5 : 7,
    mark = s.rarity[`${span}-day`],
    b = k.before,
    title = b ? "Still to come" : k.part ? "The last part of a storm" : "Storm total",
    got = s.fell.days.filter((x) => x.in != null && (b ? x.d >= b.first && x.d < k.first : x.d >= k.first && x.d <= k.last)),
    move = b ? '<span class="more">more</span>' : k.part ? "" : trend(k),
    sum = got.reduce((t, x) => t + x.in, 0),
    ticks = Array.from({ length: Math.floor(max / stepOf(max)) + 1 }, (_, i) => i * stepOf(max)),
    notes = [];
  for (const x of k.added || [])
    notes.push(
      `${x.first === x.last ? md(x.first) : `${md(x.first)}–${num(x.last)}`}, the added part: most likely ${g(x.ml)}", ${g(x.lo)}–${g(x.hi)}"`,
    );
  if (k.part) notes.push(`We called ${g(k.part.ml)}" for ${days2(k.part.first, k.part.last)} before the storm started`);
  if (k.alone) notes.push(`${wd(k.alone.day)}'s report alone: most likely ${g(k.alone.ml)}", ${g(k.alone.lo)}–${g(k.alone.hi)}"`);
  if (s.fell.also && k === all[0]) {
    const own = s.fell.also.days.filter((x) => x.in != null && x.d >= k.first && x.d <= k.last);
    notes.push(
      `One forecast for both. ${own.length ? `Snowbird has reported ${g(own.reduce((t, x) => t + x.in, 0))}" so far. ` : ""}The two usually end within an inch or so of each other; about one 6" morning in five they differ by 3" or more, either way`,
    );
  }
  if (mark && (k.band || [0, k.hi])[1] + (b ? sum : 0) >= mark.notable) notes.push(`${g(mark.notable)}" or more would be a notable ${span}-day storm here`);
  const falls = D.timing
    .filter((t) => t.site === c && t.day >= k.first && t.day <= k.last)
    .map((t) => {
      const part = ["before first chair", "lifts running", "after close"].map((n, i) => `<div><b>${g(t.inches[i])}"</b>${n}</div>`);
      const all = k.first === k.last ? k.ml : k.alone?.day === t.day ? k.alone.ml : null,
        since =
          t.report == null
            ? ""
            : t.report === 0
              ? ` None of it falls between 4 pm ${wd(plus(t.day, -1))}, when the lifts close, and the ${wd(t.day)} morning report.`
              : ` ${all != null && t.report >= all ? "Nearly all" : `About ${g(t.report)}"`} of ${all == null ? "it" : `the ${g(all)}" on ${wd(t.day)}'s report`} falls after the lifts close at 4 pm ${wd(plus(t.day, -1))}.`;
      return `<div class="wide"><p class="small">Hour by hour, ${wd(t.day)} ${md(t.day)} (rough, about 9 am to 4 pm for the lifts).${since}</p><div class="odds falls">${part.join("")}</div></div>`;
    })
    .join("");
  if (lite)
    return `<article class="sr lite"><div class="who"><h3><a href="#${MTN[c].slug}">${esc(both(s)).replace(" and ", "/<wbr>")}</a></h3></div><div class="num"><b>${g(k.ml)}"</b>${move}</div>
  <div class="plot" role="img" aria-label="${esc(s.name)}: most likely ${g(k.ml)} inches, likely ${k.band ? `${g(k.band[0])} to ${g(k.band[1])}` : "not given"}, possible ${g(k.lo)} to ${g(k.hi)}">${ticks.map((t) => `<i class="tick" style="left:${p(t)}%"></i>`).join("")}<i class="w" style="left:${p(k.lo)}%;width:${p(k.hi) - p(k.lo)}%"></i>${k.band ? `<i class="b" style="left:${p(k.band[0])}%;width:${p(k.band[1]) - p(k.band[0])}%"></i>` : ""}<i class="m" style="left:${p(k.ml)}%"></i></div>
  <p class="said">${k.band ? `<b>Likely ${g(k.band[0])}–${g(k.band[1])}"</b><span>, possible ${g(k.lo)}–${g(k.hi)}"</span>` : `Possible ${g(k.lo)}–${g(k.hi)}"`}${got.length ? `. ${g(sum)}" so far` : ""}</p></article>`;
  return `<article class="sr"><div class="who"><h3>${esc(both(s))}</h3><small>${c === "SMASS" ? "Snowmass's stake" : esc(s.fell.stake)}, ${s.fell.about ? "about " : ""}${s.fell.ft.toLocaleString("en-US")}&nbsp;ft</small></div>
  <div class="num"><b>${g(k.ml)}"</b>${move}</div>
  <p class="cap total">${b ? `Still to come, through ${fullDay(k.last)} morning's report<small>${soFar(k, got, sum)}</small>` : `${title}, ${esc(k.head)}`}</p>
  <div class="plot" role="img" aria-label="${title}, range ${g(k.lo)} to ${g(k.hi)} inches, most likely ${g(k.ml)}, on a scale of 0 to ${max}">${ticks.map((t) => `<i class="tick" style="left:${p(t)}%"></i><em style="left:${p(t)}%">${t}"</em>`).join("")}<i class="w" style="left:${p(k.lo)}%;width:${p(k.hi) - p(k.lo)}%"></i>${k.band ? `<i class="b" style="left:${p(k.band[0])}%;width:${p(k.band[1]) - p(k.band[0])}%"></i>` : ""}<i class="m" style="left:${p(k.ml)}%"></i>${got.length && !b ? `<i class="got" style="width:${p(sum)}%"></i>` : ""}</div>
  <dl class="facts"><div><dt>Likely</dt><dd>${k.band ? `${g(k.band[0])}–${g(k.band[1])}"` : "–"}</dd></div><div><dt>Possible</dt><dd>${g(k.lo)}–${g(k.hi)}"</dd></div>${got.length && !b ? `<div class="so"><dt>So far</dt><dd>${g(sum)}" <small>${got.length} of ${n} reports</small></dd></div>` : ""}</dl>
  <div class="odds">${k.odds.map(([t, q]) => `<div style="--p:${q * 100}%"><b>${t}"+</b>${Math.round(q * 100)}%</div>`).join("")}</div>
  ${whenItFalls(k, all)}
  ${falls}${notes.length ? `<p class="wide small">${esc(notes.join(". "))}.</p>` : ""}</article>`;
}
const regionOf = (c) => Object.keys(D.regions).find((r) => D.regions[r].sites.includes(c));

/* Short range, the next morning's report only: HRRR beside the average of Utah's RRFS ensemble, its lowest to highest member in small type, and in Colorado the CAIC WRF, the avalanche center's 2 km model. A model with nothing in has no column. */
function shortRange(sites) {
  const at = sites.filter((c) => c !== "GTFM"),
    x = (c) => D.sites[c].short || {},
    say = (v) => (v == null ? "n/a" : v < 0.2 ? "None" : `<b>${amount(v)}</b>`),
    span = (r) => {
      const [lo, hi] = (r || []).map(Math.round);
      return hi > lo ? `<small>${lo}–${hi}"</small>` : "";
    },
    names = (list) => list.map((c) => esc(D.sites[c].name)).join(", "),
    end = new Date(`${D.short.d}T12:00Z`),
    hours = `${mt(new Date(end - 864e5))} to ${mt(end)}`,
    day = `${wd(D.short.d)} ${md(D.short.d)}`,
    models = [
      ["hrrr", "HRRR"],
      ["rrfs", "Utah RRFS"],
      ["center", "CAIC WRF 2 km"],
    ].filter(([k]) => at.some((c) => x(c)[k] != null)),
    count = models.length,
    has = (k) => models.some(([m]) => m === k),
    utah = at.filter((c) => x(c).rrfs != null),
    /* The newest run, then any older one with the places that still have it. */
    runsAt = (list, run) =>
      [...new Set(list.map(run))]
        .sort()
        .reverse()
        .map((t, i) => zrun(t) + (i ? ` (${names(list.filter((c) => run(c) === t))})` : ""))
        .join(", "),
    far = utah.filter((c) => D.sites[c].proxy),
    newest = [
      has("hrrr") ? `HRRR ${zrun(D.short.hrrr)}` : "",
      has("rrfs") ? `Utah RRFS ${runsAt(utah, (c) => D.runs.rrfs[c])}` : "",
      has("center") ? `CAIC WRF 2 km ${runsAt(at.filter((c) => x(c).center != null), (c) => D.short.center[c])}` : "",
    ].filter(Boolean),
    line = [count > 1 ? `${count > 2 ? "None" : "Neither"} has proven better.` : "", has("rrfs") ? "Small numbers: the lowest and highest of Utah's six members." : ""]
      .filter(Boolean)
      .join(" "),
    runs = `Newest runs: ${newest.join("; ")}.`,
    more = [
      has("rrfs") ? "Utah RRFS is the average of the University of Utah's snow ensemble, built on NOAA's RRFS." : "",
      far.length ? `Its charts are for ${far.map((c) => `${esc(D.sites[c].proxy)} (${esc(D.sites[c].name)})`).join(", ")}, a few miles away.` : "",
      has("center")
        ? `CAIC WRF 2 km is the Colorado Avalanche Information Center's own model. On mornings of 4" or more the center found it low, as any model tends to be. Its point is about 1,000 ft below the stake at Steamboat, 500 ft below at Copper and 300 ft below at Winter Park${x("SMASS").center != null ? ", and Snowmass's is at Aspen Highlands" : ""}. A run is up about 8 hours after it starts, so it is often older than the others.`
        : "",
      `${runs} Hours before a run began come from an earlier run${has("rrfs") ? " and add no spread" : ""}.`,
    ].filter(Boolean);
  let body;
  if (!models.length) body = `<p class="sub">No short-range run is in for ${day}'s morning report.</p>`;
  else if (count > 1 && at.every((c) => models.every(([k]) => x(c)[k] < 0.2)))
    body = `<p class="sub">No new snow for ${day}'s morning report in ${count > 2 ? "any of the three short-range models" : "either short-range model"}.</p><p class="small">${runs}</p>`;
  else
    body = `<p class="sub">New snow for ${day}'s morning report, from ${["one short-range model", "two short-range models", "three short-range models"][count - 1]}. Not our forecast.</p>
    <table class="tbl short"><thead><tr><th></th>${models.map(([, name]) => `<th class="n">${name}</th>`).join("")}</tr></thead><tbody>${at
      .map(
        (c) =>
          `<tr><td>${esc(D.sites[c].name)}</td>${models.map(([k]) => `<td class="n">${say(x(c)[k])}${k === "rrfs" ? span(x(c).range) : ""}</td>`).join("")}</tr>`,
      )
      .join("")}</tbody></table>
    ${line ? `<p class="small" style="margin-top:12px">${line}</p>` : ""}<details><summary>Where these come from</summary><p class="small">${more.join(" ")}</p></details>`;
  return `<section class="band"><h2>Short range</h2><h3 style="margin-top:8px">24 hours, ${hours}</h3>${body}</section>`;
}

/* What each stake reported on the last mornings, and how our last finished call did, for one state. */
function whatFell(r) {
  const all = D.regions[r].sites.flatMap((c) => {
      const f = D.sites[c].fell;
      return [
        { name: D.sites[c].name, at: f.stake, days: f.days, base: f.base, open: f.open },
        ...(f.also ? [{ name: f.also.name, at: "", days: f.also.days }] : []),
      ];
    }),
    days = [...new Set(all.flatMap((x) => x.days.map((y) => y.d)))].sort().slice(-3),
    done = D.regions[r].sites.flatMap((c) => (D.sites[c].graded || []).map((k) => ({ c, ...k }))),
    how = (k) => {
      const by = k.got - k.ml;
      return `${Math.abs(by) < 1 ? "as called" : `${g(Math.abs(by))}" ${by > 0 ? "more" : "less"}`}${k.got > k.hi || k.got < k.lo ? ", outside our range" : ""}`;
    };
  if (!days.length) return "";
  return `<section class="band two"><div><h2>What fell</h2><p class="sub">Inches in the 24 hours to each morning, as the resorts reported.</p><div class="scroll"><table class="tbl"><thead><tr><th></th>${days.map((d) => `<th class="n">${wd(d)} ${num(d)}</th>`).join("")}<th class="n">Base</th><th class="n">Open</th></tr></thead><tbody>${all
    .map(
      (x) =>
        `<tr><td>${esc(x.name)}${x.at ? `<small>${esc(x.at)}</small>` : ""}</td>${days
          .map((d) => x.days.find((y) => y.d === d)?.in)
          .map((v) => `<td class="n">${v == null ? "–" : g(v) + '"'}</td>`)
          .join("")}<td class="n">${x.base == null ? "–" : g(x.base) + '"'}</td><td class="n">${x.open == null ? "–" : g(x.open) + "%"}</td></tr>`,
    )
    .join("")}</tbody></table></div></div>
  <div><h2>How our last calls did</h2>${
    done.length
      ? `<p class="sub">Storms that ended in the last few days: the last call we made before each one began.</p><div class="scroll"><table class="tbl"><thead><tr><th></th><th>Mornings</th><th class="n">We said</th><th class="n">Reported</th></tr></thead><tbody>${done
          .map(
            (k) =>
              `<tr><td>${esc(D.sites[k.c].name)}</td><td>${esc(k.dates.replace(/ morning reports?$/, ""))}</td><td class="n">${g(k.ml)}"<small>${g(k.lo)}–${g(k.hi)}"</small></td><td class="n"><b>${g(k.got)}"</b><small>${how(k)}</small></td></tr>`,
          )
          .join("")}</tbody></table></div>`
      : `<p class="sub">No storm we gave a number for has ended in the last few days.</p>`
  }</div></section>`;
}
/* The written line with the avalanche rating (pipeline/avalanche.py prints it) is hours older than the live rating, so the page shows the live one and leaves
   that line out. Only that line: a road closed for avalanche control stays. */
const roadWords = (t) =>
  (t || "")
    .split(/\n(?![ \t])/)
    .filter((x) => !/^(?:[-*+]\s+)?\**avalanche(?: danger)?(?: \([^)]*\))?\**:/i.test(x) || /\b(?:clos(?!ed connection)|control|mitigat)/i.test(x))
    .join("\n")
    .replace(/^([-*+]\s+)Roads: /gm, "$1"); // the heading says it
const dangerNow = (sites, d = D.next?.day || D.today) => `<h3>Avalanche danger, backcountry, ${wd(d)} ${num(d)}</h3>${danger(d, sites)}`;
/* What our update says about one state (live/states.md): how it should ski and when first, the reasoning a tap away. */
/* The reasons and the sources are the update's own, a tap away, with its day: the model amounts in them are that update's, not the newest run's. */
function ourWords(p, sites) {
  const some = (t, h) => (t ? `<h3>${h}</h3>${markdown(t)}` : ""),
    more = (t, h, note = "") => (t ? `<details><summary>${h}</summary>${note}${markdown(t)}</details>` : "");
  return `<h2>How it should ski</h2><p class="small">Our read, ${written()}.</p>${markdown(p.skiing || "")}${some(p.days, "Best days")}${dangerNow(sites)}${some(roadWords(p.roads), "Roads")}${more(p.why, "Why these numbers", `<p class="small">${cap(written())}. Newer runs may say something else by now.</p>`)}${more(p.sources, "What it was made from")}`;
}

const links = (r) => [
  ...{
    colorado: [
      ["OpenSnow: Colorado Daily Snow", "https://opensnow.com/dailysnow/colorado"],
      ["OpenSnow: Aspen Snowmass", "https://opensnow.com/dailysnow/aspensnowmass"],
      ["Avalanche forecast (CAIC)", "https://avalanche.state.co.us"],
      ["Road conditions (COtrip)", "https://www.cotrip.org"],
    ],
    utah: [
      ["OpenSnow: Utah Daily Snow", "https://opensnow.com/dailysnow/utah"],
      ["Wasatch Weather Weenies (Jim Steenburgh)", "https://wasatchweatherweenies.blogspot.com"],
      ["Avalanche forecast (UAC)", "https://utahavalanchecenter.org/forecast/salt-lake"],
      ["Cottonwood Canyons roads (UDOT)", "https://cottonwoodcanyons.udot.utah.gov/road-information/#traffic-info"],
    ],
    wyoming: [
      ["OpenSnow: Jackson Hole Daily Snow", "https://opensnow.com/dailysnow/jacksonhole"],
      ["Avalanche forecast (BTAC)", "https://bridgertetonavalanchecenter.org"],
      ["Teton Pass road conditions (WYDOT)", "https://www.wyoroad.info/pls/Browse/WRR.RoutesResults?SelectedRoute=WY22"],
      ["Jackson Hole mountain report", "https://www.jacksonhole.com/mountain-report"],
    ],
  }[r],
  ["WeatherModels", "https://weathermodels.com"],
  ["Utah Snow Ensemble charts", "https://weather.utah.edu"],
];

const utahChart = (c) => `https://weather.utah.edu/index.php?runcode=${D.runs.utah[c].replace(/\D/g, "").slice(0, 10)}&t=ensgefsds&d=PL&r=${c}`;

/* v2: pick, the first and last morning to open on. */
function snowMap(r, pick) {
  const el = $("#snow");
  if (!el) return;
  const sites = D.regions[r].sites.map((c) => ({ code: c, ...D.sites[c] })),
    f = D.snow[r]?.mornings || [];
  if (!f.length) {
    el.innerHTML = "<p>The snow map isn't available right now.</p>";
    return;
  }
  const wins = [
    ...new Map(
      sites
        .flatMap((s) => s.calls)
        .filter((k) => k.first >= f[0] && k.last <= f.at(-1))
        .map((k) => [k.first + k.last, k]),
    ).values(),
  ];
  const top = [...wins].sort((x, y) => y.ml - x.ml)[0]; // with nothing picked it opens on the biggest storm ahead, not on tomorrow's empty map
  /* v2: a storm's own mornings differ by state. Open on this state's, or our numbers would be missing beside its resorts. */
  if (pick && !wins.some((k) => k.first === pick[0] && k.last === pick[1])) {
    const own = wins.filter((k) => k.first >= pick[0] && k.last <= pick[1]).sort((x, y) => y.ml - x.ml)[0];
    if (own) pick = [own.first, own.last];
  }
  let [a, b] = pick && pick[0] <= f.at(-1) && pick[1] >= f[0] ? [pick[0] < f[0] ? f[0] : pick[0], pick[1] > f.at(-1) ? f.at(-1) : pick[1]] : wins.length ? [top.first, top.last] : [f[0], f[Math.min(2, f.length - 1)]],
    run = 0,
    half = true,
    close = true,
    turn = 0,
    map = null;
  el.innerHTML = `<div class="chips scroll days">${f.map((d) => `<button class="chip" data-d="${d}">${wd(d)}<small>${md(d)}</small></button>`).join("")}</div><div class="row" style="margin-bottom:12px">${wins.map((k) => `<button class="btn" data-a="${k.first}" data-b="${k.last}">Our call: ${days2(k.first, k.last)}</button>`).join("")}${f.length > 2 ? `<button class="btn" data-a="${f[0]}" data-b="${f[2]}">Next 3 mornings</button>` : ""}${f.length > 6 ? `<button class="btn" data-a="${f[0]}" data-b="${f[6]}">Next 7</button>` : ""}${CLOSE[r] ? `<button class="btn" id="zoom">Whole area</button>` : ""}</div>
  <div class="snow tall"><div><div class="map"><div class="when"></div><canvas role="img" aria-label="Snowfall map from the National Blend of Models"></canvas></div><div class="chips scroll runs"></div><div class="key"></div></div><div><div id="same"></div><div id="byrun"></div></div></div>`;
  const cv = el.querySelector("canvas"),
    draw = async () => {
      const mine = ++turn;
      el.querySelectorAll("[data-d]").forEach((x) => x.setAttribute("aria-pressed", x.dataset.d >= a && x.dataset.d <= b));
      const n = (day(b) - day(a)) / 864e5 + 1;
      const list = D.runList.snow || [D.snow[r].run];
      el.querySelector(".when").innerHTML =
        `<b>New snow, in inches<small>NBM (National Blend of Models)</small><small>${zrun(list[run])} run</small></b><b>${n > 1 ? `${wd(a)} to ${wd(b)} morning reports` : `${wd(a)} morning report`}<small>5 am ${md(plus(a, -1))} to 5 am ${md(b)}</small></b>`;
      const ours = Object.fromEntries(sites.flatMap((s) => s.calls.filter((k) => k.first === a && k.last === b).map((k) => [s.code, k])));
      /* The tables don't wait for the map, so a browser that can't draw it still has them. */
      el.querySelector("#same").innerHTML = sameMornings(sites, ours, a, b, run);
      el.querySelector("#byrun").innerHTML = byRun(sites, a, b);
      try {
        runChips(el, D.runList.snow, run, (i) => {
          run = i;
          draw();
        });
        el.querySelector(".key").innerHTML = snowKey();
        const m = (map = await drawSnow(cv, r, a, b, ours, sites, close, runFolder("snow", D.runList.snow?.[run]))),
          [left, right] = el.querySelectorAll(".when > b");
        left.lastChild.textContent = `${zrun(m.run)} run`;
        /* An earlier run can stop a morning short of the newest one. */
        if (m.until < a) right.innerHTML = `Nothing on the map<small>This run stops at the ${wd(m.until)} ${md(m.until)} report</small>`;
        else if (m.until < b)
          right.innerHTML = `${a === m.until ? `Only the ${wd(a)}` : `Only ${wd(a)} to ${wd(m.until)}`} report${a === m.until ? "" : "s"}<small>This run stops there. Nothing later is counted</small>`;
        if (mine === turn) cv.dataset.drawn = "snow"; // pipeline/app_open.py --maps waits for it
      } catch (e) {
        el.querySelector(".when").textContent = SET ? "Not saved on this phone" : "The snow map didn't load";
        console.error(e);
      }
    };
  el.querySelectorAll("[data-d]").forEach(
    (x) =>
      (x.onclick = () => {
        const d = x.dataset.d;
        if (half && a === b && d > a) {
          b = d;
          half = false;
        } else {
          a = b = d;
          half = true;
        }
        draw();
      }),
  );
  el.querySelectorAll("[data-a]").forEach(
    (x) =>
      (x.onclick = () => {
        a = x.dataset.a;
        b = x.dataset.b;
        half = false;
        draw();
      }),
  );
  const z = el.querySelector("#zoom");
  if (z)
    z.onclick = () => {
      close = !close;
      z.textContent = close ? "Whole area" : "Close up";
      draw();
    };
  cv.onpointermove = (e) => {
    const q = cv.getBoundingClientRect(),
      v = map?.read(e.clientX - q.left, e.clientY - q.top);
    v?.v === v?.v && v?.v != null
      ? show(e, `<b>${v.v < 0.1 ? "No snow" : v.v.toFixed(1) + '"'}</b>NBM${v.name ? ` at ${esc(v.name)}` : ""}`)
      : hide();
  };
  cv.onpointerdown = cv.onpointermove; // a tap needn't move
  cv.onpointerleave = lifted;
  draws.push(draw);
  draw();
}

/* An amount in the words a snow report would use. */
const amount = (x) => (x < 0.2 ? '0"' : x < 1 ? 'TR–1"' : `${Math.round(x)}"`),
  median = (v) => {
    const q = [...v].sort((x, y) => x - y),
      h = q.length >> 1;
    return q.length % 2 ? q[h] : (q[h - 1] + q[h]) / 2;
  };
/* The forecast made at Alta's Collins stake is for Snowbird too. */
const both = (s) => (s.fell.also ? `${s.name} and ${s.fell.also.name}` : s.name);
function sameMornings(sites, ours, a, b, run) {
  const n = (day(b) - day(a)) / 864e5 + 1,
    sum = (s, k) => {
      const v = s.mornings.filter((m) => m.d >= a && m.d <= b && m[k] != null);
      return v.length === n ? v.reduce((t, m) => t + m[k], 0) : null;
    },
    /* read off a chart where the lines run close: good to about an inch */
    about = (s) => s.mornings.some((m) => m.d >= a && m.d <= b && m.about);
  /* Our number for these mornings, or the word none: another model's is never put in its place. */
  const mine = (s) => {
    const whole = s.calls.find((k) => k.first === a && k.last === b);
    if (whole) return [whole.ml, `${g(whole.lo)}–${g(whole.hi)}"`];
    const v = [];
    for (let d = a; d <= b; d = plus(d, 1)) v.push(coming(s.code, d));
    const ours = v.filter((x) => x?.src === "ours");
    if (!ours.length) return [null, ""];
    return [ours.reduce((t, x) => t + x.v, 0), ours.length < v.length ? `${ours.length > 1 ? `${md(ours[0].d)}–${num(ours.at(-1).d)}` : md(ours[0].d)} only` : ""];
  };
  const rows = sites.map((s) => ({ s, us: mine(s), v: Object.fromEntries(["nbm", "nws", "ecmwf", "ai", "gefs"].map((k) => [k, sum(s, k)])) })).sort((p, q) => q.v.nbm - p.v.nbm),
    cols = [
      ["nbm", "NBM"],
      ["nws", "NWS"],
      ["ecmwf", "European"],
      ["ai", "European AI"],
      ["gefs", "American"],
    ].filter(([k]) => rows.some((x) => x.v[k] != null)),
    gone = rows.some((x) => cols.some(([k]) => x.v[k] == null)),
    box = (v, how, small = "") => `<span class="mc ${v == null ? "void" : `${how} ${Math.round(v) ? stepOfSnow(Math.round(v)) : "s0"}`}">${v == null ? (how === "ours" ? "<small>None</small>" : "") : `${v >= 0.5 ? (how === "ours" ? g(v) : Math.round(v)) : "0"}<u>"</u>`}${v != null && small ? `<small>${small}</small>` : ""}</span>`,
    when = a === b ? `${fullDay(a)}, ${md(a)}` : `${wd(a)} to ${wd(b)}, ${days2(a, b)}`;
  return `<h3 class="big3">Every model for the same ${a === b ? "morning" : "mornings"}: ${when}</h3><p class="sub">Total new snow. Filled is our number, outlined is a model. The mountain with the most in NBM is first.</p>
  <div class="matrix same" style="--m:${cols.length + 1}"><span class="mr none dates"></span><span class="md we"><b>Ours</b></span>${cols.map(([, l]) => `<span class="md"><b>${l.replace("European AI", '<span class="full">European </span>AI')}</b></span>`).join("")}
  ${rows.map((x) => `<span class="mr"><b>${esc(both(x.s))}</b></span>${box(x.us[0], "ours", x.us[1])}${cols.map(([k]) => box(x.v[k], "theirs")).join("")}`).join("")}</div>
  <p class="small">${run ? "This table keeps to the newest runs, whichever run the map shows. " : ""}European${cols.some(([k]) => k === "ai") ? ", European AI" : ""} and American are the average of all their members.${rows.some((x) => about(x.s)) ? " In Colorado those two are read off a chart, good to about an inch." : ""}${gone ? " An empty box means that model has no number here for all of these mornings." : ""}</p>`;
}

/* The NBM's own number at each resort for the same mornings, from every run we keep: is it climbing, falling or steady? */
function byRun(sites, a, b) {
  const { snow: runs = [], sites: at = [] } = D.runList;
  if (runs.length < 2) return "";
  const days = [];
  for (let d = a; d <= b; d = plus(d, 1)) days.push(d);
  const sum = (i, c) => days.reduce((t, d) => t + (at[i][c]?.[d] ?? NaN), 0);
  return `<details><summary>Is NBM climbing or falling?</summary><p class="small">The same mornings in NBM's last few runs.</p><div class="scroll"><table class="tbl"><thead><tr><th></th>${runs.map((t, i) => `<th class="n">${zrun(t)}${i ? "" : "<br>newest"}</th>`).join("")}</tr></thead><tbody>${[
    ...sites,
  ]
    .sort((p, q) => sum(0, q.code) - sum(0, p.code))
    .map(
      (s) =>
        `<tr><td>${esc(both(s))}</td>${runs
          .map((_, i) => sum(i, s.code))
          .map((v) => `<td class="n">${v === v ? amount(v) : "n/a"}</td>`)
          .join("")}</tr>`,
    )
    .join("")}</tbody></table></div></details>`;
}

/* ---- one resort ---- */
const SERIES = [
  ["nbm", "NBM"],
  ["nws", "NWS forecast grid"],
  ["ecmwf", "European"],
  ["ai", "European AI"],
  ["gefs", "American"],
];
const arrow = (d) => `<span class="arrow" style="transform:rotate(${d + 180}deg)" aria-hidden="true">↑</span>`,
  COMP = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"],
  comp = (d) => COMP[Math.round(d / 22.5) % 16];

function resort(r, c) {
  const el = $("#resort");
  if (!el) return;
  const s = D.sites[c];
  store.set(r, c);
  document.querySelectorAll("[data-site]").forEach((b) => {
    b.setAttribute("aria-selected", b.dataset.site === c);
    b.onclick = () => resort(r, b.dataset.site);
  });
  const steps = (s.steps || []).filter((x) => Date.parse(x.t) > Date.now() - 6 * 36e5).slice(0, innerWidth < 820 ? 22 : 15), // a computer shows what fits, a phone's table slides
    noon = (x) => (D.sites[x]?.flow || []).filter((q) => new Date(q.t).getUTCHours() === 18),
    stand = noon(c).length < 8 ? { CABTP: "STORM", SCEC2: "SMASS", CO070: "SMASS" }[c] : null,
    flow = noon(stand || c);
  const F = s.fell,
    total = F.days.reduce((a, x) => a + (x.in || 0), 0);
  el.innerHTML = `<div class="block"><h3>Hour by hour, short range</h3>${s.hourly?.length ? `<p class="small">Average of the short-range (RRFS) ensemble, run of ${zrun(D.runs.rrfs[c])}. Shaded: lifts running, about 9 am to 4 pm.${s.proxy ? ` Read at ${esc(s.proxy)}, a few miles away.` : ""}</p><p class="unit">Inches of new snow each hour</p><svg id="hours" height="250"></svg><div id="split"></div>` : `<p class="small">${c === "GTFM" ? "We don't fetch the short-range ensemble for Targhee." : "No checked run in the last 36 hours."}</p>`}</div>
<div class="block"><h3>Six hours at a time</h3><p class="small">NWS ${esc(D.runs.nws?.[c]?.office)} forecast grid${D.runs.nws?.[c]?.ft ? `, at ${D.runs.nws[c].ft.toLocaleString("en-US")} ft` : ""}. Each column is the 6 hours from the time shown.</p>${
  steps.length
    ? `<div class="scroll"><div class="grid" style="grid-template-columns:72px repeat(${steps.length},minmax(70px,1fr));min-width:${72 + 73 * steps.length}px"><span class="r"></span>${steps.map((x) => `<span class="d ${mtHour(x.t) === 5 ? "we" : ""}">${mt(x.t, { weekday: "short" })}<br>${mt(x.t, { hour: "numeric" })}</span>`).join("")}
    <span class="r">Snow</span>${steps
      .map((x) => {
        const k = LOOK.snow.filter((q) => q[0] <= x.snow).at(-1);
        return `<span style="${k ? `background:${k[1]};color:${k[0] < 1 || (k[0] >= 3.5 && k[0] < 12) ? "#fff" : "#17132b"};font-weight:700` : ""}">${x.snow == null ? "–" : x.snow ? x.snow.toFixed(1) + '"' : "0"}</span>`;
      })
      .join("")}
    <span class="r">Sky</span>${steps
      .map((x) => {
        const v = x.sky?.filter((q) => q != null) || [],
          m = v.length ? v.reduce((p, q) => p + q) / v.length : null;
        return `<span>${m == null ? "–" : m < 25 ? "Clear" : m < 60 ? "Partly" : m < 88 ? "Cloudy" : "Overcast"}</span>`;
      })
      .join("")}
    <span class="r">Temp</span>${steps.map((x) => `<span>${x.lo === x.hi ? x.hi : `${x.lo} to ${x.hi}`}°</span>`).join("")}
    <span class="r">Wind</span>${steps
      .map((x) => {
        const i = COMP.indexOf(x.dir);
        return `<span>${i < 0 ? "" : arrow(i * 22.5)}<br>${x.wind ?? "–"} mph</span>`;
      })
      .join("")}
    <span class="r">Gust</span>${steps.map((x) => `<span style="${x.gust >= 40 ? "font-weight:800;color:var(--hot)" : ""}">${x.gust ?? "–"}</span>`).join("")}</div></div>`
    : "<p>No current NWS grid.</p>"
}</div>
${s.top ? topWind(s.top) : ""}
<div class="block"><h3>Wind aloft, day by day</h3><p class="small">European ensemble near 10,000 ft (700 mb) at 11 am: the letters say where it comes from, the arrow where it goes. It is the regional flow, not a summit reading.${stand ? ` The model's ground is higher than this level at ${esc(s.name)}, so this is read at ${esc(D.sites[stand].name)}.` : ""}</p>${flow.length ? `<div class="scroll"><div class="grid" style="grid-template-columns:72px repeat(${flow.length},minmax(48px,1fr))"><span class="r"></span>${flow.map((x) => `<span class="d ${[0, 6].includes(day(mtDay(x.t)).getDay()) ? "we" : ""}">${wd(mtDay(x.t))}<br>${num(mtDay(x.t))}</span>`).join("")}<span class="r">From</span>${flow.map((x) => `<span data-tip="${esc(`<b>${comp(x.dir)}</b>${Math.round(x.agree * 100)}% agreement between members`)}" style="${x.agree < 0.7 ? "opacity:.45" : ""}">${arrow(x.dir)}<br>${comp(x.dir)}</span>`).join("")}<span class="r">Speed</span>${flow.map((x) => `<span style="${ramp(Math.min(100, x.kt[1] * 2))}">${mph5(x.kt[1])} mph</span>`).join("")}<span class="r">Temp</span>${flow.map((x) => `<span>${minus(Math.round(x.c[1] * 1.8 + 32))}°</span>`).join("")}</div></div><p class="small">Faded arrows: the members don't agree on the direction.</p>` : "<p>No current run.</p>"}</div>
<div class="block"><h3>What fell</h3><p class="small">Reported each morning at ${c === "SMASS" ? "Snowmass's" : "the"} ${esc(F.stake)} stake.${F.base ? ` Base ${g(F.base)}"${F.open ? `, ${g(F.open)}% open` : ""} on ${md(F.asOf)}.` : ""} ${Math.round(total)}" over the last ${F.days.length} reports.${F.also ? ` ${esc(F.also.name)}: ${g(F.also.days.reduce((t, x) => t + (x.in || 0), 0))}" over its last ${F.also.days.length}.` : ""}</p><p class="unit">Inches of new snow, 24 hours to each morning</p>${F.days.some((x) => x.since != null) ? `<p class="small">Orange: the part the resort says fell after the lifts closed the day before. It is shown only on mornings the resort gave it.</p>` : ""}<svg id="fell" height="130"></svg></div>
<ul class="links">${D.runs.utah?.[c] ? `<li><a href="${esc(utahChart(c))}">${esc(s.name)} on the Utah Snow Ensemble</a></li>` : ""}<li><a href="https://opensnow.com/location/${{ SCEC2: "arapahoebasin", CABTP: "winterpark", CO070: "copper", SMASS: "snowmass", STORM: "steamboat", CLN: "alta", JHRV: "jacksonhole", GTFM: "grandtarghee" }[c]}/snow-summary">${esc(s.name)} on OpenSnow</a></li><li><a href="https://forecast.weather.gov/MapClick.php?lat=${s.lat}&amp;lon=${s.lon}">${esc(s.name)} on weather.gov</a></li></ul>`;
  const charts = () => {
    if (s.hourly?.length) hours(s.hourly, D.runs.rrfs[c]);
    fell(F.days);
  };
  el.draw = charts;
  charts();
}
const scale = (v) => {
  const m = Math.max(...v, 0);
  return m <= 4 ? [4, 1] : m <= 8 ? [8, 2] : m <= 12 ? [12, 3] : m <= 20 ? [20, 5] : [Math.ceil(m / 10) * 10, 10];
};
function axis(W, H, [max, step], x0) {
  let o = "";
  for (let v = 0; v <= max; v += step) {
    const y = H - (H * v) / max;
    o += `<line x1="${x0}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--line)"/><text x="${x0 - 6}" y="${y + 4}" text-anchor="end">${v}"</text>`;
  }
  return o;
}
/* Copper and Winter Park only: the two hills where HRRR's wind passed a test against the summit's own weather station (pipeline/app_wind.py). */
function topWind(w) {
  const h = w.hours.filter((x) => Date.parse(x.t) > Date.now() - 36e5),
    days = {};
  if (!h.length) return "";
  for (const x of h) if (mtHour(x.t) >= 9 && mtHour(x.t) <= 16) (days[mtDay(x.t)] ||= []).push(x);
  const says = Object.entries(days)
    /* a whole day, or what is left of today */
    .filter(([d, v]) => v.length === 8 || (d === mtDay(Date.now()) && v.length > 1 && mtHour(v.at(-1).t) === 16))
    .map(([d, v]) => {
      const s = v.map((x) => x.mph),
        most = v[s.indexOf(Math.max(...s))],
        when = `${v.length < 8 ? "Rest of " : ""}${wd(d)} with lifts running`;
      if (Math.min(...s) === most.mph) return `${when}: about ${most.mph} mph throughout`;
      return `${when}: ${Math.min(...s)} to ${most.mph} mph, strongest around ${mt(most.t, { hour: "numeric" }).toLowerCase()}`;
    });
  /* v2: every hour while lifts run, every third at night, so a computer has it all without scrolling sideways */
  const all = h,
    lift = (x) => mtHour(x.t) >= 9 && mtHour(x.t) <= 16;
  {
    const h = all.filter((x) => lift(x) || mtHour(x.t) % 3 === 0),
      name = (x, i) => (i && mtDay(x.t) === mtDay(h[i - 1].t) ? "" : mt(x.t, { weekday: "short" }));
  return `<div class="block"><h3>Wind on top, hour by hour</h3><p class="small">HRRR, run of ${zrun(D.runs.wind)}, at ${esc(w.at)} (${w.ft.toLocaleString("en-US")} ft). Steady wind, not gusts. In a December test it was off by about ${w.miss} mph on average.${w.note ? ` ${esc(w.note)}` : ""} Shaded: lifts running. At night, every third hour.</p>${says.length ? `<p><b>${says.join(". ")}.</b></p>` : ""}
  <div class="scroll"><div class="grid" style="grid-template-columns:84px repeat(${h.length},minmax(44px,1fr));min-width:${84 + 47 * h.length}px"><span class="r"></span>${h.map((x, i) => `<span class="d">${name(x, i)}<br>${mt(x.t, { hour: "numeric" })}</span>`).join("")}
  <span class="r">Wind, mph</span>${h.map((x) => `<span style="${lift(x) ? "background:var(--panel);" : ""}${x.mph >= 30 ? "font-weight:800;color:var(--hot)" : ""}">${arrow(x.dir)}<br>${x.mph}</span>`).join("")}</div></div></div>`;
  }
}
/* The words under "Hour by hour, short range": why the bars past `day` are fainter, then the snow up to the next morning's report and in each night and ski day, in time order, each with its hours. */
function underHours(h, day, report) {
  const parts = {},
    near = h.filter((x) => Date.parse(x.t) <= report && Date.parse(x.t) > report - 864e5);
  for (const x of h) {
    const b = Date.parse(x.t),
      a = b - 36e5,
      q = mtHour(a),
      lift = q >= 9 && q < 16;
    (parts[(q >= 16 ? plus(mtDay(a), 1) : mtDay(a)) + lift] ||= { name: lift ? "lifts running" : "before lifts", lift, a, hs: [] }).hs.push(x);
  }
  /* only up to a real report, first chair or last chair, and with no hour missing; one the run starts inside says from when */
  const sum = (p) => p.hs.reduce((t, x) => t + x.in, 0),
    whole = (p) => p.b - p.a === p.hs.length * 36e5,
    days = Object.values(parts)
      .map((p) => ({ ...p, b: Date.parse(p.hs.at(-1).t) }))
      .filter((p) => sum(p) >= 0.3 && whole(p) && (p.lift ? p.hs.length === 7 : mtHour(p.b) === 9 && p.hs.length >= 6)),
    upTo = near.length ? [{ name: "up to the report", a: Date.parse(near[0].t) - 36e5, b: report, hs: near }].filter(whole) : [],
    line = (p) =>
      `${mt(p.a)} to ${mt(p.b, mtDay(p.a) === mtDay(p.b) ? { hour: "numeric" } : undefined)}, ${p.name}: ${sum(p).toFixed(1)}"${p.b <= day ? "" : p.a < day ? " (partly fainter)" : " (fainter)"}`;
  return [
    Date.parse(h.at(-1).t) > day ? `Fainter after ${mt(day)}, a day after the run began: we trust this model less that far out.` : "",
    [...upTo, ...days].sort((p, q) => p.a - q.a || p.b - q.b).map(line).join("<br>"),
    days.length ? "" : 'Under 0.3" in any full night or ski day this run covers.',
  ]
    .filter(Boolean)
    .map((t) => `<p class="small">${t}</p>`)
    .join("");
}
function hours(h, run) {
  const el = $("#hours"),
    /* the first bar more than a day after the run began (playbook/model-trust.md, "Inside 60 hours"), -1 if none: fainter from there */
    day = Date.parse(run) + 864e5,
    late = h.findIndex((x) => Date.parse(x.t) > day),
    W = el.clientWidth,
    H = 200,
    top = 12,
    x0 = 34,
    m = Math.max(0.5, ...h.map((x) => x.in)),
    sc = m <= 0.5 ? [0.5, 0.25] : m <= 1 ? [1, 0.5] : [Math.ceil(m), Math.ceil(m) > 2 ? 1 : 0.5],
    w = (W - x0) / h.length,
    lift = (t) => {
      const q = mtHour(t);
      return q > 9 && q <= 16;
    };
  let sum = 0;
  el.innerHTML = `<g transform="translate(0 ${top})">${h.map((x, i) => (lift(x.t) ? `<rect x="${x0 + w * i}" y="0" width="${w + 0.5}" height="${H}" fill="var(--panel)"/>` : "")).join("")}${axis(W, H, sc, x0)}${h
    .map((x, i) => {
      sum += x.in;
      const y = (H * x.in) / sc[0],
        q = mtHour(x.t);
      return `<g data-tip="${esc(`<b>${mt(+new Date(x.t) - 36e5)} to ${mt(x.t, { hour: "numeric" })}</b>${x.in.toFixed(2)}" this hour<br>${sum.toFixed(1)}" since the run started`)}"><rect x="${x0 + w * i}" y="0" width="${w}" height="${H}" fill="transparent"/><rect x="${x0 + w * i + 0.75}" y="${H - y}" width="${Math.max(1, w - 1.5)}" height="${y}" rx="1.5" fill="var(--indigo)"${late >= 0 && i >= late ? ' class="late"' : ""}/></g>${q === 0 || q === 12 ? `<text x="${x0 + w * (i + 1)}" y="${H + 18}" text-anchor="middle">${q ? "noon" : "12 am"}</text>${q ? `<text class="v" x="${x0 + w * (i + 1)}" y="${H + 34}" text-anchor="middle">${mt(x.t, { weekday: "short" })}</text>` : ""}` : ""}`;
    })
    .join("")}${late < 0 ? "" : `<line class="day" x1="${x0 + w * late}" x2="${x0 + w * late}" y1="${-top}" y2="${H}"/>`}</g>`;
  $("#split").innerHTML = underHours(h, day, Date.parse(`${D.short.d}T12:00Z`));
}
function fell(d) {
  const el = $("#fell");
  if (!d.length) return;
  const W = Math.min(el.clientWidth, 620),
    H = 76,
    w = W / d.length,
    m = Math.max(4, ...d.map((x) => x.in || 0));
  el.innerHTML = `<g transform="translate(0 20)">${d
    .map((x, i) => {
      const h = (H * (x.in || 0)) / m;
      return `<g data-tip="${esc(`<b>${wd(x.d)} ${md(x.d)}</b>${x.in == null ? "Not reported" : `${g(x.in)}" in 24 hours${x.since == null ? "" : `<br>${g(x.since)}" of it since the lifts closed`}`}`)}"><rect x="${w * i + 3}" y="${H - h}" width="${w - 6}" height="${h}" rx="3" fill="var(--indigo)"/>${x.since ? `<rect x="${w * i + 3}" y="${H - (H * x.since) / m}" width="${w - 6}" height="${(H * x.since) / m}" rx="3" fill="var(--hot)"/>` : ""}<text class="v" x="${w * (i + 0.5)}" y="${H - h - 5}" text-anchor="middle">${x.in == null ? "–" : g(x.in)}</text><text x="${w * (i + 0.5)}" y="${H + 17}" text-anchor="middle">${w < 56 ? num(x.d) : wd(x.d) + " " + num(x.d)}</text></g>`;
    })
    .join("")}<line x1="0" x2="${W}" y1="${H}" y2="${H}" stroke="var(--line)"/></g>`;
}

/* ---- the morning of a GO day (#go): one file, written by the early check ----
   live/early.json (pipeline/early_page.py), straight from GitHub (a build of this site takes minutes more), then this site's copy, then the last one this phone opened.
   Until the check writes it, a real morning worked through afterwards. Amounts are inches; ranges are HRRR's and NBM's, already rounded by snow_hours.py.
     day, asof, from ("3 am": where the hours still to come start), gauge ["4 pm", "3 am"]
     example: only on a rehearsal, whose words the page then puts first
     pick {call, name, site, leave, why (only when there is no `read`, or the day is off)}   rival {name, site, say, button, url} or null
     resorts [{site, name, gauge_in, more {"9","12","16"}: [low, high] from `from`, tapers, stake null or {in: [low, high], since}}]; null = not read
       stake: by eye, this morning's reading less last evening's, so since is one time for all ("5:20 pm"); no evening reading: since is that stake's own
       ("last cleared, noon or 4 pm"). Can't read it: null, and the gauge's number stands there under its own name and hours.
     stakes {at: the pictures' time, example: true only when the numbers are made up}
     read [two paragraphs]: the write-up. 80 to 110 words in all, casual, Aybars's voice: plain and direct, a skier talking to a friend; a weather word is fine
       where it's the right one. Why the pick, what fell, what's left and when it quits, where the models split, the drive. Facts only from this page's own
       readings, and a gauge's number is called the gauge's. One sentence on how it will ski. The drive in it agrees with trips.<site>.up.says and denver.says. No resort's report, nothing personal, never "roads are fine", and never
       a word that he should look at the roads himself.
     WARNINGS, anywhere on the page (Aybars, Dec 24 2026): one stays only if it is specific to this morning's setup AND not common knowledge for an experienced skier and
       weather enthusiast ("What about this particular setups uncertainty?"). Say what is shaky, why, and what changes if it goes the other way: HRRR and NBM apart on
       timing, a station that is down, one hour of wind that decides how cold it feels. Leave out the generic kind: models can be wrong, this is a guess, untested,
       ski with a partner, steep slopes slide, stay out of the tree wells. Nothing specific to say: say nothing.
     ski {say, run, lists, resorts {site: {temp, feels, feels_at, mostly, mph, peak, from, rough, light, shut, hold {word, lifts}, slides}}} or null: written by pipeline/ski_day.py, whose
       header has the rules; only `say`, two or three casual sentences, is written by hand. A resort with
       rough true gets its reason there, in words (which station is down). feels: the coldest hour's, at feels_at; mostly: the middle of the seven hours. shut null: the lift list wasn't read. lists: the first day of the lists used
     resorts[].pic, stakes.pics: a small picture of the stake, inside this file (data:image/jpeg), and, only where it isn't from this morning, what to say of its time.
       On the page and so open to anyone, "for now" (Aybars, Dec 24 2026).
     drive {alerts [{what, where, more}], drove}. drove {when, say}: what he saw on the road himself, only in the worked example. The rest of the drive is `road`, app_drive.py's
       drive.json as it stood at the check (its header has every rule), used only when it is for the same day. Its own sentences are shown as they are: denver.says, trips.<site>.up.says and home.says. For each spot:
       table.<spot> {pass, estimated, hours [{hour, lo, hi, temp, word, road}], home {lo, hi}}: snow falling in the hour from `hour`, the forecast air °F, and the surface expected.
         A null or a missing hour is "No reading"
       spots.<spot>.look {level, words, at, from} or null: the state's road report or a road camera; it stands before the sensor and is named
       spots.<spot>.now {state, temp, at, near} or null: the pavement sensor; near: where it is when it isn't at the spot itself. beside: that one, or the two either side
       look {closed, law} or null: the state's closures and traction law
       Later the same morning the way home comes from the site's hourly data/drive.json instead: goLater()
     where: only in the worked example; on a real morning the storm map itself is asked (goWhere()). {general, maps {site: {map, day, wind, head, say, pic, note}}} or null: the storm map's own words, copied, never part of the pick; not its `care` (WARNINGS, above). note: only what
       is specific to this morning, such as a wind that turned after the map's
     avalanche {level, word, where} or null   unread [words] */
const GO_FILES = [
  "https://api.github.com/repos/tefla1337/Storm-chaser/contents/live/early.json" /* new within seconds of the push; 60 asks an hour */,
  "https://raw.githubusercontent.com/tefla1337/Storm-chaser/main/live/early.json" /* can be 5 minutes old, whatever is added to the address (tried Dec 24 2026) */,
  "data/early.json",
];
/* today: only this morning's, or null; for the line at the top of the other pages. */
async function goFile(today) {
  for (const u of GO_FILES)
    try {
      const r = await fetch(u, { cache: "no-store", headers: { accept: "application/vnd.github.raw+json" }, signal: AbortSignal.timeout(5000) });
      if (!r.ok) continue;
      let e = await r.json();
      const kept = JSON.parse(store.get("go") || "null");
      if (kept?.asof > e.asof) e = kept; /* the site's own copy can be a build behind what this phone already has */
      store.set("go", JSON.stringify(e));
      return !today || e.day === mtDay(Date.now()) ? e : null;
    } catch {
      /* the next one */
    }
  const had = JSON.parse(store.get("go") || "null");
  if (today) return had?.day === mtDay(Date.now()) ? had : null;
  if (had) return had;
  const e = await getJSON("assets/go-dec22.json");
  return { ...e, road: await getJSON(e.drive_file) };
}
const goSpan = ([a, b], u = '"') => (b === 0 ? "None" : a === b ? `about ${a}${u}` : `${a}–${b}${u}`);
/* The drive, from app_drive.py's file: `table` for what falls and the surface expected, `trips` for when he passes. The words are that script's own.
   Two things, two looks: snow falling is the blue boxes, the road's surface is a tag in the colors of "Road now". Missing is "No reading", never none. */
const GO_ROAD = [
    ["denver", "Denver", ""],
    ["floyd", "Floyd Hill", ""],
    ["berthoud", "Berthoud Pass", "to Winter Park"],
    ["eisenhower", "Eisenhower Tunnel", "to Copper, A-Basin"],
    ["loveland", "Loveland Pass", "to A-Basin"],
  ],
  GO_HOURS = [4, 5, 6, 7, 8],
  EXPECT = { snow: ["Snow-covered likely", "snow"], maybe: ["Snow-covered possible", "maybe"], spots: ["Icy or snowy spots", "spots"], wet: ["Wet", "wet"], clear: ["Dry", "dry"] },
  tenth = (x) => Math.round(x * 10) / 10;
const goAmount = (lo, hi) => (hi < 0.1 ? 'under 0.1"' : tenth(lo) === tenth(hi) ? `${tenth(hi)}"` : tenth(lo) === 0 ? `up to ${tenth(hi)}"` : `${tenth(lo)}–${tenth(hi)}"`);
function goHour(x) {
  if (x?.word == null || x.lo == null || x.hi == null) return ["", "No", "reading"];
  return [x.word === "Snow" ? (tenth(x.lo) >= 0.4 ? "h" : "s") : x.word === "Maybe" || x.word === "Light" ? "l" : "", x.word, x.word === "None" ? "" : goAmount(x.lo, x.hi)];
}
/* The road as it is, never the forecast's: what the state reports or a camera shows, then the pavement sensor. Each says which it is; over 45 minutes old, it says so. */
const GO_NOW = [["denver", "Denver"], ["golden", "Golden"], ["idaho", "Idaho Springs"], ["georgetown", "Georgetown"], ["berthoud", "Berthoud Pass"], ["tunnel", "Tunnel, west side"]],
  GO_END = { CABTP: ["winterpark", "Winter Park"], CO070: ["copper", "Copper"], SCEC2: ["abasin", "A-Basin"] },
  SURFACE = { Dry: ["Dry", "dry"], Moist: ["Wet", "wet"], Wet: ["Wet", "wet"], Snow: ["Snow", "snow"], Ice: ["Ice", "ice"], Frost: ["Ice", "ice"] },
  SEEN = { clear: ["Dry", "dry"], wet: ["Wet", "wet"], spots: ["Patchy", "spots"], snow: ["Snow", "snow"] };
function goNow(e, r) {
  const asof = mtDay(Date.now()) === e.day ? Date.now() : Date.parse(e.asof) /* another day's page: as it stood then */,
    when = (at) => `${mt(at, { hour: "numeric", minute: "2-digit" }).replace(/\s?[AP]M/, "")}${asof - Date.parse(at) > 45 * 6e4 ? ", over 45 min old" : ""}`,
    sensor = (x) => `${x.temp == null ? "" : `${Math.round(x.temp)}°F, `}${when(x.at)}`,
    word = (x) => SURFACE[x?.state]?.[0].toLowerCase(),
    end = GO_END[e.pick.site],
    there = r.spots?.[end?.[0]],
    rows = [...GO_NOW, ...(there && (there.look || !there.estimated) ? [end] : [])] /* where he's going, when something reads there */;
  return `<h3 class="home">Road now</h3>
    <ul class="surf">${rows.map(([k, name]) => {
      const { look, now, beside, estimated } = r.spots?.[k] || {},
        own = word(now) && !now.near ? now : null,
        near = [beside || now].flat().filter((x) => x?.near && word(x));
      if (SEEN[look?.level])
        return `<li><h4>${name}</h4><b class="${SEEN[look.level][1]}">${SEEN[look.level][0]}</b><span>${/camera/.test(look.from) ? "camera" : "state report"}, ${when(look.at)}</span><p>${esc(look.words.replace(/, milepost \d+$/, ""))}${own ? `${/\.$/.test(look.words) ? "" : "."} Sensor: ${word(own)}, ${sensor(own)}` : ""}</p></li>`;
      if (own) return `<li><h4>${name}</h4><b class="${SURFACE[own.state][1]}">${SURFACE[own.state][0]}</b><span>sensor, ${sensor(own)}</span></li>`;
      return `<li><h4>${name}</h4><b>${estimated || now?.near ? "No sensor" : "No reading"}</b>${near.length ? `<p>Either side: ${near.map((x) => `${esc(x.near)} ${word(x)}`).join(", ")}, ${when(near.map((x) => x.at).sort()[0])}</p>` : estimated ? "<p>Either side: no reading</p>" : ""}</li>`;
    }).join("")}</ul>${rows.some(([k]) => r.spots?.[k]?.look?.level === "spots") ? `<p class="now">Patchy: icy, snowy or slushy spots.</p>` : ""}`;
}
const goRows = (e) => GO_ROAD.filter(([k]) => k !== "loveland" || e.pick.site === "SCEC2");
function goHome(e, r) {
  const rows = goRows(e),
    home = (k) => {
      const v = r.table?.[k]?.home;
      return v?.lo == null || v.hi == null ? "no reading" : goAmount(v.lo, v.hi);
    };
  return `<dl>${rows.slice(1, 4).filter(([k]) => rows.length < 5 || k !== "berthoud").map(([k, name]) => `<div><dt>${name}</dt><dd>${home(k)}</dd></div>`).join("")}</dl>
    <p class="now">${esc(r.trips?.[e.pick.site]?.home?.says || "The road: no reading.")}</p>`;
}
/* From late morning the site's own hourly drive.json knows what the sensors read since 9:30 ("again" in app_drive.py), and the way home is taken from it, once the page is drawn. */
async function goLater(e) {
  const box = document.getElementById("gohome");
  if (!box || e.day !== mtDay(Date.now())) return;
  const x = await (await fetch("data/drive.json", { cache: "no-store", signal: AbortSignal.timeout(15000) })).json(),
    home = x.trips?.[e.pick.site]?.home;
  if (x.day === e.day && x.made > (e.road.made || e.asof) && x.table && home?.says && home.spots.some((s) => s.again))
    box.innerHTML = `${goHome(e, x)}<p class="small">Updated ${mt(x.made, { hour: "numeric", minute: "2-digit" }).replace(" AM", " am").replace(" PM", " pm")} with this morning's road sensors.</p>`;
}
function goRoad(e, r) {
  const trip = r.trips?.[e.pick.site],
    rows = goRows(e),
    /* the file's times are for its own start; another one: no time, and no surface expected */
    timed = trip?.up?.leaveClock === e.pick.leave;
  return `<h3 class="home">Going up <span>snow falling in the hour from</span></h3>
    <div class="strip hrs">${GO_HOURS.map((h) => `<span>${h} am</span>`).join("")}</div>
    ${rows
      .map(([k, name, to]) => {
        const pass = k === "loveland" /* no hourly boxes in the file */ ? trip?.up?.spots?.find((s) => s.spot === k) : r.table?.[k],
          clock = timed ? pass?.pass || pass?.clock : null,
          on = clock && parseInt(clock),
          hours = r.table?.[k]?.hours,
          x = k === "loveland" ? clock && pass : hours?.find((h) => h.hour === on),
          [word, c] = EXPECT[x?.road] || ["Not known", ""];
        return `<h3 class="pl">${name}${to ? ` <span>${k === "eisenhower" && rows.length > 4 ? "to Copper" : to}</span>` : ""}</h3>
    <p class="exp"><b class="${c}">${word}</b> ${clock ? `at ${esc(clock)}` : "as you pass"}${x && pass.estimated ? ", estimated" : ""}${x?.temp == null ? "" : `, air ${String(Math.round(x.temp)).replace("-", "−")}°F`}</p>${
      k === "loveland"
        ? ""
        : `
    <div class="strip">${GO_HOURS.map((h) => [h, ...goHour(hours?.find((y) => y.hour === h))])
      .map(([h, c, a, b]) => `<div class="${c}${h === on ? " on" : ""}">${esc(a)}${b ? `<small>${b}</small>` : ""}</div>`)
      .join("")}</div>`
    }`;
      })
      .join("")}
    ${rows.some(([k]) => r.table?.[k]?.hours?.some((h) => GO_HOURS.includes(h.hour) && h.word === "Maybe")) ? `<p class="small">Maybe: the models disagree.</p>` : ""}
    <h3 class="home">Driving home <span>snow, noon to 3 pm</span></h3>
    <div id="gohome">${goHome(e, r)}</div>`;
}
/* The pick, and the resort that is just as good: one choice, for the map. */
const goBoth = (e) => [e.pick, e.rival].filter((x) => x?.site),
  goSwitch = (e) => (goBoth(e).length > 1 ? `<div class="chips">${goBoth(e).map((x, i) => `<button class="chip" data-go="${esc(x.site)}" aria-pressed="${!i}">${esc(x.name)}</button>`).join("")}</div>` : ""),
  goEach = (e, f) => goBoth(e).map((x, i) => `<div data-for="${esc(x.site)}"${i ? " hidden" : ""}>${f(x, i)}</div>`).join("");
addEventListener("click", (e) => {
  const b = e.target.closest?.("[data-go]");
  if (!b) return;
  document.querySelectorAll("[data-go]").forEach((x) => x.setAttribute("aria-pressed", x.dataset.go === b.dataset.go));
  document.querySelectorAll("[data-for]").forEach((x) => (x.hidden = x.dataset.for !== b.dataset.go));
});
/* Traffic going up, by the day of the week: Friday to Sunday only (Aybars, Dec 29 2026). Minutes from C-470 to Silverthorne in the winters of 2022 to 2026, measured by
   denverdavis.com/i70, whose owner said yes; C-470 is taken as 15 minutes from downtown. Tests and numbers: research/i70_delay.py and research/backtest.md, "How long will I-70
   take". Coming home failed its test, so the page says nothing of it. The pick's own leave time is for the lifts and stands; this is only when traffic starts to cost. */
const GO_CROWD = {
  5: "<b>For traffic alone, being out of Denver by 6:30 usually works on a Friday.</b> C-470 to Silverthorne is usually about 55 minutes until then. Leave at 7:45 and one Friday in four takes 75 or more.",
  6: "<b>Saturday traffic builds early, so be out of Denver by 5:15.</b> C-470 to Silverthorne is usually about 55 minutes then, 70 if you leave at 5:45, and an hour and 45 if you leave at 6:45.",
  0: "<b>For traffic alone, being out of Denver by 5:45 usually works on a Sunday.</b> C-470 to Silverthorne is usually about 55 minutes until then. Leave at 6:45 and one Sunday in three takes 75 or more.",
};
function goCrowd(e) {
  const say = GO_CROWD[new Date(`${e.day}T12:00Z`).getUTCDay()];
  return say ? `<p class="tell">${say} With snow in the forecast it has run 10 to 15 minutes longer even then, and leaving later has cost a lot more.</p>
    <p class="small">Drive times from <a href="https://denverdavis.com/i70" target="_blank" rel="noopener">denverdavis.com/i70</a>, winters 2022 to 2026</p>` : "";
}
function goDrive(e) {
  const r = e.road?.day === e.day ? e.road : null,
    drove = e.drive?.drove,
    up = r?.trips?.[e.pick.site]?.up?.says || "",
    miles = (x) => `from milepost ${x.from} to ${x.to}`,
    /* the trip's own sentence has the closures on its way; these are the rest */
    also = r?.look ? [...(r.look.closed || []).filter((x) => !up.includes(miles(x))), ...(r.look.law || [])] : [];
  return `<section class="band panel goday">
    <div class="go2"><div class="a"><h2>The drive</h2>
    ${r ? `<p class="say">${esc(r.denver?.says || "Snow in Denver: no reading.")}</p>` : `<p class="say">Snow on the road: not read.</p>`}
    ${(e.drive?.alerts || []).map((a) => `<p class="alert"><b>${esc(a.what)}</b>${a.more ? `, ${esc(a.more)}` : ""}. ${esc(a.where)}.</p>`).join("")}
    ${also.map((x) => `<p class="alert"><b>${esc(x.road)}${x.way ? ` ${esc(x.way)}` : ""}</b>: ${esc(x.says)} From ${miles(x).slice(5)}.</p>`).join("")}
    ${up ? `<p class="tell">${esc(up)}</p>` : ""}
    ${goCrowd(e)}
    ${drove ? `<p class="drove"><em>${esc(drove.when)}</em> ${esc(drove.say)}</p>` : ""}
    ${r ? `${goNow(e, r)}</div><div class="b">${goRoad(e, r)}` : ""}</div></div>
  </section>`;
}
/* How it'll ski: ski_day.py's numbers. The lifts are two lists, never mixed: not open yet (the resort's list), and could be on hold (our estimate). */
function goSki(e) {
  const k = e.ski,
    on = e.resorts.filter((r) => k?.resorts?.[r.site]),
    deg = (x) => `${x < 0 ? "−" : ""}${Math.abs(x)}°`,
    top = Math.max(35, ...on.map((r) => k.resorts[r.site].mph[1])),
    cell = (f) => (r) => (k.resorts[r.site] ? f(k.resorts[r.site]) : "<small>Not read</small>"),
    row = (title, f) => `<div class="g3 left"><h3>${title}</h3>${e.resorts.map((r) => `<div>${cell(f)(r)}</div>`).join("")}</div>`,
    span = ([a, b], f = (x) => x) => (a === b ? f(a) : `${f(a)}${f(a)[0] === "−" || f(b)[0] === "−" ? " to " : "–"}${f(b)}`),
    list = (rows) => `<ul class="lifts">${rows.map(([n, x]) => `<li><b>${esc(n)}</b> <span>${esc(x)}</span></li>`).join("")}</ul>`,
    held = on.filter((r) => k.resorts[r.site].hold.word !== "none"),
    calm = on.filter((r) => !held.includes(r)).map((r) => r.name),
    late = on.filter((r) => k.resorts[r.site].slides).map((r) => r.name);
  if (!on.length) return `<section class="band panel goday"><h2>How it'll ski</h2><p class="small">Not read</p>${goWhere(e)}</section>`;
  return `<section class="band goday ski">
    <div class="go2"><div class="a"><h2>How it'll ski</h2>
    ${k.say ? `<p class="tell">${esc(k.say)}</p>` : ""}
    <h3 class="home">On top <span>9 am to 3 pm</span></h3>
    <div class="g3 names left"><span></span>${e.resorts.map((r) => `<div${r.site === e.pick.site ? ' class="on"' : ""}>${esc(r.name)}</div>`).join("")}</div>
    ${row("Feels", (x) => `<b>${deg(x.mostly)}</b><small>typical hour</small><small>${deg(x.feels)} at ${esc(x.feels_at)}</small>`)}
    ${row("Air", (x) => `<span class="t">${span(x.temp, deg)}</span>`)}
    ${row("Wind", (x) => `<b>${span(x.mph, String)}</b> mph<i class="bar wind"><i class="may" style="width:${((100 * x.mph[1]) / top).toFixed(1)}%"></i><i class="sure" style="width:${((100 * x.mph[0]) / top).toFixed(1)}%"></i></i><small>most at ${esc(x.peak)}</small><small>${esc(x.from.replace(/(north|south)?(east|west)?/g, (_, a, b) => (a ? a[0].toUpperCase() : "") + (b ? b[0].toUpperCase() : "")))}</small>`)}
    ${row("Light", (x) => `<span class="t">${esc(x.light)}</span>`)}
    </div><div class="b"><h3 class="home">Lifts not open yet <span>lift list from ${md(k.lists)}</span></h3>
    ${list(on.map((r) => [r.name, k.resorts[r.site].shut === null ? "Not read" : k.resorts[r.site].shut.join(", ") || "None"]))}
    <h3 class="home">Could be on hold</h3>
    ${list(held.map((r) => ((x) => [r.name, `${x.hold.lifts.join(", ")}: ${x.hold.word}, around ${x.peak.replace(" ", "\u00a0")}`])(k.resorts[r.site])))}
    ${calm.length ? `<p class="hold">${held.length ? `${esc(calm.join(", "))}: no wind holds expected.` : "No wind holds expected."}</p>` : ""}
    ${late.length ? `<p class="hold">6"+ new by 9 am, so upper lifts at ${esc(late.join(" and "))} may open late.</p>` : ""}
    </div></div>
    ${goWhere(e)}
  </section>`;
}
/* Where to ski: the storm map's own small version (maps/?embed=1; its README has the message it sends) is asked, out of sight, when he opens the section. Its headline and
   plan are printed only if it says they are good and for this day. Its own cautions are not (WARNINGS, above): the mark says experimental. The worked example has no
   map to ask, so it carries that morning's words and picture. */
const GO_MAP = { CABTP: "winterpark", CO070: "copper", SCEC2: "abasin" };
function goWhere(e) {
  const w = e.where;
  if (!w && e.day !== mtDay(Date.now())) return "";
  return `<details class="where try"><summary><b>Where to ski</b> <em>Experimental</em></summary>
    ${w?.general ? `<p class="tell">${esc(w.general)}</p>` : ""}
    ${goSwitch(e)}
    ${goEach(e, (x) => {
      if (!w) return `<div class="embed" data-map="${GO_MAP[x.site] || ""}" data-day="${esc(e.day)}"><p class="small">Loading the ${esc(x.name)} map</p></div>`;
      const m = w.maps?.[x.site];
      if (!m) return `<p class="small">No map read for ${esc(x.name)}.</p>`;
      const url = `https://tefla1337.github.io/Storm-chaser/maps/?m=${encodeURIComponent(m.map)}${m.day == null ? "" : `&amp;day=${+m.day}`}${m.wind == null ? "" : `&amp;wind=${+m.wind}`}`;
      return `<h3 class="mh">${esc(m.head)}</h3><p>${esc(m.say)}</p>
      ${/^(assets|data)\/[\w./-]+$/.test(m.pic || "") ? `<img src="${esc(m.pic)}" width="716" height="608" alt="Map of ${esc(x.name)}: blue slopes likely gain wind-blown snow, orange lose it"><p class="small">Blue likely gains snow, orange loses it. 1 is best, × is closed or not listed.</p>` : ""}
      <a class="btn" href="${url}">Open the ${esc(x.name)} map</a>
      ${m.note ? `<p>${esc(m.note)}</p>` : ""}`;
    })}
  </details>`;
}
addEventListener(
  "toggle",
  (e) => {
    if (!e.target.open || !e.target.matches?.(".goday .where")) return;
    for (const box of e.target.querySelectorAll(".embed:not(.on)")) {
      const f = document.createElement("iframe"),
        say = box.querySelector("p"),
        stop = () => {
          clearTimeout(none);
          removeEventListener("message", hear);
          f.remove();
        },
        none = setTimeout(() => {
          say.textContent = "No storm map for this morning.";
          stop();
        }, 15000),
        hear = (x) => {
          const m = x.source === f.contentWindow && x.origin === location.origin && x.data?.maps;
          if (!m?.ok || m.date !== box.dataset.day || !m.plan) return;
          box.innerHTML = `<h3 class="mh">${esc(m.title)}</h3><p>${esc(m.plan)}</p><a class="btn" href="maps/?m=${box.dataset.map}">Open the map</a>`;
          stop();
        };
      box.classList.add("on");
      f.title = "Storm map";
      f.src = `maps/?m=${box.dataset.map}&embed=1&hour=8`;
      addEventListener("message", hear);
      box.append(f);
    }
  },
  true,
);
function goPage(e) {
  const late = e.day !== mtDay(Date.now()),
    off = e.pick.call !== "GO",
    top = Math.max(1, ...e.resorts.flatMap((r) => Object.values(r.more || {}).map((x) => x[1]))),
    w = (x) => `${((100 * x) / top).toFixed(1)}%`,
    row = (title, cell) =>
      `<div class="g3 left"><h3>${title}</h3>${e.resorts.map((r) => `<div${r.site === e.pick.site ? ' class="on"' : ""}>${cell(r)}</div>`).join("")}</div>`,
    more = (k) => (r) => {
      const v = r.more?.[k];
      return v ? `<b>${goSpan(v)}</b><i class="bar"><i class="may" style="width:${w(v[1])}"></i><i class="sure" style="width:${w(v[0])}"></i></i>` : `<small>Not read</small>`;
    },
    names = (first) => `<div class="g3 names${first ? " left" : ""}">${first}${e.resorts.map((r) => `<div${r.site === e.pick.site ? ' class="on"' : ""}>${esc(r.name)}</div>`).join("")}</div>`,
    deep = (x) => (x == null ? "not read" : x > 0 ? `${g(x)}"` : "none"),
    stake = (r) =>
      r.stake
        ? `<b>${goSpan(r.stake.in)}</b><small>${r.stake.since ? `since ${esc(r.stake.since)}` : "on the board"}</small>`
        : r.gauge_in == null
          ? "<small>Not read</small>"
          : /* named as the gauge's */ `<b class="by">${r.gauge_in > 0 ? `${g(r.gauge_in)}" deeper` : "None"}</b><small>gauge, since ${esc(e.gauge[0])}</small>`,
    pic = (r) => (/^data:image\/jpeg;base64,[\w+/=]+$/.test(r.pic || "") ? `<img src="${esc(r.pic)}" alt="Snow stake at ${esc(r.name)}">` : ""),
    link = (u, t) => (/^https:\/\//.test(u || "") ? `<a class="btn" href="${esc(u)}">${esc(t)}</a>` : "");
  return `<section class="band goday">
    ${late || e.example ? `<p class="late"><b>${late ? "Not today's." : "Not a real call."}</b> ${late ? `This is ${fmt(day(e.day), { weekday: "long", month: "short", day: "numeric" })}.` : ""}${e.example ? ` ${esc(e.example)}.` : ""}</p>` : ""}
    <div class="go2"><div class="a"><p class="stamp">${wd(e.day)} ${md(e.day)}, as of ${mt(e.asof, { hour: "numeric", minute: "2-digit" }).replace(/\s?[AP]M/, (x) => " " + x.trim().toLowerCase())}</p>
    <h1>${off ? "Stay home" : `<span class="sign ${late ? "none" : "GO"}">GO</span> ${esc(e.pick.name)}`}</h1>
    <p class="why">${off ? "" : `<b>${e.pick.leave === "now" ? "Leave now" : `Leave by ${esc(e.pick.leave)}`}</b> `}${esc(e.pick.why || "")}</p>
    ${e.rival ? `<div class="rival"><p>${esc(e.rival.say)}</p>${link(e.rival.url, e.rival.button)}</div>` : ""}
    ${e.read?.length ? `<div class="read">${e.read.map((x) => `<p>${esc(x)}</p>`).join("")}</div>` : ""}
    </div><div class="b">
    <h2 class="top">${e.resorts.some((r) => r.stake) ? "On the stakes" : "Overnight, at the gauges"} ${e.stakes?.at ? `<span>at ${esc(e.stakes.at)}</span>` : ""}${e.stakes?.example ? " <em>Example stakes</em>" : ""}</h2>
    ${names("")}
    <div class="g3 deep">${e.resorts.map((r) => `<div>${stake(r)}${pic(r)}</div>`).join("")}</div>
    ${e.stakes?.pics && e.resorts.some(pic) ? `<p class="small pics">${esc(e.stakes.pics)}</p>` : ""}
    ${e.resorts.some((r) => r.stake) ? `<p class="small">${e.gauge[1] ? `Gauges nearby, ${esc(e.gauge[0])} to ${esc(e.gauge[1])}: ${e.resorts.map((r) => deep(r.gauge_in)).join(", ")} deeper` : "Gauges nearby: not read"}</p>` : ""}
    <h2 class="top">Still to come <span>running total from ${esc(e.from || "now")}</span></h2>
    ${names("<span></span>")}
    ${row("By 9 am", more("9"))}
    ${row("By noon", more("12"))}
    ${row("By 4 pm", more("16"))}
    ${row("Tapers", (r) => (r.tapers ? `<span class="t">${esc(r.tapers)}</span>` : "<small>Not read</small>"))}
    </div></div>
  </section>
  ${off ? "" : goDrive(e) + goSki(e)}
  <section class="band panel goday">
    ${e.avalanche ? `<div class="av"><span class="lv l${+e.avalanche.level}">${+e.avalanche.level}</span><p><b>${esc(e.avalanche.word)}, ${+e.avalanche.level} of 5</b><br>Avalanche danger, ${esc(e.avalanche.where)}</p></div>` : ""}
    ${e.unread?.length ? `<h3>Not read</h3><p class="small">${e.unread.map(esc).join(". ")}.</p>` : ""}
  </section>`;
}
/* It needs nothing from the rest of the site's data, so it is drawn before that has loaded, and stays when that fails. */
let goDrawn = false;
function go() {
  let e;
  goFile()
    .then((x) => goPage((e = x)))
    .catch(() => `<p class="loading">This morning's check didn't load.</p>`)
    .then((html) => {
      if (location.hash === "#go") $("#main").innerHTML = html;
    })
    .then(() => goLater(e))
    .catch(() => {}) /* the 4 am words stay */;
  return `<p class="loading">Loading this morning's check</p>`;
}
/* On the morning itself, until the lifts have been open a while, the other pages say it is there. */
let goToday = null;
const goBar = () => (goToday ? `<a class="gobar" href="#go"><span class="sign ${goToday.pick.call === "GO" ? "GO" : "none"}">${goToday.pick.call === "GO" ? "GO" : "Off"}</span> <b>${goToday.pick.call === "GO" ? esc(goToday.pick.name) : "Stay home"}</b> This morning's page</a>` : "");
async function goLook() {
  if (+mt(Date.now(), { hour: "numeric", hourCycle: "h23" }) >= 12) return;
  goToday = await goFile(true).catch(() => null);
  if (goToday && location.hash !== "#go") $("#main").insertAdjacentHTML("afterbegin", goBar());
}

