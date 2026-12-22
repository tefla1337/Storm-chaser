/* Map drawing for the web app: the European flow map and the NBM snow maps. Number grids come from pipeline/app_maps.py. */
"use strict";
const SNOW = [
  [1, "#b9d7ea"],
  [2, "#8bb8de"],
  [3, "#5e93cb"],
  [4, "#3a6bb0"],
  [6, "#3b2a8c"],
  [8, "#5b2496"],
  [10, "#8a2a9e"],
  [12, "#c23a9a"],
  [14, "#e8589a"],
  [16, "#f28b8b"],
  [18, "#f3b27a"],
  [21, "#e9d08a"],
  [24, "#b98f5a"],
];
/* Water in 6 hours, inches: snow in blue to purple, rain in green. */
const SNOWY = [
    [0.01, "#c3d5ec"],
    [0.1, "#8fa9d9"],
    [0.25, "#6b7cc6"],
    [0.5, "#5a4fb0"],
    [0.75, "#5b2496"],
    [1, "#8a2a9e"],
    [1.5, "#c23a9a"],
  ],
  RAINY = [
    [0.01, "#cdeab9"],
    [0.1, "#97d287"],
    [0.25, "#5db562"],
    [0.5, "#2f934a"],
    [0.75, "#177038"],
    [1, "#0c5230"],
    [1.5, "#083a2c"],
  ];
const VIEWS = {
  west: { name: "The West", lon: -112.5, lat: 40.5, w: 0.42, h: 0.34 },
  wide: { name: "Pacific to Plains", lon: -122, lat: 41, w: 0.62, h: 0.5 },
};
const LAYERS = {
  track: {
    name: "Storm track",
    says: "One run of the European model, the high-resolution one. Color is the water that falls in the 6 hours ending at the time shown: blue to purple as snow, green as rain (freezing rain and sleet show as rain). Black lines are sea-level pressure, lightly smoothed; L and H mark the centers. Dashed lines are thickness, a stand-in for how cold the air is: blue is 540 and colder, red is warmer. Past about day 5, read it as one possible track, not the forecast.",
  },
  shape: {
    name: "Troughs and ridges",
    unit: "m",
    file: null,
    says: "Lines show the height of the 500 mb surface, about 18,000 ft up. Wind roughly follows them, left to right. Blue is a trough (lower than normal: cold, stormy). Red is a ridge (higher than normal: mild, dry). Colors are in meters from the 1991 to 2020 average.",
    stops: [
      [-1e9, "#08306b"],
      [-300, "#1f5aa6"],
      [-220, "#4a8ac6"],
      [-150, "#8dbbe0"],
      [-90, "#c3dbee"],
      [-40, null],
      [40, "#f8d3c0"],
      [90, "#efa385"],
      [150, "#d9694f"],
      [220, "#b5332e"],
      [300, "#7a0c1c"],
    ],
    key: ["-300", "-220", "-150", "-90", "-40", "avg", "+40", "+90", "+150", "+220", "+300"],
  },
  wet: {
    name: "Where it's stormy",
    unit: "%",
    file: "wet",
    says: 'The share of the 51 European members with 0.2" or more of water in the 24 hours up to the time shown. It shows where a storm is likely, not how much snow falls.',
    stops: [
      [-1, null],
      [10, "#d5e6f2"],
      [20, "#a9cbe4"],
      [35, "#6fa3d2"],
      [50, "#3a6bb0"],
      [65, "#3b2a8c"],
      [80, "#6a2499"],
      [90, "#c23a9a"],
    ],
    key: ["<10%", "10", "20", "35", "50", "65", "80", "90+"],
  },
  jet: {
    name: "Jet stream",
    unit: "kt",
    file: "jet",
    says: "Average wind speed near 34,000 ft. Storms ride along the jet and get their lift at its edges. Past about a week the average smooths it out, so a weak jet far out can just mean the members disagree.",
    stops: [
      [-1, null],
      [50, "#d9ece4"],
      [70, "#a5d3c4"],
      [90, "#f3dd8a"],
      [110, "#f0ab54"],
      [130, "#dd6b3a"],
      [150, "#b02e4c"],
      [175, "#6d1259"],
    ],
    key: ["<50 kt", "50", "70", "90", "110", "130", "150", "175+"],
  },
  spread: {
    name: "Where it's uncertain",
    unit: "m",
    file: "spread",
    says: "How far apart the 51 members are on the height of the 500 mb surface. Darker means they disagree on where the troughs and ridges are, so trust the picture less there.",
    stops: [
      [-1, null],
      [30, "#eadff0"],
      [50, "#cfb5de"],
      [75, "#ad85c6"],
      [100, "#8558ab"],
      [130, "#5d3488"],
      [165, "#371a5c"],
    ],
    key: ["<30 m", "30", "50", "75", "100", "130", "165+"],
  },
};

const cache = {};
const getJSON = (u) =>
  (cache[u] ||= fetch(u, { cache: "no-cache" })
    .then((r) => {
      if (!r.ok) throw Error(u + " " + r.status);
      return r.json();
    })
    .catch((e) => {
      delete cache[u];
      throw e;
    }));
const css = (v) => {
  const s = document.createElement("i");
  s.style.color = `var(${v})`;
  document.body.append(s);
  const c = getComputedStyle(s).color;
  s.remove();
  return c;
};
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));

function bytes(b64) {
  const s = atob(b64),
    a = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  return a;
}
/* A frame as floats, NaN where there is no value. */
function decode(g, k, scale = 1) {
  const f = g.frames[k];
  if (f.v) return f.v;
  const a = bytes(f.b),
    v = new Float32Array(g.nx * g.ny);
  if (g.delta) {
    const d = new DataView(a.buffer);
    for (let j = 0, p = 0; j < g.ny; j++) for (let i = 0, s = 0; i < g.nx; i++, p++) v[p] = s += d.getInt16(2 * p, true);
  } else for (let p = 0; p < v.length; p++) v[p] = a[p] === 255 ? NaN : a[p] * scale;
  return (f.v = v);
}
const at = (v, nx, ny, x, y) => {
  if (!(x >= 0 && y >= 0 && x <= nx - 1 && y <= ny - 1)) return NaN;
  const i = Math.min(x | 0, nx - 2),
    j = Math.min(y | 0, ny - 2),
    a = x - i,
    b = y - j,
    p = j * nx + i;
  return (v[p] * (1 - a) + v[p + 1] * a) * (1 - b) + (v[p + nx] * (1 - a) + v[p + nx + 1] * a) * b;
};
/* Twice as fine, by cubic interpolation, so contour lines and colour edges are smooth. */
function finer(v, nx, ny) {
  const X = 2 * nx - 1,
    Y = 2 * ny - 1,
    h = new Float32Array(X * ny),
    o = new Float32Array(X * Y),
    c = (n, i) => Math.max(0, Math.min(n - 1, i));
  const mid = (a, b, d, e) => (9 * (b + d) - a - e) / 16;
  for (let j = 0; j < ny; j++)
    for (let i = 0; i < X; i++) {
      const q = i >> 1,
        g = (k) => v[j * nx + c(nx, k)];
      h[j * X + i] = i % 2 ? mid(g(q - 1), g(q), g(q + 1), g(q + 2)) : g(q);
    }
  for (let j = 0; j < Y; j++)
    for (let i = 0; i < X; i++) {
      const q = j >> 1,
        g = (k) => h[c(ny, k) * X + i];
      o[j * X + i] = j % 2 ? mid(g(q - 1), g(q), g(q + 1), g(q + 2)) : g(q);
    }
  return { v: o, nx: X, ny: Y };
}

/* Lambert conformal view (standard parallels 30 and 60 N): the usual look of a flow map. Units: Earth radii. */
const lambert = (lon0, lat0) => {
  const r = Math.PI / 180,
    t = (p) => Math.tan(Math.PI / 4 + (p * r) / 2),
    n = Math.log(Math.cos(30 * r) / Math.cos(60 * r)) / Math.log(t(60) / t(30));
  const F = (Math.cos(30 * r) * t(30) ** n) / n,
    rho = (p) => F / t(p) ** n,
    r0 = rho(lat0);
  return {
    to: (lon, lat) => {
      const a = n * (lon - lon0) * r,
        q = rho(lat);
      return [q * Math.sin(a), r0 - q * Math.cos(a)];
    },
    from: (x, y) => {
      const Y = r0 - y,
        q = Math.hypot(x, Y);
      return [lon0 + Math.atan2(x, Y) / n / r, (2 * Math.atan((F / q) ** (1 / n)) - Math.PI / 2) / r];
    },
  };
};
const LCC = lambert(-124, 44);
const isDark = () => {
  const t = document.documentElement.dataset.theme;
  return t ? t === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
};
/* The frame to draw: number k, or the first one valid at time t or later. */
const pickFrame = (g, k, t) => {
  if (t == null) return Math.min(k, g.frames.length - 1);
  const i = g.frames.findIndex((f) => Date.parse(g.run) + f.h * 36e5 >= t);
  return i < 0 ? g.frames.length - 1 : i;
};

function sizeCanvas(cv, h) {
  const w = cv.clientWidth,
    d = Math.min(2, devicePixelRatio || 1);
  cv.style.height = h + "px";
  cv.width = Math.round(w * d);
  cv.height = Math.round(h * d);
  const c = cv.getContext("2d");
  c.setTransform(d, 0, 0, d, 0, 0);
  return c;
}
/* Paint value(x, y) in steps of colour; null colours stay clear. */
function paint(ctx, w, h, stops, value) {
  const W = Math.ceil(w),
    H = Math.ceil(h),
    im = new ImageData(W, H),
    d = im.data,
    lim = stops.map((s) => s[0]),
    col = stops.map((s) => s[1] && rgb(s[1]));
  for (let y = 0, p = 0; y < H; y++)
    for (let x = 0; x < W; x++, p += 4) {
      const v = value(x, y);
      if (v !== v || v < lim[0]) continue;
      let k = lim.length - 1;
      while (v < lim[k]) k--;
      const c = col[k];
      if (c) {
        d[p] = c[0];
        d[p + 1] = c[1];
        d[p + 2] = c[2];
        d[p + 3] = 255;
      }
    }
  const t = document.createElement("canvas");
  t.width = W;
  t.height = H;
  t.getContext("2d").putImageData(im, 0, 0);
  ctx.drawImage(t, 0, 0, W, H);
}
function label(ctx, s, x, y, { size = 13, weight = 700, fill = css("--ink"), halo = css("--bg"), align = "center", w = 4 } = {}) {
  ctx.font = `${weight} ${size}px Overpass, Arial, sans-serif`;
  ctx.textAlign = align;
  ctx.textBaseline = "middle";
  ctx.lineJoin = "round";
  ctx.strokeStyle = halo;
  ctx.lineWidth = w;
  ctx.strokeText(s, x, y);
  ctx.fillStyle = fill;
  ctx.fillText(s, x, y);
}
function polylines(ctx, list, to, style, width) {
  ctx.beginPath();
  for (const l of list)
    for (let i = 0; i < l.length; i += 2) {
      const [x, y] = to(l[i], l[i + 1]);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
  ctx.strokeStyle = style;
  ctx.lineWidth = width;
  ctx.lineJoin = "round";
  ctx.stroke();
}
/* Contour segments of one level (marching squares), given to line(x1, y1, x2, y2) in grid units. */
function contour(v, nx, ny, z, line) {
  for (let j = 0; j < ny - 1; j++)
    for (let i = 0; i < nx - 1; i++) {
      const p = j * nx + i,
        a = v[p] - z,
        b = v[p + 1] - z,
        c = v[p + nx + 1] - z,
        d = v[p + nx] - z,
        e = [];
      if (a < 0 !== b < 0) e.push(i + a / (a - b), j);
      if (b < 0 !== c < 0) e.push(i + 1, j + b / (b - c));
      if (d < 0 !== c < 0) e.push(i + d / (d - c), j + 1);
      if (a < 0 !== d < 0) e.push(i, j + a / (a - d));
      for (let k = 0; k + 3 < e.length; k += 4) line(e[k], e[k + 1], e[k + 2], e[k + 3]);
    }
}
/* The same contour as whole lines, [[x, y], ...] each, so that dashes run on instead of starting over at every grid cell. */
function contourLines(v, nx, ny, z) {
  const ends = new Map(),
    key = (x, y) => Math.round(x * 1e4) * 1e8 + Math.round(y * 1e4),
    add = (k, s) => (ends.get(k) || ends.set(k, []).get(k)).push(s),
    segs = [],
    out = [];
  contour(v, nx, ny, z, (a, b, c, d) => {
    const s = { p: [a, b], q: [c, d], i: key(a, b), j: key(c, d) };
    if (s.i === s.j) return;
    segs.push(s);
    add(s.i, s);
    add(s.j, s);
  });
  for (const s of segs) {
    if (s.used) continue;
    s.used = true;
    const grow = (k, line) => {
      for (let n; (n = ends.get(k).find((x) => !x.used)); ) {
        n.used = true;
        const on = n.i === k;
        line.push(on ? n.q : n.p);
        k = on ? n.j : n.i;
      }
      return line;
    };
    out.push([...grow(s.i, [s.p]).reverse(), ...grow(s.j, [s.q])]);
  }
  return out;
}
const PLACES = [
  ["Alta", -111.64, 40.58, -12, "right"],
  ["Jackson", -110.87, 43.6, -12, "right"],
  ["Colorado", -106.2, 39.6, 12, "left"],
];

function places(ctx, to, w) {
  for (const [n, lo, la, dx, al] of PLACES) {
    const [x, y] = to(lo, la);
    const under = al === "left" && x > w - 90;
    ctx.beginPath();
    ctx.arc(x, y, 5, 0, 7);
    ctx.fillStyle = "#c81673";
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#fff";
    ctx.stroke();
    if (under) label(ctx, n, w - 6, y + 17, { size: 14, fill: "#17132b", halo: "#fff", align: "right" });
    else label(ctx, n, x + dx, y, { size: 14, fill: "#17132b", halo: "#fff", align: al });
  }
}
/* The storm track map: water by type, sea-level pressure and thickness from one ECMWF run. Returns what drawFlow returns. */
async function drawTrack(cv, view, k, t) {
  const [g, lines] = await Promise.all([getJSON("data/track.json"), getJSON("assets/outline.json")]);
  k = pickFrame(g, k, t);
  const F = g.frames[k],
    V = VIEWS[view],
    P = lambert(V.lon, V.lat);
  if (!F.wet) {
    const b = bytes(F.b);
    F.wet = Float32Array.from(b, (q) => ((q & 127) / 80) ** 2);
    F.snow = Float32Array.from(b, (q) => (q > 127 ? 1 : 0));
    /* A dry point has no type of its own: it takes a wet neighbour's, so a snow area keeps no green rim. */
    for (let p = 0; p < b.length; p++) if (!b[p]) F.snow[p] = Math.max(...[p - 1, p + 1, p - g.nx, p + g.nx].map((i) => (b[i] > 127 ? 1 : 0)));
    const nx = (g.nx + 1) / 2,
      ny = (g.ny + 1) / 2,
      line = (s, scale) => {
        const v = decode({ nx, ny, delta: true, frames: [{ b: s }] }, 0);
        return finer(scale === 1 ? v : v.map((x) => x * scale), nx, ny);
      };
    F.msl = line(F.p, 0.1);
    F.thick = line(F.t, 1);
  }
  const w = cv.clientWidth,
    h = Math.round(Math.min(w * (w < 560 ? 0.92 : 0.62), 640)),
    ctx = sizeCanvas(cv, h),
    S = Math.max(w / V.w, h / V.h);
  const to = (lon, lat) => {
    const [x, y] = P.to(lon, lat);
    return [w / 2 + x * S, h / 2 - y * S];
  };
  const grid = (x, y) => {
    const [lo, la] = P.from((x - w / 2) / S, (h / 2 - y) / S);
    return [(lo - g.w) / g.step, (g.n - la) / g.step];
  };
  /* Pixel -> grid position, kept until the canvas changes size or view. */
  const W = Math.ceil(w);
  if (cv.track?.id !== view + w) {
    const n = W * Math.ceil(h),
      gx = new Float32Array(n),
      gy = new Float32Array(n);
    for (let p = 0; p < n; p++) [gx[p], gy[p]] = grid(p % W, (p / W) | 0);
    cv.track = { id: view + w, gx, gy };
  }
  const { gx, gy } = cv.track;
  ctx.fillStyle = isDark() ? "#c9c6d4" : "#f3f2f7";
  ctx.fillRect(0, 0, w, h);
  const wetAt = (a, b) => at(F.wet, g.nx, g.ny, a, b),
    snowy = (a, b) => at(F.snow, g.nx, g.ny, a, b) >= 0.5;
  for (const [stops, type] of [
    [SNOWY, true],
    [RAINY, false],
  ])
    paint(ctx, w, h, stops, (x, y) => {
      const p = y * W + x,
        q = wetAt(gx[p], gy[p]);
      return q >= 0.01 && snowy(gx[p], gy[p]) === type ? q : NaN;
    });
  polylines(ctx, lines.flowStates, to, "#5d5875b0", 0.9);
  polylines(ctx, lines.flow, to, "#2a2540", 1.2);
  const px = (x, y) => to(g.w + x * g.step, g.n - y * g.step),
    seen = [];
  const draw = (z, lo, hi, step, look) => {
    for (let lev = lo; lev <= hi; lev += step) {
      const L = look(lev);
      ctx.beginPath();
      for (const l of contourLines(z.v, z.nx, z.ny, lev)) l.forEach((p, i) => ctx[i ? "lineTo" : "moveTo"](...px(...p)));
      ctx.strokeStyle = L.color;
      ctx.lineWidth = L.width;
      ctx.stroke();
    }
  };
  const tag = (z, lo, hi, step, cols, look) => {
    for (const lon of cols)
      for (let j = 0, i = Math.round((lon - g.w) / g.step); j < z.ny - 1; j++)
        for (let lev = lo; lev <= hi; lev += step) {
          const a = z.v[j * z.nx + i],
            b = z.v[(j + 1) * z.nx + i];
          if (a < lev === b < lev) continue;
          const [x, y] = px(i, j + (lev - a) / (b - a));
          if (x < 20 || x > w - 20 || y < 72 || y > h - 12 || seen.some((s) => Math.hypot(s[0] - x, s[1] - y) < 40)) continue;
          seen.push([x, y]);
          label(ctx, look(lev).text, x, y, { size: 12, weight: 600, fill: look(lev).color, halo: "#fffffff0" });
        }
  };
  const cold = (l) => ({ color: l <= 5400 ? "#2457c5" : "#c2342b", width: l === 5400 ? 2 : 1.1, text: String(l / 10) }),
    iso = (l) => ({ color: "#17132b", width: 1.3, text: String(l) });
  ctx.setLineDash([5, 4]);
  draw(F.thick, 4800, 5940, 60, cold);
  ctx.setLineDash([]);
  draw(F.msl, 940, 1060, 4, iso);
  for (const [kind, lo, la, hpa] of F.c) {
    const [x, y] = to(lo, la);
    /* Keep clear of the time box, which on a phone sits above the map instead of on it. */
    if (x < 24 || x > w - 24 || y < 18 || y > h - 30 || (innerWidth > 560 && x < 320 && y < 76)) continue;
    const color = kind === "L" ? "#c2342b" : "#2457c5";
    seen.push([x, y], [x, y + 20]);
    label(ctx, kind, x, y, { size: 28, weight: 800, fill: color, halo: "#fff", w: 6 });
    label(ctx, String(hpa), x, y + 21, { size: 13, fill: color, halo: "#fff" });
  }
  for (const [, lo, la, dx] of PLACES) {
    const [x, y] = to(lo, la);
    seen.push([x, y], [x + 3 * dx, y]);
  }
  tag(F.msl, 940, 1060, 4, view === "west" ? [-120, -108, -100] : [-146, -128, -112, -100], iso);
  tag(F.thick, 4800, 5940, 60, view === "west" ? [-116, -103] : [-138, -120, -104], cold);
  places(ctx, to, w);
  return {
    time: new Date(Date.parse(g.run) + F.h * 36e5),
    hour: F.h,
    run: g.run,
    k,
    count: g.frames.length,
    read: (x, y) => {
      const [a, b] = grid(x, y),
        q = wetAt(a, b),
        p = at(F.msl.v, F.msl.nx, F.msl.ny, a, b);
      return p !== p
        ? null
        : `<b>${q < 0.01 ? "Dry" : `${q < 0.1 ? q.toFixed(2) : q.toFixed(1)}" of water as ${snowy(a, b) ? "snow" : "rain"}`}</b>In 6 hours. Pressure ${Math.round(p)} mb, thickness ${Math.round(at(F.thick.v, F.thick.nx, F.thick.ny, a, b) / 10)}`;
    },
  };
}

/* The flow map: canvas, layer name, frame number (or the time to show) -> draws it. Returns read(x, y), the pointer's text. */
async function drawFlow(cv, layer, k, at0) {
  const L = LAYERS[layer],
    [g, extra, normal, lines] = await Promise.all([
      getJSON("data/flow-height.json"),
      L.file ? getJSON(`data/flow-${L.file}.json`) : null,
      getJSON("assets/normal500.json"),
      getJSON("assets/outline.json"),
    ]);
  k = pickFrame(g, k, at0);
  const w = cv.clientWidth,
    h = Math.round(Math.min(w * (w < 560 ? 0.92 : 0.62), 640)),
    ctx = sizeCanvas(cv, h);
  const S = Math.max(w / 1.32, h / 0.72),
    X = (x) => (x - w / 2) / S,
    Y = (y) => (h / 2 - y) / S;
  const to = (lon, lat) => {
    const [x, y] = LCC.to(lon, lat);
    return [w / 2 + x * S, h / 2 - y * S];
  };
  const z = (g.frames[k].fine ||= finer(decode(g, k), g.nx, g.ny)),
    hour = g.frames[k].h;
  /* Pixel -> grid position, kept until the canvas changes size. */
  if (cv.geo?.w !== w) {
    const n = Math.ceil(w) * Math.ceil(h),
      gx = new Float32Array(n),
      gy = new Float32Array(n);
    for (let y = 0, p = 0; y < Math.ceil(h); y++)
      for (let x = 0; x < Math.ceil(w); x++, p++) {
        const [lo, la] = LCC.from(X(x), Y(y));
        gx[p] = lo - g.w;
        gy[p] = g.n - la;
      }
    cv.geo = { w, gx, gy, W: Math.ceil(w) };
  }
  const G = cv.geo,
    t = new Date(Date.parse(g.run) + hour * 36e5),
    m = t.getUTCMonth() + (t.getUTCDate() - 15) / 30.4,
    m0 = Math.floor(m),
    f = m - m0;
  const M = normal.months,
    A = M[(m0 + 12) % 12],
    B = M[(m0 + 13) % 12],
    usual = Float32Array.from(A, (a, i) => a + (B[i] - a) * f);
  const heightAt = (x, y) => at(z.v, z.nx, z.ny, 2 * x, 2 * y);
  const usualAt = (x, y) => at(usual, normal.nx, normal.ny, (x + g.w - normal.w) / 2.5, (normal.n - g.n + y) / 2.5);
  let ek = extra ? extra.frames.findIndex((q) => q.h >= hour) : -1;
  const ev = ek >= 0 ? decode(extra, ek) : null;
  const val = extra ? (x, y) => at(ev, extra.nx, extra.ny, x, y) : (x, y) => heightAt(x, y) - usualAt(x, y);
  ctx.fillStyle = isDark() ? "#c9c6d4" : "#f3f2f7";
  ctx.fillRect(0, 0, w, h);
  paint(ctx, w, h, L.stops, (x, y) => {
    const p = y * G.W + x;
    return val(G.gx[p], G.gy[p]);
  });
  polylines(ctx, lines.flowStates, to, "#5d587580", 0.7);
  polylines(ctx, lines.flow, to, "#2a2540", 1);
  const px = (gx, gy) => to(g.w + gx / 2, g.n - gy / 2);
  for (let lev = 4800; lev <= 6000; lev += 60) {
    ctx.beginPath();
    contour(z.v, z.nx, z.ny, lev, (a, b, c, d) => {
      ctx.moveTo(...px(a, b));
      ctx.lineTo(...px(c, d));
    });
    ctx.strokeStyle = "#17132bd9";
    ctx.lineWidth = lev === 5400 || lev === 5700 ? 2.4 : 1.1;
    ctx.stroke();
  }
  const seen = [];
  for (const lon of [-150, -132, -98])
    for (let j = 0; j < z.ny - 1; j++) {
      const i = (lon - g.w) * 2,
        a = z.v[j * z.nx + i],
        b = z.v[(j + 1) * z.nx + i];
      for (let lev = 4800; lev <= 6000; lev += 120)
        if (a < lev !== b < lev) {
          const [x, y] = px(i, j + (lev - a) / (b - a));
          if (x > 24 && x < w - 24 && y > 74 && y < h - 14 && seen.every((s) => Math.hypot(s[0] - x, s[1] - y) > 34)) {
            seen.push([x, y]);
            label(ctx, String(lev / 10), x, y, { size: 12, weight: 600, fill: "#17132b", halo: "#fffffff0" });
          }
        }
    }
  places(ctx, to, w);
  return {
    time: t,
    hour,
    run: g.run,
    k,
    count: g.frames.length,
    read: (x, y) => {
      const [lo, la] = LCC.from(X(x), Y(y)),
        a = lo - g.w,
        b = g.n - la,
        H = heightAt(a, b),
        v = val(a, b),
        off = Math.round(H - usualAt(a, b));
      return H !== H
        ? null
        : `<b>${Math.round(H / 10)} dam</b>${Math.abs(off)} m ${off < 0 ? "below" : "above"} normal${extra && v === v ? `<br>${L.name}: ${Math.round(v)} ${L.unit}` : ""}`;
    },
  };
}

/* Snow maps: towns to get your bearings by, with the side their name goes on. */
const TOWNS = {
  colorado: [
    ["Denver", -104.99, 39.74, -1],
    ["Fort Collins", -105.08, 40.585, -1],
    ["Grand Junction", -108.55, 39.064, 1],
    ["Durango", -107.88, 37.275, 1],
  ],
  utah: [
    ["Salt Lake City", -111.89, 40.76, -1],
    ["Park City", -111.5, 40.646, 1],
    ["Provo", -111.66, 40.234, 1],
  ],
  wyoming: [["Driggs", -111.11, 43.723, -1]],
};
const CLOSE = { w: -107.75, e: -104.85, s: 38.75, n: 40.85 };

async function drawSnow(cv, region, first, last, ours, sites, close) {
  const [g, lines, pic] = await Promise.all([
    getJSON(`data/snow-${region}.json`),
    getJSON("assets/outline.json"),
    (cache["t" + region] ||= new Promise((ok) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = () => ok(null);
      i.src = `assets/terrain-${region}.webp`;
    })),
  ]);
  const mer = (la) => (Math.asinh(Math.tan((la * Math.PI) / 180)) * 180) / Math.PI,
    v = region === "colorado" && close ? CLOSE : g;
  const w = cv.clientWidth,
    W = v.e - v.w,
    H = mer(v.n) - mer(v.s),
    h = Math.round((w * H) / W),
    k = w / W,
    ctx = sizeCanvas(cv, h);
  const to = (lo, la) => [(lo - v.w) * k, (mer(v.n) - mer(la)) * k];
  const use = g.frames.map((f, i) => i).filter((i) => g.frames[i].morning >= first && g.frames[i].morning <= last),
    sum = new Float32Array(g.nx * g.ny);
  for (const i of use) {
    const f = decode(g, i, g.scale);
    for (let p = 0; p < sum.length; p++) sum[p] += f[p];
  }
  /* a resort's label is its own NBM cell, not the smoothed map */
  const own = (s) => use.reduce((t, i) => t + g.sites[s.code][i], 0);
  const cell = (g.e - g.w) / g.nx,
    top = mer(g.n),
    val = (lo, my) => at(sum, g.nx, g.ny, Math.max(0, (lo - g.w) / cell - 0.5), Math.max(0, (top - my) / cell - 0.5));
  ctx.fillStyle = "#8e8c99";
  ctx.fillRect(0, 0, w, h);
  paint(ctx, w, h, SNOW, (x, y) => val(v.w + x / k, mer(v.n) - y / k));
  if (pic) {
    ctx.globalCompositeOperation = "hard-light";
    ctx.globalAlpha = 0.8;
    ctx.drawImage(pic, (g.w - v.w) * k, (mer(v.n) - top) * k, (g.e - g.w) * k, (top - mer(g.s)) * k);
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = "source-over";
  }
  const L = lines.regions[region];
  const big = w > 520;
  polylines(ctx, L.lakes, to, "#22304a", 1);
  polylines(ctx, L.counties, to, "#17132ba0", big ? 3.4 : 2.6);
  polylines(ctx, L.counties, to, "#fffffff0", big ? 1.6 : 1.2);
  polylines(ctx, L.states, to, "#17132b", 5);
  polylines(ctx, L.states, to, "#fff", 3);
  polylines(ctx, L.roads, to, "#17132b", big ? 4.6 : 3.6);
  polylines(ctx, L.roads, to, "#ef4b3b", big ? 3 : 2.2);
  polylines(ctx, L.resorts, to, "#17132b", big ? 5 : 4);
  polylines(ctx, L.resorts, to, "#ffe14d", big ? 2.4 : 2);
  for (const [n, lo, la, side] of TOWNS[region]) {
    const [x, y] = to(lo, la);
    if (x < 24 || x > w - 24 || y < 24 || y > h - 24 || (!big && n === "Park City")) continue;
    ctx.fillStyle = "#fff";
    ctx.fillRect(x - 5, y - 5, 10, 10);
    ctx.fillStyle = "#17132b";
    ctx.fillRect(x - 3.5, y - 3.5, 7, 7);
    label(ctx, n, x + side * 10, y + 1, { size: 14, weight: 600, align: side > 0 ? "left" : "right", fill: "#17132b", halo: "#ffffffe6" });
  }
  /* One line per resort, beside its outline: the name, and our most likely amount if we made a call for exactly these mornings. */
  const size = big ? 18 : 15,
    tall = size + 14;
  for (const s of sites) {
    const [x, y] = to(s.lon, s.lat),
      c = ours[s.code],
      text = c ? `${s.name}  ${+c.ml.toFixed(1)}"` : s.name;
    ctx.font = `700 ${size}px Overpass, Arial, sans-serif`;
    const wide = ctx.measureText(text).width + 18,
      left = (!big && s.code === "CO070") || x + 20 + wide > w - 4,
      bx = left ? x - 20 - wide : x + 20;
    ctx.fillStyle = "#17132be6";
    ctx.beginPath();
    ctx.roundRect(bx, y - tall / 2, wide, tall, 6);
    ctx.fill();
    ctx.fillStyle = "#fff";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(text, bx + 9, y + 1.5);
  }
  return { read: (x, y) => val(v.w + x / k, mer(v.n) - y / k), at: own };
}
