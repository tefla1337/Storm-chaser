#!/usr/bin/env python3
"""Which past storms looked like this one 4 to 7 days ahead, and what did they bring? Rules: research/PLAN.md section 60; Jackson's smaller storms and Colorado, section 62. No number of ours comes from here.

Usage (RUNS holds what `pull` saved; DATA is a checkout of research-data):
    past_storms.py pull   RUNS WINTER...            five members of the American ensemble, 00z every other day, winters named by the year they start
    past_storms.py counts RUNS DATA                 how many storms and matches there are, forecasts only: no report is opened
    past_storms.py tries  RUNS DATA                 what the test can see, on made-up reports
    past_storms.py score  RUNS DATA --reviewed      the one read
    past_storms.py more   RUNS DATA --reviewed      section 62's one read (without --reviewed: how many storms there are)
    past_storms.py pack   RUNS OUT.npz              every saved run in one file, as research-data keeps it (past-storms/runs.npz); RUNS may be a folder that holds that file
    past_storms.py like   RUNS DATA YYYY-MM-DD OUT.json [PLACE,...]   the closest past storms for the run of that date (pulled if missing), with what they brought

A run of date r covers the four report mornings r+4 to r+7. Tests: pipeline/test_past_storms.py. Needs numpy; pull needs pygrib and requests.
"""
import collections
import datetime as dt
import functools
import json
import pathlib
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import colorado_days as colorado  # noqa: E402
import storm_ski as ski  # noqa: E402

D1 = dt.timedelta(1)
PTS = {"CLN": (40.5763, -111.6383), "JHRV": (43.5965, -110.8691), "CABTP": (39.8019, -105.7839), "SCEC2": (39.48, -106.15), "STORM": (40.4551, -106.7443)}
REF, OPS = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast", "https://noaa-gefs-pds.s3.amazonaws.com"
MEMBERS = ("c00", "p01", "p02", "p03", "p04")
WET, AIR, MAP = tuple(range(90, 181, 6)), tuple(range(84, 181, 12)), tuple(range(84, 181, 24))
LATS, LONS = np.arange(60, 19.9, -2.5), np.arange(-150, -89.9, 2.5)          # the 500 mb map
NAMES = {("APCP", "surface"): "p", ("TMP", "700 mb"): "t", ("UGRD", "700 mb"): "u", ("VGRD", "700 mb"): "v", ("HGT", "500 mb"): "z"}
FILES = {"p": "apcp_sfc", "t": "tmp_pres_abv700mb", "u": "ugrd_pres_abv700mb", "v": "vgrd_pres_abv700mb", "z": "hgt_pres_abv700mb"}
HOURS = {"p": WET, "t": AIR, "u": AIR, "v": AIR, "z": MAP}
_s = None


def get(u, rng=None):
    global _s
    import requests
    if _s is None:
        _s = requests.Session()
        _s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=32))
    for k in range(6):
        try:
            r = _s.get(u, headers={"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {}, timeout=90)
            if r.status_code in (200, 206):
                return r.content
            if r.status_code == 404:
                return None
        except requests.RequestException:
            pass
        time.sleep(1 + 2 * k)
    return None


def value(msg, kind):
    """The 500 mb map, or the four half-degree points round each place weighted by distance. The rerun's quarter-degree grid is read at its half degrees."""
    import pygrib
    g = pygrib.fromstring(msg)
    v, dx = g.values, g["iDirectionIncrementInDegrees"]
    la1, lo1 = g["latitudeOfFirstGridPointInDegrees"], g["longitudeOfFirstGridPointInDegrees"]
    if kind == "z":
        return v[np.ix_(np.rint((la1 - LATS) / dx).astype(int), np.rint((LONS % 360 - lo1) / dx).astype(int))].astype("f4")
    n, out = round(.5 / dx), []
    for la, lo in PTS.values():
        y, x = (la1 - la) / .5, ((lo % 360) - lo1) / .5
        i, j = int(y), int(x)
        a, b = y - i, x - j
        i, j = i * n, j * n
        out.append((1 - a) * ((1 - b) * v[i, j] + b * v[i, j + n]) + a * ((1 - b) * v[i + n, j] + b * v[i + n, j + n]))
    return np.array(out, "f4")


def wanted(day, m):
    """[(kind, hour, url, byte range)] of one member."""
    if day.year < 2020:
        files = [f"{REF}/{day:%Y}/{day:%Y%m%d}00/{m}/Days%3A1-10/{f}_{day:%Y%m%d}00_{m}.grib2" for f in FILES.values()]
    else:
        g = "gec00" if m == "c00" else "ge" + m
        files = [f"{OPS}/gefs.{day:%Y%m%d}/00/atmos/pgrb2ap5/{g}.t00z.pgrb2a.0p50.f{h:03d}" for h in sorted({*WET, *AIR})]
    out = []
    for u in files:
        x = get(u + ".idx")
        rows = [r.split(":") for r in x.decode().strip().splitlines()] if x else []
        for n, r in enumerate(rows):
            k, t = NAMES.get((r[3], r[4])), re.fullmatch(r"(?:(\d+)-)?(\d+) hour (?:acc )?fcst", r[5])
            if k and t and int(t[2]) in HOURS[k] and (int(t[2]) - int(t[1]) == 6 if k == "p" and t[1] else k != "p" and not t[1]):
                out.append((k, int(t[2]), u, (int(r[1]), int(rows[n + 1][1]) - 1 if n + 1 < len(rows) else "")))
    return out


def one_run(job, members=None):
    (out, day), members = job, members or MEMBERS
    f = out / f"{day}.npz"
    if f.exists():
        return
    with ThreadPoolExecutor(16) as ex:
        want = [(m, *w) for m, ws in zip(members, ex.map(lambda m: wanted(day, m), members)) for w in ws]
        got = list(ex.map(lambda w: get(w[3], w[4]), want))
    x = {k: np.full((5, len(HOURS[k]), *((len(LATS), len(LONS)) if k == "z" else (len(PTS),))), np.nan, "f4") for k in HOURS}
    for (m, k, h, _, _), msg in zip(want, got):
        if msg:
            x[k][members.index(m), HOURS[k].index(h)] = value(msg, k)
    if short := {k: int(np.isnan(v).sum()) for k, v in x.items() if np.isnan(v).any()}:
        return print(day, "not whole:", short, flush=True)
    x["t"] -= 273.15
    x["z"] = x["z"].mean(0)          # only the average map is kept
    np.savez_compressed(f.with_suffix(".tmp.npz"), **x)
    f.with_suffix(".tmp.npz").rename(f)


def pull(out, winters):
    jobs = [(out, d) for y in winters for k in range(0, 160, 2) if dt.date(y, 11, 20) <= (d := dt.date(y, 11, 10) + k * D1) <= dt.date(y + 1, 4, 8)]
    with ProcessPoolExecutor(4) as ex:
        for n, _ in enumerate(ex.map(one_run, jobs), 1):
            if n % 20 == 0:
                print(n, "of", len(jobs), dt.datetime.now().strftime("%H:%M:%S"), flush=True)


# ---- what a forecast looks like ----
RATIOS = ((-7.5, 14), (-5, 10), (99, 8))          # section 34's inches of snow an inch of water makes, by 700 mb temperature
PLACES, SIZE, APART, NEAR, LEAST, STORMY = ("CLN", "JHRV"), 1.4, 4, 10, 20, 8
LOOKS = ("timing", "temperature", "wind", "map")          # size picks the storms to choose from and has no second say
BOX = np.ix_((LATS <= 55) & (LATS >= 25), (LONS >= -140) & (LONS <= -100))


def look(x, place):
    """One run at one place, its members taken together: model inches (four mornings, their total), the share in the last two, temperature and wind while it snows in each half, the 500 mb maps."""
    i = list(PTS).index(place)
    p, mid = x["p"][:, :, i] / 25.4, np.array(WET) - 3
    t, u, v = (np.array([np.interp(mid, AIR, m) for m in x[k][:, :, i]]) for k in "tuv")
    snow = p * np.select([t <= RATIOS[0][0], t <= RATIOS[1][0]], [RATIOS[0][1], RATIOS[1][1]], RATIOS[2][1])
    days = snow.reshape(len(p), 4, 4).sum(2).mean(0)
    half = []
    for h in (slice(0, 8), slice(8, 16)):
        w = p[:, h] if p[:, h].sum() / len(p) >= .05 else np.ones_like(p[:, h])          # next to no water: the plain average
        half.append([float((w * a[:, h]).sum() / w.sum()) for a in (t, u, v)])
    z = x["z"][(slice(None), *BOX)] / 10
    c = np.cos(np.radians(LATS[(LATS <= 55) & (LATS >= 25)]))[None, :, None] * np.ones(z.shape)
    z = (z - ((z * c).sum((1, 2)) / c.sum((1, 2)))[:, None, None]) * np.sqrt(c / c.sum())          # its shape only: a mild or cold winter as a whole doesn't count
    return {"days": days, "size": float(days.sum()), "timing": float(days[2:].sum() / max(days.sum(), .01)), "temperature": np.array([h[0] for h in half]),
            "wind": np.array([h[1:] for h in half]) * ski.KT, "map": z}


def gap(a, b, k):
    return abs(np.log(a["size"] / b["size"])) if k == "size" else float(np.sqrt(np.sum((np.asarray(a[k]) - np.asarray(b[k])) ** 2)))


WHOLE = {"p": 100, "t": 100, "u": 100, "v": 100, "z": 1}          # the packed file keeps whole numbers: hundredths, and metres of height


def saved(runs):
    """(run date, its fields) of every saved run, from the packed file if there is one."""
    if (runs / "runs.npz").exists():
        with np.load(runs / "runs.npz") as z:
            x = {k: z[k] for k in (*WHOLE, "day")}
        for i, d in enumerate(x["day"]):
            yield dt.date.fromisoformat(str(d)), {k: x[k][i] / n for k, n in WHOLE.items()}
        return
    for f in sorted(runs.glob("*-*-*.npz")):
        with np.load(f) as z:
            yield dt.date.fromisoformat(f.stem), dict(z)


def pack(runs, out):
    q = list(saved(runs))
    np.savez_compressed(out, day=[str(d) for d, _ in q], **{k: np.rint(np.stack([x[k] for _, x in q]) * n).astype("i2") for k, n in WHOLE.items()})


@functools.lru_cache(None)
def load(runs, places=PLACES):
    """{place: {run date: look}}, this winter's left out."""
    out = {p: {} for p in places}
    for d, x in saved(runs):
        if ski.winter(d) < 2026:
            for p in places:
                out[p][d] = look(x, p)
    return out


def same_size(looks, a, skip, ok=None):
    """Past storms the size of `a`, no two sharing a morning, the nearest in size first: within a factor of SIZE, or the LEAST nearest where fewer are. skip: the winter left out."""
    c = sorted((gap(a, b, "size"), d) for d, b in looks.items() if b["size"] > 0 and ski.winter(d) != skip and (ok is None or d in ok))
    kept = []
    for g, d in c:
        if g > np.log(SIZE) and len(kept) >= LEAST:
            break
        if all(abs((d - k).days) >= APART for k in kept):
            kept.append(d)
    return kept


def closest(looks, a, skip, ok=None, use=LOOKS, n=NEAR):
    """(the storms of that size, the n of them that look most like `a`, their average place in the line for each thing in `use`). Two runs of one storm: the one that looks closer."""
    pool = same_size(looks, a, skip, ok)
    wide = sorted({d for d, b in looks.items() if b["size"] > 0 and ski.winter(d) != skip and (ok is None or d in ok) and gap(a, b, "size") <= max(np.log(SIZE), max(gap(a, looks[k], "size") for k in pool))})
    place = np.zeros(len(wide))
    for k in use:
        g = np.array([gap(a, looks[d], k) for d in wide])
        place += np.argsort(np.argsort(g, kind="stable"), kind="stable") / len(wide) / len(use)
    kept = []
    for r, d in sorted(zip(place, wide)):
        if all(abs((d - k).days) >= APART for k, _ in kept):
            kept.append((d, float(r)))
        if len(kept) == n:
            break
    return pool, [d for d, _ in kept], [r for _, r in kept]


# ---- what came ----
def came(data, looks):
    """{place: {run date: (snow on its four mornings, or None with one unknown; which of them were good ski days, the same; section 34's checks of each)}}"""
    out = {}
    for p in looks:
        a, q = colorado.Mountain(data, p) if p in colorado.GAUGE else ski.Place(data / "storm-ski", p), {}
        for d in looks[p]:
            D = [d + n * D1 for n in range(4, 8)]
            s, c = [a.snow.get(x) for x in D], [a.day(x) for x in D]
            q[d] = (None if None in s else [x[0] for x in s], None if any(x is None or x["good"] is None for x in c) else [bool(x["good"]) for x in c], c)
        out[p] = q
    return out


# ---- grading ----
def fair_crps(m, y):
    """How far a set of results sat from what came, its size not held against it: average distance to y less half the average distance between two of its own."""
    m = np.asarray(m, float)
    n = len(m)
    return float(np.abs(m - y).mean() - np.abs(m[:, None] - m[None]).sum() / (2 * n * (n - 1)))


def plain_crps(m, y):
    m = np.asarray(m, float)
    return float(np.abs(m - y).mean() - np.abs(m[:, None] - m[None]).mean() / 2)


def fair_square(m, y):
    m = np.asarray(m, float)
    return float((m.mean() - y) ** 2 - m.var(ddof=1) / len(m))


def by_winter(d, w, seed=20261227, n=10000, q=97.5):
    """Average of d and its range with whole winters redrawn."""
    ws = sorted(set(w))
    s, c = (np.array([sum(f(x) for x, y in zip(d, w) if y == k) for k in ws]) for f in (float, lambda x: 1))
    i = np.random.default_rng(seed).integers(0, len(ws), (n, len(ws)))
    b = s[i].sum(1) / c[i].sum(1)
    return float(np.mean(d)), float(np.percentile(b, (100 - q) / 2)), float(np.percentile(b, 100 - (100 - q) / 2))


def matched(looks, ok, use=LOOKS, n=NEAR, sizes=(STORMY, np.inf)):
    """[(run date, the storms that size, the matches)] of every past run that showed a storm of `sizes` (from, to under), among the runs in ok."""
    return [(d, *closest(looks, looks[d], ski.winter(d), ok, use, n)[:2]) for d in sorted(ok) if sizes[0] <= looks[d]["size"] < sizes[1]]


def grade(looks, truth, score, use=LOOKS, n=NEAR, found=None):
    """[(winter, run date, score of the matches, score of the storms that size)] over every past run that showed a storm."""
    found = found or matched(looks, {d for d, y in truth.items() if y is not None}, use, n)
    return [(ski.winter(d), d, score([truth[k] for k in near], truth[d]), score([truth[k] for k in pool], truth[d])) for d, pool, near in found]


def word(lo, hi):
    return "The look helps" if hi < 0 else "The look hurts" if lo > 0 else "Not shown"


def line(name, g):
    m, lo, hi = by_winter([a - b for _, _, a, b in g], [w for w, *_ in g])
    base = np.mean([b for *_, b in g])
    n = sum(1 for w in {w for w, *_ in g} if np.mean([a - b for x, _, a, b in g if x == w]) < 0)
    return f"| {name} | {len(g)} | {np.mean([a for _, _, a, _ in g]):.2f} | {base:.2f} | {m:+.2f} ({m / base:+.0%}) | {lo:+.2f} to {hi:+.2f} | {n} of {len({w for w, *_ in g})} | {word(lo, hi)} |"


HEAD = "| | Runs | Matches | Storms that size | Difference | 97.5% range | Winters ahead | |\n|---|---|---|---|---|---|---|---|"


def counts(runs):
    for p, L in load(runs).items():
        S = [d for d in L if L[d]["size"] >= STORMY]
        q = [closest(L, L[d], ski.winter(d)) for d in S]
        k = []
        for d in S:
            if not k or (d - k[-1]).days >= APART:
                k.append(d)
        n = [len(a) for a, *_ in q]
        print(f"{p}: {len(L)} runs, {len({ski.winter(d) for d in L})} winters; {len(S)} show a storm ({STORMY} model inches or more), {len(k)} with no morning shared; "
              f"past storms of the same size: middle {np.median(n):.0f}, {min(n)} to {max(n)}; under {LEAST + 1}: {sum(x <= LEAST for x in n)}")
        for a, b in ((8, 12), (12, 18), (18, 27), (27, 99)):
            z = [x for d, x in zip(S, n) if a <= L[d]["size"] < b]
            print(f"   {a} to {b} model inches: {len(z)} runs" + (f", same size: middle {np.median(z):.0f}" if z else ""))
        both = [len(set(b) & set(sorted(a, key=lambda x: gap(L[d], L[x], 'size'))[:NEAR])) for d, (a, b, _) in zip(S, q)]
        print(f"   of the {NEAR} matches, also among the {NEAR} nearest by size alone: {np.mean(both):.1f}")
        old, new = ([L[d]["size"] for d in L if (ski.winter(d) < 2019) == o] for o in (True, False))
        print(f"   model inches a run, the older rerun {np.mean(old):.1f}, the live runs {np.mean(new):.1f}")


def tries(runs, n=40):
    """Made-up reports on the real forecasts: what came = 1.5 times the model's inches, times a scatter, part of which goes with the look (south wind, warmth) and is the same whatever the winter."""
    L = load(runs)["CLN"]
    D = sorted(L)
    f = np.array([[L[d]["temperature"].mean(), L[d]["wind"][:, 1].mean()] for d in D])
    s = ((f - f.mean(0)) / f.std(0)).sum(1)
    s /= s.std()
    found = matched(L, set(L))
    for part in (0, .1, .2, .4):
        words = collections.Counter()
        for k in range(n):
            g = np.random.default_rng(100 + k)
            day, noise = {}, []
            for d in D:          # runs that share a storm share its luck
                noise.append(np.mean([day.setdefault(d + j * D1, g.normal()) for j in range(4, 8)]) * 2)
            e = .6 * (np.sqrt(part) * s + np.sqrt(1 - part) * np.array(noise))
            truth = {d: 1.5 * L[d]["size"] * float(np.exp(x)) for d, x in zip(D, e)}
            q = grade(L, truth, fair_crps, found=found)
            words[word(*by_winter([a - b for _, _, a, b in q], [w for w, *_ in q], n=1000)[1:])] += 1
        print(f"{part:.0%} of the scatter goes with the look: {dict(words)}", flush=True)


def score(runs, data):
    L = load(runs)
    C = came(data, L)
    T = {p: {"snow": {d: None if v[0] is None else sum(v[0]) for d, v in C[p].items()}, "good": {d: None if v[1] is None else sum(v[1]) for d, v in C[p].items()}} for p in PLACES}
    how = (("snow", fair_crps, "Snow, inches"), ("good", fair_square, "Good ski days"))
    for p in PLACES:
        print(f"\n## {p}\n{HEAD}")
        for k, f, name in how:
            print(line(name, grade(L[p], T[p][k], f)))
    print("\nBeside it, no reading")
    for p in PLACES:
        print(f"\n### {p}\n{HEAD}")
        for k, f, name in how:
            for n in (5, 20):
                print(line(f"{name}, {n} matches", grade(L[p], T[p][k], f, n=n)))
            for x in LOOKS:
                print(line(f"{name}, without {x}", grade(L[p], T[p][k], f, [y for y in LOOKS if y != x])))
        t = T[p]["snow"]
        ok = {d for d, y in t.items() if y is not None}
        q = [(t[d], *(sorted(t[x] for x in s) for s in both)) for d, *both in matched(L[p], ok)]
        print(f"\nWhat came lay between the lowest and highest of the {NEAR} matches {np.mean([m[0] <= y <= m[-1] for y, _, m in q]):.0%} of the time ({(NEAR - 1) / (NEAR + 1):.0%} if they were drawn alike). "
              f"Average miss of the middle: matches {np.mean([abs(np.median(m) - y) for y, _, m in q]):.1f}, storms that size {np.mean([abs(np.median(s) - y) for y, s, _ in q]):.1f}. "
              f"Middle half's width: {np.mean([np.subtract(*np.percentile(m, (75, 25))) for _, _, m in q]):.1f} and {np.mean([np.subtract(*np.percentile(s, (75, 25))) for _, s, _ in q]):.1f}.")


TESTED = ((("CLN",), (STORMY, np.inf)), (tuple(colorado.GAUGE), (4, np.inf)))          # where the test said the look helps with the skiing: places, model inches from and to; Colorado's three as one, never one alone
MORE = {"Jackson, 4 to 8 model inches": (("JHRV",), (4, STORMY)), "Colorado, 4 model inches or more": (tuple(colorado.GAUGE), (4, np.inf))}
GROUPS = ((0, 1), (1, 2), (2, 9))


def more(runs, data, reviewed):
    """Section 62: two readings for Jackson's smaller storms, two for the three Colorado mountains taken together."""
    L = load(runs, ("JHRV", *colorado.GAUGE))
    if not reviewed:
        for name, (places, sizes) in MORE.items():
            for p in places:
                S, k = [d for d in L[p] if sizes[0] <= L[p][d]["size"] < sizes[1]], []
                for d in S:
                    if not k or (d - k[-1]).days >= APART:
                        k.append(d)
                n = [len(same_size(L[p], L[p][d], ski.winter(d))) for d in S]
                print(f"{name}, {p}: {len(S)} runs, {len(k)} with no morning shared; past storms of the same size: middle {np.median(n):.0f}, {min(n)} to {max(n)}")
        return
    C = came(data, L)
    T = {p: {k: {d: None if v[i] is None else float(sum(v[i])) for d, v in C[p].items()} for i, k in enumerate(("snow", "good"))} for p in L}
    for name, (places, sizes) in MORE.items():
        print(f"\n## {name}\n{HEAD}")
        rows = []
        for k, f, what in (("snow", fair_crps, "Snow, inches"), ("good", fair_square, "Good ski days")):
            found = {p: matched(L[p], {d for d, y in T[p][k].items() if y is not None}, sizes=sizes) for p in places}
            g = {p: grade(L[p], T[p][k], f, found=found[p]) for p in places}
            print(line(what, sum(g.values(), [])))
            rows += [line(f"{what}, {p}", g[p]) for p in places if len(places) > 1]
            raw = [(abs(np.array([T[p][k][x] for x in near]) - T[p][k][d]).mean(), abs(np.array([T[p][k][x] for x in pool]) - T[p][k][d]).mean(), np.mean([T[p][k][x] for x in near]), np.mean([T[p][k][x] for x in pool]), T[p][k][d])
                   for p in places for d, pool, near in found[p]]
            a, b, m, z, y = np.array(raw).T
            if k == "snow":
                w = [np.mean([plain_crps([T[p][k][x] for x in q[i]], T[p][k][d]) for p in places for d, *q in found[p]]) for i in (1, 0)]
                rows.append(f"\nSnow without the correction: matches {w[0]:.2f}, storms that size {w[1]:.2f}. The storms brought {y.mean():.1f}\" on average.")
            if k == "good":
                rows.append(f"\nSquared miss of the plain average, no correction: matches {np.mean((m - y) ** 2):.2f}, storms that size {np.mean((z - y) ** 2):.2f}.\n\n| The ten averaged | Runs | Two or more good days came | Of the storms that size |\n|---|---|---|---|")
                for lo, hi in GROUPS:
                    q = [(T[p][k][d] >= 2, np.mean([T[p][k][x] >= 2 for x in pool])) for p in places for d, pool, near in found[p] if lo <= np.mean([T[p][k][x] for x in near]) < hi]
                    rows.append(f"| {lo} to under {hi} | {len(q)} | " + (f"{np.mean([v[0] for v in q]):.0%} | {np.mean([v[1] for v in q]):.0%} |" if q else "- | - |"))
        print("\nBeside it, no reading\n" + HEAD + "\n" + "\n".join(rows))


def together(q):
    """[(run date, in how many sets, its average place in the line)] from the matches of several sets, most often first. Runs of one storm count as one, under the one that came up most."""
    n, place = collections.Counter(d for near, _ in q for d in near), collections.defaultdict(list)
    for near, line_ in q:
        for d, r in zip(near, line_):
            place[d].append(r)
    kept = []
    for d in sorted(n, key=lambda d: (-n[d], np.mean(place[d]))):
        if all(abs((d - k).days) >= APART for k in kept):
            kept.append(d)
    votes = [(k, sum(any(abs((d - k).days) < APART for d in near) for near, _ in q), float(np.mean(place[k]))) for k in kept]
    return sorted(votes, key=lambda v: (-v[1], v[2]))


def like(runs, data, day, out, places=PLACES):
    """Today's model has thirty members besides the last, and which five one takes matters: six sets of five, each matched the way the test did it."""
    L, maps, sets = load(runs, tuple(places)), {d: x["z"] for d, x in saved(runs)}, []
    for g, m in enumerate([MEMBERS] + [tuple(f"p{i:02d}" for i in range(k, k + 5)) for k in range(5, 30, 5)]):
        live = runs.parent / "live" / str(g)
        live.mkdir(exist_ok=True, parents=True)
        one_run((live, day), m)
        with np.load(live / f"{day}.npz") as z:
            sets.append(dict(z))
    x = {k: np.concatenate([q[k] for q in sets]) if k != "z" else np.mean([q[k] for q in sets], 0) for k in sets[0]}
    C, res = came(data, L), {"run": str(day), "mornings": [str(day + n * D1) for n in range(4, 8)], "lats": LATS.tolist(), "lons": LONS.tolist(), "map": np.round(x["z"] / 10, 1).tolist(), "places": {}}

    def show(a):
        return {"days": [round(float(v), 1) for v in a["days"]], "size": round(a["size"], 1), "timing": round(a["timing"], 2), "temperature": [round(float(v), 1) for v in a["temperature"]],
                "wind": [[round(float(np.hypot(*v))), round(float(np.degrees(np.arctan2(-v[0], -v[1])) % 360))] for v in a["wind"]]}

    def plain(v):
        return None if v is None or isinstance(v, float) and np.isnan(v) else v if isinstance(v, bool) else round(float(v), 1)
    for p in places:
        ok, a, q, about = {d for d, v in C[p].items() if v[0] is not None}, look(x, p), [], []
        good = lambda D: [sum(C[p][d][1]) for d in D if C[p][d][1] is not None]          # noqa: E731, B023
        for one in sets:
            b = look(one, p)
            if b["size"] > 0:
                near, line_ = closest(L[p], b, ski.winter(day), ok)[1:]
                q.append((near, line_))
                about.append({"size": round(b["size"], 1), "good": round(float(np.mean(good(near))), 2), "middle": round(float(np.median([sum(C[p][d][0]) for d in near])), 1)})
        rows = []
        for d, n, r in together(q)[:NEAR]:
            snow, _, c = C[p][d]
            rows.append({"run": str(d), "sets": n, "mornings": [str(d + k * D1) for k in range(4, 8)], "snow": snow, "line": round(r, 2), "look": show(L[p][d]), "map": np.round(maps[d] / 10, 1).tolist(),
                         "days": [None if v is None else {k: plain(w) for k, w in v.items()} for v in c]})
        pool = same_size(L[p], a, ski.winter(day), ok) if a["size"] > 0 else []
        res["places"][p] = {"tested": any(p in q and lo <= a["size"] < hi for q, (lo, hi) in TESTED), "look": show(a), "sets": about, "matches": rows,
                            "same_size": [{"first": str(d + 4 * D1), "total": round(sum(C[p][d][0]), 1), "good": None if C[p][d][1] is None else sum(C[p][d][1])} for d in pool]}
    out.write_text(json.dumps(res))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("pull", "counts", "tries", "score", "more", "like", "pack") or a[0] == "score" and a[-1] != "--reviewed" or a[0] == "like" and len(a) not in (5, 6):
        sys.exit(__doc__)
    r = pathlib.Path(a[1])
    r.mkdir(parents=True, exist_ok=True)
    if a[0] == "pull":
        pull(r, [int(y) for y in a[2:]])
    elif a[0] == "pack":
        pack(r, pathlib.Path(a[2]))
    elif a[0] in ("counts", "tries"):
        {"counts": counts, "tries": tries}[a[0]](r)
    elif a[0] == "score":
        score(r, pathlib.Path(a[2]))
    elif a[0] == "more":
        more(r, pathlib.Path(a[2]), a[-1] == "--reviewed")
    else:
        like(r, pathlib.Path(a[2]), dt.date.fromisoformat(a[3]), pathlib.Path(a[4]), *([a[5].split(",")] if a[5:] else []))
