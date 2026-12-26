#!/usr/bin/env python3
"""Checks for the test of Jackson's factor at Rendezvous Bowl (research/PLAN.md section 45). Invented data only; no network, no pytest.
Run: python3 pipeline/test_jackson_bowl.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import gzip
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import chart_level as cl  # noqa: E402
import jackson_bowl as j  # noqa: E402
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the step ----------
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    (t / "backtest/obs").mkdir(parents=True)
    (t / "rendezvous-bowl").mkdir()
    prec, bowl = [], []
    for w, inch in ((2018, 15.), (2021, 18.), (2024, 12.), (2026, 99.)):          # inches at the Bowl for each inch of the gauge's
        total = 0.
        for k in range(20):
            d = dt.date(w, 12, 1) + p15.D1 * k
            total += .2 * (k % 3)
            prec.append((o.GAUGE["JHRV"], d, f"{total:.1f}"))
            if k:
                bowl.append((d + p15.D1, .2 * (k % 3) * inch))
        prec.append((o.GAUGE["JHRV"], dt.date(w, 7, 1), "50"))
    for name, head, rows in (("backtest/obs/snotel_daily.csv", ["triplet", "date", "prec"], prec), ("backtest/obs/alta_collins_daily.csv", ["date", "new_snow", "new_water"], []), ("rendezvous-bowl/rb_daily.csv", ["date", "bowl_in"], bowl)):
        with open(t / name, "w", newline="") as h:
            csv.writer(h).writerows([head, *rows])
    links = j.link(t)
check(sorted(links) == [2018, 2021, 2024], "this winter is never in the step")
check(np.allclose([v[1] / v[2] for v in links.values()], [15, 18, 12]) and links[2018][0] == 19, "a report goes with the gauge's day before it")
check(np.isclose(j.step(links, 12.5), 15 / 12.5) and np.isclose(j.step(links, 12.5, 2021), 13.5 / 12.5), "the step: the Bowl's inches an inch of water over the chart's, one winter left out")
v = {"chart": np.array([[2., 4.], [6., 6.]]), "water": np.array([[.2, .2], [.5, .5]])}
check(np.isclose(j.snow_ratio([v, v]), 9 / .7), "the chart's own ratio is a ratio of sums over average members")

# ---------- the tilt ----------
g = np.random.default_rng(2)
t, x = g.uniform(-18, -5, 4000), g.gamma(1, 3, 4000)
b, k = j.fit_tilt(1.3 * x * np.exp(-.06 * (t + 11)), x, t)
check(abs(b + .06) < 1e-3, "the tilt is found whatever the level")
check(np.isclose((k * x * np.exp(b * (t + 11))).sum(), x.sum()), "and it leaves the level as it was")
check(abs(j.fit_tilt(x, x, t)[0]) < 1e-6, "no tilt where there is none")
check(np.allclose(j.tilted(np.ones(4), np.array([-40, -20, -4, 5]), -.05), np.exp(-.05 * np.array([-9, -9, 7, 7]))), "flat past the ends")
warm, water = np.array([[-2., 0.], [0., 0.]]), np.array([[.2, 0.], [0., 0.]])
check(np.allclose(j.temperatures(warm, water), [[-10, -10], [j.MID, j.MID]]), "a dry member takes the morning's temperature, a dry morning the middle one")


# ---------- each winter's step and tilt are its own ----------
def fake(seed, places=1):
    r, rows = np.random.default_rng(seed), []
    for w in j.WINTERS:
        for i in range(0, 60, 2):
            now = {f: r.gamma(1, .8, (13, 20)) * r.gamma(1, 1, (13, 1)) for f in j.FAMS}
            temp = {f: np.repeat(r.uniform(-18, -5, (13, 1)), 20, 1) for f in j.FAMS}
            rows.append(("JHRV", dt.date(w, 12, 1) + p15.D1 * i, {"gauge": now, "utah": {f: 1.1 * x for f, x in now.items()}, "bowl": {f: 1.25 * x for f, x in now.items()}}, temp))
    return rows


rows = fake(1)
have = {d + p15.D1 * m: 1. for _, d, *_ in rows for m in range(2, 15)}
a = j.add_tilt(rows, have)
high = {d: y * (50 * ((d.day % 2)) if p15.winter(d) == 2022 else 1) for d, y in have.items()}
b = j.add_tilt(rows, high)
check(a[2022] == b[2022] and a[2021] != b[2021], "a winter's own reports never touch its tilt")
check(np.allclose(np.mean([rows[0][2]["tilt"][f] / rows[0][2]["bowl"][f] for f in j.FAMS], 0)[:, 0], np.mean([b[2020][1] * np.exp(b[2020][0] * (rows[0][3][f][:, 0] - j.MID)) for f in j.FAMS], 0)), "the tilt goes on each member by its own temperature")

held = {x: getattr(j, x) for x in ("forecasts", "utah_level")}, o.water_factors
day = dt.date(2022, 12, 1)
one = lambda ms: {(f, "JHRV", day): {"chart": np.array([[m * 1., m * 1.] for m in ms]), "utah": np.array([[m * 2., m * 2.] for m in ms]), "water": np.full((len(ms), 2), .1), "warm": np.full((len(ms), 2), -1.2)} for f in j.FAMS}  # noqa: E731
j.forecasts, j.utah_level, o.water_factors = lambda _: (one(range(2, 10)), one(range(10, 15))), lambda *_: {("JHRV", f): .4 for f in j.FAMS}, lambda _: {("JHRV", f, 2022): 2. for f in j.FAMS}
(_, _, got, temp), = j.runs(None, None, steps={2022: 1.25})
for x, f in held[0].items():
    setattr(j, x, f)
o.water_factors = held[1]
m = np.arange(2, 15)
check(np.allclose(got["gauge"]["gefs"][:, 0], 2 * m) and np.allclose(got["bowl"]["ecmwf"][:, 0], 2.5 * m) and np.allclose(got["utah"]["gefs"][:, 0], .8 * m) and np.allclose(temp["gefs"], -12), "the three levels, mornings 2 to 14, and the temperature")

# ---------- the windows and the words ----------
w = j.windows(rows, {d: 2. for d in have}, "three mornings, first due 3 to 7")
check(w and all(y == 6 for _, y, _ in w) and all(np.mean([x.mean() for k in ("gauge", "utah", "bowl") for x in s[k].values()]) >= 5 for *_, s in w), "three mornings, picked by the three levels together")
gone = rows[0][1] + p15.D1 * 4
check(all(not d + p15.D1 * 2 <= gone <= d + p15.D1 * 14 for d, *_ in j.windows(rows, {d: y for d, y in have.items() if d != gone}, j.WHOLE)), "a window with a missing report is out")
good, same = dict.fromkeys(j.VIEWS, "Better"), dict.fromkeys(j.VIEWS, "No difference shown")
only = same | {j.WHOLE: "Better"}
check(j.beats(only, (.2, .1), [.04, -.1]) and not j.beats(good | {j.WHOLE: "No difference shown"}, (.2, .1), [0]), "the whole run decides")
check(not j.beats(only | {j.VIEWS[1]: "Worse"}, (.2, .1), [0]) and not j.beats(good, (.1, .1), [0]) and not j.beats(good, (.2, .1), [0, .06]), "no gain if a nearer window is worse, the bottom loses what the top gains, or it misses by over 5% more")
check([j.chart_words(*x)[:12] for x in ((False, True), (True, False), (True, True))] == ["Not shown to", "Better than ", "Use the Bowl"], "the three answers for the chart")
check(np.isclose(j.ends_off({"possible ends": (.16, .07, 30)}), .09), "both ends count")
check(j.keep_tilt({"r_gain": (.01, .1), "closer": 4}) and not j.keep_tilt({"r_gain": (-.01, .1), "closer": 6}) and not j.keep_tilt({"r_gain": (.01, .1), "closer": 3}), "the tilt has to earn its place")
check("not for warm storms: two sets" in j.ask("Use the Bowl's factor", "Switch: as close; not for warm storms"), "a storm kind left out of a switch is said")
check("One set" in j.ask("Use the Bowl's factor", "Switch: closer") and "two sets" not in j.ask("Use the Bowl's factor", "Switch: closer") and "one line" in j.ask("Use the Bowl's factor", "Keep today's start: not settled") and "Utah's level" in j.ask("Not shown to be better than today's", "Switch: closer"), "what the two answers ask for")

# ---------- too low a chart is seen, a right one is left alone ----------
bowls = {}
for k, (_, d, got, _) in enumerate(rows):
    bowls[d + p15.D1 * 6] = float(cl.quantiles([got["bowl"][f][4] for f in j.FAMS], [g.uniform()])[0])
made = j.invent(rows, "bowl", 1, 0)
check(set(made) == set(bowls) and all(y >= 0 for y in made.values()) and made == j.invent(rows, "bowl", 1, 0), "invented reports: one a date, the same twice")
low = {d: 1.1 * y for d, y in have.items()}
_, res, _ = j.judge(rows, low, "bowl", 200)
(g0, _, b0, *_), word, *_ = res[j.WHOLE][1]["gauge"]
check(b0 < g0 and word == "Better", "reports far over a low chart: the higher level reads better")

# ---------- the whole page, on invented forecasts and reports ----------
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    (t / "west-snow").mkdir()
    (t / "rendezvous-bowl").mkdir()
    days = [dt.date(2025, 1, 5) + p15.D1 * i for i in range(4)]
    with gzip.open(t / "west-snow/ec_ratio.csv.gz", "wt") as h:
        csv.writer(h).writerows([("Jackson Hole", (dt.datetime(2025, 1, 4, 12) + dt.timedelta(hours=6 * i)).isoformat(), "nan" if i == 13 else 10 + 10 * (i % 4 == 0)) for i in range(17)])
    with gzip.open(t / "west-snow/resort_water.csv.gz", "wt") as h:
        csv.writer(h).writerows([("resort", "day", "a", "b"), *(("Jackson Hole", d, .3, .6) for d in days), ("Alta", days[0], 9, 9)])
    want = (.3 * 40 / 3 + .6 * 40 / 3) * j.TODAY["European deterministic"] / 6
    a, b, n = j.single(t, dict.fromkeys(days, 6.), 1.2)
    check(n == 3 and np.isclose(a, want) and np.isclose(b, 1.2 * want), "the single run: its two half days at their own ratios; a day with a ratio missing is out")
    truth = {d + p15.D1 * i: y for i in (0, 1) for d, y in j.invent(rows, "bowl", 3 + i, 0).items()}
    with open(t / "rendezvous-bowl/rb_daily.csv", "w", newline="") as h:
        csv.writer(h).writerows([("date", "bowl_in", "raymer_in"), *((d, f"{y:.1f}", f"{1.1 * y:.1f}") for d, y in truth.items())])
    with open(t / "private.csv", "w", newline="") as h:
        csv.writer(h).writerows([("resort", "date", "snow_in", "estimated"), *(("Jackson Hole", d, 77777 if d.day == 9 else f"{y:.0f}", "yes" if d.day == 9 else "no") for d, y in truth.items()), ("Alta", dt.date(2022, 12, 20), 88888, "no")])
    near = {(f, c, d): {"utah": got["utah"][f][:8], "water": got["gauge"][f][:8] / 13, "warm": got["gauge"][f][:8] / 13 * temp[f][:8]} for _, d, got, temp in rows for f in j.FAMS for c in ("JHRV", "JHRV5")}
    was = {(m, x): getattr(m, x) for m, x in ((j, "runs"), (j, "made"), (j, "forecasts"), (j, "utah_level"), (o, "reports"), (o, "nbm"), (o, "DRAWS"))}
    j.runs, j.made = lambda *_, **__: [(c, d, {k: dict(v) for k, v in got.items() if k != "tilt"}, temp) for c, d, got, temp in rows], lambda _: dict.fromkeys((*j.WINTERS, None), 1.25)
    j.forecasts, j.utah_level = lambda _: (near, None), lambda *_: {("JHRV", f): 1. for f in j.FAMS}
    o.reports, o.nbm, o.DRAWS = lambda _: {"JHRV": truth}, lambda _: {("JHRV", d): dict.fromkeys(range(3, 7), 1.) for _, d, *_ in rows}, 200
    page, top = j.score(t, None), j.headline(t, None, t / "private.csv")
    for (m, x), v in was.items():
        setattr(m, x, v)
check(all(w in page for w in ("**The chart:", "**Our call:", "**So:", "## The ranges", "Raymer", "single run", "Beside: Utah's level")) and "nan" not in page, "the whole page is written, with nothing missing in it")
check("nan" not in top and "77777" not in top and "88888" not in top and "one morning" in top.lower(), "the headline page: reported mornings of Jackson only")
print("All checks passed.")
