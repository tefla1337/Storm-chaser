"""python3 pipeline/test_climb15.py: research/climb15.py on invented numbers. No network."""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import climb15 as cl  # noqa: E402

D = dt.date


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


rng = np.random.default_rng(1)
x, w, y = rng.gamma(1, 1, (4, 9)), rng.random((4, 9)), rng.gamma(1, 1, 4)
w /= w.sum(1, keepdims=True)
brute = [(w[i] * abs(x[i] - y[i])).sum() - .5 * (w[i][:, None] * w[i] * abs(x[i][:, None] - x[i])).sum() for i in range(4)]
check(np.allclose(cl.miss(x, w, y), brute), "the miss is CRPS, weights and all")
check(np.allclose(cl.miss(np.full((1, 3), 2.), np.full((1, 3), 1 / 3), np.array([5.])), 3), "and for one number the plain miss")

lats, lons = np.arange(45, 39, -.25), np.arange(-112, -109, .25)
north = np.broadcast_to(5600 - 10 * (lats[:, None] - 40), (len(lats), len(lons)))
east = np.broadcast_to(5600 + 10 * (lons[None, :] + 111), (len(lats), len(lons)))
(u, v), (u2, v2) = cl.wind(north, lats, lons)["CLN"], cl.wind(east, lats, lons)["CLN"]
check(u > 5 and abs(v) < 1e-9 and abs(u2) < 1e-9 and v2 > 5, "lower heights to the north: a west wind; higher to the east: a south wind")
check(np.isclose(u, 9.80665 / (2 * 7.292e-5 * np.sin(np.radians(40.5))) * 10 / 111_195), "and as strong as the slope says")


class Fake(cl.Cases):
    def __init__(self, n=240, late=1.):
        r = np.random.default_rng(3)
        self.day = [D(s, 12, 1) + dt.timedelta(days=int(i)) for s in cl.TUNE for i in range(n // 4)]
        self.season, self.place, self.win, self.late = np.array([d.year - (d.month < 7) for d in self.day]), np.arange(n) % 2, np.arange(n) // 2 % 3, np.array([int(d.month < 7) for d in self.day])
        base = r.gamma(1, 1, n)[:, None]
        self.raw = {(f, k): base * r.lognormal(0, .3, (n, 5)) for f in cl.p15.PAIR for k in ("chart", "gauge", "early", "late", "before")}
        self.turn = {f: r.integers(0, 4, (n, 5)) for f in cl.p15.PAIR}
        self.y = 2 * base[:, 0] * r.lognormal(0, .3, n) * np.where(self.late, late, 1)
        self.usual, self.odds, self.big, self.size = np.tile(np.quantile(self.y, cl.QS), (n, 1)), np.full(n, .2), np.full(n, 3.), np.ones(n)


c = Fake()
P = cl.fit(c, ["yesterday", "wind", "pull"], c.season != 2021)
c.y = np.where(c.season == 2021, 99, c.y)
Q = cl.fit(c, ["yesterday", "wind", "pull"], c.season != 2021)
f1, f2 = cl.calibrate(c, P, c.season != 2021), cl.calibrate(c, Q, c.season != 2021)
check(all(np.allclose(P[k], Q[k]) for k in cl.NONE) and np.allclose(f1[1]["wind"], f2[1]["wind"]) and np.allclose(f1[0]["ecmwf"], f2[0]["ecmwf"]), "a winter's own gauge never sets what it is scored with")
c = Fake()
x, w = cl.forecast(c, cl.fit(c, [], c.season > 0), c.season > 0)
check(x.shape == (240, 10) and np.allclose(w.sum(1), 1) and np.allclose(w, .1), "nothing changed: every ensemble weighs the same")
for k in cl.SIZES:
    P = cl.fit(c, [], c.season > 0) | ({k: np.full(3, cl.GRID[k][1])} if k in cl.NONE else {k: True})
    x, w = cl.forecast(c, P, c.season > 0)
    check(np.allclose(w.sum(1), 1) and (x >= 0).all() and np.isfinite(x).all(), f"{k}: weights still add to one, no amount below nothing")
flat = cl.fit(c, [], c.season > 0)
x, w = cl.forecast(c, flat, c.season > 0)
check(np.allclose(cl.chance(c, flat | {"pull": np.ones(3)}, x, w), .2) and np.allclose(cl.chance(c, flat, x, w), (w * (x >= 3)).sum(1)), "odds pulled all the way are the usual ones; not at all, the members' share")
dr = cl.p15.Draws(c.day, n=500)
one = np.ones((2, 240))
check(cl.judge(c, one, one * [[.9], [1]], 0, dr)[0] and not cl.judge(c, one, one * [[.995], [1]], 0, dr)[0] and not cl.judge(c, one, one * [[.9], [1.01]], 0, dr)[0], "kept: 1% or more better, and the other score not worse")
half = np.where(np.isin(c.season, (2020, 2021)), .7, 1.05)
check(not cl.judge(c, one, np.stack([half, one[1]]), 0, dr)[0], "two good winters of four are not enough")
check(not set(cl.TUNE) & set(cl.ASIDE) and set(cl.TUNE) | set(cl.ASIDE) == set(cl.p15.OLD + cl.p15.NEW), "four winters to tune on, two set aside, none of this one")
