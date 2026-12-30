#!/usr/bin/env python3
"""The mountain model of research/PLAN.md section 89: the table, the bars, the trees and the score. One-off; mountain_model.py pulls the data.

Usage:
    mountain_fit.py ground DIR              terrain tiles and PRISM normals at the gauges -> DIR/ground.npz
    mountain_fit.py table  DIR              gauges, forecasts and ground joined -> DIR/table-<window>.npz; prints counts, never an amount beside a forecast
    mountain_fit.py choose DIR              tries settings on the choosing winters 2020-21 to 2022-23 only -> DIR/tries-<window>.csv
    mountain_fit.py report DIR              the tables again from the saved numbers; fits nothing
    mountain_fit.py score  DIR --reviewed   the one scoring run -> DIR/numbers-<window>.npz and DIR/result.md

Needs numpy, pandas, lightgbm; ground also rasterio and scipy.
"""
import collections
import datetime as dt
import io
import pathlib
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

WINDOWS = {"1-2": ((1, 1), (2, 2)), "3-5": ((3, 5),)}          # each of days 1 and 2 alone; days 3 to 5 added up
MAIN = "3-5"
CHOOSE, SCORE, NOW = (2020, 2021, 2022), (2023, 2024, 2025), 2026
NEW_ERA = 2023                                                 # ECMWF's ensemble at 9 km since June 27 2023
OURS = {"Alta": (40.588, -111.638), "Jackson": (43.588, -110.828), "Winter Park": (39.887, -105.763), "Copper": (39.502, -106.151),
        "A-Basin": (39.642, -105.872), "Steamboat": (40.457, -106.804)}
OURS_KM, BUFFER_KM, FOLDS, SEED = 40, 50, 5, 84
NEAR = 10                                                      # gauges a terrain guess borrows from
FLOOR = .005                                                   # inches: the least a start can be, so that it has a logarithm
BIG_Q, BIG_MIN = .975, .5
SIZES = (0, .2, .4, .6, .7, .8, .9, .95, .975, .99, 1)         # the ten forecast sizes of the trimmed bars
DRAWS, BLOCK = 2000, 10
TAILS = (2.5, 97.5)                                           # the ends of every range; section 90 widens them
G0, OMEGA = 9.81, 7.292e-5
TERRAIN = ("elev", "over10", "over30", "over60", "slope5", "slope20", "slope60", "up50", "up150")
SETTING = dict(num_leaves=31, trees=150, learning_rate=.05, power=1.5)      # picked by `choose` on the first three winters, Dec 29 2026
CHOSEN = True


# ---------- ground ----------
def km(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2))
    return 12742 * np.arcsin(np.sqrt(np.clip(np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2, 0, 1)))


def ground(root):
    import rasterio
    from scipy.ndimage import gaussian_filter
    st = pd.read_csv(root / "stations.csv")
    zoom, size = 8, 512
    n = 2 ** zoom

    def pix(lat, lon):
        return (np.asarray(lon) + 180) / 360 * n * size, (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n * size
    x0, x1 = int(pix(40, -126.5)[0] // size), int(pix(40, -101)[0] // size)
    y0, y1 = int(pix(50.8, 0)[1] // size), int(pix(30, 0)[1] // size)

    def tile(t):
        for i in range(4):
            try:
                with urllib.request.urlopen(f"https://s3.amazonaws.com/elevation-tiles-prod/geotiff/{zoom}/{t[0]}/{t[1]}.tif", timeout=60) as r:
                    return t, rasterio.open(io.BytesIO(r.read())).read(1)
            except OSError:
                if i == 3:
                    raise
    want = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    with ThreadPoolExecutor(16) as ex:
        got = dict(ex.map(tile, want))
    z = np.vstack([np.hstack([got[x, y] for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)]).astype("float32")
    z = np.where(z < 0, 0, z)                                  # the sea floor is no mountain
    out = collections.defaultdict(list)
    for la, lo, e in zip(st.lat, st.lon, st.elev_m):
        px, py = (float(v) for v in pix(la, lo))
        px, py, m = px - x0 * size, py - y0 * size, 40075e3 * np.cos(np.radians(la)) / (n * size)      # m: meters a pixel here
        r = int(155e3 / m)
        i, j = int(py), int(px)
        w = z[max(i - r, 0):i + r + 1, max(j - r, 0):j + r + 1]
        yy, xx = np.mgrid[max(i - r, 0):max(i - r, 0) + w.shape[0], max(j - r, 0):max(j - r, 0) + w.shape[1]]
        dx, dy = (xx - px) * m, (py - yy) * m                  # meters east and north of the gauge
        d = np.hypot(dx, dy)
        out["at"].append(z[i, j])
        for k in (10, 30, 60):
            out[f"mean{k}"].append(w[d <= k * 1e3].mean())
        for k in (5, 20, 60):                                  # the best plane through the ground within k km
            c = d <= k * 1e3
            a = np.c_[np.ones(c.sum()), dx[c], dy[c]]
            fit = np.linalg.lstsq(a, w[c], rcond=None)[0]
            out[f"gx{k}"].append(fit[1]), out[f"gy{k}"].append(fit[2])
        smooth = gaussian_filter(w, 1)                         # one lone peak pixel is no barrier
        bearing = np.degrees(np.arctan2(dx, dy)) % 360
        for k in (50, 150):
            c = (d <= k * 1e3) & (d > 3e3)
            out[f"up{k}"].append([smooth[c & (np.abs((bearing - s * 22.5 + 180) % 360 - 180) <= 22.5)].max() for s in range(16)])
    prism = np.zeros(len(st))
    for month in (11, 12, 1, 2, 3, 4):
        with urllib.request.urlopen(f"https://services.nacse.org/prism/data/get/normals/us/4km/ppt/{month:02d}", timeout=120) as r:
            f = zipfile.ZipFile(io.BytesIO(r.read()))
        with rasterio.open(io.BytesIO(f.read(next(x for x in f.namelist() if x.endswith(".tif"))))) as t:
            v = np.array([s[0] for s in t.sample(list(zip(st.lon, st.lat)))], float)
        if (v < 0).any():
            sys.exit("a gauge off PRISM's map")
        prism += v / 25.4
    np.savez_compressed(root / "ground.npz", prism=prism, **{k: np.array(v, "float32") for k, v in out.items()})
    off = np.abs(np.array(out["at"]) - st.elev_m)
    print(len(st), "gauges; tile ground against the gauge's listed height, m: median", round(float(np.median(off))), "worst", round(float(off.max())))


# ---------- truth ----------
def winter(d):
    return d.year - (d.month < 7)


def truth(root, codes, days):
    """(water [day, gauge], the same with the snowpack's gain where larger, counted [winter, gauge]). Day D: the reading dated D less the one dated D-1."""
    g = pd.read_csv(root / "gauges.csv.gz", usecols=["code", "element", "date", "value"])
    full = pd.date_range("2020-10-01", "2026-12-29")
    wide = {e: x.pivot(index="date", columns="code", values="value").pipe(lambda t: t.set_axis(pd.to_datetime(t.index))).reindex(index=full, columns=codes) for e, x in g.groupby("element")}
    rise = wide["PREC"].diff().round(3)
    rise = rise.where(rise >= -.1001).clip(lower=0)
    rise = rise.where(rise <= 10)
    pack = wide["WTEQ"].diff().clip(lower=0)
    both = rise.where(~(pack > rise), pack).where(rise.notna()).where(lambda t: t <= 10)
    ok = {}
    for s in range(2020, 2027):
        span = slice(f"{s}-11-01", f"{s + 1}-04-30")
        r, w = rise.loc[span], wide["WTEQ"].loc[span]
        grew = w.max() - w.bfill().iloc[0]
        ok[s] = ((r.notna().mean() >= .8) & ~(grew > 1.5 * r.sum())).values
    # AWDB's daily reading dated D is the one at the END of D, midnight PST, 08z on D+1 (checked against hourly readings Dec 29): so no shift
    return rise.reindex(days).values.astype("float32"), both.reindex(days).values.astype("float32"), ok


# ---------- the table ----------
def around(grid, ij, r):
    """[gauge, day, cells] the grid points within r cells of each gauge's nearest."""
    o = np.arange(-r, r + 1)
    a, b = np.meshgrid(o, o, indexing="ij")
    i = np.clip(ij[0][:, None] + a.ravel(), 0, grid.shape[0] - 1)
    j = np.clip(ij[1][:, None] + b.ravel(), 0, grid.shape[1] - 1)
    return grid[i, j].transpose(0, 2, 1)


def flow(z500, z850, ij, lat):
    """Geostrophic wind at the gauges from heights half a degree either side: (u, v at 500 mb, u, v halfway to 850, thickness, curvature) [gauge, day]."""
    i, j = ij
    f = 2 * OMEGA * np.sin(np.radians(lat))[:, None]
    dy, dx = 111.2e3, 111.2e3 * np.cos(np.radians(lat))[:, None]

    def at(z, a, b):
        return z[np.clip(i + a, 0, z.shape[0] - 1), np.clip(j + b, 0, z.shape[1] - 1)]
    uv = []
    for z in (z500, z850):
        uv += [-G0 / f * (at(z, -2, 0) - at(z, 2, 0)) / dy, G0 / f * (at(z, 0, 2) - at(z, 0, -2)) / dx]        # rows run north to south
    curve = at(z500, -6, 0) + at(z500, 6, 0) + at(z500, 0, 6) + at(z500, 0, -6) - 4 * at(z500, 0, 0)
    return uv[0], uv[1], (uv[0] + uv[2]) / 2, (uv[1] + uv[3]) / 2, at(z500, 0, 0) - at(z850, 0, 0), curve


def features(run, days, ij, lat, elev, g):
    """{name: [gauge]} of one run and one window (first, last day)."""
    a, b = days
    s = slice(a - 1, b)
    x = {}
    for fam in ("ecmwf", "gefs"):
        m = run[fam].astype("float32")
        t = m[:, :, s].sum(2)
        x[fam], x[fam + "_sd"] = t.mean(1), t.std(1)
        x[fam + "_01"], x[fam + "_05"] = (t >= .1).mean(1), (t >= .5).mean(1)
        by = m.mean(1)
        x[fam + "_before"] = by[:, a - 2] if a > 1 else np.full(len(lat), np.nan, "float32")
        x[fam + "_after"] = by[:, b]
        grid = run["g_" + fam].astype("float32")
        near = around(grid, ij, 1)[:, s].sum(1)
        x[fam + "_max3"], x[fam + "_mean3"] = near.max(1), near.mean(1)
        x[fam + "_mean9"] = around(grid, ij, 4)[:, s].sum(1).mean(1)
    u5, v5, u, v, thick, curve = (q[:, s].mean(1) for q in flow(run["z500"], run["z850"], ij, lat))
    speed = np.hypot(u, v)
    x |= {"wind500": np.hypot(u5, v5), "wind": speed, "from_e": -u / np.maximum(speed, .1), "from_n": -v / np.maximum(speed, .1), "from500_e": -u5 / np.maximum(np.hypot(u5, v5), .1),
          "from500_n": -v5 / np.maximum(np.hypot(u5, v5), .1), "thick": thick, "curve": curve}
    x["elev"] = elev
    for k in (10, 30, 60):
        x[f"over{k}"] = elev - g[f"mean{k}"]
    for k in (5, 20, 60):
        x[f"slope{k}"] = u * g[f"gx{k}"] + v * g[f"gy{k}"]          # m/s of lift: wind up the slope
    sector = np.round(np.degrees(np.arctan2(-u, -v)) % 360 / 22.5).astype(int) % 16
    for k in (50, 150):
        x[f"up{k}"] = g[f"up{k}"][np.arange(len(lat)), sector] - elev
    return x


def table(root):
    st, g = pd.read_csv(root / "stations.csv"), np.load(root / "ground.npz")
    g = {k: g[k] for k in g.files}
    lats, lons = np.arange(50, 30.4, -.25), np.arange(-124, -101.9, .25)
    ij = np.abs(lats[:, None] - st.lat.values).argmin(0), np.abs(lons[:, None] - st.lon.values).argmin(0)
    files = sorted((root / "runs").glob("*.npz"))
    runs = [dt.date.fromisoformat(f.stem) for f in files]
    first = np.load(files[0])
    if first["z500"].shape[:2] != (len(lats), len(lons)):
        sys.exit("the grid is not the one the pull used")
    every = pd.date_range(runs[0], runs[-1] + dt.timedelta(days=9))
    y1, y2, ok = truth(root, list(st.code), every)
    at = {d.date(): i for i, d in enumerate(every)}

    def one(f):
        with np.load(f) as z:
            run = {k: z[k] for k in z.files}
        return {w: [features(run, days, ij, st.lat.values, st.elev_m.values.astype("float32"), g) for days in ds] for w, ds in WINDOWS.items()}
    with ThreadPoolExecutor(3) as ex:
        got = list(ex.map(one, files))
    for w, ds in WINDOWS.items():
        names, rows = None, collections.defaultdict(list)
        for r, by in zip(runs, got):
            for (a, b), x in zip(ds, by[w]):
                span = [at[r] + k for k in range(a, b + 1)]
                day = [every[i].date() for i in span]
                if not all((d.month, d.day) >= (11, 1) or (d.month, d.day) <= (4, 30) for d in day):
                    continue
                s = winter(day[0])
                t = (every[span[0]].dayofyear - 15) / 365.25 * 2 * np.pi
                x = x | {"lead": np.full(len(st), a, "float32"), "season_c": np.full(len(st), np.cos(t), "float32"), "season_s": np.full(len(st), np.sin(t), "float32")}
                names = list(x)
                v, v2 = (np.where(ok[s], q[span].sum(0), np.nan) for q in (y1, y2))
                rows["x"].append(np.stack([x[k] for k in names], 1).astype("float32"))
                rows["y"].append(v), rows["y_pack"].append(v2), rows["day"].append(day[0].toordinal()), rows["season"].append(s)
        np.savez(root / f"table-{w}.npz", names=names, **{k: np.array(v) for k, v in rows.items()})
        y, s = np.array(rows["y"]), np.array(rows["season"])
        print(w, y.shape, "whole windows by winter:", {int(k): int(np.isfinite(y[s == k]).sum()) for k in np.unique(s)}, "blank inputs beyond the day before day 1:",
              int(sum(np.isnan(x[:, [i for i, n in enumerate(names) if not n.endswith("_before")]]).sum() for x in rows["x"])), flush=True)


class Table:
    """x [row, gauge, input], y [row, gauge]; a row is a run and a window."""

    def __init__(self, x, y, day, season, names, lat, lon, elev, over30, prism, y_pack=None):
        self.x, self.y, self.day, self.season, self.names = x, y, np.asarray(day), np.asarray(season), [str(n) for n in names]
        self.lat, self.lon, self.elev, self.over30, self.prism, self.y_pack = lat, lon, elev, over30, prism, y_pack
        self.f = x[:, :, [self.names.index("ecmwf"), self.names.index("gefs")]]
        self.whole = np.isfinite(y) & np.isfinite(self.f).all(2)
        self.apart = km(lat[:, None], lon[:, None], lat, lon)

    @classmethod
    def load(cls, root, w):
        t, st, g = np.load(root / f"table-{w}.npz"), pd.read_csv(root / "stations.csv"), np.load(root / "ground.npz")
        return cls(t["x"], t["y"], t["day"], t["season"], t["names"], st.lat.values, st.lon.values, st.elev_m.values, st.elev_m.values - g["mean30"], g["prism"], t["y_pack"])

    def totals(self):
        """{winter: (gauge total [gauge], forecast totals [gauge, family], windows [gauge])} over whole windows."""
        out = {}
        for s in np.unique(self.season):
            r, k = self.season == s, self.whole[self.season == s]
            out[int(s)] = (np.where(k, self.y[r], 0).sum(0), np.where(k[:, :, None], self.f[r], 0).sum(0), k.sum(0))
        return out


# ---------- the bars ----------
def own_factor(tot, seasons):
    """[gauge, family] gauge total over forecast total; blank without a record."""
    y, f = sum(tot[s][0] for s in seasons), sum(tot[s][1] for s in seasons)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((f > 0) & (y > 0)[:, None], y[:, None] / f, np.nan)


def guess_factor(t, factor, use, reach, slope):
    """[gauge, family] each place's factor guessed from the NEAR nearest gauges of `use` at least BUFFER_KM away."""
    use = np.flatnonzero(use & np.isfinite(factor).all(1))
    d = t.apart[:, use]
    d = np.where(d >= BUFFER_KM, d, np.inf)
    k = np.argsort(d, 1)[:, :NEAR]
    dk = np.take_along_axis(d, k, 1)
    w = np.exp(-(dk - dk[:, :1]) / reach)
    moved = np.log(factor[use])[k] + slope * (t.over30[:, None] - t.over30[use][k])[:, :, None] / 1000
    return np.exp((w[:, :, None] * moved).sum(1) / w.sum(1)[:, None])


def prism_factor(t, tot, seasons, use):
    """PRISM's winter over the forecast's own average there, times one number for the West from the gauges in `use`."""
    y, f, n = (sum(tot[s][i] for s in seasons) for i in range(3))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = t.prism[:, None] / (f / n[:, None])
        c = np.nansum(y[use]) / np.nansum((r * f)[use], 0)
    return r * c


def number(t, factor, rows):
    return (t.f[rows] * factor[None]).mean(2)


def trim_fit(start, y, whole):
    """The multiplier by forecast size: (size, multiplier) knots. Size: the number over the place's own average number."""
    usual = np.nanmean(np.where(whole, start, np.nan), 0)
    s, v = (start / usual)[whole], (y / usual)[whole]
    edge = np.quantile(s, SIZES)
    edge[-1] += 1
    b = np.clip(np.searchsorted(edge, s, "right") - 1, 0, len(SIZES) - 2)
    n = np.bincount(b, minlength=len(SIZES) - 1)
    a = np.bincount(b, s, len(SIZES) - 1)
    k = (n > 0) & (a > 0)                                      # many dry windows make the lowest sizes one and the same: an empty size, or one of zeros only, has no multiplier
    return usual, a[k] / n[k], np.bincount(b, v, len(SIZES) - 1)[k] / a[k]


def trim(start, fit, usual=None):
    own, size, mult = fit
    u = own if usual is None else usual
    return start * np.interp(start / u, size, mult)


# ---------- places left out ----------
def groups(lat, lon):
    """[gauge] 0: within OURS_KM of our mountains; 1 to FOLDS: 2 by 2 degree squares dealt at random."""
    ours = np.min([km(lat, lon, *p) for p in OURS.values()], 0) <= OURS_KM
    sq = np.floor(lat / 2).astype(int) * 1000 + np.floor(lon / 2).astype(int)
    names = np.unique(sq)
    deal = np.random.default_rng(SEED).permutation(len(names)) % FOLDS + 1
    return np.where(ours, 0, deal[np.searchsorted(names, sq)])


def clear_of(t, left):
    """Gauges at least BUFFER_KM from every left-out one."""
    return t.apart[:, left].min(1) >= BUFFER_KM


# ---------- the trees ----------
def fit_trees(x, y, start, scale, setting, threads=4):
    import lightgbm as lgb
    p = setting["power"]
    d = lgb.Dataset(x, y, weight=(scale ** (p - 2)).astype("float32"), init_score=np.log(start), free_raw_data=True)
    return lgb.train({"objective": "tweedie", "tweedie_variance_power": p, "num_leaves": setting["num_leaves"], "learning_rate": setting["learning_rate"], "min_data_in_leaf": 500, "feature_fraction": .6,
                      "bagging_fraction": .5, "bagging_freq": 1, "lambda_l2": 10, "max_bin": 127, "seed": SEED, "num_threads": threads, "verbose": -1, "deterministic": True}, d, setting["trees"])


def inputs(t, rows, start, terrain=True):
    """[row, gauge, input] with the start and the era; the terrain inputs taken out for the twin."""
    keep = [i for i, n in enumerate(t.names) if terrain or n not in TERRAIN]
    era = np.broadcast_to((t.season[rows] >= NEW_ERA).astype("float32")[:, None], start.shape)
    return np.concatenate([t.x[rows][:, :, keep], start[:, :, None].astype("float32"), era[:, :, None]], 2)


def starts(t, tot, seasons, target, use=None, guess=None):
    """The untrimmed start for the rows of winter `target`: own factor (guess None) or a guess from the gauges in `use`; never from the row's own winter."""
    s = [q for q in seasons if q != target]
    factor = own_factor(tot, s)
    if guess is not None:
        factor = guess_factor(t, factor, use, *guess)
    return np.maximum(number(t, factor, t.season == target), FLOOR)


def one_test(t, tot, seasons, test, setting, left=None, trees=("model", "twin"), threads=4):
    """{method: [row of the test winter, gauge]} learned on `seasons`. left: the held-out gauges (test B); None is test A.
    A held-out gauge's record is blanked here, so nothing below can reach it."""
    rows = t.season == test
    if left is not None:
        tot = {s: tuple(np.where(left if v.ndim == 1 else left[:, None], np.nan if i == 0 else v, v) for i, v in enumerate(q)) for s, q in tot.items()}
        use = clear_of(t, left)
        guess = pick_guess(t, tot, seasons, use)
    else:
        use, guess = np.ones(len(t.lat), bool), None
    out = {"raw": t.f[rows].mean(2)}
    train = [np.flatnonzero(t.season == s) for s in seasons]
    st = {s: starts(t, tot, seasons, s, use, guess) for s in seasons}
    whole = {s: t.whole[r] & use & np.isfinite(st[s]) for s, r in zip(seasons, train)}
    if left is None:
        out["factor"] = number(t, own_factor(tot, seasons), rows)
        late = [s for s in seasons if s >= NEW_ERA] or seasons
        old, new = own_factor(tot, seasons), own_factor(tot, late)
        out["factor, new"] = number(t, np.where(np.isfinite(new), new, old), rows)
        pairs = {"factor": st}
    else:
        out["guess"] = number(t, guess_factor(t, own_factor(tot, seasons), use, *guess), rows)
        out["prism"] = number(t, prism_factor(t, tot, seasons, use), rows)
        pairs = {"guess": st, "prism": {s: number(t, prism_factor(t, tot, [q for q in seasons if q != s], use), t.season == s) for s in seasons}}
    cat = {k: np.concatenate(list(v.values())) for k, v in pairs.items()}
    y, w = np.concatenate([t.y[r] for r in train]), np.concatenate([whole[s] for s in seasons])
    for k, v in cat.items():
        fit = trim_fit(v, y, w & np.isfinite(v))
        # a held-out place has no training rows, so its usual is the forecast number's own average there: no gauge in it
        own = np.nanmean(v, 0)
        out[k + ", trimmed"] = trim(out[k], fit, np.where(np.isfinite(fit[0]), fit[0], own))
    if left is None:
        out["factor, new, trimmed"] = trim(out["factor, new"], fit)
    if trees:
        begin = np.maximum(out["factor" if left is None else "guess"], FLOOR)
        scale = np.broadcast_to(np.nanmean(cat["factor" if left is None else "guess"], 0), w.shape)[w]
        for name in trees:
            on = name == "model"
            x = np.concatenate([inputs(t, r, st[s], on)[whole[s]] for s, r in zip(seasons, train)])
            m = fit_trees(x, y[w], np.concatenate([st[s][whole[s]] for s in seasons]), scale, setting, threads)
            z = inputs(t, np.flatnonzero(rows), begin, on)
            out[name] = begin * np.exp(m.predict(z.reshape(-1, z.shape[2]), raw_score=True, num_threads=threads)).reshape(begin.shape)
            if on:
                out["_gain"] = m.feature_importance("gain")
    return out


def pick_guess(t, tot, seasons, use):
    """(reach km, height slope a km) for the terrain guess: the smallest squared miss of the log factor of each gauge in `use`, hidden with its neighborhood."""
    f, best = own_factor(tot, seasons), (np.inf, 0, 0)
    f = np.where(use[:, None], f, np.nan)
    for reach in (25, 50, 100, 200):
        for slope in np.arange(0, 1.01, .1):
            e = np.nanmean((np.log(guess_factor(t, f, use, reach, slope)) - np.log(f)) ** 2)
            best = min(best, (float(e), reach, float(slope)))
    return best[1:]


# ---------- the score ----------
class Score:
    """Everything of one test and window is a sum over blocks of ten days inside a winter, so a redraw is a weighting of blocks."""

    def __init__(self, y, whole, day, season, usual, big, numbers, keep):
        self.season = season
        start = np.array([dt.date(int(s), 11, 1).toordinal() for s in season])
        ids = [(int(s), int(b)) for s, b in zip(season, (day - start) // BLOCK)]
        self.blocks = sorted(set(ids))
        self.of = np.array([self.blocks.index(i) for i in ids])
        for v in numbers.values():
            whole = whole & np.isfinite(v)                     # the same windows for every method
        keep = keep & (whole.sum(0) > 0) & (usual > 0)
        y, whole, usual, big = y[:, keep], whole[:, keep], usual[keep], big[keep]
        self.whole, self.big = whole, whole & (y >= big)
        self.n = self.by(whole.astype(float))
        self.m = {}
        for k, v in numbers.items():
            v = v[:, keep]
            e = np.where(whole, v - y, 0) / usual
            rank = np.where(whole, v, -np.inf)
            named = np.zeros_like(whole)
            for g in range(whole.shape[1]):
                named[np.argsort(-rank[:, g], kind="stable")[:self.big[:, g].sum()], g] = True
            said = whole & (v >= big)
            self.m[k] = {"abs": self.by(np.abs(e)), "sq": self.by(e ** 2), "sum": self.by(np.where(whole, v, 0) / usual), "hit": self.by((named & self.big).astype(float)).sum(1),
                         "size": self.by(np.where(self.big, v, 0) / usual).sum(1), "said": self.by(said.astype(float)).sum(1), "came": self.by((said & self.big).astype(float)).sum(1),
                         "said_f": self.by(np.where(said, v, 0) / usual).sum(1), "said_y": self.by(np.where(said, y, 0) / usual).sum(1)}
        self.y = self.by(np.where(whole, y, 0) / usual)
        self.bigs, self.big_y = self.by(self.big.astype(float)).sum(1), self.by(np.where(self.big, y, 0) / usual).sum(1)
        rng = np.random.default_rng(SEED)
        self.w = np.zeros((DRAWS + 1, len(self.blocks)))
        for s in sorted({b[0] for b in self.blocks}):
            k = np.array([i for i, b in enumerate(self.blocks) if b[0] == s])
            np.add.at(self.w, (np.arange(1, DRAWS + 1)[:, None], k[rng.integers(0, len(k), (DRAWS, len(k)))]), 1)
        self.w[0] = 1                                          # row 0: as it is

    def by(self, v):
        out = np.zeros((len(self.blocks), v.shape[1]))
        np.add.at(out, self.of, v)
        return out

    def miss(self, k, kind, w=None):
        """Each gauge's average, then all gauges alike. [draw]"""
        w = self.w if w is None else w
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.nanmean((w @ self.m[k][kind]) / (w @ self.n), 1)

    def only(self, s):
        return np.array([[float(b[0] == s) for b in self.blocks]])

    def bar(self, bars, kind, w=None):
        return np.min([self.miss(b, kind, w) for b in bars], 0)

    def gain(self, k, bars, kind, w=None):
        return 1 - self.miss(k, kind, w) / self.bar(bars, kind, w)

    def catches(self, k):
        return self.w @ self.m[k]["hit"] / (self.w @ self.bigs)

    def size(self, k):
        return float(self.m[k]["size"].sum() / self.big_y.sum())

    def total(self, k):
        return float(self.m[k]["sum"].sum() / self.y.sum())


def ends(v):
    return tuple(float(q) for q in np.nanpercentile(v[1:], TAILS))


def judge(sc, bars, who="model", twin="twin"):
    """Section 89's label and every number it rests on."""
    a, q = sc.gain(who, bars, "abs"), sc.gain(who, bars, "sq")
    first = min(bars, key=lambda b: sc.miss(b, "sq")[0])
    years = sorted({b[0] for b in sc.blocks})
    ahead = [min(sc.gain(who, bars, "abs", sc.only(s))[0], sc.gain(who, bars, "sq", sc.only(s))[0]) > 0 for s in years]
    c = sc.catches(who) - sc.catches(first)
    t = sc.gain(who, [twin], "abs") if twin else None
    r = {"abs": a[0], "abs_r": ends(a), "sq": q[0], "sq_r": ends(q), "bar": first, "ahead": sum(ahead), "total": sc.total(who), "catch": sc.catches(who)[0], "catch_bar": sc.catches(first)[0], "catch_r": ends(c),
         "size": sc.size(who), "size_bar": sc.size(first), "twin": t[0] if twin else np.nan, "twin_r": ends(t) if twin else (np.nan, np.nan)}
    closer = min(a[0], q[0]) >= .05 and min(r["abs_r"][0], r["sq_r"][0]) > 0 and r["ahead"] >= min(2, len(years)) and abs(r["total"] - 1) <= .05
    if min(a[0], q[0]) < .02:
        label = "Dud"
    elif not closer:
        label = "Tie"
    elif r["catch_r"][1] < 0 or r["size"] < min(r["size_bar"], 1) - .03:
        label = "Closer by calling low, not a win"
    else:
        label = "Win" if r["catch_r"][0] > 0 else "Win on ordinary days only"
        if twin:
            label += ", from terrain" if r["twin_r"][0] > 0 else ", not from terrain"
    return r | {"label": label}


BARS = {"A": ("factor", "factor, new", "factor, trimmed", "factor, new, trimmed"), "B": ("guess", "prism", "guess, trimmed", "prism, trimmed")}
GAUGES = {"766:UT:SNTL": "Snowbird (Alta)", "689:WY:SNTL": "Phillips Bench (Jackson)", "335:CO:SNTL": "Berthoud Summit (Winter Park)", "505:CO:SNTL": "Grizzly Peak (A-Basin)",
          "415:CO:SNTL": "Copper Mountain", "825:CO:SNTL": "Tower (Steamboat)"}


# ---------- the runs ----------
def both_tests(t, tot, seasons, test, setting, folds, which="AB", trees=("model", "twin")):
    """{"A" or "B": {method: [row of the test winter, gauge]}}; B is put together from its left-out groups."""
    fold, out = groups(t.lat, t.lon), {}
    if "A" in which:
        out["A"] = one_test(t, tot, seasons, test, setting, trees=trees)
    if "B" in which:
        whole = {}
        for f in folds:
            left = fold == f
            for k, v in one_test(t, tot, seasons, test, setting, left=left, trees=trees).items():
                if k == "_gain":
                    whole[k] = whole.get(k, 0) + v
                else:
                    whole.setdefault(k, np.full(v.shape, np.nan))[:, left] = v[:, left]
        out["B"] = whole
    return out


def squared(t, test, v, usual):
    rows = t.season == test
    k = t.whole[rows] & np.isfinite(v)
    with np.errstate(invalid="ignore", divide="ignore"):
        return float(np.nanmean(np.where(k, ((v - t.y[rows]) / usual) ** 2, 0).sum(0) / k.sum(0)))


TRIES = [dict(num_leaves=n, trees=k, learning_rate=r, power=p) for n, k, r, p in
         ((31, 300, .05, 1.5), (15, 300, .05, 1.5), (63, 300, .05, 1.5), (31, 150, .05, 1.5), (31, 600, .05, 1.5), (31, 300, .05, 1.2), (31, 300, .05, 1.8), (7, 300, .05, 1.5), (15, 150, .03, 1.5))]


def choose(root, w):
    """Each choosing winter left out in turn; B leaves out two of the six groups a winter. Never reads a scored winter."""
    t = Table.load(root, w)
    keep = np.isin(t.season, CHOOSE)
    t = Table(t.x[keep], t.y[keep], t.day[keep], t.season[keep], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)
    tot = t.totals()
    usual, rows = np.nanmean(t.y, 0), []
    for i, setting in enumerate(TRIES):
        got = collections.defaultdict(list)
        for j, s in enumerate(CHOOSE):
            o = both_tests(t, tot, [q for q in CHOOSE if q != s], s, setting, (2 * j, 2 * j + 1), trees=("model", "twin") if i == 0 else ("model",))
            for test, x in o.items():
                for k, v in x.items():
                    if k != "_gain":
                        got[test, k].append(squared(t, s, v, usual))
        got = {k: float(np.mean(v)) for k, v in got.items()}
        if i == 0:
            print(w, {f"{a} {b}": round(v, 4) for (a, b), v in got.items()}, flush=True)
        rows.append(setting | {"window": w, "A": got["A", "model"], "B": got["B", "model"]})
        print(w, rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(root / f"tries-{w}.csv", index=False)


def run(root, w, setting):
    """The numbers of every method for the scored winters and, test A only, for this fall."""
    t = Table.load(root, w)
    tot, names, parts, gain = t.totals(), None, [], 0
    for s in SCORE + (NOW,):
        o = both_tests(t, tot, [q for q in range(2020, s)], s, setting, range(FOLDS + 1), which="A" if s == NOW else "AB")
        gain = gain + o["A"].pop("_gain")
        for x in o.values():
            x.pop("_gain", None)
        parts.append({f"{a}|{k}": v for a, x in o.items() for k, v in x.items()})
        print(w, s, "done", flush=True)
    names = sorted(parts[0])
    np.savez_compressed(root / f"numbers-{w}.npz", gain=gain, inputs=np.array(t.names + ["start", "new era"]), **{k: np.concatenate([p[k] for p in parts[:-1]]).astype("float32") for k in names},
                        **{"now|" + k: v.astype("float32") for k, v in parts[-1].items()})


def pct(v, signed=True):
    return f"{100 * v:+.1f}%" if signed else f"{100 * v:.0f}%"


def line(r):
    return (f"| {r['label']} | {r['bar']} | {pct(r['abs'])} ({pct(r['abs_r'][0])} to {pct(r['abs_r'][1])}) | {pct(r['sq'])} ({pct(r['sq_r'][0])} to {pct(r['sq_r'][1])}) | {r['ahead']} | {r['total']:.2f} | "
            f"{pct(r['catch'], 0)} / {pct(r['catch_bar'], 0)} ({pct(r['catch_r'][0])} to {pct(r['catch_r'][1])}) | {r['size']:.2f} / {r['size_bar']:.2f} | {pct(r['twin'])} ({pct(r['twin_r'][0])} to {pct(r['twin_r'][1])}) |")


HEAD = ["| Where | Reading | Best bar | Average miss smaller by | Squared miss smaller by | Winters ahead | Total over gauges | Big days caught, model / bar (difference) | Size on big days, model / bar | Average miss against the twin |", "|" + "---|" * 10]


def report(root, windows=(MAIN, "1-2"), pack=False):
    out = ["Big days: the same count named by each method. Size: forecast over gauge on the days a big one fell. Ranges are 95%.", ""]
    st = pd.read_csv(root / "stations.csv")
    for w in windows:
        t, z = Table.load(root, w), np.load(root / f"numbers-{w}.npz")
        if pack:
            t.y, t.whole = t.y_pack, t.whole & np.isfinite(t.y_pack)
        usual, big = np.nanmean(np.where(np.isin(t.season, CHOOSE + SCORE)[:, None], t.y, np.nan), 0), None
        big = np.maximum(np.nanquantile(np.where(np.isin(t.season, CHOOSE + SCORE)[:, None], t.y, np.nan), BIG_Q, 0), BIG_MIN)
        rows, fold = np.isin(t.season, SCORE), groups(t.lat, t.lon)
        for test in "AB":
            n = {k[2:]: z[k] for k in z.files if k.startswith(test + "|")}

            def score(keep):
                return Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], usual, big, n, keep)
            every = score(np.ones(len(fold), bool))
            out += [f"### Days {w.replace('-', ' to ')}, test {test}: {'known gauges, new winter' if test == 'A' else 'new places, new winter'}", "", *HEAD]
            out.append(f"| **All {every.whole.shape[1]} gauges** ({int(every.whole.sum()):,} windows, {int(every.bigs.sum()):,} big) " + line(judge(every, BARS[test])))
            ours = score(fold == 0)
            out.append(f"| Our mountains ({ours.whole.shape[1]} gauges, {int(ours.bigs.sum())} big) " + line(judge(ours, BARS[test])))
            for f in range(1, FOLDS + 1):
                sc = score(fold == f)
                out.append(f"| Group {f} ({sc.whole.shape[1]}) " + line(judge(sc, BARS[test])))
            if test == "A":
                for code, name in GAUGES.items():
                    k = (st.code == code).values & np.isfinite(usual)
                    if k.any() and t.whole[rows][:, k].any():
                        out.append(f"| {name} " + line(judge(score(k), BARS[test])))
            out += ["", "| Method | Average miss (share of a usual window) | Squared | Total over gauges | Big days caught | Size on big days | Said big | of those, came | forecast over gauge then |" + "".join(f" Average miss {s}-{(s + 1) % 100} |" for s in SCORE), "|" + "---|" * (9 + len(SCORE))]
            for k in ("raw",) + BARS[test] + ("twin", "model"):
                m = every.m[k]
                out.append(f"| {k} | {every.miss(k, 'abs')[0]:.3f} | {every.miss(k, 'sq')[0]:.3f} | {every.total(k):.2f} | {pct(every.catches(k)[0], 0)} | {every.size(k):.2f} | {int(m['said'].sum())} | {pct(m['came'].sum() / max(m['said'].sum(), 1), 0)} | "
                           f"{m['said_f'].sum() / max(m['said_y'].sum(), 1e-9):.2f} |" + "".join(f" {every.miss(k, 'abs', every.only(s))[0]:.3f} |" for s in SCORE))
            out.append("")
        g = z["gain"] / z["gain"].sum()
        out += ["Biggest inputs of the model in A (share of what the splits bought): " + ", ".join(f"{z['inputs'][i]} {pct(g[i], 0)}" for i in np.argsort(-g)[:12]) + ".", ""]
        now = t.season == NOW
        if t.whole[now].any():
            for name, keep in (("all gauges", np.ones(len(fold), bool)), ("our mountains", fold == 0)):
                sc = Score(t.y[now], t.whole[now], t.day[now], t.season[now], usual, big, {k[6:]: z[k] for k in z.files if k.startswith("now|A|")}, keep)
                r = judge(sc, BARS["A"])
                out += [f"This fall, {name} (new ECMWF version, learned on six winters; {int(sc.whole.sum()):,} windows, {int(sc.bigs.sum())} big; a description): average miss {pct(r['abs'])}, squared {pct(r['sq'])}, big days caught {pct(r['catch'], 0)} against {pct(r['catch_bar'], 0)}, total {r['total']:.2f}.", ""]
    return "\n".join(out) + "\n"


def write(root):
    (root / "result.md").write_text(report(root))
    (root / "result-snowpack.md").write_text(report(root, (MAIN,), pack=True))


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", "Mean of empty slice|All-NaN slice")
    job, where, *rest = sys.argv[1:] if len(sys.argv) > 2 else sys.exit(__doc__)
    where = pathlib.Path(where)
    if job in ("ground", "table"):
        globals()[job](where)
    elif job == "choose":
        for w in rest or WINDOWS:
            choose(where, w)
    elif job == "score":
        if "--reviewed" not in rest:
            sys.exit("scored once, after the rules and this code are reviewed: add --reviewed")
        if not CHOSEN:
            sys.exit("set SETTING from `choose` first, then CHOSEN = True")
        for w in WINDOWS:
            run(where, w, SETTING)
        write(where)
    elif job == "report":
        write(where)
    else:
        sys.exit(__doc__)
