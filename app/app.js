/* The web app's pages. Every number comes from data/app.json (pipeline/app_data.py) or the map grids; nothing is forecast here. */
"use strict";
{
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
        return localStorage.getItem("sc-" + k);
      } catch {
        return null;
      }
    },
    set: (k, v) => {
      try {
        localStorage.setItem("sc-" + k, v);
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
    };
  let D,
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
    const m = (s || "").match(/^(.+?[.!?])(?:\s+|$)([\s\S]*)/);
    return m ? [m[1], m[2]] : [s || "", ""];
  };

  /* ---- shared pieces ---- */
  /* Every call still standing for a region, GO first and SKIP last, so an early SKIP can't hide a later GO. */
  const calls = (r) => [...(D.decisions[r] || [])].sort((a, b) => "GWS".indexOf(a.call[0]) - "GWS".indexOf(b.call[0]) || (a.from < b.from ? -1 : 1));
  const sign = (c) => `<span class="sign ${c ? esc(c.call) : "none"}">${c ? esc(c.call) : "No call"}</span>`;
  const range = (a, b) =>
    a === b ? `${wd(a)} ${md(a)}` : `${wd(a)} to ${wd(b)}, ${md(a)}–${day(a).getMonth() === day(b).getMonth() ? num(b) : md(b)}`;
  const code = (c) => D.sites[c]?.name || c;
  function callText(r, c) {
    const s = D.regions[r].sites
      .flatMap((x) => D.sites[x].calls.map((k) => ({ x, ...k })))
      .sort((a, b) => (a.first < b.first ? -1 : a.first > b.first ? 1 : b.ml - a.ml));
    /* An amount goes beside a call only if it is for the same days (reports run to the morning after), and the same resort if one is named. */
    const top = c ? s.find((k) => (!c.site || k.x === c.site) && k.last >= c.from && k.first <= plus(c.to || c.from, 1)) : s[0];
    const amt = top
      ? `${code(top.x)}: most likely ${g(top.ml)}", ${g(top.lo)}–${g(top.hi)}" for the ${top.dates}${top.issued !== D.issued ? ` (${wd(top.issued)}'s call)` : ""}`
      : "No snow range logged";
    return c
      ? [
          `${c.site ? code(c.site) : "Every resort"}, ${c.best ? range(c.best, c.best) : range(c.from, c.to || c.from)}`,
          `${amt}. ${c.conf[0].toUpperCase() + c.conf.slice(1)} confidence.`,
        ]
      : [s.length ? "Watching the numbers only" : "Nothing in play", amt + "."];
  }
  const ramp = (p) =>
    p == null
      ? ""
      : `background:color-mix(in oklab, var(--indigo) ${Math.round(p * 0.9)}%, light-dark(#efedf6,#252134));color:${p > 55 ? "light-dark(#fff,#13111c)" : "inherit"}`;
  function wetGrid(rowsOf) {
    const days = Array.from({ length: 15 }, (_, i) => plus(D.today, i));
    return `<div class="scroll"><div class="grid" style="grid-template-columns:minmax(96px,1.6fr) repeat(15,minmax(38px,1fr))"><span class="r"></span>${days.map((d) => `<span class="d ${[0, 6].includes(day(d).getDay()) ? "we" : ""}">${wd(d)}<br>${num(d)}</span>`).join("")}${rowsOf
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

  function flowMap(id, names) {
    let layer = names[0],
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
        want = Date.now(); // the time to show on the first draw and after a change of layer; then the slider's number counts
      const draw = async () => {
        if (busy) {
          again = true;
          return;
        }
        busy = true;
        try {
          const track = layer === "track";
          now = await (track ? drawTrack(cv, view, +sl.value, want) : drawFlow(cv, layer, +sl.value, want));
          sl.max = now.count - 1;
          sl.disabled = false;
          /* Unless something was tapped while this was drawing: then its own time or slider number goes next. */
          if (!again) {
            want = null;
            sl.value = now.k;
          }
          const t = now.time,
            h = now.hour;
          wh.innerHTML = `${track ? "6 hours to " : ""}${mt(t, { weekday: track ? "short" : "long", month: "short", day: "numeric" })}, ${mt(t, { hour: "numeric" })}<small>${h ? `${h < 24 ? `${h} hours` : h === 24 ? "1 day" : `${g(h / 24)} days`} after the ${mt(now.run, { weekday: "short", hour: "numeric" })} run` : "Start of the run"}. Mountain Time</small>`;
          const L = LAYERS[layer],
            key = (stops, names) => stops.map((s, i) => `<span><i style="background:${s[1] || "var(--line)"}"></i>${names[i]}</span>`).join("");
          el.querySelector(".key").innerHTML = track
            ? key(
                SNOWY,
                SNOWY.map((s, i) => (i ? s[0] : "Snow") + (i ? '"' : "")),
              )
            : key(L.stops, L.key);
          el.querySelector(".key.rain").innerHTML = track
            ? key(
                RAINY,
                RAINY.map((s, i) => (i ? s[0] + '"' : "Rain")),
              )
            : "";
          el.querySelector(".views").hidden = !track;
          el.querySelector(".says").textContent = L.says;
          sl.setAttribute("aria-valuetext", wh.textContent);
        } catch (e) {
          wh.textContent = "This map didn't load";
          console.error(e);
        }
        busy = false;
        if (again) {
          again = false;
          draw();
        }
      };
      const stop = () => {
        clearInterval(timer);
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
            layer = b.dataset.layer;
            want = now ? +now.time : Date.now();
            el.querySelectorAll("[data-layer]").forEach((x) => x.setAttribute("aria-pressed", x === b));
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
      cv.onpointerleave = hide;
      draws.push(draw);
      draw();
    });
    return `<div id="${id}"><div class="chips scroll">${chips(
      "layer",
      names.map((k) => [k, LAYERS[k]]),
      layer,
    )}</div><div class="map"><canvas role="img" aria-label="Weather map from the European model; the words below it say what it shows"></canvas><div class="when"></div></div>
    <div class="play"><button class="btn go">Play</button><input type="range" min="0" max="30" value="0" disabled aria-label="Forecast time"></div><div class="chips views" hidden>${chips("view", Object.entries(VIEWS), view)}</div><div class="key"></div><div class="key rain"></div><p class="small says" style="border:0;padding:8px 0 0"></p></div>`;
  }

  /* ---- pages ---- */
  function today() {
    const b = D.brief,
      [head, rest] = sentence((b.pmLead || b.lead).replace(/\*\*/g, "").trim()),
      more = rest;
    const R = Object.keys(D.regions)
      .flatMap((r) =>
        (calls(r).length ? calls(r) : [undefined]).map((c) => {
          const [a, b] = callText(r, c);
          return `<a href="#${r}">${sign(c)}<span><b>${esc(D.regions[r].name)}: ${esc(a)}</b><small>${esc(b)}</small></span></a>`;
        }),
      )
      .join("");
    return `<section class="band hero"><div><h1>${esc(head)}</h1><p class="sub">From the brief of ${wd(b.day)} ${md(b.day)}${b.pmLead ? ", afternoon update" : ""}. <a href="${esc(b.url)}">Read all of it</a></p>${more ? `<p>${esc(more)}</p>` : ""}<div class="calls">${R}</div></div>
    <div>${flowMap("flow-s", ["track", "shape"])}</div></section>
  <section class="band panel"><h2>Which days have snow in the models</h2><p class="sub">Average share of members, across five ensembles, with 0.04" or more of water that day (1 mm). It is about timing. It does not say how much.</p>${wetGrid(["CLN", "JHRV", "CABTP", "SMASS", "STORM"].map((c) => [D.sites[c].name, siteWet(c)]))}</section>
  <section class="band two md"><div><h2>On the radar</h2><br>${markdown(b.radar)}</div><div><h2>The big picture</h2><br>${markdown(b.picture)}</div></section>`;
  }
  function outlook() {
    const E = D.experts.big || [];
    return `<section class="band"><h1>The next 15 days</h1><p class="sub">European model. The storm track is one high-resolution run; the other maps are the average or spread of its 51-member ensemble.</p>${flowMap("flow-b", ["track", "shape", "wet", "jet", "spread"])}</section>
  <section class="band panel"><h2>Snow days, model by model</h2><p class="sub">Share of each ensemble's members with 0.04" or more of water that day. When all five are dark, the day is likely to have snow. Past day 7, look for a run of shaded days, not a single one.</p>
    ${[
      ["CLN", "Alta"],
      ["JHRV", "Jackson Hole"],
      ["CABTP", "Winter Park"],
    ]
      .map(
        ([c, n]) =>
          `<div class="block"><h3>${n}</h3>${wetGrid(Object.entries(D.sites[c].wet || {}).map(([m, v]) => [m, (d) => (v[d] == null ? [null] : [v[d], `${v[d]}% of members`])]))}</div>`,
      )
      .join("")}</section>
  <section class="band two"><div class="md"><h2>What our brief says</h2><br>${markdown(D.brief.picture)}</div><div><h2>What the national centers say</h2><br>${says(E)}</div></section>`;
  }
  const says = (list) =>
    list.length
      ? list
          .map(
            (x) =>
              `<div class="says"><h3>${esc(x.who)}<span>${x.exact ? "" : "read "}${mt(x.posted, { weekday: "short", hour: "numeric", minute: "2-digit" })}</span></h3>${x.says.map((s) => `<p>${esc(s)}</p>`).join("")}<p><a href="${esc(x.url)}">Open the original</a></p></div>`,
          )
          .join("")
      : `<p class="sub">Nothing logged in the last 48 hours.</p>`;

  function card(c, k) {
    const s = D.sites[c],
      max = Math.max(24, ...D.regions[regionOf(c)].sites.flatMap((x) => D.sites[x].calls.map((y) => y.hi))) * 1.04,
      p = (v) => Math.max(0, Math.min(100, (100 * v) / max)),
      n = (day(k.last) - day(k.first)) / 864e5 + 1,
      mark = s.rarity[n <= 3 ? "3-day" : n <= 5 ? "5-day" : "7-day"];
    const ch = k.change,
      by = !ch
        ? "First call for these mornings"
        : ch.by === 0
          ? `No change since ${ch.since || (k.issued === D.issued ? "yesterday" : "the day before")}`
          : `${ch.by > 0 ? "Up" : "Down"} ${g(Math.abs(ch.by))}" since ${ch.since || (k.issued === D.issued ? "yesterday" : "the day before")}`;
    const got = s.fell.days.filter((x) => x.in != null && x.d >= k.first && x.d <= k.last),
      soFar = got.length ? ` <strong>Reported so far: ${g(got.reduce((t, x) => t + x.in, 0))}"</strong> (${got.length} of ${n} mornings).` : "";
    const falls = D.timing
      .filter((t) => t.site === c && t.day >= k.first && t.day <= k.last)
      .map((t) => {
        const part = ["before first chair", "lifts running", "after close"].map((n, i) => `<div><b>${g(t.inches[i])}"</b>${n}</div>`);
        return `<p class="small" style="margin:12px 0 0">When it falls, ${wd(t.day)} ${md(t.day)} (rough, about 9 am to 4 pm for the lifts)</p><div class="odds falls">${part.join("")}</div>`;
      })
      .join("");
    return `<article class="card"><div class="top"><div><h3>${esc(s.name)}</h3><span class="small">${esc(s.fell.stake)}, ${s.fell.ft.toLocaleString("en-US")} ft</span></div><div class="big">${g(k.ml)}"<small>most likely</small></div></div>
  <div class="rng" role="img" aria-label="Range ${g(k.lo)} to ${g(k.hi)} inches, most likely ${g(k.ml)}"><i class="ax"></i><i class="w" style="left:${p(k.lo)}%;width:${p(k.hi) - p(k.lo)}%"></i>${k.band ? `<i class="b" style="left:${p(k.band[0])}%;width:${p(k.band[1]) - p(k.band[0])}%"></i>` : ""}<i class="m" style="left:${p(k.ml)}%"></i><em style="left:${p(k.lo)}%">${g(k.lo)}"</em><em style="left:${p(k.hi)}%">${g(k.hi)}"</em></div>
  ${falls}
  ${k.odds.length ? `<div class="odds">${k.odds.map(([t, q]) => `<div style="--p:${q * 100}%"><b>${Math.round(q * 100)}%</b>${t}" or more</div>`).join("")}</div>` : ""}
  <p class="trend">${soFar} ${k.issued !== D.issued ? `This is ${wd(k.issued)}'s call; the storm is under way. ` : ""}${k.band ? `Likely ${k.band[0]}–${k.band[1]}". ` : ""}${esc(by)}.${k.trend.length > 1 ? ` Calls so far: ${k.trend.map((t) => `${wd(t.day)}${t.pm ? " pm" : ""} ${g(t.ml)}"`).join(", ")}.` : ""}${k.alone ? ` ${wd(k.alone.day)}'s report alone: ${g(k.alone.lo)}–${g(k.alone.hi)}", most likely ${g(k.alone.ml)}".` : ""}${mark ? ` A notable ${n <= 3 ? 3 : n <= 5 ? 5 : 7}-day storm at the resort is ${g(mark.notable)}" or more.` : ""}</p></article>`;
  }
  const regionOf = (c) => Object.keys(D.regions).find((r) => D.regions[r].sites.includes(c));

  function state(r) {
    const R = D.regions[r],
      [c, ...more] = calls(r),
      [a, b] = callText(r, c),
      w = D.brief.regions[r],
      sites = R.sites.filter((x) => x !== "GTFM");
    const cards = sites
      .flatMap((x) => D.sites[x].calls.map((k) => [x, k]))
      .sort((p, q) => (p[1].first < q[1].first ? -1 : p[1].first > q[1].first ? 1 : (q[0] === c?.site) - (p[0] === c?.site) || q[1].ml - p[1].ml));
    /* One row per storm window, so resorts sit side by side (a phone swipes each row). */
    const storms = [];
    for (const [x, k] of cards) {
      const id = k.first + k.last;
      (storms.find((q) => q.id === id) || storms[storms.push({ id, k, list: [] }) - 1]).list.push(card(x, k));
    }
    setTimeout(() => {
      snowMap(r);
      resort(r, sites.includes(store.get(r)) ? store.get(r) : c?.site || sites[0]);
    });
    return `<section class="band"><div class="row" style="gap:16px;align-items:flex-start;flex-wrap:nowrap">${sign(c)}<div><h1>${esc(R.name)}</h1><p class="sub" style="margin-bottom:0"><strong>${esc(a)}.</strong> ${esc(b)}</p></div></div>
    ${
      more.length
        ? `<div class="calls">${more
            .map((x) => [x, callText(r, x)])
            .map(([x, [p, q]]) => `<div>${sign(x)}<span><b>${esc(p)}</b><small>${esc(q)}</small></span></div>`)
            .join("")}</div>`
        : ""
    }
    ${cards.length ? storms.map((q) => `<h2 class="storm">${esc(q.k.head)} <small>${esc(q.k.dates)}</small></h2><div class="cards" tabindex="0" role="group" aria-label="${esc(q.k.head)}, by resort">${q.list.join("")}</div>`).join("") + `<p class="small" style="margin-top:12px">Our forecast, from the brief of ${wd(D.issued)} ${md(D.issued)} unless the card names an earlier day. The pale bar is the range, the dark bar the likely part, the pink line the most likely. Odds are estimates.</p>` : `<p style="margin-top:18px">The brief has no snow range open for ${esc(R.name)} right now. The models are below.</p>`}</section>
  <section class="band panel"><h2>Where the snow falls</h2><p class="sub">Colors are the National Blend of Models (NBM), not our forecast. A number beside a resort is our most likely call. Yellow lines are the resort boundaries. Tap one morning, then a later one to add up everything between.</p><div id="snow"></div></section>
  <section class="band"><h2>Resort detail</h2><br><div class="tabs scroll" role="tablist">${R.sites.map((x) => `<button role="tab" data-site="${x}">${esc(D.sites[x].name)}</button>`).join("")}</div><div id="resort"></div></section>
  <section class="band panel two"><div class="md"><h2>What our brief says</h2>${w.pm ? `<br><h3>Afternoon update</h3>${markdown(w.pm)}<details><summary>This morning's section</summary>${markdown(w.am)}</details>` : "<br>" + markdown(w.am)}</div><div><h2>What the forecasters say</h2><p class="sub">Our short notes, newest first. The full posts are theirs.</p>${says(D.experts[r] || [])}</div></section>
  <section class="band"><h2>Go deeper</h2><ul class="links">${links(r)
    .map(([n, u]) => `<li><a href="${esc(u)}">${esc(n)}</a></li>`)
    .join("")}</ul></section>`;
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
        ["Cottonwood Canyons roads (UDOT)", "https://cottonwoodcanyons.udot.utah.gov"],
      ],
      wyoming: [
        ["OpenSnow: Jackson Hole Daily Snow", "https://opensnow.com/dailysnow/jacksonhole"],
        ["Avalanche forecast (BTAC)", "https://bridgertetonavalanchecenter.org"],
        ["Road conditions (WYDOT)", "https://www.wyoroad.info"],
        ["Jackson Hole mountain report", "https://www.jacksonhole.com/mountain-report"],
      ],
    }[r],
    ["WeatherModels", "https://weathermodels.com"],
    ["Utah Snow Ensemble charts", "https://weather.utah.edu"],
  ];

  const utahChart = (c) => `https://weather.utah.edu/index.php?runcode=${D.runs.utah[c].replace(/\D/g, "").slice(0, 10)}&t=ensgefsds&d=PL&r=${c}`;

  function snowMap(r) {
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
    let [a, b] = wins.length ? [wins[0].first, wins[0].last] : [f[0], f[Math.min(2, f.length - 1)]],
      half = true,
      close = true,
      map = null;
    el.innerHTML = `<div class="chips scroll days">${f.map((d) => `<button class="chip" data-d="${d}">${wd(d)}<small>${md(d)}</small></button>`).join("")}</div><div class="row" style="margin-bottom:12px">${wins.map((k) => `<button class="btn" data-a="${k.first}" data-b="${k.last}">Our call: ${md(k.first)}–${num(k.last)}</button>`).join("")}${f.length > 2 ? `<button class="btn" data-a="${f[0]}" data-b="${f[2]}">Next 3 mornings</button>` : ""}${f.length > 6 ? `<button class="btn" data-a="${f[0]}" data-b="${f[6]}">Next 7</button>` : ""}${r === "colorado" ? `<button class="btn" id="zoom">Whole state</button>` : ""}</div>
    <div class="snow"><div><div class="map"><canvas role="img" aria-label="Snowfall map from the National Blend of Models"></canvas><div class="when"></div></div><div class="key">${SNOW.map(([v, c]) => `<span><i style="background:${c}"></i>${v}"</span>`).join("")}</div></div><div id="same"></div></div>`;
    const cv = el.querySelector("canvas"),
      draw = async () => {
        el.querySelectorAll("[data-d]").forEach((x) => x.setAttribute("aria-pressed", x.dataset.d >= a && x.dataset.d <= b));
        const n = (day(b) - day(a)) / 864e5 + 1;
        el.querySelector(".when").innerHTML =
          `${n > 1 ? `${wd(a)} to ${wd(b)} morning reports` : `${wd(a)} morning report`}<small>5 am ${md(plus(a, -1))} to 5 am ${md(b)}. NBM run ${mt(D.snow[r].run, { weekday: "short", hour: "numeric" })}</small>`;
        const ours = Object.fromEntries(sites.flatMap((s) => s.calls.filter((k) => k.first === a && k.last === b).map((k) => [s.code, k])));
        try {
          map = await drawSnow(cv, r, a, b, ours, sites, close);
          el.querySelector("#same").innerHTML = sameMornings(sites, ours, a, b, map);
        } catch (e) {
          el.querySelector(".when").textContent = "The snow map didn't load";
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
        z.textContent = close ? "Whole state" : "Our resorts";
        draw();
      };
    cv.onpointermove = (e) => {
      const q = cv.getBoundingClientRect(),
        v = map?.read(e.clientX - q.left, e.clientY - q.top);
      v === v && v != null ? show(e, `<b>${v < 0.1 ? "No snow" : v.toFixed(1) + '"'}</b>NBM`) : hide();
    };
    cv.onpointerleave = hide;
    draws.push(draw);
    draw();
  }

  /* Every model added up over the mornings picked on the map. A total needs every morning in it, or it shows a dash. */
  function sameMornings(sites, ours, a, b, map) {
    const n = (day(b) - day(a)) / 864e5 + 1,
      sum = (s, k) => {
        const v = s.mornings.filter((m) => m.d >= a && m.d <= b && m[k] != null);
        return v.length === n ? inch(v.reduce((t, m) => t + m[k], 0)) : "–";
      },
      fam = (s, k) => {
        const p = s.cum?.[k]?.[plus(a, -1)],
          q = s.cum?.[k]?.[b];
        return p && q ? (p[1] || q[1] ? "≈" : "") + inch(Math.max(0, q[0] - p[0])) : "–";
      };
    const rows = sites
        .map((s) => ({ s, us: ours[s.code], nbm: map.at(s), v: [inch(map.at(s)), sum(s, "nws"), fam(s, "ecmwf"), fam(s, "gefs")] }))
        .sort((p, q) => q.nbm - p.nbm),
      any = rows.some((x) => x.us);
    return `<h3>Same mornings, every model</h3><div class="scroll"><table class="tbl"><thead><tr><th>Inches</th>${any ? `<th class="n">Our call</th>` : ""}<th class="n">NBM</th><th class="n">NWS</th><th class="n">European</th><th class="n">American</th></tr></thead><tbody>${rows.map((x) => `<tr><td>${esc(x.s.name)}</td>${any ? `<td class="n" style="white-space:nowrap"><strong>${x.us ? `${g(x.us.lo)}–${g(x.us.hi)}` : "–"}</strong></td>` : ""}${x.v.map((v) => `<td class="n">${v}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
    <p class="small">European and American are the averages of the members on the Utah Snow Ensemble charts. ≈ means the two lines overlap on the chart, so each number is good to about an inch. A dash means that model has no usable number for those mornings.</p>`;
  }

  /* ---- one resort ---- */
  const SERIES = [
    ["nbm", "NBM", (x, y) => `<circle cx="${x}" cy="${y}" r="5"/>`],
    ["nws", "NWS forecast grid", (x, y) => `<rect x="${x - 4.5}" y="${y - 4.5}" width="9" height="9"/>`],
    ["ecmwf", "European members (Utah chart)", (x, y) => `<path d="M${x} ${y - 6.5}l6.5 6.5-6.5 6.5-6.5-6.5z"/>`],
    ["gefs", "American members (Utah chart)", (x, y) => `<path d="M${x} ${y - 6}l6 11h-12z"/>`],
  ];
  const mark = (k, x, y) => {
    const s = SERIES.find((s) => s[0] === k);
    return `<g fill="var(--${k})" stroke="var(--bg)" stroke-width="1.5">${s[2](x, y)}</g>`;
  };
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
    const M = s.mornings.filter((m) => SERIES.some(([k]) => m[k] != null)),
      used = SERIES.filter(([k]) => M.some((m) => m[k] != null));
    const steps = (s.steps || []).filter((x) => Date.parse(x.t) > Date.now() - 6 * 36e5).slice(0, 22),
      noon = (x) => (D.sites[x]?.flow || []).filter((q) => new Date(q.t).getUTCHours() === 18),
      stand = noon(c).length < 8 ? { CABTP: "STORM", SCEC2: "SMASS", CO070: "SMASS" }[c] : null,
      flow = noon(stand || c);
    const F = s.fell,
      total = F.days.reduce((a, x) => a + (x.in || 0), 0);
    el.innerHTML = `<div class="two"><div><h3>Models by morning report</h3><p class="small">New snow in the 24 hours to each morning. A wide gap between marks means the models disagree.${D.runs.utah?.[c] && M.some((m) => m.one) ? " Where the European and American lines overlap on the Utah chart, one triangle stands for both." : ""}${s.proxy ? ` The Utah chart is for ${esc(s.proxy)}, a few miles away.` : ""}</p><div class="legend">${used.map(([k, n]) => `<span><svg viewBox="0 0 14 14">${mark(k, 7, 7)}</svg>${n}</span>`).join("")}</div>${M.length ? `<svg id="models" height="250"></svg>` : "<p>No current model numbers.</p>"}
      <details><summary>Show the numbers</summary><div class="scroll"><table class="tbl"><thead><tr><th>Morning</th>${used.map(([, n]) => `<th class="n">${n.replace(/ \(.+| forecast grid| members/g, "")}</th>`).join("")}<th class="n">Low / high</th><th class="n">Gust</th></tr></thead><tbody>${M.map((m) => `<tr><td>${wd(m.d)} ${md(m.d)}</td>${used.map(([k]) => `<td class="n">${m[k] == null ? "–" : (m.about && (k === "gefs" || k === "ecmwf") ? "≈" : "") + m[k].toFixed(1) + '"'}</td>`).join("")}<td class="n">${m.lo ?? "–"} / ${m.hi ?? "–"}°</td><td class="n">${m.gust ?? "–"} mph</td></tr>`).join("")}</tbody></table></div><p class="small">Low, high and gust are the NBM's, for the 24 hours before that morning.</p></details></div>
    <div><h3>Hour by hour, short range</h3>${s.hourly?.length ? `<p class="small">Average of the short-range (RRFS) ensemble, run of ${mt(D.runs.rrfs[c], { weekday: "short", hour: "numeric" })}. Shaded: lifts running, about 9 am to 4 pm.${s.proxy ? ` Read at ${esc(s.proxy)}, a few miles away.` : ""}</p><svg id="hours" height="250"></svg><p id="split" class="small"></p>` : `<p class="small">${c === "GTFM" ? "We don't fetch the short-range ensemble for Targhee." : "No checked run in the last 36 hours."}</p>`}</div></div>
  <div class="block"><h3>Weather on the mountain</h3><p class="small">NWS ${esc(D.runs.nws?.[c]?.office)} forecast grid${D.runs.nws?.[c]?.ft ? `, at ${D.runs.nws[c].ft.toLocaleString("en-US")} ft` : ""}. Each column is the 6 hours from the time shown.</p>${
    steps.length
      ? `<div class="scroll"><div class="grid" style="grid-template-columns:72px repeat(${steps.length},minmax(70px,1fr));min-width:${72 + 73 * steps.length}px"><span class="r"></span>${steps.map((x) => `<span class="d ${mtHour(x.t) === 5 ? "we" : ""}">${mt(x.t, { weekday: "short" })}<br>${mt(x.t, { hour: "numeric" })}</span>`).join("")}
      <span class="r">Snow</span>${steps
        .map((x) => {
          const k = SNOW.filter((q) => q[0] <= x.snow).at(-1);
          return `<span style="${k ? `background:${k[1]};color:${k[0] >= 4 && k[0] <= 12 ? "#fff" : "#17132b"};font-weight:700` : ""}">${x.snow == null ? "–" : x.snow ? x.snow.toFixed(1) + '"' : "0"}</span>`;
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
  <div class="block"><h3>Wind aloft, day by day</h3><p class="small">European ensemble near 10,000 ft (700 mb) at 11 am: the letters say where it comes from, the arrow where it goes. It is the regional flow, not a summit reading.${stand ? ` The model's ground is higher than this level at ${esc(s.name)}, so this is read at ${esc(D.sites[stand].name)}.` : ""}</p>${flow.length ? `<div class="scroll"><div class="grid" style="grid-template-columns:72px repeat(${flow.length},minmax(48px,1fr))"><span class="r"></span>${flow.map((x) => `<span class="d ${[0, 6].includes(day(mtDay(x.t)).getDay()) ? "we" : ""}">${wd(mtDay(x.t))}<br>${num(mtDay(x.t))}</span>`).join("")}<span class="r">From</span>${flow.map((x) => `<span data-tip="${esc(`<b>${comp(x.dir)}</b>${Math.round(x.agree * 100)}% agreement between members`)}" style="${x.agree < 0.7 ? "opacity:.45" : ""}">${arrow(x.dir)}<br>${comp(x.dir)}</span>`).join("")}<span class="r">Speed</span>${flow.map((x) => `<span style="${ramp(Math.min(100, x.kt[1] * 2))}">${x.kt[1]} kt</span>`).join("")}<span class="r">Temp</span>${flow.map((x) => `<span>${Math.round(x.c[1])} °C</span>`).join("")}</div></div><p class="small">Faded arrows: the members don't agree on the direction.</p>` : "<p>No current run.</p>"}</div>
  <div class="block"><h3>What fell</h3><p class="small">Reported each morning at the ${esc(F.stake)} stake.${F.base ? ` Base ${g(F.base)}"${F.open ? `, ${g(F.open)}% open` : ""} on ${md(F.asOf)}.` : ""} ${g(total)}" over the last ${F.days.length} reports.</p><svg id="fell" height="130"></svg></div>
  <ul class="links">${D.runs.utah?.[c] ? `<li><a href="${esc(utahChart(c))}">${esc(s.name)} on the Utah Snow Ensemble</a></li>` : ""}<li><a href="https://opensnow.com/location/${{ SCEC2: "arapahoebasin", CABTP: "winterpark", CO070: "copper", SMASS: "snowmass", STORM: "steamboat", CLN: "alta", JHRV: "jacksonhole", GTFM: "grandtarghee" }[c]}/snow-summary">${esc(s.name)} on OpenSnow</a></li><li><a href="https://forecast.weather.gov/MapClick.php?lat=${s.lat}&amp;lon=${s.lon}">${esc(s.name)} on weather.gov</a></li></ul>`;
    const charts = () => {
      models(M, used);
      if (s.hourly?.length) hours(s.hourly);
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
  function models(M, used) {
    const el = $("#models");
    if (!el || !M.length) return;
    const W = el.clientWidth,
      H = 200,
      top = 12,
      x0 = 30,
      sc = scale(M.flatMap((m) => used.map(([k]) => m[k] ?? 0))),
      w = (W - x0) / M.length,
      Y = (v) => H - (H * v) / sc[0];
    el.innerHTML = `<g transform="translate(0 ${top})">${axis(W, H, sc, x0)}${M.map((m, i) => {
      const x = x0 + w * (i + 0.5),
        v = used.filter(([k]) => m[k] != null && !(k === "ecmwf" && m.one)),
        n = v.map(([k]) => m[k]);
      return `<g data-tip="${esc(`<b>${wd(m.d)} ${md(m.d)} report</b>${v.map(([k, l]) => `${k === "gefs" && m.one ? "European and American (lines overlap)" : l}: ${m.about && (k === "gefs" || k === "ecmwf") ? "≈" : ""}${m[k].toFixed(1)}"`).join("<br>")}`)}"><rect x="${x - w / 2}" y="0" width="${w}" height="${H + 34}" fill="transparent"/><line x1="${x}" x2="${x}" y1="${Y(Math.max(...n))}" y2="${Y(Math.min(...n))}" stroke="var(--soft)" stroke-width="6" stroke-linecap="round"/>${v.map(([k]) => mark(k, x, Y(m[k]))).join("")}<text x="${x}" y="${H + 18}" text-anchor="middle">${w < 34 ? wd(m.d)[0] : wd(m.d)}</text><text x="${x}" y="${H + 34}" text-anchor="middle">${num(m.d)}</text></g>`;
    }).join("")}</g>`;
  }
  function hours(h) {
    const el = $("#hours"),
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
        return `<g data-tip="${esc(`<b>${mt(+new Date(x.t) - 36e5)} to ${mt(x.t, { hour: "numeric" })}</b>${x.in.toFixed(2)}" this hour<br>${sum.toFixed(1)}" since the run started`)}"><rect x="${x0 + w * i}" y="0" width="${w}" height="${H}" fill="transparent"/><rect x="${x0 + w * i + 0.75}" y="${H - y}" width="${Math.max(1, w - 1.5)}" height="${y}" rx="1.5" fill="var(--indigo)"/></g>${q === 0 || q === 12 ? `<text x="${x0 + w * (i + 1)}" y="${H + 18}" text-anchor="middle">${q ? "noon" : "12 am"}</text>${q ? `<text class="v" x="${x0 + w * (i + 1)}" y="${H + 34}" text-anchor="middle">${mt(x.t, { weekday: "short" })}</text>` : ""}` : ""}`;
      })
      .join("")}</g>`;
    const parts = {};
    for (const x of h) {
      const e = +new Date(x.t) - 1,
        q = mtHour(e),
        d = mtDay(e),
        k = q >= 9 && q < 16 ? [d, 1] : [q >= 16 ? plus(d, 1) : d, 0];
      const id = k.join("|");
      (parts[id] ||= { d: k[0], lift: k[1], v: 0, n: 0, from: mt(e + 1 - 36e5, { hour: "numeric" }).toLowerCase() }).v += x.in;
      parts[id].last = mtHour(+new Date(x.t));
      parts[id].n++;
    }
    $("#split").textContent =
      Object.values(parts)
        /* only up to a real first chair or last chair; a night the run starts inside says from when */
        .filter((p) => p.v >= 0.3 && (p.lift ? p.n === 7 : p.last === 9 && p.n >= 6))
        .map((p) =>
          p.lift ? `${wd(p.d)} with lifts running: ${p.v.toFixed(1)}"` : `Before ${wd(p.d)}'s first chair (from ${p.from}): ${p.v.toFixed(1)}"`,
        )
        .join(". ") + ".";
    if ($("#split").textContent === ".") $("#split").textContent = 'Under 0.3" in any night or ski day this run covers.';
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
        return `<rect x="${w * i + 3}" y="${H - h}" width="${w - 6}" height="${h}" rx="3" fill="var(--indigo)"/><text class="v" x="${w * (i + 0.5)}" y="${H - h - 5}" text-anchor="middle">${x.in == null ? "–" : g(x.in)}</text><text x="${w * (i + 0.5)}" y="${H + 17}" text-anchor="middle">${w < 56 ? num(x.d) : wd(x.d) + " " + num(x.d)}</text>`;
      })
      .join("")}<line x1="0" x2="${W}" y1="${H}" y2="${H}" stroke="var(--line)"/></g>`;
  }

  /* ---- start ---- */
  const PAGES = { today, outlook, colorado: () => state("colorado"), utah: () => state("utah"), wyoming: () => state("wyoming") };
  function route() {
    const p = location.hash.slice(1) in PAGES ? location.hash.slice(1) : "today";
    draws = [];
    hide();
    $("#main").innerHTML = PAGES[p]();
    document.title = p === "today" ? "Storm Chaser" : `${p === "outlook" ? "Long range" : D.regions[p].name} | Storm Chaser`;
    document.querySelectorAll("#nav a").forEach((a) => {
      if (a.hash === "#" + p) {
        a.setAttribute("aria-current", "page");
        a.scrollIntoView({ block: "nearest", inline: "center" });
      } else a.removeAttribute("aria-current");
    });
    scrollTo(0, 0);
  }
  addEventListener("pointerover", (e) => {
    const t = e.target.closest?.("[data-tip]");
    if (t) show(e, t.dataset.tip);
    else if (!e.target.closest?.("canvas")) hide();
  });
  addEventListener("scroll", hide, { passive: true });
  let wide = innerWidth,
    later = 0;
  const redraw = () => {
    draws.forEach((f) => f());
    $("#resort")?.draw?.();
  };
  addEventListener("resize", () => {
    if (innerWidth === wide) return;
    wide = innerWidth;
    clearTimeout(later);
    later = setTimeout(redraw, 150);
  });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", redraw);
  const themed = new MutationObserver(redraw);
  themed.observe(document.documentElement, { attributeFilter: ["data-theme"] });
  (async () => {
    try {
      const [d, f] = await Promise.all([getJSON("data/app.json"), getJSON("data/flow.json").catch(() => null)]);
      D = d;
      D.flow = f || { run: d.made };
      D.snow = d.snow || {};
      const old = (Date.now() - Date.parse(D.made)) / 36e5;
      $("#asof").textContent = `Updated ${mt(D.made, { weekday: "short", hour: "numeric", minute: "2-digit" })}`;
      if (old > 8) {
        $("#stale").hidden = false;
        $("#stale").textContent = `This page was last updated ${ago(D.made)}. Check the brief before you drive.`;
      }
      const run = (n, t) => (t ? `${n} ${mt(t, { weekday: "short", hour: "numeric" })}` : null),
        R = D.runs;
      $("#foot").innerHTML =
        `<p>Runs shown (start time, Mountain): ${[run("European ensemble", R.ens?.European), run("flow maps", f?.run), run("storm track", D.track), run("NBM", R.nbm?.run), run("Utah Snow Ensemble", R.utah?.JHRV || R.utah?.CLN), run("short-range ensemble", R.rrfs?.JHRV || R.rrfs?.CLN)].filter(Boolean).join(", ")}.${D.problems.length ? ` Missing right now: ${D.problems.map((p) => esc(p.what)).join(", ")}.` : ""}</p>
      <p>Storm track and flow maps: ECMWF open data (CC BY 4.0), changed by us: averaged or smoothed, cropped and drawn. Normals: NOAA PSL. Snow map: NOAA National Blend of Models. Ensembles: Open-Meteo (CC BY 4.0). Utah Snow Ensemble and the hourly chart: University of Utah. Terrain: AWS Terrain Tiles. Lines: Natural Earth. Resort boundaries: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>, via OpenSkiMap.</p><p>A personal forecast, not an avalanche or road-safety product.</p>`;
      addEventListener("hashchange", route);
      document.addEventListener("visibilitychange", async () => {
        if (document.hidden || Date.now() - Date.parse(D.made) < 36e5) return;
        const now = await fetch("data/app.json", { cache: "no-cache" })
          .then((r) => r.json())
          .catch(() => D);
        if (now.made !== D.made) location.reload();
      });
      document.fonts?.ready.then(redraw);
      route();
    } catch (e) {
      console.error(e);
      $("#main").innerHTML =
        `<p class="loading">The forecast didn't load. <a href="https://github.com/tefla1337/Storm-chaser/tree/main/live/briefs">Read the brief on GitHub</a>.</p>`;
    }
  })();
}
