#!/usr/bin/env python3
"""Checks for the test of the 15-day chart at Utah's level (research/PLAN.md section 42). Invented data only; no network, no pytest.
Run: python3 pipeline/test_chart_level.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import chart_level as k  # noqa: E402
import our_start as o  # noqa: E402

F = tuple(o.FAMS)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the move to Utah's level ----------
g = np.random.default_rng(1)
chart = g.gamma(2, 1, (13, 40))
utah = chart[:8].mean(1) * np.linspace(.5, .9, 8)
low = k.at_utahs(chart, utah)
check(np.allclose(low[:8].mean(1), utah), "each morning's average becomes Utah's")
check(np.allclose(low[8:] / chart[8:], utah.sum() / chart[:8].mean(1).sum()), "past Utah's last morning, the two totals' ratio")
check(np.allclose(low[3] / chart[3], low[3, 0] / chart[3, 0]), "members keep their spread around the average")
dry = chart.copy()
dry[2] = .01
utah[2] = .5
check(np.allclose(k.at_utahs(dry, utah)[2], .01 * utah.sum() / dry[:8].mean(1).sum()), "a morning with next to nothing doesn't set its own ratio")
check(np.ptp(k.at_utahs(chart, utah, False) / chart) < 1e-9 and np.allclose(k.at_utahs(chart * 0, utah * 0), 0), "one ratio for the whole run; and a dry run stays dry")

# ---------- from the two pulls to the two levels ----------
held = {x: getattr(o, x) for x in ("load", "utah_level", "water_factors")}
day = dt.date(2022, 12, 1)
asked = []


def load(data, winters, folder="our-start", mornings=o.MORNINGS, **_):
    asked.append((folder, list(mornings)))
    size = {"ecmwf": 1., "gefs": 3.}
    return {(f, c, day): {w: np.array([[m * size[f] * x] * 2 for m in mornings]) for w, x in (("chart", 1), ("utah", 2))} for f in F for c in o.START}


o.load, o.utah_level = load, lambda *_: ({(c, f): {"ecmwf": .4, "gefs": .3}[f] for c in o.PLACES for f in F}, [])
o.water_factors = lambda _: {(c, f, s): {"ecmwf": 2., "gefs": 5.}[f] if s == 2022 else 99. for c in o.PLACES for f in F for s in range(2020, 2026)}
made = {c: got for c, _, got in k.runs(None, None)}
for x, v in held.items():
    setattr(o, x, v)
check(asked == [("our-start", list(range(2, 10))), ("our-start/far", list(range(10, 15)))], "mornings 2 to 9 from one pull, 10 to 14 from the other")
check(np.allclose(made["JHRV"]["gauge"]["gefs"][:, 0], 15 * np.arange(2, 15)) and np.allclose(made["CLN"]["gauge"]["ecmwf"][[0, 1, 5, 8, 12], 0], 2 * np.array([2, 3, 7, 10, 14]) * np.array([1, 1, .85 / .9, .85 / .9, .85 / .9])),
      "the gauge's level: the winter's own factor, and Alta's 10% remade past hour 84, to the last morning")
check(np.allclose(made["CLN"]["utah"]["ecmwf"][:8, 0], .8 * np.arange(2, 10)) and np.allclose(made["CLN"]["utah"]["gefs"][:8, 0], 1.8 * np.arange(2, 10)) and np.allclose(made["JHRV"]["utah"]["gefs"][8:, 0], 1.8 * np.arange(10, 15)), "Utah's level: its own lines, each model's own, and on from them")

# ---------- the ranges ----------
check(np.allclose(k.quantiles([np.arange(1, 11.)], (.1, .25, .75, .9)), [1, 3, 8, 9]), "the ranges end on members, as the app's do")
check(k.quantiles([np.zeros(10), np.full(1000, 9.)], (.5, .51)).tolist() == [0, 9], "both ensembles weigh the same, whatever their size")

# ---------- windows ----------
d = dt.date(2023, 12, 1)
one = np.arange(2, 15.)[:, None] * np.ones((1, 3))                                # morning m brings m inches in every member
rows = [("CLN", d, {"gauge": {f: one for f in F}, "utah": {f: one / 2 for f in F}, "one": {f: one / 2 for f in F}})]
have = {d + dt.timedelta(days=m): 10. * m for m in range(2, 15)}
whole, late, near = (k.windows(rows, have, "CLN", v) for v in list(k.VIEWS)[:3])
check(len(whole) == 1 and whole[0][1] == 10 * sum(range(2, 15)) and np.allclose(whole[0][2]["gauge"]["gefs"], sum(range(2, 15))), "the whole run is mornings 2 to 14, chart and report alike")
check([w[1] for w in late] == [330, 360, 390] and np.allclose([w[2]["utah"]["ecmwf"][0] for w in late], [16.5, 18, 19.5]), "three mornings from the 10th, 11th and 12th on")
check([w[1] for w in near] == [30 * (m + 1) for m in range(3, 8)], "and from the 3rd to the 7th")
check(len(k.windows([("CLN", d, {x: {f: one * y for f in F} for x, y in (("gauge", 3 / 9), ("utah", 1 / 9), ("one", 9))})], have, "CLN", "three mornings, first due 3 to 7")) == 1, "only where the two levels average 5 inches")
del have[d + dt.timedelta(days=11)]
check(not k.windows(rows, have, "CLN", k.MAIN[0]) and len(k.windows(rows, have, "CLN", k.MAIN[1])) == 1 and not k.windows(rows, have, "JHRV", k.MAIN[0]), "a missing report drops the windows that need it, and places stay apart")

# ---------- the reading ----------
check(k.verdict(.06, (.01, .1)) == "Worse" and k.verdict(.06, (-.01, .1)) == k.verdict(.04, (.01, .1)) == "No difference shown" and k.verdict(-.06, (-.1, -.01)) == "Better", "five points and a clear range")
days = [dt.date(s, 11, 14) + dt.timedelta(days=i) for s in range(2020, 2026) for i in range(130)]
ws = []
for x in days:
    m = g.lognormal(2, .5, (2, 50))
    ws.append((x, float(g.lognormal(2, .5)), {"gauge": dict(zip(F, m)), "utah": dict(zip(F, m * .5))}))
dr = k.p15.Draws(days, n=500, seed=1)
a, b = k.read(ws, "gauge"), k.read(ws, "utah")
h0, r0, h1, r1, c, r = k.change(a, b, "possible", dr)
check(abs(h0 - .1) < .04 and h1 > .3 and abs(a["possible"].mean() - .8) < .05 and k.verdict(c, r) == "Worse", "reports like the gauge's members: 1 in 10 over the top of its range, far more over one at half the level")
check(k.verdict(*k.change(b, a, "possible", dr)[4:]) == "Better" and a["likely"].mean() < a["possible"].mean(), "and the other way round")
edge = [(days[0], 3., {x: {f: np.array([3.4] * 5 + [8.6] * 5) for f in F} for x in ("gauge", "utah")})]
check(k.read(edge, "gauge")["possible"][0] and not k.read([(days[0], 2.9, edge[0][2])], "gauge")["possible"][0] and k.read([(days[0], 9., edge[0][2])], "gauge")["possible"][0], "ends are the whole inches the page shows, and count as inside")
check(not k.read([(days[0], 9., edge[0][2])], "gauge")["possible over"][0] and k.read([(days[0], 10., edge[0][2])], "gauge")["possible over"][0], "a report on the top end isn't over it")
check(a["likely ends"][0] + a["likely"].mean() + a["likely ends"][1] > .999 and a["possible ends"][2] > a["likely ends"][2] and abs(a["total"] - 1) < .1 and abs(b["total"] - .5) < .05, "under, inside and over add up")
held = o.reports, k.runs
o.reports, k.runs = lambda _: {c: {x + dt.timedelta(days=m): 1. * m for x in days for m in range(2, 20)} for c in o.PLACES}, lambda *_: [(c, x, rows[0][2]) for c in o.PLACES for x in days[::5]]
text = k.score(None, None, n=50)
o.reports, k.runs = held
check(text.count("| possible |") == 10 and "of 10%" in text and "of 25%" in text and "## Jackson" in text, "the page, start to finish")
print("all ok")
