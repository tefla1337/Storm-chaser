#!/usr/bin/env python3
"""research/mountain_short.py on invented data (research/PLAN.md section 91)."""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
try:
    import pandas  # noqa: F401
except ImportError:
    print("skipped: no pandas")
    sys.exit(0)
import mountain_ai as ma  # noqa: E402
import mountain_fit as mf  # noqa: E402
import mountain_short as ms  # noqa: E402


def fake(nbm, hrrr, seed=1, gauges=100, runs=80):
    """Storms; each model has a miss of its own of the size given, HRRR's None knowing nothing of the storm. The older two miss by more."""
    r = np.random.default_rng(seed)
    lat, lon = r.uniform(36, 48, gauges), r.uniform(-121, -105, gauges)
    at, x, y, day, season, got = np.exp(r.normal(0, .3, gauges)), [], [], [], [], {"nbm": [], "hrrr": [], "graphcast": []}
    for s in range(2020, 2027):
        for k in range(runs):
            storm = r.gamma(.5, .6) * np.exp(r.normal(0, .4, gauges))

            def model(size):
                return r.gamma(.5, .6, gauges) if size is None else storm * np.exp(r.normal(0, size, gauges))
            x.append(np.stack([model(1), model(1), np.ones(gauges)], 1)), y.append(storm * at)
            got["nbm"].append(np.stack([model(nbm), model(1.5), model(2)])), got["graphcast"].append(model(1) if s > 2021 or (s == 2021 and k > 30) else np.full(gauges, np.nan))
            got["hrrr"].append(np.stack([1.5 * model(1.5 if hrrr else None), 1.5 * model(hrrr), 1.5 * model(2 if hrrr else None)]))
            day.append(dt.date(s, 11, 1).toordinal() + 2 * k), season.append(s)
    t = mf.Table(np.array(x, "float32"), np.array(y, "float32"), day, season, ["ecmwf", "gefs", "lead"], lat, lon, lat, lon, np.full(gauges, 20.))
    w = {k: np.array(v, "float32") for k, v in got.items()}
    w |= {k: w[k].transpose(1, 0, 2) for k in ("hrrr", "nbm")}
    return t, w


def pick(t, w):
    k = np.isin(t.season, mf.CHOOSE)
    boxes, sets = ms.picking(ms.cut_to(t, k), {a: b[..., k, :] for a, b in w.items()})
    return {m: v[0][1] for m, v in boxes.items()}, sets[0][1]


def read(t, w):
    box, weights = pick(t, w)
    parts = [ms.one_winter(t, w, s, box, weights) for s in mf.SCORE]
    n, rows = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}, np.isin(t.season, mf.SCORE)
    sc = mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], np.nanmean(t.y, 0), np.maximum(np.nanquantile(t.y, mf.BIG_Q, 0), mf.BIG_MIN), n, np.ones(len(t.lat), bool))
    return box, weights, ma.judge(sc, "pair", None, ms.BARS), sc


def test_helps():
    box, weights, r, sc = read(*fake(.5, .5))
    assert box == {"hrrr": 3, "nbm": 1} and r["label"].startswith("Win"), (box, r)
    assert abs(weights[0] - weights[1]) < .15 and sum(weights) > .999 and abs(sc.total("hrrr") - 1) < .05 and sc.total("hrrr, as it is") > 1.2, weights
    box, weights, r, _ = read(*fake(.5, None))
    assert r["label"] == "Dud" and weights[1] < weights[0] / 2, (weights, r)      # a little of anything unrelated pulls toward the average


def test_grid():
    """The quick sums give the same squared miss as mixing outright."""
    t, w = fake(.5, .7)
    k = np.isin(t.season, mf.CHOOSE)
    t, w = ms.cut_to(t, k), {a: b[..., k, :] for a, b in w.items()}
    boxes, sets = ms.picking(t, w)
    b, usual = {m: ms.BOXES.index(v[0][1]) for m, v in boxes.items()}, np.nanmean(t.y, 0)
    for m, q in sets[::60]:
        assert abs(m - np.mean([mf.squared(t, s, ms.blend(ms.right(t, w, b, mf.CHOOSE, s), q), usual) for s in ms.FOUR])) < 1e-4 * max(m, 1)
    assert len(ms.mixes()) == 286


def test_no_leak():
    t, w = fake(.5, .5)
    a, p = ms.one_winter(t, w, 2024, {"hrrr": 3, "nbm": 1}, (.4, .4, .1, .1)), pick(t, w)
    t.y[t.season >= 2024] *= 5
    b = ms.one_winter(t, w, 2024, {"hrrr": 3, "nbm": 1}, (.4, .4, .1, .1))
    assert all(np.allclose(a[k], b[k], equal_nan=True) for k in a)
    t.y[t.season >= 2023] = 0
    assert pick(t, w) == p
    b01 = {"hrrr": 1, "nbm": 0}
    a = ms.right(t, w, b01, mf.CHOOSE, 2022)
    t.y[t.season == 2022] *= np.linspace(1, 9, len(t.lat))
    b = ms.right(t, w, b01, mf.CHOOSE, 2022)
    assert all(np.allclose(a[k], b[k], equal_nan=True) for k in a)


def test_cells():
    """The shares make 24 hours; the box is centered; NBM's backward rows are turned."""
    assert abs(ms.SHARE.sum() * 6 - 24) < 1e-9 and np.allclose(ms.SHARE * 6, [max(0, min(e, 44) - max(e - 6, 20)) for e in ms.RUNS["12z"][1]]) and np.allclose(ms.SHARE * 6, [max(0, min(e, 32) - max(e - 6, 8)) for e in ms.RUNS["00z"][1]])
    v = np.arange(400.).reshape(1, 20, 20)
    r, c = np.array([10, 7]), np.array([10, 12])
    for k in ms.BOXES:
        assert np.allclose(ms.boxed(v, r, c, k)[0], v[0, r, c])
    v[0, 10, 11] += 90
    assert np.allclose(ms.boxed(v, r, c, 3)[0] - np.arange(400.).reshape(20, 20)[r, c], [10, 0])
    assert (ms.rows_straight(np.array([[1, 2, 3], [6, 5, 4]])) == [[1, 2, 3], [4, 5, 6]]).all()


def test_dates():
    """A gauge day is matched to the run of the day before, its blocks weighed by hours; HRRR's blocks add the six hours ending at each."""
    import tempfile

    import xarray as xr
    t, _ = fake(.5, .5, gauges=5, runs=40)
    t = ms.cut_to(t, t.season == 2022)
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        for k in ("short", "ai"):
            (root / k).mkdir()
        for i, day in enumerate(t.day):
            run = dt.date.fromordinal(int(day) - 1)
            for m in ("hrrr", "nbm"):
                np.savez(root / f"short/{m}-{run}.npz", water=np.tile([6., 0, 0, 0, 3 * i], (5, 3, 1)))
        w = ms.waters(root, t)
        assert np.allclose(w["nbm"][0, :, 0], 4 + np.arange(len(t.day))) and np.allclose(w["hrrr"][2, :, 4], 4 + np.arange(len(t.day)))
    rate = np.zeros((49, 12, 12), "float32")
    rate[[24, 25, 30, 31]] = np.array([1, 10, 100, 1000])[:, None, None] * 25.4 / 3600
    ds = xr.DataArray(rate[None], dims=("init_time", "lead_time", "y", "x"), coords={"init_time": [np.datetime64("2024-01-01T12", "ns")]}).to_dataset(name="precipitation_surface")
    v = ms.hrrr(dt.date(2024, 1, 1), (ds, np.array([6]), np.array([6])))
    assert np.allclose(v[0, 0], [1, 110, 1000, 0, 0], rtol=1e-4)
    ms.RUN = "00z"                                             # the evening's run: its own date's gauge day, blocks twelve hours earlier in the run
    try:
        ds = ds.assign_coords(init_time=[np.datetime64("2024-01-01T00", "ns")])
        assert np.allclose(ms.hrrr(dt.date(2024, 1, 1), (ds, np.array([6]), np.array([6])))[0, 0], [0, 0, 1, 110, 1000], rtol=1e-4)
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            for k in ("short00z", "ai"):
                (root / k).mkdir()
            np.savez(root / f"short00z/nbm-{dt.date.fromordinal(int(t.day[0]))}.npz", water=np.tile([6., 0, 0, 0, 0], (5, 3, 1)))
            assert np.allclose(ms.waters(root, t)["nbm"][0, 0], 4)
    finally:
        ms.RUN = "12z"


for name, f in list(globals().items()):
    if name.startswith("test_"):
        f()
        print("ok", name, flush=True)
