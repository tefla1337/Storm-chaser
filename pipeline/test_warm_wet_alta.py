"""python3 pipeline/test_warm_wet_alta.py: how research/warm_wet_alta.py draws storms, bands, flow and layers, on invented data. No network."""
import datetime as dt
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import warm_wet_alta as ww  # noqa: E402

A = dt.date(2020, 1, 5)
DAY = [A + dt.timedelta(k) for k in range(8)]


def test_a_storm_ends_at_a_dry_or_absent_day_and_starts_in_season():
    days = {DAY[0]: (5, .5), DAY[1]: (1, .1), DAY[2]: (.5, .09), DAY[3]: (4, 1), DAY[5]: (4, 1), dt.date(2020, 4, 16): (9, 2), dt.date(2019, 11, 14): (9, 2), dt.date(2019, 11, 16): (9, 2)}
    assert ww.runs(days) == [[dt.date(2019, 11, 16)], [DAY[0], DAY[1]], [DAY[3]], [DAY[5]]]


def test_bands_and_flow_at_their_edges():
    assert [ww.band(t) for t in (-10, -9.9, -7.5, -7.4, -5, -4.9)] == ["-10 and colder", "-7.5 to -10", "-7.5 to -10", "-5 to -7.5", "-5 to -7.5", "warmer than -5"]
    wind = lambda d: (-np.sin(np.radians(d)), -np.cos(np.radians(d)))  # noqa: E731
    assert [ww.flow(*wind(d)) for d in (199, 201, 279, 281, 339, 341)] == ["other", "SW-W", "SW-W", "NW", "NW", "other"]


def test_a_storm_is_weighed_by_water_and_needs_its_air():
    days = {DAY[0]: (6, 1.), DAY[1]: (20, 1.)}
    air = {DAY[0]: [(1., -4, 10, 0, 10, 6, 9, 8)], DAY[1]: [(1., -12, 10, 0, 10, 20, 15, 16)]}
    s = ww.storm(DAY[:2], days, air)
    assert (s["r"], s["t"], s["warm"], s["flow"], s["utah"], s["finish"]) == (13, -8, False, "SW-W", 12, "colder")
    assert ww.storm(DAY[:2], days, {DAY[0]: air[DAY[0]]}) is None
    assert ww.storm(DAY[:2], {DAY[0]: (20, 1.), DAY[1]: (6, 1.)}, {DAY[0]: air[DAY[1]], DAY[1]: air[DAY[0]]})["finish"] == "upside"


def test_thirds_split_a_board_by_its_water():
    a = np.zeros((2, 8))
    a[:, 0], a[:, 1], a[:, 5] = (1, 2), (-12, -4), (14, 14)          # one part cold at 14 to 1, two parts warm at 7
    assert np.allclose(ww.thirds(a), (.25, .5))


def test_the_wettest_three_days():
    days = {d: (1, w) for d, w in zip(DAY, (.2, 1, .1, 1, .5))}
    assert ww.wettest3(DAY[:5], days) == DAY[1:4] and ww.wettest3(DAY[:2], days) == DAY[:2]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("ok")
