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
PRODUCTS = json.loads((HERE / "fixtures" / "avalanche" / "products.json").read_text(encoding="utf-8"))
NOW = dt.datetime(2026, 12, 22, 18, 1, tzinfo=dt.timezone.utc)   # when the fixture was read, 11:01 am MT
SITES = a.sites()


def answers(products):
    def get(path):
        if path.startswith("/products?avalanche_center_id="):
            return products["list"][path.split("=")[1].split("&")[0]]
        return products["product"][path.removeprefix("/product/")]
    return get


a.get = answers(PRODUCTS)     # no network


def changed(pid, listed=None, **fields):
    """The fixture's forecasts with one of them changed."""
    p = copy.deepcopy(PRODUCTS)
    p["product"][str(pid)].update(fields)
    next(x for xs in p["list"].values() for x in xs if x["id"] == pid).update(listed or {})
    return p


def says(products, code, now=NOW, **props):
    keep, a.get = a.get, answers(products)
    try:
        return say(code, now, **props)
    finally:
        a.get = keep


def bands(current, tomorrow):
    return [dict(zip(("lower", "middle", "upper"), v), valid_day=d) for d, v in (("current", current), ("tomorrow", tomorrow))]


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
    assert got["CABTP"] == ("Avalanche (CAIC, zone at Winter Park): considerable (3 of 5), valid Mon 12/21 4:30 pm to Tue 12/22 4:30 pm MT; Wed 12/23: considerable (3 of 5). Top problem: persistent slab. "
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


    for product, word in (("watch", "watch"), ("special", "notice")):
        assert f"shows an avalanche {word} here: read it" in say("CLN", warning={"product": product})


def test_tomorrow():
    assert "to Wed 12/23 12:00 am MT; Wed 12/23: moderate (2 of 5). Top problem: persistent slab." in say("JHRV")
    assert "Top problem: storm slab." in say("SMASS")                                        # ranked first of two
    assert "Top problem: b." in says(changed(187841, forecast_avalanche_problems=[{"rank": 2, "name": "A"}, {"rank": 1, "name": "B"}]), "SMASS")
    utah = say("CLN")                                                                        # UAC gives neither
    assert "to Wed 12/23 6:13 am MT. Backcountry" in utah and "Top problem" not in utah, utah
    assert "12/23: high (4 of 5)" in says(changed(187837, danger=bands([1, 2, 3], [4, 3, None])), "CABTP")   # highest band, null left out
    for none in ([None] * 3, [-1] * 3, [0] * 3):
        got = says(changed(187837, danger=bands([1, 2, 3], none)), "CABTP")
        assert "4:30 pm MT. Top problem" in got and "12/23" not in got, got
    # a day nobody settled is not named: UAC if it starts giving bands, CAIC's long early-season period
    assert says(changed(187880, danger=bands([2] * 3, [3] * 3)), "CLN") == utah
    assert "Wed 12/23:" not in says(changed(187837, {"start_date": "2026-12-20T23:30:00+00:00"}), "CABTP")


def test_forecast_in_force():
    old = changed(187853, {"end_date": "2026-12-22T17:00:00+00:00"})
    assert "12:00 am MT. Backcountry" in says(old, "JHRV")                                   # ended: not used
    assert "Top problem" not in says(changed(187837, {"status": "draft"}), "CABTP")
    summary = changed(187885, {"product_type": "summary", "end_date": "2026-12-25T07:00:00+00:00", "start_date": "2026-12-22T15:00:00+00:00"})
    assert says(summary, "JHRV") == say("JHRV")                                              # newer, but not a forecast
    both = changed(187767, {"end_date": "2026-12-23T07:00:00+00:00"})
    assert "Top problem: persistent slab" in says(both, "JHRV")                              # the newer of two


def test_disagreement():
    got = says(changed(187837, danger=bands([1, 4, 2], [3] * 3)), "CABTP")
    assert "high (4 of 5; the map feed says 3, the center's forecast 4: the higher is shown), valid Mon" in got, got
    got = say("CABTP", danger="high", danger_level=4)
    assert "high (4 of 5; the map feed says 4, the center's forecast 3: the higher is shown), valid Mon" in got, got
    assert "higher" not in say("CABTP")


def test_forecast_unreadable():
    alone = ("Avalanche (CAIC, zone at Winter Park): considerable (3 of 5), valid Mon 12/21 4:30 pm to Tue 12/22 4:30 pm MT. "
             "Backcountry zone rating, not the ski area's. Problems: https://avalanche.state.co.us/")
    for broken in ({}, {"list": PRODUCTS["list"], "product": {}}, {"list": {"CAIC": []}}, changed(187837, danger=[{"valid_day": "current"}])):
        assert says(broken, "CABTP") == alone, says(broken, "CABTP")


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
