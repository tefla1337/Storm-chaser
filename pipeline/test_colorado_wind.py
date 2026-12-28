#!/usr/bin/env python3
"""Checks for research/colorado_wind.py on invented winds and reports. No network. Run from anywhere: python3 pipeline/test_colorado_wind.py   (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_misses as cm  # noqa: E402
import colorado_wind as w  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


run = dt.date(2024, 1, 10)
runs = {run: {36, 42, 48, 60, 72, 84}}
check(w.day_of(runs, run, dt.date(2024, 1, 12)) == (run, [36, 42, 48, 60]) and w.day_of(runs, dt.date(2024, 1, 11), dt.date(2024, 1, 13)) == (run, [60, 72, 84]) and w.day_of(runs, dt.date(2024, 1, 12), dt.date(2024, 1, 14)) is None,
      "a report's hours come from the run of the issue date or the day before it, never an older one")
g, n = np.random.default_rng(4), 400
rs = cm.Rows(np.ones(n, int), np.repeat([2020, 2021, 2022, 2023], n // 4), np.full(n, 2), np.array([run.toordinal() + 2] * n), np.full(n, 4.), np.full(n, 4.), np.zeros(n), g.normal(0, 5, n), g.normal(0, 5, n))
saved = {(run, h): (-10., 0.) for h in (36, 42, 48, 60)}
check(np.allclose(w.average(saved, runs, rs), 90) and np.isnan(w.average({k: v for k, v in saved.items() if k[1] != 48}, runs, rs)).all(), "a wind toward the west is an east wind; a missing hour leaves the day out")
saved[run, 36], saved[run, 60] = (10., 0.), (10., 0.)
check(np.allclose(w.average(saved, runs, rs), 90), "hours weigh by the time they span, as in the test: 3, 6, 9 and 6 of the 24")
mean = np.where(np.arange(n) % 2, 90., 270.)
mean[0] = np.nan
k, one = w.kinds(rs, mean), w.is_east(cm.bearing(rs.u, rs.v))
check(k[0] == -1 and set(k[1:]) == {0, 1, 2, 3} and ((k == 0) == (one & (mean == 90)))[1:].all() and ((k == 1) == (one & (mean == 270)))[1:].all(), "the four kinds of morning")
check(w.is_east(np.array([349.9, 350, 0, 179.9, 180])).tolist() == [False, True, True, True, False], "the east side's edges are the test's")
rs = rs._replace(day=np.arange(n) * 3 + run.toordinal(), r=np.where(k == 1, 2., 4.))
L = [x for x in w.lines(rs, k, w.KINDS, cm.redraws(rs, 50)) if x.startswith("| only the control") or x.startswith("| neither")]
check("| 0.50 | 2.00, 0.00\"" in L[0] and L[0].count("-100%") == 5 and "| 1.00 | 0.00, 2.00\"" in L[1], "half is a perfect fix where half fell, and a miss where all of it did")
check("too few" in w.lines(rs, np.full(n, 9), ["none"], cm.redraws(rs, 10))[-1], "a kind with under five mornings says too few")
few = cm.Rows(*(np.array(x) for x in ([1] * 5, [2023] * 5, [3, 4, 3, 3, 3], [738900, 738900, 738902, 738905, 738906], [4., 6., 5., 2., 2.], [1., 1., 2., 3., 9.], [0.] * 5, [0.] * 5, [0.] * 5)))
x = w.spells(few, np.array([True] * 4 + [False]))
check("3 mornings in 2 spells" in x and "fell in 1, half to all of it in 0, more in 1" in x and "The biggest numbers: Jan 15 2024 to Jan 17 2024; Jan 20 2024" in x.replace("  ", " "), "spells: a day's forecasts are averaged, days two apart are one storm, three are two")
r = subprocess.run([sys.executable, str(ROOT / "research/colorado_wind.py"), "read", "a", "b", "c", "d.md"], capture_output=True, text=True)
check(r.returncode != 0 and "--reviewed" in r.stderr, "read refuses without --reviewed")
print("all good")
