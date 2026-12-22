#!/usr/bin/env python3
"""Offline checks for pipeline/avalanche.py. No network, no pytest: python3 pipeline/test_avalanche.py (exits 1 on a failure)."""
import contextlib
import copy
import datetime as dt
import io
import json
import pathlib
import sys
import types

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


REAL_GET, a.get = a.get, answers(PRODUCTS)     # no network


@contextlib.contextmanager
def frozen(now=NOW):
    """main() reads the clock itself: hold it at the fixture's time."""
    class Clock(dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return now.astimezone(tz)
    keep, a.dt = a.dt, types.SimpleNamespace(datetime=Clock, timedelta=dt.timedelta, timezone=dt.timezone)
    try:
        yield
    finally:
        a.dt = keep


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
    assert got["CABTP"] == ("Avalanche (CAIC, zone at Winter Park): considerable (3 of 5), top problem persistent slab, valid Mon 12/21 4:30 pm to Tue 12/22 4:30 pm MT; Wed 12/23: considerable (3 of 5). "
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
    assert "moderate (2 of 5), top problem persistent slab, valid Tue 12/22 6:59 am to Wed 12/23 12:00 am MT; Wed 12/23: moderate (2 of 5). Backcountry" in say("JHRV")
    assert "(3 of 5), top problem storm slab, valid" in say("SMASS")                                        # ranked first of two
    assert "top problem b," in says(changed(187841, forecast_avalanche_problems=[{"rank": 2, "name": "A"}, {"rank": 1, "name": "B"}]), "SMASS")
    utah = say("CLN")                                                                        # UAC gives neither
    assert "to Wed 12/23 6:13 am MT. Backcountry" in utah and "top problem" not in utah and "next day" not in utah, utah
    assert "12/23: high (4 of 5)" in says(changed(187837, danger=bands([1, 2, 3], [4, 3, None])), "CABTP")   # highest band, null left out
    for none in ([None] * 3, [-1] * 3, [0] * 3):
        got = says(changed(187837, danger=bands([1, 2, 3], none)), "CABTP")
        assert "top problem" in got and "4:30 pm MT; the next day's rating not posted. Back" in got and "12/23" not in got, got
    # a day nobody settled is not named: UAC if it starts giving bands, CAIC's long early-season period
    assert says(changed(187880, danger=bands([2] * 3, [3] * 3)), "CLN") == utah
    got = says(changed(187837, {"start_date": "2026-12-20T23:30:00+00:00"}), "CABTP")
    assert "Wed 12/23:" not in got and "MT; the next day's rating not read (this one covers more than a day). Back" in got, got


def test_forecast_in_force():
    old = changed(187853, {"end_date": "2026-12-22T17:00:00+00:00"})
    assert "12:00 am MT; the next day's rating not read. Backcountry" in says(old, "JHRV")                                   # ended: not used
    assert "top problem" not in says(changed(187837, {"status": "draft"}), "CABTP")
    summary = changed(187885, {"product_type": "summary", "end_date": "2026-12-25T07:00:00+00:00", "start_date": "2026-12-22T15:00:00+00:00"})
    assert says(summary, "JHRV") == say("JHRV")                                              # newer, but not a forecast
    both = changed(187767, {"end_date": "2026-12-23T07:00:00+00:00"})
    assert "top problem persistent slab" in says(both, "JHRV")                               # the newer of two


def test_disagreement():
    got = says(changed(187837, danger=bands([1, 4, 2], [3] * 3)), "CABTP")
    assert "high (4 of 5; the map feed says 3, the center's forecast 4: the higher is shown), top problem persistent slab, valid Mon" in got, got
    got = say("CABTP", danger="high", danger_level=4)
    assert "high (4 of 5; the map feed says 4, the center's forecast 3: the higher is shown), top problem persistent slab, valid Mon" in got, got
    assert "higher" not in say("CABTP")


def test_forecast_unreadable():
    alone = ("Avalanche (CAIC, zone at Winter Park): considerable (3 of 5), valid Mon 12/21 4:30 pm to Tue 12/22 4:30 pm MT; the next day's rating not read. "
             "Backcountry zone rating, not the ski area's. Problems: https://avalanche.state.co.us/")
    for broken in ({}, {"list": PRODUCTS["list"], "product": {}}, {"list": {"CAIC": []}}, changed(187837, danger=[{"valid_day": "current"}])):
        assert says(broken, "CABTP") == alone, says(broken, "CABTP")


def twins(rating, current, tomorrow, problem):
    """Winter Park's forecast (3 today, 3 tomorrow) plus a second one, for the same zone and period."""
    p = copy.deepcopy(PRODUCTS)
    first = next(x for x in p["list"]["CAIC"] if x["id"] == 187837)
    p["list"]["CAIC"].append({**first, "id": 1, "danger_rating": rating})
    p["product"]["1"] = {"danger": bands([current] * 3, [tomorrow] * 3), "forecast_avalanche_problems": [{"rank": 1, "name": problem}]}
    return p


def test_two_for_one_period():
    for flip in (False, True):                                                               # whichever is listed first
        def got(*second):
            p = twins(*second)
            if flip:
                p["list"]["CAIC"].reverse()
            return says(p, "CABTP")
        x = got(2, 2, 4, "Wet Slab")
        assert "considerable (3 of 5), top problem persistent slab, valid" in x and "Wed 12/23: high (4 of 5)" in x, x
        x = got(4, 4, 2, "Wet Slab")
        assert "high (4 of 5; the map feed says 3, the center's forecast 4: the higher is shown), top problem wet slab, valid" in x, x
        assert "Wed 12/23: considerable (3 of 5)" in x, x
    lost = twins(4, 4, 4, "Wet Slab")
    del lost["product"]["1"]                                                                 # one unreadable: the list's rating still counts
    x = says(lost, "CABTP")
    assert "high (4 of 5;" in x and "MT; the next day's rating not read. Back" in x and "top problem" not in x, x


def test_one_failure_is_enough():
    def run(fails):
        asked = []

        def urlopen(req, timeout):
            path = req.full_url.removeprefix(a.API)
            asked.append((path, timeout))
            if path.startswith(fails):
                raise TimeoutError("timed out")
            return io.StringIO(json.dumps({"features": ZONES} if "map-layer" in path else answers(PRODUCTS)(path)))
        keep, a.get, was = a.urllib.request.urlopen, REAL_GET, a.get
        a.urllib.request.urlopen = urlopen
        REAL_GET.cache_clear()
        a.FAILED.clear()
        try:
            with frozen(), contextlib.redirect_stdout(io.StringIO()) as out:
                assert a.main([]) == 0
        finally:
            a.urllib.request.urlopen, a.get = keep, was
            a.FAILED.clear()
        return asked, out.getvalue()
    for fails in ("/products?", "/product/"):
        asked, out = run(fails)
        assert asked[0] == ("/products/map-layer", 40) and {t for _, t in asked[1:]} == {20}, asked
        assert sum(p.startswith(fails) for p, _ in asked) == 1, asked
        assert "unavailable" not in out and out.count("the next day's rating not read.") == len(SITES) - 1, out   # all but UAC's


def test_run():
    def run(fetch, *argv):
        keep, a.fetch = a.fetch, fetch
        out = io.StringIO()
        try:
            with frozen(), contextlib.redirect_stdout(out):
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
