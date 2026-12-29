/* Map drawing for the web app: the European flow map and the NBM snow maps. Number grids come from pipeline/app_maps.py. */
"use strict";
/* Snowfall in inches. One fixed scale, so a colour always means the same amount: from 2" up the colours of the Highpoint maps Aybars
   likes, with the most steps from a trace to 6". The first two follow the ground, so they show on both. */
const SNOWFALL = (trace, one) => [
  /* amounts are kept to 0.1", so 0.15 takes in all of 0.2 */
  [0.15, trace],
  [1, one],
  [1.5, mixed(one, "#b9d6ea")],
  [2, "#b9d6ea"],
  [2.5, "#97bad4"],
  [3, "#759ebd"],
  [3.5, "#557ca1"],
  [4, "#355985"],
  [5, "#3a3189"],
  [6, "#3f098d"],
  [8, "#5a0f8f"],
  [10, "#781693"],
  [12, "#e833a3"],
  [14, "#eb7895"],
  [16, "#eea290"],
  [18, "#f3d08d"],
  [21, "#c5a370"],
  [24, "#977656"],
  [36, "#6a4b3a"],
  [48, "#3d1f20"],
];
const mixed = (a, b) =>
  "#" + [1, 3, 5].map((i) => ((parseInt(a.slice(i, i + 2), 16) + parseInt(b.slice(i, i + 2), 16)) >> 1).toString(16).padStart(2, "0")).join("");
/* Water in 6 hours, inches: as rain, as snow, as sleet or freezing rain. Most mountain storms bring 0.05 to 0.3, so most steps are there. */
const WATER = [
  /* the files step by 0.01", so 0.015 takes in all of 0.02 */
  [0.015, "#4f6452", "#606b78", "#75605a"],
  [0.05, "#86ad7a", "#97adbd", "#c49a86"],
  [0.1, "#b4e09e", "#c6e0f0", "#ffc9aa"],
  [0.15, "#57b351", "#759ebd", "#f27b55"],
  [0.2, "#379b41", "#557ca1", "#e45a3d"],
  [0.3, "#1f8236", "#355985", "#d03f2e"],
  [0.4, "#10682d", "#3a3189", "#b52a25"],
  [0.5, "#0b5226", "#3f098d", "#98191f"],
  [0.75, "#a9c832", "#5a0f8f", "#7c0f1b"],
  [1, "#dfe04a", "#781693", "#640a19"],
  [1.5, "#f7f08a", "#b3259b", "#4e0717"],
  [2, "#fffcd6", "#e833a3", "#3a0513"],
];
/* The storm track and the snow maps: light lines and names on a charcoal ground. */
const LOOK = {
  ink: "#f1f0fa",
  halo: "#17181be0",
  ground: "#303132",
  snow: SNOWFALL("#63666a", "#8b9299"),
  state: ["#d2d4d8", 1.3],
  border: ["#8b8f97", 1.1],
  coast: ["#a2a6ad", 1.1],
  county: ["#a9acb2", 1.3],
  road: ["#17181b", "#e07a72"],
  cold: "#7fb2ff",
  warm: "#ff8d7d",
  lead: "#ff8cc4",
};
const VIEWS = {
  near: { name: "Our resorts", lon: -108.8, lat: 41.45, w: 0.205, h: 0.158 },
  west: { name: "The West", lon: -112.5, lat: 40.5, w: 0.42, h: 0.34 },
  wide: { name: "Pacific to Plains", lon: -122, lat: 41, w: 0.62, h: 0.5 },
};
const LAYERS = {
  track: {
    name: "Storm track",
    title: "Rain, snow and ice",
    from: "European model (ECMWF), high-resolution run",
    what: "Inches of water, 6 hours up to this time",
    says: "One run of the European model, the high-resolution one. Color is the water that falls in the 6 hours ending at the time shown: blue to purple as snow, green as rain (pale yellow when heavy), orange to dark red as sleet or freezing rain. Each place gets the kind most of it falls as. Solid lines are sea-level pressure, lightly smoothed; L and H mark the centers, which can read a few millibars milder than the raw model. Dashed lines are thickness, a stand-in for how cold the air is: blue is 540 and colder, red is warmer.",
  },
  total: {
    name: "Total snow",
    title: "Total snow, Kuchera ratio",
    from: "European model (ECMWF), high-resolution run, as the model has it",
    says: "All the snow one run of the European model makes up to the time shown. Every run is counted from the start of the newest one, so you can compare them. It is the model's own answer, not our forecast. Its mountains are lower and smoother than the real ones, so high ground usually gets more than this, Alta most of all. The 15-day chart allows for that at Alta and Jackson. Kuchera's ratio turns the model's water into inches by the warmest air in the column. Nothing is taken off for snow that settles, blows away or melts.",
  },
  shape: {
    name: "Troughs and ridges",
    title: "Troughs and ridges, high up",
    what: "Height of the 500 mb level: meters above or below normal",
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
    title: "Chance of a real storm",
    what: 'Percent of 51 forecasts with 0.2" or more of water in the 24 hours before',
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
    title: "Jet stream",
    what: "Average wind near 34,000 ft, in knots",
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
    title: "How much the forecasts disagree",
    what: "Spread of 51 forecasts of the 500 mb height, in meters",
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

LAYERS.diff = {
  name: "AI against physics",
  title: "AI forecast minus regular forecast",
  from: "European AI ensemble (AIFS) minus the regular European ensemble",
  what: "Difference in 500 mb height, in meters",
  unit: "m",
  file: null,
  says: "European AI ensemble minus the regular European ensemble, same run and hour. Blue: the AI has lower heights there, so more trough. Orange: higher, so more ridge. Solid lines are the regular ensemble, dashed lines the AI. Where the dashed line sits east of the solid one along a trough, the AI brings it in sooner.",
  stops: [
    [-1e9, "#08306b"],
    [-120, "#1f5aa6"],
    [-80, "#5f9bd0"],
    [-50, "#a9cbe4"],
    [-25, null],
    [25, "#f8cfae"],
    [50, "#ee9f62"],
    [80, "#cf6a2c"],
    [120, "#8a3b10"],
  ],
  key: ["-120", "-80", "-50", "-25", "same", "+25", "+50", "+80", "+120"],
};
const MODELS = {
  phys: { name: "European ensemble", from: "European ensemble (ECMWF), 51 forecasts", file: "flow-" },
  ai: { name: "European AI ensemble (AIFS)", from: "European AI ensemble (AIFS), 51 forecasts", file: "flow-ai-" },
  /* alone: in no list of models to pick from. One run each, heights only, beside each other in the story's "What it hangs on" (pipeline/app_lows.py) */
  euro1: { name: "European main run", from: "European main run (ECMWF)", file: "flow-euro1-", alone: true },
  amer1: { name: "American main run", from: "American main run (GFS)", file: "flow-amer1-", alone: true },
};

/* How the total snow map turns water into snow: one ratio (Aybars, Dec 26). from: which color of its pictures holds the total. */
const RATIOS = { kuchera: { name: "Kuchera ratio", from: 1 } };
/* One file of the site. SET: the page itself came from the phone's saved copy (sw.js), so everything else does too. Otherwise the copy app.js saved of this
   very build comes first (file.set, once the build is known), then the network. A storm-track or total-snow picture is kept once seen: its name holds its run. */
const SET = document.documentElement.dataset.set,
  FRAMES = "storm-chaser frames";
const inSet = (u) => (SET ? `${u}?set=${encodeURIComponent(SET)}` : u);
const saved = (u, name) => (globalThis.caches && name ? caches.match(u, { cacheName: name }).catch(() => null) : null);
/* A hotel's or airport's sign-in page answers for every file, and must never be kept as one. */
const ours = (u, r) => r.ok && !r.redirected && (u === "./" || !/html/.test(r.headers.get("content-type")));
async function file(u) {
  const picture = u.endsWith(".webp"),
    r =
      (!SET && ((await saved(u, file.set)) || (picture && (await saved(u, FRAMES))))) ||
      (await fetch(inSet(u), { cache: picture ? "default" : "no-cache" }));
  if (!r.ok) throw Error(u + " " + r.status);
  if (picture && !SET && navigator.serviceWorker) keepPicture(u, r.clone()).catch(() => {});
  return r;
}
async function keepPicture(u, r) {
  const c = await caches.open(FRAMES);
  if ((await c.match(u)) || !ours(u, r)) return;
  await c.put(u, r);
  for (const old of (await c.keys()).slice(0, -100)) await c.delete(old);
}
const cache = {};
const getJSON = (u) =>
  (cache[u] ||= file(u)
    .then((r) => r.json())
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
/* Fill the canvas with a field, W x H points of it: value(p) in reading order, colours from `stops`. Every colour is pure at the value
   its legend chip names and runs smoothly into the next. A null colour is clear: the colour beside it fades in over the last
   fifth of the way to its own value, so nothing the legend leaves blank is painted. */
function paint(ctx, w, h, W, H, stops, value, alpha = 1) {
  const im = new ImageData(W, H),
    d = im.data,
    gap = stops.findIndex((s) => !s[1]),
    full = 255 * alpha,
    /* Below a clear step a colour belongs to the top of its step (-90 to -40 is the "-40" chip), elsewhere to the bottom. */
    pure = stops.flatMap(([v, c], i) => {
      if (c) return [[i < gap ? stops[i + 1][0] : v, ...rgb(c), full]];
      const [a, b] = [stops[i - 1]?.[1], stops[i + 1]],
        lo = v < 0 && a ? [[0.8 * v, ...rgb(a), 0]] : [];
      return [...lo, [0.8 * b[0], ...rgb(b[1]), 0]];
    }),
    least = gap === -1 ? stops[0][0] : -Infinity;
  for (let p = 0, q = 0; p < W * H; p++, q += 4) {
    const v = value(p);
    if (v !== v || v < least) continue;
    let k = pure.length - 1;
    while (k && v < pure[k][0]) k--;
    const a = pure[k],
      b = pure[k + 1] || a,
      f = b === a ? 0 : Math.max(0, Math.min(1, (v - a[0]) / (b[0] - a[0])));
    for (let c = 0; c < 4; c++) d[q + c] = a[c + 1] + (b[c + 1] - a[c + 1]) * f;
  }
  const t = document.createElement("canvas");
  t.width = W;
  t.height = H;
  t.getContext("2d").putImageData(im, 0, 0);
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(t, 0, 0, w, h);
}
/* Size of the picture painted for a canvas: its own pixels, up to 1500 across, where more would only be slower. */
const fine = (w, h) => {
  const s = Math.min(Math.min(2, devicePixelRatio || 1), 1500 / w);
  return [Math.round(w * s), Math.round(h * s), s];
};
function label(ctx, s, x, y, { size = 13, weight = 700, fill = css("--ink"), halo = css("--bg"), align = "center", w = 4 } = {}) {
  ctx.font = `${weight} ${size}px NationalPark, Arial, sans-serif`;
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
/* Resorts: name, lon, lat. Colorado's sit too close for a name beside each dot, so their names stand in a column with lines. */
const PLACES = [
    ["Alta", -111.638, 40.585],
    ["Jackson", -110.87, 43.595],
  ],
  COLORADO = [
    ["Steamboat", -106.744, 40.455],
    ["Winter Park", -105.786, 39.873],
    ["A-Basin", -105.876, 39.629],
    ["Copper", -106.165, 39.479],
    ["Highlands", -106.867, 39.151],
  ];

/* each: name every Colorado resort, or only mark them and write "Colorado resorts" once. Returns the space the names take. */
function places(ctx, to, w, each, L = { ink: "#17132b", halo: "#fffffff0", lead: "#c81673" }) {
  const dot = (x, y, r) => {
      ctx.beginPath();
      ctx.arc(x, y, r, 0, 7);
      ctx.fillStyle = "#c81673";
      ctx.fill();
      ctx.lineWidth = 1.4;
      ctx.strokeStyle = "#fff";
      ctx.stroke();
    },
    look = { fill: L.ink, halo: L.halo },
    size = w > 520 ? 14 : 12,
    P = COLORADO.map(([n, lo, la]) => [n, ...to(lo, la)]);
  for (const [n, lo, la] of PLACES) {
    const [x, y] = to(lo, la);
    dot(x, y, 4.5);
    label(ctx, n, x - 11, y, { size, align: "right", ...look });
  }
  const edge = Math.max(...P.map((p) => p[1])),
    mid = P.reduce((t, p) => t + p[2], 0) / P.length,
    left = edge + 22;
  ctx.font = `700 ${size}px NationalPark, Arial, sans-serif`;
  /* On a phone's widest view the names would lie on the dots, so there they are named once, as a group. */
  each &&= left + Math.max(...P.map((p) => ctx.measureText(p[0]).width)) + 4 < w;
  if (each) {
    P.forEach(([n, x, y], i) => {
      const ty = mid + (i - 2) * (size + 3);
      for (const [c, lw] of [
        [L.halo, 3],
        [L.lead, 1.3],
      ]) {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(left - 4, ty);
        ctx.strokeStyle = c;
        ctx.lineWidth = lw;
        ctx.stroke();
      }
      label(ctx, n, left, ty, { size, align: "left", ...look });
    });
  } else if (edge > w - 130) label(ctx, "Colorado resorts", w - 6, mid + 20, { size, align: "right", ...look });
  else label(ctx, "Colorado resorts", edge + 10, mid, { size, align: "left", ...look });
  for (const [, x, y] of P) dot(x, y, each ? 4.5 : 3.5);
}
/* Where the names above go, so that map numbers keep off them. */
const placeRoom = (to) => [
  ...PLACES.flatMap(([, lo, la]) => {
    const [x, y] = to(lo, la);
    return [
      [x, y],
      [x - 36, y],
    ];
  }),
  ...COLORADO.flatMap(([, lo, la], i) => {
    const [x, y] = to(lo, la),
      [ex] = to(-105.786, 39.873),
      [, m] = to(-106.3, 39.725);
    return [
      [x, y],
      [ex + 40, m + (i - 2) * 16],
      [ex + 80, m + (i - 2) * 16],
    ];
  }),
];
/* The ground: a Web Mercator picture, ready made (pipeline/app_assets.py). */
const terrain = (name) =>
  (cache["t" + name] ||= new Promise((ok) => {
    const i = new Image();
    i.onload = () => ok(i);
    i.onerror = () => ok(null);
    i.src = inSet(`assets/terrain-${name}.webp`);
  }));
/* What each big picture covers (PICTURES in app_assets.py). */
const COVER = { wide: { w: -152, e: -92, s: 25, n: 57 }, near: { w: -121, e: -98, s: 33.5, n: 49 } };
/* The same ground on a Lambert map: every pixel blends the four picture pixels around its own place. */
async function relief(W, H, lonlat, name, tone) {
  const pic = await terrain(`${name}-${tone}`);
  if (!pic) return null;
  const c = document.createElement("canvas"),
    box = COVER[name];
  c.width = pic.width;
  c.height = pic.height;
  const x = c.getContext("2d", { willReadFrequently: true });
  x.drawImage(pic, 0, 0);
  const src = x.getImageData(0, 0, c.width, c.height).data,
    im = new ImageData(W, H),
    mer = (la) => Math.asinh(Math.tan((la * Math.PI) / 180)),
    top = mer(box.n),
    kx = pic.width / (box.e - box.w),
    ky = pic.height / (top - mer(box.s));
  for (let p = 0, o = 0; p < W * H; p++, o += 4) {
    const [lo, la] = lonlat(p % W, (p / W) | 0),
      X = Math.max(0, Math.min(pic.width - 1.001, (lo - box.w) * kx - 0.5)),
      Y = Math.max(0, Math.min(pic.height - 1.001, (top - mer(la)) * ky - 0.5)),
      i = X | 0,
      j = Y | 0,
      a = X - i,
      b = Y - j,
      q = 4 * (j * pic.width + i),
      r = q + 4 * pic.width;
    for (let k = 0; k < 3; k++)
      im.data[o + k] = (src[q + k] * (1 - a) + src[q + 4 + k] * a) * (1 - b) + (src[r + k] * (1 - a) + src[r + 4 + k] * a) * b;
    im.data[o + 3] = 255;
  }
  c.width = W;
  c.height = H;
  c.getContext("2d").putImageData(im, 0, 0);
  return c;
}
/* How solid the rain and snow are over the ground. */
const RAIN = 0.94;
/* One point of a picture, as its own bytes; the picture is unpacked at the first question. */
function pixel(pic, x, y) {
  if (!pic.bytes) {
    const c = document.createElement("canvas");
    c.width = pic.width;
    c.height = pic.height;
    const k = c.getContext("2d", { willReadFrequently: true });
    k.drawImage(pic, 0, 0);
    pic.bytes = k.getImageData(0, 0, c.width, c.height).data;
  }
  const q = 4 * (Math.max(0, Math.min(pic.height - 1, Math.round(y))) * pic.width + Math.max(0, Math.min(pic.width - 1, Math.round(x))));
  return pic.bytes.subarray(q, q + 3);
}
/* One hour of the storm track or the total snow: the picture app_maps.py made, as it is (no colour management). */
const rainPicture = (g, k) =>
  (cache["r" + g.frames[k].img] ||= file("data/" + g.frames[k].img)
    .then((r) => r.blob())
    .then((b) => createImageBitmap(b, { premultiplyAlpha: "none", colorSpaceConversion: "none" }))
    .then((b) => Object.assign(b, { name: g.frames[k].img }))
    .catch((e) => {
      delete cache["r" + g.frames[k].img];
      throw e;
    }));
/* The newest storm track comes by the hour (pipeline/app_v2.py, data/hours/), since the page opens on one of its 83 and all of them together are a megabyte. An older run, or a
   site without those files, has the whole track.json. */
const trackOf = (dir) => (dir === "data/" ? getJSON("data/hours/head.json").catch(() => getJSON("data/track.json")) : getJSON(dir + "track.json"));
/* One hour's pressure, highs and lows and thickness, put into its frame. */
const hourLines = async (f) => f && f.at && !f.p && Object.assign(f, await getJSON("data/" + f.at));
/* One total out of a total snow picture, square root of inches, less what had fallen by picture b. from: 0 Utah, 1 Kuchera, 2 water. */
const MOST = [150, 150, 15];
function sinceThen(pic, b, from) {
  const id = [from, b?.name].join();
  if (pic.since?.id !== id) {
    pixel(pic, 0, 0);
    if (b) pixel(b, 0, 0);
    const v = new Float32Array(pic.width * pic.height);
    for (let i = 0, o = from; i < v.length; i++, o += 4)
      v[i] = Math.sqrt((Math.max(0, pic.bytes[o] ** 2 - (b ? b.bytes[o] ** 2 : 0)) * MOST[from]) / 65025);
    pic.since = { id, v, nx: pic.width, ny: pic.height };
  }
  return pic.since;
}
/* v2, run against run: snow in one run less the snow in an older one, both up to the same hour and counted from the same start. In inches: brown less, blue more. */
const CHANGE = [
  [-1e9, "#ffe3b0"],
  [-12, "#ffb45c"],
  [-8, "#df8433"],
  [-4, "#a8623a"],
  [-2, "#7a5644"],
  [-1, ["#303132", 0]],
  [1, "#4a677f"],
  [2, "#3f86c0"],
  [4, "#46aaf2"],
  [8, "#93d3ff"],
  [12, "#e2f4ff"],
];
const changeKey = () =>
  ["-12", "-8", "-4", "-2", "-1", "same", "+1", "+2", "+4", "+8", "+12"].map((n, i) => `<span><i style="background:${i === 5 ? "#303132" : CHANGE[i][1]}"></i>${n.replace("-", "\u2212")}</span>`).join("");
/* The run's own picture for one hour, and what had fallen by `since`. */
async function totalAt(g, t, since) {
  const start = g.frames.findIndex((f) => Date.parse(g.run) + f.h * 36e5 === Date.parse(since)),
    k = g.frames.findIndex((f) => Date.parse(g.run) + f.h * 36e5 === t);
  if (k < 0) throw Error("that run doesn't reach this hour");
  const [pic, before] = await Promise.all([rainPicture(g, k), start < 0 ? null : rainPicture(g, start)]);
  return { v: sinceThen(pic, before, RATIOS.kuchera.from).v, sites: Object.fromEntries(Object.entries(g.sites).map(([c, v]) => [c, v[k][1] - (v[start]?.[1] ?? 0)])) };
}
/* ECMWF's single run: rain, snow and ice, pressure and thickness. k: the hour's number in the list, or t: the time to show.
   between: 0 to 1, how far on the way to the next hour, for play. ratio: draw that run's total snow instead, by this RATIOS name,
   counted from the time `since` (the newest run's start), so that an older run isn't ahead only because it began earlier. */
async function drawTrack(cv, view, k, t, dir = "data/", between = 0, ratio = null, since = null, less = null) {
  const [g, lines] = await Promise.all([ratio ? getJSON(dir + "total.json") : trackOf(dir), getJSON("assets/outline.json")]);
  /* where the count starts in this run, and so its first hour with anything to show */
  const start = ratio ? g.frames.findIndex((f) => Date.parse(g.run) + f.h * 36e5 === Date.parse(since)) : -1;
  k = Math.max(pickFrame(g, k, t), start + 1);
  const next = between && k + 1 < g.frames.length ? k + 1 : k,
    on = next === k ? 0 : between,
    F = g.frames[k],
    N = g.frames[next],
    [rain, rain2, before] = await Promise.all([rainPicture(g, k), rainPicture(g, next), start < 0 ? null : rainPicture(g, start), hourLines(F), hourLines(N)]);
  const V = VIEWS[view],
    L = LOOK,
    P = lambert(V.lon, V.lat);
  const w = cv.clientWidth,
    h = cv.stageH?.() || Math.round(Math.min(w * (w < 560 ? 1 : 0.68), 720)), // stageH, count and flow: set by story.js
    ctx = sizeCanvas(cv, h),
    [W, H, fold] = fine(w, h),
    S = Math.max(w / V.w, h / V.h);
  const to = (lon, lat) => {
    const [x, y] = P.to(lon, lat);
    return [w / 2 + x * S, h / 2 - y * S];
  };
  const lonlat = (x, y) => P.from((x - w / 2) / S, (h / 2 - y) / S);
  /* Pixel -> grid position, the ground and its light, kept until the canvas changes size or view. */
  const id = [view, w, h].join();
  if (cv.track?.id !== id) {
    const pos = { gx: new Float32Array(W * H), gy: new Float32Array(W * H) },
      place = (x, y) => lonlat((x + 0.5) / fold, (y + 0.5) / fold),
      box = view === "near" ? "near" : "wide";
    for (let p = 0; p < W * H; p++) {
      const [lo, la] = place(p % W, (p / W) | 0);
      pos.gx[p] = (lo - g.w) / g.step;
      pos.gy[p] = (g.n - la) / g.step;
    }
    const [ground, shade] = await Promise.all([relief(W, H, place, box, "night"), relief(W, H, place, box, "shade")]);
    cv.track = { id, pos, ground, shade };
  }
  const { pos, ground, shade } = cv.track;
  ctx.fillStyle = L.ground;
  ctx.fillRect(0, 0, w, h);
  ctx.drawImage(ground, 0, 0, w, h);
  const totals = (from) => ({ a: sinceThen(rain, before, from), b: sinceThen(rain2, before, from) });
  ctx.globalAlpha = RAIN;
  /* against an older run (its folder): the difference at each point, in inches */
  let moved = null;
  if (less) {
    const old = await getJSON(less + "total.json"),
      time = Date.parse(g.run) + F.h * 36e5,
      A = await totalAt(g, time, since),
      B = await totalAt(old, time, since),
      id = [g.run, old.run, time].join();
    if (cv.moved?.id !== id) cv.moved = { id, v: A.v.map((x, i) => x * x - B.v[i] * B.v[i]), nx: g.nx, ny: g.ny, sites: Object.fromEntries(Object.keys(A.sites).map((c) => [c, [B.sites[c], A.sites[c]]])) };
    moved = cv.moved;
  }
  ctx.drawImage(
    moved ? bands({ W, H, pos, shade, light: 0.6, a: moved, steps: CHANGE }) :
    bands({
      ...{ W, H, pos, f: on, shade, light: 0.6 },
      ...(ratio
        ? { ...totals(RATIOS[ratio].from), steps: L.snow.map(([v, c]) => [Math.sqrt(v), c]) }
        : { a: rain, b: rain2, scale: 255 / 100, steps: WATER.map(([v, ...c]) => [Math.sqrt(v), ...c]) }),
    }),
    0,
    0,
    w,
    h,
  );
  ctx.globalAlpha = 1;
  polylines(ctx, lines.westStates, to, ...L.border);
  polylines(ctx, lines.west, to, ...L.coast);
  const shown = {
    time: new Date(Date.parse(g.run) + (on < 0.5 ? F : N).h * 36e5),
    hour: (on < 0.5 ? F : N).h,
    hours: g.frames.map((f) => f.h),
    run: g.run,
    k: on < 0.5 ? k : next,
    first: start + 1,
    count: g.frames.length,
  };
  if (ratio) {
    cv.count ? counted(ctx, to, cv.count, L) : places(ctx, to, w, true, L);
    return {
      ...shown,
      sites: Object.fromEntries(Object.entries(g.sites).map(([c, v]) => [c, v[shown.k].map((x, i) => Math.max(0, x - (v[start]?.[i] ?? 0)))])),
      since: start < 0 ? g.run : since,
      moved: moved?.sites,
      read: (x, y) => {
        const [lo, la] = lonlat(x, y),
          [i, j] = [(lo - g.w) / g.step, (g.n - la) / g.step];
        if (i < -0.5 || j < -0.5 || i > g.nx - 0.5 || j > g.ny - 0.5) return null;
        if (moved) {
          const d = at(moved.v, g.nx, g.ny, i, j);
          return `<b>${Math.abs(d) < 0.5 ? "About the same" : `${Math.round(Math.abs(d))}" ${d < 0 ? "less" : "more"} snow`}</b>than the older run`;
        }
        const now = pixel(on < 0.5 ? rain : rain2, i, j),
          then = before ? pixel(before, i, j) : [0, 0, 0],
          inches = MOST.map((most, c) => (Math.max(0, now[c] ** 2 - then[c] ** 2) * most) / 65025),
          water = inches[2],
          say = (v) => (v < 0.15 ? "0" : v < 1 ? v.toFixed(1) : Math.round(v)) + '"',
          own = RATIOS[ratio];
        return `<b>${say(inches[own.from])} of snow in the model</b>${water >= 0.05 ? `About ${Math.round(inches[own.from] / water)} to 1` : ""}`;
      },
    };
  }
  const { nx, ny } = g.lines,
    fold2 = g.lines.step / 2;
  const line = (s, scale) => {
    const v = decode({ nx, ny, delta: true, frames: [{ b: s }] }, 0);
    return finer(scale === 1 ? v : v.map((x) => x * scale), nx, ny);
  };
  for (const f of new Set([F, N])) {
    f.msl ||= line(f.p, 0.1);
    if (f.t) f.thick ||= line(f.t, 1); // a run just in has no thickness yet (app_maps.py, "full")
  }
  const mix = (a, b) => (on ? { ...a, v: a.v.map((x, i) => x + (b.v[i] - x) * on) } : a),
    msl = mix(F.msl, N.msl),
    thick = F.thick && mix(F.thick, N.thick);
  const px = (x, y) => to(g.w + x * fold2, g.n - y * fold2),
    seen = [];
  const draw = (z, lo, hi, step, look) => {
    let least = Infinity,
      most = -Infinity;
    for (const x of z.v) {
      if (x < least) least = x;
      if (x > most) most = x;
    }
    for (let lev = lo; lev <= hi; lev += step) {
      if (lev < least || lev > most) continue;
      const l0 = look(lev);
      ctx.beginPath();
      for (const l of contourLines(z.v, z.nx, z.ny, lev)) l.forEach((p, i) => ctx[i ? "lineTo" : "moveTo"](...px(...p)));
      ctx.strokeStyle = l0.color;
      ctx.lineWidth = l0.width;
      ctx.stroke();
    }
  };
  const tag = (z, lo, hi, step, cols, look) => {
    for (const lon of cols)
      for (let j = 0, i = Math.round((lon - g.w) / fold2); j < z.ny - 1; j++)
        for (let lev = lo; lev <= hi; lev += step) {
          const a = z.v[j * z.nx + i],
            b = z.v[(j + 1) * z.nx + i];
          if (a < lev === b < lev) continue;
          const [x, y] = px(i, j + (lev - a) / (b - a));
          if (x < 20 || x > w - 20 || y < 14 || y > h - 12 || seen.some((s) => Math.hypot(s[0] - x, s[1] - y) < 40)) continue;
          seen.push([x, y]);
          label(ctx, look(lev).text, x, y, { size: 12, weight: 600, fill: look(lev).color, halo: L.halo });
        }
  };
  const cold = (l) => ({ color: l <= 5400 ? L.cold : L.warm, width: l === 5400 ? 2.2 : 1, text: String(l / 10) }),
    iso = (l) => ({ color: L.ink, width: 1.2, text: String(l) });
  ctx.setLineDash([5, 4]);
  if (thick) draw(thick, 4800, 5940, 60, cold);
  ctx.setLineDash([]);
  draw(msl, 940, 1060, 4, iso);
  /* Between two hours a center slides to where the same kind of center is next, if one is near; else it stays with the nearer hour. */
  const far = (a, b) => Math.hypot((a[1] - b[1]) * 0.75, a[2] - b[2]),
    move = (c) => {
      const b = N.c.filter((x) => x[0] === c[0]).sort((x, y) => far(c, x) - far(c, y))[0];
      return b && far(c, b) < 7 ? [c[0], ...[1, 2, 3].map((i) => c[i] + (b[i] - c[i]) * on)] : on < 0.5 ? c : null;
    },
    centers = !on
      ? F.c
      : [...F.c.map(move).filter(Boolean), ...(on < 0.5 ? [] : N.c.filter((x) => !F.c.some((c) => c[0] === x[0] && far(c, x) < 7)))];
  const room = placeRoom(to);
  for (const [kind, lo, la, hpa] of centers) {
    const [x, y0] = to(lo, la),
      /* a center under the resorts' names moves up or down, just clear of them */
      y = [0, -12, 12, -24, 24, -36, 36, -48, 48].map((d) => y0 + d).find((q) => room.every((r) => Math.hypot(r[0] - x, r[1] - q - 10) > 30)) ?? y0;
    if (x < 24 || x > w - 24 || y < 18 || y > h - 30) continue;
    const color = kind === "L" ? L.warm : L.cold;
    seen.push([x, y], [x, y + 20]);
    label(ctx, kind, x, y, { size: 28, weight: 800, fill: color, halo: L.halo, w: 6 });
    label(ctx, String(Math.round(hpa)), x, y + 21, { size: 13, fill: color, halo: L.halo });
  }
  seen.push(...room);
  tag(msl, 940, 1060, 4, { near: [-114, -108.5, -103], west: [-120, -108, -100], wide: [-146, -128, -112, -100] }[view], iso);
  if (thick) tag(thick, 4800, 5940, 60, { near: [-112.5, -104.5], west: [-116, -103], wide: [-138, -120, -104] }[view], cold);
  cv.count ? counted(ctx, to, cv.count, L) : places(ctx, to, w, true, L);
  return {
    ...shown,
    partial: !thick,
    read: (x, y) => {
      const [lo, la] = lonlat(x, y),
        [a, b] = [(lo - g.w) / fold2, (g.n - la) / fold2],
        p = at(msl.v, msl.nx, msl.ny, a, b);
      if (p !== p) return null;
      const [amount, snow, ice] = pixel(rain, (lo - g.w) / g.step, (g.n - la) / g.step),
        q = (amount / 100) ** 2,
        kind =
          ice > 127 ? "sleet or freezing rain" : snow > 216 ? "snow" : snow < 39 ? "rain" : `rain and snow, more ${snow > 127 ? "snow" : "rain"}`;
      return `<b>${q < 0.015 ? "Dry" : `${q < 0.1 ? q.toFixed(2) : q.toFixed(1)}" of water as ${kind}`}</b>In the 6 hours before. Pressure ${Math.round(p)} mb${thick ? `, thickness ${Math.round(at(thick.v, thick.nx, thick.ny, a, b) / 10)}` : ""}`;
    },
  };
}

/* The flow map: canvas, layer name, frame number (or the time to show) -> draws it. Returns read(x, y), the pointer's text. */
/* dir: the folder of the run shown; regular: the folder with the regular ensemble of that run, for the AI against physics map. */
/* older, v2: the folder of an older run, whose heights this one is then held against */
async function drawFlow(cv, layer, k, at0, model = "phys", dir = "data/", regular = dir, older = null) {
  const L = LAYERS[layer],
    base = dir + MODELS[model].file,
    [g, extra, other, normal, lines] = await Promise.all([
      getJSON(layer === "diff" ? dir + "flow-ai-height.json" : base + "height.json"),
      L.file ? getJSON(`${base}${L.file}.json`) : null,
      older ? getJSON(older + "flow-height.json") : layer === "diff" ? getJSON(regular + "flow-height.json") : null,
      getJSON("assets/normal500.json"),
      getJSON("assets/outline.json"),
    ]);
  k = pickFrame(g, k, at0);
  const w = cv.clientWidth,
    h = cv.stageH?.() || Math.round(Math.min(w * (w < 560 ? 0.92 : 0.62), 660)),
    ctx = sizeCanvas(cv, h),
    [W, H, fold] = fine(w, h);
  /* look: {lon, lat, wide}: a closer look, centered there and as wide as that share of the usual map */
  const F = cv.look,
    S = F ? Math.min(Math.max(w, h) / (1.32 * F.wide), h / 0.3) : Math.max(w / 1.32, h / 0.72),
    [fx, fy] = F ? LCC.to(F.lon, F.lat) : [0, 0],
    X = (x) => (x - w / 2) / S + fx,
    Y = (y) => (h / 2 - y) / S + fy;
  const to = (lon, lat) => {
    const [x, y] = LCC.to(lon, lat);
    return [w / 2 + (x - fx) * S, h / 2 - (y - fy) * S];
  };
  let z = (g.frames[k].fine ||= finer(decode(g, k), g.nx, g.ny)),
    hour = g.frames[k].h;
  /* flow: a moment between two frames is drawn between them, so the shape glides while the story plays */
  if (cv.flow && at0 != null && k > 0) {
    const a = g.frames[k - 1],
      want = Math.max(g.frames[0].h, Math.min(hour, (at0 - Date.parse(g.run)) / 36e5)),
      part = (want - a.h) / (hour - a.h);
    if (part < 0.999) {
      const p = (a.fine ||= finer(decode(g, k - 1), g.nx, g.ny));
      z = { ...z, v: Float32Array.from(z.v, (v, i) => p.v[i] + (v - p.v[i]) * part) };
      hour = want;
    }
  }
  /* Pixel -> grid position, kept until the canvas changes size. */
  if (cv.geo?.w !== w || cv.geo.h !== h) {
    const gx = new Float32Array(W * H),
      gy = new Float32Array(W * H);
    for (let p = 0; p < W * H; p++) {
      const [lo, la] = LCC.from(X(((p % W) + 0.5) / fold), Y((((p / W) | 0) + 0.5) / fold));
      gx[p] = lo - g.w;
      gy[p] = g.n - la;
    }
    cv.geo = { w, h, gx, gy };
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
  /* AI against physics: g is the AI ensemble, z2 the regular one at the same hour of the same run */
  let z2 = null;
  if (other) {
    const q = older
      ? other.frames.find((f) => Date.parse(other.run) + f.h * 36e5 === Date.parse(g.run) + hour * 36e5)
      : other.run === g.run
        ? other.frames.find((f) => f.h === hour)
        : null;
    if (!q) throw Error(older ? "the older run doesn't reach this hour" : "the two ensembles are from different runs");
    z2 = q.fine ||= finer(decode(other, other.frames.indexOf(q)), other.nx, other.ny);
  }
  const physAt = (x, y) => at(z2.v, z2.nx, z2.ny, 2 * x, 2 * y);
  const val = extra
    ? (x, y) => at(ev, extra.nx, extra.ny, x, y)
    : z2
      ? (x, y) => heightAt(x, y) - physAt(x, y)
      : (x, y) => heightAt(x, y) - usualAt(x, y);
  ctx.fillStyle = isDark() ? "#c9c6d4" : "#f3f2f7";
  ctx.fillRect(0, 0, w, h);
  paint(ctx, w, h, W, H, older ? LAYERS.diff.stops : L.stops, (p) => val(G.gx[p], G.gy[p]));
  polylines(ctx, lines.flowStates, to, "#5d587580", 0.7);
  polylines(ctx, lines.flow, to, "#2a2540", 1);
  const px = (gx, gy) => to(g.w + gx / 2, g.n - gy / 2);
  for (const [q, color, dash] of z2
    ? [
        [older ? z : z2, "#17132b", []],
        [older ? z2 : z, "#c81673", [7, 5]],
      ]
    : [[z, "#17132bd9", []]]) {
    ctx.setLineDash(dash);
    for (let lev = 4800; lev <= 6000; lev += z2 ? 120 : 60) {
      ctx.beginPath();
      for (const l of contourLines(q.v, q.nx, q.ny, lev)) l.forEach((p, i) => ctx[i ? "lineTo" : "moveTo"](...px(...p)));
      ctx.strokeStyle = color;
      ctx.lineWidth = z2 ? 1.8 : lev === 5400 || lev === 5700 ? 2.4 : 1.1;
      ctx.stroke();
    }
  }
  ctx.setLineDash([]);
  const zl = older ? z : z2 || z;
  const seen = [];
  for (const lon of [-150, -132, -98])
    for (let j = 0; j < z.ny - 1; j++) {
      const i = (lon - g.w) * 2,
        a = zl.v[j * z.nx + i],
        b = zl.v[(j + 1) * z.nx + i];
      for (let lev = 4800; lev <= 6000; lev += 120)
        if (a < lev !== b < lev) {
          const [x, y] = px(i, j + (lev - a) / (b - a));
          if (x > 24 && x < w - 24 && y > 14 && y < h - 14 && seen.every((s) => Math.hypot(s[0] - x, s[1] - y) > 34)) {
            seen.push([x, y]);
            label(ctx, String(lev / 10), x, y, { size: 12, weight: 600, fill: "#17132b", halo: "#fffffff0" });
          }
        }
    }
  cv.over?.(ctx, to, t);
  places(ctx, to, w, false);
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
      if (older && H === H) return `<b>${Math.abs(Math.round(v)) < 5 ? "About the same" : `${Math.abs(Math.round(v))} m ${v < 0 ? "lower, so more trough" : "higher, so more ridge"}`}</b>${Math.round(H / 10)} dam now, ${Math.round(physAt(a, b) / 10)} in the older run`;
      if (z2 && H === H)
        return `<b>AI ${Math.abs(Math.round(v))} m ${v < 0 ? "lower" : "higher"}</b>AI ${Math.round(H / 10)} dam, regular ensemble ${Math.round(physAt(a, b) / 10)}`;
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
const CLOSE = { colorado: { w: -107.75, e: -104.85, s: 38.75, n: 40.85 }, utah: { w: -112.2, e: -111.2, s: 40.43, n: 41.32 } };
/* Labels on the Utah map, four of them within ten miles: where each resort is, then how far its label sits from it (in label heights
   down, and which side). CLN carries our Alta/Snowbird number. The others are for the map only. */
const WASATCH = [
  ["Alta", -111.6335, 40.583, 1, 1.15, "CLN"],
  ["Snowbird", -111.657, 40.5715, -1, 0.5],
  ["Brighton", -111.586, 40.5985, 1, -0.05],
  ["Solitude", -111.592, 40.62, -1, -1.6],
  ["Snowbasin", -111.857, 41.21, 1, 0],
];

async function drawSnow(cv, region, first, last, ours, sites, close, dir = "data/") {
  const K = LOOK,
    [g, lines, pic, light] = await Promise.all([
      getJSON(`${dir}snow-${region}.json`),
      getJSON("assets/outline.json"),
      terrain(`${region}-night`),
      terrain(`${region}-shade`),
    ]);
  const mer = (la) => (Math.asinh(Math.tan((la * Math.PI) / 180)) * 180) / Math.PI,
    v = (close && CLOSE[region]) || g;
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
    /* the outer half of an edge cell reads that cell */
    edge = (n, q) => Math.max(0, Math.min(n - 1, q)),
    spot = (lo, my) => [edge(g.nx, (lo - g.w) / cell - 0.5), edge(g.ny, (top - my) / cell - 0.5)],
    val = (lo, my) => at(sum, g.nx, g.ny, ...spot(lo, my));
  const big = w > 520,
    [PW, PH, fold] = fine(w, h),
    lay = (c, p, k1) => c.drawImage(p, (g.w - v.w) * k1, (mer(v.n) - top) * k1, (g.e - g.w) * k1, (top - mer(g.s)) * k1);
  ctx.fillStyle = K.ground;
  ctx.fillRect(0, 0, w, h);
  if (pic) {
    ctx.imageSmoothingQuality = "high";
    lay(ctx, pic, k);
    ctx.globalAlpha = 1;
  }
  /* Pixel -> grid position and the ground's light, kept until the canvas changes size or the map its cut. */
  const id = [region, close, w].join();
  if (cv.snow?.id !== id) {
    const pos = { gx: new Float32Array(PW * PH), gy: new Float32Array(PW * PH) },
      shade = document.createElement("canvas");
    for (let p = 0; p < PW * PH; p++) [pos.gx[p], pos.gy[p]] = spot(v.w + ((p % PW) + 0.5) / fold / k, mer(v.n) - (((p / PW) | 0) + 0.5) / fold / k);
    shade.width = PW;
    shade.height = PH;
    const c = shade.getContext("2d");
    c.fillStyle = "#808080";
    c.fillRect(0, 0, PW, PH);
    c.imageSmoothingQuality = "high";
    if (light) lay(c, light, k * fold);
    cv.snow = { id, pos, shade };
  }
  ctx.globalAlpha = 0.96;
  ctx.drawImage(
    bands({ W: PW, H: PH, pos: cv.snow.pos, a: { v: sum, nx: g.nx, ny: g.ny }, steps: K.snow, shade: cv.snow.shade, light: 0.8 }),
    0,
    0,
    w,
    h,
  );
  ctx.globalAlpha = 1;
  const L = lines.regions[region];
  polylines(ctx, L.counties, to, ...K.county);
  polylines(ctx, L.states, to, K.state[0], 2.6);
  polylines(ctx, L.roads, to, K.road[0], big ? 4.4 : 3.6);
  polylines(ctx, L.roads, to, K.road[1], big ? 2.2 : 1.8);
  polylines(ctx, L.resorts, to, "#17132b", big ? 5 : 4);
  polylines(ctx, L.resorts, to, "#ffe14d", big ? 2.4 : 2);
  for (const [n, lo, la, side] of TOWNS[region]) {
    const [x, y] = to(lo, la);
    if (x < 24 || x > w - 24 || y < 24 || y > h - 24 || (!big && n === "Park City")) continue;
    ctx.fillStyle = "#fff";
    ctx.fillRect(x - 5, y - 5, 10, 10);
    ctx.fillStyle = "#17132b";
    ctx.fillRect(x - 3.5, y - 3.5, 7, 7);
    label(ctx, n, x + side * 10, y + 1, { size: 14, weight: 600, align: side > 0 ? "left" : "right", fill: K.ink, halo: K.halo });
  }
  /* One line per resort, beside its outline: the name, and our most likely amount if we made a call for exactly these mornings. */
  const size = big ? 18 : 15,
    tall = size + 14;
  const names = region === "utah" ? WASATCH.map(([name, lon, lat, side, down, code]) => ({ name, lon, lat, side, down, code })) : sites;
  for (const s of names) {
    const [x, at0] = to(s.lon, s.lat),
      y = at0 + (s.down || 0) * (tall + 4),
      c = ours[s.code],
      text = c ? `${s.name}  ${+c.ml.toFixed(1)}"` : s.name;
    ctx.font = `700 ${size}px NationalPark, Arial, sans-serif`;
    const wide = ctx.measureText(text).width + 18,
      left = s.side ? s.side < 0 : (!big && s.code === "CO070") || x + 20 + wide > w - 4,
      off = s.side ? (big ? 58 : 34) : 20,
      bx = left ? x - off - wide : x + off;
    if (s.side) {
      ctx.beginPath();
      ctx.moveTo(x, at0);
      ctx.lineTo(left ? bx + wide : bx, y);
      ctx.strokeStyle = K.ink;
      ctx.lineWidth = 2;
      ctx.stroke();
    }
    ctx.fillStyle = "#17132be6";
    ctx.beginPath();
    ctx.roundRect(bx, y - tall / 2, wide, tall, 6);
    ctx.fill();
    ctx.fillStyle = "#fff";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(text, bx + 9, y + 1.5);
  }
  return {
    /* At a resort the pointer reads that resort's own number, the one in the table; elsewhere the cells around it. */
    read: (x, y) => {
      const s = sites.find((q) => Math.hypot(to(q.lon, q.lat)[0] - x, to(q.lon, q.lat)[1] - y) < 14);
      if (!use.length) return null;
      return s ? { v: own(s), name: s.name } : { v: val(v.w + x / k, mer(v.n) - y / k) };
    },
    until: g.frames.at(-1).morning,
    run: g.run,
  };
}
