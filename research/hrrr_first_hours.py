#!/usr/bin/env python3
"""Is HRRR too dry in its first hours at our mountains, and is a run six hours older closer? Rules: research/PLAN.md section 95. One-off.

Usage:
    hrrr_first_hours.py pull DIR            past runs, all four a day -> DIR/first/<month>.npz (skips months already there); prints counts only
    hrrr_first_hours.py score DIR --reviewed     the one reading -> DIR/first-result.md

DIR holds stations.csv and gauges.csv.gz (section 89's, in the project's files, mountain-model/). Needs numpy, pandas; pull also xarray, zarr, icechunk. No key. Nothing here touches a live forecast.
The 3 by 3 result decides; first-result-nearest.md is printed beside it.
A month's file: runs [run] as text; water [run, box, gauge, hour], inches in each of hours 1 to 24, for the nearest cell and the mean of 3 by 3; codes [gauge].
"""
import datetime as dt
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mountain_fit as mf  # noqa: E402
import mountain_short as ms  # noqa: E402

HOURS, BOXES = 24, (1, 3)
SEASONS = (2020, 2021, 2022, 2023, 2024, 2025)          # start years; HRRR version 4 from 12z Dec 2 2020
FIRST = np.datetime64("2020-12-02T12")
TILE = slice(265, 530), slice(300, 900)                 # two of the archive's 265 by 300 blocks: Utah, Wyoming, Idaho's east and Colorado down to about 38.5 N


def pull(root):
    (root / "first").mkdir(exist_ok=True)
    st = pd.read_csv(root / "stations.csv")
    ds = ms.hrrr_store()
    r, c = ms.nearest(st, ds.latitude.values, ds.longitude.values)
    keep = (r > TILE[0].start) & (r < TILE[0].stop - 1) & (c > TILE[1].start) & (c < TILE[1].stop - 1)
    r, c, codes = r[keep] - TILE[0].start, c[keep] - TILE[1].start, st.code.values[keep]
    here = pd.DatetimeIndex(ds.init_time.values)
    v = ds.precipitation_surface.isel(y=TILE[0], x=TILE[1], lead_time=slice(1, HOURS + 1))

    def one(t):
        for tries in range(4):
            try:
                x = v.sel(init_time=t).values * 3600 / ms.MM_IN           # hour, y, x: the mean rate over the hour ending there
                return np.stack([ms.boxed(x, r, c, k).T for k in BOXES]).astype("float32")
            except (OSError, RuntimeError):
                if tries == 3:
                    raise
                time.sleep(5)
    began = time.time()
    with ThreadPoolExecutor(10) as ex:
        for s in SEASONS:
            for a in pd.date_range(f"{s}-11-01", f"{s + 1}-05-01", freq="MS"):
                out = root / "first" / f"{a:%Y-%m}.npz"
                last = a + pd.offsets.MonthBegin(1) if a.month != 5 else a + pd.Timedelta(days=2)
                runs = here[(here >= max(a, pd.Timestamp(FIRST))) & (here < last)]
                if out.exists() or not len(runs):
                    continue
                w = np.stack(list(ex.map(one, runs)))
                np.savez_compressed(out.with_suffix(".part.npz"), water=w, runs=np.array(list(runs.strftime("%Y-%m-%dT%H")), dtype="U13"), codes=np.array(list(codes), dtype="U20"))
                out.with_suffix(".part.npz").rename(out)
                print(out.name, w.shape, "blank share", round(float(np.isnan(w).mean()), 4), f"{time.time() - began:.0f} s", flush=True)


# ---------- the numbers ----------
WAYS = ("newest", "6 h older", "12 h older", "18 h older")
COLORADO = ("Winter Park", "Copper", "A-Basin", "Steamboat")
SCORED = SEASONS[1:]
REDRAWS, SEED = 2000, 95
DRY = .90


def by_lead(water, runs, days):
    """[day, hour of the day, lead 1 to 24, gauge] each clock hour of the gauge's day (08z to 08z), as forecast at every lead a 6-hourly run gives it; other leads are left blank."""
    at = {t: i for i, t in enumerate(runs)}
    out = np.full((len(days), 24, HOURS, water.shape[1]), np.nan, "float32")
    for d, day in enumerate(days):
        for h in range(24):
            end = day + pd.Timedelta(hours=9 + h)                       # the hour ending then
            first = (end.hour - 1) % 6 + 1
            for lead in range(first, HOURS + 1, 6):
                i = at.get(end - pd.Timedelta(hours=lead))
                if i is not None:
                    out[d, h, lead - 1] = water[i, :, lead - 1]
    return out


def load(root, box=3):
    """{season: (days, x [day, lead, gauge]: the day's water that fell in hours forecast at that lead)}, the gauges' codes. A day short of any of the 24 hours in any of the four ways is blank."""
    got, codes = {}, None
    for s in SEASONS:
        runs, water = [], []
        for a in pd.date_range(f"{s}-11-01", f"{s + 1}-05-01", freq="MS"):
            f = root / "first" / f"{a:%Y-%m}.npz"
            if f.exists():
                z = np.load(f)
                if codes is not None and list(z["codes"]) != codes:
                    raise ValueError(f"{f.name}: other gauges than the months before")
                codes = list(z["codes"])
                runs += list(pd.to_datetime(z["runs"], format="%Y-%m-%dT%H"))
                water.append(z["water"][:, BOXES.index(box)])
        days = pd.date_range(f"{s}-11-01", f"{s + 1}-04-30")
        x = by_lead(np.concatenate(water), runs, days)
        whole = np.isfinite(x).sum((1, 2)) == 4 * 24                    # [day, gauge]
        got[s] = days, np.where(whole[:, None], np.nansum(x, 1), np.nan)
    return got, codes


def places(root, codes):
    """{group: [gauge] in it}."""
    st = pd.read_csv(root / "stations.csv").set_index("code").loc[codes]
    near = {k: mf.km(st.lat.values, st.lon.values, *p) <= mf.OURS_KM for k, p in mf.OURS.items()}
    return {"Colorado": np.any([near[k] for k in COLORADO], 0), **near, "every gauge read": np.ones(len(codes), bool)}


def blocks(days):
    return (days - days[0]).days.values // 10


def redraw(sums, rng):
    """[redraw, ...] from sums [season][block, ...]: whole blocks drawn again within each winter, then added up over the winters."""
    out = 0
    for v in sums:
        n = len(v)
        w = rng.multinomial(n, np.full(n, 1 / n), REDRAWS)
        out = out + np.tensordot(w, v, 1)
    return out


def in_blocks(v, b):
    """[block, ...] v [day, ...] added up by block; blanks count nothing."""
    out = np.zeros((b.max() + 1, *v.shape[1:]))
    np.add.at(out, b, np.nan_to_num(v))
    return out


def ends(v):
    return np.percentile(v, (2.5, 97.5), 0)


def ways(x):
    """[day, way, gauge] from [day, lead, gauge]."""
    return np.stack([x[:, k:k + 6].sum(1) for k in range(0, 24, 6)], 1)


def curve(x):
    """[hour 1 to 18] total at that hour over the total for the same clock hours six hours further out. x [..., lead], already added up."""
    return x[..., :18] / x[..., 6:24]


def dry_start(data, truth, keep, seasons=SEASONS):
    """Test 1 at the gauges in keep: {what: (value, low, high)}."""
    rng, sums = np.random.default_rng(SEED), []
    for s in seasons:
        days, x = data[s]
        use = np.isfinite(truth[s]) & np.isfinite(x[:, 0]) & keep
        v = np.concatenate([np.where(use[:, None], x, np.nan), np.where(use, truth[s], np.nan)[:, None]], 1)
        sums.append(in_blocks(np.nansum(v, 2), blocks(days)))
    def read(t):
        w = np.stack([t[..., k:k + 6].sum(-1) for k in range(0, 24, 6)], -1)
        return {"start": w[..., 0] / w[..., 1], "over gauges": w / t[..., 24:], "curve": curve(t)}
    whole, many = read(sum(v.sum(0) for v in sums)), read(redraw(sums, rng))
    return {k: (whole[k], *ends(many[k])) for k in whole}


def label_start(v, low, high):
    return "Dry start" if v <= .85 and high < .95 else "No dry start" if low > .95 else "Unclear"


def filled(x, share):
    """The newest run's day, each dry hour divided by its share. x [day, lead, gauge], share [6]."""
    return (x[:, :6] / share[None, :, None]).sum(1)


def shares(data, truth, keep, seasons):
    """[6] what each of hours 1 to 6 holds, from those winters; 1 where the hour isn't dry."""
    v, low, high = dry_start(data, truth, keep, seasons)["curve"]
    return np.where((v < DRY) & (high < 1), v, 1)[:6]


def skill(data, truth, keep, scored=SCORED, fill=None):
    """Test 2: each way times its own factor. fill: the gauges whose earlier winters give the dry hours' shares; then "newest" is the filled run. ({way: pct smaller than newest on (average, squared) miss with ranges}, winters ahead, catches)."""
    w = {s: ways(data[s][1]) for s in data}
    ok = {s: np.isfinite(truth[s]) & np.isfinite(w[s][:, 0]) for s in data}
    every = np.concatenate([np.where(ok[s], truth[s], np.nan) for s in data])
    usual = np.nanmean(np.where(np.isfinite(every).any(0), every, 0), 0)
    big_at = np.maximum(np.nanpercentile(np.where(np.isfinite(every).any(0), every, 0), 97.5, 0), .5)
    rng, sums, calls, by_winter = np.random.default_rng(SEED), [], {}, {}
    for s in scored:
        before = [p for p in data if p < s]
        if fill is not None:
            sh = shares(data, truth, fill, before)
            w = {p: np.concatenate([filled(data[p][1], sh)[:, None], w[p][:, 1:]], 1) for p in w}
        fell = sum(np.where(ok[p], truth[p], 0).sum(0) for p in before)
        said = sum(np.where(ok[p][:, None], w[p], 0).sum(0) for p in before)
        f = np.where((said > 0).all(0) & (fell > 0), fell / np.where(said > 0, said, 1), np.nan)
        use = ok[s] & np.isfinite(f).all(0) & keep & (usual > 0)
        v = np.where(use[:, None], w[s] * f, np.nan)
        miss = (v - truth[s][:, None]) / usual
        t = np.stack([np.abs(miss), miss ** 2], 1)                      # day, score, way, gauge
        n = use.sum(0)
        t = np.where(use[:, None, None], t, 0)
        calls[s] = v, use
        sums.append((t, use, blocks(data[s][0])))
        by_winter[s] = np.nanmean((t.sum(0) / np.where(n > 0, n, np.nan)), -1)
    n = sum(u.sum(0) for _, u, _ in sums)
    weight = np.where(n > 0, 1 / np.where(n > 0, n, 1), 0) / (n > 0).sum()       # every gauge alike
    per = [in_blocks((t * weight).sum(-1), b) for t, _, b in sums]                # block, score, way
    whole, many = sum(v.sum(0) for v in per), redraw(per, rng)
    gain = {k: ((1 - whole[:, i] / whole[:, 0]) * 100, *ends((1 - many[..., i] / many[..., 0]) * 100)) for i, k in enumerate(WAYS) if i}
    ahead = {k: [int((by_winter[s][:, i] < by_winter[s][:, 0]).all()) for s in scored] for i, k in enumerate(WAYS) if i}
    behind = {k: [int((by_winter[s][:, i] > by_winter[s][:, 0]).all()) for s in scored] for i, k in enumerate(WAYS) if i}
    # big days: each way names as many at a gauge as there were
    v = np.concatenate([calls[s][0] for s in scored])
    use = np.concatenate([calls[s][1] for s in scored])
    y = np.concatenate([truth[s] for s in scored])
    was = use & (y >= big_at)
    named = np.zeros_like(v, bool)
    for g in np.flatnonzero(was.any(0)):
        k = was[:, g].sum()
        for i in range(4):
            named[np.argsort(-np.where(use[:, g], v[:, i, g], -1), kind="stable")[:k], i, g] = True
    a, hit = 0, []
    for s in scored:
        m = len(data[s][0])
        z = np.concatenate([(named[a:a + m] & was[a:a + m, None]).sum(2), was[a:a + m].sum(1)[:, None]], 1).astype(float)
        hit.append(in_blocks(z, blocks(data[s][0])))
        a += m
    t, m = sum(h.sum(0) for h in hit), redraw(hit, rng)
    catches = {"n": int(t[4]), "share": t[:4] / t[4] * 100, "over newest": {k: ends((m[:, i] - m[:, 0]) / m[:, 4] * 100) for i, k in enumerate(WAYS) if i}}
    return gain, ahead, behind, catches


def label_skill(gain, ahead, behind, catches, way="6 h older"):
    v, low, high = gain[way]
    lo, hi = catches["over newest"][way]
    if (v >= 2).all() and (low > 0).all() and sum(ahead[way]) >= 3:
        return "The same (fewer big days caught)" if hi < 0 else "The older run knows more"
    if (v <= -2).all() and (high < 0).all() and sum(behind[way]) >= 3:
        return "The same (fewer big days caught)" if lo > 0 else "The newest knows more"
    return "The same"


def report(data, truth, where):
    out = ["# HRRR's first hours (research/PLAN.md section 95)", ""]
    say = lambda t: f"{t[0]:.2f} ({t[1]:.2f} to {t[2]:.2f})"  # noqa: E731
    first = {g: dry_start(data, truth, k) for g, k in where.items()}
    out += ["## Test 1: newest over 6 h older, total water", "", "| Where | Gauges | Newest over 6 h older | Reading | " + " | ".join(f"{w}, over gauges" for w in WAYS) + " |", "|" + "---|" * 8]
    for g, r in first.items():
        s = r["start"]
        out.append(f"| {g} | {where[g].sum()} | {say(s)} | {label_start(*s)} | " + " | ".join(f"{r['over gauges'][0][i]:.2f}" for i in range(4)) + " |")
    out += ["", "By winter, Colorado: " + ", ".join(f"{s}-{(s + 1) % 100}: {say(dry_start(data, truth, where['Colorado'], (s,))['start'])}" for s in SEASONS)]
    out += ["", "## Hour by hour: total over the same clock hours six hours further out", "", "| Hour | " + " | ".join(where) + " |", "|" + "---|" * (1 + len(where))]
    for h in range(18):
        out.append(f"| {h + 1} | " + " | ".join(say([v[h] for v in first[g]["curve"]]) for g in where) + " |")
    is_dry = label_start(*first["Colorado"]["start"]) == "Dry start"
    out += ["", f"## Test 2: each times its own factor, against newest{' with its dry hours filled' if is_dry else ''} (percent smaller miss; minus is further off)", ""]
    for g, k, fill in [(g, k, where["Colorado"] if is_dry else None) for g, k in where.items()] + ([("Colorado, newest as it is (printed)", where["Colorado"], None)] if is_dry else []):
        gain, ahead, behind, c = skill(data, truth, k, fill=fill)
        out.append(f"**{g}: {label_skill(gain, ahead, behind, c)}.** Big days {c['n']}, caught " + ", ".join(f"{w} {v:.0f}%" for w, v in zip(WAYS, c["share"])) + ".")
        out += [f"- {w}: average {v[0]:+.1f} ({lo[0]:+.1f} to {hi[0]:+.1f}), squared {v[1]:+.1f} ({lo[1]:+.1f} to {hi[1]:+.1f}); ahead on both in {sum(ahead[w])} of {len(SCORED)} winters, behind on both in {sum(behind[w])}; "
                f"catches {c['over newest'][w][0]:+.0f} to {c['over newest'][w][1]:+.0f} points" for w, (v, lo, hi) in gain.items()]
    if is_dry:
        out += ["", "## The filled run, Colorado", "", "| Winter | Hours 1 to 6 hold | Filled over 6 h older | Newest over 6 h older | Filled over gauges |", "|" + "---|" * 5]
        k, holds = where["Colorado"], []
        for s in SCORED:
            sh = shares(data, truth, k, [p for p in SEASONS if p < s])
            x = data[s][1]
            use = np.isfinite(truth[s]) & np.isfinite(x[:, 0]) & k
            t = lambda v: np.where(use, v, 0).sum()  # noqa: E731
            old, new, fill = t(x[:, 6:12].sum(1)), t(x[:, :6].sum(1)), t(filled(x, sh))
            holds.append(abs(fill / old - 1) <= .10)
            out.append(f"| {s}-{(s + 1) % 100} | {', '.join(f'{v:.2f}' for v in sh)} | {fill / old:.2f} | {new / old:.2f} | {fill / t(truth[s]):.2f} |")
        out += ["", "**The fill holds.**" if all(holds) else "**The fill does not hold.**"]
    return "\n".join(out) + "\n"


def score(root, box=3):
    data, codes = load(root, box)
    truth = {}
    for s in SEASONS:
        rise, _, ok = mf.truth(root, codes, data[s][0])
        truth[s] = np.where(ok[s], rise, np.nan)
    where = places(root, codes)
    text = report(data, truth, where)
    (root / f"first-result{'' if box == 3 else '-nearest'}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    what, root = sys.argv[1], pathlib.Path(sys.argv[2])
    if what == "pull":
        pull(root)
    elif what == "score" and "--reviewed" in sys.argv:
        score(root)
        score(root, 1)
    else:
        sys.exit(__doc__)
