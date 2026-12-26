"""Tests for ski_day.py: python3 pipeline/test_ski_day.py   (no network)"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ski_day as sd  # noqa: E402

hours = lambda mph, way=90, temp=0: [{"t": "", "dir": d, "mph": m, "temp": temp} for m, d in zip(mph, way if isinstance(way, list) else [way] * 7)]
rows = lambda *x: [dict(zip(("resort", "lift", "status"), r)) for r in x]
LIST = rows(("Copper", "Storm King", "open"), ("Copper", "Sierra", "open"), ("Copper", "Super Bee", "open"), ("Copper", "Timberline Express", "open"), ("Copper", "Resolution", "closed"),
            ("Copper", "Three Bears", "closed"), ("Copper", "Alpine", "closed"), ("Copper", "Alpine", "open"), ("Copper", "Stinger/Tubing Hill", "closed"), ("Copper", "Rugrat", "closed"),
            ("Winter Park", "Panoramic Express", "Closed"), ("Winter Park", "Cirque Sled", "Closed"), ("Winter Park", "Super Gauge Express", "Open"), ("Winter Park", "Super Gauge Express", "Closed"))


def test_wind_chill_is_the_nws_chart():
    assert [round(sd.chill(*x)) for x in ((0, 15), (-5, 20), (30, 5), (10, 30))] == [-19, -29, 25, -12]
    assert sd.chill(5, 3) == 5 and sd.chill(55, 20) == 55


def test_direction_names_a_turn_only_when_there_is_one():
    assert sd.ways(hours([9] * 7, 45)) == "northeast" and sd.ways(hours([9] * 7, [350, 10, 350, 10, 10, 350, 5])) == "north"
    assert sd.ways(hours([20, 17, 12, 7, 7, 10, 12], [119, 119, 121, 122, 114, 348, 343])) == "southeast, then north"


def test_not_open_yet_is_closed_on_every_look():
    """Opened once: not on the list, even if closed since (every lift is, at night). Tubing, sleds and school lifts are never named."""
    shut, running = sd.lifts(LIST, "Copper")
    assert [n for n, _ in shut] == ["Three Bears", "Resolution"] and [n for n, _ in running] == ["Storm King", "Sierra", "Super Bee", "Timberline", "Alpine"]
    assert [[n for n, _ in x] for x in sd.lifts(LIST, "Winter Park")] == [["Panoramic"], ["Super Gauge"]]


def test_a_hold_needs_the_wind_and_names_only_upper_lifts_that_run():
    up = sd.lifts(LIST, "Copper")[1]
    assert sd.hold(hours([5, 20, 5, 5, 5, 5, 5]), up) == {"word": "none", "lifts": []}
    assert sd.hold(hours([5, 21, 5, 5, 5, 5, 5]), up) == {"word": "possible", "lifts": ["Storm King", "Sierra", "Super Bee"]}
    assert sd.hold(hours([26] * 7), up)["word"] == "possible" and sd.hold(hours([27] * 7), up)["word"] == "likely"


def test_a_basin_never_says_likely():
    up = [("Zuma", 12470)]
    assert sd.hold(hours([40] * 7), up)["word"] == "likely" and sd.hold(hours([40] * 7), up, True) == {"word": "possible", "lifts": ["Zuma"]} and sd.hold(hours([20] * 7), up, True)["word"] == "none"
    rows_ = rows(("A-Basin", "Zuma Lift", "open"), ("Copper", "Storm King", "open"))
    assert [sd.resort(s, hours([40] * 7), ["flat"] * 7, rows_, {})["hold"]["word"] for s in ("SCEC2", "CO070")] == ["possible", "likely"]


def test_ski_hours_have_their_own_factor():
    """Copper and A-Basin only, and only on this page: app_wind.py's own numbers stay."""
    import datetime as dt
    x = {"u": {}, "v": {}, "temp": {}, "sun": {}}
    for k in sd.aw.POINTS:
        x["u"][k], x["v"][k], x["temp"][k], x["sun"][k] = 0, -20 / sd.aw.MPH, 270, 0
    t = dt.datetime(2026, 12, 22, 16, tzinfo=dt.timezone.utc)
    assert [sd.aw.hour(k, t, x, None, sd.BY.get(k))["mph"] for k in ("winterpark", "copper", "abasin")] == [18, 14, 19]
    assert [sd.aw.hour(k, t, x, None)["mph"] for k in ("winterpark", "copper", "abasin")] == [18, 16, 17]


def test_one_resort():
    page = {"stake": {"in": [4, 5], "since": "5:20 pm"}, "gauge_in": 4, "more": {"9": [0.5, 1.5]}}
    got = sd.resort("CABTP", hours([20, 17, 12, 7, 7, 10, 12], temp=-5), ["flat"] * 7, LIST, page)
    assert got == {"temp": [-5, -5], "feels": -29, "feels_at": "9 am", "mostly": -24, "mph": [7, 20], "peak": "9 am", "from": "east", "rough": False, "light": "Flat all day", "shut": ["Panoramic"],
                   "hold": {"word": "none", "lifts": []}, "slides": True}
    basin = sd.resort("SCEC2", hours([5] * 7), ["flat"] * 3 + ["good"] * 4, LIST, {"stake": None, "gauge_in": 2, "more": {"9": [1, 1.5]}})
    assert sd.resort("SCEC2", hours([4, 5, 6, 7, 21, 8, 9]), ["flat"] * 7, LIST, {})["peak"] == "1 pm"
    assert not basin["rough"] and basin["light"] == "Flat until noon" and not basin["slides"] and basin["shut"] is None      # no list read is not "all open"
    assert sd.fresh({"stake": None, "gauge_in": None, "more": {"9": [9, 9]}}) is None and sd.fresh({"gauge_in": 9, "more": {}}) is None


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
            print("ok", k)
