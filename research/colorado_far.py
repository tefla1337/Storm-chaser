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
LEVEL = cm.LEVEL                                                                  # measured here: `level`
UNSTEADY = .10                                                                    # a level that moves by more than this between halves of the fall, or near and far, is called unsteady
SINGLES = range(3, 9)                                                             # report mornings after the run's date, one at a time: the slices
LEADS = {"first due 3 or 4 mornings out": (3, 4), "5 or 6 mornings out": (5, 6), "7 or 8 mornings out": (7, 8)}
SIZES = {'3 to 5"': (2.5, 5.5), '6 to 11"': (5.5, 11.5), '12"+': (11.5, np.inf)}  # totals of 2 and 3 mornings, as said in whole inches
GAUGE = {"STORM": "825:CO:SNTL", "CABTP": "335:CO:SNTL", "CO070": "415:CO:SNTL", "SCEC2": "505:CO:SNTL"}      # Tower, Berthoud Summit, Copper Mountain, Grizzly Peak
OLDER, OLD_AT = tuple(range(2004, 2019)), ("STORM", "CABTP", "CO070")             # the control run's water is held at these three; Copper's in storm-ski's "SCEC2" column
TENTHS = 10                                                                       # water is read in tenths of an inch, so a wet morning (0.10") and the sizes (0.30", 0.60") are cm.WET and cm.BANDS
CODES, NAMES = list(cm.PLACES), cm.WHERE
TITLE = "Three to eight mornings out"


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
Numbers = collections.namedtuple("Numbers", "ours european american water ratio") # each {(place, issue date, report morning): value}: inches, each family alone, raw inches of water, Utah's inches an inch of water


def numbers(data):
    """The ensembles' one number for report mornings 3 to 9: the middle of the two averages, each at Utah's own level there. Highlands is read against Snowmass's."""
    fc, out = o.load(data, cm.SIX, ("utah", "water"), folder=FOLDER), Numbers({}, {}, {}, {}, {})
    for _, c, d in sorted(k for k in fc if k[0] == "ecmwf" and ("gefs", *k[1:]) in fc):
        snow, wet = (np.array([fc[f, c, d][what].mean(1) for f in o.FAMS]) for what in ("utah", "water"))
        up = snow * np.array([[LEVEL[c, f]] for f in o.FAMS])
        for place in (c, "HIGH") if c == "SMASS" else (c,):
            for m in range(3, 10):
                k, i = (place, d, d + cm.D1 * m), m - o.MORNINGS[0]
                for table, v in zip(out, (up[:, i].mean(), *(up[list(o.FAMS).index(f), i] for f in ("ecmwf", "gefs")), wet[:, i].mean(), snow[:, i].sum() / max(wet[:, i].sum(), 1e-9))):
                    table[k] = float(v)
    return out


def singles(number, have, sky):
    """Rows of the mornings the slices are read on."""
    return cm.rows({k: v for k, v in number.items() if (k[2] - k[1]).days in SINGLES}, have, sky)


def totals(number, have):
    """(Rows of totals of 2 and 3 mornings, how many mornings each): first due 3 to 8 mornings after the run, the last 9 at most, 3"+ said. A total with a report missing is left out; day and lead are its first morning's."""
    parts, size = [], []
    for k, firsts in o.WINDOWS.items():
        run = lambda c, table, d, k=k: sum(table[c][d + cm.D1 * i] for i in range(k)) if all(d + cm.D1 * i in table[c] for i in range(k)) else None  # noqa: E731
        said = {(c, d, a): sum(number[c, d, a + cm.D1 * i] for i in range(k)) for c, d, a in number if (a - d).days in firsts}
        came = {c: {d: v for d in have[c] if (v := run(c, have, d)) is not None} for c in have}
        rs = cm.rows({q: v for q, v in said.items() if v >= 2.5}, came, lambda *_: None)
        parts.append(rs)
        size.append(np.full(len(rs.f), k))
    return cm.Rows(*map(np.concatenate, zip(*parts))), np.concatenate(size)


def look(rs, table):
    """Another of the tables on the same rows."""
    day = dt.date.fromordinal
    return np.array([table[CODES[p], day(d - k), day(d)] for p, k, d in zip(rs.place, rs.lead, rs.day)])


def some(rs, m):
    return cm.Rows(*(x[m] for x in rs))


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


def old_numbers(data, leads=SINGLES):
    """{(place, issue date, report morning): tenths of an inch of water}, the American control run of 15 older winters, over the report's 24 hours."""
    mm = collections.defaultdict(dict)
    with gzip.open(data / "storm-ski/gefs.csv.gz", "rt") as h:
        for r in csv.DictReader(h):
            if r["kind"] == "p" and cm.winter(d := dt.date.fromisoformat(r["run"])) in OLDER:
                for c in OLD_AT:
                    mm[c, d][int(r["hour"])] = float(r[cm.WEATHER_AT[c]]) if r[cm.WEATHER_AT[c]] else np.nan
    out = {}
    for (c, d), v in mm.items():
        for m in leads:
            end = 24 * m + ah.CLOCK                                               # the report's morning, 5 am MST
            x = [v.get(h, np.nan) for h in range(end - 18, end + 1, 6)]           # each is the six hours to it
            if not np.isnan(x).any():
                out[c, d, d + cm.D1 * m] = sum(x) / 25.4 * TENTHS
    return out


def old_rows(data, gauge, leads=SINGLES):
    """Rows of the older winters' wet mornings, forecast and gauge in tenths of an inch."""
    return cm.rows(old_numbers(data, leads), {c: {d: v * TENTHS for d, v in gauge.get(c, {}).items() if cm.winter(d) in OLDER} for c in CODES}, cm.weather(data))


Old = collections.namedtuple("Old", "index range up down same mornings storms")   # up, down: how often chance alone gives one as high, as low


def older(rs, dr, ranges=None):
    """{(slice, resort): Old} on the older winters, weather slices only. ranges: the redraws the printed ranges come from, if fewer do."""
    with winters(OLDER):
        sl, b, by = cm.with_mild(cm.by_weather(rs)), cm.blocks(rs), dr if ranges is None else ranges
        turn = cm.turned(rs, sl, len(dr.times))[..., -1]
        drawn = np.array([[cm.index(rs, sl[s], w)[:, -1] for s in sl] for w in by.times[:, by.block]])
        out = {}
        for i, s in enumerate(sl):
            real, held = cm.by_winter(rs, sl[s]), cm.mornings(rs, sl[s] == 1)
            for p in [len(CODES), *(CODES.index(c) for c in OLD_AT)]:
                v, t, known = real[p, -1], turn[:, i, p], real[p, :-1][~np.isnan(real[p, :-1])]
                m = (sl[s] == 1) & ((rs.place == p) | (p == len(CODES)))
                out[s, NAMES[p]] = Old(v, tuple(np.nanquantile(drawn[:, i, p], [.025, .975])), float(np.mean(t >= v)), float(np.mean(t <= v)), (int(((known > 1) == (v > 1)).sum()), len(known)), int(held[p, -1]), len(np.unique(b[m])))
    return out


def holds(q, up):
    """The older winters' word on a miss that goes up (or down)."""
    if q is None:
        return "No gauge that far back"
    return cm.HOLDS if (q.up if up else q.down) < .05 else "Goes the other way" if (q.down if up else q.up) < .05 else "Can't tell"


def water_or_snow(rs, n, gauge, dr):
    """{(slice, resort): ((index, range) of the gauge's water over the forecast's, the same of the report over the gauge's water at Utah's ratio, mornings)}, the slices, where a gauge is close.
    Water is put on the number's own scale, one factor a resort, so that the index holds a thin sample as firmly as it does the number; the second isn't sorted by size, which there would be the size of what fell."""
    day, sl = dt.date.fromordinal, cm.with_mild(cm.slices(rs))
    wet = np.array([gauge.get(CODES[p], {}).get(day(d), np.nan) for p, d in zip(rs.place, rs.day)])
    k = ~np.isnan(wet)
    q, wet, said, ratio, w, sl = some(rs, k), wet[k], look(rs, n.water)[k], look(rs, n.ratio)[k], dr.times[:, dr.block[k]], {s: x[k] for s, x in sl.items()}
    up = np.bincount(q.place, q.f, len(CODES)) / np.maximum(np.bincount(q.place, said, len(CODES)), 1e-9)
    pair = (q._replace(f=said * up[q.place], r=wet * up[q.place]), True), (q._replace(f=wet * ratio), False)
    out = {}
    for s in sl:
        both = []
        for x, sized in pair:
            both.append((cm.index(x, sl[s], sized=sized)[:, -1], np.array([cm.index(x, sl[s], j, sized)[:, -1] for j in w])))
        for p in [len(CODES), *(CODES.index(c) for c in GAUGE)]:
            if (m := cm.mornings(q, sl[s] == 1)[p, -1]):
                out[s, NAMES[p]] = (*((v[p], tuple(np.nanquantile(drawn[:, p], [.025, .975]))) for v, drawn in both), int(m))
    return out


span = lambda x: f"{x[0]:.2f} ({x[1][0]:.2f} to {x[1][1]:.2f})"  # noqa: E731


def checked(back):
    """(headings, f(slice, place, goes up) -> cells): the older winters' word on a slice, for a Stretch's extra. back: older()'s."""
    return ["15 older winters, water"], lambda s, p, up: ["Not a weather slice" if s in cm.PARTS else holds(q := back.get((s, p)), up) + (f": {span(q)}" if q else "")]


def beside(back, which):
    L = ["## Beside: the weather slices in 15 older winters", "", f"2004-05 to 2018-19, the American control run's water {which} mornings out against the gauge by each, 0.10\"+ forecast. One model, water only.", "",
         *cm.head("Slice", "Where", "Index (95%)", "By chance as high, as low", "Winters its way", "Mornings / blocks")]
    return [*L, *(cm.row(s, p, span(q), f"{cm.odd(q.up)}, {cm.odd(q.down)}", f"{q.same[0]} of {q.same[1]}", f"{q.mornings} / {q.storms}") for (s, p), q in back.items())]


# ---------- the stretch, its counts, its tries ----------
def stretch(n, have, sky, extra=None):
    each = lambda number: (singles(number, have, sky), totals(number, have)[0])  # noqa: E731
    lv, key = totals(n.ours, have)
    number = "The number: the middle of the European and the American average at Utah's own level (" + "; ".join(f"{cm.SHORT[c]} {LEVEL[c, 'ecmwf']:.2f} and {LEVEL[c, 'gefs']:.2f}" for c in ah.HOME) + "). Highlands is read against Snowmass's number, so they are not two confirmations. " \
             "The level is read on totals of 2 and 3 mornings, the slices on single mornings, up to six runs each."
    return cm.Stretch("C", TITLE, number, singles(n.ours, have, sky), lv, key, SIZES, LEADS, (6, 12), {"The European alone": (*each(n.european), False), "The American alone": (*each(n.american), True)}, extra)


def counts(data, private):
    n, have, known = numbers(data), cm.exists(cm.reports(private)), gauged(data)
    print("\n".join(cm.counts(st := stretch(n, have, cm.weather(data)))))
    old, rs = old_rows(data, cm.exists(known)), st.rs
    with winters(OLDER):
        osl, b, at = cm.by_weather(old), cm.blocks(old), [*(CODES.index(c) for c in OLD_AT), len(CODES)]
        print(f"Older winters, {len(old.f)} forecasts of 0.10\"+ with a gauge day: mornings / ten-day blocks\n\n" + "\n".join(cm.head("", *(NAMES[p] for p in at))))
        for s, x in {"All": np.ones(len(old.f), int), **osl}.items():
            print(cm.row(s, *(f"{cm.mornings(old, x == 1)[p, -1]} / {len(np.unique(b[(x == 1) & ((old.place == p) | (p == len(CODES)))]))}" for p in at)))
    print("\nMornings with a report and a gauge day (water or snow): " + ", ".join(f"{NAMES[CODES.index(c)]} {cm.mornings(rs, np.array([dt.date.fromordinal(d) in known[c] for d in rs.day]))[CODES.index(c), -1]}" for c in GAUGE))


def tried_older(job):
    """The older winters' word on a slice when the gauges say it brings `effect` times as much at the three places, or nothing is there."""
    data, what, effect, seeds, draws = job
    base, got = old_rows(data, cm.exists(gauged(data))), collections.Counter()
    dr = cm.redraws(base, draws)
    with winters(OLDER):
        sl = cm.by_weather(base)
    for j in seeds:
        with winters(OLDER):
            r = cm.invented(base, np.random.default_rng(j), sl, effect, None, what)
        for (s, p), q in older(base._replace(r=r), dr, cm.Draws(dr.times[:2], dr.block)).items():
            if s == what or effect == 1:
                got["all together" if p == NAMES[-1] else "a resort", holds(q, True)] += 1
    return (what, effect), got


def tries(data, private, k=40, draws=200, workers=4):
    st = stretch(numbers(data), cm.exists(cm.reports(private)), cm.weather(data))
    with ProcessPoolExecutor(workers) as ex:
        print("\n".join(cm.tries(ex, st, k)), flush=True)
        jobs, total = [(data, s, e, range(i, k, workers), draws) for s, e in [("coldest third", 1)] + [(s, e) for s in ("coldest third", "northwest side") for e in (1.25, 1.4, 1.6)] for i in range(workers)], collections.defaultdict(collections.Counter)
        for key, got in ex.map(tried_older, jobs):
            total[key] += got
    print(f"\nOlder winters, {k} tries, asked about a miss that goes up:\n\n" + "\n".join(cm.head("Planted at all three", "Where", "Holds in older winters", "Goes the other way")))
    for (s, e), got in total.items():
        for x in ("a resort", "all together"):
            whole = sum(v for q, v in got.items() if q[0] == x)
            print(cm.row("nothing, every weather slice" if e == 1 else f"{s}, {e} times", x, *(f"{got[x, w] / whole:.0%}" for w in ("Holds in older winters", "Goes the other way"))))


# ---------- the read ----------
def results(n, have, sky, gauge, old, shifts=cm.SHIFTS, draws=cm.DRAWS):
    """[(lines, table)] of the page: the stretch, then the two checks that need gauges for every weather slice."""
    back, rs = older(old, cm.redraws(old, draws)), singles(n.ours, have, sky)
    wet = water_or_snow(rs, n, gauge, cm.redraws(rs, draws))
    heads, first = checked(back)
    heads += ["Gauge water over forecast water", "Report over gauge water at Utah's ratio"]
    extra = lambda s, p, up: first(s, p, up) + (list(map(span, wet[s, p][:2])) if (s, p) in wet else ["No gauge close"] * 2)  # noqa: E731
    L = beside(back, "3 to 8")
    L += ["", "## Beside: water or snow", "", "The six winters, where a gauge is close.", "", *cm.head("Slice", "Where", *heads[1:], "Mornings")]
    L += [cm.row(s, p, *map(span, q[:2]), q[2]) for (s, p), q in wet.items()]
    return [cm.section(stretch(n, have, sky, (heads, extra)), shifts, draws), (L, [])]


def read(data, private, out, *how):
    gauge = gauged(data)
    cm.write(out, "Colorado three to eight mornings out: does our snow number miss in a steady way?", "colorado_far.py", results(numbers(data), cm.reports(private), cm.weather(data), gauge, old_rows(data, gauge), *how))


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
