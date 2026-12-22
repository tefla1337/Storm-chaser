#!/usr/bin/env python3
"""Offline checks for pipeline/avalanche.py. No network, no pytest: python3 pipeline/test_avalanche.py (exits 1 on a failure)."""
import contextlib
import copy
import datetime as dt
import io
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import avalanche as a  # noqa: E402

ZONES = json.loads((HERE / "fixtures" / "avalanche" / "map_layer.json").read_text(encoding="utf-8"))["features"]
NOW = dt.datetime(2026, 12, 22, 18, 1, tzinfo=dt.timezone.utc)   # when the fixture was read, 11:01 am MT
SITES = a.sites()


def say(code, now=NOW, zones=ZONES, **props):
    zones = copy.deepcopy(zones)
    for z in zones:
        z["properties"].update(props)
    return a.line(code, *SITES[code], zones, now)


def gone(text, why):
    assert "): unavailable (" in text and why in text and "Look: https://" in text, text
    assert "of 5" not in text and ", valid " not in text, text


def test_every_site():
    got = {c: say(c) for c in SITES}
    assert got["CABTP"] == ("Avalanche (CAIC, zone at Winter Park): considerable (3 of 5), valid Mon 12/21 4:30 pm to Tue 12/22 4:30 pm MT. "
                            "Backcountry zone rating, not the ski area's. Problems: https://avalanche.state.co.us/"), got["CABTP"]
    want = {"CLN": "(UAC, Salt Lake at Alta/Snowbird): moderate (2", "JHRV": "(BTAC, Tetons at Jackson Hole): moderate (2",
            "GTFM": "(BTAC, Tetons at Grand Targhee): moderate (2", "STORM": "(CAIC, zone at Steamboat): moderate (2",
            "SCEC2": "(CAIC, zone at A-Basin): considerable (3", "CO070": "(CAIC, zone at Copper): considerable (3",
            "SMASS": "(CAIC, zone at Aspen/Snowmass): considerable (3"}
    for c, w in want.items():
        assert w in got[c], got[c]


def test_resort_point_not_plume_site():
    flow = {s["code"]: s for s in json.loads((HERE / "flow.json").read_text(encoding="utf-8"))["sites"]}
    assert SITES["CABTP"][1] == flow["CABTP"]["fcst_point"] and SITES["CLN"][1]["lat"] == flow["CLN"]["lat"]


def test_times_are_utc():
    assert a.clock(a.when("2026-12-21T23:30:00")) == "Mon 12/21 4:30 pm"
    assert a.clock(a.when("2026-04-27T22:30:00")) == "Mon 4/27 4:30 pm"      # summer time: the feed moves, 4:30 pm doesn't
    assert a.when("2026-12-21T23:30:00") == a.when("2026-12-21T16:30:00-07:00")
    assert a.clock(a.when("2026-12-23T07:00:00")) == "Wed 12/23 12:00 am"


def test_period():
    end = dt.datetime(2026, 12, 22, 23, 30, tzinfo=dt.timezone.utc)
    assert "considerable" in say("CABTP", end - dt.timedelta(minutes=1))
    gone(say("CABTP", end), "ended Tue 12/22 4:30 pm MT")
    gone(say("CABTP", dt.datetime(2026, 12, 21, 23, 29, tzinfo=dt.timezone.utc)), "starts Mon 12/21 4:30 pm MT")
    gone(say("CABTP", end_date=None), "no valid period")


def test_no_rating():
    gone(say("CABTP", danger="no rating", danger_level=-1), "no rating posted")
    gone(say("CABTP", off_season=True), "off season")
    gone(say("CABTP", danger="low"), "disagrees")
    gone(say("CABTP", end_date="soon"), "could not be read")


def test_zone():
    gone(say("CABTP", zones=[z for z in ZONES if z["properties"]["center_id"] != "CAIC"]), "no zones at this point")
    gone(say("CABTP", zones=ZONES + ZONES), "2 zones at this point")
    ring = lambda r: [[-r, -r], [r, -r], [r, r], [-r, r], [-r, -r]]
    hole = {"type": "Polygon", "coordinates": [ring(3), ring(1)]}
    assert a.inside(hole, 2, 0) and not a.inside(hole, 0, 0) and not a.inside(hole, 4, 0)
    assert a.inside({"type": "MultiPolygon", "coordinates": [hole["coordinates"], [ring(0.5)]]}, 0, 0)


def test_warning():
    assert "avalanche warning" not in say("CLN")
    for props in ({}, {"danger": "no rating", "danger_level": -1}):          # shown with or without a rating
        assert "**The feed also shows an avalanche warning here: read it.**" in say("CLN", warning={"product": "warning"}, **props)


def test_run():
    def run(fetch, *argv):
        keep, a.fetch = a.fetch, fetch
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                assert a.main(list(argv)) == 0
        finally:
            a.fetch = keep
        return out.getvalue().splitlines()

    def broken():
        raise TimeoutError("timed out")
    lines = run(broken)
    assert len(lines) == len(SITES)
    for x in lines:
        gone(x, "feed failed: TimeoutError")
    assert "(UAC," in lines[0] and "(BTAC," in lines[1] and "(CAIC," in lines[-1], lines
    assert len(run(lambda: ZONES, "CABTP", "CLN")) == 2


if __name__ == "__main__":
    bad = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"ok   {name}")
            except Exception as e:  # noqa: BLE001
                bad += 1
                print(f"FAIL {name}: {e!r}")
    sys.exit(1 if bad else 0)
