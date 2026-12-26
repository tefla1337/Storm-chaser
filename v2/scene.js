/* The sky ahead: a real mountain (drawn from its own laser-scanned ground, tree by tree) under the next 15 days of weather, today at the left.
   Cloud darkens with the snow forecast, flakes fall where snow falls, far-off days are hazy, and the snow at the bottom piles up day by day
   against a snow stake that you drag through time. */
"use strict";
function scene(root, { onpick }) {
  const N = 15,
    sky = $(".sky", root),
    fx = $(".fx", root),
    img = $(".mtn", root),
    cols = $(".cols", root),
    still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let L = [],
    W = 0,
    H = 0,
    dpr = 1,
    flakes = [],
    raf = 0,
    seen = true,
    surface = [], // height of the snow at each day's edge
    back = null; // everything that doesn't move
  const px = (v) => v * dpr;
  const mix = (a, b, t) => a.map((x, i) => x + (b[i] - x) * t),
    rgbOf = (c, a = 1) => `rgba(${c.map(Math.round).join(",")},${a})`;
  const CLEAR = [104, 173, 218],
    DULL = [150, 170, 182],
    STORMY = [70, 88, 101];
  const tone = (c) => (c < 0.55 ? mix(CLEAR, DULL, c / 0.55) : mix(DULL, STORMY, (c - 0.55) / 0.45));
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) % 10000) / 10000;

  /* the sky fills the whole top of the page, headline included */
  function drawSky() {
    const w = Math.round(root.clientWidth / 3),
      h = Math.round(root.clientHeight / 3),
      x = sky.getContext("2d");
    sky.width = w;
    sky.height = h;
    const base = x.createLinearGradient(0, 0, w, 0);
    L.forEach((q, i) => base.addColorStop((i + 0.5) / N, rgbOf(tone(q.cloud))));
    x.fillStyle = base;
    x.fillRect(0, 0, w, h);
    /* clouds: soft puffs, more and darker with more snow, sitting on the ridge */
    seed = 7;
    const head = ($(".head", root).offsetHeight + 0) / 3,
      cw = w / N;
    L.forEach((q, i) => {
      const n = Math.round(q.cloud * 16 + (q.in || 0) * 1.4);
      for (let k = 0; k < n; k++) {
        const r = cw * (0.7 + rnd() * 1.1) * (0.8 + Math.min(1, (q.in || 0) / 10)),
          cx = (i + 0.5 + (rnd() - 0.5) * 1.5) * cw,
          cy = head * (0.72 + rnd() * 0.75) + (q.in || 0) * 1.2 * rnd(),
          lit = rnd() < 0.35,
          c = lit ? mix([246, 249, 250], [150, 165, 175], q.cloud) : mix([200, 212, 219], [44, 60, 72], Math.min(1, q.cloud * 0.9 + (q.in || 0) / 20)),
          p = x.createRadialGradient(cx, cy, 0, cx, cy, r);
        p.addColorStop(0, rgbOf(c, lit ? 0.5 : 0.42));
        p.addColorStop(0.55, rgbOf(c, 0.2));
        p.addColorStop(1, rgbOf(c, 0));
        x.fillStyle = p;
        x.fillRect(cx - r, cy - r, 2 * r, 2 * r);
      }
    });
    const top = x.createLinearGradient(0, 0, 0, head * 1.35);
    top.addColorStop(0, "rgba(13,42,50,.94)");
    top.addColorStop(0.62, "rgba(16,48,57,.74)");
    top.addColorStop(1, "rgba(16,48,57,0)");
    x.fillStyle = top;
    x.fillRect(0, 0, w, h);
  }
  const edge = (x) => {
    /* the snow surface at a point across the scene: day steps, rounded */
    const p = Math.max(0, Math.min(N - 1e-6, (x / W) * N)),
      i = p | 0,
      f = p - i,
      s = f * f * (3 - 2 * f);
    return surface[i] + (surface[i + 1] - surface[i]) * s;
  };
  function layout() {
    dpr = Math.min(2, devicePixelRatio || 1);
    W = fx.clientWidth;
    H = fx.clientHeight;
    fx.width = px(W);
    fx.height = px(H);
    const foot = cols.offsetHeight,
      total = L.reduce((t, q) => t + (q.in || 0), 0),
      room = H * 0.3,
      per = Math.min(room / Math.max(total, 1), W < 700 ? 5 : 7);
    let sum = 0;
    surface = [H - foot - 10];
    for (const q of L) surface.push(H - foot - 10 - (sum += q.in || 0) * per);
    root.per = per;
    seed = 11;
    flakes = L.flatMap((q, i) =>
      Array.from({ length: q.in >= 0.2 ? Math.min(46, Math.round(4 + q.in * 3.2 * (W < 700 ? 0.8 : 2))) : 0 }, () => ({ i, x: (i + rnd() * 1.1 - 0.05) / N, y: rnd(), v: 0.5 + rnd() * 0.8, z: 0.5 + rnd() })),
    );
    paintStill();
  }
  function paintStill() {
    back = document.createElement("canvas");
    back.width = fx.width;
    back.height = fx.height;
    const x = back.getContext("2d"),
      dark = isDark(),
      bg = getComputedStyle(document.body).backgroundColor;
    x.scale(dpr, dpr);
    /* far-off days are hazy: we see them less clearly */
    const haze = x.createLinearGradient(0, 0, W, 0),
      h = dark ? "38,58,64" : "222,232,236";
    haze.addColorStop(0, `rgba(${h},0)`);
    haze.addColorStop(0.3, `rgba(${h},0)`);
    haze.addColorStop(0.62, `rgba(${h},.38)`);
    haze.addColorStop(1, `rgba(${h},.72)`);
    x.fillStyle = haze;
    x.globalCompositeOperation = "source-over";
    x.fillRect(0, 0, W, H);
    /* let the haze fade out upward, into the sky */
    const up = x.createLinearGradient(0, 0, 0, H * 0.35);
    up.addColorStop(0, "rgba(0,0,0,1)");
    up.addColorStop(1, "rgba(0,0,0,0)");
    x.globalCompositeOperation = "destination-out";
    x.fillStyle = up;
    x.fillRect(0, 0, W, H * 0.35);
    x.globalCompositeOperation = "source-over";
    /* the new snow, piled up */
    const path = new Path2D();
    path.moveTo(0, H);
    for (let i = 0; i <= W; i += 3) path.lineTo(i, edge(i));
    path.lineTo(W, edge(W));
    path.lineTo(W, H);
    x.save();
    x.shadowColor = dark ? "rgba(0,0,0,.5)" : "rgba(18,40,43,.28)";
    x.shadowBlur = px(10);
    x.fillStyle = bg;
    if (dark) {
      /* night snow: pale on top, sinking into the page by the time the words start */
      const night = x.createLinearGradient(0, surface.at(-1), 0, surface[0] + 6);
      night.addColorStop(0, "#8fa9b4");
      night.addColorStop(0.75, "#4c6974");
      night.addColorStop(1, bg);
      x.fillStyle = night;
    }
    x.fill(path);
    x.restore();
    x.save();
    x.clip(path);
    for (let k = 0; k < 7; k++) {
      x.beginPath();
      for (let i = 0; i <= W; i += 4) x.lineTo(i, edge(i) + 1 + k * 2.4);
      x.strokeStyle = dark ? `rgba(150,190,205,${0.2 - k * 0.028})` : `rgba(116,162,190,${0.3 - k * 0.042})`;
      x.lineWidth = 2.4;
      x.stroke();
    }
    x.restore();
  }
  /* The stake marks the picked morning; the plate on it reads the pile: all the new snow by then. */
  function stake(x) {
    const i = L.findIndex((q) => q.d === S.day);
    if (i < 0) return;
    const cx = ((i + 0.5) / N) * W,
      y = edge(cx),
      top = y - (W < 700 ? 52 : 74),
      w = W < 700 ? 10 : 13,
      sum = L.slice(0, i + 1).reduce((t, q) => t + (q.show || 0), 0);
    x.save();
    const cut = new Path2D();
    cut.rect(0, 0, W, y + 1.5);
    x.clip(cut);
    x.fillStyle = "#e4431b";
    x.beginPath();
    x.roundRect(cx - w / 2, top, w, H, 2);
    x.fill();
    x.fillStyle = "#fff";
    for (let v = 0; y - 6 - v * 6 > top + 3; v++) x.fillRect(cx - w / 2, y - 6 - v * 6, v % 4 ? w * 0.42 : w, 1.5);
    x.restore();
    if (!sum) return;
    const big = W < 700 ? 17 : 21;
    x.font = `700 ${big}px "Barlow Semi Condensed", sans-serif`;
    const a = `${g(sum)}"`,
      aw = x.measureText(a).width;
    x.font = `500 ${big - 3}px "Barlow Semi Condensed", sans-serif`;
    const b = " by then",
      all = aw + x.measureText(b).width + 16,
      left = Math.max(6, Math.min(W - all - 6, cx - all / 2));
    x.fillStyle = "#e4431b";
    x.beginPath();
    x.roundRect(left, top - big - 9, all, big + 10, 3);
    x.fill();
    x.fillStyle = "#fff";
    x.textBaseline = "middle";
    x.font = `700 ${big}px "Barlow Semi Condensed", sans-serif`;
    x.fillText(a, left + 8, top - big / 2 - 3);
    x.font = `500 ${big - 3}px "Barlow Semi Condensed", sans-serif`;
    x.fillText(b, left + 8 + aw, top - big / 2 - 3);
  }
  function frame(at) {
    raf = 0;
    const x = fx.getContext("2d");
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, fx.width, fx.height);
    x.drawImage(back, 0, 0);
    x.scale(dpr, dpr);
    const t = still ? 0 : at / 1000;
    x.lineCap = "round";
    for (const f of flakes) {
      const X = f.x * W,
        bottom = edge(X),
        y = ((f.y + (t * f.v * 95) / H) % 1) * bottom;
      x.strokeStyle = `rgba(255,255,255,${0.5 + 0.4 * (f.z - 0.5)})`;
      x.lineWidth = 1 + f.z * 0.9;
      x.beginPath();
      x.moveTo(X + Math.sin(t + f.y * 9) * 3, y);
      x.lineTo(X + Math.sin(t + f.y * 9) * 3 - 1.2, y + 2 + f.z * 2.6);
      x.stroke();
    }
    stake(x);
    if (!still && seen && root.isConnected && !document.hidden) raf = requestAnimationFrame(frame);
  }
  const go = () => {
    if (!raf) raf = requestAnimationFrame(frame);
  };
  /* the words under the scene: each day, what it adds, and each storm's total */
  function labels() {
    const wet = (q) => q.show > 0,
      groups = [];
    for (const s of STORMS) {
      const k = s.calls.find((x) => x.site === S.site);
      if (!k) continue;
      const on = L.filter((q) => q.call?.first === k.first && q.show > 0);
      if (on.length) groups.push({ a: on[0].i, b: on.at(-1).i, txt: `${g(k.ml)}"`, name: s.name, id: s.id });
    }
    const end = Math.max(-1, ...L.filter((q) => q.src === "ours").map((q) => q.i)),
      rest = L.filter((q) => q.i > end && q.in != null),
      more = rest.reduce((t, q) => t + q.show, 0);
    if (rest.length > 1 && more >= 1) groups.push({ a: rest[0].i, b: rest.at(-1).i, txt: `${Math.round(more)}"`, name: "Models only", soft: 1 });
    cols.innerHTML = `${L.map(
      (q) =>
        `<button class="dcol${weekend(q.d) ? " we" : ""}${q.src === "ours" ? "" : " soft"}" data-d="${q.d}" aria-pressed="${q.d === S.day}" aria-label="${long(q.d)}: ${q.in == null ? "no snow number" : q.show ? `${g(q.show)} inches` : "dry"}"><b>${wet(q) ? g(q.show) + '"' : ""}</b><span>${wd(q.d)[0]}<i>${wd(q.d).slice(1)}</i></span><em>${num(q.d)}</em></button>`,
    ).join("")}${groups
      .map(
        (x) =>
          `<${x.id ? `a href="#${x.id}"` : "span"} class="brace${x.soft ? " soft" : ""}${x.b - x.a < 2 ? " thin" : ""}" style="grid-column:${x.a + 1}/${x.b + 2}"><b>${x.txt}</b> <span>${esc(x.name)}</span></${x.id ? "a" : "span"}>`,
      )
      .join("")}`;
    $$(".dcol", cols).forEach((b) => (b.onclick = () => pick(b.dataset.d)));
  }
  function pick(d) {
    if (d === S.day) return;
    S.day = d;
    $$(".dcol", cols).forEach((b) => b.setAttribute("aria-pressed", b.dataset.d === d));
    if (still || !raf) go();
    onpick();
  }
  const from = (e) => {
    const r = fx.getBoundingClientRect(),
      i = Math.max(0, Math.min(N - 1, Math.floor(((e.clientX - r.left) / r.width) * N)));
    pick(L[i].d);
  };
  let held = false;
  fx.onpointerdown = (e) => {
    held = true;
    fx.setPointerCapture(e.pointerId);
    from(e);
  };
  fx.onpointermove = (e) => held && from(e);
  fx.onpointerup = fx.onpointercancel = () => (held = false);
  function set() {
    L = line(S.site);
    const m = MTN[S.site];
    img.src = `assets/scene-${m.pic}.webp`;
    img.style.objectPosition = `${m.x}% 0`;
    img.alt = `${both(S.site)}, drawn from its own terrain and trees`;
    labels();
    drawSky();
    layout();
    go();
  }
  const ro = new ResizeObserver(() => {
    if (!root.isConnected) return ro.disconnect();
    if (!L.length || (fx.clientWidth === W && fx.clientHeight === H)) return;
    drawSky();
    layout();
    go();
  });
  ro.observe(root);
  new IntersectionObserver(([e]) => {
    seen = e.isIntersecting;
    if (seen) go();
  }).observe(root);
  document.addEventListener("visibilitychange", () => root.isConnected && go());
  set();
  return { set, redraw: () => (drawSky(), layout(), go()) };
}
