"""Tests for app_drive.py: python3 pipeline/test_app_drive.py   (no network)"""
import contextlib
import datetime as dt
import json
import pathlib
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_drive as ad  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
NOW = dt.datetime(2026, 12, 22, 10, 55, tzinfo=UTC)          # 3:55 am Mountain
ROAD = "station,obtime,tfs0,tfs0_text\n"


def x(last3=0.0, temp=20, snow=0.0, both=None, most=None):
    return {"snow": snow, "last3": last3, "both3": last3 if both is None else both, "most3": last3 if most is None else most, "temp": temp, "gust": 5, "vis": 10}


def sensor(state, hours=1, temp=20):
    return {"state": state, "temp": temp, "at": ad.am.iso(NOW - hours * H)}


def rows(state, when="2026-12-22 10:05:00"):
    return ROAD + "".join(f"{c},{when},20.5,{state}\n" for c in {v[5] for v in ad.SPOTS.values()})


@contextlib.contextmanager
def noaa(gone=(), up=lambda model, run: True, asked=None):
    """HRRR with 0.1" an hour at 20 F and NBM with 0.2", made up. gone: HRRR leads that can't be read."""
    def read(run, f, points, fields):
        (asked if asked is not None else []).append((run, f))
        if f in gone:
            raise OSError("gone")
        return {"snow": {k: f * 0.1 / 39.3701 for k in points}, "temp": dict.fromkeys(points, 266.48), "gust": dict.fromkeys(points, 10.0), "vis": dict.fromkeys(points, 16093.4)}

    def get(url, span=None):
        model = "HRRR" if "hrrr." in url else "NBM"
        day, z = url.split("hrrr." if model == "HRRR" else "blend.")[1][:8], url.split(".t")[1][:2]
        return b"" if up(model, dt.datetime.strptime(day + z, "%Y%m%d%H").replace(tzinfo=UTC)) else None
    nbm = lambda client, grid, run, todo: ({p: dict.fromkeys(ad.SPOTS, 0.2) for p in todo}, [])  # noqa: E731
    with mock.patch.object(ad.al, "read", read), mock.patch.object(ad.al, "get", get), mock.patch.object(ad.srs, "nbm_hours", nbm), \
            mock.patch.object(ad.baf, "Client", lambda **k: None), mock.patch.object(ad.baf, "Grid", lambda p: None):
        yield


def test_the_way_up():
    go = lambda f, s, near=None: ad.road(f, s, near, NOW + 2 * H, True)  # noqa: E731
    assert go(x(0.3), sensor("Dry")) == go(x(), sensor("Ice")) == go(x(0.1), sensor("Snow", temp=31)) == "snow"
    assert go(x(0.3), sensor("Dry", temp=34)) == go(x(), sensor("Snow", temp=31)) == go(x(0.1), sensor("Dry")) == "maybe"
    assert go(x(0.1), sensor("Dry", temp=34)) == go(x(), sensor("Moist")) == go(x(0.1), sensor("Dry", temp=None)) == "wet"
    assert go(x(), sensor("Dry")) == "clear" and go(x(0.3, 36), sensor("Dry")) == "clear", "too warm for snow"
    assert go(x(), sensor("Ice", 6)) == "unknown" and go(x(0.3), sensor("Dry", 6)) == "maybe", "an old reading doesn't count"


def test_the_way_home_goes_by_the_forecast():
    go = lambda f, s=sensor("Ice", -3): ad.road(f, s, None, NOW + 9 * H, False)  # noqa: E731
    assert [go(x(0.6)), go(x(0.6, 30)), go(x(0.6, both=0.2)), go(x(0.1)), go(x(0, most=0.1)), go(x())] == ["snow", "maybe", "maybe", "wet", "wet", "clear"]
    assert go(None) == "unknown", "a missing forecast is never a clear road"


def test_road_spots_never_share_a_grid_cell_with_a_summit():
    """app_light remembers cells by point name, and both read the same grid in one build."""
    import app_maps
    import app_wind
    assert not set(ad.POINTS) & (set(app_wind.POINTS) | set(app_maps.SITES))


def test_a_spot_with_no_sensor_of_its_own_is_never_called_clear_early():
    now = NOW + 2 * H
    assert ad.road(x(), None, None, now, True) == ad.road(x(), sensor("Dry"), "Herman Gulch", now, True) == ad.road(x(), sensor("Wet"), "Herman Gulch", now, True) == "unknown"
    assert ad.road(x(), sensor("Snow"), "Herman Gulch", now, True) == "snow"
    for k in ("floyd", "berthoud", "eisenhower", "loveland", "winterpark", "keystone", "abasin"):
        assert ad.SPOTS[k][6], k


def test_the_pavement_table():
    text = ROAD + "A,2026-12-22 10:05:00,30,Wet\nA,2026-12-22 09:55:00,27,Snow\nA,2026-12-22 09:45:00,,Snow\nA,2026-12-22 08:30:00,,Dry\nA,2026-12-22 08:20:00,,Dry\nA,2026-12-22 08:10:00,,Dry\n"
    text += "B,2026-12-22 07:00:00,,Ice\nC,2026-12-22 10:05:00,,\nD,2026-12-22 11:30:00,,Ice\n"
    assert ad.pavement(text, NOW) == {"A": {"state": "Snow", "temp": 28, "at": "2026-12-22T10:05Z"}}, "old, blank and future readings are not used"
    try:
        ad.pavement("<html>busy</html>", NOW)
        raise AssertionError("a page that isn't the table was read as no sensors")
    except ValueError:
        pass


def test_the_words():
    places = ["Denver", "Golden", "Georgetown", "Copper"]
    spot = lambda n, road, snow=0.0: {"name": n, "road": road, "snow": snow, "falling": ad.falling(snow), "fresh": True, "own": n != "Copper"}  # noqa: E731
    say = lambda roads, snow=0.0, up=True: ad.says([spot(n, k, snow) for n, k in zip(places, roads)], places, up, False)  # noqa: E731
    assert say(["clear"] * 4) == "Dry road likely. No snow forecast to be falling as you pass."
    assert say(["clear", "maybe", "snow", "snow"], 0.4) == "Snow on the road likely from Georgetown up. Possible at Golden. Falling hardest at Denver, about 0.4\" an hour."
    assert say(["maybe"] * 4, up=False).startswith("Snow on the road possible all the way from Denver. No snow")
    assert say(["wet", "wet", "maybe", "clear"]).startswith("Snow on the road possible at Georgetown. Wet from Denver to Golden. No snow")
    assert say(["snow", "maybe", "snow", "clear"]).startswith("Snow on the road likely in places from Denver to Georgetown. No snow")
    assert say(["clear", "clear", "clear", "unknown"]).startswith("Not known at Copper: no road sensor there.")
    assert "Not known at Golden: no recent reading" in say(["clear", "unknown", "clear", "clear"])
    late = [spot(n, "unknown") | {"fresh": False} for n in places]
    assert ad.says(late, places, True, True).startswith("Too early for the pavement sensors") and ad.says(late, places, True, False).startswith("No recent enough reading")
    assert "could not be read" in ad.says([spot("Denver", "clear"), spot("Golden", "unknown") | {"falling": None}], places, True, False)


def test_a_whole_morning():
    with tempfile.TemporaryDirectory() as out, noaa(up=lambda m, r: r <= NOW - 1.5 * H):
        d = ad.drive(out, NOW, lambda now: rows("Dry"))
        assert d == json.loads((pathlib.Path(out) / "drive.json").read_text()) and not d["problems"] and d["day"] == "2026-12-22"
        assert d["run"] == "2026-12-22T09:00Z" and len(d["hours"]) == 14
        first, late = d["hours"]["2026-12-22T13:00Z"], d["hours"]["2026-12-22T17:00Z"]
        assert first["snowFrom"] == "NBM" and first["spots"]["denver"] == {"snow": 0.2, "last3": 0.6, "temp": 20, "gust": 22, "vis": 10.0, "hrrr": 0.1, "nbm": 0.2, "lo": 0.1, "hi": 0.2, "both3": 0.3, "most3": 0.6}
        assert late["snowFrom"] == "HRRR" and late["spots"]["denver"]["snow"] == 0.1 and late["spots"]["denver"]["last3"] == 0.3
        assert d["hours"]["2026-12-22T16:00Z"]["snowFrom"] == "NBM", "through the hour ending 9 am"
        up, home = d["trips"]["CO070"]["up"], d["trips"]["CO070"]["home"]
        assert [up["spots"][0]["clock"], up["spots"][-1]["clock"], up["spots"][-1]["name"]] == ["5:15", "6:33", "Copper"]
        assert [home["spots"][0]["clock"], home["spots"][0]["name"], home["spots"][-1]["name"], home["spots"][-1]["clock"]] == ["12:00", "Copper", "Denver", "1:18"]
        assert d["denver"]["stretches"] == [[4, 18]] and d["denver"]["says"] == "Snow in Denver 4 am to 6 pm, about 1.9\" in all."
        assert d["spots"]["berthoud"]["now"] == {"state": "Dry", "temp": 20, "at": "2026-12-22T10:05Z", "near": "Herman Gulch"}
        row = d["table"]["eisenhower"]
        assert list(d["table"]) == ["denver", "floyd", "berthoud", "eisenhower"] and [y["hour"] for y in row["hours"]] == [4, 5, 6, 7, 8]
        assert row["hours"][0] == {"hour": 4, "lo": 0.1, "hi": 0.2, "temp": 20, "word": "Snow", "road": "snow"} and row["home"] == {"lo": 0.3, "hi": 0.6}


def test_a_run_is_read_once_and_a_gap_again():
    with tempfile.TemporaryDirectory() as out:
        ok = lambda m, r: r <= NOW - 1.5 * H  # noqa: E731
        with noaa(gone=(16,), up=ok):
            d = ad.drive(out, NOW, lambda now: rows("Dry"))
            assert len(d["hours"]) == 13 and "1 hours of HRRR's 09z" in d["problems"][0]
        with noaa(up=ok, asked=(asked := [])):
            assert len(ad.drive(out, NOW, lambda now: rows("Dry"))["hours"]) == 14 and {f for _, f in asked} == {13, 15, 16}
        with noaa(up=ok, asked=(asked := [])):
            ad.drive(out, NOW, lambda now: rows("Snow"))
            assert not asked


def test_a_later_run_keeps_the_hours_it_cannot_give():
    with tempfile.TemporaryDirectory() as out:
        with noaa(up=lambda m, r: r <= NOW - 1.5 * H):
            ad.drive(out, NOW, lambda now: rows("Dry"))
        with noaa():
            d = ad.drive(out, NOW + 4 * H, lambda now: rows("Dry", "2026-12-22 14:05:00"))      # the 5 am run is out
        assert d["hours"]["2026-12-22T14:00Z"]["run"] == "2026-12-22T09:00Z" and d["hours"]["2026-12-22T15:00Z"]["run"] == "2026-12-22T12:00Z" and len(d["hours"]) == 14


def test_failures_are_said():
    def broken(now):
        raise OSError("no answer")
    with tempfile.TemporaryDirectory() as out:
        with noaa(up=lambda m, r: m == "HRRR" and r <= NOW - 1.5 * H):
            d = ad.drive(out, NOW, broken)
        assert [p.split(":")[0] for p in d["problems"]] == ["NBM not read", "pavement sensors not read"] and d["hours"]["2026-12-22T13:00Z"]["snowFrom"] == "HRRR"
        assert d["spots"]["denver"]["now"] is None and d["sure"]["up"].startswith("Less sure than usual, without NBM's snow and a fresh reading")
        assert "No recent enough reading" in d["trips"]["CO070"]["up"]["says"] and d["table"]["denver"]["home"] is None and d["table"]["denver"]["hours"][0]["word"] is None
        with noaa(up=lambda m, r: False):                    # tomorrow, NOAA down: yesterday's drive must not stay up
            try:
                ad.drive(out, NOW + 24 * H, lambda now: rows("Dry"))
                raise AssertionError("no forecast was passed off as one")
            except RuntimeError:
                pass
        assert not (pathlib.Path(out) / "drive.json").exists()


def test_the_day_turns_at_four():
    assert ad.the_day(dt.datetime(2026, 12, 22, 22, 59, tzinfo=UTC)) == dt.date(2026, 12, 22) and ad.the_day(dt.datetime(2026, 12, 22, 23, tzinfo=UTC)) == dt.date(2026, 12, 23)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
