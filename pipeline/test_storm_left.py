#!/usr/bin/env python3
"""Checks for the test of what is left of a falling storm (research/PLAN.md section 52). Invented data only; no network, no pytest. Needs numpy.
Run: python3 pipeline/test_storm_left.py   (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import storm_left as s  # noqa: E402

DAY = dt.date(2023, 1, 10)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def steps(run, inches):
    """A 06z run's 6 h steps: `inches` a report morning, all from 11 am to 5 pm; 9 inches in the hours before the first one, which count for none."""
    start = dt.datetime(run.year, run.month, run.day, 6, tzinfo=s.d.UTC)
    out = {s.d.ds.iso(start + i * s.d.ds.H6): 0.0 for i in range(27)}
    out[s.d.ds.iso(start)] = 9.0
    for k, x in enumerate(inches):
        out[s.d.ds.iso(start + (2 + 4 * k) * s.d.ds.H6)] = x
    return out


def day(n):
    return DAY + s.d.D1 * n


runs = {(day(-1), "JHRV"): steps(day(-1), [0, 2, 5, 3, 0, 0]), (day(0), "JHRV"): steps(day(0), [2, 5, 3, 0, 0, 0]),
        (day(1), "JHRV"): steps(day(1), [6, 4, 0, 0, 0, 0]), (day(2), "JHRV"): steps(day(2), [3, 0, 0, 0, 0, 0])}
cases = s.build(runs)
check([(c["run"], c["n"], c["left"], c["fresh"]) for c in cases] == [(day(0), 1, 2, 10.0), (day(0), 2, 1, 3.0)], "the call is the run before the first report; each later run is read for the mornings left alone")
check(cases[0]["call"] == [2, 5, 3] and cases[0]["days"] == [day(1), day(2), day(3)], "the call's mornings and amounts")
check(not s.build({**runs, (day(-1), "JHRV"): steps(day(-1), [1, 2, 5, 3, 0, 0])}), "a storm already falling the day before has no call here")
check(not s.build({k: v for k, v in runs.items() if k[0] != day(-1)}), "nor one whose run before is missing")
check([c["n"] for c in s.build({k: v for k, v in runs.items() if k[0] != day(1)})] == [2], "a missing run costs its own morning only")

fell = {("JHRV", day(1)): 2, ("JHRV", day(2)): 12, ("JHRV", day(3)): 4}
t = s.Table(cases, fell)
check(list(t.got) == [2, 14] and list(t.left) == [16, 4], "reported so far, and what the mornings left brought")
check(list(t.said[s.BASE]) == [8, 0], "our call less the reports, never under nothing: the Jackson case")
check(list(t.said["fresh"]) == [10, 3] and list(t.said["half and half"]) == [9, 1.5], "the newest run, and half and half")
check(list(t.said["call's own mornings"]) == [8, 3], "what the call had on the mornings left, whatever fell before")
check(np.allclose(t.said["leaned"], [10, 3 * np.sqrt(16 / 9)]), "leaned: by the root of how it has run, 2 inches added to both")
check(np.isclose(s.ways(dict(cases[1]), 100)["leaned"], 4.5) and np.isclose(s.ways(dict(cases[0], call=[30, 5, 3]), 0)["leaned"], 10 / 1.5), "a lean stops at one and a half times, either way")
check(s.reported(cases, {k: 1 for k in list(fell)[:2]}) == [], "a storm with a morning unreported is out")


def made(fresh_off, less_off, n=60):
    """A table whose misses are set by hand: one case a storm, six winters."""
    x = s.Table.__new__(s.Table)
    x.storm, x.winter = np.array([f"{i:03d}" for i in range(n)]), np.array([2020 + i % 6 for i in range(n)])
    x.miss = {s.BASE: np.full(n, less_off), "fresh": np.full(n, fresh_off), **{k: np.full(n, 3.0) for k in s.OTHERS}}
    return x


check(s.pick(made(1.0, 2.0), 500)[0] == "fresh" and len(s.pick(made(1.0, 2.0), 500)[1]) == 4, "fresh closer: it starts the rest, and only then are the other three tried")
check(s.pick(made(4.0, 5.0), 500)[0] in s.OTHERS, "one closer than fresh takes over")
check(s.pick(made(2.0, 1.0), 500)[0] == s.BASE and len(s.pick(made(2.0, 1.0), 500)[1]) == 1, "fresh farther: the call less the reports stands")
check(s.pick(made(1.0, 1.0), 500)[0] == "half and half", "no difference: the middle of the two, and nothing more is tried")
check(s.compare(made(1.0, 2.0, 12), "fresh", s.BASE, s.TAIL, 500)["words"] == "Too thin", "twelve storms are too thin")
x = made(1.0, 2.0)
x.miss["fresh"][np.isin(x.winter, (2020, 2021))] = 2.1
check(s.compare(x, "fresh", s.BASE, s.TAIL, 500)["words"] == "Not settled", "two winters of six the other way: not settled")

check([list(e) for e in s.ends([0, 3, 8], 1.0, 2.0)] == [[0, 1, 5], [2, 7, 14]], "a range's ends, in whole inches and never under nothing")
ml, left, storm = np.full(100, 3.0), np.arange(100) / 10, np.array([f"{i:03d}" for i in range(100)])
down, up = s.widths(ml, left, storm)
under, over = s.outside(ml, left, storm, down, up)
check(under <= 0.1 and over <= 0.1 and s.outside(ml, left, storm, down, round(up - 0.1, 1))[1] > 0.1, "the smallest widths that leave a tenth or less outside")

try:
    s.main(["score", ".", ".", ".", "."])
except SystemExit as e:
    check("refused" in str(e), "score refuses before the rules are reviewed")
