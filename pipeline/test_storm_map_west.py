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


# three storm hours are needed even when half of the snowy ones are fewer; an inch of HRRR's snow, dry hours counted; two lift hours
some = lambda snow, *wet: {f"alta-{k}": {J: {T + h * H: (20., 270., snow if h in wet else 0.) for h in range(1, 24)}} for k in ("top", "wind")}  # noqa: E731
assert t.days("alta", obs, some(.5, 2, 4))[0] == {} and len(t.days("alta", obs, some(.5, 2, 4, 6))[0][J]) == 3 and t.days("alta", obs, some(.3, 2, 4, 6))[0] == {}
assert t.days("alta", {k: v for k, v in obs.items() if k.hour < 20}, some(.5, 2, 4, 6))[1] == {}

# hours to fetch: even ones with snow on a storm day and its lift hours; from January 2026 the lift hours of every day at Alta
N = dt.datetime(2026, 1, 10, tzinfo=U)
top = {"alta-top": {J: some(.5, 2, 4, 5)["alta-top"][J], N.date(): {N + h * H: (20., 270., 0.) for h in range(1, 24)}, dt.date(2025, 1, 10): {N - 365 * 24 * H + h * H: (20., 270., 0.) for h in range(1, 24)}},
       "snowbird-top": {}, "jackson-top": {}}
assert t.hours_wanted(top) == [T + h * H for h in (2, 4, 18, 20, 22)] + [N + h * H for h in (18, 20, 22)]


def made(twist, share=lambda y: 0.8, noise=.1):
    """Six winters of storms at Alta: the station has this share of HRRR's wind, and on southwest storms stands `twist` off its direction."""
    r, storm, lift = random.Random(1), {}, {}
    for y in range(2021, 2027):
        for i in range(24):
            d = dt.date(y, 1, 1) + dt.timedelta(days=int(3.7 * i))
            base, way = r.uniform(12, 45), 225 if i % 2 else 315
            storm[d] = [{"t": dt.datetime(y, d.month, d.day, h, tzinfo=U), "raw": (raw := base * r.uniform(.9, 1.1)), "way": way, "snow": .1, "mph": raw * share(y) * r.uniform(1 - noise, 1 + noise),
                         "side": (way + (twist if i % 2 else 0)) % 360, "lift": h >= 18} for h in range(2, 24, 2)]
            lift[d] = storm[d][8:]
    return storm, lift


quiet = lambda *_: None  # noqa: E731
storm, lift = made(-60)
# HRRR times 0.92 where the station has 0.8 of it: 15% high, and one factor mends it
v = t.s.judge("alta", storm, lift, None, quiet)
assert v[0] == "Runs high" and v[4] and v[8] == "storm" and v[9] == "Fails", v
# a lead: 60 hours, right in under 60% of them; how far the station stands from HRRR, to 15 degrees
assert t.sides(storm, quiet) == {"SW": -60} and t.sides(made(52)[0], quiet) == {"SW": 45} and t.sides(made(30)[0], quiet) == {}
part = lambda n, ok: {i: [{"way": 90, "side": 90 if i < ok else 180, "mph": 10}] for i in range(n)}  # noqa: E731
assert t.sides(part(60, 35), quiet) == {"E": 0} and t.sides(part(60, 36), quiet) == t.sides(part(59, 0), quiet) == {}, t.sides(part(60, 35), quiet)


def winter26(his, ours=1.0, days=60):
    """January to March 2026 at Alta, lift hours of `days` days: Utah's file off by his(i) mph, HRRR's raw wind by `ours` times the station's over 0.8."""
    r, fc, hours, file = random.Random(2), {}, {}, {}
    for i in range(days):
        d = dt.date(2026, 1, 1) + dt.timedelta(days=i)
        base = r.uniform(8, 40)
        for h in range(1, 24):
            at = dt.datetime(2026, d.month, d.day, tzinfo=U) + h * H
            hours[at] = {"mph": base, "dir": 270}
            fc.setdefault(d, {})[at] = base / .8 * ours, 270., 0.
            file.setdefault(str(d), {})[f"{at:%Y-%m-%dT%H:%MZ}"] = round(base + his(i))
    return hours, {"alta-wind": fc}, file


with tempfile.TemporaryDirectory() as tmp:
    p, said = pathlib.Path(tmp), []

    def ask(hours, fc, file, storm=storm):
        said.clear()
        (p / "utah_00z.json").write_text(json.dumps(file))
        return t.utah_or_not(storm, hours, fc, p, said.append)

    past = {d: xs for d, xs in storm.items() if d.year < 2026}
    assert ask(*winter26(lambda i: 0), past) == (True, "About right", "Beats the usual") and " 180 hours" in said[0]            # three even lift hours a day
    assert ask(*winter26(lambda i: 12 * (-1) ** i), past) == (False, "About right", "Doesn't beat the usual")
    # better by a little is not enough: HRRR 4 mph off, Utah 4 to 5
    a, b, c = winter26(lambda i: 4 * (-1) ** i)
    b = {"alta-wind": {d: {q: (v[0] + 3.9 / .8 * (-1) ** d.toordinal(), 270., 0.) for q, v in x.items()} for d, x in b["alta-wind"].items()}}
    assert ask(a, b, c, past)[0] is True
    assert ask(*winter26(lambda i: 0, days=39), past) == ("Too few",) and ask(a, b, {}, past) == ("Too few",)
    # better on the whole, but by one stormy week: not in 90% of redraws
    assert ask(*winter26(lambda i: 60 if 14 <= i < 21 else 0, 1.2), past)[0] is True
    # the factor comes from the other winters only: 2026's own share of HRRR's wind is not learned
    odd = made(0, lambda y: .8 if y < 2026 else .2)[0]
    ask(*winter26(lambda i: 0, days=60), odd)
    assert "HRRR x 0.80" in said[0], said[0]
print("ok")
