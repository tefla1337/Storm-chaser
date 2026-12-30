/* "How it works": the drawing tools its pages share (flow charts, before and after, bars, lines, the odds calculator). The words and numbers are in howtext.js, each dated there.
   Nothing here makes a forecast. Charts of our own record read season.json, so they keep up by themselves; everything else is a dated, saved result. */
"use strict";
const HOWDRAW = (() => {
  const u = (x) => String(x).replace(/"/g, "&quot;");
  let ids = 0;
  const id = (p) => `h-${p}${++ids}`;
  /* Draw as soon as the box is on the page and has a width, and again when that changes. The app's own list (draws) only runs on a resize or when the fonts arrive,
     so a page opened by a link stayed undrawn, and so does a box inside a closed "more" until it opens. */
  const paint = (at, f, tall) => {
    const go = () => document.getElementById(at) && f();
    draws.push(go);
    queueMicrotask(() => {
      const el = document.getElementById(at);
      if (!el) return;
      let was = "";
      new ResizeObserver(() => {
        const now = `${el.clientWidth}${tall ? `x${el.clientHeight}` : ""}`;
        if (now !== was && el.clientWidth) (was = now), requestAnimationFrame(go);
      }).observe(el);
    });
  };
  /* a figure: its title says what it shows, the note says where it is from */
  const fig = (title, body, { sub = "", note = "", cls = "" } = {}) => `<figure class="h-fig ${cls}"><figcaption><h3>${title}</h3>${sub ? `<p>${sub}</p>` : ""}</figcaption>${body}${note ? `<p class="small">${note}</p>` : ""}</figure>`;
  const key = (list) => `<p class="h-key">${list.map(([c, t, k = ""]) => `<span><i class="${k}" style="--k:${c}"></i>${t}</span>`).join("")}</p>`;

  /* ---- flow charts. cols: [title, [box, ...]]; box: [id, name, a file, time or limit, what happens there, kind]; wires: "a>b" or "a>b:yes".
     Lines run in the gutters and between boxes, never through one: a box's lines leave together on one track per gutter, a wire that goes past a stage takes the nearest space between two
     of its boxes, and one that goes back runs along the bottom. Press a box for its whole story under the chart. On a narrow screen the stages stack, and each box names what leads to it. */
  const FLOWS = {},
    TRACK = 9;
  function flow(cols, wires, { label, start } = {}) {
    const at = id("flow"),
      W = wires.map((w) => /^(\w+)>(\w+)(?::(.+))?$/.exec(w).slice(1)),
      col = {},
      box = {};
    cols.forEach(([, N], c) => N.forEach((n) => ((col[n[0]] = c), (box[n[0]] = n))));
    for (const w of W) if (!box[w[0]] || !box[w[1]]) console.error(`flow chart: no box for ${w[0]}>${w[1]}`);
    /* which boxes' lines use which gutter; gutter g is right of column g, -1 is left of the first */
    const use = Array.from({ length: cols.length + 1 }, () => new Set());
    for (const [a, b] of W) {
      if (col[b] > col[a]) for (let g = col[a]; g < col[b]; g++) use[g + 1].add(a);
      else if (col[b] < col[a]) use[col[a] + 1].add(a), use[col[b]].add(`${a}<`);
      else if (!beside(cols, a, b)) use[col[a] + 1].add(a);
    }
    const wide = use.map((S, i) => {
      const L = Math.max(0, ...W.filter((w) => w[2] && !(col[w[0]] === col[w[1]] && beside(cols, w[0], w[1])) && (col[w[1]] === i || (col[w[1]] === col[w[0]] && col[w[0]] + 1 === i))).map((w) => w[2].length * 7 + 8));
      return S.size ? 13 + S.size * TRACK + (i < cols.length || L ? 16 : 0) + L : 0;
    });
    FLOWS[at] = { W, col, box, cols, at: start || cols[0][1][0][0] };
    paint(at, () => wire(at), 1);
    const from = (n) => W.filter((w) => w[1] === n).map((w) => `${box[w[0]][1]}${w[2] ? ` (${w[2]})` : ""}`);
    return `<div class="h-flow" id="${at}" role="group" aria-label="${u(label)}"><div class="h-lanes" style="--cols:${wide[0]}px ${cols.map((_, i) => `minmax(0,1fr) ${wide[i + 1]}px`).join(" ")}"><svg aria-hidden="true"></svg>${cols
      .map(([t, N], c) => `<div class="h-lane" style="grid-column:${2 * c + 2}"><h4>${t}</h4><div>${N.map(([n, name, code, , kind = ""]) => `<button type="button" class="h-box ${kind}" data-n="${n}" aria-pressed="${n === FLOWS[at].at}">${from(n).length ? `<small>from ${from(n).join(", ")}</small>` : ""}<b>${name}</b>${code ? `<code>${code}</code>` : ""}</button>`).join("")}</div></div>`)
      .join("")}</div><div class="h-why" aria-live="polite">${why(FLOWS[at])}</div></div>`;
  }
  /* one right under the other: a short straight line does */
  const beside = (cols, a, b) => cols.some(([, N]) => N.some((n, i) => (n[0] === a && N[i + 1]?.[0] === b) || (n[0] === b && N[i + 1]?.[0] === a)));
  const why = (F) => {
    const n = F.box[F.at],
      go = (i, k) => F.W.filter((w) => w[k] === F.at).map((w) => `<button type="button" data-to="${w[i]}">${F.box[w[i]][1]}</button>${w[2] ? ` <i>${w[2]}</i>` : ""}`).join(", ");
    return `<h4>${n[1]}</h4>${n[2] ? `<code>${n[2]}</code>` : ""}<p>${n[3] || ""}</p><p class="io">${go(0, 1) ? `<span>In: ${go(0, 1)}</span>` : ""}${go(1, 0) ? `<span>Out: ${go(1, 0)}</span>` : ""}</p>`;
  };
  function wire(at) {
    const el = document.getElementById(at),
      F = FLOWS[at];
    if (!el) return;
    const svg = el.querySelector("svg"),
      box = el.querySelector(".h-lanes").getBoundingClientRect();
    place(el);
    if (getComputedStyle(svg).display === "none") return;
    const { W, col, cols } = F,
      R = {};
    el.querySelectorAll(".h-box").forEach((e) => {
      const b = e.getBoundingClientRect();
      R[e.dataset.n] = { l: b.left - box.left, r: b.right - box.left, t: b.top - box.top, b: b.bottom - box.top, x: (b.left + b.right) / 2 - box.left, y: (b.top + b.bottom) / 2 - box.top };
    });
    const H = box.height,
      edge = cols.map(([, N]) => [R[N[0][0]].l, R[N[0][0]].r]), // each column's sides
      span = (g) => [g < 0 ? 0 : edge[g][1], g + 1 < cols.length ? edge[g + 1][0] : box.width],
      far = W.filter(([a, b]) => col[a] !== col[b] || !beside(cols, a, b));
    /* the spaces between a column's boxes */
    const gaps = cols.map(([, N]) => N.slice(0, -1).map((n, i) => ({ y: (R[n[0]].b + R[N[i + 1][0]].t) / 2, by: [] })).concat({ y: R[N.at(-1)[0]].b + 13, by: [] }));
    const past = {}; // `${source}|${column}`: the height it goes past that column at
    const want = [];
    for (const [a, b] of far) for (let c = col[a] + 1; c < col[b]; c++) want.push([a, c, R[b].y]);
    for (const [a, c, y] of want) {
      const k = `${a}|${c}`;
      if (past[k]) continue;
      const ys = want.filter((w) => w[0] === a && w[1] === c).map((w) => w[2]),
        goal = (ys.reduce((p, q) => p + q, 0) / ys.length) * 0.6 + R[a].y * 0.4,
        g = gaps[c].reduce((p, q) => (Math.abs(q.y - goal) + q.by.length * 25 < Math.abs(p.y - goal) + p.by.length * 25 ? q : p));
      past[k] = g;
      g.by.push(a);
    }
    for (const G of gaps) for (const g of G) g.by.sort((a, b) => R[a].y - R[b].y);
    const pass = (a, c) => {
      const g = past[`${a}|${c}`];
      return g.y + (g.by.indexOf(a) - (g.by.length - 1) / 2) * 7;
    };
    const backs = [...new Set(far.filter(([a, b]) => col[b] < col[a]).map((w) => w[0]))],
      low = (a) => H - 6 - backs.indexOf(a) * 9;
    /* where each line enters its box: level with where it comes from if it can be, spread out if they are several */
    const port = {};
    for (const n of Object.keys(R)) {
      const I = far.filter((w) => w[1] === n && col[w[0]] < col[n]).map((w) => ({ w, y: col[n] - col[w[0]] > 1 ? pass(w[0], col[n] - 1) : R[w[0]].y }))
        .concat(far.filter((w) => w[1] === n && col[w[0]] > col[n]).map((w) => ({ w, y: 1e5 })))
        .sort((p, q) => p.y - q.y);
      const step = Math.min(I.some((i) => i.w[2]) ? 17 : 11, (R[n].b - R[n].t - 14) / Math.max(1, I.length - 1)),
        half = ((I.length - 1) * step) / 2,
        mean = Math.min(R[n].b - 9 - half, Math.max(R[n].t + 9 + half, I.length === 1 ? I[0].y : R[n].y));
      I.forEach((i, k) => (port[`${i.w[0]}>${n}`] = mean - half + k * step));
      far.filter((w) => w[1] === n && col[w[0]] === col[n]).forEach((w) => (port[`${w[0]}>${n}`] = R[n].y + (R[w[0]].y < R[n].y ? -8 : 8)));
    }
    /* each gutter: who runs up and down in it, and in what order from left to right crosses least */
    const lane = {};
    for (let g = -1; g < cols.length; g++) {
      const N = {},
        add = (k, l, r) => {
          const n = (N[k] = N[k] || { k, l: [], r: [] });
          if (l != null) n.l.push(l);
          if (r != null) n.r.push(r);
        };
      for (const [a, b] of far) {
        const inn = col[a] === g ? R[a].y : null,
          to = port[`${a}>${b}`];
        if (col[b] > col[a] && g >= col[a] && g < col[b]) add(a, inn ?? pass(a, g), col[b] === g + 1 ? to : pass(a, g + 1));
        else if (col[b] === col[a] && g === col[a]) add(a, inn), N[a].l.push(to);
        else if (col[b] < col[a] && g === col[a]) add(a, inn), N[a].l.push(low(a));
        else if (col[b] < col[a] && g === col[b] - 1) add(`${a}<`, null, low(a)), N[`${a}<`].r.push(to);
      }
      const L = Object.values(N);
      for (const n of L) (n.lo = Math.min(...n.l, ...n.r)), (n.hi = Math.max(...n.l, ...n.r));
      const cost = (O) => {
        let c = 0;
        for (let i = 0; i < O.length; i++)
          for (let j = i + 1; j < O.length; j++) {
            const p = O[i], // to the left of
              q = O[j];
            c += q.l.filter((y) => y > p.lo + 1 && y < p.hi - 1).length + p.r.filter((y) => y > q.lo + 1 && y < q.hi - 1).length;
            c += 6 * p.r.filter((y) => q.l.some((z) => Math.abs(y - z) < 4)).length;
          }
        return c;
      };
      for (let round = 0; round < 6; round++)
        for (let i = 0; i < L.length; i++)
          for (let j = i + 1; j < L.length; j++) {
            const now = cost(L);
            [L[i], L[j]] = [L[j], L[i]];
            if (cost(L) >= now) [L[i], L[j]] = [L[j], L[i]];
          }
      const x0 = span(g)[0] + 9;
      L.forEach((n, i) => (lane[`${n.k}|${g}`] = x0 + (i + 0.5) * TRACK));
    }
    const path = (P) => {
      P = P.filter((p, i) => !i || Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]) > 0.5);
      let d = `M${P[0]}`;
      for (let i = 1; i < P.length - 1; i++) {
        const [a, b, c] = [P[i - 1], P[i], P[i + 1]],
          la = Math.hypot(b[0] - a[0], b[1] - a[1]),
          lc = Math.hypot(c[0] - b[0], c[1] - b[1]),
          r = Math.min(6, la / 2, lc / 2);
        d += `L${b[0] + ((a[0] - b[0]) / la) * r} ${b[1] + ((a[1] - b[1]) / la) * r}Q${b} ${b[0] + ((c[0] - b[0]) / lc) * r} ${b[1] + ((c[1] - b[1]) / lc) * r}`;
      }
      return `${d}L${P.at(-1)}`;
    };
    const drawn = W.map(([a, b, t]) => {
      const A = R[a],
        B = R[b];
      if (col[a] === col[b] && beside(cols, a, b)) {
        const down = A.y < B.y;
        return { a, b, d: `M${A.x} ${down ? A.b : A.t}L${B.x} ${down ? B.t - 1 : B.b + 1}`, t, tx: A.x + 7, ty: (down ? A.b + B.t : A.t + B.b) / 2 + 4, side: "start" };
      }
      const y = port[`${a}>${b}`],
        P = [[A.r, A.y]];
      let last;
      if (col[b] > col[a]) {
        for (let g = col[a]; g < col[b]; g++) {
          const x = lane[`${a}|${g}`],
            out = g + 1 === col[b] ? y : pass(a, g + 1);
          P.push([x, P.at(-1)[1]], [x, out]);
          last = x;
        }
        P.push([B.l - 1, y]);
      } else if (col[a] === col[b]) {
        last = lane[`${a}|${col[a]}`];
        P.push([last, A.y], [last, y], [B.r + 1, y]);
      } else {
        const x = lane[`${a}|${col[a]}`];
        last = lane[`${a}<|${col[b] - 1}`];
        P.push([x, A.y], [x, low(a)], [last, low(a)], [last, y], [B.l - 1, y]);
      }
      return { a, b, d: path(P), t, tx: col[a] === col[b] ? last + 7 : B.l - 13, ty: col[a] === col[b] ? y + 4 : y - 5, side: col[a] === col[b] ? "start" : "end", back: col[b] < col[a] };
    });
    svg.setAttribute("viewBox", `0 0 ${box.width} ${H}`);
    svg.innerHTML = `<defs>${[["a", "#a87c63"], ["b", "#ffa877"]].map(([k, c]) => `<marker id="${at}-${k}" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto"><path d="M0 .6L7.4 4L0 7.4z" fill="${c}"/></marker>`).join("")}</defs>${[...new Set(drawn.map((x) => x.a))]
      .map((a) => {
        const D = drawn.filter((x) => x.a === a);
        return `<g data-g="${a}">${D.map((x) => `<path class="halo" d="${x.d}"/>`).join("")}${D.map((x) => `<path class="w${x.back ? " back" : ""}" d="${x.d}" data-w="${x.a} ${x.b}"/>`).join("")}</g>`;
      })
      .join("")}${drawn.filter((x) => x.t).map((x) => `<text x="${x.tx}" y="${x.ty}" text-anchor="${x.side}" data-w="${x.a} ${x.b}">${x.t}</text>`).join("")}`;
    light(el);
  }
  /* the box that was pressed, everything that leads to it and everything that follows */
  function light(el, n = FLOWS[el.id].at) {
    const { W } = FLOWS[el.id],
      reach = (from, to) => {
        const S = new Set([n]),
          Q = [n];
        for (const at of Q) for (const w of W) if (w[from] === at && !S.has(w[to])) S.add(w[to]), Q.push(w[to]);
        return S;
      },
      down = reach(0, 1),
      up = reach(1, 0);
    el.querySelectorAll(".h-box").forEach((x) => (x.setAttribute("aria-pressed", x.dataset.n === FLOWS[el.id].at), x.classList.toggle("on", W.some((w) => (w[0] === n && w[1] === x.dataset.n) || (w[1] === n && w[0] === x.dataset.n))), x.classList.toggle("off", !down.has(x.dataset.n) && !up.has(x.dataset.n))));
    el.querySelectorAll("[data-w]").forEach((p) => {
      const [a, b] = p.dataset.w.split(" "),
        near = a === n || b === n;
      p.classList.toggle("on", near);
      if (p.tagName === "path") p.setAttribute("marker-end", `url(#${el.id}-${near ? "b" : "a"})`), near && p.parentNode.parentNode.append(p.parentNode);
    });
    el.querySelectorAll("svg text").forEach((t) => t.parentNode.append(t));
  }
  /* the words go under the chart, or right under the pressed box where the chart is a list */
  function place(el) {
    const w = el.querySelector(".h-why"),
      list = getComputedStyle(el.querySelector("svg")).display === "none",
      b = el.querySelector(`[data-n="${FLOWS[el.id].at}"]`);
    if (list) b.after(w);
    else if (w.parentNode !== el) el.append(w);
  }
  document.addEventListener("click", (e) => {
    const b = e.target.closest(".h-flow [data-n], .h-why [data-to]"),
      el = b?.closest(".h-flow");
    if (!el) return;
    const F = FLOWS[el.id];
    F.at = b.dataset.n || b.dataset.to;
    el.querySelector(".h-why").innerHTML = why(F);
    place(el);
    light(el);
  });
  document.addEventListener("pointerover", (e) => {
    if (e.pointerType !== "mouse") return;
    const n = e.target.closest?.(".h-lanes .h-box"),
      el = n?.closest(".h-flow");
    document.querySelectorAll(".h-flow.over").forEach((x) => x !== el && (x.classList.remove("over"), light(x)));
    if (el) el.classList.add("over"), light(el, n.dataset.n);
  });

  /* ---- before and after: a slider that works by touch, mouse and arrow keys ---- */
  const wipe = (a, b, la, lb, alt, w = 1200, h = 800, spots) => `<div class="h-wipe" style="--at:50%;aspect-ratio:${w}/${h}"><img src="assets/how-${a}.webp" alt="${u(alt)}: ${u(la)}" loading="lazy" draggable="false"><img class="b" src="assets/how-${b}.webp" alt="${u(alt)}: ${u(lb)}" loading="lazy">${spots ? `<ol aria-hidden="true">${spots.map(([x, y], i) => `<li style="left:${x}%;top:${y}%">${i + 1}</li>`).join("")}</ol>` : ""}<i></i><b>${la}</b><b class="r">${lb}</b><input type="range" min="0" max="100" value="50" aria-label="Slide between ${u(la)} and ${u(lb)}"></div>${spots ? `<p class="h-names">${spots.map(([, , t], i) => `<span><i>${i + 1}</i>${t}</span>`).join("")}</p>` : ""}`;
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

  /* ---- rows on one axis. rows: [name, small words, marks]; marks: {v} a bar from 0, {lo, hi} a span, {dot}; c a color, t the words at its end; x says what the axis counts, centered under its numbers ---- */
  function rows(list, max, step, unit, { from = 0, line = null, x = "" } = {}) {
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
      .join("")}<div class="h-row h-ax"><div class="h-name"></div><div class="h-plot">${ticks.map((t) => `<em style="left:${p(t)}">${f(t)}</em>`).join("")}${line ? `<em class="lab" style="left:${p(line[0])}">${line[1]}</em>` : ""}${x ? `<p class="x">${x}</p>` : ""}</div></div></div>`;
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
        .join("")}${steps.map((s, i) => (tight && i % 2 ? "" : `<text x="${X(i)}" y="${h - B + 21}" text-anchor="middle">${s}</text>`)).join("")}<text x="${(L + W - R) / 2}" y="${h - 7}" text-anchor="middle" class="axt">${x}</text>${series
        .map(([, c, v, solid]) => `<path d="M${v.map((y, i) => `${X(i)} ${Y(y)}`).join("L")}" fill="none" stroke="${c}" stroke-width="${solid ? 4 : 2.5}" ${solid ? "" : 'stroke-dasharray="7 5"'} stroke-linejoin="round" stroke-linecap="round"/>${solid ? v.map((y, i) => `<circle cx="${X(i)}" cy="${Y(y)}" r="5" fill="${c}" stroke="var(--panel)" stroke-width="2"/>`).join("") : ""}`)
        .join("")}${tight ? "" : ends.map((e) => `<text x="${W - R + 12}" y="${e.ty + 5}" class="nm"><tspan fill="${e.c}">●</tspan> ${e.n}</text>`).join("")}${steps
        .map((s, i) => `<rect x="${X(i) - (W - L - R) / steps.length / 2}" y="0" width="${(W - L - R) / steps.length}" height="${h}" fill="transparent" data-tip="${esc(`<b>${s} ${x.replace(/^.*?,\s*/, "")}</b>${series.map(([n, , v]) => `${n}: ${v[i]}${unit}`).join("<br>")}`)}"/>`)
        .join("")}</svg>`;
    };
    paint(at, draw);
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
    paint(at, () => odds(document.getElementById(at)));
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
      }).join("")}<text x="${(L + W) / 2}" y="${H - 27}" text-anchor="middle" class="axt">First morning the snow was reported</text></svg>`;
    };
    paint(at, draw);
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
