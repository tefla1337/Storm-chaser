#!/usr/bin/env python3
"""Checks for the next morning's and the near days' half of the Colorado misses (research/PLAN.md section 76, stretches A and B). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_near.py        (exits 1 on the first failure)"""
import csv
import datetime as dt
import gzip
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_misses as cm  # noqa: E402
import colorado_near as h  # noqa: E402

D, IN = dt.date, 39.3701
WINTER_DAY, SUMMER_TIME = D(2024, 1, 15), D(2024, 3, 20)                          # report mornings: 5 am is 12Z on the first, 11Z on the second


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(f, *a):
    try:
        f(*a)
    except SystemExit as e:
        return str(e)
    return ""


def near(a, b):
    return a is not None and abs(a - b) < 1e-6


# ---------- a small archive: hour h of the 12z run brings h mm, the six hours to hour h of the 06z run h mm ----------
tmp = pathlib.Path(tempfile.mkdtemp())
for f in ("blend/asnow1h/12z", "blend/asnow", "hrrr", "storm-ski", "alta-or-home"):
    (tmp / f).mkdir(parents=True)
z = lambda run, hour, lead: f"{dt.datetime(run.year, run.month, run.day, hour) + dt.timedelta(hours=lead):%Y-%m-%dT%HZ}"  # noqa: E731
NBM = ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end", "asnow", "units", "grid_km"]


def nbm(path, cycle, runs, points, periods, drop=(), scale=1):
    with (tmp / path).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(NBM)
        for run in runs:
            for p in points:
                w.writerows([run, f"{cycle:02d}", p, a, b, b - a, z(run, cycle, a), z(run, cycle, b), b / 1000 * scale, "m", 1] for a, b in periods if (run, p, b) not in drop)


def before(m, k=1):
    return m - dt.timedelta(days=k)


hours, sixes = [(k - 1, k) for k in range(1, 37)], [(k - 6, k) for k in range(6, 169, 6)]
gap = D(2024, 1, 20)
nbm("blend/asnow1h/12z/2023-24.csv", 12, [before(WINTER_DAY), before(SUMMER_TIME), before(gap)], h.AT.values(), hours, drop={(before(gap), "R-COPPER", 7), (before(SUMMER_TIME), "R-WINTERPARK", 24)})
nbm("blend/asnow1h/12z/2026-27.csv", 12, [D(2026, 12, 1)], h.AT.values(), hours)
B_RUNS = [before(m, k) for m in (WINTER_DAY, SUMMER_TIME) for k in (2, 3, 4)]
nbm("blend/asnow/2023-24.csv", 6, B_RUNS, set(h.FIVE.values()), sixes, drop={(before(WINTER_DAY, 2), "STORM", 42)})
nbm("blend/asnow/2026-27.csv", 6, [D(2026, 12, 1)], set(h.FIVE.values()), sixes)
with (tmp / "hrrr/2023-24.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["run_utc", "point", "lead_h", "valid_utc", "apcp_mm", "asnow_mm"])
    w.writerows([f"{before(m):%Y%m%d}12", p, k, "", 0, 10 * k] for m in (WINTER_DAY, SUMMER_TIME) for p in h.AT.values() for k in (20, 23, 24))
with gzip.open(tmp / "storm-ski/gefs.csv.gz", "wt", newline="") as f:
    w = csv.writer(f)
    w.writerow(["run", "kind", "hour", "CLN", "JHRV", "CABTP", "SCEC2", "STORM"])
    w.writerows([run, k, t, 0, 0, *[v] * 3] for run in (before(WINTER_DAY, 2), before(SUMMER_TIME)) for k, v in (("t", -9), ("u", 9), ("v", 0)) for t in range(6, 133, 6))
for y, fam in ((y, fam) for y in cm.SIX for fam in ("gefs", "ecmwf")):
    with gzip.open(tmp / f"alta-or-home/{y}-{fam}.csv.gz", "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["issue", "place", "morning", "what", "m0", "m1"])
        w.writerows([before(WINTER_DAY, 2), p, k, what, 0, v if fam == "gefs" else 50] for p in set(h.FIVE.values()) for k in range(2, 10) for what, v in (("utah", 2 * k), ("water", 99)) if y == 2023)

# ---------- the clock ----------
n, hr = h.hourly(tmp)
at = lambda v, c, m, k=1: v.get((c, before(m, k), m))  # noqa: E731
check(near(at(n, "STORM", WINTER_DAY), sum(range(1, 25)) / 1000 * IN) and near(at(hr, "STORM", WINTER_DAY), 240 / 25.4), "in standard time a report takes the 12z run's hours 1 to 24")
check(near(at(n, "STORM", SUMMER_TIME), sum(range(1, 24)) / 1000 * IN) and near(at(hr, "STORM", SUMMER_TIME), 230 / 25.4), "in daylight time, when the report ends an hour earlier, hours 1 to 23")
late = h.ahead(h.ff.load_asnow(tmp, ["2023-24"]))
want = {2: (36, 42, 48, 54), 3: (60, 66, 72, 78), 4: (84, 90, 96, 102)}
check(all(near(at(late, "CABTP", m, k), sum(v) / 1000 * IN) for m in (WINTER_DAY, SUMMER_TIME) for k, v in want.items()), "two to four mornings out, the 06z run's four six-hour periods to 12Z, winter and daylight time alike")
check(near(at(late, "HIGH", WINTER_DAY, 3), at(late, "SMASS", WINTER_DAY, 3)) and "HIGH" in h.AT and h.AT["HIGH"] != h.AT["SMASS"], "Highlands reads Snowmass's number there, and its own point the next morning")

# ---------- a missing piece ----------
check(at(n, "CO070", gap) is None and at(n, "STORM", gap) is not None, "a missing hour leaves that resort without a number, and no other")
check(at(n, "CABTP", SUMMER_TIME) is not None, "the hour after a daylight-time report ends isn't missed")
check(at(late, "STORM", WINTER_DAY, 2) is None and at(late, "STORM", WINTER_DAY, 3) is not None, "a missing six hours leaves that morning without a number, and no other")
s = h.start(n, hr)
check(near(at(s, "STORM", WINTER_DAY), (at(n, "STORM", WINTER_DAY) + at(hr, "STORM", WINTER_DAY)) / 2) and at(s, "CABTP", WINTER_DAY) == at(n, "CABTP", WINTER_DAY), "the start is the average at Steamboat, NBM alone at Winter Park")
check(at(s, "STORM", gap) is None and at(s, "CABTP", gap) is not None, "without HRRR there is no average, and half of one never stands in")
nbm("blend/asnow/2024-25.csv", 0, [D(2025, 1, 10)], set(h.FIVE.values()), sixes)
check(not h.ahead(h.ff.load_asnow(tmp, ["2024-25"])), "another run than 06z doesn't stand in")

# ---------- this winter is locked, and a count sees no amount ----------
private = tmp / "reports.csv"


def reports(amount):
    private.write_text("resort,date,snow_in,estimated\n" + "".join(f"{p},{d},{amount},no\n" for p in cm.PLACES.values() for d in (WINTER_DAY, SUMMER_TIME, D(2026, 12, 2), D(2026, 12, 3))))
    return cm.reports(private)


have = reports(4)
a, b = h.load(tmp, have)
check(max(max(v) for v in have.values()) < cm.LOCK and all((rs.day < cm.LOCK.toordinal()).all() and len(rs.f) for st in (a, b) for rs in (st.rs, *(o[0] for k, o in st.others.items() if "before" not in k))), "nothing from this winter is loaded, though the files hold it")
check("locked" in refused(cm.rows, {("STORM", D(2026, 12, 1), D(2026, 12, 2)): 5.}, have, cm.weather(tmp)), "and a number for this winter stops the script")
usa = [o[0] for st in (a, b) for k, o in st.others.items() if "American" in k]
check(set(usa[0].day) == {WINTER_DAY.toordinal()} and set(usa[0].lead) == {1} and np.allclose(usa[0].f[usa[0].place == 0], 2 * cm.LEVEL["STORM", "gefs"]) and set(usa[1].lead) == {2} and {(m - d).days for _, d, m in h.american(tmp)} == {2, 3, 4},
      "the American's second morning stands beside the next morning's number, at Utah's level, and its water isn't taken for snow")
check(np.allclose(a.rs.t, -9) and np.allclose(cm.bearing(a.rs.u, a.rs.v), 270), "each row has the weather forecast for its hours")
check([k for k, o in a.others.items() if o[2]] == ["HRRR alone, 6 winters", "The American ensemble, a day older, 6 winters"] and "NBM alone" in a.others and not a.ahead and list(b.ahead) == ["2 mornings out", "3 mornings out", "4 mornings out"], "HRRR and the American are the ones that haven't changed since; days ahead only in B")
script = [sys.executable, str(ROOT / "research/colorado_near.py")]
texts = [subprocess.run([*script, "counts", str(tmp), str(private)], capture_output=True, text=True).stdout for x in (4, 11) if reports(x)]
check(texts[0] == texts[1] and "ten-day blocks" in texts[0] and all(np.isnan(x) for v in cm.exists(reports(4)).values() for x in v.values()), "counts are the same whatever the amounts, which never reach them")
for a in ([], ["--reviewd"]):
    r = subprocess.run([*script, "read", str(tmp), str(private), str(tmp / "out.md"), *a], capture_output=True, text=True)
    check(r.returncode != 0 and "--reviewed" in r.stderr and not (tmp / "out.md").exists(), f"read refuses {'without --reviewed' if not a else 'a misspelt one'}, and writes nothing")

print("all good")
