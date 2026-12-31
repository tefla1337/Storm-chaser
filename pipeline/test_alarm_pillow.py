"""Tests for research/alarm_pillow.py on invented gauges. Run: python3 pipeline/test_alarm_pillow.py"""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent.parent / "research"), str(pathlib.Path(__file__).resolve().parent)]
import alarm_pillow as ap  # noqa: E402
import surprise_check as sc  # noqa: E402

H, UTC = ap.H, dt.timezone.utc
rng = np.random.default_rng(1)

# the gauge is read exactly as the live alarm reads it, gaps and jitter included, in winter and in daylight time
code = {"Winter Park": "CABTP", "Copper Mountain": "CO070", "Arapahoe Basin": "SCEC2", "Steamboat": "STORM", "Aspen Snowmass": "SMASS"}
assert {code[s]: g for s, g in ap.GAUGES.items()} == sc.GAUGES
for end in (dt.datetime(2026, 1, 9, 12, tzinfo=UTC), dt.datetime(2026, 3, 20, 11, tzinfo=UTC)):
    V, raw = {}, []
    for ids in ap.GAUGES.values():
        for g in ids:
            t = [end - i * H for i in range(40, -1, -1)]
            x = np.round(5 + np.cumsum(rng.choice([0, 0, 0, 0.1, -0.1, 0.2], len(t))), 1)
            keep = rng.random(len(t)) > 0.3
            V[g, "PREC"] = {a: float(b) for a, b, k in zip(t, x, keep) if k}
            V[g, "WTEQ"] = {}
            raw.append({"stationTriplet": f"{g}:CO:SNTL", "data": [{"stationElement": {"elementCode": "PREC"}, "values": [
                {"date": a.astimezone(ap.PST).strftime("%Y-%m-%d %H:%M"), "value": b} for a, b in V[g, "PREC"].items()]}]})
    live, _ = sc.gauge_water(end, end - 80 * H / 60, lambda *a: raw)
    mine = {code[s]: ap.mountain(V, ap.GAUGES[s], end - 24 * H, end - 3 * H)["gauge"] for s in ap.GAUGES}
    assert mine == live and any(v for v in live.values()), (mine, live)

# a drop is nothing, a missing one leaves the other two ways to what there is
assert ap.station(-0.3, 0.4) == {"gauge": 0, "pillow": 0.4, "average": 0.2, "higher": 0.4}
assert ap.station(0.3, None) == {"gauge": 0.3, "pillow": None, "average": 0.3, "higher": 0.3}
assert set(ap.station(None, None).values()) == {None}

# the hint: runs at two thirds, or this water at its line; more water at Snowmass; the line itself counts
row = {s: {"runs": 1.0, "gauge": 0.1, "pillow": 0.1} for s in ap.GAUGES}
row["Copper Mountain"]["pillow"], row["Aspen Snowmass"]["pillow"], row["Steamboat"]["runs"] = 0.35, 0.5, 4.0
assert ap.hinted(row) == ["Steamboat"] and ap.hinted(row, "pillow") == ["Copper Mountain", "Steamboat"]
assert ap.alone(row, "pillow", 2 / 3, 0.35) == [] and ap.alone(row, "pillow", None, 0.3) == ["Copper Mountain", "Aspen Snowmass"]

# the words
W = [("a", i) for i in range(50)] + [("b", i) for i in range(50)]
big = set(W[:10] + W[50:60])
live = set(W[:5] + W[50:55] + W[20:30])
assert ap.word(live, live | set(W[5:8]) | set(W[30:36]), 2 * 5, big) == "Better"
assert ap.word(live, live | set(W[5:8]) | set(W[30:37]), 10, big) == "No real difference"          # under one added night in three
assert ap.word(live, live | set(W[5:8]), 13, big) == "No real difference"           # a lower line on the gauge does as well
assert ap.word(live, live | set(W[5:7]), 10, big) == "No real difference"
assert ap.word(live, live - set(W[:3]), 10, big) == "Worse" and ap.word(live, live | set(W[30:37]), 10, big) == "Worse"
assert ap.word(live, live - set(W[20:27]), 10, big) == "Quieter" and ap.word(live, live - set(W[20:26]), 10, big) == "No real difference"
C = [(w, i) for w in "abc" for i in range(20)]
assert ap.word(set(C[:2] + C[20:22]), set(C[1:2] + C[21:22] + C[40:46]), 0, set(C)) == "No real difference"   # fewer in two winters

# the control: the line that points at as many nights, runs left alone
rows = {("a", i): {s: {"runs": 0.0, "gauge": i // 10 / 10 if s == "Copper Mountain" else 0.0} for s in ap.GAUGES} for i in range(50)}
big = {("a", i) for i in (45, 35, 36, 37, 38, 5)}
assert ap.lowered(rows, 20, big)[0] == 5 and ap.lowered(rows, 10, big)[0] == 1
assert ap.lowered(rows, 15, big) == (3, (0.4, 10, 1), (0.3, 20, 5))                                    # between two steps, in proportion

# the page's gauges are the page's
import json  # noqa: E402
page = {x["code"]: {int(s["triplet"].split(":")[0]) for s in x["stations"]} for x in json.loads((pathlib.Path(sc.__file__).parent / "obs.json").read_text())["sites"]}
assert all(set(g) == page[code[s]] for s, g in ap.PAGE.items())

# how often a big morning has more water, against counting every pair
x, y = np.round(rng.random(80), 1), rng.random(80) > 0.7
pairs = [(a > b) + (a == b) / 2 for a in x[y] for b in x[~y]]
assert abs(ap.beats(x, y) - np.mean(pairs)) < 1e-12
assert ap.closer(0.03, 0.01, 0.05, 2) == "Closer" and ap.closer(0.03, 0.01, 0.05, 1) == "Not shown" and ap.closer(0.0, -0.01, 0.01, 1) == "The same" and ap.closer(-0.03, -0.05, -0.01, 0) == "Further off"

# better water is found better, the same water is the same
n = 300
t = {}
for s in ap.THREE:
    fell = rng.gamma(1, 0.2, n)
    noisy = fell + rng.normal(0, 0.25, n)
    t[s] = np.arange(n) // 5, np.column_stack([noisy, fell, noisy, fell]), fell > 0.35
ap.DRAWS = 200
out, _ = ap.tracks(t, rng)
assert ap.closer(*out["pillow"][1:]) == "Closer" and out["average"][1] == 0 and ap.closer(*out["average"][1:]) == "The same"
print("ok")
