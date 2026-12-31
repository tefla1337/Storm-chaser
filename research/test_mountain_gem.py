#!/usr/bin/env python3
"""Tests of mountain_gem.py on invented data (research/PLAN.md section 105). Run: python3 research/test_mountain_gem.py"""
import datetime as dt
import pathlib
import sys
import warnings

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mountain_gem as mg  # noqa: E402

ma, mf, bs = mg.ma, mg.mf, mg.bs
warnings.filterwarnings("ignore", "Mean of empty slice|All-NaN slice")

# hours: never from a run newer than the 00z run, half of them its own, half 12 hours older; "fresh" has half from the run 12 hours newer. The true run is worked out here, not by the code under test
def true_run(t, k, step):
    end = -(-t.timestamp() // (3600 * step)) * 3600 * step       # the end of the step that holds the hour ending at t
    return dt.datetime.fromtimestamp((end - 86400 * k) // 43200 * 43200, bs.UTC)


for issue, step in ((dt.date(2025, 1, 10), 3), (dt.date(2026, 12, 1), 1)):
    run = dt.datetime.combine(issue, dt.time(0), bs.UTC)
    for k in range(1, 6):
        hours = [run + dt.timedelta(hours=24 * k + 8 + h) for h in range(1, 25)]
        age, new = ([(run - true_run(t, mg.column(t, run, k, f), step)).total_seconds() / 3600 for t in hours] for f in (True, False))
        assert sorted(set(age)) == [0, 12] and age.count(0) == 12, (k, age)
        assert sorted(set(new)) == [-12, 0] and new.count(0) == 12, (k, new)
        series = {c: {t: 25.4 for t in hours} for c in mg.COLUMNS}
        assert abs(mg.gauge_day(series, issue, k) - 24) < 1e-9
        before = {c: {**v, hours[0] - dt.timedelta(hours=1): 999, hours[-1] + dt.timedelta(hours=1): 999} for c, v in series.items()}
        assert abs(mg.gauge_day(before, issue, k) - 24) < 1e-9   # 08z to 08z and no further
        del series[k + 1][hours[-1]]
        assert np.isnan(mg.gauge_day(series, issue, k))          # a missing hour blanks the day


def world(seed, skill):
    """Six winters at 60 gauges: storms shared by all, two ensembles that miss together, and a third forecast. skill 1: misses of its own; 0: noise only."""
    r = np.random.default_rng(seed)
    season = np.repeat(np.arange(2020, 2026), 179)
    day = np.concatenate([dt.date(s, 11, 1).toordinal() + np.arange(179) for s in range(2020, 2026)])
    storm = np.convolve(r.gamma(.3, 1, len(day) + 4), np.ones(5) / 5, "valid")[:, None]
    place = r.uniform(.5, 2, 60)
    y = storm * place * r.gamma(8, 1 / 8, (len(day), 60))
    miss = np.exp(r.normal(0, .35, (len(day), 1)))
    f = [storm * miss * r.uniform(.7, 1.3, 60) for _ in range(2)]
    own = np.exp(r.normal(0, .2, (len(day), 1)))
    c = storm * own * r.uniform(.6, 1.4, 60) if skill else np.broadcast_to(r.permutation(storm), y.shape) * 1.0
    c = np.where(((season > 2023) | ((season == 2023) & (day >= dt.date(2024, 1, 21).toordinal())))[:, None], c, np.nan)
    x = np.stack(f, 2).astype("float32")
    n = np.zeros(60)
    return mf.Table(x, y, day, season, ["ecmwf", "gefs"], 40 + np.arange(60) * .01, -110 + n, n, n, n + 1), c


def read(t, c):
    sq = sorted(mg.picking(t, c))
    w = sq[0][1]
    parts = [mg.one_winter(t, {"fair": c, "fresh": c}, c, s, w) for s in mg.SCORED]
    n = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    rows = np.isin(t.season, mg.SCORED)
    usual, big = np.nanmean(t.y, 0), np.nanquantile(t.y, mf.BIG_Q, 0)
    s = mf.Score(t.y[rows], t.whole[rows], t.day[rows], t.season[rows], usual, big, n, np.ones(60, bool))
    return w, ma.judge(s, "mix", None), parts


w, r, parts = read(*world(1, 1))
assert .3 <= w <= .9 and r["label"] not in ("Dud", "Tie") and r["sq_r"][0] > 0, (w, r)       # a forecast as good as ours that misses in its own way is found
w0, r0, _ = read(*world(1, 0))
assert r0["label"] == "Dud", (w0, r0)                                   # noise is not

# a scored winter's gauges, and later ones, can't reach its numbers; nor can they reach the pick
t, c = world(1, 1)
t.y[t.season >= 2024] = 77
t2 = mf.Table(t.x, t.y, t.day, t.season, t.names, t.lat, t.lon, t.elev, t.over30, t.prism)
again = mg.one_winter(t2, {"fair": c, "fresh": c}, c, 2024, w)
assert all(np.allclose(again[k], parts[0][k], equal_nan=True) for k in again)
assert sorted(mg.picking(t2, c)) == sorted(mg.picking(*world(1, 1)))
print("ok: helpful", w, r["label"], round(r["sq"], 3), "| noise", w0, r0["label"], round(r0["sq"], 3))
