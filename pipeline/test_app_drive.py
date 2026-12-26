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
SKY = [("DEN", NOW - dt.timedelta(minutes=5), "", "10")]
ROAD = "station,obtime,tfs0,tfs0_text\n"


def x(last3=0.0, temp=20, snow=0.0, both=None, most=None):
    return {"snow": snow, "nbm": 0.0, "last3": last3, "both3": last3 if both is None else both, "most3": last3 if most is None else most, "temp": temp, "gust": 5, "vis": 10}


def sensor(state, hours=1, temp=20):
    return {"state": state, "temp": temp, "at": ad.am.iso(NOW - hours * H)}


def rows(state, when="2026-12-22 10:05:00"):
    return ROAD + "".join(f"{c},{when},20.5,{state}\n" for c in {c for v in ad.SPOTS.values() for c in v[5]})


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
            mock.patch.object(ad, "reports", lambda now: SKY), mock.patch.object(ad.rn, "held", lambda: None), mock.patch.object(ad.baf, "Client", lambda **k: None), mock.patch.object(ad.baf, "Grid", lambda p: None):
        yield


def test_the_way_up():
    go = lambda f, s: ad.road(f, ad.readings("idaho", {"CO190": s}, NOW + 2 * H), True, True)  # noqa: E731
    assert go(x(0.3), sensor("Dry")) == go(x(), sensor("Ice")) == go(x(0.1), sensor("Snow", temp=31)) == "snow"
    assert go(x(0.3), sensor("Dry", temp=34)) == go(x(), sensor("Snow", temp=31)) == go(x(0.1), sensor("Dry")) == "maybe"
    assert go(x(0.1), sensor("Dry", temp=34)) == go(x(), sensor("Moist")) == go(x(0.1), sensor("Dry", temp=None)) == "wet"
    assert go(x(), sensor("Dry")) == "clear" and go(x(0.3, 36), sensor("Dry")) == "clear", "too warm for snow"
    assert go(x(), sensor("Ice", 6)) == "unknown" and go(x(0.3), sensor("Dry", 6)) == "maybe", "an old reading doesn't count"


def test_the_way_home_goes_by_the_forecast():
    go = lambda f: ad.road(f, [sensor("Ice", -3)], True, False)  # noqa: E731
    assert [go(x(0.6)), go(x(0.6, 30)), go(x(0.6, both=0.2)), go(x(0.1)), go(x(0, most=0.1)), go(x())] == ["snow", "maybe", "maybe", "wet", "wet", "clear"]
    assert go(None) == "unknown", "a missing forecast is never a clear road"
    alone = {"nbm": None, "both3": 0}
    assert [go(x(v) | alone) for v in (0, 0.1, 0.6)] == ["unknown", "wet", "maybe"], "nor is HRRR alone"


def test_a_second_look_at_the_way_home():
    noon = NOW + 8.5 * H                                               # passing at 12:25; hours=-6.5 is a reading at 10:25
    go = lambda f, state, temp=20, hours=-6.5, k="copper": ad.expect(k, f, {c: sensor(state, hours, temp) for c in ad.SPOTS[k][5]}, {}, None, noon, False)  # noqa: E731
    assert [go(f, "Dry") for f in (x(0.6), x(0.6, 30), x(0.1), x(), x(1.0))] == ["maybe", "wet", "wet", "clear", "snow"], "a bare road takes much more snow"
    assert [go(f, "Ice") for f in (x(0.6), x(0.6, 30), x(0.05), x(0, most=0.1), x(0, most=0.08), x())] == ["snow", "maybe", "maybe", "maybe", "wet", "wet"], "never dry where the sensor says ice"
    assert go(x(), "Ice", 26) == go(x(), "Ice", None) == "clear", "warm pavement, or none given"
    assert go(x(0.1), "Snow", 26) == go(x(0.1), "Snow", None) == "wet", "warm pavement, or none given"
    assert go(x(0.6), "Dry", hours=-5.5) == "snow", "9:25 is too early to count"
    assert go(x(0.6), "Dry", k="berthoud") == "snow" and go(x(0.1) | {"nbm": None, "both3": 0}, "Snow") == "wet", "no sensor of its own, or no NBM: as at 4 am"
    with tempfile.TemporaryDirectory() as out, noaa(up=lambda m, r: r <= NOW - 1.5 * H):
        d = ad.drive(out, NOW, lambda now: rows("Dry"))
        assert d["sure"]["home"] == ad.SURE["home"] and set(d["sure"]) == {"up", "home", "estimated"} and not any(s["again"] for s in d["trips"]["CO070"]["home"]["spots"])
        d = ad.drive(out, NOW + 7.6 * H, lambda now: rows("Dry", "2026-12-22 17:20:00"))
        assert d["sure"]["home"] == ad.SURE["again"] and [s["again"] for s in d["trips"]["CABTP"]["home"]["spots"]] == [False, False, True, True, False, True, True] and not any(s["again"] for s in d["trips"]["CABTP"]["up"]["spots"])
    whole = ad.together
    def short(h, n):                                                   # NBM gone for the hour ending 1 pm only
        return whole(h, {t: v for t, v in n.items() if t != "2026-12-22T20:00Z"})
    with tempfile.TemporaryDirectory() as out, noaa(up=lambda m, r: r <= NOW - 1.5 * H), mock.patch.object(ad, "together", short):
        d = ad.drive(out, NOW + 7.6 * H, lambda now: rows("Dry", "2026-12-22 17:20:00"))
        assert any(s["again"] for s in d["trips"]["CO070"]["home"]["spots"]) and d["sure"]["home"].startswith("Less sure than usual"), "a gap in NBM is still said"


def test_road_spots_never_share_a_grid_cell_with_a_summit():
    """app_light remembers cells by point name, and both read the same grid in one build."""
    import app_maps
    import app_wind
    assert not set(ad.POINTS) & (set(app_wind.POINTS) | set(app_maps.SITES))


def test_a_spot_with_no_sensor_is_estimated_from_the_two_beside_it():
    go = lambda f, *states: ad.road(f, [sensor(s) for s in states], False, True)  # noqa: E731
    assert go(x(), "Snow", "Ice") == go(x(0.1), "Dry", "Snow") == go(x(0.3), "Wet", "Dry") == "snow", "snow leading up to it, or wet below and snow on the pass"
    assert go(x(), "Snow", "Dry") == go(x(0.1), "Wet", "Dry") == go(x(0.3), "Dry", "Dry") == "maybe"
    assert go(x(), "Wet", "Dry") == "wet" and go(x(), "Dry", "Dry") == "clear" and go(x(0.3, 36), "Wet", "Wet") == "wet"
    assert go(x(), "Dry") == go(None, "Dry", "Dry") == go(x()) == "unknown", "one dry neighbor says nothing"
    assert set(ad.SPOTS) - ad.OWN == {"floyd", "eisenhower", "berthoud", "winterpark", "loveland", "keystone", "abasin"} and all(len(ad.SPOTS[k][5]) == 2 for k in set(ad.SPOTS) - ad.OWN)


def test_denver_says_what_the_table_says():
    date = dt.date(2026, 12, 22)

    def say(hrrr, nbm, late=(0, 0), gone=()):
        """hrrr, nbm: inches an hour until 9 am; late: the two from noon to 1 pm. Snow shown is NBM's early and HRRR's late."""
        hours = {}
        for h in range(5, 19):
            a, b = (hrrr, nbm) if h < 10 else late if h == 13 else (0, nbm and 0)
            b = None if h in gone else b
            hours[ad.am.iso(ad.at(date, dt.time(h)))] = {"spots": {"denver": {"snow": a if b is None or h > 9 else b, "hrrr": a, "nbm": b, "lo": None if b is None else min(a, b), "hi": None if b is None else max(a, b)}}}
        return ad.denver(hours, date)["says"]
    assert say(0, 0.05) == "Light snow in Denver 4 am to 9 am, up to 0.2\" in all."
    assert say(0, 0.05, (0.2, 0)) == "Light snow in Denver 4 am to 9 am, snow possible noon to 1 pm, about 0.2\" in all."
    assert say(0.4, 0) == "Snow possible in Denver 4 am to 9 am, up to 2.0\" in all.", "the model not shown counts too"
    assert say(0, 0, (0, 0.4)) == "Snow possible in Denver noon to 1 pm, up to 0.4\" in all."
    assert say(0.1, 0.2) == "Snow in Denver 4 am to 9 am, 0.5 to 1.0\" in all." and say(0, 0).startswith("No snow forecast in Denver")
    assert say(0.4, 0, gone=(18,)).startswith("Snow possible in Denver 4 am to 9 am, up to 2.0\" in all. NBM is missing"), "one missing hour doesn't hide the rest"
    assert say(0.4, None, (0, None)).startswith("Snow in Denver 4 am to 9 am, about 2.0\" in all. NBM is missing")
    assert say(0, None) == "No snow forecast in Denver from 4 am to 6 pm. NBM is missing for some of these hours, so snow is easier to miss."


def test_what_was_seen_corrects_the_sensors():
    saw = lambda level, hours=1: {"idaho": [{"level": level, "words": "", "at": ad.am.iso(NOW - hours * H), "read": ad.am.iso(NOW - min(hours, 1) * H), "from": "x"}]}  # noqa: E731
    go = lambda f, look, s=None: ad.expect("idaho", f, {"CO190": s} if s else {}, look, None, NOW + 2 * H, True)  # noqa: E731
    assert go(x(), saw("snow"), sensor("Dry")) == "snow" and go(x(), saw("spots"), sensor("Dry")) == "spots", "a dry sensor under a snowy road"
    assert go(x(), saw("wet"), sensor("Ice", 2)) == "wet" and go(x(), saw("clear"), sensor("Snow", 2)) == "clear", "an older snowy sensor on a road seen bare"
    assert go(x(), saw("clear", 2), sensor("Snow", 0)) == "snow" and go(x(0.3), saw("clear"), sensor("Dry")) == "snow", "it has turned since, or snow is on the way"
    assert go(x(0.1), saw("clear")) == "wet" and go(x(0.3), saw("spots")) == "spots" and go(None, saw("clear")) == "unknown" and go(None, saw("spots")) == "spots"
    assert go(x(), saw("snow", 8), sensor("Dry")) == "snow" and go(x(), saw("snow", 14), sensor("Dry")) == "clear" and go(x(), saw("clear", 4)) == "unknown", "snow still listed counts for longer"
    late = {"idaho": [y | {"read": ad.am.iso(NOW - 4 * H)} for y in saw("snow", 4)["idaho"]]}
    assert go(x(), late, sensor("Dry")) == "clear", "a list read too long ago"
    both = {"idaho": saw("snow", 14)["idaho"] + saw("spots")["idaho"]}
    assert go(x(), both, sensor("Dry")) == "spots", "an old report never hides a fresh camera"
    beside = {"CO191": sensor("Snow", 0), "CO124": sensor("Snow", 0)}
    pas = lambda level: ad.expect("berthoud", x(0.2), beside, {"berthoud": saw(level)["idaho"]}, None, NOW + 2 * H, True)  # noqa: E731
    assert pas("wet") == pas("spots") == "snow", "both sensors beside it have turned since"
    assert ad.expect("idaho", x(), {}, saw("snow"), None, NOW + 9 * H, False) == "clear", "the way home goes by the forecast"


def test_snow_falling_around_denver():
    m = dt.timedelta(minutes=1)
    got = [("DEN", NOW - 2 * m, "-SN", "10+"), ("DEN", NOW - 60 * m, "", "10+"), ("FNL", NOW - 10 * m, "-SN BR", "1.25"), ("APA", NOW - 2 * m, "", "10+"), ("BJC", NOW - 50 * m, "-SN", "3"), ("BJC", NOW - 9 * m, "", "10+"),
           ("LMO", NOW + 5 * m, "SN", "1"), ("EIK", NOW - 90 * m, "SN", "1")]
    air = ad.snowing(got, NOW)
    assert air["now"] == ["DEN", "FNL"] and air["hour"] == ["DEN", "BJC", "FNL"] and air["says"] == "Snowing now at Denver's airport and Fort Collins as of 3:53 am."
    assert ad.snowing(got[3:4], NOW)["says"] == "No snow falling at the airports around Denver as of 3:53 am." and ad.snowing([], NOW) is None
    go = lambda f, k="denver", a=air: ad.expect(k, f, {"CO220": sensor("Dry", temp=36), "CO190": sensor("Dry", temp=36)}, {}, a, NOW + 2 * H, True)  # noqa: E731
    assert not ad.snowing([("DEN", NOW, "BLSN", "3")], NOW)["now"]
    assert go(x(0.08)) == "maybe" and go(x(0.08), a=None) == go(x(0.08), "idaho") == go(x(0.01)) == go(x(0.08, 36)) == "clear"


def test_a_look_in_the_words():
    places = ["Denver", "Golden", "Georgetown", "Copper"]
    spot = lambda n, road, look: {"name": n, "road": road, "snow": 0.0, "hi": 0.0, "falling": "none", "fresh": True, "own": True, "estimated": False, "look": look, "looked": "2026-12-22T10:50Z" if n != "Copper" else "2026-12-22T09:00Z"}  # noqa: E731
    say = lambda *r: ad.says([spot(n, a, b) for n, (a, b) in zip(places, r)], places, True, False, NOW)  # noqa: E731
    assert say(("clear", "clear"), ("spots", "spots"), ("snow", "snow"), ("snow", "snow")) == "Snow-covered road from Georgetown up, as of 2:00 am. Icy or snow-packed spots at Golden, as of 3:50 am. No snow forecast to be falling as you pass."
    assert say(("clear", "clear"), ("snow", None), ("spots", "spots"), ("spots", "spots")).startswith("Icy or snow-packed spots from Georgetown up, as of 2:00 am. Snow on the road likely at Golden.")


def test_closures_on_the_way():
    leave = NOW + 1.3 * H
    row = lambda name, way, a, b: {"read": ad.am.iso(NOW), "closed": [{"road": name, "way": way, "from": a, "to": b, "at": "2026-12-22T10:45Z"}]}  # noqa: E731
    go = lambda code, got, up=True, t=leave, now=NOW: ad.shut(got, code, t, up, now)  # noqa: E731
    assert go("CO070", row("I-70", "westbound", 213, 216)) == "I-70 is closed westbound from milepost 213 to 216, as of 3:45 am. " and not go("CO070", row("I-70", "eastbound", 213, 216))
    assert go("CO070", row("I-70", "eastbound", 213, 216), False) and not go("CABTP", row("I-70", "westbound", 213, 216))
    assert go("CABTP", row("US 40", None, 244, 257)) and go("SCEC2", row("US 6", None, 226, 229.9)) and go("SCEC2-tunnel", row("US 6", "eastbound", 209, 216))
    assert not go("SCEC2-tunnel", row("US 6", "westbound", 209, 216)) and go("SCEC2-tunnel", row("US 6", "westbound", 209, 216), False)
    assert go("CO070", row("I-70", "eastbound", 213, 216), False, leave + 7 * H) == "I-70 was closed eastbound from milepost 213 to 216, as of 3:55 am. "
    assert ad.stamp(ad.when("2026-12-22T00:15Z"), NOW) == "5:15 pm yesterday" and ad.stamp(NOW, NOW) == "3:55 am" and ad.stamp(NOW - 72 * H, NOW) == "3:55 am on Dec 19"
    assert not go("SCEC2-tunnel", row("US 6", None, 219.9, 229.9)), "the way around Loveland Pass doesn't use it"
    assert go("SCEC2-tunnel", row("US 6", None, 219.5, 221)) and go("SCEC2-tunnel", row("US 6", None, 220, 223)) and go("SCEC2-tunnel", row("US 6", None, 209, 229.9)), "below A-Basin it does"
    assert go("CO070", row("I-70", "westbound", 213, 216), now=NOW + 6 * H) == "I-70 was closed westbound from milepost 213 to 216, as of 3:55 am. "
    assert go("CABTP", None) == "" and not go("CO070", row("I-70", None, 213, 216), t=leave + 24 * H), "today's closure isn't tomorrow's"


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
    spot = lambda n, road, snow=0.0, up=True: {"name": n, "road": road, "snow": snow, "hi": snow, "falling": ad.falling(snow), "fresh": True, "own": n != "Copper", "estimated": up and n == "Copper", "look": None, "looked": None}  # noqa: E731
    say = lambda roads, snow=0.0, up=True: ad.says([spot(n, k, snow, up) for n, k in zip(places, roads)], places, up, False)  # noqa: E731
    assert say(["clear"] * 4) == "Dry road likely. No snow forecast to be falling as you pass. Copper is estimated: no road sensor there."
    assert "one of the two models" in ad.says([spot("Denver", "clear") | {"hi": 0.03}], places[:1], True, False)
    two = ad.says([spot(n, "clear") | {"estimated": True} for n in places[:3]], places[:3], True, False)
    assert two.endswith("Denver, Golden and Georgetown are estimated: no road sensor there.")
    assert say(["clear", "maybe", "snow", "snow"], 0.4) == "Snow on the road likely from Georgetown up. Possible at Golden. Falling hardest at Denver, about 0.4\" an hour. Copper is estimated: no road sensor there."
    assert say(["maybe"] * 4, up=False).startswith("Snow on the road possible all the way from Denver. No snow")
    assert say(["wet", "wet", "maybe", "clear"]).startswith("Snow on the road possible at Georgetown. Wet from Denver to Golden. No snow") and "Maybe wet at Copper" in say(["clear", "clear", "clear", "wet"])
    assert "Light snow falling, most at Denver." in say(["clear"] * 4, 0.05)
    assert say(["snow", "maybe", "snow", "clear"]).startswith("Snow on the road likely in places from Denver to Georgetown. No snow")
    assert say(["clear", "clear", "clear", "unknown"]).startswith("Not known at Copper: no recent reading from the road sensors.")
    assert "Not known at Golden: no recent reading" in say(["clear", "unknown", "clear", "clear"])
    assert "Not known from Georgetown up: NBM is missing." in say(["wet", "wet", "unknown", "unknown"], up=False)
    late = [spot(n, "unknown") | {"fresh": False} for n in places]
    assert ad.says(late, places, True, True).startswith("Too early for the pavement sensors") and ad.says(late, places, True, False).startswith("No recent enough reading")
    assert "could not be read" in ad.says([spot("Denver", "clear"), spot("Golden", "unknown") | {"falling": None}], places[:2], True, False)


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
        assert d["denver"]["stretches"] == [[4, 9], [9, 18]] and d["denver"]["says"] == "Snow in Denver 4 am to 9 am, snow 9 am to 6 pm, 1.4 to 2.8\" in all. No snow falling at the airports around Denver as of 3:50 am." and d["air"]["now"] == [] and d["look"] is None and "status" not in d
        assert d["spots"]["berthoud"]["now"] == {"state": "Dry", "temp": 20, "at": "2026-12-22T10:05Z", "near": "the Empire turnoff", "station": "the Empire turnoff"}
        assert [b["station"] for b in d["spots"]["berthoud"]["beside"]] == ["the Empire turnoff", "Herman Gulch"] and d["spots"]["berthoud"]["estimated"]
        assert d["spots"]["denver"]["now"]["station"] == "Denver" and not d["spots"]["denver"]["estimated"]
        row = d["table"]["eisenhower"]
        assert list(d["table"]) == ["denver", "floyd", "berthoud", "eisenhower"] and [y["hour"] for y in row["hours"]] == [4, 5, 6, 7, 8]
        assert [y["pass"] for y in d["table"].values()] == ["5:15", "5:41", "6:18", "6:12"] and row["estimated"] and not d["table"]["denver"]["estimated"]
        assert row["hours"][0] == {"hour": 4, "lo": 0.1, "hi": 0.2, "temp": 20, "word": "Snow", "road": "maybe"} and row["home"] == {"lo": 0.3, "hi": 0.6}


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
        assert d["sure"]["home"].startswith("Less sure than usual") and "clear" not in {y["road"] for t in d["trips"].values() for y in t["home"]["spots"]}
        assert d["spots"]["denver"]["now"] is None and d["sure"]["up"].startswith("Less sure than usual, without NBM's snow and a fresh reading")
        assert "No recent enough reading" in d["trips"]["CO070"]["up"]["says"] and d["table"]["denver"]["home"] is None and d["table"]["denver"]["hours"][0]["word"] is None
        with noaa(up=lambda m, r: False):                    # tomorrow, NOAA down: yesterday's drive must not stay up
            try:
                ad.drive(out, NOW + 24 * H, lambda now: rows("Dry"))
                raise AssertionError("no forecast was passed off as one")
            except RuntimeError:
                pass
        assert not (pathlib.Path(out) / "drive.json").exists()


def test_a_broken_reading_is_said_and_left_out():
    good = {"road": "I-70", "way": None, "from": 213, "to": 216, "at": "2026-12-22T10:40Z"}
    whole = {"read": "2026-12-22T10:50Z", "source": "COtrip", "law": None, "reports": [], "cameras": {}}
    rows_ = ["x", None, {}, good | {"from": "213"}, good | {"to": None}, good | {"at": "soon"}, good | {"way": 3}]
    for bad in [{"read": "2026-12-22T10:50Z"}, [1], {"read": "yesterday"}, whole | {"closed": None}, whole | {"closed": {}}] + [whole | {"closed": [good, r]} for r in rows_]:
        with tempfile.TemporaryDirectory() as out, noaa(up=lambda m, r: r <= NOW - 1.5 * H):
            d = ad.drive(out, NOW, lambda now: rows("Dry"), seen=lambda: bad)
            assert d["look"] is None and "road reports and cameras" in d["problems"][0]


def test_a_closure_read_at_four_still_shows_late_in_the_morning():
    seen = lambda: {"read": "2026-12-22T10:50Z", "source": "COtrip", "law": None, "closed": [{"road": "I-70", "way": "eastbound", "from": 213, "to": 216, "at": "2026-12-22T10:40Z"}], "reports": [], "cameras": {}}  # noqa: E731
    for late in (0, 6.5):
        with tempfile.TemporaryDirectory() as out, noaa(up=lambda m, r: r <= NOW - 1.5 * H):
            d = ad.drive(out, NOW + late * H, lambda now: rows("Dry"), seen=seen)
            assert d["trips"]["CO070"]["home"]["says"].startswith("I-70 was closed eastbound from milepost 213 to 216, as of 3:50 am. ") and "closed" not in d["trips"]["CO070"]["up"]["says"]
            assert (d["look"] is None) == bool(late), "the looks themselves are too old by then"


def test_the_day_turns_at_four():
    assert ad.the_day(dt.datetime(2026, 12, 22, 22, 59, tzinfo=UTC)) == dt.date(2026, 12, 22) and ad.the_day(dt.datetime(2026, 12, 22, 23, tzinfo=UTC)) == dt.date(2026, 12, 23)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
