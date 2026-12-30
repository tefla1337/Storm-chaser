#!/usr/bin/env python3
"""research/mountain_ai.py on invented data (research/PLAN.md section 90). Trees are tried only where lightgbm is installed."""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
try:
    import pandas  # noqa: F401
    import lightgbm  # noqa: F401
except ImportError:
    print("skipped: no pandas or lightgbm")
    sys.exit(0)
import mountain_ai as ma  # noqa: E402
import mountain_fit as mf  # noqa: E402

FAST = dict(num_leaves=15, trees=60, learning_rate=.15, power=1.5)


def fake(ai_miss, shared=.5, seed=1, gauges=120, runs=70, setup=False):
    """Storms; the ensembles share a miss of size `shared` a storm and gauge. The AI forecast has a miss of its own of size ai_miss, or none of the storm at all (ai_miss None).
    setup: the AI's miss is small in west winds and large in east ones."""
    r = np.random.default_rng(seed)
    lat, lon = r.uniform(36, 48, gauges), r.uniform(-121, -105, gauges)
    names = ["ecmwf", "gefs", "ecmwf_sd", "from_e", "elev", "over30", "lead"]
    factor, x, y, day, season, ai = np.exp(r.normal(0, .3, gauges)), [], [], [], [], []
    for s in range(2020, 2027):
        for k in range(runs):
            storm = r.gamma(.5, .8) * np.exp(r.normal(0, .4, gauges))
            miss, wind = r.normal(0, shared, gauges), r.choice([-1., 1.])
            e, g = (storm * np.exp(miss + r.normal(0, .1, gauges)) * q for q in (1, 1.2))
            size = None if ai_miss is None else ai_miss * ((.4 if wind < 0 else 2.2) if setup else 1)
            a = r.gamma(.5, .8, gauges) if size is None else 1.4 * storm * np.exp(r.normal(0, size, gauges))
            x.append(np.stack([e, g, .3 * e, np.full(gauges, wind), lat, lon, np.full(gauges, 3.)], 1)), y.append(storm * factor)
            ai.append(a if s > 2021 or (s == 2021 and k >= runs // 3) else np.full(gauges, np.nan))
            day.append(dt.date(s, 11, 1).toordinal() + k * 2), season.append(s)
    t = mf.Table(np.array(x, "float32"), np.array(y, "float32"), day, season, names, lat, lon, lat, lon, np.full(gauges, 20.))
    c = np.array(ai, "float32")
    return t, np.stack([c, np.full_like(c, np.nan), np.full_like(c, np.nan)])


def picked(t, ai):
    k = np.isin(t.season, mf.CHOOSE)
    return min(ma.picking(mf.Table(t.x[k], t.y[k], t.day[k], t.season[k], t.names, t.lat, t.lon, t.elev, t.over30, t.prism), ai[0][k]))


def read(t, ai):
    _, w, bend = picked(t, ai)
    parts = [ma.one_winter(t, ai, s, (w, bend), FAST, threads=2) for s in mf.SCORE]
    n = {k: np.concatenate([p[k] for p in parts]) for k in parts[0] if k != "_gain"}
    rows = np.isin(t.season, mf.SCORE)
    sc = mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], np.nanmean(t.y, 0), np.maximum(np.nanquantile(t.y, mf.BIG_Q, 0), mf.BIG_MIN), n, np.ones(len(t.lat), bool))
    return w, ma.judge(sc, "mix", "factor"), ma.judge(sc, "learned", "twin"), sc


def test_helps():
    """An AI forecast with misses of its own gets weight and a win; one that knows nothing gets none."""
    w, mix, learned, _ = read(*fake(.5))
    assert .2 <= w <= .8 and mix["label"].startswith("Win") and learned["twin_r"][0] > 0, (w, mix, learned)
    w, mix, learned, _ = read(*fake(None))
    assert w <= .1 and not mix["label"].startswith("Win") and not learned["label"].startswith("Win"), (w, mix, learned)


def test_setup():
    """Where the AI forecast is good in one wind and bad in the other, the learned mix beats the plain one."""
    *_, sc = read(*fake(.5, setup=True))
    assert mf.ends(sc.gain("learned", ["mix"], "sq"))[0] > 0


def test_no_leak():
    """Nothing measured in the winter being forecast, or later, moves its numbers; nor the picks, from a scored winter."""
    t, ai = fake(.5)
    a = ma.one_winter(t, ai, 2024, (.4, True), FAST, threads=2)
    p = picked(t, ai)
    t.y[t.season >= 2024] *= 5
    b = ma.one_winter(t, ai, 2024, (.4, True), FAST, threads=2)
    assert all(np.allclose(a[k], b[k], equal_nan=True) for k in a)
    t.y[t.season >= 2023] = 0
    assert picked(t, ai) == p
    k = np.isin(t.season, mf.CHOOSE)                          # and inside the picking: a winter's gauges can't move that winter's numbers
    t = mf.Table(t.x[k], t.y[k], t.day[k], t.season[k], t.names, t.lat, t.lon, t.elev, t.over30, t.prism)
    for s in ma.PICKING:
        a = ma.picking_numbers(t, t.totals(), ai[0][k], .5, s)
        t.y[t.season == s] *= np.linspace(1, 9, len(t.lat))
        b = ma.picking_numbers(t, t.totals(), ai[0][k], .5, s)
        assert all(np.allclose(p, q, equal_nan=True) for p, q in zip(a, b)), s


def test_labels():
    """The learned mix needs GraphCast's inputs, not only its start; the twin never sees them; calling low is not "Small but real"; ranges are 99%."""
    assert mf.TAILS == (.5, 99.5)
    t, ai = fake(.5)
    a = ma.one_winter(t, ai, 2023, (.4, False), FAST, threads=2)
    more = ai.copy()
    more[2] = np.nan_to_num(t.y)                              # a day after that gives the answer away
    b = ma.one_winter(t, more, 2023, (.4, False), FAST, threads=2)
    k = np.isfinite(a["learned"])
    assert not np.allclose(a["learned"][k], b["learned"][k]) and np.allclose(a["twin"][k], b["twin"][k]) and np.allclose(a["mix"][k], b["mix"][k])
    r = np.random.default_rng(3)
    y = r.gamma(.4, .7, (540, 60))
    day = np.concatenate([dt.date(s, 11, 1).toordinal() + np.arange(180) for s in mf.SCORE])
    usual, big = y.mean(0), np.maximum(np.quantile(y, .975, 0), .5)
    bar = y * np.exp(r.normal(0, .5, y.shape))
    better = y * np.exp((np.log(bar) - np.log(y)) * .5)
    better *= y.sum() / better.sum()

    def lab(m, who="mix", twin=bar):
        n = {"bar": bar, who: m, "twin": twin}
        return ma.judge(mf.Score(y, np.ones(y.shape, bool), day, np.repeat(mf.SCORE, 180), usual, big, n, np.ones(60, bool)), who, "twin", ("bar",))
    assert lab(better)["label"] == "Win" and lab(better, "learned")["label"] == "Win"
    assert lab(better, "learned", better)["label"] == "Not from GraphCast"
    slight = .9 * bar + .1 * better
    low = lab(slight * .84 * y.sum() / slight.sum())
    assert min(low["abs"], low["sq"]) > .02 and low["label"] == "Tie", low


def test_days():
    """GraphCast's 6-hour steps: the one ending at hour 36 gives day 1 its last four hours, the one ending at 60 splits days 1 and 2."""
    import pandas as pd
    lats, lons = np.arange(45, 34.9, -.25), np.arange(240, 260.1, .25)
    ends = np.arange(6, 159, 6)
    st = pd.DataFrame({"lat": [40.1], "lon": [-110.1]})
    for end, want in ((36, (4, 0)), (30, (0, 0)), (42, (6, 0)), (60, (2, 4))):
        got = np.zeros((len(ends), len(lats), len(lons)), "float32")
        got[ends == end] = .0254 * 6                          # an inch an hour
        d = ma.gauge_days(got, ends, st, lats, lons)
        assert np.allclose(d[0, :2], want, atol=1e-4) and np.allclose(d[0, 2:], 0), (end, d)


def test_ends():
    """No AI forecast, no row for anyone; w = 0 is the plain factor; the window's days are the right ones."""
    t, ai = fake(.5)
    gone = np.flatnonzero(t.season == 2023)[5]
    ai[:, gone] = np.nan
    o = ma.one_winter(t, ai, 2023, (.4, False), FAST, threads=2)
    assert np.isnan(o["mix"][5]).all() and np.isnan(o["learned"][5]).all()
    k = np.isfinite(o["mix"])
    assert np.allclose(o["w=0.0"][k], o["factor"][k])
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        (root / "ai").mkdir()
        run = dt.date.fromordinal(int(t.day[0]) - 3)          # the fake rows are days 3 to 5
        np.savez(root / f"ai/graphcast-{run}.npz", water=np.tile([1, 10, 100, 1000, -5.], (len(t.lat), 1)))
        v = ma.water(root, "graphcast", t, 3, 5)
        assert (v[0, 0] == 1100).all() and (v[1, 0] == 10).all() and np.isnan(v[2, 0]).all() and np.isnan(v[0, 1]).all()
        t.x[0, :, t.names.index("lead")] = 2                  # the same day read as day 2 of a run a day later
        np.savez(root / f"ai/graphcast-{dt.date.fromordinal(int(t.day[0]) - 2)}.npz", water=np.tile([1, 10, 100, 1000, 5.], (len(t.lat), 1)))
        v = ma.water(root, "graphcast", t, 1, 1)
        assert (v[0, 0] == 10).all() and (v[1, 0] == 1).all() and (v[2, 0] == 100).all()


for name, f in list(globals().items()):
    if name.startswith("test_"):
        f()
        print("ok", name, flush=True)
