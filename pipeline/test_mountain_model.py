#!/usr/bin/env python3
"""research/mountain_model.py and mountain_fit.py on invented data (research/PLAN.md section 89). Trees are tried only where lightgbm is installed."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
try:
    import pandas  # noqa: F401
except ImportError:
    print("skipped: no pandas")
    sys.exit(0)
import mountain_fit as mf  # noqa: E402
import mountain_model as mm  # noqa: E402

FAST = dict(num_leaves=15, trees=60, learning_rate=.15, power=1.5)


def fake(effect, seed=1, gauges=130, runs=60, noise=.5):
    """Gauges that catch factor x forecast x a storm effect of wind against slope. effect 0: nothing for terrain to teach."""
    r = np.random.default_rng(seed)
    lat, lon = r.uniform(36, 48, gauges), r.uniform(-121, -105, gauges)
    elev = r.uniform(1500, 3500, gauges)
    over = r.uniform(-300, 700, gauges)
    ax = r.uniform(0, 2 * np.pi, gauges)
    names = ["ecmwf", "gefs", "wind", "from_e", "elev", "over30", "slope20"]
    x, y, day, season = [], [], [], []
    factor = np.exp(.6 * over / 1000 + r.normal(0, .15, gauges))
    for s in range(2020, 2026):
        for k in range(runs):
            storm = r.gamma(.5, .8) * np.exp(r.normal(0, .5, gauges))
            wind = r.uniform(0, 2 * np.pi)
            lift = np.cos(wind - ax)
            e, g = storm * np.exp(r.normal(0, .15, gauges)), storm * 1.2 * np.exp(r.normal(0, .25, gauges))
            x.append(np.stack([e, g, np.full(gauges, 10.), np.full(gauges, np.cos(wind)), elev, over, lift], 1))
            y.append(storm * factor * np.exp(effect * lift) / np.i0(effect) * np.exp(r.normal(0, noise, gauges) - noise ** 2 / 2))
            day.append(np.datetime64(f"{s}-11-01").astype("datetime64[D]").astype(int) + 719163 + k * 2), season.append(s)
    return mf.Table(np.array(x, "float32"), np.array(y, "float32"), day, season, names, lat, lon, elev, over, np.full(gauges, 20.))


def scored(t, test, keep=None):
    """judge() over the three scored winters."""
    tot, got = t.totals(), []
    fold = mf.groups(t.lat, t.lon)
    for s in mf.SCORE:
        seasons = [q for q in range(2020, s)]
        if test == "A":
            got.append(mf.one_test(t, tot, seasons, s, FAST, threads=2))
        else:
            whole = {}
            for f in np.unique(fold):
                o = mf.one_test(t, tot, seasons, s, FAST, left=fold == f, threads=2)
                for k, v in o.items():
                    if k[0] != "_":
                        whole.setdefault(k, np.full(v.shape, np.nan))[:, fold == f] = v[:, fold == f]
            got.append(whole)
    n = {k: np.concatenate([g[k] for g in got]) for k in got[0] if k[0] != "_"}
    rows = np.isin(t.season, mf.SCORE)
    y = t.y[rows]
    sc = mf.Score(y, t.whole[rows], t.day[rows], t.season[rows], np.nanmean(t.y, 0), np.maximum(np.nanquantile(t.y, mf.BIG_Q, 0), mf.BIG_MIN), n, np.ones(len(t.lat), bool))
    return sc, mf.judge(sc, mf.BARS[test]), n


def test_steps():
    w = mm.day_weights(np.r_[np.arange(3, 145, 3), np.arange(150, 229, 6)])
    assert np.allclose(w.sum(1), 24), w.sum(1)                                    # every gauge day is 24 hours of the run
    ends = np.r_[np.arange(3, 145, 3), np.arange(150, 229, 6)]
    first = np.flatnonzero(w[0])
    assert ends[first[0]] == 33 and w[0, first[0]] == 1                            # day 1 starts 08z: one hour of the step 30 to 33
    assert len(mm.issue_days(2021)) == 188


def test_wind():
    lats, lons = np.arange(50, 30.4, -.25), np.arange(-124, -101.9, .25)
    z = np.repeat(5500 - 10 * (lats[:, None, None] - 40), len(lons), 1).repeat(8, 2).astype("float32")      # heights fall to the north: a west wind
    ij = np.array([40]), np.array([40])
    u5, v5, u, v, thick, curve = mf.flow(z, z - 4000, ij, np.array([40.]))
    assert u5[0, 0] > 5 and abs(v5[0, 0]) < 1e-3 and abs(thick[0, 0] - 4000) < 1 and abs(curve[0, 0]) < .1


def test_score():
    r = np.random.default_rng(0)
    y = r.gamma(.4, .7, (540, 30))
    day = np.concatenate([np.datetime64(f"{s}-11-01").astype("datetime64[D]").astype(int) + 719163 + np.arange(180) for s in mf.SCORE])
    season = np.repeat(mf.SCORE, 180)
    usual, big = y.mean(0), np.maximum(np.quantile(y, .975, 0), .5)
    bar = y * np.exp(r.normal(0, .5, y.shape) - .125)
    def lab(m, twin=None):
        sc = mf.Score(y, np.ones(y.shape, bool), day, season, usual, big, {"bar": bar, "model": m, "twin": bar if twin is None else twin}, np.ones(30, bool))
        return mf.judge(sc, ("bar",))
    assert lab(bar)["label"] == "Dud"
    better = y * np.exp((np.log(bar) - np.log(y)) * .5)
    better = better * y.sum() / better.sum()          # half the error, the same total
    got = lab(better)
    assert got["label"] == "Win, from terrain", got
    assert lab(better, better)["label"] == "Win, not from terrain"
    assert abs(lab(bar * .7)["catch"] - lab(bar)["catch"]) < 1e-9                  # naming big days can't be helped by scaling
    flat = np.minimum(better, big * .8)
    assert not lab(flat * y.sum() / flat.sum())["label"].startswith("Win"), "a model that calls big days low"


def test_no_leak():
    """Nothing a held-out gauge, its neighborhood, or the scored winter measured can move its forecast."""
    t = fake(.5)
    left = mf.groups(t.lat, t.lon) == 1
    a = mf.one_test(t, t.totals(), [2020, 2021, 2022], 2023, FAST, left=left, trees=TREES, threads=2)
    t.y[:, ~mf.clear_of(t, left)] *= 7
    t.y[t.season >= 2023] *= 3
    b = mf.one_test(t, t.totals(), [2020, 2021, 2022], 2023, FAST, left=left, trees=TREES, threads=2)
    for k in a:
        if k[0] != "_" :
            assert np.allclose(a[k][:, left], b[k][:, left], equal_nan=True), k
    c = mf.one_test(t, t.totals(), [2020, 2021, 2022], 2024, FAST, trees=TREES, threads=2)
    t.y[t.season >= 2023] = 0
    d = mf.one_test(t, t.totals(), [2020, 2021, 2022], 2024, FAST, trees=TREES, threads=2)
    assert all(np.allclose(c[k], d[k]) for k in c if k[0] != "_")


def test_blanks():
    """A gauge with nothing since June 2023 keeps its older factor; a blank snowpack gain blanks the window, not the gauge."""
    t = fake(0)
    t.y[t.season == 2023, 0], t.whole[t.season == 2023, 0] = np.nan, False
    o = mf.one_test(t, t.totals(), [2020, 2021, 2022, 2023], 2024, FAST, trees=())
    assert np.allclose(o["factor, new"][:, 0], o["factor"][:, 0]) and not np.allclose(o["factor, new"][:, 1], o["factor"][:, 1])


def test_dry():
    """With most windows dry, the lowest sizes hold nothing: the trimmed bar must still have a number for every window."""
    r = np.random.default_rng(5)
    v = np.where(r.random((400, 20)) < .55, 0, r.gamma(.5, .8, (400, 20)))
    y = v * np.exp(r.normal(0, .3, v.shape))
    fit = mf.trim_fit(v, y, np.ones(v.shape, bool))
    out = mf.trim(v, fit)
    assert np.isfinite(out).all() and (np.diff(fit[1]) > 0).all() and (out[v == 0] == 0).all()
    assert abs(out.sum() / y.sum() - 1) < .1


def test_planted():
    if not TREES:
        return
    for test in "AB":
        sc, r, _ = scored(fake(.8), test)
        assert r["label"] == "Win, from terrain", (test, r)
        sc, r, _ = scored(fake(0), test)
        assert not r["label"].startswith("Win"), (test, r)


try:
    import lightgbm  # noqa: F401
    TREES = ("model", "twin")
except ImportError:
    TREES = ()
for name, f in list(globals().items()):
    if name.startswith("test_"):
        f()
        print("ok", name)
