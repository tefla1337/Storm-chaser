#!/usr/bin/env python3
"""Checks for the grade of Colorado's odds (research/PLAN.md section 99). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_odds.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "research"), str(ROOT / "pipeline")]
import band_score as bs  # noqa: E402
import colorado_odds as x  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


g = np.random.default_rng(5)
n = 6000
winter = np.repeat(np.arange(2020, 2026), n // 6)
day = np.array([dt.date(y, 11, 20).toordinal() for y in winter]) + g.integers(0, 140, n)
f = 3 + g.gamma(2, 2.5, n)
c = x.Calls(g.integers(0, 5, n), winter, g.integers(3, 9, n), day, np.full(n, 2), f, x.whole(f), np.full(n, .5), np.zeros((n, 2)), np.zeros(n))

# today's odds are the brief's own
p, e = x.todays(c, x.LINES["A"])
i = int(np.flatnonzero((c.ml == 9) & (c.lead == 5))[0])
low, high = (bs.half_up(9 * s) for s in bs.start_shares(9, 5))
check(tuple(e[i]) == (low, high) and [p[i, 0], p[i, 1]] == [bs.chance(6, low, 9, high), bs.chance(12, low, 9, high)], "a 9\" total 5 mornings out gets the card's range and method.md's odds")
check(x.shares(4, 5) == bs.start_shares(6, 5) and x.shares(9, 3) == x.HABIT[3] and x.shares(9, 1) == x.HABIT[1], "under 6\" the card's 6\" shares, nearer our habit")
check(p.min() >= .05 and p.max() <= .95 and np.allclose(p * 20, np.round(p * 20)), "odds in steps of 5%, held to 5 to 95%")

# the learned odds find a known truth
y = x.whole(np.maximum(np.sqrt(c.ml * 1.3) + .6 * g.logistic(size=n) * .6, 0) ** 2)
t = c._replace(y=y)
q, r = x.learned(t, x.LINES["A"], "A")
came = x.came(t, x.LINES["A"])
check(np.abs((came - q).mean(0)).max() < .02, "learned odds say as often as it comes")
over, under = (t.y > r[:, 1]).mean(), (t.y < r[:, 0]).mean()
check(.06 < over < .13 and .06 < under < .14, "about a tenth of reports past each end of the learned range")
dr = x.redraws(t, 300)
fails, v = x.judge(q, p, t, x.LINES["A"], dr)
check(x.word(fails) == "Use the learned odds" and v["gain"] > x.GAIN, "snow far over the number: the learned odds win")
check(x.honest(p[:, 0], came[:, 0], t, dr)[0] == "Too low", "and today's odds read too low")
check(x.word(x.judge(p, p, t, x.LINES["A"], dr)[0]) == "Today's odds stay", "the same odds twice: nothing changes")
check(x.word(x.judge(p, q, t, x.LINES["A"], dr)[0]) == "Today's odds stay", "worse odds never win")
check(x.word(["the odds score"]) == "A lean to the learned odds" and x.word(["the odds score", "the winters"]) == "Today's odds stay", "a lean fails on its range alone")

# a winter never teaches its own odds
w = winter == 2023
z = t._replace(y=np.where(w, 0, t.y))
check(np.array_equal(x.learned(z, x.LINES["A"], "A")[0][w], q[w]) and not np.array_equal(x.learned(z, x.LINES["A"], "A")[0][~w], q[~w]), "changing a winter's reports leaves its own odds alone and moves the others'")
b = x.fit(t, "A")
k = x.chances(t, b, (3., 6., 12., 24.), "A", shown=False)
check((np.diff(k, axis=1) < 0).all(), "a higher line is never likelier")
check(len(x.fit(t._replace(lead=np.ones(n, int)), "B")) == 3, "the next morning's odds leave the mountain out")

# honest, the range, the score
half = np.full(n, .5)
coin = (g.random(n) < .5).astype(float)
check(x.honest(half, coin, t, dr)[0] == "Honest" and x.honest(half, (g.random(n) < .4).astype(float), t, dr)[0] == "Too high", "a fair coin at 50% is honest, a 40% one is said too high")
floor = np.where(np.arange(n) % 5 == 0, .5, .05)
hidden = (g.random(n) < np.where(floor > .1, .68, .05)).astype(float)
check(x.honest(floor, hidden, t, dr)[0] != "Too low" and x.said_right(floor, hidden, t, dr) == "Too low", "a fault above the 5% floor isn't hidden by the calls at it")
check(x.said_right(half, coin, t, dr) == "Honest", "honest on every call and above the floor: honest")
one = x.some(t, np.arange(3))._replace(ml=np.array([10., 10, 10]), y=np.array([10., 22, 3]))
check(np.allclose(x.cost(one, np.array([[5., 20]] * 3)), [1.5, 1.5 + 2, 1.5 + 2]), "the range score: its width, plus ten times the miss, over the most likely")
m = x.carded(t, "A")
check(not m[(t.lead == 3) | (t.ml < 6)].any() and m[(t.lead > 3) & (t.ml >= 6)].all(), "the range is graded where the card gives it")
check(x.judge_range(e, e, t, dr, m)[0] != [] and x.judge_range(r, e, t, dr, m)[1] > 0, "the same range changes nothing; the learned one scores better here")
lo, ml, hi = 4, 9, 16
one = x.some(t, np.arange(2))._replace(ml=np.array([9., 3]))
check(x.through(one, np.array([[lo, hi], [0., 8]]), (6., 12.)).tolist() == [[bs.chance(6, lo, ml, hi), bs.chance(12, lo, ml, hi)], [bs.chance(6, 1, 3, 8), bs.chance(12, 1, 3, 8)]], "the lighter way: section 4's odds from the range, a low of 0 held to 1\"")

out = subprocess.run([sys.executable, str(ROOT / "research/colorado_odds.py"), "read", "a", "b", "c.md"], capture_output=True, text=True)
check(out.returncode != 0 and "--reviewed" in out.stderr, "no read before the review")
print("all checks passed")
