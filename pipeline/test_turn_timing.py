#!/usr/bin/env python3
"""research/turn_timing.py: finding a turn, its hour, its way round, and which side is late."""
import datetime as dt
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import turn_timing as t  # noqa: E402

DAY = dt.date(2024, 1, 10)
AT = t.start(DAY)


def front(hour, a=225, b=315, mph=20, n=range(1, 24)):
    """a wind from `a` through the hour before `hour`, from `b` from then on"""
    return {AT + k * t.H: (mph, a if k < hour else b) for k in n}


def one(s):
    return t.by_run(t.turns(s, t.BIG, t.CALM), [DAY])[DAY]


(at, size), = one(front(12))
assert at == 11.5 and abs(size - 90) < 1e-6                               # between hours 11 and 12, clockwise
assert abs(one(front(12, 315, 225))[0][1] + 90) < 1e-6                     # the other way
assert abs(one(front(12, 330, 40))[0][1] - 70) < 1e-6                      # across north
assert not one(front(12, 225, 280)) and not one(front(12, mph=7))         # too small, too light
assert one(front(4)) and one(front(21)) and not one(front(3)) and not one(front(22))   # hours 3.5 to 20.5
assert not one({h: x for h, x in front(12).items() if h != AT + 10 * t.H})  # an hour missing beside it
two = {AT + k * t.H: (20, 200 if k < 8 else 280 if k < 16 else 200) for k in range(1, 24)}
assert [a for a, _ in one(two)] == [7.5, 15.5]
assert t.nearest(10, 90, [(12, 80), (9, -80), (3, 80)], 6) == 2            # the same way round only
assert t.nearest(10, 90, [(17, 80)], 6) is None


def data(measured, said, station="CCU"):
    old = dt.date(2022, 1, 10)                                            # another winter, for luck
    seen = {**front(measured), **{h - (AT - t.start(old)): x for h, x in front(12).items()}}
    return {"copper": (station, seen, {DAY: front(said), old: {h - (AT - t.start(old)): x for h, x in front(12).items()}}, {DAY, old})}


for station, late in (("CCU", 2), ("CAABT", 2.5)):                        # an hourly mean's stamp ends its hour, so the turn was half an hour sooner
    real, said = (next(q for q in t.pairs(data(12, 14, station)) if q["day"] == DAY and q["real"] == r) for r in (True, False))
    assert real["late"] == said["late"] == late, (real, said)              # HRRR two hours after the station: late from either side
    assert t.lean([real])[0] == late and t.share([real], True) == 1
assert t.pairs(data(12, 14))[0]["chance"] == [1, 1]
assert next(q for q in t.pairs(data(6, 16)) if q["day"] == DAY)["late"] is None
assert t.heavy({"late": 0}) == 1 and t.heavy({"late": -4}) == 17 / 13
assert [t.verdict(*x) for x in ((1.2, 0.6, 1.8), (-1.2, -1.8, -0.6), (0.2, -0.4, 0.8), (0.8, 0.6, 1.0), (0.5, -0.5, 1.5))] == [
    "HRRR is late", "HRRR is early", "No lean worth an hour", "Not settled", "Not settled"]
print("ok")
