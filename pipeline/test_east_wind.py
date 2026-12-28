#!/usr/bin/env python3
"""Checks for east_wind.py and the control wind fetch_flow.py saves for it. No network. Run from anywhere: python3 pipeline/test_east_wind.py   (exits 1 on the first failure)"""
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import east_wind as ew  # noqa: E402
import fetch_flow as ff  # noqa: E402

CFG = json.loads((HERE / "flow.json").read_text())


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def steps(start, winds, mean=None):
    """One step each 6 hours from start; winds, the control member's, and mean, the average: (degrees, knots) or None."""
    return [{"valid": f"{start + dt.timedelta(hours=6 * i):%Y-%m-%dT%H:%MZ}", "control": w and list(w), "mean": m and list(m)} for i, (w, m) in enumerate(zip(winds, mean or winds))]


def run(winds, mean=None, name="2026122800"):
    return {"model": ew.MODEL, "run": name, "sites": {ew.SITE: {"steps": steps(dt.datetime.strptime(name, "%Y%m%d%H"), winds, mean)}}}


MORNING, DAY = dt.date(2026, 12, 30), dt.datetime(2026, 12, 29, 12)
near = lambda a, b: abs(a - b) < .01  # noqa: E731

# ---------- the wind over one report's day ----------
d, kt = ew.wind(steps(DAY, [(90, 10)] * 5), MORNING, "control")
check(near(d, 90) and near(kt, 10), "a steady east wind is an east wind of the same speed")
d, kt = ew.wind(steps(DAY, [(350, 10), (10, 10), (350, 10), (10, 10), (350, 10)]), MORNING, "control")
check(d < 1 or d > 359, "winds either side of north average to north, not to south")
d, kt = ew.wind(steps(DAY, [(90, 40), (270, 10), (270, 10), (270, 10), (270, 10)]), MORNING, "control")
check(near(d, 270) and near(kt, .875 * 10 - .125 * 40), "the first and last step count half: 40 kt of east at one end lose to 10 kt of west in the rest")
check(ew.wind(steps(DAY, [(90, 10)] * 4), MORNING, "control") is None and ew.wind(steps(DAY, [(90, 10)] * 2 + [None] + [(90, 10)] * 2), MORNING, "control") is None, "a day with a step missing has no answer")
check(ew.wind(steps(DAY, [(90, 10)] * 5, [(270, 10)] * 5), MORNING, "mean")[0] > 269, "the average's wind is read by its own name")
check(ew.mean([90, 90, 270], [10, 20, 6]) == [90, 8] and ew.mean([350, 10], [10, 10])[0] in (0, 360) and ew.mean([90, 90], [10]) is None and ew.mean([], []) is None, "members average as vectors; one without a direction leaves no average")
check([ew.east(x) for x in (349.9, 350, 0, 90, 179.9, 180, 270)] == [False, True, True, True, True, False, False], "east runs from 350 round through 0 to just under 180")

# ---------- the same as the test behind the card ----------
try:
    import numpy as np
    sys.path.insert(0, str(HERE.parent / "research"))
    import colorado_misses as cm
except ImportError:
    print("skip  the test's own average (needs numpy and research/colorado_misses.py)")
else:
    rng = np.random.default_rng(1)
    for _ in range(200):
        w = [(float(a), float(s)) for a, s in zip(rng.uniform(0, 360, 5), rng.uniform(1, 40, 5))]
        a, s = np.radians([x[0] for x in w]), np.array([x[1] for x in w])
        share = cm.over_day([0, 6, 12, 18, 24])
        u, v = float(share @ (-s * np.sin(a))), float(share @ (-s * np.cos(a)))
        if abs((ew.wind(steps(DAY, w), MORNING, "control")[0] - cm.bearing(u, v) + 180) % 360 - 180) > .01:
            check(False, "the wind is the one the test used")
    check(ew.WEST == cm.WEST, "the wind and the edges are the ones the test used")

# ---------- the line ----------
west = [(270, 15)] * 45


def some(first, last, w=(80, 12)):
    """A west wind but for the steps first to last."""
    return [w if first <= i <= last else (270, 15) for i in range(45)]


x = ew.line(run(west), ff.compass)
check("): none (00z run, reports Wed 12/30 to Tue 1/5)." in x and "EAST" not in x, "no east wind: the line says none, and for which reports")
fri = some(14, 18)                                              # 12Z Dec 31 to 12Z Jan 1
x = ew.line(run(west, fri), ff.compass)
check("**EAST for the report of Fri 1/1 (E 12 kt)**: the card" in x and "Sat 1/2" not in x and "Thu 12/31" not in x and "control run" not in x, "one day of east wind in the average marks that report only, whatever the control run says")
x = ew.line(run(fri, west), ff.compass)
check("): none; in the control run but not in the average for Fri 1/1 (E 12 kt; average W): lean low, no cut (" in x and "EAST" not in x, "the control run alone is a reason to lean low, never a cut")
x = ew.line(run(some(2, 14)), ff.compass)
check("Wed 12/30 (E 12 kt; two days out: lean low, no cut), Thu 12/31 (E 12 kt)**" in x and "12/29" not in x, "two days out is named with no cut, tomorrow's report isn't named")
x = ew.line(run(west[:20]), ff.compass)
check("none; not known: Sat 1/2, Sun 1/3, Mon 1/4, Tue 1/5 (" in x, "reports past the end of the run are named as not known")
check("not known: Wed 12/30" not in (x := ew.line(run([None] * 45, fri), ff.compass)) and "EAST for the report of Fri 1/1" in x and "no such wind saved" in ew.line(run(fri, [None] * 45), ff.compass), "the average decides alone; without it nothing is said to be none")
check("not known" in ew.line(None, ff.compass) and "no such wind saved" in ew.line(run([None] * 45), ff.compass), "no run, or a run saved before these winds were: not known, never none")

# ---------- fetch_flow saves it and prints it ----------
t0, k = dt.datetime(2026, 12, 28), 24 * 9
hours = [f"{t0 + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}" for i in range(k)]


def response(suffix=""):
    h = {"time": hours}
    for var, own, others in (("wind_speed_700hPa", 12, 30), ("wind_direction_700hPa", 85, 265), ("temperature_700hPa", -8, -8), ("precipitation", 0, 0), ("geopotential_height_700hPa", 3100, 3100)):
        h |= {var + suffix: [own] * k, **{f"{var}_member{m:02d}{suffix}": [others] * k for m in range(1, 31)}}
    return {"latitude": 40.5, "longitude": -106.5, "hourly": h}


for sfx in ("", "_ncep_gefs05"):
    s = ff.reduce_site(response(sfx), ew.MODEL, t0.replace(tzinfo=dt.timezone.utc), .5, sfx)["steps"]
    check(all(x["control"] == [85, 12] and x["mean"] == [265, 28.6] for x in s), f"the control member's own wind and the members' average are saved (key suffix {sfx!r})")
s2 = ff.reduce_site(response(), "ecmwf_ifs025_ensemble", t0.replace(tzinfo=dt.timezone.utc), .5, "")["steps"]
check(not any("control" in x or "mean" in x for x in s2), "and for the American ensemble only")
page = ff.render_trend(CFG, {ew.MODEL: {"2026122800": {"model": ew.MODEL, "run": "2026122800", "fetched": "2026-12-28T06:00+00:00", "sites": {ew.SITE: {"grid": [40.5, -106.5], "steps": s, "days": {}}}}}})
check("in the control run but not in the average for Wed 12/30 (E 12 kt; average W), Thu 12/31" in page and page.index("Colorado's east wind") < page.index("## CLN"), "trend.md carries the line above the places")
page = ff.render_trend(CFG, {"ecmwf_ifs025_ensemble": {"2026122800": {"model": "x", "run": "2026122800", "fetched": "2026-12-28T06:00+00:00", "sites": {}}}})
check("not known, no run" in page, "without an American run the page says it isn't known")
print("all good")
