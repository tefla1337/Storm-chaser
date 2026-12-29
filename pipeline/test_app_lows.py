"""Tests for app_lows.py: python3 pipeline/test_app_lows.py   (needs numpy; no network)"""
import datetime as dt
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_lows as al  # noqa: E402
import app_maps as am  # noqa: E402

B = al.ROOM
LAT = np.arange(B["n"], B["s"] - 0.1, -B["step"])
LON = np.arange(B["w"], B["e"] + 0.1, B["step"])


def field(*lows, slope=4.0):
    """Heights falling northward, with a bowl (lon, lat, meters, degrees wide) for each low."""
    z = 5800 - slope * (LAT[:, None] - 30) + 0 * LON[None, :]
    for lon, lat, deep, wide in lows:
        z = z - deep * np.exp(-(((LON[None, :] - lon) / wide) ** 2 + ((LAT[:, None] - lat) / wide) ** 2))
    return z


def test_a_low_is_found_where_it_is_and_as_deep_as_it_is():
    lon, lat, deep = al.low(field((-112, 37, 100, 3)))
    assert abs(lon + 112) <= 0.5 and abs(lat - 37) <= 0.5 and 60 < deep < 100
    flat = al.low(field((-112, 37, 100, 3), slope=0))
    assert flat[:2] == [-112, 37] and 95 < flat[2] <= 100


def test_a_dip_that_is_not_cut_off_is_no_low():
    assert al.low(field()) is None
    assert al.low(field((-112, 37, 30, 6), slope=12)) is None        # the height falls away to the north of it: open
    assert al.low(field((-112, 37, 15, 3), slope=0)) is None          # under SHALLOW


def test_the_deepest_in_the_box_counts_and_one_outside_does_not():
    assert al.low(field((-120, 34, 60, 2), (-105, 40, 120, 2), slope=0))[:2] == [-105, 40]
    assert al.low(field((-140, 40, 200, 2), (-112, 37, 60, 2), slope=0))[:2] == [-112, 37]
    assert al.low(field((-90, 40, 200, 2), slope=0)) is None


def test_a_file_is_put_in_place_whole():
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "lows.json"
        p.write_text('{"run": "old"}')
        try:
            al.put(p, {"run": {1, 2}})                                # can't be written
        except TypeError:
            pass
        assert json.loads(p.read_text()) == {"run": "old"}
        al.put(p, {"run": "new"})
        assert json.loads(p.read_text()) == {"run": "new"} and [x.name for x in pathlib.Path(d).iterdir()] == ["lows.json"]


def test_heights_listed_before_their_file_is_up_do_not_count():
    was = am.get
    row = json.dumps({"param": "gh", "levelist": "500", "type": "pf", "_offset": 10, "_length": 5}).encode()
    try:
        for there, want in ((False, []), (True, [("x.grib2", (10, 14))])):
            am.get = lambda url, span=None, there=there, **_: row if url == "x.index" else b"G" if there else None
            assert al.ec_spans("x") == want
    finally:
        am.get = was


def test_both_models_come_from_one_run_and_a_run_not_whole_waits():
    was = al.spans, al.ec_spans, al.noaa_span
    now = dt.datetime(2026, 12, 28, 21, 10, tzinfo=al.UTC)
    try:
        al.ec_spans = lambda base: [1]
        al.noaa_span = lambda url: 1
        al.spans = lambda run, h: None if run.hour == 12 else {}
        try:
            al.newest(now)
            raise AssertionError("an empty answer is not a run")
        except RuntimeError:
            pass
        al.spans = lambda run, h: None if (run.day, run.hour) == (28, 12) else {"European": [1], "American": [1]}
        assert al.newest(now) == dt.datetime(2026, 12, 28, 0, tzinfo=al.UTC)
    finally:
        al.spans, al.ec_spans, al.noaa_span = was


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
