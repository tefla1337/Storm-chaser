#!/usr/bin/env python3
"""Can the Total snow map itself be corrected across the West, so that its colors and its resort numbers agree? Rules, marks and limits: research/PLAN.md section 39.

Usage (DATA: a folder outside git; REPORTS: the two private resort files, read where they are and never copied):
    west_correction.py checks DATA                              clocks, gauges and snow ratios; no report and no test winter's gauge is read
    west_correction.py tries  DATA                              how often the resorts' marks pass on invented reports
    west_correction.py score  DATA RUNS REPORTS... --reviewed   the reading -> DATA/results.md; refuses without the flag. RUNS: research-data single-run-snow/

Needs numpy. Not used by any scheduled run. No daily report leaves this script, only totals over a winter.

Definitions (section 39):
  Day d      the 24 h to 12Z (5 am MST) of d. The model's: the 12z run of the day before, hours 0 to 12, and the 00z run of d, hours 0 to 12.
  W          PRISM's water over the model's, November to April of BUILD's winters added up: a map, one number a PIXEL.
  k          reported inches over W x the model's inches at Utah's ratio, BUILD's winters: one number for the whole map, the resorts' geometric mean.
  A          each resort's own k over the shared one, fading out over FADE km: 1 away from the resorts.
  Corrected  the model's inches x W x k (x A). On the map also x H, the change of the snow ratio from the model's ground up to the real one.
"""
import argparse
import csv
import datetime as dt
import functools
import gzip
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import single_run_snow as srs  # noqa: E402

BUILD, TEST, NOW = (2021, 2022, 2023), (2024, 2025), 2026      # a winter by the year it starts
DAY = dt.timedelta(days=1)
PIXEL = 0.025                       # degrees; the correction's own grid, about 1.7 miles
BOX = {"w": -125.0, "e": -102.5, "s": 31.5, "n": 49.5}
LEAST_W, MOST_W = 0.4, 4.0
FADE = 15.0                         # km
NEIGHBORS = 25.0                    # km: a resort is judged with itself and any resort this close left out of k
WINDOW = 5                          # days
LEAST_MORNINGS = 60                 # reported, a resort a winter
HOLD = 1.33
HEIGHT = 0.20                       # how much Utah's ratio grows with height, the log of it a km (checks); for the map's colors only
DRAWS, SEED = 10_000, 20261226
NEAR_ONE, GOOD_AVERAGE, FAIR_AVERAGE, LEVEL = 1.15, 1.25, 1.33, 1.25
STATES = {"Utah": "UT", "Colorado": "CO", "Wyoming": "WY", "Idaho and Montana": "ID MT SD", "Washington and Oregon": "WA OR", "California and Nevada": "CA NV", "Arizona and New Mexico": "AZ NM"}
OURS = ("Utah", "Colorado", "Wyoming")
# The stake each report is read at: lat, lon, feet, state
RESORTS = {"Alta": (40.577, -111.638, 9662, "Utah"), "Snowbird": (40.567, -111.655, 9840, "Utah"), "Jackson Hole": (43.595, -110.87, 9580, "Wyoming"), "Grand Targhee": (43.787, -110.934, 8800, "Wyoming"),
           "Steamboat": (40.4595, -106.7745, 9080, "Colorado"), "Winter Park": (39.87293, -105.786, 10350, "Colorado"), "Arapahoe Basin": (39.6287, -105.87581, 11500, "Colorado"),
           "Copper Mountain": (39.47859, -106.16511, 11250, "Colorado"), "Aspen Snowmass": (39.19, -106.95, 10610, "Colorado"), "Aspen Highlands": (39.17, -106.86, 11600, "Colorado")}
CHART = {"Alta": "CLN", "Jackson Hole": "JHRV"}      # the two with a line on the 15-day chart (app_radar.raised)
ONE = {"CLN": 2.15, "JHRV": 1.24}  # app_radar.ONE when this was read (Dec 26 2026); Jackson's has been raised since


# ---------- grids ----------
def winter(season):
    """The days of a winter: November 1 to April 30."""
    a = dt.date(season, 11, 1)
    return [a + DAY * k for k in range((dt.date(season + 1, 4, 30) - a).days + 1)]


def cells(a, lat, lon, la, lo):
    """a[..., y, x] at points, by the four cells around; lat and lon are the grid's evenly spaced rows and columns."""
    x, y = (np.asarray(lo) - lon[0]) / (lon[1] - lon[0]), (np.asarray(la) - lat[0]) / (lat[1] - lat[0])
    return am.between(a, x, y)


def model(data, season, what="SF"):
    """(lat, lon, [day, y, x]) of a winter's water, inches, on the map's own 0.1 degree cells: what a day's two half days hold."""
    g = np.load(data / "grid.npz")
    lat, lon = g["lat"][567:840], (g["lon"][3336:3671] + 180) % 360 - 180
    v = np.load(data / f"{what}{season}.npy", mmap_mode="r")         # from October 31; [day, (00z run, 12z run), y, x], mm
    n = v.shape[0] - 1
    d = (np.asarray(v[:n, 1], "f4") + np.asarray(v[1:, 0], "f4")) / 25.4
    la, lo = np.arange(BOX["n"], BOX["s"] - 1e-6, -am.FINE["step"]), np.arange(BOX["w"], BOX["e"] + 1e-6, am.FINE["step"])
    yy, xx = np.meshgrid(la, lo, indexing="ij")
    return la, lo, cells(d, lat, lon, yy, xx).astype("f4")


def prism(data, season):
    """(lat, lon, inches) of November to April, 1/120 degree."""
    total = 0
    for m in (11, 12, 1, 2, 3, 4):
        z = np.load(data / f"prism_{season if m > 4 else season + 1}{m:02d}.npz")
        total = total + z["v"].astype("f4") / 25.4
    st = float(z["step"])
    return float(z["n"]) - st * (np.arange(total.shape[0]) + .5), float(z["w"]) + st * (np.arange(total.shape[1]) + .5), total


def pixels(lat, lon, v):
    """The 1/120 degree grid averaged onto PIXEL cells, 3 by 3, centers on BOX's own grid: (lat, lon, values); a cell with a hole in it is empty."""
    la, lo = np.arange(BOX["n"], BOX["s"] - 1e-6, -PIXEL), np.arange(BOX["w"], BOX["e"] + 1e-6, PIXEL)
    st = lon[1] - lon[0]
    y, x = np.rint((lat[0] - la) / st).astype(int), np.rint((lo - lon[0]) / st).astype(int)
    out = sum(np.pad(v, 1, constant_values=np.nan)[np.ix_(np.clip(y + 1 + j, 0, v.shape[0] + 1), np.clip(x + 1 + i, 0, v.shape[1] + 1))] for j in (-1, 0, 1) for i in (-1, 0, 1)) / 9
    return la, lo, out


def field(data, seasons):
    """(lat, lon, W)."""
    p = m = 0
    for s in seasons:
        lat, lon, v = prism(data, s)
        p = p + v
        a, b, t = model(data, s, "TP")
        m = m + t.sum(0)
    la, lo, p = pixels(lat, lon, p)
    yy, xx = np.meshgrid(la, lo, indexing="ij")
    return la, lo, np.clip(p / cells(m, a, b, yy, xx), LEAST_W, MOST_W)


def km(la, lo, la2, lo2):
    return np.hypot((np.asarray(lo) - lo2) * np.cos(np.radians(la2)), np.asarray(la) - la2) * 111.2


def anchors(la, lo, own):
    """A at points: {resort: factor} met exactly at each resort, averaged by nearness between them, gone past FADE."""
    d = np.stack([km(la, lo, *RESORTS[r][:2]) for r in own])
    near = 1 / np.maximum(d, .01) ** 2
    lean = (near * np.log(list(own.values())).reshape(-1, *[1] * (d.ndim - 1))).sum(0) / near.sum(0)
    return np.exp(lean * np.exp(-(d.min(0) / FADE) ** 2))


# ---------- gauges ----------
def gauges(data):
    """(stations, [station, day] readings since October 1, first day)"""
    z = np.load(data / "sntl.npz")
    return json.loads((data / "sntl.json").read_text()), z["prec"], dt.date.fromisoformat(str(z["start"]))


def fell(prec, start, days):
    """[station, day]: the water of each day; a reading dated d is taken at d's first midnight, seven hours before the model's day d ends, so day d is the change up to it (checks). A station with 5% or more of its readings missing is empty.
    The readings may not fall: a dip is a sensor's wobble, so each is held at the highest before it."""
    at = [(d - start).days for d in [days[0] - DAY, *days]]
    v = prec[:, at].astype("f8")
    bad = np.isnan(v).mean(1) >= .05
    for row in v:
        gone = np.isnan(row)
        if gone.any() and not gone.all():
            row[gone] = np.interp(np.flatnonzero(gone), np.flatnonzero(~gone), row[~gone])
    v = np.maximum.accumulate(v, 1)
    v[bad] = np.nan
    return np.diff(v, axis=1)


def unseen(data, stations):
    """Which gauges PRISM did not use in any of BUILD's winters: none of its stations within 2.5 km, and none of that name."""
    used, names = [], set()
    plain = lambda s: "".join(c for c in s.upper() if c.isalnum())  # noqa: E731
    for s in BUILD:
        with open(data / f"stn_{s}11.csv", errors="ignore") as f:
            for r in csv.reader(f):
                try:
                    used.append((float(r[3]), float(r[2])))
                except (IndexError, ValueError):
                    continue
                if r[5] == "SNOTEL":
                    names.add(plain(r[1])[:8])
    used = np.array(used)
    return np.array([km(used[:, 0], used[:, 1], s["latitude"], s["longitude"]).min() > 2.5 and plain(s["name"])[:8] not in names for s in stations])


def from_neighbors(la, lo, above, factor, folds=10, reach=75.0):
    """[station]: a gauge's factor (its water over the model's) guessed from the others with a tenth of the gauges hidden at a time: the nearby ones' average, each moved to its height above the
    model's ground by one slope for the whole West. No PRISM in it: it asks if the shortfall can be known where nothing measures it."""
    ok, out = np.isfinite(factor) & (factor > 0), np.full(len(factor), np.nan)
    fold = np.random.default_rng(SEED).integers(0, folds, len(factor))
    for k in range(folds):
        use, y = np.flatnonzero(ok & (fold != k)), np.log(np.where(ok, factor, 1))
        slope = np.polyfit(above[use], y[use], 1)[0]
        for i in np.flatnonzero(fold == k):
            w = np.exp(-km(la[use], lo[use], la[i], lo[i]) / reach)
            out[i] = np.exp((w * (y[use] - slope * above[use])).sum() / w.sum() + slope * above[i])
    return out


# ---------- resorts ----------
def read_ratio(data, season):
    """{resort: {time: (Utah at the stake, Kuchera there, both 1,640 ft lower)}}, from the first hours of each run: ECMWF's for the test winters and this one, GFS's for the building winters (ECMWF's upper air isn't held that far back)."""
    out = {}
    with gzip.open(data / f"{'gfs' if season in BUILD else 'ec'}_ratio.csv.gz", "rt") as f:
        for r in csv.reader(f):
            out.setdefault(r[0], {})[r[1]] = [float(x) for x in r[2:]]
    return out


def day_ratio(ratio, resort, days, kind):
    """[(first half, second half) of each day]: the average of the three ratios 6 h apart that a half day runs over."""
    def at(t):
        return ratio[resort].get(f"{t:%Y-%m-%dT%H:%M}", [np.nan] * 4)[kind]
    out = []
    for d in days:
        t = dt.datetime.combine(d, dt.time(12)) - DAY
        v = [at(t + dt.timedelta(hours=6 * k)) for k in range(5)]
        out.append((np.mean(v[:3]), np.mean(v[2:])))
    return np.array(out)


def shown(data, season, level=True):
    """{resort: {"utah", "kuchera", "water": [day]}}: the model's own snow at each stake, inches, as the map's table has it.
    level: GFS's ratios brought to ECMWF's by what the two gave on TEST's winters, a resort and a formula at a time, weighted by water."""
    ratio = read_ratio(data, season)
    g = np.load(data / "grid.npz")
    lat, lon = g["lat"][567:840], (g["lon"][3336:3671] + 180) % 360 - 180
    v = np.load(data / f"SF{season}.npy", mmap_mode="r")
    days, out = winter(season)[:v.shape[0] - 1], {}
    for r, (la, lo, _, _) in RESORTS.items():
        # native to 0.1 degree to the point, as the map does it
        x, y = (lo - am.FINE["w"]) / am.FINE["step"], (am.FINE["n"] - la) / am.FINE["step"]
        i, j = int(x), int(y)
        four = np.stack([cells(v, lat, lon, am.FINE["n"] - (j + b) * am.FINE["step"], am.FINE["w"] + (i + a) * am.FINE["step"]) for b in (0, 1) for a in (0, 1)], -1).astype("f8")
        p, q = x - i, y - j
        w = four @ [(1 - p) * (1 - q), p * (1 - q), (1 - p) * q, p * q] / 25.4        # [day, run]
        half = np.stack([w[:-1, 1], w[1:, 0]], 1)
        by = {k: day_ratio(ratio, r, days, n) for n, k in enumerate(("utah", "kuchera"))}
        out[r] = {"water": half.sum(1), "half": half} | {k: (half * v).sum(1) for k, v in by.items()}
        if r in CHART:      # the 15-day chart's line for the same water: in a run's first 84 hours, and after them
            c = CHART[r]
            near = ar.NEAR.get(c, (0, ar.TRIM[c]))[1]
            out[r] |= {"chart": (half * by["utah"] * ar.bend(c, ar.FIT[0] + ar.FIT[1] * by["utah"])).sum(1) * near * ONE[c], "chart, later": out[r]["utah"] * ar.TRIM[c] * ONE[c]}
    if season in BUILD and level:
        for r, by in levels(data).items():
            for k, x in by.items():
                out[r][k] = out[r][k] * x
    return out


@functools.lru_cache(1)
def levels(data):
    """{resort: {"utah", "kuchera": ECMWF's inches over GFS's}} on TEST's winters, the same water under both. No report and no gauge is read."""
    a, b = {r: np.zeros(2) for r in RESORTS}, {r: np.zeros(2) for r in RESORTS}
    for s in TEST:
        own, gfs = shown(data, s), read_ratio(data, BUILD[0])
        for r in RESORTS:
            for n, k in enumerate(("utah", "kuchera")):
                x, y = own[r][k], (own[r]["half"] * day_ratio(gfs, r, winter(s), n)).sum(1)
                ok = np.isfinite(x) & np.isfinite(y)
                a[r][n], b[r][n] = a[r][n] + x[ok].sum(), b[r][n] + y[ok].sum()
    return {r: dict(zip(("utah", "kuchera"), (a[r] / b[r]).tolist())) for r in RESORTS}


def read_reports(paths):
    """{(resort, date): inches}, only mornings whose `estimated` is "no" (replay.py's rule)."""
    out = {}
    for p in paths:
        with open(p, newline="") as f:
            for r in csv.DictReader(f):
                if r["resort"] in RESORTS and r["snow_in"] not in ("", None) and str(r.get("estimated", "")).strip().lower() == "no":
                    out[r["resort"], dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    return out


def pairs(reports, snow, season):
    """{resort: {"said", "utah", "kuchera", "water": [day]}}, both sides empty on a morning with no report."""
    days, out = winter(season), {}
    for r in RESORTS:
        said = np.array([reports.get((r, d), np.nan) for d in days])
        ok = np.isfinite(said) & np.isfinite(snow[r]["utah"])
        out[r] = {"said": np.where(ok, said, 0)} | {k: np.where(ok, snow[r][k], 0) for k in ("utah", "kuchera", "water", "chart", "chart, later") if k in snow[r]} | {"mornings": int(ok.sum())}
        if out[r]["mornings"] < LEAST_MORNINGS:
            raise ValueError(f"{r}, {season}: {out[r]['mornings']} mornings with a report")
    return out


def windows(v):
    """Sums of WINDOW days end to end; the last short one stays."""
    return np.add.reduceat(v, np.arange(0, len(v), WINDOW))


def own_k(built, w):
    """{resort: reported over W x the model's Utah inches, BUILD's winters added up}"""
    return {r: sum(b[r]["said"].sum() for b in built) / (w[r] * sum(b[r]["utah"].sum() for b in built)) for r in RESORTS}


def middle(ks):
    return float(np.exp(np.mean(np.log(list(ks)))))


def miss(tested, factor, kind):
    """{resort: [window] squared miss over the resort's own sum of squared reports}, so every resort counts the same."""
    out = {}
    for r in RESORTS:
        said, got = (np.concatenate([windows(t[r][k]) for t in tested]) for k in ("said", kind))
        out[r] = (said - factor.get(r, 1) * got) ** 2 / (said ** 2).sum()
    return out


def against(a, b):
    """(a's miss over b's, all resorts, and its 95% range), whole windows redrawn together for all resorts."""
    a, b = (np.sum([x[r] for r in RESORTS], 0) for x in (a, b))
    pick = np.random.default_rng(SEED).integers(0, len(a), (DRAWS, len(a)))
    return a.sum() / b.sum(), *np.percentile(a[pick].sum(1) / b[pick].sum(1), [2.5, 97.5])


def average(tested, factor, kind="utah"):
    """{resort: reported over shown, the test winters added up}"""
    return {r: sum(t[r]["said"].sum() for t in tested) / (factor.get(r, 1) * sum(t[r][kind].sum() for t in tested)) for r in RESORTS}


# ---------- the marks ----------
def typical(x):
    """The middle gauge's distance from 1, as a factor: 1.20 is a fifth off either way."""
    return float(np.exp(np.nanmedian(np.abs(np.log(x)))))


def gauge_marks(state, got, raw, corrected, kuchera, hidden, guessed):
    """Rows for the table, and which marks were met (none for the few PRISM never used). A mark that can't be worked out isn't met. got and the rest: [station] winter water, test winters added up; kuchera: the model's as Kuchera's inches come out at Utah's ratio."""
    rows, met = [], {}
    ok = np.isfinite(got) & (got > 5) & (raw > 0) & np.isfinite(corrected)
    for name, codes in STATES.items():
        i = ok & np.isin(state, codes.split())
        r = {"n": int(i.sum()), "raw": typical(got[i] / raw[i]), "kuchera": typical(got[i] / kuchera[i]), "corrected": typical(got[i] / corrected[i]),
             "raw_mid": float(np.median(got[i] / raw[i])), "mid": float(np.median(got[i] / corrected[i]))}
        rows.append((name, r))
        met[f"gauges, {name}"] = r["corrected"] < min(r["raw"], r["kuchera"]) and (name not in OURS or 1 / NEAR_ONE <= r["mid"] <= NEAR_ONE)
    i = ok & hidden
    r = {"n": int(i.sum()), "raw": typical(got[i] / raw[i]), "kuchera": typical(got[i] / kuchera[i]), "corrected": typical(got[i] / corrected[i]),
         "raw_mid": float(np.median(got[i] / raw[i])), "mid": float(np.median(got[i] / corrected[i]))}
    rows.append(("never used by PRISM", r))
    for name in OURS:
        i = ok & np.isfinite(guessed) & np.isin(state, STATES[name].split())
        r = {"n": int(i.sum()), "raw": typical(got[i] / raw[i]), "kuchera": typical(got[i] / kuchera[i]), "corrected": typical(got[i] / guessed[i]), "raw_mid": float(np.median(got[i] / raw[i])), "mid": float(np.median(got[i] / guessed[i]))}
        rows.append((f"{name}, guessed from the others", r))
        met[f"gauges hidden, {name}"] = r["corrected"] < min(r["raw"], r["kuchera"])
    return rows, met


def resort_marks(tested, away, own):
    """away: {resort: W x k with it and its neighbors left out}; own: with its own k. Both against the plain model at each ratio."""
    plain = {k: miss(tested, {}, k) for k in ("utah", "kuchera")}
    out, met = {}, {}
    for name, f in (("away", away), ("own", own)):
        m, avg = miss(tested, f, "utah"), average(tested, f)
        beat = {k: against(m, plain[k]) for k in plain}
        better = [r for r in RESORTS if m[r].sum() <= LEVEL * min(plain[k][r].sum() for k in plain)]
        level = [r for r in RESORTS if abs(np.log(avg[r])) <= np.log(GOOD_AVERAGE if name == "own" else FAIR_AVERAGE)]
        out[name] = {"miss": {r: float(m[r].sum()) for r in RESORTS}, "average": avg, "beat": beat, "better": better, "level": level}
        met[f"{name}: smaller miss than both, all resorts together"] = all(b[2 if name == "own" else 0] < 1 for b in beat.values())
        met[f"{name}: no resort made worse"] = len(better) >= 7 if name == "away" else {"Alta", "Jackson Hole"} <= set(better) and len(better) >= 9
        met[f"{name}: right on average"] = len(level) >= (8 if name == "away" else 9)
    out["plain"] = {k: {"miss": {r: float(plain[k][r].sum()) for r in RESORTS}, "average": average(tested, {}, k)} for k in plain}
    return out, met


def verdict(met):
    """A region that isn't ours can fail its gauges without failing the map: it is left undrawn."""
    return "PASS" if all(v for k, v in met.items() if k not in {f"gauges, {n}" for n in STATES if n not in OURS}) else "FAIL"


def tries(data, n=400, seed=SEED):
    """How often the resorts' marks pass when k is worked out from invented reports of the building winters and judged on invented reports of the test winters, both on the model's real snow:
    a true factor a resort, a winter's luck, a storm's luck, a day's luck, a sixth of mornings missing. W is taken as the scene's level. No report is read."""
    snow, rng, out = {s: shown(data, s) for s in (*BUILD, *TEST)}, np.random.default_rng(seed), []
    lean = middle(sum(np.nansum(snow[s][r]["kuchera"]) for s in TEST) / sum(np.nansum(snow[s][r]["utah"]) for s in TEST) for r in RESORTS)
    def invent(s, true):
        t = {}
        for r in RESORTS:
            u, k = (np.nan_to_num(snow[s][r][x]) for x in ("utah", "kuchera"))
            luck = np.repeat(rng.lognormal(-.03, .25, len(u) // 3 + 1), 3)[:len(u)] * rng.lognormal(-.03, .25, len(u)) * rng.lognormal(0, .08)
            ok = rng.random(len(u)) > 1 / 6
            said = {"utah": u * true[r], "kuchera": k * true[r] / lean}[like] * luck
            t[r] = {"said": np.where(ok, np.round(said), 0), "utah": np.where(ok, u, 0), "kuchera": np.where(ok, k, 0)}
        return t
    for name, like, level, apart in (("short by a third at Utah's ratio, resorts 10% apart", "utah", 1.5, .10), ("the same, 20% apart", "utah", 1.5, .20), ("the same, 40% apart", "utah", 1.5, .40),
                                     ("short by two fifths, 20% apart", "utah", 1.7, .20), ("the plain Utah map right, 10% apart", "utah", 1.0, .10), ("the plain Kuchera map right, 10% apart", "kuchera", lean, .10)):
        won = np.zeros(3, int)
        for _ in range(n):
            true = {r: level * rng.lognormal(0, apart) for r in RESORTS}
            ks = own_k([invent(s, true) for s in BUILD], dict.fromkeys(RESORTS, 1))
            _, met = resort_marks([invent(s, true) for s in TEST], {r: middle(ks[q] for q in others(r)) for r in RESORTS}, ks)
            away, own = (all(v for k, v in met.items() if k.startswith(w)) for w in ("away", "own"))
            won += away, own, away and own
        out.append(f"| {name} | " + " | ".join(f"{100 * x / n:.0f}" for x in won) + " |")
        print(out[-1], flush=True)
    return out


def others(resort):
    """The resorts k is taken from when this one is left out: none within NEIGHBORS of it."""
    return [q for q in RESORTS if km(*RESORTS[resort][:2], *RESORTS[q][:2]) > NEIGHBORS]


# ---------- the runs ----------
def checks(data):
    """Nothing here reads a report or a test winter's gauge."""
    say = []
    stations, prec, start = gauges(data)
    la, lo = (np.array([s[k] for s in stations]) for k in ("latitude", "longitude"))
    say.append("Gauge day against the model's day, middle correlation over the gauges, the gauge's day moved by -1, 0 and +1 days:")
    seasons = [s for s in BUILD if (data / f"TP{s}.npy").exists() and (data / f"SF{s}.npy").exists()]
    for s in seasons:
        a, b, v = model(data, s, "TP")
        at, days = cells(v, a, b, la, lo).T, winter(s)
        row = []
        for lag in (-1, 0, 1):
            g = fell(prec, start, [d + DAY * lag for d in days])
            row.append(np.nanmedian([np.corrcoef(p, q)[0, 1] if np.isfinite(p).all() and p.sum() > 1 else np.nan for p, q in zip(g, at)]))
        say.append(f"  {s}: " + ", ".join(f"{x:.2f}" for x in row))
    if seasons == list(BUILD):
        p = 0
        for s in BUILD:
            a, b, v = prism(data, s)
            p = p + v
        near = p[np.rint((a[0] - la) / (a[0] - a[1])).astype(int).clip(0, p.shape[0] - 1), np.rint((lo - b[0]) / (b[1] - b[0])).astype(int).clip(0, p.shape[1] - 1)]
        got, gone = sum(fell(prec, start, winter(s)).sum(1) for s in BUILD), unseen(data, stations)
        ok = np.isfinite(got) & np.isfinite(near) & (got > 5)
        say.append(f"Gauge over PRISM, building winters: middle {np.median((got / near)[ok & ~gone]):.2f} at {int((ok & ~gone).sum())} gauges PRISM used (typical gap {typical((got / near)[ok & ~gone]):.2f}), "
                   f"{np.median((got / near)[ok & gone]):.2f} at {int((ok & gone).sum())} it never saw (typical gap {typical((got / near)[ok & gone]):.2f})")
    say.append("The snow ratio on the test winters' snow, weighted by water: Utah's at the stake; its change over the 1,640 ft up to it, % a km; Kuchera over Utah; ECMWF's inches over GFS's, Utah and Kuchera")
    seen, up = {s: shown(data, s) for s in TEST}, []
    for r in RESORTS:
        w = sum(np.nansum(seen[s][r]["water"]) for s in TEST)
        u, k = (sum(np.nansum(seen[s][r][n]) for s in TEST) for n in ("utah", "kuchera"))
        low = sum(np.nansum(seen[s][r]["half"] * day_ratio(read_ratio(data, s), r, winter(s), 2)) for s in TEST)
        up.append(np.log(u / low) / (1640 * .0003048))
        lv = levels(data)[r]
        say.append(f"  {r:16} {u / w:5.1f}   {100 * up[-1]:5.1f}   {k / u:.2f}   {lv['utah']:.2f} {lv['kuchera']:.2f}")
    say.append(f"  middle change with height: {100 * np.mean(up):.0f}% a km (HEIGHT)")
    print("\n".join(say))
    return say


def whole_runs(runs, data, reports, away, own):
    """The four Colorado resorts on section 33's whole 00z runs, mornings 1 to 5 together: the same factors on forecasts days ahead, not on first hours."""
    water, seen = srs.read_water(runs), {s: read_ratio(data, s) for s in TEST}
    out = {}
    for code, r in srs.SITES.items():
        ratio = {(code, dt.datetime.fromisoformat(t)): (v[0], v[1]) for s in TEST for t, v in seen[s][r].items()}
        rows = []
        for s in TEST:
            days, m = srs.mornings(water, ratio, code, s)
            said = np.array([[reports.get((r, d + DAY * k), np.nan) for k in range(1, 6)] for d in days])
            ok = np.isfinite(said) & np.isfinite(m[:, :5, 0])
            rows.append(np.stack([np.where(ok, x, 0).sum(1) for x in (said, m[:, :5, 0], m[:, :5, 1])]))
        said, utah, kuchera = np.concatenate(rows, 1)
        one = lambda x: float(((said - x) ** 2).sum() / (said ** 2).sum())  # noqa: E731
        out[r] = {"n": len(said), "utah": one(utah), "kuchera": one(kuchera)} | {n: one(utah * f[r]) for n, f in (("away", away), ("own", own))} | {
            f"{n} average": float(said.sum() / (utah * f[r]).sum()) for n, f in (("raw", dict.fromkeys(RESORTS, 1)), ("away", away), ("own", own))}
    met = {"whole runs: smaller miss than both": all(sum(v[n] for v in out.values()) < min(sum(v[k] for v in out.values()) for k in ("utah", "kuchera")) for n in ("away", "own")),
           "whole runs: right on average": sum(1 / GOOD_AVERAGE <= v["own average"] <= GOOD_AVERAGE for v in out.values()) >= 3}
    return out, met


def score(data, runs, paths):
    stations, prec, start = gauges(data)
    state, hidden = np.array([s["stateCode"] for s in stations]), unseen(data, stations)
    sla, slo = (np.array([s[k] for s in stations]) for k in ("latitude", "longitude"))
    la, lo, w = field(data, BUILD)
    at = {r: float(cells(w, la, lo, *RESORTS[r][:2])) for r in RESORTS}
    snow, reports = {s: shown(data, s) for s in (*BUILD, *TEST)}, read_reports(paths)
    built, tested = ([pairs(reports, snow[s], s) for s in ss] for ss in (BUILD, TEST))
    ks = own_k(built, at)
    away = {r: at[r] * middle(ks[q] for q in others(r)) for r in RESORTS}
    own = {r: at[r] * ks[r] for r in RESORTS}
    if not all(np.isfinite(v) and v > 0 for f in (at, ks, away) for v in f.values()):
        raise ValueError(f"a factor can't be worked out: W {at}, k {ks}")
    # Kuchera's inches as water at Utah's ratio: what a plain Kuchera map says of a gauge
    lean = {r: sum(np.nansum(snow[s][r]["kuchera"]) for s in BUILD) / sum(np.nansum(snow[s][r]["utah"]) for s in BUILD) for r in RESORTS}
    by = {STATES[g]: middle(lean[r] for r in RESORTS if RESORTS[r][3] == g) for g in OURS}
    times = np.array([by.get(s, middle(lean.values())) for s in state])
    g = np.load(data / "grid.npz")
    above = np.array([x["elevation"] * .0003048 for x in stations]) - cells(np.load(data / "model_z.npy"), g["lat"][567:840], (g["lon"][3336:3671] + 180) % 360 - 180, sla, slo) / 1000
    old = 0, 0
    for s in BUILD:
        a, b, v = model(data, s, "TP")
        x, y = fell(prec, start, winter(s)).sum(1), cells(v.sum(0), a, b, sla, slo)
        have = np.isfinite(x)
        old = old[0] + np.where(have, x, 0), old[1] + np.where(have, y, 0)
    guess = from_neighbors(sla, slo, above, np.where(old[0] > 5, old[0] / np.maximum(old[1], .01), np.nan))
    out = ["# The Total snow map corrected across the West: the reading (rules: research/PLAN.md section 39)", ""]
    met = {}
    def gauge_table(seasons, head):
        got = raw = 0
        for s in seasons:
            a, b, v = model(data, s, "TP")
            days = winter(s)[:len(v)]
            got, raw = got + fell(prec, start, days).sum(1), raw + cells(v.sum(0), a, b, sla, slo)
        rows, marks = gauge_marks(state, got, raw, raw * cells(w, la, lo, sla, slo), raw * times, hidden, raw * guess)
        out.extend([f"## {head}", "Gauge over map, winter water. Typical gap: 1.20 is a fifth off either way.", "",
                    "| Gauges | Count | Middle, plain | Middle, corrected | Typical gap, plain | at Kuchera | corrected |", "|---|---|---|---|---|---|---|"])
        out.extend(f"| {n} | {r['n']} | {r['raw_mid']:.2f} | {r['mid']:.2f} | {r['raw']:.2f} | {r['kuchera']:.2f} | {r['corrected']:.2f} |" for n, r in rows)
        out.append("")
        return marks
    met |= gauge_table(TEST, "Gauges, test winters")
    res, marks = resort_marks(tested, away, own)
    met |= marks
    out += ["## The resorts' own reports, test winters", "Miss: squared, five mornings at a time, over the resort's own squared reports. Average: reported over shown, 1 is right.", "",
            "| Resort | W | own k | Average: Utah | Kuchera | corrected, resort left out | corrected, own | Miss: Utah | Kuchera | left out | own |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in RESORTS:
        p = res["plain"]
        out.append(f"| {r} | {at[r]:.2f} | {ks[r]:.2f} | {p['utah']['average'][r]:.2f} | {p['kuchera']['average'][r]:.2f} | {res['away']['average'][r]:.2f} | {res['own']['average'][r]:.2f} | "
                   f"{p['utah']['miss'][r]:.3f} | {p['kuchera']['miss'][r]:.3f} | {res['away']['miss'][r]:.3f} | {res['own']['miss'][r]:.3f} |")
    out += [f"| all | | {middle(ks.values()):.2f} | | | | | " + " | ".join(f"{sum(m.values()):.3f}" for m in (res["plain"]["utah"]["miss"], res["plain"]["kuchera"]["miss"], res["away"]["miss"], res["own"]["miss"])) + " |", ""]
    out += [f"- {n}, miss over plain {k}'s: {b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f})" for n in ("away", "own") for k, b in res[n]["beat"].items()]
    b = against(miss(tested, {}, "kuchera"), miss(tested, {}, "utah"))
    out += [f"- plain Kuchera, miss over plain Utah's: {b[0]:.2f} ({b[1]:.2f} to {b[2]:.2f})", ""]
    runs_, marks = whole_runs(runs, data, reports, away, own)
    met |= marks
    out += ["## Whole runs, mornings 1 to 5, four Colorado resorts", "", "| Resort | Runs | Average: plain | left out | own | Miss: Utah | Kuchera | left out | own |", "|---|---|---|---|---|---|---|---|---|"]
    out += [f"| {r} | {v['n']} | {v['raw average']:.2f} | {v['away average']:.2f} | {v['own average']:.2f} | {v['utah']:.3f} | {v['kuchera']:.3f} | {v['away']:.3f} | {v['own']:.3f} |" for r, v in runs_.items()]
    out += ["", "## Against the 15-day chart", "The chart's line for the same water, as it is worked out in a run's first 84 hours and after them. Miss and average as above, test winters.", "",
            "| Resort | Miss: map's own | chart | chart, later | Kuchera | Average: map's own | chart | chart, later | The number both give |", "|---|---|---|---|---|---|---|---|---|"]
    for r in CHART:
        said, *got = (np.concatenate([windows(t[r][k]) for t in tested]) for k in ("said", "utah", "chart", "chart, later", "kuchera"))
        got[0] = got[0] * own[r]
        m = [((said - x) ** 2).sum() / (said ** 2).sum() for x in got]
        plain = min(res["plain"][k]["miss"][r] for k in ("utah", "kuchera"))
        keeps = max(m[1:3]) < plain and max(m[1:3]) <= LEVEL * m[0]
        out.append(f"| {r} | " + " | ".join(f"{x:.3f}" for x in m) + " | " + " | ".join(f"{said.sum() / x.sum():.2f}" for x in got[:3]) + f" | {'the chart, as it is' if keeps else 'the map, and the chart changes'} |")
    out.append("")
    gauge_table((NOW,), "This winter so far, the version now live")
    now = {n: float(out[k].split("|")[4]) for n in OURS for k in range(len(out)) if out[k].startswith(f"| {n} |")}      # the last table's
    held = [n for n, v in now.items() if not 1 / HOLD <= v <= HOLD]
    out += ["## Marks", ""] + [f"- {'met' if v else 'NOT MET'}: {k}" for k, v in met.items()] + ["", f"**{verdict(met)}{', and HOLD: this winter is off in ' + ', '.join(held) if held else ''}**", ""]
    (data / "results.md").write_text("\n".join(out))
    print("\n".join(out))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("checks", "tries", "score"))
    p.add_argument("data", type=pathlib.Path)
    p.add_argument("rest", nargs="*", type=pathlib.Path, help="score: section 33's folder (research-data single-run-snow/), then the two private report files")
    p.add_argument("--reviewed", action="store_true")
    a = p.parse_args()
    if a.what == "checks":
        (a.data / "checks.md").write_text("\n".join(checks(a.data)) + "\n")
    elif a.what == "tries":
        tries(a.data)
    elif not a.reviewed:
        sys.exit("The rules and this script are reviewed before any report is read: --reviewed says they were.")
    else:
        score(a.data, a.rest[0], a.rest[1:])


if __name__ == "__main__":
    main()
