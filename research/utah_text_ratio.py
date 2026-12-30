#!/usr/bin/env python3
"""Is the snow ratio in the University of Utah's Little Cottonwood text files closer to Alta's stake than ours, and does their open model carry over to Colorado? Rules: research/PLAN.md section 92.

Usage (WORK: a scratch folder; RD: a checkout of research-data):
    utah_text_ratio.py pull   WORK              Utah's two files for every 06z run, Jan 1 to Apr 30 2026 -> WORK/text.csv.gz (240 small files)
    utah_text_ratio.py weather WORK RD          NOAA's GFS 06z over Alta for the storm days -> WORK/gfs.csv (3 GB read, kept as 100 KB); HRRR's own snow for every day -> WORK/hrrr.csv
    utah_text_ratio.py counts WORK RD           storms, gaps, how far the ratios part; no snow report
    utah_text_ratio.py tries  WORK RD           what parts 1 can see, on invented snow
    utah_text_ratio.py score  WORK RD --reviewed
    utah_text_ratio.py colorado WORK [--reviewed]   part 3; WORK/hrrr_test.pickle, rf.pkl, rf_keys.npy from github.com/mdpletcher/utahrfslr (data/testing, models/rf). Without the flag: counts only
Needs numpy; weather needs pygrib, colorado pandas and scikit-learn 1.6.1 (1.10 can't open the model). Pickles are opened with only the classes these two files need.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import pathlib
import pickle
import re
import sys
import urllib.request

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "research"), str(ROOT / "pipeline")]
import alta_chart_swap as cs  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import blend_archive_fetch as baf  # noqa: E402

BASE = "https://home.chpc.utah.edu/~steenburgh/ml/{}lccforecast_{:%Y%m%d%H}.txt"
FIRST, LAST = dt.date(2026, 1, 1), dt.date(2026, 4, 30)
A, B = 5, 29                                    # hours of the 06z run that make the stake's day: 4 am to 4 am MST
WET, STORM, SAYS = .1, .3, 3.                   # inches: a wet day, the least water in a storm, the snow that puts a morning in part 2
BETTER, DRAWS, SEED = .10, 10000, 92
HIGH, MARGIN = 2400, .05                        # part 3: meters, and the smallest gain
HRRR_FIT = (175.77922006647756, -0.5658923009849022, -0.03800487156496504, -0.2584244800211978, -0.033285591001853895)     # the formula as Utah fitted it to HRRR: Models/V1c_slr_model.npy, github.com/pveals/Veals_etal_2025; same terms as app_maps.UTAH
DAY = dt.timedelta(1)
HRRR = re.compile(r"^\s*(\d+)\s+\d\d [AP]M \w{3} \w{3} \d\d \d{4}\s.*?(\d+):1/\s*\S+\s+([\d.]+)/\s*([\d.]+)\s+([\d.]+)/\s*([\d.]+)", re.M)
GFS = re.compile(r'^(\d+)\s+\d\d [AP]M \w{3} \w{3} \d\d \d{4}\s.*?(\d+):1 /\s*\S+\s+([\d.]+)"\s*/\s*([\d.]+)"\s+([\d.]+)"\s*/\s*([\d.]+)"', re.M)
SAID = {"hrrr": (HRRR, r"BASED ON (\d\d)Z (\d\d-\w{3}-\d{4})"), "gfs": (GFS, r"Based on (\d\d)Z (\d\d-\w{3}-\d{4})")}


def days(a=FIRST, b=LAST):
    return [a + i * DAY for i in range((b - a).days + 1)]


# ---------------------------------------------------------------- Utah's files
def parse(kind, text, run):
    """{hour: (ratio, that hour's water, water so far, snow so far)} for hours A to B, or None with one missing. The two files order their columns differently."""
    row, stamp = SAID[kind]
    m = re.search(stamp, text)
    if not m or dt.datetime.strptime(m[2] + m[1], "%d-%b-%Y%H") != run:
        raise ValueError(f"{kind} {run}: the file is another run's")
    out = {}
    for x in row.findall(text):
        h, ratio, a, b, c, d = int(x[0]), *map(float, x[1:])
        out[h] = (ratio, a, b, d) if kind == "hrrr" else (ratio, a, c, d)
    return {h: out[h] for h in range(A, B + 1)} if set(range(A, B + 1)) <= set(out) else None


def pull(work):
    def one(job):
        kind, run = job
        try:
            with urllib.request.urlopen(BASE.format(kind, run), timeout=60) as r:
                return kind, run, parse(kind, r.read().decode(errors="replace"), run)
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            return kind, run, None
    jobs = [(k, dt.datetime.combine(d, dt.time(6))) for d in days() for k in SAID]
    with cf.ThreadPoolExecutor(4) as pool, gzip.open(work / "text.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "day", "hour", "ratio", "water", "water_so_far", "snow_so_far"])
        for kind, run, got in pool.map(one, jobs):
            if got is None:
                print("missing", kind, run.date())
            for h, x in (got or {}).items():
                w.writerow([kind, run.date(), h, *x])


def load_text(work):
    out = collections.defaultdict(dict)
    with gzip.open(work / "text.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            out[r["file"], dt.date.fromisoformat(r["day"])][int(r["hour"])] = tuple(float(r[k]) for k in ("ratio", "water", "water_so_far", "snow_so_far"))
    return out


def weigh(ratio, water):
    """A day's ratio: its hours' ratios weighed by that run's own water, or their plain average when it was dry."""
    ratio, water = np.asarray(ratio, float), np.asarray(water, float)
    return float(ratio @ water / water.sum() if water.sum() > 0 else ratio.mean())


# ---------------------------------------------------------------- the stake and the other models
def stake(rd):
    """{day: (snow, water)}"""
    with open(rd / "backtest/obs/alta_collins_daily.csv") as f:
        return {dt.date.fromisoformat(r["date"]): (float(r["new_snow"]), float(r["new_water"])) for r in csv.DictReader(f) if r["new_snow"] and r["new_water"]}


def storms(wet):
    """Runs of days, by the calendar, for which wet(day) is true."""
    out, last = [], None
    for d in days():
        if wet(d):
            out.append([d]) if last != d - DAY else out[-1].append(d)
            last = d
    return out


def water_storms(obs):
    return [s for s in storms(lambda d: d in obs and obs[d][1] >= WET - 1e-9) if sum(obs[d][1] for d in s) >= STORM - 1e-9]


def weather(work, rd):
    need = [d for s in water_storms(stake(rd)) for d in s]
    have = set(cs.load_weather(work))
    new = not (work / "gfs.csv").exists()
    with open(work / "gfs.csv", "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(cs.COLS)
        for d in need:
            run = dt.datetime.combine(d, dt.time(6))
            if f"{run:%Y%m%d%H}" not in have:
                got = cs.read_run(run)
                if got:
                    w.writerows(got[0])
                    f.flush()
                print(d, "lost" if got is None else got[1] or "whole", flush=True)
    import pygrib
    client = baf.Client(threads=8, base="https://noaa-hrrr-bdp-pds.s3.amazonaws.com", opener=cs.opened)
    grid = baf.Grid([{"code": "CLN", **{k: am.SITES["CLN"][k] for k in ("lat", "lon")}}])

    def total(job):
        d, h = job
        path = f"hrrr.{d:%Y%m%d}/conus/hrrr.t06z.wrfsfcf{h:02d}.grib2"
        try:
            rec = [r for r in baf.parse_idx(client.get(path + ".idx").decode()) if r["var"] == "ASNOW" and r["ftime"] == f"0-{h} hour acc fcst"]
            if not rec and h == 24:
                rec = [r for r in baf.parse_idx(client.get(path + ".idx").decode()) if r["var"] == "ASNOW" and r["ftime"] == "0-1 day acc fcst"]
            return d, h, pygrib.fromstring(client.get(path, rec[0]["offset"], rec[0]["end"]))
        except (baf.NotFound, IndexError):
            return d, h, None
    with cf.ThreadPoolExecutor(6) as pool, open(work / "hrrr.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["day", "hour", "asnow_m"])
        for d, h, g in pool.map(total, [(d, h) for d in days() for h in (A, B)]):
            if g is None:
                print("no HRRR", d, h)
                continue
            assert (g["parameterCategory"], g["parameterNumber"], g["startStep"], g["endStep"]) == (1, 29, 0, h), (d, h)
            w.writerow([d, h, float(g.values[grid.locate(g)["CLN"]["ij"]])])


def load_hrrr(work):
    got = {}
    with open(work / "hrrr.csv") as f:
        for r in csv.DictReader(f):
            got[dt.date.fromisoformat(r["day"]), int(r["hour"])] = float(r["asnow_m"])
    return {d: max(got[d, B] - got[d, A], 0) / .0254 for d in days() if (d, A) in got and (d, B) in got}


def load_nbm(rd):
    """NBM's 06z snow, 1 h records of hours A to B; None with one missing."""
    got = collections.defaultdict(dict)
    with open(rd / "blend/asnow/2025-26.csv") as f:
        for r in csv.DictReader(f):
            if (r["site"], r["cycle_utc"], r["period_h"]) == ("CLN", "06", "1") and A <= int(r["lead_start_h"]) < B:
                got[r["run_date"]][int(r["lead_end_h"])] = float(r["asnow"]) / .0254
    return {d: sum(x.values()) for d in days() if len(x := got[str(d)]) == B - A}


# ---------------------------------------------------------------- parts 1 and 2
FORMS = {"ours": "Ours (Utah's formula, bent for Alta)", "gfs": "Utah's GFS file", "hrrr": "Utah's HRRR file"}


def ratios(work, need):
    """{day: {form: ratio}} for the days with all three."""
    text, wx, out = load_text(work), cs.load_weather(work), {}
    for d in need:
        g, h, ours = text.get(("gfs", d)), text.get(("hrrr", d)), cs.by_hour(wx.get(f"{d:%Y%m%d}06"), A, B)
        if not (g and h and ours):
            continue
        hours = range(A + 1, B + 1)
        out[d] = {"ours": weigh(ours[0], [g[i][1] for i in hours]), "gfs": weigh([g[i][0] for i in hours], [g[i][1] for i in hours]),
                  "hrrr": weigh([h[i][0] for i in hours], [h[i][1] for i in hours]), "t400": weigh(ours[1], [g[i][1] for i in hours])}
    return out


def redraw(old, new, seed=SEED):
    """(share of the old average miss taken away, its 5th and 95th percentiles with storms redrawn, storms closer)"""
    old, new = np.asarray(old), np.asarray(new)
    i = np.random.default_rng(seed).integers(0, len(old), (DRAWS, len(old)))
    g = 1 - new[i].mean(1) / np.maximum(old[i].mean(1), 1e-9)
    return 1 - new.mean() / old.mean(), *np.percentile(g, [5, 95]), int((new < old).sum())


def reading(g, lo, hi):
    return "CLOSER" if g >= BETTER and lo > 0 else "FURTHER" if g <= -BETTER and hi < 0 else "CAN'T TELL"


def by_storm(obs, r):
    """[[water, stake snow, snow by each form], ...] a storm, on its days with every ratio."""
    out = []
    for s in water_storms(obs):
        d = [x for x in s if x in r]
        if d:
            out.append((s[0], len(d), sum(obs[x][1] for x in d), sum(obs[x][0] for x in d), {k: sum(obs[x][1] * r[x][k] for x in d) for k in FORMS}))
    return out


def forecasts(work, rd):
    """{day: {member: inches}} where all are in: N NBM, H HRRR's own, U and G Utah's HRRR and GFS files."""
    text, n, h = load_text(work), load_nbm(rd), load_hrrr(work)
    snow = lambda k, d: x[B][3] - x[A][3] if (x := text.get((k, d))) else None  # noqa: E731
    out = {d: {"N": n.get(d), "H": h.get(d), "U": snow("hrrr", d), "G": snow("gfs", d)} for d in days()}
    return {d: m for d, m in out.items() if None not in m.values()}


PAIRS = (("Utah's HRRR file for HRRR's own snow", "H", "U"), ("the same, averaged with NBM", "NH", "NU"), ("Utah's GFS file for NBM", "N", "G"))


def value(m, k):
    return sum(m[x] for x in k) / len(k)


def counts(work, rd):
    obs = stake(rd)
    need = water_storms(obs)
    r, f = ratios(work, [d for s in need for d in s]), forecasts(work, rd)
    print(len(need), "storms,", sum(map(len, need)), "days;", len(r), "days with every ratio")
    for d, x in r.items():
        print(d, f"{obs[d][1]:.2f} in water", " ".join(f"{k} {v:.1f}" for k, v in x.items()))
    x = by_storm(obs, {d: v for d, v in r.items()})
    for k in ("gfs", "hrrr"):
        print(k, "against ours, snow from the same water: all", f"{sum(s[4][k] for s in x) / sum(s[4]['ours'] for s in x):.2f}; storms' middle gap {np.median([abs(s[4][k] / s[4]['ours'] - 1) for s in x]):.0%}")
    m = [d for d in f if any(v >= SAYS for v in f[d].values())]
    print("part 2:", len(f), "days with all four;", len(m), "with 3\"+ from one,", len(storms(lambda d: d in m)), "storms; totals", {k: round(sum(f[d][k] for d in m), 1) for k in "NHUG"})


def tries(work, rd, n=400):
    """How often a true winner is named: the stake's snow is invented as one form's, off by 25% a storm and 15% a day."""
    obs = stake(rd)
    r = ratios(work, [d for s in water_storms(obs) for d in s])
    rng = np.random.default_rng(1)
    for truth in ("ours", "gfs", "hrrr"):
        named = collections.Counter()
        for i in range(n):
            fake = {}
            for s in water_storms(obs):
                level = np.exp(rng.normal(0, .25))
                fake |= {d: (obs[d][1] * r[d][truth] * level * np.exp(rng.normal(0, .15)) if d in r else 0, obs[d][1]) for d in s}
            x = by_storm(fake, r)
            for k in ("gfs", "hrrr"):
                miss = {j: [abs(s[4][j] - s[3]) for s in x] for j in ("ours", k)}
                named[k, reading(*redraw(miss["ours"], miss[k], i)[:3])] += 1
        print("truth", truth, {f"{k} {w}": f"{c / n:.0%}" for (k, w), c in sorted(named.items())})


def score(work, rd):
    obs = stake(rd)
    r = ratios(work, [d for s in water_storms(obs) for d in s])
    x = by_storm(obs, r)
    print(f"PART 1, the ratio on the stake's own water: {len(x)} storms, {sum(s[1] for s in x)} days")
    for s in x:
        print(f"  {s[0]} {s[1]} d, {s[2]:.2f} in water, stake {s[3]:.1f}", " ".join(f"{k} {v:.1f}" for k, v in s[4].items()))
    miss = {k: [abs(s[4][k] - s[3]) for s in x] for k in FORMS}
    for k, name in FORMS.items():
        print(f"  {name}: average miss {np.mean(miss[k]):.2f} in; all snow over the stake's {sum(s[4][k] for s in x) / sum(s[3] for s in x):.2f}")
    flat = sum(s[3] for s in x) / sum(s[2] for s in x)
    print(f"  one ratio for all, fitted on these storms ({flat:.1f}), no reading: {np.mean([abs(flat * s[2] - s[3]) for s in x]):.2f} in")
    for k in ("gfs", "hrrr"):
        g = redraw(miss["ours"], miss[k])
        print(f"  {FORMS[k]} against ours: miss {g[0]:+.0%} smaller, 90% range {g[1]:+.0%} to {g[2]:+.0%}, closer in {g[3]} of {len(x)}: {reading(*g[:3])}")
    orders = {tuple(sorted(FORMS, key=lambda k: np.mean(np.delete(miss[k], i)))) for i in range(len(x))}
    print("  added after the read: with any one storm left out, closest first:", orders, "; share of each whole miss from its largest storm:", {k: f"{max(miss[k]) / max(sum(miss[k]), 1e-9):.0%}" for k in FORMS})
    for name, pick in (("warmer than -9 C", lambda d: r[d]["t400"] > -9), ("-9 C and colder", lambda d: r[d]["t400"] <= -9)):
        d = [y for y in r if pick(y)]
        w = sum(obs[y][1] for y in d)
        print(f"  {name}, 400 m above the stake: {len(d)} days; stake {sum(obs[y][0] for y in d) / w:.1f} to 1;", " ".join(f"{k} {sum(obs[y][1] * r[y][k] for y in d) / w:.1f}" for k in FORMS))
    f = {d: m for d, m in forecasts(work, rd).items() if d in obs}
    inn = [s for s in storms(lambda d: d in f and any(v >= SAYS for v in f[d].values()))]
    print(f"PART 2, the forecast: {len(inn)} storms, {sum(map(len, inn))} mornings; stake {sum(obs[d][0] for s in inn for d in s):.0f} in,", {k: round(sum(f[d][k] for s in inn for d in s)) for k in "NHUG"})
    text = load_text(work) if work else {}
    if text:
        print("  added after the read, water: stake", round(sum(obs[d][1] for s in inn for d in s), 1), {k: round(sum(text[k, d][B][2] - text[k, d][A][2] for s in inn for d in s), 1) for k in SAID})
    for name, old, new in PAIRS:
        a, b = ([np.mean([abs(value(f[d], k) - obs[d][0]) for d in s]) for s in inn] for k in (old, new))
        g = redraw(a, b)
        print(f"  {name}: {np.mean(a):.2f} to {np.mean(b):.2f} in a morning, {g[0]:+.0%}, 90% range {g[1]:+.0%} to {g[2]:+.0%}, closer in {g[3]} of {len(inn)}: {reading(*g[:3])}")


# ---------------------------------------------------------------- part 3
ALLOWED = {("builtins", "slice"), ("numpy", "dtype"), ("numpy", "ndarray"), ("numpy._core.multiarray", "_reconstruct"), ("numpy._core.numeric", "_frombuffer"),
           ("pandas._libs.internals", "_unpickle_block"), ("pandas.core.frame", "DataFrame"), ("pandas.core.indexes.base", "Index"), ("pandas.core.indexes.base", "_new_Index"),
           ("pandas.core.indexes.range", "RangeIndex"), ("pandas.core.internals.managers", "BlockManager"), ("sklearn.ensemble._forest", "RandomForestRegressor"),
           ("sklearn.tree._classes", "DecisionTreeRegressor"), ("sklearn.tree._tree", "Tree")}


class Safe(pickle.Unpickler):
    """Opens a downloaded pickle with only the classes the two files need, so it can't run code of its own."""

    def find_class(self, module, name):
        if (module, name) in ALLOWED:
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"refused {module}.{name}")


def opened(path):
    with open(path, "rb") as f:
        return Safe(f).load()


def aloft(x, name, up):
    """A profile value `up` meters above the ground, on the line between the set's 300 m steps."""
    k = np.arange(300, 2401, 300)
    v = np.column_stack([x[f"{name}{int(h) // 100:02d}K"] for h in k])
    i = min(np.searchsorted(k, up, "right") - 1, len(k) - 2)
    return v[:, i] + (v[:, i + 1] - v[:, i]) * (up - k[i]) / 300


def rank_match(a, b):
    r = lambda v: np.argsort(np.argsort(v)).astype(float)  # noqa: E731
    return float(np.corrcoef(r(a), r(b))[0, 1])


def colorado(work, reviewed):
    data = opened(work / "hrrr_test.pickle")
    place = {"Colorado's mountains": data.lon.between(-109.1, -104.9) & data.lat.between(36.9, 41.1) & (data.elev >= HIGH), "Jackson's valley": data.lon.between(-111.5, -109.8) & data.lat.between(43, 44.6)}
    for name, inside in place.items():
        x = data[inside]
        site = x.groupby(["lat", "lon"]).ngroup().to_numpy()
        print(f"{name}: {len(x)} measured mornings at {site.max() + 1} observers, {x.elev.min():.0f} to {x.elev.max():.0f} m")
        if not reviewed:
            continue
        keys, model = [str(k) for k in np.load(work / "rf_keys.npy", allow_pickle=False)], opened(work / "rf.pkl")
        got, u = x.slr.to_numpy(), am.UTAH
        t = aloft(x, "T", 400)
        formula = np.clip(u[0] + u[1] * t + u[2] * aloft(x, "T", 2400) + u[3] * aloft(x, "SPD", 400) + u[4] * aloft(x, "SPD", 2400), 2, 35)
        say = {"their open model": model.predict(x[keys]), "their formula, as the app uses it": formula, "the formula with Alta's bend": np.clip(formula * ar.bend("CLN", t - 273.15), 2, 35)}
        one = "one ratio, the other observers' middle one" if site.max() else "one ratio, this observer's own middle one"
        say[one] = np.array([np.median(got[site != s] if site.max() else got) for s in site])
        n = site.max() + 1
        if n > 1:       # added after the read, no reading: each one's level set by the other observers, which leaves only its shape
            for k in list(say)[:2]:
                say[k + ", level set by the others"] = np.array([v * np.median(got[site != s]) / np.median(say[k][site != s]) for v, s in zip(say[k], site)])
            say["Utah's formula as fitted to HRRR"] = np.clip(HRRR_FIT[0] + HRRR_FIT[1] * t + HRRR_FIT[2] * aloft(x, "T", 2400) + HRRR_FIT[3] * aloft(x, "SPD", 400) + HRRR_FIT[4] * aloft(x, "SPD", 2400), 2, 35)
        per = lambda v: np.array([np.abs(v - got)[site == s].mean() for s in range(n)])  # noqa: E731
        size = np.bincount(site)
        pick = np.random.default_rng(SEED).integers(0, n, (DRAWS, n))
        whole = lambda e, i: (e[i] * size[i]).sum(-1) / size[i].sum(-1)  # noqa: E731
        everyone = np.arange(n)
        for k, v in say.items():
            e = per(v)
            line = f"  {k}: average miss {whole(e, everyone):.2f}; average {v.mean():.1f} against {got.mean():.1f} measured; " + (f"rank match {rank_match(v, got):.2f}" if k != one else "")
            for other in (one, "their formula, as the app uses it"):
                if k != other and n > 1:
                    o = per(say[other])
                    g = 1 - whole(e, pick) / whole(o, pick)
                    line += f"; {1 - whole(e, everyone) / whole(o, everyone):+.0%} [{np.percentile(g, 2.5):+.0%}, {np.percentile(g, 97.5):+.0%}] on {'one ratio' if other == one else 'the formula'}"
            print(line)
        print("  under 11 to 1 (the app's \"heavy\"): " + f"{(got < 11).mean():.0%} of mornings; ranks the heavy one lower, of a heavy and a lighter morning: " + ", ".join(f"{k} {auc(v, got < 11):.0%}" for k, v in {**say, "temperature alone, 400 m up": -t}.items() if k != one))


def auc(v, heavy):
    """Of a heavy and a lighter morning, how often the lower ratio is the heavy one."""
    a, b = v[heavy], v[~heavy]
    return float(((a[:, None] < b).sum() + .5 * (a[:, None] == b).sum()) / (len(a) * len(b))) if len(a) and len(b) else float("nan")


if __name__ == "__main__":
    what, work, reviewed = sys.argv[1], pathlib.Path(sys.argv[2]), "--reviewed" in sys.argv
    work.mkdir(parents=True, exist_ok=True)
    if what == "colorado":
        colorado(work, reviewed)
    elif what == "pull":
        pull(work)
    elif what == "score" and not reviewed:
        sys.exit("score reads snow reports: only with --reviewed, once the rules are")
    else:
        {"weather": weather, "counts": counts, "tries": tries, "score": score}[what](work, pathlib.Path(sys.argv[3]))
