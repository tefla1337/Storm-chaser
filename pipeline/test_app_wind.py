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


def read(gone=(), had=None, down=False):
    asked, was = [], (al.newest, al.read)

    def fake(run, f, points, fields):
        asked.append(f)
        if f in gone:
            raise OSError("cut off")
        assert set(points) == {"KCCU", "K0CO"} and not set(points) & set(am.SITES)       # al.cell() would hand back the resort's cell
        return {"u": {"KCCU": 10.0, "K0CO": 20.0}, "v": {"KCCU": 0.0, "K0CO": 0.0}}
    out = pathlib.Path(tempfile.mkdtemp())
    if had:
        (out / "wind.json").write_text(json.dumps(had))
    def newest(now):
        if down:
            raise OSError("no answer")
        return RUN
    al.newest, al.read = newest, fake
    try:
        return aw.top(out, RUN), asked, out
    finally:
        al.newest, al.read = was


def test_every_hour_is_kept_with_the_hills_factor():
    got, asked, out = read()
    assert sorted(asked) == list(range(1, 49)) and got["gaps"] == 0 and got["run"] == "2026-12-23T12:00Z"
    cu, wp = got["hours"]["CO070"], got["hours"]["CABTP"]
    assert len(cu) == len(wp) == 48 and cu[0]["t"] == "2026-12-23T13:00Z" and cu[-1]["t"] == "2026-12-25T12:00Z"
    assert cu[0]["mph"] == round(22.3694 * 0.81) and wp[0]["mph"] == round(44.7388 * 0.92)
    assert json.loads((out / "wind.json").read_text()) == got


def test_a_held_run_is_not_read_again_unless_it_has_a_gap():
    whole = {"run": "2026-12-23T12:00Z", "gaps": 0, "hours": {}}
    assert read(had=whole)[:2] == (whole, [])
    assert len(read(had=whole | {"gaps": 1})[1]) == 48 and len(read(had=whole | {"run": "2026-12-23T06:00Z"})[1]) == 48


def test_a_missing_hour_is_left_out_and_counted():
    got = read(gone={5})[0]
    assert got["gaps"] == 1 and len(got["hours"]["CO070"]) == 47 and "2026-12-23T17:00Z" not in [h["t"] for h in got["hours"]["CO070"]]
    try:
        read(gone=set(range(1, 49)))
        raise AssertionError("no hours should be an error")
    except RuntimeError:
        pass


def test_a_bad_read_never_replaces_a_whole_run_from_today():
    whole = {"run": "2026-12-23T06:00Z", "gaps": 0, "hours": {}}
    assert read(had=whole, gone={5})[0] == whole and read(had=whole, down=True)[0] == whole
    assert read(had=whole | {"run": "2026-12-22T18:00Z"}, gone={5})[0]["gaps"] == 1          # 18 h old: the new one, with its gap
    for had in (None, whole | {"run": "2026-12-22T18:00Z"}, whole | {"gaps": 3}):
        try:
            read(had=had, down=True)
            raise AssertionError("nothing to show should be an error")
        except OSError:
            pass


def test_an_outage_is_given_up_on_early():
    """One reader at a time: with the build's four, a slow good hour can come after the fourth failure and be left alone too."""
    pool = aw.cf.ThreadPoolExecutor
    with mock.patch.object(aw.cf, "ThreadPoolExecutor", lambda n: pool(1)):
        try:
            read(gone=set(range(1, 49)))
        except RuntimeError:
            pass
        out, asked, _ = read(gone=set(range(5, 49)))
    assert asked == list(range(1, 5 + aw.ENOUGH)) and out["gaps"] == 44


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
