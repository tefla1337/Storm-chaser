#!/usr/bin/env python3
"""Does HRRR bring the next day's mountain water closer than NBM, at every western gauge? Rules: research/PLAN.md section 91. One-off; it builds on section 89 and 90's code and files.

Usage:
    mountain_short.py pull DIR [hrrr|nbm]      past 12z runs at the gauges -> DIR/short<run>/<model>-<date>.npz (skips runs already there)
    mountain_short.py choose DIR               each model's box and the four weights, on the choosing winters only -> prints; set BOX and WEIGHTS by hand
    mountain_short.py score DIR --reviewed     the one scoring run -> DIR/short<run>-numbers.npz and -result.md
    mountain_short.py report DIR               the tables again from the saved numbers
Add 00z for the evening's run (section 91's second half): the run in hand the evening before, hours 8 to 32. Without it, the 12z run, hours 20 to 44.

Needs numpy, pandas, scipy; pull also xarray, zarr, icechunk (HRRR) and eccodes (NBM). No key. Nothing here touches a live forecast.
A run's file: water, inches in the five 6-hour blocks ending at hours 24, 30, 36, 42 and 48 of the 12z run, or 12, 18, 24, 30 and 36 of the 00z. [gauge, box, block].
"""
import datetime as dt
import itertools
import json
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mountain_ai as ma  # noqa: E402  (its 99% ranges too)
import mountain_fit as mf  # noqa: E402
import mountain_model as mm  # noqa: E402

RUNS = {"12z": (12, (24, 30, 36, 42, 48), 1), "00z": (0, (12, 18, 24, 30, 36), 0)}      # {run: (its hour, the hours each 6-hour block ends at, days before the gauge day)}
RUN = "12z"
SHARE = np.array([4, 6, 6, 6, 2]) / 6                          # the part of each inside the gauge's day, 08z to 08z: hours 20 to 44, or 8 to 32
BOXES = (1, 3, 9)                                              # cells a side around the gauge: 3, 9 and 27 km in HRRR, 2.5, 7.5 and 22.5 in NBM
FIRST = {"hrrr": dt.date(2020, 12, 2), "nbm": dt.date(2020, 10, 31)}       # HRRR version 4 went live at 12z Dec 2 2020
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com"
MM_IN = 25.4


# ---------- pull ----------
def nearest(st, lat, lon):
    """[gauge] row, column of the nearest cell; stops if one is over 3 km away."""
    from scipy.spatial import cKDTree

    def xyz(a, b):
        a, b = np.radians(a), np.radians(b)
        return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1).reshape(-1, 3)
    d, i = cKDTree(xyz(lat, lon)).query(xyz(st.lat.values, st.lon.values))
    if d.max() * 6371 > 3:
        raise ValueError(f"a gauge {d.max() * 6371:.1f} km from its cell")
    return np.unravel_index(i, lat.shape)


def boxed(v, r, c, size):
    """[block, gauge] the mean of size x size cells around each gauge. v [block, y, x]."""
    o = np.arange(size) - size // 2
    a, b = np.meshgrid(o, o, indexing="ij")
    return v[:, r[:, None] + a.ravel(), c[:, None] + b.ravel()].mean(2)


def hrrr_store():
    import icechunk
    import xarray as xr
    href = json.loads(mm.get("https://stac.dynamical.org/noaa-hrrr-forecast-48-hour/collection.json"))["assets"]["icechunk-https"]["href"]
    return xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)


def hrrr(day, at):
    ds, r, c = at
    v = ds.precipitation_surface.sel(init_time=np.datetime64(f"{day}T{RUNS[RUN][0]:02d}")).values * 3600 / MM_IN      # hour, y, x: mean rate over the hour ending there
    b = np.stack([v[e - 5:e + 1].sum(0) for e in RUNS[RUN][1]])
    return np.stack([boxed(b, r, c, k) for k in BOXES]).transpose(2, 0, 1)


def nbm_field(day, hour):
    """(message handle) NBM's own 6-hour water ending at `hour` of the run."""
    import eccodes
    url = f"{NBM}/blend.{day:%Y%m%d}/{RUNS[RUN][0]:02d}/core/blend.t{RUN}.core.f{hour:03d}.co.grib2"
    lines = [x.split(":") for x in ma.cut(url + ".idx", 0, 1 << 22).decode().splitlines()]
    want = [i for i, x in enumerate(lines) if x[3] == "APCP" and x[5] == f"{hour - 6}-{hour} hour acc fcst" and not "".join(x[6:]).strip()]
    if len(want) != 1:
        raise ma.Missing(f"{len(want)} records in {url}")
    a, b = int(lines[want[0]][1]), int(lines[want[0] + 1][1])
    raw = ma.cut(url, a, b - a)
    if len(raw) != b - a or raw[:4] != b"GRIB" or raw[-4:] != b"7777":
        raise OSError("a short read")
    return eccodes.codes_new_from_message(raw)


def nbm_grid(st):
    import eccodes
    h = nbm_field(dt.date(2023, 1, 15), 30)
    n = eccodes.codes_get(h, "Ny"), eccodes.codes_get(h, "Nx")
    lat, lon = (eccodes.codes_get_array(h, k).reshape(n) for k in ("latitudes", "longitudes"))
    eccodes.codes_release(h)
    r, c = nearest(st, lat, lon)
    return n, r, c


def rows_straight(v):
    """NBM's files run every second row backwards (scanning mode 80); eccodes hands the values over as they lie, but the latitudes and longitudes straight."""
    v = v.copy()
    v[1::2] = v[1::2, ::-1]
    return v


def nbm(day, at):
    import eccodes
    shape, r, c = at
    out = []
    for e in RUNS[RUN][1]:
        h = nbm_field(day, e)
        if (eccodes.codes_get(h, "Ny"), eccodes.codes_get(h, "Nx")) != shape or eccodes.codes_get(h, "lengthOfTimeRange") != 6 or eccodes.codes_get(h, "endStep") != e:
            raise ValueError(f"another grid or span: {day} f{e}")
        eccodes.codes_set(h, "missingValue", -1)
        if eccodes.codes_get(h, "scanningMode") != 80:
            raise ValueError(f"another row order: {day} f{e}")
        v = rows_straight(eccodes.codes_get_array(h, "values").reshape(shape))
        eccodes.codes_release(h)
        v = np.where(v < 0, np.nan, v)[None] / MM_IN
        out.append(np.stack([boxed(v, r, c, k)[0] for k in BOXES]))
    return np.stack(out).transpose(2, 1, 0)


def pull(root, model):
    folder = root / f"short{'' if RUN == '12z' else RUN}"
    folder.mkdir(exist_ok=True)
    st = pd.read_csv(root / "stations.csv")
    days = [d for s in mm.SEASONS for d in mm.issue_days(s) if d >= FIRST[model] and (d.month, d.day) not in [(10, k) for k in range(24, 31)] and (d.month, d.day) != (4, 30)]
    days = [d + mm.D1 * (1 - RUNS[RUN][2]) for d in days]
    todo = [d for d in days if not (folder / f"{model}-{d}.npz").exists()]
    if model == "hrrr":
        ds = hrrr_store()
        r, c = nearest(st, ds.latitude.values, ds.longitude.values)
        y, x = slice(r.min() - 5, r.max() + 6), slice(c.min() - 5, c.max() + 6)
        at = ds.isel(y=y, x=x), r - y.start, c - x.start
    else:
        at = nbm_grid(st)
    print(model, len(days), "due,", len(todo), "to read", flush=True)

    def one(d):
        for tries in range(4):
            try:
                v = (hrrr if model == "hrrr" else nbm)(d, at)
                break
            except (ma.Missing, KeyError) as e:
                return d, f"missing: {e}"
            except (OSError, RuntimeError) as e:
                if tries == 3:
                    return d, f"failed: {e}"
                time.sleep(5)
        tmp = folder / f"{model}-{d}.part.npz"
        np.savez_compressed(tmp, water=v.astype("float32"))
        tmp.rename(folder / f"{model}-{d}.npz")
        return d, float(np.isnan(v).mean())
    t, gone = time.time(), []
    with ThreadPoolExecutor(6 if model == "hrrr" else 12) as ex:
        for n, (d, blank) in enumerate(ex.map(one, todo), 1):
            if isinstance(blank, str):
                gone.append((str(d), blank[-90:]))
            elif blank:
                print(d, "blank share", round(blank, 3), flush=True)
            if n % 100 == 0:
                print(d, n, f"{time.time() - t:.0f} s", flush=True)
    print(model, "done; without a file:", len(gone), gone[:40], flush=True)


# ---------- the numbers ----------
BOX = {"12z": {"hrrr": 9, "nbm": 3}, "00z": {"hrrr": 9, "nbm": 3}}      # {run: {model: cells a side}}, from `choose`, Dec 29 2026
WEIGHTS = {"12z": (.3, .2, .2, .3), "00z": (.4, .2, .1, .3)}     # the four's weights in SOURCES' order, from `choose`, Dec 29 2026
SOURCES = ("nbm", "hrrr", "ensembles", "graphcast")
BARS = ("nbm, as it is", "nbm", "nbm, trimmed")
FOUR = (2021, 2022)                                            # choosing winters with GraphCast


def day_one(root):
    """Section 89's table cut to day 1 of each run."""
    t = mf.Table.load(root, "1-2")
    k = t.x[:, 0, t.names.index("lead")] == 1
    return cut_to(t, k)


def cut_to(t, k):
    return mf.Table(t.x[k], t.y[k], t.day[k], t.season[k], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)


def waters(root, t):
    """{source: [row, gauge]} raw water; hrrr and nbm as [box, row, gauge]. Blank where a run is missing; stops if a winter lacks over 5% of its runs."""
    out = {m: np.full((len(BOXES), *t.y.shape), np.nan, "float32") for m in ("hrrr", "nbm")}
    for r, d in enumerate(t.day):
        run = dt.date.fromordinal(int(d) - RUNS[RUN][2])
        for model, v in out.items():
            f = root / f"short{'' if RUN == '12z' else RUN}/{model}-{run}.npz"
            if f.exists():
                v[:, r] = (np.load(f)["water"] @ SHARE.astype("float32")).T
    out["graphcast"] = ma.water(root, "graphcast", t, 1, 1)[0]
    for model, v in out.items():
        got = {int(s): float(np.isfinite(v[..., t.season == s, :]).any(-1).reshape(-1, (t.season == s).sum())[0].mean()) for s in np.unique(t.season)}
        print(model, "share of days with a run, by winter:", {s: round(q, 3) for s, q in got.items()}, flush=True)
        if min((q for s, q in got.items() if s in mf.SCORE), default=1) < .95:
            sys.exit(f"too many {model} runs are missing")
    return out


def right(t, w, box, seasons, target):
    # box: {model: index in BOXES}
    """{source: [row of `target`, gauge]} each times its factor, learned from `seasons` less the target."""
    s, rows = [q for q in seasons if q != target], t.season == target
    h, n = w["hrrr"][box["hrrr"]], w["nbm"][box["nbm"]]
    both = np.isfinite(h) & np.isfinite(n)                     # HRRR's and NBM's factors from the same days
    return {"nbm": n[rows] * ma.factor_of(t, np.where(both, n, np.nan), s), "hrrr": h[rows] * ma.factor_of(t, np.where(both, h, np.nan), s),
            "ensembles": ma.ours(t, t.totals(), s, rows), "graphcast": w["graphcast"][rows] * ma.factor_of(t, w["graphcast"], [q for q in s if q in ma.AI])}


def mixes(step=10):
    return [tuple(q / step for q in c) for c in itertools.product(range(step + 1), repeat=len(SOURCES)) if sum(c) == step]


def blend(r, weights):
    return sum(q * r[k] for q, k in zip(weights, SOURCES))


def picking(t, w):
    """({model: [(squared miss, box)]}, [(squared miss, weights)]) on the choosing winters; t and w hold no others. Each model's box is the one where that model alone, corrected, misses least; the weights use those."""
    usual, boxes = np.nanmean(t.y, 0), {"hrrr": [], "nbm": []}
    for b in range(len(BOXES)):
        r = {s: right(t, w, {"hrrr": b, "nbm": b}, mf.CHOOSE, s) for s in mf.CHOOSE}
        for m, v in boxes.items():
            v.append((float(np.mean([mf.squared(t, s, r[s][m], usual) for s in mf.CHOOSE])), BOXES[b]))
    box = {m: BOXES.index(min(v)[1]) for m, v in boxes.items()}
    sums = []
    for s in FOUR:                                             # the squared miss of any mix from ten sums a gauge
        r, y = right(t, w, box, mf.CHOOSE, s), t.y[t.season == s]
        e = np.stack([(r[k] - y) / usual for k in SOURCES])
        k = t.whole[t.season == s] & np.isfinite(e).all(0)
        e = np.where(k, e, 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            sums.append(np.nanmean(np.einsum("arg,brg->abg", e, e) / k.sum(0), 2))
    m = np.mean(sums, 0)
    return {m: sorted(v) for m, v in boxes.items()}, sorted((float(np.array(q) @ m @ np.array(q)), q) for q in mixes())


def one_winter(t, w, target, box, weights):
    """{method: [row of the target winter, gauge]}, learned on earlier winters only."""
    keep = t.season <= target
    w = {k: v[..., keep, :] for k, v in w.items()}
    t = cut_to(t, keep)
    t.y = np.where((t.season == target)[:, None], np.nan, t.y)            # the target's gauges are blanked here
    t.whole &= np.isfinite(t.y)
    b, rows = {m: BOXES.index(v) for m, v in box.items()}, t.season == target
    seasons = [int(s) for s in np.unique(t.season) if s < target]
    r = right(t, w, b, seasons, target)
    raw = {"nbm": w["nbm"][b["nbm"]][rows], "hrrr": w["hrrr"][b["hrrr"]][rows], "ensembles": t.f[rows].mean(2), "graphcast": w["graphcast"][rows]}
    out = {**r, **{f"{k}, as it is": v for k, v in raw.items()}}
    out["nbm, trimmed"] = ma.bent(r["nbm"], ma.curve(t, {s: right(t, w, b, seasons, s)["nbm"] for s in seasons}))
    out["pair"], out["pair, as it is"] = (r["nbm"] + r["hrrr"]) / 2, (raw["nbm"] + raw["hrrr"]) / 2
    out["four"] = blend(r, weights)
    return out | {f"hrrr {q / 10:.1f}": (1 - q / 10) * r["nbm"] + q / 10 * r["hrrr"] for q in range(1, 10)}


def score(root):
    t = day_one(root)
    w = waters(root, t)
    parts = [one_winter(t, w, s, BOX[RUN], WEIGHTS[RUN]) for s in mf.SCORE + (mf.NOW,)]
    np.savez_compressed(root / f"short{'' if RUN == '12z' else RUN}-numbers.npz", **{k: np.concatenate([p[k] for p in parts[:-1]]).astype("float32") for k in parts[0]},
                        **{"now|" + k: v.astype("float32") for k, v in parts[-1].items()})


# ---------- the reading ----------
def spread(v):
    return f"{mf.pct(v[0])} ({mf.pct(mf.ends(v)[0])} to {mf.pct(mf.ends(v)[1])})"


def report(root):
    st, t, z = pd.read_csv(root / "stations.csv"), day_one(root), np.load(root / f"short{'' if RUN == '12z' else RUN}-numbers.npz")
    whole = np.where(np.isin(t.season, mf.CHOOSE + mf.SCORE)[:, None], t.y, np.nan)
    usual, big = np.nanmean(whole, 0), np.maximum(np.nanquantile(whole, mf.BIG_Q, 0), mf.BIG_MIN)
    near, every = mf.groups(t.lat, t.lon) == 0, np.ones(len(st), bool)

    def sc(rows, n, keep):
        return mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], usual, big, n, keep)
    rows, n = np.isin(t.season, mf.SCORE), {k: z[k] for k in z.files if "|" not in k}
    al, by = sc(rows, n, every), sc(rows, n, near)
    out = [f"Ranges are 99%. HRRR and NBM's {RUN} run, hours {'20 to 44' if RUN == '12z' else '8 to 32'}.", "", f"Cells a side: {BOX[RUN]}; the four's weights " + ", ".join(f"{k} {q:.1f}" for k, q in zip(SOURCES, WEIGHTS[RUN])) + ".", "",
           "| Where | Method | Reading | Best bar | Average miss smaller by | Squared miss smaller by | Winters ahead | Total over gauges | Big caught, method / bar (difference) | Size on big days, method / bar |", "|" + "---|" * 10]
    spots = [("All", every, al), ("Our mountains", near, by)] + [(name, (st.code == c).values, None) for c, name in mf.GAUGES.items()] + [(s, (st.state == s).values, None) for s in sorted(set(st.state))]
    for name, keep, s in spots:
        s = s or sc(rows, n, keep)
        if not s.whole.any():
            continue
        for who in ("pair", "four"):
            out.append(f"| {name} ({s.whole.shape[1]} gauges, {int(s.bigs.sum()):,} big) | {who} " + mf.line(ma.judge(s, who, None, BARS)).rsplit("|", 2)[0] + "|")
    beats = ma.beats(al, "four", "pair")
    up = ma.judge(al, "four", None, BARS)["label"] not in ("Tie", "Dud", "Closer by calling low, not a win")
    out += ["", f"The four against the pair: average miss {spread(al.gain('four', ['pair'], 'abs'))}, squared {spread(al.gain('four', ['pair'], 'sq'))}. The one to use: {'four' if up and beats else 'pair'}.",
            f"HRRR alone against NBM alone, both corrected: average miss {spread(al.gain('hrrr', ['nbm'], 'abs'))}, squared {spread(al.gain('hrrr', ['nbm'], 'sq'))}.",
            f"The pair as it is against NBM as it is: average miss {spread(al.gain('pair, as it is', ['nbm, as it is'], 'abs'))}, squared {spread(al.gain('pair, as it is', ['nbm, as it is'], 'sq'))}.", "",
            "| Method | Average miss | Squared miss | Total over gauges | Big caught | Size on big days |" + "".join(f" Average / squared {s}-{(s + 1) % 100} |" for s in mf.SCORE) + " Our mountains, average / squared / total / caught |", "|" + "---|" * (7 + len(mf.SCORE))]
    for k in n:
        out.append(f"| {k} | {al.miss(k, 'abs')[0]:.3f} | {al.miss(k, 'sq')[0]:.3f} | {al.total(k):.2f} | {mf.pct(al.catches(k)[0], 0)} | {al.size(k):.2f} |"
                   + "".join(f" {al.miss(k, 'abs', al.only(s))[0]:.3f} / {al.miss(k, 'sq', al.only(s))[0]:.3f} |" for s in mf.SCORE)
                   + f" {by.miss(k, 'abs')[0]:.3f} / {by.miss(k, 'sq')[0]:.3f} / {by.total(k):.2f} / {mf.pct(by.catches(k)[0], 0)} |")
    m, r = {k[4:]: z[k] for k in z.files if k.startswith("now|")}, t.season == mf.NOW
    for name, keep in (("all gauges", every), ("our mountains", near)):
        s = sc(r, m, keep)
        if s.whole.any():
            out += ["", f"This fall, {name} ({int(s.whole.sum()):,} days, {int(s.bigs.sum())} big; NBM version 5; a description), against the best NBM: " + "; ".join(f"{k} average {mf.pct(s.gain(k, BARS, 'abs')[0])}, squared {mf.pct(s.gain(k, BARS, 'sq')[0])}, total {s.total(k):.2f}, big caught {mf.pct(s.catches(k)[0], 0)}" for k in ("nbm, as it is", "nbm", "hrrr, as it is", "hrrr", "pair", "four")) + "."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", "Mean of empty slice|All-NaN slice")
    job, where, *rest = sys.argv[1:] if len(sys.argv) > 2 else sys.exit(__doc__)
    where = pathlib.Path(where)
    if "00z" in rest:
        RUN = "00z"
        rest.remove("00z")
    if job == "pull":
        for m in rest or FIRST:
            pull(where, m)
    elif job == "choose":
        table = day_one(where)
        keep = np.isin(table.season, mf.CHOOSE)
        got = {k: v[..., keep, :] for k, v in waters(where, table).items()}
        boxes, sets = picking(cut_to(table, keep), got)
        for m, v in boxes.items():
            print(m, "cells a side:", [(b, round(q, 4)) for q, b in v])
        print("weights", SOURCES)
        for m, q in sets[:12] + [x for x in sets if x[1] in ((1, 0, 0, 0), (.5, .5, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))]:
            print(f"{m:.4f}", q)
    elif job in ("score", "report"):
        if job == "score" and "--reviewed" not in rest:
            sys.exit("scored once, after the rules and this code are reviewed: add --reviewed")
        if BOX[RUN] is None or WEIGHTS[RUN] is None:
            sys.exit("set BOX and WEIGHTS from `choose` first")
        if job == "score":
            score(where)
        (where / f"short{'' if RUN == '12z' else RUN}-result.md").write_text(report(where))
    else:
        sys.exit(__doc__)
