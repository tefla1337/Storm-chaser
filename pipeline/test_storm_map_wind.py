#!/usr/bin/env python3
"""Tests of research/storm_map_wind.py on made-up storms. Run: python3 pipeline/test_storm_map_wind.py"""
import csv
import datetime as dt
import gzip
import pathlib
import random
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import storm_map_wind as t  # noqa: E402

U, H = dt.timezone.utc, dt.timedelta(hours=1)

# hours run to 4 pm Mountain on the day the run is dated: 23 of them in standard time, 22 in summer time
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp) / "f.csv.gz"
    with gzip.open(p, "wt", newline="") as f:
        csv.writer(f).writerows([("run_utc", "lead_h", "valid_utc", "point", "mph", "dir", "snow_in")] + [
            (f"{r:%Y-%m-%dT%H:%MZ}", k, f"{r + k * H:%Y-%m-%dT%H:%MZ}", "copper-top", 20, 270, 0.1) for r in (dt.datetime(2024, 1, 10), dt.datetime(2024, 3, 20)) for k in range(1, 24)])
    fc = t.forecasts(p)["copper-top"]
assert [len(fc[dt.date(2024, m, d)]) for m, d in ((1, 10), (3, 20))] == [23, 22]
J = dt.date(2024, 1, 10)

# a storm day: hours of 0.02"+ with a reading; lift hours are the 10 am to 4 pm stamps; under an inch, or half its hours unread, it isn't one
obs = {h: {"mph": 10., "dir": 250, "gust": 0, "temp": 0} for h in fc[J]}
s, a, lost = t.days("copper", obs, {"copper-top": {J: fc[J]}})
assert len(s[J]) == 23 and len(a[J]) == 7 and sum(x["lift"] for x in s[J]) == 7 and not lost
few = dict(sorted(obs.items())[-11:])
assert t.days("copper", few, {"copper-top": {J: fc[J]}})[::2] == ({}, [J])
dry = {h: (x[0], x[1], 0.04) for h, x in fc[J].items()}
assert t.days("copper", obs, {"copper-top": {J: dry}})[0] == {}

# weights, words and sides
assert [t.word(x) for x in (11.9, 12, 24.9, 25)] == [0, 1, 1, 2] and t.mean([{"snow": 1}, {"snow": 3}], [10, 20]) == 17.5
assert t.turn(350, 20) == 30 and round(t.toward([(350, 1), (10, 1)])) % 360 == 0 and t.toward([(0, 1), (180, 1)]) is None
x = {"way": 200, "side": 245, "mph": 10., "raw": 10., "snow": .1, "lift": True}
assert t.right([x, x | {"side": 246}, x | {"mph": 9.9}, x | {"side": None}]) == (1, 2)


def made(k, lift, rest, twist, noise=1.0, seed=1):
    """Six winters of storms where the station has these shares of HRRR's wind and stands `twist` degrees off its direction."""
    r, storm, every = random.Random(seed), {}, {}
    for y in range(2021, 2027):
        for i in range(12):
            d, xs = dt.date(y, 1, 1) + dt.timedelta(days=7 * i), []
            base, way = r.uniform(10, 45), r.uniform(0, 360)
            for h in range(12):
                raw, on = base * r.uniform(0.8, 1.2), h >= 5
                xs.append({"raw": raw, "way": way, "snow": .1, "mph": max(0, raw * (lift if on else rest) + r.gauss(0, noise)), "side": (way + twist) % 360, "lift": on})
            storm[d], every[d] = xs, [x for x in xs if x["lift"]]
    return storm, every


quiet = lambda *_: None  # noqa: E731
by = t.aw.TOPS["copper"]["by"]
# right as it is: about right, no remedy, direction holds
v = t.judge("copper", *made("copper", by, by, 10), None, quiet)
assert v[:2] == ("About right", "Beats the usual") and not v[4] and not v[7] and v[-2:] == ("Holds", False), v
# half the wind at every hour: one factor mends it, two add nothing; the side is 100 degrees off
v = t.judge("copper", *made("copper", by / 2, by / 2, 100), None, quiet)
assert v[0] == "Runs high" and v[4] and v[7] and v[8] is False and v[-2:] == ("Fails", True), v
# day and night differ: two is put forward
v = t.judge("copper", *made("copper", by * 0.6, by * 1.4, 0), None, quiet)
assert v[7] and v[-3] is True or v[7] and not v[4], v
# the other cell is right and this one is noise
good, bad = made("snowmass", 0.5, 0.5, 0), made("snowmass", 0.5, 0.5, 70, 9)
swap = ({d: [y | {"raw": x["raw"] * random.Random(i).uniform(0.4, 1.6)} for i, (x, y) in enumerate(zip(good[0][d], bad[0][d]))] for d in good[0]}, bad[1])
assert t.judge("snowmass", *swap, good, quiet)[-2:] == (True, True) and t.judge("snowmass", *good, swap, quiet)[-2:] == (False, False)
# Steamboat: HRRR southwest where the station has south-southeast
st_ = made("steamboat", 0.7, 0.7, -60)
for xs in st_[0].values():
    for x in xs:
        x |= {"way": 225, "side": 165}
assert t.judge("steamboat", *st_, None, quiet)[-1] is True
for xs in st_[0].values():
    for x in xs:
        x["side"] = 225
assert t.judge("steamboat", *st_, None, quiet)[-1] is False
assert t.judge("copper", dict(list(st_[0].items())[:39]), st_[1], None, quiet) == ("Too few",)
print("ok")
