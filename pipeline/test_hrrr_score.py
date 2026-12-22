#!/usr/bin/env python3
"""Checks for hrrr_score.py (the short-range scorer, research/PLAN.md section 6, "Scorer design"). The design's own
list ("Tests before any result is read") comes first, then the scorer's other rules. Synthetic inputs, plus one
fixture of real cell metadata (pipeline/fixtures/hrrr/points-2020-21-resorts.csv: the stake and resort rows of
research-data hrrr/points-2020-21.csv; no forecast or observed value). No network, no pytest.
Run: python3 pipeline/test_hrrr_score.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402

UTC = dt.timezone.utc
D = dt.date
OBS_CFG = json.loads((HERE / "obs.json").read_text(encoding="utf-8"))
HPOINTS = json.loads((HERE.parent / "research" / "hrrr_points.json").read_text(encoding="utf-8"))
FIXTURE = HERE / "fixtures" / "hrrr" / "points-2020-21-resorts.csv"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def totals(run, point, cell, values):
    """T rows for one run and cell: values {lead: (apcp_mm, asnow_mm)}."""
    return {(hs.run_key(run), hs.pkey(point, cell), lead): {"apcp": str(a), "asnow": str(s)} for lead, (a, s) in values.items()}


def linear(run, point, cell, leads, rate=1.0):
    """Run totals that grow by `rate` mm an hour, so a window's total is rate x its hours (and names its leads)."""
    return totals(run, point, cell, {h: (rate * h, 10 * rate * h) for h in leads})


def item(day, a, b, obs, site="X", step=None):
    return {"site": site, "day": day, "season": hs.bs.season_of(day), "obs": obs, "a": a, "b": b, "step": step}


def resort_series(point="R-COPPER", name="Copper Mountain", obs=None, kind="resort", cells=None):
    return {"name": name, "kind": kind, "site": "CO070", "region": "Colorado", "point": point, "var": "asnow",
            "cells": cells or {"scored": (0, 0)}, "obs": obs or {}, "why": {}, "corrections": {}, "step": 1.0,
            "stated_clock": True}


# ================================================================ the design's list
# 1. The cell table is rebuilt from the points files.
DESIGN_TABLE = {   # point: (H m, cell, km, terrain m, nearest cell terrain m), research/PLAN.md section 6, "Cell"
    "CLN-STAKE": (2945, (0, 1), 2.0, 2929, 2825), "R-ALTA": (2945, (0, 1), 2.0, 2929, 2825),
    "R-SNOWBIRD": (2999, (0, 0), 0.9, 3044, 3044), "R-JACKSON": (2920, (0, -1), 3.3, 2891, 2719),
    "R-TARGHEE": (2682, (-1, 1), 2.7, 2653, 2513), "R-STEAMBOAT": (3225, (0, 1), 3.9, 3043, 2974),
    "R-SNOWMASS-PLUME": (3234, (0, 0), 0.04, 3290, 3290), "R-WINTERPARK": (3149, (-1, 0), 2.0, 3196, 2934),
    "R-ABASIN": (3696, (0, 1), 2.0, 3718, 3431), "R-COPPER": (3434, (0, -1), 1.8, 3418, 3332),
    "R-HIGHLANDS": (3222, (-1, 0), 3.0, 3335, 2937),
}
points = hs.load_points([FIXTURE])
tab = {r["point"]: r for r in hs.cell_table(points, OBS_CFG, HPOINTS)}
got = {p: (r["H"], r["cell"], round(r["km"], 2 if p == "R-SNOWMASS-PLUME" else 1), round(r["hgt"]), round(r["nearest_hgt"]))
       for p, r in tab.items()}
check(got == DESIGN_TABLE, "the cell table is rebuilt from the points files: H, cell, km and both terrains as the design's table")
moved = {p for p, r in tab.items() if hs.rule_cell({(dj, di): c for (q, dj, di), c in points.items() if q == p}, r["H"])
         != (lambda cells: min(cells, key=lambda k: (abs(cells[k]["hgt"] - r["H"]), cells[k]["km"], k)))(
             {(dj, di): c for (q, dj, di), c in points.items() if q == p})}
check(moved == {"R-SNOWBIRD", "R-STEAMBOAT", "R-ABASIN", "R-HIGHLANDS"},
      "the 50 m tolerance matters exactly where the design says (at zero, Snowbird, Steamboat, Arapahoe Basin and Highlands move)")
hl = {(dj, di): c for (q, dj, di), c in points.items() if q == "R-HIGHLANDS"}
best = min(hl, key=lambda k: abs(hl[k]["hgt"] - 3222))
other = min([k for k in hl if abs(hl[k]["hgt"] - hl[best]["hgt"]) <= 50], key=lambda k: hl[k]["km"])
check(hs.rule_cell(hl, 3222) == (-1, 0) and other == (0, -1),
      "the tolerance is on the mismatch |terrain - H| (the other reading, 50 m of the best cell's terrain, picks 0,-1 at Highlands)")
with tempfile.TemporaryDirectory() as tmp:
    bad = pathlib.Path(tmp) / "points-x.csv"
    text = FIXTURE.read_text().replace(",2928.9,", ",2930.0,", 1)
    bad.write_text(text)
    try:
        hs.load_points([FIXTURE, bad])
        ok = False
    except ValueError:
        ok = True
check(ok, "points files that disagree on a cell's terrain stop the scorer")

# 2. A January resort morning uses f24 to f48 and an April one f23 to f47 (long); first24 and the 23 h partner.
T = {}
for run, leads in ((dt.datetime(2024, 1, 13, 12), (20, 23, 24, 44, 47, 48)), (dt.datetime(2024, 1, 14, 12), (20, 23, 24)),
                   (dt.datetime(2024, 4, 8, 12), (20, 23, 24, 44, 47, 48)), (dt.datetime(2024, 4, 9, 12), (20, 23, 24))):
    T.update(linear(run, "R-COPPER", (0, 0), leads))
hrs = lambda v: round(v * hs.MM)  # noqa: E731  (1 mm an hour: inches back to hours)
jan, apr = hs.obs_end("resort", D(2024, 1, 15)), hs.obs_end("resort", D(2024, 4, 10))
check(jan.hour == 12 and apr.hour == 11, "resort report mornings end at 12Z in January and 11Z in April")
jl = hs.window_value(T, jan, "long", "R-COPPER", (0, 0), "apcp")[0]
al = hs.window_value(T, apr, "long", "R-COPPER", (0, 0), "apcp")[0]
T2 = {k: v for k, v in T.items() if not (k[0] == "2024011312" and k[2] == 48)}
check(hrs(jl) == 24 and hrs(al) == 24 and hs.window_value(T2, jan, "long", "R-COPPER", (0, 0), "apcp")[0] is None
      and hs.window_value({k: v for k, v in T.items() if not (k[0] == "2024040812" and k[2] == 23)}, apr, "long",
                          "R-COPPER", (0, 0), "apcp")[0] is None,
      "long: January f24-f48 (needs f48), April f23-f47 (needs f23)")
check(hrs(hs.window_value(T, jan, "first24", "R-COPPER", (0, 0), "apcp")[0]) == 24
      and hrs(hs.window_value(T, apr, "first24", "R-COPPER", (0, 0), "apcp")[0]) == 23
      and hrs(hs.window_value(T, apr, hs.LONG_23, "R-COPPER", (0, 0), "apcp")[0]) == 23,
      "first24 is f00-f24 in January and f00-f23 in April; the 23 h pair's long is f24-f47")

# 3. Collins ends at 11Z in both.
check(all(hs.obs_end(k, d).hour == 11 for k in ("collins", "alta-check") for d in (D(2024, 1, 15), D(2024, 4, 10)))
      and hs.obs_end("alta-check", D(2024, 1, 15)) == hs.obs_end("collins", D(2024, 1, 14)),
      "Collins ends at 11Z in January and April; Alta's resort morning M is Collins row M-1")

# 4. A clock-change morning and a missing run total are left out, not scored.
mornings = [D(2024, 3, 9), D(2024, 3, 10), D(2024, 3, 11)]
Tc = {}
for m in mornings:
    for back, leads in ((2, (20, 23, 24, 44, 47, 48)), (1, (20, 23, 24))):
        r = m - dt.timedelta(days=back)
        Tc.update(linear(dt.datetime(r.year, r.month, r.day, 12), "R-COPPER", (0, 0), leads))
    r = m - dt.timedelta(days=1)
    Tc.update(linear(dt.datetime(r.year, r.month, r.day, 0), "R-COPPER", (0, 0), (8, 11, 12, 24, 32, 35, 36)))
s = resort_series(obs={m: 5.0 for m in mornings})
recs = hs.build_records([s], Tc, mornings)
by = {r["day"]: r for r in recs}
check(hs.clock_change(D(2024, 3, 10)) and hs.clock_change(D(2024, 11, 3)) and not hs.clock_change(D(2024, 3, 11))
      and by[D(2024, 3, 10)]["why_obs"].startswith("clock-change")
      and [r["day"] for r in hs.scored(recs, "first24")] == [D(2024, 3, 9), D(2024, 3, 11)],
      "the spring and fall changeover Sundays are clock-change mornings, left out of every table")
Tm ={k: v for k, v in Tc.items() if not (k[0] == "2024030800" and k[2] == 36)}
r9 = hs.build_records([s], Tm, [D(2024, 3, 9)])[0]
check(by[D(2024, 3, 9)]["fc"]["short"] is not None
      and r9["fc"]["short"] is None and r9["why_fc"]["short"] == "missing run total" and hs.scored([r9], "short") == []
      and hs.out_reason(r9, "short") == "missing run total" and hs.scored([r9], "first24") != [],
      "a missing run total leaves that window's site-day out (counted), never zero; other windows keep it")
Tf = dict(Tm)
Tf.update(totals(dt.datetime(2024, 3, 8, 0), "R-COPPER", (0, 0), {12: (5.0, 50.0), 36: (4.0, 40.0)}))
rf = hs.build_records([s], Tf, [D(2024, 3, 9)])[0]
check(rf["fc"]["short"] is None and rf["why_fc"]["short"] == "run total falls (fetch's tolerance)",
      "a run total falling past the fetch's tolerance is a reason, not a value")

# 5. An estimated row is never an observation.
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "r.csv"
    f.write_text("resort,date,snow_in,estimated\nCopper Mountain,2024-01-01,5,no\nCopper Mountain,2024-01-02,7,yes\n"
                 "Copper Mountain,2024-01-03,,unknown\nCopper Mountain,2024-01-04,0,no\nCopper Mountain,2024-01-05,3,unknown\n")
    ro = hs.resort_obs([f])
vals, why = ro["Copper Mountain"]
check(vals == {D(2024, 1, 1): 5.0, D(2024, 1, 4): 0.0} and why[D(2024, 1, 2)] == "estimated"
      and why[D(2024, 1, 3)] == "no value" and why[D(2024, 1, 5)].startswith("estimated"),
      "an estimated row (yes, or anything but no) is never an observation; a blank is no value, a 0 is a 0")

# 6. Ties at the gauge step.
check(hs.closer(0.0, 0.02, 0.08, hs.STEP_IN) == "tie" and hs.closer(0.1, 0.00, 0.08, hs.STEP_IN) == "tie",
      "a 0.0\" reading against 0.02\" and 0.08\" is a tie, and so is a 0.1\" SNOTEL day against 0.00\" and 0.08\"")
check(hs.closer(0.0, 0.02, 0.08, None) == "a" and hs.closer(0.3, 0.30, 0.0, hs.STEP_IN) == "a" and hs.closer(0.3, 0.30, 0.10, hs.STEP_IN) == "tie"
      and hs.closer(0.0, 0.05, 0.05, None) == "tie",
      "without the step the smaller error wins; with it a forecast closer at both ends wins; equal errors tie")

# 7. Six non-tied site-days on two consecutive wet dates are one block and give no reading.
d0 = D(2023, 1, 10)
six = [item(d0 + dt.timedelta(days=i), 0.5, 0.9, 0.5, site=s_) for i in (0, 1) for s_ in ("A", "B", "C")]
res = hs.compare(six, 0.10, [("all days", None)])["all days"]
check(res["pre"]["a"] == 6 and res["pre"]["blocks"] == 1 and (res["pre"]["va"], res["pre"]["vb"]) == (1, 0)
      and res["reading"].startswith("description"),
      "six non-tied site-days on two consecutive wet dates are one block, one vote, no reading")

# 8. A three-day storm of win, tie, win casts one vote.
storm = [item(d0, 0.5, 0.9, 0.5), item(d0 + dt.timedelta(days=1), 0.7, 0.7, 0.2), item(d0 + dt.timedelta(days=2), 0.4, 0.0, 0.4)]
res = hs.compare(storm, 0.10, [("all days", None)])["all days"]["pre"]
check((res["a"], res["tie"], res["b"]) == (2, 1, 0) and res["blocks"] == 1 and (res["va"], res["vb"]) == (1, 0),
      "a three-day storm of win, tie, win casts one vote")
split = [item(d0, 0.5, 0.9, 0.5), item(d0 + dt.timedelta(days=1), 0.9, 0.5, 0.5)]
res = hs.compare(split, 0.10, [("all days", None)])["all days"]["pre"]
check(res["blocks"] == 1 and (res["va"], res["vb"]) == (0, 0), "an even split is a tied block, dropped")

# 9. A dry date between two storms separates them; a date with no pair ends a run.
three = [item(d0, 0.5, 0.9, 0.5), item(d0 + dt.timedelta(days=1), 0.0, 0.0, 0.0), item(d0 + dt.timedelta(days=2), 0.5, 0.9, 0.5)]
bm = hs.blocks(three, 0.10)
gap = [item(d0, 0.5, 0.9, 0.5), item(d0 + dt.timedelta(days=2), 0.5, 0.9, 0.5)]
check(len(set(bm.values())) == 3 and len(set(hs.blocks(gap, 0.10).values())) == 2
      and hs.compare(three, 0.10, [("all days", None)])["all days"]["pre"]["va"] == 2,
      "a dry date between two storms separates them (three blocks); a missing date ends a run")
wetb = [item(d0, 0.0, 0.0, 0.0, site="A"), item(d0, 0.0, 0.12, 0.0, site="B")]
check(len(set(hs.blocks(wetb + [item(d0 + dt.timedelta(days=1), 0.0, 0.0, 0.0, site="A")], 0.10).values())) == 2,
      "a date is wet if any site's observation or either forecast reaches the threshold")
sub = hs.compare(three, 0.10, [("all days", None), ('either says 0.50"+', 0.50)])
check(sub['either says 0.50"+']["pre"]["blocks"] == 2 and sub["all days"]["pre"]["blocks"] == 3,
      "a subset keeps the blocks drawn on the all-days pairs")
blk_all = [item(d0, 2.0, 5.0, 4.0), item(d0 + dt.timedelta(days=1), 3.0, 6.0, 5.0)]
part = [blk_all[0]]
check(hs.compare(part, 1.0, [("all days", None)], block_items=blk_all)["all days"]["pre"]["blocks"] == 1
      and set(hs.blocks(blk_all, 1.0).values()) == {0},
      "(e): blocks drawn on 'together' are kept by the 24 h and 23 h tables")

# 10. A day the gauge fell 0.2" is in no table or pair of this section (question 1 keeps it as zero).
with tempfile.TemporaryDirectory() as tmp:
    f = pathlib.Path(tmp) / "snotel_daily.csv"
    f.write_text("triplet,date,prec\n1:X:SNTL,2024-01-01,10.0\n1:X:SNTL,2024-01-02,9.8\n1:X:SNTL,2024-01-03,9.7\n"
                 "1:X:SNTL,2024-01-04,10.0\n1:X:SNTL,2024-01-05,\n1:X:SNTL,2024-01-06,10.2\n")
    so = hs.snotel_obs(f)
v, corr = so["1:X:SNTL"]
check(corr == {D(2024, 1, 2): -0.2} and v == {D(2024, 1, 3): 0.0, D(2024, 1, 4): 0.3}
      and hs.bs.snotel_water({D(2024, 1, 1): 10.0, D(2024, 1, 2): 9.8}) == {D(2024, 1, 2): 0.0},
      "a 0.2\" fall is a gauge correction (no value here; question 1 still keeps it as 0); a 0.1\" fall is 0; a blank gives none")
cfg = {"sites": [{"code": "CLN", "stations": [{"triplet": "1:X:SNTL", "name": "X"}]}], "reports": {}}
ser = hs.build_series(cfg, {}, so, None, {})
Tg = {}
for d in (D(2024, 1, 2), D(2024, 1, 3)):
    for back, cyc, leads in ((0, 0, (8, 11, 12, 24, 32, 35, 36)), (0, 12, (20, 23, 24)), (1, 12, (20, 23, 24, 44, 47, 48))):
        r = d - dt.timedelta(days=back)
        Tg.update(linear(dt.datetime(r.year, r.month, r.day, cyc), "1:X:SNTL", (0, 0), leads, rate=0.1))
grec = hs.build_records(ser, Tg, [D(2024, 1, 2), D(2024, 1, 3)])
check(ser[0]["step"] == 0.1 and grec[0]["why_obs"].startswith("gauge correction")
      and all(D(2024, 1, 2) not in [r["day"] for r in hs.scored(grec, w)] for w in hs.WINDOWS)
      and [it["day"] for it in hs.pair_items(grec, lambda r: r["fc"]["short"], lambda r: r["fc"]["long"])] == [D(2024, 1, 3)],
      "the corrected day is in no window's table and on neither side of a pair; the next day is")

# 11. A 2026-27 RRFS day has no HRRR or Blend beside it.
rser = [{"name": "X (SNOTEL)", "kind": "snotel", "site": "CLN", "var": "apcp", "blend_clock": "calendar day"},
        {"name": "Copper Mountain", "kind": "resort", "site": "CO070", "var": "asnow"}]
rre = [{"series": "X (SNOTEL)", "kind": "snotel", "cell": "scored", "day": D(2026, 11, 20), "var": "apcp", "obs": 0.3,
        "fc": {"first24": 0.2, "short": 0.25, "long": 0.4}, "period": hs.RRFS_SOURCES[1][3]},
       {"series": "Copper Mountain", "kind": "resort", "cell": "scored", "day": D(2026, 11, 20), "var": "asnow", "obs": 4.0,
        "fc": {"first24": 3.0, "short": None, "long": 2.0}, "period": hs.RRFS_SOURCES[1][3]}]
core = {"data": {}, "seasons": {}, "grid_km": {}}
rows = hs.rrfs_rows(rre, [], core, rser)
md = hs.rrfs_list_md([r for r in rows if r["kind"] == "snotel"], "# t", [])
check(len(rows) == 5 and all(r["hrrr"] is None and r["blend"] is None for r in rows)
      and md.count("| unpaired | unpaired |") == 3,
      "a 2026-27 RRFS day has no HRRR or Blend beside it (printed 'unpaired'); a window RRFS lacks is not listed")
rpriv = [r for r in rows if r["kind"] not in ("snotel", "collins")]
check(len(rpriv) == 2 and "Copper Mountain" not in md, "resort RRFS days go only to the private list")

# 12. A pair missing one member is dropped from both sides.
prec = [{"series": "A", "day": d0 + dt.timedelta(days=i), "season": 2022, "obs": o, "fc": {"x": a, "y": b}, "step": None}
        for i, (o, a, b) in enumerate([(1.0, 2.0, 0.0), (1.0, None, 50.0), (1.0, 1.0, 1.5)])]
its = hs.pair_items(prec, lambda r: r["fc"]["x"], lambda r: r["fc"]["y"])
st = hs.compare(its, 0.10, [("all days", None)])["all days"]["pre"]
check(len(its) == 2 and st["n"] == 2 and abs(st["mean_b"] - (-0.25)) < 1e-9 and abs(st["mean_a"] - 0.5) < 1e-9,
      "a pair missing one member is dropped from both sides (the other member's 50\" is in no mean)")

# ================================================================ the scorer's other rules
check(hs.binom_p(10, 10) == 2 / 1024 and hs.binom_p(5, 10) == 1.0 and hs.binom_p(0, 0) == 1.0
      and abs(hs.binom_p(15, 20) - 0.04138946533203125) < 1e-12,
      "exact two-sided binomial at one half (15 of 20: P = 0.0414)")


def votes(n_a, n_b, season):
    out, d = [], D(season, 12, 1)
    for k in range(n_a + n_b):
        win = k < n_a
        out.append(item(d, 0.5 if win else 0.9, 0.9 if win else 0.5, 0.5))
        out.append(item(d + dt.timedelta(days=1), 0.0, 0.0, 0.0))   # a dry block between storms
        d += dt.timedelta(days=2)
    return out


rd_ok = hs.compare(votes(16, 4, 2022) + votes(6, 4, 2025), 0.10, [("all days", None)])["all days"]
rd_few = hs.compare(votes(15, 4, 2022) + votes(6, 4, 2025), 0.10, [("all days", None)])["all days"]
rd_held = hs.compare(votes(16, 4, 2022) + votes(5, 5, 2025), 0.10, [("all days", None)])["all days"]
rd_h9 = hs.compare(votes(16, 4, 2022) + votes(9, 0, 2025), 0.10, [("all days", None)])["all days"]
check(rd_ok["reading"] == "reading: a closer" and rd_few["reading"].startswith("description")
      and rd_held["reading"].startswith("description") and rd_h9["reading"].startswith("description"),
      "a reading needs 20 non-tied blocks before 2025-26 with P < 0.05 and 10 in 2025-26 on the same side of half")
check(rd_ok["pre"]["blocks"] == 40 and rd_ok["pre"]["va"] == 16, "dry blocks are counted as blocks and vote only if non-tied")


def brow(fc, obs, season, day=None):
    return {"fc_in": fc, "obs_in": obs, "season": season, "day": day or D(season, 12, 1), "step": None}


pre = [brow(0.6, o, 2022, D(2022, 12, 1) + dt.timedelta(days=i)) for i, o in enumerate([0.1, 0.2, 0.3, 0.2, 0.25] * 4)]
held = [brow(0.6, 0.2, 2025, D(2025, 12, 1) + dt.timedelta(days=i)) for i in range(20)]
check(hs.bias_reading(pre, held) == "forecast high" and hs.bias_reading(pre, held[:19]).startswith("no reading")
      and hs.bias_reading(pre, [brow(0.6, 0.9, 2025)] * 20).startswith("no reading")
      and hs.bias_reading([brow(0.2, o, 2022) for o in (0.1, 0.2, 0.3)] * 7, held).startswith("no reading: mean forecast inside"),
      "a bias reading: mean forecast outside the observed 25th-75th before 2025-26, and 2025-26 not thin on the same side")
check(hs.bias_reading(pre, held, pooled=True) == "forecast high"
      and hs.bias_reading(pre, [brow(0.6, 0.2, 2025, D(2025, 12, 1))] * 25, pooled=True).startswith("no reading"),
      "a pooled cell also needs 20 distinct dates")
check(hs.thin_cell([brow(1, 1, 2022, D(2022, 12, 1) + dt.timedelta(days=i % 10)) for i in range(25)], True)
      and not hs.thin_cell([brow(1, 1, 2022, D(2022, 12, 1) + dt.timedelta(days=i % 10)) for i in range(25)], False),
      "25 site-days on 10 dates: thin when pooled, not for one resort")

check([hs.snow_bin(x) for x in (0.99, 1.0, 2.99, 3.0, 5.999999999999, 6.0, 12.0)] ==
      ["< 1", "1–3", "1–3", "3–6", "6–12", "6–12", ">= 12"], "snow bins: an edge value belongs to the higher bin")
bd = hs.big_day_line([brow(6.0, 2.9, 2022), brow(6.0, 6.0, 2022), brow(2.0, 7.0, 2022), brow(7.0, 3.0, 2022)])
check("said 6\"+ n=3 thin: hit 33% (1), bust 33% (1); reported 6\"+ n=2 thin: missed 50% (1)" in bd[2],
      "hit, bust and missed shares (6\"+ said, under 3\" a bust, 3.0\" is not under 3\")")

check({k: (hs.stated_height(OBS_CFG, k) or (None,))[0] for k in
       ("alta", "snowbird", "jacksonhole-rendezvous-bowl", "grandtarghee", "steamboat-summit", "snowmass",
        "winterpark", "arapahoebasin", "copper", "aspenhighlands")} ==
      {"alta": 2945, "snowbird": 2999, "jacksonhole-rendezvous-bowl": 2920, "grandtarghee": 2682, "steamboat-summit": 3225,
       "snowmass": 3234, "winterpark": None, "arapahoebasin": None, "copper": None, "aspenhighlands": None},
      "H: the stated stake height in obs.json where there is one, else none (the point's height is used)")
pools = hs.pools_of([dict(resort_series(name=n), region=r, stated_clock=st) for n, r, st in
                     (("Jackson Hole", "Jackson", True), ("Grand Targhee", "Jackson", False), ("Steamboat", "Colorado", True),
                      ("Winter Park", "Colorado", False))])
stated = {v[0]: hs.clock_stated(OBS_CFG, v[2]) for v in hs.RESORTS.values()}
check({k: [m["name"] for m in v] for k, v in pools.items()} == {"Jackson": ["Jackson Hole"], "Colorado": ["Steamboat"]}
      and {p for p, x in stated.items() if x and p != "R-ALTA"} == {"R-JACKSON", "R-STEAMBOAT", "R-ABASIN", "R-COPPER"},
      "resorts pool only where obs.json states the report time (Jackson; Steamboat, Arapahoe Basin, Copper)")
clock_cfg = lambda t: {"reports": {"X": [{"slug": "x", "primary": True, **({"report_mt": t} if t else {})}]}}
check(hs.clock_stated(clock_cfg("05:00"), "x") and not hs.clock_stated(clock_cfg("07:00"), "x")
      and not hs.clock_stated(clock_cfg(None), "x")
      and next(r for r in OBS_CFG["reports"]["GTFM"] if r["primary"])["report_mt"] == "07:00" and not stated["R-TARGHEE"],
      "a report time stated at another hour (Targhee, 07:00) keeps the resort out of readings and pools; 05:00 qualifies")

check(hs.series_step([0.1, 0.2, 0.0, 1.3]) == 0.1 and hs.series_step([1.0, 2.0]) == 1.0
      and hs.series_step([0.25, 0.1]) == 0.01 and hs.series_step([]) is None, "each series' step is detected and printed")
check(hs.interval_step({"kind": "snotel", "step": 0.1}) == 0.1 and hs.interval_step({"kind": "collins", "step": 0.1}) is None
      and hs.interval_step({"kind": "snotel", "step": 0.01}) is None,
      "the step interval applies to SNOTEL differences in 0.1\" steps only (not to the stake's snow in tenths)")
cell = hs.cell_text([dict(brow(0.12, 0.1, 2022), step=0.1)] * 3)
check("medians as reported, 0.1\" step; gap within the step" in cell
      and "within the step" not in hs.cell_text([brow(0.12, 0.1, 2022)] * 3),
      "stepped cells mark their medians and a mean gap under 0.05\" as within the step")

with tempfile.TemporaryDirectory() as tmp:
    cw = pathlib.Path(tmp) / "c.csv"
    cw.write_text("date,new_snow,new_water,density\n2024-01-01,5,0.4,\n2024-01-02,,,\n2024-01-03,0,0,\n")
    w, sn = hs.collins_obs(cw)
check(w == {D(2024, 1, 1): 0.4, D(2024, 1, 3): 0.0} and sn == {D(2024, 1, 1): 5.0, D(2024, 1, 3): 0.0},
      "a blank Collins row stays missing (backtest_score.load_alta would read it as 0)")
ares = {"Alta": ({D(2021, 2, 14): 30.0, D(2021, 2, 20): 2.0}, {})}
aser = hs.build_series({"sites": [], "reports": OBS_CFG["reports"]}, {"R-ALTA": {"scored": (0, 1), "nearest": (0, 0)}},
                       {}, None, ares)
check(aser[0]["kind"] == "alta-check" and list(aser[0]["obs"]) == [D(2021, 2, 20)]
      and aser[0]["why"][D(2021, 2, 14)].startswith("Alta Feb 13-18") and set(aser[0]["cells"]) == {"scored"},
      "Alta's resort series is a check line on the stake's cell, Feb 13-18 2021 left out")
check(hs.population()[0] == D(2020, 12, 2) and hs.population()[-1] == D(2026, 4, 15)
      and D(2021, 4, 16) not in hs.population() and D(2021, 11, 15) in hs.population(),
      "population: ski days Nov 15 to Apr 15 from 2020-12-02 through 2025-26")
try:
    hs.check_private_out(HERE / "x")
    refused = False
except SystemExit:
    refused = True
with tempfile.TemporaryDirectory() as tmp:
    check(refused and hs.check_private_out(tmp) == pathlib.Path(tmp).resolve(),
          "the private day list is refused inside the repository and allowed outside it")

# ---------------------------------------------------------------- review round 1 (PR 31, Dec 16 2026)
# RRFS day span: the first and last days whose windows a pull can hold.
RET0, RET1 = hf.SOURCES["rrfs_retro"]["first_run"], hf.SOURCES["rrfs_retro"]["last_day"]
check(hs.RETRO_DAYS == (D(2024, 1, 8), D(2024, 2, 10)), "RRFS retro days run from the first run's date to two days after the last")
Tr = {}
Tr.update(linear(dt.datetime(2024, 1, 8, 12), "766:UT:SNTL", (0, 0), (20, 23, 24)))
Tr.update(linear(dt.datetime(2024, 1, 8, 12), "CLN-STAKE", (0, 0), (20, 23, 24)))
Tr.update(linear(dt.datetime(2024, 2, 8, 12), "R-COPPER", (0, 0), (20, 23, 24, 44, 47, 48)))
edge = [{"name": "G", "kind": "snotel", "site": "CLN", "region": "Utah", "point": "766:UT:SNTL", "var": "apcp",
         "cells": {"scored": (0, 0)}, "obs": {D(2024, 1, 8): 0.5}, "why": {}, "corrections": {}, "step": 0.1},
        {"name": "C", "kind": "collins", "site": "CLN", "region": "Utah", "point": "CLN-STAKE", "var": "apcp",
         "cells": {"scored": (0, 0)}, "obs": {D(2024, 1, 8): 0.5}, "why": {}, "corrections": {}, "step": 0.01},
        resort_series(obs={D(2024, 2, 10): 5.0})]
er = {(r["series"], r["day"]): r for r in hs.build_records(edge, Tr, hs.rrfs_days(Tr, hs.RETRO_DAYS, RET0), first_run=RET0)}
check(abs(er[("G", D(2024, 1, 8))]["fc"]["first24"] - 20 / 25.4) < 1e-9
      and abs(er[("C", D(2024, 1, 8))]["fc"]["first24"] - 23 / 25.4) < 1e-9,
      "RRFS first edge: the Jan 8 12z run's f20 and f23 are SNOTEL and Collins day Jan 8 (listed, not skipped)")
check(abs(er[("Copper Mountain", D(2024, 2, 10))]["fc"]["long"] - 240 / 25.4) < 1e-9
      and er[("Copper Mountain", D(2024, 2, 10))]["fc"]["first24"] is None
      and er[("G", D(2024, 1, 8))]["why_fc"]["long"].startswith("run before"),
      "RRFS last edge: the Feb 8 12z run's f24-f48 is resort morning Feb 10; a window with no run stays missing")
OPS0 = hf.SOURCES["rrfs_ops"]["first_run"]
To = linear(OPS0, "766:UT:SNTL", (0, 0), (8, 32))
To.update(linear(OPS0 + dt.timedelta(days=3), "766:UT:SNTL", (0, 0), (8,)))
od = hs.rrfs_days(To, None, OPS0)
orec = hs.build_records([dict(edge[0], obs={OPS0.date(): 0.5})], To, od, first_run=OPS0)
check(od[0] == OPS0.date() and od[-1] == OPS0.date() + dt.timedelta(days=5) and hs.rrfs_days({}, None, OPS0) == []
      and abs(orec[0]["fc"]["short"] - 24 / 25.4) < 1e-9,
      "RRFS operational days start on the first run's own date (its 00z run is that SNOTEL day's short) and end two days after the last run")

# (e): no reading on an assumed clock; a reading only if the same at both cells; pooled paired rows need 20 dates.
def rdg(*texts):
    return [{"all days": {"reading": t}} for t in texts]
DESC = "description (2025-26: under 10 non-tied blocks)"
v = rdg("reading: a closer", DESC)
hs.e_verdicts(v, False)
check([x["all days"]["reading"] for x in v] == [hs.NO_CLOCK, hs.NO_CLOCK], "(e): no reading at a resort on the assumed 5 am clock")
v = rdg("reading: a closer", "reading: b closer")
hs.e_verdicts(v, True)
v2 = rdg("reading: a closer", DESC)
hs.e_verdicts(v2, True)
check(all(x["all days"]["reading"].startswith("depends on the cell") for x in v + v2),
      "(e): cells that disagree (opposite winners, or a reading at one only) print 'depends on the cell', no winner")
v = rdg("reading: a closer", "reading: a closer")
hs.e_verdicts(v, True)
v1, v0 = rdg("reading: b closer"), rdg(DESC, DESC)
hs.e_verdicts(v1, True)
hs.e_verdicts(v0, False)
check(all(x["all days"]["reading"] == "reading: a closer (holds at both cells)" for x in v)
      and v1[0]["all days"]["reading"] == "reading: b closer" and v0[0]["all days"]["reading"] == DESC,
      "(e): the same reading at both cells holds; one cell keeps its reading; a description is left as it is")
eser = [dict(resort_series(name="Snowbird", point="R-SNOWBIRD"), region="Utah", stated_clock=False),
        resort_series(cells={"scored": (0, -1), "nearest": (0, 0)})]
em = {t: m for t, k, _, m in hs.e_comparisons(eser, []) if k == "snow"}
check(em["Snowbird (rule's cell)"]["eligible"] is False and em["Copper Mountain (nearest cell)"]["eligible"] is True
      and em["Pool: Colorado (rule's cell)"] == {"pooled": True, "eligible": True, "group": "Pool: Colorado"}
      and not any(t.startswith("Pool: Utah") for t in em),
      "(e): eligibility follows obs.json's stated clock (Snowbird no; Copper and its pool yes)")
pit = [item(D(2022, 1, 1) + dt.timedelta(days=i % 5), 5.0, 2.0, 5.0, site=f"S{i}") for i in range(25)]
pl = "\n".join(hs.compare_lines(hs.compare(pit, 1.0, hs.SUBSETS_SNOW), "first24", "long", 1, True))
ul = "\n".join(hs.compare_lines(hs.compare(pit, 1.0, hs.SUBSETS_SNOW), "first24", "long", 1))
check("| 25 thin: 5 distinct dates |" in pl and "| 25 |" in ul and "thin: 5" not in ul,
      "a pooled paired row with 20+ site-days on under 20 distinct dates is marked thin")

# (b): a verdict only at a co-located gauge or the stake; mismatched or unknown geometry keeps the statistics alone.
def bvotes(season, n, day0, a=0.5, b=0.9, obs=0.5, sites=("G",), dry=True):
    """n one-day storms two days apart from day0, member a closer at every site; between them a dry day, or
    (dry=False) a date with no pair, which also ends the block."""
    out = []
    for k in range(n):
        d = day0 + dt.timedelta(days=2 * k)
        out += [item(d, a, b, obs, site=x) for x in sites] + ([item(d + dt.timedelta(days=1), 0.0, 0.0, 0.0, site=sites[0])] if dry else [])
    return out
bit = [dict(x, site="Gauge") for x in bvotes(2022, 20, D(2022, 12, 1), 0.9, 1.4, 0.9) + bvotes(2025, 10, D(2025, 12, 1), 0.9, 1.4, 0.9)]
def b_md(labels):
    return hs.paired_md([("Gauge", bit)], [], labels)
ok_md, mis_md, unk_md = b_md({"Gauge": ("co-located (1.00 km)", True)}), b_md({"Gauge": ("mismatched (5.00 km)", False)}), b_md({})
row = "| 20 (20 / 0) |"
check(ok_md.count("reading: HRRR closer") == 3 and all(f"- {lab}: reading: HRRR closer" in ok_md for lab, _ in hs.SUBSETS_WATER),
      "(b): a co-located gauge with 20-0 and 10-0 block votes reads 'HRRR closer' on all three subsets")
check(all("reading:" not in m and m.count(f"{hs.NO_PAIRING}") == 3 and all(f"- {lab}: {hs.NO_PAIRING}" in m for lab, _ in hs.SUBSETS_WATER)
          and m.count(row) == ok_md.count(row) == 2 and "| 40 (20 / 0) | 1.91e-06 |" in m for m in (mis_md, unk_md)),
      "(b): the same votes at a mismatched gauge, or one with unknown geometry, print no verdict on any subset; statistics stay")

# (e): a pooled reading needs 20 distinct dates in each span, at both cells (30 rows on 10 dates are not enough).
def pool_md(n_held):
    its = (bvotes(2022, 20, D(2022, 12, 1), 5.0, 2.0, 5.0, ("R1", "R2", "R3"), False)
           + bvotes(2025, n_held, D(2025, 12, 1), 5.0, 2.0, 5.0, ("R1", "R2", "R3"), False))
    grp = {"24 h pair": its, "23 h pair": [], "together": its}
    e = [(f"Pool: Colorado ({c})", "snow", grp, {"pooled": True, "eligible": True, "group": "Pool: Colorado"})
         for c in ("rule's cell", "nearest cell")]
    return hs.paired_md([], e, {})
p10, p19, p20 = pool_md(10), pool_md(19), pool_md(20)
check("reading:" not in p10 and hs.NO_DATES in p10 and "| 30 thin: 10 distinct dates |" in p10 and "| 10 (10 / 0) |" in p10
      and "reading:" not in p19
      and "reading: first24 closer (holds at both cells)" in p20 and hs.NO_DATES not in p20,
      "(e): a pool with 10 unanimous held blocks on 10 dates (30 rows) gets no reading; 19 dates no; 20 dates yes")
single = hs.compare(bvotes(2022, 20, D(2022, 12, 1), 5.0, 2.0, 5.0, dry=False) + bvotes(2025, 10, D(2025, 12, 1), 5.0, 2.0, 5.0, dry=False),
                    1.0, hs.SUBSETS_SNOW)
check(single["all days"]["reading"] == "reading: a closer", "(e): the 20-date rule is the pool's; one resort's reading is unchanged")

# The private day list is refused in the data checkout and the public output tree (separate roots from the repo).
with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
    data, pub = pathlib.Path(t1) / "research-data", pathlib.Path(t1) / "research-data" / "hrrr-score"
    def priv_refused(x):
        try:
            hs.check_private_out(x, (data, pub))
            return False
        except SystemExit as e:
            return "published" in str(e)
    cli = None
    try:
        hs.main(["score", str(data), str(pub), "--reviewed", "--private-out", str(pub)])
    except SystemExit as e:
        cli = str(e)
    check(priv_refused(pub) and priv_refused(data) and priv_refused(pub / "results" / "p") and priv_refused(data / "x")
          and hs.check_private_out(t2, (data, pub)) == pathlib.Path(t2).resolve()
          and cli is not None and "published" in cli and not pub.exists(),
          "--private-out is refused in the data checkout or the output tree, before anything is read or written")

# ================================================================ night-before (eve), PLAN section 6, "Night-before window"
# Eve and each partner cover the same valid hours, 18Z of M-1 to the report's end, on every day of a season and clock.
spans_ok = True
for k in range(0, 182):
    m = D(2023, 11, 1) + dt.timedelta(days=k)
    for kind in ("resort", "collins"):
        end = hs.obs_end(kind, m)
        start = dt.datetime(end.year, end.month, end.day, 18) - dt.timedelta(days=1)
        for w in hs.EVE_KINDS:
            run, a, b = hs.eve_span(end, w)
            spans_ok &= (run + dt.timedelta(hours=a) == start and run + dt.timedelta(hours=b) == end.replace(tzinfo=None))
        spans_ok &= all(b == 18 if end.hour == 12 else b == 17 for b in [hs.eve_span(end, "eve")[2]])
        spans_ok &= hs.eve_span(end, "eve")[0].hour == 18 and hs.eve_span(end, "eve")[1] == 0
jan, apr = hs.obs_end("resort", D(2024, 1, 15)), hs.obs_end("resort", D(2024, 4, 10))
check(spans_ok and hs.eve_span(jan, "eve") == (dt.datetime(2024, 1, 14, 18), 0, 18)
      and hs.eve_span(jan, "first24 eve-hours") == (dt.datetime(2024, 1, 14, 12), 6, 24)
      and hs.eve_span(jan, "short eve-hours") == (dt.datetime(2024, 1, 14, 0), 18, 36)
      and hs.eve_span(jan, "long eve-hours") == (dt.datetime(2024, 1, 13, 12), 30, 48)
      and hs.eve_span(apr, "eve") == (dt.datetime(2024, 4, 9, 18), 0, 17) and hs.eve_span(apr, "long eve-hours")[1:] == (30, 47),
      "eve is the 18z run of M-1, f00-f18 (January) or f00-f17 (April, Collins); each partner has exactly its valid hours")
check(hs.eve_span(jan, "short morning") == (dt.datetime(2024, 1, 14, 0), 12, 18) and hs.eve_span(apr, "short morning")[1:] == (11, 18)
      and hs.eve_span(jan, "first24 morning") == (dt.datetime(2024, 1, 14, 12), 0, 6),
      "the quiet-morning spans: short's run over all the uncovered hours (f12 or f11 to f18), first24's f00-f06")
try:
    hs.eve_span(hs.obs_end("snotel", D(2024, 1, 15)), "eve")
    no_snotel = False
except ValueError:
    no_snotel = True
sn = {"name": "G (SNOTEL)", "kind": "snotel", "site": "CLN", "region": "Utah", "point": "766:UT:SNTL", "var": "apcp",
      "cells": {"scored": (0, 0)}, "obs": {D(2024, 1, 15): 0.5}, "why": {}, "corrections": {}, "step": 0.1}
check(no_snotel and "eve" not in hs.build_records([sn], {}, [D(2024, 1, 15)])[0]["fc"]
      and hs.out_reason(hs.build_records([sn], {}, [D(2024, 1, 15)])[0], "eve") == "window not defined at this clock",
      "eve is not defined at SNOTEL (08Z: 14 h of 24)")

# Window values: eve 18 h, the partners the same 18 h of their runs; the quiet mornings come from forecasts only.
def eve_T(m, morning_rate):
    """Run totals for report morning m at Copper (0,0): 1 mm of snow an hour on every run, except that short's and
    first24's runs grow by morning_rate over the uncovered morning hours."""
    m1, m2 = m - dt.timedelta(days=1), m - dt.timedelta(days=2)
    at = lambda d, h: dt.datetime(d.year, d.month, d.day, h)  # noqa: E731
    T = {}
    T.update(totals(at(m1, 18), "R-COPPER", (0, 0), {h: (0.1 * h, float(h)) for h in (14, 17, 18, 38, 41, 42)}))
    T.update(totals(at(m2, 12), "R-COPPER", (0, 0), {h: (0.1 * h, float(h)) for h in (6, 20, 23, 24, 30, 44, 47, 48)}))
    T.update(totals(at(m1, 0), "R-COPPER", (0, 0), {12: (0, 0.0), 18: (0, 6.0 * morning_rate), 36: (0, 6.0 * morning_rate + 18)}))
    T.update(totals(at(m1, 12), "R-COPPER", (0, 0), {6: (0, 6.0 * morning_rate), 24: (0, 6.0 * morning_rate + 18)}))
    return T
mq = D(2024, 1, 15)
rq = hs.build_records([resort_series(obs={mq: 1.0})], eve_T(mq, 1.0), [mq])[0]
rn = hs.build_records([resort_series(obs={mq: 1.0})], eve_T(mq, 3.0), [mq])[0]
ro = hs.build_records([resort_series(obs={mq: 40.0})], eve_T(mq, 1.0), [mq])[0]
rm = hs.build_records([resort_series(obs={mq: 1.0})], {k: v for k, v in eve_T(mq, 1.0).items() if k[2] != 6}, [mq])[0]
check(all(hrs(rq["fc"][w]) == 18 for w in hs.EVE_KINDS) and hrs(rq["fc"]["short morning"]) == 6
      and hs.quiet(rq) is True and hs.quiet(rn) is False and hs.quiet(ro) is True and hs.quiet(rm) is None
      and rm["why_fc"]["first24 eve-hours"] == "missing run total",
      "eve and its partners are 18 h each; a morning is quiet under 0.5\" of snow on both runs (6 mm is, 18 mm is not), "
      "whatever was reported; a missing run total makes it unknown, not quiet")

# Pairs: quiet mornings get (e)'s readings; all mornings stay a description; the clock and the two cells still rule.
votes = bvotes(2022, 20, D(2022, 12, 1), 5.0, 2.0, 5.0, dry=False) + bvotes(2025, 10, D(2025, 12, 1), 5.0, 2.0, 5.0, dry=False)
def eve_items(eligible=True, b_nearest=2.0):
    near = [dict(x, b=b_nearest) for x in votes]
    return [(f"Copper Mountain ({c})", "first24", {"quiet mornings": its, "all mornings": its}, [1.0, -1.0],
             {"pooled": False, "eligible": eligible, "group": "Copper Mountain"})
            for c, its in (("rule's cell", votes), ("nearest cell", near))]
em, en, ec = (hs.paired_md([], [], {}, eve_items()), hs.paired_md([], [], {}, eve_items(False)),
              hs.paired_md([], [], {}, eve_items(True, 5.0)))
check(em.count(f"- all days: {hs.EVE_MET}, eve closer (holds at both cells){hs.EVE_PENDING}") == 2
      and em.count(f"- all days: {hs.NO_EVE_ALL}") == 2 and "reading:" not in em + en + ec and "season-by-season" in em
      and hs.EVE_MET not in en and hs.NO_CLOCK in en
      and "depends on the cell" in ec and "n=2, mean +0.0\", median absolute 1.0\"" in em
      and "## Night-before (eve)" in em and "## Night-before" not in hs.paired_md([], [], {}),
      "eve: 20-0 and 10-0 block votes meet the block test on quiet mornings only, worded as a description pending the "
      "season-by-season check (never 'reading:'); an assumed clock or a split cell does not meet it")

# The quiet mornings are decided once, at the rule's cell, and both cells are compared on them (PR 46 review): three
# seasons where the cells alternate which one forecasts a quiet morning, and which forecast is closer.
two = dict(resort_series(), cells={"scored": (0, -1), "nearest": (0, 0)})
def cell_rec(cell, day, morning, eve, part, unknown=False):
    fc = {k: part for k in hs.EVE_KINDS}
    fc.update({"eve": eve, "short morning": None if unknown else morning, "first24 morning": morning})
    return {"series": two["name"], "kind": "resort", "cell": cell, "day": day, "season": hs.bs.season_of(day), "obs": 5.0,
            "fc": fc, "step": None}
crecs, even = [], set()
for y in (2021, 2022, 2023):
    for k in range(20):
        d = D(y, 12, 1) + dt.timedelta(days=2 * k)
        ev = k % 2 == 0                       # even: quiet at the rule's cell only, eve closer there, first24 at the nearest
        even |= {d} if ev and k else set()    # k == 0: the rule's cell has no total for short's morning (unknown)
        crecs.append(cell_rec("scored", d, 0.1 if ev else 0.8, 5.0 if ev else 2.0, 2.0 if ev else 5.0, unknown=k == 0))
        crecs.append(cell_rec("nearest", d, 0.8 if ev else 0.1, 2.0 if ev else 5.0, 5.0 if ev else 2.0))
cv = {x[0]: x for x in hs.eve_comparisons([two], crecs) if x[1] == "first24" and not x[0].startswith("Pool")}
qs, qn = (cv[f"Copper Mountain ({c})"][2]["quiet mornings"] for c in ("rule's cell", "nearest cell"))
cmd = hs.paired_md([], [], {}, list(cv.values()))
check({i["day"] for i in qs} == {i["day"] for i in qn} == even and len(even) == 27
      and all(i["a"] == 5.0 for i in qs) and all(i["a"] == 2.0 for i in qn)
      and len(cv["Copper Mountain (nearest cell)"][2]["all mornings"]) == 60 and len(cv["Copper Mountain (nearest cell)"][3]) == 60
      and "holds at both cells" not in cmd,
      "eve: quiet mornings are the rule's cell's at both cells (never each cell's own, which here share no morning); a "
      "morning unknown at the rule's cell is quiet at neither; the all-morning pairs and the forecast-only line keep every morning")
wsn = dict(resort_series(kind="collins", name="Collins water"), var="apcp")
check("eve" not in hs.build_records([wsn], {}, [mq])[0]["fc"] and "eve" in hs.build_records([resort_series(kind="collins")], {}, [mq])[0]["fc"],
      "eve windows are built for the snow series compared only: none on the stake's water")

# Files: the season, its 18z runs and the eve leads load together; a key held twice with two values stops the scorer.
with tempfile.TemporaryDirectory() as tmp:
    r0 = pathlib.Path(tmp)
    (r0 / "hrrr").mkdir()
    (r0 / "hrrr" / "2023-24.csv").write_text("run_utc,point,lead_h,valid_utc,apcp_mm,asnow_mm\n2024011500,P,12,,1.00,10.0\n")
    (r0 / "hrrr" / "2023-24-eve.csv").write_text("run_utc,point,lead_h,valid_utc,apcp_mm,asnow_mm\n2024011500,P,18,,2.00,20.0\n")
    (r0 / "hrrr" / "2023-24-18z.csv").write_text("run_utc,point,lead_h,valid_utc,apcp_mm,asnow_mm\n2024011518,P,18,,3.00,30.0\n")
    Tl = hs.load_totals(r0, "hrrr", ["2023-24", "2023-24-18z", "2023-24-eve"], {})
    (r0 / "hrrr" / "2023-24-x.csv").write_text("run_utc,point,lead_h,valid_utc,apcp_mm,asnow_mm\n2024011500,P,12,,1.50,10.0\n")
    try:
        hs.load_totals(r0, "hrrr", ["2023-24", "2023-24-x"], {})
        clash = False
    except ValueError:
        clash = True
check(len(Tl) == 3 and Tl[("2024011500", "P@0,0", 18)]["asnow"] == "20.0" and clash,
      "the season, -18z and -eve files load together; the same run, point and lead with two values stops the scorer")

# ================================================================ the CLI end to end, on a tiny synthetic data dir
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "data"
    (root / "hrrr").mkdir(parents=True)
    (root / "hrrr" / "points-2023-24.csv").write_text(FIXTURE.read_text())
    (root / "backtest" / "obs").mkdir(parents=True)
    days = [D(2024, 1, 10) + dt.timedelta(days=i) for i in range(6)]
    with (root / "hrrr" / "2023-24.csv").open("w", newline="") as fa, (root / "hrrr" / "2023-24-block.csv").open("w", newline="") as fb:
        wa, wb = csv.writer(fa), csv.writer(fb)
        wa.writerow(hf.COLUMNS)
        wb.writerow(hf.BLOCK_COLUMNS)
        for dd in [days[0] - dt.timedelta(days=2), days[0] - dt.timedelta(days=1)] + days:
            for cyc, leads in hf.HOURS.items():
                if cyc == 18:      # 18z runs live in their own file (below)
                    continue
                run = dt.datetime(dd.year, dd.month, dd.day, cyc)
                for p in ("766:UT:SNTL", "CLN-STAKE", "R-COPPER"):
                    for h in leads:
                        wa.writerow([hs.run_key(run), p, h, "", f"{0.5 * h:.2f}", f"{5 * h:.1f}"])
                        for c in ((0, 1), (0, -1)):
                            wb.writerow([hs.run_key(run), p, h, c[0], c[1], f"{0.6 * h:.2f}", f"{6 * h:.1f}"])
    # 18z runs at 5 mm of snow an hour; the eve leads with no morning snow (00z f18 = f12, 12z f06 = 0), so every
    # morning is quiet and, at the nearest cell, eve is 18 h x 5 mm (3.54") against first24's 24 x 5 mm (4.72").
    for lab, rows in (("2023-24-18z", [(18, h, 0.5 * h, 5 * h) for h in hf.HOURS[18]]),
                      ("2023-24-eve", [(0, 18, 6.0, 60.0), (12, 6, 0.0, 0.0), (12, 30, 15.0, 150.0)])):
        with (root / "hrrr" / f"{lab}.csv").open("w", newline="") as fa, (root / "hrrr" / f"{lab}-block.csv").open("w", newline="") as fb:
            wa, wb = csv.writer(fa), csv.writer(fb)
            wa.writerow(hf.COLUMNS)
            wb.writerow(hf.BLOCK_COLUMNS)
            for dd in [days[0] - dt.timedelta(days=2), days[0] - dt.timedelta(days=1)] + days:
                for cyc, h, a_, s_ in rows:
                    run = dt.datetime(dd.year, dd.month, dd.day, cyc)
                    for p in ("766:UT:SNTL", "CLN-STAKE", "R-COPPER"):
                        wa.writerow([hs.run_key(run), p, h, "", f"{a_:.2f}", f"{s_:.1f}"])
                        for c in ((0, 1), (0, -1)):
                            wb.writerow([hs.run_key(run), p, h, c[0], c[1], f"{1.2 * a_:.2f}", f"{1.2 * s_:.1f}"])
    with (root / "backtest" / "obs" / "snotel_daily.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["triplet", "date", "prec"])
        acc = 10.0
        for dd in [days[0] - dt.timedelta(days=1)] + days:
            w.writerow(["766:UT:SNTL", dd.isoformat(), f"{acc:.1f}"])
            acc += 0.3
    (root / "backtest" / "obs" / "alta_collins_daily.csv").write_text(
        "date,new_snow,new_water,density\n" + "".join(f"{dd.isoformat()},8,0.6,\n" for dd in days))
    rfile = pathlib.Path(tmp) / "resorts.csv"
    rfile.write_text("resort,date,snow_in,estimated\n" + "".join(f"Copper Mountain,{dd.isoformat()},7,no\n" for dd in days))
    out, priv = pathlib.Path(tmp) / "out", pathlib.Path(tmp) / "priv"
    with contextlib.redirect_stderr(io.StringIO()):
        cov = hs.main(["coverage", str(root), str(out), "--resorts", str(rfile)])
        try:
            hs.main(["score", str(root), str(out / "s")])
            gate = False
        except SystemExit as e:
            gate = "refused" in str(e)
        hs.main(["score", str(root), str(out / "s"), "--reviewed", "--resorts", str(rfile), "--private-out", str(priv)])
    files = sorted(p.name for p in (out / "s").iterdir())
    snow_pub, paired_pub = ((out / "s" / f).read_text(encoding="utf-8") for f in ("snow.md", "paired.md"))
    snow = (priv / "snow-full.md").read_text(encoding="utf-8")
    check("| Snowbird (SNOTEL) | scored | first24 | 6 / 0 |" in cov and "| Copper Mountain | scored | long | 6 / 0 |" in cov
          and "| Copper Mountain | nearest | long | 6 / 0 |" in cov and (out / "coverage.md").exists()
          and not (out / "water.md").exists(),
          "coverage counts scored site-days per series, cell and window and writes only coverage.md")
    check(gate and files == ["paired.md", "rrfs.md", "snow.md", "water.md"] and not (priv / "rrfs_resort_days.md").exists(),
          "score refuses without --reviewed; with it writes the four reports (no RRFS resort days here, so no private file)")
    cop = lambda t: t.split("## Copper Mountain\n")[1].split("\n## ")[0]  # noqa: E731
    check("n=6 **thin**: fc mean" in cop(snow) and "obs mean" not in cop(snow_pub) and f"n=6 **thin**: {hs.WITHHELD}" in cop(snow_pub)
          and "obs mean" not in snow_pub.split("## Pool: Colorado")[1] and "\u27e6" not in snow_pub + paired_pub + snow,
          "the public snow page keeps a private resort's counts and withholds its means and percentiles; the private copy is whole")
    stat = re.compile(r"\| [+-]\d+\.\d( \(within the step\))? \| [+-]\d")
    secs = [x for x in paired_pub.split("\n### ")[1:] if x.startswith(("Copper Mountain (rule", "Copper Mountain (near", "Pool"))]
    check(len(secs) >= 8 and not any(stat.search(x) for x in secs) and all(hs.WITHHELD in x for x in secs),
          "so do (e) and the night-before pairs, at both cells and in the pool")
    check("Pool: Colorado (Copper Mountain)" in snow and "n=6 **thin**: fc mean 5.67" in snow
          and "n=6 **thin**: fc mean 4.72" in snow,
          "the resort is scored at the rule's cell (0,-1: 6 mm of snow an hour, 144 mm = 5.67\") and at the nearest (4.72\")")
    paired = (priv / "paired-full.md").read_text(encoding="utf-8")
    sec = paired.split("### Copper Mountain (nearest cell): eve against first24's same hours")[1].split("\n### ")[0]
    check("| Copper Mountain | scored | eve (available, not scored) | 6 / 0 |" in cov
          and "| Copper Mountain | scored | first24 morning (available, not scored) | 6 / 0 |" in cov
          and "| Snowbird (SNOTEL) | scored | eve" not in cov and "availability, not what is scored" in cov
          and not [ln for ln in cov.splitlines() if "| eve" in ln and "water" in ln.lower()]
          and "| all days | before 2025-26 | 6 thin | 0% | 100% | 0% | -3.5 | -2.3 |" in sec.split("#### all mornings")[0]
          and "n=8, mean -1.2\", median absolute 1.2\"." in sec and "eve against long's same hours" in paired,
          "end to end: eve is read from the -18z file, its partners from the season and -eve files; the reports print "
          "the quiet-morning and all-morning pairs and the forecast-only difference (8 mornings have both forecasts, "
          "6 a report)")

print("all checks passed")
