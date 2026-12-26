#!/usr/bin/env python3
"""Should our snow number at Alta and Jackson start from the 15-day chart's corrected European and American numbers instead of the Utah Snow Ensemble's lines?
Rules, readings and limits: research/PLAN.md section 41. One-off.

Usage:
    our_start.py pull   OUT [season ...]     past forecasts, water with each member's own snow ratio, by report day -> OUT/<season>-<family>.csv.gz (forecasts only)
    our_start.py recipe DATA RUNS            how Utah turns those into its lines, from this fall's charts, and our rebuild of the chart beside the real one: forecasts only
    our_start.py counts DATA RUNS            totals, blocks, how far apart the two starts are, warm storms: sets no forecast beside a report
    our_start.py trial  DATA RUNS            how often each reading comes up on invented reports: opens no report
    our_start.py score  DATA RUNS OUT.md --reviewed
    our_start.py after  DATA RUNS OUT.md --reviewed   written after the result, no reading: Alta by the storm's temperature, the chart's water and snow ratio beside the stake's

DATA is a research-data checkout: our-start/ (from pull), ensembles/daily/, backtest/obs/, rendezvous-bowl/, blend/asnow/. RUNS is a runs-<season> checkout: utah/<name>-fam, snow15.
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
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_radar as ar  # noqa: E402
import climb15 as c15  # noqa: E402
import ens_archive as ea  # noqa: E402
import ens_score as es  # noqa: E402
import plume15 as p15  # noqa: E402

FAMS = {"ecmwf": "European", "gefs": "American"}
GAUGE = {"CLN": "CLN", "JHRV": "689:WY:SNTL"}                                     # the chart's place -> the gauge its water factor comes from (plume15, climb15)
POINT = {"CLN": (40.577, -111.638), "JHRV": (43.587, -110.871)}                   # where Utah draws its lines; its water is spread from the raw cells around it
# A report's 24 hours, UTC: the hour they start on the day before. Alta's boards, 4 am to 4 am MST. Rendezvous Bowl's archive matches 11 am to 11 am best (PLAN section 12);
# JHRV5 is the same place on the 5 am clock of the avalanche center's daily sheet, printed beside.
START = {"CLN": 11, "JHRV": 18, "JHRV5": 12}
MORNINGS = range(2, 10)                                                           # report mornings after the run's date
WHAT = ("water", "chart", "utah", "warm")                                         # raw inches of water at the chart's cell; the chart's inches of snow before its water factor; raw water around the point times
                                                                                  # Utah's published ratio; chart water times the temperature 400 m above the stake, C
# The archives hold no temperature or wind at those heights, so both come from what they do hold: T, the average temperature between 850 and 500 mb (European) or between the model's ground and 500 mb
# (American), and wind balancing the height fields, midway between 850 and 500 mb (European) or at 500 mb with the model's own at 100 m (American). Fitted, weighed by water, on 574 wet fields of 720 GEFS
# fields with the chart's own levels (research-data our-start/levels.py, fit.py, look.py): the ratio is off by 0.7 to 0.9 (its own spread is 3.2), its level by 2% or less on fields left out, the temperature by 0.6 to 0.9 C.
RATIO = {("ecmwf", "CLN"): (186.684, -.6545, -.1461), ("ecmwf", "JHRV"): (187.665, -.6563, -.1885),               # ratio = a + b T + c wind [+ d 100 m wind]
         ("gefs", "CLN"): (183.827, -.6466, -.0420, -.2981), ("gefs", "JHRV"): (184.773, -.6502, -.0702, -.3823)}
CREST = {("ecmwf", "CLN"): (-3.889, 1.0177), ("ecmwf", "JHRV"): (-.672, 1.0056), ("gefs", "CLN"): (8.588, .9768), ("gefs", "JHRV"): (13.040, .9629)}      # K, 400 m above the stake
HYPSO = 287.05 / 9.80665
BOX = dict(latitude=slice(45, 39.25), longitude=slice(-112, -109.25))
LAST = 240                                                                        # hours read


# ---------- the pull ----------
def layer(top, bottom, over):
    """Average temperature (virtual, K) of the layer between the 500 mb height `top` and the height `bottom`, where the pressure is `over` times 500 mb."""
    return (top - bottom) / HYPSO / np.log(over)


def balanced(z, lats, lons):
    """{place: speed} of the wind that balances a height field, m/s."""
    return {c: np.hypot(*uv) for uv, c in ((c15.wind(z, lats, lons)[GAUGE[c]], c) for c in POINT)}


def by_step(v):
    """An hour's value -> a step's, the average of its two ends, as the chart does it."""
    return (v[1:] + v[:-1]) / 2


def run_days(family, rates, ends, mean_t, winds, lats, lons):
    """{(place, morning, what): members} of one run. rates (step, member, lat, lon) mm/s; mean_t the same grid at the steps' ends, the first at 0 h; winds [{place: (step, member)}] m/s, in RATIO's order."""
    hours, out = np.diff([0] + list(ends)), {}
    inches = rates * hours[:, None, None, None] * 3600 / ea.IN_MM
    around = lambda v, c: sum(w * v[:, :, i, j] for i, j, w in ea.corners(*POINT[c], lats, lons))  # noqa: E731
    for c in POINT:
        t = around(mean_t, c)
        a, *by = RATIO[family, c]
        ratio = a + sum(b * x for b, x in zip(by, (t, *(w[c] for w in winds)), strict=True))
        crest = CREST[family, c][0] + CREST[family, c][1] * t - 273.15
        level = ar.NEAR.get(c, (0, 1))
        near = by_step(np.clip(ratio * ar.bend(c, crest), 2, 35) * level[1])
        utah = by_step(np.clip(ratio, 2, 35))
        chart = np.where((np.array(ends) <= level[0])[:, None], near, utah * ar.TRIM[c])
        la, lo = p15.CELL[GAUGE[c]][family]
        cell = inches[:, :, int(np.flatnonzero(np.isclose(lats, la))[0]), int(np.flatnonzero(np.isclose(lons, lo))[0])]
        parts = {"water": cell, "chart": cell * chart, "utah": around(inches, c) * utah, "warm": cell * by_step(crest)}
        for place in (p for p in START if p[:4] == c or p == c):
            for m in MORNINGS:
                lo_h = 24 * (m - 1) + START[place]
                for what, v in parts.items():
                    out[place, m, what] = ea.window_total(list(ends), v, lo_h, lo_h + 24)
    return out


def issue_days(season):
    """Every 00z run that can hold a scored total; this fall, Nov 17 (Utah's first saved chart) to the archive's newest."""
    if season == p15.NOW:
        return [dt.date(season, 11, 17) + p15.D1 * i for i in range((dt.date.today() - dt.date(season, 11, 17)).days + 1)]
    return p15.issue_days(season)


def ground():
    """The American model's own ground over BOX, m, a constant field of its 00z run."""
    return np.loadtxt(HERE / "gefs_ground.csv", delimiter=",")


def pull(out, seasons):
    import icechunk
    import urllib.request

    import xarray as xr
    out.mkdir(parents=True, exist_ok=True)
    names = {"ecmwf": ("geopotential_height_500hpa", "geopotential_height_850hpa"), "gefs": ("geopotential_height_500hpa", "pressure_surface", "wind_u_100m", "wind_v_100m")}
    for f in FAMS:
        with urllib.request.urlopen(f"https://stac.dynamical.org/{ea.IDS[f]}/collection.json", timeout=60) as r:
            href = json.load(r)["assets"]["icechunk-https"]["href"]
        b = xr.open_zarr(icechunk.Repository.open(icechunk.http_storage(href)).readonly_session("main").store, chunks=None)[["precipitation_surface", *names[f]]]
        b = b.sel(**BOX, lead_time=slice(np.timedelta64(0, "h"), np.timedelta64(LAST, "h"))).transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude")
        have, lats, lons = set(b.init_time.values.astype("datetime64[h]").astype(str)), b.latitude.values, b.longitude.values

        def one(d):
            for tries in range(3):
                try:
                    r = b.sel(init_time=np.datetime64(d.isoformat()))
                    rates, top, low, *uv = (r[v].values.astype(float) for v in ("precipitation_surface", *names[f]))
                    break
                except (OSError, RuntimeError):
                    if tries == 2:
                        raise
                    time.sleep(5)
            ends = (r.lead_time.values / np.timedelta64(1, "h")).astype(int)
            if f == "ecmwf":
                mean_t, winds = layer(top, low, 850 / 500), [balanced((top + low) / 2, lats, lons)]
            else:
                mean_t = layer(top, ground(), low / 50000)
                winds = [balanced(top, lats, lons), {c: np.hypot(*(sum(w * v[:, :, i, j] for i, j, w in ea.corners(*POINT[c], lats, lons)) for v in uv)) for c in POINT}]
            return d, run_days(f, rates[1:], ends[1:].tolist(), mean_t, winds, lats, lons)
        for season in seasons or p15.OLD + p15.NEW + (p15.NOW,):
            todo, buf, rows, blank = [d for d in issue_days(season) if f"{d}T00" in have], io.StringIO(), 0, 0
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "morning", "what"] + [f"m{i}" for i in range(p15.MEMBERS[f])])
            with ThreadPoolExecutor(6) as ex:
                for d, got in ex.map(one, todo):
                    for (place, m, what), v in got.items():
                        rows, blank = rows + 1, blank + bool(np.isnan(v).any())
                        w.writerow([d, place, m, what] + ["" if np.isnan(x) else f"{x:.3f}" for x in v])
            (out / f"{season}-{f}.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
            print(f"{season} {FAMS[f]}: {len(todo)} runs of {len(issue_days(season))}, {rows} rows, {blank} with a blank member", flush=True)


# ---------- the two starts ----------
PLACES = {"CLN": "Alta", "JHRV": "Jackson"}
WINDOWS = {3: range(3, 8), 2: range(3, 9)}                                        # mornings in a total: mornings from the run's date to its first report; the last is 9 at most (the card's own, pipeline/fam_total.py)
RAISE, RAISE_FROM = 1.1, 5                                                        # today at Alta, first morning Jan 1 to Apr 10, Utah's middle at 5"+
STORM = 5                                                                         # inches: a total counts when the two starts average this much
TRIM_LEFT_OUT = {2021: .91, 2022: .85, 2023: .91, 2024: .90, 2025: .91}           # the chart's 10% off at Alta, made on the other winters (research/backtest.md, "The 15-day chart's snow ratio at Alta")
WATER = {"CLN": {"European": 3.05, "American": 2.35}, "JHRV": {"European": 1.25, "American": 1.18}}      # the chart's water factors on the day of the test; Jackson's may change after it (section 45)
CELL_FIX = {("CLN", "ecmwf"): 3.05 / 2.76, ("JHRV", "ecmwf"): 1.25 / 1.36}        # the chart's factors were made at the gauge's four points and are read at one cell (section 21)
LEVELS = (.95, 1, 1.05)                                                           # Utah's rebuilt level: a switch has to hold at each
CLOSE, SHARE, WINTERS = .05, .10, 4
WARM, BIG, FAR = -7, 15, 6                                                        # C 400 m above the stake, inches, first due this many mornings out
DRAWS, SEED = 10_000, 20261227
REST = "without the storms it reads high on, a switch does not hold"


def load(data, seasons, whats=("chart", "utah", "warm", "water"), folder="our-start", mornings=MORNINGS):
    """{(family, place, issue date): {what: [morning 2 to 9, member]}}; section 42 reads mornings 10 to 14 from its own folder."""
    part = collections.defaultdict(lambda: collections.defaultdict(dict))
    for f in FAMS:
        for s in seasons:
            with gzip.open(data / folder / f"{s}-{f}.csv.gz", "rt") as h:
                rd = csv.reader(h)
                next(rd)
                for issue, place, m, what, *v in rd:
                    if what in whats and "" not in v:
                        part[f, place, dt.date.fromisoformat(issue)][what][int(m)] = np.array(v, float)
    return {k: {w: np.array([r[m] for m in mornings]) for w, r in v.items()} for k, v in part.items() if all(len(r) == len(mornings) for r in v.values()) and len(v) == len(whats)}


def utah_level(data, runs):
    """{(place, family): what the rebuild is multiplied by to match Utah's own charts}, this fall's 00z runs, report mornings 3 to 9, and the day-by-day table behind it. Forecasts only.
    Utah's lines come every 6 h, so Jackson is read on the 5 am clock and Alta an hour late."""
    fc, rows = load(data, (p15.NOW,), ("utah", "warm", "water")), []
    for place, clock, folder in (("CLN", "CLN", "alta-fam"), ("JHRV", "JHRV5", "jhrv-fam")):
        for (f, p, d), v in sorted(fc.items()):
            path = runs / f"utah/{folder}/{d:%Y%m%d}00.json"
            if p != clock or not path.exists():
                continue
            j = json.loads(path.read_text())
            if j["status"] != "read":
                continue
            for m in range(3, 10):
                i = (24 * (m - 1) + 12) // 6
                if i + 3 < len(j[f]) and None not in (j[f][i - 1], j[f][i + 3]):
                    k = m - MORNINGS[0]
                    rows.append((place, f, d, m, j[f][i + 3] - j[f][i - 1], v["utah"][k].mean(), v["warm"][k].mean(), v["water"][k].mean()))
    add = lambda c, f, i: sum(r[i] for r in rows if r[:2] == (c, f))  # noqa: E731
    return {(c, f): add(c, f, 4) / add(c, f, 5) for c in PLACES for f in FAMS}, rows


def water_factors(data):
    """{(place, family, winter): the chart's water factor made without that winter}: today's own for 2020 to 2022, which it never saw; the other two winters of its era for the rest."""
    fc, gauge, out = p15.load(data, p15.NEW, reads=("gauge",)), {p: p15.Gauge(v) for p, v in es.gauge_days(data / "backtest/obs").items() if p in GAUGE.values()}, {}
    for c, g in GAUGE.items():
        for f in FAMS:
            for s in p15.OLD:
                out[c, f, s] = WATER[c][FAMS[f]]
            for s in p15.NEW:
                out[c, f, s] = p15.factor(fc, gauge, g, f, [w for w in p15.NEW if w != s], read="gauge") * CELL_FIX.get((c, f), 1)
    return out


Total = collections.namedtuple("Total", "place day first n season utah chart middle warm")      # utah, chart: {family: inches}; middle: the middle member's corrected inches; warm: C


def trim_left_out(place, season):
    """[mornings 2 to 9]: what turns the chart's 10% off at Alta into the one made on the other winters. The hours up to 84 carry the bend, not the 10%."""
    near = np.clip([(ar.NEAR["CLN"][0] - 24 * (m - 1) - START["CLN"]) / 24 for m in MORNINGS], 0, 1)
    return near + (1 - near) * TRIM_LEFT_OUT.get(season, .9) / .9 if place == "CLN" else np.ones(len(MORNINGS))


def totals(fc, level, factors, place, clock=None, live=False):
    out = []
    for d in sorted({k[2] for k in fc if k[1] == (clock or place)}):
        v = {f: fc.get((f, clock or place, d)) for f in FAMS}
        if None in v.values():
            continue
        s = p15.winter(d)
        up = {f: np.full(len(MORNINGS), WATER[place][FAMS[f]]) if live else factors[place, f, s] * trim_left_out(place, s) for f in FAMS}
        for n, firsts in WINDOWS.items():
            for m in firsts:
                k = slice(m - MORNINGS[0], m - MORNINGS[0] + n)
                each = {f: (v[f]["chart"][k] * up[f][k, None]).sum(0) for f in FAMS}
                wet = sum(v[f]["water"][k].sum() for f in FAMS)
                out.append(Total(place, d, m, n, s, {f: float(v[f]["utah"][k].sum(0).mean() * level[place, f]) for f in FAMS}, {f: float(x.mean()) for f, x in each.items()},
                                 float(np.mean([np.median(x) for x in each.values()])), float(sum(v[f]["warm"][k].sum() for f in FAMS) / wet) if wet > 0 else np.nan))
    return out


def today(t, by=1):
    """Where our number starts now: the middle of Utah's two lines, a tenth higher at Alta from January 1 to April 10. by: Utah's level over the measured one."""
    mid = by * sum(t.utah.values()) / 2
    day = t.day + dt.timedelta(days=t.first)
    return mid * (RAISE if t.place == "CLN" and mid >= RAISE_FROM and (1, 1) <= (day.month, day.day) <= (4, 10) else 1)


def corrected(t):
    return sum(t.chart.values()) / 2


# ---------- the readings ----------
def verdict(gain, r_gain, closer, now, new):
    """gain: how much smaller the new start's average miss is, r_gain its 95% range; closer: winters it missed by less; now, new: the share of reports above each start."""
    off = lambda q: abs(q - .5)  # noqa: E731
    level = off(new) <= SHARE or off(new) <= off(now)
    if r_gain[1] < 0 or not level:
        return "Keep today's start: the other is worse"
    if r_gain[0] > 0 and closer >= WINTERS:
        return "Switch: closer"
    if r_gain[0] > -CLOSE and off(new) <= off(now) + CLOSE:
        return "Switch: as close"
    return "Keep today's start: not settled"


def final(main, levels, others, high):
    """The answer for a place: its main reading, unless a check on a switch fails. levels: the reading with Utah's level either way; others: [(passed, the words if not)]; high: the slices left out."""
    if not main.startswith("Switch"):
        return main
    for ok, words in [(all(w.startswith("Switch") for w in levels), "a switch does not hold within 5% of Utah's level"), *others]:
        if not ok:
            return f"Keep today's start: {words}"
    return main + (f"; not for {', '.join(high)}" if high else "")


def not_low(place, v):
    """(passed, words): at Jackson the reports must not clearly beat the corrected start. Its factor comes from a gauge on Teton Pass, and the chart's single run read low against the resort's own reports."""
    return place != "JHRV" or v["r_new"][0] <= .5, "the corrected one reads low against Jackson's reports"


def compare(days, now, new, y, n=DRAWS, dr=None):
    now, new, y = (np.asarray(v, float) for v in (now, new, y))
    dr, one, w = dr or p15.Draws(days, n=n, seed=SEED), np.ones(len(y)), np.array([p15.winter(d) for d in days])
    a, b = np.abs(now - y), np.abs(new - y)
    (g, rg), (s0, r0), (s1, r1) = dr.ratio(b, a), dr.ratio((y > now) * 1., one), dr.ratio((y > new) * 1., one)
    by = {int(s): (a[w == s].mean(), b[w == s].mean()) for s in sorted(set(w))}
    closer = sum(q < p for p, q in by.values())
    out = dict(gain=1 - g, r_gain=(1 - rg[1], 1 - rg[0]), closer=closer, now=s0, r_now=r0, new=s1, r_new=r1, miss=(a.mean(), b.mean()), by=by, level=(now.sum() / y.sum(), new.sum() / y.sum()), n=len(y), blocks=len(dr.blocks))
    return verdict(out["gain"], out["r_gain"], closer, s0, s1), out


def reads_high(v):
    """A slice the switch leaves out: reports beat the new start less than four times in ten, and it misses by more than today's."""
    return v["new"] < .5 - SHARE and v["gain"] < 0


def slices(ts):
    """{name: which totals}: set from the forecasts alone."""
    size = np.array([(today(t) + corrected(t)) / 2 for t in ts])
    return {f"warm storms ({WARM} C or warmer 400 m above the stake)": np.array([t.warm >= WARM for t in ts]), f"{BIG}\" and up": size >= BIG, f"first due {FAR} to 8 mornings out": np.array([t.first >= FAR for t in ts])}


def storms(ts, by=1):
    return [t for t in ts if (today(t, by) + corrected(t)) / 2 >= STORM]


def counts(data, runs):
    level, _ = utah_level(data, runs)
    factors, fc = water_factors(data), load(data, p15.OLD + p15.NEW)
    asked = sum(len(issue_days(s)) for s in p15.OLD + p15.NEW)
    print("; ".join(f"{n}: {sum(k[:2] == (f, 'CLN') for k in fc)} whole runs of {asked}" for f, n in FAMS.items()))
    for c, name in PLACES.items():
        every = totals(fc, level, factors, c)
        ts = storms(every)
        a, b = np.array([today(t) for t in ts]), np.array([corrected(t) for t in ts])
        print(f"{name}: {len(every)} totals, {len(ts)} where the two starts average {STORM}\"+, {len(p15.Draws([t.day for t in ts], n=1).blocks)} ten-day blocks; water factors " + ", ".join(f"{f} {s}: {factors[c, f, s]:.2f}" for f in FAMS for s in p15.NEW))
        print(f"  the corrected start over today's: {b.sum() / a.sum():.2f} all together; middle half of totals {np.percentile(b / a, 25):.2f} to {np.percentile(b / a, 75):.2f}; the middle member's over the average's {sum(t.middle for t in ts) / b.sum():.2f}")
        for what, q in slices(ts).items():
            print(f"  {what}: {q.sum()} totals, {len(p15.Draws([t.day for t, k in zip(ts, q) if k], n=1).blocks)} blocks, corrected over today's {b[q].sum() / a[q].sum():.2f}")


def recipe(data, runs):
    level, rows = utah_level(data, runs)
    for (c, f), k in level.items():
        q = [r for r in rows if r[:2] == (c, f)]
        said, made = np.array([r[4] for r in q]), np.array([r[5] for r in q])
        part = lambda pick: f"{sum(r[4] for r in q if pick(r)) / sum(r[5] for r in q if pick(r)):.2f}"  # noqa: E731,B023
        t = lambda r: r[6] / max(r[7], 1e-9)  # noqa: E731
        print(f"{PLACES[c]}, {FAMS[f]}: Utah's line is {k:.2f} times raw water x ratio; {len({r[2] for r in q})} runs, {len(q)} days, day by day r {np.corrcoef(said, made)[0, 1]:.3f}, average gap {np.abs(k * made - said).mean():.2f}\" of {said.mean():.2f}\". "
              f"To Nov 30 {part(lambda r: r[2].month == 11)}, Dec 1 to 10 {part(lambda r: r[2].month == 12 and r[2].day <= 10)}, since {part(lambda r: r[2].month == 12 and r[2].day > 10)}. "
              f"Colder than -12 C {part(lambda r: t(r) < -12)}, -12 to -8 {part(lambda r: -12 <= t(r) < -8)}, warmer {part(lambda r: t(r) >= -8)}")
    fc = load(data, (p15.NOW,), ("chart", "water"))
    for f, folder in (("ecmwf", "european"), ("gefs", "american")):
        for path in sorted((runs / "snow15" / folder).glob("*00.json")):
            j, d = json.loads(path.read_text()), dt.datetime.strptime(path.stem[:8], "%Y%m%d").date()
            for c, clock in (("CLN", "CLN"), ("JHRV", "JHRV5")):
                if (f, clock, d) not in fc or "trim" not in j:
                    continue
                live, ours = np.array(j["sum"][c], float) / 10, fc[f, clock, d]
                i, k = [(24 * (m - 1) + 12) // 6 for m in (4, 10)]
                print(f"{path.stem} {FAMS[f]}, {PLACES[c]}, report mornings 4 to 9: the live chart {(live[:, k] - live[:, i]).mean():.1f}\", rebuilt {ours['chart'][2:].sum(0).mean() * WATER[c][FAMS[f]]:.1f}\"; "
                      f"water {(j['water'][c][k] - j['water'][c][i]) / 100:.2f}\" and {ours['water'][2:].sum(0).mean() * WATER[c][FAMS[f]]:.2f}\"")


def reports(data):
    """{place: {the report's date: inches}}. Alta's row is the day before the report's; the Bowl's is the report's own."""
    with open(data / "backtest/obs/alta_collins_daily.csv") as h:
        alta = {dt.date.fromisoformat(r["date"]) + p15.D1: float(r["new_snow"]) for r in csv.DictReader(h) if r["new_snow"] != ""}
    with open(data / "rendezvous-bowl/rb_daily.csv") as h:
        bowl = {dt.date.fromisoformat(r["date"]): float(r["bowl_in"]) for r in csv.DictReader(h) if r["bowl_in"] != ""}
    return {"CLN": alta, "JHRV": bowl}


def fell(have, t):
    v = [have.get(t.day + dt.timedelta(days=t.first + i)) for i in range(t.n)]
    return None if None in v else sum(v)


def nbm(data):
    """{(place, issue date): {morning: inches}} of NBM's own snow, its 06z run, where the run holds the whole morning's 24 hours (to 6 mornings out)."""
    part = collections.defaultdict(dict)
    for f in sorted((data / "blend/asnow").glob("20??-??.csv")):
        with open(f) as h:
            for r in csv.DictReader(h):
                if r["site"] in PLACES:
                    part[r["site"], dt.date.fromisoformat(r["run_date"])][int(r["lead_start_h"]), int(r["lead_end_h"])] = float(r["asnow"]) * 1000 / ea.IN_MM
    out = {}
    for (c, d), v in part.items():
        first = {"CLN": 12, "JHRV": 18}[c] - 6
        got = {}
        for m in range(3, 7):
            a = 24 * (m - 1) + first
            q = [v.get((a + 6 * i, a + 6 * i + 6)) for i in range(4)]
            if None not in q:
                got[m] = sum(q)
        out[c, d] = got
    return out


def trial(data, runs, tries=60, draws=400):
    """Invented reports on the real totals: a true level between or beyond the two starts, times lognormal scatter shared by totals due in the same five days, and in the last column by a whole winter.
    The whole answer but for NBM and Jackson's 5 am clock, which have no invented twin."""
    level, _ = utah_level(data, runs)
    factors, fc = water_factors(data), load(data, p15.OLD + p15.NEW)
    print("place; the middle report sits at; scatter (by storm, by winter); answers in", tries, "tries; slices left out of a switch")
    for c, name in PLACES.items():
        every = totals(fc, level, factors, c)
        days, a, b = np.array([t.day for t in every]), np.array([today(t) for t in every]), np.array([corrected(t) for t in every])
        _, spell = np.unique([(t.day.toordinal() + t.first) // 5 for t in every], return_inverse=True)
        sets = {("level", by): (np.array([(today(t, by) + corrected(t)) / 2 >= STORM for t in every]), np.array([today(t, by) for t in every])) for by in LEVELS}
        main = sets["level", 1][0]
        sets |= {("slice", k): (main & np.array(q), a) for k, q in slices(every).items()}
        dr = {k: p15.Draws(days[q], n=draws, seed=SEED) for k, (q, _) in sets.items()}
        for what, base in (("today's start", a), ("halfway", (a + b) / 2), ("the corrected start", b), ("a tenth under today's", .9 * a), ("a tenth over the corrected", 1.1 * b)):
            for sigma, swing in ((.5, 0), (.7, 0), (.9, 0), (.7, .2)):
                got, out = collections.Counter(), collections.Counter()
                for k in range(tries):
                    g = np.random.default_rng(k)
                    y = base * np.exp(sigma * (.8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(a))) + swing * g.standard_normal(6)[[t.season - 2020 for t in every]])
                    r = {w: compare(days[q], now[q], b[q], y[q], dr=dr[w]) for w, (q, now) in sets.items()}
                    high = [w[1] for w, (_, v) in r.items() if w[0] == "slice" and reads_high(v)]
                    rest = main & ~np.any([sets["slice", h][0] for h in high], 0) if high else main
                    still = not high or compare(days[rest], a[rest], b[rest], y[rest], n=draws)[0].startswith("Switch")
                    answer = final(r["level", 1][0], [r["level", by][0] for by in LEVELS if by != 1], [not_low(c, r["level", 1][1]), (still, REST)], [])
                    got[answer] += 1
                    if answer.startswith("Switch"):
                        out.update(h.split(" (")[0] for h in high)
                print(f"{name}; {what}; {sigma}, {swing}; " + ", ".join(f"{w} {n}" for w, n in got.most_common()) + "; " + (", ".join(f"{w} {n}" for w, n in out.most_common()) or "none"), flush=True)


def line(what, v, words=""):
    pc, rg = p15.pc, lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731
    return (f"| {what} | {words} | {pc(v['now'])} ({rg(v['r_now'])}) | {pc(v['new'])} ({rg(v['r_new'])}) | {v['miss'][0]:.2f}\" / {v['miss'][1]:.2f}\" | {100 * v['gain']:.1f}% ({100 * v['r_gain'][0]:.1f} to {100 * v['r_gain'][1]:.1f}) | "
            f"{v['closer']} of {len(v['by'])} | {v['level'][0]:.2f} / {v['level'][1]:.2f} | {v['n']} / {v['blocks']} |")


HEAD = ["| Totals | Reading | Reports above today's start | Above the corrected | Average miss, today's / corrected | Smaller by | Winters closer | Start over what fell | Totals / blocks |", "|---|---|---|---|---|---|---|---|---|"]


def score(data, runs):
    level, _ = utah_level(data, runs)
    factors, fc, have, blend = water_factors(data), load(data, p15.OLD + p15.NEW), reports(data), nbm(data)
    L = ["# Our snow number's start: Utah's lines or the corrected chart", "", "Rules: `research/PLAN.md` section 41. Script: `research/our_start.py`. Inches at the Collins stake and Rendezvous Bowl, totals of 2 or 3 mornings, 3 to 9 mornings out. Ranges are 95%.", ""]
    for c, name in PLACES.items():
        def read(ts, new=corrected, by=1, mix=None, c=c):
            q = [(t, y) for t in ts if (y := fell(have[c], t)) is not None]
            now, up, y = np.array([today(t, by) for t, _ in q]), np.array([new(t) for t, _ in q]), np.array([y for _, y in q])
            if mix is not None:
                k = [i for i, (t, _) in enumerate(q) if all(t.first + j in mix.get((c, t.day), {}) for j in range(t.n))]
                blendin = np.array([sum(mix[c, q[i][0].day][q[i][0].first + j] for j in range(q[i][0].n)) for i in k])
                q, now, up, y = [q[i] for i in k], (now[k] + blendin) / 2, (up[k] + blendin) / 2, y[k]
            return compare([t.day for t, _ in q], now, up, y)
        every = totals(fc, level, factors, c)
        ts = storms(every)
        main = read(ts)
        levels = {by: read(storms(every, by), by=by) for by in LEVELS if by != 1}
        call = read(ts, mix=blend)
        cut = {k: read([t for t, z in zip(ts, q) if z]) for k, q in slices(ts).items() if q.any()}
        high = [k for k, (_, v) in cut.items() if reads_high(v)]
        kept = [t for t, *z in zip(ts, *(q for k, q in slices(ts).items() if k in high)) if not any(z)]
        rest = read(kept) if high else main
        five = read(storms(totals(fc, level, factors, c, clock="JHRV5"))) if c == "JHRV" else main
        words = final(main[0], [w for w, _ in levels.values()], [(call[0].startswith("Switch"), "with NBM weighed in, a switch does not hold"), not_low(c, main[1]),
                                                                 (five[0].startswith("Switch"), "a switch does not hold on the 5 am clock"), (rest[0].startswith("Switch"), REST)], high)
        L += [f"## {name}", "", f"**{words}.**", "", *HEAD, line("**All (the reading)**", main[1], main[0])]
        L += [line(f"Utah's level times {by}", v, w) for by, (w, v) in levels.items()] + [line("Each start averaged with NBM, to 6 mornings out", call[1], call[0])]
        L += [line(k[0].upper() + k[1:], v, "reads high" if k in high else "") for k, (_, v) in cut.items()]
        L += [line("Without the storms it reads high on", rest[1], rest[0])] if high else []
        L += [line("On the 5 am clock", five[1], five[0])] if c == "JHRV" else []
        mid = read(ts, new=lambda t: t.middle)
        L += [line("Beside: the middle member for the average", mid[1], f"({mid[0]})")]
        live = storms(totals(fc, level, factors, c, live=True))
        L += [line("Beside: the live chart's own factors", (v := read(live))[1], f"({v[0]})")]
        late = lambda t: (t.day + dt.timedelta(days=t.first)).month < 7  # noqa: E731
        for what, pick in (("January on", late), ("November and December", lambda t: not late(t)), ("cold, under -12 C", lambda t: t.warm < -12), ("three mornings", lambda t: t.n == 3), ("two mornings", lambda t: t.n == 2)):
            L.append(line(f"Beside: {what}", read([t for t in ts if pick(t)])[1]))
        for f, n in FAMS.items():
            L.append(line(f"Beside: the {n} alone, Utah's line against the corrected", read_alone(ts, have[c], f)))
        L += ["", "| Winter | Average miss, today's / corrected |", "|---|---|"] + [f"| {s}-{(s + 1) % 100:02d} | {a:.2f}\" / {b:.2f}\" |" for s, (a, b) in main[1]["by"].items()] + [""]
    return "\n".join(L)


def read_alone(ts, have, f):
    q = [(t, y) for t in ts if (y := fell(have, t)) is not None]
    return compare([t.day for t, _ in q], [t.utah[f] for t, _ in q], [t.chart[f] for t, _ in q], [y for _, y in q])[1]


def after(data, runs):
    """Alta only: each start by how warm the storm was forecast, and the chart's snow split into its water and its snow ratio beside what the stake caught."""
    level, _ = utah_level(data, runs)
    factors, fc, have = water_factors(data), load(data, p15.OLD + p15.NEW), reports(data)["CLN"]
    with open(data / "backtest/obs/alta_collins_daily.csv") as h:
        caught = {dt.date.fromisoformat(r["date"]) + p15.D1: float(r["new_water"]) for r in csv.DictReader(h) if r["new_water"] != ""}
    L = ["# After the result: Alta by the storm's temperature", "", "`research/our_start.py after`. No reading. Temperature: forecast, 400 m above the stake, weighed by the chart's water. Storm totals as in the score, where the stake also has water. Ranges are 95%.", "",
         "| Temperature | Totals / blocks | Reports above today's start | Above the corrected | Today's start over what fell | The corrected | The chart's water over the stake's | Snow ratio, chart's / stake's |", "|---|---|---|---|---|---|---|---|"]
    q = [(t, y, w) for t in storms(totals(fc, level, factors, "CLN")) if (y := fell(have, t)) is not None and (w := fell(caught, t)) is not None]
    edges = (-99, -13, -11, -9, -7, -5, 99)
    for lo, hi in [*zip(edges, edges[1:]), (-99, 99)]:
        part = [x for x in q if lo <= x[0].warm < hi]
        v = compare([t.day for t, *_ in part], [today(t) for t, *_ in part], [corrected(t) for t, *_ in part], [y for _, y, _ in part])[1]
        water = np.mean([np.mean([np.sum(fc[f, "CLN", t.day]["water"][t.first - 2:t.first - 2 + t.n].mean(1)) * factors["CLN", f, t.season] for f in FAMS]) for t, *_ in part])
        fallen, melted = np.mean([y for _, y, _ in part]), np.mean([w for *_, w in part])
        name = "All" if (lo, hi) == (-99, 99) else f"under {hi} C" if lo == -99 else f"{lo} C and warmer" if hi == 99 else f"{lo} to {hi} C"
        rg = lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731
        L.append(f"| {name} | {v['n']} / {v['blocks']} | {p15.pc(v['now'])} ({rg(v['r_now'])}) | {p15.pc(v['new'])} ({rg(v['r_new'])}) | {v['level'][0]:.2f} | {v['level'][1]:.2f} | {water / melted:.2f} | {v['level'][1] * fallen / water:.1f} / {fallen / melted:.1f} |")
    return "\n".join(L) + "\n"


def main(argv):
    if len(argv) >= 2 and argv[0] == "pull":
        pull(pathlib.Path(argv[1]), [int(s) for s in argv[2:]])
    elif len(argv) == 3 and argv[0] in ("recipe", "counts", "trial"):
        globals()[argv[0]](*map(pathlib.Path, argv[1:]))
    elif len(argv) == 5 and argv[0] in ("score", "after") and argv[4] == "--reviewed":
        pathlib.Path(argv[3]).write_text(globals()[argv[0]](pathlib.Path(argv[1]), pathlib.Path(argv[2])))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
