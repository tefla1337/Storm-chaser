#!/usr/bin/env python3
"""How far can the app's 15-day snow chart be trusted past day 8? Rules, readings and limits: research/PLAN.md section 21. One-off.

Usage:
    plume15.py pull   OUT              past forecasts, day by day -> OUT/<season>-<family>.csv.gz and OUT/coverage.md (counts, never an amount)
    plume15.py counts DATA             rows, gaps and how often the forecasts alone meet each rule; reads no gauge beside a forecast
    plume15.py score  DATA OUT.md --reviewed
    plume15.py after  DATA             looked at after the result: measured snow at Alta, and the named days cut by size

DATA is a research-data checkout: ensembles/daily/ (from pull) and backtest/obs/. Needs numpy; pull also xarray, zarr and icechunk.

A forecast row: run date (00z), place, gauge day, read, then each member's water in inches. Day k is the gauge's own day k after the run's date.
read = "chart" is the one grid cell the chart takes (pipeline/app_radar.py asks Open-Meteo for the nearest cell), "gauge" the four points around the gauge.
"""
import collections
import csv
import datetime as dt
import gzip
import io
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import app_radar as ar  # noqa: E402
import ens_archive as ea  # noqa: E402
import ens_score as es  # noqa: E402

IDS = {**ea.IDS, "aifs": "ecmwf-aifs-ens-forecast"}
MEMBERS = {**ea.MEMBERS, "aifs": 51}
CHART = {"ecmwf": "European", "gefs": "American", "aifs": "European AI"}          # the chart's names, for its factors
PLACES = {"CLN": "Alta", "689:WY:SNTL": "Jackson"}
CODE = {"CLN": "CLN", "689:WY:SNTL": "JHRV"}                                      # the chart's names of the two places
# The cells Open-Meteo answered with for the chart's two points (asked Dec 24 2026): 0.25 degrees for both European ensembles, 0.5 for the American.
CELL = {"CLN": {"ecmwf": (40.5, -111.75), "aifs": (40.5, -111.75), "gefs": (40.5, -111.5)},
        "689:WY:SNTL": dict.fromkeys(IDS, (43.5, -111.0))}
OLD, NEW, NOW = (2020, 2021, 2022), (2023, 2024, 2025), 2026                      # NOW: this fall, forecasts against forecasts only
DAYS = 13                                                                         # the last whole gauge day inside 360 hours
D1 = dt.timedelta(days=1)
PAIR = ("ecmwf", "gefs")                                                          # the two with six winters; each counts half, as the chart weighs its models alike
FIT = (6, 8)                                                                      # the days the chart's factors come from
WINDOWS = {"6 to 8": (6, 8), "9 to 11": (9, 11), "11 to 13": (11, 13)}
MAIN = "9 to 11"
BIG = {"CLN": 18 / 13.5, "689:WY:SNTL": 12 / 13.5}                                # a big three-day storm, inches of water: 18" of snow at Alta, 12" at Jackson
SHOWN = .25                                                                       # a storm "on the chart": this share of the members or more
NAMED = 1.5                                                                       # a day stands out: this many times the average of its five
DAY = 1.5                                                                         # and must bring this many times an average day to be worth naming
WET = .10                                                                         # five gauge days have a wettest one if it got this much, inches of water
NEAR = 30                                                                         # days either side that make a date's usual
OFF = .10                                                                         # a factor further off than this needs changing
DRAWS, SEED = 10_000, 20261225
MIN_BLOCKS = 20
SCORED = {"CLN": {"European": 2.76, "American": 2.35}, "JHRV": {"European": 1.36, "American": 1.18}}      # the chart's factors on the day of the test; the European's changed after it


# ---------- the pull ----------
def issue_days(season):
    """Runs whose days 1 to 13 all lie in Nov 15 to Apr 15; this fall, Nov 1 to Dec 23."""
    a, b = (dt.date(season, 11, 1), dt.date(season, 12, 23)) if season == NOW else (dt.date(season, 11, 14), dt.date(season + 1, 4, 2))
    return [a + D1 * i for i in range((b - a).days + 1)]


def day_totals(rates, ends, lats, lons, pts, family):
    """{(place, day, read): members' inches} of one run. rates: (step, member, lat, lon) in mm/s for the steps ending at `ends`."""
    hours, out = np.diff([0] + list(ends)), {}
    for code, (lat, lon, z) in pts.items():
        la, lo = CELL[code][family]
        i, j = (int(np.flatnonzero(np.isclose(v, x))[0]) for v, x in ((lats, la), (lons, lo)))
        for read, series in (("chart", rates[:, :, i, j]), ("gauge", sum(w * rates[:, :, a, b] for a, b, w in ea.corners(lat, lon, lats, lons)))):
            e, a = ea.to_steps(ends, series * hours[:, None] * 3600 / ea.IN_MM)
            for k in range(1, DAYS + 1):
                out[code, k, read] = ea.window_total(e, a, *ea.span((k, k), z))
    return out


def pull(out):
    out.mkdir(parents=True, exist_ok=True)
    pts = {k: v for k, v in ea.places().items() if k in PLACES}
    lines = ["# Ensembles day by day: coverage", "", "Counts only; no amount is shown. Rules: `research/PLAN.md` section 21. Script: `research/plume15.py`.", "",
             "| Winter | Ensemble | Runs due | Read | Rows (run x place x day x read) | Rows with a blank member |", "|---|---|---|---|---|---|"]
    for family in IDS:
        b = ea.open_id(IDS[family]).sel(latitude=slice(43.75, 40.25), longitude=slice(-111.75, -110.75), lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(360, "h"))).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        have, lats, lons = set(b.init_time.values.astype("datetime64[h]").astype(str)), b.latitude.values, b.longitude.values
        for season in (2025, NOW) if family == "aifs" else OLD + NEW + (NOW,):
            due = issue_days(season)
            todo = [d for d in due if f"{d}T00" in have]

            def one(d):
                for tries in range(3):
                    try:
                        return d, day_totals(*ea.read_run(b, d), lats, lons, pts, family)
                    except (OSError, RuntimeError):
                        if tries == 2:
                            raise
                        time.sleep(5)
            buf, rows, blank = io.StringIO(), 0, 0
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "day", "read"] + [f"m{i}" for i in range(MEMBERS[family])])
            with ThreadPoolExecutor(8) as ex:
                for d, tot in ex.map(one, todo):
                    for (code, k, read), v in tot.items():
                        if len(v) != MEMBERS[family]:
                            sys.exit(f"{family} {d}: {len(v)} members")
                        rows, blank = rows + 1, blank + bool(np.isnan(v).any())
                        w.writerow([d, code, k, read] + ["" if np.isnan(x) else f"{x:.4f}" for x in v])
            (out / f"{season}-{family}.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
            lines.append(f"| {season}-{(season + 1) % 100:02d}{' (to Dec 23)' if season == NOW else ''} | {CHART[family]} | {len(due)} | {len(todo)} | {rows} | {blank} |")
            print(lines[-1], flush=True)
    lines += ["", "**Kept:** Alta and Jackson only, water by gauge day 1 to 13, every member, at the chart's cell and at the gauge. **To rebuild** or add a place: `research/plume15.py pull OUT` on `main` "
              "(needs numpy, xarray, zarr, icechunk; no key; reads about 7 GB from dynamical.org in about 3 minutes, nothing big is stored). Places, cells and days are the constants at its top."]
    (out / "coverage.md").write_text("\n".join(lines) + "\n")


# ---------- reading ----------
def load(data, seasons, families=PAIR, reads=("chart",)):
    """{(family, read, place, issue date): [day 1 to 13, member]} in inches of raw model water; a run with any blank is left out."""
    part = collections.defaultdict(dict)
    for f in families:
        for s in seasons:
            with gzip.open(data / f"ensembles/daily/{s}-{f}.csv.gz", "rt") as h:
                rd = csv.reader(h)
                next(rd)
                for issue, place, k, read, *v in rd:
                    if read in reads and "" not in v:
                        part[f, read, place, dt.date.fromisoformat(issue)][int(k)] = np.array(v, float)
    return {key: np.array([v[k] for k in range(1, DAYS + 1)]) for key, v in part.items() if len(v) == DAYS}


def winter(d):
    return d.year - (d.month < 7)


class Gauge:
    """A gauge's days by winter, and what is usual for a date: the same dates, NEAR days either side, in the other winters."""

    def __init__(self, days):
        self.days = days
        by = collections.Counter(winter(d) for d in days if (d.month, d.day) >= (11, 15) or (d.month, d.day) <= (4, 15))
        self.winters = sorted(w for w, n in by.items() if n >= 140)                 # Alta's file lists only snowy days before 2019-20
        self.at = np.full((len(self.winters), 260), np.nan)                       # from Oct 1
        for d, v in days.items():
            k = (d - dt.date(winter(d), 10, 1)).days
            if winter(d) in self.winters and 0 <= k < 260:
                self.at[self.winters.index(winter(d)), k] = v

    def total(self, d, a, b):
        v = [self.days.get(d + D1 * k) for k in range(a, b + 1)]
        return np.nan if None in v else sum(v)

    def around(self, d, a, b, length=None):
        """Totals over `length` days starting within NEAR days of d+a (or single days within NEAR of each day a to b), other winters only."""
        other = self.at[[i for i, w in enumerate(self.winters) if w != winter(d)]]
        k = (d - dt.date(winter(d), 10, 1)).days
        if length is None:
            return [other[:, k + j - NEAR:k + j + NEAR + 1] for j in range(a, b + 1)]
        run = sum(other[:, k + a - NEAR + j:k + a + NEAR + 1 + j] for j in range(length))
        return run[~np.isnan(run)]

    def usual(self, d, a, b):
        return float(sum(np.nanmean(v) for v in self.around(d, a, b)))

    def usual_share(self, d, a, b, big):
        return float((self.around(d, a, b, b - a + 1) >= big).mean())


def factor(fc, gauge, place, family, seasons, read="chart"):
    """The chart's recipe: gauge total over forecast total, days 6 to 8, the era's winters."""
    y = f = 0
    for (fam, r, p, d), v in fc.items():
        if (fam, r, p) == (family, read, place) and winter(d) in seasons:
            t = gauge[place].total(d, *FIT)
            if not np.isnan(t):
                y, f = y + t, f + v[FIT[0] - 1:FIT[1]].sum(0).mean()
    return y / f


Row = collections.namedtuple("Row", "place day season era x")                     # x[family]: [day 1 to 13, member], after the factor


def rows(fc, gauge, chart_factors=False):
    out = []
    for place in PLACES:
        for era in (OLD, NEW):
            by = {f: SCORED[CODE[place]][CHART[f]] if chart_factors else factor(fc, gauge, place, f, era) for f in PAIR}
            for d in sorted({k[3] for k in fc if k[2] == place and winter(k[3]) in era}):
                if all((f, "chart", place, d) in fc for f in PAIR):
                    out.append(Row(place, d, winter(d), era, {f: fc[f, "chart", place, d] * by[f] for f in PAIR}))
    return out


def mean(r, a, b, families=PAIR):
    """The chart's average over days a to b: each ensemble's mean, weighed alike."""
    return float(np.mean([r.x[f][a - 1:b].sum(0).mean() for f in families]))


def share_over(r, a, b, big):
    return float(np.mean([(r.x[f][a - 1:b].sum(0) >= big).mean() for f in PAIR]))


def quantiles(r, a, b, qs):
    """As the chart's share() in app/app.js: every ensemble weighs the same, and the value is a member's."""
    v = np.concatenate([r.x[f][a - 1:b].sum(0) for f in PAIR])
    w = np.concatenate([np.full(r.x[f].shape[1], 1 / r.x[f].shape[1] / len(PAIR)) for f in PAIR])
    o = np.argsort(v, kind="stable")
    c = np.cumsum(w[o])
    return [float(v[o][np.searchsorted(c, q - 1e-9)]) for q in qs]


# ---------- redraws ----------
class Draws:
    """Whole blocks of issue days redrawn within each winter, both places together. Every statistic is a function of sums over rows."""

    def __init__(self, issue, length=10, n=DRAWS, seed=SEED):
        ids = [(winter(d), (d - dt.date(winter(d), 11, 14)).days // length) for d in issue]
        self.blocks = sorted(set(ids))
        self.of = np.array([self.blocks.index(i) for i in ids])
        rng = np.random.default_rng(seed)
        self.w = np.zeros((n, len(self.blocks)))
        for s in sorted({b[0] for b in self.blocks}):
            k = [i for i, b in enumerate(self.blocks) if b[0] == s]
            pick = rng.integers(0, len(k), (n, len(k)))
            for j, i in enumerate(k):
                self.w[:, i] = (pick == j).sum(1)

    def sums(self, *cols):
        """(as it is, redrawn) sums of each column: [(value, (draws,) values)]."""
        out = []
        for c in cols:
            c = np.asarray(c, float)
            by = np.bincount(self.of, c, len(self.blocks))
            out.append((c.sum(), self.w @ by))
        return out

    def ratio(self, top, under):
        (t, tt), (u, uu) = self.sums(top, under)
        with np.errstate(invalid="ignore", divide="ignore"):
            return float(t / u) if u else np.nan, span(tt / uu)


def span(v, q=(2.5, 97.5)):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return tuple(float(x) for x in np.percentile(v, q)) if len(v) else (np.nan, np.nan)


# ---------- the readings ----------
def held(x, y, group, scale, draws):
    """How much of a departure from usual came true: the slope of y on x, each group's own average taken out of both. (slope, 95% range)"""
    x, y, scale = (np.asarray(v, float) for v in (x, y, scale))
    top = under = 0
    for g in sorted(set(group)):
        k = np.array([i == g for i in group], float)
        (n, nn), (sx, sxx), (sy, syy), (p, pp), (q, qq) = draws.sums(k, k * x / scale, k * y / scale, k * x * y / scale ** 2, k * x * x / scale ** 2)
        full = np.maximum(nn, 1)
        top, under = top + np.append(pp - sxx * syy / full, p - sx * sy / n), under + np.append(qq - sxx ** 2 / full, q - sx ** 2 / n)
    b = top / under
    return float(b[-1]), span(b[:-1])


def say_held(b, r, null=0.0):
    """null: the same slope against other winters' gauges. A range must clear it, too, to be a signal."""
    if r[0] <= max(0, null):
        return "No useful signal" if r[1] < .5 else "No signal shown"
    return "Signal, overstated" if r[1] < 1 else "Signal, not shown overstated"


def say_odds(blocks, lift, came):
    """lift: 95% range of came over usual. came: 95% range of came over said."""
    if blocks < MIN_BLOCKS:
        return "Counts only"
    real = "Means something" if lift[0] > 1 else "Not shown to beat the calendar"
    return f"{real}; came {'less often than said' if came[1] < 1 else 'more often than said' if came[0] > 1 else 'about as often as said, as far as this can tell'}"


def say_factor(v, r):
    if 1 - OFF <= r[0] and r[1] <= 1 + OFF:
        return "Holds"
    return "Needs its own" if (r[0] > 1 or r[1] < 1) and abs(v - 1) >= OFF else "Not settled"


def say_range(share, r, aim):
    if share <= aim - .05 and r[1] < aim:
        return "Too narrow"
    if share >= aim + .05 and r[0] > aim:
        return "Too wide"
    return "About right" if aim - .10 <= r[0] and r[1] <= aim + .10 else "Not settled"


def say_day(v, r):
    if r[0] <= 1:
        return "No day shown"
    return "The day means something" if v >= DAY else "A weak hint"


def say_ai(v, r, fall):
    """The AI ensemble's reading; this fall disagrees when it is less than half as far from 1, or on the other side."""
    says = say_factor(v, r)
    return says + (", but this fall disagrees" if says == "Needs its own" and (fall - 1) / (v - 1) < .5 else "")


def table_held(rs, gauge, win, other=0, families=PAIR):
    """Columns for held(). other: set each forecast against the gauge that many winters on, within the six: what no knowledge at all would give."""
    a, b = WINDOWS[win]
    x, y, group, scale, day, f, fell, c = ([] for _ in range(8))
    six = OLD + NEW
    for r in rs:
        d = r.day
        if other:
            try:
                d = d.replace(year=d.year - r.season + six[(six.index(r.season) + other) % 6])
            except ValueError:                                                    # Feb 29 has no such day in most winters
                continue
        got = gauge[r.place].total(d, a, b)
        if np.isnan(got):
            continue
        u = gauge[r.place].usual(d, a, b)
        f.append(mean(r, a, b, families)), fell.append(got), c.append(u), day.append(r.day), group.append((r.place, r.era[0]))
    f, fell, c = map(np.array, (f, fell, c))
    place = [g[0] for g in group]
    size = {p: c[[q == p for q in place]].mean() for p in set(place)}
    return {"x": f - c, "y": fell - c, "group": group, "scale": np.array([size[p] for p in place]), "day": day, "f": f, "fell": fell, "usual": c, "place": np.array(place)}


def pick(t, keep):
    return {k: [v for v, i in zip(col, keep) if i] if isinstance(col, list) else col[keep] for k, col in t.items()}


def slope(t):
    return held(t["x"], t["y"], t["group"], t["scale"], Draws(t["day"]))


def table_odds(rs, gauge, win):
    a, b = WINDOWS[win]
    out = [(r.place, r.day, share_over(r, a, b, BIG[r.place]), gauge[r.place].total(r.day, a, b), gauge[r.place].usual_share(r.day, a, b, BIG[r.place])) for r in rs]
    return [o for o in out if not np.isnan(o[3])]


def named_day(r, a, b):
    """The day of a to b with the highest average, if it stands out; else None."""
    v = np.array([mean(r, k, k) for k in range(a, b + 1)])
    k = int(v.argmax())
    return k if v[k] >= NAMED * v.mean() and v[k] > 0 else None


def table_day(rs, gauge, a, b):
    """[(issue day, named day's place in the five, the gauge's five days)]"""
    out = []
    for r in rs:
        k = named_day(r, a, b)
        v = [gauge[r.place].total(r.day, j, j) for j in range(a, b + 1)]
        if k is not None and not np.isnan(v).any():
            out.append((r.day, k, np.array(v)))
    return out


# ---------- the pages ----------
def pc(v):
    return "–" if not np.isfinite(v) else f"{100 * v:.0f}%"


def rg(r, form="{:.2f}"):
    return "–" if not np.isfinite(r[0]) else f"{form.format(r[0])} to {form.format(r[1])}"


def counts(data):
    """Rows, gaps and how often the forecasts alone meet each rule. No line sets a forecast beside what fell on its own days."""
    gauge = {p: Gauge(v) for p, v in es.gauge_days(data / "backtest/obs").items() if p in PLACES}
    fc = load(data, OLD + NEW)
    rs = rows(fc, gauge)
    for p, name in PLACES.items():
        print(f"{name}: usual from {len(gauge[p].winters)} winters; {sum(r.place == p for r in rs)} runs with both ensembles whole")
    print("spread of the chart's average over the spread of the gauge's totals, each era's average taken out (how boldly the chart departs from usual):")
    for win, (a, b) in WINDOWS.items():
        t = table_held(rs, gauge, win)
        k = np.array(t["group"], dtype=object)
        res = lambda v: np.concatenate([(v[i] - v[i].mean()) / t["scale"][i] for i in ([tuple(g) == h for g in k] for h in sorted(set(t["group"])))])  # noqa: E731
        shown = [r for r in rs if share_over(r, a, b, BIG[r.place]) >= SHOWN]
        print(f"  days {win}: {res(t['f']).std() / res(t['fell']).std():.2f}; {len(t['f'])} windows, {len(rs) - len(t['f'])} out for a gauge gap; "
              f"{SHOWN:.0%}+ of members have a big storm in {len(shown)} windows, {len(Draws([r.day for r in shown], n=1).blocks) if shown else 0} ten-day blocks")
    for a, b in ((4, 8), (9, 13)):
        got = [r for r in rs if named_day(r, a, b) is not None]
        print(f"  days {a} to {b}: a day stands out in {len(got)} of {len(rs)} runs, {len(Draws([r.day for r in got], n=1).blocks)} blocks")


def score(data):
    gauge = {p: Gauge(v) for p, v in es.gauge_days(data / "backtest/obs").items() if p in PLACES}
    fc = load(data, OLD + NEW, reads=("chart", "gauge"))
    rs, as_shown = rows(fc, gauge), rows(fc, gauge, chart_factors=True)
    new = lambda q: [r for r in q if r.era == NEW]  # noqa: E731
    L = ["# The 15-day snow chart past day 8", "", "Rules: `research/PLAN.md` section 21. Script: `research/plume15.py`. Water at gauges, not snow. Ranges are 95%.", "",
         "## 1. How much of a departure from usual came true", "",
         "| Days ahead | Reading | Came true | Range | Alta | Jackson | Winters 2020-23 | Winters 2023-26 | European alone | American alone | With the chart's own factors, 2023-26 | Set against another winter (should be near 0) | Windows / blocks |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for win in WINDOWS:
        t = table_held(rs, gauge, win)
        b, r = slope(t)
        cut = [slope(pick(t, np.array(k))) for k in ([p == q for p in t["place"]] for q in PLACES)] + [slope(pick(t, np.array([g[1] == e[0] for g in t["group"]]))) for e in (OLD, NEW)]
        cut += [slope(table_held(rs, gauge, win, families=(f,))) for f in PAIR]
        shown = slope(table_held(new(as_shown), gauge, win))
        null = [slope(table_held(rs, gauge, win, k))[0] for k in range(1, 6)]
        L.append(f"| {win}{' (main)' if win == MAIN else ' (known)' if win == '6 to 8' else ''} | **{say_held(b, r, np.mean(null))}** | {pc(b)} | {rg(r)} | " + " | ".join(f"{pc(v)}, {rg(q)}" for v, q in cut + [shown])
                 + f" | {pc(np.mean(null))} ({', '.join(pc(v) for v in null)}) | {len(t['f'])} / {len(Draws(t['day'], n=1).blocks)} |")
    L += ["", "Average miss of a three-day total, inches of water: the chart's average, a usual three days, and usual plus the part that came true (fitted on the other five winters).", "",
          "| Days ahead | Place | Chart | Usual | The part | Chart better than usual by | Part better than usual by |", "|---|---|---|---|---|---|---|"]
    for win in WINDOWS:
        t = table_held(rs, gauge, win)
        part = np.empty(len(t["f"]))
        for s in OLD + NEW:
            mine = np.array([winter(d) == s for d in t["day"]])
            part[mine] = t["usual"][mine] + held(*(pick(t, ~mine)[k] for k in ("x", "y", "group", "scale")), Draws(pick(t, ~mine)["day"], n=1))[0] * t["x"][mine]
        for p, name in PLACES.items():
            k = t["place"] == p
            miss = {n: np.abs(v - t["fell"])[k] for n, v in (("chart", t["f"]), ("usual", t["usual"]), ("part", part))}
            dr = Draws([d for d, i in zip(t["day"], k) if i])
            gain = [f"{pc(1 - v)}, {rg((1 - q[1], 1 - q[0]))}" for v, q in (dr.ratio(miss[n], miss["usual"]) for n in ("chart", "part"))]
            L.append(f"| {win} | {name} | " + " | ".join(f"{miss[n].mean():.2f}" for n in ("chart", "usual", "part")) + f" | {gain[0]} | {gain[1]} |")

    L += ["", "## 2. When the chart shows a big storm", "", "Big: 18\" in three days at Alta, 12\" at Jackson, water at 13.5 to 1. Shown: 25% of the members or more.", "",
          "| Days ahead | Reading | Members that had it | It came | Usual for the date | Came over usual | Came over said | Windows / blocks |", "|---|---|---|---|---|---|---|---|"]
    bins = []
    for win, q, own in [(w, rs, False) for w in WINDOWS] + [(w, new(as_shown), True) for w in WINDOWS]:
        t = table_odds(q, gauge, win)
        k = [o for o in t if o[2] >= SHOWN]
        if k:
            dr = Draws([o[1] for o in k])
            said, came, usual = [o[2] for o in k], [o[3] >= BIG[o[0]] for o in k], [o[4] for o in k]
            (lift, lr), (true, tr) = dr.ratio(came, usual), dr.ratio(came, said)
            L.append(f"| {win}{', the chart' + chr(39) + 's own factors, 2023-26' if own else ''} | {'' if own else '**' + say_odds(len(dr.blocks), lr, tr) + '**'} | {pc(np.mean(said))} | {pc(np.mean(came))} | {pc(np.mean(usual))} | {lift:.1f}, {rg(lr, '{:.1f}')} | {true:.2f}, {rg(tr)} | {len(k)} / {len(dr.blocks)} |")
        for p, name in () if own else PLACES.items():
            cells = []
            for lo, hi in ((0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, 1.01)):
                v = [o for o in t if o[0] == p and lo <= o[2] < hi]
                cells.append(f"{pc(np.mean([o[2] for o in v]))} / {pc(np.mean([o[3] >= BIG[p] for o in v]))} ({len(v)}, {len(Draws([o[1] for o in v], n=1).blocks)})" if v else "none")
            bins.append(f"| {win} | {name} | " + " | ".join(cells) + " |")
    L += ["", "Said / came (windows, blocks), by the share of members with the storm.", "", "| Days ahead | Place | Under 10% | 10 to 25% | 25 to 40% | 40 to 60% | 60%+ |", "|---|---|---|---|---|---|---|"] + bins

    L += ["", "## 3. The day", "", f"Named: the day with the highest average of its five, at {NAMED} times their average or more. What fell that day over the average of the five; 1 means the chart can't tell which day.", "",
          "| Days ahead | Reading | Named day over an average one | Range | The gauge's wettest day was it (chance) | Within a day (chance) | Runs / blocks |", "|---|---|---|---|---|---|---|"]
    for a, b in ((4, 8), (9, 13)):
        t = table_day(rs, gauge, a, b)
        dr = Draws([o[0] for o in t])
        v, r = dr.ratio([o[2][o[1]] for o in t], [o[2].mean() for o in t])
        wet = [(k, int(y.argmax())) for _, k, y in t if y.max() >= WET]
        near = np.mean([abs(k - j) <= 1 for k, j in wet])
        luck = np.mean([(2 if k in (0, 4) else 3) / 5 for k, _ in wet])
        L.append(f"| {a} to {b}{'' if a == 9 else ' (nearer, to compare)'} | **{say_day(v, r)}** | {v:.2f} | {rg(r)} | {pc(np.mean([k == j for k, j in wet]))} (20%) | {pc(near)} ({pc(luck)}) | {len(t)} / {len(dr.blocks)} |")

    L += ["", "## 4. The totals' ranges", "", "Both ensembles, weighed alike, against the gauge. Blocks of 20 days.", "",
          "| Total over days | Range | Aim | Reading | Held | Range of that | Fell below / above | Alta / Jackson | European alone / American alone | Runs / blocks |", "|---|---|---|---|---|---|---|---|---|---|"]
    for a, b, runs, own in ((1, 13, rs, False), (9, 13, rs, False), (1, 13, new(as_shown), True), (9, 13, new(as_shown), True)):
        which = f"{a} to {b}{', the chart' + chr(39) + 's own factors, 2023-26' if own else ''}"
        t = [(r, gauge[r.place].total(r.day, a, b)) for r in runs]
        t = [(r, y) for r, y in t if not np.isnan(y)]
        dr = Draws([r.day for r, _ in t], 20)
        for name, lo, hi in (("Possible, 10 to 90%", .1, .9), ("Likely, 25 to 75%", .25, .75)):
            q = np.array([quantiles(r, a, b, (lo, hi)) for r, _ in t])
            y = np.array([v for _, v in t])
            ok = (y >= q[:, 0]) & (y <= q[:, 1])
            v, r95 = dr.ratio(ok, np.ones(len(ok)))
            place = np.array([r.place for r, _ in t])
            alone = []
            for f in PAIR:
                e = np.array([np.percentile(r.x[f][a - 1:b].sum(0), (100 * lo, 100 * hi), method="inverted_cdf") for r, _ in t])
                alone.append(pc(((y >= e[:, 0]) & (y <= e[:, 1])).mean()))
            L.append(f"| {which} | {name} | {pc(hi - lo)} | {'' if own else '**' + say_range(v, r95, hi - lo) + '**'} | {pc(v)} | {rg(r95)} | {pc((y < q[:, 0]).mean())} / {pc((y > q[:, 1]).mean())} | "
                     + " / ".join(pc(ok[place == p].mean()) for p in PLACES) + f" | {' / '.join(alone)} | {len(t)} / {len(dr.blocks)} |")
        f, y, u = np.array([mean(r, a, b) for r, _ in t]), np.array([v for _, v in t]), np.array([gauge[r.place].usual(r.day, a, b) for r, _ in t])
        v, r95 = dr.ratio(np.abs(f - y), np.abs(u - y))
        L.append(f"| {which} | Its average | | | misses by {np.abs(f - y).mean():.2f}\", a usual total by {np.abs(u - y).mean():.2f}\": {pc(1 - v)} better | {rg((1 - r95[1], 1 - r95[0]))} | | | | |")

    L += ["", "## 5. The factors", "", "Later days: the factor days 9 to 13 would need over the one days 6 to 8 give, six winters. Cell: the chart's grid cell against the four points around the gauge that its factors were worked out from, "
          "winters 2023-26, days 6 to 8, forecasts only (above 1: the chart reads a wetter spot than its factor was made for, so it shows too much).", "",
          "| Place | Ensemble | Later days | Range | Reading | Cell | Range | Reading | Factor on the chart | The recipe at the chart's cell | By the rules: days 1 to 8 / day 9 on |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    fixed = {}
    for p, name in PLACES.items():
        for f in PAIR:
            t = [(r.day, r.x[f][FIT[0] - 1:FIT[1]].sum(0).mean(), gauge[p].total(r.day, *FIT), r.x[f][8:13].sum(0).mean(), gauge[p].total(r.day, 9, 13)) for r in rs if r.place == p]
            t = [o for o in t if not np.isnan(o[2] + o[4])]
            s = Draws([o[0] for o in t]).sums(*([o[i] for o in t] for i in (1, 2, 3, 4)))
            late = lambda i: (s[3][i] / s[2][i]) / (s[1][i] / s[0][i])  # noqa: E731
            days = sorted(k[3] for k in fc if k[:3] == (f, "gauge", p) and winter(k[3]) in NEW)
            at = [[fc[f, read, p, d][FIT[0] - 1:FIT[1]].sum(0).mean() for d in days] for read in ("chart", "gauge")]
            c, cr = Draws(days).ratio(*at)
            v, r = float(late(0)), span(late(1))
            fixed[p, f] = SCORED[CODE[p]][CHART[f]] / (c if say_factor(c, cr) == "Needs its own" else 1)
            L.append(f"| {name} | {CHART[f]} | {v:.2f} | {rg(r)} | **{say_factor(v, r)}** | {c:.2f} | {rg(cr)} | **{say_factor(c, cr)}** | {SCORED[CODE[p]][CHART[f]]} | {factor(fc, gauge, p, f, NEW):.2f} | "
                     f"{fixed[p, f]:.2f} / {fixed[p, f] * (v if say_factor(v, r) == 'Needs its own' else 1):.2f} |")
    L += ["", "The European AI's water over the regular European's, the same cell and runs, days 1 to 13; forecasts only. Its factor on the chart is the regular European's.", "",
          "| Place | Winter 2025-26 | Range | Reading | This fall, Nov 1 to Dec 23 (today's versions of both), and range | Days 1 to 5 / 6 to 8 / 9 to 13, winter | Runs, winter / fall | Factor by the rules |", "|---|---|---|---|---|---|---|---|"]
    two = load(data, (2025, NOW), ("ecmwf", "aifs"))
    for p, name in PLACES.items():
        days = {s: sorted(d for f, _, q, d in two if f == "aifs" and q == p and winter(d) == s and ("ecmwf", "chart", p, d) in two) for s in (2025, NOW)}
        wet = lambda s, a, b: [[two[f, "chart", p, d][a - 1:b].sum(0).mean() for d in days[s]] for f in ("aifs", "ecmwf")]  # noqa: E731
        v, r = Draws(days[2025]).ratio(*wet(2025, 1, DAYS))
        over = lambda s, a, b: sum(wet(s, a, b)[0]) / sum(wet(s, a, b)[1])  # noqa: E731
        fall, fr = Draws(days[NOW]).ratio(*wet(NOW, 1, DAYS))
        says = say_ai(v, r, fall)
        L.append(f"| {name} | {v:.2f} | {rg(r)} | **{says}** | {fall:.2f}, {rg(fr)} | {' / '.join(f'{over(2025, *w):.2f}' for w in ((1, 5), (6, 8), (9, 13)))} | {len(days[2025])} / {len(days[NOW])} | {fixed[p, 'ecmwf'] / (v if says == 'Needs its own' else 1):.2f} |")
    return "\n".join(L) + "\n"


def after(data):
    """Chosen after the result was seen; descriptions only."""
    gauge = {p: Gauge(v) for p, v in es.gauge_days(data / "backtest/obs").items() if p in PLACES}
    with open(data / "backtest/obs/alta_collins_daily.csv") as f:
        stake = Gauge({dt.date.fromisoformat(r["date"]): float(r["new_snow"]) for r in csv.DictReader(f) if r["new_snow"] != ""})
    rs = rows(load(data, OLD + NEW), gauge)
    print('Alta, 25%+ of members with 18" in three days: said, came in water, 18"+ measured at the stake, usual for that (windows, blocks, storms 5 days apart)')
    for win, (a, b) in WINDOWS.items():
        k = [(r, share_over(r, a, b, BIG["CLN"])) for r in rs if r.place == "CLN"]
        k = [(r, s) for r, s in k if s >= SHOWN and not np.isnan(stake.total(r.day, a, b) + gauge["CLN"].total(r.day, a, b))]
        print(f"  days {win}: {pc(np.mean([s for _, s in k]))}, {pc(np.mean([gauge['CLN'].total(r.day, a, b) >= BIG['CLN'] for r, _ in k]))}, "
              f"{pc(np.mean([stake.total(r.day, a, b) >= 18 for r, _ in k]))}, {pc(np.mean([stake.usual_share(r.day, a, b, 18) for r, _ in k]))} "
              f"({len(k)}, {len(Draws([r.day for r, _ in k], n=1).blocks)}, {len(es.one_vote({r.day: s for r, s in k}))})")
    print('The same by share of members, snow measured at the stake: said / came (windows, blocks); usual 20%')
    for win, (a, b) in WINDOWS.items():
        k = [(share_over(r, a, b, BIG["CLN"]), stake.total(r.day, a, b), r.day) for r in rs if r.place == "CLN"]
        cells = [[o for o in k if lo <= o[0] < hi and not np.isnan(o[1])] for lo, hi in ((.25, .4), (.4, .6), (.6, 1.01))]
        print(f"  days {win}: " + "; ".join(f"{pc(np.mean([o[0] for o in c]))} / {pc(np.mean([o[1] >= 18 for o in c]))} ({len(c)}, {len(Draws([o[2] for o in c], n=1).blocks)})" for c in cells))
    print("Both places in water, days 9 to 11, 25%+ of members: said / came / usual, by winter (windows)")
    t = [o for o in table_odds(rs, gauge, MAIN) if o[2] >= SHOWN]
    print("  " + "; ".join(f"{s}-{s + 1 - 2000}: " + " / ".join(pc(np.mean([v[i] if i != 3 else v[3] >= BIG[v[0]] for v in t if winter(v[1]) == s])) for i in (2, 3, 4)) + f" ({sum(winter(v[1]) == s for v in t)})" for s in OLD + NEW))
    print('One day at 0.22"+ of water (3" of snow at 13.5 to 1), days 9 to 13: said / came, by share of members (place-days, blocks)')
    for p, name in PLACES.items():
        k = [(share_over(r, j, j, .22), gauge[p].total(r.day, j, j), r.day) for r in rs if r.place == p for j in range(9, 14)]
        cells = [[o for o in k if lo <= o[0] < hi and not np.isnan(o[1])] for lo, hi in ((0, .1), (.1, .25), (.25, .4), (.4, .6), (.6, 1.01))]
        print(f"  {name}: " + "; ".join(f"{pc(np.mean([o[0] for o in c]))} / {pc(np.mean([o[1] >= .22 for o in c]))} ({len(c)}, {len(Draws([o[2] for o in c], n=1).blocks)})" for c in cells if c))
    print("Named days of 9 to 13, by the average water on that day: over an average day; wettest / within a day, all runs (by luck); no day of the five with 0.10\" (runs, blocks, storms)")
    for name, places in [("both", PLACES)] + [(n, (p,)) for p, n in PLACES.items()]:
        for size in (0, .22, .5):
            t = []
            for r in rs:
                k = named_day(r, 9, 13) if r.place in places else None
                y = np.array([gauge[r.place].total(r.day, j, j) for j in range(9, 14)])
                if k is not None and mean(r, 9 + k, 9 + k) >= size and not np.isnan(y).any():
                    t.append((r.day, k, y))
            wet = np.array([y.max() >= WET for *_, y in t])
            far = np.array([abs(int(y.argmax()) - k) for _, k, y in t])
            luck = np.array([(2 if k in (0, 4) else 3) / 5 for _, k, _ in t])
            v, r95 = Draws([o[0] for o in t]).ratio([y[k] for _, k, y in t], [y.mean() for *_, y in t])
            print(f"  {name}, {size}\"+: {v:.2f}, {rg(r95)}; {pc((wet & (far == 0)).mean())} ({pc(.2 * wet.mean())}) / {pc((wet & (far <= 1)).mean())} ({pc((wet * luck).mean())}); {pc(1 - wet.mean())} "
                  f"({len(t)}, {len(Draws([o[0] for o in t], n=1).blocks)}, {len(es.one_vote(dict.fromkeys([o[0] for o in t], 1.)))})")
    print("The European row, its factor on the day of the test and now: its water over the gauge's / average miss of a three-day total, inches of water (windows)")
    raw = load(data, OLD + NEW)
    for p, name in PLACES.items():
        for era, label in ((OLD, "2020-23, in neither factor"), (NEW, "2023-26")):
            for win, (a, b) in WINDOWS.items():
                t = [(v[a - 1:b].sum(0).mean(), gauge[p].total(d, a, b)) for (f, _, q, d), v in raw.items() if (f, q) == ("ecmwf", p) and winter(d) in era]
                x, y = np.array([o for o in t if not np.isnan(o[1])]).T
                print(f"  {name}, {label}, days {win}: " + "; ".join(f"{k[CODE[p]]['European']} {(k[CODE[p]]['European'] * x).sum() / y.sum():.2f} / {np.abs(k[CODE[p]]['European'] * x - y).mean():.2f}" for k in (SCORED, ar.WATER)) + f" ({len(y)})")


def main(argv):
    if len(argv) == 2 and argv[0] == "pull":
        pull(pathlib.Path(argv[1]))
    elif len(argv) == 2 and argv[0] == "counts":
        counts(pathlib.Path(argv[1]))
    elif len(argv) == 2 and argv[0] == "after":
        after(pathlib.Path(argv[1]))
    elif len(argv) == 4 and argv[0] == "score" and argv[3] == "--reviewed":
        pathlib.Path(argv[2]).write_text(score(pathlib.Path(argv[1])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
