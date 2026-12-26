"""Tests for app_wind.py: python3 pipeline/test_app_wind.py   (no network)"""
import datetime as dt
import json
import math
import pathlib
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import app_wind as aw  # noqa: E402

RUN = dt.datetime(2026, 12, 23, 12, tzinfo=dt.timezone.utc)


def test_direction_is_where_the_wind_comes_from():
    """On the grid's own line (97.5 W) its axes are true north and east; west of it they are turned."""
    assert [round(aw.wind(u, v, -97.5)[1]) for u, v in ((10, 0), (0, 10), (-10, 0), (0, -10))] == [270, 180, 90, 0]
    # West of it, true north leans toward the grid's east (NOAA's own HRRR rotation), so a grid-west wind comes from a little south of west.
    turn = 8.65 * math.sin(math.radians(38.5))
    mph, way = aw.wind(10, 0, -106.15)
    assert round(mph, 1) == 22.4 and abs(way - (270 - turn)) < 0.01 and abs(aw.wind(0, 10, -106.15)[1] - (180 - turn)) < 0.01


def read(gone=(), had=None, down=False, utah=None):
    """top() with HRRR made up: 10 m/s from the west on its grid, a tenth of an inch of snow an hour. (the result, hours read, folder)"""
    asked, was = [], (al.newest, al.read, aw.utah)

    def fake(run, f, points, fields):
        asked.append(f)
        if f in gone:
            raise OSError("cut off")
        assert not set(points) & set(am.SITES)          # al.cell() remembers a cell by name, and holds the resorts' own
        return {"u": dict.fromkeys(points, 10.0), "v": dict.fromkeys(points, 0.0), "snow": dict.fromkeys(points, f * 0.00254), "sun": dict.fromkeys(points, 500.4),
                "temp": dict.fromkeys(points, 263.15)}
    out = pathlib.Path(tempfile.mkdtemp())
    if had:
        (out / "storm.json").write_text(json.dumps(had))

    def newest(now):
        if down:
            raise OSError("no answer")
        return RUN
    al.newest, al.read, aw.utah = newest, fake, lambda run: utah
    try:
        return aw.top(out, RUN), asked, out
    finally:
        al.newest, al.read, aw.utah = was


WHOLE = {"run": "2026-12-23T06:00Z", "gaps": 0, "maps": {}}


def test_every_hour_at_every_mountain():
    got, asked, out = read()
    assert sorted(asked) == list(range(1, 49)) and got["gaps"] == 0 and got["run"] == "2026-12-23T12:00Z" and set(got["maps"]) == set(aw.TOPS)
    cu, ab = got["maps"]["copper"], got["maps"]["abasin"]
    assert [k for k, m in got["maps"].items() if not m["tested"] or m["speed"] != "good"] == []
    assert [(k, m["side"]) for k, m in got["maps"].items() if m["side"] != "good"] == [("highlands", "rough")] and len(cu["hours"]) == 48
    assert cu["hours"][0]["t"] == "2026-12-23T13:00Z" and cu["hours"][-1]["t"] == "2026-12-25T12:00Z"
    assert cu["hours"][0]["mph"] == round(22.3694 * 0.81) and ab["hours"][0]["mph"] == round(22.3694 * 0.87)
    assert {h["snow"] for h in cu["hours"]} == {0.1} and cu["hours"][5]["sun"] == 500                          # an hour's snow, not the run's total
    assert ab["hours"][0]["temp"] == round(14 - 3.6 * 1.001)                                                     # 14 F at HRRR's ground, 1,001 ft below the top
    assert json.loads((out / "storm.json").read_text()) == got


def test_the_wind_is_read_at_the_station_and_the_rest_at_the_top():
    x = {f: {k: 0.0 for k in aw.POINTS} for f in aw.FIELDS} | {"temp": dict.fromkeys(aw.POINTS, 263.15)}
    x["u"]["abasin wind"], x["snow"]["abasin"], x["snow"]["abasin wind"] = 10.0, 0.0254, 9.9
    h = aw.hour("abasin", RUN, x, {})
    assert (h["mph"], h["snow"]) == (19, 1.0) and aw.POINTS["abasin wind"]["lat"] == 39.6245 and aw.POINTS["copper wind"]["lat"] == aw.TOPS["copper"]["lat"]


def test_southwest_wind_is_turned_at_copper_and_steamboat_only():
    calm = {f: {k: 0.0 for k in aw.POINTS} for f in aw.FIELDS} | {"temp": dict.fromkeys(aw.POINTS, 263.15)}

    def way(k, true, inches=0.02):                                                                                            # HRRR's own u and v for a wind from `true`
        a, b = (math.radians(q) for q in (true, math.degrees(math.sin(math.radians(38.5)) * math.radians(aw.POINTS[k + " wind"]["lon"] + 97.5))))
        e, n = -math.sin(a), -math.cos(a)
        calm["u"][k + " wind"], calm["v"][k + " wind"] = 10 * (e * math.cos(b) - n * math.sin(b)), 10 * (e * math.sin(b) + n * math.cos(b))
        calm["snow"][k] = inches / 39.3701
        return aw.hour(k, RUN, calm, {})["dir"]
    for k in aw.TOPS:
        assert [way(k, d) for d in (200, 205, 225, 245, 250)] == ([200, 160, 180, 200, 250] if k in ("copper", "steamboat") else [200, 205, 225, 245, 250]), k
    assert way("copper", 225, 0.01) == 225 and aw.hour("copper", RUN, calm, None)["dir"] == 225          # a dry hour, or snow not known (the 4 am page): as HRRR has it


def test_altas_speed_is_utahs_where_it_has_one():
    want = {am.iso(RUN + dt.timedelta(hours=f)): 60 + f for f in range(1, 48)}                                   # its last hour is missing
    plain, whole = read()[0], read(utah=want)[0]
    a, was = whole["maps"]["alta"], plain["maps"]["alta"]
    assert (a["source"], a["speed"], a["side"], a["tested"]) == ("University of Utah", "good", "good", True) and (was["source"], was["speed"]) == ("HRRR", "good")
    assert [h["mph"] for h in a["hours"]] == [*range(61, 108), was["hours"][-1]["mph"]]
    assert [h | {"mph": 0} for h in a["hours"]] == [h | {"mph": 0} for h in was["hours"]]                        # its side, snow, sun and temperature stay HRRR's
    assert {k: m for k, m in whole["maps"].items() if k != "alta"} == {k: m for k, m in plain["maps"].items() if k != "alta"}
    late, asked, out = read(had=plain, utah=want)                                                                # posted after HRRR was read: put in, HRRR not read again
    assert late == whole and not asked and json.loads((out / "storm.json").read_text()) == whole
    assert read(had=whole, utah={})[:2] == (whole, [])
    before = plain | {"run": "2026-12-23T06:00Z"}                                                                # the run held stays, and still gets Utah's
    for held in (read(had=before, utah=want, down=True), read(had=before, utah=want, gone={5}), read(had=plain | {"gaps": 1}, utah=want, gone={5})):
        assert held[0]["run"] in (before["run"], plain["run"]) and held[0]["maps"] == whole["maps"]


def text(run="12Z 23-DEC-2026", hours=48, first="AMB"):
    rows = [f"{f:3}  {(RUN - dt.timedelta(hours=7 - f)):%I %p %a %b %d %Y}   {'WNW' if f % 2 else ' NW'}{f + 5:02}G{f + 90}   NW10G17  NNW05G14   -8F" for f in range(1, hours + 1)]
    return "\n".join([f"BASED ON {run} INITIALIZED HRRR", "WINDS (MPH)", f"FHR  VALID MOUNTAIN TIME     {first}       ALT       IFF", *rows])


def test_utahs_text_is_read_only_when_it_is_this_runs_and_in_its_known_form():
    import io
    was = aw.urllib.request.urlopen
    try:
        for body, good in ((text(), True), (text(run="06Z 23-DEC-2026"), False), (text(hours=30), False), (text(first="ALT"), False), ("<html>gone", False)):
            aw.urllib.request.urlopen = lambda req, timeout, body=body: io.BytesIO(body.encode())
            got = aw.utah(RUN)
            assert got == ({am.iso(RUN + dt.timedelta(hours=f)): f + 5 for f in range(1, 49)} if good else None)

        def cut(req, timeout):
            raise aw.http.client.IncompleteRead(b"half")
        aw.urllib.request.urlopen = cut
        assert aw.utah(RUN) is None
    finally:
        aw.urllib.request.urlopen = was


def test_a_missing_hour_is_left_out_and_the_next_ones_snow_unknown():
    got = read(gone={5})[0]
    hours = {h["t"]: h["snow"] for h in got["maps"]["copper"]["hours"]}
    assert got["gaps"] == 1 and len(hours) == 47 and "2026-12-23T17:00Z" not in hours
    assert hours["2026-12-23T18:00Z"] is None and hours["2026-12-23T19:00Z"] == 0.1


def test_a_held_run_is_not_read_again_unless_it_has_a_gap():
    now = WHOLE | {"run": "2026-12-23T12:00Z"}
    assert read(had=now)[:2] == (now, [])
    assert len(read(had=now | {"gaps": 1})[1]) == 48 and len(read(had=WHOLE)[1]) == 48


def test_the_hours_since_the_lifts_closed_are_kept_from_the_run_before():
    """RUN is 5 am Mountain on Dec 23: the hours after 4 pm on Dec 22 stay, up to where RUN takes over."""
    was = [{"t": aw.am.iso(RUN + dt.timedelta(hours=h)), "snow": 0.5} for h in range(-20, 30)]
    had = WHOLE | {"maps": {"copper": {"tested": True, "hours": was}}}
    hours = read(had=had)[0]["maps"]["copper"]["hours"]
    assert [h["t"] for h in hours] == [aw.am.iso(RUN + dt.timedelta(hours=h)) for h in range(-12, 49)]        # 5 pm, the snow of 4 to 5, comes first
    assert {h["snow"] for h in hours[:13]} == {0.5} and hours[13]["snow"] == 0.1
    assert len(read(had=had | {"run": "2026-12-22T18:00Z"})[0]["maps"]["copper"]["hours"]) == 48              # from a run too old to show, none
    again = read(had={"run": "2026-12-23T12:00Z", "gaps": 1, "maps": {"copper": {"hours": hours}}})[0]["maps"]["copper"]["hours"]
    assert again == hours and len(read()[0]["maps"]["copper"]["hours"]) == 48


def test_a_bad_read_never_replaces_a_whole_run_from_today():
    old = WHOLE | {"run": "2026-12-22T18:00Z"}                           # 18 h: too old to keep, or to leave for the maps to read
    assert read(had=WHOLE, gone={5})[0] == WHOLE and read(had=WHOLE, down=True)[0] == WHOLE and read(had=old, gone={5})[0]["gaps"] == 1
    for had in (None, old, WHOLE | {"gaps": 3}):
        try:
            read(had=had, down=True)
            raise AssertionError("nothing to show should be an error")
        except OSError:
            pass
    was = al.newest
    out = pathlib.Path(tempfile.mkdtemp())
    (out / "storm.json").write_text(json.dumps(old))
    al.newest = lambda now: 1 / 0
    try:
        aw.top(out, RUN)
    except ZeroDivisionError:
        assert not (out / "storm.json").exists()
    finally:
        al.newest = was


def test_a_storm_mornings_feed_is_kept_once():
    """RUN is 5 am Mountain: 12 hours held since 4 pm and 11 to come before 4 pm."""
    def feed(copper, jackson, run="2026-12-23T12:00Z"):
        hours = lambda x: [{"t": am.iso(RUN + dt.timedelta(hours=h)), "snow": x, "mph": 20} for h in range(-20, 30)]
        return {"run": run, "gaps": 0, "maps": {"copper": {"side": "good", "hours": hours(copper)}, "jackson": {"side": "good", "hours": hours(jackson)}}}
    out = pathlib.Path(tempfile.mkdtemp()) / "data"
    out.mkdir()
    assert aw.keep(out, feed(0.2, 0.2), RUN - dt.timedelta(minutes=1)) is None and aw.keep(out, feed(0.2, 0.2), RUN + dt.timedelta(hours=6)) is None
    assert aw.keep(out, feed(0.1, 0.12), RUN) is None and not (out / "storm-days").exists()                    # 2.4" and 2.9"
    (out.parent / "maps").mkdir()
    (out.parent / "maps" / "version.txt").write_text("abc123\n")
    gap = lambda h: aw.keep(out.parent / "other", feed(0.2, 0.2) | {"gaps": 1}, RUN + dt.timedelta(hours=h))
    (out.parent / "other").mkdir()
    assert gap(3) is None and gap(4)["gaps"] == 1                                                                # 8 am: a whole feed may still come; 9 am: this one, then
    got = aw.keep(out, feed(0.1, 0.2), RUN + dt.timedelta(hours=1))                                             # a later build can be the first with 3"
    assert list(got["maps"]) == ["copper", "jackson"] and got["pages"] == "abc123" and got["maps"]["jackson"]["side"] == "good"
    assert [h["t"] for h in got["maps"]["jackson"]["hours"]][::23] == ["2026-12-23T00:00Z", "2026-12-23T23:00Z"]
    assert aw.keep(out, feed(0.5, 0.5, run="2026-12-23T18:00Z"), RUN + dt.timedelta(hours=5)) is None            # the morning's stays as it was
    assert json.loads((out / "storm-days" / "2026-12-23.json").read_text()) == got


def test_an_outage_is_given_up_on_early():
    """One reader at a time: with the build's own, a slow good hour can come after the fourth failure and be left alone too."""
    pool = aw.cf.ThreadPoolExecutor
    with mock.patch.object(aw.cf, "ThreadPoolExecutor", lambda n: pool(1)):
        try:
            read(gone=set(range(1, 49)))
            raise AssertionError("no hours should be an error")
        except RuntimeError:
            pass
        out, asked, _ = read(gone=set(range(5, 49)))
    assert asked == list(range(1, 5 + al.ENOUGH)) and out["gaps"] == 44
    one = {"run": "2026-12-23T12:00Z", "gaps": 1, "maps": {}}
    assert read(had=one, gone=set(range(5, 49)))[0] == one                  # a second try that went worse doesn't replace the first


def test_a_days_total_is_found_by_noaas_own_name_for_it():
    """The run total is listed as "0-23 hour acc" and then "0-1 day acc"."""
    was = al.am.get, al.am.grib
    asked = []
    lines = lambda f: "\n".join(f"{i}:{i * 10}:d=2026122312:ASNOW:surface:{w} acc fcst:" for i, w in enumerate((f"{f - 1}-{f} hour", "0-23 hour", "0-1 day", "0-25 hour", "0-2 day"), 1)) + "\n6:60:d:X:Y:Z:"
    import numpy as np
    al.am.get = lambda url, span=None, **_: asked.append(span) or b"x" if span else lines(int(url[-12:-10])).encode()
    al.am.grib = lambda b: (np.full((1, 1), 0.01234), np.zeros((1, 1)), np.zeros((1, 1)), None)
    try:
        got = [al.read(RUN, f, {"copper": {"lat": 0, "lon": 0}}, {"snow": aw.FIELDS["snow"]}) for f in (23, 24, 25, 48)]
    finally:
        al.am.get, al.am.grib = was
        al.CELLS.clear()
    assert [s[0] for s in asked] == [20, 30, 40, 50]
    assert got[0]["snow"]["copper"] == 0.01234             # half an inch in meters; rounded to 0.0 on Dec 23, it read as none


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
