"""research/heavy_last.py: the two temperatures, the ranks and the words of the reading, on made-up mornings."""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import heavy_last as h  # noqa: E402


def test_steps_take_the_newest_run_and_end_at_the_report():
    d = dt.date(2025, 1, 10)
    runs = {dt.date(2025, 1, 8): {"t": {n: -n for n in range(6, 49, 6)}, "p": {n: .5 for n in range(6, 49, 6)}}}
    assert h.steps(runs, d) is None                      # 12z on the 10th is hour 60: too old
    runs[dt.date(2025, 1, 9)] = {"t": {n: n for n in range(6, 49, 6)}, "p": {n: 3 for n in range(6, 49, 6)}}
    assert h.steps(runs, d) == [(18, 1), (24, 1), (30, 1), (36, 1)]


def test_a_mild_start_and_a_cold_finish_part_the_two_rules():
    whole, last = h.air([(-2, 1), (-4, 1), (-9, 1), (-11, 1)])
    assert whole == -6.5 > h.LINE > last == -10
    assert h.air([(-2, 1), (-4, 1), (-9, 0), (-11, 0)]) == (-3, -3)          # a dry finish leaves the storm's own
    assert h.air([(-2, 1), (-4, 1), (-9, .2), (-11, .2)])[1] == h.air([(-2, 1), (-4, 1), (-9, .2), (-11, .2)])[0]


def test_the_reading_finds_the_rule_the_snow_was_made_from():
    g = np.random.default_rng(1)
    n = 900
    place, winters = np.repeat(["a", "b", "c"], n // 3), np.tile(np.arange(2005, 2025), n // 20)
    first, last = g.normal(-7, 3, n), g.normal(-8, 3, n)
    whole = (first + last) / 2
    for made, says in ((last, "the last hours do better"), (whole, "the whole storm does better"), (g.normal(size=n), "can't tell")):
        rank = h.order(-made + g.normal(0, 2, n), place)
        assert h.verdict(h.closer(whole, last, rank, place, winters, 200), h.parted(whole > h.LINE, last > h.LINE, rank, winters, 200), h.both(whole, last, rank, place, winters)) == says


def test_order_and_rode():
    assert list(h.order(np.array([5., 10, 10, 20]), np.array(["a"] * 4))) == [.125, .5, .5, .875]
    one = np.ones(2)
    assert h.rode(np.array([True, False]), np.array([2., 4]), np.array(["a", "a"]), one) == 1
    assert h.rode(np.array([True, True]), np.array([2., 4]), np.array(["a", "a"]), one) == .5


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
