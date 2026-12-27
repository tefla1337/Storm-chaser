#!/usr/bin/env python3
"""Checks for the test of Colorado on the 15-day chart (research/PLAN.md section 65). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_chart.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_chart as h  # noqa: E402

D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the pull ----------
lats, lons = np.arange(42, 36.9, -.25), np.arange(-108, -102.9, .25)
ends = list(range(3, 145, 3)) + list(range(150, 361, 6))
at = lambda q: (int(np.flatnonzero(np.isclose(lats, q[0]))[0]), int(np.flatnonzero(np.isclose(lons, q[1]))[0]))  # noqa: E731
rates = np.zeros((len(ends), 2, len(lats), len(lons)))
i, j = at(h.CELL["CABTP"]["ecmwf"])
rates[ends.index(258), 1, i, j] = 25.4 / 6 / 3600                                 # hours 252 to 258, in one cell only: the first six hours of report morning 11
t = np.full((len(ends) + 1, 2, len(lats), len(lons)), 262.)
calm = {c: np.zeros((len(ends) + 1, 2)) for c in h.HOME}
got = h.run_days("ecmwf", rates, ends, t, [calm], lats, lons)
check({k[0] for k in got} == set(h.HOME) and {k[1] for k in got} == set(range(2, 15)), "five mountains, report mornings 2 to 14")
check(all(np.allclose(got["CABTP", m, "water"], [0, m == 11]) for m in h.MORNINGS), "an inch in the chart's cell goes to its own member and morning")
a, b = h.ah.RATIO["ecmwf", "CABTP"][:2]
check(np.allclose(got["CABTP", 11, "snow"], [0, a + b * 262]) and 0 < got["CABTP", 11, "around"][1] < got["CABTP", 11, "snow"][1], "its snow is that water at the mountain's own ratio, and the four points hold only their share of one cell")
check(np.allclose(got["STORM", 11, "water"], 0), "and no other mountain gets it")
check(all(f in v for v in h.CELL.values() for f in h.o.FAMS), "a cell for each mountain and ensemble")

# ---------- invented winters whose truth is known ----------
g = np.random.default_rng(3)
runs = [D(s, 11, 14) + h.p15.D1 * k for s in h.SIX for k in range(140)]


def world(know, factor=2., far=1.):
    """Forecasts and reports: a daily truth with spells of snow, forecast at 1/factor, `know` of it seen in advance; the mornings past 9 at `far` times the level."""
    truth = {}
    for s in h.SIX:
        wet = np.repeat(g.random(40) < .4, 5)[:170]
        for k in range(170):
            truth[D(s, 11, 14) + h.p15.D1 * k] = float(g.gamma(1.2, 4) if wet[k] else g.gamma(.3, 1))
    usual = np.mean(list(truth.values()))
    fc, have = {}, {c: truth for c in h.HOME}
    for d in runs:
        mid = np.array([know * truth.get(d + h.p15.D1 * m, usual) + (1 - know) * usual for m in h.MORNINGS]) / factor * np.where(np.array(h.MORNINGS) >= 10, far, 1)
        for f in h.o.FAMS:
            x = np.maximum(mid[:, None] * g.gamma(4, .25, (13, h.p15.MEMBERS[f])), 0)
            for c in h.HOME:
                fc[f, c, d] = x
    return fc, have


fc, have = world(.6)
k = h.factors(fc, have)
check(all(abs(v - 2) < .25 for v in k.values()), "the factor comes back")
s0 = {c: {d: y * (9 if h.p15.winter(d) == 2021 else 1) for d, y in v.items()} for c, v in have.items()}
k2 = h.factors(fc, s0)
check(all(np.isclose(k2[f, c, 2021], k[f, c, 2021]) for f in h.o.FAMS for c in h.HOME) and np.isclose(k2["ecmwf", "STORM", 2024], k["ecmwf", "STORM", 2024]) and k2["gefs", "STORM", 2024] > 1.5 * k["gefs", "STORM", 2024],
      "a winter never sets its own factor, and the European learns only from its own era")
r, five, form = h.readings(h.rows(fc, k), have, 400)
check(all(v["word"].startswith("Show it") and v["factor"] == "Holds" for v in r.values()), "forecasts that know something are shown, and one factor does")
check(form == "a number a morning" and five[h.MAIN][1][0] > 0, "morning by morning too")
check(abs(r["STORM"]["views"][h.MAIN]["level"][0] - 1) < .1, "and they are right on average")
fc, have = world(0)
r, five, form = h.readings(h.rows(fc, h.factors(fc, have)), have, 400)
check(all(v["word"] == "Leave it out" for v in r.values()), "forecasts that know only the average are left out")
check(form == "one total for the days past NBM", "and no number goes on a morning")
fc, have = world(.6)
have["STORM"] = {d + dt.timedelta(days=60): y for d, y in have["STORM"].items()}
r, five, form = h.readings(h.rows(fc, h.factors(fc, have)), have, 400)
check(r["STORM"]["word"] == "Leave it out" and r["CABTP"]["word"].startswith("Show it"), "one mountain whose forecasts know nothing is left out while the rest are shown")
fc, have = world(.6, far=.6)
r, five, form = h.readings(h.rows(fc, h.factors(fc, have)), have, 400)
check(all(v["factor"] == "Needs its own" and v["word"] == "Leave it out" for v in r.values()), "and so is a mountain whose later mornings run at another level")

ws = h.windows(h.rows(fc, h.factors(fc, have)), have, "STORM", h.MAIN)
check(np.allclose(h.possible(ws)[:, ::50], np.array([h.cl.quantiles([v[i] for v in ws.sets], (.1, .9)) for i in range(0, len(ws.y), 50)]).T), "the possible range is the app's")

# ---------- words ----------
check(h.says_top(.12, (.08, .17)) == "Holds" and h.says_top(.18, (.12, .25)) == "Runs short" and h.says_top(.17, (.09, .25)) == "Not settled", "the top of the range")
check(h.says_worth((.01, .2)) == "Better than the usual" and h.says_worth((-.1, .2)) == "Not shown better than the usual" and h.says_worth((-.2, -.1)) == "Worse than the usual" and h.says_worth((.01, .2), -.01) == "Not shown better than the usual", "against the usual: the five together, then the mountain itself")
check(h.says(dict(worth="Better than the usual", factor="Not settled", top="Runs short")) == "Show it, and say the range is narrow", "a narrow range is shown and said")

# ---------- the usual, and gaps ----------
days = {D(s, 11, 1) + h.p15.D1 * i: float(s - 2019) for s in h.SIX for i in range(150)}
u = h.Usual(days)
check(np.isclose(u.usual(D(2020, 12, 20), 10, 12), 3 * np.mean([2, 3, 4, 5, 6])), "the usual for a date leaves its own winter out")
gone = {d: v for d, v in days.items() if d != D(2021, 1, 10)}
fc = {(f, "STORM", D(2020, 12, 31)): np.ones((13, h.p15.MEMBERS[f])) for f in h.o.FAMS}
rs = [h.Row("STORM", D(2020, 12, 31), 2020, {f: fc[f, "STORM", D(2020, 12, 31)] for f in h.o.FAMS})]
ws = h.windows(rs, {"STORM": gone}, "STORM", h.MAIN)
check(ws.first.tolist() == [11, 12] and np.allclose(ws.sets[0], 3) and (ws.y == 3).all() and np.allclose(ws.usual, 3 * np.mean([2, 3, 4, 5, 6])), "a window with a missing morning is left out")

# ---------- the invented reports of `tries`, and the page ----------
fc, _ = world(.6)
inv, null = (h.invented(fc, np.random.default_rng(1), v) for v in ((), tuple(h.HOME)))
check(set(inv) == set(h.HOME) and 700 < len(inv["STORM"]) < 900 and inv["STORM"] == inv["CABTP"], "invented snow is a member's, the same member at every mountain")
check(sorted(inv["STORM"].values())[-20:] == sorted(null["STORM"].values())[-20:] and any(inv["STORM"].get(d) != v for d, v in null["STORM"].items()), "and the empty forecasts get another winter's")
fc, have = world(.6)
p = h.page(fc, have, "inches of snow")
check(p.count("| **Show it") == 5 and "nan" not in p, "the page prints")
q = h.page(fc, have, "inches of water", words=False)
check(not any(w in q for w in ("Show it", "Leave it", "Better", "Worse", "Not shown", "Holds", "Runs short", "Not settled", "a number a morning", "one total")), "and says no word at the gauges")
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "r.csv"
    with open(f, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerows([["resort", "date", "snow_in", "estimated"], ["Steamboat", "2021-01-01", "7", "no"], ["Steamboat", "2021-01-02", "9", "yes"], ["Vail", "2021-01-01", "3", "no"], ["Winter Park", "2021-01-01", "", "no"]])
    check(h.reports(f)["STORM"] == {D(2021, 1, 1): 7.0} and not h.reports(f)["CABTP"], "estimated, empty and other resorts' rows stay out")
no = subprocess.run([sys.executable, str(ROOT / "research/colorado_chart.py"), "score", "a", "b", "c"], capture_output=True, text=True)
check(no.returncode != 0 and "Usage" in no.stderr, "score refuses without --reviewed")
print("all good")
