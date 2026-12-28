#!/usr/bin/env python3
"""Checks for the test of Alta against staying in Colorado (research/PLAN.md section 63). Invented data only; no network, no pytest.
Run: python3 pipeline/test_alta_or_home.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import alta_or_home as h  # noqa: E402

D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ---------- the pull ----------
lats, lons = np.arange(42, 36.9, -.25), np.arange(-108, -102.9, .25)
ends = list(range(3, 145, 3)) + list(range(150, 241, 6))
rates = np.zeros((len(ends), 2, len(lats), len(lons)))
rates[ends.index(87), 1] = 25.4 / 3 / 3600                                        # hours 84 to 87: 5 to 8 am three days after the run's date, so the report of morning 4
t = np.full((len(ends) + 1, 2, len(lats), len(lons)), 262.)
calm = {c: np.zeros((len(ends) + 1, 2)) for c in h.HOME}
got = h.run_days("ecmwf", rates, ends, t, [calm], lats, lons)
check({k[0] for k in got} == set(h.HOME) and {k[1] for k in got} == set(range(2, 10)), "five mountains, report mornings 2 to 9")
check(all(np.allclose(got[c, m, "water"], [0, m == 4]) for c in h.HOME for m in range(2, 10)), "an inch after 5 am goes to the next morning's report, member by member")
check(all(np.isclose(got[c, 4, "utah"][1], h.RATIO["ecmwf", c][0] + h.RATIO["ecmwf", c][1] * 262) for c in h.HOME), "each mountain has its own snow ratio")
z = 5500 - 30 * (lats[:, None] - 39) * np.ones(len(lons))                         # heights falling north by 30 m a degree: a west wind
u = 9.80665 * 30 / 111_195 / (2 * 7.292e-5 * np.sin(np.radians(40.5)))
check(np.isclose(h.balanced(z, lats, lons, h.POINT["STORM"]), u, rtol=1e-6), "the wind that balances a tilted height field")

# ---------- the numbers and the odds ----------
n = len(h.WEIGHT)
check(np.isclose(h.WEIGHT.sum(), 1) and np.isclose(h.WEIGHT[:51].sum(), .5), "each ensemble counts half")
x = np.concatenate([np.full(51, 10.), np.full(31, 20.)])
check(10 <= h.middle(x) <= 20 and np.isclose(h.middle(np.full(n, 7.)), 7), "the middle member")
g = np.random.default_rng(0)
a = g.gamma(3, 4, n)
check(np.isclose(h.middle(h.stretched(a, 1.7)), h.middle(a)) and np.allclose(h.stretched(a, 1), a) and np.std(h.stretched(a, 1.7)) > np.std(a) and h.stretched(a, 3).min() >= 0, "pulling the dots apart keeps their middle and never goes under zero")
check(np.isclose(h.odds(np.full(n, 16.), np.full(n, 10.)), 1) and h.odds(np.full(n, 15.), np.full(n, 10.)) == 0 and np.isclose(h.odds(x, np.full(n, 10.)), .5), "the odds are the share of dots at the edge or past it")
check(np.isclose(h.place_in(x, 15), .5) and h.place_in(x, 5) == 0 and h.place_in(x, 25) == 1 and np.isclose(h.place_in(x, 10), .25), "where what fell lies among the dots")
w = np.full(n, 1 / n)
check(np.isclose(h.crps(a, 9., w), np.abs(a - 9).mean() - np.abs(a[:, None] - a).mean() / 2), "the distance from a set of dots to what fell")
gap = g.normal(6, 8, 600)
won = (g.random(600) < 1 / (1 + np.exp(-(gap - 6) / 4))).astype(float)
p = h.by_gap(gap, won, np.array([-10, 6, 22]))
check(p[0] < .1 and abs(p[1] - .5) < .08 and p[2] > .9, "how often Alta won at this gap in other cases")
check(np.isfinite(h.by_gap(np.array([1., 2, 3]), np.ones(3), np.array([2.]))).all(), "and it stays finite when Alta always won")


# ---------- the readings, on storms whose truth is known ----------
def storm(day, wide, z):
    """Alta's and Colorado's dots, and a truth `wide` times as far from their middle."""
    one = lambda mean, q: (x := np.maximum(np.sqrt(mean) + .6 * g.standard_normal(n), 0) ** 2, max(np.sqrt(h.middle(x)) + wide * .6 * q, 0) ** 2)  # noqa: E731
    alta, got = one(g.uniform(6, 30), z[0])
    every = {c: one(g.uniform(4, 14), z[1] * .8 + .6 * g.standard_normal()) for c in h.HOME}
    where = max(h.HOME, key=lambda c: h.middle(every[c][0]))
    return h.Choice(day, 4, h.p15.winter(day), alta, every[where][0], where, got, every[where][1], {c: v[0] for c, v in every.items()}, {c: v[1] for c, v in every.items()})


def older():
    out = []
    for w in h.OLDER:
        for i in range(0, 110, 6):
            a, b = g.uniform(8, 30), g.uniform(4, 14)
            out.append(h.Old(D(w, 12, 11) + h.p15.D1 * i, w, a, b, "STORM", max(a + g.normal(0, 5), 0), max(b + g.normal(0, 3), 0), {}, {}))
    return out


days = [D(s, 12, 1) + h.p15.D1 * i for s in range(2020, 2026) for i in range(120)]
true, wide = ([storm(d, k, g.standard_normal(2)) for d in days] for k in (1, 2))
r1, r2 = (h.read(v, older(), 500) for v in (true, wide))
check(r1["drawn"]["Colorado"]["says"] == "About right" and r2["drawn"]["Colorado"]["says"] == "Too narrow", "honest dots pass, dots half as wide as the truth don't")
check(all(1.5 < v[1] < 2.6 for v in r2["stretch"].values()) and r2["wide"]["Colorado"]["says"] != "Too narrow", "and the stretch learned on other winters mends them")
check(r2["gain"][0] > 0 and r2["says"][1] == "The comparison picks better than always going", "a gap that means something picks better than always going")
t = r2["t"]
q = h.asked(wide)
check(len(t["came"]) == len(q) and all(h.middle(c.alta) >= h.STORM for c in q), "only storms with a foot or more at Alta are asked about")
k = h.picks(t)
check(k["Always go"].all() and (k["Go when Alta's number is that far above home's"] == (t["a"] - t["h"] >= 6)).all(), "the plans")
gone = [c._replace(got_home=None) for c in wide]
check(not h.asked(gone), "a trip with a missing report is left out")
check(h.says_choice(1, (.2, 2), [1, 1]).startswith("The comparison picks better") and h.says_choice(1, (.2, 2), [2, -.1]).startswith("Not shown") and h.says_choice(-1, (-2, -.1), [-1, -1]).startswith("It picks worse"), "the words for the choice")
check(h.says_adds((.01, .2)) == "The dots add something" and h.says_adds((-.1, .2)).startswith("Nothing shown"), "the words for the dots")
text = h.page({m: wide for m in h.FIRSTS}, older(), older())
check(all(w in text for w in ("**1. The dots' spread.**", "**2. The odds", "**3. The choice.**", "without Snowmass", "2025-26")) and "nan" not in text, "the whole results page, on made-up storms")
moved = h.dealt(wide, np.random.default_rng(1))
check(all(c.alta is d.alta for c, d in zip(moved, wide)) and moved[0].got_every != wide[0].got_every and moved[0].got_alta != wide[0].got_alta, "worthless forecasts: every report is dealt out again, Colorado's too")
run = subprocess.run([sys.executable, str(ROOT / "research/alta_or_home.py"), "score", "a", "b", "c"], capture_output=True, text=True)
check(run.returncode != 0 and "--reviewed" in run.stderr, "score refuses without --reviewed")
print("all ok")
