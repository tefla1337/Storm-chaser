#!/usr/bin/env python3
"""Offline checks of research/west_correction.py on invented data: python3 pipeline/test_west_correction.py"""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import west_correction as wc  # noqa: E402

D = dt.date


def test_days():
    assert len(wc.winter(2021)) == 181 and len(wc.winter(2023)) == 182 and wc.winter(2021)[0] == D(2021, 11, 1)
    v = np.arange(12.)
    assert wc.windows(v).tolist() == [10, 35, 21] and wc.windows(v).sum() == v.sum()


def test_a_gauge_s_day_is_the_change_between_two_readings():
    days = [D(2021, 11, 1) + wc.DAY * k for k in range(40)]
    p = np.arange(42.)[None].repeat(3, 0) * .1
    p[1, 10] = 0                    # a dip is held at the reading before it
    p[2, 5:9] = np.nan              # 4 of 41 readings gone: too many
    got = wc.fell(p, D(2021, 10, 31), days)
    assert got.shape == (3, 40) and np.allclose(got[0], .1) and np.isclose(got[1].sum(), 4) and (got[1] >= 0).all() and np.isnan(got[2]).all()


def test_the_correction_is_its_own_number_at_each_resort_and_gone_far_away():
    own = {r: 1 + .1 * k for k, r in enumerate(wc.RESORTS)}
    la, lo = np.array([v[:2] for v in wc.RESORTS.values()]).T
    a = wc.anchors(la, lo, own)
    assert np.allclose(a, list(own.values()), rtol=.02), a
    assert np.isclose(wc.anchors(np.array([37.5]), np.array([-115.]), own), 1)
    between = wc.anchors(np.linspace(la[0], la[1], 9), np.linspace(lo[0], lo[1], 9), own)
    assert between.min() > min(own.values()) - .01 and between.max() < own["Snowbird"] + .01      # no overshoot between two close resorts


def test_pixels_average_nine_cells():
    st = 1 / 120
    lat, lon = 49.9375 - st * (np.arange(2273) + .5), -125.0208333 + st * (np.arange(2763) + .5)
    la, lo, v = wc.pixels(lat, lon, np.broadcast_to(lon, (2273, 2763)).astype("f8"))
    assert np.isclose(np.diff(la), -wc.PIXEL).all() and np.abs(v[100, 1:-1] - lo[1:-1]).max() < st


def test_only_a_morning_marked_no_counts():
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d) / "r.csv"
        f.write_text("resort,date,snow_in,estimated\nAlta,2024-12-01,5,no\nAlta,2024-12-02,6,yes\nAlta,2024-12-03,7,unknown\nAlta,2024-12-04,8,\nAlta,2024-12-05,,no\nVail,2024-12-01,5,no\n")
        assert wc.read_reports([f]) == {("Alta", D(2024, 12, 1)): 5}


def world(true, seed=1):
    """Two winters at every resort: the model's inches, and reports that are `true` times them with a storm's luck."""
    rng, out = np.random.default_rng(seed), []
    for _ in wc.TEST:
        u = {r: rng.gamma(.35, 8, 181) for r in wc.RESORTS}
        out.append({r: {"said": u[r] * true[r] * rng.lognormal(-.03, .25, 181), "utah": u[r], "kuchera": u[r] * .85, "water": u[r] / 13} for r in wc.RESORTS})
    return out


def test_marks_pass_a_right_correction_and_fail_a_useless_one():
    true = {r: 1.3 + .08 * k for k, r in enumerate(wc.RESORTS)}
    _, met = wc.resort_marks(world(true), true, true)
    assert wc.verdict(met) == "PASS", met
    _, met = wc.resort_marks(world(dict.fromkeys(wc.RESORTS, 1.)), true, true)
    assert not any(met.values()), met
    _, met = wc.resort_marks(world(dict.fromkeys(wc.RESORTS, .85)), dict.fromkeys(wc.RESORTS, 1.), dict.fromkeys(wc.RESORTS, 1.))
    assert not met["own: smaller miss than both, all resorts together"], "Kuchera was the right one here"


def test_k_is_the_reports_over_the_corrected_model():
    true, w = {r: 1.5 for r in wc.RESORTS}, {r: 1.2 for r in wc.RESORTS}
    k = wc.own_k(world(true), w)
    assert all(abs(x - 1.25) < .08 for x in k.values()) and abs(wc.middle(k.values()) - 1.25) < .03


def test_a_hidden_gauge_is_guessed_from_its_neighbors_and_its_height():
    rng = np.random.default_rng(3)
    la, lo, above = rng.uniform(37, 41, 300), rng.uniform(-109, -105, 300), rng.uniform(-.3, .9, 300)
    true = np.exp(.1 + .5 * above + .05 * (la - 39))
    factor = true * rng.lognormal(0, .05, 300)
    factor[7] = np.nan
    got = wc.from_neighbors(la, lo, above, factor)
    assert np.isfinite(got).all() and wc.typical(got / true) < 1.05 < wc.typical(true)
    factor[8] = 50.                                            # a hidden gauge's own value can't reach its guess
    assert np.isclose(wc.from_neighbors(la, lo, above, factor)[8], got[8], rtol=.02)


def test_gauge_marks():
    n = len(wc.STATES)
    state = np.repeat([v.split()[0] for v in wc.STATES.values()], 9)
    raw, true = np.full(9 * n, 20.), np.tile(np.linspace(1.2, 1.8, 9), n)
    got, hidden = raw * true, np.arange(9 * n) % 9 == 4
    rows, met = wc.gauge_marks(state, got, raw, raw * true * 1.05, raw * .85, hidden, raw * true * 1.02)
    assert wc.verdict(met) == "PASS" and rows[0][1]["n"] == 9 and rows[len(wc.STATES)][1]["n"] == n, met
    _, met = wc.gauge_marks(state, got, raw, raw * true * 1.25, raw * .85, hidden, raw * true * 1.02)      # closer than plain, but a quarter too high
    assert not met["gauges, Utah"] and met["gauges, Arizona and New Mexico"]


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
