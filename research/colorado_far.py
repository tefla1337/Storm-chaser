#!/usr/bin/env python3
"""Does our snow number miss in a steady way in Colorado three to eight mornings out, and do the gauges back it? Rules, words and limits: research/PLAN.md section 76, stretch C and part 3. One-off.
The tests and words are shared with the nearer stretches: colorado_misses.py.

Usage:
    colorado_far.py pull   FALL RUNS                          this fall's raw forecasts, only for the 00z runs Utah's charts were read for -> FALL/2026-<family>.csv.gz (forecasts only)
    colorado_far.py level  DATA RUNS FALL                     Utah's own chart lines over the same runs' raw forecasts: LEVEL below. Forecasts only
    colorado_far.py counts DATA REPORTS                       mornings and ten-day blocks a resort, winter and slice; whether a report exists, never what it says
    colorado_far.py tries  DATA REPORTS                       what the readings can see, on invented reports
    colorado_far.py read   DATA REPORTS OUT.md --reviewed     the page, and every slice's row in OUT.csv

DATA is a research-data checkout: alta-or-home/, storm-ski/, backtest/obs/. RUNS is a runs-2026-27 checkout with utah/<name>-fam. FALL is a path, or a folder of DATA. REPORTS is the private Colorado report file, read where it is and never copied;
only totals and shares leave. Needs numpy; pull also xarray, zarr and icechunk (reads about 1 GB from dynamical.org, half a minute).
Tests: pipeline/test_colorado_far.py.
"""
import collections
import contextlib
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import alta_or_home as ah  # noqa: E402
import colorado_misses as cm  # noqa: E402
import ens_score as es  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

FOLDER = "alta-or-home"
# What Utah's own chart lines give over the raw rebuild, mornings 3 to 9 of the 38 runs of 00z Nov 17 to Dec 27 2026: `level`. Forecasts only, no report.
LEVEL = {("STORM", "ecmwf"): 1.64, ("STORM", "gefs"): 1.65, ("CABTP", "ecmwf"): 1.75, ("CABTP", "gefs"): 1.85, ("CO070", "ecmwf"): 1.28, ("CO070", "gefs"): 1.40,
         ("SCEC2", "ecmwf"): 1.46, ("SCEC2", "gefs"): 1.58, ("SMASS", "ecmwf"): 1.45, ("SMASS", "gefs"): 1.44}
UNSTEADY = .10                                                                    # a level that moves by more than this between halves of the fall, or near and far, is called unsteady
SINGLES = range(3, 9)                                                             # report mornings after the run's date, one at a time: the slices
LEADS = {"3 and 4 mornings out": (3, 4), "5 and 6 mornings out": (5, 6), "7 and 8 mornings out": (7, 8)}
SAID = 2.5                                                                        # a total counts from 3" said, in whole inches as the call gives it
GAUGE = {"STORM": "825:CO:SNTL", "CABTP": "335:CO:SNTL", "CO070": "415:CO:SNTL", "SCEC2": "505:CO:SNTL"}      # Tower, Berthoud Summit, Copper Mountain, Grizzly Peak
OLDER, OLD_AT = tuple(range(2004, 2019)), ("STORM", "CABTP", "CO070")             # the control run's water is held at these three; Copper's in storm-ski's "SCEC2" column
TENTHS = 10                                                                       # water is read in tenths of an inch, so a wet morning (0.10") and the sizes (0.30", 0.60") are cm.WET and cm.BANDS
SAME = 1.10                                                                       # another forecast goes the same way from here (or 1 / 1.10)
CODES, NAMES = list(cm.PLACES), [*cm.SHORT.values(), "All of them"]


# ---------- Utah's level, on this fall's charts ----------
def chart_days(runs):
    return sorted({dt.datetime.strptime(f.stem, "%Y%m%d%H").date() for c in ah.HOME for f in (runs / f"utah/{c.lower()}-fam").glob("*00.json")})


def pull(fall, runs):
    days = chart_days(runs)
    p15.issue_days = lambda _: days                                               # alta_or_home.py's own pull, only for the runs with a chart
    ah.pull(fall, [p15.NOW])


def lines(data, runs, fall):
    """[(place, family, run's date, report morning, Utah's inches, the rebuild's, both ends read clear, the rebuild's inches an inch of water)] for this fall's 00z runs, mornings 3 to 9, as our_start.utah_level: a total's gain over the report's 24 hours."""
    out = []
    for (f, c, d), v in sorted(o.load(data, (p15.NOW,), ("utah", "water"), folder=fall).items()):
        path = runs / f"utah/{c.lower()}-fam/{d:%Y%m%d}00.json"
        j = json.loads(path.read_text()) if path.exists() else {"status": "none"}
        for m in range(3, 10) if j["status"] == "read" else ():
            i, k = (24 * (m - 1) + ah.CLOCK) // 6, m - o.MORNINGS[0]              # step i - 1 ends as the report's day starts
            if i + 3 < len(j[f]) and None not in (j[f][i - 1], j[f][i + 3]):
                out.append((c, f, d, m, j[f][i + 3] - j[f][i - 1], v["utah"][k].mean(), not (j["flags"][f][i - 1] or j["flags"][f][i + 3]), v["utah"][k].mean() / max(v["water"][k].mean(), 1e-9)))
    return out


def level(data, runs, fall):
    """The table behind LEVEL. Returns {(place, family): level}."""
    rows, got = lines(data, runs, fall), {}
    days = sorted({r[2] for r in rows})
    half = days[len(days) // 2]
    print(f"Utah's lines over raw water times Utah's ratio, {len(days)} runs, report mornings 3 to 9. Forecasts only\n")
    print("| Place, ensemble | Level | First half, second half of the fall | Mornings 3 to 5, 6 to 9 | Colder half, milder half | Both ends read clear | Mornings, r | Steady? | In the code |\n|---|---|---|---|---|---|---|---|---|")
    for c, name in ah.HOME.items():
        for f in o.FAMS:
            q = [r for r in rows if r[:2] == (c, f)]
            over = lambda pick: sum(r[4] for r in q if pick(r)) / sum(r[5] for r in q if pick(r))  # noqa: E731,B023
            mid = np.median([r[7] for r in q if r[5] > .05])                      # Utah's ratio goes by temperature: the fluffier half is the colder
            got[c, f] = k = over(lambda r: True)
            pairs = [(over(a), over(b)) for a, b in ((lambda r: r[2] < half, lambda r: r[2] >= half), (lambda r: r[3] <= 5, lambda r: r[3] > 5), (lambda r: r[7] >= mid, lambda r: r[7] < mid))]  # noqa: B023
            off = max(abs(a - b) / k for a, b in pairs[:2])
            x, y = np.array([(r[4], r[5]) for r in q]).T
            print(f"| {name}, {o.FAMS[f]} | {k:.2f} | " + " | ".join(f"{a:.2f}, {b:.2f}" for a, b in pairs) + f" | {over(lambda r: r[6]):.2f} | {len(q)}, {np.corrcoef(x, y)[0, 1]:.3f} | {'NO: ' if off > UNSTEADY else 'yes, '}{off:.0%} apart at most | "
                  f"{LEVEL[c, f]:.2f}{'' if abs(LEVEL[c, f] - k) < .0051 else ' DIFFERS'} |")
    return got


# ---------- the number ----------
Numbers = collections.namedtuple("Numbers", "ours american water ratio")          # each {(place, issue date, report morning): value}: inches, the American alone, raw inches of water, Utah's inches an inch of water


def numbers(data):
    """The ensembles' one number for report mornings 3 to 9: the middle of the two averages, each at Utah's own level there. Highlands is read against Snowmass's."""
    fc, out = o.load(data, cm.SIX, ("utah", "water"), folder=FOLDER), Numbers({}, {}, {}, {})
    for _, c, d in sorted(k for k in fc if k[0] == "ecmwf" and ("gefs", *k[1:]) in fc):
        snow, wet = (np.array([fc[f, c, d][what].mean(1) for f in o.FAMS]) for what in ("utah", "water"))
        up = snow * np.array([[LEVEL[c, f]] for f in o.FAMS])
        for place in (c, "HIGH") if c == "SMASS" else (c,):
            for m in range(3, 10):
                k, i = (place, d, d + cm.D1 * m), m - o.MORNINGS[0]
                for table, v in zip(out, (up[:, i].mean(), up[list(o.FAMS).index("gefs"), i], wet[:, i].mean(), snow[:, i].sum() / max(wet[:, i].sum(), 1e-9))):
                    table[k] = float(v)
    return out


def singles(n, have, sky):
    """Rows of the mornings the slices are read on."""
    return cm.rows({k: v for k, v in n.ours.items() if (k[2] - k[1]).days in SINGLES}, have, sky)


def totals(n, have):
    """(Rows of totals of 2 and 3 mornings, how many mornings each): first due 3 to 8 mornings after the run, the last 9 at most, 3"+ said. A total with a report missing is left out; day and lead are its first morning's."""
    parts, size = [], []
    for k, firsts in o.WINDOWS.items():
        run = lambda c, table, d, k=k: sum(table[c][d + cm.D1 * i] for i in range(k)) if all(d + cm.D1 * i in table[c] for i in range(k)) else None  # noqa: E731
        said = {(c, d, a): sum(n.ours[c, d, a + cm.D1 * i] for i in range(k)) for c, d, a in n.ours if (a - d).days in firsts}
        came = {c: {d: v for d in have[c] if (v := run(c, have, d)) is not None} for c in have}
        rs = cm.rows({q: v for q, v in said.items() if v >= SAID}, came, lambda *_: None)
        parts.append(rs)
        size.append(np.full(len(rs.f), k))
    return cm.Rows(*map(np.concatenate, zip(*parts))), np.concatenate(size)


def look(rs, table):
    """Another of the tables on the same rows."""
    day = dt.date.fromordinal
    return np.array([table[CODES[p], day(d - k), day(d)] for p, k, d in zip(rs.place, rs.lead, rs.day)])


def some(rs, m):
    return cm.Rows(*(x[m] for x in rs))


def told(have):
    """Whether a report exists, and nothing of what it says."""
    return {c: dict.fromkeys(v, 0.) for c, v in have.items()}


# ---------- the slices ----------
def slices(rs):
    """({slice: 1 in, 0 out, -1 no weather}, the names the weather sorts, the names of the sizes)"""
    w, d = cm.by_weather(rs), cm.by_date(rs, LEADS)
    return w | d, list(w), list(d)[:3]


def by_chance(rs, sl, names, sizes, dr, seed=cm.SEED):
    """[draw, slice, place + 1]: every slice's index as chance alone moves it, all slices side by side so that "anywhere among all of them" means all: the weather turned round against the snow; dates and sizes redrawn about the value read."""
    out = np.full((len(dr), len(sl), len(CODES) + 1), 1.)
    out[:, [i for i, s in enumerate(sl) if s in names]] = cm.turned(rs, {s: sl[s] for s in names}, len(dr), seed)
    for i, s in enumerate(sl):
        if s not in names:
            one = cm.index(rs, sl[s], sized=s not in sizes)[:, -1]
            with np.errstate(invalid="ignore", divide="ignore"):
                out[:, i] = [cm.index(rs, sl[s], w, s not in sizes)[:, -1] / one for w in dr]
    return out


def in_slice(rs, sl, s, p):
    return (sl[s] == 1) & ((rs.place == p) | (p == len(CODES)))


def mornings(rs, m):
    """How many mornings at how many resorts: a morning counts once, however many of its six forecasts are in."""
    return len(np.unique(rs.place[m] * 10_000_000 + rs.day[m]))


def read_slices(rs, dr, ranges=None):
    """([Slice], the chance table): every slice at every resort and all of them, each against chance anywhere in the stretch. ranges: the redraws the printed ranges come from, if fewer do."""
    sl, names, sizes = slices(rs)
    chance, out = by_chance(rs, sl, names, sizes, dr), []
    got = {(q.name, q.place): q for sized in (True, False) for q in cm.read(rs, sl, dr if ranges is None else ranges, chance, sized) if (q.name in sizes) != sized}
    for s in sl:
        for p in [len(CODES), *range(len(CODES))]:
            if (q := got.get((s, NAMES[p]))) and (n := mornings(rs, m := in_slice(rs, sl, s, p))) >= 20:
                by = [v if mornings(rs, m & (rs.winter == y)) >= 3 else np.nan for v, y in zip(q.winters, cm.SIX)]
                word, same = cm.spell(q.index, q.own, q.whole, [v for v in by if not np.isnan(v)])
                out.append(q._replace(winters=by, same=same, word=word, mornings=n))
    return out, chance


# ---------- the gauges ----------
def gauged(data):
    """{place: {report morning: inches of water}}: a report's morning goes with the gauge's day before, 1 am to 1 am."""
    days = es.gauge_days(data / "backtest/obs")
    return {c: {d + cm.D1: v for d, v in days[g].items()} for c, g in GAUGE.items()}


@contextlib.contextmanager
def winters(span):
    """The shared tests on other winters than the six."""
    was, cm.SIX = cm.SIX, span
    try:
        yield
    finally:
        cm.SIX = was


def old_numbers(data):
    """{(place, issue date, report morning): tenths of an inch of water}, the American control run of 15 older winters, over the report's 24 hours."""
    mm = collections.defaultdict(dict)
    with gzip.open(data / "storm-ski/gefs.csv.gz", "rt") as h:
        for r in csv.DictReader(h):
            if r["kind"] == "p" and cm.winter(d := dt.date.fromisoformat(r["run"])) in OLDER:
                for c in OLD_AT:
                    mm[c, d][int(r["hour"])] = float(r[cm.WEATHER_AT[c]]) if r[cm.WEATHER_AT[c]] else np.nan
    out = {}
    for (c, d), v in mm.items():
        for m in SINGLES:
            end = 24 * m + ah.CLOCK                                               # the report's morning, 5 am MST
            x = [v.get(h, np.nan) for h in range(end - 18, end + 1, 6)]           # each is the six hours to it
            if not np.isnan(x).any():
                out[c, d, d + cm.D1 * m] = sum(x) / 25.4 * TENTHS
    return out


def old_rows(data, gauge):
    """Rows of the older winters' wet mornings, forecast and gauge in tenths of an inch."""
    return cm.rows(old_numbers(data), {c: {d: v * TENTHS for d, v in gauge.get(c, {}).items() if cm.winter(d) in OLDER} for c in CODES}, cm.weather(data))


Old = collections.namedtuple("Old", "index range up down same mornings storms")   # up, down: how often chance alone gives one as high, as low


def older(rs, dr, ranges=None):
    """{(slice, resort): Old} on the older winters, weather slices only. ranges: as in read_slices."""
    with winters(OLDER):
        sl = cm.by_weather(rs)
        turn = cm.turned(rs, sl, len(dr))
        drawn = np.array([[cm.index(rs, sl[s], w)[:, -1] for s in sl] for w in (dr if ranges is None else ranges)])
        out = {}
        for i, s in enumerate(sl):
            real = cm.index(rs, sl[s])
            for p in [len(CODES), *(CODES.index(c) for c in OLD_AT)]:
                m, v, t = in_slice(rs, sl, s, p), real[p, -1], turn[:, i, p]
                by = np.array([x for x, y in zip(real[p], OLDER) if mornings(rs, m & (rs.winter == y)) >= 3])
                out[s, NAMES[p]] = Old(v, tuple(np.nanquantile(drawn[:, i, p], [.025, .975])), float(np.mean(t >= v)), float(np.mean(t <= v)), (int(((by > 1) == (v > 1)).sum()), len(by)), mornings(rs, m), blocks(rs, m))
    return out


def holds(q, up):
    """The older winters' word on a miss that goes up (or down)."""
    if q is None:
        return "No gauge that far back"
    return "Holds in older winters" if (q.up if up else q.down) < .05 else "Goes the other way" if (q.down if up else q.up) < .05 else "Can't tell"


def blocks(rs, m):
    return len(np.unique(rs.winter[m] * 1000 + (rs.day[m] - np.array([dt.date(y, 10, 1).toordinal() for y in rs.winter[m]])) // cm.BLOCK))


def water_or_snow(rs, n, gauge, dr):
    """{(slice, resort): ((index, range) of the gauge's water over the forecast's, the same of the report over the gauge's water at Utah's ratio, mornings)}, every slice, where a gauge is close.
    Water is put on the number's own scale, one factor a resort, so that the index holds a thin sample as firmly as it does the number; the second isn't sorted by size, which there would be the size of what fell."""
    day, (sl, _, sizes) = dt.date.fromordinal, slices(rs)
    wet = np.array([gauge.get(CODES[p], {}).get(day(d), np.nan) for p, d in zip(rs.place, rs.day)])
    k = ~np.isnan(wet)
    q, wet, said, ratio, dr, sl = some(rs, k), wet[k], look(rs, n.water)[k], look(rs, n.ratio)[k], dr[:, k], {s: x[k] for s, x in sl.items()}
    up = np.bincount(q.place, q.f, len(CODES)) / np.maximum(np.bincount(q.place, said, len(CODES)), 1e-9)
    pair = (q._replace(f=said * up[q.place], r=wet * up[q.place]), True), (q._replace(f=wet * ratio), False)
    out = {}
    for s in sl:
        both = []
        for x, sized in pair:
            sized &= s not in sizes
            both.append((cm.index(x, sl[s], sized=sized)[:, -1], np.array([cm.index(x, sl[s], w, sized)[:, -1] for w in dr])))
        for p in [len(CODES), *(CODES.index(c) for c in GAUGE)]:
            if (m := in_slice(q, sl, s, p)).any():
                out[s, NAMES[p]] = (*((v[p], tuple(np.nanquantile(drawn[:, p], [.025, .975]))) for v, drawn in both), mornings(q, m))
    return out


# ---------- would a fix have helped? ----------
def own_factor(rs):
    """The number times each resort's own one factor, made without the winter it is used on."""
    out = rs.f.copy()
    for p in np.unique(rs.place):
        for y in np.unique(rs.winter[rs.place == p]):
            here, rest = (rs.place == p) & (rs.winter == y), (rs.place == p) & (rs.winter != y)
            out[here] *= cm.best(rs.f[rest], rs.r[rest]) if rest.any() else 1
    return out


def follows(word, fix, alone):
    """What section 76 says comes of it. alone: only the number has it, not the American by itself."""
    if word == cm.OUR[1]:
        return "told as a lead, beside the number chance gives"
    if fix != "Helps":
        return "a named reason in the setup read, never a multiplier" if word == cm.OUR[0] else "told, nothing changes"
    return "may be the old version's: a check on this winter's rows, Apr 30 2027" if alone else "put to Aybars"


# ---------- forecasts only ----------
def counts(data, private):
    n, have = numbers(data), told(cm.reports(private))
    rs = singles(n, have, cm.weather(data))
    sl, names, _ = slices(rs)
    print("whether a report exists only: no amount is read beside a forecast\n")
    print(f"{sum((k[2] - k[1]).days in SINGLES and v >= cm.WET for k, v in n.ours.items())} forecasts of {cm.WET:.0f}\"+ for one morning, 3 to 8 mornings out; {len(rs.f)} with a report, for {mornings(rs, rs.f > 0)} mornings; {np.isnan(rs.t).sum()} forecasts without weather\n")
    cell = lambda m: f"{mornings(rs, m)} / {blocks(rs, m)}"  # noqa: E731
    print("Mornings / ten-day blocks with a report and 1\"+ forecast\n\n| | " + " | ".join(NAMES) + " |\n|---|" + "---|" * len(NAMES))
    at = lambda m: " | ".join(cell(m & ((rs.place == p) | (p == len(CODES)))) for p in range(len(NAMES)))  # noqa: E731
    print(f"| All | {at(rs.f > 0)} |")
    for y in cm.SIX:
        print(f"| {y}-{(y + 1) % 100} | {at(rs.winter == y)} |")
    for s, x in sl.items():
        print(f"| {s} | {at(x == 1)} |")
    ts, k = totals(n, have)
    print("\nTotals of 2 and 3 mornings, 3\"+ said / ten-day blocks\n\n| | " + " | ".join(NAMES[:-1]) + " |\n|---|" + "---|" * len(CODES))
    for what, m in [("All", k > 0), ("Two mornings", k == 2), ("Three mornings", k == 3)] + [(f"{y}-{(y + 1) % 100}", ts.winter == y) for y in cm.SIX] + [(f"{b}\"+ said", ts.f >= b - .5) for b in (6, 12)]:
        print(f"| {what} | " + " | ".join(f"{(m & (ts.place == p)).sum()} / {blocks(ts, m & (ts.place == p))}" for p in range(len(CODES))) + " |")
    known = gauged(data)
    old = old_rows(data, told(known))
    with winters(OLDER):
        osl = cm.by_weather(old)
        print(f"\nOlder winters, {len(old.f)} forecasts of 0.10\"+ with a gauge day\n\n| | " + " | ".join(NAMES[CODES.index(c)] for c in OLD_AT) + " | All of them |\n|---|---|---|---|---|")
        for s, x in {"All": np.ones(len(old.f), int), **osl}.items():
            print(f"| {s} | " + " | ".join(f"{mornings(old, m)} / {blocks(old, m)}" for p in [*(CODES.index(c) for c in OLD_AT), len(CODES)] for m in [(x == 1) & ((old.place == p) | (p == len(CODES)))]) + " |")
    print("\nMornings with a report and a gauge day (water or snow): " + ", ".join(f"{NAMES[CODES.index(c)]} {mornings(rs, m)}" for c in GAUGE for m in [(rs.place == CODES.index(c)) & np.array([dt.date.fromordinal(d) in known[c] for d in rs.day])]))


def one_a_morning(rs, r, g, k=0):
    """cm.invented gives every forecast of a morning a report of its own; a morning has one. The one of a forecast drawn by lot stands for all."""
    key = np.unique(rs.place * 100_000_000 + rs.day * 10 + k, return_inverse=True)[1]
    order = g.permutation(len(r))
    first = np.empty(key.max() + 1, int)
    first[key[order]] = order
    return r[first[key]]


def tried(job):
    """Counts of the words in some tries: what the slice reads that brings `effect` times as much at one resort (each in turn) or at all; with nothing there, every slice's word."""
    data, private, what, effect, at_one, seeds, draws = job
    base, got = singles(numbers(data), told(cm.reports(private)), cm.weather(data)), collections.Counter()
    dr, (sl, names, sizes) = cm.redraws(base, draws), slices(base)
    for j in seeds:
        g, only = np.random.default_rng(j), j % len(CODES) if at_one else None
        rows, _ = read_slices(base._replace(r=one_a_morning(base, cm.invented(base, g, sl, effect, only, what), g)), dr, dr[:2])
        for q in rows:
            if effect == 1 or q.name == what and (not at_one or q.place == NAMES[only]):
                kind = "" if effect > 1 else "sizes" if q.name in sizes else "weather" if q.name in names else "days ahead" if q.name in LEADS else "parts of the winter"
                got[kind, "all together" if q.place == NAMES[-1] else "a resort", q.word] += 1
    return job[2:5], got


def tried_level(job):
    """How often each level word comes up at a resort when the number sits `low` under the middle of what falls."""
    data, private, low, seeds, draws = job
    ts, k = totals(numbers(data), told(cm.reports(private)))
    dr, got, every = cm.redraws(ts, draws), collections.Counter(), {"every": np.ones(len(ts.f), int)}
    scatter, swing = .7, .2
    middle = np.exp((2 * (.7 * scatter) ** 2 + swing ** 2) / 2)                   # cm.invented sets the average right; the number is meant as the middle outcome
    for j in seeds:
        g = np.random.default_rng(j)
        r = one_a_morning(ts, cm.invented(ts, g, every, middle / (1 - low), None, "every", scatter, swing), g, k)
        for p in range(len(CODES)):
            m = ts.place == p
            got[cm.level(ts.f[m], r[m], ts.winter[m], dr[:, m])[0]] += 1
    return low, got


def tried_older(job):
    """The older winters' word on a slice when the gauges say it brings `effect` times as much at the three places, or nothing is there."""
    data, what, effect, seeds, draws = job
    base, got = old_rows(data, told(gauged(data))), collections.Counter()
    dr = cm.redraws(base, draws)
    for j in seeds:
        g = np.random.default_rng(j)
        with winters(OLDER):
            r = one_a_morning(base, cm.invented(base, g, cm.by_weather(base), effect, None, what), g)
        for (s, p), q in older(base._replace(r=r), dr, dr[:2]).items():
            if s == what or effect == 1:
                got["all together" if p == NAMES[-1] else "a resort", holds(q, True)] += 1
    return (what, effect), got


def tries(data, private, k=36, draws=200):
    """All on the real forecasts and mornings, with invented reports."""
    what, parts = ("coldest third", "northwest wind"), 4
    share = lambda v, words: ", ".join(f"{w} {v[w] / max(sum(v.values()), 1):.0%}" for w in words)  # noqa: E731

    def told_of(got, key):
        v = collections.defaultdict(collections.Counter)
        for (*q, w), n in got.items():
            v[tuple(q)][w] += n
        return v[key]
    with ProcessPoolExecutor(parts) as ex:
        def run(f, jobs):
            total = collections.defaultdict(collections.Counter)
            for key, got in ex.map(f, jobs):
                total[key] += got
            return total
        none = run(tried, [(data, private, what[0], 1, False, range(i, 3 * k, 2 * parts), draws) for i in range(2 * parts)])
        for got in none.values():
            print(f"Nothing there, {3 * k} tries. Each slice's word at a resort, and all together:")
            for kind in ("weather", "parts of the winter", "days ahead", "sizes"):
                one, every = (told_of(got, (kind, x)) for x in ("a resort", "all together"))
                print(f"  {kind}: a resort: {share(one, cm.OUR)}; all together: {share(every, cm.OUR)}; a page: " + ", ".join(f"{(one[w] + every[w]) / 3 / k:.1f} {w}" for w in cm.OUR), flush=True)
        for (s, e, one), got in run(tried, [(data, private, s, e, one, range(i, k, parts), draws) for s in what for e in (1.25, 1.4, 1.6) for one in (True, False) for i in range(parts)]).items():
            print(f"{s} brings {e} times as much at {'one resort' if one else 'all six'}, {k} tries: " + "; ".join(f"{x}: {share(v, cm.OUR)}" for x in ("a resort", "all together") if (v := told_of(got, ("", x)))), flush=True)
        for low, got in run(tried_level, [(data, private, low, range(i, k, parts), draws) for low in (0, .1, .2, .3) for i in range(parts)]).items():
            print(f"The number {low:.0%} under the middle of what falls, {k} tries at each of six: {share(got, ('Runs low', 'About right', 'Not settled', 'Runs high'))}", flush=True)
        for (s, e), got in run(tried_older, [(data, s, e, range(i, k, parts), draws) for s, e in [(what[0], 1)] + [(s, e) for s in what for e in (1.25, 1.4, 1.6)] for i in range(parts)]).items():
            print(f"Older winters, {'nothing there, all seven slices' if e == 1 else f'{s} brings {e} times the water at all three'}, {k} tries, asked about a miss that goes up: "
                  + "; ".join(f"{x}: {share(told_of(got, (x,)), ('Holds in older winters', 'Goes the other way'))}" for x in ("a resort", "all together")), flush=True)


# ---------- the page ----------
pct = lambda v: "-" if np.isnan(v) else f"{100 * v:.0f}%"  # noqa: E731
rng = lambda r: f"{r[0]:.2f} to {r[1]:.2f}"  # noqa: E731
of = lambda v: "-" if np.isnan(v) else f"{v:.2f}"  # noqa: E731
luck = lambda v: "under 1%" if v < .01 else f"{100 * v:.0f}%"  # noqa: E731
YEARS = " | ".join(f"{y}-{(y + 1) % 100}" for y in cm.SIX)


def results(n, have, sky, gauge, old, draws=cm.DRAWS):
    """Everything the page prints."""
    out = {}
    ts, k = totals(n, have)
    dr, alone = cm.redraws(ts, draws), look_totals(ts, k, n.american)
    for p in range(len(CODES)):
        m = ts.place == p
        f, r, y = ts.f[m], ts.r[m], ts.winter[m]
        out["level", p] = dict(read=cm.level(f, r, y, dr[:, m]), alone=float(cm.share_above(alone[m], r, np.ones(len(r)))), n=int(m.sum()), blocks=blocks(ts, m),
                               length=[float(cm.share_above(f[q], r[q], np.ones(q.sum()))) for q in (k[m] == 2, k[m] == 3)],
                               bars={(b, w): cm.said_came(f[q], r[q], b) for b in (6, 12) for w in (0, *cm.SIX) for q in [(y == w) | (w == 0)]}, fix=cm.helps(f, r, y, dr[:, m]))
    del dr
    rs = singles(n, have, sky)
    dr, (sl, names, sizes) = cm.redraws(rs, draws), slices(rs)
    rows, chance = read_slices(rs, dr)
    out["picked"] = [*sizes, *LEADS]                                               # the slices any forecast has something in, with nothing there
    out["slices"], out["luck"], out["names"] = rows, cm.by_luck(rs, sl, chance[:, [s not in out["picked"] for s in sl]]), names
    american, other = rs._replace(f=look(rs, n.american)), own_factor(rs)
    out["american"] = {(s, NAMES[p]): v for s in sl for p, v in enumerate(cm.index(american, sl[s], sized=s not in sizes)[:, -1])}
    out["own"] = {NAMES[p]: float(cm.best(rs.f[rs.place == p], rs.r[rs.place == p])) for p in np.unique(rs.place)}
    out["fix"] = {(q.name, q.place): cm.helps(rs.f[m], rs.r[m], rs.winter[m], dr[:, m], other[m]) for q in rows if q.word != cm.CALM for m in [in_slice(rs, sl, q.name, NAMES.index(q.place))]}
    out["water"] = water_or_snow(rs, n, gauge, dr)
    del dr
    out["older"] = older(old, cm.redraws(old, draws))
    return out


def look_totals(ts, k, table):
    day = dt.date.fromordinal
    return np.array([sum(table[CODES[p], day(d - m), day(d + i)] for i in range(j)) for p, m, d, j in zip(ts.place, ts.lead, ts.day, k)])


def same_way(index, american):
    return bool(american >= SAME if index > 1 else american <= 1 / SAME)


def page(v):
    hits = [q for q in v["slices"] if q.word != cm.CALM]
    tally = lambda picked: " and ".join(f"{sum(q.word == w for q in hits if (q.name in v['picked']) == picked)} {n}" for w, n in ((cm.OUR[1], "leads"), (cm.OUR[0], "steady misses")))  # noqa: E731
    L = ["# Colorado three to eight mornings out: does our snow number miss in a steady way?", "", "Rules: `research/PLAN.md` section 76, stretch C. Script: `research/colorado_far.py`. Shares and totals only; no report is listed. Brackets: 95%. "
         "The number: the middle of the European and the American average at Utah's own level (" + "; ".join(f"{cm.SHORT[c]} {LEVEL[c, 'ecmwf']:.2f} and {LEVEL[c, 'gefs']:.2f}" for c in ah.HOME) + "). Highlands' reports are set against Snowmass's number.", "",
         "## 1. The level", "", "Totals of 2 and 3 mornings, 3\"+ said. Half the reports above the number is right.", "",
         f"| Resort | Word | Reports above the number | {YEARS} | Fell over said | 2 mornings, 3 mornings | The American alone, above | Totals / ten-day blocks |", "|---|---|---|" + "---|" * (len(cm.SIX) + 4)]
    lv = [(p, v["level", p]) for p in range(len(CODES))]
    for p, x in lv:
        word, s, r, over, each = x["read"]
        L.append(f"| {NAMES[p]} | **{word}** | {pct(s)} ({100 * r[0]:.0f} to {100 * r[1]:.0f}) | " + " | ".join(map(pct, each)) + f" | {over:.2f} | {', '.join(map(pct, x['length']))} | {pct(x['alone'])} | {x['n']} / {x['blocks']} |")
    L += ["", "Said / came / both, totals at each size:", "", f"| Resort, size | All | {YEARS} |", "|---|---|" + "---|" * len(cm.SIX)]
    L += [f"| {NAMES[p]}, {b}\"+ | " + " | ".join(" / ".join(map(str, x["bars"][b, w])) for w in (0, *cm.SIX)) + " |" for p, x in lv for b in (6, 12)]
    L += ["", "## 2. The slices", "", f"Single mornings, 1\"+ forecast. The index: what fell in the slice over what the number's misses on the resort's other mornings of that size, that winter, would have given; 1.00 is no difference. "
          f"By weather and by part of the winter there are {tally(False)}; chance alone gives about {v['luck'][0]:.1f} leads and {v['luck'][1]:.2f} steady misses there, before the winters are counted. By size and by days ahead there are {tally(True)}, but these come up "
          "with nothing there too (`tries`): a forecast picked for being big is too big, one picked for being small too small, and nearer runs are sharper. "
          "Highlands and Snowmass share one number, so they are not two confirmations. A morning is counted once at a resort, however many of its six forecasts are in.", "",
          f"| Slice, resort | Word | Index | By chance: this slice, anywhere | {YEARS} | Winters its way | Mornings / ten-day blocks |", "|---|---|---|---|" + "---|" * (len(cm.SIX) + 2)]
    for q in v["slices"]:
        word = f"**{q.word}**" if q.word != cm.CALM else q.word
        L.append(f"| {q.name}, {q.place} | {word} | {q.index:.2f} ({rng(q.range)}) | {luck(q.own)}, {luck(q.whole)} | " + " | ".join(map(of, q.winters)) + f" | {q.same} of {np.sum(~np.isnan(q.winters))} | {q.mornings} / {q.storms} |")
    L += ["", "## 3. Confirming", ""]
    if hits:
        L += ["| Slice, resort | Index | 1. The American alone, same mornings | 2. Older winters | 3. Gauge water over forecast water | Report over gauge water at Utah's ratio |", "|---|---|---|---|---|---|"]
    for q in hits:
        a, old, w = v["american"][q.name, q.place], v["older"].get((q.name, q.place)), v["water"].get((q.name, q.place))
        back = holds(old, q.index > 1) + (f": {old.index:.2f} ({rng(old.range)})" if old else "") if q.name in v["names"] else "Weather slices only"
        L.append(f"| {q.name}, {q.place}: {q.word} | {q.index:.2f} | {of(a)}, " + ("the same way" if same_way(q.index, a) else "**may be the old version's**") + f" | {back} | " + (" | ".join(f"{x:.2f} ({rng(r)})" for x, r in w[:2]) if w else "No gauge close | No gauge close") + " |")
    L += [] if hits else ["No steady miss and no lead: nothing to confirm."]
    L += ["", "## 4. Would a fix have helped?", ""]
    off = [(f"The level, {NAMES[p]}: {x['read'][0]}", x["read"][0], x["fix"], (x["alone"] > .5) != (x["read"][1] > .5), None) for p, x in lv if x["read"][0].startswith("Runs")]
    off += [(f"{q.name}, {q.place}: {q.word}", q.word, v["fix"][q.name, q.place], not same_way(q.index, v["american"][q.name, q.place]), v["own"].get(q.place)) for q in hits]
    if off:
        L += ["One factor, made without the winter it is tried on. A slice's has to beat the resort's own overall factor too; the smaller gain of the two is shown.", "", "| What | Word | Average miss smaller by | Winters nearer | The factor; the resort's own, all its mornings | What follows |", "|---|---|---|---|---|---|"]
        L += [f"| {what} | **{fix[0]}** | {100 * fix[1]:.1f}% ({100 * fix[2][0]:.1f} to {100 * fix[2][1]:.1f}) | {fix[3]} of {fix[4]} | {fix[5]:.2f}{f'; {own:.2f}' if own else ''} | {follows(word, fix[0], alone)} |" for what, word, fix, alone, own in off]
    else:
        L += ["Nothing to fix: no level is off, no slice has a steady miss or a lead."]
    L += ["", "## Beside: the weather slices in 15 older winters", "", "2004-05 to 2018-19, the American control run's water against the gauge by each, 0.10\"+ forecast. One model, water only.", "", "| Slice, resort | Index | By chance as high, as low | Winters its way | Mornings / ten-day blocks |", "|---|---|---|---|---|"]
    L += [f"| {s}, {p} | {q.index:.2f} ({rng(q.range)}) | {luck(q.up)}, {luck(q.down)} | {q.same[0]} of {q.same[1]} | {q.mornings} / {q.storms} |" for (s, p), q in v["older"].items()]
    L += ["", "## Beside: water or snow, the weather slices", "", "The six winters, where a gauge is close.", "", "| Slice, resort | Gauge water over forecast water | Report over gauge water at Utah's ratio | Mornings |", "|---|---|---|---|"]
    L += [f"| {s}, {p} | " + " | ".join(f"{x:.2f} ({rng(r)})" for x, r in q[:2]) + f" | {q[2]} |" for (s, p), q in v["water"].items() if s in v["names"]]
    return "\n".join(L) + "\n"


def table(v):
    """Every slice's row for research-data."""
    rows = [["stretch", "slice", "resort", "index", "low", "high", "chance_slice", "chance_anywhere", *(f"w{y}" for y in cm.SIX), "winters_its_way", "mornings", "blocks", "american_alone", "word"]]
    r3 = lambda x: "" if np.isnan(x) else f"{x:.3f}"  # noqa: E731
    return rows + [["C", q.name, q.place, *map(r3, (q.index, *q.range, q.own, q.whole, *q.winters)), q.same, q.mornings, q.storms, r3(v["american"][q.name, q.place]), q.word] for q in v["slices"]]


def read(data, private, out, draws=cm.DRAWS):
    gauge = gauged(data)
    v = results(numbers(data), cm.reports(private), cm.weather(data), gauge, old_rows(data, gauge), draws)
    out.write_text(page(v))
    with open(out.with_suffix(".csv"), "w", newline="") as h:
        csv.writer(h, lineterminator="\n").writerows(table(v))


def main(argv):
    path = pathlib.Path
    if len(argv) == 3 and argv[0] == "pull":
        pull(path(argv[1]), path(argv[2]))
    elif len(argv) == 4 and argv[0] == "level":
        level(path(argv[1]), path(argv[2]), argv[3])
    elif len(argv) == 3 and argv[0] == "counts":
        counts(path(argv[1]), argv[2])
    elif len(argv) == 3 and argv[0] == "tries":
        tries(path(argv[1]), argv[2])
    elif len(argv) == 5 and argv[0] == "read" and argv[4] == "--reviewed":
        read(path(argv[1]), argv[2], path(argv[3]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
