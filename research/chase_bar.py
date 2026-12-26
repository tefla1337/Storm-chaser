#!/usr/bin/env python3
"""When is a storm good enough to spend one of the winter's two or three chases on? Rules, readings and limits: research/PLAN.md section 35. One-off.

Usage:
    chase_bar.py counts DATA                  winters, gaps and trips a winter; never an amount
    chase_bar.py tries                        invented winters: how often each reading would come out right
    chase_bar.py score  DATA OUT.md --reviewed
    chase_bar.py bars   DATA --reviewed       this winter's table alone: what a trip has to beat, by date and chases left
    chase_bar.py live   DATA --reviewed       how to measure a trip of this winter the way the table was: factors, and the line at each distance
    chase_bar.py older  DATA [--reviewed]     the newer winters' bars tried on winters before 2004-05; without --reviewed, counts only

DATA holds alta_collins_daily.csv (climo branch, data/), rb_daily.csv (research-data, rendezvous-bowl/) and ensembles/daily/ (research-data); for `older` also
USC00420072.csv, NOAA's observer at Alta (www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USC00420072.csv).

A trip is three report mornings in a row at one place; its size is the snow in those three reports, the 3-day window of pipeline/RARITY.md section 5.
Mornings are counted from Dec 15 (morning 0) by winter; a winter is named by the year it starts in.
"""
import collections
import csv
import datetime as dt
import gzip
import multiprocessing
import pathlib
import sys

import numpy as np

D1 = dt.timedelta(days=1)
PLACES = ("Alta", "Jackson")
WINTERS = tuple(range(2004, 2026))                      # both places on record
SIX = tuple(range(2020, 2026))                          # past ensembles on file
ERAS = ((2020, 2021, 2022), (2023, 2024, 2025))         # section 14: the European ensemble changed in between
FIRST, LAST = (12, 15), (4, 10)                         # first mornings a trip may have
FLOOR = 12.0                                            # inches in three mornings that a trip must beat to be worth anything
OKAY = 20.0                                             # Aybars's low end for a longer trip
LATE = (3, 15)                                          # after this date "beat the winter so far" takes anything OKAY
COMMIT = 3                                              # days between the call and the first ski morning
SMALL, BIG = .75, 1.25                                  # how far the winter so far may move a bar
DRAWS, SEED, COPIES, NEAREST = 10_000, 20261226, 20, 40
MIN_EPISODES = 20
OPEN_NOW = (((12, 26), (1, 19)), ((2, 3), (2, 11)), ((2, 22), (4, 12)))   # live/season-2026-27.md, less the February SLC trip
SHOW = ((12, 27), (1, 5), (1, 14), (2, 3), (2, 22), (3, 8), (3, 22), (4, 5))


def winter(d):
    return d.year - (d.month < 7)


def date(w, md):
    return dt.date(w + (md[0] < 7), *md)


def at(w, d):
    """Morning number of date d in winter w."""
    return (d - dt.date(w, *FIRST)).days


# ---------- the records ----------
def load(data):
    """{place: {report morning: inches}}. Alta's rows carry the day the snow fell, so the report is the next morning's (clocks/CLOCKS.md);
    before 2019-20 its file lists snowy days only, and a day it leaves out had no new snow (pipeline/build_climo.py). Also Alta's light snow, by the same mornings."""
    alta, light, bowl = {}, {}, {}
    with open(data / "alta_collins_daily.csv") as h:
        for r in csv.DictReader(h):
            d, snow, water = dt.date.fromisoformat(r["date"]) + D1, float(r["new_snow"]), float(r["new_water"])
            alta[d], light[d] = snow, snow if snow and 0 < water / snow <= .10 else 0.0
    for w in WINTERS:
        for i in range((dt.date(w + 1, 4, 30) - dt.date(w, 11, 1)).days + 1):
            for v in (alta, light):
                v.setdefault(dt.date(w, 11, 1) + D1 * i, 0.0)
    with open(data / "rb_daily.csv") as h:
        for r in csv.DictReader(h):
            if r["bowl_in"]:
                bowl[dt.date.fromisoformat(r["date"])] = float(r["bowl_in"])
    return {"Alta": alta, "Jackson": bowl}, light


def total(days, d, n=3):
    v = [days.get(d + D1 * i) for i in range(n)]
    return None if None in v else sum(v)


def open_day(d, n, windows):
    """All n mornings from d inside one open stretch; no windows: any first morning from FIRST to LAST."""
    w = winter(d)
    if not date(w, FIRST) <= d <= date(w, LAST):
        return False
    return not windows or any(date(w, a) <= d and d + D1 * (n - 1) <= date(w, b) for a, b in windows)


def on_offer(snow, w, n=3, windows=None, places=PLACES):
    """{first morning: (inches, place)}: the better of the places, every open first morning of winter w."""
    out, d = {}, date(w, FIRST)
    while d <= date(w, LAST):
        if open_day(d, n, windows):
            got = [(t, p) for p in places if (t := total(snow[p], d, n)) is not None]
            if got:
                out[d] = max(got, key=lambda x: x[0])
        d += D1
    return out


def trips(offer, n=3):
    """The offers with nothing bigger within 2n-2 days either side, taken in date order; an equal one that close behind a kept trip is the same trip. So two trips are 2n-1 days apart or more."""
    near, out, kept = 2 * n - 2, {}, None
    for d, (v, p) in sorted(offer.items()):
        around = [offer[e][0] for i in range(1, near + 1) for e in (d - D1 * i, d + D1 * i) if e in offer]
        if all(v >= x for x in around) and (kept is None or (d - kept).days > near):
            out[d], kept = (v, p), d
    return out


# ---------- the bars ----------
def worth(v, floor=FLOOR, cap=None):
    return max(0.0, min(v, cap or v) - floor)


def bars(train, k, n=3, floor=FLOOR, cap=None, last=None):
    """[chases left - 1][morning] -> inches a trip must reach to be worth a chase, from the training winters.
    train: a list of {morning: inches}, one a winter. A saved chase is worth what the training winters gave, on average, from the next morning on."""
    last = last or max((max(t) for t in train if t), default=0)
    gap = 2 * n - 1
    v = np.zeros((k + 1, last + gap + 2))
    out = np.zeros((k, last + 1))
    for i in range(last, -1, -1):
        here = [worth(t[i], floor, cap) for t in train if i in t]
        quiet = len(train) - len(here)
        for j in range(1, k + 1):
            wait, then = v[j, i + 1], v[j - 1, i + gap]
            v[j, i] = (quiet * wait + sum(max(x + then, wait) for x in here)) / len(train)
            out[j - 1, i] = floor + max(0.0, wait - then)
    return out


def fixed_bar(train, k, floor=FLOOR, cap=None):
    """The one bar, in whole inches, that would have earned most on the training winters (ties: the lower)."""
    def earned(b):
        return sum(sum(worth(x, floor, cap) for x in [v for _, v in sorted(t.items()) if v >= b][:k]) for t in train)
    return max(range(int(floor), 71), key=lambda b: (round(earned(b), 6), -b))


def walk(t, k, need):
    """The chases taken in one winter, in order: [(morning, inches)]. need(morning, chases left) -> the bar. Sees one trip at a time."""
    out = []
    for i, v in sorted(t.items()):
        if len(out) < k and v >= need(i, k - len(out)) and v > 0:
            out.append((i, v))
    return out


def so_far(snow, w, upto, places=PLACES, others=WINTERS, since=(11, 1)):
    """Snow from Nov 1 (or `since`) to a morning, over the other winters' average to the same date; the places' shares averaged."""
    n = (upto - dt.date(w, *since)).days + 1

    def run(p, y):
        days, a = snow[p], dt.date(y, *since)
        v = [days.get(a + D1 * i) for i in range(n)]
        v = [x for x in v if x is not None]
        return np.mean(v) if v else np.nan
    return float(np.mean([run(p, w) / np.nanmean([run(p, y) for y in others if y != w]) for p in places]))


def nudge(r):
    return min(BIG, max(SMALL, (1 + r) / 2))


# ---------- redraws ----------
def span(x, stat=np.mean, seed=SEED, q=(2.5, 97.5)):
    """95% range of stat over whole rows redrawn (a row is a winter, or an episode)."""
    x = np.asarray(x, float)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, len(x), (DRAWS, len(x)))
    got = x[pick].mean(1) if stat is np.mean else np.array([stat(x[p]) for p in pick])
    got = got[np.isfinite(got)]
    return tuple(float(q) for q in np.percentile(got, q))


def wide(x):
    """99% range, for one way against another: their bars share winters, so the 95% one held the true lead only 80 to 93 times in 100 on invented winters (99%: 88 to 91 over one fixed bar)."""
    return span(x, q=(.5, 99.5))


def ranks(v):
    v = np.asarray(v, float)
    return np.array([(v < x).sum() + ((v == x).sum() + 1) / 2 for x in v])


def together(xy):
    """Spearman's rank correlation of the two columns."""
    a, b = ranks(xy[:, 0]), ranks(xy[:, 1])
    return float(np.corrcoef(a, b)[0, 1]) if a.std() and b.std() else np.nan


# ---------- question 1: which way of choosing ----------
WAYS = ("Best in hindsight", "Falling bar", "One fixed bar", "First good one, 20\"+", "Beat the winter so far", "Falling bar, moved by the winter so far",
        "Falling bar, told the winter's total", "Dates picked blind")


def good_one(n, floor):
    """What "a good one" is: 20" in three mornings, the same pace over five, and never less than 8" above the floor in use."""
    return max(OKAY * n / 3, floor + OKAY - FLOOR)


def choose(snow, k, n=3, windows=None, floor=FLOOR, cap=None, winters=WINTERS, places=PLACES):
    """{way: {winter: [(morning, inches)]}}; "Dates picked blind" holds the average worth of an open date instead. Every bar comes from the other winters."""
    offers = {w: on_offer(snow, w, n, windows, places) for w in winters}
    have = {w: {at(w, d): v for d, (v, _) in trips(offers[w], n).items()} for w in winters}
    last = max(max(t) for t in have.values())
    okay = good_one(n, floor)
    out = {way: {} for way in WAYS}
    for w in winters:
        t, train = have[w], [have[y] for y in winters if y != w]
        b, one = bars(train, k, n, floor, cap, last), fixed_bar(train, k, floor, cap)
        whole = nudge(so_far(snow, w, date(w, (4, 12)), places, winters))
        moved = {i: nudge(so_far(snow, w, date(w, FIRST) + D1 * (i - COMMIT), places, winters)) if i >= at(w, dt.date(w + 1, 1, 1)) else 1.0 for i in t}
        past = {i: max([total(snow[p], d, n) or 0 for p in places for d in (dt.date(w, 11, 15) + D1 * j for j in range(150)) if at(w, d) <= i - (2 * n - 1)], default=0) for i in t}
        late = at(w, date(w, LATE))
        out["Best in hindsight"][w] = sorted(sorted(t.items(), key=lambda x: (-worth(x[1], floor, cap), x[0]))[:k])
        out["Falling bar"][w] = walk(t, k, lambda i, left: b[left - 1, i])
        out["One fixed bar"][w] = walk(t, k, lambda i, left: one)
        out["First good one, 20\"+"][w] = walk(t, k, lambda i, left: okay)
        out["Beat the winter so far"][w] = walk(t, k, lambda i, left: okay if i > late else max(floor, past[i] + .01))
        out["Falling bar, moved by the winter so far"][w] = walk(t, k, lambda i, left: b[left - 1, i] * moved[i])
        out["Falling bar, told the winter's total"][w] = walk(t, k, lambda i, left: b[left - 1, i] * whole)
        out["Dates picked blind"][w] = k * float(np.mean([worth(v, floor, cap) for v, _ in offers[w].values()]))
    return out, have


def earned(got, floor=FLOOR, cap=None):
    return got if isinstance(got, float) else sum(worth(v, floor, cap) for _, v in got)


def say_way(over_first, over_fixed):
    """99% ranges of the falling bar's lead over the two simple ways."""
    if over_first[0] > 0 and over_fixed[0] > 0:
        return "The falling bar is better than both simple ways"
    if over_first[0] > 0:
        return "Waiting is better than taking the first good one; a bar that falls is not shown better than one fixed bar"
    return "Not shown"


# ---------- question 2: does the winter so far say what is ahead ----------
def ahead(snow, md, winters, places=PLACES, n=3, since=(11, 1)):
    """Rows (winter, snow so far over usual, worth of the two best trips still ahead) on a date, for trips that can still be called."""
    out = []
    for w in winters:
        d = date(w, md)
        t = {i: v for i, v in ((at(w, x), v) for x, (v, _) in trips(on_offer(snow, w, n, None, places), n).items()) if i >= at(w, d) + COMMIT}
        out.append((w, so_far(snow, w, d, places, winters, since), sum(sorted((worth(v) for v in t.values()), reverse=True)[:2])))
    return out


def say_ahead(r):
    return "Tells something" if r[0] > 0 else "Points the other way" if r[1] < 0 else "Not shown"


# ---------- the past ensembles ----------
def forecasts(data):
    """{(place, winter, issue): [family, day 1 to 13]} mean water of the members at the chart's cell. Day k is in the report of the morning k+1 days after the issue date."""
    part = collections.defaultdict(lambda: np.full((2, 14), np.nan))
    name = {"CLN": "Alta", "689:WY:SNTL": "Jackson"}
    for w in SIX:
        for f, fam in enumerate(("ecmwf", "gefs")):
            with gzip.open(data / f"ensembles/daily/{w}-{fam}.csv.gz", "rt") as h:
                rd = csv.reader(h)
                next(rd)
                for issue, place, k, read, *v in rd:
                    if read == "chart" and "" not in v:
                        part[name[place], w, dt.date.fromisoformat(issue)][f, int(k)] = np.mean([float(x) for x in v])
    return dict(part)


BLOCKS = {"near": (2, 6), "far": (7, 13)}


def factors(fc, snow):
    """{(place, winter, block): [family]}: inches at the stake for an inch of forecast water, from the other two winters of the winter's era."""
    top, under = collections.Counter(), collections.defaultdict(lambda: np.zeros(2))
    for (p, w, issue), x in fc.items():
        for b, (lo, hi) in BLOCKS.items():
            for k in range(lo, hi + 1):
                got = snow[p].get(issue + D1 * (k + 1))
                if got is not None and np.isfinite(x[:, k]).all():
                    top[p, w, b] += got
                    under[p, w, b] += x[:, k]
    out = {}
    for era in ERAS:
        for w in era:
            for p in PLACES:
                for b in BLOCKS:
                    others = [y for y in era if y != w]
                    out[p, w, b] = sum(top[p, y, b] for y in others) / sum(under[p, y, b] for y in others)
    return out


def call(fc, fac, p, w, issue, k):
    """Forecast inches of the trip whose first morning is k+1 days after the issue date."""
    b = "near" if k <= 4 else "far"
    x = fc.get((p, w, issue))
    v = np.nan if x is None else float(np.mean(x[:, k:k + 3].sum(1) * fac[p, w, b]))
    return v


def best_call(fc, fac, w, issue, ks):
    got = [(call(fc, fac, p, w, issue, k), p, k) for p in PLACES for k in ks]
    got = [g for g in got if np.isfinite(g[0])]
    return max(got, key=lambda g: g[0]) if got else None


def issues(fc, w):
    return sorted({i for p, y, i in fc if y == w})


def fell(snow, p, d, slack=1):
    """The best three mornings at the place that start within a day of the named one."""
    v = [t for j in range(-slack, slack + 1) if (t := total(snow[p], d + D1 * j)) is not None]
    return max(v) if v else None


def episodes(fc, fac, snow, bigger=1.25):
    """A decent trip 3 to 5 days off while a bigger one shows 8 to 12 days off. They start 5 days apart or more, so the mornings read
    for one, a day either side, are never the other's. The first such day counts; the next can come 10 days later."""
    out = []
    for w in SIX:
        skip = None
        for issue in issues(fc, w):
            if skip and issue < skip:
                continue
            a = best_call(fc, fac, w, issue, (2, 3, 4))
            b = a and best_call(fc, fac, w, issue, range(max(7, a[2] + 5), 12))
            if not a or not b or a[0] < FLOOR or b[0] < bigger * a[0] or issue + D1 * (a[2] + 1) < date(w, FIRST):
                continue
            x, y = fell(snow, a[1], issue + D1 * (a[2] + 1)), fell(snow, b[1], issue + D1 * (b[2] + 1))
            if x is None or y is None:
                continue
            anywhere = [t for p in PLACES for j in range(-2, 3) if a[2] + 4 <= b[2] + j and (t := total(snow[p], issue + D1 * (b[2] + 1 + j))) is not None]
            out.append({"winter": w, "issue": issue, "near": a, "far": b, "near fell": x, "far fell": y, "far, free to re-aim": max(anywhere)})
            skip = issue + D1 * 10
    return out


def say_episodes(n, r):
    if n < MIN_EPISODES:
        return "Counts only"
    return "The later, bigger one usually won" if r[0] > .5 else "The nearer one usually won" if r[1] < .5 else "Not decided"


# ---------- question 4: with real forecasts ----------
def pairs(fc, fac, snow):
    """Every issue day's better trip for COMMIT days on: (winter, issue, forecast inches, what fell there)."""
    out = []
    for w in SIX:
        for issue in issues(fc, w):
            g = best_call(fc, fac, w, issue, (COMMIT - 1,))
            v = g and total(snow[g[1]], issue + D1 * COMMIT)
            if v is not None and date(w, FIRST) <= issue + D1 * COMMIT <= date(w, LAST):
                out.append((w, issue, g[0], v))
    return out


def line(ps):
    """(intercept, slope) of what fell on what was called."""
    x, y = np.array([p[2] for p in ps]), np.array([p[3] for p in ps])
    b = ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
    return float(y.mean() - b * x.mean()), float(b)


def as_called(have, ps, seed=SEED):
    """COPIES versions of every winter in which each trip's size is only known through a forecast: a past call is drawn from the NEAREST pairs whose
    outcome was closest to the trip's, and turned into the snow such a call brought on average. {winter: [{morning: honest forecast}]}"""
    rng = np.random.default_rng(seed)
    a, b = line(ps)
    x, y = np.array([p[2] for p in ps]), np.array([p[3] for p in ps])
    out = {}
    for w, t in have.items():
        pools = {i: np.argsort(np.abs(y - v), kind="stable")[:NEAREST] for i, v in t.items()}
        out[w] = [{i: max(0.0, a + b * x[rng.choice(pools[i])]) for i in t} for _ in range(COPIES)]
    return out


def called_bars(have, ps, k, w=None, n=3):
    """The bars when sizes are only forecast, and winter w's own copies. With w, neither its snow nor its forecasts are in its bars."""
    copies = as_called(have, [p for p in ps if p[0] != w])
    return bars([c for y in have if y != w for c in copies[y]], k, n, last=max(max(t) for t in have.values())), copies.get(w)


def with_forecasts(have, ps, k):
    """{winter: average worth over the copies}, called on the forecast, paid in what fell; and the (forecast, fell) of every trip taken and the chases used."""
    pay, got, used = {}, [], []
    for w, t in have.items():
        b, mine = called_bars(have, ps, k, w)
        each = []
        for c in mine:
            took = walk(c, k, lambda i, left: b[left - 1, i])
            each.append(sum(worth(t[i]) for i, _ in took))
            got += [(v, t[i]) for i, v in took]
            used.append(len(took))
        pay[w] = float(np.mean(each))
    return pay, got, float(np.mean(used))


def rehearsal(fc, fac, snow, have, ps, k=2):
    """The six winters as they would have gone: each day the trip COMMIT days on is called, if no better one shows in the next four days, against the bar from the other winters."""
    out = {}
    for w in SIX:
        a, b = line([p for p in ps if p[0] != w])
        need, _ = called_bars(have, ps, k, w)
        took, skip = [], None
        for issue in issues(fc, w):
            d = issue + D1 * COMMIT
            if len(took) == k or (skip and d < skip) or not date(w, FIRST) <= d <= date(w, LAST):
                continue
            now, soon = best_call(fc, fac, w, issue, (2,)), best_call(fc, fac, w, issue, (3, 4, 5, 6))
            if not now or (soon and soon[0] > now[0]):
                continue
            honest = a + b * now[0]
            i = at(w, d)
            if i < need.shape[1] and honest >= need[k - len(took) - 1, i] and honest > FLOOR:
                took.append((d, now[1], honest, float(need[k - len(took) - 1, i]), total(snow[now[1]], d)))
                skip = d + D1 * 5
        out[w] = took
    return out


# ---------- the page ----------
def f1(x):
    return f"{x:.1f}"


def rng_text(r, d=1):
    return f"{r[0]:+.{d}f} to {r[1]:+.{d}f}"


def md_name(md):
    return dt.date(2025, *md).strftime("%b %-d")


def table_ways(snow, k, **kw):
    out, have = choose(snow, k, **kw)
    floor, cap = kw.get("floor", FLOOR), kw.get("cap")
    pay = {way: np.array([earned(out[way][w], floor, cap) for w in have]) for way in WAYS}
    top = pay["Best in hindsight"].mean()
    rows = []
    for way in WAYS:
        x = [v for w in have for _, v in out[way][w]] if way != "Dates picked blind" else []
        ranked = {w: [v for _, v in sorted(have[w].items(), key=lambda z: -z[1])] for w in have}
        best = sum(any(v >= ranked[w][0] for _, v in out[way][w]) for w in have) if x else None
        three = sum(any(v >= ranked[w][min(2, len(ranked[w]) - 1)] for _, v in out[way][w]) for w in have) if x else None
        rows.append((way, pay[way].mean(), pay[way].mean() / top, np.mean(x) if x else np.nan, len(x) / len(have) if x else np.nan, best, three))
    d = pay["Falling bar"]
    lead = {way: (float((d - pay[way]).mean()), wide(d - pay[way])) for way in ("First good one, 20\"+", "One fixed bar", "Beat the winter so far")}
    helps = {way: (float((pay[way] - d).mean()), wide(pay[way] - d)) for way in ("Falling bar, moved by the winter so far", "Falling bar, told the winter's total")}
    return rows, lead, helps, out, have


def print_ways(rows, n):
    yield "| Way of choosing | Worth a winter | Share of the best possible | Average trip | Chases used | Winters it caught the biggest | A top-three |"
    yield "|---|---|---|---|---|---|---|"
    for way, pay, share, inch, used, best, three in rows:
        yield f"| {way} | {f1(pay)} | {share:.0%} | {'' if np.isnan(inch) else f1(inch) + chr(34)} | {'' if np.isnan(used) else f1(used)} | {'' if best is None else f'{best} of {n}'} | {'' if three is None else f'{three} of {n}'} |"


def bar_tables(snow, ps, windows):
    """This winter's bars from all 22 winters, sizes known and sizes only forecast."""
    have = {w: {at(w, d): v for d, (v, _) in trips(on_offer(snow, w, 3, windows)).items()} for w in WINTERS}
    known = bars(list(have.values()), 3, last=max(max(t) for t in have.values()))
    return have, known, called_bars(have, ps, 3)[0]


def still_to_come(have, md, size):
    """(average number a winter, winters with one or more, two or more) of trips that size from the date on."""
    n = [sum(v >= size for i, v in t.items() if i >= at(2025, date(2025, md))) for t in have.values()]
    return float(np.mean(n)), sum(x >= 1 for x in n), sum(x >= 2 for x in n)


def bars_page(snow, ps):
    out = []
    for label, windows in (("This winter's open dates (Dec 26 to Jan 19, Feb 3 to 11, Feb 22 to Apr 12)", OPEN_NOW), ("Every date open", None)):
        have, known, called = bar_tables(snow, ps, windows)
        out += ["", f"### {label}", "", "Inches in three mornings a trip must be expected to bring. Sizes known only from a forecast 3 days ahead; in brackets, if sizes were known for sure.", "",
                "| First morning | 1 chase left | 2 left | 3 left |", "|---|---|---|---|"]
        for md in SHOW:
            i = at(2025, date(2025, md))
            if i < known.shape[1]:
                out.append(f"| {md_name(md)} | " + " | ".join(f"**{called[j, i]:.0f}** ({known[j, i]:.0f})" for j in range(3)) + " |")
        out += ["", "How many trips of a size were still to come, on average (winters of 22 with at least one / at least two):", "",
                "| From | 20\"+ | 25\"+ | 30\"+ | 35\"+ | 40\"+ |", "|---|---|---|---|---|---|"]
        for md in SHOW:
            out.append(f"| {md_name(md)} | " + " | ".join("{:.1f} ({} / {})".format(*still_to_come(have, md, s)) for s in (20, 25, 30, 35, 40)) + " |")
    return out


def live_page(fc, fac, snow):
    """How to measure a trip of this winter the way the bars were: the newest three winters' factors, and the line of what fell on what was called at each distance."""
    fell, under = {}, {}
    for (p, w, issue), x in fc.items():
        for b, (lo, hi) in BLOCKS.items():
            for k in range(lo, hi + 1) if w in ERAS[1] else ():
                g = snow[p].get(issue + D1 * (k + 1))
                if g is not None and np.isfinite(x[:, k]).all():
                    fell[p, b], under[p, b] = fell.get((p, b), 0) + g, under.get((p, b), np.zeros(2)) + x[:, k]
    out = ["Stake inches per inch of water, 2023-24 to 2025-26 (European, American):"] + [f"- {p}, {b}: " + ", ".join(f"{v:.1f}" for v in fell[p, b] / under[p, b]) for p, b in fell]
    out += ["", "| Days to the first morning | Trips | Line | Called 15, 20, 25, 30: expected |", "|---|---|---|---|"]
    for k in range(COMMIT - 1, 12):
        ps = []
        for w in SIX:
            for i in issues(fc, w):
                g, d = best_call(fc, fac, w, i, (k,)), i + D1 * (k + 1)
                v = total(snow[g[1]], d) if g else None
                if v is not None and date(w, FIRST) <= d <= date(w, LAST):
                    ps.append((w, i, g[0], v))
        a, b = line(ps)
        out.append(f"| {k + 1} | {len(ps)} | {a:.1f} + {b:.2f} x | " + ", ".join(f"{a + b * x:.1f}" for x in (15, 20, 25, 30)) + " |")
    return out


PAST = (("Utah, Jan 2024", "Alta", dt.date(2024, 1, 13), dt.date(2024, 1, 15)), ("Jackson, Feb 2025", "Jackson", dt.date(2025, 2, 2), dt.date(2025, 2, 8)),
        ("Utah, Apr 2026", "Alta", dt.date(2026, 4, 1), dt.date(2026, 4, 3)))


def score(data):
    snow, light = load(data)
    n = len(WINTERS)
    out = ["# When is a storm good enough to spend a chase on?", "", "Rules: `research/PLAN.md` section 35. Script: `research/chase_bar.py`. Inches of snow at the Collins stake and Rendezvous Bowl. "
           f"Winters 2004-05 to 2025-26 ({n}). Worth: inches above {FLOOR:.0f} in a trip's three mornings, added over the winter's chases. Whole winters redrawn: 99% ranges for one way against another, 95% elsewhere."]
    # 1
    out += ["", "## 1. Which way of choosing gets the most"]
    for k in (2, 1, 3):
        rows, lead, helps, _, have = table_ways(snow, k)
        r1, r2 = lead["First good one, 20\"+"], lead["One fixed bar"]
        out += ["", f"### {k} chase{'s' * (k > 1)}{' (main)' if k == 2 else ''}: **{say_way(r1[1], r2[1])}**", ""] + list(print_ways(rows, n)) + [""]
        out += [f"- Falling bar over {way.lower()}: {v:+.1f} ({rng_text(r)})" for way, (v, r) in lead.items()]
        out += [f"- {way} over the falling bar: {v:+.1f} ({rng_text(r)})" for way, (v, r) in helps.items()]
    out += ["", "### Other ways of counting, 2 chases (99% ranges)", "", "| Counted as | Falling bar's share of the best possible | Over the first good one | Over one fixed bar |", "|---|---|---|---|"]
    for label, kw in (("Every inch counts (no floor)", {"floor": 0.0}), ("Only inches above 20", {"floor": 20.0}), ("Nothing more above 40 inches", {"cap": 40.0}), ("Alta alone", {"places": ("Alta",)}),
                      ("Jackson alone", {"places": ("Jackson",)}), ("This winter's open dates", {"windows": OPEN_NOW})):
        rows, lead, _, _, _ = table_ways(snow, 2, **kw)
        out.append(f"| {label} | {rows[1][2]:.0%} | " + " | ".join(f"{v:+.1f} ({rng_text(r)})" for v, r in (lead["First good one, 20\"+"], lead["One fixed bar"])) + " |")
    rows, lead, _, _, _ = table_ways(snow, 1, n=5, floor=20.0)
    out.append(f"| One trip of five mornings, inches above 20 | {rows[1][2]:.0%} | " + " | ".join(f"{v:+.1f} ({rng_text(r)})" for v, r in (lead["First good one, 20\"+"], lead["One fixed bar"])) + " |")
    # 2
    out += ["", "## 2. Does the winter so far say what is still ahead?", "", "Rank correlation of snow since Nov 1 (the Bowl alone: since Dec 1) with the worth of the two best trips still ahead. 0 is nothing, 1 is perfect.", "",
            "| On | Reading | Both places, 22 winters | Rendezvous Bowl alone, older winters too |", "|---|---|---|---|"]
    long = [w for w in range(1975, 2026) if long_enough(snow["Jackson"], w)]
    for md in ((1, 1), (2, 1), (3, 1)):
        a, b = np.array(ahead(snow, md, WINTERS))[:, 1:], np.array(ahead(snow, md, long, ("Jackson",), since=(12, 1)))[:, 1:]
        ra, rb = span(a, together), span(b, together)
        out.append(f"| {md_name(md)}{' (main)' if md == (2, 1) else ''} | {say_ahead(ra)} | {together(a):+.2f} ({rng_text(ra, 2)}) | {together(b):+.2f} ({rng_text(rb, 2)}), {len(long)} winters |")
    _, _, _, picked, have = table_ways(snow, 2)
    size = {w: so_far(snow, w, date(w, (4, 12))) for w in WINTERS}
    order = sorted(WINTERS, key=size.get)
    out += ["", "In hindsight, how the winter's size and its best trips went together (winters sorted by their whole total):", "", "| Winters | Total over usual | Biggest trip | Second | Third |", "|---|---|---|---|---|"]
    for label, ws in (("Seven leanest", order[:7]), ("Eight in the middle", order[7:15]), ("Seven snowiest", order[15:])):
        top = np.array([sorted(have[w].values(), reverse=True)[:3] for w in ws])
        out.append(f"| {label} | {np.mean([size[w] for w in ws]):.2f} | " + " | ".join(f"{x:.0f}\" ({lo:.0f} to {hi:.0f})" for x, lo, hi in zip(top.mean(0), top.min(0), top.max(0))) + " |")
    # 3
    fc = forecasts(data)
    fac = factors(fc, snow)
    out += ["", "## 3. A decent storm close by, a bigger one behind it"]
    ep = episodes(fc, fac, snow)
    won = [1.0 if e["far fell"] > e["near fell"] else .5 if e["far fell"] == e["near fell"] else 0.0 for e in ep]
    r = span(won) if len(ep) >= 2 else (np.nan, np.nan)
    out += ["", f"**{say_episodes(len(ep), r)}.** {len(ep)} times in six winters a trip of {FLOOR:.0f}\"+ stood 3 to 5 days off with one at least a quarter bigger 8 to 12 days off."]
    if len(ep) >= MIN_EPISODES:
        out += [f"The later one brought more {np.mean(won):.0%} of the time ({r[0]:.0%} to {r[1]:.0%}).", "", "| | Forecast | Fell |", "|---|---|---|",
                f"| The near one | {np.mean([e['near'][0] for e in ep]):.0f}\" | {np.mean([e['near fell'] for e in ep]):.0f}\" |", f"| The later one, named place and day | {np.mean([e['far'][0] for e in ep]):.0f}\" | {np.mean([e['far fell'] for e in ep]):.0f}\" |",
                f"| The later one, free to change place and move two days | | {np.mean([e['far, free to re-aim'] for e in ep]):.0f}\" |", "",
                "By winter: " + ", ".join(f"{w}-{(w + 1) % 100:02d} {sum(x for x, e in zip(won, ep) if e['winter'] == w):g} of {sum(e['winter'] == w for e in ep)}" for w in SIX) + "."]
    # 4
    ps = pairs(fc, fac, snow)
    a, b = line(ps)
    out += ["", "## 4. When the size is only a forecast", "", f"Calls 3 days before the first morning, six winters, {len(ps)} days. What fell = {a:.1f} + {b:.2f} x the call; correlation {np.corrcoef([p[2] for p in ps], [p[3] for p in ps])[0, 1]:.2f}.", "",
            "| Called | Days | Fell, average | A tenth got under | A tenth got over |", "|---|---|---|---|---|"]
    for lo, hi in ((0, 6), (6, 12), (12, 20), (20, 30), (30, 99)):
        y = [p[3] for p in ps if lo <= p[2] < hi]
        if y:
            out.append(f"| {lo} to {hi}\" | {len(y)} | {np.mean(y):.0f}\" | {np.percentile(y, 10):.0f}\" | {np.percentile(y, 90):.0f}\" |" if hi < 99 else f"| {lo}\"+ | {len(y)} | {np.mean(y):.0f}\" | {np.percentile(y, 10):.0f}\" | {np.percentile(y, 90):.0f}\" |")
    out += ["", "| Chases | Best in hindsight | Falling bar, sizes known | Falling bar, sizes forecast | Chases used |", "|---|---|---|---|---|"]
    for k in (1, 2, 3):
        rows, _, _, _, h = table_ways(snow, k)
        pay, got, used = with_forecasts(h, ps, k)
        out.append(f"| {k} | {f1(rows[0][1])} | {f1(rows[1][1])} | {f1(np.mean(list(pay.values())))} ({np.mean(list(pay.values())) / rows[0][1]:.0%} of the best possible) | {used:.1f} |")
    out += ["", "**The six winters as they would have gone** (2 chases; a description, six winters settle nothing):", "", "| Winter | Went for (first morning, place: expected, bar, fell) | The winter's three biggest trips |", "|---|---|---|"]
    offers = {w: trips(on_offer(snow, w)) for w in SIX}
    for w, took in rehearsal(fc, fac, snow, have, ps).items():
        big = sorted(offers[w].items(), key=lambda x: -x[1][0])[:3]
        out.append(f"| {w}-{(w + 1) % 100:02d} | " + ("; ".join(f"{d:%b %-d}, {p}: {h:.0f}\", {need:.0f}\", **{'?' if g is None else f'{g:.0f}'}\"**" for d, p, h, need, g in took) or "none") + " | "
                   + "; ".join(f"{d:%b %-d}, {p} {v:.0f}\"" for d, (v, p) in big) + " |")
    # 5
    out += ["", "## 5. The smaller storms: light snow at Alta", "", "Light snow is the climatology lane's measure (new snow on days of 10% density or less), a stand-in until the measure of how storms skied exists.", ""]
    lt = {w: trips(on_offer({"Alta": light}, w, places=("Alta",))) for w in WINTERS}
    al = {w: trips(on_offer(snow, w, places=("Alta",))) for w in WINTERS}
    first, second, out3 = [], [], 0
    for w in WINTERS:
        a2 = sorted(lt[w].items(), key=lambda x: -x[1][0])[:2]
        sizes = [total(snow["Alta"], d) for d, _ in a2]
        third = sorted((v for v, _ in al[w].values()), reverse=True)[2]
        first.append(sizes[0]), second.append(sizes[1])
        out3 += sizes[0] < third
    out += [f"- The winter's best light-snow trip was outside its three biggest by total in **{out3} of {n}** winters.",
            f"- Its total snow: median {np.median(first):.0f}\", smallest {min(first):.0f}\", and 9 in 10 were {np.percentile(first, 10):.0f}\" or more. The second best: median {np.median(second):.0f}\", 9 in 10 were {np.percentile(second, 10):.0f}\" or more.",
            "- Trips a winter to keep an eye on, Alta alone, by size: " + ", ".join(f"{s}\"+ {np.mean([sum(v >= s for v, _ in al[w].values()) for w in WINTERS]):.1f}" for s in (12, 15, 18, 20, 25, 30)) + "."]
    # 6
    out += ["", "## 6. Aybars's three out-of-state chases on file", "", "| Chase | Best three mornings of the trip | That winter's trips as big or bigger | The bar that day, 1 / 2 / 3 chases left: sizes forecast (sizes known) |", "|---|---|---|---|"]
    for label, p, a0, b0 in PAST:
        w = winter(a0)
        got = [(total(snow[p], a0 + D1 * i), a0 + D1 * i) for i in range((b0 - a0).days - 1)]
        v, d = max((g for g in got if g[0] is not None), key=lambda g: g[0])
        known = bars([have[y] for y in WINTERS if y != w], 3, last=max(max(t) for t in have.values()))
        need, _ = called_bars(have, ps, 3, w)
        out.append(f"| {label} | {v:.0f}\" from {d:%b %-d} | {sum(x >= v for x in have[w].values())} | " + " / ".join(f"{need[j, at(w, d)]:.0f}\" ({known[j, at(w, d)]:.0f})" for j in range(3)) + " |")
    out += ["", "## 7. What a trip has to beat"] + bars_page(snow, ps)
    return out


def observer(data):
    """{report morning: inches} of NOAA's Alta observer; blank or quality-flagged days are missing. The reading was at 6 or 6:30 am until Aug 1986 and at
    4 or 6 pm since; an evening's belongs to the next morning's report. The hour stands with the water; a row without one keeps the last (none before 1979: morning)."""
    out, late = {}, False
    with open(data / "USC00420072.csv") as h:
        for r in csv.DictReader(h):
            hour = r["PRCP_ATTRIBUTES"].split(",")[3:]
            late = int(hour[0]) >= 1200 if hour and hour[0].strip() else late
            if r["SNOW"].strip() and not r["SNOW_ATTRIBUTES"].split(",")[1].strip():
                out[dt.date.fromisoformat(r["DATE"]) + D1 * late] = float(r["SNOW"]) / 25.4
    return out


def old_snow(data, snow):
    """({place: days} before 2004-05 at the stake's size, the winters with 90% of days at both places, the size factor).
    One factor: the stake's total over the observer's, Dec 1 to Apr 12 of the newer winters, on days the observer reported."""
    seen = observer(data)
    both = [d for d in seen if winter(d) in WINTERS and date(winter(d), (12, 1)) <= d <= date(winter(d), (4, 12)) and d in snow["Alta"]]
    k = sum(snow["Alta"][d] for d in both) / sum(seen[d] for d in both)
    old = {"Alta": {d: v * k for d, v in seen.items()}, "Jackson": snow["Jackson"]}
    return old, [w for w in range(1975, WINTERS[0]) if all(long_enough(old[p], w, .90) for p in PLACES)], k


def older(data, k=2):
    """Every bar comes from the 22 newer winters; the older ones only spend."""
    snow, _ = load(data)
    old, winters, scale = old_snow(data, snow)
    train = [{at(w, d): v for d, (v, _) in trips(on_offer(snow, w)).items()} for w in WINTERS]
    have = {w: {at(w, d): v for d, (v, _) in trips(on_offer(old, w)).items()} for w in winters}
    last = max(max(t) for t in list(have.values()) + train)
    fall, one = bars(train, k, last=last), fixed_bar(train, k)
    need = {"Falling bar": lambda i, left: fall[left - 1, i], "One fixed bar": lambda i, left: one, "First good one, 20\"+": lambda i, left: OKAY}
    pay = {way: np.array([earned(walk(t, k, f)) for t in have.values()]) for way, f in need.items()}
    pay["Best in hindsight"] = np.array([sum(sorted(map(worth, t.values()), reverse=True)[:k]) for t in have.values()])
    return winters, scale, have, pay, one


def older_called(data, have, k=2):
    """The same ways with sizes known only through a call 3 days ahead (question 4's way): average worth a winter over the copies."""
    snow, _ = load(data)
    fc = forecasts(data)
    ps = pairs(fc, factors(fc, snow), snow)
    train = {w: {at(w, d): v for d, (v, _) in trips(on_offer(snow, w)).items()} for w in WINTERS}
    new = [c for t in as_called(train, ps).values() for c in t]
    last = max(max(t) for t in list(have.values()) + list(train.values()))
    fall, one = bars(new, k, last=last), fixed_bar(new, k)
    need = {"Falling bar": lambda i, left: fall[left - 1, i], "One fixed bar": lambda i, left: one, "First good one, 20\"+": lambda i, left: OKAY}
    mine = as_called(have, ps, SEED + 1)
    return {way: np.array([np.mean([sum(worth(have[w][i]) for i, _ in walk(c, k, f)) for c in mine[w]]) for w in have]) for way, f in need.items()}, one


def older_page(data):
    out = ["## 8. The same bars on older winters", ""]
    for k in (2, 1, 3):
        winters, scale, have, pay, one = older(data, k)
        called, one_called = older_called(data, have, k)
        lead = {way: span(pay["Falling bar"] - pay[way]) for way in ("First good one, 20\"+", "One fixed bar")}
        if k == 2:
            out += [f"{len(winters)} winters: {', '.join(f'{w}-{(w + 1) % 100:02d}' for w in winters)}. The observer's inches times {scale:.2f}. Whole winters redrawn, 95%.", ""]
        out += [f"### {k} chase{'s' * (k > 1)}{' (main)' if k == 2 else ''}: **{say_way(*lead.values())}**", "", "| Way of choosing | Sizes known | Share of the best possible | Sizes only forecast |", "|---|---|---|---|"]
        for way in ("Best in hindsight", "Falling bar", "One fixed bar", "First good one, 20\"+"):
            note = f" ({one}\"; {one_called}\" on forecasts)" if way == "One fixed bar" else ""
            out.append(f"| {way}{note} | {f1(pay[way].mean())} | {pay[way].mean() / pay['Best in hindsight'].mean():.0%} | {f1(called[way].mean()) if way in called else ''} |")
        out.append("")
        for way, r in lead.items():
            d, e = pay["Falling bar"] - pay[way], called["Falling bar"] - called[way]
            out.append(f"- Falling bar over {way.lower()}: {d.mean():+.1f} ({rng_text(r)}), ahead in {(d > 0).sum()}, level in {(d == 0).sum()}, behind in {(d < 0).sum()}; sizes only forecast {e.mean():+.1f} ({rng_text(span(e))})")
        out.append("")
    return out


def long_enough(days, w, share=.95):
    a, b = dt.date(w, 12, 1), dt.date(w + 1, 4, 12)
    n = (b - a).days + 1
    return sum(a + D1 * i in days for i in range(n)) >= share * n


def counts(data):
    snow, _ = load(data)
    out = ["Winter: trips on offer (local best three mornings), first mornings without a Bowl total"]
    for w in WINTERS:
        o = on_offer(snow, w)
        out.append(f"{w}-{(w + 1) % 100:02d}: {len(trips(o))} trips, {sum(total(snow['Jackson'], d) is None for d in o)} without")
    long = [w for w in range(1975, 2026) if long_enough(snow["Jackson"], w)]
    fc = forecasts(data)
    return out + [f"Bowl winters with 95% of days from Dec 1: {len(long)} ({long[0]} to {long[-1]})", f"Forecast issue days: {({w: len(issues(fc, w)) for w in SIX})}"]


# ---------- invented winters ----------
def invent(rng, lasting=0.0, winters=WINTERS):
    """Winters of three-day storms about every six days. lasting: spread of a winter-long factor on storm size (0: every storm its own luck)."""
    snow = {p: {} for p in PLACES}
    for w in winters:
        rich = np.exp(rng.normal(0, lasting))
        for p in PLACES:
            d = dt.date(w, 11, 1)
            while d <= dt.date(w + 1, 4, 30):
                for i in range(int(rng.integers(2, 8))):
                    snow[p].setdefault(d, 0.0)
                    d += D1
                size = rich * rng.gamma(2.0, 8.0)
                for part in rng.dirichlet((2, 3, 2)):
                    snow[p][d] = float(size * part)
                    d += D1
    return snow


def one_try(job):
    lasting, n = job
    rng, says, r, g, clear, h, first, both = np.random.default_rng(1), 0, [], [], 0, [], 0, 0
    for _ in range(n):
        snow = invent(rng, lasting)
        a = np.array(ahead(snow, (2, 1), WINTERS))[:, 1:]
        says += say_ahead(span(a, together)) == "Tells something"
        r.append(together(a))
        _, lead, helps, _, _ = table_ways(snow, 2)
        v, q = helps["Falling bar, moved by the winter so far"]
        g.append(v)
        clear += q[0] > 0
        h.append(helps["Falling bar, told the winter's total"][0])
        word = say_way(lead["First good one, 20\"+"][1], lead["One fixed bar"][1])
        first, both = first + (word != "Not shown"), both + word.startswith("The falling bar")
    return (f"| {lasting:.0%} | {says / n:.0%} | {np.mean(r):+.2f} | {np.mean(g):+.1f} | {clear / n:.0%} | {np.mean(h):+.1f} | {first / n:.0%} / {both / n:.0%} |")


def tries(n=60):
    print("| Spread of a winter-long factor on storm size | Winter so far: tells something, Feb 1 | Average correlation | Moving the bar by it: average gain | ... with a range clear of 0 | Told the total: average gain | Falling bar called better than the first good one / than both |")
    print("|---|---|---|---|---|---|---|")
    with multiprocessing.Pool() as pool:
        for text in pool.imap(one_try, [(x, n) for x in (0.0, .15, .30, .50)]):
            print(text, flush=True)


def main(argv):
    if argv[1:] == ["tries"]:
        return tries()
    if len(argv) < 3 or argv[1] not in ("counts", "score", "bars", "live", "older"):
        sys.exit(__doc__)
    data = pathlib.Path(argv[2])
    if argv[1] == "counts":
        return print("\n".join(counts(data)))
    if argv[1] == "older" and "--reviewed" not in argv:
        _, winters, _ = old_snow(data, load(data)[0])
        return print(f"{len(winters)} older winters with 90% of days at both places: {winters}")
    if "--reviewed" not in argv:
        sys.exit("The rules (research/PLAN.md section 35) are reviewed before any result is read: add --reviewed once they are.")
    if argv[1] == "score":
        pathlib.Path(argv[3]).write_text("\n".join(score(data)) + "\n")
    elif argv[1] == "older":
        print("\n".join(older_page(data)))
    else:
        snow, _ = load(data)
        fc = forecasts(data)
        fac = factors(fc, snow)
        print("\n".join(live_page(fc, fac, snow) if argv[1] == "live" else bars_page(snow, pairs(fc, fac, snow))))


if __name__ == "__main__":
    main(sys.argv)
