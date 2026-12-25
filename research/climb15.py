#!/usr/bin/env python3
"""Can the 15-day chart's storm sizes and big-storm odds be made better, one change at a time? Rules, scores and the winters set aside: research/PLAN.md section 25. One-off.

Usage:
    climb15.py flow   OUT              each member's 500 mb wind over the two places, by gauge day -> OUT/<season>-<family>.csv.gz (forecasts only)
    climb15.py start  DATA             the starting scores, tuning winters
    climb15.py noise  DATA TRIES       the whole climb on invented gauges: how often it keeps a change when none is right, and when one is (TRIES a planted fault, three times that with none)
    climb15.py climb  DATA LOG.md --reviewed
    climb15.py aside  DATA LOG.md --reviewed     the winters set aside, once, with whatever the climb kept

DATA is a research-data checkout: ensembles/daily/ (plume15.py pull), ensembles/flow500/ (flow) and backtest/obs/. Needs numpy; flow also xarray, zarr and icechunk.
"""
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

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import ens_archive as ea  # noqa: E402
import plume15 as p15  # noqa: E402


# ---------- the 500 mb wind ----------
AROUND = {"CLN": (41.75, 39.25), "689:WY:SNTL": (44.75, 42.25)}                   # north and south of each place
WEST, EAST = -112.0, -109.25                                                      # inside the archive's own tiles, so a run is one or four reads


def wind(z, lats, lons):
    """{place: (u, v)} in m/s from heights: the wind that balances them. z: (..., lat, lon) in m."""
    at = lambda v, x: int(np.flatnonzero(np.isclose(v, x))[0])  # noqa: E731
    out = {}
    for p, (n, s) in AROUND.items():
        mid = (n + s) / 2
        f, m = 2 * 7.292e-5 * np.sin(np.radians(mid)), 111_195.
        w, e = at(lons, WEST), at(lons, EAST)
        north, south = z[..., at(lats, n), w:e + 1].mean(-1), z[..., at(lats, s), w:e + 1].mean(-1)
        band = z[..., at(lats, n):at(lats, s) + 1, :].mean(-2)
        out[p] = -9.80665 / f * (north - south) / ((n - s) * m), 9.80665 / f * (band[..., e] - band[..., w]) / ((EAST - WEST) * m * np.cos(np.radians(mid)))
    return out


def flow(out):
    import icechunk
    import xarray as xr
    out.mkdir(parents=True, exist_ok=True)
    start = {k: z for k, (_, _, z) in ea.places().items() if k in p15.PLACES}
    for family in p15.PAIR:
        with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS[family]}/collection.json", timeout=60) as r:
            href = json.load(r)["assets"]["icechunk-https"]["href"]
        b = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)["geopotential_height_500hpa"]
        b = b.sel(latitude=slice(45, 39.25), longitude=slice(WEST, EAST), lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(300, "h"))).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        hours, lats, lons = (b.lead_time.values / np.timedelta64(1, "h")).astype(int), b.latitude.values, b.longitude.values

        def one(d):
            for tries in range(3):
                try:
                    uv = wind(b.sel(init_time=np.datetime64(d.isoformat())).values.astype(float), lats, lons)
                    break
                except (OSError, RuntimeError):
                    if tries == 2:
                        raise
                    time.sleep(5)
            rows = []
            for p, z in start.items():
                for k in range(1, 12):
                    i = (hours >= 24 * k + z) & (hours <= 24 * k + z + 24)
                    rows += [[d, p, k, n] + [f"{x:.1f}" for x in np.nanmean(v[i], 0)] for n, v in zip("uv", uv[p])]
            return rows
        for season in p15.OLD + p15.NEW:
            if (out / f"{season}-{family}.csv.gz").exists():
                continue
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "day", "part"] + [f"m{i}" for i in range(p15.MEMBERS[family])])
            with ThreadPoolExecutor(8) as ex:
                for rows in ex.map(one, p15.issue_days(season)):
                    w.writerows(rows)
            (out / f"{season}-{family}.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
            print(season, family, flush=True)


# ---------- the cases ----------
TUNE, ASIDE = (2020, 2021, 2023, 2024), (2022, 2025)                              # set aside: the last winter of each of section 21's eras
WIN = ((3, 5), (6, 8), (9, 11))
QS = (np.arange(21) + .5) / 21                                                    # what is usual, as 21 equal parts
PARTS = {"now": (0, 0), "before": (1, 1), "early": (0, -1), "late": (0, 1)}      # (runs back, days on): yesterday's run counts the same days one further out
TURN = (230, 260, 290)                                                            # 500 mb wind from: under 230, 230 to 260, 260 to 290, past 290 degrees
SOFT = 30                                                                         # a cut of the factor is pulled to 1 as if by this many average cases
GAIN, WINTERS, SPARE, LOW = .01, 3, .005, 5                                       # keep: 1%+ better, in 3+ of 4 winters, the other score at most 0.5% worse, the 5th percentile of the redrawn gain above 0


class Cases:
    """One row a place, run and three-day window: what the gauge got, each member's water (two reads, each also a day early, a day late and from yesterday's run) and wind, what is usual."""

    def __init__(self, data, seasons, gauge, known):
        """gauge: what fell. known: {winter left out, or None: the gauge without it and without the winters set aside}, for what is usual."""
        fc = p15.load(data, seasons, reads=("chart", "gauge"))
        air = {}
        for f in p15.PAIR:
            for s in seasons:
                with gzip.open(data / f"ensembles/flow500/{s}-{f}.csv.gz", "rt") as h:
                    rd = csv.reader(h)
                    next(rd)
                    for issue, place, k, part, *v in rd:
                        air.setdefault((f, place, dt.date.fromisoformat(issue)), {})[part, int(k)] = np.array(v, float)
        keys, raw, turn = [], {(f, r, n): [] for f in p15.PAIR for r in ("chart", "gauge") for n in PARTS}, {(f, n): [] for f in p15.PAIR for n in PARTS}
        self.usual, self.odds = {n: [] for n in known}, {n: [] for n in known}
        for p, place in enumerate(p15.PLACES):
            for d in sorted({k[3] for k in fc if k[2] == place}):
                if any((f, "chart", place, e) not in fc for f in p15.PAIR for e in (d, d - p15.D1)):
                    continue                                                      # the first run of a winter has no yesterday
                for w, (a, b) in enumerate(WIN):
                    y = gauge[place].total(d, a, b)
                    if np.isnan(y):
                        continue
                    keys.append((d, p, w, p15.winter(d), int((d + a * p15.D1).month < 7), y))
                    for n, g in known.items():
                        around = g[place].around(d, a, b, 3)
                        self.usual[n].append(np.quantile(around, QS)), self.odds[n].append((around >= p15.BIG[place]).mean())
                    for f in p15.PAIR:
                        for n, (back, on) in PARTS.items():
                            run, days = d - back * p15.D1, range(a + on, b + on + 1)
                            for r in ("chart", "gauge"):
                                raw[f, r, n].append(fc[f, r, place, run][days[0] - 1:days[-1]].sum(0))
                            wet = fc[f, "chart", place, run][days[0] - 1:days[-1]] + 1e-4
                            u, v = (sum(x * air[f, place, run][part, min(k, 11)] for x, k in zip(wet, days)) / wet.sum(0) for part in "uv")
                            turn[f, n].append(np.degrees(np.arctan2(-u, -v)) % 360)
        self.day = [k[0] for k in keys]
        self.place, self.win, self.season, self.late = (np.array([k[i] for k in keys]) for i in (1, 2, 3, 4))
        self.y = np.array([k[5] for k in keys])
        self.usual, self.odds = {n: np.array(v) for n, v in self.usual.items()}, {n: np.array(v) for n, v in self.odds.items()}
        self.big = np.array([p15.BIG[p] for p in p15.PLACES])[self.place]
        self.raw = {k: np.array(v) for k, v in raw.items()}
        self.turn = {k: np.searchsorted(TURN, np.array(v), side="right") for k, v in turn.items()}
        self.size = np.ones(len(keys))                                            # the average total at each place, set by scale()

    def scale(self, by):
        self.size = by[self.place]
        return self


# ---------- the forecast ----------
NONE = {"power": 1., "lean": .5, "yesterday": 0., "shift": 0., "spread": 1., "usual": 0., "pull": 0., "stretch": (0., 1.), "mark": 1.}
GRID = {"power": np.arange(.7, 1.31, .1), "lean": np.arange(.2, .81, .1), "yesterday": np.arange(0, .51, .1), "shift": np.arange(0, .51, .1), "spread": np.arange(.6, 1.41, .1), "usual": np.arange(0, .51, .1),
        "pull": np.arange(0, .61, .1), "stretch": [(a, b) for a in np.arange(-.6, .61, .2) for b in np.arange(.6, 1.41, .2)], "mark": np.arange(.7, 1.31, .1)}
SIZES = {"yesterday": "Yesterday's run counted in beside today's", "wind": "The water factor by each member's 500 mb wind direction", "spread": "Members pushed out from their average, or pulled in",
         "usual": "A share of what is usual for the date mixed in", "distance": "A water factor for each distance", "power": "Big amounts raised more, or less, than small ones",
         "half": "A water factor for November and December, another for January on", "lean": "European and American not weighed alike", "gauge": "Four grid points around the gauge in place of one cell",
         "shift": "Each member also a day early and a day late"}
ODDS = {"pull": "The odds pulled toward the usual ones", "stretch": "The odds stretched or squeezed, and shifted", "mark": "The mark for a big storm moved, on the chart's side only"}


def calibrate(c, P, tr):
    """The water factors, from the rows tr alone: the chart's recipe (gauge over forecast, days 6 to 8) and whatever cuts P asks for."""
    read = "gauge" if P.get("gauge") else "chart"
    f = {k: np.zeros((2, 3)) for k in p15.PAIR}
    for k in p15.PAIR:
        for w in range(3):
            got = (c.raw[k, read, "now"] ** P["power"][w]).mean(1)                # each distance's own power, so a power alone doesn't move the level
            for p in (0, 1):
                q = tr & (c.place == p) & (c.win == (w if P.get("distance") else 1))
                f[k][p, w] = c.y[q].sum() / got[q].sum()
    cut = {"half": np.ones((2, 2)), "wind": np.ones((2, 4))}
    bold = {k: c.raw[k, read, "now"] ** P["power"][c.win][:, None] * f[k][c.place, c.win][:, None] for k in p15.PAIR}
    both = sum(v.mean(1) for v in bold.values()) / 2

    def part(which, n, p):
        """A cut's factor: gauge over forecast in it, over the same at this place on all days (the level is not the cut's to move), pulled toward 1."""
        here = tr & (c.place == p)
        q, level, soft = here & (which == n), c.y[here].sum() / both[here].sum(), SOFT * c.y[here].mean()
        return (c.y[q].sum() + soft) / (level * both[q].sum() + soft)
    if P.get("wind"):
        by = np.array([sum((v * (c.turn[k, "now"] == t)).mean(1) for k, v in bold.items()) for t in range(4)]).argmax(0)       # the wind most of a case's water came on
        cut["wind"] = np.array([[part(by, t, p) for t in range(4)] for p in (0, 1)])
        both = both * cut["wind"][c.place, by]
    if P.get("half"):
        cut["half"] = np.array([[part(c.late, h, p) for h in (0, 1)] for p in (0, 1)])
    return f, cut


def forecast(c, P, tr):
    """(members' inches, their weights), one row a case. tr: the rows every factor may be read from."""
    f, cut = calibrate(c, P, tr)
    b, at = P["power"][c.win][:, None], c.win
    parts = []
    old, off = P["yesterday"][at], P["shift"][at]
    for k, w in zip(p15.PAIR, (P["lean"][at], 1 - P["lean"][at])):
        by = (f[k][c.place, at] * cut["half"][c.place, c.late])[:, None]
        for n, s in (("now", (1 - old) * (1 - off)), ("before", old), ("early", (1 - old) * off / 2), ("late", (1 - old) * off / 2)):
            if s.any():
                x = c.raw[k, "gauge" if P.get("gauge") else "chart", n] ** b * by * cut["wind"][c.place[:, None], c.turn[k, n]]
                parts.append((x, np.repeat((w * s / x.shape[1])[:, None], x.shape[1], 1)))
    x, w = (np.concatenate(v, 1) for v in zip(*parts))
    m = (x * w).sum(1, keepdims=True)
    x = np.maximum(m + P["spread"][at][:, None] * (x - m), 0)
    u = P["usual"][at][:, None]
    return (np.concatenate([x, c.usual[P["out"]]], 1), np.concatenate([w * (1 - u), np.repeat(u / len(QS), len(QS), 1)], 1)) if u.any() else (x, w)


def miss(x, w, y):
    """The average miss of the whole set of members, inches: how far they sit from what fell, less half of how far they sit from each other (CRPS). For one number it is the plain miss."""
    o = np.argsort(x, 1)
    v, q = np.take_along_axis(x, o, 1), np.take_along_axis(w, o, 1)
    c = np.cumsum(q, 1)
    return (w * np.abs(x - y[:, None])).sum(1) - (q * v * (2 * c - q - 1)).sum(1)


def chance(c, P, x, w):
    """The odds of a big storm: the members' share, then what the odds climb kept."""
    p = (w * (x >= (c.big * P["mark"][c.win])[:, None])).sum(1)
    a, b = P["stretch"][c.win].T
    if a.any() or (b != 1).any():
        q = np.clip(p, .005, .995)
        p = 1 / (1 + np.exp(-(a + b * np.log(q / (1 - q)))))
    k = P["pull"][c.win]
    return (1 - k) * p + k * c.odds[P["out"]]


def scores(c, P, tr):
    """(size, odds) of each case: the miss over the place's average total, and the squared miss of the odds."""
    x, w = forecast(c, P, tr)
    return miss(x, w, c.y) / c.size, (chance(c, P, x, w) - (c.y >= c.big)) ** 2


# ---------- the climb ----------
def fit(c, chain, tr, out=None):
    """The settings of a chain of changes, from the rows tr alone: each found in turn on its grid, one value a distance, for the score it aims at. out: the winter left out, of what is usual too."""
    P = {k: np.array([v] * 3, float) for k, v in NONE.items()} | {k: True for k in chain if k not in NONE} | {"out": out}
    for k in chain:
        if k in NONE:
            tried = []
            for v in GRID[k]:
                s = scores(c, P | {k: np.array([v] * 3, float)}, tr)[k in ODDS]
                tried.append([s[tr & (c.win == w)].mean() for w in range(3)])
            P[k] = np.array([GRID[k][i] for i in np.argmin(tried, 0)], float)
    return P


def held_out(c, chain):
    """Each case scored with settings from the other winters."""
    out, sets = np.zeros((2, len(c.y))), {}
    for s in sorted(set(c.season)):
        tr = c.season != s
        sets[int(s)] = fit(c, chain, tr, int(s))
        out[:, ~tr] = np.array(scores(c, sets[int(s)], tr))[:, ~tr]
    return out, sets


def judge(c, old, new, aim, dr):
    """Is the change kept? (yes or no, what it did)"""
    (a, aa), (b, bb) = dr.sums(new[aim], old[aim])
    gain, low = 1 - a / b, float(np.percentile(1 - aa / bb, LOW))
    won = [float(1 - new[aim][c.season == s].sum() / old[aim][c.season == s].sum()) for s in sorted(set(c.season))]
    other = float(1 - new[1 - aim].sum() / old[1 - aim].sum())
    return bool(gain >= GAIN and low > 0 and sum(v > 0 for v in won) >= WINTERS and other >= -SPARE), dict(gain=float(gain), low=low, won=won, other=other, wide=p15.span(1 - aa / bb))


def climb(c, say=print):
    """Both climbs, sizes first, every change on the list tried once on top of what was kept. (the chain kept, its scores)"""
    dr = p15.Draws(c.day, n=4000)
    chain, (best, _) = [], held_out(c, [])
    for aim, menu in enumerate((SIZES, ODDS)):
        for k, words in menu.items():
            new, sets = held_out(c, chain + [k])
            keep, did = judge(c, best, new, aim, dr)
            found = "; ".join(" ".join(np.array2string(np.round(v, 2), separator=" ").replace("\n", "").split()) for v in ([s[k] for s in sets.values()] if k in NONE else []))
            ends = [f(np.array(GRID[k], float), axis=0) for f in (np.min, np.max)] if k in NONE else []
            if any(np.isclose(v, e).any() and not np.allclose(v, NONE[k]) for e in ends for s in sets.values() for v in s[k]):
                found += " (one or more on the end of its grid)"
            say(f"| {'odds' if aim else 'size'} | {words} | {'**kept**' if keep else 'dropped'} | {100 * did['gain']:+.1f}% ({100 * did['wide'][0]:+.1f} to {100 * did['wide'][1]:+.1f}; 5th percentile {100 * did['low']:+.1f}) | "
                f"{', '.join(f'{100 * v:+.1f}' for v in did['won'])} | {100 * did['other']:+.1f}% | {found} |")
            chain, best = (chain + [k], new) if keep else (chain, best)
    return chain, best


# ---------- the runs ----------
def read(data, seasons):
    """The cases of these winters. Until `aside`, no gauge day of a winter set aside is read at all."""
    full = {p: v for p, v in p15.es.gauge_days(data / "backtest/obs").items() if p in p15.PLACES}
    known = {n: {p: p15.Gauge({d: x for d, x in v.items() if p15.winter(d) not in (*ASIDE, n)}) for p, v in full.items()} for n in (None, *TUNE)}
    c = Cases(data, seasons, {p: p15.Gauge(v) for p, v in full.items()} if set(seasons) & set(ASIDE) else known[None], known)
    tune = np.isin(c.season, TUNE)
    return c.scale(np.array([c.y[tune & (c.place == p)].mean() for p in (0, 1)]))


def plain(c, s, q=slice(None)):
    """One line: both scores beside always quoting the usual."""
    u = np.array([miss(c.usual[None], np.full(c.usual[None].shape, 1 / len(QS)), c.y) / c.size, (c.odds[None] - (c.y >= c.big)) ** 2])
    return (f"size {100 * s[0][q].mean():.1f} (the usual scores {100 * u[0][q].mean():.1f}), odds {100 * s[1][q].mean():.2f} (the usual {100 * u[1][q].mean():.2f})")


def start(c):
    s, _ = held_out(c, [])
    print(f"{len(c.y)} cases, {len(p15.Draws(c.day, n=1).blocks)} ten-day blocks; an average three days: Alta {c.size[c.place == 0][0]:.2f}\", Jackson {c.size[c.place == 1][0]:.2f}\"; big storms {int((c.y >= c.big).sum())} cases")
    print("all:", plain(c, s))
    for name, v, what in (("place", c.place, list(p15.PLACES.values())), ("days", c.win, [f"{a} to {b}" for a, b in WIN]), ("winter", c.season, None)):
        for k in sorted(set(v)):
            print(f"  {name} {what[k] if what else k}:", plain(c, s, v == k))


def ranks(c, rng, swing=.2):
    """Where each case lands among its members, as a normal score that knows nothing: made of valid days, so windows sharing days share luck (0.67 a day apart, 0.33 two), 0.83 across distances, 0.4 across places,
    plus a winter's own luck. The four numbers are the starting chart's own on the tuning winters (section 25)."""
    first = np.array([d.toordinal() + WIN[w][0] for d, w in zip(c.day, c.win)])
    n, base = first.max() - first.min() + 4, first - first.min()
    three = lambda e: (e[..., base] + e[..., base + 1] + e[..., base + 2]) / 3 ** .5  # noqa: E731
    row = np.arange(len(base))
    both, own, far = three(rng.normal(size=n)), three(rng.normal(size=(2, n)))[c.place, row], three(rng.normal(size=(6, n)))[c.place * 3 + c.win, row]
    luck = rng.normal(size=c.season.max() + 1)[c.season]
    return ((.83 * .4) ** .5 * both + (.83 * .6) ** .5 * own + .17 ** .5 * far + swing * luck) / (1 + swing ** 2) ** .5


def invent(c, seed, late=1., wide=1.):
    """The same forecasts, with gauges drawn from the chart's own odds, so that no change is right on average. Planted faults: late, what the gauges get from January on, times; wide, how much further out they land than the members say."""
    every = c.season > 0
    x, w = forecast(c, fit(c, [], every), every)
    o = np.argsort(x, 1)
    rank = np.array([NormalDist().cdf(z) for z in wide * ranks(c, np.random.default_rng(seed))])
    k = (np.cumsum(np.take_along_axis(w, o, 1), 1) >= rank[:, None]).argmax(1)
    c.y = np.take_along_axis(x, o, 1)[np.arange(len(k)), k] * np.where(c.late == 1, late, 1)
    return c


WORLDS = {"nothing wrong": {}, "gauges 15% higher from January": {"late": 1.15}, "gauges 30% higher from January": {"late": 1.3}, "the members' spread a quarter too narrow": {"wide": 1.25}}


def one_noise(job):
    data, world, seed = job
    return world, climb(invent(read(data, TUNE), seed, **WORLDS[world]), say=lambda *_: None)[0]


def main(argv):
    what, data = argv[0], pathlib.Path(argv[1])
    if what == "flow":
        return flow(data)
    if what == "start":
        return start(read(data, TUNE))
    if what == "noise":
        tries = int(argv[2])
        with ProcessPoolExecutor(4) as ex:
            for world, kept in ex.map(one_noise, [(data, w, seed) for w in WORLDS for seed in range(tries * (1 if WORLDS[w] else 3))]):
                print(f"{world}: kept {', '.join(kept) or 'nothing'}", flush=True)
        return None
    if what not in ("climb", "aside") or argv[3:] != ["--reviewed"]:
        sys.exit(__doc__)
    log = pathlib.Path(argv[2])
    if what == "climb":
        c, L = read(data, TUNE), []
        first, _ = held_out(c, [])
        chain, best = climb(c, L.append)
        log.write_text("\n".join(["# The climb: 15-day chart, storm sizes and big-storm odds", "", "Rules: `research/PLAN.md` section 25. Script: `research/climb15.py`. Tuning winters only, each scored with settings from the other three.", "",
                                  f"Start: {plain(c, first)}.", "", f"End: {plain(c, best)}.", "", "Kept: " + (", ".join(chain) or "nothing") + ".", "",
                                  "| Score | The change | | Better by (95% range) | By winter, 2020-21, 2021-22, 2023-24, 2024-25 | The other score | Settings found, a list a winter left out, a number a distance |", "|---|---|---|---|---|---|---|", *L]) + "\n")
        return None
    chain = [k for k in log.read_text().split("Kept: ")[1].split(".")[0].split(", ") if k != "nothing"]
    c = read(data, TUNE + ASIDE)
    tr, q = np.isin(c.season, TUNE), np.isin(c.season, ASIDE)
    old, P = np.array(scores(c, fit(c, [], tr), tr)), fit(c, chain, tr)
    new = np.array(scores(c, P, tr))
    dr = p15.Draws([d for d, k in zip(c.day, q) if k], n=4000)
    L = ["", "## The winters set aside, read once", "", f"Start: {plain(c, old, q)}.", "", f"End: {plain(c, new, q)}.", ""]
    for aim, name in enumerate(("size", "odds")):
        g, r = dr.ratio(new[aim][q], old[aim][q])
        won = [1 - new[aim][c.season == s].sum() / old[aim][c.season == s].sum() for s in ASIDE]
        words = "nothing was kept" if not set(chain) & set((SIZES, ODDS)[aim]) and not (aim and chain) else "Holds" if 1 - r[1] > 0 and min(won) > 0 else "Same way, not shown" if g < 1 else "Gone"
        L.append(f"- **{name}: {words}.** Better by {100 * (1 - g):+.1f}% ({100 * (1 - r[1]):+.1f} to {100 * (1 - r[0]):+.1f}); {', '.join(f'{s}-{(s + 1) % 100} {100 * v:+.1f}%' for s, v in zip(ASIDE, won))}.")
    L += ["", "Settings from the four tuning winters: " + json.dumps({k: np.asarray(P[k]).round(2).tolist() if k in NONE else True for k in chain}) + "."]
    with log.open("a") as h:
        h.write("\n".join(L) + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1:])
