#!/usr/bin/env python3
"""Do AI forecasts bring mountain water closer, 3 to 5 days out? Rules: research/PLAN.md section 90. One-off; it builds on mountain_model.py and mountain_fit.py (section 89).

Usage:
    mountain_ai.py pull DIR [graphcast|aifs]   past AI forecasts at the gauges -> DIR/ai/<model>-<date>.npz (skips runs already there)
    mountain_ai.py builds DIR                  which build of GraphCast made each run -> DIR/ai-builds.csv
    mountain_ai.py choose DIR                  the mix's one weight and trimmed or not, on the choosing winters only -> prints; set PICK by hand
    mountain_ai.py score DIR --reviewed        the one scoring run -> DIR/ai-numbers-<window>.npz and DIR/ai-result.md
    mountain_ai.py report DIR                  the tables again from the saved numbers; fits nothing

Needs numpy, pandas, lightgbm; pull also h5py, fsspec, aiohttp (GraphCast), xarray, zarr, icechunk (AIFS). No key. Nothing here touches a live forecast.
A run's file: water [gauge, day 1 to 8], inches, bilinear, days as in mountain_model.py. 00z runs only.
"""
import datetime as dt
import http.client
import pathlib
import sys
import threading
import time
import urllib.error
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mountain_fit as mf  # noqa: E402
import mountain_model as mm  # noqa: E402

BUCKET = "https://noaa-oar-mlwp-data.s3.amazonaws.com"
FIRST = {"graphcast": dt.date(2022, 1, 1), "aifs": dt.date(2024, 4, 1)}      # the first run each archive holds
LAST_DAY = 5                                                                # days 1 to 5 are all the test reads
MM_IN = 25.4


# ---------- pull ----------
class Missing(Exception):
    pass


def cut(url, a, n):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{a + n - 1}"}), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise Missing(url) from e
            if i == 4:
                raise
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError):
            if i == 4:
                raise
        time.sleep(3 * (i + 1))


H5 = threading.Lock()


def graphcast(day, st, pool):
    """GraphCast (operational version) started from ECMWF's analysis, as NOAA and CIRA saved it: 6-hour water, meters. Only that one field is read, by byte range."""
    import fsspec
    import h5py
    url = f"{BUCKET}/GRAP_v100_IFS/{day:%Y/%m%d}/GRAP_v100_IFS_{day:%Y%m%d}00_f000_f240_06.nc"
    try:
        f = fsspec.filesystem("http", asynchronous=False).open(url, block_size=1 << 18, cache_type="readahead")
    except FileNotFoundError as e:
        raise Missing(url) from e
    with H5, h5py.File(f, "r") as h:
        v = h["apcp"]
        ends = ((h["time"][:] - h["time"][0]) / 3600).astype(int)
        lats, lons = h["latitude"][:].astype(float), h["longitude"][:].astype(float)
        if v.attrs["units"] not in (b"m", "m") or v.dtype != np.dtype("<f4") or ends[1] != 6 or int(h["time"][0]) != int(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc).timestamp()):
            raise ValueError(f"not the file it should be: {url}")
        want = [k for k in range(1, len(ends)) if ends[k] <= 24 * (LAST_DAY + 1) + mm.DAY_START + 6]
        if v.chunks:
            if v.chunks != (1, len(lats), len(lons)) or v.compression != "gzip" or v.fletcher32:
                raise ValueError(f"another layout: {v.chunks} {v.compression} {url}")
            at, shuffle = [(lambda c: (c.byte_offset, c.size))(v.id.get_chunk_info_by_coord((k, 0, 0))) for k in want], v.shuffle
        else:
            n = 4 * len(lats) * len(lons)
            at, shuffle = [(v.id.get_offset() + k * n, n) for k in want], None

    def one(p):
        raw = cut(url, *p)
        if len(raw) != p[1]:
            raise OSError("a short read")
        if shuffle is not None:
            raw = zlib.decompress(raw)
        a = np.frombuffer(raw, "u1").reshape(4, -1).T.copy().view("<f4") if shuffle else np.frombuffer(raw, "<f4")
        return a.reshape(len(lats), len(lons))
    got = np.stack(list(pool.map(one, at)))                        # step, lat, lon
    return gauge_days(got, ends[want], st, lats, lons), float(got.min()), float(got.max())


def gauge_days(got, ends, st, lats, lons):
    """[gauge, day] inches from 6-hour water in meters [step, lat, lon], each step ending at its hour in `ends`."""
    i, j, w = mm.bilinear(st.assign(lon=st.lon % 360) if lons.max() > 180 else st, lats, lons)
    x = (got[:, i, j] * w).sum(2) * 1000 / MM_IN                   # step, gauge: inches in the step
    return (mm.day_weights(ends)[:LAST_DAY] / 6 @ x).T              # the part of each step inside the gauge's day


def builds(root):
    import fsspec
    import h5py

    def one(f):
        d = dt.date.fromisoformat(f.stem[-10:])
        for i in range(4):
            try:
                with fsspec.filesystem("http").open(f"{BUCKET}/GRAP_v100_IFS/{d:%Y/%m%d}/GRAP_v100_IFS_{d:%Y%m%d}00_f000_f240_06.nc", block_size=1 << 18) as u, H5, h5py.File(u, "r") as h:
                    a = {k: v.decode() if isinstance(v, bytes) else str(v) for k, v in h.attrs.items()}
                return {"run": d, "build": a.get("version"), "made": a.get("creation_time")}
            except (OSError, http.client.HTTPException):
                if i == 3:
                    raise
                time.sleep(3)
    with ThreadPoolExecutor(8) as ex:
        t = pd.DataFrame(ex.map(one, sorted((root / "ai").glob("graphcast-*.npz"))))
    t.to_csv(root / "ai-builds.csv", index=False)
    print(t.groupby("build", dropna=False).run.agg(["count", "min", "max"]))


def aifs_store():
    import json

    import icechunk
    import xarray as xr
    href = json.loads(mm.get("https://stac.dynamical.org/ecmwf-aifs-single-forecast/collection.json"))["assets"]["icechunk-https"]["href"]
    ds = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)
    return ds.precipitation_surface.sel(latitude=slice(mm.NORTH, mm.SOUTH), longitude=slice(mm.WEST, mm.EAST), lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(24 * (LAST_DAY + 1) + mm.DAY_START + 6, "h")))


def aifs(day, st, ds):
    """ECMWF's AIFS Single from dynamical.org (CC BY 4.0): mean rate since the last step."""
    try:
        r = ds.sel(init_time=np.datetime64(day.isoformat())).transpose("lead_time", "latitude", "longitude")
    except KeyError as e:
        raise Missing(str(day)) from e
    ends = (r.lead_time.values / np.timedelta64(1, "h")).astype(int)
    v = r.values[1:]
    i, j, w = mm.bilinear(st, r.latitude.values, r.longitude.values)
    h = mm.day_weights(ends[1:])[:LAST_DAY] * 3600 / MM_IN
    return (h @ (v[:, i, j] * w).sum(2)).T, float(np.nanmin(v)), float(np.nanmax(v))


def pull(root, model):
    (root / "ai").mkdir(exist_ok=True)
    st = pd.read_csv(root / "stations.csv")
    days = [d for s in mm.SEASONS for d in mm.issue_days(s) if d >= FIRST[model]]
    todo = [d for d in days if not (root / f"ai/{model}-{d}.npz").exists()]
    print(model, len(days), "due,", len(todo), "to read", flush=True)
    pool = ThreadPoolExecutor(32)
    ds = aifs_store() if model == "aifs" else None

    def one(d):
        for tries in range(4):
            try:
                x, lo, hi = aifs(d, st, ds) if model == "aifs" else graphcast(d, st, pool)
                break
            except Missing:
                return d, None
            except (OSError, RuntimeError):
                if tries == 3:
                    return d, "failed"
                time.sleep(5)
        tmp = root / f"ai/{model}-{d}.part.npz"
        np.savez_compressed(tmp, water=x.astype("float32"), lo=lo, hi=hi)
        tmp.rename(root / f"ai/{model}-{d}.npz")
        return d, float(np.isnan(x).mean())
    t, gone = time.time(), []
    with ThreadPoolExecutor(4) as ex:
        for n, (d, blank) in enumerate(ex.map(one, todo), 1):
            if blank is None or blank == "failed":
                gone.append((str(d), blank or "not in the archive"))
            elif blank:
                print(d, "blank share", round(blank, 3), flush=True)
            if n % 50 == 0:
                print(d, n, f"{time.time() - t:.0f} s", flush=True)
    print(model, "done; without a file:", len(gone), gone[:60], flush=True)


# ---------- the numbers ----------
AI = (2021, 2022, 2023, 2024, 2025, 2026)                      # winters with GraphCast; 2021-22 from January
PICKING = (2021, 2022)
mf.TAILS = (.5, 99.5)                                          # section 90's ranges are 99%
WEIGHTS = tuple(i / 10 for i in range(11))
PICK = {"3-5": (.4, False), "1-2": (.4, False)}                # {window: (weight, trimmed)}, from `choose` on Jan-Apr 2022 and 2022-23, Dec 29 2026
BARS = mf.BARS["A"]


def water(root, model, t, a, b):
    """[row, gauge] of one saved model for the rows of table t: (the window's water, the day before, the day after); blank where there is no file."""
    lead = t.x[:, 0, t.names.index("lead")].astype(int)
    n, out = len(t.lat), np.full((3, *t.y.shape), np.nan, "float32")
    for r, (d, k) in enumerate(zip(t.day, lead)):
        f = root / f"ai/{model}-{dt.date.fromordinal(int(d) - int(k))}.npz"
        if f.exists():
            v = np.maximum(np.load(f)["water"], 0)
            assert len(v) == n
            last = k + b - a
            out[0, r] = v[:, k - 1:last].sum(1)
            if k > 1:
                out[1, r] = v[:, k - 2]
            if last < v.shape[1]:
                out[2, r] = v[:, last]
    return out


def factor_of(t, c, seasons):
    """[gauge] gauge total over the forecast's, on whole windows of `seasons`."""
    r = np.isin(t.season, seasons)
    k = t.whole[r] & np.isfinite(c[r])
    y, f = np.where(k, t.y[r], 0).sum(0), np.where(k, c[r], 0).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((f > 0) & (y > 0), y / f, np.nan)


def ours(t, tot, seasons, rows):
    """Section 89's plain factor number."""
    return mf.number(t, mf.own_factor(tot, seasons), rows)


def mixed(t, tot, c, w, seasons, target, c_seasons=None):
    """The untrimmed mix for the rows of winter `target`; every factor from `seasons` less the target."""
    s = [q for q in seasons if q != target]
    rows = t.season == target
    return (1 - w) * ours(t, tot, s, rows) + w * c[rows] * factor_of(t, c, c_seasons or [q for q in s if q in AI])


def curve(t, starts):
    """trim_fit over {winter: number}."""
    y = np.concatenate([t.y[t.season == s] for s in starts])
    k = np.concatenate([t.whole[t.season == s] for s in starts])
    v = np.concatenate(list(starts.values()))
    return mf.trim_fit(v, y, k & np.isfinite(v))


def bent(v, fit):
    return mf.trim(v, fit, np.where(np.isfinite(fit[0]), fit[0], np.nanmean(v, 0)))


def picking_numbers(t, tot, c, w, s):
    """(the mix, the trimmed mix) for picking winter s: nothing measured in s goes in."""
    other = PICKING[1 - PICKING.index(s)]
    v = mixed(t, tot, c, w, mf.CHOOSE, s)
    return v, bent(v, curve(t, {other: mixed(t, tot, c, w, [q for q in mf.CHOOSE if q != s], other, c_seasons=[other])}))


def picking(t, c):
    """[(squared miss over the picking winters alike, weight, trimmed)]. t holds the choosing winters only."""
    tot, usual, out = t.totals(), np.nanmean(t.y, 0), []
    for w in WEIGHTS:
        plain, trimmed = [], []
        for s in PICKING:
            v, b = picking_numbers(t, tot, c, w, s)
            plain.append(mf.squared(t, s, v, usual)), trimmed.append(mf.squared(t, s, b, usual))
        out += [(float(np.mean(plain)), w, False), (float(np.mean(trimmed)), w, True)]
    return out


def learn(t, x_more, starts, begin, target, setting, threads):
    """Trees from `starts` {winter: number}, for the rows of `target`. x_more [row, gauge, input] or None: the AI inputs."""
    def grid(rows, start):
        x = mf.inputs(t, rows, start, terrain=False)
        return x if x_more is None else np.concatenate([x, x_more[rows]], 2)
    seasons = list(starts)
    rows = [np.flatnonzero(t.season == s) for s in seasons]
    good = {s: t.whole[r] & starts[s][1] for s, r in zip(seasons, rows)}
    low = {s: np.maximum(starts[s][0], mf.FLOOR) for s in seasons}
    k = np.concatenate([good[s] for s in seasons])
    x = np.concatenate([grid(r, low[s])[good[s]] for s, r in zip(seasons, rows)])
    scale = np.broadcast_to(np.nanmean(np.where(k, np.concatenate(list(low.values())), np.nan), 0), k.shape)[k]
    m = mf.fit_trees(x, np.concatenate([t.y[r] for r in rows])[k], np.concatenate([low[s][good[s]] for s in seasons]), scale, setting, threads)
    b = np.maximum(begin, mf.FLOOR)
    z = grid(np.flatnonzero(t.season == target), b)
    v = b * np.exp(m.predict(z.reshape(-1, z.shape[2]), raw_score=True, num_threads=threads)).reshape(b.shape)
    return np.where(np.isfinite(begin), v, np.nan), m.feature_importance("gain")


def one_winter(t, ai, target, pick, setting, threads=4):
    """{method: [row of the target winter, gauge]}, learned on earlier winters only. ai: water()'s three arrays."""
    w, trimmed = pick
    keep = t.season <= target
    t = mf.Table(t.x[keep], np.where((t.season == target)[:, None], np.nan, t.y)[keep], t.day[keep], t.season[keep], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)   # the target's gauges are blanked here
    ai = ai[:, keep]
    c, tot = ai[0], t.totals()
    seasons = [int(s) for s in np.unique(t.season) if s < target]
    late = [s for s in seasons if s in AI]
    rows = t.season == target
    out = {k: v for k, v in mf.one_test(t, tot, seasons, target, setting, trees=()).items()}
    out["graphcast"] = c[rows] * factor_of(t, c, late)
    for q in WEIGHTS:
        v = mixed(t, tot, c, q, seasons, target)
        out[f"w={q:.1f}"] = v
        out[f"w={q:.1f}, trimmed"] = bent(v, curve(t, {s: mixed(t, tot, c, q, seasons, s) for s in late}))
    out["mix"] = out[f"w={w:.1f}" + (", trimmed" if trimmed else "")]
    e, sd = (t.x[:, :, t.names.index(k)] for k in ("ecmwf", "ecmwf_sd"))
    more = np.stack([*ai, (c - e) / np.maximum(sd, .02)], 2).astype("float32")
    seen = {s: np.isfinite(c[t.season == s]) for s in late}
    a = {s: mixed(t, tot, c, w, seasons, s) for s in late}
    b = {s: ours(t, tot, [q for q in seasons if q != s], t.season == s) for s in late}
    same = {s: seen[s] & np.isfinite(a[s]) & np.isfinite(b[s]) for s in late}        # the same rows for both
    out["learned"], out["_gain"] = learn(t, more, {s: (a[s], same[s]) for s in late}, out[f"w={w:.1f}"], target, setting, threads)
    out["twin"], _ = learn(t, None, {s: (b[s], same[s]) for s in late}, out["factor"], target, setting, threads)
    return out


def one_year(t, c, a, w, learnt=2024, target=2025):
    """AIFS beside the others, every factor from one winter. A description."""
    tot, rows = t.totals(), t.season == target
    base, g, s = ours(t, tot, [learnt], rows), c[rows] * factor_of(t, c, [learnt]), a[rows] * factor_of(t, a, [learnt])
    return {"factor": base, "graphcast": g, "aifs": s, "mix, graphcast": (1 - w) * base + w * g, "mix, aifs": (1 - w) * base + w * s, "mix, both": (1 - w) * base + w * (g + s) / 2}


def choosing(root, w):
    t = mf.Table.load(root, w)
    k = np.isin(t.season, mf.CHOOSE)
    t = mf.Table(t.x[k], t.y[k], t.day[k], t.season[k], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)
    return t, water(root, "graphcast", t, *mf.WINDOWS[w][0])[0]


def score(root):
    for w in mf.WINDOWS:
        t = mf.Table.load(root, w)
        ai = water(root, "graphcast", t, *mf.WINDOWS[w][0])
        parts = [one_winter(t, ai, s, PICK[w], mf.SETTING) for s in mf.SCORE + (mf.NOW,)]
        gain = sum(p.pop("_gain") for p in parts)
        extra = one_year(t, ai[0], water(root, "aifs", t, *mf.WINDOWS[w][0])[0], PICK[w][0])
        np.savez_compressed(root / f"ai-numbers-{w}.npz", gain=gain, **{k: np.concatenate([p[k] for p in parts[:-1]]).astype("float32") for k in parts[0]},
                            **{"now|" + k: v.astype("float32") for k, v in parts[-1].items()}, **{"aifs|" + k: v.astype("float32") for k, v in extra.items()})
        print(w, "done", flush=True)


# ---------- the reading ----------
def beats(sc, a, b):
    """Both misses smaller, both ranges clear of 0."""
    return min(mf.ends(sc.gain(a, [b], k))[0] for k in ("abs", "sq")) > 0


def judge(sc, who, twin, bars=BARS):
    """Section 90's label: section 89's, "Small but real", and "Not from GraphCast" where the learned mix's twin did as well."""
    r = mf.judge(sc, bars, who, twin)
    r["label"] = r["label"].replace(", not from terrain", "").replace(", from terrain", "")
    if r["label"] == "Tie" and min(r["abs_r"][0], r["sq_r"][0]) > 0 and r["ahead"] >= 2 and r["catch_r"][1] >= 0 and abs(r["total"] - 1) <= .05 and r["size"] >= min(r["size_bar"], 1) - .03:
        r["label"] = "Small but real"
    if who == "learned" and r["label"] not in ("Tie", "Dud") and not beats(sc, who, twin):
        r["label"] = "Not from GraphCast"
    return r


HEAD = ["| Where | Method | Reading | Best bar | Average miss smaller by | Squared miss smaller by | Winters ahead | Total over gauges | Big caught, method / bar (difference) | Size on big days, method / bar | Average miss against its twin |", "|" + "---|" * 11]


def report(root):
    out = ["Ranges are 99%. The learned mix's twin has no GraphCast; the mix's twin column is its lead over the plain factor.", ""]
    st = pd.read_csv(root / "stations.csv")
    for w in (mf.MAIN, "1-2"):
        t, z = mf.Table.load(root, w), np.load(root / f"ai-numbers-{w}.npz")
        whole = np.where(np.isin(t.season, mf.CHOOSE + mf.SCORE)[:, None], t.y, np.nan)
        usual, big = np.nanmean(whole, 0), np.maximum(np.nanquantile(whole, mf.BIG_Q, 0), mf.BIG_MIN)
        near = mf.groups(t.lat, t.lon) == 0
        n = {k: z[k] for k in z.files if "|" not in k and k != "gain"}

        def sc(rows, numbers, keep):
            return mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], usual, big, numbers, keep)
        rows, every = np.isin(t.season, mf.SCORE), np.ones(len(near), bool)
        everywhere = sc(rows, n, every)
        out += [f"### Days {w.replace('-', ' to ')}: weight {PICK[w][0]:.1f}{', trimmed' if PICK[w][1] else ''}", "", *HEAD]
        spots = [("All", every), ("Our mountains", near)] + [(name, (st.code == code).values) for code, name in mf.GAUGES.items()]
        for name, keep in spots:
            s = everywhere if name == "All" else sc(rows, n, keep)
            for who, twin in (("mix", "factor"), ("learned", "twin")):
                r = judge(s, who, twin)
                out.append(f"| {name} ({s.whole.shape[1]} gauges, {int(s.bigs.sum()):,} big) | {who} " + mf.line(r))
        a, q = everywhere.gain("learned", ["mix"], "abs"), everywhere.gain("learned", ["mix"], "sq")
        out += ["", f"The learned mix against the mix: average miss {mf.pct(a[0])} ({mf.pct(mf.ends(a)[0])} to {mf.pct(mf.ends(a)[1])}), squared {mf.pct(q[0])} ({mf.pct(mf.ends(q)[0])} to {mf.pct(mf.ends(q)[1])}). "
                f"Against its twin: squared {mf.pct(everywhere.gain('learned', ['twin'], 'sq')[0])}, beats it: {beats(everywhere, 'learned', 'twin')}. "
                f"The one to use: {'learned' if judge(everywhere, 'learned', 'twin')['label'] not in ('Tie', 'Dud', 'Not from GraphCast') and beats(everywhere, 'learned', 'mix') else 'mix'}.", ""]
        out += ["| Method | Average miss | Squared miss | Total over gauges | Big caught | Size on big days |" + "".join(f" Average / squared {s}-{(s + 1) % 100} |" for s in mf.SCORE) + " Our mountains, average / squared / caught |", "|" + "---|" * (7 + len(mf.SCORE))]
        by = sc(rows, n, near)
        for k in ["raw", *BARS, "graphcast", "mix", "twin", "learned"] + [k for k in n if k.startswith("w=")]:
            out.append(f"| {k} | {everywhere.miss(k, 'abs')[0]:.3f} | {everywhere.miss(k, 'sq')[0]:.3f} | {everywhere.total(k):.2f} | {mf.pct(everywhere.catches(k)[0], 0)} | {everywhere.size(k):.2f} |"
                       + "".join(f" {everywhere.miss(k, 'abs', everywhere.only(s))[0]:.3f} / {everywhere.miss(k, 'sq', everywhere.only(s))[0]:.3f} |" for s in mf.SCORE)
                       + f" {by.miss(k, 'abs')[0]:.3f} / {by.miss(k, 'sq')[0]:.3f} / {mf.pct(by.catches(k)[0], 0)} |")
        k = t.whole[rows] & np.isfinite(n["graphcast"]) & np.isfinite(n["factor"])
        out += ["", f"How alike the misses are (correlation, GraphCast's against the plain factor's): {np.corrcoef(((n['graphcast'] - t.y[rows]) / usual)[k], ((n['factor'] - t.y[rows]) / usual)[k])[0, 1]:.2f}.", ""]
        for tag, season, who, bars in (("now|", mf.NOW, ("mix", "learned"), BARS), ("aifs|", 2025, ("graphcast", "aifs", "mix, graphcast", "mix, aifs", "mix, both"), ("factor",))):
            m, r = {k[len(tag):]: z[k] for k in z.files if k.startswith(tag) and k != tag + "_gain"}, t.season == season
            for name, keep in (("all gauges", every), ("our mountains", near)):
                s = sc(r, m, keep)
                if not s.whole.any():
                    continue
                out += [f"{'This fall' if tag == 'now|' else 'AIFS, 2025-26, factors from 2024-25 alone'}, {name} ({int(s.whole.sum()):,} windows, {int(s.bigs.sum())} big; a description), closer than {' / '.join(bars) if len(bars) == 1 else 'the best bar'}: "
                        + "; ".join(f"{k} average {mf.pct(s.gain(k, bars, 'abs')[0])}, squared {mf.pct(s.gain(k, bars, 'sq')[0])}, big caught {mf.pct(s.catches(k)[0], 0)} against {mf.pct(s.catches(bars[0])[0], 0)}" for k in who) + ".", ""]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", "Mean of empty slice|All-NaN slice")
    job, where, *rest = sys.argv[1:] if len(sys.argv) > 2 else sys.exit(__doc__)
    where = pathlib.Path(where)
    if job == "pull":
        for m in rest or FIRST:
            pull(where, m)
    elif job == "builds":
        builds(where)
    elif job == "choose":
        for w in mf.WINDOWS:
            for sq, q, bend in sorted(picking(*choosing(where, w))):
                print(w, f"{sq:.4f} weight {q:.1f}{' trimmed' if bend else ''}")
    elif job in ("score", "report"):
        if job == "score" and "--reviewed" not in rest:
            sys.exit("scored once, after the rules and this code are reviewed: add --reviewed")
        if set(PICK) != set(mf.WINDOWS):
            sys.exit("set PICK from `choose` first")
        if job == "score":
            score(where)
        (where / "ai-result.md").write_text(report(where))
    else:
        sys.exit(__doc__)
