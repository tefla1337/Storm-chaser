/* "How it works": the drawing tools its pages share (flow charts, before and after, bars, lines, the odds calculator). The words and numbers are in howtext.js, each dated there.
   Nothing here makes a forecast. Charts of our own record read season.json, so they keep up by themselves; everything else is a dated, saved result. */
"use strict";
const HOWDRAW = (() => {
  const u = (x) => String(x).replace(/"/g, "&quot;");
  let ids = 0;
  const id = (p) => `h-${p}${++ids}`;
  /* a figure: its title says what it shows, the note says where it is from */
  const fig = (title, body, { sub = "", note = "", cls = "" } = {}) => `<figure class="h-fig ${cls}"><figcaption><h3>${title}</h3>${sub ? `<p>${sub}</p>` : ""}</figcaption>${body}${note ? `<p class="small">${note}</p>` : ""}</figure>`;
  const key = (list) => `<p class="h-key">${list.map(([c, t, k = ""]) => `<span><i class="${k}" style="--k:${c}"></i>${t}</span>`).join("")}</p>`;

  /* ---- flow charts. cols: [title, [node, ...]]; node: [id, name, words, kind]; wires: "a>b" or "a>b:yes". The lines are measured from the boxes, so words may wrap as they like.
     On a narrow screen the stages stack and one arrow leads to the next; a box reached by an answer says which. */
  const FLOWS = {};
  function flow(cols, wires, label) {
    const at = id("flow"),
      W = wires.map((w) => /^(\w+)>(\w+)(?::(.+))?$/.exec(w).slice(1));
    FLOWS[at] = W;
    const order = cols.map(([, N]) => N.map((x) => x[0])),
      place = (n) => order.findIndex((x) => x.includes(n)),
      says = (n) => [...new Set(W.filter((w) => w[1] === n && w[2] && place(w[0]) <= place(n)).map((w) => w[2]))].join(" or "); // the answer that leads to a box is said in it
    draws.push(() => wire(at));
    return `<div class="h-flow" id="${at}" role="group" aria-label="${u(label)}" style="--n:${cols.length}"><svg aria-hidden="true"></svg>${cols
      .map(([t, N]) => `<div class="h-stage"><h4>${t}</h4>${N.map(([n, name, words, kind = ""]) => `<div class="h-node ${kind}" data-n="${n}" tabindex="0">${says(n) ? `<em>${says(n)}</em>` : ""}<b>${name}</b>${words ? `<span>${words}</span>` : ""}</div>`).join("")}</div>`)
      .join("")}</div>`;
  }
  function wire(at) {
    const el = document.getElementById(at);
    if (!el) return;
    const svg = el.querySelector("svg"),
      box = el.getBoundingClientRect();
    if (getComputedStyle(svg).display === "none") return;
    const r = (n) => {
      const b = el.querySelector(`[data-n="${n}"]`).getBoundingClientRect();
      return { l: b.left - box.left, r: b.right - box.left, t: b.top - box.top, b: b.bottom - box.top, x: (b.left + b.right) / 2 - box.left, y: (b.top + b.bottom) / 2 - box.top };
    };
    const H = box.height,
      into = {},
      out = {};
    const seat = (m, n, b, all) => {
      const k = (m[n] = (m[n] || 0) + 1);
      return b.y + (k - (all + 1) / 2) * Math.min(13, (b.b - b.t - 14) / Math.max(1, all));
    };
    const W = FLOWS[at],
      stage = (n) => [...el.querySelectorAll(".h-stage")].findIndex((c) => c.querySelector(`[data-n="${n}"]`)),
      at2 = (w) => stage(w[1]) - stage(w[0]),
      ins = (n) => W.filter((w) => w[1] === n && at2(w) === 1).length,
      outs = (n) => W.filter((w) => w[0] === n && at2(w) === 1).length;
    svg.setAttribute("viewBox", `0 0 ${box.width} ${H}`);
    const col = Object.fromEntries([...el.querySelectorAll(".h-stage")].flatMap((c, i) => [...c.querySelectorAll(".h-node")].map((n, k, all) => [n.dataset.n, { i, first: !k, last: k === all.length - 1 }])));
    svg.innerHTML = `<defs>${[["a", "#b98a70"], ["b", "#ffa877"]].map(([k, c]) => `<marker id="${at}-${k}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" orient="auto-start-reverse"><path d="M0 .8L7 4L0 7.2z" fill="${c}"/></marker>`).join("")}</defs>${W.map(([a, b]) => {
      const A = r(a),
        B = r(b),
        over = col[b].i - col[a].i;
      let d;
      if (over === 1) {
        const y1 = seat(out, a, A, outs(a)),
          y2 = seat(into, b, B, ins(b)),
          m = (B.l - A.r) * 0.55;
        d = `M${A.r} ${y1}C${A.r + m} ${y1} ${B.l - m} ${y2} ${B.l - 2} ${y2}`;
      } else if (!over) {
        const down = A.y < B.y;
        d = `M${A.x} ${down ? A.b : A.t}L${B.x} ${down ? B.t - 2 : B.b + 2}`;
      } else if (over > 1) {
        /* past a stage or two: over the top when both ends are their stage's first, else under */
        const top = col[a].first && col[b].first,
          y = top ? 34 : H - 7,
          k = top ? -1 : 1,
          y1 = top ? A.t : A.b,
          y2 = top ? B.t - 2 : B.b + 2;
        d = `M${A.x} ${y1}L${A.x} ${y - 12 * k}Q${A.x} ${y} ${A.x + 12} ${y}L${B.x - 12} ${y}Q${B.x} ${y} ${B.x} ${y - 12 * k}L${B.x} ${y2}`;
      } else {
        const x = B.l - 17,
          y = H - 7;
        d = `M${A.x} ${A.b}L${A.x} ${y - 12}Q${A.x} ${y} ${A.x - 12} ${y}L${x + 12} ${y}Q${x} ${y} ${x} ${y - 12}L${x} ${B.b - 4}Q${x} ${B.b - 14} ${x + 9} ${B.b - 14}L${B.l - 2} ${B.b - 14}`;
      }
      return `<path d="${d}" data-w="${a} ${b}" marker-end="url(#${at}-a)"/>`;
    }).join("")}`;
  }
  /* point at a box, or tab to it: everything that leads to it and everything that follows lights up */
  function trace(e) {
    const n = e.target.closest?.(".h-node"),
      el = (n || e.target).closest?.(".h-flow");
    document.querySelectorAll(".h-flow.lit").forEach((x) => (x === el && n) || (x.classList.remove("lit"), x.querySelectorAll(".on").forEach((y) => (y.classList.remove("on"), y.dataset.w && y.setAttribute("marker-end", `url(#${x.id}-a)`)))));
    if (!n) return;
    const W = FLOWS[el.id] || [],
      seen = new Set([n.dataset.n]),
      walk = (at, from, to) => W.filter((w) => w[from] === at && !seen.has(from + w[to])).forEach((w) => (seen.add(from + w[to]), walk(w[to], from, to)));
    walk(n.dataset.n, 0, 1);
    walk(n.dataset.n, 1, 0);
    const on = new Set([...seen].map((x) => x.replace(/^[01]/, "")));
    el.classList.add("lit");
    el.querySelectorAll(".h-node").forEach((x) => x.classList.toggle("on", on.has(x.dataset.n)));
    el.querySelectorAll("path[data-w]").forEach((p) => {
      const [a, b] = p.dataset.w.split(" ");
      p.classList.toggle("on", (a === n.dataset.n || seen.has("0" + a)) && seen.has("0" + b) || (b === n.dataset.n || seen.has("1" + b)) && seen.has("1" + a));
      p.setAttribute("marker-end", `url(#${el.id}-${p.classList.contains("on") ? "b" : "a"})`);
    });
  }
  document.addEventListener("pointerover", trace);
  document.addEventListener("focusin", trace);

  /* ---- before and after: a slider that works by touch, mouse and arrow keys ---- */
  const wipe = (a, b, la, lb, alt, w = 1200, h = 800) => `<div class="h-wipe" style="--at:50%;aspect-ratio:${w}/${h}"><img src="assets/how-${a}.webp" alt="${u(alt)}: ${u(la)}" loading="lazy" draggable="false"><img class="b" src="assets/how-${b}.webp" alt="${u(alt)}: ${u(lb)}" loading="lazy"><i></i><b>${la}</b><b class="r">${lb}</b><input type="range" min="0" max="100" value="50" aria-label="Slide between ${u(la)} and ${u(lb)}"></div>`;
  document.addEventListener("input", (e) => {
    if (e.target.closest(".h-wipe")) e.target.parentElement.style.setProperty("--at", `${e.target.value}%`);
    if (e.target.closest(".h-odds")) odds(e.target.closest(".h-odds"), e.target);
    if (e.target.matches(".h-find input")) find(e.target);
  });
  document.addEventListener("click", (e) => {
    const p = e.target.closest("[data-hpick]");
    if (p) {
      const box = p.closest(".h-pick");
      box.querySelectorAll("[data-hpick]").forEach((x) => x.setAttribute("aria-pressed", x === p));
      box.querySelectorAll("[data-hshow]").forEach((x) => (x.hidden = x.dataset.hshow !== p.dataset.hpick));
    }
    const f = e.target.closest("[data-hkind]");
    if (f) {
      const box = f.closest(".h-wall");
      box.querySelectorAll("[data-hkind]").forEach((x) => x.setAttribute("aria-pressed", x === f));
      box.querySelectorAll("[data-kind]").forEach((x) => (x.hidden = f.dataset.hkind !== "all" && x.dataset.kind !== f.dataset.hkind));
    }
    const c = e.target.closest("[data-hgo]");
    if (c) {
      document.querySelector('.h-wall [data-hkind="all"]')?.click();
      const to = document.getElementById(c.dataset.hgo);
      to.scrollIntoView({ block: "center" });
      to.focus({ preventScroll: true });
    }
  });
  /* several pictures of one place, one at a time */
  const pick = (list, alt) => `<div class="h-pick"><div class="chips">${list.map(([, t], i) => `<button class="chip" data-hpick="${i}" aria-pressed="${!i}">${t}</button>`).join("")}</div>${list.map(([f, t], i) => `<img src="assets/how-${f}.webp" alt="${u(alt)}, ${u(t)}" data-hshow="${i}" loading="lazy" ${i ? "hidden" : ""}>`).join("")}</div>`;

  /* ---- rows on one axis. rows: [name, small words, marks]; marks: {v} a bar from 0, {lo, hi} a span, {dot}; c a color, t the words at its end ---- */
  function rows(list, max, step, unit, { from = 0, line = null } = {}) {
    const p = (v) => `${(100 * (v - from)) / (max - from)}%`,
      ticks = Array.from({ length: Math.round((max - from) / step) + 1 }, (_, i) => from + i * step),
      f = (v) => `${+v.toFixed(2)}${unit}`;
    return `<div class="h-rows">${list
      .map(([name, small, marks]) => `<div class="h-row"><div class="h-name">${name}${small ? `<small>${small}</small>` : ""}</div><div class="h-plot">${ticks.map((t) => `<i class="t" style="left:${p(t)}"></i>`).join("")}${line ? `<i class="ln" style="left:${p(line[0])}"></i>` : ""}${marks
        .map((m) => {
          const tip = `data-tip="${esc(m.tip || `<b>${name}</b>${m.t || (m.v != null ? f(m.v) : m.dot != null ? f(m.dot) : `${f(m.lo)} to ${f(m.hi)}`)}`)}"`;
          if (m.v != null) return `<i class="hb" style="width:${p(m.v)};--k:${m.c}" ${tip}></i><span class="end" style="left:${p(m.v)}">${m.t ?? f(m.v)}</span>`;
          if (m.dot != null) return `<i class="dot2" style="left:${p(m.dot)};--k:${m.c}" ${tip}></i>`;
          return `<i class="span" style="left:${p(m.lo)};width:${(100 * (m.hi - m.lo)) / (max - from)}%;--k:${m.c}" ${tip}></i>${m.t ? `<span class="end" style="left:${p(m.hi)}">${m.t}</span>` : ""}`;
        })
        .join("")}</div></div>`)
      .join("")}<div class="h-row h-ax"><div class="h-name"></div><div class="h-plot">${ticks.map((t) => `<em style="left:${p(t)}">${f(t)}</em>`).join("")}${line ? `<em class="lab" style="left:${p(line[0])}">${line[1]}</em>` : ""}</div></div></div>`;
  }

  /* ---- squares to count ---- */
  const units = (groups) => `<div class="h-units">${groups.map(([n, of, c, t]) => `<div><p class="u">${Array.from({ length: of }, (_, i) => `<i style="${i < n ? `--k:${c}` : ""}" class="${i < n ? "on" : ""}"></i>`).join("")}</p><p>${t}</p></div>`).join("")}</div>`;

  /* ---- lines over named steps. series: [name, color, values, solid] ---- */
  function lines(steps, series, { lo, hi, by, unit = "", x = "", h = 330 }) {
    const at = id("lines");
    const draw = () => {
      const el = document.getElementById(at);
      if (!el) return;
      const W = Math.max(290, el.clientWidth),
        tight = W < 520,
        L = 44,
        R = tight ? 14 : 132,
        T = 14,
        B = 52,
        X = (i) => L + ((W - L - R) * i) / (steps.length - 1),
        Y = (v) => T + ((h - T - B) * (hi - v)) / (hi - lo);
      const ends = series.map(([n, c, v]) => ({ n, c, y: Y(v.at(-1)) })).sort((a, b) => a.y - b.y);
      ends.forEach((e, i) => (e.ty = Math.max(e.y, i ? ends[i - 1].ty + 19 : 0)));
      el.innerHTML = `<svg viewBox="0 0 ${W} ${h}" width="${W}" height="${h}" role="img" aria-label="${u(series.map(([n, , v]) => `${n}: ${v.join(", ")}`).join(". "))}">${Array.from({ length: Math.round((hi - lo) / by) + 1 }, (_, i) => lo + i * by)
        .map((v) => `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="gr"/><text x="${L - 8}" y="${Y(v) + 5}" text-anchor="end">${v}${unit}</text>`)
        .join("")}${steps.map((s, i) => (tight && i % 2 ? "" : `<text x="${X(i)}" y="${h - B + 21}" text-anchor="middle">${s}</text>`)).join("")}<text x="${L}" y="${h - 7}" class="axt">${x}</text>${series
        .map(([, c, v, solid]) => `<path d="M${v.map((y, i) => `${X(i)} ${Y(y)}`).join("L")}" fill="none" stroke="${c}" stroke-width="${solid ? 4 : 2.5}" ${solid ? "" : 'stroke-dasharray="7 5"'} stroke-linejoin="round" stroke-linecap="round"/>${solid ? v.map((y, i) => `<circle cx="${X(i)}" cy="${Y(y)}" r="5" fill="${c}" stroke="var(--panel)" stroke-width="2"/>`).join("") : ""}`)
        .join("")}${tight ? "" : ends.map((e) => `<text x="${W - R + 12}" y="${e.ty + 5}" class="nm"><tspan fill="${e.c}">●</tspan> ${e.n}</text>`).join("")}${steps
        .map((s, i) => `<rect x="${X(i) - (W - L - R) / steps.length / 2}" y="0" width="${(W - L - R) / steps.length}" height="${h}" fill="transparent" data-tip="${esc(`<b>${s} ${x.replace(/^.*?,\s*/, "")}</b>${series.map(([n, , v]) => `${n}: ${v[i]}${unit}`).join("<br>")}`)}"/>`)
        .join("")}</svg>`;
    };
    draws.push(draw);
    return `<div class="h-lines" id="${at}"></div>`;
  }

  /* ---- the odds: the same arithmetic as pipeline/band_score.py, with the numbers in your hands ---- */
  const phi = (z) => {
    const t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2),
      e = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp((-z * z) / 2);
    return z < 0 ? (1 - e) / 2 : (1 + e) / 2;
  };
  const chance = (T, lo, ml, hi) => {
      const z = Math.log(T / ml) / ((T >= ml ? Math.log(hi / ml) : Math.log(ml / lo)) / 1.28);
      return Math.min(95, Math.max(5, Math.round((100 * (1 - phi(z))) / 5) * 5));
    },
    likely = (lo, ml, hi) => [Math.round(ml * (lo / ml) ** 0.53), Math.round(ml * (hi / ml) ** 0.53)];
  const calc = () => {
    const at = id("odds");
    draws.push(() => document.getElementById(at) && odds(document.getElementById(at)));
    return `<div class="h-odds" id="${at}"><div class="set">${[["lo", "Low end", 10], ["ml", "Most likely", 16], ["hi", "High end", 30]].map(([k, t, v]) => `<label><span>${t}</span><b data-o="${k}"></b><input type="range" name="${k}" min="1" max="48" value="${v}"></label>`).join("")}</div><div class="see"></div></div>`;
  };
  function odds(el, moved) {
    const q = (k) => el.querySelector(`input[name=${k}]`),
      v = { lo: +q("lo").value, ml: +q("ml").value, hi: +q("hi").value };
    if (moved?.name === "lo") v.ml = Math.max(v.ml, v.lo + 1), v.hi = Math.max(v.hi, v.ml + 1);
    if (moved?.name === "hi") v.ml = Math.min(v.ml, v.hi - 1), v.lo = Math.min(v.lo, v.ml - 1);
    if (moved?.name === "ml") v.lo = Math.min(v.lo, v.ml - 1), v.hi = Math.max(v.hi, v.ml + 1);
    v.lo = Math.max(1, v.lo), v.ml = Math.max(v.lo + 1, v.ml), v.hi = Math.max(v.ml + 1, v.hi);
    for (const k of ["lo", "ml", "hi"]) (q(k).value = v[k]), (el.querySelector(`[data-o=${k}]`).textContent = `${v[k]}"`);
    const { lo, ml, hi } = v,
      [a, b] = likely(lo, ml, hi),
      see = el.querySelector(".see"),
      W = Math.max(280, see.clientWidth),
      H = 210,
      top = Math.max(30, Math.ceil((hi * 1.35) / 6) * 6),
      X = (t) => 10 + ((W - 20) * t) / top,
      up = Math.log(hi / ml) / 1.28,
      dn = Math.log(ml / lo) / 1.28,
      dens = (t) => Math.exp(-0.5 * (Math.log(t / ml) / (t >= ml ? up : dn)) ** 2),
      pts = Array.from({ length: 121 }, (_, i) => (top * (i + 0.5)) / 121),
      Y = (d) => H - 34 - d * (H - 62),
      area = (f, t) => `M${X(f)} ${H - 34}L${pts.filter((p) => p >= f && p <= t).map((p) => `${X(p)} ${Y(dens(p))}`).join("L")}L${X(t)} ${H - 34}Z`;
    see.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Range ${lo} to ${hi} inches, likely ${a} to ${b}, most likely ${ml}"><path d="${area(0.2, top)}" fill="var(--line)"/><path d="${area(lo, hi)}" fill="var(--soft)"/><path d="${area(a, b)}" fill="var(--hot)"/><line x1="${X(ml)}" x2="${X(ml)}" y1="${Y(1) - 6}" y2="${H - 34}" stroke="var(--bg)" stroke-width="2"/><text x="${Math.min(W - 60, Math.max(60, X(ml)))}" y="16" text-anchor="middle" class="nm">most likely ${ml}"</text>${Array.from({ length: top / 6 + 1 }, (_, i) => i * 6).filter((t) => top <= 42 || t % 12 === 0).map((t) => `<text x="${X(t)}" y="${H - 12}" text-anchor="${t ? (t === top ? "end" : "middle") : "start"}">${t}"</text>`).join("")}</svg>
      ${key([["var(--hot)", `Likely, an even chance: <b>${a} to ${b}"</b>`], ["var(--soft)", `Range, 8 times in 10: <b>${lo} to ${hi}"</b>`]])}<div class="lines">${[6, 12, 18, 24].map((t) => `<p><b>${chance(t, lo, ml, hi)}%</b><span>chance of ${t}" or more</span></p>`).join("")}</div>`;
  }

  /* ---- every finished storm, one column each: our range, our number, what fell ---- */
  function storms() {
    const at = id("storms"),
      G = [...(SEASON?.storms || [])].sort((a, b) => (a.first < b.first ? -1 : a.first > b.first ? 1 : 0));
    if (!G.length) return "<p>No finished storm to show yet.</p>";
    const draw = () => {
      const el = document.getElementById(at);
      if (!el) return;
      const W = Math.max(290, el.clientWidth),
        H = 340,
        L = 38,
        T = 12,
        B = 74,
        top = Math.ceil(Math.max(...G.flatMap((x) => [x.calls.at(-1).hi, x.got])) / 6) * 6,
        s = (W - L - 6) / G.length,
        X = (i) => L + s * (i + 0.5),
        Y = (v) => T + ((H - T - B) * (top - v)) / top,
        bw = Math.min(26, s * 0.62),
        sets = [...new Set(G.map((x) => x.first.slice(0, 7) + Math.floor((Date.parse(x.first) - Date.parse(G[0].first)) / 864e5 / 3)))];
      let last = null;
      el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${G.length} finished storms: our range and number beside what fell">${Array.from({ length: top / 6 + 1 }, (_, i) => i * 6).map((v) => `<line x1="${L}" x2="${W}" y1="${Y(v)}" y2="${Y(v)}" class="gr"/><text x="${L - 7}" y="${Y(v) + 5}" text-anchor="end">${v}"</text>`).join("")}${G.map((x, i) => {
        const k = x.calls.at(-1),
          m = MTN[x.site],
          d = md(x.first),
          show = d !== last && !(W < 520 && last && i && X(i) - (draw.at || 0) < 48);
        if (show) (last = d), (draw.at = X(i));
        return `<rect x="${X(i) - bw / 2}" width="${bw}" y="${Y(k.hi)}" height="${Math.max(3, Y(k.lo) - Y(k.hi))}" rx="4" fill="var(--soft)"/><rect x="${X(i) - bw / 2}" width="${bw}" y="${Y(k.ml) - 1.5}" height="3" fill="var(--ink)"/><circle cx="${X(i)}" cy="${Y(x.got)}" r="${Math.min(7, bw / 2.4)}" fill="#6fb6ea" stroke="var(--bg)" stroke-width="2"/>${show ? `<text x="${X(i) - bw / 2}" y="${H - B + 22}">${d}</text>` : ""}<rect x="${X(i) - s / 2}" width="${s}" y="0" height="${H - B}" fill="transparent" data-tip="${esc(`<b>${esc(graded(x.site))}, ${days2(x.first, x.last)}</b>Said ${g(k.ml)}", range ${g(k.lo)} to ${g(k.hi)}"<br>Fell ${g(x.got)}"${k.nbm != null ? `<br>NBM said ${g(Math.round(k.nbm))}"${k.far ? ", read a few miles off" : ""}` : ""}`)}"/>`;
      }).join("")}<text x="${L}" y="${H - 14}" class="axt">First morning the snow was reported</text></svg>`;
    };
    draws.push(draw);
    return `<div class="h-lines" id="${at}"></div>${key([["var(--soft)", "Our range"], ["var(--ink)", "Our number", "bar"], ["#6fb6ea", "What fell", "round"]])}`;
  }
  /* what that record adds up to right now */
  const tally = () => {
    const G = SEASON?.storms || [],
      off = G.map((x) => Math.abs(x.calls.at(-1).ml - x.got)),
      inside = G.filter((x) => x.got >= x.calls.at(-1).lo && x.got <= x.calls.at(-1).hi).length,
      worst = [...G].sort((a, b) => Math.abs(b.got - b.calls.at(-1).ml) - Math.abs(a.got - a.calls.at(-1).ml))[0];
    return { n: G.length, inside, miss: G.length ? off.reduce((a, b) => a + b, 0) / G.length : null, worst };
  };

  /* ---- the word list's search box ---- */
  function find(inp) {
    const q = inp.value.trim().toLowerCase(),
      list = inp.closest(".band").querySelectorAll(".h-words > div");
    let n = 0;
    list.forEach((x) => (n += !(x.hidden = q && !x.textContent.toLowerCase().includes(q))));
    inp.closest(".h-find").querySelector("output").textContent = q ? `${n} of ${list.length}` : "";
  }
  return { fig, key, flow, wipe, pick, rows, units, lines, calc, storms, tally, chance, likely };
})();
