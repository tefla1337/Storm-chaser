"""The scorer of research/PLAN.md section 101 on invented runs. python3 research/test_nbm_first_hours.py"""
import numpy as np
import pandas as pd

import nbm_first_hours as f

rng = np.random.default_rng(2)
S = 5


def invent(hold, days):
    """Long and hourly runs of one true weather, each hour of a run keeping hold[lead - 1] of it."""
    hours = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=80), freq="h")
    storm = np.repeat(rng.gamma(.3, 1, len(hours) // 10 + 1), 10)[:len(hours)]
    wet = pd.DataFrame(storm[:, None] * rng.gamma(4, .25, (len(hours), S)), hours)
    every = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=40), freq="h")
    snow = np.stack([np.stack([wet.loc[r + (k + 1) * f.H].values * hold[k] for k in range(30)], 1) for r in every])
    long = every.hour % 6 == 0
    return every[long], snow[long], every[~long], snow[~long][:, :, 0], wet


days = pd.date_range("2026-10-01", "2026-12-20")
even = invent(np.ones(30), days)
w = f.tomorrow(*even[:4], days)
true = np.stack([even[4].loc[d + 13 * f.H:d + 36 * f.H].sum().values for d in days])
assert np.allclose(w, true[:, None]), "every way holds the same 24 hours when no lead is short"

hold = np.ones(30)
hold[:6] = .5, .6, .7, .8, .9, 1
dry = invent(hold, days)
true = np.stack([dry[4].loc[d + 13 * f.H:d + 36 * f.H].sum().values for d in days])
w = f.tomorrow(*dry[:4], days)
assert np.allclose(w[:, 0], true) and np.allclose(w[:, 6], true), "hours 7 on, and the mended page, are whole"
assert np.allclose(w[:, 5], true * .5), "the string of first hours holds the first hour's share"
r = f.against(days, w, list(range(S)))
assert f.label_evening(*(v[3] for v in r)) == "Pulled down" and .55 < r[0][3] < .8, r[0]
x = f.by_lead_days(dry[0], dry[1], days)
assert not np.isfinite(x[0]).any() and np.isfinite(x[1:]).all(), "the first day has no run a day older"
t = f.starts([(days, x)], list(range(S)))
assert abs(t["start"][0] - .75) < .05 and f.label_start(*t["start"]) == "Dry start", t["start"]
assert abs(t["later"][0] - 1) < 1e-6 and np.allclose(t["curve"][0][6:], 1), "later hours are level"
x = f.by_lead_days(even[0], even[1], days)
assert f.label_start(*f.starts([(days, x)], [0])["start"]) == "Neither"
gone = even[1].copy()
gone[40, 2, 3] = np.nan
x = f.by_lead_days(even[0], gone, days)
assert np.isnan(x[:, 0, 2]).sum() == 2 and np.isnan(x[:, 0, 1]).sum() == 1, "a day short of an hour is out, at that place alone"
# a number that shrinks with the hour for another reason isn't put down to the first hours
hold = np.ones(30)
hold[12:] = 1.2
far = invent(hold, days)
w = f.tomorrow(*far[:4], days)
r = f.against(days, w, list(range(S)))
assert f.label_evening(*(v[3] for v in r)) == "Pulled down" and f.evening_over_mended(days, w, list(range(S)))[1].startswith("not shown")
w = f.tomorrow(*dry[:4], days)
assert f.evening_over_mended(days, w, list(range(S)))[1] == "the first hours carry it"
keep = f.without_biggest(days, w[:, 0].sum(1))
assert (~keep).sum() == 10 and w[~keep, 0].sum() >= w[:10, 0].sum()
print("ok")
