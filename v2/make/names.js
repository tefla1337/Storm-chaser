/* Run and lift names written along their own lines, as on a trail map, in place of the flat labels of the maps' page (stage.py takes those out and calls frame() after every picture).
   A name sits just beside its line, never on it, so the line and the striped cliffs on it stay in view. Where one goes is worked out when the view rests, or four times a second while it
   turns; between those it slides along with the ground. Rules: a stretch of the line that is on screen, not behind a ridge and not too bent; clear of every other label; as few other
   lines under it as can be. A name that already stands keeps its place while that place still works. */
NAMES = (() => {
  const NS = "http://www.w3.org/2000/svg",
    sv = document.createElementNS(NS, "svg"),
    SIZE = PHONE ? 13 : 14,
    ROOM = PHONE ? 26000 : 31000, // one run name for so many square pixels at most
    CELL = 6,
    S = { on: 1, n: 0, ms: 0, keep: [] },
    SIGN = ["g", "b", "bk", "k", "kk", "x"], // the hardest rating of a run: green dot, blue square, blue square and black diamond, one or two black diamonds, EX
    MINOR = /traverse|access|\bloop$|catwalk|\broad$|^(path )?to |lift ?line|connector|cut-?off|bypass/i,
    ruler = document.createElement("canvas").getContext("2d"),
    width = new Map(),
    v = new THREE.Vector3();
  sv.setAttribute("class", "l nm");
  sv.setAttribute("aria-hidden", "true");
  sv.innerHTML = "<defs></defs>";
  $("lab").before(sv);
  let shown = new Map(), // what stands now: key -> {it, k, u, side, turn, g, path, pts}
    last = "",
    laid = "",
    t0 = 0,
    later = 0,
    PV = new THREE.Matrix4(),
    E = PV.elements,
    W = 0,
    H = 0;

  const long = (t, f) => {
    const k = f + t;
    if (!width.has(k)) (ruler.font = `600 ${f}px Barlow, sans-serif`), width.set(k, ruler.measureText(t).width + t.length * 0.02 * f);
    return width.get(k);
  };
  document.fonts?.ready.then(() => (width.clear(), (laid = ""), ask()));

  /* A line as points 10 m apart with its small wiggles taken out: a name can't follow them */
  const even = (l) => {
    const o = [l[0].slice()];
    let left = 10;
    for (let i = 1; i < l.length; i++) {
      let [x, y] = l[i - 1],
        d = Math.hypot(l[i][0] - x, l[i][1] - y);
      while (d >= left) {
        const t = left / d;
        (x += (l[i][0] - x) * t), (y += (l[i][1] - y) * t);
        o.push([x, y]);
        d -= left;
        left = 10;
      }
      left -= d;
    }
    o.push(l.at(-1).slice(0, 2));
    for (let n = 0; n < 4; n++) for (let i = 1, p = o[0]; i < o.length - 1; i++) (p = [(p[0] + 2 * o[i][0] + o[i + 1][0]) / 4, (p[1] + 2 * o[i][1] + o[i + 1][1]) / 4]), (o[i] = p);
    return o;
  };
  const round = (P) => {
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const p of P) for (let k = 0; k < 3; k++) (lo[k] = Math.min(lo[k], p[k])), (hi[k] = Math.max(hi[k], p[k]));
    return new THREE.Sphere(new THREE.Vector3((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2), Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 + 30);
  };
  /* Everything with a name on this mountain, once: runs (their pieces together), then lifts */
  function items() {
    const cables = LOOKS.LP || [];
    if (M.nm?.lifts === cables.length) return M.nm;
    const by = new Map(), out = [];
    M.R.runs.forEach((r, i) => {
      if (!r[0]) return;
      let it = by.get(r[0]);
      if (!it) {
        by.set(r[0], (it = { key: "r" + r[0], name: r[0], I: [], L: [], hard: r[2] ? Math.max(...r[2]) : 1, minor: MINOR.test(r[0]), sign: r[2] ? SIGN[Math.max(...r[2])] : "" }));
        it.ours = !st.r || M.R.areas.some((a) => a.n.startsWith(st.r + ": ") && a.r.includes(r[0]));
        it.known = M.R.areas.some((a) => short(a.n).startsWith(r[0]) || short(a.n).includes(", " + r[0])); // the resort's areas are named for the runs people know
        out.push(it);
      }
      it.I.push(i);
      for (const l of M.ln[i]) if (l.length > 1) it.L.push(even(l).map((p) => [p[0], hBase(...p), p[1]]));
      if (!M.ln[i].length) it.heart = M.mid[i]; // an area drawn as an outline: its name lies flat at its middle
    });
    const lift = new Map();
    M.R.lifts.forEach((l, i) => {
      const n = lab(l[0]), P = cables[i] || M.lf[i].flat().map((p) => [p[0], hBase(...p) + 3, p[1]]);
      if (P.length < 2) return;
      if (!lift.has(n)) lift.set(n, { key: "l" + n, name: n, I: [], L: [], lift: 1, ours: 1, sign: "" }), out.push(lift.get(n));
      lift.get(n).I.push(i);
      lift.get(n).L.push(P);
    });
    for (const it of out) it.ball = it.L.map(round);
    return (M.nm = Object.assign(out, { lifts: cables.length, by: new Map(out.map((it) => [it.key, it])) }));
  }

  /* A point of a line on the screen, or null behind the camera. Runs lie on the ground as it is drawn now, lifts hang */
  const put = (it, p) => {
      const x = p[0], y = it.lift ? p[1] : hAt(x, p[2]) + 1, z = p[2], w = E[3] * x + E[7] * y + E[11] * z + E[15];
      return w > 1 ? [((E[0] * x + E[4] * y + E[8] * z + E[12]) / w + 1) * W * 0.5, (1 - (E[1] * x + E[5] * y + E[9] * z + E[13]) / w) * H * 0.5] : null;
    },
    /* the whole of a piece on the screen: [x, y, px along it, place on the line], a point about every 9 px */
    sweep = (it, k) => {
      const L = it.L[k], d = Math.max(60, it.ball[k].center.distanceTo(cam.position) - it.ball[k].radius), step = it.lift ? 1 : Math.max(1, Math.min(12, Math.round((9 * d * 0.689) / H / 10))), o = [];
      let run = [], s = 0;
      for (let i = 0; ; i = Math.min(L.length - 1, i + step)) {
        const q = put(it, L[i]);
        if (q) {
          const b = run.at(-1);
          s = b ? s + Math.hypot(q[0] - b[0], q[1] - b[1]) : 0;
          run.push([q[0], q[1], s, i]);
        } else if (run.length) o.push(run), (run = []);
        if (i == L.length - 1) break;
      }
      if (run.length > 1) o.push(run);
      return o;
    },
    /* `need` px of a swept line round the place s along it, as points 10 px apart; past an end it goes straight on */
    cut = (R, s, need) => {
      const n = Math.max(3, Math.ceil(need / 10)), a = s - need / 2, o = [];
      let i = 1;
      for (let j = 0; j <= n; j++) {
        const g = a + (need * j) / n;
        while (i < R.length - 1 && R[i][2] < g) i++;
        const p = R[i - 1], q = R[i], t = (g - p[2]) / (q[2] - p[2] || 1);
        o.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]);
      }
      for (let k = 0; k < 3; k++) for (let j = 1, p = o[0]; j < n; j++) (p = [(o[j - 1][0] + 2 * o[j][0] + o[j + 1][0]) / 4, (o[j - 1][1] + 2 * o[j][1] + o[j + 1][1]) / 4]), (o[j] = p);
      return o;
    },
    /* a flat name at a point, also as points 10 px apart: they are what keeps other names off it */
    flat = (q, L) => {
      const n = Math.max(3, Math.ceil(L.need / 10));
      return Array.from({ length: n + 1 }, (_, j) => [q[0] + L.need * (j / n - 0.5), q[1] + L.off]);
    },
    /* beside the line, reading left to right (straight up and down: downward), its middle `off` px to the side */
    beside = (P, side, turn, off) => {
      const a = P[0], b = P.at(-1), dx = b[0] - a[0], L = Math.hypot(dx, b[1] - a[1]) || 1;
      /* a name that stands turns over only once it is well past upright, so it doesn't flicker there */
      let back = dx / L < -0.12 || (Math.abs(dx / L) <= 0.12 && b[1] < a[1]);
      if (turn != null && Math.abs(dx / L) < 0.3) back = turn;
      const Q = back ? P.slice().reverse() : P;
      return { back, pts: Q.map((p, i) => { const c = Q[Math.max(0, i - 1)], d = Q[Math.min(Q.length - 1, i + 1)], l = Math.hypot(d[0] - c[0], d[1] - c[1]) || 1; return [p[0] + ((d[1] - c[1]) / l) * off * side, p[1] - ((d[0] - c[0]) / l) * off * side]; }) };
    };

  /* the size, width and offset of a name */
  const look = (it, on) => {
      const f = on ? SIZE + 2 : SIZE, sign = it.sign == "x" ? f * 1.5 : it.sign ? f * (0.88 * it.sign.length + 0.22) : 0;
      return { f, sign, need: sign + long(it.name, f) + 6, off: f * 0.5 + (it.lift ? 6 : 5) };
    },
    picked = () => (sl >= 0 ? "l" + lab(M.R.lifts[sl][0]) : sel && new Set(sel.map((i) => M.R.runs[i][0])).size == 1 ? "r" + M.R.runs[sel[0]][0] : "");

  function lay(B) {
    const t = performance.now(), A = items(), gw = Math.ceil(W / CELL), gh = Math.ceil(H / CELL), full = new Uint8Array(gw * gh), under = new Int16Array(gw * gh), F = new THREE.Frustum().setFromProjectionMatrix(PV), on = picked(), next = new Map();
    const block = (x0, y0, x1, y1) => { for (let j = Math.max(0, (y0 / CELL) | 0), J = Math.min(gh - 1, (y1 / CELL) | 0); j <= J; j++) for (let i = Math.max(0, (x0 / CELL) | 0), I = Math.min(gw - 1, (x1 / CELL) | 0); i <= I; i++) full[j * gw + i] = 1; },
      cell = (x, y) => (x < 7 || y < 7 || x > W - 7 || y > H - 7 ? -1 : ((y / CELL) | 0) * gw + ((x / CELL) | 0));
    for (const b of B) block(b[0] - 3, b[1] - 3, b[2] + 3, b[3] + 3);
    /* where every line runs on the screen, so a name can keep off the others */
    const C = [];
    A.forEach((it, n) => {
      const R = [];
      it.L.forEach((_, k) => F.intersectsSphere(it.ball[k]) && sweep(it, k).forEach((r) => R.push({ k, r, len: r.at(-1)[2] })));
      for (const { r } of R)
        for (let i = 1; i < r.length; i++) for (let u = 0, m = Math.min(40, Math.ceil((r[i][2] - r[i - 1][2]) / 5)); u < m; u++) { const c = cell(r[i - 1][0] + ((r[i][0] - r[i - 1][0]) * u) / m, r[i - 1][1] + ((r[i][1] - r[i - 1][1]) * u) / m); if (c >= 0) under[c] = under[c] && under[c] != n + 1 ? -1 : n + 1; }
      if (!R.length && !it.heart) return;
      const L = look(it, it.key == on), old = shown.get(it.key), best = Math.max(0, ...R.map((q) => q.len)) / L.need;
      if (it.key != on && !it.heart && best < 1.02) return;
      C.push({ it, n, R, L, old, rank: it.key == on ? 99 : (it.lift ? 6 : 0) + Math.min(2.5, best) + it.hard * 0.25 + (it.known ? 0.8 : 0) + (old ? 0.7 : 0) - (it.minor ? 1.6 : 0) - (it.ours ? 0 : 1.2) });
    });
    C.sort((a, b) => b.rank - a.rank);
    /* in the ski plan the numbered areas come first: few run names until you go closer */
    const most = Math.max(4, Math.round(((W * H) / ROOM) * (SV.on ? 1 : cam.position.distanceTo(ctl.target) > 3800 ? 0.35 : 0.8)));
    let runs = 0;
    const inView = (it, p) => it.lift || seen(p[0], p[2]);
    for (const { it, n, R, L, old } of C) {
      if (!it.lift && it.key != on && runs >= most) continue;
      const T = [], half = L.f * 0.45;
      const weigh = (P, side, turn) => {
        const { back, pts } = beside(P, side, turn, L.off);
        let bent = 0, over = 0;
        for (let i = 0; i < pts.length; i++) {
          const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = ((b[1] - a[1]) / l) * half, ny = (-(b[0] - a[0]) / l) * half;
          for (const e of [-1, 0, 1]) {
            const c = cell(p[0] + nx * e, p[1] + ny * e);
            if (c < 0 || full[c]) return null;
            if (under[c] == n + 1) over += e * side >= 0 ? 3 : 0; // its own line, where it curls round under the name
            else if (under[c]) over++;
          }
          if (i && i < pts.length - 1) {
            const d = Math.atan2(b[1] - p[1], b[0] - p[0]) - Math.atan2(p[1] - a[1], p[0] - a[0]), w = Math.abs(Math.atan2(Math.sin(d), Math.cos(d)));
            if (w > 0.4) return null;
            bent += w;
          }
        }
        if (bent > 1.5) return null;
        const a = pts[0], b = pts.at(-1), up = Math.abs(Math.atan2(b[1] - a[1], Math.abs(b[0] - a[0]))) / 1.571;
        return { back, pts, side, w: -bent * 0.5 - (over / pts.length) * 0.5 - up * 0.3 };
      };
      for (const { k, r, len } of R) {
        if (len < L.need * (it.key == on ? 0.6 : 1)) continue;
        const a = Math.min(len / 2, L.need / 2), room = len - 2 * a, m = Math.max(1, Math.min(14, Math.round(room / 22))),
          tries = Array.from({ length: m + 1 }, (_, j) => a + (room * j) / m);
        if (old?.k == k) { const q = r.findIndex((p) => p[3] >= old.u); if (q >= 0) tries.unshift(Math.max(a, Math.min(len - a, r[q][2]))); }
        tries.forEach((s, j) => {
          const P = cut(r, s, L.need), stay = j == 0 && old?.k == k;
          for (const side of [1, -1]) {
            const c = weigh(P, side, stay ? old.back : null);
            if (!c) continue;
            c.w -= Math.abs(s / len - 0.42) * 0.35;
            if (stay && side == old.side) c.w += 0.7;
            const i = Math.max(0, r.findIndex((p) => p[2] >= s));
            T.push(Object.assign(c, { k, u: r[i][3], ends: [r.find((p) => p[2] >= s - L.need / 2) || r[0], r[i], r.find((p) => p[2] >= s + L.need / 2) || r.at(-1)] }));
          }
        });
      }
      if (it.heart && !R.length) {
        const q = put(it, [it.heart[0], 0, it.heart[1]]);
        if (q && F.containsPoint(v.set(it.heart[0], hAt(...it.heart), it.heart[1]))) { const c = weigh(flat(q, L), 1, null); if (c) T.push(Object.assign(c, { k: -1, u: 0, ends: [[0, 0, 0, -1]] })); }
      }
      T.sort((a, b) => b.w - a.w);
      const c = T.slice(0, 5).find((c) => c.ends.every((e) => inView(it, e[3] < 0 ? [it.heart[0], 0, it.heart[1]] : it.L[c.k][e[3]])));
      if (!c) continue;
      if (!it.lift) runs++;
      const pad = it.key == on || it.lift ? 10 : PHONE ? 12 : 11;
      for (const p of c.pts) block(p[0] - pad, p[1] - pad, p[0] + pad, p[1] + pad);
      next.set(it.key, { it, L, k: c.k, u: c.u, side: c.side, back: c.back, pts: c.pts, on: it.key == on });
    }
    for (const [key, q] of shown) if (!next.has(key)) gone(q);
    for (const [key, q] of next) {
      const o = shown.get(key);
      if (o && o.on == q.on) Object.assign(q, { g: o.g, path: o.path, s: o.s });
      else { if (o) gone(o); make(q); }
      draw(q);
    }
    shown = next;
    S.n = shown.size;
    S.ms = performance.now() - t;
  }

  let id = 0;
  function make(q) {
    const { it, L } = q;
    q.path = document.createElementNS(NS, "path");
    q.path.id = "nm" + ++id;
    sv.firstChild.append(q.path);
    q.g = document.createElementNS(NS, "g");
    q.g.setAttribute("class", (q.on ? "on " : "") + (it.lift ? "lift" : ""));
    const f = L.f, a = (f * 0.31).toFixed(1), c = (f * 0.47).toFixed(1);
    /* the signs stand upright however the name runs: a diamond on its side is a square */
    q.g.innerHTML = `<text font-size="${f}"><textPath href="#${q.path.id}" startOffset="${(27 + L.sign).toFixed(1)}">${esc(it.name)}</textPath></text>` +
      (it.sign == "x" ? `<text class="s x" font-size="${f}" y="${f * 0.35}">EX</text>` : [...it.sign].map((k) => `<path class="s ${k}" d="${k == "g" ? `M-${a} 0a${a} ${a} 0 1 0 ${2 * a} 0a${a} ${a} 0 1 0-${2 * a} 0z` : k == "b" ? `M-${a}-${a}H${a}V${a}H-${a}z` : `M0-${c}L${c} 0L0 ${c}L-${c} 0z`}"/>`).join(""));
    q.s = [...q.g.querySelectorAll(".s")];
    sv.append(q.g);
    q.g.getBoundingClientRect(); // so that it fades in
    q.g.style.opacity = 1;
  }
  function gone(q) {
    q.g.style.opacity = 0;
    setTimeout(() => (q.g.remove(), q.path.remove()), 220);
  }
  /* The path lies under the letters' feet: a third of their size below the middle. It is longer than the name at both ends, or a browser drops the letters that don't fit */
  function draw(q) {
    const P = q.pts, n = P.length, far = (a, b) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1; return [a[0] + ((a[0] - b[0]) / l) * 24, a[1] + ((a[1] - b[1]) / l) * 24]; },
      Q = [far(P[0], P[1]), ...P, far(P[n - 1], P[n - 2])], f = q.L.f * 0.34,
      R = Q.map((p, i) => { const a = Q[Math.max(0, i - 1)], b = Q[Math.min(Q.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [p[0] - ((b[1] - a[1]) / l) * f, p[1] + ((b[0] - a[0]) / l) * f]; }),
      s = (p) => p[0].toFixed(1) + " " + p[1].toFixed(1);
    let d = "M" + s(R[0]);
    for (let i = 1; i < R.length - 1; i++) d += "Q" + s(R[i]) + " " + s([(R[i][0] + R[i + 1][0]) / 2, (R[i][1] + R[i + 1][1]) / 2]);
    q.path.setAttribute("d", d + "L" + s(R.at(-1)));
    q.s.forEach((e, j) => {
      let g = q.L.f * (q.it.sign == "x" ? 0.65 : 0.5 + 0.88 * j) + 2, i = 1, l = 0;
      while (i < n - 1 && g > (l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))) (g -= l), i++;
      l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) || 1;
      e.setAttribute("transform", `translate(${s([P[i - 1][0] + ((P[i][0] - P[i - 1][0]) * g) / l, P[i - 1][1] + ((P[i][1] - P[i - 1][1]) * g) / l])})`);
    });
  }
  /* Between two layouts: each name goes where its place on the ground went */
  function slide() {
    for (const q of shown.values()) {
      const { it, L, k } = q;
      let P = null;
      if (k < 0) { const c = put(it, [it.heart[0], 0, it.heart[1]]); if (c) P = flat(c, L); }
      else {
        const line = it.L[k], d = v.set(...line[q.u]).distanceTo(cam.position), step = it.lift ? 1 : Math.max(1, Math.min(12, Math.round((9 * d * 0.689) / H / 10))), m = put(it, line[q.u]);
        if (m) {
          const go = (e) => { const o = []; let a = m, s = 0; for (let i = q.u; s < L.need / 2 + 12 && (e < 0 ? i > 0 : i < line.length - 1); ) { i = Math.max(0, Math.min(line.length - 1, i + e * step)); const c = put(it, line[i]); if (!c) break; s += Math.hypot(c[0] - a[0], c[1] - a[1]); o.push([c[0], c[1], s * e]); a = c; } return o; },
            R = [...go(-1).reverse(), [m[0], m[1], 0], ...go(1)];
          if (R.length > 1) P = cut(R, Math.max(R[0][2] + L.need / 2, Math.min(R.at(-1)[2] - L.need / 2, 0)), L.need);
        }
      }
      q.g.style.visibility = P ? "" : "hidden";
      if (!P) continue;
      const c = beside(P, q.side, q.back, L.off);
      /* turned over, it changes sides too, or it would jump across its line */
      if (c.back != q.back) { q.side = -q.side; Object.assign(c, beside(P, q.side, c.back, L.off)); }
      q.back = c.back;
      q.pts = c.pts;
      draw(q);
    }
  }
  function clear() {
    for (const q of shown.values()) gone(q);
    shown = new Map();
  }
  S.frame = () => {
    if (!gl || !M || !show.B) return;
    sv.style.display = S.on ? "" : "none";
    if (!S.on) return;
    W = box.clientWidth;
    H = box.clientHeight;
    PV.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    const at = [M.m, st.r, W, H, ...E.map((x) => x.toPrecision(6))].join(),
      what = [picked(), show.B.length, S.keep.join(), FINE.all.length, (LOOKS.LP || []).length].join(),
      now = performance.now(),
      moved = at != last;
    if (S.m != M) clear(), (S.m = M), (laid = "");
    if (moved && !(laid && now - t0 < (PHONE ? 600 : 250))) (laid = at + what), (t0 = now), lay(show.B);
    else if (moved) {
      slide();
      clearTimeout(later);
      later = setTimeout(() => { t0 = 0; last = ""; PHONE && moving() ? S.frame() : ask(); }, PHONE ? 320 : 130);
    } else if (laid != at + what) (laid = at + what), (t0 = now), lay(show.B);
    last = at;
  };
  S.all = () => [...shown.values()]; // this and fresh() are for names-check.js
  S.fresh = () => (last = laid = "");
  S.set = (on) => {
    S.on = +on;
    last = laid = "";
    if (!on) clear();
    ask();
  };
  /* The name under a point of the screen */
  S.at = (p) => {
    if (S.on) for (const q of shown.values()) if (q.pts.some((c) => Math.hypot(c[0] - p[0], c[1] - p[1]) < (PHONE ? 13 : 9))) return q.it;
    return null;
  };
  S.say = (it) => (it.lift ? liftText(it.I[0]) : named(M.R.runs[it.I[0]]));
  S.tap = (p) => {
    const it = S.at(p);
    if (!it) return false;
    tip();
    sl = it.lift ? it.I[0] : -1;
    sel = it.lift ? null : it.I;
    mark(0);
    paint();
    return true;
  };
  return S;
})();
