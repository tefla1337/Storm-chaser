#!/usr/bin/env python3
"""Tests of research/measured_wind.py on made-up hours. Run: python3 pipeline/test_measured_wind.py"""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import measured_wind as m  # noqa: E402

H, T = dt.timedelta(hours=1), dt.datetime(2024, 1, 10, tzinfo=dt.timezone.utc)
MIN = dt.timedelta(minutes=1)

# an hour is the mean of the readings after the last one up to its own stamp; a calm reading doesn't pull the side
e = m.ended([(T, 9, 0, 90, 0), (T + 20 * MIN, 10, 0, 350, 0), (T + 40 * MIN, 0, 0, 180, 0), (T + 60 * MIN, 20, 0, 350, 0), (T + 61 * MIN, 5, 0, 90, 0)])
assert e[T + H]["mph"] == 10 and round(e[T + H]["dir"]) == 350 and e[T]["dir"] == 90 and e[T + 2 * H]["mph"] == 5

# a calm hour has no side; three 0s are ice, but not before the third is in; nothing after `last` is seen
hrs = {T + n * H: {"mph": 0 if n in (2, 6, 7, 8) else 10 + n, "dir": 9 * n} for n in range(12)}
u = m.usable(hrs, T + 11 * H)
assert u[T + 2 * H] == (0, None) and T + 7 * H not in u and u[T + 5 * H] == (15, 45)
assert T + 7 * H in m.usable(hrs, T + 7 * H) and T + 8 * H not in m.usable(hrs, T + 7 * H)
# a vane at one same direction for 12 hours keeps its speed only, from the twelfth on
hrs = {T + n * H: {"mph": 10 + n, "dir": 200 if n < 13 else 9 * n} for n in range(20)}
assert m.usable(hrs, T + 19 * H)[T + 3 * H] == (13, None) and m.usable(hrs, T + 19 * H)[T + 15 * H] == (25, 135) and m.usable(hrs, T + 10 * H)[T + 3 * H] == (13, 200)

# the vane check: 40 hours in the 30 days before, the median angle, the day itself left out
day = T.date()
feed = {day - dt.timedelta(days=n): [{"t": T - n * 24 * H + k * H, "page": (15, 350)} for k in range(1, 11)] for n in range(0, 6)}
seen = {q["t"]: (12, 50 if d != day else 200) for d, v in feed.items() for q in v}
assert m.bent(feed, seen, day) == 60 and m.bent({d: v[:7] for d, v in feed.items()}, seen, day) is None

# the page's blend: a windy hour is shared by the two nearest of the eight sides, a light one adds nothing
b = m.mix([{"snow": 1, "x": (20, 247.5)}, {"snow": 1, "x": (11, 90)}, {"snow": 2, "x": (12, 0)}], lambda q: q["x"])
assert b == [0.5, 0, 0, 0, 0, 0.125, 0.125, 0]

# a side within 45 degrees across north; under 10 mph at the second station isn't asked; the pick
q = lambda way, was, mph=20: {"snow": 1, "arm": (20, way), "was": (mph, was), "station": (20, way)}  # noqa: E731
assert m.sides([("copper", day, q(350, 30)), ("copper", day, q(350, 40)), ("copper", day, q(0, 0, 9))], "arm") == {("copper", day): (1, 2)}
areas = {"copper": {"areas": [{"w": [1, 0, 0, 0, -1, 0, 0, 0]}, {"w": [-1, 0, 0, 0, 1, 0, 0, 0]}]}}
assert m.picks([("copper", day, q(0, 10))], "arm", areas) == {("copper", day): (1, 1)} and m.picks([("copper", day, q(180, 0))], "arm", areas) == {("copper", day): (0, 1)}
assert m.picks([("copper", day, q(0, 90))], "arm", areas) == {} and m.picks([("copper", day, q(0, 90))], "arm", areas, loaded=False) == {("copper", day): (1, 1)}
print("ok")
