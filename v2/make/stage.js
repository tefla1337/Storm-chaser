/* Our addition to the storm map's page, put in by stage.py: the map alone, filling its frame, with the page around it (v2/onmountain.js) giving the orders and printing the words.
   In:  {stage: {m, view: "snow" | "plan" | "spots", snow: {v, end, ft}, day, area, spot, hour, play, home}}   Out: {stage: {ready | drawn | snow | plan | spots | hour | picked}} */
const STAGE = (() => {
  const X_ = document.createElement("div"),
    card = $("spot"),
    up = (q) => parent.postMessage({ stage: q }, "*"),
    calm = () => matchMedia("(prefers-reduced-motion:reduce)").matches;
  X_.id = "stgx";
  X_.append($("read"), card, card.nextElementSibling || $("shd").parentNode);
  document.body.append(box, X_);
  box.scrollIntoView = card.scrollIntoView = () => {}; // a frame that scrolls takes the page around it along
  let snow = null,
    view_ = "",
    came = false,
    was = null; // the mountain and resort the view was last set for

  /* The new snow of one morning, set so that the stake reads the number the page gives us (one number per place). Where it is deeper or thinner than the stake comes from the
     map's own method (make/RULE-16.md): the models' pattern where they have that morning, then height, then wind. */
  surface = () => {
    const B = BD?.maps[st.m];
    if (!snow || !B || !M || M.m != st.m || !M.so) return null;
    const id = [st.m, snow.v, snow.end, BD.made].join();
    if (M.sf?.id == id) return M.sf;
    const { w, h, z, q } = ground20(),
      n = w * h,
      k = BD.ends.findIndex((e) => Date.parse(e) == Date.parse(snow.end)),
      wind = k >= 0 && B.wind[k],
      E = (ft) => Math.min(1.6, Math.max(0.4, 1 + (B.g * (ft - B.ref)) / 1000)),
      ms = k < 0 ? [] : runOf("avg", k) ? THREE_ : runOf("nbm", k) ? ["nbm"] : [],
      L = ms.map((m) => given(m, k, ms.length > 1)[0].map((p) => [p[0], p[1], p[3] / E(p[2]) / ms.length])),
      C = 10,
      W = Math.ceil(w / C) + 2,
      H = Math.ceil(h / C) + 2,
      near = (P, x, y) => {
        let a = 0,
          b = 0;
        for (const p of P) {
          const g = Math.exp(-((p[0] - x) ** 2 + (p[1] - y) ** 2) / 4.5e6);
          a += g * p[2];
          b += g;
        }
        return b ? a / b : 0;
      },
      V = new Float32Array(n),
      fill = (flat) => {
        const r = new Float32Array(W * H);
        for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) r[j * W + i] = flat ? 1 : L.reduce((t, P) => t + near(P, (2 * C * i + 0.5) * 10, (2 * C * j + 0.5) * 10), 0);
        for (let j = 0; j < h; j++) {
          const y = (j / C) | 0,
            b = j / C - y;
          for (let i = 0; i < w; i++) {
            const x = (i / C) | 0,
              a = i / C - x,
              c = y * W + x,
              o = j * w + i;
            let u = 0;
            if (wind) for (let d = 0; d < 8; d++) if (wind.q[d]) u += (wind.q[d] * q[d * n + o]) / 127;
            V[o] = ((r[c] * (1 - a) + r[c + 1] * a) * (1 - b) + (r[c + W] * (1 - a) + r[c + W + 1] * a) * b) * E(z[o]) * Math.min(1.15, Math.max(0.85, 1 + u / 2));
          }
        }
        /* what it says at the stake; with no stake on this map (Highlands), at the height of the stake our number is made for */
        if (B.stake) return at(B.stake[0], B.stake[1]);
        let t = 0,
          c = 0;
        for (let o = 0; o < n; o++) if (Math.abs(z[o] - snow.ft) < 150) (t += V[o]), c++;
        return c ? t / c : 0;
      },
      at = (x, y) => {
        const u = Math.min(w - 1.001, Math.max(0, (x / 10 - 0.5) / 2)),
          v = Math.min(h - 1.001, Math.max(0, (y / 10 - 0.5) / 2)),
          i = u | 0,
          j = v | 0,
          f = u - i,
          g = v - j,
          o = j * w + i;
        return (V[o] * (1 - f) + V[o + 1] * f) * (1 - g) + (V[o + w] * (1 - f) + V[o + w + 1] * f) * g;
      };
    let ref = L.length ? fill() : 0;
    const shape = ref >= 0.25; // with next to nothing in the models, their pattern means nothing
    if (!shape) ref = fill(1);
    let lo = 1e9,
      hi = 0;
    for (let o = 0; o < n; o++) {
      const v = (V[o] *= snow.v / ref);
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    const s = [0.5, 1, 2, 3, 5].find((s) => Math.floor(hi / s) - Math.floor(lo / s) < 7) || 10,
      a = Math.floor(lo / s),
      e = Math.floor(hi / s),
      bands = [];
    for (let b = a; b <= e; b++) bands.push({ b, c: inchCol((b + 0.5) * s), t: b ? `${b * s}–${(b + 1) * s}"` : `under ${s}"` });
    const F = (M.sf = { id, k, s, a, bands, at, wind, dry: hi < 0.1, of: (v) => bands[Math.min(bands.length - 1, Math.max(0, Math.floor(v / s) - a))] });
    F.areas = M.R.areas
      .map((a, i) => {
        const p = M.R.runs.flatMap((r, j) => (a.r.includes(r[0]) ? M.pts[j] : []));
        return { a, i, v: over(p, at) ?? at(a.x, a.y) };
      })
      .sort((p, q) => q.v - p.v);
    return F;
  };

  /* Scout: the bare mountain, so the rock and snow show as they are, unless the page asks for steepness (2) or sun (1) */
  const LY0 = LY;
  let color = 4,
    adding = false;
  LY = (i = HX) => (view_ == "scout" ? { ...st, c: color == 1 ? (adding ? 4 : 6) : color, hr: 0 } : LY0(i));
  const comp0 = comp;
  comp = () => (comp0(), MEASURE.draw());
  const show0 = show;
  show = () => (show0(), NAMES.frame());
  /* The sun on a date: a moment is drawn at once, so it follows the slider; a whole day takes about a second to add up, and its picture then stays */
  let sunDay = null;
  async function shine() {
    const on = +(view_ == "scout" && color == 1);
    if (on != SUNDATE.on) {
      SUNDATE.on = on;
      LU.cs.value = on; // a clear sky over it
      relight();
    }
    if (!on || !sunDay || !M) return;
    const key = `${sunDay.d}@${sunDay.t ?? "day"}`;
    if (sunDay.t == null) {
      up({ sunning: 1 });
      adding = true; // no colors meanwhile, or the last ones stand under this one's legend
      setLay(lk(LY()));
      const done = await SUNDATE.whole(sunDay.d);
      adding = false;
      if (!done) return;
      if (!sunDay || sunDay.t != null || `${sunDay.d}@day` != key) return;
    }
    SUNDATE.key = key;
    for (const [k, x] of TX) if (k[0] == "x" && k != "x" + key) x.dispose(), TX.delete(k); // one picture at a time is enough
    fade++;
    setLay(lk(LY()));
    up({ sunning: 0 });
  }

  /* What is picked on the map goes to the page, which prints it: a run, a whole area, or a known spot */
  const paint0 = paint,
    pick0 = pick,
    spot0 = SPOT.open;
  let told = "";
  paint = (...a) => {
    const r = paint0(...a),
      names = sel ? [...new Set(sel.map((i) => M.R.runs[i][0]))] : [],
      key = M && sl >= 0 ? `${st.m} lift ${sl}` : M && names.length == 1 ? st.m + names[0] : "";
    if (key != told) {
      told = key;
      if (key && sl >= 0) up({ lift: liftCard(sl) });
      else if (key) {
        const c = runCard(sel[0]),
          again = (n) =>
            setTimeout(() => {
              if (told != key || !sel) return;
              const d = runCard(sel[0]);
              if (d.cliff > c.cliff) up({ run: Object.assign(c, d) });
              if (n) again(n - 1);
            }, 2500);
        up({ run: c });
        if (typeof LINES != "undefined" && LINES.worst && !c.zone) again(4);
      }
    }
    return r;
  };
  pick = (n, go) => {
    pick0(n, go);
    const a = PL.a?.[n - 1] || M?.R.areas[n - 1];
    if (a) up({ area: { i: n - 1, n: a.nm || short(a.n), lo: a.e[0], hi: a.e[1], mean: a.e[2], steep: a.e[3], sun: hrs(M.R.areas[n - 1]), mark: a.h == null ? "" : `${MK[a.h]} ${LV[a.h]}`, runs: M.R.areas[n - 1].r.filter((x) => M.R.runs.some((r) => r[0] == x)).map((x) => ({ n: x, st: M.R.st?.r[x] || "", back: back(M.R, x) })) } });
  };
  SPOT.open = (l, p) => {
    if (p) up({ spot: LOC[st.m].indexOf(l) });
    return spot0(l, p);
  };
  /* A lift in numbers. Its length is the cable's, which hangs a little over the ground */
  function liftCard(i) {
    const l = M.R.lifts[i],
      P = LOOKS.LP?.[i] || M.lf[i].flat().map((p) => [p[0], hAt(...p), p[1]]),
      y = M.lf[i].flat().map((p) => hBase(...p));
    return { n: l[0], kind: l[2], top: Math.round((Math.max(...y) * FT) / 10) * 10, foot: Math.round((Math.min(...y) * FT) / 10) * 10, len: P.reduce((t, p, k) => (k ? t + Math.hypot(...p.map((v, j) => v - P[k - 1][j])) : 0), 0) * FT };
  }
  function pickLift(i) {
    if (!M?.R.lifts[i]) return;
    tip();
    sl = i;
    sel = null;
    mark(0);
    paint();
    fit({ at0: M.lf[i].flatMap((l) => l.flatMap((p, k) => (k ? [0.25, 0.5, 0.75, 1].map((t) => [l[k - 1][0] + (p[0] - l[k - 1][0]) * t, l[k - 1][1] + (p[1] - l[k - 1][1]) * t]) : [p]))) });
  }
  /* Everything that can be looked for by name, with the resort where a map holds two. A run that is in no area belongs to the area nearest it */
  function find() {
    const two = M.R.areas.some((a) => /^Snowbird: /.test(a.n)),
      near = (x, y) => (two ? M.R.areas.reduce((a, b) => (Math.hypot(a.x - x, a.y - y) <= Math.hypot(b.x - x, b.y - y) ? a : b)).n.split(":")[0] : ""),
      runs = new Map();
    M.R.runs.forEach((r, i) => {
      const was = runs.get(r[0]),
        hard = r[2] ? Math.max(...r[2]) : null;
      if (was) return void (was.l = Math.max(was.l ?? -1, hard ?? -1));
      const L = two ? M.R.areas.filter((a) => a.r.includes(r[0])).map((a) => a.n.split(":")[0]) : [];
      runs.set(r[0], { k: "run", n: r[0], l: hard, r: L.length ? (L.includes(st.r) ? st.r : L[0]) : near(...M.mid[i]) });
    });
    return [
      ...runs.values(),
      ...M.R.lifts.map((l, i) => ({ k: "lift", n: l[0], i, t: l[2], r: near(...M.lf[i].flat().reduce((p, q) => (hBase(...q) < hBase(...p) ? q : p))) })),
      ...M.R.areas.map((a, i) => ({ k: "area", n: short(a.n), i, r: two ? a.n.split(":")[0] : "" })),
    ].map((q) => (q.r && q.r != st.r ? q : { ...q, r: "" }));
  }

  /* One run in numbers, off the same ground the map draws */
  function runCard(i) {
    const R = M.R,
      r = R.runs[i],
      zone = M.zs.some((z) => z.i == i) && !M.ln[i].length,
      all = R.runs.flatMap((q, j) => (q[0] == r[0] ? [j] : [])),
      row = rows(R).get(r[0]),
      sun = zone ? null : SUNDATE.run(all.flatMap((j) => M.pts[j]), (view_ == "scout" && sunDay?.d) || st.f || sunDay?.d || new Date().toISOString().slice(0, 10));
    let hi = -1e9,
      lo = 1e9,
      steep = 0;
    /* A height every 5 m along each piece, however far apart the line's own corners are */
    const S5 = all.flatMap((j) =>
      M.pts[j].filter((L) => L.length > 1).map((L) => {
        const p = [];
        let len = 0;
        for (let k = 1; k < L.length; k++) {
          const [a, b] = [L[k - 1], L[k]],
            n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 5));
          for (let t = k > 1 ? 1 : 0; t <= n; t++) {
            const x = a[0] + ((b[0] - a[0]) * t) / n,
              y = a[1] + ((b[1] - a[1]) * t) / n,
              h = hBase(x, y);
            p.push([x, y, h]);
            hi = Math.max(hi, h);
            lo = Math.min(lo, h);
          }
        }
        const run = [0];
        for (let k = 1; k < p.length; k++) {
          const d = Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1]);
          run.push(run[k - 1] + d);
          len += Math.hypot(d, p[k][2] - p[k - 1][2]);
        }
        /* the steepest 100 ft of slope: the first point back that is 30 m away along the ground */
        for (let k = 1, f = 0; k < p.length; k++) {
          while (Math.hypot(run[k] - run[f + 1], p[k][2] - p[f + 1][2]) >= 30) f++;
          if (Math.hypot(run[k] - run[f], p[k][2] - p[f][2]) >= 28) steep = Math.max(steep, (Math.atan(Math.abs(p[k][2] - p[f][2]) / (run[k] - run[f])) * 180) / Math.PI);
        }
        return { ends: [p[0], p.at(-1)], len };
      }),
    );
    /* Forks and cut-offs share a name, so its length is the longest way down it, not every piece added up */
    let left = 20000;
    const reach = (at, used) => {
      let best = 0;
      S5.forEach((s, k) => {
        if (used.has(k) || --left < 0) return;
        [0, 1].forEach((e) => {
          if (at && Math.hypot(s.ends[e][0] - at[0], s.ends[e][1] - at[1]) > 15) return;
          best = Math.max(best, s.len + reach(s.ends[1 - e], new Set(used).add(k)));
        });
      });
      return best;
    };
    /* the sharper page stripes a line where it goes over a cliff; it can tell once the fine ground there has loaded */
    const cliff = zone || typeof LINES == "undefined" || !LINES.worst ? 0 : Math.max(0, ...all.map(LINES.worst));
    const len = zone || S5.length > 12 ? 0 : reach(null, new Set());
    return { n: r[0], zone, mark: r[2] ? r[2].map((l) => `${MK[l]} ${lvn(l)}`).join(", ") : "", osm: !!r[3], st: R.st?.r[r[0]] || "", when: R.st ? when(R) : "", back: back(R, r[0]) ? lastOpen(R, r[0]).replace(/[()]/g, "").trim() || "on hold" : "", top: Math.round((hi * FT) / 10) * 10, foot: Math.round((lo * FT) / 10) * 10, len: len ? len * FT : null, steep: zone || !steep ? null : Math.round(steep), sun, cliff };
  }

  /* the words are the page's to print, so here this only fetches what the view needs */
  snowUI = () => SV.on && svLoad();

  /* ---- What the page prints ---- */
  const spots = () =>
      (LOC?.[st.m] || []).map((l, i) => {
        const v = (l.v || [])[0];
        return { i, n: l.n + (l.g ? "?" : ""), k: l.k, video: !!v };
      }),
    day = () => X?.d || null,
    /* where the plan's sentence sends you while the light is flat, as an area to tap: it isn't always in one of the numbered groups */
    trees = () => {
      const q = /likely flat (until .+?), so start (?:at|near the trees at) (.+?)\. Once/.exec(PL.say),
        a = q && Object.values(PL.a || {}).find((a) => a.nm && nam(a) == q[2]);
      return a ? { i: a.i, n: a.nm, until: q[1], mark: a.h == null ? "" : `${MK[a.h]} ${LV[a.h]}` } : null;
    },
    /* the plan's sentence goes from the first group to the third; the second belongs between them */
    inOrder = (s) => {
      const q = PL.g?.find((g) => /^Then these/.test(g[0]))?.[1][0];
      return q ? s.replace(/ Then head to (.+?), where shade/, (_, x) => ` Then ski ${nam(q)} before the afternoon sun, and finish at ${x}, where shade`) : s;
    },
    tell = () => {
      if (!M || M.m != st.m) return;
      up({ find: find() });
      if (view_ == "scout") return;
      if (view_ == "plan")
        return up({
          plan: {
            day: day(),
            of: st.m + (st.r ? ":" + st.r : ""),
            tot: X ? X.tot : null,
            levels: lvls(M.R).map((l) => ({ l, n: LV[l].replace(" terrain", "") })),
            col: X ? X.col.map((x) => x && { sun: x.sun >= 250, snow: x.snow || 0, mph: x.mph, dir: x.dir }) : [],
            shade: st.c,
            days: [...$("fc").querySelectorAll("[data-d]")].map((b) => b.dataset.d).filter((d) => d != "hand"),
            title: $("hd").textContent,
            say: inOrder($("sum").textContent.replace(/ Left out: .*$/, "")), // the page says that in a line of its own
            care: PL.care || "",
            first: trees(),
            shut: Object.values(PL.a || {}).flatMap((a) => (a.shut ? [short(M.R.areas[a.i].n)] : (a.out || []).filter((n) => !/^the rest of /.test(n))).map((n) => ({ i: a.i, n }))),
            list: M.R.st?.d || null,
            forecast: X ? $("fsay").textContent : "",
            groups: PL.g.filter((g) => g[2] != 4).map((g, k) => ({ name: g[0], color: PIN[k], areas: g[1].map((a) => ({ i: a.i, n: a.nm, part: a.part, hope: a.hope, mark: `${MK[a.h]} ${LV[a.h]}`, why: PL.why(a) })) })),
          },
        });
      const F = surface();
      if (!F) return up({ snow: { none: BD ? 1 : 2 } });
      const A = ours(F);
      up({
        snow: {
          end: snow.end,
          bands: F.bands
            .slice()
            .reverse()
            .map((b) => ({ t: b.t, c: rgb(b.c), ink: inkOn(b.c), areas: A.filter((q) => F.of(q.v) == b).map((q) => ({ i: q.i, n: short(q.a.n) })) }))
            .filter((b) => b.areas.length),
          wind: F.wind && F.wind.mph >= 12 ? { mph: F.wind.mph, from: F_[Math.round(F.wind.dir / 45) % 8] } : null,
          lean: !!F.wind,
        },
      });
    };

  /* ---- Orders ---- */
  const known = async () => {
      if (!LOC) for (let i = 0; i < 40 && !LOC; i++) await new Promise((r) => setTimeout(r, 100));
    },
    arrived = async () => {
      for (;;) {
        if (M && M.m == st.m && box.querySelector("canvas")?.dataset.drawn == st.m) return;
        await new Promise((r) => setTimeout(r, 60));
      }
    };
  /* A slow swing from the low view of the page's picture up to the working view */
  function swoop(c) {
    if (!gl || !c) return;
    const t1 = ctl.target.clone(),
      p1 = cam.position.clone(),
      rad = Math.PI / 180,
      x = c.at[0] * M.R.w,
      y = c.at[1] * M.R.h,
      t0 = new THREE.Vector3(x, hAt(x, y) + c.up, y),
      r = c.dist * 0.78, // the picture has a longer lens
      d = r * Math.cos(c.el * rad),
      p0 = new THREE.Vector3(x - Math.sin(c.az * rad) * d, t0.y + Math.sin(c.el * rad) * r, y + Math.cos(c.az * rad) * d);
    if (calm()) return;
    const s0 = new THREE.Spherical().setFromVector3(p0.clone().sub(t0)),
      s1 = new THREE.Spherical().setFromVector3(p1.clone().sub(t1)),
      dth = Math.atan2(Math.sin(s1.theta - s0.theta), Math.cos(s1.theta - s0.theta)),
      me = ++fly,
      m = M,
      set = (k) => {
        ctl.target.lerpVectors(t0, t1, k);
        cam.position.copy(ctl.target).add(new THREE.Vector3().setFromSpherical(new THREE.Spherical(s0.radius * (s1.radius / s0.radius) ** k, s0.phi + (s1.phi - s0.phi) * k, s0.theta + dth * k)));
        ctl.update();
        ask();
      };
    set(0);
    let T = 0;
    const step = (now) => {
      if (me != fly || M != m) return;
      T ||= now + 900; // hold the picture a moment first
      const u = Math.min(1, Math.max(0, (now - T) / 2600));
      if (u) set(u * u * (3 - 2 * u));
      if (u < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  /* The working view: this resort's own runs fill the frame, seen from the trail map's side and low enough to read as a mountain */
  function home() {
    if (!gl || !M) return;
    const I = M.R.runs.map((r, i) => (mine(M.R).some((a) => a.r.includes(r[0])) ? i : -1)).filter((i) => i >= 0),
      Q = I.flatMap((i) => M.pts[i].flat()).filter((p) => inn(...p)),
      P = Q.filter((_, i) => i % Math.ceil(Q.length / 500) == 0).map((p) => new THREE.Vector3(p[0], hAt(...p), p[1]));
    if (!P.length) return view(1);
    const lo = P[0].clone(),
      hi = P[0].clone();
    P.forEach((p) => (lo.min(p), hi.max(p)));
    const az = Math.PI - FACE[M.m] / 57.3 + Math.PI,
      tall = box.clientWidth < box.clientHeight,
      el = tall ? 0.72 : 0.56,
      d = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)),
      R = new THREE.Vector3(Math.cos(az), 0, -Math.sin(az)),
      U = d.clone().cross(R),
      ty = Math.tan(19 / 57.3),
      tx = (ty * box.clientWidth) / box.clientHeight,
      C = lo.add(hi).multiplyScalar(0.5);
    let k = 1100;
    /* twice: once for how far, once more with the middle of the picture put back in the middle */
    for (let n = 0; n < 3; n++) {
      let a = [9, 9, -9, -9];
      k = 1100;
      P.forEach((p) => {
        const v = p.clone().sub(C),
          z = v.dot(d);
        k = Math.max(k, z + Math.abs(v.dot(R)) / tx / 0.94, z + Math.abs(v.dot(U)) / ty / 0.86);
      });
      P.forEach((p) => {
        const v = p.clone().sub(C),
          z = k - v.dot(d),
          x = v.dot(R) / z / tx,
          y = v.dot(U) / z / ty;
        a = [Math.min(a[0], x), Math.min(a[1], y), Math.max(a[2], x), Math.max(a[3], y)];
      });
      C.addScaledVector(R, ((a[0] + a[2]) / 2) * k * tx).addScaledVector(U, ((a[1] + a[3]) / 2) * k * ty);
    }
    ctl.target.copy(C);
    cam.position.copy(C).addScaledVector(d, Math.min(k, 16000));
    ctl.update();
    ask();
  }
  $("v1").onclick = home;
  async function set(q) {
    let again = false;
    if (q.m) {
      const [m, r] = q.m.split(":");
      if (m != st.m || (r || "") != st.r) {
        came &&= m == st.m;
        st.m = m;
        st.r = r || "";
        sel = null;
        again = true;
      }
    }
    if (q.view && q.view != view_) {
      view_ = q.view;
      again = true;
      if (view_ != "scout" && !card.hidden) card.querySelector(".sx")?.click();
      sel = null;
    }
    if (q.snow && JSON.stringify(q.snow) != JSON.stringify(snow)) {
      snow = q.snow;
      again = true;
    }
    if (q.day) {
      if (st.f != q.day) again = true;
      st.f = q.day;
    }
    if (q.levels && JSON.stringify(q.levels) != JSON.stringify(st.k)) {
      st.k = q.levels;
      again = true;
    }
    if (q.color != null) color = q.color;
    if (q.sun) sunDay = q.sun;
    if (again) {
      SV.on = +(view_ != "plan");
      SV.m = "avg";
      st.v = +(view_ == "plan"); // wind blows only in the ski day
      if (view_ == "scout") st.k = [];
      st.sk = +(view_ != "plan"); // a clear sky, so the shape of the ground shows; the ski plan keeps its forecast light
      if (view_ == "scout") snow = null;
      draw();
      await arrived();
      if (view_ == "snow") for (let i = 0; i < 80 && (M.so === undefined || bdWait); i++) await new Promise((r) => setTimeout(r, 60));
      if (view_ == "scout") await known();
      await paint();
      if (came && was != st.m + st.r) home();
      was = st.m + st.r;
      if (!came) {
        came = true;
        up({ drawn: st.m });
        home();
        swoop(q.from);
      }
      tell();
    }
    else if (q.color != null && color != 1) paint();
    if (again || q.color != null || q.sun) await shine();
    if (q.area != null) pick(q.area + 1, 1);
    if (q.run) pickRun(q.run, 0);
    if (q.lift != null) pickLift(q.lift);
    if (q.none) {
      sel = null;
      sl = -1;
      SPOT.close(st.m);
      paint();
    }
    if (q.rock) $("rkO").onclick();
    if (q.home) home();
    if (q.above) view(2);
    if (q.zoom) turn(q.zoom);
    if (q.spot != null) {
      await known();
      const l = LOC[st.m][q.spot];
      if (l) SPOT.open(l, null);
    }
    if (q.play && X) play();
    if (q.hour != null && X) setHour(q.hour);
  }
  /* A phone that couldn't keep up draws without the 3D rock; the page offers it back */
  const note0 = ROCK.note;
  ROCK.note = (...a) => {
    note0(...a);
    up({ norock: !$("rkB").hidden });
  };
  let line = Promise.resolve(),
    queued = null;
  addEventListener("message", (e) => {
    if (e.origin != location.origin || !e.data?.stage) return; // not e.source: Safari gives another window than `parent` here, and the map then waits forever
    const q = e.data.stage;
    if (q.names != null) NAMES.set(q.names);
    if (q.keep) (NAMES.keep = q.keep), M && ask();
    if (q.names != null || q.keep) return;
    if (q.measure != null) {
      /* at once, not after what is being drawn, or the first click still opens a run */
      MEASURE.set(q.measure);
      ask();
    }
    if (q.sun && !q.view && q.color == null) {
      /* a slider sends more moments than can be drawn: only the newest counts */
      const idle = !queued;
      queued = q;
      if (idle) line = line.then(() => { const n = queued; queued = null; return set(n); }).catch(console.error).then(() => new Promise(requestAnimationFrame));
      return;
    }
    line = line.then(() => set(q)).catch((x) => (console.error(x), came || up({ failed: 1 })));
  });
  addEventListener("keydown", (e) => e.key == "/" && (e.preventDefault(), up({ seek: 1 }))); // the search box is the page's
  new MutationObserver(() => X && !SV.on && up({ hour: { i: HX, say: $("hxl").textContent, playing: $("hp").textContent == "Pause" } })).observe($("hxl"), { childList: true, characterData: true, subtree: true });
  new MutationObserver(() => up({ picked: $("read").textContent })).observe($("read"), { childList: true, characterData: true, subtree: true });
  /* Where a page can't play a video (this one's a copy with no player allowed), the card links straight to it */
  if (new URLSearchParams(location.search).get("noplay"))
    new MutationObserver(() => {
      const b = card.querySelector(".vb"),
        a = [...card.querySelectorAll(".vt a")].at(-1),
        first = card.querySelector(".vt a");
      if (!b || !first) return;
      const t = b.querySelector(".vp")?.textContent || "Play",
        k = document.createElement("a");
      Object.assign(k, { href: first.href, target: "_blank", rel: "noopener", className: "out", textContent: `${t.replace("Play", "Watch")} on YouTube` });
      b.replaceWith(k);
      first.remove();
      if (a == first) card.querySelectorAll(".vt").forEach((v) => v.children.length > v.querySelectorAll("[hidden]").length || v.remove());
    }).observe(card, { childList: true });
  const wait = setInterval(() => {
    if (!D) return;
    clearInterval(wait);
    up({ ready: Object.keys(D) });
  }, 40);
  return { set, get cam() { return [cam.position.toArray(), ctl.target.toArray()]; } };
})();
