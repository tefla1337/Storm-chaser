#!/usr/bin/env python3
"""Which past storms skied best at Alta/Snowbird and Jackson, and could we have known? Rules: research/PLAN.md section 34. One-off.

Usage (WORK holds what `pull` saved, or a checkout of research-data's storm-ski/):
    storm_ski.py pull   WORK WINTER...     GEFS control runs (NOAA, about 27 MB a run) and Salt Lake City's balloons, winters named by the year they start
    storm_ski.py audit  WORK               clocks, gaps, the model against the balloon: no storm, no day score
    storm_ski.py sample WORK UAC_DIR       the 150 days' words, no numbers, in WORK/words.csv
    storm_ski.py words  WORK --reviewed    does the day measure match how it rode? read before anything below
    storm_ski.py rest   WORK UAC_DIR       the same for every fresh day the sample left, in WORK/rest_words.csv
    storm_ski.py lead   WORK --reviewed    "cold and calm" 4 or 5 days out against rest_ratings.csv
    storm_ski.py both   WORK --reviewed    Jackson's way of making the checks against Alta's, on Alta's days
    storm_ski.py storms WORK --reviewed    questions 1 to 3
    storm_ski.py ahead  WORK --reviewed    questions 4 to 6
    storm_ski.py flag   WORK               that test's flag for every ski day, in WORK/cold_calm.csv, and the storms split by it
    storm_ski.py jwords WORK REPORTS BULLETINS   section 47: Jackson's fresh days' words, from the avalanche center's field reports and bulletins
    storm_ski.py jackson WORK --reviewed   section 47: "cold and calm" and the day measure against jackson_ratings.csv
    storm_ski.py openings WORK             when Mineral Basin opened on the storm days, from Snowbird's alert posts
    storm_ski.py after  WORK --reviewed    asked after the look, leads only: other lines, chance, flags against how the storm skied, bigger or better

WORK files (raob and gefs as folders of `pull`'s small files, or packed as raob.csv.gz and gefs.csv.gz): alta.csv (branch climo, Collins, 4 am to 4 am, named by its first day), rb_daily.csv (Rendezvous Bowl; else the one in ../rendezvous-bowl), snotel.json (766 and 689, daily), raob/, gefs/, closed.csv.
A ski day is a date; its morning report ends at about 4 am that day. 700 mb winds in knots, temperatures in C. Needs numpy; pull needs pygrib and requests.
"""
import collections
import csv
import datetime as dt
import functools
import gzip
import html
import io
import json
import pathlib
import random
import re
import sys
import time

import numpy as np

D1, H = dt.timedelta(1), dt.timedelta(hours=1)
KT = 1.94384
PTS = {"CLN": (40.5763, -111.6383), "JHRV": (43.5965, -110.8691), "CABTP": (39.8019, -105.7839), "SCEC2": (39.48, -106.15), "STORM": (40.4551, -106.7443)}
AIR, WET = [6, 12, 18, 24, 30, 36, 42, 48] + list(range(60, 241, 12)), list(range(6, 241, 6))
REF, OPS = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast", "https://noaa-gefs-pds.s3.amazonaws.com"
FRESH, FRESH2, LAYER, RATIO, DENSER, WIND, COLD, WARM, STORM = 6, 10, 3, 11, .8, 25, -3, -7.5, 20
LEADS = ((2, 3), (4, 5), (6, 7))
CHECKS = ("Fresh", "Light", "Calm", "Stays cold")
# Sentences on how the snow rides or its surface; out go those on avalanches, on the weather to come and on wind or temperature readings.
SURFACE = re.compile(r"\b(rid(e|es|ing|able)|ski(ing|ed|able)|turn(s|ing)|powder|pow|crusts?|crusty|surfaces?|breakable|supportable|cold ?smoke|creamy|dense|density|densities|fluff\w*|bottomless|sastrugi|"
                     r"wind[- ]?(damaged|affected|board\w*|blown|hammered|jacked|buffed|packed|press\w*|crust\w*|ravaged|scoured|worked|beaten)|dust|graupel|trail ?breaking|soft|heavy)\b", re.I)
NOT = re.compile(r"trigger|avalanche|slid(e|es|ing)|sluff|slab|weak|facet|danger|cornice|collaps|crack|stabil|buried|persist|mph|temps?\b|temperature|degrees|\bwinds (are|were|will|have|picked|remain)|"
                 r"expect|forecast|will |should|tonight|tomorrow|inches|expected|class|course|sponsor|donat|ticket", re.I)

def winter(d):
    return d.year if d.month > 7 else d.year - 1


def season(d):
    return (d.month, d.day) >= (11, 15) or (d.month, d.day) <= (4, 15)


# ---- pull ----
_s = None


def get(u, rng=None):
    global _s
    import requests
    _s = _s or requests.Session()
    for k in range(5):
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


def at(msg):
    """The four grid points round each place, weighted by distance."""
    import pygrib
    g = pygrib.fromstring(msg)
    v, la1, lo1, dx = g.values, g["latitudeOfFirstGridPointInDegrees"], g["longitudeOfFirstGridPointInDegrees"], g["iDirectionIncrementInDegrees"]
    out = []
    for la, lo in PTS.values():
        y, x = (la1 - la) / dx, ((lo % 360) - lo1) / dx
        i, j = int(y), int(x)
        a, b = y - i, x - j
        out.append((1 - a) * ((1 - b) * v[i, j] + b * v[i, j + 1]) + a * ((1 - b) * v[i + 1, j] + b * v[i + 1, j + 1]))
    return out


def wanted(day):
    """[(kind, hour, url, byte range)] of one run: 700 mb t, u, v at AIR and 6 h water at WET. The 2000-2019 reforecast, then the live runs of the same version."""
    files = ([(k, f"{REF}/{day:%Y}/{day:%Y%m%d}00/c00/Days%3A1-10/{f}_{day:%Y%m%d}00_c00.grib2") for k, f in
              (("t", "tmp_pres_abv700mb"), ("u", "ugrd_pres_abv700mb"), ("v", "vgrd_pres_abv700mb"), ("p", "apcp_sfc"))] if day.year < 2020
             else [("", f"{OPS}/gefs.{day:%Y%m%d}/00/atmos/pgrb2ap5/gec00.t00z.pgrb2a.0p50.f{h:03d}") for h in WET])
    names, out = {("TMP", "700 mb"): "t", ("UGRD", "700 mb"): "u", ("VGRD", "700 mb"): "v", ("APCP", "surface"): "p"}, []
    for only, u in files:
        x = get(u + ".idx")
        rows = [r.split(":") for r in x.decode().strip().splitlines()] if x else []
        for n, r in enumerate(rows):
            k, m = names.get((r[3], r[4])), re.fullmatch(r"(?:(\d+)-)?(\d+) hour (?:acc )?fcst", r[5])
            if k and m and only in ("", k) and ((k == "p" and m[1] and int(m[2]) - int(m[1]) == 6) or (k != "p" and not m[1] and int(m[2]) in AIR)):
                out.append((k, int(m[2]), u, (int(r[1]), int(rows[n + 1][1]) - 1 if n + 1 < len(rows) else "")))
    return out


def one_run(job):
    from concurrent.futures import ThreadPoolExecutor
    out, day = job
    f = out / f"{day}.csv"
    if f.exists():
        return
    want = wanted(day)
    with ThreadPoolExecutor(8) as ex:
        got = list(ex.map(lambda j: get(j[2], j[3]), want))
    rows = [[day, k, h] + [f"{x - 273.15 if k == 't' else x:.2f}" for x in at(m)] for (k, h, _, _), m in zip(want, got) if m]
    if len(rows) < .9 * (3 * len(AIR) + len(WET)):
        return print(day, "short:", len(rows), flush=True)
    with open(f, "w", newline="") as o:
        w = csv.writer(o)
        w.writerow(["run", "kind", "hour", *PTS])
        w.writerows(rows)


def pull(work, winters):
    from concurrent.futures import ProcessPoolExecutor
    for x in ("gefs", "raob"):
        (work / x).mkdir(exist_ok=True)
    for y in winters:
        for m in (11, 12, 1, 2, 3, 4):
            a = dt.date(y + (m < 8), m, 1)
            f, b = work / "raob" / f"{a:%Y%m}.csv", (a + dt.timedelta(32)).replace(day=2)
            if not f.exists() and (x := get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?station=KSLC&sts={a}T00:00:00Z&ets={b}T00:00:00Z")):
                rows = [r for r in csv.DictReader(io.StringIO(x.decode())) if r["pressure_mb"] != "M" and 600 <= float(r["pressure_mb"]) <= 760]
                with open(f, "w", newline="") as o:
                    w = csv.DictWriter(o, rows[0])
                    w.writeheader()
                    w.writerows(rows)
                time.sleep(2)
    jobs = [(work / "gefs", dt.date(y, 11, 10) + dt.timedelta(k)) for y in winters for k in range(0, (dt.date(y + 1, 4, 18) - dt.date(y, 11, 10)).days + 1, 2)]
    with ProcessPoolExecutor(4) as ex:
        list(ex.map(one_run, jobs))


# ---- what happened ----
def saved(work, name):
    """Every row of WORK/name.csv.gz, else of the files in WORK/name."""
    if (work / f"{name}.csv.gz").exists():
        with gzip.open(work / f"{name}.csv.gz", "rt", newline="") as o:
            yield from csv.DictReader(o)
        return
    for f in sorted((work / name).glob("*.csv")):
        with open(f, newline="") as o:
            yield from csv.DictReader(o)


def load_snow(work):
    """{place: {ski day: (snow, water or nan)}}: what the morning report of that day holds."""
    with open(work / "alta.csv") as f:
        stake = {dt.date.fromisoformat(r["date"]) + D1: (float(r["new_snow"] or 0), float(r["new_water"] or 0)) for r in csv.DictReader(f)}
    gauge = prec(work, "766:UT:SNTL")
    d = min(stake)
    while d <= max(stake):
        if d not in stake and d - D1 in gauge and d - 2 * D1 in gauge and gauge[d - D1] - gauge[d - 2 * D1] < .1 - 1e-9:
            stake[d] = (0., 0.)
        d += D1
    f = work / "rb_daily.csv"
    with open(f if f.exists() else work.resolve().parent / "rendezvous-bowl" / "rb_daily.csv") as f:
        bowl = {dt.date.fromisoformat(r["date"]): (float(r["bowl_in"]), np.nan) for r in csv.DictReader(f) if r["bowl_in"]}
    return {"CLN": stake, "JHRV": bowl}


def prec(work, station):
    """{date: inches of water since Oct 1, at the end of that date}: `audit` shows it, a morning report matches the gain over the date before best."""
    for s in json.loads((work / "snotel.json").read_text()):
        if s["stationTriplet"] == station:
            for e in s["data"]:
                if e["stationElement"]["elementCode"] == "PREC":
                    return {dt.date.fromisoformat(v["date"]): v["value"] for v in e["values"] if v.get("value") is not None}


def balloons(work):
    """{UTC time: (t, speed)} at 700 mb, straight lines in log pressure between the levels either side."""
    by, out = collections.defaultdict(set), {}
    for r in saved(work, "raob"):
        by[r["validUTC"][:13]].add((r["pressure_mb"], r["tmpc"], r["drct"], r["speed_kts"]))
    for k, q in by.items():
        q, v = sorted(q, key=lambda r: float(r[0])), []
        for cols in ((1,), (2, 3)):
            z = [r for r in q if all(r[c] != "M" for c in cols)]
            p = np.log([float(r[0]) for r in z])
            if not len(z) or p[0] > np.log(700) or p[-1] < np.log(700):
                v.append(np.nan)
            elif cols == (1,):
                v.append(np.interp(np.log(700), p, [float(r[1]) for r in z]))
            else:
                a, w = np.radians([float(r[2]) for r in z]), np.array([float(r[3]) for r in z])
                v.append(np.hypot(*(np.interp(np.log(700), p, w * g(a)) for g in (np.sin, np.cos))))
        if k[-2:] in ("00", "12"):
            out[dt.datetime.strptime(k, "%Y-%m-%d %H")] = tuple(v)
    return out


@functools.lru_cache(None)
def load_runs(work):
    """{place: {run date: {"t" or "w" or "p": {hour: value}}}}"""
    out, at_ = {p: {} for p in PTS}, collections.defaultdict(lambda: collections.defaultdict(dict))
    for r in saved(work, "gefs"):
        for p in PTS:
            at_[r["run"]][p, r["kind"]][int(r["hour"])] = float(r[p])
    for day, x in sorted(at_.items()):
        for p in PTS:
            u, v = x[p, "u"], x[p, "v"]
            out[p][dt.date.fromisoformat(day)] = {"t": x[p, "t"], "w": {h: KT * np.hypot(u[h], v[h]) for h in u if h in v}, "p": x[p, "p"]}
    return out


def latest(runs, t):
    """(t, speed) at a UTC hour from the latest 00z run before it, within 48 hours."""
    for back in range(3):
        d = t.date() - back * D1
        h = (t - dt.datetime(d.year, d.month, d.day)) // H
        if 0 < h <= 48 and d in runs and h in runs[d]["t"] and h in runs[d]["w"]:
            return runs[d]["t"][h], runs[d]["w"][h]
    return np.nan, np.nan


def utc(d, hour):
    return dt.datetime(d.year, d.month, d.day, hour)


def checks(snow, air, D, by_temp=False):
    """The four checks of ski day D, None where a needed number is missing. air(t) gives (t, speed) at 700 mb. by_temp: Light from temperature, the Bowl's way."""
    a, b, c = (snow.get(D - k * D1) for k in range(3))
    if a is None or b is None:
        return None
    at5 = [air(utc(D, 0)), air(utc(D, 12)), air(utc(D + D1, 0))]
    speed = [x[1] for x in at5 if not np.isnan(x[1])]
    pm = at5[2][0] if not np.isnan(at5[2][0]) else np.mean([at5[1][0], air(utc(D + D1, 12))[0]])
    top, below, day = (a, b, D) if a[0] >= LAYER else (b, c, D - D1)
    if by_temp:
        t = np.array([air(utc(day - D1, 12))[0], air(utc(day, 0))[0], air(utc(day, 12))[0]])
        light = None if np.isnan(t).all() else bool(np.nanmean(t) <= WARM)
    else:
        r = top[0] / max(top[1], .01)
        light = r >= RATIO and not (top[0] >= LAYER and below and below[0] >= LAYER and r < DENSER * below[0] / max(below[1], .01))
    long = [x[1] for x in [air(utc(D - D1, 12))] + at5 if not np.isnan(x[1])]
    out = {"Fresh": a[0] >= FRESH or a[0] + b[0] >= FRESH2, "Light": light, "Calm": None if len(speed) < 2 else bool(np.mean(speed) < WIND),
           "Stays cold": None if np.isnan(pm) else bool(pm <= COLD), "calm, old window": None if len(long) < 3 else bool(np.mean(long) < WIND)}
    out["n1"], out["n2"], out["ratio"], out["kt"], out["pm"] = a[0], b[0], top[0] / max(top[1], .01) if not np.isnan(top[1]) else np.nan, np.mean(speed) if speed else np.nan, pm
    vals = [out[k] for k in CHECKS]
    out["good"] = False if False in vals else None if None in vals else True
    return out


def storms(snow):
    """[(first ski day, snow)] by winter: the three snowiest mornings in a row, 20"+, from the largest down, five days apart; ties to the later."""
    out = []
    for y in sorted({winter(d) for d in snow}):
        c = []
        d = dt.date(y, 11, 15)
        while d + 2 * D1 <= dt.date(y + 1, 4, 15):
            v = [snow.get(d + k * D1) for k in range(3)]
            if None not in v and (s := sum(x[0] for x in v)) >= STORM - 1e-9:
                c.append((round(s, 2), d))
            d += D1
        kept = []
        for s, d in sorted(c, reverse=True):
            if all(abs((d - k).days) >= 5 for k, _ in kept):
                kept.append((d, s))
        out += sorted(kept)
    return out


class Place:
    def __init__(self, work, name):
        self.name, self.snow, self.runs = name, load_snow(work)[name], load_runs(work)[name]
        b = balloons(work) if name == "CLN" else None
        self.air = (lambda t: b.get(t, (np.nan, np.nan))) if b else (lambda t: latest(self.runs, t))
        self.model = lambda t: latest(self.runs, t)

    @functools.lru_cache(None)
    def day(self, D):
        return checks(self.snow, self.air, D, self.name == "JHRV")


def pct(a, b):
    return f"{a} of {b} ({a / b:.0%})" if b else "0 of 0"


def audit(work):
    """Clocks, gaps and the model against the balloon. No storm, no day score."""
    snow = load_snow(work)
    for p, st in (("CLN", "766:UT:SNTL"), ("JHRV", "689:WY:SNTL")):
        g = prec(work, st)
        for lag in range(-2, 3):
            x = [(s[0], g[d + lag * D1] - g[d + (lag - 1) * D1]) for d, s in snow[p].items() if season(d) and d.year > 2004 and d + lag * D1 in g and d + (lag - 1) * D1 in g]
            print(f"{p}: morning report of day d against the gauge's gain over date d{lag:+d}: r {np.corrcoef(np.array(x).T)[0, 1]:.2f} ({len(x)} days)")
        n = collections.Counter(winter(d) for d in snow[p] if season(d) and winter(d) >= 2004)
        print(f"{p}: season days known by winter {dict(sorted(n.items()))}")
    b, r = balloons(work), load_runs(work)["CLN"]
    x = np.array([(*b[t], *m) for t in b if season(t.date()) and not np.isnan(b[t]).any() and not np.isnan((m := latest(r, t))).any()])
    print(f"balloon against the model's first 48 h at Alta, {len(x)} times: t {np.mean(x[:, 2] - x[:, 0]):+.1f} C, spread {np.std(x[:, 2] - x[:, 0]):.1f}, r {np.corrcoef(x[:, 0], x[:, 2])[0, 1]:.2f}; "
          f"wind {np.mean(x[:, 3] - x[:, 1]):+.1f} kt, spread {np.std(x[:, 3] - x[:, 1]):.1f}, r {np.corrcoef(x[:, 1], x[:, 3])[0, 1]:.2f}; same side of 25 kt {np.mean((x[:, 1] < WIND) == (x[:, 3] < WIND)):.0%}, of -7.5 C {np.mean((x[:, 0] <= WARM) == (x[:, 2] <= WARM)):.0%}")
    z = snow["CLN"]
    print("Collins, 3\"+ of snow with no water:", [str(d) for d, s in z.items() if s[0] >= 3 and s[1] <= 0])


# ---- does the measure match the words ----
def fresh_days(work):
    """Fresh ski days with words on file, 2012-13 to 2025-26, in the order the pages were read (seed 34)."""
    with open(work / "alta.csv") as f:
        raw = {dt.date.fromisoformat(r["date"]) + D1: float(r["new_snow"] or 0) for r in csv.DictReader(f)}
    days = [d for d in sorted(raw) if season(d) and 2012 <= winter(d) <= 2025 and (raw[d] >= FRESH or raw[d] + raw.get(d - D1, 0) >= FRESH2)]
    random.Random(34).shuffle(days)
    a = Place(work, "CLN")
    return [d for d in days if (c := a.day(d)) and c["Fresh"] and c["good"] is not None], a


def riding(text):
    text = text[text.find("Learn how to read the forecast here") + 35:]
    out = [re.sub(r"[\d½¼¾]+([.,/-]?\d+)*", "#", x.strip()) for x in re.split(r"(?<=[.!?])\s+|\n", text)]
    return [x for x in dict.fromkeys(out) if 15 < len(x) < 500 and SURFACE.search(x) and not NOT.search(x)]


def sample(work, uac, rest=False):
    days, _ = fresh_days(work)
    days, name = (days[150:], "rest_words") if rest else (days[:150], "words")
    order, told = list(range(len(days))), []
    random.Random(3434).shuffle(order)
    with open(work / f"{name}.csv", "w", newline="") as f, open(work / f"{name}_key.csv", "w", newline="") as k:
        w, z, n = csv.writer(f), csv.writer(k), 0
        w.writerow(["id", "that_morning", "next_morning"])
        z.writerow(["id", "day"])
        for i, j in enumerate(order):
            q = [riding((uac / f"{d}.txt").read_text()) if (uac / f"{d}.txt").exists() else [] for d in (days[j], days[j] + D1)]
            n += any(q)
            w.writerow([i, " / ".join(q[0]), " / ".join(q[1])])
            z.writerow([i, days[j]])
            if any(q):
                told.append([i, " / ".join(q[0]), " / ".join(q[1])])
    if rest:
        for to, rows in (("rest_read1", told), ("rest_read2", sorted(random.Random(340).sample(told, 60)))):          # one folder a reader, nothing else in it
            (work / to).mkdir(exist_ok=True)
            with open(work / to / "words.csv", "w", newline="") as f:
                csv.writer(f).writerows([["id", "that_morning", "next_morning"], *rows])
    print(f"{len(days)} days, {min(days)} to {max(days)}; {n} with any words")


def outranks(good, score, g):
    """Share of (good, other) pairs in which the good day scores higher, ties half, and its 90% range with days redrawn."""
    def one(a, b):
        return ((a[:, None] > b).mean() + (a[:, None] == b).mean() / 2) if len(a) and len(b) else np.nan
    x, y = score[good], score[~good]
    z = [one(g.choice(x, len(x)), g.choice(y, len(y))) for _ in range(2000)] if len(x) and len(y) else [np.nan]
    return f"{one(x, y):.0%} (90% {np.nanpercentile(z, 5):.0%} to {np.nanpercentile(z, 95):.0%}; {len(x)} against {len(y)})"


def ratings(work, name=""):
    """({row id: ski day}, {row id: the first reader's rating}); prints how the two readers agree."""
    with open(work / f"{name}words_key.csv") as f:
        key = {r["id"]: dt.date.fromisoformat(r["day"]) for r in csv.DictReader(f)}
    rate = []
    for n in ("ratings.csv", "ratings2.csv"):
        with open(work / (name + n)) as f:
            rate.append({r["id"]: float(r["rating"]) for r in csv.DictReader(f) if r["rating"] not in ("", "-")})
    both = [i for i in rate[1] if i in rate[0]]
    x, y = (np.array([r[i] for i in both]) for r in rate)
    print(f"two readers, {len(both)} days: within a point {np.mean(np.abs(x - y) <= 1):.0%}, rank agreement {rank(x, y):.2f}")
    return key, rate


def words(work):
    _, a = fresh_days(work)
    key, rate = ratings(work)
    days, score, g = [a.day(key[i]) for i in rate[0]], np.array(list(rate[0].values())), np.random.default_rng(34)
    print(f"{len(score)} rated days: {collections.Counter(score)}")
    print("a good day outranks another fresh day:", outranks(np.array([d["good"] for d in days]), score, g))
    for k in (*CHECKS[1:], "calm, old window"):
        print(f"    {k} alone:", outranks(np.array([bool(d[k]) for d in days]), score, g))
    inch = np.array([d["n1"] + d["n2"] for d in days])
    print("    more inches than the middle day:", outranks(inch > np.median(inch), score, g), f"; rank with inches {rank(inch, score):.2f}, ratio {rank(np.array([d['ratio'] for d in days]), score):.2f}, wind {rank(np.array([d['kt'] for d in days]), score):.2f}, 5 pm temperature {rank(np.array([d['pm'] for d in days]), score):.2f}")
    for n in range(4):
        v = score[[sum(bool(d[k]) for k in CHECKS[1:]) == n for d in days]]
        print(f"    {n} of Light, Calm, Stays cold: {len(v)} days, average rating {v.mean() if len(v) else np.nan:.2f}")


def rank(x, y):
    r = [np.array([(v[:, None] > v).sum(1) + ((v[:, None] == v).sum(1) - 1) / 2]).ravel() for v in (np.asarray(x, float), np.asarray(y, float))]
    return np.corrcoef(*r)[0, 1]


def both(work):
    """Alta's fresh days with the checks made both ways: stake and balloon, then the model alone as at Jackson."""
    a = Place(work, "CLN")
    q = [(x, y) for d in a.snow if season(d) and 2004 <= winter(d) <= 2025 and (x := a.day(d)) and x["Fresh"] and x["good"] is not None and (y := checks(a.snow, a.model, d, True))["good"] is not None]
    for k in (*CHECKS[1:], "good"):
        n = collections.Counter((x[k], y[k]) for x, y in q)
        print(f"{k}: the two ways agree on {pct(n[True, True] + n[False, False], len(q))} fresh days; yes only by Alta's way {n[True, False]}, only by Jackson's {n[False, True]}, both {n[True, True]}")


# ---- questions 1 to 3 ----
def closed(work):
    with open(work / "closed.csv") as f:
        return {(r["place"], dt.date.fromisoformat(r["day"])) for r in csv.DictReader(f)}


def judge(a, d, shut=()):
    """A storm's verdict from its four judged days: (good days, verdict, reasons, checks failed), or None when a day can't be scored."""
    q = [a.day(d + k * D1) for k in range(4)]
    if any(x is None or x["good"] is None for x in q):
        return None
    good = [x["good"] and (a.name, d + k * D1) not in shut for k, x in enumerate(q)]
    fails = {k: sum(not x[k] for x in q) for k in CHECKS} | {"Closed": sum((a.name, d + k * D1) in shut for k in range(4))}
    why = [k for k, n in fails.items() if n >= 2]
    return {"good": sum(good), "days": good, "verdict": "skied well" if sum(good) >= 2 else "mixed" if sum(good) else "disappointed", "why": why or ["mixed causes"], "fails": fails, "q": q}


def table(work, place, shut):
    a, out, left = Place(work, place), [], []
    for d, s in storms(a.snow):
        if winter(d) < 2004 or winter(d) > 2025:
            continue
        j = judge(a, d, shut)
        (out if j else left).append({"d": d, "snow": s, "winter": winter(d), **(j or {})})
    return a, out, left


def by_winters(S, left):
    """The winters' storm lists where a snowiest storm can be named: two or more scored, and none unscored that was as big."""
    out = [[s for s in S if s["winter"] == y] for y in sorted({s["winter"] for s in S})]
    return [g for g in out if len(g) > 1 and max([s["snow"] for s in left if s["winter"] == g[0]["winter"]], default=0) < max(s["snow"] for s in g)]


def report(work):
    shut = closed(work)
    rows = []
    for place in PLACES:
        for with_shut in (set(), shut):
            a, S, left = table(work, place, with_shut)
            print(f"\n#### {place}, {'closures counted' if with_shut else 'closures left out (the reading)'}: {len(S)} storms, {len({s['winter'] for s in S})} winters; can't be scored: {', '.join(str(s['d']) for s in left) or 'none'}")
            v = collections.Counter(s["verdict"] for s in S)
            print("  2:", {k: pct(n, len(S)) for k, n in v.items()})
            for lo, hi in ((20, 30), (30, 40), (40, 999)):
                g = [s for s in S if lo <= s["snow"] < hi]
                print(f"     {lo} to {hi}\": {len(g)} storms,", {k: pct(sum(s['verdict'] == k for s in g), len(g)) for k in ("skied well", "mixed", "disappointed")})
            for k in ("mixed", "disappointed", "skied well"):
                g = [s for s in S if s["verdict"] == k]
                print(f"     reasons, {k}:", dict(collections.Counter(w for s in g for w in s["why"]).most_common()), f"of {len(g)}")
            if with_shut:
                continue
            print("  1: the snowiest storm of each winter, its good days, and the storms with strictly more")
            hit, beaten, known = 0, [], {g[0]["winter"] for g in by_winters(S, left)}
            for y in sorted({s["winter"] for s in S}):
                g = [s for s in S if s["winter"] == y]
                top = max(g, key=lambda s: (s["snow"], s["d"]))
                more = [s for s in g if s["good"] > top["good"]]
                if y in known:
                    hit += not more
                    beaten.append(len(more))
                print(f"     {y}-{(y + 1) % 100:02d}: {top['d']} {top['snow']:.0f}\" {top['good']} good ({', '.join(top['why'])}); {len(g)} storms; better: " + (", ".join(f"{s['d']} {s['snow']:.0f}\" {s['good']}" for s in more) or "none") + ("" if y in known else "; not counted: one storm, or a bigger one that can't be scored"))
            print(f"     snowiest had the most good days in {pct(hit, len(beaten))} winters with two or more storms and the snowiest scored")
            print("  3: good days in a three-day trip by start, days from the storm's first ski day")
            for k in range(-2, 5):
                t = [trip(a, s["d"] + k * D1) for s in S]
                t = [x for x in t if x is not None]
                print(f"     {k:+d}: {np.mean(t):.2f} good days a trip, two or more in {np.mean(np.array(t) >= 2):.0%} ({len(t)} storms)")
            rows += [[place, s["d"], s["snow"], s["good"], "".join("g" if x else "-" for x in s["days"]), s["verdict"], "; ".join(s["why"]), *(s["fails"][k] for k in CHECKS), f"{np.nanmean([x['kt'] for x in s['q']]):.0f}",
                      " ".join(f"{x['n1']:.0f}" for x in s["q"]), " ".join("-" if np.isnan(x["ratio"]) else f"{min(x['ratio'], 99):.0f}" for x in s["q"])] for s in S]
    with open(work / "storms.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["place", "first_ski_day", "snow_3_mornings", "good_days_of_4", "days", "verdict", "reasons", "fresh_failed", "light_failed", "calm_failed", "cold_failed", "kt_700", "new_snow_each_morning", "top_layer_ratio"])
        w.writerows(rows)


def trip(a, s, n=3):
    q = [a.day(s + k * D1) for k in range(n)]
    return None if any(x is None or x["good"] is None for x in q) else sum(x["good"] for x in q)


# ---- questions 4 to 6 ----
class Ahead:
    """The model's own view of a place, run by run, with its offsets from what was measured taken out by lead day from the other winters."""
    def __init__(self, a):
        self.a, self.runs, off = a, a.runs, collections.defaultdict(list)
        for r, x in self.runs.items():
            for h in x["t"]:
                if h % 12 == 0 and season((d := r + (h // 24) * D1)):
                    o = a.air(dt.datetime(r.year, r.month, r.day) + h * H)
                    if h in x["w"] and not np.isnan(o).any():
                        off[(h - 1) // 24].append((winter(d), x["t"][h] - o[0], x["w"][h] - o[1]))
        self.off = {}
        for lead, v in off.items():
            v = np.array(v)
            for y in range(2004, 2026):
                self.off[lead, y] = v[v[:, 0] != y, 1:].mean(0)
        self.scale, by = {}, collections.defaultdict(list)            # stake snow over the model's, by lead pair, other winters
        for r in self.runs:
            for n, (lo, hi) in enumerate(LEADS):
                for L in (lo, hi):
                    d = r + L * D1
                    if season(d) and d in a.snow and (w := self.fall(r, d)):
                        by[n].append((winter(d), a.snow[d][0], w[0] * w[2] / 25.4))
        for n, v in by.items():
            v = np.array(v)
            for y in range(2004, 2026):
                q = v[v[:, 0] != y]
                self.scale[n, y] = q[:, 1].sum() / q[:, 2].sum()

    def air(self, r, h):
        """(t, speed) at hour h of run r, between its steps, offsets out."""
        x = self.runs[r]
        t, w = (np.interp(h, sorted(x[k]), [x[k][q] for q in sorted(x[k])]) for k in "tw")
        o = self.off[max(0, min((h - 1) // 24, 9)), winter(r)]
        return t - o[0], w - o[1]

    def fall(self, r, d):
        """(mm of water, its average temperature, inches of snow an inch of water makes) in the 24 hours to the morning of d; None past the run's end."""
        end = (d - r).days * 24 + 12
        p = [(self.runs[r]["p"].get(h), h) for h in range(end - 18, end + 1, 6)]
        if end > 240 or end < 24 or None in [x[0] for x in p]:
            return None
        w = np.array([x[0] for x in p])
        t = np.array([np.interp(h - 3, sorted(self.runs[r]["t"]), [self.runs[r]["t"][q] for q in sorted(self.runs[r]["t"])]) for _, h in p])
        if hasattr(self, "off"):
            t = t - np.array([self.off[max(0, min((h - 1) // 24, 9)), winter(r)][0] for _, h in p])
        ratio = np.where(t > -5, 8, np.where(t > WARM, 10, 14))
        return w.sum(), (np.average(t, weights=w) if w.sum() else t.mean()), (np.average(ratio, weights=w) if w.sum() else 14.)

    def day(self, r, d, n):
        """The four checks of ski day d as run r sees them; None past the run's end."""
        f = [self.fall(r, d - k * D1) for k in range(3)]
        h = (d - r).days * 24
        if f[0] is None or h + 24 > 240:
            return None
        k = self.scale[n, winter(r)]
        s = [0. if x is None else x[0] / 25.4 * x[2] * k for x in f]
        top, below = (0, 1) if s[0] >= LAYER else (1, 2)
        ratio = [14. if x is None else x[2] for x in f]
        light = ratio[top] >= RATIO and not (s[top] >= LAYER and s[below] >= LAYER and ratio[top] < DENSER * ratio[below])
        at5 = [self.air(r, q) for q in (max(h, 6), h + 12, h + 24)]
        good = (s[0] >= FRESH or s[0] + s[1] >= FRESH2) and light and np.mean([x[1] for x in at5]) < WIND and at5[2][0] <= COLD
        return s[0], bool(good)

    def flags(self, r, d):
        """(warm, windy) from 4 am before the first judged day to 5 pm on the last, or to the run's end."""
        a, b = ((d - r).days - 1) * 24 + 12, min(((d - r).days + 3) * 24 + 24, 240)
        f = [self.fall(r, d + k * D1) for k in range(4)]
        f = [x for x in f if x and x[0] > 0]
        t = np.average([x[1] for x in f], weights=[x[0] for x in f]) if f else np.nan
        return bool(t > WARM), bool(np.mean([self.air(r, h)[1] for h in range(max(a, 12), b + 1, 12)]) >= WIND)


def run_for(runs, d, pair):
    return next((d - L * D1 for L in pair if d - L * D1 in runs), None)


def perfect(a, d):
    """The same two flags from what was measured: how good they'd be with a perfect forecast."""
    air = [a.air(utc(d - D1, 12) + 12 * k * H) for k in range(9)]
    snow = np.array([a.snow[d + k * D1][0] for k in range(4)])
    t = np.array([np.nanmean([x[0] for x in air[2 * k:2 * k + 3]]) for k in range(4)])
    return bool(np.average(t, weights=snow) > WARM), bool(np.nanmean([x[1] for x in air]) >= WIND)


def by_winter(v, w, g, n=4000):
    """Average of v and its 90% range with whole winters redrawn."""
    v, w = np.array(v, float), np.array(w)
    ys = np.unique(w)
    su, ct = np.array([v[w == y].sum() for y in ys]), np.array([(w == y).sum() for y in ys])
    i = g.integers(0, len(ys), (n, len(ys)))
    z = su[i].sum(1) / ct[i].sum(1)
    return v.mean(), np.percentile(z, 5), np.percentile(z, 95)


def one_a_date(S):
    return [s for i, s in enumerate(S) if s["d"] not in {x["d"] for x in S[:i]}]


def ahead(work):
    keep = {}
    for place in PLACES:
        a, S, _ = table(work, place, set())
        A, g = Ahead(a), np.random.default_rng(34)
        keep[place] = (a, S, A)
        print(f"\n#### {place}: {len(S)} storms; snow scale by lead {[round(float(np.mean([A.scale[n, y] for y in range(2004, 2026)])), 2) for n in range(3)]}")
        for s in S:
            s["problem"] = {"warm": s["fails"]["Light"] >= 2 or s["fails"]["Stays cold"] >= 2, "windy": s["fails"]["Calm"] >= 2}
        for k, name in enumerate(("warm", "windy")):
            print(f"  4, {name}: problem in {pct(sum(s['problem'][name] for s in S), len(S))} storms")
            for label, flag in [("measured", lambda s: perfect(a, s["d"]))] + [(f"{lo} or {hi} days", lambda s, p=(lo, hi): A.flags(r, s["d"]) if (r := run_for(a.runs, s["d"], p)) else None) for lo, hi in LEADS]:
                out = []
                for era, test in (("all", lambda y: True), ("to 2014-15", lambda y: y <= 2014), ("since", lambda y: y > 2014)):
                    q = [(s["problem"][name], f[k]) for s in S if test(s["winter"]) and (f := flag(s))]
                    yes, no = [f for p, f in q if p], [f for p, f in q if not p]
                    out.append(f"{era}: up in {pct(sum(yes), len(yes))} with it, {pct(sum(no), len(no))} without")
                print(f"     {label}: " + "; ".join(out))
        for n, pair in enumerate(LEADS[:2]):
            T = []
            for s in S:
                r = run_for(a.runs, s["d"], pair)
                if r is None:
                    continue
                c = {}
                for k in range(-2, 5):
                    d = s["d"] + k * D1
                    f, m = [A.day(r, d + j * D1, n) for j in range(3)], trip(a, d)
                    c[k] = (m, sum(x[0] for x in f) if None not in f else None, sum(x[1] for x in f) if None not in f else None)
                can = [k for k in range(-2, 3) if s["d"] + k * D1 > r and c[k][0] is not None and c[k][1] is not None]
                if len(can) < 4:
                    continue
                snowy = max(can, key=lambda k: (c[k][1], -k))
                best = max(can, key=lambda k: (c[k][2], c[k][1], -k))
                row = {"winter": s["winter"], "a": c[snowy][0], "b1": c.get(snowy + 1, (None,))[0], "b2": c.get(snowy + 2, (None,))[0], "c": c[best][0], "best": max(c[k][0] for k in can), "shift": best - snowy, "s": s}
                if None not in row.values():
                    T.append(row)
            w = [t["winter"] for t in T]
            print(f"  5, {pair[0]} or {pair[1]} days' notice, {len(T)} storms: good days a trip: " + ", ".join(f"{k} {np.mean([t[k] for t in T]):.2f}" for k in ("a", "b1", "b2", "c", "best")))
            for k in ("b1", "b2", "c"):
                m, lo, hi = by_winter([t[k] - t["a"] for t in T], w, g)
                ys = [y for y in set(w) if w.count(y) >= 3]
                sign = [np.sign(np.mean([t[k] - t["a"] for t in T if t["winter"] == y])) for y in ys]
                print(f"     {k} over a: {m:+.2f} (90% {lo:+.2f} to {hi:+.2f}); winters with 3+ storms: {sign.count(1)} better, {sign.count(0)} the same, {sign.count(-1)} worse")
            print(f"     (c) moved the start in {sum(t['shift'] != 0 for t in T)}: days moved {dict(sorted(collections.Counter(t['shift'] for t in T).items()))}")
    print("\n  6: the same dates at both places")
    a, S, A = keep["CLN"]
    b, Z, B = keep["JHRV"]
    for n, pair in enumerate(LEADS[:2]):
        rows = []
        for s in one_a_date(S + Z):
            r = run_for(a.runs, s["d"], pair)
            q = [(trip(x, s["d"]), *[f(v[i] for v in y) if None not in y else None for i, f in ((1, sum), (0, sum))]) for x, X in ((a, A), (b, B)) for y in [[X.day(r, s["d"] + j * D1, n) if r else None for j in range(3)]]]
            if any(None in x for x in q):
                continue
            go = 0 if (q[0][1], q[0][2]) >= (q[1][1], q[1][2]) else 1
            rows.append((s["winter"], q[0][0], q[1][0], q[go][0], max(q[0][0], q[1][0]), go))
        x = np.array(rows, float)
        m, lo, hi = by_winter(x[:, 3] - x[:, 1], x[:, 0], np.random.default_rng(34))
        print(f"     {pair[0]} or {pair[1]} days, {len(x)} start dates from either list: Alta {x[:, 1].mean():.2f}, Jackson {x[:, 2].mean():.2f}, the forecast's pick {x[:, 3].mean():.2f}, the better {x[:, 4].mean():.2f}; pick over always Alta {m:+.2f} (90% {lo:+.2f} to {hi:+.2f}); chose Jackson {x[:, 5].mean():.0%}")


# ---- the lead's one test ----
def cold_calm(A, d, pair):
    """(warmth of the water in the 48 hours to the morning of d, wind that day, snow on the two mornings) as the run `pair` days before saw them."""
    r = run_for(A.runs, d, pair)
    if r is None:
        return None
    f, h = [x for x in (A.fall(r, d - k * D1) for k in range(2)) if x and x[0] > 0], (d - r).days * 24
    t = np.average([x[1] for x in f], weights=[x[0] for x in f]) if f else A.air(r, h)[0]
    return t, np.mean([A.air(r, q)[1] for q in (h, h + 12, h + 24)]), sum(x[0] * x[2] for x in f) / 25.4


def paired(flag, score, w, g, other=None, n=2000):
    """Share of pairs in which the flagged day rates higher (less the same for `other`) and its 90% range with whole winters redrawn."""
    def one(i, k):
        a, b = score[i][k[i]], score[i][~k[i]]
        return ((a[:, None] > b).mean() + (a[:, None] == b).mean() / 2) if len(a) and len(b) else np.nan
    f = (lambda i: one(i, flag)) if other is None else (lambda i: one(i, flag) - one(i, other))
    ys = np.unique(w)
    z = [f(np.concatenate([np.flatnonzero(w == y) for y in g.choice(ys, len(ys))])) for _ in range(n)]
    return f(np.arange(len(w))), np.nanpercentile(z, 5), np.nanpercentile(z, 95)


def lead(work, name="rest_"):
    key, rate = ratings(work, name)
    a = Place(work, "CLN")
    A, g = Ahead(a), np.random.default_rng(34)
    seen = {d + k * D1 for d in fresh_days(work)[0][:150] for k in (-1, 0, 1)} if name else set()
    for pair in LEADS[1:2] + LEADS[:1] + LEADS[2:]:
        q = [(c, s, winter(key[i]), key[i] not in seen) for i, s in rate[0].items() if (c := cold_calm(A, key[i], pair))]
        (t, kt, snow), score, w = np.array([x[0] for x in q]).T, np.array([x[1] for x in q]), np.array([x[2] for x in q])
        apart = np.array([x[3] for x in q])
        deep = snow > np.median(snow)
        print(f"{pair[0]} or {pair[1]} days, {len(q)} rated days, {len(set(w))} winters" + (" (the test)" if pair == LEADS[1] else ""))
        main = (t <= WARM) & (kt < 20)
        for label, k in (("cold and calm, 20 kt", main), ("cold and calm, 25 kt", (t <= WARM) & (kt < WIND)), ("cold alone", t <= WARM), ("under 20 kt alone", kt < 20), ("more forecast snow than the middle day", deep)):
            print(f"   {label} ({k.sum()} against {(~k).sum()}): " + "{:.0%} (90% {:.0%} to {:.0%})".format(*paired(k, score, w, g)))
        print("   20 kt less forecast snow: {:+.0%} (90% {:+.0%} to {:+.0%})".format(*paired(main, score, w, g, deep)))
        for era, i in (("to 2018-19", w <= 2018), ("since", w > 2018), ("not next to a day already read", apart)):
            print(f"   {era}: {paired(main[i], score[i], w[i], g, n=1)[0]:.0%} ({main[i].sum()} against {(~main[i]).sum()})")
        won = [(np.sign(score[i][:, None] - score[~i])) for i in (main, deep)]
        print("   the pairs one by one, higher / level / lower: " + "; ".join(f"{label} {(z > 0).mean():.0%} / {(z == 0).mean():.0%} / {(z < 0).mean():.0%}" for label, z in zip(("cold and calm", "more forecast snow"), won)))
        days = [key[i] for i in rate[0] if cold_calm(A, key[i], pair)]
        print("   by winter, share (rated days, runs of days five or more apart): " + ", ".join(f"{y}-{(y + 1) % 100:02d} {paired(main[k], score[k], w[k], g, n=1)[0]:.0%} ({len(z)}, {1 + sum(b - a >= 5 * D1 for a, b in zip(z, z[1:]))})"
              for y in sorted(set(w)) for k in [w == y] for z in [sorted(d for d in days if winter(d) == y)]))
        month = np.array([key[i].month for i in rate[0] if cold_calm(A, key[i], pair)])          # after the look: more than the calendar?
        got = [(score[i] > score[j]) + (score[i] == score[j]) / 2 for i in np.flatnonzero(main) for j in np.flatnonzero(~main) if month[i] == month[j]]
        print(f"   pairs in the same calendar month: {np.mean(got):.0%} of {len(got)}; called cold and calm by month " + str({int(m): pct(int(main[month == m].sum()), int((month == m).sum())) for m in (11, 12, 1, 2, 3, 4)}))
        print(f"   rated 4 or 5: {pct(int((score[main] >= 4).sum()), int(main.sum()))} of cold and calm, {pct(int((score[~main] >= 4).sum()), int((~main).sum()))} of the rest")


def flag(work):
    """The tested flag for every ski day, in WORK/cold_calm.csv, and Alta's storms by how many of their four judged days one run called cold and calm."""
    with open(work / "cold_calm.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("place,ski_day,lead,run,water_temp_c,wind_kt,forecast_snow_in,cold_calm_20kt,cold_calm_25kt".split(","))
        for place in PLACES:
            a = Place(work, place)
            A = Ahead(a)
            for d in sorted({r + L * D1 for r in a.runs for L in range(2, 8)}):
                for lo, hi in LEADS if season(d) else ():
                    if x := cold_calm(A, d, (lo, hi)):
                        t, kt, snow = x
                        w.writerow([place, d, f"{lo}-{hi}", run_for(a.runs, d, (lo, hi)), f"{t:.1f}", f"{kt:.0f}", f"{snow:.1f}", int(t <= WARM and kt < 20), int(t <= WARM and kt < WIND)])
    g = np.random.default_rng(34)
    for place in PLACES:
        a, S, _ = table(work, place, set())
        A = Ahead(a)
        for pair in LEADS[:2]:
            for line in (20, WIND):
                q = []
                for s in S:
                    r = run_for(a.runs, s["d"], pair)
                    v = [cold_calm(A, s["d"] + k * D1, ((s["d"] - r).days + k,)) for k in range(4)] if r else [None]
                    if None not in v:
                        q.append((s, sum(t <= WARM and kt < line for t, kt, _ in v)))
                print(f"{place} {pair[0]} or {pair[1]} days, {line} kt, {len(q)} storms: skied well, by days called cold and calm: " + ", ".join(f"{n}: {pct(sum(s['good'] >= 2 for s, k in q if k == n), sum(k == n for _, k in q))}" for n in range(5)))
                for label, test in ("2 or more", lambda k: k >= 2), ("fewer", lambda k: k < 2):
                    z = [s for s, k in q if test(k)]
                    print(f"   {label}: skied well {share([s['good'] >= 2 for s in z], [s['winter'] for s in z], g)}, disappointed {sum(s['good'] == 0 for s in z)}, {np.mean([s['good'] for s in z]):.2f} good days, {np.mean([s['snow'] for s in z]):.0f} inches")


# ---- Jackson, section 47 ----
def plain(*texts):
    """One text from several fields of HTML or plain text, each ending in a stop."""
    q = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(x))).strip() for x in texts if isinstance(x, str)]
    return " ".join(x if x.endswith((".", "!", "?")) else x + "." for x in q if x)


def jackson_fresh(work):
    a = Place(work, "JHRV")
    return [d for d in sorted(a.snow) if season(d) and 2022 <= winter(d) <= 2025 and (c := a.day(d)) and c["Fresh"]], a


def jwords(work, reports, bulletins):
    """WORK/jackson_words_key.csv, and one folder a reader with that reader's words.csv. REPORTS and BULLETINS hold what the pull scripts beside the data saved."""
    said, told, days = collections.defaultdict(dict), collections.defaultdict(list), jackson_fresh(work)[0]
    for f in sorted(reports.glob("*.json")):
        for o in json.loads(f.read_text()):
            if o["zone_name"] == "Tetons":
                x = o.get("advanced_fields") or {}
                said[dt.date.fromisoformat(o["start_date"])][o["id"]] = plain(o.get("observation_summary"), x.get("weather_summary"), x.get("snowpack_summary"), x.get("bottom_line"), o.get("route"), o.get("instability_summary"))
    for f in sorted(bulletins.glob("*.json")):
        x = json.loads(f.read_text())
        t = dt.datetime.fromisoformat(x["mt"])
        if x["type"] == "forecast":
            told[t.date() + (t.hour >= 12) * D1].append(plain(x["bottom_line"], x["hazard_discussion"], *x["problems"]))          # an evening bulletin counts as the next morning's
    pad = " " * 34 + "\n"          # `riding` skips a page heading of that length
    cut = [[" / ".join(dict.fromkeys(s for x in q for s in riding(pad + x))) for q in ([said[d][i] for i in sorted(said[d])], told[d], told[d + D1])] for d in days]
    order = list(range(len(days)))
    random.Random(4747).shuffle(order)
    rows = [[i, *cut[j]] for i, j in enumerate(order) if any(cut[j])]
    with open(work / "jackson_words_key.csv", "w", newline="") as f:
        csv.writer(f).writerows([["id", "day", "field_report"], *([i, days[j], int(bool(cut[j][0]))] for i, j in enumerate(order))])
    for to, q in (("jackson_read1", rows), ("jackson_read2", sorted(random.Random(470).sample(rows, 40)))):
        (work / to).mkdir(exist_ok=True)
        with open(work / to / "words.csv", "w", newline="") as f:
            csv.writer(f).writerows([["id", "field_reports", "that_morning", "next_morning"], *q])
    print(f"{len(days)} fresh days, {len(rows)} with any words, {sum(bool(r[1]) for r in rows)} with a field report's")


def jackson(work):
    key, rate = ratings(work, "jackson_")
    a = jackson_fresh(work)[1]
    A, g = Ahead(a), np.random.default_rng(47)
    ids = sorted(rate[0], key=key.get)
    days, score = [key[i] for i in ids], np.array([rate[0][i] for i in ids])
    spell = np.cumsum([k > 0 and (d - days[k - 1]).days >= 5 for k, d in enumerate(days)])
    late = np.array([winter(d) >= 2024 for d in days])
    with open(work / "jackson_words_key.csv") as f:
        told = {dt.date.fromisoformat(r["day"]) for r in csv.DictReader(f) if r["field_report"] == "1"}
    say = "{:.0%} (90% {:.0%} to {:.0%})"
    print(f"{len(days)} rated days {dict(sorted(collections.Counter(score.tolist()).items()))}, {spell[-1] + 1} spells, by winter {dict(collections.Counter(map(winter, days)))}")
    for pair in LEADS[1:2] + LEADS[:1] + LEADS[2:]:
        x = [cold_calm(A, d, pair) for d in days]
        ok = np.array([c is not None for c in x])
        t, kt, snow = np.array([c for c in x if c]).T
        s, w, l8 = score[ok], spell[ok], late[ok]
        main, deep = (t <= WARM) & (kt < 20), snow > np.median(snow)
        print(f"{pair[0]} or {pair[1]} days, {ok.sum()} days" + (" (the test)" if pair == LEADS[1] else ""))
        for label, k in (("cold and calm, 20 kt", main), ("16 kt", (t <= WARM) & (kt < 16)), ("25 kt", (t <= WARM) & (kt < WIND)), ("cold alone", t <= WARM), ("under 20 kt alone", kt < 20), ("more forecast snow than the middle day", deep)):
            print(f"   {label} ({k.sum()} against {(~k).sum()}): " + say.format(*paired(k, s, w, g)))
        print("   20 kt less forecast snow: {:+.0%} (90% {:+.0%} to {:+.0%})".format(*paired(main, s, w, g, deep)))
        for label, i in (("2022-23 and 2023-24", ~l8), ("2024-25 and 2025-26", l8)):
            print(f"   {label}: {paired(main[i], s[i], w[i], g, n=1)[0]:.0%} ({main[i].sum()} against {(~main[i]).sum()})")
        z = np.sign(s[main][:, None] - s[~main])
        ds = [d for d, c in zip(days, x) if c]
        for label, of in ("winter", winter), ("calendar month", lambda d: d.month):
            same = np.array([of(d) for d, k in zip(ds, main) if k])[:, None] == np.array([of(d) for d, k in zip(ds, main) if not k])
            print(f"   pairs within one {label}: {((z[same] + 1) / 2).mean():.0%} of {same.sum()}")
        i = np.array([d in told for d in ds])
        print("   days with a field report: " + say.format(*paired(main[i], s[i], w[i], g)) + f" ({main[i].sum()} against {(~main[i]).sum()})")
        print(f"   the pairs one by one, higher / level / lower: {(z > 0).mean():.0%} / {(z == 0).mean():.0%} / {(z < 0).mean():.0%}; rated 4 or 5: {pct(int((s[main] >= 4).sum()), int(main.sum()))} of cold and calm, {pct(int((s[~main] >= 4).sum()), int((~main).sum()))} of the rest")
    q = [a.day(d) for d in days]
    ok = np.array([c["good"] is not None for c in q])
    s, w, q = score[ok], spell[ok], [c for c in q if c["good"] is not None]
    inch = np.array([c["n1"] + c["n2"] for c in q])
    print(f"the day measure, {len(q)} days")
    for label, k in (("a good day", [c["good"] for c in q]), *((f"{n} alone", [c[n] for c in q]) for n in CHECKS[1:]), ("more inches than the middle day", inch > np.median(inch))):
        k = np.array(k, bool)
        print(f"   {label} ({k.sum()} against {(~k).sum()}): " + say.format(*paired(k, s, w, g)))


# ---- after the look ----
def share(ok, w, g):
    m, lo, hi = by_winter(ok, w, g)
    return f"{m:.0%} (90% {lo:.0%} to {hi:.0%}; {len(ok)})"


def after(work):
    global RATIO, WIND
    g = np.random.default_rng(34)
    keep = {p: table(work, p, set()) for p in PLACES}
    a, S, _ = keep["CLN"]
    print("which of the four judged days was good, Alta:", [f"{np.mean([s['days'][k] for s in S]):.0%}" for k in range(4)], "Jackson:", [f"{np.mean([s['days'][k] for s in keep['JHRV'][1]]):.0%}" for k in range(4)])
    for p in PLACES:
        Z = keep[p][1]
        n = collections.Counter(s["winter"] for s in Z if s["good"] >= 2)
        c = sorted(n[y] for y in {s["winter"] for s in Z})
        print(f"{p}: storms that skied well a winter: middle {np.median(c):.0f}, from {c[0]} to {c[-1]}; by month", {m: pct(sum(s['good'] >= 2 for s in Z if s['d'].month == m), sum(s['d'].month == m for s in Z)) for m in (11, 12, 1, 2, 3, 4)})
        by = by_winters(Z, keep[p][2])
        top = [max(range(len(w)), key=lambda i: (w[i]["snow"], w[i]["d"])) for w in by]
        luck = [sum(q[t] >= max(q) for t, q in zip(top, [g.permutation([s["good"] for s in w]) for w in by])) for _ in range(4000)]
        print(f"   snowiest had the most good days: {sum(w[t]['good'] >= max(s['good'] for s in w) for t, w in zip(top, by))} of {len(by)}; with good days dealt at random within a winter {np.mean(luck):.1f} (90% {np.percentile(luck, 5):.0f} to {np.percentile(luck, 95):.0f})")
        w, inch, ok = (np.array([f(s) for s in Z], float) for f in (lambda s: s["winter"], lambda s: s["snow"], lambda s: s["good"] >= 2))
        own = np.random.default_rng(34)
        gap = lambda i: ok[i][inch[i] >= 40].mean() - ok[i][inch[i] < 30].mean() if (inch[i] >= 40).any() else np.nan
        z = [gap(np.concatenate([np.flatnonzero(w == y) for y in own.choice(np.unique(w), len(np.unique(w)))])) for _ in range(2000)]
        print(f"   skied well, 40\"+ less 20 to 30\": {gap(np.arange(len(w))):+.0%} (90% {np.nanpercentile(z, 5):+.0%} to {np.nanpercentile(z, 95):+.0%})")
    print("Alta with other lines:")
    base = RATIO, WIND
    for r, w in ((11, 25), (10, 25), (12, 25), (11, 22), (11, 30)):
        RATIO, WIND = r, w
        _, z, left = table(work, "CLN", set())
        f = collections.Counter(k for s in z if s["good"] == 0 for k in s["why"])
        tops = [max(w_, key=lambda s: (s["snow"], s["d"]))["good"] >= max(s["good"] for s in w_) for w_ in by_winters(z, left)]
        print(f"   {r}:1 and {w} kt: skied well {pct(sum(s['good'] >= 2 for s in z), len(z))}, disappointed {sum(s['good'] == 0 for s in z)}, reasons {dict(f.most_common(3))}; snowiest best in {pct(sum(tops), len(tops))}")
    RATIO, WIND = base
    fresh = [(d, x) for d in a.snow if season(d) and 2004 <= winter(d) <= 2025 and (x := a.day(d)) and x["Fresh"] and x["good"] is not None]
    print("Alta's fresh days: top layer under 11:1 (or upside down) by the 700 mb temperature and wind over its 24 hours")
    rows = []
    for d, x in fresh:
        day = d if x["n1"] >= LAYER else d - D1
        q = [a.air(utc(day - D1, 12)), a.air(utc(day, 0)), a.air(utc(day, 12))]
        rows.append((np.nanmean([v[0] for v in q]), np.nanmean([v[1] for v in q]), x["ratio"] < RATIO, not x["Light"]))
    R = np.array(rows, float)
    for lo, hi in ((-40, -12), (-12, WARM), (WARM, 20)):
        for wlo, whi in ((0, WIND), (WIND, 200)):
            q = R[(R[:, 0] > lo) & (R[:, 0] <= hi) & (R[:, 1] >= wlo) & (R[:, 1] < whi)]
            print(f"   {lo} to {hi} C, {wlo} to {whi} kt: dense {pct(int(q[:, 2].sum()), len(q))}, Light failed {pct(int(q[:, 3].sum()), len(q))}")
    print("flags against how the storm skied, and two storms of one winter: which had more good days?")
    for p in PLACES:
        a, Z, _ = keep[p]
        A = Ahead(a)
        for n, pair in enumerate(LEADS):
            q = [(s, A.flags(r, s["d"]), [A.day(r, s["d"] + k * D1, n) for k in range(3)]) for s in Z if (r := run_for(a.runs, s["d"], pair))]
            q = [(s, f, sum(x[0] for x in v), sum(x[1] for x in v)) for s, f, v in q if None not in v]
            for name, test in (("no flag", lambda f: not any(f)), ("warm", lambda f: f[0]), ("windy", lambda f: f[1]), ("either", any)):
                z = [s for s, f, *_ in q if test(f)]
                if z:
                    print(f"  {p} {pair[0]} or {pair[1]} days, {name}: skied well {share([s['good'] >= 2 for s in z], [s['winter'] for s in z], g)}, disappointed {sum(s['good'] == 0 for s in z)}, {np.mean([s['good'] for s in z]):.2f} good days")
            for era, test in (("to 2014-15", lambda y: y <= 2014), ("since", lambda y: y > 2014)):
                z = [(any(f), s["good"] >= 2) for s, f, *_ in q if test(s["winter"])]
                print(f"     {era}: skied well without a flag {pct(sum(o for f, o in z if not f), sum(not f for f, _ in z))}, with one {pct(sum(o for f, o in z if f), sum(f for f, _ in z))}")
            pairs = [(x, y) for i, x in enumerate(q) for y in q[:i] if x[0]["winter"] == y[0]["winter"] and x[0]["good"] != y[0]["good"]]
            ys = [x[0]["winter"] for x, _ in pairs]
            tell = lambda k: [(.5 if k(x) == k(y) else float((k(x) > k(y)) == (x[0]["good"] > y[0]["good"]))) for x, y in pairs]
            for name, k in (("snow that fell", lambda t: t[0]["snow"]), ("forecast snow", lambda t: t[2]), ("forecast good days", lambda t: t[3]), ("fewer flags", lambda t: -sum(t[1]))):
                print(f"     {name} names the better-skiing storm: {share(tell(k), ys, g)}")
            d = np.array(tell(lambda t: t[3])) - np.array(tell(lambda t: t[2]))
            print("     forecast good days less forecast snow: {:+.0%} (90% {:+.0%} to {:+.0%})".format(*by_winter(d, ys, g)))
    print("Aybars's own trips: the flags ahead (warm, windy)")
    for p, d in (("CLN", dt.date(2024, 1, 13)), ("JHRV", dt.date(2025, 2, 1)), ("CLN", dt.date(2026, 4, 1))):
        a = keep[p][0]
        A = Ahead(a)
        print(f"   {p} {d}:", {f"{x} or {y} days": A.flags(r, d) if (r := run_for(a.runs, d, (x, y))) else None for x, y in LEADS}, "measured", perfect(a, d))
    print("the same dates, both places scored Jackson's way (temperature for Light, the model's air), three days from the storm's first")
    a, b = keep["CLN"][0], keep["JHRV"][0]
    for label, more in (("as it is", 0), ("4 kt added at both", 4)):
        q, sent = [], []
        for s in one_a_date(keep["CLN"][1] + keep["JHRV"][1]):
            v = [[checks(x.snow, lambda t, x=x: (x.model(t)[0], x.model(t)[1] + more), s["d"] + k * D1, True) for k in range(3)] for x in (a, b)]
            if all(c and c["good"] is not None for z in v for c in z):
                q.append((s["winter"], *(sum(c["good"] for c in z) for z in v)))
                sent.append(s)
        q = np.array(q, float)
        if not more:
            alike = {s_["d"]: r_[1:] for s_, r_ in zip(sent, q)}
        print(f"   {label}: Alta {q[:, 1].mean():.2f}, Jackson {q[:, 2].mean():.2f}, {len(q)} start dates; Jackson less Alta " + "{:+.2f} (90% {:+.2f} to {:+.2f})".format(*by_winter(q[:, 2] - q[:, 1], q[:, 0], g)))
    A, B = Ahead(a), Ahead(b)
    for n, pair in enumerate(LEADS):
        rows = []
        for s in one_a_date(keep["CLN"][1] + keep["JHRV"][1]):
            r = run_for(a.runs, s["d"], pair)
            v = [[X.day(r, s["d"] + k * D1, n) for k in range(3)] if r else [None] for X in (A, B)]
            if s["d"] in alike and None not in v[0] + v[1]:
                x, y = alike[s["d"]]
                go = (sum(z[1] for z in v[1]), sum(z[0] for z in v[1])) > (sum(z[1] for z in v[0]), sum(z[0] for z in v[0]))
                calm = (-sum(B.flags(r, s["d"])), sum(z[0] for z in v[1])) > (-sum(A.flags(r, s["d"])), sum(z[0] for z in v[0]))
                deep = sum(z[0] for z in v[1]) > sum(z[0] for z in v[0])
                rows.append((s["winter"], x, y, y if go else x, y if calm else x, max(x, y), y if deep else x))
        q = np.array(rows, float)
        print(f"   {pair[0]} or {pair[1]} days, {len(q)} start dates: always Alta {q[:, 1].mean():.2f}, always Jackson {q[:, 2].mean():.2f}, more forecast good days {q[:, 3].mean():.2f}, fewer flags {q[:, 4].mean():.2f}, more forecast snow {q[:, 6].mean():.2f}, the better {q[:, 5].mean():.2f}; "
              + "the first pick over always Alta {:+.2f} (90% {:+.2f} to {:+.2f})".format(*by_winter(q[:, 3] - q[:, 1], q[:, 0], g)) + ", over always Jackson {:+.2f} ({:+.2f} to {:+.2f})".format(*by_winter(q[:, 3] - q[:, 2], q[:, 0], g)) + ", over more snow {:+.2f} ({:+.2f} to {:+.2f})".format(*by_winter(q[:, 3] - q[:, 6], q[:, 0], g)))


# ---- openings ----
def openings(work):
    """When Snowbird's alert posts had Mineral Basin open on each judged day of Alta's storms from 2017-18 (mineral.csv; a day not in it had no post)."""
    post = {r["date"]: r for r in csv.DictReader(open(work / "mineral.csv"))}
    span = ("by 11 am", "11 am to 1 pm", "after 1 pm", "open, hour not posted", "delayed or on hold, no opening posted", "shut all day")

    def when(d):
        r = post.get(d.isoformat())
        if r is None:
            return "no post"
        if r["status"] != "open":
            return {"held": span[4], "shut": span[5]}.get(r["status"], r["status"])
        return span[3] if not r["open_mt"] else span[0] if r["open_mt"] <= "11:00" else span[1] if r["open_mt"] <= "13:00" else span[2]

    storms = [r for r in csv.DictReader(open(work / "storms.csv")) if r["place"] == "CLN" and r["first_ski_day"] > "2017-07"]
    for name, S in ("all", storms), ("posted nearly every day, Jan 15 2018 to Mar 14 2020", [r for r in storms if "2018-01-15" <= r["first_ski_day"] <= "2020-03-11"]):
        rows = [(k + 1, r["days"][k], when(dt.date.fromisoformat(r["first_ski_day"]) + k * D1)) for r in S for k in range(4)]
        print(f"{name}: {len(S)} storms, {len(rows)} judged days: {dict(collections.Counter(r[2] for r in rows))}")
        for label, pick in [(f"day {k}", lambda r, k=k: r[0] == k) for k in (1, 2, 3, 4)] + [("good days", lambda r: r[1] == "g"), ("other judged days", lambda r: r[1] != "g"), ("all", lambda r: True)]:
            c = collections.Counter(r[2] for r in rows if pick(r))
            print(f"   {label}, {sum(c[x] for x in span)} with a post ({c['no post']} without): " + ", ".join(f"{x} {c[x]}" for x in span if c[x]))


PLACES = ("CLN", "JHRV")

if __name__ == "__main__":
    cmd, work = sys.argv[1], pathlib.Path(sys.argv[2])
    if cmd == "pull":
        pull(work, [int(y) for y in sys.argv[3:]])
    elif cmd == "audit":
        audit(work)
    elif cmd == "sample":
        sample(work, pathlib.Path(sys.argv[3]))
    elif cmd == "rest":
        sample(work, pathlib.Path(sys.argv[3]), True)
    elif cmd == "flag":
        flag(work)
    elif cmd == "jwords":
        jwords(work, pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]))
    elif cmd == "openings":
        openings(work)
    elif "--reviewed" not in sys.argv:
        sys.exit("the rules are read first: add --reviewed once section 34 is reviewed and, for all but words, the words test is in")
    else:
        {"words": words, "both": both, "storms": report, "ahead": ahead, "after": after, "lead": lead, "jackson": jackson}[cmd](work)
