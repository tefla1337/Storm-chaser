"""The scorer of research/PLAN.md section 95 on invented runs. python3 research/test_hrrr_first_hours.py"""
import numpy as np
import pandas as pd

import hrrr_first_hours as f

rng = np.random.default_rng(1)
G = 20


def invent(hold, noise):
    """Runs and gauges: a true hourly weather, seen by each run with a miss that is its own; `hold` [24] what each lead keeps, `noise` [24] the size of the miss by lead."""
    data, truth = {}, {}
    for s in f.SEASONS:
        days = pd.date_range(f"{s}-11-01", f"{s + 1}-04-30")
        hours = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=33), freq="h")
        storm = np.repeat(rng.gamma(.15, 1, len(hours) // 12 + 1), 12)[:len(hours)]
        wet = storm[:, None] * rng.gamma(4, .25, (len(hours), G)) * .05
        at = {t: i for i, t in enumerate(hours)}
        runs = pd.date_range(days[0], days[-1] + pd.Timedelta(hours=30), freq="6h")
        water = np.full((len(runs), G, 24), np.nan, "float32")
        for i, r in enumerate(runs):
            off = np.exp(rng.normal(0, 1, (G, 1)) * noise - noise ** 2 / 2)
            for k in range(1, 25):
                j = at.get(r + pd.Timedelta(hours=k))
                if j is not None:
                    water[i, :, k - 1] = wet[j] * hold[k - 1] * off[:, k - 1]
        x = f.by_lead(water, runs, days)
        whole = np.isfinite(x).sum((1, 2)) == 96
        data[s] = days, np.where(whole[:, None], np.nansum(x, 1), np.nan)
        truth[s] = np.stack([wet[at[d + pd.Timedelta(hours=9)]:at[d + pd.Timedelta(hours=8)] + 25].sum(0) for d in days])
    return data, truth


keep = {"Colorado": np.ones(G, bool)}
even = np.full(24, .3)
dry = np.ones(24)
dry[:3] = .3, .5, .8

d, t = invent(np.ones(24), np.zeros(24))
assert np.isnan(d[2021][1][0]).all() and np.isfinite(d[2021][1][1:]).all()          # Nov 1 has no run old enough; every later day is whole
for s in d:                                                                         # a perfect run gives the gauge's day back, in all four ways
    w = f.ways(d[s][1])[1:]
    assert np.allclose(w, t[s][1:, None], rtol=1e-4), s
r = f.dry_start(d, t, keep["Colorado"])
assert f.label_start(*r["start"]) == "No dry start" and np.allclose(r["curve"][0], 1, atol=1e-4)

d, t = invent(dry, even)
r = f.dry_start(d, t, keep["Colorado"])
want = (.3 + .5 + .8 + 3) / 6
assert abs(r["start"][0] - want) < .05 and f.label_start(*r["start"]) == "Dry start", r["start"]
assert np.allclose(r["curve"][0][:3], dry[:3], atol=.06) and (np.abs(r["curve"][0][6:] - 1) < .12).all(), r["curve"][0]
sh = f.shares(d, t, keep["Colorado"], f.SEASONS[:3])
assert (sh[3:] == 1).all() and np.allclose(sh[:3], dry[:3], atol=.08), sh
raw, mended = (f.skill(d, t, keep["Colorado"], fill=k)[0]["6 h older"][0] for k in (None, keep["Colorado"]))
assert (abs(mended) < abs(raw)).all() and f.label_skill(*f.skill(d, t, keep["Colorado"], fill=keep["Colorado"])) == "The same", (raw, mended)
text = f.report(d, t, keep)
assert "The fill holds" in text, text

fades = np.repeat([.2, .6, .6, .6], 6)
d, t = invent(np.ones(24), fades)
assert f.label_skill(*f.skill(d, t, keep["Colorado"])) == "The newest knows more"
d, t = invent(np.ones(24), np.repeat([.6, .2, .6, .6], 6))
assert f.label_skill(*f.skill(d, t, keep["Colorado"])) == "The older run knows more"

# a gap in one run takes its days out for all four ways, and a later winter can't reach an earlier one's numbers
d, t = invent(dry, even)
one = f.skill(d, t, keep["Colorado"], (2021,))
d[2025] = d[2025][0], d[2025][1] * 9
two = f.skill(d, t, keep["Colorado"], (2021,))
assert np.allclose(one[0]["6 h older"][0], two[0]["6 h older"][0])

# the files as saved can be read back, and give the same days
import pathlib, tempfile  # noqa: E401,E402
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "first").mkdir()
    for a in pd.date_range("2020-11-01", "2026-05-01", freq="MS"):
        if a.month in (11, 12, 1, 2, 3, 4, 5):
            runs = pd.date_range(a, a + pd.offsets.MonthBegin(1), freq="6h", inclusive="left")
            np.savez(root / "first" / f"{a:%Y-%m}.npz", water=np.ones((len(runs), 2, 3, 24), "float32"), runs=np.array(list(runs.strftime("%Y-%m-%dT%H")), dtype="U13"), codes=np.array(["a", "b", "c"], dtype="U20"))
    got, codes = f.load(root)
    assert codes == ["a", "b", "c"] and np.isnan(got[2021][1][0]).all() and np.allclose(f.ways(got[2021][1])[1:], 24)
print("ok")
