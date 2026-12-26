#!/usr/bin/env python3
"""Offline checks of research/early_winter.py on invented winters. No network, no real snow."""
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent.parent / "research"
sys.path.insert(0, str(HERE))
import chase_bar as c  # noqa: E402
import early_winter as e  # noqa: E402

D1 = c.D1
i = lambda md: c.at(2000, c.date(2000, md))  # noqa: E731

# early is up to Jan 9; Jan 10 is later; trips under 20" don't count
x = {2000: {i((12, 20)): (25, 0), i((1, 9)): (22, 2), i((1, 10)): (30, 3), i((2, 14)): (19.9, 3), i((2, 15)): (21, 2), i((3, 1)): (24, 1)}}
assert [g for _, g, _ in e.big(x, c.FIRST, e.EARLY)] == [0, 2] and [g for _, g, _ in e.big(x, e.EARLY)] == [3, 2, 1]
assert e.well(e.big(x, c.FIRST, e.EARLY)) == .5
assert sum(len(e.big(x, a, b)) for a, b in e.STRETCHES) == len(e.big(x)) == 5, "the stretches cover the winter once"

# waiting: the first two of the winter bring 0 + 2, the first two from Feb 15 bring 2 + 1
first, late, r, n = e.waited(x)
assert (first, late, r[0], n) == (2, 3, 1, (1, 0, 0))
assert e.waited({2001: {i((12, 20)): (25, 3)}})[:2] == (3, 0), "a chase kept too long is worth nothing"

# the drop: a pattern put in is found, none is not, and the sign is later less early
rng = np.random.default_rng(1)
def made(early, later):  # noqa: E302
    return {w: {d: (25, 3 * int(rng.random() < (early if d < i(e.EARLY) else later))) for d in range(0, 116, 9)} for w in range(1957, 2004)}
real, none, back = e.drop(made(.3, .6), 500), e.drop(made(.5, .5), 500), e.drop(made(.7, .3), 500)
assert e.say(real, e.DROP) == "Holds" and e.say(back, e.DROP) == "Not there" and abs(none[0]) < .2
assert e.say((.09, .01, .2), .10) == "Not decided" and e.say((.12, -.01, .2), .10) == "Not decided" and e.say((.0, -.1, .09), .10) == "Not there"

# a trip's days: scored from the snow of its own and the two mornings before, the wind and the warmth; a missing day leaves the trip out
start = c.date(2000, (1, 20))
days = {c.date(2000, (12, 1)) + D1 * k: 0. for k in range(140)}
days.update({start: 8., start + D1: 9., start + 2 * D1: 7.})
calm, windy = (lambda t: (-10., 10.)), (lambda t: (-10., 40.))
assert e.trips(days, calm, [2000])[0][2000][i((1, 20))][:2] == (24, 3)
assert e.trips(days, windy, [2000])[0][2000][i((1, 20))][1] == 0
warm = e.trips(days, lambda t: (-5., 10.), [2000])[0][2000][i((1, 20))]
assert warm[1] == 0 and all(z["Light"] is False and z["Stays cold"] for z in warm[2]), "Light comes from the temperature, not the water"
have, out = e.trips(days, lambda t: e.MISSING, [2000])
assert not e.big(have) and out == [start]
no_wind = lambda t: (-1., np.nan)  # noqa: E731
assert e.trips(days, no_wind, [2000])[1] == [start], "a trip without wind is out even when another check has failed"
assert e.airy(calm, [2000]) == [2000] and e.airy(no_wind, [2000]) == [], "and so is a winter without wind"
assert list(e.gaps({2000: {i((12, 20)): (25, 0, [dict.fromkeys(e.s.CHECKS, True) | {"Calm": False}]), i((2, 1)): (25, 3, [dict.fromkeys(e.s.CHECKS, True)])}}))[0] == "Calm"
part = dict(days)
del part[start - D1]
assert e.trips(part, calm, [2000])[1] == [start], "the morning before is needed for Fresh"

# the older winters' scores can't be read before the rules are reviewed
r = subprocess.run([sys.executable, str(HERE / "early_winter.py"), "score", "/nowhere"], capture_output=True, text=True)
assert r.returncode and "--reviewed" in r.stderr
print("test_early_winter.py: all tests passed")
