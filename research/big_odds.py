#!/usr/bin/env python3
"""Do our odds of a big storm at Alta and Jackson really run short, and does a start that follows the storm's temperature mend them?
Rules, readings and limits: research/PLAN.md section 46. One-off, on section 41's code (our_start.py), section 44's (our_range.py) and section 37's past forecasts (passed_over.py).

Usage:
    big_odds.py pull   REFORECAST OUT [winter ...]     older winters: the forecast temperature and wind that go with section 37's saved water (forecasts only) -> OUT/<winter>.csv.gz
    big_odds.py counts DATA RUNS OLDER                 how many calls, and the five-member start beside the whole one on the six recent winters; opens no older report
    big_odds.py trial  DATA RUNS OLDER                 how often each answer comes up on invented reports: opens no report
    big_odds.py score  DATA RUNS OLDER OUT.md --reviewed
    big_odds.py after  DATA RUNS OLDER OUT.md --reviewed      written after the result, no reading: what was put forward, at the size it would go live, on every winter read the same way
    big_odds.py live   DATA RUNS --reviewed                   the chart's start at Alta with the storm's temperature read back from its snow ratio, as fam_total.py does it, and how often the warm line makes the number jump

DATA is a research-data checkout: our-start/, ensembles/daily/, backtest/obs/, rendezvous-bowl/, chase-bar/reforecast/ (REFORECAST). RUNS is a runs-<season> checkout with utah/<name>-fam. OLDER is what pull wrote.
pull needs requests and eccodes; it reads about 55 GB from NOAA's public bucket and keeps 0.5 MB.
"""
import collections
import csv
import datetime as dt
import gzip
import multiprocessing
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_radar as ar  # noqa: E402
import band_score as bs  # noqa: E402
import ens_archive as ea  # noqa: E402
import our_start as o  # noqa: E402
import passed_over as po  # noqa: E402
import plume15 as p15  # noqa: E402

PLACE = {"Alta": "CLN", "Jackson": "JHRV"}
MORNINGS = range(4, 10)                                                           # report mornings a call first due 4 to 8 out can hold
HOURS = tuple(range(72, 241, 12))                                                 # the heights read; in between, a straight line
FILES = {500: "hgt_pres_abv700mb", 850: "hgt_pres"}
LATS, LONS = np.arange(45, 39, -.25), np.arange(-112, -109, .25)                  # our_start's box
WET = 5.5 / 22 / 2                                                                # inches of raw water in a window: under it, no snow ratio or level makes 6" of it


# ---------- the older winters' water ----------
def water(folder, winter):
    """{(place, issue date): (member, 6-hour total)} inches at the chart's cell, the totals ending at passed_over.ENDS."""
    part = {}
    with gzip.open(folder / f"{winter}-gefsv12.csv.gz", "rt") as h:
        rd = csv.reader(h)
        next(rd)
        for issue, m, place, *v in rd:
            if place in PLACE:
                part.setdefault((PLACE[place], dt.date.fromisoformat(issue)), {})[m] = np.array(v, float)
    return {k: np.array([v[m] for m in po.MEMBERS]) for k, v in part.items() if len(v) == len(po.MEMBERS)}


def by_day(place, six):
    """(..., report morning 4 to 9) from 6-hour totals ending at ENDS; one that straddles two days counts by its hours."""
    out = []
    for m in MORNINGS:
        lo = 24 * (m - 1) + o.START[place]
        share = np.array([max(0, min(lo + 24, e) - max(lo, e - 6)) / 6 for e in po.ENDS])
        out.append(six @ share)
    return np.stack(out, -1)


def wet(place, six):
    d = by_day(place, six).mean(0)
    return max(d[i:i + n].sum() for n in (2, 3) for i in range(len(d) - n + 1)) >= WET


# ---------- the pull ----------
def cut(message, hour, level):
    """The heights over LATS, LONS, m, from a global field of 0.25 or 0.5 degrees."""
    import eccodes as ec
    h = ec.codes_new_from_message(message)
    try:
        ni, res = ec.codes_get(h, "Ni"), ec.codes_get(h, "iDirectionIncrementInDegrees")
        said = tuple(ec.codes_get(h, k) for k in ("latitudeOfFirstGridPointInDegrees", "longitudeOfFirstGridPointInDegrees", "jScansPositively", "units", "level", "step"))
        if said != (90.0, 0.0, 0, "gpm", level, hour):
            raise ValueError(f"not the field expected: {said}")
        v = ec.codes_get_values(h).reshape(-1, ni)
    finally:
        ec.codes_release(h)
    y, x = (90 - LATS) / res, (LONS + 360) / res
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    a, b = (y - i)[:, None], (x - j)[None]
    return (1 - a) * ((1 - b) * v[np.ix_(i, j)] + b * v[np.ix_(i, j + 1)]) + a * ((1 - b) * v[np.ix_(i + 1, j)] + b * v[np.ix_(i + 1, j + 1)])


def one_run(job):
    import requests
    issue, m = job
    s, z, size = requests.Session(), {}, 0
    for level, name in FILES.items():
        url = f"{po_bucket(issue, m)}/{name}_{issue:%Y%m%d}00_{m}.grib2"
        idx = po.get(s, url + ".idx")
        if idx is None:
            return issue, m, None, size
        rows = [x.split(":") for x in idx.decode().splitlines()]
        want = {f"{h} hour fcst": h for h in HOURS}
        for i, x in enumerate(rows):
            if x[4] == f"{level} mb" and x[5] in want:
                raw = po.get(s, url, (int(x[1]), int(rows[i + 1][1]) - 1 if i + 1 < len(rows) else ""))
                size += len(raw)
                z[level, want[x[5]]] = cut(raw, want[x[5]], level)
    if len(z) != len(FILES) * len(HOURS):
        return issue, m, None, size
    top, low = (np.array([z[k, h] for h in HOURS]) for k in (500, 850))
    t, wind = o.layer(top, low, 850 / 500), o.balanced((top + low) / 2, LATS, LONS)
    return issue, m, {c: (sum(w * t[:, i, j] for i, j, w in ea.corners(*o.POINT[c], LATS, LONS)), wind[c]) for c in o.POINT}, size


def po_bucket(issue, m):
    return f"https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast/{issue:%Y}/{issue:%Y%m%d}00/{m}/Days:1-10"


def pull(folder, out, winters):
    out.mkdir(parents=True, exist_ok=True)
    with multiprocessing.Pool(16) as pool:
        for w in winters or po.TEST:
            if (out / f"{w}.csv.gz").exists():
                continue
            t, size, gaps = time.time(), 0, []
            days = sorted({d for (c, d), v in water(folder, w).items() if wet(c, v)})
            part = out / f"{w}.part"
            with gzip.open(part, "wt", newline="") as h:
                wr = csv.writer(h, lineterminator="\n")
                wr.writerow(["issue", "member", "place", "what", *HOURS])
                for issue, m, got, k in pool.imap(one_run, [(d, m) for d in days for m in po.MEMBERS]):
                    size += k
                    if got is None:
                        gaps.append(f"{issue} {m}")
                        continue
                    for c, pair in got.items():
                        for what, v in zip(("t", "wind"), pair):
                            wr.writerow([issue, m, c, what, *(f"{x:.2f}" for x in v)])
            part.rename(out / f"{w}.csv.gz")
            print(f"{w}: {len(days)} runs of {len(po.runs(w))}, {size / 1e9:.2f} GB read, {time.time() - t:.0f} s; missing: {gaps or 'none'}", flush=True)


# ---------- the calls ----------
LINES = np.array([12., 18., 24.])                                                 # inches: a big storm
TURN, COLDEST, MILDEST = -11, -20, -4                                             # C, 400 m above the stake: where the lean turns, and past which it stays flat (section 45's)
RAISES, LEANS = np.round(np.arange(.8, 1.601, .02), 2), np.round(np.arange(-.10, .0401, .01), 2)
BOWL = {2020: 1.212, 2021: 1.226, 2022: 1.214, 2023: 1.225, 2024: 1.225, 2025: 1.231}      # section 45's step for the chart's water at Jackson, each made without its winter
FIVE = slice(0, len(po.MEMBERS))                                                  # as many of the American's members as the older winters have
OLD, RECENT = [w for w in po.TEST], list(p15.OLD + p15.NEW)
GAP, MISS, ENDS_OK, WINTERS = .05, .02, .15, 4
HIDDEN = {"CLN": .03, "JHRV": .05}                                               # how much smaller the 12\"+ gap reads from five members than from the whole start, on the recent winters (counts): 10.4 and 7.5 points, 7.4 and 2.5
CLOSE = .02                                                                       # the chart's start may score this much worse at most: its case is one set of numbers, not sharper odds

Call = collections.namedtuple("Call", "place day first n season warm middle now chart y")   # middle: Utah's two lines, no January tenth; now: where a call starts today; chart: the 15-day chart's, but today's in a warm storm


def lean(t, b):
    return np.exp(b * (np.clip(t, COLDEST, MILDEST) - TURN))


def recent(data, runs, five=None):
    """{place: calls without reports} of section 41's six winters. five: the older winters' levels, to read them as if only the American's first five members were there."""
    level, _ = o.utah_level(data, runs)
    fc, factors, out = o.load(data, RECENT), o.water_factors(data), {}
    for c in o.PLACES:
        out[c] = []
        for t in o.totals(fc, level, factors, c):
            if t.first < MORNINGS[0]:
                continue
            middle = sum(t.utah.values()) / 2
            if five:
                k = slice(t.first - o.MORNINGS[0], t.first - o.MORNINGS[0] + t.n)
                middle = float(five[c] * fc["gefs", c, t.day]["chart"][k, FIVE].sum(0).mean() / ar.TRIM[c])
                t = t._replace(utah=dict.fromkeys(o.FAMS, middle))
            chart = o.corrected(t) * (BOWL[t.season] if c == "JHRV" else 1)
            out[c].append(Call(c, t.day, t.first, t.n, t.season, t.warm, middle, o.today(t), chart if t.warm < o.WARM else o.today(t), None))
    return out


def old_levels(data, runs, level=None):
    """{place: the older winters' level}: what brings the American's water at the chart's cell, times Utah's ratio, to where our calls start (both families, Utah's own levels), on the six recent winters' forecasts. Past hour 84
    the chart's own inches are that product times its trim; the few hours before it at Alta are taken as the same. level: Utah's, written down (regrade.LEVEL), in place of measuring it on this winter's runs."""
    level = level or o.utah_level(data, runs)[0]
    fc = o.load(data, RECENT)
    out = {}
    for c in o.PLACES:
        days = [d for f, p, d in fc if (f, p) == ("gefs", c) and ("ecmwf", c, d) in fc]
        k = slice(MORNINGS[0] - o.MORNINGS[0], None)
        ours = sum(level[c, f] * fc[f, c, d]["utah"][k].mean(1).sum() for d in days for f in o.FAMS) / 2
        out[c] = float(ours / sum(fc["gefs", c, d]["chart"][k].mean(1).sum() / ar.TRIM[c] for d in days))
    return out


def temps(folder, winter):
    """{(place, issue date): {"t" or "wind": (member, HOURS)}}"""
    part = {}
    with gzip.open(folder / f"{winter}.csv.gz", "rt") as h:
        rd = csv.reader(h)
        next(rd)
        for issue, m, c, what, *v in rd:
            part.setdefault((c, dt.date.fromisoformat(issue)), {}).setdefault(what, {})[m] = np.array(v, float)
    return {k: {w: np.array([x[m] for m in po.MEMBERS]) for w, x in v.items()} for k, v in part.items() if all(len(x) == len(po.MEMBERS) for x in v.values())}


def snow(place, six, t, wind):
    """Members' (inches of snow at Utah's ratio, water, water times the temperature 400 m above the stake) by report morning 4 to 9."""
    a, b, c = o.RATIO["ecmwf", place]                                             # the recipe for the layer read here, 850 to 500 mb
    keep = [i for i, e in enumerate(po.ENDS) if HOURS[0] < e <= HOURS[-1]]
    at = lambda v, h: np.array([np.interp(h, HOURS, x) for x in v])               # noqa: E731
    ends = np.array(po.ENDS)[keep]
    ratio = np.clip(a + b * t + c * wind, 2, 35)
    crest = o.CREST["ecmwf", place][0] + o.CREST["ecmwf", place][1] * t - 273.15
    over = lambda v: (at(v, ends - 6) + at(v, ends)) / 2                          # noqa: E731
    whole = np.zeros_like(six), np.zeros_like(six)
    for w, v in zip(whole, (ratio, crest)):
        w[:, keep] = six[:, keep] * over(v)
    return tuple(by_day(place, v) for v in (whole[0], six, whole[1]))


def older(data, folder, levels):
    """{place: calls without reports} of the older winters. No Collins stake before 2004."""
    out = {c: [] for c in o.PLACES}
    for w in OLD:
        heat = temps(folder, w)
        for (c, d), six in sorted(water(data / "chase-bar/reforecast", w).items()):
            if (c, d) not in heat or (c == "CLN" and w < 2004):
                continue
            inches, wet, warm = (v.mean(0) for v in snow(c, six, heat[c, d]["t"], heat[c, d]["wind"]))
            for n, firsts in o.WINDOWS.items():
                for m in (m for m in firsts if m >= MORNINGS[0]):
                    k = slice(m - MORNINGS[0], m - MORNINGS[0] + n)
                    middle = float(levels[c] * inches[k].sum())
                    t = o.Total(c, d, m, n, w, dict.fromkeys(o.FAMS, middle), {}, 0., float(warm[k].sum() / wet[k].sum()) if wet[k].sum() > 0 else np.nan)
                    out[c].append(Call(c, d, m, n, w, t.warm, middle, o.today(t), np.nan, None))
    return out


def asked(calls):
    """Those a brief puts a range on today: 6\"+ most likely."""
    return [c for c in calls if bs.half_up(c.now) >= bs.START_MIN]


def reported(calls, have):
    """The calls with what fell. Before 2019-20 Alta's file lists only days with snow, so a day not in it is 0 (section 26)."""
    out = []
    for c in calls:
        v = [have.get(c.day + dt.timedelta(days=c.first + i), 0. if c.place == "CLN" and c.season < 2019 else None) for i in range(c.n)]
        if None not in v:
            out.append(c._replace(y=sum(v)))
    return out


# ---------- the odds ----------
SHARES = np.array([[[bs.start_shares(max(ml, bs.START_MIN), first) for ml in range(200)] for first in range(4, 9)]])[0]      # [first - 4, most likely]: low and high


def spread(start, first):
    """(low, most likely, high) in whole inches, the rule's range around a start. A start under 6\" keeps the shares for 6\"."""
    ml = np.maximum(np.floor(start + .5), 1).astype(int)
    lo, hi = np.moveaxis(SHARES[np.broadcast_to(first - 4, ml.shape), np.minimum(ml, 199)], -1, 0)
    return np.maximum(np.floor(ml * lo + .5), 1), ml, np.floor(ml * hi + .5)


Z = np.linspace(-6, 6, 4801)
CDF = np.array([bs.PHI(z) for z in Z])


def chances(start, first):
    """The chance a brief states of 12, 18 and 24\"+ (band_score.chance), with a last axis for the three lines."""
    lo, ml, hi = (v[..., None] for v in spread(start, first))
    far = np.log(LINES / ml)
    z = far / (np.log(np.where(LINES >= ml, hi / ml, ml / lo)) / bs.Z90)
    return np.clip(np.floor((1 - np.interp(z, Z, CDF)) * 20 + .5) / 20, .05, .95)


def table(calls, leans=(0.,)):
    """The stated chances for every lean and raise: (lean, raise, call, line)."""
    mid, first, t = (np.array([getattr(c, k) for c in calls]) for k in ("middle", "first", "warm"))
    return np.array([[chances(a * mid * lean(t, b), first) for a in RAISES] for b in leans], np.float32)


def fell(calls):
    return (np.array([c.y for c in calls])[:, None] >= LINES).astype(np.float32)


def wrong(p, came):
    """The odds score, one a call: the squared gap between the chance stated and what came, averaged over the three lines. Lower is better."""
    return ((p - came) ** 2).mean(-1)


def by_winter(tables, cames, seasons):
    """{place: {winter: (summed score of every lean and raise, calls)}}"""
    out = {}
    for c, t in tables.items():
        w = wrong(t, cames[c])
        out[c] = {int(s): (w[..., seasons[c] == s].sum(-1, dtype=float), int((seasons[c] == s).sum())) for s in sorted(set(seasons[c]))}
    return out


def fit(sums, without=None):
    """(lean's index, {place: raise's index}) with the lowest odds score: a raise for each place, one lean for all. Places weigh alike."""
    by = {}
    for c, v in sums.items():
        use = [x for s, x in v.items() if s != without]
        by[c] = sum(x[0] for x in use) / sum(x[1] for x in use)
    k = int(np.argmin(sum(v.min(1) for v in by.values())))
    return k, {c: int(np.argmin(v[k])) for c, v in by.items()}


def left_out(tables, cames, seasons):
    """({place: each call's stated chances at a fit made without its winter}, {winter: that fit})"""
    sums, out, fits = by_winter(tables, cames, seasons), {c: np.empty(t.shape[2:]) for c, t in tables.items()}, {}
    for s in sorted({s for v in sums.values() for s in v}):
        k, raises = fits[s] = fit(sums, s)
        for c in tables:
            out[c][seasons[c] == s] = tables[c][k, raises[c]][seasons[c] == s]
    return out, fits


# ---------- the readings ----------
def gap(p, came, dr, line=0):
    """Came less said at a line: (points, 95% range)"""
    return dr.ratio(came[:, line] - p[:, line], np.ones(len(p)))


class Whole(p15.Draws):
    """Whole winters redrawn. Redrawing ten-day blocks inside winters calls a thing real too often when winters swing (a shortfall in 18 of 100 honest tries)."""

    def __init__(self, seasons, n):
        self.blocks = sorted(set(seasons))
        self.of = np.array([self.blocks.index(x) for x in seasons])
        self.w = np.random.default_rng(o.SEED).multinomial(len(self.blocks), np.full(len(self.blocks), 1 / len(self.blocks)), n).astype(float)


def shortfall(p, came, dr, place, line=0):
    """gap on the older winters, with what five members hide of it put back: (points, 95% range)"""
    g, r = gap(p, came, dr, line)
    return g + HIDDEN[place], (r[0] + HIDDEN[place], r[1] + HIDDEN[place])


def luck(g, r):
    """Is the shortfall there on winters nobody had looked at?"""
    return "More than luck" if g >= .03 and r[0] > 0 else "No shortfall worth acting on" if r[1] < .05 else "Not settled"


def gain(p, base, came, dr):
    """How much lower the odds score is than base's, as a share of base's: (gain, range)"""
    g, r = dr.ratio(wrong(p, came), wrong(base, came))
    return 1 - g, (1 - r[1], 1 - r[0])


def judge(p, now, came, y, starts, first, seasons, dr, both_groups=None):
    """Does a start mend the odds at a place? starts: (its inches, today's); both_groups: the gain on older and recent winters together, for a start made here. Returns (passes, what failed, figures)."""
    g, r = gain(p, now, came, dr)
    by = {int(s): (wrong(p, came)[seasons == s].mean(), wrong(now, came)[seasons == s].mean()) for s in sorted(set(seasons))}
    off = [gap(p, came, dr, i)[0] for i in range(2)]
    miss = [np.abs(np.floor(x + .5) - y).mean() for x in starts]
    lo, _, hi = spread(starts[0], first)
    ends = float((y > hi).mean()), float((y < lo).mean())
    better = sum(a < b for a, b in by.values())
    score = both_groups[1][0] > 0 and better >= WINTERS if both_groups else r[0] > -CLOSE
    fails = [w for w, bad in (("the odds score", not score), ("said and came", max(map(abs, off)) > GAP), ("the miss", miss[0] > (1 + MISS) * miss[1]), ("the ends", max(ends) > ENDS_OK)) if bad]
    return not fails, fails, dict(gain=g, range=r, all=both_groups, winters=better, off=off, miss=miss, ends=ends, by=by)


def draws(calls, n=o.DRAWS):
    return p15.Draws([c.day for c in calls], n=n, seed=o.SEED)


class Set:
    """One group of winters at both places, with everything that doesn't depend on what fell."""

    def __init__(self, calls, n):
        self.calls = {c: asked(v) for c, v in calls.items()}
        col = lambda k: {c: np.array([getattr(x, k) for x in v]) for c, v in self.calls.items()}  # noqa: E731
        self.first, self.season, self.now, self.middle, self.warm, self.chart = (col(k) for k in ("first", "season", "now", "middle", "warm", "chart"))
        self.tables = {c: table(v, LEANS) for c, v in self.calls.items()}
        self.flat = int(np.flatnonzero(LEANS == 0)[0])
        self.today = {c: chances(self.now[c], self.first[c]) for c in self.calls}
        self.dr = {c: draws(v, n) for c, v in self.calls.items()}
        self.whole = {c: Whole(self.season[c], n) for c in self.calls}
        self.n = n

    def level(self, cames):
        """A raise for the place alone, made without the winter it is tried on, each place by itself."""
        out = {}
        for c in self.calls:
            out[c] = left_out({c: self.tables[c][self.flat:self.flat + 1]}, {c: cames[c]}, {c: self.season[c]})
        return {c: v[0][c] for c, v in out.items()}, {c: {s: float(RAISES[f[1][c]]) for s, f in v[1].items()} for c, v in out.items()}

    def leaned(self, cames, k):
        """The same with the lean at index k fixed beforehand."""
        out = {c: left_out({c: self.tables[c][k:k + 1]}, {c: cames[c]}, {c: self.season[c]}) for c in self.calls}
        return {c: v[0][c] for c, v in out.items()}, {c: {s: float(RAISES[f[1][c]]) for s, f in v[1].items()} for c, v in out.items()}


def answer(old, new, cold, cnew, y):
    """Everything the readings need. old, new: Sets; cold, cnew: {place: came}; y: {place: inches} on the recent winters."""
    out = {}
    lean_old, fits = left_out(old.tables, cold, old.season)
    level_old, _ = old.level(cold)
    k, raises = fit(by_winter(old.tables, cold, old.season))
    ways = {"a raise": new.level(cnew), "a lean": new.leaned(cnew, k)}
    for c in old.calls:
        real = gain(lean_old[c], level_old[c], cold[c], old.whole[c])
        every = Whole(np.concatenate([old.season[c], new.season[c]]), new.n)
        joined = lambda a, b: np.concatenate([a, b])  # noqa: E731
        got = {}
        for name, (p, up) in ways.items():
            a = np.array([up[c][s] for s in new.season[c]])
            start = a * new.middle[c] * (lean(new.warm[c], float(LEANS[k])) if name == "a lean" else 1)
            got[name] = (p[c], start, up[c])
        got["the chart"] = (chances(new.chart[c], new.first[c]), new.chart[c], None)
        older_p = {"a raise": level_old[c], "a lean": lean_old[c]}
        whole = {n: gain(joined(q, got[n][0]), joined(old.today[c], new.today[c]), joined(cold[c], cnew[c]), every) for n, q in older_p.items()}
        marks = {n: judge(p, new.today[c], cnew[c], y[c], (st, new.now[c]), new.first[c], new.season[c], new.dr[c], whole.get(n)) for n, (p, st, _) in got.items()}
        out[c] = dict(short=shortfall(old.today[c], cold[c], old.whole[c], c), older={n: gain(q, old.today[c], cold[c], old.whole[c]) for n, q in older_p.items()}, real=real, ways=got, marks=marks, old=(lean_old[c], level_old[c]),
                      over_raise=gain(got["a lean"][0], got["a raise"][0], cnew[c], new.dr[c]), over_chart=gain(got["a lean"][0], got["the chart"][0], cnew[c], new.dr[c]))
        out[c]["pick"] = pick(out[c], c)
    last = {c: by_winter({c: t}, {c: cnew[c]}, {c: new.season[c]}) for c, t in new.tables.items()}      # what would go live: the raise that fits all six recent winters, alone and with the older winters' lean
    live = {c: {n: float(RAISES[int(np.argmin(sum(x[0][i] for x in v[c].values())))]) for n, i in (("a raise", new.flat), ("a lean", k))} for c, v in last.items()}
    return out, dict(lean=float(LEANS[k]), raises={c: float(RAISES[i]) for c, i in raises.items()}, fits=fits, live=live)


def pick(v, place):
    """Which start is put forward at a place. Without a shortfall that is more than luck a raise can't go on, nor the chart's start but at Jackson, where section 45 already asked for it on other grounds; a lean must be real by itself."""
    ok = [n for n, m in v["marks"].items() if m[0]]
    if luck(*v["short"]) != "More than luck":
        ok = [n for n in ok if n == "a lean" or (n == "the chart" and place == "JHRV")]
    if "a lean" in ok and not v["real"][1][0] > 0:
        ok.remove("a lean")
    leaned = "a lean" in ok and ("a raise" not in ok or v["over_raise"][1][0] > 0)
    if "the chart" in ok and not (leaned and v["over_chart"][1][0] > 0):
        return "the chart"
    return "a lean" if leaned else "a raise" if "a raise" in ok else "nothing"


# ---------- the runs ----------
def both(data, runs, folder, n):
    levels = old_levels(data, runs)
    return Set(older(data, folder, levels), n), Set(recent(data, runs), n), levels


def counts(data, runs, folder):
    old, new, levels = both(data, runs, folder, 1)
    five, have = Set(recent(data, runs, levels), o.DRAWS), o.reports(data)
    whole = recent(data, runs)
    for c, name in o.PLACES.items():
        print(f"{name}: older winters {len(old.calls[c])} calls, {len(old.dr[c].blocks)} blocks, {len(set(old.season[c]))} winters, level {levels[c]:.2f}, start {np.mean(old.now[c]):.1f}\" on average, colder than -11 C {np.mean(old.warm[c] < -11):.0%}; "
              f"recent {len(new.calls[c])}, {np.mean(new.now[c]):.1f}\", {np.mean(new.warm[c] < -11):.0%}; the chart's start over today's {new.chart[c].sum() / new.now[c].sum():.2f}")
        w = {(x.day, x.first, x.n): x.now for x in whole[c]}
        pair = np.array([(x.now, w[x.day, x.first, x.n]) for x in recent(data, runs, levels)[c]])
        print(f"  five members' start beside the whole one, recent winters: r {np.corrcoef(pair.T)[0, 1]:.3f}, total {pair[:, 0].sum() / pair[:, 1].sum():.2f}")
        a, b, sd = hidden(data, runs, levels)[c]
        print(f"  ln(whole) = {a:.2f} + {b:.2f} ln(five), give or take {sd:.2f}")
        for what, calls in (("the whole start", new), ("five members", five)):
            q = reported(calls.calls[c], have[c])
            came, p, dr = fell(q), chances(np.array([x.now for x in q]), np.array([x.first for x in q])), draws(q)
            print(f"  recent winters, {what}: " + "; ".join(f"{t:g}\"+ said {p[:, i].mean():.0%}, came {came[:, i].mean():.0%}, {100 * g:+.0f} ({100 * r[0]:.0f} to {100 * r[1]:.0f})" for i, t in enumerate(LINES) for g, r in [gap(p, came, dr, i)]))


def hidden(data, runs, levels):
    """{place: (a, b, s)}: ln(whole start) = a + b ln(five members' start), give or take s, over the calls five members would make on the recent winters. Forecasts only."""
    out = {}
    for c, v in recent(data, runs).items():
        w = {(x.day, x.first, x.n): x.now for x in v}
        five, whole = np.log(np.array([(x.now, max(w[x.day, x.first, x.n], .5)) for x in asked(recent(data, runs, levels)[c])])).T
        b, a = np.polyfit(five, whole, 1)
        out[c] = a, b, float(np.std(whole - a - b * five))
    return out


def invent(s, truth, g, sigma, swing, lean_by, five=None):
    """{place: inches} that sit where `truth` says, with scatter shared by calls within five days and by whole winters. five: hidden's line, for calls made from five members when the truth follows the whole start."""
    out = {}
    for c, q in s.calls.items():
        _, spell = np.unique([(x.day.toordinal() + x.first) // 5 for x in q], return_inverse=True)
        _, winter = np.unique(s.season[c], return_inverse=True)
        shared = lambda: .8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(q))  # noqa: E731,B023
        now = np.exp(five[c][0] + five[c][1] * np.log(s.now[c]) + five[c][2] * shared()) if five else s.now[c]
        tilt = lean(s.warm[c], lean_by)
        base = {"now": now, "raise": 1.2 * now, "lean": now * tilt * now.sum() / (now * tilt).sum()}[truth]
        out[c] = base * np.exp(sigma * shared() + swing * g.standard_normal(winter.max() + 1)[winter])
    return out


def tried(job):
    truth, by, swing, tries, n, where = job
    old, new, levels = both(*where, n)
    five = hidden(*where[:2], levels)
    seen, lucks, leans = {c: collections.Counter() for c in o.PLACES}, {c: collections.Counter() for c in o.PLACES}, []
    size = {c: [] for c in o.PLACES}
    for k in range(tries):
        g = np.random.default_rng(k)
        ya, yb = (invent(s, truth, g, .6, swing, by, f) for s, f in ((old, five), (new, None)))
        got, how = answer(old, new, *({c: (y[c][:, None] >= LINES).astype(np.float32) for c in y} for y in (ya, yb)), yb)
        leans.append(how["lean"])
        for c, v in got.items():
            seen[c][v["pick"]] += 1
            lucks[c][luck(*v["short"])] += 1
            size[c].append(100 * v["short"][0])
    return (f"reports like {truth}{f' {by}' if by else ''}, winters swing {swing}: lean fitted {np.mean(leans):+.3f} (middle 90% {np.percentile(leans, 5):+.2f} to {np.percentile(leans, 95):+.2f}); "
            + "; ".join(f"{o.PLACES[c]}: shortfall {np.mean(size[c]):+.1f} points on average, " + ", ".join(f"{w} {m}" for w, m in lucks[c].most_common()) + "; put forward " + ", ".join(f"{w} {m}" for w, m in seen[c].most_common()) for c in seen))


def trial(data, runs, folder, tries=60, n=300):
    jobs = [(truth, by, swing, tries, n, (data, runs, folder)) for truth, by in (("now", 0), ("raise", 0), ("lean", -.03), ("lean", -.06)) for swing in (0, .2)]
    with multiprocessing.Pool(4) as pool:
        for line in pool.imap(tried, jobs):
            print(line, flush=True)


BANDS = {"colder than -11 C": lambda t: t < -11, "-11 to -7 C": lambda t: (t >= -11) & (t < -7), "-7 C and warmer": lambda t: t >= -7}


def score(data, runs, folder):
    old, new, levels = both(data, runs, folder, o.DRAWS)
    have, pc = o.reports(data), p15.pc
    pts = lambda g, r: f"{100 * g:+.0f} ({100 * r[0]:.0f} to {100 * r[1]:.0f})"  # noqa: E731
    pct = lambda g, r: f"{100 * g:+.1f}% ({100 * r[0]:.1f} to {100 * r[1]:.1f})"  # noqa: E731
    for s in (old, new):                                                          # drop the calls without a full report, then lay everything out again
        for c in s.calls:
            s.calls[c] = reported(s.calls[c], have[c])
    old, new = Set(old.calls, o.DRAWS), Set(new.calls, o.DRAWS)
    cold, cnew = ({c: fell(v) for c, v in s.calls.items()} for s in (old, new))
    y = {c: np.array([x.y for x in v]) for c, v in new.calls.items()}
    got, how = answer(old, new, cold, cnew, y)
    L = ["# Are our odds of a big storm too low, and does a start that follows the temperature mend them?", "", "Rules: `research/PLAN.md` section 46. Script: `research/big_odds.py`. Brackets are 95% intervals. Gaps are came less said, in points.", "",
         "## 1. The shortfall on older winters", "", "| | Calls / winters | 12\"+ said / came | Gap | 18\"+ said / came | Gap | 24\"+ said / came | Gap | Winters short at 12\"+ | With what five members hide at 12\"+ | Reading |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, name in o.PLACES.items():
        for what, q in (("all", np.ones(len(y0 := old.warm[c]), bool)), *((k, f(y0)) for k, f in BANDS.items())):
            if not q.any():
                continue
            p, came, w = old.today[c][q], cold[c][q], old.season[c][q]
            dr = Whole(w, o.DRAWS)
            cells = " | ".join(f"{pc(p[:, i].mean())} / {pc(came[:, i].mean())} | {pts(*gap(p, came, dr, i))}" for i in range(3))
            short = sum((came[w == s, 0] - p[w == s, 0]).mean() > 0 for s in set(w))
            L.append(f"| {name}, {what} | {q.sum()} / {len(set(w))} | {cells} | {short} of {len(set(w))} | {pts(*got[c]['short']) if what == 'all' else ''} | {f"**{luck(*got[c]['short'])}**" if what == 'all' else ''} |")
    L += ["", "## 2. Does the temperature earn its place? (older winters, each left out of its own fit)", "", f"The lean on all older winters: {100 * how['lean'] + 0:+.0f}% a degree warmer; raises beside it " + ", ".join(f"{o.PLACES[c]} {v:.2f}" for c, v in how["raises"].items())
          + ". Without a winter: " + ", ".join(f"{s} {LEANS[f[0]]:+.2f}" for s, f in how["fits"].items()) + ".", "", "| | Odds score: a lean against a raise alone | Real? |", "|---|---|---|"]
    L += [f"| {o.PLACES[c]} | {pct(*v['real'])} | {'Yes' if v['real'][1][0] > 0 else 'Not shown'} |" for c, v in got.items()]
    L += ["", "## 3. On the six recent winters", ""]
    for c, name in o.PLACES.items():
        v, came, dr = got[c], cnew[c], new.dr[c]
        L += [f"### {name}: put forward: {v['pick']}", "", "| Start | Odds score, lower is better | Against today's | Older winters | Both together | Winters better | 12\"+ said / came | 18\"+ | 24\"+ | Average miss | Over the top / under the bottom | Over the most likely | Start over what fell | Passes? |", "|" + "---|" * 14]
        for n, (p, st) in {"today's": (new.today[c], new.now[c]), **{k: x[:2] for k, x in v["ways"].items()}}.items():
            lo, ml, hi = spread(st, new.first[c])
            m = v["marks"].get(n)
            L.append(f"| {n} | {wrong(p, came).mean():.4f} | {pct(m[2]['gain'], m[2]['range']) if m else ''} | {pct(*v['older'][n]) if n in v['older'] else ''} | {pct(*m[2]['all']) if m and m[2]['all'] else ''} | {m[2]['winters'] if m else ''} | " + " | ".join(f"{pc(p[:, i].mean())} / {pc(came[:, i].mean())}" for i in range(3))
                     + f" | {np.abs(ml - y[c]).mean():.2f}\" | {pc((y[c] > hi).mean())} / {pc((y[c] < lo).mean())} | {pc((y[c] > ml).mean())} | {st.sum() / y[c].sum():.2f} | {('**Yes**' if m[0] else 'No: ' + ', '.join(m[1])) if m else ''} |")
        L += ["", "Raises made without a winter: " + "; ".join(f"{n} " + ", ".join(f"{s} {u:.2f}" for s, u in x[2].items()) for n, x in v["ways"].items() if x[2]) + f". On all six, what would go live: a raise {how['live'][c]['a raise']:.2f}, beside a lean {how['live'][c]['a lean']:.2f}. The lean against a raise alone: {pct(*v['over_raise'])}; against the chart's start: {pct(*v['over_chart'])}.", "",
              "| 12\"+, came less said | " + " | ".join(("today's", *v["ways"])) + " |", "|---|" + "---|" * (1 + len(v["ways"]))]
        for k, f in BANDS.items():
            q = f(new.warm[c])
            part = draws([x for x, z in zip(new.calls[c], q) if z])
            L.append(f"| {k} | " + " | ".join(pts(*gap(p[q], came[q], part)) for p in (new.today[c], *(x[0] for x in v["ways"].values()))) + " |")
        L.append("")
    return "\n".join(L)


def after(data, runs, folder):
    """What score put forward, at the numbers that would go live, on all winters read from five members alike. The older winters have no chart: today's start times what the chart's is of it on the recent ones, by storm temperature."""
    levels, have = old_levels(data, runs), o.reports(data)
    raw = {"older": older(data, folder, levels), "recent": recent(data, runs, levels), "recent, the whole start": recent(data, runs)}
    kept = {g: Set({c: reported(asked(v), have[c]) for c, v in calls.items()}, 1) for g, calls in raw.items()}
    whole = kept["recent, the whole start"]
    ups = [(f, float(whole.chart["CLN"][q].sum() / whole.now["CLN"][q].sum())) for f in BANDS.values() for q in (f(whole.warm["CLN"]),)]
    kinds = {"CLN": ("the chart", lambda s: s.now["CLN"] * sum(f(s.warm["CLN"]) * u for f, u in ups)), "JHRV": ("a lean of 3%, times 1.10", lambda s: 1.10 * s.middle["JHRV"] * lean(s.warm["JHRV"], -.03))}
    L = ["# What was put forward, on every winter", "", "Script: `research/big_odds.py after`, written after section 46's result; it carries no reading. Winters weigh alike and are redrawn whole. At Alta the chart is a stand-in: today's start times " + ", ".join(f"{u:.2f} ({k})" for k, (_, u) in zip(BANDS, ups)) + ".", "",
         "| | Winters | Odds score against today's | Better in | 12\"+: today said / it would say / came | 18\"+ | Average miss, today's / it | Over the top / under the bottom, today's | it |", "|" + "---|" * 9]
    for c, name in o.PLACES.items():
        for what, groups in (("older", ["older"]), ("recent, five members", ["recent"]), ("all, five members", ["older", "recent"]), ("recent, the whole start", ["recent, the whole start"])):
            sets = [kept[g] for g in groups]
            col = lambda f: np.concatenate([f(s) for s in sets])  # noqa: E731,B023
            season, first, now, new, y = col(lambda s: s.season[c]), col(lambda s: s.first[c]), col(lambda s: s.now[c]), col(kinds[c][1]), col(lambda s: np.array([x.y for x in s.calls[c]]))
            came = (y[:, None] >= LINES).astype(np.float32)
            p, q = chances(new, first), chances(now, first)
            weight = 1 / np.array([(season == s).sum() for s in season])
            mean = lambda v: 100 * np.average(v, weights=weight)  # noqa: E731,B023
            a, b = wrong(p, came) * weight, wrong(q, came) * weight
            g, span = Whole(season, o.DRAWS).ratio(a, b)
            better = sum(a[season == s].sum() < b[season == s].sum() for s in set(season))
            miss = [mean(np.abs(np.floor(x + .5) - y)) / 100 for x in (now, new)]
            ends = [f"{mean(y > hi):.0f}% / {mean(y < lo):.0f}%" for lo, _, hi in (spread(x, first) for x in (now, new))]
            L.append(f"| {name}, {kinds[c][0]}: {what} | {len(set(season))} | {100 * (1 - g):+.1f}% ({100 * (1 - span[1]):.1f} to {100 * (1 - span[0]):.1f}) | {better} | " + " | ".join(f"{mean(q[:, i]):.0f}% / {mean(p[:, i]):.0f}% / {mean(came[:, i]):.0f}%" for i in (0, 1)) + f" | {miss[0]:.2f}\" / {miss[1]:.2f}\" | {ends[0]} | {ends[1]} |")
    L += ["", "## Every window, big or small: the start over what fell", "", "Utah's middle, no January tenth, from five members.", "", "| | All | " + " | ".join(BANDS) + " | Lowest, middle, highest winter |", "|" + "---|" * 6]
    for c, name in o.PLACES.items():
        for g in ("older", "recent"):
            v = reported(raw[g][c], have[c])
            m, y, w, season = (np.array([getattr(x, k) for x in v]) for k in ("middle", "y", "warm", "season"))
            by = [m[season == s].sum() / y[season == s].sum() for s in set(season)]
            L.append(f"| {name}, {g} | {m.sum() / y.sum():.2f} | " + " | ".join(f"{m[f(w)].sum() / y[f(w)].sum():.2f}" for f in BANDS.values()) + " | " + ", ".join(f"{x:.2f}" for x in np.percentile(by, [0, 50, 100])) + " |")
    total = collections.defaultdict(dict)                                         # SNOTEL's water year to date, inches: Snowbird and Phillips Bench
    with open(data / "backtest/obs/snotel_daily.csv") as h:
        for x in csv.DictReader(h):
            if x["prec"]:
                total[x["triplet"]][dt.date.fromisoformat(x["date"])] = float(x["prec"])
    L += ["", "## Did the forecasts or the stakes change? The same windows, inches of snow per inch of water in the gauge nearby", "", "| | The start | The stake | The stake, lowest and highest winter |", "|---|---|---|---|"]
    for (c, name), site in zip(o.PLACES.items(), ("766:UT:SNTL", "689:WY:SNTL")):
        for g in ("older", "recent"):
            sums = collections.defaultdict(lambda: np.zeros(3))
            for x in reported(raw[g][c], have[c]):
                a, b = (total[site].get(x.day + dt.timedelta(days=x.first - 1 + k)) for k in (0, x.n))
                if None not in (a, b) and b >= a:
                    sums[x.season] += x.middle, x.y, b - a
            m, y, w = sum(sums.values())
            by = [v[1] / v[2] for v in sums.values()]
            L.append(f"| {name}, {g} | {m / w:.1f} | {y / w:.1f} | {min(by):.1f} and {max(by):.1f} |")
    L += ["", "## Winter by winter: 12\"+ said and came, today's start", "", "| Winter | " + " | ".join(o.PLACES.values()) + " |", "|---|---|---|"]
    for g in ("older", "recent, the whole start"):
        s = kept[g]
        for w in sorted(set(s.season["JHRV"])):
            cells = [(s.today[c][q, 0].mean(), np.mean([x.y >= LINES[0] for x, z in zip(s.calls[c], q) if z])) if (q := s.season[c] == w).any() else None for c in o.PLACES]
            L.append(f"| {w}-{(w + 1) % 100:02d} | " + " | ".join(f"{100 * v[0]:.0f}% / {100 * v[1]:.0f}%" if v else "" for v in cells) + " |")
    return "\n".join(L) + "\n"


def live(data, runs):
    level, _ = o.utah_level(data, runs)
    fc, have, rows = o.load(data, RECENT), o.reports(data)["CLN"], {}
    for t in o.totals(fc, level, o.water_factors(data), "CLN"):
        if t.first < MORNINGS[0]:
            continue
        k = slice(t.first - o.MORNINGS[0], t.first - o.MORNINGS[0] + t.n)
        s, w = (np.array([fc[f, "CLN", t.day][q][k].mean(1) * ar.WATER["CLN"][n] for f, n in o.FAMS.items()]) for q in ("chart", "water"))
        c = ar.FIT[0] + ar.FIT[1] * s / np.maximum(w, 1e-6) / ar.TRIM["CLN"]                  # a family and morning; fam_total.py goes by 6 hours
        rows[t.day, t.first, t.n] = t.season, t.warm, float((c * w).sum() / w.sum()) if w.sum() > 0 else 0., o.today(t), o.corrected(t), o.fell(have, t)
    keep = [(d, m, *v) for (d, m, n), v in rows.items() if v[-1] is not None and bs.half_up(v[3]) >= bs.START_MIN]
    day, first, _, warm, read, now, chart, y = (np.array(x) for x in zip(*keep))
    came, dr = (y[:, None] >= LINES).astype(np.float32), p15.Draws(list(day), n=o.DRAWS, seed=o.SEED)
    for what, t in (("the model's temperature", warm), ("read back from the ratio", read)):
        start = np.where(t >= o.WARM, now, chart)
        p, (lo, ml, hi) = chances(start, first), spread(start, first)
        g, (a, b) = gain(p, chances(now, first), came, dr)
        print(f"{what}: warm {100 * (t >= o.WARM).mean():.0f}% of {len(y)}; odds score {100 * g:.1f}% lower ({100 * a:.1f} to {100 * b:.1f}); 12/18/24\"+ said {np.round(100 * p.mean(0))} came {np.round(100 * came.mean(0))}; "
              f"miss {np.abs(ml - y).mean():.2f}\", today's {np.abs(np.floor(now + .5) - y).mean():.2f}\"; over the top {100 * (y > hi).mean():.0f}%, under the bottom {100 * (y < lo).mean():.0f}%")
    inch = lambda v: np.floor((v[3] if v[2] >= o.WARM else v[4]) + .5)  # noqa: E731
    pairs = [(v, rows[d + dt.timedelta(days=1), m - 1, n]) for (d, m, n), v in rows.items() if bs.half_up(v[3]) >= bs.START_MIN and (d + dt.timedelta(days=1), m - 1, n) in rows]
    flip = np.array([(a[2] >= o.WARM) != (b[2] >= o.WARM) for a, b in pairs])
    new, old = np.array([abs(inch(a) - inch(b)) for a, b in pairs]), np.array([abs(np.floor(a[3] + .5) - np.floor(b[3] + .5)) for a, b in pairs])
    print(f"a day later: {100 * flip.mean():.1f}% of {len(pairs)} cross the warm line; the number moves {np.median(new):.0f}\" at the median (nine in ten under {np.percentile(new, 90):.0f}\"), today's {np.median(old):.0f} ({np.percentile(old, 90):.0f}); "
          f"when it crosses {np.median(new[flip]):.0f} ({np.percentile(new[flip], 90):.0f}), today's {np.median(old[flip]):.0f} ({np.percentile(old[flip], 90):.0f})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "pull":
        pull(pathlib.Path(a[1]), pathlib.Path(a[2]), [int(w) for w in a[3:]])
    elif len(a) == 4 and a[0] in ("counts", "trial"):
        globals()[a[0]](*map(pathlib.Path, a[1:]))
    elif len(a) == 4 and a[0] == "live" and a[3] == "--reviewed":
        live(*map(pathlib.Path, a[1:3]))
    elif len(a) == 6 and a[0] in ("score", "after") and a[5] == "--reviewed":
        pathlib.Path(a[4]).write_text(globals()[a[0]](*map(pathlib.Path, a[1:4])))
    else:
        sys.exit(__doc__)
