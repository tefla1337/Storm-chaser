#!/usr/bin/env python3
"""Tests of research/measured_speed.py on made-up hours. Run: python3 pipeline/test_measured_speed.py"""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import measured_speed as m  # noqa: E402

H, UTC = dt.timedelta(hours=1), dt.timezone.utc
AREAS = {"copper": [{"w": [1, 0, 0, 0, -1, 0, 0, 0]}, {"w": [-1, 0, 0, 0, 1, 0, 0, 0]}]}


def night(day, hrrr, station, was, way=0, true=0, k="copper"):
    t = dt.datetime.combine(day, dt.time(3), UTC)
    return [(k, day, {"t": t + n * H, "snow": 0.5, "hrrr": (hrrr, way), "station": station, "was": (was, true)}) for n in range(4)]


# April belongs to the winter before it, November to the next
assert m.season(dt.date(2024, 4, 30)) == 2024 and m.season(dt.date(2024, 11, 1)) == 2025

# the feed: the 00z run to 06z, the 06z run after it, to 7 am; the southwest side turned only in hours with snow; an hour's wind is the mean of its two ends, or for Utah the one at the hour
day = dt.date(2024, 1, 10)
zero = dt.datetime(2024, 1, 10, tzinfo=UTC)
run = lambda mph, way: {"copper-top": {zero + n * H: (mph + n, way, 0.1 if n > 3 else 0.0) for n in range(1, 25)}}  # noqa: E731
f = {q["t"]: q for q in m.feed(run(10, 225), run(100, 300), "copper", 1.0, 45)[day]}
assert max(f) == zero + 14 * H and f[zero + 3 * H]["hrrr"] == (12.5, 225) and f[zero + 5 * H]["hrrr"] == (14.5, 180) and f[zero + 8 * H]["hrrr"] == (107.5, 300)
assert {q["t"]: q for q in m.feed(run(10, 225), run(100, 300), "copper", 0.5, 45, False)[day]}[zero + 5 * H]["hrrr"] == (7.5, 180)

# the measured speed keeps HRRR's side, and HRRR's speed fills an hour without one
assert m.SPEED({"station": None, "hrrr": (9, 1)}) == 9 and m.SPEED({"station": 0, "hrrr": (9, 1)}) == 0
d = [dt.date(2024, 4, n) for n in range(1, 9)]
hrs = night(d[0], 8, 20, 20) + night(d[1], 20, 20, 20) + night(d[2], 8, 20, 5) + night(d[3], 8, None, 20) + night(d[4], 20, 20, 20, 0, 180) + night(d[5], 20, 5, 5)
learn = night(dt.date(2023, 1, 1), 10, 15, 15)
g, sets = m.grade(hrs, AREAS, learn)
got = {q[1]: (x["loaded"], x["hrrr"], x["speed"]) for q, x in g.items()}
assert got[d[0]] == (True, (False, False), (True, True))        # HRRR too light, the station finds it
assert got[d[1]] == (True, (True, True), (True, True))
assert got[d[2]] == (False, (False, True), (True, False))       # the station names one there is none of
assert got[d[3]] == (True, (False, False), (False, False))      # no reading in hand
assert got[d[4]] == (True, (True, False), (True, False))        # the wrong side
assert got[d[5]] == (False, (True, False), (False, True))

# HRRR raised: the least step that names as many as the measured speed does; the second station's level is the summit's over its own
assert sets[2024] == ({"copper": 1.0}, {"copper": 1.15}) and m.level(night(d[0], 9, 30, 20)) == {"copper": 1.5}
assert m.raised(m.by_night(night(d[0], 20, 5, 5)), AREAS) == 1.0

# the verdict
mk = lambda n, full, h, s, x: {("copper", dt.date(2021, 1, 1) + dt.timedelta(days=4 * i + 2000 * (not full))): {"loaded": full, "hrrr": (h(i), h(i) == full), "speed": (s(i), s(i) == full), "strong": (x(i), x(i) == full)} for i in range(n)}  # noqa: E731
yes, no, part = (lambda i: True), (lambda i: False), (lambda i: i % 5 > 0)
say = lambda g: m.judge(g, lambda *_: None)  # noqa: E731
assert say(mk(120, True, part, yes, part) | mk(40, False, no, no, no)) == "Finds them"
assert say(mk(120, True, part, yes, yes) | mk(40, False, no, yes, no)) == "Louder, not better"
assert say(mk(120, True, part, part, part) | mk(40, False, no, no, no)) == "No use"
assert say(mk(90, True, part, yes, part) | mk(40, False, no, no, no)).startswith("Too few")
print("ok")
