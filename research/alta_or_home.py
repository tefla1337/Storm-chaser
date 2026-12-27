#!/usr/bin/env python3
"""Alta or Colorado: do the ensembles' odds hold, and would they have pointed to the better choice? Rules, readings and limits: research/PLAN.md section 63. One-off.

Usage:
    alta_or_home.py pull   OUT [season ...]          past forecasts at five Colorado mountains, every member's snow by report morning -> OUT/<season>-<family>.csv.gz (forecasts only)
    alta_or_home.py counts DATA REPORTS              how often the question comes up; never an amount that fell
    alta_or_home.py tries  DATA REPORTS              what the readings can see, on invented reports
    alta_or_home.py score  DATA REPORTS OUT.md --reviewed

DATA is a research-data checkout: alta-or-home/ (from pull), our-start/, chase-bar/reforecast/, backtest/obs/, rendezvous-bowl/. REPORTS is the private Colorado report file, read where it is and never copied; only totals and shares leave.
Needs numpy; pull also xarray, zarr and icechunk (reads about 20 GB from dynamical.org, a few minutes; nothing big is stored).
"""
import collections
import csv
import datetime as dt
import gzip
import io
import json
import pathlib
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from statistics import NormalDist

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_maps as am  # noqa: E402
import ens_archive as ea  # noqa: E402
import ens_score as es  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

HOME = {"STORM": "Steamboat", "CABTP": "Winter Park", "CO070": "Copper Mountain", "SCEC2": "Arapahoe Basin", "SMASS": "Aspen Snowmass"}      # Snowmass stands in for Aspen Highlands
POINT = {c: (am.SITES[c]["lat"], am.SITES[c]["lon"]) for c in HOME}
CLOCK = 12                                                                        # a Colorado report's 24 hours start at 5 am MST the day before, UTC
BOX = dict(latitude=slice(42, 37), longitude=slice(-108, -103))                   # inside the archives' own tiles
NORTH, EAST = 1.25, 1.0                                                           # degrees either side of a place for the wind that balances the height field

# Utah's snow ratio from what the archives hold, as in our_start.py: a + b T + c wind [+ d 100 m wind]. Fitted, weighed by water, on 257 to 280 wet fields a mountain out of 720 GEFS fields with the
# chart's own levels (research-data alta-or-home/levels.py, fit.py, look.py): off by 0.7 to 1.3 (its own spread is 3.0), its level by 2% or less on dates left out.
RATIO = {("ecmwf", "STORM"): (188.6247, -.6594, -.1317), ("gefs", "STORM"): (180.6573, -.6340, -.0817, -.2607),
         ("ecmwf", "CABTP"): (184.0520, -.6418, -.0979), ("gefs", "CABTP"): (179.9179, -.6349, -.0459, -.3154),
         ("ecmwf", "CO070"): (179.0531, -.6187, -.1072), ("gefs", "CO070"): (177.0326, -.6212, -.0599, -.3109),
         ("ecmwf", "SCEC2"): (173.5105, -.5966, -.1158), ("gefs", "SCEC2"): (176.4592, -.6173, -.0721, -.3057),
         ("ecmwf", "SMASS"): (194.1173, -.6794, -.1041), ("gefs", "SMASS"): (186.1413, -.6586, -.0405, -.3664)}


# ---------- the pull ----------
def balanced(z, lats, lons, at):
    """Speed, m/s, of the wind that balances a height field (..., lat, lon) in m around one place."""
    la, lo = (round(x * 4) / 4 for x in at)
    n, s, w, e = (int(np.flatnonzero(np.isclose(v, x))[0]) for v, x in ((lats, la + NORTH), (lats, la - NORTH), (lons, lo - EAST), (lons, lo + EAST)))
    f, m = 2 * 7.292e-5 * np.sin(np.radians(la)), 111_195.0
    u = -9.80665 / f * (z[..., n, w:e + 1].mean(-1) - z[..., s, w:e + 1].mean(-1)) / (2 * NORTH * m)
    v = 9.80665 / f * (z[..., n:s + 1, e].mean(-1) - z[..., n:s + 1, w].mean(-1)) / (2 * EAST * m * np.cos(np.radians(la)))
    return np.hypot(u, v)


def run_days(family, rates, ends, mean_t, winds, lats, lons):
    """{(place, morning, what): members} of one run, as our_start.run_days. winds: [{place: (step, member)}] m/s, in RATIO's order."""
    hours, out = np.diff([0] + list(ends)), {}
    inches = rates * hours[:, None, None, None] * 3600 / ea.IN_MM
    for c, at in POINT.items():
        near = lambda v: sum(w * v[:, :, i, j] for i, j, w in ea.corners(*at, lats, lons))  # noqa: E731,B023
        a, *by = RATIO[family, c]
        ratio = np.clip(a + sum(b * x for b, x in zip(by, (near(mean_t), *(w[c] for w in winds)), strict=True)), 2, 35)
        water = near(inches)
        for m in o.MORNINGS:
            lo = 24 * (m - 1) + CLOCK
            for what, v in (("water", water), ("utah", water * o.by_step(ratio))):
                out[c, m, what] = ea.window_total(list(ends), v, lo, lo + 24)
    return out


def pull(out, seasons):
    import icechunk
    import xarray as xr
    out.mkdir(parents=True, exist_ok=True)
    names = {"ecmwf": ("geopotential_height_500hpa", "geopotential_height_850hpa"), "gefs": ("geopotential_height_500hpa", "pressure_surface", "wind_u_100m", "wind_v_100m")}
    ground = np.loadtxt(HERE / "gefs_ground_co.csv", delimiter=",")
    for f in o.FAMS:
        with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS[f]}/collection.json", timeout=60) as r:
            href = json.load(r)["assets"]["icechunk-https"]["href"]
        b = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)[["precipitation_surface", *names[f]]]
        b = b.sel(**BOX, lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(o.LAST, "h"))).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        have, lats, lons = set(b.init_time.values.astype("datetime64[h]").astype(str)), b.latitude.values, b.longitude.values

        def one(d):
            for tries in range(4):
                try:
                    r = b.sel(init_time=np.datetime64(d.isoformat()))
                    rates, top, low, *uv = (r[v].values.astype(float) for v in ("precipitation_surface", *names[f]))
                    break
                except (OSError, RuntimeError):
                    if tries == 3:
                        raise
                    time.sleep(5)
            ends = (r.lead_time.values / np.timedelta64(1, "h")).astype(int)
            if f == "ecmwf":
                mean_t, winds = o.layer(top, low, 850 / 500), [{c: balanced((top + low) / 2, lats, lons, p) for c, p in POINT.items()}]
            else:
                mean_t = o.layer(top, ground, low / 50000)
                winds = [{c: balanced(top, lats, lons, p) for c, p in POINT.items()},
                         {c: np.hypot(*(sum(w * v[:, :, i, j] for i, j, w in ea.corners(*p, lats, lons)) for v in uv)) for c, p in POINT.items()}]
            return d, run_days(f, rates[1:], ends[1:].tolist(), mean_t, winds, lats, lons)
        for season in seasons or p15.OLD + p15.NEW:
            todo, buf, rows, blank = [d for d in p15.issue_days(season) if f"{d}T00" in have], io.StringIO(), 0, 0
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "morning", "what"] + [f"m{i}" for i in range(p15.MEMBERS[f])])
            with ThreadPoolExecutor(6) as ex:
                for d, got in ex.map(one, todo):
                    for (place, m, what), v in got.items():
                        rows, blank = rows + 1, blank + bool(np.isnan(v).any())
                        w.writerow([d, place, m, what] + ["" if np.isnan(x) else f"{x:.3f}" for x in v])
            (out / f"{season}-{f}.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
            print(f"{season} {o.FAMS[f]}: {len(todo)} runs of {len(p15.issue_days(season))}, {rows} rows, {blank} with a blank member", flush=True)


# ---------- the decisions ----------
ALTA, FIRSTS, MAIN = "CLN", (3, 4, 5, 6, 7), 4                                   # first report morning of a trip, days after the run's date; the one that is read
DAYS = 3                                                                          # report mornings in a trip
EDGE = 6                                                                          # inches more that Alta has to bring to be worth the drives: the mockup's setting
ERAS = (p15.OLD, p15.NEW)                                                         # the European ensemble changed in between (section 14)
WEIGHT = np.concatenate([np.full(p15.MEMBERS[f], .5 / p15.MEMBERS[f]) for f in o.FAMS])      # each ensemble half

Choice = collections.namedtuple("Choice", "day first season alta home where got_alta got_home every got_every")      # alta, home: members' inches; every: {mountain: members' inches}; got: what the reports say


def reports(data, private):
    """{place: {report morning: inches}}: Alta's Collins stake, and the Colorado resorts' own numbers from the private file, estimated mornings out."""
    out = {ALTA: o.reports(data)[ALTA]} | {c: {} for c in HOME}
    code = {n: c for c, n in HOME.items()}
    with open(private) as h:
        for r in csv.DictReader(h):
            if r["resort"] in code and r["estimated"] == "no" and r["snow_in"] != "":
                out[code[r["resort"]]][dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    return out


def forecasts(data):
    """{(family, place, issue): [morning 2 to 9, member]} raw inches at Utah's ratio."""
    both = {**{k: v["utah"] for k, v in o.load(data, p15.OLD + p15.NEW, ("utah",)).items() if k[1] == ALTA},
            **{k: v["utah"] for k, v in o.load(data, p15.OLD + p15.NEW, ("utah",), folder="alta-or-home").items()}}
    return both


def levels(fc, have):
    """{(family, place, winter): what a family's snow is multiplied by}: reported over forecast, mornings 3 to 9, in the other two winters of its era."""
    top, under = collections.Counter(), collections.Counter()
    for (f, c, d), v in fc.items():
        for m in range(3, 10):
            y = have[c].get(d + p15.D1 * m)
            if y is not None:
                top[f, c, p15.winter(d)] += y
                under[f, c, p15.winter(d)] += v[m - o.MORNINGS[0]].mean()
    return {(f, c, s): sum(top[f, c, w] for w in era if w != s) / sum(under[f, c, w] for w in era if w != s) for f in o.FAMS for c in have for era in ERAS for s in era}


def middle(x, w=WEIGHT):
    """The weighted middle member: the number that stands for a forecast."""
    i = np.argsort(x, kind="stable")
    return float(np.interp(.5, np.cumsum(w[i]) - w[i] / 2, x[i]))


def choices(fc, level, have, first=MAIN):
    out = []
    for d in sorted({k[2] for k in fc}):
        s, k = p15.winter(d), slice(first - o.MORNINGS[0], first - o.MORNINGS[0] + DAYS)
        if any((f, c, d) not in fc for f in o.FAMS for c in have):
            continue
        x = {c: np.concatenate([fc[f, c, d][k].sum(0) * level[f, c, s] for f in o.FAMS]) for c in have}
        got = {}
        for c in have:
            v = [have[c].get(d + p15.D1 * (first + i)) for i in range(DAYS)]
            got[c] = None if None in v else sum(v)
        where = max(HOME, key=lambda c: middle(x[c]))
        out.append(Choice(d, first, s, x[ALTA], x[where], where, got[ALTA], got[where], {c: x[c] for c in HOME}, {c: got[c] for c in HOME}))
    return out


def counts(data, private):
    have, fc = reports(data, private), forecasts(data)
    level = levels(fc, have)
    print("forecasts and gaps only: no amount that fell is printed")
    for first in FIRSTS:
        ch = choices(fc, level, have, first)
        a, h = np.array([middle(c.alta) for c in ch]), np.array([middle(c.home) for c in ch])
        known = np.array([c.got_alta is not None and c.got_home is not None for c in ch])
        q = a >= STORM
        print(f"first morning {first}: Alta {STORM}\"+ in {q.sum()} of {len(ch)} runs, {(q & known).sum()} with every report, {len(p15.Draws([c.day for c, k in zip(ch, q & known) if k], n=1).blocks)} ten-day blocks, "
              f"by winter {[int(sum(q & known & np.array([c.season == s for c in ch]))) for s in p15.OLD + p15.NEW]}; Colorado's number {EDGE}\"+ in {(q & known & (h >= EDGE)).sum()}, Alta's {EDGE}\" or more above it in {(q & known & (a - h >= EDGE)).sum()}; "
              "home is " + ", ".join(f"{HOME[k]} {v}" for k, v in collections.Counter(c.where for c, k in zip(ch, q) if k).most_common()))
    old = [c for c in old_choices(data, have) if c.alta >= STORM]
    print(f"older winters: {len(old)} runs of {STORM}\"+ at Alta, {sum(None not in (c.got_alta, c.got_home) for c in old)} with every report, {sum(c.alta - c.home >= EDGE for c in old)} with Alta's {EDGE}\" or more above home's")


# ---------- fifteen older winters ----------
OLDER = tuple(range(2004, 2019))                                                  # the Collins stake's record meets NOAA's older American forecasts (research-data chase-bar/reforecast/: five members, every third run)
GAUGE = {"STORM": "825:CO:SNTL", "CABTP": "335:CO:SNTL", "CO070": "415:CO:SNTL", "SMASS": "542:CO:SNTL"}      # no A-Basin: its cell there is Copper's
CELL = {"Alta": ALTA, "Steamboat": "STORM", "Winter Park": "CABTP", "Copper": "CO070", "Snowmass": "SMASS"}
Old = collections.namedtuple("Old", "day season alta home where got_alta got_home every got_every")      # inches: expected and what came; Colorado's from its gauge


def old_reports(data, have):
    """{place: {report morning: inches}} back to 2004. Alta: the stake, where a day its file leaves out had no new snow. Colorado: the gauge's water of the day before times the inches the resort reported for an inch of it in the
    six recent winters. Also those inches."""
    water, per = es.gauge_days(data / "backtest/obs"), {}
    out = {ALTA: dict(have[ALTA])}
    for w in OLDER:
        for i in range(180):
            out[ALTA].setdefault(dt.date(w, 11, 1) + p15.D1 * i, 0.0)
    for c, g in GAUGE.items():
        both = [(have[c][d], water[g][d - p15.D1]) for d in have[c] if d - p15.D1 in water[g] and p15.winter(d) in p15.OLD + p15.NEW]
        per[c] = sum(a for a, _ in both) / sum(b for _, b in both)
        out[c] = {d + p15.D1: v * per[c] for d, v in water[g].items()}
    return out, per


def old_forecasts(data):
    """{(place, issue): {report morning: inches of water, the five members' average}}, mornings 3 to 9."""
    part = collections.defaultdict(list)
    for w in OLDER:
        with gzip.open(data / f"chase-bar/reforecast/{w}-gefsv12.csv.gz", "rt") as h:
            rd = csv.reader(h)
            ends = [int(x) for x in next(rd)[3:]]
            for issue, _, p, *v in rd:
                if p in CELL:
                    start = o.START[ALTA] if CELL[p] == ALTA else CLOCK
                    part[CELL[p], dt.date.fromisoformat(issue)].append([sum(float(x) * max(0, min(24 * m + start, e) - max(24 * (m - 1) + start, e - 6)) / 6 for e, x in zip(ends, v)) for m in range(3, 10)])
    return {k: dict(zip(range(3, 10), np.mean(v, 0))) for k, v in part.items() if len(v) == 5}


def old_choices(data, have, first=MAIN, homes=tuple(GAUGE)):
    """As choices(), a number a place: the straight line of what fell on the forecast water, both over the trip's mornings, from the other older winters."""
    fc, (fell, _) = old_forecasts(data), old_reports(data, have)
    call = {k: sum(v[first + i] for i in range(DAYS)) for k, v in fc.items()}
    got = {}
    for c, d in (k for k in fc if k[0] in (ALTA, *homes)):
        v = [fell[c].get(d + p15.D1 * (first + i)) for i in range(DAYS)]
        got[c, d] = None if None in v else sum(v)
    line = {}
    for c in (ALTA, *homes):
        for w in OLDER:
            x, y = np.array([(call[k], got[k]) for k in call if k[0] == c and p15.winter(k[1]) != w and got[k] is not None]).T
            b = np.cov(x, y)[0, 1] / x.var(ddof=1)
            line[c, w] = y.mean() - b * x.mean(), b
    out = []
    for d in sorted({k[1] for k in fc}):
        w = p15.winter(d)
        if all((c, d) in call for c in (ALTA, *homes)):
            n = {c: line[c, w][0] + line[c, w][1] * call[c, d] for c in (ALTA, *homes)}
            where = max(homes, key=lambda c: n[c])
            out.append(Old(d, w, n[ALTA], n[where], where, got[ALTA, d], got[where, d], {c: n[c] for c in homes}, {c: got[c, d] for c in homes}))
    return out


# ---------- the odds ----------
STRETCHES = np.arange(.8, 3.01, .05)                                              # how far the dots may be pulled apart, tried on the other winters
SNOWY = 3                                                                         # inches: a place's number for its spread to be read, and for its stretch to be fitted
BANDS = (1 / 3, 2 / 3)


def stretched(x, k):
    """The members pulled k times as far from their middle one, on the square root of the inches: small storms stay above zero and big ones fan out."""
    mid = np.sqrt(middle(x))
    return np.maximum(mid + k * (np.sqrt(x) - mid), 0) ** 2


def crps(x, y, w=WEIGHT):
    """The average distance from a set of dots to what fell, less half their distance from each other. x: (member,), or (set, member) with every set in the same order."""
    i = np.argsort(np.atleast_2d(x)[-1], kind="stable")
    x, w = np.atleast_2d(x)[:, i], w[i]
    c = np.cumsum(w)[:-1]
    v = np.abs(x - y) @ w - np.diff(x) @ (c * (1 - c))
    return v if len(v) > 1 else float(v[0])


def costs(ch, places):
    """(winters, [case, stretch]) the distance from what fell to these places' dots at every stretch, on windows where the place's number is SNOWY or more."""
    cases = [(c.season, x, y) for c in ch for p in places for x, y in [(c.alta, c.got_alta) if p == ALTA else (c.every[p], c.got_every[p])] if y is not None and middle(x) >= SNOWY]
    return np.array([s for s, _, _ in cases]), np.array([crps(stretched(x, STRETCHES[:, None]), y) for _, x, y in cases])


def stretches(ch):
    """{winter: (Alta's stretch, Colorado's)}: the ones that come nearest what fell in the other winters."""
    fit = [costs(ch, places) for places in ([ALTA], list(HOME))]
    return {s: tuple(float(STRETCHES[v[w != s].sum(0).argmin()]) for w, v in fit) for s in p15.OLD + p15.NEW}


def odds(a, h, edge=EDGE):
    """The share of members that bring Alta this much more."""
    return float(WEIGHT[a - h >= edge].sum())


def place_in(x, y):
    """The share of members below what fell, ties half."""
    return float(WEIGHT[x < y].sum() + WEIGHT[x == y].sum() / 2)


def by_gap(gap, won, at, ridge=1.0):
    """Two numbers side by side: how often Alta won by the edge at this gap, from other cases (a logistic line on the gap; ridge keeps it finite where every case went one way)."""
    x, b = np.column_stack([np.ones(len(gap)), np.asarray(gap) / 10]), np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ b))
        b = b + np.linalg.solve((x * (p * (1 - p))[:, None]).T @ x + np.diag([1e-9, ridge]), x.T @ (won - p) - np.array([0, ridge * b[1]]))
    return 1 / (1 + np.exp(-(b[0] + b[1] * np.asarray(at) / 10)))


# ---------- the readings ----------
STORM = 12                                                                        # inches at Alta in the trip's three mornings: when the question comes up at all
SPAN = .8                                                                         # the middle 80% of the dots


class Winters:
    """Whole winters redrawn; every statistic is a ratio of sums over cases."""

    def __init__(self, seasons, n=p15.DRAWS, seed=20261227):
        self.names, self.of = np.unique(seasons, return_inverse=True)
        rng, k = np.random.default_rng(seed), len(self.names)
        self.w = np.array([np.bincount(rng.integers(0, k, k), minlength=k) for _ in range(n)])

    def mean(self, v, weight=None):
        weight = np.ones(len(v)) if weight is None else weight
        top, under = (np.bincount(self.of, x, len(self.names)) for x in (np.asarray(v, float) * weight, weight))
        with np.errstate(invalid="ignore", divide="ignore"):
            return float(top.sum() / under.sum()), p15.span((self.w @ top) / (self.w @ under))


def cover(cases, draws=None, n=p15.DRAWS):
    """cases: [(issue day, share of members below what fell)]. How often what fell lay inside the middle 80%, its range, how often under and over it, and the word."""
    days, at = [d for d, _ in cases], np.array([v for _, v in cases])
    lo = (1 - SPAN) / 2
    inside = ((at >= lo) & (at <= 1 - lo)).astype(float)
    share, r = (draws or p15.Draws(days, n=n)).ratio(inside, np.ones(len(at)))
    return dict(share=share, r=r, under=float((at < lo).mean()), over=float((at > 1 - lo).mean()), n=len(at), says=p15.say_range(share, r, SPAN))


def spreads(ch, k):
    """{what: [(day, place in the members)]} for Colorado, Alta and the gap. k: {winter: (Alta's stretch, Colorado's)}, or ones for the dots as drawn."""
    out = {"Colorado": [], "Alta": [], "The gap": []}
    for c in ch:
        ka, kh = k[c.season]
        out["Colorado"] += [(c.day, place_in(stretched(x, kh), c.got_every[p])) for p, x in c.every.items() if c.got_every[p] is not None and middle(x) >= SNOWY]
        if c.got_alta is not None and middle(c.alta) >= SNOWY:
            out["Alta"].append((c.day, place_in(stretched(c.alta, ka), c.got_alta)))
        if c.got_alta is not None and c.got_home is not None and middle(c.alta) >= STORM:
            out["The gap"].append((c.day, place_in(stretched(c.alta, ka) - stretched(c.home, kh), c.got_alta - c.got_home)))
    return out


def asked(ch):
    return [c for c in ch if c.got_alta is not None and c.got_home is not None and middle(c.alta) >= STORM]


def table(ch, k, edge=EDGE):
    """One row a case of the question: the two numbers, the odds by each way of telling them, and what came."""
    q = asked(ch)
    a, h = np.array([middle(c.alta) for c in q]), np.array([middle(c.home) for c in q])
    came = np.array([c.got_alta - c.got_home for c in q])
    won, season = (came >= edge).astype(float), np.array([c.season for c in q])
    drawn = np.array([odds(c.alta, c.home, edge) for c in q])
    wide = np.array([odds(stretched(c.alta, k[c.season][0]), stretched(c.home, k[c.season][1]), edge) for c in q])
    two, usual = np.zeros(len(q)), np.zeros(len(q))
    for s in set(season):
        o_, t = season != s, season == s
        two[t], usual[t] = by_gap((a - h)[o_], won[o_], (a - h)[t]), won[o_].mean()
    return dict(day=[c.day for c in q], season=season, a=a, h=h, came=came, won=won, drawn=drawn, wide=wide, two=two, usual=usual)


def better(first, second, won, dr):
    """How much smaller the first odds' squared miss is than the second's, as a share of the second's: (share, range)."""
    m1, m2 = (first - won) ** 2, (second - won) ** 2
    v, r = dr.ratio(m1, m2)
    return 1 - v, (1 - r[1], 1 - r[0])


def says_adds(r):
    return "The dots add something" if r[0] > 0 else "The two numbers alone do better" if r[1] < 0 else "Nothing shown beyond the two numbers"


def picks(t, edge=EDGE):
    """{plan: which cases it drives to Alta}."""
    out = {"Always go": np.ones(len(t["came"]), bool), "Go when Alta's number is that far above home's": t["a"] - t["h"] >= edge}
    if "wide" in t:
        out["Go when half the dots or more say so"] = t["wide"] >= .5
    out["Knowing what would fall"] = t["came"] >= edge
    return out


def says_choice(both, r, parts):
    """both: inches gained a case over always going, six and fifteen winters together; r its range; parts: the two groups' own."""
    if r[0] > 0 and min(parts) > 0:
        return "The comparison picks better than always going"
    return "It picks worse than always going" if r[1] < 0 else "Not shown to pick better than always going"


def read(ch, old, n=p15.DRAWS):
    """Every reading. ch: the six winters' choices, four days ahead; old: the fifteen older winters'."""
    one = {s: (1, 1) for s in p15.OLD + p15.NEW}
    k = stretches(ch)
    out = {"stretch": k, "drawn": {w: cover(v, n=n) for w, v in spreads(ch, one).items()}, "wide": {w: cover(v, n=n) for w, v in spreads(ch, k).items()}}
    t = table(ch, k)
    dr = p15.Draws(t["day"], n=n)
    out["t"], out["adds"] = t, {(x, y): better(t[x], t[y], t["won"], dr) for x, y in (("wide", "two"), ("wide", "drawn"), ("drawn", "two"), ("two", "usual"), ("wide", "usual"))}
    q = [c for c in old if c.got_alta is not None and c.got_home is not None and c.alta >= STORM]
    u = dict(season=np.array([c.season for c in q]), a=np.array([c.alta for c in q]), h=np.array([c.home for c in q]), came=np.array([c.got_alta - c.got_home for c in q]))
    out["u"] = u
    plan = "Go when Alta's number is that far above home's"
    gain = [np.where(picks(v)[plan], 0, EDGE - v["came"]) for v in (t, u)]        # against always going: what staying saved, less what it gave up
    w = np.concatenate([np.full(len(gain[0]), 1 / 3), np.ones(len(gain[1]))])     # the six winters hold a run every day, the older ones every third day
    both = Winters(np.concatenate([t["season"], u["season"]]), n).mean(np.concatenate(gain), w)
    out["gain"] = (both[0], both[1], [float(g.mean()) for g in gain])
    out["says"] = says_adds(out["adds"]["wide", "two"][1]), says_choice(both[0], both[1], out["gain"][2])
    return out


def dealt(ch, g):
    """The same cases with what fell moved round by a random number of places, so runs of one storm stay together and no forecast knows its own."""
    n = int(g.integers(len(ch) // 5, len(ch) * 4 // 5))
    return [c._replace(got_alta=d.got_alta, got_home=d.got_home, got_every=d.got_every) for c, d in zip(ch, ch[n:] + ch[:n])]


def tried(job):
    """What the readings can see: invented reports on the real forecasts. What falls is a spot in the dots, pulled `true` times as far apart, the same spot for every run of one five-day spell, alike among the Colorado mountains (0.8) and half as
    alike (0.4) between them and Alta. On the older winters it is our number with a scatter of 0.9 on the square root. true 0: forecasts worth nothing, what fell dealt out again among the runs of a foot or more, whole spells together."""
    data, private, true, k, draws = job
    null, true = not true, true or 1.3
    have, fc = reports(data, private), forecasts(data)
    ch, old = choices(fc, levels(fc, have), have), old_choices(data, have)
    phi = np.vectorize(NormalDist().cdf)
    spell = {d: i for i, d in enumerate(sorted({(c.day.toordinal() + 4) // 5 for c in [*ch, *old]}))}

    def spot(x, u, true):
        x = stretched(x, true)
        i = np.argsort(x)
        return float(np.interp(u, np.cumsum(WEIGHT[i]) - WEIGHT[i] / 2, x[i]))
    got = collections.Counter()
    for j in range(k):
        g = np.random.default_rng(j)
        z = g.standard_normal((len(spell), 3 + len(HOME)))
        home, alta = z[:, 0], .4 * z[:, 0] + np.sqrt(1 - .16) * z[:, 1]
        u = {c: phi(np.sqrt(.8) * home + np.sqrt(.2) * z[:, 3 + i]) for i, c in enumerate(HOME)} | {ALTA: phi(alta)}
        fake = []
        for c in ch:
            i = spell[(c.day.toordinal() + 4) // 5]
            e = {p: None if c.got_every[p] is None else spot(x, u[p][i], true) for p, x in c.every.items()}
            fake.append(c._replace(got_alta=None if c.got_alta is None else spot(c.alta, u[ALTA][i], true), got_every=e, got_home=e[c.where]))
        fold = []
        for c in old:
            i = spell[(c.day.toordinal() + 4) // 5]
            put = lambda n, q: max(np.sqrt(max(n, 0)) + .9 * q, 0) ** 2  # noqa: E731
            fold.append(c._replace(got_alta=put(c.alta, alta[i]), got_home=put(c.home, home[i])))
        if null:
            fake, fold = dealt(asked(fake), g), dealt([c for c in fold if c.alta >= STORM], g)
        r = read(fake, fold, draws)
        got["Colorado as drawn: " + r["drawn"]["Colorado"]["says"]] += 1
        got["Colorado pulled apart: " + r["wide"]["Colorado"]["says"]] += 1
        got["gap as drawn: " + r["drawn"]["The gap"]["says"]] += 1
        got["gap pulled apart: " + r["wide"]["The gap"]["says"]] += 1
        for w in r["says"]:
            got[w] += 1
    return ("forecasts worth nothing" if null else f"what falls is spread {true} times as wide as the dots") + f"; {k} tries: " + ", ".join(f"{w} {n}" for w, n in sorted(got.items()))


def tries(data, private, k=60, draws=400):
    with ProcessPoolExecutor(4) as ex:
        for line in ex.map(tried, [(data, private, true, k, draws) for true in (0, 1, 1.3, 1.6, 2)]):
            print(line, flush=True)


pct = lambda v: f"{100 * v:.0f}%"  # noqa: E731
rng = lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731


def plans(v):
    """Lines of a table: each plan's inches a case over staying home (Alta's snow less Colorado's less the edge, where it drives), its drives, and how often it was the right side."""
    right = v["came"] >= EDGE
    return [f"| {p} | {np.where(go, v['came'] - EDGE, 0).mean():+.1f}\" | {pct(go.mean())} | {pct((go == right).mean())} |" for p, go in picks(v).items()]


def score(data, private):
    have, fc = reports(data, private), forecasts(data)
    level = levels(fc, have)
    by = {m: choices(fc, level, have, m) for m in FIRSTS}
    return page(by, old_choices(data, have), old_choices(data, have, homes=tuple(c for c in GAUGE if c != "SMASS")))


def page(by, old, near):
    """The results page. by: {days ahead: the six winters' choices}; old: the older winters'; near: the same without Snowmass, whose gauge is on another mountain."""
    ch = by[MAIN]
    r = read(ch, old)
    t, u = r["t"], r["u"]
    L = ["# Alta or Colorado", "", f"Rules: `research/PLAN.md` section 63. Script: `research/alta_or_home.py`. Three report mornings, the first {MAIN} days after the run's date unless said. Totals and shares only; no resort's report is listed.", "",
         f"**1. The dots' spread.** Middle {pct(SPAN)} of the dots against what fell.", "", "| Dots | Of | Inside | 95% | Under, over | Cases | Word |", "|---|---|---|---|---|---|---|"]
    for name, what in (("As drawn", "drawn"), ("Pulled apart", "wide")):
        L += [f"| {name} | {w} | {pct(v['share'])} | {rng(v['r'])} | {pct(v['under'])}, {pct(v['over'])} | {v['n']} | {v['says']} |" for w, v in r[what].items()]
    L += ["", "How far apart they were pulled, Alta and Colorado, by winter left out: " + "; ".join(f"{s}-{(s + 1) % 100:02d} {a:.2f}, {b:.2f}" for s, (a, b) in r["stretch"].items()), "",
          "| Mountain, as drawn | Inside | Under, over | Cases |", "|---|---|---|---|"]
    for c in HOME:
        v = cover([(x.day, place_in(x.every[c], x.got_every[c])) for x in ch if x.got_every[c] is not None and middle(x.every[c]) >= SNOWY], n=200)
        L.append(f"| {HOME[c]} | {pct(v['share'])} | {pct(v['under'])}, {pct(v['over'])} | {v['n']} |")
    n, blocks = len(t["came"]), len(p15.Draws(t["day"], n=1).blocks)
    L += ["", f"**2. The odds of {EDGE}\"+ more at Alta.** {n} runs in {blocks} ten-day blocks where Alta's number was {STORM}\"+. It came {pct(t['won'].mean())} of the time.", "", f"**{r['says'][0]}.**", "",
          "| Odds by | against | Squared miss smaller by | 95% |", "|---|---|---|---|"]
    names = {"wide": "dots pulled apart", "drawn": "dots as drawn", "two": "the two numbers", "usual": "the usual share"}
    L += [f"| {names[x]} | {names[y]} | {100 * v:.0f}% | {rng(q)} |" for (x, y), (v, q) in r["adds"].items()]
    L += ["", "| Said | " + " | ".join(f"{names[k]}: said, came, runs" for k in ("drawn", "wide", "two")) + " |", "|---|---|---|---|"]
    for lo, hi in ((0, BANDS[0]), BANDS, (BANDS[1], 1.01)):
        L.append(f"| {pct(lo)} to {pct(min(hi, 1))} | " + " | ".join(f"{pct(t[k][q].mean())}, {pct(t['won'][q].mean())}, {q.sum()}" if (q := (t[k] >= lo) & (t[k] < hi)).any() else "none" for k in ("drawn", "wide", "two")) + " |")
    g, q, parts = r["gain"]
    L += ["", f"**3. The choice.** Going only when Alta's number is {EDGE}\" or more above home's, against always going at {STORM}\"+: {g:+.1f}\" a case ({q[0]:+.1f} to {q[1]:+.1f}), six winters {parts[0]:+.1f}, fifteen older ones {parts[1]:+.1f}. **{r['says'][1]}.**", "",
          "Inches a case over staying home, with the edge taken off Alta's:"]
    for name, v in (("Six winters, both ensembles", t), ("Fifteen older winters, five American members, Colorado from gauges", u)):
        L += ["", f"{name}, {len(v['came'])} cases; Alta beat home by {EDGE}\"+ in {pct((v['came'] >= EDGE).mean())}, home beat Alta in {pct((v['came'] < 0).mean())}; on average Alta got {v['came'].mean():.1f}\" more", "", "| Plan | Over staying | Drives | Right side |", "|---|---|---|---|", *plans(v)]
    L += ["", "**Beside, no reading**", "", "| Alta's number above home's by | Six winters: Alta by 6\"+, home more, average gap, cases | Fifteen older |", "|---|---|---|"]
    for lo, hi in ((-99, 0), (0, 6), (6, 12), (12, 99)):
        cell = []
        for v in (t, u):
            q = (v["a"] - v["h"] >= lo) & (v["a"] - v["h"] < hi)
            cell.append(f"{pct((v['came'][q] >= EDGE).mean())}, {pct((v['came'][q] < 0).mean())}, {v['came'][q].mean():+.1f}\", {q.sum()}" if q.any() else "none")
        gap = "home ahead" if lo < 0 else f'{lo}" up' if hi > 90 else f'{lo} to {hi}"'
        L.append(f"| {gap} | {' | '.join(cell)} |")
    L += ["", "| First morning | Cases | Alta by 6\"+ | Always go: over staying | Numbers: over staying, right | Dots pulled apart: over staying, right |", "|---|---|---|---|---|---|"]
    for m in FIRSTS:
        v = table(by[m], stretches(by[m]))
        p = list(picks(v).values())
        net = lambda go: f"{np.where(go, v['came'] - EDGE, 0).mean():+.1f}\""  # noqa: E731,B023
        hit = lambda go: pct((go == (v["came"] >= EDGE)).mean())  # noqa: E731,B023
        L.append(f"| {m} days | {len(v['came'])} | {pct(v['won'].mean())} | {net(p[0])} | {net(p[1])}, {hit(p[1])} | {net(p[2])}, {hit(p[2])} |")
    L += ["", "| Alta must beat it by | Came | Dots as drawn said | Pulled apart said | Always go, over staying | Numbers | Dots pulled apart |", "|---|---|---|---|---|---|---|"]
    for e in (3, 6, 9, 12):
        v = table(ch, r["stretch"], e)
        net = lambda go: f"{np.where(go, v['came'] - e, 0).mean():+.1f}\""  # noqa: E731,B023
        p = list(picks(v, e).values())
        L.append(f"| {e}\" | {pct(v['won'].mean())} | {pct(v['drawn'].mean())} | {pct(v['wide'].mean())} | {net(p[0])} | {net(p[1])} | {net(p[2])} |")
    q = [c for c in near if c.got_alta is not None and c.got_home is not None and c.alta >= STORM]
    v = dict(a=np.array([c.alta for c in q]), h=np.array([c.home for c in q]), came=np.array([c.got_alta - c.got_home for c in q]))
    L += ["", f"The older winters without Snowmass (its gauge is on Independence Pass), {len(q)} cases:", "", "| Plan | Over staying | Drives | Right side |", "|---|---|---|---|", *plans(v)]
    few = [c for c in asked(ch) if None not in c.got_every.values()]
    top = [max(c.got_every.values()) for c in few]
    L += ["", f"Whatever Colorado mountain got the most, picked afterward ({len(few)} runs with all five reports): Alta beat it by {EDGE}\"+ {pct(np.mean([c.got_alta - x >= EDGE for c, x in zip(few, top)]))}, against {pct(np.mean([c.got_alta - c.got_home >= EDGE for c in few]))} for the one our number named.",
          "", "| Winter | Cases | Alta by 6\"+ | Always go | Numbers | Dots pulled apart |", "|---|---|---|---|---|---|"]
    for v in (t, u):
        p = list(picks(v).values())
        for s in sorted(set(v["season"])):
            q = v["season"] == s
            net = lambda go: f"{np.where(go, v['came'] - EDGE, 0)[q].mean():+.1f}\""  # noqa: E731,B023
            L.append(f"| {s}-{(s + 1) % 100:02d} | {q.sum()} | {pct((v['came'][q] >= EDGE).mean())} | {net(p[0])} | {net(p[1])} | {net(p[2]) if 'wide' in v else '–'} |")
    return "\n".join(L) + "\n"


def main(a):
    if a[:1] == ["pull"] and len(a) > 1:
        return pull(pathlib.Path(a[1]), tuple(int(x) for x in a[2:]))
    if a[:1] == ["counts"] and len(a) == 3:
        return counts(pathlib.Path(a[1]), pathlib.Path(a[2]))
    if a[:1] == ["tries"] and len(a) == 3:
        return tries(pathlib.Path(a[1]), pathlib.Path(a[2]))
    if a[:1] == ["score"]:
        if a[-1:] != ["--reviewed"] or len(a) != 5:
            sys.exit("score reads reports beside forecasts: only after the rules are reviewed, with --reviewed")
        return pathlib.Path(a[3]).write_text(score(pathlib.Path(a[1]), pathlib.Path(a[2])))
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
