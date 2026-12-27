#!/usr/bin/env python3
"""Tests of research/past_storms.py on made-up storms. Run: python3 pipeline/test_past_storms.py"""
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import past_storms as s  # noqa: E402

D = dt.date
nz, nx = len(s.LATS), len(s.LONS)


def run(water, t=-6., u=0., v=10., tilt=0., lift=0.):
    """A run the same in five members: inches of water on each of the four mornings, a map that slopes by `tilt`."""
    p = np.repeat(np.array(water, float) / 4 * 25.4, 4)[None, :, None] * np.ones((5, 16, 5))
    full = lambda x: np.full((5, 9, 5), float(x))          # noqa: E731
    return {"p": p, "t": full(t), "u": full(u), "v": full(v), "z": np.tile(5500 + lift + tilt * np.arange(nx) * 10., (5, nz, 1))}


a = s.look(run([.5, 0, 0, 1]), "CLN")
assert np.allclose(a["days"], [5, 0, 0, 10]) and abs(a["timing"] - 2 / 3) < 1e-6, "ten inches an inch of water at -6 C"
assert np.allclose(s.look(run([1, 0, 0, 0], t=-8), "CLN")["size"], 14) and np.allclose(s.look(run([1, 0, 0, 0], t=-4), "CLN")["size"], 8)
assert np.allclose(a["wind"][0], [0, 10 * s.ski.KT])
assert s.gap(a, s.look(run([.5, 0, 0, 1], lift=80), "CLN"), "map") < 1e-6, "a higher map of the same shape is the same map"
assert s.gap(a, s.look(run([.5, 0, 0, 1], tilt=2), "CLN"), "map") > 1

# hours: the first morning's snow ends at 12z on r+4, 108 hours into the run
assert s.WET[:4] == (90, 96, 102, 108) and s.WET[-1] == 24 * 7 + 12

# matches: same size, own winter out, no two sharing a morning, and the closest look first
L = {}
for y in range(2004, 2019):
    for k in range(3):
        L[D(y, 12, 1) + dt.timedelta(20 * k)] = s.look(run([.4, .4, .4, .4 + .01 * k], t=-6 - k, tilt=k), "CLN")
        L[D(y, 12, 3) + dt.timedelta(20 * k)] = s.look(run([.4, .4, .4, .4 + .01 * k], t=-6 - k, tilt=k), "CLN")          # the next run of the same storm
    L[D(y, 11, 25)] = s.look(run([4, 4, 4, 4]), "CLN")
x = L[D(2010, 12, 1)]
pool, near, line = s.closest(L, x, 2010)
assert all(s.ski.winter(d) != 2010 for d in pool + near)
assert len(near) == 10 and all(abs((i - j).days) >= 4 for i in near for j in near if i != j) and all(abs((i - j).days) >= 4 for i in pool for j in pool if i != j)
assert {(d.month, d.day) for d in near} <= {(12, 1), (12, 3)}, "the storms with its temperature and map"
assert line == sorted(line) and all(d.month != 11 for d in pool), "the four-times-bigger storm is not its size"
assert len(s.same_size(L, L[D(2010, 11, 25)], 2010)) >= s.LEAST, "few storms its size: the nearest twenty"
assert D(2005, 12, 1) not in s.closest(L, x, 2010, set(L) - {D(2005, 12, 1), D(2005, 12, 3)})[1], "a storm whose reports aren't known is no match"

# scores: a set's size isn't held against it
g = np.random.default_rng(1)
few, many = (np.mean([s.fair_crps(g.normal(size=n), y) for y in g.normal(size=6000)]) for n in (5, 60))
assert abs(few - many) < .02, (few, many)
few, many = (np.mean([s.fair_square(g.normal(size=n), y) for y in g.normal(size=6000)]) for n in (5, 60))
assert abs(few - many) < .06, (few, many)
assert s.fair_crps([1, 1, 1], 3) == 2
m, lo, hi = s.by_winter([1, 1, 1, -5], [1, 1, 2, 3])
assert m == -.5 and lo == -5 and hi == 1
assert (s.word(-2, -1), s.word(1, 2), s.word(-1, 1)) == ("The look helps", "The look hurts", "Not shown")

# the grade never sees the storm's own winter, and a look that decides the snow is found
truth = {d: 20. - 5 * abs(b["temperature"].mean() + 6) for d, b in L.items()}
q = s.grade(L, truth, s.fair_crps)
assert len(q) == len(L) and np.mean([i - j for *_, i, j in q]) < 0
q = s.grade(L, {d: None if d.month == 11 else 1. for d in L}, s.fair_crps)
assert len(q) == 90 and all(i == j == 0 for *_, i, j in q)

# six sets of matches put together: one storm under its most frequent run, counted once a set
a, b, c = D(2010, 1, 15), D(2010, 1, 17), D(2006, 12, 22)
got = s.together([([a, c], [.1, .3]), ([a], [.2]), ([b], [.1]), ([c], [.4])])
assert [v[:2] for v in got] == [(a, 3), (c, 2)] and abs(got[1][2] - .35) < 1e-9, got

# the packed file gives the same runs back
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    np.savez(tmp / "2010-12-20.npz", **run([.5, 0, 0, 1], t=-6.25, tilt=1))
    (tmp / "packed").mkdir()
    s.pack(tmp, tmp / "packed/runs.npz")
    (d, x), (e, y) = next(s.saved(tmp)), next(s.saved(tmp / "packed"))
    assert d == e and all(np.abs(x[k] - y[k]).max() <= .501 / n for k, n in s.WHOLE.items())

assert "size" not in s.LOOKS, "size has no second say among storms of one size"

# section 62: only storms of the sizes asked for are read, against storms of any size
small = s.matched(L, set(L), sizes=(4, 23))
assert len(small) == 90 and {d for d, *_ in small} == {d for d in L if d.month != 11}
assert {d for d, *_ in s.matched(L, set(L))} == set(L)
assert [p for q, _ in s.TESTED for p in q] == ["CLN", "CABTP", "SCEC2", "STORM"] and [z[0] for _, z in s.TESTED] == [8, 4], "Jackson's small storms didn't pass"

# Colorado's gauges: what came in the day before each morning, in inches at the resort, and Jackson's checks on it
import colorado_days as c  # noqa: E402
import gzip  # noqa: E402
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "past-storms/colorado/gauges.csv.gz"
    f.parent.mkdir(parents=True)
    with gzip.open(f, "wt") as o:
        o.write("station,date,water_in,depth_in\n335:CO:SNTL,2010-01-01,5.0,40\n335:CO:SNTL,2010-01-02,5.5,46\n335:CO:SNTL,2010-01-03,5.4,44\n335:CO:SNTL,2010-01-05,6.0,50\n335:CO:SNTL,2010-01-06,,51\n")
    G = c.gains(f)["CABTP"]
    assert G == {D(2010, 1, 2): (.5, 6.), D(2010, 1, 3): (0., 0.)}, "a loss is nothing, and a day after a gap or without its water isn't known"
    c.ski.load_runs = lambda work: {"CABTP": {D(2010, 1, n): {"t": dict.fromkeys(range(12, 49, 12), -9. if n < 3 else 0.), "w": dict.fromkeys(range(12, 49, 12), 10.)} for n in (1, 2, 3)}}
    m = c.Mountain(pathlib.Path(tmp), "CABTP", {"CABTP": (10, 1, 5.5)})
    assert m.snow[D(2010, 1, 2)][0] == 11 and m.fresh[D(2010, 1, 2)][0] == 12, "5.5 on the gauge's scale came as often as 6 in the reports"
    assert m.day(D(2010, 1, 5)) is None
g = np.random.default_rng(3)
x = g.gamma(1, .3, (4000, 2))
x = np.c_[8 * x[:, 0] + 2 * x[:, 1], x]
a, b, six = c.fitted(x)
assert abs(a - 8) < .01 and abs(b - 2) < .01 and abs(six - 6) < .1, (a, b, six)

r = subprocess.run([sys.executable, str(ROOT / "research/past_storms.py"), "score", "/tmp/none", "/tmp/none"], capture_output=True, text=True)
assert r.returncode and "Usage" in r.stderr, "score refuses without --reviewed"
print("ok")
