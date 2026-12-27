#!/usr/bin/env python3
"""Can the 15-day snow chart show Colorado, and inches past the end of NBM? Rules, readings and limits: research/PLAN.md section 65. One-off.

Usage:
    colorado_chart.py pull   OUT [season ...] [family ...]   past forecasts at the chart's cells, report mornings 2 to 14 -> OUT/<season>-<family>.csv.gz (forecasts only)
    colorado_chart.py counts DATA                            windows, blocks, the two ensembles and the two eras side by side: opens no report and no gauge
    colorado_chart.py tries  DATA                            how often each reading comes up on invented reports: opens no report and no gauge
    colorado_chart.py gauges DATA OUT.md --reviewed          the readings in water, at the public snow gauges near the mountains
    colorado_chart.py score  DATA REPORTS OUT.md --reviewed  the readings in inches, at the resorts' own reports

DATA is a research-data checkout with colorado-chart/ (from pull) and backtest/obs/. REPORTS is the private Colorado report file, read where it is and never copied; only totals and shares leave.
Needs numpy; pull also xarray, zarr and icechunk (reads about 30 GB from dynamical.org, some 15 minutes in four processes; nothing big is stored).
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

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import alta_or_home as ah  # noqa: E402
import chart_level as cl  # noqa: E402
import ens_archive as ea  # noqa: E402
import ens_score as es  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

HOME, POINT, CLOCK = ah.HOME, ah.POINT, ah.CLOCK
# The cells Open-Meteo answers with for these points (asked Dec 27 2026, the chart's own request): 0.25 degrees for the European, 0.5 for the American.
CELL = {"STORM": {"ecmwf": (40.5, -106.75), "gefs": (40.5, -106.5)}, "CABTP": {"ecmwf": (39.75, -105.75), "gefs": (40.0, -106.0)}, "CO070": {"ecmwf": (39.5, -106.25), "gefs": (39.5, -106.0)},
        "SCEC2": {"ecmwf": (39.75, -106.0), "gefs": (39.5, -106.0)}, "SMASS": {"ecmwf": (39.25, -107.0), "gefs": (39.0, -107.0)}}
SEED = 20261227
MORNINGS, LAST = range(2, 15), 360                                                # report mornings after the run's date; morning 14 is the last whole one in a 15-day run
WHAT = ("water", "snow", "around")                                                # at the chart's cell: raw inches of water, and that times Utah's ratio at the resort's stake; around: the same snow from the four points around (section 63's)


# ---------- the pull ----------
def ground(hours):
    """The American model's own ground over the box, m, [step, 1, lat, lon]. Past hour 240 the archive holds its half-degree fields spread to quarter points, where the ground is up to 200 m off the quarter-degree one: with the wrong one
    the air comes out far too cold and a mountain's snow half again too deep. gefs_ground_co_half.csv is NOAA's half-degree HGT:surface spread the same way (its pressure, spread so, is the archive's within 1.3 mb)."""
    fine, half = (np.loadtxt(HERE / f"gefs_ground_co{x}.csv", delimiter=",") for x in ("", "_half"))
    return np.where((np.asarray(hours) > 240)[:, None, None, None], half, fine)


def run_days(family, rates, ends, mean_t, winds, lats, lons):
    """{(place, morning, what): members} of one run, as alta_or_home.run_days, but with the water of the one cell the chart reads."""
    hours, out = np.diff([0] + list(ends)), {}
    inches = rates * hours[:, None, None, None] * 3600 / ea.IN_MM
    for c, at in POINT.items():
        near = lambda v: sum(w * v[:, :, i, j] for i, j, w in ea.corners(*at, lats, lons))  # noqa: E731,B023
        a, *by = ah.RATIO[family, c]
        ratio = o.by_step(np.clip(a + sum(b * x for b, x in zip(by, (near(mean_t), *(w[c] for w in winds)), strict=True)), 2, 35))
        la, lo = CELL[c][family]
        cell = inches[:, :, int(np.flatnonzero(np.isclose(lats, la))[0]), int(np.flatnonzero(np.isclose(lons, lo))[0])]
        for m in MORNINGS:
            start = 24 * (m - 1) + CLOCK
            for what, v in (("water", cell), ("snow", cell * ratio), ("around", near(inches) * ratio)):
                out[c, m, what] = ea.window_total(list(ends), v, start, start + 24)
    return out


def pull(out, seasons, families):
    import icechunk
    import xarray as xr
    out.mkdir(parents=True, exist_ok=True)
    names = {"ecmwf": ("geopotential_height_500hpa", "geopotential_height_850hpa"), "gefs": ("geopotential_height_500hpa", "pressure_surface", "wind_u_100m", "wind_v_100m")}
    for f in families:
        with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS[f]}/collection.json", timeout=60) as r:
            href = json.load(r)["assets"]["icechunk-https"]["href"]
        b = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)[["precipitation_surface", *names[f]]]
        b = b.sel(**ah.BOX, lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(LAST, "h"))).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        have, lats, lons = set(b.init_time.values.astype("datetime64[h]").astype(str)), b.latitude.values, b.longitude.values

        def one(d, b=b, lats=lats, lons=lons, f=f):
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
                mean_t, winds = o.layer(top, low, 850 / 500), [{c: ah.balanced((top + low) / 2, lats, lons, p) for c, p in POINT.items()}]
            else:
                mean_t = o.layer(top, ground(ends), low / 50000)
                winds = [{c: ah.balanced(top, lats, lons, p) for c, p in POINT.items()},
                         {c: np.hypot(*(sum(w * v[:, :, i, j] for i, j, w in ea.corners(*p, lats, lons)) for v in uv)) for c, p in POINT.items()}]
            return d, run_days(f, rates[1:], ends[1:].tolist(), mean_t, winds, lats, lons)
        for season in seasons:
            todo, buf, rows, blank = [d for d in p15.issue_days(season) if f"{d}T00" in have], io.StringIO(), 0, 0
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "morning", "what"] + [f"m{i}" for i in range(p15.MEMBERS[f])])
            with ThreadPoolExecutor(3) as ex:
                for d, got in ex.map(one, todo):
                    for (place, m, what), v in got.items():
                        if what == "around" and m < 10:                           # alta-or-home/ has those
                            continue
                        rows, blank = rows + 1, blank + bool(np.isnan(v).any())
                        w.writerow([d, place, m, what] + ["" if np.isnan(x) else f"{x:.3f}" for x in v])
            (out / f"{season}-{f}.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
            print(f"{season} {o.FAMS[f]}: {len(todo)} runs of {len(p15.issue_days(season))}, {rows} rows, {blank} with a blank member", flush=True)


# ---------- the chart's numbers ----------
FOLDER = "colorado-chart"
SIX = p15.OLD + p15.NEW
NEAR, FAR = range(2, 10), range(10, 15)                                           # NBM reaches morning 10 or 11, by the hour of its run
VIEWS = {"three mornings, first due 10 to 12": (range(10, 13), 3), "one morning, 10 to 14": (FAR, 1), "mornings 10 to 14 together": (range(10, 11), 5), "the whole run, mornings 2 to 14": (range(2, 3), 13),
         "three mornings, first due 3 to 7": (range(3, 8), 3)}                    # first mornings, how many
MAIN = list(VIEWS)[0]
TOP, SHORT = .10, .15                                                             # reports over the top of the possible range (the members' 10 to 90%, app/app.js): right, and the most that holds
OFF = .10                                                                         # the days past 9 need their own factor when it is off by this much and shown to be
GAUGE = {**ah.GAUGE, "SCEC2": "505:CO:SNTL"}                                      # Grizzly Peak, by Loveland Pass, for A-Basin
Row = collections.namedtuple("Row", "place day season x")                         # x[family]: [morning 2 to 14, member], the chart's inches


def load(data, what="snow", folder=FOLDER, mornings=MORNINGS):
    """{(family, place, issue date): [morning, member]}, before any factor; a run with a blank is left out."""
    return {k: v[what] for k, v in o.load(data, SIX, (what,), folder=folder, mornings=mornings).items() if k[1] in HOME}


def reports(private):
    """{place: {report morning: inches}}: the resorts' own numbers, estimated mornings out."""
    out, code = {c: {} for c in HOME}, {n: c for c, n in HOME.items()}
    with open(private) as h:
        for r in csv.DictReader(h):
            if r["resort"] in code and r["estimated"] == "no" and r["snow_in"] != "":
                out[code[r["resort"]]][dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    return out


def gauges(data):
    """The same in water: a report's morning goes with the gauge's day before (section 63)."""
    days = es.gauge_days(data / "backtest/obs")
    return {c: {d + p15.D1: v for d, v in days[g].items()} for c, g in GAUGE.items()}


def sums(fc, have, mornings=MORNINGS):
    """{(family, place, winter): [reported, forecast]} on the mornings with a report."""
    out = collections.defaultdict(lambda: np.zeros(2))
    for (f, c, d), v in fc.items():
        mean = v.mean(1)
        got = [(have[c][d + p15.D1 * m], mean[m - MORNINGS[0]]) for m in mornings if d + p15.D1 * m in have[c]]
        if got:
            out[f, c, p15.winter(d)] += np.sum(got, 0)
    return out


def factors(fc, have, mornings=MORNINGS):
    """{(family, place, winter): reported over forecast in the winters that winter may learn from}: the other five for the American, whose model did not change; the other two of its era for the European."""
    by, out = sums(fc, have, mornings), {}
    for f, c, s in by:
        from_ = [w for w in (SIX if f == "gefs" else p15.OLD if s in p15.OLD else p15.NEW) if w != s]
        y, x = sum(by[f, c, w] for w in from_)
        out[f, c, s] = y / x
    return out


def rows(fc, k):
    return [Row(c, d, p15.winter(d), {f: fc[f, c, d] * k[f, c, p15.winter(d)] for f in o.FAMS}) for _, c, d in sorted(x for x in fc if x[0] == "ecmwf") if all((f, c, d) in fc for f in o.FAMS)]


class Usual(p15.Gauge):
    """What is usual for a date: the same dates, 30 days either side, in the other of the six winters. A report file has gaps, so a winter counts from 90 mornings on."""

    def __init__(self, days):
        self.days, self.winters = days, [w for w in SIX if sum(p15.winter(d) == w for d in days) >= 90]
        self.at = np.full((len(self.winters), 260), np.nan)
        for d, v in days.items():
            k = (d - dt.date(p15.winter(d), 10, 1)).days
            if p15.winter(d) in self.winters and 0 <= k < 260:
                self.at[self.winters.index(p15.winter(d)), k] = v


# ---------- the readings ----------
Windows = collections.namedtuple("Windows", "day first y sets avg usual")         # one entry a window: issue day, first morning, what was reported, [each ensemble's members, inches over the window], the chart's average, the usual


def windows(rs, have, place, view):
    """Every window of a view whose mornings all have a report."""
    firsts, n = VIEWS[view]
    here, u = [r for r in rs if r.place == place], Usual(have[place])
    x = [np.array([r.x[f] for r in here]) for f in o.FAMS]                        # [run, morning, member]
    at = [(i, m, y) for i, r in enumerate(here) for m in firsts for y in [u.total(r.day, m, m + n - 1)] if not np.isnan(y)]
    usual = {}
    for k, m, _ in at:
        for q in range(m, m + n):
            if here[k].day + p15.D1 * q not in usual:
                usual[here[k].day + p15.D1 * q] = u.usual(here[k].day, q, q)
    i, m, y = (np.array(v) for v in zip(*at))
    sets = [np.concatenate([[v[k, j - MORNINGS[0]:j - MORNINGS[0] + n].sum(0)] for k, j in zip(i, m)]) for v in x]
    return Windows([here[k].day for k in i], m, y, sets, np.mean([v.mean(1) for v in sets], 0), np.array([sum(usual[here[k].day + p15.D1 * int(j + q)] for q in range(n)) for k, j in zip(i, m)]))


def redraw(days, n_mornings, n):
    """Whole ten-day blocks of issue days, twenty for windows longer than a week."""
    return p15.Draws(days, length=20 if n_mornings > 7 else 10, n=n, seed=SEED)


def possible(ws):
    """[low, high] ends of the possible range of every window, as chart_level.quantiles (app/app.js share()): each ensemble weighs the same and an end is a member's."""
    v = np.concatenate(ws.sets, 1)
    k = np.argsort(v, 1, kind="stable")
    v, c = np.take_along_axis(v, k, 1), np.cumsum(np.concatenate([np.full(p15.MEMBERS[f], 1 / p15.MEMBERS[f] / len(o.FAMS)) for f in o.FAMS])[k], 1)
    return np.array([v[np.arange(len(v)), (c >= q - 1e-9).argmax(1)] for q in (TOP, 1 - TOP)])


def read(ws, n_mornings, n, whole=True):
    """One view at one mountain: the average's squared miss against the usual's, and the reports over and under the possible range (whole inches, as the page shows it; water isn't rounded)."""
    dr, y, avg, usual = redraw(ws.day, n_mornings, n), ws.y, ws.avg, ws.usual
    lo, hi = np.floor(possible(ws) + .5) if whole else possible(ws)
    one = np.ones(len(y))
    (a, aa), (b, bb) = dr.sums((avg - y) ** 2, (usual - y) ** 2)
    r, low = p15.span(aa / bb), p15.span(aa / bb, (10, 90))
    level = dr.ratio(avg, y)
    return dict(n=len(y), blocks=len(dr.blocks), gain=1 - a / b, gain_r=(1 - r[1], 1 - r[0]), gain_low=1 - low[1], over=dr.ratio(y > hi, one), under=dr.ratio(y < lo, one), level=level, avg=avg.mean(), y=y.mean(),
                miss=np.abs(avg - y).mean(), usual_miss=np.abs(usual - y).mean(), width=(hi - lo).mean(), r=float(np.corrcoef(avg, y)[0, 1]))


def one_factor(rs, have, place, n):
    """Reported over the chart on mornings 10 to 14, over the same on mornings 2 to 9: 1 when one factor does for all the days. Only report mornings both can reach count, Nov 24 to Apr 11, so that no part of the season is in one and not the other."""
    got = []
    for r in rs:
        if r.place == place:
            mean = np.mean([x.mean(1) for x in r.x.values()], 0)
            part = np.zeros(4)
            for m in MORNINGS:
                at = r.day + p15.D1 * m
                y = have[place].get(at)
                if y is not None and dt.date(r.season, 11, 24) <= at <= dt.date(r.season + 1, 4, 11):
                    part[(0 if m in FAR else 2):][:2] += y, mean[m - MORNINGS[0]]
            got.append((r.day, *part))
    days, *cols = zip(*got)
    (a, aa), (b, bb), (c, cc), (d, dd) = redraw(days, 13, n).sums(*cols)
    return a / b / (c / d), p15.span(aa / bb / (cc / dd))


def together(by, n_mornings, n):
    """All five mountains' windows as one: how much smaller the chart's squared miss is than the usual's, each mountain weighing alike, and its 95% range. The blocks are shared, so a storm that hit all five is redrawn as one."""
    days, a, b = [], [], []
    for ws in by.values():
        size = ((ws.usual - ws.y) ** 2).sum()
        days, a, b = days + ws.day, np.append(a, (ws.avg - ws.y) ** 2 / size), np.append(b, (ws.usual - ws.y) ** 2 / size)
    v, r = redraw(days, n_mornings, n).ratio(a, b)
    return 1 - v, (1 - r[1], 1 - r[0])


def says_worth(r, low=1.):
    """r: the gain's 95% range for the five together; low: the low end of this mountain's own 80% range."""
    return "Worse than the usual" if r[1] < 0 else "Better than the usual" if r[0] > 0 and low > 0 else "Not shown better than the usual"


def says_top(share, r):
    return "Runs short" if share > SHORT and r[0] > TOP else "Holds" if share <= SHORT else "Not settled"


def says(v):
    """The one word on a mountain, from its three readings on mornings 10 to 14."""
    if v["worth"] != "Better than the usual" or v["factor"] == "Needs its own":
        return "Leave it out"
    return "Show it" if v["top"] != "Runs short" else "Show it, and say the range is narrow"


SINGLE = "one morning, 10 to 14"


def readings(rs, have, n=p15.DRAWS, views=tuple(VIEWS), whole=True):
    """({mountain: its readings}, {view: (gain, range) of the five together}, the form)"""
    ws = {v: {c: windows(rs, have, c, v) for c in HOME} for v in views}
    five, out = {v: together(ws[v], VIEWS[v][1], n) for v in views}, {}
    for c in HOME:
        got = {v: read(ws[v][c], VIEWS[v][1], n, whole) for v in views}
        f, m = one_factor(rs, have, c, n), got[MAIN]
        out[c] = dict(views=got, one=f, factor=p15.say_factor(*f), worth=says_worth(five[MAIN][1], m["gain_low"]), top=says_top(*m["over"]))
        out[c]["word"] = says(out[c])
    return out, five, "a number a morning" if five[SINGLE][1][0] > 0 else "one total for the days past NBM"


# ---------- forecasts only ----------
def counts(data):
    fc, wet = load(data), load(data, "water")
    print("forecasts only: no report and no gauge is opened")
    for c, name in HOME.items():
        mean = lambda f, seasons, ms=MORNINGS, v=fc: np.mean([x[[m - MORNINGS[0] for m in ms]].mean(1).sum() for (g, p, d), x in v.items() if (g, p) == (f, c) and p15.winter(d) in seasons])  # noqa: E731,B023
        era = [mean("ecmwf", s) / mean("gefs", s) for s in (p15.OLD, p15.NEW)]
        far = {f: mean(f, SIX, FAR) / 5 / (mean(f, SIX, NEAR) / 8) for f in o.FAMS}
        ratio = {f: [round(mean(f, SIX, ms) / mean(f, SIX, ms, wet), 1) for ms in (NEAR, FAR)] for f in o.FAMS}
        print(f"{name}: {sum(k[1] == c for k in fc)} forecasts; European over American, inches before a factor, {era[0]:.2f} in the first three winters and {era[1]:.2f} in the last three; a morning at 10 to 14 over one at 2 to 9: "
              + ", ".join(f"{o.FAMS[f]} {v:.2f}" for f, v in far.items()) + "; inches an inch of water, near and far: " + ", ".join(f"{o.FAMS[f]} {v[0]} and {v[1]}" for f, v in ratio.items()))
    ds = sorted({k[2] for k in fc})
    print(f"{len(ds)} runs in {len(p15.Draws(ds, n=1).blocks)} ten-day blocks, {len(p15.Draws(ds, length=20, n=1).blocks)} of twenty")


def invented(fc, g, blind=()):
    """{place: {report morning: inches}}: what falls in each five mornings is one member of the run ten days before them, the same member at every mountain, at 1.5 times the two ensembles' level (each ensemble and era first brought to it); so the forecasts are as good as they say at that range.
    blind: at these mountains each winter then gets another winter's snow, so their forecasts know nothing but the time of year."""
    out, days = {c: {} for c in HOME}, sorted({k[2] for k in fc})
    have, mean = set(days), collections.defaultdict(list)
    for (f, c, d), v in fc.items():
        mean[f, c, p15.winter(d) in p15.OLD].append(v[len(NEAR):].mean())
    mean = {k: np.mean(v) for k, v in mean.items()}
    for s in SIX:
        for i in range(0, 170, 5):
            d = dt.date(s, 11, 14) + p15.D1 * i
            f = list(o.FAMS)[g.integers(2)]
            m = int(g.integers(p15.MEMBERS[f]))
            if d in have:
                for c in HOME:
                    if (f, c, d) in fc:
                        up = 1.5 * np.mean([v for (_, p, _), v in mean.items() if p == c]) / mean[f, c, s in p15.OLD]
                        for j in FAR:
                            out[c][d + p15.D1 * j] = float(round(up * fc[f, c, d][j - MORNINGS[0], m]))
    move = dict(zip(SIX, np.roll(SIX, int(g.integers(1, len(SIX)))).tolist()))
    for c in blind:
        out[c] = {dt.date(d.year - s + move[s], d.month, d.day): y for d, y in out[c].items() for s in [p15.winter(d)] if (d.month, d.day) != (2, 29)}
    return out


KINDS = {"as good as they say, ten to fourteen days out": lambda k: (), "that know only the time of year": lambda k: tuple(HOME), "that know only the time of year at this one mountain": lambda k: (list(HOME)[k % 5],)}


def tried(job):
    data, kind, seeds, draws = job
    fc, got = load(data), collections.defaultdict(collections.Counter)
    for k in seeds:
        blind = KINDS[kind](k)
        have = invented(fc, np.random.default_rng(k), blind)
        by, five, form = readings(rows(fc, factors(fc, have)), have, draws, (MAIN, SINGLE))
        for c, v in by.items():
            if len(blind) != 1 or c in blind:
                got["that mountain" if len(blind) == 1 else c].update([v["word"], v["top"], "factor: " + v["factor"]])
        got["the five together"].update([says_worth(five[MAIN][1]), form])
    return kind, dict(got)


def tries(data, k=60, draws=400):
    jobs = [(data, kind, range(i, k, 4), draws) for kind in KINDS for i in range(4)]
    total = collections.defaultdict(collections.Counter)
    with ProcessPoolExecutor(4) as ex:
        for kind, got in ex.map(tried, jobs):
            for c, v in got.items():
                total[kind, c] += v
    for (kind, c), v in total.items():
        print(f"forecasts {kind}, {HOME.get(c, c)}, {v['Show it'] + v['Leave it out'] + v['Show it, and say the range is narrow'] or sum(v.values()) // 2} tries: " + ", ".join(f"{w} {n}" for w, n in sorted(v.items())), flush=True)


# ---------- the results page ----------
pct = lambda v: f"{100 * v:.0f}%"  # noqa: E731
rng = lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731


def page(fc, have, unit, words=True):
    """words: the readings' words. The gauges get none (section 65): the same numbers, to look at."""
    k = factors(fc, have)
    rs = rows(fc, k)
    got, five, form = readings(rs, have, whole=unit == "inches of snow")
    say = lambda w, by=": ": by + w if words else ""  # noqa: E731
    q = '"' if unit == "inches of snow" else '" of water'
    L = [f"# Colorado on the 15-day chart, in {unit}", "", "Rules: `research/PLAN.md` section 65. Script: `research/colorado_chart.py`. Totals and shares only; no report is listed. Brackets: 95%. Each winter is read with factors made without it." + ("" if words else " **The gauges give no word: numbers to look at only.**"), "",
         f"**1 to 3. Mornings 10 to 14** (three-morning totals first due 10 to 12, but for the factor)", "",
         f"The five together: squared miss {pct(five[MAIN][0])} smaller than the usual's ({rng(five[MAIN][1])}){say(says_worth(five[MAIN][1]))}. Single mornings, 10 to 14: {pct(five[SINGLE][0])} ({rng(five[SINGLE][1])}){say(f'**{form}**', ', so ')}.", "",
         "| Mountain | Word | Squared miss smaller than the usual's (95%; low end of the 80% range) | One factor for all days: 10 to 14 over 2 to 9 | Reports over the top of the possible range (10% is right) | Under it | Windows / blocks |", "|---|---|---|---|---|---|---|"]
    for c, v in got.items():
        m = v["views"][MAIN]
        L.append(f"| {HOME[c]} | {'**' + v['word'] + '**' if words else 'none'} | {pct(m['gain'])} ({rng(m['gain_r'])}; {pct(m['gain_low'])}){say(v['worth'])} | {v['one'][0]:.2f} ({v['one'][1][0]:.2f} to {v['one'][1][1]:.2f}){say(v['factor'])} | "
                 f"{pct(m['over'][0])} ({rng(m['over'][1])}){say(v['top'])} | {pct(m['under'][0])} | {m['n']} / {m['blocks']} |")
    L += ["", "**Beside, no reading**", "", "| Mountain, window | Average over what came | Squared miss smaller than the usual's | Average miss, the chart's / the usual's | r | Over the top / under | Range's width | Forecast / came, on average | Windows / blocks |", "|---|---|---|---|---|---|---|---|---|"]
    for c, v in got.items():
        for name, m in v["views"].items():
            L.append(f"| {HOME[c]}, {name} | {m['level'][0]:.2f} ({m['level'][1][0]:.2f} to {m['level'][1][1]:.2f}) | {pct(m['gain'])} ({rng(m['gain_r'])}) | {m['miss']:.2f}{q} / {m['usual_miss']:.2f}{q} | {m['r']:.2f} | {pct(m['over'][0])} / {pct(m['under'][0])} "
                     f"| {m['width']:.1f}{q} | {m['avg']:.1f} / {m['y']:.1f} | {m['n']} / {m['blocks']} |")
    by, far = sums(fc, have), {}
    for m in MORNINGS:
        for key, v in sums(fc, have, (m,)).items():
            far[key[0], key[1], m] = far.get((key[0], key[1], m), 0) + v
    L += [f"| The five together, {v} | | {pct(g[0])} ({rng(g[1])}) | | | | | | |" for v, g in five.items()]
    L += ["", "**The factors:** reported over the chart before a factor.", "", "| Mountain, ensemble | All six | " + " | ".join(f"{s}-{(s + 1) % 100}" for s in SIX) + " | Last three | " + " | ".join(f"Morning {m}" for m in MORNINGS) + " |", "|---|" + "---|" * (len(SIX) + 2 + len(MORNINGS))]
    for c in HOME:
        for f in o.FAMS:
            r = lambda v: f"{v[0] / v[1]:.2f}"  # noqa: E731
            L.append(f"| {HOME[c]}, {o.FAMS[f]} | {r(sum(by[f, c, s] for s in SIX))} | " + " | ".join(r(by[f, c, s]) for s in SIX) + f" | {r(sum(by[f, c, s] for s in p15.NEW))} | " + " | ".join(r(far[f, c, m]) for m in MORNINGS) + " |")
    L += ["", "**Winter by winter:** the chart's average over what came, mornings 10 to 14, and how much smaller its squared miss was than the usual's (three mornings, first due 10 to 12).", "", "| Mountain | " + " | ".join(f"{s}-{(s + 1) % 100}" for s in SIX) + " |", "|---|" + "---|" * len(SIX)]
    for c in HOME:
        ws, cells = windows(rs, have, c, MAIN), []
        for s in SIX:
            k = np.array([p15.winter(d) == s for d in ws.day])
            a, y, u = ws.avg[k], ws.y[k], ws.usual[k]
            cells.append(f"{a.sum() / y.sum():.2f}, {pct(1 - ((a - y) ** 2).sum() / ((u - y) ** 2).sum())}")
        L.append(f"| {HOME[c]} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def around(data, have):
    """Beside: would the four points around a mountain do better than the chart's one cell? Three mornings, first due 10 to 12."""
    cell, near = load(data), load(data, "around", mornings=FAR)
    L = ["", "**One cell or the four points around it** (mornings 10 to 14, each with its own factors, made the same way): squared miss smaller than the usual's, three mornings first due 10 to 12.", "", "| Mountain | The chart's cell | The four points |", "|---|---|---|"]
    got = []
    for fc in (cell, {k: np.concatenate([np.zeros((len(NEAR), v.shape[1])), v]) for k, v in near.items()}):
        rs = rows(fc, factors(fc, have, FAR))
        got.append({c: read(windows(rs, have, c, MAIN), 3, 1000) for c in HOME})
    return "\n".join(L + [f"| {HOME[c]} | " + " | ".join(f"{pct(g[c]['gain'])} ({rng(g[c]['gain_r'])})" for g in got) + " |" for c in HOME]) + "\n"


def main(argv):
    if len(argv) >= 2 and argv[0] == "pull":
        pull(pathlib.Path(argv[1]), [int(x) for x in argv[2:] if x.isdigit()] or SIX, [x for x in argv[2:] if x in o.FAMS] or list(o.FAMS))
    elif len(argv) == 2 and argv[0] in ("counts", "tries"):
        globals()[argv[0]](pathlib.Path(argv[1]))
    elif len(argv) == 4 and argv[0] == "gauges" and argv[3] == "--reviewed":
        data = pathlib.Path(argv[1])
        pathlib.Path(argv[2]).write_text(page(load(data, "water"), gauges(data), "inches of water", words=False))
    elif len(argv) == 5 and argv[0] == "score" and argv[4] == "--reviewed":
        data, have = pathlib.Path(argv[1]), reports(argv[2])
        pathlib.Path(argv[3]).write_text(page(load(data), have, "inches of snow") + around(data, have))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
