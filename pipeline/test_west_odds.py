#!/usr/bin/env python3
"""Checks research/west_odds.py (research/PLAN.md section 100) on made-up calls: the frozen curve, the ranges, the marks and the lock on reading."""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "research"), str(ROOT / "pipeline")]
import band_score as bs  # noqa: E402
import west_odds as x  # noqa: E402


def check(ok, what):
    print("ok   " if ok else "FAIL ", what)
    if not ok:
        sys.exit(1)


g = np.random.default_rng(1)
n = 1600
winter = g.choice(x.WINTERS, n)
day = np.array([dt.date(w, 11, 20).toordinal() for w in winter]) + g.integers(0, 130, n)
ml = g.integers(2, 16, n).astype(float)
z = np.zeros(n)
c = x.co.Calls(g.integers(0, 2, n), winter, np.ones(n, int), day, np.ones(n, int), ml, ml, z, np.full((n, 2), np.nan), z)
dr = x.co.redraws(c, 200)

e = x.colorado(c)
i = np.flatnonzero(ml == 4)[0]
check(tuple(e[i]) == (2, 8), "a 4\" number gets Colorado's 2 to 8\"")
check((e[:, 0] >= 1).all() and (e[:, 0] < ml).all() and (ml < e[:, 1]).all(), "every call keeps a band and odds")
check(x.odds(c, e)[i].tolist() == [bs.chance(6, 2, 4, 8), bs.chance(12, 2, 4, 8)], "the odds are method.md's from the range")
check(tuple(x.habit(c, .6, 1.5)[np.flatnonzero(ml == 10)[0]]) == (6, 15), "the narrow habit")

u = g.random(n)
y = np.floor(np.maximum((np.log(u / (1 - u)) - x.CURVE[0] - x.CURVE[1] * np.sqrt(ml)) / x.CURVE[2], 0) ** 2)      # reports drawn from the frozen curve itself
true = c._replace(y=y)
w, where, fails, d, alone = x.verdict(true, e, dr)
check(w == "Use it" and where == "both" and not fails, "when the curve is right, and there are enough calls, it is used")
check(np.abs(x.co.fit(true, "B") - x.CURVE).max() < .35, "taught on those reports, the curve comes back")
flat = x.habit(c, .6, 1.5)
w, *_ = x.verdict(c._replace(y=x.invent(c, flat, g, dr.block)), e, dr)
check(w == "Not shown", "when our habit is right, it isn't")
mixed = np.where(c.place == 0, y, x.invent(c, flat, g, dr.block))
w, where, *_ = x.verdict(c._replace(y=mixed), e, dr)
check((w, where) == ("Use it", "Alta"), "a mountain that loses is left out, and the other passes alone")
check(x.word(["the odds score"]) == "A lean" and x.word(["the winters"]) == "Not shown", "the words")

out = subprocess.run([sys.executable, str(ROOT / "research/west_odds.py"), "read", "a", "b.md"], capture_output=True, text=True)
check(out.returncode != 0 and "--reviewed" in out.stderr, "no read before the review")
print("all checks passed")
