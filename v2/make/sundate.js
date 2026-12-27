/* Sun for any date and time, worked out on the phone or computer from the map's own heights and trees: nothing to download. Put into the storm map's script by stage.py, before stage.js.
   The method is the map's own Sun colors' (make/RULE-12.md: clear sky, direct sun only, a tree lets a little through), so the same date gives the same picture. Mountains off the map aren't counted. */
SUNDATE = (() => {
  const SITE = { altabird: [40.575, -111.645], jackson: [43.59, -110.86], steamboat: [40.46, -106.76], winterpark: [39.87, -105.78], highlands: [39.15, -106.87], copper: [39.48, -106.16], abasin: [39.635, -105.87] },
    r = Math.PI / 180,
    PASS = 0.8, // the share of the sun a tree stops
    COL = [[70, 88, 150, 150], [150, 165, 205, 115], [255, 226, 120, 140], [255, 160, 40, 165], [226, 62, 30, 175]],
    LIGHT = [[24, 42, 108, 175], [72, 92, 150, 120], [255, 188, 112, 84], [255, 222, 160, 112], [255, 246, 218, 150]], // one moment: shade is blue and sun is light, as you'd see it
    HOUR = [0, 60, 170, 430, 850], // watts for each of those
    WHOLE = [0.3, 1.75, 3.25, 4.75, 6.5]; // kilowatt hours over the day, lines at 1, 2.5, 4 and 5.5
  /* hours the clock in Denver is off UTC on a date, daylight saving included */
  const OFF = new Map(),
    off = (d) => {
      if (!OFF.has(d)) {
        const t = Date.parse(`${d}T19:00Z`),
          p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/Denver", hourCycle: "h23", day: "numeric", hour: "numeric" }).formatToParts(new Date(t)).map((q) => [q.type, +q.value]));
        OFF.set(d, p.hour - 19);
      }
      return OFF.get(d);
    };
  /* Where the sun stands: east, up, south. Good to about a hundredth of a degree before the air bends the light */
  function dir(d, h, m = M.m) {
    const [la, lo] = SITE[m] || SITE.copper,
      t = Date.parse(`${d}T00:00Z`) + (h - off(d)) * 36e5,
      n = t / 864e5 - 10957.5,
      L = 280.46 + 0.9856474 * n,
      g = (357.528 + 0.9856003 * n) * r,
      l = (L + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * r,
      e = 23.439 * r,
      dec = Math.asin(Math.sin(e) * Math.sin(l)),
      ra = Math.atan2(Math.cos(e) * Math.sin(l), Math.cos(l)),
      H = ((18.697374558 + 24.06570982441908 * n) * 15 + lo) * r - ra,
      f = la * r;
    return [-Math.cos(dec) * Math.sin(H), Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(H), -(Math.cos(f) * Math.sin(dec) - Math.sin(f) * Math.cos(dec) * Math.cos(H))];
  }
  /* A mountain's heights at 5 m (k 1) or 10 m (k 2), which way each spot faces, and the tops of its trees */
  function grid(k) {
    const S = (M.sund ??= {}),
      n0 = M.tr ? 1 : 0;
    if (S[k] && S[k].trees === n0) return S[k];
    const R = M.R,
      w = Math.floor(R.nx / k),
      h = Math.floor(R.ny / k),
      c = R.cs * k,
      z = new Float32Array(w * h);
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      let s = 0;
      for (let b = 0; b < k; b++) for (let a = 0; a < k; a++) s += M.h[(j * k + b) * R.nx + i * k + a];
      z[j * w + i] = s / k / k;
    }
    const N = new Float32Array(w * h * 3),
      top = z.slice(),
      s10 = Math.max(1, Math.round(5 / c)); // slope over about 10 m either way
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const a = Math.max(0, i - s10), b = Math.min(w - 1, i + s10), u = Math.max(0, j - s10), v = Math.min(h - 1, j + s10),
        gx = (z[j * w + b] - z[j * w + a]) / ((b - a) * c), gz = (z[v * w + i] - z[u * w + i]) / ((v - u) * c), q = 1 / Math.hypot(gx, 1, gz), o = (j * w + i) * 3;
      N[o] = -gx * q;
      N[o + 1] = q;
      N[o + 2] = -gz * q;
    }
    if (M.tr) for (let i = 0; i < M.tr.length; i += 3) {
      const a = (M.tr[i] / 10 / c) | 0, b = (M.tr[i + 1] / 10 / c) | 0;
      if (a < w && b < h) { const o = b * w + a, t = z[o] + M.tr[i + 2] / 10; if (t > top[o]) top[o] = t; }
    }
    return (S[k] = { trees: n0, w, h, c, z, N, top, km: (M.lo + M.hi) / 2000, U: new Float32Array(w * h), T: new Float32Array(w * h) });
  }
  /* The height below which each spot is in shade, passed on from cell to cell away from the sun: one walk over the mountain, however long the shadows */
  function sweep(G, src, out, s) {
    const { w, h, c } = G,
      l = Math.hypot(s[0], s[2]) || 1e-6,
      x = s[0] / l, y = s[2] / l,
      col = Math.abs(x) >= Math.abs(y),
      [n, m, si, f] = col ? [w, h, Math.sign(x), y / Math.abs(x)] : [h, w, Math.sign(y), x / Math.abs(y)],
      drop = (c * Math.hypot(1, f) * s[1]) / l,
      a = Math.floor(f), g = f - a,
      at = col ? (i, j) => j * w + i : (i, j) => i * w + j,
      dj = col ? w : 1;
    for (let p = 0; p < n; p++) {
      const i = si > 0 ? n - 1 - p : p,
        up = i + si,
        o0 = at(i, 0);
      if (!p) { for (let j = 0; j < m; j++) out[o0 + j * dj] = -1e9; continue; }
      const u0 = at(up, 0);
      for (let j = 0; j < m; j++) {
        const q = j + a;
        if (q < 0 || q + 1 >= m) { out[o0 + j * dj] = -1e9; continue; }
        const A = u0 + q * dj, B = A + dj,
          va = out[A] > src[A] ? out[A] : src[A], vb = out[B] > src[B] ? out[B] : src[B];
        out[o0 + j * dj] = va * (1 - g) + vb * g - drop;
      }
    }
  }
  const beam = (s, km) => { const el = Math.asin(s[1]) / r, am = 1 / (s[1] + 0.50572 * (el + 6.07995) ** -1.6364); return 1353 * ((1 - 0.14 * km) * 0.7 ** (am ** 0.678) + 0.14 * km); };
  /* Direct sun on every spot at one moment, in watts, added to V times `by` */
  function light(G, s, V, by = 1) {
    if (s[1] < 0.0175) return; // under a degree
    const I = beam(s, G.km) * by, { z, N, U, T, trees } = G, n = z.length;
    sweep(G, z, U, s);
    if (trees) sweep(G, G.top, T, s);
    for (let o = 0; o < n; o++) {
      const d = N[o * 3] * s[0] + N[o * 3 + 1] * s[1] + N[o * 3 + 2] * s[2];
      if (d <= 0) continue;
      const a = (z[o] - U[o]) / 1.5 + 1; // the edge of a shadow is a cell or so wide
      if (a <= 0) continue;
      V[o] += I * d * (a < 1 ? a : 1) * (trees ? 1 - PASS * Math.min(1, Math.max(0, (T[o] - z[o]) / 3)) : 1);
    }
  }
  const STEP = 1 / 3;
  let DAYS = new Map();
  /* A whole day added up, a few moments at a time so the page keeps moving */
  async function whole(d) {
    const id = M.m + d + (M.tr ? 1 : 0), m = M;
    if (DAYS.has(id)) return DAYS.get(id);
    const G = grid(2), V = new Float32Array(G.z.length);
    let t = performance.now();
    for (let h = 5; h <= 21; h += STEP) {
      light(G, dir(d, h), V, STEP / 1000);
      if (performance.now() - t > 24) { await new Promise((k) => setTimeout(k)); t = performance.now(); if (M != m) return null; }
    }
    if (DAYS.size > 5) DAYS.delete(DAYS.keys().next().value);
    DAYS.set(id, { G, V });
    return DAYS.get(id);
  }
  function paintOn({ w, h }, V, stops, COL) {
    const c = document.createElement("canvas"), x = c.getContext("2d"), I = x.createImageData(w, h), p = I.data, L = new Uint8ClampedArray(1024 * 4), hi = stops[4];
    c.width = w; c.height = h;
    for (let k = 0; k < 1024; k++) {
      const v = (k / 1023) * hi;
      let i = 0;
      while (i < 3 && v > stops[i + 1]) i++;
      const u = Math.min(1, Math.max(0, (v - stops[i]) / (stops[i + 1] - stops[i])));
      for (let q = 0; q < 4; q++) L[k * 4 + q] = COL[i][q] * (1 - u) + COL[i + 1][q] * u;
    }
    for (let o = 0, q = 0; o < V.length; o++, q += 4) {
      const k = Math.min(1023, (V[o] / hi) * 1023 | 0) * 4;
      p[q] = L[k]; p[q + 1] = L[k + 1]; p[q + 2] = L[k + 2]; p[q + 3] = L[k + 3];
    }
    x.putImageData(I, 0, 0);
    return c;
  }
  /* the picture for "date@hours" or "date@day" */
  function canvas(key) {
    const [d, t] = key.split("@");
    if (t == "day") { const q = DAYS.get(M.m + d + (M.tr ? 1 : 0)); return q ? paintOn(q.G, q.V, WHOLE, COL) : null; }
    const G = grid(PHONE ? 2 : 1), V = new Float32Array(G.z.length);
    light(G, dir(d, +t), V);
    return paintOn(G, V, HOUR, LIGHT);
  }
  /* One run through a day: the average sun on it every 20 minutes, in watts. The map's own rule for "in the sun": 150 watts */
  function run(L, d) {
    const P = L.flat(), k = Math.ceil(P.length / 90), Q = P.filter((_, i) => i % k == 0), G = grid(1), o = [];
    for (let h = 5 + 2 / 3; h <= 20.4; h += STEP) {
      const s = dir(d, h);
      if (s[1] < 0.0175) { o.push([h, 0]); continue; }
      const I = beam(s, G.km), l = Math.hypot(s[0], s[2]);
      let t = 0;
      for (const p of Q) {
        const i = Math.min(G.w - 1, (p[0] / G.c) | 0), j = Math.min(G.h - 1, (p[1] / G.c) | 0), c = j * G.w + i, z = G.z[c] + 0.6,
          f = G.N[c * 3] * s[0] + G.N[c * 3 + 1] * s[1] + G.N[c * 3 + 2] * s[2];
        if (f <= 0) continue;
        let see = 1;
        for (let e = 7; e < 6000; e += Math.max(4, e * 0.03)) {
          const a = ((p[0] + (s[0] / l) * e) / G.c) | 0, b = ((p[1] + (s[2] / l) * e) / G.c) | 0, y = z + (s[1] / l) * e;
          if (a < 0 || b < 0 || a >= G.w || b >= G.h || y > M.hi + 5) break;
          if (G.z[b * G.w + a] > y) { see = 0; break; }
          if (e < 250 && G.top[b * G.w + a] > y) see = 1 - PASS;
        }
        t += f * see;
      }
      o.push([h, Math.round((I * t) / Q.length)]);
    }
    const on = o.filter((q) => q[1] >= 150);
    return { d, by: o.map(([h, v]) => [Math.round(h * 100) / 100, v]), from: on.length ? on[0][0] : null, to: on.length ? on.at(-1)[0] + STEP : null, best: o.reduce((a, b) => (b[1] > a[1] ? b : a))[0] };
  }
  return { on: 0, key: "", dir, canvas, whole, run, light, grid, get az() { const [d, t] = this.key.split("@"); if (!t || t == "day") return null; const s = dir(d, +t); return s[1] > 0 ? (Math.atan2(s[0], -s[2]) / r + 360) % 360 : null; } };
})();
