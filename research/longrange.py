#!/usr/bin/env python3
"""Do El Nino, the PDO, the NAO, the PNA, the MJO, the polar vortex or the winter so far say anything about storms past two weeks? Rules: research/PLAN.md section 36. One-off.

Usage:
    longrange.py fetch  DATA            gauges and signals from their official pages -> DATA/water.csv.gz, near.csv, seasonal.csv, daily.csv.gz, warmings.csv
    longrange.py cover  DATA            coverage, the big-storm marks, each gauge against its neighbors; no signal is set beside water
    longrange.py trial  DATA TRIES      the whole reading on scrambled winters: how often it calls something that isn't there, and finds something planted
    longrange.py read   DATA OUT.md --reviewed      the reading, once
    longrange.py now    DATA            descriptions beside it: this winter so far, the strong El Ninos by month, big storms left in a winter

A winter is named by its January: 1998 is 1997-98. Needs numpy.
"""
import csv
import datetime as dt
import gzip
import html
import io
import json
import pathlib
import re
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np

D, DAY = dt.date, dt.timedelta(1)
PLACES = ("Alta", "Jackson", "I-70 divide", "Steamboat")
# mountain gauges (winters from 1980) and the older observers (winters 1951 to 1979); a place with two gauges is their average
NEW = {"Alta": ["USC00420072"], "Jackson": ["689:WY"], "I-70 divide": ["335:CO", "415:CO"], "Steamboat": ["825:CO"]}
OLD = {"Alta": ["USC00420072"], "Jackson": ["USC00486440"], "I-70 divide": ["USC00051660", "USC00059175"], "Steamboat": ["USC00057936"]}
FILL = {"USC00420072": "USC00427846"}           # a day Alta's observer missed: Brighton's, 5 km off, times what the two gauges' shared days say
MODERN, OLDER = range(1980, 2027), range(1951, 1980)
# mountain gauges around each place that run since 1978 to 1980: is its own gauge steady? (PLAN section 36, "Amended")
NEAR = {"Alta": ["684:UT", "820:UT", "763:UT", "828:UT", "332:UT"], "Jackson": ["577:WY", "822:WY", "314:WY", "499:WY"], "I-70 divide": ["485:CO", "531:CO", "505:CO", "564:CO", "802:CO", "565:CO", "838:CO"], "Steamboat": ["457:CO", "408:CO", "467:CO", "607:CO"]}
UNEVEN = {"USC00420072": ("Alta", 1987, 2007)}        # Alta's observer caught about a third less water in these winters than in those before and after
STORMS = 5                      # the big-storm mark: the 3-day water a place gets in this many separate storms a winter, Nov 15 to Apr 15
A, B = 15, 28                   # the window: days 15 to 28 after the last day known
THERMO = {"Alta": "USC00420072", "Jackson": "USC00486440", "I-70 divide": "USC00051660", "Steamboat": "USC00057936"}         # observers with a thermometer all along, for how warm it snowed
USEFUL, WARMER = 15.0, 3.0      # points of odds between a signal's high and low thirds that would matter to a plan; the same for storm-day temperature, in F
PERMS, BOOTS, SEED = 20000, 4000, 20261226
STRONG = 1.5                    # autumn RONI of a strong El Nino
STARTS = [D(2001, 12, 1) + DAY * i for i in range(108)]         # last day known, Dec 1 to Mar 18: the window falls in Dec 16 to Apr 15
CPC, NCDC = "https://www.cpc.ncep.noaa.gov", "https://www.ncei.noaa.gov/pub/data"


# ---------- fetch ----------
def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "storm climatology research script"}), timeout=120) as r:
                return r.read()
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(4 * (i + 1))


def snotel(s):
    """{day: inches}: a day's water is the next morning's running total less its own. Small steps back are kept, so that a window's sum is the gauge's own."""
    v = json.loads(get(f"https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={s}:SNTL&elements=PREC&duration=DAILY&beginDate=1978-10-01&endDate={D.today()}"))[0]["data"][0]["values"]
    t = {D.fromisoformat(x["date"][:10]): x["value"] for x in v if x.get("value") is not None}
    return {d: (round(t[d + DAY] - t[d], 2), None, None) for d in t if d + DAY in t and (d + DAY).strftime("%m%d") != "1001"}


def observer(s):
    """{day: (water, new snow, mean of the day's high and low)} in inches and F; a value that failed the archive's checks is missing."""
    got = {}
    for r in csv.reader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(get(f"{NCDC}/ghcn/daily/by_station/{s}.csv.gz"))))):
        if r[2] in ("PRCP", "SNOW", "TMAX", "TMIN") and not r[5] and r[1] >= "19500701":
            got.setdefault(D(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:])), {})[r[2]] = int(r[3])
    return {d: (round(v["PRCP"] / 254, 2) if "PRCP" in v else None, round(v["SNOW"] / 25.4, 1) if "SNOW" in v else None,
                round((v["TMAX"] + v["TMIN"]) / 20 * 1.8 + 32, 1) if "TMAX" in v and "TMIN" in v else None) for d, v in got.items()}


def fetch(out):
    out.mkdir(parents=True, exist_ok=True)
    gauges = sorted({g for s in (NEW, OLD) for v in s.values() for g in v} | set(FILL.values()))
    with ThreadPoolExecutor(6) as pool:
        got = dict(zip(gauges, pool.map(lambda g: snotel(g) if ":" in g else observer(g), gauges)))
        wind = list(pool.map(lambda y: get(f"https://acd-ext.gsfc.nasa.gov/Data_services/met/metdata/annual/merra2/wind/u60n_10_{y}_merra2.txt").decode(), range(1979, 2027)))
        teles = list(pool.map(lambda n: get(f"https://ftp.cpc.ncep.noaa.gov/cwlinks/norm.daily.{n}.cdas.z500.19500101_current.csv").decode(), ("nao", "pna")))
        rmm = list(pool.map(lambda n: get(f"https://iridl.ldeo.columbia.edu/SOURCES/.BoM/.MJO/.RMM/.{n}/%5BT%5Ddata.tsv").decode().split(), ("RMM1", "RMM2")))
        around = list(pool.map(snotel, NEAR["Alta"] + NEAR["Jackson"] + NEAR["I-70 divide"] + NEAR["Steamboat"]))
    with open(out / "near.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["gauge", "winter", "water_nov1_apr15"])
        w.writerows([g, y, round(x, 2)] for g, v in zip(sum(NEAR.values(), []), around) for y in MODERN if np.isfinite(x := winter_water(v, y)))
    with gzip.open(out / "water.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["gauge", "date", "water_in", "snow_in", "mean_f"])
        w.writerows([g, d, *("" if x is None else x for x in v)] for g in gauges for d, v in sorted(got[g].items()))
    roni = [x.split() for x in get(f"{CPC}/data/indices/RONI.ascii.txt").decode().splitlines()[1:]]
    pdo = [x.split() for x in get(f"{NCDC}/cmb/ersst/v5/index/ersst.v5.pdo.dat").decode().splitlines() if re.match(r"\s*\d{4}\s", x)]
    with open(out / "seasonal.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["autumn", "roni_son", "pdo_son"])
        p = {int(r[0]): [float(x) for x in r[9:12]] for r in pdo}
        w.writerows([int(y), v, round(sum(p[int(y)]) / 3, 2)] for s, y, v in roni if s == "SON" and max(p[int(y)]) < 90)
    day = {}
    for k, text in zip(("nao", "pna"), teles):
        for r in csv.reader(text.splitlines()[1:]):
            if len(r) == 4 and r[3] and abs(float(r[3])) < 50:
                day.setdefault(D(*map(int, r[:3])), {})[k] = round(float(r[3]), 3)
    for k, v in zip(("rmm1", "rmm2"), rmm):
        for i, x in enumerate(v):
            if abs(float(x)) < 1e30:
                day.setdefault(D(1974, 6, 1) + DAY * i, {})[k] = round(float(x), 3)
    for text in wind:
        for r in (x.split() for x in text.splitlines()):
            if len(r) > 2 and re.match(r"\d{4}-\d\d-\d\d$", r[0]) and float(r[1]) > -900 and (len(r) < 10 or r[9] == "0"):          # the last column marks forecasts
                day.setdefault(D.fromisoformat(r[0]), {})["u10"] = float(r[1])
    with gzip.open(out / "daily.csv.gz", "wt", newline="") as f:
        w = csv.DictWriter(f, ["date", "nao", "pna", "rmm1", "rmm2", "u10"])
        w.writeheader()
        w.writerows({"date": d, **day[d]} for d in sorted(day))
    rows = [[re.sub(r"<[^>]+>|\s+", " ", html.unescape(c)).strip() for c in re.findall(r"<t[dh].*?</t[dh]>", r, re.S)] for r in re.findall(r"<tr.*?</tr>", get("https://csl.noaa.gov/groups/csl8/sswcompendium/majorevents.html").decode(errors="ignore"), re.S)]
    at = next(i for i, c in enumerate(next(r for r in rows if "ERA5" in " ".join(r))) if c.strip("* ") == "ERA5")
    with open(out / "warmings.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date"])
        for r in rows:
            m = len(r) > at and re.match(r"(\d+)-(\w{3})-(\d\d)$", r[at])
            if m:
                d = dt.datetime.strptime(m[0], "%d-%b-%y").date()
                w.writerow([d.replace(year=d.year - 100) if d.year > 2050 else d])


# ---------- what is read ----------
def winter_water(series, w):
    """Nov 1 to Apr 15 water of a daily series, scaled up for at most 16 missing days; nan if more miss."""
    v = [series.get(D(w - 1, 11, 1) + DAY * k, (None,))[0] for k in range((D(w, 4, 16) - D(w - 1, 11, 1)).days)]
    x = [q for q in v if q is not None]
    return sum(x) * len(v) / len(x) if len(x) >= len(v) - 16 else np.nan


def beside(series, near, place):
    """{winter: a gauge's winter water over its neighbors'}, each as a share of its own average, the neighbors' middle one."""
    own, sh = np.array([winter_water(series, w) for w in MODERN]), []
    for g in NEAR[place]:
        v = np.array([near.get((g, w), np.nan) for w in MODERN])
        sh.append(v / np.nanmean(v))
    return dict(zip(MODERN, own / np.nanmean(own) / np.nanmedian(sh, 0)))


def even(water, near):
    """A gauge that caught less for a run of winters: those winters' water times what brings it back level with its neighbors."""
    by = {}
    for g, (place, a, b) in UNEVEN.items():
        r = beside(water[g], near, place)
        k = by[g] = np.nanmean([v for w, v in r.items() if not a <= w <= b]) / np.nanmean([v for w, v in r.items() if a <= w <= b])
        for d, v in water[g].items():
            if a <= d.year + (d.month > 9) <= b and v[0] is not None:
                water[g][d] = (v[0] * k, *v[1:])
    return by


def load(data):
    water = {}
    for r in csv.DictReader(gzip.open(data / "water.csv.gz", "rt")):
        water.setdefault(r["gauge"], {})[D.fromisoformat(r["date"])] = tuple(float(r[k]) if r[k] else None for k in ("water_in", "snow_in", "mean_f"))
    daily = {k: {} for k in ("nao", "pna", "rmm1", "rmm2", "u10")}
    for r in csv.DictReader(gzip.open(data / "daily.csv.gz", "rt")):
        for k in daily:
            if r[k]:
                daily[k][D.fromisoformat(r["date"])] = float(r[k])
    near = {(r["gauge"], int(r["winter"])): float(r["water_nov1_apr15"]) for r in csv.DictReader(open(data / "near.csv"))}
    as_read = {g: dict(water[g]) for g in UNEVEN}
    by = even(water, near)
    for g, h in FILL.items():
        both = [d for d in water[g] if water[g][d][0] is not None and water[h].get(d, (None,))[0] is not None and (d.month > 10 or d.month < 5)]
        k = sum(water[g][d][0] for d in both) / sum(water[h][d][0] for d in both)
        for d, v in water[h].items():
            if v[0] is not None and water[g].get(d, (None,))[0] is None:
                water[g][d] = (v[0] * k, None, None)
    seasonal = {int(r["autumn"]) + 1: (float(r["roni_son"]), float(r["pdo_son"])) for r in csv.DictReader(open(data / "seasonal.csv"))}
    return {"near": near, "as_read": as_read, "by": by, "water": water, "daily": daily, "seasonal": seasonal, "warmings": [D.fromisoformat(r["date"]) for r in csv.DictReader(open(data / "warmings.csv"))]}


def first(w):
    return D(w - 1, 10, 1)


def line(src, gauges, winters):
    """(winter, day from Oct 1) inches, a place's gauges averaged; a day any of them misses is nan. 220 days, to early May."""
    a = np.full((len(gauges), len(winters), 220), np.nan)
    for g, name in enumerate(gauges):
        for i, w in enumerate(winters):
            a[g, i] = [np.nan if (v := src["water"][name].get(first(w) + DAY * k, (None,))[0]) is None else v for k in range(220)]
    return a.mean(0)


def dayline(series, winters):
    return np.array([[series.get(first(w) + DAY * k, np.nan) for k in range(220)] for w in winters])


def at(winters, month, day):
    """Day from Oct 1 of a date in each winter."""
    return np.array([(D(w if month < 7 else w - 1, month, day) - first(w)).days for w in winters])


def total(a, i0, n, spare):
    """Water over n days from day i0 (one a winter), scaled up for at most `spare` missing days; nan if more miss."""
    out = np.full(len(a), np.nan)
    for w, i in enumerate(i0):
        x = a[w, i:i + n]
        k = np.isfinite(x).sum()
        if len(x) == n and k >= n - spare:
            out[w] = max(np.nansum(x), 0) * n / k
    return out


def three(a):
    """Three-day water ending each day, for telling big storms; nan when a day is missing."""
    s = np.full(a.shape, np.nan)
    s[:, 2:] = a[:, 2:] + a[:, 1:-1] + a[:, :-2]
    return np.round(s, 6)               # gauges step by tenths, so many totals sit exactly on the mark


def mark(a, winters):
    """The 3-day water reached by STORMS separate storms a winter, Nov 15 to Apr 15: biggest first, one at least five days from any bigger."""
    s, lo, hi, peaks, n = three(a), at(winters, 11, 15), at(winters, 4, 15), [], 0
    for w in range(len(winters)):
        x = {i: s[w, i] for i in range(lo[w] + 2, hi[w] + 1) if np.isfinite(s[w, i])}
        if len(x) < 0.9 * (hi[w] - lo[w]):
            continue
        n, kept = n + 1, []
        for i in sorted(x, key=lambda i: -x[i]):
            if all(abs(i - j) >= 5 for j in kept):
                kept.append(i)
        peaks += [x[i] for i in kept]
    return sorted(peaks, reverse=True)[STORMS * n - 1], n


def begin(winters):
    """Day from Oct 1 of each start day, by winter."""
    return np.array([at(winters, d.month, d.day) for d in STARTS]).T


def cut(a, i0, n):
    """(winter, start, n) days of a daily line from i0 on; past its end is nan."""
    k = i0[..., None] + np.arange(n)
    return np.where(k < a.shape[1], a[np.arange(len(a))[:, None, None], np.minimum(k, a.shape[1] - 1)], np.nan)


def windows(a, winters, big, lead=A, last=B):
    """For every winter and start day: the window's water, and whether a big storm fell wholly inside it (1, 0)."""
    n = last - lead + 1
    x, s = cut(a, begin(winters) + lead, n), cut(three(a), begin(winters) + lead + 2, n - 2)
    k = np.isfinite(x).sum(-1)
    W = np.where(k >= n - 2, np.nansum(x, -1).clip(0) * n / np.maximum(k, 1), np.nan)
    return W, np.where(np.isfinite(W) & np.isfinite(s).any(-1), (np.nan_to_num(s, nan=-1) >= big).any(-1).astype(float), np.nan)


def back(x, winters, n):
    """The mean of a daily line over the n days up to each start day; nan if a third are missing."""
    v = cut(x, begin(winters) - n + 1, n)
    k = np.isfinite(v).sum(-1)
    return np.where(k > 2 * n / 3, np.nansum(v, -1) / np.maximum(k, 1), np.nan)


def share(W):
    """Root of water as a share of what those dates usually bring, less its average: the root keeps one huge storm from deciding."""
    with np.errstate(invalid="ignore"):
        r = np.sqrt(W / np.nanmean(W, 0))
    return r - np.nanmean(r, 0)


# ---------- the tests: each is x (what was known) and y (what fell), winter by day ----------
def tests(src, sets, winters, lines=None, deal=None):
    """[{signal, place, x: [arrays], y, H, high/low rows}]. For the trial: `lines` is what fell, dealt to other winters by `deal`; what was known keeps its own winter."""
    out, S = [], np.array([src["seasonal"].get(w, (np.nan, np.nan)) for w in winters])
    known = {p: line(src, sets[p], winters) for p in PLACES}
    marks = {p: mark(known[p], winters)[0] for p in PLACES}
    tele = {k: back(dayline(src["daily"][k], winters), winters, 7 if k in ("nao", "pna", "u10") else 1) for k in src["daily"]}
    from_mean = lambda x: x - np.nanmean(x, 0)  # noqa: E731
    enso = from_mean(S[:, 0])
    ok = np.isfinite(enso) & np.isfinite(S[:, 1])
    less = lambda v: from_mean(v) - enso * np.nansum((enso * from_mean(v))[ok & np.isfinite(v)]) / np.nansum((enso ** 2)[ok & np.isfinite(v)])  # noqa: E731
    dec15, mar1, apr16 = at(winters, 12, 15), at(winters, 3, 1), at(winters, 4, 16)
    for p in PLACES:
        a = (lines or known)[p]
        W, H = windows(a, winters, marks[p])
        season = lambda a, i0, i1: np.array([total(a[w:w + 1], i0[w:w + 1], i1[w] - i0[w], int(0.1 * (i1[w] - i0[w])))[0] for w in range(len(winters))])  # noqa: E731, B023
        whole = lambda y: from_mean(y / np.nanmean(y))[:, None]  # noqa: E731
        early, late, rest, so_far = season(a, dec15, mar1), season(a, mar1, apr16), season(a, dec15, apr16), season(known[p], at(winters, 11, 1), dec15)
        inside = {k: np.array([np.nanmean(v) if np.isfinite(v).any() else np.nan for v in H[:, s]])[:, None] for k, s in (("early", slice(0, 62)), ("late", slice(75, 108)), ("rest", slice(0, 108)))}
        for name, x, y, h in (("El Nino, Dec 15 to Feb", enso, early, "early"), ("El Nino, Mar to Apr 15", enso, late, "late"), ("PDO beyond El Nino", less(S[:, 1]), less(rest / np.nanmean(rest)), "rest"), ("Winter so far", from_mean(so_far / np.nanmean(so_far)), rest, "rest")):
            out.append(dict(signal=name, place=p, x=[x[:, None]], y=y[:, None] if name.startswith("PDO") else whole(y), H=inside[h]))
        y = share(W)
        out.append(dict(signal="MJO", place=p, x=[from_mean(tele["rmm1"]), from_mean(tele["rmm2"])], y=y, H=H))
        for name, k in (("NAO", "nao"), ("PNA", "pna"), ("Polar vortex strength", "u10")):
            out.append(dict(signal=name, place=p, x=[from_mean(tele[k])], y=y, H=H))
        out.append(dict(signal="Last 14 days' water", place=p, x=[share(back(known[p], winters, 14).clip(0))], y=y, H=H))
        y42 = windows(a, winters, marks[p], 15, 42)[0]
        y42[[w < 1958 for w in winters]] = np.nan                               # the list of warmings starts in 1958
        y42 = share(y42)
        x, usual = np.zeros(y42.shape), np.nanmean(H, 0)
        after = np.full(H.shape, np.nan)
        for e in src["warmings"]:
            w = e.year + (e.month > 6)
            j = (e - D(w - 1, 12, 1)).days - (w % 4 == 0 and e > D(w, 2, 28))
            if w in winters and 0 <= j < len(STARTS) - 7:
                i = list(winters).index(w)
                x[i, j] = 1
                k = [q for q in range(j, min(j + 15, len(STARTS)))]          # the two-week windows inside days 15 to 42 after it
                after[i, k] = H[i, k] - usual[k]
        out.append(dict(signal="Stratospheric warming", place=p, x=[x], y=y42, H=None, after=after))
        # El Nino and how warm it snows: the temperature of days with 0.1" or more, each counted by its water, Dec 15 to Apr 15
        warm, g = np.full(len(winters), np.nan), src["water"][THERMO[p]]
        for i, w in enumerate(winters):
            v = [q for k in range(dec15[i], apr16[i]) if (q := g.get(first(w) + DAY * k)) and q[0] is not None and q[2] is not None and q[0] >= 0.1]
            if len(v) >= 12:
                warm[i] = sum(q[0] * q[2] for q in v) / sum(q[0] for q in v)
        warm = warm if deal is None else warm[deal]
        out.append(dict(signal="El Nino, storm-day temperature", place=p, x=[enso[:, None]], y=from_mean(warm)[:, None], H=warm[:, None], degrees=True))
    return out, marks


def crossed(t, winters=None):
    """What the test needs of every pairing of one winter's signal with another's water: (signals, winter, winter), and the scale that makes it a correlation."""
    y = np.nan_to_num(t["y"] if winters is None else t["y"][winters] - np.nanmean(t["y"][winters], 0))
    xs = [np.nan_to_num(x if winters is None else x[winters] - np.nanmean(x[winters], 0)) for x in t["x"]]
    if t["signal"] == "Stratospheric warming":
        xs = [x if winters is None else x[winters] for x in t["x"]]
    V = np.array([[(a * b).sum() for b in xs] for a in xs])
    return np.array([x @ y.T for x in xs]), np.linalg.inv(V), (y ** 2).sum()


def fit(c, Vi, yy):
    """Correlation from summed cross products c (signals, tries): signed for one signal, 0 to 1 for the MJO's two."""
    r2 = np.einsum("i...,ij,j...->...", c, Vi, c) / yy
    return np.sqrt(r2) if len(c) > 1 else np.sign(c[0]) * np.sqrt(r2)


def judge(ts, perms=PERMS, seed=SEED):
    """Every test's correlation, its own p, and p after counting all the tests, by dealing whole winters of signals to other winters' water."""
    n = len(ts[0]["y"])
    rng = np.random.default_rng(seed)
    deal = np.array([np.arange(n)] + [rng.permutation(n) for _ in range(perms)])
    R = np.array([fit(np.array([c[deal, np.arange(n)].sum(1) for c in C]), Vi, yy) for C, Vi, yy in map(crossed, ts)])
    size = np.abs(np.round(R, 9))
    order = np.sort(size, 1)
    P = np.array([(perms + 1 - np.searchsorted(o, s, "left")) / (perms + 1) for o, s in zip(order, size)])
    least = P.min(0)
    return R[:, 0], P[:, 0], np.array([(least <= p).mean() for p in P[:, 0]])


def thirds(t):
    """Rows in the signal's high third and low third."""
    v = np.where(np.isfinite(t["H"]), t["x"][0], np.nan)
    lo, hi = np.nanquantile(v, [1 / 3, 2 / 3])
    return v >= hi, v <= lo


def redrawn(t, draw):
    """The MJO's (odds in the high third, odds in the low third) for one drawing of winters. Its two numbers are made one by a fit on the other winters drawn, so the range carries the fit's own luck."""
    x, y, H = np.stack([np.nan_to_num(v) for v in t["x"]]), np.nan_to_num(t["y"]), t["H"]
    if "parts" not in t:
        t["parts"] = np.einsum("iwd,jwd->wij", x, x), np.einsum("iwd,wd->wi", x, y)
    V, c = t["parts"]
    n = np.bincount(draw, minlength=len(y))
    k = np.flatnonzero(n)
    fit = np.linalg.solve(V[draw].sum(0) - n[k, None, None] * V[k], (c[draw].sum(0) - n[k, None] * c[k])[..., None])[..., 0]
    s = np.where(np.isfinite(H[k]) & np.isfinite(t["x"][0][k]), np.einsum("ki,ikd->kd", fit, x[:, k]), np.nan)
    lo, hi = np.nanquantile(np.repeat(s, n[k], 0), [1 / 3, 2 / 3])
    h, w = np.nan_to_num(H[k]), n[k, None]
    return tuple(100 * (h * q * w).sum() / (q * w).sum() for q in (s >= hi, s <= lo))


def shift(t, boots=BOOTS, seed=SEED):
    """(gap, low end, high end, odds in the high third, odds in the low third): points of big-storm odds, high third less low; for a warming, after it less usual. Whole winters redrawn."""
    n, k = len(t["y"]), 1 if t.get("degrees") else 100
    draw = np.vstack([np.arange(n), np.random.default_rng(seed).integers(0, n, (boots, n))])
    if t["H"] is None:
        s, m = np.nansum(t["after"], 1), np.isfinite(t["after"]).sum(1)
        g = 100 * s[draw].sum(1) / np.maximum(m[draw].sum(1), 1)
        return g[0], *np.quantile(g[1:], [0.025, 0.975]), np.nan, np.nan
    if len(t["x"]) > 1:
        g = [redrawn(t, d) for d in draw]
        return g[0][0] - g[0][1], *np.quantile([a - b for a, b in g[1:]], [0.025, 0.975]), *g[0]
    H = np.nan_to_num(t["H"])
    a, b = (np.divide((H * q).sum(1)[draw].sum(1), np.maximum(q.sum(1)[draw].sum(1), 1)) * k for q in thirds(t))
    return a[0] - b[0], *np.quantile((a - b)[1:], [0.025, 0.975]), a[0], b[0]


def halves(t):
    """Does each half of the record point the same way? The MJO: does the direction fitted on one half work in the other?"""
    n = len(t["y"])
    c = [(lambda C, Vi, yy: np.array([np.trace(m) for m in C]))(*crossed(t, h)) for h in (np.arange(n // 2), np.arange(n // 2, n))]
    return bool(c[0] @ c[1] > 0)


def level(t):
    """The same test with a straight line through the years taken out of both sides."""
    n = len(t["y"])
    q = np.arange(n) - (n - 1) / 2
    def flat(v):
        m = np.isfinite(v)
        z = np.where(m, q[:, None], np.nan)
        z = z - np.nanmean(z, 0)
        b = np.nansum(z * v) / np.nansum(z ** 2)
        return v - b * np.nan_to_num(z)
    return dict(t, x=[flat(v) for v in t["x"]] if t["signal"] != "Stratospheric warming" else t["x"], y=flat(t["y"]))


# what the published work expects at these places; +1: more of the signal, more water (or warmer). Sources in PLAN section 36
EXPECT = {("El Nino, Dec 15 to Feb", "Jackson"): -1, ("El Nino, Dec 15 to Feb", "I-70 divide"): -1, ("El Nino, Dec 15 to Feb", "Steamboat"): -1, ("El Nino, Mar to Apr 15", "I-70 divide"): 1,
          ("PDO beyond El Nino", "Jackson"): -1, ("PNA", "Alta"): -1, ("PNA", "Jackson"): -1, ("PNA", "I-70 divide"): -1, ("PNA", "Steamboat"): -1,
          ("El Nino, storm-day temperature", "Jackson"): 1}


def label(t, r, p, every, g, lo, hi, same, flat):
    bar = WARMER if t.get("degrees") else USEFUL
    agree = g > 0 if len(t["x"]) > 1 else g * r > 0             # the odds go the way the water does; for the MJO, the direction fitted on other winters works
    if every < 0.05:
        return "Helps" if abs(g) >= bar and agree and same and flat < 0.05 else "Real but small or uneven"
    if p < 0.05 and same and agree and EXPECT.get((t["signal"], t["place"])) == np.sign(r):
        return "A lean"
    return "No useful help" if -bar < lo and hi < bar else "Not decided"


def reading(ts, perms=PERMS, boots=BOOTS):
    R, P, E = judge(ts, perms)
    flat = judge([level(t) for t in ts], perms)[1] if (E < 0.05).any() else P
    rows = []
    for t, r, p, e, f in zip(ts, R, P, E, flat):
        g = shift(t, boots)
        rows.append(dict(signal=t["signal"], place=t["place"], r=r, p=p, all=e, gap=g[0], lo=g[1], hi=g[2], high=g[3], low=g[4], same=halves(t), label=label(t, r, p, e, *g[:3], halves(t), f)))
    return rows


# ---------- cover and trial ----------
def cover(src):
    for sets, winters, what in ((NEW, MODERN, "mountain gauges"), (OLD, OLDER, "older observers")):
        for p in PLACES:
            a = line(src, sets[p], winters)
            m, n = mark(a, winters)
            W, H = windows(a, winters, m)
            print(f"{what:16} {p:12} big storm {m:.2f}\" in 3 days, {n} winters; windows readable {np.isfinite(W).mean():.0%}; usual water in a window {np.nanmean(W):.2f}\"; a big storm in {np.nanmean(H):.0%} of windows")
    for p in PLACES:
        w = range(1981, 2027)
        a, b = (share(windows(line(src, s[p], w), w, 9)[0]).ravel() for s in (NEW, OLD))
        k = np.isfinite(a) & np.isfinite(b)
        print(f"{p}: older observer against mountain gauge, two-week water, winters 1981 to 2026: correlation {np.corrcoef(a[k], b[k])[0, 1]:.2f}")
    eras = ((1980, 1986), (1987, 1996), (1997, 2007), (2008, 2016), (2017, 2026))
    print(f"\nAlta's water, winters 1987 to 2007, is raised by {src['by']['USC00420072']:.2f}. Is a gauge steady? Its winter water beside its neighbors', winters " + ", ".join(f"{a}-{b}" for a, b in eras))
    for name, v, p in [("Alta as it was read", src["as_read"]["USC00420072"], "Alta"), ("Brighton's observer", src["water"]["USC00427846"], "Alta")] + [(g, src["water"][g], p) for p in PLACES for g in dict.fromkeys(NEW[p] + OLD[p])]:
        r = beside(v, src["near"], p)
        print(f"  {p:12} {name:20} " + "  ".join(f"{np.nanmean([x for w, x in r.items() if a <= w <= b]):.2f}" for a, b in eras))
    g = src["as_read"]["USC00420072"]
    dense = [[v for d, v in g.items() if a <= d.year + (d.month > 9) <= b and (d.month > 10 or d.month < 5) and v[0] and v[1] and v[1] >= 1] for a, b in eras]
    print("  Alta's new snow over its water, days of 1\" or more: " + "  ".join(f"{sum(v[1] for v in q) / sum(v[0] for v in q):.1f}" for q in dense) + "\n")
    t, _ = tests(src, NEW, MODERN)
    for q in t:
        if q["place"] == "Alta":
            print(f"{q['signal']:28} winters with the signal and the water: {(np.isfinite(q['x'][0]) & np.isfinite(q['y'])).any(1).sum()}" + (f"; warmings {int(q['x'][0].sum())}" if q["H"] is None else ""))


def scrambled(job):
    """One planted fault, many tries (see trial)."""
    src, what, b, tries, seed = job
    rng = np.random.default_rng(seed)
    base, n = {p: line(src, NEW[p], MODERN) for p in PLACES}, len(MODERN)
    x = 0
    if what == "PNA":
        lag = np.zeros((n, 220))
        week = np.apply_along_axis(lambda v: np.convolve(v, np.ones(7) / 7)[:220], 1, np.nan_to_num(dayline(src["daily"]["pna"], MODERN)))
        lag[:, 21:] = week[:, :-21]                       # a window's middle is 21 days after the last day known
        x = lag / lag[:, 60:200].std()
    elif what == "El Nino":
        r = np.array([src["seasonal"][w][0] for w in MODERN])
        x = ((r - r.mean()) / r.std())[:, None]
    count, gaps, past = {}, [], 0
    for _ in range(tries):
        deal = rng.permutation(n)
        rows = [r for r in reading(tests(src, NEW, MODERN, {p: base[p][deal] * np.exp(b * x) for p in PLACES}, deal)[0], 1500, 300) if what == "nothing" or r["signal"].startswith({"PNA": "PNA", "El Nino": "El Nino, Dec"}[what])]
        for r in rows:
            count[r["label"]] = count.get(r["label"], 0) + 1
        gaps += [abs(r["gap"]) if what == "nothing" else r["gap"] for r in rows if "temp" not in r["signal"]]
        past += any(r["all"] < 0.05 for r in rows)
    k = sum(count.values())
    return (f"planted {what} {b}: gap {np.mean(gaps):+.0f} points on average{' (size only)' if what == 'nothing' else ''}; something past the line that counts all tests in {past / tries:.0%} of {tries} tries; "
            "a place's label: " + ", ".join(f"{a} {c / k:.1%}" for a, c in sorted(count.items())))


def trial(src, tries):
    """The winters of what fell are dealt at random before anything is read, so no true pairing is seen. Planted: every place's daily water is raised or cut by exp(b x), x the signal in its own standard deviations."""
    jobs = [(src, "nothing", 0, tries, s) for s in (1, 2)] + [(src, w, b, tries, 3) for w in ("PNA", "El Nino") for b in (0.15, 0.3, 0.45)]
    with ProcessPoolExecutor() as pool:
        for r in pool.map(scrambled, jobs):
            print(r, flush=True)


# ---------- the reading ----------
def table(rows, say):
    say("| Signal | Place | Correlation | p alone | p, all tests counted | Big-storm odds, high / low third | Gap (95% range) | Halves agree | Label |\n|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        odds = "" if np.isnan(r["high"]) else f"{r['high']:.0f} / {r['low']:.0f}" if "temp" not in r["signal"] else f"{r['high']:.1f} / {r['low']:.1f} F"
        d = 1 if "temp" in r["signal"] else 0
        say(f"| {r['signal']} | {r['place']} | {r['r']:+.2f} | {r['p']:.3f} | {r['all']:.2f} | {odds} | {r['gap']:+.{d}f} ({r['lo']:+.{d}f} to {r['hi']:+.{d}f}) | {'yes' if r['same'] else 'no'} | {r['label']} |")


def together(ts, say):
    """Each signal's gap averaged over the four places, whole winters redrawn alike in all of them. A description: a signal that helps one place and hurts another averages out."""
    say("\n| Signal, the four places averaged | Gap (95% range) |\n|---|---|")
    draw = np.vstack([np.arange(len(MODERN)), np.random.default_rng(SEED).integers(0, len(MODERN), (BOOTS, len(MODERN)))])
    for name in dict.fromkeys(t["signal"] for t in ts if not t.get("degrees")):
        g = []
        for t in (t for t in ts if t["signal"] == name):
            if t["H"] is None:
                a, m = np.nansum(t["after"], 1), np.isfinite(t["after"]).sum(1)
                g.append(100 * a[draw].sum(1) / np.maximum(m[draw].sum(1), 1))
            elif len(t["x"]) > 1:
                g.append(np.array([a - b for a, b in (redrawn(t, d) for d in draw)]))
            else:
                hi, lo = ((np.nan_to_num(t["H"]) * q).sum(1)[draw].sum(1) / np.maximum(q.sum(1)[draw].sum(1), 1) for q in thirds(t))
                g.append(100 * (hi - lo))
        g = np.mean(g, 0)
        say(f"| {name} | {g[0]:+.0f} ({np.quantile(g[1:], 0.025):+.0f} to {np.quantile(g[1:], 0.975):+.0f}) |")


def longer(new, old, say):
    """The autumn signals on all 76 winters, each set beside its own gauge's usual: the most the record can say about them. Read after, and never instead of, the check on the older winters alone."""
    say("\n## The autumn signals on all 76 winters, 1950-51 to 2025-26\n\n| Signal | Place | Correlation | p alone | High / low third (odds, or F) | Gap (95% range) | Reads |\n|---|---|---|---|---|---|---|")
    ts = []
    for a in new:
        if a["y"].shape[1] == 1:
            b = next(t for t in old if (t["signal"], t["place"]) == (a["signal"], a["place"]))
            level_up = np.nanmean(a["H"]) - np.nanmean(b["H"])         # a valley gauge's odds and warmth, set to the mountain gauge's average
            ts.append(dict(a, x=[np.vstack([b["x"][0], a["x"][0]])], y=np.vstack([b["y"], a["y"]]), H=np.vstack([b["H"] + level_up, a["H"]])))
    R, P, _ = judge(ts)
    for t, r, p in zip(ts, R, P):
        g, bar, d = shift(t), WARMER if t.get("degrees") else USEFUL, 1 if t.get("degrees") else 0
        say(f"| {t['signal']} | {t['place']} | {r:+.2f} | {p:.3f} | {g[3]:.{d}f} / {g[4]:.{d}f} | {g[0]:+.{d}f} ({g[1]:+.{d}f} to {g[2]:+.{d}f}) | {'no useful help' if -bar < g[1] and g[2] < bar else 'a useful gap is not ruled out'} |")


def hindsight(src, say):
    """If the window's own PNA or NAO had been known: the same gap, and how much of it the last week's value gives away."""
    say("\n## If the pattern over the window itself had been known (description: nobody has this in advance)\n\n| Pattern over days 15 to 28 | Place | Correlation with water | Gap (95% range) |\n|---|---|---|---|")
    n, own = B - A + 1, []
    for k, name in (("pna", "PNA"), ("nao", "NAO")):
        v = dayline(src["daily"][k], MODERN)
        ahead = np.nanmean(cut(v, begin(MODERN) + A, n), -1)
        x, week = ahead - np.nanmean(ahead, 0), back(v, MODERN, 7)
        week = week - np.nanmean(week, 0)
        own.append(f"{name} {(x * week).sum() / np.sqrt((x ** 2).sum() * (week ** 2).sum()):.2f}")
        for p in PLACES:
            a = line(src, NEW[p], MODERN)
            W, H = windows(a, MODERN, mark(a, MODERN)[0])
            t = dict(signal=name, place=p, x=[x], y=share(W), H=H)
            C, Vi, yy = crossed(t)
            g = shift(t)
            say(f"| {name} | {p} | {fit(np.array([np.trace(C[0])]), Vi, yy):+.2f} | {g[0]:+.0f} ({g[1]:+.0f} to {g[2]:+.0f}) |")
    say("\nHow well the last week's value matches the one 15 to 28 days on (correlation): " + ", ".join(own) + ".")


def usual(src, say):
    """What to expect with no signal at all: the odds of a big storm in a two-week window, by month."""
    say("\n## A big storm in any two weeks, no signal\n\n| Place | Big storm, water in 3 days | Window starting Dec 16-31 | January | February | March to Apr 2 |\n|---|---|---|---|---|---|")
    for p in PLACES:
        a = line(src, NEW[p], MODERN)
        m, _ = mark(a, MODERN)
        H = windows(a, MODERN, m)[1]
        month = np.array([(d + DAY * A).month for d in STARTS])
        say(f"| {p} | {m:.1f}\" | " + " | ".join(f"{100 * np.nanmean(H[:, month == k]):.0f}%" for k in (12, 1, 2)) + f" | {100 * np.nanmean(H[:, (month == 3) | (month == 4)]):.0f}% |")


def strong(src, say):
    """Every strong and moderate El Nino since 1950-51, against the usual of its own gauge."""
    say(f"\n## El Nino winters one by one (description, no test)\n\nStrong: autumn RONI {STRONG} or more; then 1.0 to {STRONG}. Water as a share of the same gauge's usual, the big storms from Jan 1 to Apr 15, and how warm it snowed at Alta.\n")
    say("| Winter | RONI | PDO | " + " | ".join(f"{p}: Dec 15-Feb / Mar 1-Apr 15 / big storms from Jan 1" for p in PLACES) + " | Alta snow from Dec 15, share of usual | Alta storm days, F |\n|" + "---|" * (len(PLACES) + 5))
    got, S = {}, src["seasonal"]
    for sets, winters in ((OLD, OLDER), (NEW, MODERN)):
        d15, j1, m1, a16 = (at(winters, *x) for x in ((12, 15), (1, 1), (3, 1), (4, 16)))
        for p in PLACES:
            a = line(src, sets[p], winters)
            m, s = mark(a, winters)[0], three(a)
            e, l, r = (np.array([total(a[w:w + 1], i[w:w + 1], k[w] - i[w], int(0.1 * (k[w] - i[w])))[0] for w in range(len(winters))]) for i, k in ((d15, m1), (m1, a16), (j1, a16)))
            for i, w in enumerate(winters):
                for k in np.argsort(-np.nan_to_num(s[i, j1[i] + 2:a16[i]]), kind="stable"):
                    if np.nan_to_num(s[i, j1[i] + 2 + k]) < m:
                        break
                    got.setdefault((w, p, "peaks"), [])
                    if all(abs(k - q) >= 5 for q in got[w, p, "peaks"]):
                        got[w, p, "peaks"].append(k)
                got[w, p] = (e[i] / np.nanmean(e), l[i] / np.nanmean(l), len(got.get((w, p, "peaks"), [])), r[i] / np.nanmean(r))
        g, snow, rat = src["water"]["USC00420072"], [], []
        for i, w in enumerate(winters):
            v = [g.get(first(w) + DAY * k, (None, None, None)) for k in range(d15[i], a16[i])]
            n = [q[1] for q in v if q[1] is not None]
            both = [q for q in v if q[0] is not None and q[2] is not None and q[0] >= 0.1]
            snow.append(sum(n) * len(v) / len(n) if len(n) >= 0.9 * len(v) else np.nan)
            rat.append(sum(q[0] * q[2] for q in both) / sum(q[0] for q in both) if len(both) >= 12 else np.nan)
        for i, w in enumerate(winters):
            got[w, "snow"] = snow[i] / np.nanmean(snow), rat[i]
    every = [w for w in (*OLDER, *MODERN) if w in S]
    pc = lambda v: "–" if np.isnan(v) else f"{100 * v:.0f}%"  # noqa: E731
    rng = np.random.default_rng(SEED)
    for name, pick in (("Strong", [w for w in every if S[w][0] >= STRONG]), ("Moderate", [w for w in every if 1 <= S[w][0] < STRONG])):
        for w in pick:
            say(f"| {w - 1}-{w % 100:02d} | {S[w][0]:+.1f} | {S[w][1]:+.1f} | " + " | ".join(f"{pc(got[w, p][0])} / {pc(got[w, p][1])} / {got[w, p][2]}" for p in PLACES) + f" | {pc(got[w, 'snow'][0])} | {got[w, 'snow'][1]:.1f} |")
        cells = []
        for p in PLACES:
            v = np.array([[got[w, p][k] for k in range(3)] for w in every])
            mine = np.isin(every, pick)
            m, u = np.nanmean(v[mine], 0), np.nanmean(v, 0)
            rnd = np.array([np.nanmean(v[rng.choice(len(every), mine.sum(), replace=False)], 0) for _ in range(4000)])
            odd = (np.abs(rnd - u) >= np.abs(m - u) - 1e-9).mean(0)
            cells.append(f"{pc(m[0])} ({100 * odd[0]:.0f}%) / {pc(m[1])} ({100 * odd[1]:.0f}%) / {m[2]:.1f} against {u[2]:.1f} ({100 * odd[2]:.0f}%)")
        say(f"| **{name}, average of {len(pick)}** (in brackets: how often that many random winters land as far from usual) | | | " + " | ".join(cells) + f" | {pc(np.nanmean([got[w, 'snow'][0] for w in pick]))} | {np.nanmean([got[w, 'snow'][1] for w in pick]):.1f}, all winters {np.nanmean([got[w, 'snow'][1] for w in every]):.1f} |")


def now(src):
    """Beside the reading, descriptions only: this winter's water so far, the strong El Ninos by month, how many big storms a winter has left, and the odds of one inside given dates."""
    S, last = src["seasonal"], {}
    years = range(MODERN[0], MODERN[-1] + 2)
    for p in PLACES:
        a = line(src, NEW[p], years)
        end = int(np.flatnonzero(np.isfinite(a[-1])).max(initial=0))
        day, cells = first(years[-1]) + DAY * end, []
        for m, d in ((10, 1), (11, 1), (12, 15)):
            i = at(years, m, d)
            if end + 1 - i[-1] > 6:
                v = total(a, i, end + 1 - i[-1], 2)
                cells.append(f"since {D(2000, m, d):%b %-d} {100 * v[-1] / np.nanmean(v[:-1]):.0f}%")
        print(f"{p}, this winter through {day:%b %-d}, share of usual: " + ", ".join(cells))
    for p in PLACES:
        for name, (m, d), (m1, d1) in (("January", (1, 1), (2, 1)), ("February", (2, 1), (3, 1)), ("March", (3, 1), (4, 1)), ("January to March", (1, 1), (4, 1))):
            for sets, winters in ((OLD, OLDER), (NEW, MODERN)):
                a, i, k = line(src, sets[p], winters), at(winters, m, d), at(winters, m1, d1)
                v = np.array([total(a[w:w + 1], i[w:w + 1], k[w] - i[w], 3)[0] for w in range(len(winters))])
                last.update(zip(winters, v / np.nanmean(v)))
            pick = [w for w in last if S.get(w, (0,))[0] >= STRONG and w <= MODERN[-1]]
            print(f"{p}, {name}, strong El Ninos {', '.join(str(w) for w in pick)}: " + ", ".join(f"{100 * last[w]:.0f}" for w in pick) + f"; average {100 * np.nanmean([last[w] for w in pick]):.0f}% of usual")
    for p in PLACES:
        a = line(src, NEW[p], MODERN)
        big, s, cells = mark(a, MODERN)[0], three(a), []
        for x, y in (((1, 3), (1, 19)), ((2, 3), (2, 11)), ((2, 12), (2, 21)), ((2, 22), (3, 14)), ((3, 15), (4, 15))):
            i, k = at(MODERN, *x), at(MODERN, *y)
            v = [s[w, i[w] + 2:k[w] + 1] for w in range(len(MODERN))]
            v = [np.nanmax(q) >= big for q in v if np.isfinite(q).mean() >= 0.8]
            cells.append(f"{D(2000, *x):%b %-d} to {D(2000, *y):%b %-d} {100 * np.mean(v):.0f}%")
        left = []
        for w, (i, k) in enumerate(zip(at(MODERN, 1, 1), at(MODERN, 4, 16))):
            if np.isfinite(s[w, i + 2:k]).mean() < 0.8:
                continue
            kept = []
            for q in np.argsort(-np.nan_to_num(s[w, i + 2:k]), kind="stable"):
                if np.nan_to_num(s[w, i + 2 + q]) >= big and all(abs(q - z) >= 5 for z in kept):
                    kept.append(q)
            left.append(len(kept))
        left = np.array(left)
        print(f"{p}: a big storm wholly inside " + ", ".join(cells) + f"; from Jan 1 to Apr 15 {left.mean():.1f} a winter, two or more in {100 * (left > 1).mean():.0f}% of {len(left)} winters, none in {(left == 0).sum()}")
        H, r = windows(a, MODERN, big)[1][:, :62], np.array([S[w][0] for w in MODERN])
        print(f"{p}: big-storm odds, windows starting Dec 16 to Feb 15: all winters {100 * np.nanmean(H):.0f}%, El Nino (RONI 0.5 or more, {(r >= 0.5).sum()}) {100 * np.nanmean(H[r >= 0.5]):.0f}%, La Nina ({(r <= -0.5).sum()}) {100 * np.nanmean(H[r <= -0.5]):.0f}%, in between {100 * np.nanmean(H[np.abs(r) < 0.5]):.0f}%")


def read(src, out):
    text = []
    say = lambda s: (print(s), text.append(s))  # noqa: E731
    say("# Very long range signals against storms: the reading (generated by research/longrange.py, rules in research/PLAN.md section 36)\n")
    ts, marks = tests(src, NEW, MODERN)
    rows = reading(ts)
    say(f"Winters 1979-80 to 2025-26. {len(rows)} tests. The odds are of a storm of the place's big size inside a two-week window.\n")
    table(rows, say)
    together(ts, say)
    again = {(r["signal"], r["place"]) for r in rows if r["label"] in ("Helps", "Real but small or uneven", "A lean")}
    say("\n## The older winters, 1950-51 to 1978-79, read only for what passed or leaned\n")
    older = tests(src, OLD, OLDER)[0]
    if again:
        old = [t for t in older if (t["signal"], t["place"]) in again and all(np.isfinite(x).any(1).sum() >= 20 for x in t["x"])]
        if old:
            R, P, _ = judge(old)
            for t, r, p in zip(old, R, P):
                was = next(q for q in rows if (q["signal"], q["place"]) == (t["signal"], t["place"]))
                say(f"- {t['signal']}, {t['place']}: correlation {r:+.2f} (was {was['r']:+.2f}), p {p:.3f}: **{'held' if r * was['r'] > 0 and p < 0.20 else 'not confirmed'}**")
        for s, p in sorted(again - {(t["signal"], t["place"]) for t in old}):
            say(f"- {s}, {p}: no older record of the signal.")
    else:
        say("Nothing passed or leaned, so they were not read for a test.")
    longer(ts, older, say)
    hindsight(src, say)
    usual(src, say)
    strong(src, say)
    out.write_text("\n".join(text) + "\n")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("fetch", "cover", "trial", "read", "now") or (a[0] == "read" and "--reviewed" not in a):
        sys.exit(__doc__)
    if a[0] == "fetch":
        fetch(pathlib.Path(a[1]))
    else:
        s = load(pathlib.Path(a[1]))
        {"cover": lambda: cover(s), "now": lambda: now(s), "trial": lambda: trial(s, int(a[2])), "read": lambda: read(s, pathlib.Path(a[2]))}[a[0]]()
