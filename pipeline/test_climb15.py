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
        self.raw = {(f, k, m): base * r.lognormal(0, .3, (n, 5)) for f in cl.p15.PAIR for k in ("chart", "gauge") for m in cl.PARTS}
        self.turn = {(f, m): r.integers(0, 4, (n, 5)) for f in cl.p15.PAIR for m in cl.PARTS}
        self.y = 2 * base[:, 0] * r.lognormal(0, .3, n) * np.where(self.late, late, 1)
        self.usual, self.odds = {k: np.tile(np.quantile(self.y, cl.QS), (n, 1)) for k in (None, *cl.TUNE)}, {k: np.full(n, .2) for k in (None, *cl.TUNE)}
        self.big, self.size = np.full(n, 3.), np.ones(n)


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

# the review's four faults in the forecast, each now one line here
every = c.season > 0
c = Fake()
for v in c.raw.values():
    for w in (0, 2):
        v[c.win == w] = v[c.win == 1]
x, w = cl.forecast(c, cl.fit(c, [], every) | {"power": np.array([.7, 1, .7])}, every)
level = [(x * w).sum(1)[c.win == k].sum() for k in range(3)]
check(np.allclose(level, c.y[c.win == 1].sum()), "power alone: big and small amounts move, the level doesn't")
c.y = np.where(c.win == 1, 1, 1.5) * c.y
for v in c.turn.values():
    v[:] = 0
check(np.allclose(cl.calibrate(c, cl.fit(c, ["wind"], every), every)[1]["wind"], 1), "one wind all winter: its factor is 1, even where other distances run low")
c = Fake()
for k in c.raw:
    if k[1] == "chart":
        c.raw[k][:] = np.nan
P = cl.fit(c, [], every) | {"gauge": True, "yesterday": np.full(3, .3), "shift": np.full(3, .3)}
check(np.isfinite(cl.forecast(c, P, every)[0]).all(), "four points for one cell: in yesterday's run and the shifted days too")
c = Fake()
for (f, m), v in c.turn.items():
    if m == "before":
        v[:] = 2
P = cl.fit(c, ["wind"], every) | {"yesterday": np.ones(3)}
f, cut = cl.calibrate(c, P, every)
check(np.allclose(cl.forecast(c, P, every)[0][:, :5], c.raw["ecmwf", "chart", "before"] * (f["ecmwf"][c.place, c.win] * cut["wind"][c.place, 2])[:, None]), "yesterday's members carry their own wind")
c = Fake()
c.usual[2021], c.odds[2021] = c.usual[None] + 50, c.odds[None] + .5
x, _ = cl.forecast(c, cl.fit(c, [], every, 2021) | {"usual": np.ones(3)}, every)
check(x[:, -1].min() > 50, "what is usual comes without the winter being scored")

c = Fake()
flat = cl.fit(c, [], c.season > 0)
x, w = cl.forecast(c, flat, c.season > 0)
check(np.allclose(cl.chance(c, flat | {"pull": np.ones(3)}, x, w), .2) and np.allclose(cl.chance(c, flat, x, w), (w * (x >= 3)).sum(1)), "odds pulled all the way are the usual ones; not at all, the members' share")
dr = cl.p15.Draws(c.day, n=500)
one = np.ones((2, 240))
check(cl.judge(c, one, one * [[.9], [1]], 0, dr)[0] and not cl.judge(c, one, one * [[.995], [1]], 0, dr)[0] and not cl.judge(c, one, one * [[.9], [1.01]], 0, dr)[0], "kept: 1% or more better, and the other score not worse")
half = np.where(np.isin(c.season, (2020, 2021)), .7, 1.05)
check(not cl.judge(c, one, np.stack([half, one[1]]), 0, dr)[0], "two good winters of four are not enough")
check(not set(cl.TUNE) & set(cl.ASIDE) and set(cl.TUNE) | set(cl.ASIDE) == set(cl.p15.OLD + cl.p15.NEW), "four winters to tune on, two set aside, none of this one")
c, told = Fake(), []
c.y[:] = np.where(c.late == 1, 3, 1) * c.y
kept, _ = cl.climb(c, told.append)
check(len(told) == len(cl.SIZES) + len(cl.ODDS) and "half" in kept and any("end of its grid" in t for t in told if "stretched" in t or "Big amounts" in t or "Members pushed" in t or "mark" in t), "a whole climb: every change once, a tripled late season found, grid ends marked")
