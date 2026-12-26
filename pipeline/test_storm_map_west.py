#!/usr/bin/env python3
"""Tests of research/storm_map_west.py on made-up readings. Run: python3 pipeline/test_storm_map_west.py"""
import datetime as dt
import json
import pathlib
import random
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import storm_map_west as t  # noqa: E402

U, H = dt.timezone.utc, dt.timedelta(hours=1)
T, J = dt.datetime(2024, 1, 10, tzinfo=U), dt.date(2024, 1, 10)

# readings: the mean from the hour to 30 minutes after; not one from before, later, failed or blank
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp)
    (p / "west").mkdir()
    row = lambda k, at, mph, way, flag="VVV": [k, f"{T + dt.timedelta(minutes=at):%Y-%m-%dT%H:%M:%SZ}", mph, "", way, 20, flag]  # noqa: E731
    (p / "west" / "2024011000.json").write_text(json.dumps({"status": "read", "rows": [
        row("HDP", 0, 10, 350), row("HDP", 30, 20, 20), row("HDP", 45, 90, 180), row("HDP", -15, 90, 180), row("AMB", 0, 30, 270, "XVV"), row("JHS", 0, "", 200), row("ALT", 0, 0, 0)]}))
    got = t.readings(p)
assert got["HDP"][T]["mph"] == 15 and round(got["HDP"][T]["dir"]) == 10 and got["AMB"] == got["JHS"] == {} and got["ALT"][T] == {"mph": 0, "dir": None}, got

# ice: two 0s running, three alike; a long gap ends a run; the second run drops every 0
x = lambda *v: {T + 2 * i * H: {"mph": m, "dir": d} for i, (m, d) in enumerate(v)}  # noqa: E731
assert len(t.clean(x((5, 1), (0, None), (0, 90), (6, 1)))) == 2 and len(t.clean(x((5, 1), (0, None), (6, 1)))) == 3 and len(t.clean(x((5, 1), (0, None), (6, 1)), True)) == 2
assert len(t.clean(x((5, 1), (5, 1), (6, 1)))) == 3 and t.clean(x((5, 1), (5, 1), (5, 1))) == {} and len(t.clean(x((5, 1), (5, 2), (5, 1)))) == 3
assert len(t.clean({T: {"mph": 0, "dir": None}, T + 6 * H: {"mph": 0, "dir": None}})) == 2

# a storm day: even hours only, 3 of them and half of the even snowy ones
fc = {f"alta-{k}": {J: {T + h * H: (20., 270., 0.1) for h in range(1, 24)}} for k in ("top", "wind")}
obs = {T + h * H: {"mph": 10., "dir": 250} for h in range(1, 24)}
storm, lift, lost = t.days("alta", obs, fc)
assert len(storm[J]) == 11 and [h["t"].hour for h in lift[J]] == [18, 20, 22] and not lost
assert t.days("alta", dict(list(obs.items())[:10]), fc)[::2] == ({}, [J])


def made(utah_miss, twist):
    """Six winters of storms at Alta, HRRR's wind 1.25 times the station's; Utah's forecast this far off."""
    r, storm, lift, his = random.Random(1), {}, {}, {}
    for y in range(2021, 2027):
        for i in range(24):
            d = dt.date(y, 1, 1) + dt.timedelta(days=int(3.7 * i))
            base, xs = r.uniform(8, 40), []
            for h in range(2, 24, 2):
                at, mph = dt.datetime(y, d.month, d.day, h, tzinfo=U), base * r.uniform(.9, 1.1)
                way = 225 if i % 2 else 315
                xs.append({"t": at, "raw": mph * 1.25 * r.uniform(.8, 1.2), "way": way, "snow": .1, "mph": mph, "side": (way + (twist if i % 2 else 0)) % 360, "lift": h >= 18})
                his.setdefault(str(d), {})[f"{at:%Y-%m-%dT%H:%MZ}"] = round(mph + r.choice((-1, 1)) * utah_miss)
            storm[d], lift[d] = xs, xs[8:]
    return storm, lift, his


quiet = lambda *_: None  # noqa: E731
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp)
    for miss, want in ((0, (True, "About right", "Beats the usual")), (12, (False,))):
        storm, lift, his = made(miss, -60)
        (p / "utah_00z.json").write_text(json.dumps(his | {"2026-01-08": None}))
        v = t.utah_or_not(storm, p, quiet)
        assert v[:len(want)] == want, v
    (p / "utah_00z.json").write_text("{}")
    assert t.utah_or_not(storm, p, quiet) == "Too few"
# the turn is found where it was put, and nowhere else
assert t.sides(storm, quiet) == {"SW": -60} and t.sides(made(0, 30)[0], quiet) == {}
# HRRR 0.92 x 1.25 of the wind: about 15% high, one factor mends it
v = t.s.judge("alta", storm, lift, None, quiet)
assert v[0] == "Runs high" and v[8] in ("storm", "page") and v[9] == "Fails", v
print("ok")
