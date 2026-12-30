#!/usr/bin/env python3
"""research/rain_line.py on invented data (research/PLAN.md section 92)."""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
try:
    import pandas as pd
except ImportError:
    print("skipped: no pandas")
    sys.exit(0)
import rain_line as rl  # noqa: E402

rl.DRAWS = 1000                                                # enough here, and quick

# ---- one report's codes
for codes, want in {"-SN BR": "snow", "-RA": "rain", "+TSRA": "rain", "-DZ FG": "rain", "SN FZFG": "snow", "-RASN": "other", "-RA -SN": "other", "FZRA": "other", "-FZDZ BR": "other", "UP": "other",
                    "-PL": "other", "RA PL": "other", "BR": "", "HZ": "", "FZFG": "", "VCSH": "", "BLSN": "", "DRSN BR": "", "-SG": "snow", "nan": "", "-SHSN": "snow"}.items():
    assert rl.kind(codes) == want, (codes, rl.kind(codes))

# ---- the report nearest the hour, 20 minutes before to 10 after
a = pd.DataFrame([("AAA", "2026-11-01 11:54", "-RA", 3.), ("AAA", "2026-11-01 12:05", "-SN", 1.), ("AAA", "2026-11-01 12:35", "-SN", 1.), ("AAA", "2026-11-01 13:39", "-RA", 1.),
                  ("AAA", "2026-11-01 14:12", "-SN", 1.), ("AAA", "2026-11-01 15:40", "SN", 6.)], columns=["station", "valid", "wxcodes", "tmpc"])
h = rl.on_the_hour(a).set_index("hour").kind
assert h[pd.Timestamp("2026-11-01 12:00")] == "snow"          # 5 minutes after beats 6 before
assert pd.Timestamp("2026-11-01 13:00") not in h.index and pd.Timestamp("2026-11-01 14:00") not in h.index    # 21 before and 12 after are too far
assert h[pd.Timestamp("2026-11-01 16:00")] == "snow"
q = pd.DataFrame({"kind": ["snow", "snow", "rain", "rain"], "tmpc": [5, 4.9, -2, np.nan]})
assert list(rl.slips(q)) == [True, False, True, False]

# ---- the balloon's highest crossing
z = np.array([1300, 1500, 2000, 2500, 3000, 4000.])
assert rl.crossing(z, np.array([2, -1, 1, -1, -3, -9.])) == 2250          # an inversion: the upper one counts
assert abs(rl.crossing(z, np.array([4, 3, 2, np.nan, -2, -9.])) - 2500) < 1e-9
assert np.isnan(rl.crossing(z, np.array([0, -2, -3, -4, -5, -6.]))) and np.isnan(rl.crossing(z, np.array([9, 8, 7, 6, 5, 4.])))

# ---- clock and blocks
assert set(rl.NIGHT) & set(rl.LATER) == set() and len({x % 24 for x in rl.NIGHT}) == len(rl.NIGHT)
assert rl.block_of(dt.date(2026, 10, 3)) == 0 and rl.block_of(dt.date(2026, 10, 4)) == 1 and rl.block_of(dt.date(2024, 1, 9)) == 0
assert rl.url("rrfs", dt.date(2026, 11, 2), 12).endswith("rrfs.20261102/00/rrfs.t00z.2dfld.3km.f012.conus.grib2")
assert "retro_output_final/winter/rrfs.20240115/00/" in rl.url("rrfs", dt.date(2024, 1, 15), 12)

# ---- a place is snowy above the snow level; one place by hand, right hour and right column
st = pd.DataFrame([("airport", "LOW", "UT", 40.7, -111.9, 1300.), ("airport", "TOP", "CO", 39.5, -106., 3000.), ("balloon", "KSLC", "UT", 40.77, -111.95, 1289.)], columns=["type", "id", "state", "lat", "lon", "elev"])
run = dt.date(2026, 11, 1)
fz = np.full((len(rl.LEADS), 3), 2000., "float32")
got = {("hrrr", run): {"fz": fz.copy(), "snow": fz * 0, "rain": fz * 0 + 1}, ("rrfs", run): {"fz": fz.copy(), "snow": fz * 0 + 1, "rain": fz * 0}}
got["rrfs", run]["fz"][rl.LEADS.index(15), 1] = 3190.         # TOP at 15z: snow at 200 m under (2,990), rain at 0
got["hrrr", run]["fz"][rl.LEADS.index(15), 1] = 3210.
got["hrrr", run]["fz"][rl.LEADS.index(18)] = np.nan           # a missing file takes the hour from both
obs = pd.DataFrame([("TOP", "2026-11-01 15:00", "snow", -1.), ("LOW", "2026-11-01 15:00", "rain", 5.), ("LOW", "2026-11-01 18:00", "rain", 5.)], columns=["station", "hour", "kind", "tmpc"])
obs["hour"] = pd.to_datetime(obs.hour)
t = rl.table(st, got, obs, "airport")
assert len(t) == 2 and set(t.lead) == {15}
t = t.set_index("station")
assert t.loc["TOP", "rrfs_fz"] == 3190 and t.loc["LOW", "rrfs_fz"] == 2000
a, b = rl.rights(t)
assert list(a) == [t.index[k] == "LOW" for k in range(2)] and b.all()
assert not rl.rights(t, 0)[1].all() and rl.rights(t, 400)[0].all()

# ---- the wet balloons: someone within 100 km, within the hour
bal = pd.DataFrame({"station": ["KSLC"] * 3, "hour": pd.to_datetime(["2026-11-01 14:00", "2026-11-01 13:00", "2026-11-01 19:00"]), "fz": 2000.})
assert list(rl.near_reports(bal, st, obs)) == [True, False, True]
assert not rl.near_reports(bal, st, obs[obs.station == "TOP"]).any()


# ---- a whole made-up fall: a real snow level, each model with a miss of its own
def fake(hrrr, rrfs, lean=(0, 0), seed=1):
    r = np.random.default_rng(seed)
    n = 60
    st = pd.DataFrame({"type": "airport", "id": [f"A{k}" for k in range(n)], "state": r.choice(rl.STATES, n), "lat": r.uniform(33, 48, n), "lon": r.uniform(-122, -105, n), "elev": r.uniform(0, 2800, n)})
    bl = pd.DataFrame([("balloon", k, v[3], v[0], v[1], v[2]) for k, v in rl.BALLOONS.items()], columns=st.columns)
    st = pd.concat([st, bl.assign(lat=st.lat.values[:len(bl)], lon=st.lon.values[:len(bl)], elev=50.)], ignore_index=True)
    got, air, bal = {}, [], []
    for run in rl.runs():
        level = r.uniform(300, 3000)
        true = level + r.normal(0, 150, (len(rl.LEADS), len(st)))
        for m, size, off in (("hrrr", hrrr, lean[0]), ("rrfs", rrfs, lean[1])):
            f = true + off + r.normal(0, size, true.shape) + r.normal(0, size / 3)
            snow = (st.elev.values > f - 200).astype(float)
            got[m, run] = {"fz": f, "snow": snow, "rain": 1 - snow}
        for li, lead in enumerate(rl.LEADS):
            if lead < 36:                                      # one truth an hour: the next run starts anew
                when = pd.Timestamp(run) + pd.Timedelta(hours=lead)
                for k in np.flatnonzero(r.random(n) < .3):
                    air.append((f"A{k}", when, "snow" if st.elev[k] > true[li, k] - 200 else "rain", 0.))
                if lead in (12, 24):
                    bal += [(s, when, true[li, n + j]) for j, s in enumerate(rl.BALLOONS)]
    return st, got, pd.DataFrame(air, columns=["station", "hour", "kind", "tmpc"]), pd.DataFrame(bal, columns=["station", "hour", "fz"])


def says(*a, **k):
    return rl.result(*fake(*a, **k)).splitlines()[0]


page = rl.result(*fake(400, 200))
assert page.startswith("**Better: RRFS**"), page[:200]
assert says(200, 400).startswith("**Better: HRRR**"), says(200, 400)
same = [says(300, 300, seed=s) for s in range(8)]
assert sum("Can't tell" in x for x in same) >= 6, same        # two equal models: about 1 in 20 may be named by luck
assert "RRFS closer by" in page and "sensor slips" in page

# two models equally good, one a little warm and one a little cold, balloons above and below ground: neither may be named closer
r = np.random.default_rng(3)
f = pd.DataFrame({"fz": r.normal(1000, 500, 40000), "elev": 1000., "block": r.integers(0, 29, 40000)})
f["hrrr_fz"], f["rrfs_fz"] = f.fz + 100 + r.normal(0, 200, 40000), f.fz - 100 + r.normal(0, 200, 40000)
assert abs(rl.feet(f[f.fz > f.elev])[0]) < 8, rl.feet(f[f.fz > f.elev])

# ---- the label's bars
ok = {"0 m": (.6, .5), "freezing level": (40., 0)}
assert rl.label((.6, .52, .7, 500, 25), ok) == ("Better", "RRFS", [])
assert rl.label((.4, .3, .48, 500, 25), ok) == ("Leans", "HRRR", ["0 m", "freezing level"])
assert rl.label((.6, .52, .7, 500, 25), ok | {"interior": (float("nan"), .5)}) == ("Leans", "RRFS", ["interior (no data)"])
assert rl.label((.6, .5, .7, 500, 25), ok)[0] == "Can't tell"
assert rl.label((.9, .8, .95, 199, 25), ok)[0] == "Too few" and rl.label((.9, .8, .95, 500, 19), ok)[0] == "Too few"

# ---- it won't score before the review
try:
    rl.main(["score", "/tmp/rain-line-none"])
    raise AssertionError("scored without --reviewed")
except SystemExit as e:
    assert "reviewed" in str(e)
print("ok")
