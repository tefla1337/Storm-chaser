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

  /* the bare mountain while looking at jumps and cliffs, so the rock and snow show as they are */
  const LY0 = LY;
  LY = (i = HX) => (view_ == "spots" ? { ...st, c: 4 } : LY0(i));

  /* the words are the page's to print, so here this only fetches what the view needs */
  snowUI = () => SV.on && svLoad();

  /* ---- What the page prints ---- */
  const spots = () =>
      (LOC?.[st.m] || []).map((l, i) => {
        const v = (l.v || [])[0];
        return { i, n: l.n + (l.g ? "?" : ""), k: l.k, video: !!v };
      }),
    day = () => X?.d || null,
    tell = () => {
      if (!M || M.m != st.m) return;
      if (view_ == "spots") return up({ spots: spots() });
      if (view_ == "plan")
        return up({
          plan: {
            day: day(),
            days: [...$("fc").querySelectorAll("[data-d]")].map((b) => b.dataset.d).filter((d) => d != "hand"),
            title: $("hd").textContent,
            say: $("sum").textContent,
            care: PL.care || "",
            forecast: X ? $("fsay").textContent : "",
            groups: PL.g.map((g, k) => ({ name: g[0], no: g[2] == 4, color: PIN[g[2] == 4 ? 4 : k], areas: g[1].map((a) => ({ i: a.i, n: a.nm, mark: `${MK[a.h]} ${LV[a.h]}`, why: PL.why(a) })) })),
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
      if (view_ != "spots" && !card.hidden) card.querySelector(".sx")?.click();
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
    if (again) {
      SV.on = +(view_ != "plan");
      SV.m = "avg";
      st.sk = +(view_ != "plan"); // a clear sky, so the shape of the ground shows; the ski plan keeps its forecast light
      if (view_ == "spots") snow = null;
      draw();
      await arrived();
      if (view_ == "snow") for (let i = 0; i < 80 && (M.so === undefined || bdWait); i++) await new Promise((r) => setTimeout(r, 60));
      if (view_ == "spots") await known();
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
    if (q.area != null) pick(q.area + 1, 1);
    if (q.spot != null) {
      await known();
      const l = LOC[st.m][q.spot];
      if (l) SPOT.open(l, null);
    }
    if (q.play && X) play();
    if (q.hour != null && X) setHour(q.hour);
  }
  let line = Promise.resolve();
  addEventListener("message", (e) => {
    if (e.source != parent || !e.data?.stage) return;
    const q = e.data.stage;
    line = line.then(() => set(q)).catch((x) => console.error(x));
  });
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
