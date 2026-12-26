#!/usr/bin/env python3
"""research/longrange.py on invented weather: windows look only ahead, a planted signal is found with its sign, chance isn't, and the reading writes itself."""
import contextlib
import datetime as dt
import io
import pathlib
import re
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import longrange as L  # noqa: E402

D, DAY = dt.date, dt.timedelta(1)
rng = np.random.default_rng(3)


def world(effect=0.0):
    """Daily water at every gauge for all winters, each place's days raised by exp(effect x PNA 21 days before); signals are noise with a memory of about five days."""
    days = [D(1950, 7, 1) + DAY * i for i in range((D(2026, 7, 1) - D(1950, 7, 1)).days)]
    red = lambda: np.convolve(rng.normal(size=len(days) + 9), np.ones(10) / np.sqrt(10), "valid")  # noqa: E731
    daily = {k: red() for k in ("nao", "pna", "rmm1", "rmm2", "u10")}
    push = np.exp(effect * np.concatenate([np.zeros(21), daily["pna"][:-21]]))
    names = sorted({g for s in (L.NEW, L.OLD) for v in s.values() for g in v} | set(L.THERMO.values()))
    storm = rng.random(len(days)) < 0.3
    water = {g: {d: (round(float(x), 2), round(float(x) * 12, 1), round(20 + 5 * float(np.sin(d.toordinal())), 1)) for d, x in zip(days, storm * rng.gamma(0.8, 0.5, len(days)) * push)} for g in names}
    return {"water": water, "daily": {k: dict(zip(days, map(float, v))) for k, v in daily.items()},
            "seasonal": {w: (float(rng.normal()), float(rng.normal())) for w in range(1951, 2027)}, "warmings": [D(w, 1, 20) for w in range(1981, 2027, 2)]}


# a window holds days 15 to 28 after the last day known, and nothing else; leap winters too
for w in (1999, 2000):
    one = np.zeros((1, 220))
    for j, start in ((0, D(w - 1, 12, 1)), (100, D(w, 3, 11))):
        for ahead, inside in ((14, False), (15, True), (28, True), (29, False)):
            one[:] = 0
            one[0, (start + DAY * ahead - L.first(w)).days] = 2.0
            W, H = L.windows(one, [w], 1.0)
            assert (W[0, j] == 2.0) == inside and (H[0, j] == 1) == inside, (w, start, ahead)
    # what is known ends on the start day
    one[:] = 0
    one[0, (D(w - 1, 12, 1) + DAY - L.first(w)).days] = 7.0
    assert L.back(one, [w], 7)[0, 0] == 0
    assert L.back(one, [w], 7)[0, 1] == 1.0

# missing days: two of 14 are made up for, three are not
x = np.ones((1, 220))
i = (D(1998, 12, 16) - L.first(1999)).days
x[0, i:i + 2] = np.nan
assert L.windows(x, [1999], 9)[0][0, 0] == 14
x[0, i + 2] = np.nan
assert np.isnan(L.windows(x, [1999], 9)[0][0, 0])

# three days of tenths that add up to the mark count as reaching it
z = np.zeros((1, 220))
z[0, i:i + 3] = 0.1, 0.2, 0.5
assert L.windows(z, [1999], 0.8)[1][0, 0] == 1 and L.windows(z[:, ::-1][:, ::-1], [1999], 0.81)[1][0, 0] == 0

# a gauge that caught a third less in some winters is brought back level with its neighbors, in those winters only
g, days = "USC00420072", [D(1978, 10, 1) + DAY * i for i in range((D(2026, 7, 1) - D(1978, 10, 1)).days)]
true = {d: (0.2 + 0.1 * (d.year % 3), 3.0, 20.0) for d in days}
low = {g: {d: (v[0] * (0.67 if 1987 <= d.year + (d.month > 9) <= 2007 else 1), *v[1:]) for d, v in true.items()}}
assert abs(L.even(low, {(n, w): L.winter_water(true, w) * 0.6 for n in L.NEAR["Alta"] for w in L.MODERN})[g] - 1 / 0.67) < 0.02
assert all(abs(low[g][d][0] / true[d][0] - 1) < 0.02 for d in days) and low[g][D(1986, 9, 30)] == true[D(1986, 9, 30)]
assert np.isnan(L.winter_water({d: v for d, v in true.items() if d.month != 12}, 1999))

# the big-storm mark: five storms a winter, each at least five days from a bigger one
y = np.zeros((2, 220))
for n, (size, day) in enumerate(((5, 60), (4, 62), (3, 80), (2.5, 100), (2, 120), (1.5, 140), (1, 160))):
    y[:, day] = size
m, n = L.mark(y, [1999, 2001])
assert n == 2 and m == 1.5, m           # 5 (with the 4 two days later inside its own spacing), 3, 2.5, 2, 1.5

# chance is not called; a planted signal is found, at its own place in the list, with its sign, in every place
src = world()
ts, _ = L.tests(src, L.NEW, L.MODERN)
assert len(ts) == 44 and len({(t["signal"], t["place"]) for t in ts}) == 44
R, P, E = L.judge(ts, 2000)
assert (E >= P - 1e-9).all() and E.min() > 0.02, E.min()
found = L.reading(L.tests(world(0.35), L.NEW, L.MODERN)[0], 2000, 400)
for r in found:
    if r["signal"] == "PNA":
        assert r["label"] == "Helps" and r["r"] > 0 and r["gap"] > 15, r
assert sum(r["label"] == "Helps" for r in found if r["signal"] != "PNA") <= 1
less = [r for r in L.reading(L.tests(world(-0.35), L.NEW, L.MODERN)[0], 2000, 400) if r["signal"] == "PNA"]
assert all(r["r"] < 0 and r["gap"] < -15 for r in less)

# labels, first that fits
t = {"signal": "PNA", "place": "Alta", "x": [0]}
assert L.label(t, -.3, .001, .01, -20, -30, -10, True, .01) == "Helps"
assert L.label(t, -.3, .001, .01, -9, -12, -5, True, .01) == L.label(t, -.3, .001, .01, -20, -30, -10, False, .01) == L.label(t, -.3, .001, .01, -20, -30, -10, True, .2) == "Real but small or uneven"
assert L.label(t, -.2, .03, .5, -20, -30, -10, True, .03) == "A lean"
assert L.label(t, .2, .03, .5, 20, 10, 30, True, .03) == "Not decided"             # the published work says the other way
assert L.label(t, -.3, .001, .01, 20, 10, 30, True, .01) == "Real but small or uneven" and L.label(t, -.2, .03, .5, 5, -5, 16, True, .03) == "Not decided"        # odds and water at odds
two = dict(t, signal="MJO", x=[0, 0])
assert L.label(two, .3, .001, .01, -20, -30, -10, True, .01) == "Real but small or uneven" and L.label(two, .3, .001, .01, 20, 10, 30, True, .01) == "Helps"
assert L.label(t, .0, .9, 1, 1, -12, 14, True, .9) == "No useful help"
assert L.label(t, .0, .9, 1, 1, -12, 16, True, .9) == "Not decided"

# the whole reading writes, with every signal and every strong winter
with tempfile.TemporaryDirectory() as d:
    out = pathlib.Path(d) / "out.md"
    src["seasonal"][1998] = (2.2, 0.4)
    L.judge.__defaults__, L.shift.__defaults__, L.reading.__defaults__, L.BOOTS = (500, 1), (200, 1), (500, 200), 200
    L.read(src, out)
    page = out.read_text()
    assert "| 1997-98 | +2.2 | +0.4 |" in page and "nan" not in page.replace("nan/", ""), [x for x in page.splitlines() if "nan" in x][:3]
said = io.StringIO()
with contextlib.redirect_stdout(said):
    L.now(src)
assert re.search(r"Alta, January, strong El Ninos [^:]*1998", said.getvalue()) and "average nan" not in said.getvalue()
print("ok")
