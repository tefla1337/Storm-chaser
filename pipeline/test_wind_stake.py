#!/usr/bin/env python3
"""Tests for research/wind_stake.py (research/PLAN.md section 106): invented boards, no network."""
import datetime as dt
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import wind_stake as w  # noqa: E402

T = dt.datetime(2020, 1, 1, 4)


def boards(n=600, loss=0., seed=1):
    r = np.random.default_rng(seed)
    b = {"start": np.array([T + dt.timedelta(hours=12 * int(k)) for k in np.cumsum(r.choice([1, 1, 1, 5], n))]), "wind": r.uniform(5, 45, n), "from": r.choice([180., 260., 330.], n),
         "t0": np.full(n, -5.), "t400": r.uniform(-16, -4, n), "t2400": np.full(n, -20.)}
    truth = r.gamma(2, .2, n) + .1
    b["snowbird"], b["north"] = truth * np.exp(r.normal(0, .1, n)), truth * np.exp(r.normal(0, .1, n))
    b["water"] = truth * np.where(b["wind"] > 30, 1 - loss, 1)
    b["snow"] = b["water"] * w.ratio(b) * w.heavier(b["water"])
    return b


def test_a_planted_loss_is_found_at_its_size_and_none_is_not():
    found, _, word = w.answer(boards(loss=.3))
    assert word == "Reads low in wind" and all(-.33 < f["change"] < -.2 for f in found.values())
    found, _, word = w.answer(boards())
    assert word == "Small at most" and all(abs(f["change"]) < .05 for f in found.values())


def test_a_kind_of_storm_that_is_windier_and_snowier_does_not_look_like_wind():
    b = boards()
    north = b["from"] == 330.
    b["wind"] = np.clip(b["wind"] + 15 * north, 0, 60)
    b["snow"], b["water"] = b["snow"] * np.where(north, 2, 1), b["water"] * np.where(north, 2, 1)
    assert all(abs(f["change"]) < .05 for f in w.answer(b)[0].values())


def test_words_need_both_references_and_both_halves():
    f = lambda c, a, z: {"change": c, "range": (a, z)}  # noqa: E731
    low, high, flat = f(-.2, -.3, -.1), f(.2, .1, .3), f(0, -.05, .05)
    down, up = (-.1, -.2), (.1, .2)
    assert w.word([low, low], [down, down]) == "Reads low in wind"
    assert w.word([low, flat], [down, down]) == "Not shown"
    assert w.word([low, low], [down, (-.3, .01)]) == "Not shown"
    assert w.word([f(-.09, -.25, -.02)] * 2, [down, down]) == "Not shown"
    assert w.word([high, high], [up, up]) == "Reads high in wind"
    assert w.word([flat, flat], [down, up]) == "Small at most"


def test_the_cause_needs_water_to_go_missing_and_the_gauges_to_hold():
    f = lambda c, a, z: {"change": c, "range": (a, z)}  # noqa: E731
    low, flat, drift = f(-.2, -.3, -.1), f(0, -.05, .05), f(-.11, -.2, 0)
    assert w.cause([low, low], flat, flat) == "water is missing" and w.cause([low, low], low, flat) == "both"
    assert w.cause([flat, low], low, flat) == "the snow is packed" and w.cause([flat, low], flat, flat) == "cause not told"
    assert w.cause([low, low], flat, drift).startswith("cause not told: two")


def test_an_iced_sensor_is_not_a_calm_one():
    hours = {T + k * w.H: [(m, 200., 10.)] for k, m in enumerate((20., 0., 0., 0., 18.))}
    assert sorted(w.uniced(hours)) == [T, T + 4 * w.H]


def test_flow_wraps_and_leaves_east_out():
    assert list(w.flow(np.array([134, 135, 225, 289, 290, 359, 0, 44, 45, 90]))) == ["", "south", "west", "west", "north", "north", "north", "north", "", ""]


def test_storms_break_after_a_dry_day():
    at = lambda *k: [T + dt.timedelta(hours=12 * x) for x in k]  # noqa: E731
    assert list(w.storms(at(0, 1, 4, 8))) == [0, 0, 0, 1]          # two dry boards between: the same storm; three: a new one


def test_a_gauge_that_falls_or_jumps_is_a_fault():
    h = {T: (10., 5.), T + 12 * w.H: (10.4, 4.5), T + 24 * w.H: (9., 5.), T + 36 * w.H: (15., 5.)}
    assert abs(w.gain(h, T, T + 12 * w.H, 0) - .4) < 1e-9 and abs(w.gain(h, T, T + 12 * w.H, 1) + .5) < 1e-9
    assert np.isnan(w.gain(h, T + 12 * w.H, T + 24 * w.H, 0)) and np.isnan(w.gain(h, T + 24 * w.H, T + 36 * w.H, 0)) and np.isnan(w.gain(h, T, T + 13 * w.H, 0))


def test_the_ratio_does_not_know_the_wind():
    b = boards(10)
    a = w.ratio(b)
    b["wind"] = b["wind"] * 3
    assert np.allclose(a, w.ratio(b)) and (a > 3).all()


def test_mornings_are_two_boards_and_short_ones_are_counted():
    n = 400
    b = boards(n)
    b["start"] = np.array([T + dt.timedelta(hours=12 * k) for k in range(n)])
    m = w.mornings(b)
    assert all(t.hour == 4 for t in m["start"]) and len(m["start"]) <= n // 2 and abs(m["said"].sum() - m["snow"].sum()) < 1e-6
    x = w.missed(m, m["wind"] >= np.quantile(m["wind"], 2 / 3))
    assert x["share"][2] == 1 and x["share"][0] == 0 and x["apart"] == 1


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f()
    print("ok")
