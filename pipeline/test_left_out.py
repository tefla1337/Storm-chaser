#!/usr/bin/env python3
"""Checks for the findings tested as they would go live (research/PLAN.md section 94). Invented data only; no network, no pytest.
Run: python3 pipeline/test_left_out.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import big_odds as bo  # noqa: E402
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import left_out as x  # noqa: E402

D1 = dt.timedelta(1)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# one run, European 2" and American 1" every morning, reports 3" on all but one
d = dt.date(2024, 1, 10)
keys = [("STORM", d, d + D1 * m) for m in range(3, 10)] + [("HIGH", d, d + D1 * m) for m in range(3, 10)]
num = far.Numbers(dict.fromkeys(keys, 1.5), dict.fromkeys(keys, 2.), dict.fromkeys(keys, 1.), {}, {})
have = {c: {} for c in cm.PLACES} | {"STORM": {d + D1 * m: 3. for m in range(3, 10) if m != 9}, "HIGH": {d + D1 * m: 3. for m in range(3, 10)}}
t = x.totals(num, have, {("STORM", d): np.arange(1., 11)})
check(set(t.place) == {0}, "Highlands, which borrows Snowmass's number, is left out")
check(sorted(zip(t.n, t.lead)) == [(2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (3, 3), (3, 4), (3, 5), (3, 6)], "windows of 2 and 3 mornings, none with a report missing")
i = int(np.flatnonzero((t.n == 3) & (t.lead == 4))[0])
check((t.e[i], t.g[i], t.y[i], t.s[i]) == (6, 3, 9, 4 + 5 + 6), "families, report and single run add up the same mornings")
check(np.isnan(x.totals(num, have).s).all(), "no single run: not a number, never 0")
late = dt.date(2026, 12, 1)
k2 = [("STORM", late, late + D1 * m) for m in range(3, 10)]
check(len(cm.PLACES) and x.totals(far.Numbers({}, dict.fromkeys(keys + k2, 2.), dict.fromkeys(keys + k2, 1.), {}, {}), {**have, "STORM": have["STORM"] | {k[2]: 1. for k in k2}}).winter.max() == 2023, "this winter is never opened")

# part 1's marks on invented snow
g = np.random.default_rng(3)
n = 3000
day = np.sort(g.integers(0, 150, n)) + np.array([dt.date(y, 11, 20).toordinal() for y in np.repeat(range(2020, 2026), n // 6)])
base, off = g.gamma(3, 3, n), g.normal(0, .5, n)
q = x.Totals(g.integers(0, 5, n), np.repeat(range(2020, 2026), n // 6), g.integers(3, 9, n), day, np.full(n, 2), base * np.exp(off), base * np.exp(-off), base, np.full(n, np.nan))
dr = x.redraws(q, 500)
said = lambda y: x.word(*x.european(q._replace(y=y), dr))  # noqa: E731
check(said(x.weigh(q, .5) * np.exp(g.normal(0, .2, n))) == "The middle stays", "the truth in the middle: the middle stays")
check(said(q.e * np.exp(g.normal(0, .2, n))) == "Give the European more", "the truth at the European: more weight")
check(said(q.g * np.exp(g.normal(0, .2, n))) == "The middle stays", "the truth at the American: the middle stays")
low = q._replace(e=base * .6, g=base * 1.4 * np.exp(g.normal(0, .05, n)), y=base * .8 * np.exp(g.normal(0, .3, n)))
check("the miss with levels evened" in x.european(low, dr)[0] or x.european(low, dr)[1]["level"] > x.european(low, dr)[1]["change"], "a family that is only lower gains less once levels are evened")
check(x.word(["the miss"], {}) == "A lean to the European" and x.word(["the miss", "too small to show"], {}) == x.word(["too small to show"], {}) == x.word(["the miss", "the winters"], {}) == "The middle stays", "a lean fails on its range alone")
tiny = q._replace(e=q.g * 1.01)
check("too small to show" in x.european(tiny._replace(y=tiny.e * np.exp(g.normal(0, .3, n))), dr)[0], "a gain under 1% isn't shown")
check(abs(np.median(q.y / x.evened(q.y * 1.3, q)) - 1) < .02, "evening takes a level out")
e, m = np.array([10., 6, 5.9, 3]), np.array([5., 4, 2, 9])
check(list(x.split(q._replace(e=e, g=m))) == [True, False, False, True], "a split: 1.5 times and 4 inches, either way round")

# part 2
s = q._replace(lead=np.full(n, 4), winter=np.where(np.arange(n) < n // 2, 2024, 2025), day=np.sort(g.integers(0, 150, n)) + np.where(np.arange(n) < n // 2, dt.date(2024, 11, 20).toordinal(), dt.date(2025, 11, 20).toordinal()))
s = s._replace(s=x.weigh(s, .5) * 2 + 2)
r, wide = x.beside(s)
check(not (wide & ~r).any() and wide.any() and (s.s[wide] >= x.weigh(s, .5)[wide] + 4).all(), "far over: 1.5 times and 4 inches up, among those that count")
check(not x.beside(s._replace(s=np.full(n, np.nan)))[0].any() and not x.beside(s._replace(lead=np.full(n, 7)))[0].any(), "no single run, or first due past 6 mornings: not in")
dr = x.redraws(s, 500)
check(not x.single(s._replace(y=s.s * np.exp(g.normal(0, .2, n))), dr, wide)[0], "the single run was right: a reason to go up")
check(x.single(s._replace(y=x.weigh(s, .5) * np.exp(g.normal(0, .2, n))), dr, wide)[0], "our start was right: not a reason")

# part 3
call = lambda i, warm, now, y, season: bo.Call("JHRV", dt.date(season, 12, 1) + D1 * (i % 100), 5, 2, season, warm, now, now, now, y)  # noqa: E731
check(abs(x.tilt(call(0, -13., 10., 0, 2021)) - 10 * np.exp(.06)) < 1e-9 and x.tilt(call(0, -11., 10., 0, 2021)) == 10 and x.tilt(call(0, np.nan, 10., 0, 2021)) == 10, "3% a degree from -11 C, and nothing without a temperature")


def made(seasons, lean):
    out = []
    for y in seasons:
        for i in range(150):
            w, now = g.normal(-10.5, 3), 6 + g.gamma(2, 3)
            out.append(call(i, w, now, float(now * bo.lean(w, lean) * np.exp(g.normal(0, .35))), y))
    return out


check(not x.leaned({"older": made(range(2004, 2019), -.07), "recent": made(range(2020, 2026), -.07)}, 1000)[0], "a strong lean in the reports passes")
check(x.leaned({"older": made(range(2004, 2019), 0), "recent": made(range(2020, 2026), 0)}, 1000)[0], "no lean in the reports doesn't")
check("the odds score, older winters" in x.leaned({"older": made(range(2004, 2019), .06), "recent": made(range(2020, 2026), -.09)}, 1000)[0], "the older winters can stop it")
check(x.words(np.array([4., 4, 4, 4]), np.array([1., 4, 6, 9]), np.ones(4, bool)) == ["50%", "50%", "25%", "1.25"], "shares above, half again and under half")
p = subprocess.run([sys.executable, str(ROOT / "research/left_out.py"), "read", "a", "b", "c"], capture_output=True, text=True)
check(p.returncode and "--reviewed" in p.stderr, "no read without the flag")
print("all good")
