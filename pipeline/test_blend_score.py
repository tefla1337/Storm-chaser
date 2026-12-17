#!/usr/bin/env python3
"""Checks for blend_score.py (the Blend from NOAA's archive: question 1's forecast-binned table, question 2's
daily range test, the provider cross-check). Synthetic inputs only; no network, no pytest.
Run: python3 pipeline/test_blend_score.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
import math
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402
import blend_score as b  # noqa: E402

UTC = dt.timezone.utc
H = dt.timedelta(hours=1)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def utc(*a):
    return dt.datetime(*a, tzinfo=UTC)


def z(t):
    return t.strftime("%Y-%m-%dT%HZ")


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def core_csv_rows(run_days, sites, value=lambda site, rd, lead: float(lead), cycle=7, skip=()):
    """Rows of a core file: every 6 h total f011..f263 of the run, value(site, run_date, lead_h) mm."""
    out = []
    for rd in run_days:
        run = utc(rd.year, rd.month, rd.day, cycle)
        for site in sites:
            for lead in range(11, 264, 6):
                if (site, rd, lead) in skip:
                    continue
                e = run + H * lead
                out.append([rd.isoformat(), f"{cycle:02d}", site, lead, z(e - 6 * H), z(e), f"{value(site, rd, lead):.2f}", 0.1])
    return out


CORE_HDR = ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end", "apcp_6h_mm", "grid_km"]
QMD_HDR = ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end", "p10_mm", "p50_mm", "p90_mm", "bare_mm", "grid_km"]
LOG_HDR = ["run_date", "status", "cycle_utc", "detail"]
QMD_LEADS = list(range(24, 91, 6)) + list(range(102, 163, 12))   # the 06z files from 2021-22 on


def qmd_csv_rows(run_days, sites, pcts=lambda site, rd, lead: (1.0, 2.0, 3.0), leads=QMD_LEADS, cycle=6):
    out = []
    for rd in run_days:
        run = utc(rd.year, rd.month, rd.day, cycle)
        for site in sites:
            for lead in leads:
                e = run + H * lead
                p10, p50, p90 = pcts(site, rd, lead)
                out.append([rd.isoformat(), f"{cycle:02d}", site, lead, z(e - 24 * H), z(e), p10, p50, p90, p50, 0.1])
    return out


# ------------------------------------------------------------------ matching: which four 6 h totals
S = dt.date(2025, 1, 20)
for clock, first, last in (("calendar day", utc(2025, 1, 20, 12), utc(2025, 1, 21, 6)),
                           ("stake, 04 MST", utc(2025, 1, 20, 18), utc(2025, 1, 21, 12))):
    ends = b.core_ends(S, clock)
    check(ends == [first, first + 6 * H, first + 12 * H, last], f"{clock}: the four totals end {z(first)} .. {z(last)}")
want = {("calendar day", 1): [29, 35, 41, 47], ("calendar day", 7): [173, 179, 185, 191],
        ("stake, 04 MST", 1): [35, 41, 47, 53], ("stake, 04 MST", 7): [179, 185, 191, 197]}
for (clock, n), hrs in want.items():
    run = utc(2025, 1, 20, 7) - dt.timedelta(days=n)
    got = [int((e - run) / H) for e in b.core_ends(S, clock)]
    check(got == hrs, f"{clock}, lead {n}: the 07z run of S-{n} supplies f{hrs[0]:03d}..f{hrs[-1]:03d} ({got})")
check(b.day_end(S, "calendar day") == utc(2025, 1, 21, 8) and b.day_end(S, "stake, 04 MST") == utc(2025, 1, 21, 11),
      "observation days end 08Z (SNOTEL, midnight PST) and 11Z (Alta row, 04 MST)")
check(b.day_end(dt.date(2025, 4, 1), "stake, 04 MST") == utc(2025, 4, 2, 11) and b.core_ends(dt.date(2025, 4, 1), "calendar day")[-1] == utc(2025, 4, 2, 6),
      "after the March clock change the windows stay 06Z (SNOTEL) and 12Z (stake)")

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    runs = [dt.date(2025, 1, 5) + dt.timedelta(days=i) for i in range(20)]
    gap = dt.date(2025, 1, 15)
    write_csv(root / "blend" / "core" / "2024-25.csv", CORE_HDR,
              core_csv_rows(runs, ["CLN"], skip={("CLN", dt.date(2025, 1, 10), 41)}))
    write_csv(root / "blend" / "core" / "2024-25-log.csv", LOG_HDR, [[gap.isoformat(), "gap", "", "07z missing; 01z missing"]])
    core = b.load_product(root, "core")
    v = b.core_daily(core, "CLN", S, "calendar day", 1)
    check(abs(v - (29 + 35 + 41 + 47) / 25.4) < 1e-9, "lead 1 SNOTEL day sums exactly f029+f035+f041+f047")
    v = b.core_daily(core, "CLN", S, "stake, 04 MST", 7)
    check(abs(v - (179 + 185 + 191 + 197) / 25.4) < 1e-9, "lead 7 stake day sums exactly f179+f185+f191+f197")
    # the gap's rows are in the CSV too (worst case): still missing, never zero
    check(gap not in core["seasons"][2024]["stored"] and b.core_daily(core, "CLN", gap + dt.timedelta(days=2), "calendar day", 2) is None
          and core["seasons"][2024]["gap"] == [gap], "a logged gap run-day is missing (None), not zero")
    check(b.core_daily(core, "CLN", dt.date(2025, 1, 11), "calendar day", 1) is None
          and b.core_daily(core, "CLN", dt.date(2025, 1, 11), "calendar day", 2) is not None,
          "a day with one of its four 6 h totals absent is left out (that lead only)")
    check(b.core_daily(core, "CLN", dt.date(2025, 1, 3), "calendar day", 1) is None, "a run-day not fetched is missing")
    check(not core["seasons"][2023]["present"] and core["seasons"][2024]["present"], "an absent season file is marked absent")

# 01z fallback: the same leads end 6 h earlier, so matching by valid time picks other leads (f035..f053)
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    write_csv(root / "blend" / "core" / "2024-25.csv", CORE_HDR, core_csv_rows([dt.date(2025, 1, 19)], ["CLN"], cycle=1))
    write_csv(root / "blend" / "core" / "2024-25-log.csv", LOG_HDR, [["2025-01-19", "fallback", "01", "07z missing f023"]])
    core = b.load_product(root, "core")
    v = b.core_daily(core, "CLN", S, "calendar day", 1)
    check(abs(v - (35 + 41 + 47 + 53) / 25.4) < 1e-9 and core["seasons"][2024]["fallback"] == [dt.date(2025, 1, 19)],
          "a logged 01z fallback day is used, matched by valid time (f035..f053 of the 01z run)")

# ------------------------------------------------------------------ the qmd period and its offset
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    runs = [dt.date(2025, 1, 5) + dt.timedelta(days=i) for i in range(20)]
    write_csv(root / "blend" / "qmd" / "2024-25.csv", QMD_HDR, qmd_csv_rows(runs, ["CLN"]))
    qmd = b.load_product(root, "qmd")
    off = {}
    for clock in ("calendar day", "stake, 04 MST"):
        for n in range(1, 8):
            m = b.qmd_period(qmd, "CLN", S, clock, n)
            off[(clock, n)] = None if m is None else m[1]
    check(off[("calendar day", 1)] == -2 and off[("calendar day", 2)] == -2 and off[("stake, 04 MST", 1)] == 1
          and off[("stake, 04 MST", 3)] == 1, "the plan's period (06Z / 12Z end) is used where it exists: offset -2 h / +1 h")
    check(off[("calendar day", 3)] == 4 and off[("calendar day", 6)] is None and off[("stake, 04 MST", 6)] is None,
          f"otherwise the nearest period within 6 h, offset recorded (SNOTEL lead 3: +4 h); lead 6 is 8 to 11 h off and is not matched {off}")
    check(off[("calendar day", 7)] is None and off[("stake, 04 MST", 7)] is None,
          "lead 7: no 24 h period ends near the day (the files stop at 162-168 h), so no row")
    obs = [{"site": "CLN", "name": "Atwater (Alta) (SNOTEL)", "clock": "calendar day", "water": {S: 0.1}, "snow_flag": {}}]
    qr = b.qmd_rows(qmd, obs)
    check(sorted((r["lead"], r["offset_h"]) for r in qr) == [(1, -2), (2, -2), (3, 4), (4, 4), (5, 4)],
          "every range-test row carries its lead and offset; lead 6 (8 h off) gives no row")

# a run carrying 24 h periods every 6 h to 168 h: the plan's period exists at every lead to 6
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    write_csv(root / "blend" / "qmd" / "2020-21.csv", QMD_HDR,
              qmd_csv_rows([dt.date(2021, 1, 20) - dt.timedelta(days=n) for n in range(1, 8)], ["CLN"], leads=range(24, 169, 6)))
    qmd = b.load_product(root, "qmd")
    o = [b.qmd_period(qmd, "CLN", dt.date(2021, 1, 20), "calendar day", n) for n in range(1, 8)]
    check([x[1] if x else None for x in o] == [-2] * 6 + [None], "a run with 24 h periods every 6 h to 168 h: offset -2 h at leads 1-6, no lead 7")

# ------------------------------------------------------------------ the range test
rec = {"p10": 2.54, "p50": 5.0, "p90": 12.7}
check([b.inside(x, rec) for x in (0.0999, 0.10, 0.3, 0.50, 0.5001)] == ["below", "inside", "inside", "inside", "above"],
      "range test: an observation equal to p10 (0.10\" = 2.54 mm) or p90 (0.50\" = 12.7 mm) is inside")
check(b.inside(0.0, {"p10": 0.0, "p50": 0.0, "p90": 0.0}) == "inside", "a dry day with p10 = p90 = 0 is inside")


def qrow(site, name, day, lead, obs, p10, p50, p90, season=2024, region="Utah", clock="calendar day", off=-2.0):
    return {"model": b.MODEL, "site": site, "region": region, "series": name, "clock": clock, "day": day, "season": season,
            "run_date": day - dt.timedelta(days=lead),
            "lead": lead, "obs_in": obs, "p10": p10, "p50": p50, "p90": p90, "offset_h": off, "fc_in": p50 / 25.4}


def utah_lines(md, lead=1):
    """The '| Utah | <lead> |' rows of a range table: [all days, p50 wet] of the first clock, as cell lists."""
    return [[c.strip() for c in l.strip("|").split("|")] for l in md.splitlines() if l.startswith(f"| Utah | {lead} |")]


VKEYS = [v[0] for v in b.QMD_VERSIONS]
days = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(10)]
rows = [qrow("CLN", nm, d, 1, o, 2.54, 5.0, 12.7) for d in days for nm, o in (("Atwater (Alta) (SNOTEL)", 0.0), ("Snowbird (SNOTEL)", 0.2))]
rows += [qrow("CLN", "Atwater (Alta) (SNOTEL)", d, 1, 0.0, 0.0, 0.0, 0.5 if i < 2 else 0.0) for i, d in enumerate(dt.date(2025, 2, 1) + dt.timedelta(days=i) for i in range(5))]
info = {y: {"present": y in (2020, 2024), "stored": [1] * 181, "gap": [], "expected": 181} for y in b.SEASONS}
md = b.range_md(rows, info)
allc, wetc = utah_lines(md)
iv = 3 + VKEYS.index("v4.2")
check(len(b.qmd_site_days(rows)) == 15 and allc[iv] == "n=15 **thin**: inside 100%, below 0%, above 0%; p10 = 0 on 33%, p90 = 0 on 20%"
      and wetc[iv] == "n=10 **thin**: inside 100%, below 0%, above 0%; p10 = 0 on 0%, p90 = 0 on 0%",
      f"range test: two gauges are one site-day (their mean 0.10\" sits on p10: inside); dry-p50 days leave the wet table ({allc}, {wetc})")
check(allc[2] == "-2 h: 15" and wetc[2] == "-2 h: 10", "the offsets are printed beside each range table (its own site-days)")
check("80% if calibrated" not in md and "nominally 80%" in md and "Where p10 is 0 the lower tail cannot occur" in md,
      "range test: 80% is stated as nominal, with the zero lower bound explained (inside can exceed 80% without a too-wide range)")
check("is the test that holds on every row" not in md and "each is a ceiling, not a target" in md and "Both 10% tails are nominal" in md and "Where p90 is 0 as well" in md,
      "range test: neither tail is read as 'near 10% if calibrated'; a zero p90 keeps a calibrated 'above' under 10%, and its share is printed")
check("fewer than 10%" not in md and "hold on every row" not in md and "each strict tail has probability at most 10%" in md
      and "can exceed that by chance" in md,
      "range test: a calibrated tail is at most 10% (exactly 10% is possible), and a rate over 10% in a small cell can be chance")
check(allc[3 + VKEYS.index("v4.0")] == "none" and allc[3 + VKEYS.index("v4.0 fixed")] == "not pulled"
      and allc[3 + VKEYS.index("v4.1")] == "not pulled" and allc[3 + VKEYS.index("held-out")] == "not pulled"
      and "**missing (not pulled, not empty): 2021-22, 2022-23, 2023-24, 2025-26**" in md,
      "a version group with its season present but no site-days says 'none'; one whose seasons are all missing says 'not pulled'")
check(f"| Utah | 7 | none | no period within {b.MAX_OFFSET_H} h |" in md, "a lead with no matched period says so")
rows20 = rows + [dict(r, day=r["day"] + dt.timedelta(days=60), run_date=r["run_date"] + dt.timedelta(days=60)) for r in rows]
check("n=30: inside" in b.range_md(rows20, info) and "**thin**" not in utah_lines(b.range_md(rows20, info))[0][iv],
      "a range cell of 20 or more site-days is not thin")
info2 = dict(info)
info2[2024] = {"present": True, "stored": [1] * 29, "gap": [], "expected": 181}
check("Seasons only partly pulled: 2024-25 (29 of 181 run-days)" in b.range_md(rows, info2), "a partly pulled season is named with its run-days")

# ------------------------------------------------------------------ question 2: the range table by Blend version (run date)
edges = [(dt.date(2020, 9, 28), None), (dt.date(2020, 9, 29), "v4.0"),
         (dt.date(2021, 5, 10), "v4.0"), (dt.date(2021, 5, 11), "v4.0 fixed"),
         (dt.date(2022, 7, 18), "v4.0 fixed"), (dt.date(2022, 7, 19), "v4.0 patched"),
         (dt.date(2023, 1, 16), "v4.0 patched"), (dt.date(2023, 1, 17), "v4.1"),
         (dt.date(2024, 5, 14), "v4.1"), (dt.date(2024, 5, 15), "v4.2"),
         (dt.date(2025, 5, 26), "v4.2"), (dt.date(2025, 5, 27), "held-out"),
         (dt.date(2026, 5, 4), "held-out"), (dt.date(2026, 5, 5), None)]
got = [(d, b.qmd_version({"run_date": d})) for d, _ in edges]
check(got == edges, f"a run on each side of every boundary lands in its group; none before v4.0 or from v5.0 ({got})")
check(VKEYS == ["v4.0", "v4.0 fixed", "v4.0 patched", "v4.1", "v4.2", "held-out"] and b.V5_FROM == dt.date(2026, 5, 5),
      "six columns: v4.0, v4.0 after the May 2021 QMD fix, v4.0 after the QPF06 patch, v4.1, v4.2, 2025-26 held out")
# by run date, not valid date or season: valid Jan 20 2023 (season 2022-23 throughout)
r_old = qrow("CLN", "x", dt.date(2023, 1, 20), 4, 0.0, 0, 0, 0, season=2022)   # run Jan 16: patched v4.0
r_new = qrow("CLN", "x", dt.date(2023, 1, 20), 3, 0.0, 0, 0, 0, season=2022)   # run Jan 17: v4.1
r_lead7 = qrow("CLN", "x", dt.date(2023, 1, 23), 7, 0.0, 0, 0, 0, season=2022)  # run Jan 16, valid after the boundary
check(b.qmd_version(r_old) == "v4.0 patched" and b.qmd_version(r_new) == "v4.1" and b.qmd_version(r_lead7) == "v4.0 patched",
      "same valid day, same season: the run of Jan 16 2023 is v4.0 patched, the run of Jan 17 is v4.1; a run before the boundary valid after it stays old")

# end to end through qmd_rows: the rows carry their run date, and range_md files them by it
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    runs = [dt.date(2023, 1, 10) + dt.timedelta(days=i) for i in range(15)]
    write_csv(root / "blend" / "qmd" / "2022-23.csv", QMD_HDR, qmd_csv_rows(runs, ["CLN"]))
    qmd = b.load_product(root, "qmd")
    obs = [{"site": "CLN", "name": "Atwater (Alta) (SNOTEL)", "clock": "calendar day", "water": {dt.date(2023, 1, 20): 0.1}, "snow_flag": {}}]
    qr = b.qmd_rows(qmd, obs)
    check({r["lead"]: (r["run_date"], b.qmd_version(r)) for r in qr} ==
          {1: (dt.date(2023, 1, 19), "v4.1"), 2: (dt.date(2023, 1, 18), "v4.1"), 3: (dt.date(2023, 1, 17), "v4.1"),
           4: (dt.date(2023, 1, 16), "v4.0 patched"), 5: (dt.date(2023, 1, 15), "v4.0 patched")},
          "qmd rows carry run date = day - lead; one valid day splits across v4.0 patched and v4.1 by lead")
    info3 = {y: {"present": y == 2022, "stored": [1] * 181, "gap": [], "expected": 181} for y in b.SEASONS}
    md3 = b.range_md(qr, info3)
    a3 = {L: utah_lines(md3, L)[0] for L in (3, 4)}
    check(a3[3][3 + VKEYS.index("v4.1")].startswith("n=1 ") and a3[3][3 + VKEYS.index("v4.0 patched")] == "none"
          and a3[4][3 + VKEYS.index("v4.0 patched")].startswith("n=1 ") and a3[4][3 + VKEYS.index("v4.1")] == "none"
          and a3[3][3 + VKEYS.index("v4.0")] == "not pulled",
          f"range table: lead 3 (run Jan 17) in the v4.1 column, lead 4 (run Jan 16) in the patched v4.0 column ({a3})")

# the held-out column is unchanged: exactly the rows the old season split held out
hrows = []
for i in range(0, 2 * 365 + 160, 3):
    d = dt.date(2024, 11, 15) + dt.timedelta(days=i)
    if bs.in_ski(d) and d <= dt.date(2026, 4, 15):
        hrows += [qrow("CLN", "x", d, L, 0.1 * (i % 7), 0.0, 1.0 + L, 5.0, season=bs.season_of(d)) for L in b.LEADS]
held_new = [r for r in hrows if b.qmd_version(r) == "held-out"]
held_old = [r for r in hrows if r["season"] >= bs.STRESS_FROM]
check(held_new == held_old and len(held_old) > 100 and all(b.qmd_version(r) == "v4.2" for r in hrows if r["season"] < bs.STRESS_FROM),
      f"the held-out column is exactly the 2025-26 rows the season split held out ({len(held_old)}); 2024-25 is all v4.2")
infoH = {y: {"present": True, "stored": [1] * 181, "gap": [], "expected": 181} for y in b.SEASONS}
lineH = utah_lines(b.range_md(hrows, infoH), 2)[0]
check(lineH[3 + VKEYS.index("held-out")] == b.range_cell([r for r in hrows if r["lead"] == 2 and r["season"] >= bs.STRESS_FROM]),
      "the held-out cell equals the old 2025-26 cell, computed the old way")

# headers carry the version and run-date span; the text says no column is v5.x
hdr = next(l for l in md.splitlines() if l.startswith("| region | lead | offsets |"))
check(all(v[3] in hdr for v in b.QMD_VERSIONS)
      and all(f"runs {v[1].isoformat()} to {(v[2] - dt.timedelta(days=1)).isoformat()}" in v[3] for v in b.QMD_VERSIONS)
      and all(v[0].split()[0] in v[3] or v[0] == "held-out" for v in b.QMD_VERSIONS) and "v4.3" in b.QMD_VERSIONS[-1][3]
      and "2025-26 (stress test, held out)" in b.QMD_VERSIONS[-1][3]
      and "**No column includes v5.x**" in md and "by the run date of the forecast" in md
      and md.count("| region | lead | offsets |") == 2 and "### all days" in md and "### p50 >= 0.10\"" in md,
      "every column head states its version and run-date span (2025-26 labelled v4.3, held out); no v5.x; both subsets kept")
check("before 2025-26" not in md, "the pooled 'before 2025-26' columns are gone from the range table")


# ------------------------------------------------------------------ question 1: split by Blend version, range ends, mean forecast
def vrow(run, lead, fc=0.6, obs=0.5, site="CLN", region="Utah", clock="calendar day"):
    day = run + dt.timedelta(days=lead)
    return {"model": b.MODEL, "site": site, "region": region, "series": "Atwater (Alta) (SNOTEL)", "clock": clock,
            "day": day, "season": bs.season_of(day), "run_date": run, "lead": lead, "fc_in": fc, "obs_in": obs,
            "water_flag": False, "snow_flag": None, "approximate": False, "offset_h": -2.0}


check(b.VERSION_SPLIT == dt.date(2022, 7, 19), "the version split is the v4.0 QPF06 patch, 2022-07-19")
check(b.version_group(vrow(dt.date(2022, 7, 18), 1)) == "older" and b.version_group(vrow(dt.date(2022, 7, 18), 7)) == "older"
      and b.version_group(vrow(dt.date(2022, 4, 10), 7)) == "older",
      "a run of 2022-07-18 is the older Blend whatever day it is valid for (lead 1 and 7; a 2021-22 run too)")
check(b.version_group(vrow(dt.date(2022, 7, 19), 1)) == "post-patch" and b.version_group(vrow(dt.date(2022, 7, 19), 7)) == "post-patch"
      and b.version_group(vrow(dt.date(2025, 4, 14), 1)) == "post-patch",
      "a run of 2022-07-19 (and the last 2024-25 runs) is the post-patch Blend, whatever day it is valid for")
check(all(b.version_group(vrow(d, L)) == "post-patch" for d in (dt.date(2022, 11, 10), dt.date(2023, 1, 13), dt.date(2023, 1, 17),
                                                               dt.date(2023, 1, 18), dt.date(2023, 4, 8)) for L in (1, 7)),
      "every 2022-23 season run is post-patch: Jan 2023 (v4.1) is no longer a boundary")
check(b.version_group(vrow(dt.date(2025, 11, 20), 3)) == "held-out" and b.version_group(vrow(dt.date(2026, 4, 8), 7)) == "held-out",
      "a 2025-26 run goes to neither group (held out)")

# core_rows carries the run date (day - lead): a forecast valid Jan 20 2023 at lead 7 was run Jan 13
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    runs = [dt.date(2023, 1, 10) + dt.timedelta(days=i) for i in range(15)]
    write_csv(root / "blend" / "core" / "2022-23.csv", CORE_HDR, core_csv_rows(runs, ["CLN"]))
    core = b.load_product(root, "core")
    obs = [{"site": "CLN", "name": "Atwater (Alta) (SNOTEL)", "clock": "calendar day",
            "water": {dt.date(2023, 1, 20): 0.1, dt.date(2023, 1, 24): 0.1}, "snow_flag": {}}]
    cr = {(r["day"], r["lead"]): r for r in b.core_rows(core, obs)}
    r7, r1 = cr[(dt.date(2023, 1, 20), 7)], cr[(dt.date(2023, 1, 20), 1)]
    check(r7["run_date"] == dt.date(2023, 1, 13) and r1["run_date"] == dt.date(2023, 1, 19)
          and cr[(dt.date(2023, 1, 24), 7)]["run_date"] == dt.date(2023, 1, 17)
          and all(b.version_group(r) == "post-patch" for r in cr.values()),
          "core rows: run date = day - lead; 2022-23 rows around Jan 17-18 2023 are all post-patch (no boundary there)")


def binned_line(rows, lead=1):
    md = b.fc_binned_by_version(rows)
    i = md.index(f"#### Blend, lead {lead}")
    return next(l for l in md[i:] if l.startswith("| Utah | calendar day | 0.50–1.00 |")).strip("|").split("|")


# placement: three runs in three groups, same valid-day pattern
rs = [vrow(dt.date(2022, 7, 18), 1, obs=0.1), vrow(dt.date(2022, 7, 19), 1, obs=0.2), vrow(dt.date(2025, 12, 1), 1, obs=0.3)]
cells = [c.strip() for c in binned_line(rs)]
check(cells[3].startswith("n=1 **thin**: fc mean 0.60; obs mean 0.10") and cells[4].startswith("n=1 **thin**: fc mean 0.60; obs mean 0.20")
      and cells[5].startswith("n=1 **thin**: fc mean 0.60; obs mean 0.30"),
      f"binned table: older, post-patch and held-out columns get their own runs ({cells})")

# 10th and 90th on known lists (bs.percentile, linear between order statistics)
start = dt.date(2021, 1, 1)
r31 = [vrow(start + dt.timedelta(days=i), 1, obs=i / 10) for i in range(31)]          # 0.0 .. 3.0
c31 = binned_line(r31)[3].strip()
check(c31 == "n=31: fc mean 0.60; obs mean 1.50, median 1.50 [0.75, 2.25], 10th–90th [0.30, 2.70]",
      f"31 known values 0.0..3.0: 10th 0.30, 90th 2.70, beside the median and quartiles ({c31})")
r30 = r31[:30]                                                                         # 0.0 .. 2.9
c30 = binned_line(r30)[3].strip()
check(c30.endswith("10th–90th [0.29, 2.61]") and abs(bs.percentile([x["obs_in"] for x in r30], 10) - 0.29) < 1e-9
      and abs(bs.percentile([x["obs_in"] for x in r30], 90) - 2.61) < 1e-9,
      f"30 site-days: the 10th and 90th are printed, by the quartiles' routine ({c30})")
c29 = binned_line(r31[:29])[3].strip()
check(c29.endswith("10th–90th n/a (under 30)") and "[0.70, 2.10]" in c29, f"29 site-days: 10th and 90th print as n/a (under 30) ({c29})")

# mean forecast of a known cell (all in 0.50-1.00)
rf = [vrow(start + dt.timedelta(days=i), 1, fc=f) for i, f in enumerate((0.5, 0.6, 0.7, 0.92))]
cf = binned_line(rf)[3].strip()
check(cf.startswith("n=4 **thin**: fc mean 0.68;"), f"mean forecast of a known cell: (0.5+0.6+0.7+0.92)/4 = 0.68 ({cf})")

# thin mark unchanged at 20
c19, c20 = binned_line(r31[:19])[3].strip(), binned_line(r31[:20])[3].strip()
check(c19.startswith("n=19 **thin**:") and c20.startswith("n=20:") and "thin" not in c20 and bs.MIN_N == 20,
      f"the thin mark stays at 20: 19 thin, 20 not ({c19[:16]} / {c20[:8]})")

# ------------------------------------------------------------------ end to end on a synthetic data folder
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "rd"
    sites = ["CLN", "JHRV"]
    runs = [dt.date(2024, 11, 1) + dt.timedelta(days=i) for i in range(181)] + [dt.date(2025, 11, 1) + dt.timedelta(days=i) for i in range(181)]
    runs20 = [dt.date(2020, 11, 1) + dt.timedelta(days=i) for i in range(181)]
    # 0.5 mm per 6 h = 2 mm/day (0.0787"); 4 mm per 6 h on even run-days... keep it simple: lead-dependent values
    core_val = lambda site, rd, lead: 3.2 if rd.day % 2 else 0.5  # noqa: E731
    write_csv(root / "blend" / "core" / "2024-25.csv", CORE_HDR, core_csv_rows(runs[:181], sites, core_val))
    write_csv(root / "blend" / "core" / "2025-26.csv", CORE_HDR, core_csv_rows(runs[181:], sites, core_val))
    write_csv(root / "blend" / "core" / "2020-21.csv", CORE_HDR, core_csv_rows(runs20, sites, core_val))
    write_csv(root / "blend" / "core" / "2020-21-log.csv", LOG_HDR, [["2021-01-22", "gap", "", "07z missing; 01z missing"]])
    write_csv(root / "blend" / "qmd" / "2020-21.csv", QMD_HDR,
              qmd_csv_rows(runs20, sites, lambda s, rd, l: (0.0, 3.0, 10.0), leads=range(24, 169, 6)))
    # observations: SNOTEL accumulated precip from 2020-10-25 to 2026-05-01, +0.3" every other day
    obs_rows, acc = [], 10.0
    d = dt.date(2020, 10, 25)
    while d <= dt.date(2026, 5, 1):
        acc += 0.3 if d.day % 2 else 0.0
        for t in ("1308:UT:SNTL", "766:UT:SNTL", "689:WY:SNTL"):
            obs_rows.append([t, d.isoformat(), round(acc, 1)])
        d += dt.timedelta(days=1)
    write_csv(root / "backtest" / "obs" / "snotel_daily.csv", ["triplet", "date", "prec"], obs_rows)
    (root / "backtest" / "obs" / "snotel_meta.json").write_text(json.dumps({"1308:UT:SNTL": -8, "766:UT:SNTL": -8, "689:WY:SNTL": -8}))
    write_csv(root / "backtest" / "obs" / "alta_collins_daily.csv", ["date", "new_snow", "new_water", "density"],
              [[(dt.date(2020, 11, 1) + dt.timedelta(days=i)).isoformat(), 4, 0.3, 7.5] for i in range(2100)])
    # Open-Meteo's stitched Blend: 0.5 mm/h on every hour (a different value from NOAA's on purpose)
    hrs = []
    t = utc(2024, 11, 1)
    while t <= utc(2026, 5, 2):
        hrs.append(t)
        t += H
    for site in sites:
        write_csv(root / "backtest" / "prev" / "ncep_nbm_conus" / f"{site}_2024.csv", ["time"] + [f"p{k}" for k in range(2, 8)],
                  [[x.strftime("%Y-%m-%dT%H:%M")] + [0.25] * 6 for x in hrs])
    (root / "backtest" / "gate").mkdir(parents=True, exist_ok=True)
    (root / "backtest" / "gate" / "ncep_nbm_conus.json").write_text(json.dumps({"result": {
        "pass": True, "version": 4, "columns": {str(k): {"verdict": "pass"} for k in range(2, 8)}}}))
    out = pathlib.Path(tmp) / "out"

    buf = io.StringIO()
    try:
        with contextlib.redirect_stderr(buf):
            b.main(["x", "score", str(root), str(out)])
        refused = False
    except SystemExit as e:
        refused = "refused" in str(e)
    check(refused and not (out / "q1_blend.md").exists() and not (out / "q2_range.md").exists(),
          "score refuses to run without --reviewed and writes nothing")

    b.main(["x", "coverage", str(root), str(out)])
    cov = (out / "coverage.md").read_text()
    check("| 2020-21 | yes | 180 | 181 | 2021-01-22 | 0 | 0 | 0 |" in cov and "| 2021-22 | missing | 0 | 181 |" in cov,
          "coverage: run-days stored, the logged gap, and a missing season file")
    check("missing (not pulled, not empty): 2021-22, 2022-23, 2023-24, 2024-25, 2025-26" in cov,
          "coverage names the percentile seasons that are missing")
    check(all(x not in cov for x in ("mean", "median", "inside", "err")), "coverage holds counts only")
    lines = [l for l in cov.split("## Core")[1].split("## Percentiles")[0].splitlines() if l.startswith("| calendar day | 1 |")]
    c = [int(x) for x in lines[0].strip("|").split("|")[2:]]
    # 2020-21: Nov 15..Apr 15 = 152 days; the Jan 22 gap removes Jan 23 at lead 1; CLN + JHRV = 2 site-days a day
    check(c[0] == 2 * 151 and c[1] == c[2] == c[3] == 0 and c[4] == 2 * 152 and c[5] == 2 * 152 and c[6] == c[0] + c[4] and c[7] == c[5],
          f"coverage: two gauges under CLN are one site-day; the gap costs one day per site at lead 1 ({c})")
    check("| calendar day | Utah | 1 | 152 / 152 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |" in cov
          and "| stake, 04 MST | Utah | 1 | 152 / 152 | 0 / 0 |" in cov and "| calendar day | Utah | 7 | 0 / 0 | 0 / 0 |" in cov and all(v[3] in cov for v in b.QMD_VERSIONS)
          and "No column includes v5.x" in cov,
          "coverage: question 2's site-days per Blend version group by clock, region and lead (all / p50 wet), heads with spans")
    check("| calendar day | 1 | -2 h: " in cov and "| stake, 04 MST | 1 | +1 h: " in cov, "coverage lists the offsets used")
    check("## Per-gauge tables: site-days per gauge (counts only)" in cov
          and "| Atwater (Alta) (SNOTEL) | CLN | unknown | " in cov and "| co-located |" not in cov,
          "coverage end to end: per-gauge site-days follow; with no stats files or station metadata every gauge is unknown and mismatched")

    b.main(["x", "score", str(root), str(out), "--reviewed"])
    q1 = (out / "q1_blend.md").read_text()
    q2 = (out / "q2_range.md").read_text()
    check("#### Blend, lead 7" in q1 and "| Utah | calendar day | >= 1.00 |" in q1 and "| Jackson | calendar day | < 0.10 |" in q1
          and "| older Blend: v4.0 before its QPF06 patch (runs before 2022-07-19) | post-patch Blend through 2024-25: v4.0 patched, v4.1, v4.2 (runs 2022-07-19 through 2024-25) | 2025-26 (stress test) |" in q1
          and "**No column includes v5.x**" in q1 and "current Blend" not in q1 and "today's Blend" not in q1
          and "current" not in b.VERSION_GROUPS and not any("current" in h for h in b.version_heads())
          and "before 2025-26 |" not in q1,
          "question 1: forecast-binned table by lead 1-7, region and clock, split by Blend version, 2025-26 apart")
    row = next(l for l in q1.splitlines() if l.startswith("| Utah | calendar day | 0.50–1.00 |")).strip("|").split("|")
    check(len(row) == 6 and all(c.strip().startswith("n=") and "fc mean 0.50" in c and "10th–90th [" in c for c in row[3:]),
          f"question 1 end to end: 2020-21 in the older column, 2024-25 in the post-patch, 2025-26 held out; fc mean and 10th-90th in each ({row})")
    # odd run-days: 4 x 3.2 mm = 12.8 mm = 0.504" (0.50-1.00); even: 2 mm = 0.079" (< 0.10)
    row = next(l for l in q1.splitlines() if l.startswith("| Utah | calendar day | 0.50–1.00 |"))
    check("| none |" not in row and "| Utah | calendar day | 0.25–0.50 | none | none |" in q1, "forecast bins fill as the fixed edges say")
    check("| Blend | Alta-Collins (stake) | 7 | 2025-26 (stress test) |" in q1 and "| Blend | Phillips Bench (Teton Pass) (SNOTEL) | 1 | 2020-21 |" in q1,
          "question 1: the plain by-site table by lead and season, the stake a separate row")
    check(q1.count(bs.STAKE_CLOCK_DOUBT) == 1, "the stake clock doubt is stated once")
    # a geometry error (duplicate station row) stops the per-gauge tables only: q1, q2 and coverage as before
    write_csv(root / "quicklook" / "stations.csv", ["triplet", "site", "name", "lat", "lon", "elev_ft", "begin_date"],
              [["1308:UT:SNTL", "CLN", "Atwater", 40.59, -111.64, 8750.0, "x"], ["1308:UT:SNTL", "CLN", "Atwater", 40.58, -111.64, 8750.0, "x"]])
    out_bad = pathlib.Path(tmp) / "out_bad"
    with contextlib.redirect_stderr(io.StringIO()) as err:
        b.main(["x", "score", str(root), str(out_bad), "--reviewed"])
        b.main(["x", "coverage", str(root), str(out_bad)])
    cov_bad = (out_bad / "coverage.md").read_text()
    check((out_bad / "q1_blend.md").read_text() == q1 and (out_bad / "q2_range.md").read_text() == q2
          and not (out_bad / "per_gauge.md").exists() and "per-gauge tables stopped" in err.getvalue()
          and cov_bad.split("## Per-gauge tables")[0] == cov.split("## Per-gauge tables")[0]
          and "## Per-gauge tables: stopped" in cov_bad and "two rows for 1308:UT:SNTL" in cov_bad,
          "a geometry error stops only the per-gauge tables: q1, q2 and coverage's pooled counts are written as before")
    (root / "quicklook" / "stations.csv").unlink()
    pg = (out / "per_gauge.md").read_text()
    check(pg.startswith("# Per-gauge tables") and "| Alta-Collins (stake) | unknown | +54 | mismatched | 1 |" in pg
          and "per_gauge" not in q1 and "Per-gauge" not in q2,
          "score writes the per-gauge tables to their own file (per_gauge.md); q1 and q2 files carry no per-gauge rows")
    check("## SNOTEL (calendar day)" in q2 and "## Alta-Collins stake" in q2 and "| Jackson | 1 | -2 h: " in q2
          and "2021-22, 2022-23, 2023-24, 2024-25, 2025-26" in q2, "question 2: SNOTEL and the stake separate, offsets and missing seasons shown")
    l2 = utah_lines(q2)[0]
    check(l2[3].startswith("n=152: inside") and l2[4:] == ["not pulled"] * 5 and "**No column includes v5.x**" in q2,
          f"question 2 end to end: 2020-21 runs fill the first v4.0 column; groups whose seasons are missing say 'not pulled' ({l2[3][:20]})")

    b.main(["x", "crosscheck", str(root), str(out)])
    xc = (out / "crosscheck.md").read_text()
    # NOAA odd run-days 12.8 mm vs Open-Meteo 24 x 0.25 = 6 mm: ratio 2.13; even run-days 2 mm vs 6 mm: either >= 0.10"? 6 mm = 0.236": yes, ratio 0.33
    l1 = next(l for l in xc.splitlines() if l.startswith("| 1 |"))
    check("median" in l1 and "[0.33, 2.13]" in l1 and "Open-Meteo 0: 0" in l1, f"cross-check: ratio NOAA / Open-Meteo by lead ({l1[:120]})")
    check("| JHRV | n=304 (of 304 days): median " in xc and "By site, both seasons pooled (calendar day)" in xc, "cross-check: a by-site table beside the pooled one")
    check("| 7 |" not in xc and "| 6 |" in xc, "cross-check: leads 1-6 (Open-Meteo's stitched Blend stops at 6)")
    xr = [{"noaa_in": a, "om_in": c} for a, c in ((0.2, 0.0), (0.05, 0.05), (0.3, 0.3), (0.1, 0.2), (0.4, 0.2))]
    check(b.ratio_cell(xr) == "n=4 **thin** (of 5 days): median 1.50 [0.88, inf]; Open-Meteo 0: 1, NOAA 0: 0",
          "cross-check cell: days with both under 0.10\" are left out; Open-Meteo 0 gives an infinite ratio, counted")

# ------------------------------------------------------------------ per-gauge tables
import hashlib  # noqa: E402
import random  # noqa: E402


def synth_rows(b, bs):
    """Deterministic synthetic rows: CLN (two gauges + stake), JHRV, SCEC2 (two gauges), runs in every version group."""
    rnd = random.Random(20261216)
    gauges = [("CLN", "Atwater (Alta) (SNOTEL)", "calendar day"), ("CLN", "Snowbird (SNOTEL)", "calendar day"),
              ("CLN", "Alta-Collins (stake)", "stake, 04 MST"), ("JHRV", "Phillips Bench (Teton Pass) (SNOTEL)", "calendar day"),
              ("SCEC2", "Grizzly Peak (SNOTEL)", "calendar day"), ("SCEC2", "Loveland Basin (SNOTEL)", "calendar day")]
    days = [d for y in b.SEASONS for d in (dt.date(y, 11, 15) + dt.timedelta(days=i) for i in range(0, 152, 4))]
    crows, qrows = [], []
    for site, name, clock in gauges:
        for d in days:
            for lead in (1, 2, 3):
                fc = round(rnd.choice([0.0, 0.05, 0.12, 0.3, 0.6, 1.2]) * (1 + rnd.random()), 3)
                ob = round(max(0.0, fc + rnd.uniform(-0.4, 0.4)), 2)
                base = {"model": b.MODEL, "site": site, "region": bs.REGION[site], "series": name, "clock": clock, "day": d,
                        "season": bs.season_of(d), "run_date": d - dt.timedelta(days=lead), "lead": lead}
                crows.append(dict(base, fc_in=fc, obs_in=ob, water_flag=ob >= bs.WATER_FLAG_IN, snow_flag=None,
                                  approximate=False, offset_h=-2.0 if clock == "calendar day" else 1.0))
                p50 = fc * 25.4
                qrows.append(dict(base, obs_in=ob, p10=round(p50 * 0.3, 2), p50=round(p50, 2), p90=round(p50 * 2.2, 2),
                                  offset_h=-2.0 if clock == "calendar day" else 1.0, fc_in=p50 / 25.4))
    return crows, qrows


# pooled output byte-identical to the scorer before the per-gauge tables (hashes taken from blend_score.py at
# f09a45d, main, on this same synthetic input; the pooled code is unchanged)
SC, SQ = synth_rows(b, bs)
INFO_ALL = {y: {"present": True, "stored": [1] * 181, "gap": [], "fallback": [], "partial": [], "expected": 181} for y in b.SEASONS}
sha = lambda t: hashlib.sha256(t.encode()).hexdigest()  # noqa: E731
check(sha(b.q1_md(SC, INFO_ALL)) == "29a9085029ef2244fd6d0f0f8a988d1c220a9f1543ac3731be28079b5deb39c1"
      and sha(b.range_md(SQ, INFO_ALL)) == "9347a45b08dd6f04129005b90d2dcfbd3681680a68ebdc6f77bd067b8ffbe4e6"
      and sha(b.coverage_md({"seasons": INFO_ALL}, {"seasons": INFO_ALL}, SC, SQ)) == "eb289f0492111876fe2c10dd0781a3d604a9430190988cbcb38851d21dceae3c",
      "pooled tables (q1, q2, coverage without per-gauge rows) are byte-identical to before on the same synthetic input")

# distance from known coordinates
check(abs(b.great_circle_km(40.0, -111.0, 41.0, -111.0) - 6371.0 * 3.141592653589793 / 180) < 1e-9
      and b.great_circle_km(40.5, -106.7, 40.5, -106.7) == 0.0
      and abs(b.great_circle_km(0.0, 0.0, 0.0, 1.0) - 111.19492664455873) < 1e-9,
      "distance: one degree of latitude (or of longitude on the equator) is pi R / 180 = 111.19 km on R = 6371 km; a point to itself is 0")
check(b.CO_LOCATED_KM == 2.5 and [b.pairing(k) for k in (0.0, 2.49, 2.5, 2.51, 4.2, None)]
      == ["co-located", "co-located", "co-located", "mismatched", "mismatched", "mismatched"],
      "pairing: within 2.5 km (2.5 itself included) is co-located; 2.51 km, 4.2 km or an unknown distance is mismatched")
check(b.WIDER_KM == 5.0 and [b.cut_label(k, c) for k, c in ((0.06, True), (1.9, False), (2.5, False), (2.51, False), (4.2, False),
                                                           (5.0, False), (5.01, False), (None, None))]
      == ["co-located; same cell", "co-located", "co-located", "mismatched; within 5 km", "mismatched; within 5 km",
          "mismatched; within 5 km", "mismatched", "mismatched"],
      "labels: co-located; same cell / co-located / mismatched; within 5 km (5.0 included) / mismatched")
check([b.same_cell(o) for o in ((0.0, 0.0), (0.48, -0.3), (0.495, 0.0), (0.1, -0.52), None)] == [True, True, False, False, None],
      "same cell: both offsets under half a cell by more than the lattice tolerance (an edge case within 0.01 cell is not same cell)")
c0 = b.cell_offset(40.5765, -111.6382, 43.5854, -110.8555)
check(b.cell_offset(40.0, -105.0, 40.0, -105.0) == (0.0, 0.0) and abs(c0[0] + 43) < 0.01 and abs(c0[1] + 134) < 0.01,
      f"cells on the NBM plane: a point from itself is (0, 0); two stored grid points (CLN, JHRV) are whole cells apart ({c0[0]:.3f}, {c0[1]:.3f})")


def geo_of(gauges):
    """A gauge_geometry result from {name: (site, km, dz_m)}."""
    return {"gauges": {n: {"site": s, "lat": None, "lon": None, "elev_m": None, "target_m": None, "km": km, "dz_m": dz,
                           "label": b.pairing(km), "cell_offset": None, "cut": b.cut_label(km, km is not None and km < 0.5)}
                       for n, (s, km, dz) in gauges.items()}, "notes": []}


# geometry from the files the scorer reads: stats files' grid points, AWDB station metadata, obs.json, flow.json
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    gp = {"CLN": {"km": 0.06, "lat": 40.5765, "lon": -111.6382}, "JHRV": {"km": 1.58, "lat": 43.5854, "lon": -110.8555}}
    for prod, season in (("core", "2024-25"), ("qmd", "2020-21")):
        (root / "blend" / prod).mkdir(parents=True, exist_ok=True)
        (root / "blend" / prod / f"{season}-stats.json").write_text(json.dumps({"grid_points": gp}))
    # made-up positions: Atwater 0.02 deg north of CLN's grid point (2.22 km), Phillips Bench 0.03 deg south of JHRV's (3.34 km)
    write_csv(root / "quicklook" / "stations.csv", ["triplet", "site", "name", "lat", "lon", "elev_ft", "begin_date"],
              [["1308:UT:SNTL", "CLN", "Atwater", 40.5965, -111.6382, 8750.0, "x"],
               ["689:WY:SNTL", "JHRV", "Phillips Bench", 43.5554, -110.8555, 8170.0, "x"]])
    series = [{"site": "CLN", "name": "Atwater (Alta) (SNOTEL)"}, {"site": "CLN", "name": "Snowbird (SNOTEL)"},
              {"site": "JHRV", "name": "Phillips Bench (Teton Pass) (SNOTEL)"}, {"site": "CLN", "name": "Alta-Collins (stake)"}]
    flow = {s["code"]: s for s in json.loads((HERE / "flow.json").read_text())["sites"]}
    geo = b.gauge_geometry(b.gauge_meta(root, series), b.grid_points(root),
                           [{"grid_km": {"CLN": {0.06}, "JHRV": {1.58, 1.7}}}])
    gg = geo["gauges"]
    check(abs(gg["Atwater (Alta) (SNOTEL)"]["km"] - 0.02 * 3.141592653589793 / 180 * 6371.0) < 1e-6
          and gg["Atwater (Alta) (SNOTEL)"]["label"] == "co-located"
          and abs(gg["Phillips Bench (Teton Pass) (SNOTEL)"]["km"] - 0.03 * 3.141592653589793 / 180 * 6371.0) < 1e-6
          and gg["Phillips Bench (Teton Pass) (SNOTEL)"]["label"] == "mismatched",
          "geometry: gauge to grid point computed from the station metadata and the stats files' grid points (2.22 km co-located, 3.34 km mismatched)")
    check(gg["Snowbird (SNOTEL)"]["km"] is None and gg["Snowbird (SNOTEL)"]["label"] == "mismatched"
          and "| Snowbird (SNOTEL) | CLN | unknown |" in "\n".join(b.geometry_table(geo)),
          "a gauge with no position has an unknown distance and is mismatched (never co-located by default)")
    check(abs(gg["Atwater (Alta) (SNOTEL)"]["dz_m"] - (8750 * 0.3048 - flow["CLN"]["target_m"])) < 1e-9
          and abs(gg["Phillips Bench (Teton Pass) (SNOTEL)"]["dz_m"] - (8170 * 0.3048 - flow["JHRV"]["target_m"])) < 1e-9,
          "elevation difference: gauge (obs.json ft) minus the site target (flow.json m)")
    stake = gg["Alta-Collins (stake)"]
    check(abs(stake["km"] - b.great_circle_km(flow["CLN"]["lat"], flow["CLN"]["lon"], 40.5765, -111.6382)) < 1e-12
          and b.ALTA_COLLINS_ELEV_M == 2945.0 and abs(stake["dz_m"] - (2945.0 - flow["CLN"]["target_m"])) < 1e-9
          and stake["dz_m"] != 0 and stake["label"] == "co-located" and stake["cut"] == "co-located; same cell",
          "the Alta-Collins stake: CLN site point of flow.json, the plot's own 2,945 m (not the target's), same cell as its grid point")
    check(gg["Atwater (Alta) (SNOTEL)"]["cut"] == "co-located" and 0.85 < math.hypot(*gg["Atwater (Alta) (SNOTEL)"]["cell_offset"]) < 0.95
          and gg["Atwater (Alta) (SNOTEL)"]["cell_offset"][1] > 0.5
          and gg["Phillips Bench (Teton Pass) (SNOTEL)"]["cut"] == "mismatched; within 5 km" and gg["Snowbird (SNOTEL)"]["cut"] == "mismatched",
          "labels from geometry: 2.22 km north is about 0.9 cells, over half a cell in y (co-located, not same cell); 3.34 km is mismatched within 5 km; unknown is mismatched")
    check(geo["notes"] == ["JHRV: grid_km in the forecast rows [1.58, 1.7] against 1.58 in the stats files"],
          "a forecast file whose grid_km disagrees with the stats files' grid point is named")
    # a stats file lacking a site is not agreement
    (root / "blend" / "qmd" / "2022-23-stats.json").write_text(json.dumps({"grid_points": {"CLN": gp["CLN"]}}))
    try:
        b.grid_points(root)
        lacking = False
    except b.GeometryError as e:
        lacking = "lacks the grid point of JHRV" in str(e)
    check(lacking, "a stats file that lacks a site's grid point stops the per-gauge geometry (not counted as agreement)")
    (root / "blend" / "qmd" / "2022-23-stats.json").unlink()
    # a duplicate station row stops it (a second row would silently replace the first)
    write_csv(root / "quicklook" / "stations.csv", ["triplet", "site", "name", "lat", "lon", "elev_ft", "begin_date"],
              [["1308:UT:SNTL", "CLN", "Atwater", 40.5965, -111.6382, 8750.0, "x"],
               ["1308:UT:SNTL", "CLN", "Atwater", 40.5770, -111.6382, 8750.0, "x"]])
    try:
        b.gauge_meta(root, series)
        dup = False
    except b.GeometryError as e:
        dup = "two rows for 1308:UT:SNTL" in str(e)
    check(dup, "a duplicate station row in the coordinates file stops the per-gauge geometry")
    # a grid point off the NBM lattice stops it
    try:
        b.lattice_check({"CLN": gp["CLN"], "JHRV": dict(gp["JHRV"], lat=gp["JHRV"]["lat"] + 0.01)})
        off_grid = False
    except b.GeometryError:
        off_grid = True
    b.lattice_check(gp)
    check(off_grid, "the NBM grid definition is checked on the stored grid points (CLN and JHRV a whole number of cells apart; 0.01 deg off is refused)")
    (root / "blend" / "qmd" / "2021-22-stats.json").write_text(json.dumps({"grid_points": {"CLN": {"km": 0.06, "lat": 40.6, "lon": -111.6382}}}))
    try:
        b.grid_points(root)
        moved = False
    except ValueError:
        moved = True
    check(moved, "a grid point that differs between stats files stops the per-gauge tables (distance undefined)")
    write_csv(root / "quicklook" / "stations.csv", ["triplet", "site", "name", "lat", "lon", "elev_ft", "begin_date"],
              [["1308:UT:SNTL", "CLN", "Atwater", 40.5965, -111.6382, 9000.0, "x"]])
    try:
        b.gauge_meta(root, series)
        bad = False
    except ValueError:
        bad = True
    check(bad, "station metadata whose elevation disagrees with obs.json is refused")

# a gauge's cells equal a hand count; two gauges of one site are not averaged; thin cells print no statistic
GEO = geo_of({"Atwater (Alta) (SNOTEL)": ("CLN", 1.6, -224.0), "Snowbird (SNOTEL)": ("CLN", 1.9, -96.0),
              "Grizzly Peak (SNOTEL)": ("SCEC2", 4.2, -208.0)})
start = dt.date(2021, 1, 1)
pg_c = []
for i in range(24):   # 24 site-days, older Blend (runs Jan 2021), forecast 0.60 (bin 0.50-1.00), lead 1
    run = start + dt.timedelta(days=i)
    pg_c.append(dict(vrow(run, 1, fc=0.6, obs=i / 10), series="Atwater (Alta) (SNOTEL)"))
    pg_c.append(dict(vrow(run, 1, fc=0.6, obs=0.2), series="Snowbird (SNOTEL)"))
for i in range(5):    # 5 site-days for a mismatched gauge: thin
    pg_c.append(dict(vrow(start + dt.timedelta(days=i), 1, fc=0.6, obs=1.0, site="SCEC2", region="Colorado"), series="Grizzly Peak (SNOTEL)"))
o = [i / 10 for i in range(24)]
want = (f"n=24: fc mean 0.60; obs mean {sum(o) / 24:.2f}, median {(1.1 + 1.2) / 2:.2f} [{bs.percentile(o, 25):.2f}, "
        f"{bs.percentile(o, 75):.2f}], 10th–90th n/a (under 30)")


def pg_line(md, gauge, rest):
    return next(l for l in md.splitlines() if l.startswith(f"| {gauge} |") and rest in l)


pq1 = "\n".join(b.per_gauge_q1(pg_c, GEO))
la = [c.strip() for c in pg_line(pq1, "Atwater (Alta) (SNOTEL)", "| 0.50–1.00 |").strip("|").split("|")]
ls = [c.strip() for c in pg_line(pq1, "Snowbird (SNOTEL)", "| 0.50–1.00 |").strip("|").split("|")]
check(la[:5] == ["Atwater (Alta) (SNOTEL)", "1.60", "-224", "co-located", "0.50–1.00"] and la[5] == want
      and la[6] == "none" and la[7] == "none",
      f"per-gauge question 1: a gauge's cell equals the hand count on its own rows (mean 1.15, median 1.15), distance and label on the row ({la[5]})")
check(ls[5].startswith("n=24: fc mean 0.60; obs mean 0.20, median 0.20") and "obs mean 0.68" not in pq1,
      "two gauges of one site are not averaged: Snowbird keeps its own 0.20 (the pooled site-day would be their mean)")
lg = [c.strip() for c in pg_line(pq1, "Grizzly Peak (SNOTEL)", "| 0.50–1.00 |").strip("|").split("|")]
check(lg[3] == "mismatched; within 5 km" and lg[5] == "n=5 thin" and "%" not in lg[5] and "median" not in lg[5] and "mean" not in lg[5],
      f"a thin cell (under 20) prints n and 'thin' only, no mean, median or percentage ({lg[5]})")
check(pq1.index("### Co-located gauges, lead 1") < pq1.index("### Mismatched gauges (printed for completeness; not for any finding), lead 1")
      and "Grizzly Peak" not in pq1.split("### Mismatched")[0] and "Atwater" not in pq1.split("### Mismatched")[1],
      "co-located and mismatched gauges are in separate tables, mismatched ones marked not for any finding")
check(all(f"lead {L}" in pq1 for L in (1, 2)) and "lead 3" not in pq1, "per-gauge question 1: leads 1 and 2 only")

# question 2 per gauge: hand count, no two-gauge mean, thin, both subsets, version columns
pg_q = []
d0 = dt.date(2025, 1, 1)   # runs Dec 31 2024 on: v4.2
for i in range(25):
    d = d0 + dt.timedelta(days=i)
    wet = i < 21
    p = (2.54, 5.0, 12.7) if wet else (0.0, 0.0, 0.0)
    pg_q.append(dict(qrow("CLN", "Atwater (Alta) (SNOTEL)", d, 1, 0.0, *p)))          # 0.0": below on wet days, inside on dry
    pg_q.append(dict(qrow("CLN", "Snowbird (SNOTEL)", d, 1, 0.2 if i % 2 else 0.6, *p)))  # 0.2" inside, 0.6" above (wet days)
for i in range(3):
    pg_q.append(dict(qrow("SCEC2", "Grizzly Peak (SNOTEL)", d0 + dt.timedelta(days=i), 1, 0.3, 2.54, 5.0, 12.7, region="Colorado")))
info_pg = {y: {"present": y in (2024,), "stored": [1] * 181, "gap": [], "expected": 181} for y in b.SEASONS}
pq2 = "\n".join(b.per_gauge_q2(pg_q, info_pg, GEO))
co_all, co_wet = pq2.split("### Co-located gauges, all days (context only)")[1].split("### Co-located gauges, p50 >= 0.10\"")
co_wet = co_wet.split("### Mismatched")[0]
iv = 6 + VKEYS.index("v4.2")
aw = [c.strip() for c in pg_line(co_wet, "Atwater (Alta) (SNOTEL)", "| 1 |").strip("|").split("|")]
aa = [c.strip() for c in pg_line(co_all, "Atwater (Alta) (SNOTEL)", "| 1 |").strip("|").split("|")]
sw = [c.strip() for c in pg_line(co_wet, "Snowbird (SNOTEL)", "| 1 |").strip("|").split("|")]
snow_wet = [0.2 if i % 2 else 0.6 for i in range(21)]
n_in = sum(1 for x in snow_wet if x <= 0.5)
check(aw[iv] == "n=21: inside 0%, below 100%, above 0%; p10 = 0 on 0%, p90 = 0 on 0%"
      and aa[iv] == "n=25: inside 16%, below 84%, above 0%; p10 = 0 on 16%, p90 = 0 on 16%"
      and aw[:6] == ["Atwater (Alta) (SNOTEL)", "1.60", "-224", "co-located", "1", "-2 h: 21"],
      f"per-gauge range test: hand count on Atwater's own rows (wet 21/21 below; all days 4 dry insides of 25) ({aw[iv]} / {aa[iv]})")
check(sw[iv] == f"n=21: inside {100 * n_in / 21:.0f}%, below 0%, above {100 * (21 - n_in) / 21:.0f}%; p10 = 0 on 0%, p90 = 0 on 0%",
      f"two gauges of one site are scored apart in the range test (Snowbird's own 0.2\"/0.6\"; their mean would differ) ({sw[iv]})")
gz = [c.strip() for c in pg_line(pq2.split("### Mismatched")[2], "Grizzly Peak (SNOTEL)", "| 1 |").strip("|").split("|")]
check(gz[3] == "mismatched; within 5 km" and gz[iv] == "n=3 thin" and "%" not in gz[iv] and gz[6 + VKEYS.index("v4.1")] == "not pulled"
      and gz[6 + VKEYS.index("v4.0")] == "not pulled",
      f"range test per gauge: a thin cell prints n and 'thin' only; version columns keep 'not pulled' ({gz[iv]})")
check(pq2.count("| gauge | km | elev. diff (m) | pairing | lead | offsets | " + " | ".join(v[3] for v in b.QMD_VERSIONS) + " |") == 4
      and all(f"| {L} |" in co_wet for L in (1, 2)) and "| 3 |" not in pq2,
      "per-gauge range test: the six version columns, both subsets, co-located and mismatched apart, leads 1 and 2")

pmd = b.per_gauge_md(pg_c, pg_q, info_pg, GEO)
head = pmd.split("## Where each gauge sits")[0]
check("Mismatched gauges are printed for completeness and are not to be used for a finding" in head
      and "v4.1 and v4.2" in head and "both show it" in head and "2025-26 is the check" in head
      and "wet-day tables" in head and "One gauge is one place" in head and "correlated" in head
      and "No column is today's Blend" in head and "research/PLAN.md" in head
      and pmd.index(head) == 0 and "co-located" in head and "2.5 km" in head
      and "The 2.5 km cut was not set blind" in head and "after per-gauge figures existed" in head
      and "range test at lead 2, its all-days cells and its v4.0 columns" in head
      and "two neighbouring cuts" in head and "same cell only" in head and "within 5 km" in head
      and "beside" not in pmd and "own cell" not in pmd and "own cell" not in open(b.__file__).read(),
      "the per-gauge header states the reading rules, the cut's true timing and the two neighbouring cuts before any table")

# coverage: site-days per gauge, counts only
cov_pg = "\n".join(b.gauge_coverage(pg_c, pg_q, GEO))
check("| Atwater (Alta) (SNOTEL) | co-located | 1 | 24 | 0 | 0 |" in cov_pg and "| Grizzly Peak (SNOTEL) | mismatched; within 5 km | 1 | 5 | 0 | 0 |" in cov_pg
      and "| Atwater (Alta) (SNOTEL) | co-located | 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 25 / 21 | 0 / 0 |" in cov_pg
      and "| Atwater (Alta) (SNOTEL) | co-located | 2 | 0 | 0 | 0 |" in cov_pg
      and all(x not in cov_pg for x in ("mean", "median", "inside", "err", "%")),
      "coverage: site-days per gauge and lead by version group (q1 all days; q2 all / wet), counts only")
full_cov = b.coverage_md({"seasons": INFO_ALL}, {"seasons": INFO_ALL}, SC, SQ, geo_of({"Atwater (Alta) (SNOTEL)": ("CLN", 1.6, -224.0)}))
check(sha(full_cov.split("## Per-gauge tables")[0]) == "eb289f0492111876fe2c10dd0781a3d604a9430190988cbcb38851d21dceae3c",
      "coverage with per-gauge counts: the pooled part above them is unchanged")

# ------------------------------------------------------------------ the range test's gauge-step column (PLAN.md, "Gauge-step column")
check(b.series_step([0.0, 0.1, 0.3, 1.2]) == 0.1 and b.series_step([0.1, 0.05]) == 0.01 and b.series_step([]) is None
      and b.STEP_IN == 0.10 and b.CORRECTION_IN == -0.10,
      "series_step: 0.1 where every value is a whole 0.1\", finer otherwise; the step and correction threshold are hrrr_score's")
SN = {"name": "Atwater (Alta) (SNOTEL)", "clock": "calendar day", "water": {dt.date(2025, 1, d): w for d, w in
      ((1, 0.0), (2, 0.3), (3, 0.0), (4, 0.1))}, "corrections": {dt.date(2025, 1, 3)}}
STK = {"name": "Alta-Collins (stake)", "clock": "stake, 04 MST", "water": {dt.date(2025, 1, 1): 0.3}}
FINE = {"name": "Fine (SNOTEL)", "clock": "calendar day", "water": {dt.date(2025, 1, 1): 0.13}}
f = {d: b.step_fields(SN, dt.date(2025, 1, d), 0.1) for d in (1, 2, 3, 4)}
check((f[1]["step_lo"], f[1]["step_hi"]) == (0.0, 0.1) and abs(f[2]["step_lo"] - 0.2) < 1e-12 and abs(f[2]["step_hi"] - 0.4) < 1e-12
      and (f[3]["step_lo"], f[3]["step_hi"], f[3]["correction"]) == (0.0, math.inf, True) and f[4]["correction"] is False,
      "a 0.1\" SNOTEL day d stands for [max(d - 0.10, 0), d + 0.10]; a gauge-correction day for [0, no upper limit]")
check(b.step_fields(STK, dt.date(2025, 1, 1), 0.1)["step_lo"] is None
      and b.step_fields(FINE, dt.date(2025, 1, 1), b.series_step(FINE["water"].values()))["step_lo"] is None,
      "no interval for the stake (read directly, not a difference of readings) or for a series not in 0.1\" steps")


def srow(obs, p10_in, p90_in, lo=None, hi=None, corr=False, series="Atwater (Alta) (SNOTEL)", day=dt.date(2025, 1, 5), site="CLN"):
    r = qrow(site, series, day, 1, obs, p10_in * 25.4, max(p10_in, 0.2) * 25.4, p90_in * 25.4)
    lo = max(obs - 0.1, 0.0) if lo is None else lo
    hi = obs + 0.1 if hi is None else hi
    return dict(r, step=0.1, correction=corr, step_lo=lo, step_hi=hi)


cases = [  # (obs, p10, p90, correction) -> (surely below, possibly below, surely above, possibly above), reported
    ((0.0, 0.05, 0.5, False), (False, True, False, False), "below"),    # Loveland Basin's case: a 0.0" reading under a p10 the gauge cannot resolve
    ((0.0, 0.12, 0.5, False), (True, True, False, False), "below"),     # 0.10" < 0.12": below whatever fell
    ((0.0, 0.10, 0.5, False), (False, True, False, False), "below"),    # the interval's end equal to p10 is inside
    ((0.1, 0.15, 0.5, False), (False, True, False, False), "below"),    # 0.1" stands for 0 to 0.2"
    ((0.6, 0.1, 0.5, False), (False, False, False, True), "above"),     # lower end 0.5" equals p90: not surely above
    ((0.7, 0.1, 0.5, False), (False, False, True, True), "above"),
    ((0.0, 0.0, 0.05, False), (False, False, False, True), "inside"),   # a dry reading may hide up to 0.1"
    ((0.0, 0.12, 0.5, True), (False, True, False, True), "below"),      # a correction: never surely, possibly either side
    ((0.0, 0.0, 0.5, True), (False, False, False, True), "inside"),     # ... but never below a p10 of 0
]
got = []
for (o, p10, p90, corr), want_s, rep in cases:
    r = srow(o, p10, p90, *((0.0, math.inf) if corr else (None, None)), corr=corr)
    got.append((b.step_sides(r), b.inside(o, r)))
check(got == [(w, rp) for _, w, rp in cases], f"surely / possibly below and above, case by case ({got})")
rnd = random.Random(16)
nest = True
for _ in range(4000):
    o = round(rnd.choice([0, 0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.4]) + 0, 1)
    p10 = rnd.choice([0, 0, rnd.uniform(0, 0.4)])
    p90 = p10 + rnd.uniform(0, 1.0)
    corr = rnd.random() < 0.05
    r = srow(o if not corr else 0.0, p10, p90, *((0.0, math.inf) if corr else (None, None)), corr=corr)
    sb, pb, sa, pa = b.step_sides(r)
    k = b.inside(r["obs_in"], r)
    nest &= (not sb or k == "below") and (k != "below" or pb) and (not sa or k == "above") and (k != "above" or pa)
check(nest, "on 4000 random rows: surely outside implies reported outside implies possibly outside, on both tails (it can only take a reading away)")

# a cell: reported columns unchanged, the step part appended
cell_rows = [srow(0.0, 0.05, 0.5, day=dt.date(2025, 1, i + 1)) for i in range(15)] + \
            [srow(0.0, 0.12, 0.5, day=dt.date(2025, 1, i + 16)) for i in range(5)]
plain = [{k: v for k, v in r.items() if k not in ("step", "correction", "step_lo", "step_hi")} for r in cell_rows]
check(b.range_cell(cell_rows) == b.range_cell(plain) + "; 0.1\" step: below 25–100% (5–20 of 20), above 0–0% (0–0 of 20)"
      and b.range_cell(cell_rows).startswith("n=20: inside 0%, below 100%, above 0%"),
      f"a stepped cell keeps its reported shares and adds below surely–possibly (5 of 20 resolvable, all 20 possible) ({b.range_cell(cell_rows)})")
stake_rows = [dict(r, step=0.01, step_lo=None, step_hi=None, clock="stake, 04 MST", series="Alta-Collins (stake)") for r in plain]
check(b.range_cell(stake_rows) == b.range_cell(plain), "a cell of the stake (no interval) prints no step part")
mixed = cell_rows[:10] + [dict(r, step_lo=None, step_hi=None) for r in cell_rows[10:]]
check(b.range_cell(mixed).endswith("; 0.1\" step (10 of 20 site-days; the rest as reported): below 50–100% (10–20 of 20), above 0–0% (0–0 of 20)"),
      f"a cell with some site-days not stepped counts them as reported and says how many are stepped ({b.range_cell(mixed)})")

# the 10% boundary: the rounded % cannot carry the rule, the counts can (PR 36 review)
def tail_cell(n, k_poss, k_sure=0):
    """n site-days: k_sure surely below (0.0" under a p10 of 0.25"), k_poss - k_sure possibly below only (0.1" against
    a p10 of 0.12": the interval 0 to 0.2" straddles it), the rest inside."""
    return ([srow(0.0, 0.25, 0.9, day=dt.date(2025, 1, 1) + dt.timedelta(days=i)) for i in range(k_sure)]
            + [srow(0.1, 0.12, 0.9, day=dt.date(2025, 1, 1) + dt.timedelta(days=k_sure + i)) for i in range(k_poss - k_sure)]
            + [srow(0.4, 0.12, 0.9, day=dt.date(2025, 1, 1) + dt.timedelta(days=k_poss + i)) for i in range(n - k_poss)])
t96, t201a, t201b = (b.step_text(tail_cell(*a)) for a in ((96, 10, 9), (201, 20), (201, 21)))
check(t96 == "; 0.1\" step: below 9–10% (9–10 of 96), above 0–0% (0–0 of 96)",
      f"10 possible misses in 96 (10.42%, over the ceiling) print as 10% but with the count 10 of 96 ({t96})")
check("below 0–10% (0–20 of 201)" in t201a and "below 0–10% (0–21 of 201)" in t201b and t201a != t201b,
      f"20 and 21 of 201 fall either side of 10%, both print 10%, and the counts tell them apart ({t201a} / {t201b})")

# two gauges of one site: the mean of their ends
two = [srow(0.0, 0.12, 0.5, series="Atwater (Alta) (SNOTEL)"), srow(0.2, 0.12, 0.5, series="Snowbird (SNOTEL)")]
sd = b.qmd_site_days(two)
check(len(sd) == 1 and abs(sd[0]["obs_in"] - 0.1) < 1e-12 and abs(sd[0]["step_lo"] - 0.05) < 1e-12 and abs(sd[0]["step_hi"] - 0.2) < 1e-12
      and b.step_sides(sd[0]) == (False, True, False, False),
      "two gauges' site-day: interval = mean of lower ends (0, 0.1) to mean of upper ends (0.1, 0.3) = [0.05, 0.2]")
sd2 = b.qmd_site_days([two[0], dict(two[1], step_lo=0.0, step_hi=math.inf, correction=True)])
sd3 = b.qmd_site_days([two[0], dict(two[1], step_lo=None, step_hi=None)])
check(math.isinf(sd2[0]["step_hi"]) and sd3[0]["step_lo"] is None and sd3[0]["step_hi"] is None,
      "a correction at one gauge leaves the site-day with no upper limit; a gauge with no interval leaves the site-day as reported")

# end to end: qmd_rows -> range_md and per_gauge_q2 print the note, each series' step and the corrections
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    runs = [dt.date(2025, 1, 1) + dt.timedelta(days=i) for i in range(40)]
    write_csv(root / "blend" / "qmd" / "2024-25.csv", QMD_HDR, qmd_csv_rows(runs, ["CLN"], pcts=lambda s, rd, L: (1.27, 5.0, 12.7)))
    qmd = b.load_product(root, "qmd")
    wd = {dt.date(2025, 1, 2) + dt.timedelta(days=i): 0.1 if i == 18 else 0.0 for i in range(30)}
    sn = {"site": "CLN", "name": "Atwater (Alta) (SNOTEL)", "clock": "calendar day", "water": wd, "snow_flag": {},
          "corrections": {dt.date(2025, 1, 5)}}
    stk = {"site": "CLN", "name": "Alta-Collins (stake)", "clock": "stake, 04 MST", "water": {d: 0.31 for d in wd}, "snow_flag": {}}
    qr = b.qmd_rows(qmd, [sn, stk])
    r1 = [r for r in qr if r["lead"] == 1]
    check(all(r["step"] == 0.1 and r["step_lo"] == 0.0 for r in r1 if r["clock"] == "calendar day")
          and all(r["step_lo"] is None and r["step"] == 0.01 for r in r1 if r["clock"] != "calendar day")
          and sum(1 for r in r1 if r["correction"]) == 1,
          "qmd_rows: SNOTEL rows carry their interval and correction flag; the stake's rows carry its step and no interval")
    info5 = {y: {"present": y == 2024, "stored": [1] * 181, "gap": [], "expected": 181} for y in b.SEASONS}
    md5 = b.range_md(qr, info5)
    c5 = utah_lines(md5, 1)[0][3 + VKEYS.index("v4.2")]
    check(c5 == "n=30: inside 3%, below 97%, above 0%; p10 = 0 on 0%, p90 = 0 on 0%; 0.1\" step: below 0–100% (0–30 of 30), above 0–3% (0–1 of 30)",
          f"pooled range table, p10 0.05\": 29 dry readings reported below, none surely; the 0.1\" day (inside) possibly below; only the correction possibly above ({c5})")
    stake_cells = [l for l in md5.split("## Alta-Collins stake")[1].splitlines() if l.startswith("| Utah | 1 |")]
    check(stake_cells and "step" not in stake_cells[0], "the stake's range table has no step part")
    check(b.STEP_NOTE in md5 and "Each series' step (`series_step`): Alta-Collins (stake) 0.01\"; Atwater (Alta) (SNOTEL) 0.1\"." in md5
          and "distinct days per stepped gauge: Atwater (Alta) (SNOTEL) 1." in md5
          and "can only take a reading away" in b.STEP_NOTE and "rounds or truncates" in b.STEP_NOTE,
          "the range table states the column's rule, prints each series' step and the gauge-correction days per stepped gauge")
    pq5 = "\n".join(b.per_gauge_q2(qr, info5, GEO))
    a5 = [c.strip() for c in pg_line(pq5.split("### Co-located gauges, all days (context only)")[1], "Atwater (Alta) (SNOTEL)", "| 1 |").strip("|").split("|")]
    check(b.STEP_NOTE in pq5 and a5[6 + VKEYS.index("v4.2")].endswith("; 0.1\" step: below 0–100% (0–30 of 30), above 0–3% (0–1 of 30)"),
          f"per-gauge range table: the same step part on the gauge's own rows, and the rule above it ({a5[6 + VKEYS.index('v4.2')]})")
    thin = [r for r in qr if r["lead"] == 1 and r["clock"] == "calendar day"][:5]
    check(b.gauge_lead_cell(thin, b.range_cell) == "n=5 thin", "a thin per-gauge cell stays n and 'thin' only, stepped or not")

# the gauge corrections are read from the raw readings, with hrrr_score's rule
with tempfile.TemporaryDirectory() as tmp:
    p = pathlib.Path(tmp) / "snotel_daily.csv"
    write_csv(p, ["triplet", "date", "prec"], [["1308:UT:SNTL", "2025-01-01", "5.0"], ["1308:UT:SNTL", "2025-01-02", "4.8"],
                                                ["1308:UT:SNTL", "2025-01-03", "4.7"], ["1308:UT:SNTL", "2025-01-04", "4.6"],
                                                ["1308:UT:SNTL", "2025-01-05", ""], ["1308:UT:SNTL", "2025-01-06", "3.0"],
                                                ["1308:UT:SNTL", "2025-01-08", "2.0"]])
    check(b.snotel_corrections(p) == {"1308:UT:SNTL": {dt.date(2025, 1, 2)}},
          "a fall of 0.2\" is a correction; a fall of 0.1\" is not; none across a blank reading or a missing day")
    root = pathlib.Path(tmp)
    write_csv(root / "backtest" / "obs" / "snotel_daily.csv", ["triplet", "date", "prec"],
              [["1308:UT:SNTL", "2025-01-01", "5.0"], ["1308:UT:SNTL", "2025-01-02", "4.8"], ["1308:UT:SNTL", "2025-01-03", "4.9"],
               ["766:UT:SNTL", "2025-01-01", "1.0"], ["766:UT:SNTL", "2025-01-02", "1.1"]])
    (root / "backtest" / "obs" / "snotel_meta.json").write_text("{}")
    lo = {s["name"]: s for s in b.load_obs(root)}
    check(lo["Atwater (Alta) (SNOTEL)"]["corrections"] == {dt.date(2025, 1, 2)} and lo["Atwater (Alta) (SNOTEL)"]["water"][dt.date(2025, 1, 2)] == 0.0
          and lo["Snowbird (SNOTEL)"]["corrections"] == set(),
          "load_obs: each SNOTEL series carries its correction days (scored as 0 in the water series, unchanged)")

# ------------------------------------------------------------------ extending the SNOTEL record (no network)
import backtest_fetch as bf  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    write_csv(root / "obs" / "snotel_daily.csv", ["triplet", "date", "prec"], [["766:UT:SNTL", "2023-10-25", 3.8]])
    calls, sleeps = [], []

    def fake_get(url, params, tries=3):
        calls.append(params["beginDate"])
        if len(calls) == 1:
            return {"_error": 403, "_reason": "forbidden"}
        y = int(params["beginDate"][:4])
        return [{"stationTriplet": "766:UT:SNTL", "data": [{"values": [
            {"date": f"{y}-11-01", "value": 1.5}, {"date": f"{y}-11-02", "value": None}]}]}]
    real_get, real_sleep = bf.get, bf.time.sleep
    bf.get, bf.time.sleep = fake_get, sleeps.append
    try:
        log = []
        bf.extend_snotel({"sites": [{"stations": [{"triplet": "766:UT:SNTL"}]}]}, root, 2020, 2021, log)
    finally:
        bf.get, bf.time.sleep = real_get, real_sleep
    with (root / "obs" / "snotel_daily.csv").open() as fh:
        got = [r for r in csv.reader(fh)]
    check(calls == ["2020-10-25", "2020-10-25", "2021-10-25"] and sleeps == [bf.SNOTEL_403_WAIT_S] and bf.GAP_S >= 10
          and got[1:] == [["766:UT:SNTL", "2020-11-01", "1.5"], ["766:UT:SNTL", "2020-11-02", ""],
                          ["766:UT:SNTL", "2021-11-01", "1.5"], ["766:UT:SNTL", "2021-11-02", ""],
                          ["766:UT:SNTL", "2023-10-25", "3.8"]],
          "SNOTEL extension: 10 s spacing, a 403 waits 60 s and retries, rows merged in date order, a blank stays blank")

# ------------------------------------------------------------------ beside: the live scorecard's slices on the backtest
# (definitions: score_forecasts.py header, "Backtest beside the live card"; fixtures only)
import score_forecasts as sf  # noqa: E402

check(b.BESIDE_LEADS == range(0, 7) and [sf.lead_slice(b.live_lead(n)) for n in range(8)]
      == ["lead 1", "lead 2-3", "lead 2-3", "lead 4-7", "lead 4-7", "lead 4-7", "lead 4-7", None],
      "beside: lead = report morning minus run date = blend lead + 1; blend 0 is live lead 1, blend 6 is 7, blend 7 (live 8) in no slice")
check(b.BESIDE_SLR == 12.0 and b.as_snow(12.7 / 25.4) == 6.0 and sf.in_amount_slice({"snow_ml": b.as_snow(0.50), "obs_snow": 0.0}, sf.SLICE_BIG)
      and not sf.in_amount_slice({"snow_ml": b.as_snow(0.49), "obs_snow": b.as_snow(0.49)}, sf.SLICE_BIG)
      and sf.in_amount_slice({"snow_ml": b.as_snow(0.25), "obs_snow": 0.0}, sf.SLICE_WET)
      and sf.in_amount_slice({"snow_ml": 0.0, "obs_snow": b.as_snow(0.25)}, sf.SLICE_WET)
      and not sf.in_amount_slice({"snow_ml": b.as_snow(0.24), "obs_snow": b.as_snow(0.24)}, sf.SLICE_WET)
      and sf.in_amount_slice({"snow_ml": b.as_snow(1.00), "obs_snow": 0.0}, sf.SLICE_HUGE)
      and sf.in_amount_slice({"snow_ml": 0.0, "obs_snow": b.as_snow(1.00)}, sf.SLICE_HUGE)
      and not sf.in_amount_slice({"snow_ml": b.as_snow(0.99), "obs_snow": b.as_snow(0.99)}, sf.SLICE_HUGE),
      "beside: water enters the slices at 12:1 (0.25\" water is the 3\" slice, 0.24\" is not; 0.50\" is 6\", 0.49\" is not; "
      "1.00\" is 12\", 0.99\" is not)")


def sday(site, day, lead, obs, p10, p50, p90, clock="calendar day"):
    """A qmd site-day row (percentiles in mm, observed in inches)."""
    return {"site": site, "clock": clock, "day": day, "lead": lead, "obs_in": obs, "season": bs.season_of(day),
            "p10": p10 * 25.4, "p50": p50 * 25.4, "p90": p90 * 25.4}


D0 = dt.date(2025, 1, 10)
wr = b.water_slice_rows([sday("CLN", D0, 0, 0.20, 0.20, 0.40, 0.80), sday("CLN", D0, 1, 0.80, 0.20, 0.40, 0.80),
                         sday("CLN", D0, 2, 1.00, 0.20, 0.40, 0.80), sday("CLN", D0, 7, 0.5, 0.1, 0.2, 0.3),
                         sday("CLN", D0, 3, 0.10, 0.20, 0.40, 0.80)])
check([x["lead"] for x in wr] == [1, 2, 3, 4] and all(x["snow_from"] == x["snow_to"] == D0 + dt.timedelta(days=1) for x in wr),
      "beside: an observation day S is filed under morning S+1; blend lead 7 is left out")
check([x["hit"] for x in wr] == [True, True, False, False] and abs(wr[0]["width"] - 0.60) < 1e-9
      and abs(wr[2]["iscore"] - (0.60 + 10 * 0.20)) < 1e-9 and abs(wr[0]["err"] - 0.20) < 1e-9 and abs(wr[2]["err"] + 0.60) < 1e-9,
      "beside: range hit is p10 <= observed <= p90 (both ends in), width p90 - p10, interval score as the live card's, error p50 minus observed")
check(b.membership([{"snow_ml": 6.0, "obs_snow": 7.0}, {"snow_ml": 6.0, "obs_snow": 1.0}, {"snow_ml": 2.0, "obs_snow": 6.0}], 6.0) == (1, 1, 1),
      "beside: membership both / forecast only / reported only")
check([b.slice_status(n, k) for n, k in ((19, 19), (20, 1), (30, 29), (30, 30))]
      == ["thin: counts only", "description", "description", "reading size"],
      "beside: the live status rule (thin under 20 rows; reading size at 30 rows and 30 storms)")
check([b.slice_status(n, k, graded=False) for n, k in ((19, 19), (20, 1), (30, 30), (500, 500))]
      == ["thin: counts only"] + ["description only (never graded)"] * 3,
      "beside: an ungraded slice (12\"+) is never reading size, at any count")


def wrow(i, site, day, lead, obs, p10, p50, p90):
    return b.water_slice_rows([sday(site, day, lead, obs, p10, p50, p90)])[0]


# 20 lead-0 rows at CLN on 20 days two apart (20 storms), all 0.50"+ water; one dry row; one row at 0.24" both ways;
# one JHRV row on a CLN day, 0.25" observed (3"+ only)
big = [wrow(i, "CLN", D0 + dt.timedelta(days=2 * i), 0, 0.6, 0.3, 0.6, 0.9) for i in range(20)]
dry = wrow(0, "CLN", D0 + dt.timedelta(days=1), 0, 0.0, 0.0, 0.0, 0.0)
light = wrow(0, "CLN", D0 + dt.timedelta(days=3), 1, 0.24, 0.0, 0.24, 0.5)
jh = wrow(0, "JHRV", D0, 2, 0.25, 0.0, 0.1, 0.3)
t = b.water_table(big + [dry, light, jh], "SRC")
check("| 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7 (SRC) |" not in "\n".join(t) and any(l.startswith("| 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7 | 20 | 20 | description | 100% | 0.60 |") for l in t)
      and any(l.startswith("| 12\"+ at 12:1 (1.00\"+ water), available rows of leads 1-7 | 0 | 0 | thin: counts only | — |") for l in t)
      and any(l.startswith("| 3\"+ at 12:1 (0.25\"+ water), available rows of leads 1-7 | 21 | 21 | description |") for l in t)
      and any(l.startswith("| 3\"+ at 12:1: lead 1 | 20 | 20 | description |") for l in t)
      and any(l.startswith("| 3\"+ at 12:1: lead 2-3 | 1 | 1 | thin: counts only | — |") for l in t)
      and "| Slice (SRC) |" in t[0],
      "beside water table: the live slices (6\"+, 12\"+, 3\"+, lead slices inside 3\"+), storms per region, dry and 0.24\" rows in none, thin prints counts only")
check(any("2024-25: 100% (n=20)" in l for l in t) and "- 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7: both 20, Blend only 0, observed only 0." in t
      and "- 12\"+ at 12:1 (1.00\"+ water), available rows of leads 1-7: both 0, Blend only 0, observed only 0." in t
      and "- 3\"+ at 12:1 (0.25\"+ water), available rows of leads 1-7: both 20, Blend only 0, observed only 1." in t,
      "beside water table: range hit by season, and the 6\"+, 12\"+ and 3\"+ membership lines")
# 30 rows of 1.00"+ water in 30 storms: the 12"+ slice computes the same columns but stays an ungraded description
huge = [wrow(i, "CLN", D0 + dt.timedelta(days=2 * i), 0, 1.1 if i else 1.0, 0.5, 1.0, 1.5) for i in range(30)]
t12 = b.water_table(huge, "SRC")
check(any(l.startswith("| 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7 | 30 | 30 | reading size | 100% |") for l in t12)
      and any(l.startswith("| 12\"+ at 12:1 (1.00\"+ water), available rows of leads 1-7 | 30 | 30 | description only (never graded) | 100% | 1.00 |") for l in t12)
      and not any(l.startswith("| 12\"+") and "reading size" in l for l in t12),
      "beside water table: 12\"+ at 30 rows in 30 storms prints its statistics labelled description only, never reading size")
check("2024-25: thin (n=3)" in b.season_hits(big[:3]), "beside: a season under 20 rows prints its n only")

# (c) Collins snow and (d) resort mornings
qr = [{"series": "Alta-Collins (stake)", "lead": 0, "day": D0, "season": 2024, "p50": 0.55 * 25.4, "p90": 1.0 * 25.4},
      {"series": "Alta-Collins (stake)", "lead": 1, "day": D0, "season": 2024, "p50": 0.10 * 25.4, "p90": 0.3 * 25.4},
      {"series": "Atwater (Alta) (SNOTEL)", "lead": 0, "day": D0, "season": 2024, "p50": 9.0, "p90": 9.0}]
cs = b.collins_snow_rows(qr, {D0: (8.0, 0.6)})
check(len(cs) == 2 and cs[0]["obs_snow"] == 8.0 and cs[0]["snow_ml"] == b.as_snow(0.55) and cs[1]["lead"] == 2,
      "beside (c): Collins rows only, the stake's own snow as the reported side, the Blend p50 at 12:1 as the forecast side")
ct = "\n".join(b.snow_member_table(cs, "SRC", reported_only=False))
check("| 6\"+, available rows of leads 1-7 | 2 | 1 | thin: counts only | 1 | 0 | 1 |" in ct and "| 6\"+, lead 1 | 1 | 1 | thin: counts only | 1 | 0 | 0 |" in ct
      and "| 12\"+, available rows of leads 1-7 | 0 | 0 | thin: counts only | 0 | 0 | 0 |" in ct,
      "beside (c): both / Blend only / stake only, pooled and per lead slice, counts printed even when thin")
qr12 = [{"series": "Alta-Collins (stake)", "lead": 0, "day": D0, "season": 2024, "p50": 1.00 * 25.4, "p90": 1.5 * 25.4},
        {"series": "Alta-Collins (stake)", "lead": 1, "day": D0, "season": 2024, "p50": 0.99 * 25.4, "p90": 1.5 * 25.4},
        {"series": "Alta-Collins (stake)", "lead": 0, "day": D0 + dt.timedelta(days=5), "season": 2024, "p50": 1.2 * 25.4, "p90": 2.0 * 25.4}]
ct12 = "\n".join(b.snow_member_table(b.collins_snow_rows(qr12, {D0: (12.0, 1.0), D0 + dt.timedelta(days=5): (11.9, 0.9)}),
                                     "SRC", reported_only=False))
check("| 12\"+, available rows of leads 1-7 | 3 | 2 | thin: counts only | 1 | 1 | 1 |" in ct12,
      "beside (c): 12\"+ membership at 1.00\" water and 12\" snow (12\" reported on a 0.99\" p50 is stake only, 1.2\" on 11.9\" is Blend only)")

M = dt.date(2025, 1, 21)
qmd = {"data": {("STORM", M - dt.timedelta(days=1 + n)): {
    utc(2025, 1, 21, 6): {"p10": 0.0, "p50": 25.4, "p90": 25.4},      # ends 06Z on the morning: not the matched period
    utc(2025, 1, 21, 12): {"p10": 0.0, "p50": 0.2 * 25.4, "p90": 0.6 * 25.4}} for n in range(7)}}
rr, why = b.resort_rows(qmd, [("Steamboat", M, 9.0), ("Snowbird", M, 12.0), ("Alta", M, 10.0),
                              ("Steamboat", dt.date(2025, 5, 2), 7.0), ("Winter Park", M, 6.0)])
check(len(rr) == 7 and all(x["site"] == "STORM" and x["snow_ml"] == b.as_snow(0.2) and x["snow_hi"] == b.as_snow(0.6) for x in rr)
      and sorted(x["lead"] for x in rr) == list(range(1, 8)),
      "beside (d): a resort morning M takes the Blend period ending 12Z on M (not 06Z), at leads 1-7")
check(why == {"Snowbird: no live site's scored stake": 1, "Alta: table (c), from the Collins plot's full record": 1,
              "outside the ski season (Nov 15 to Apr 15)": 1, "no Blend run at any lead (outside the archive's seasons, or a gap)": 1},
      f"beside (d): Snowbird and Alta left out with their reasons, out-of-season and no-run mornings counted ({why})")
check(set(b.STAKE_SITE.values()) == {s for s in sf.SLICE_REGION if s != "CLN"},
      "beside (d): every scored site but Alta has its resort in the stakes file")
rt = "\n".join(b.snow_member_table(rr, "SRC", reported_only=True))
check("| 6\"+, available rows of leads 1-7 | 7 | 1 | thin: counts only | 0 | 7 | 0 |" in rt and "| 6\"+, lead 4-7 | 4 | 1 |" in rt
      and "| 12\"+, available rows of leads 1-7 | 0 | 0 | thin: counts only | 0 | 0 | 0 |" in rt,
      "beside (d): reported 6\"+ mornings x leads; p50 0.50\"+ (both), p90 0.50\"+ (range reached it), neither")
r12 = [{"key": (n, l), "site": "STORM", "season": 2024, "snow_ml": b.as_snow(ml), "snow_hi": b.as_snow(hi), "obs_snow": obs,
        "snow_from": M, "snow_to": M, "lead": l} for n, (obs, ml, hi, l) in enumerate(
            ((12.0, 1.00, 1.00, 1), (12.0, 0.99, 1.00, 2), (12.0, 0.5, 0.99, 3), (11.9, 1.2, 2.0, 1)))]
rt12 = "\n".join(b.snow_member_table(r12, "SRC", reported_only=True))
check("| 12\"+, available rows of leads 1-7 | 3 | 1 | thin: counts only | 1 | 2 | 1 |" in rt12,
      "beside (d): reported 12\"+ mornings only (a 1.2\" p50 on an 11.9\" morning is left out); p50 and p90 against 1.00\" water")
r30 = [{"key": n, "site": "STORM", "season": 2024, "snow_ml": 13.0, "snow_hi": 20.0, "obs_snow": 13.0,
        "snow_from": M + dt.timedelta(days=2 * n), "snow_to": M + dt.timedelta(days=2 * n), "lead": 1} for n in range(30)]
check(all(f"| 12\"+, available rows of leads 1-7 | 30 | 30 | description only (never graded) |" in "\n".join(b.snow_member_table(r30, "SRC", reported_only=ro))
          and f"| 6\"+, available rows of leads 1-7 | 30 | 30 | reading size |" in "\n".join(b.snow_member_table(r30, "SRC", reported_only=ro)) for ro in (False, True)),
      "beside (c) and (d): the 12\"+ row is never reading size, even at 30 rows in 30 storms")

# end to end: refused without --reviewed; a tiny data folder; every table labelled by source
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "rd"
    runs = [dt.date(2024, 11, 1) + dt.timedelta(days=i) for i in range(181)]
    write_csv(root / "blend" / "qmd" / "2024-25.csv", QMD_HDR,
              qmd_csv_rows(runs, ["CLN", "STORM"], lambda s, rd, l: (2.0, 13.0, 30.0), leads=range(24, 169, 6)))
    obs_rows, acc, d = [], 10.0, dt.date(2024, 10, 25)
    while d <= dt.date(2025, 5, 1):
        acc += 0.3 if d.day % 2 else 0.0
        obs_rows.append(["1308:UT:SNTL", d.isoformat(), round(acc, 1)])
        d += dt.timedelta(days=1)
    write_csv(root / "backtest" / "obs" / "snotel_daily.csv", ["triplet", "date", "prec"], obs_rows)
    (root / "backtest" / "obs" / "snotel_meta.json").write_text(json.dumps({"1308:UT:SNTL": -8}))
    write_csv(root / "backtest" / "obs" / "alta_collins_daily.csv", ["date", "new_snow", "new_water", "density"],
              [[(dt.date(2024, 11, 1) + dt.timedelta(days=i)).isoformat(), 7 if i % 3 else 0, 0.5 if i % 3 else 0.0, 7.0] for i in range(181)])
    write_csv(root / "stakes" / "resort_days_6in.csv", ["resort", "date", "reported_snow_in"],
              [["Steamboat", "2025-01-21", 9], ["Snowbird", "2025-01-21", 12]])
    out = pathlib.Path(tmp) / "out"
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            b.main(["x", "beside", str(root), str(out)])
        refused = False
    except SystemExit as e:
        refused = "refused" in str(e)
    check(refused and not (out / "beside.md").exists(), "beside refuses to run without --reviewed and writes nothing")
    with contextlib.redirect_stderr(io.StringIO()):
        b.main(["x", "beside", str(root), str(out), "--reviewed"])
    md = (out / "beside.md").read_text()
    src = "backtest: the Blend (model only, not our call), seasons 2020-21 to 2025-26"
    check(all(h in md for h in ("## (a) Alta-Collins stake, water", "## (b) SNOTEL gauges co-located", "## (c) Alta-Collins stake, snow",
                                "## (d) Resort-reported 6\"+ mornings"))
          and md.count(f"| Slice ({src};") == 3 and "**No row is v5.x**" in md and "live: our forecasts" in md,
          "beside end to end: four tables, each labelled by source, the live partner named, no v5.x")
    check("Gauges left out as mismatched" in md and "Atwater (Alta) (SNOTEL)" in md and "No rows for " in md
          and "Snowbird: no live site's scored stake: 1" in md and "| 6\"+, available rows of leads 1-7 | 7 | 1 |" in md,
          "beside end to end: with no gauge positions every gauge is mismatched and left out (named); the resort morning is scored at 7 leads")
    check("| 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7 |" in md.split("## (b)")[0], "beside end to end: the Collins water table is drawn")
    md2 = b.beside_md(b.load_product(root, "qmd"), b.load_obs(root), geo_of({"Atwater (Alta) (SNOTEL)": ("CLN", 0.5, 0.0)}), {}, [])
    sec = md2.split("## (b)")[1].split("## (c)")[0]
    check(f"| Slice ({src}; co-located gauges) |" in sec and "| 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7 |" in sec
          and "Atwater" not in sec.split("Gauges left out")[1],
          "beside (b): a co-located gauge is scored and not listed as left out")

# beside: leads 1-7 are requested, not guaranteed (ChatGPT review of PR 56, Dec 17 2026). A lead with no period within
# MAX_OFFSET_H has no row: the pool is the available rows, and each table prints the rows and the offset at every lead.
check(b.POOL == "available rows of leads 1-7"
      and b.lead_counts_line("T", [{"lead": 1}, {"lead": 1}, {"lead": 3}])
      == "- Rows by lead, T: lead 1: 2, lead 2: 0, lead 3: 1, lead 4: 0, lead 5: 0, lead 6: 0, lead 7: 0. "
         "Represented: 2 of the 7 requested leads (no row at lead 2, 4, 5, 6, 7)."
      and b.lead_counts_line("T", [{"lead": n} for n in range(1, 8)]).endswith("lead 7: 1. Represented: 7 of the 7 requested leads."),
      "beside: rows by lead print every requested lead, zeros included, and requested against represented leads")
qgap = {"data": {("STORM", M - dt.timedelta(days=1 + n)): {
    (utc(2025, 1, 21, 21) if n == 6 else utc(2025, 1, 21, 16) if n >= 2 else utc(2025, 1, 21, 12)):
        {"p10": 0.0, "p50": 0.6 * 25.4, "p90": 0.9 * 25.4}} for n in range(7)}}
rg, _ = b.resort_rows(qgap, [("Steamboat", M, 9.0)])
gt = "\n".join(b.snow_member_table(rg, "SRC", reported_only=True))
check(sorted(x["lead"] for x in rg) == [1, 2, 3, 4, 5, 6] and [x["offset_h"] for x in sorted(rg, key=lambda x: x["lead"])] == [1, 1, 5, 5, 5, 5]
      and "| 6\"+, available rows of leads 1-7 | 6 | 1 |" in gt and "| 6\"+, lead 4-7 | 3 | 1 |" in gt
      and "- Rows by lead, 6\"+, available rows of leads 1-7: lead 1: 1, lead 2: 1, lead 3: 1, lead 4: 1, lead 5: 1, lead 6: 1, lead 7: 0. "
          "Represented: 6 of the 7 requested leads (no row at lead 7)." in gt
      and "- Rows by lead, 12\"+, available rows of leads 1-7: " + ", ".join(f"lead {n}: 0" for n in range(1, 8))
          + ". Represented: 0 of the 7 requested leads (no row at lead 1, 2, 3, 4, 5, 6, 7)." in gt,
      "beside (d): a lead whose only period ends 10 h off has no row; the pool is 6 rows of 6 leads and lead 7 prints 0")
check("by lead (every row of this table, before the amount slices): lead 1: +1 h: 1; lead 2: +1 h: 1; lead 3: +5 h: 1; lead 4: +5 h: 1; "
      "lead 5: +5 h: 1; lead 6: +5 h: 1; lead 7: none. Where the offset differs between leads" in gt,
      "beside (d): the matched period's offset from the window's end is printed at every requested lead")
wg = [dict(wrow(0, "CLN", D0 + dt.timedelta(days=2 * i), 0 if i % 2 else 2, 0.6, 0.3, 0.6, 0.9), offset_h=-2.0 if i % 2 else 4.0) for i in range(4)]
wt = b.water_table(wg, "SRC")
check("- Rows by lead, 6\"+ at 12:1 (0.50\"+ water), available rows of leads 1-7: lead 1: 2, lead 2: 0, lead 3: 2, lead 4: 0, lead 5: 0, "
      "lead 6: 0, lead 7: 0. Represented: 2 of the 7 requested leads (no row at lead 2, 4, 5, 6, 7)." in wt
      and sum(1 for l in wt if l.startswith("- Rows by lead, ")) == 3
      and any("lead 1: -2 h: 2; lead 2: none; lead 3: +4 h: 2; lead 4: none" in l for l in wt),
      "beside water table: rows by lead for each pooled slice and the offsets by lead (-2 h at one lead, +4 h at another)")
ctg = "\n".join(b.snow_member_table(cs, "SRC", reported_only=False))
check("- Rows by lead, 6\"+, available rows of leads 1-7: lead 1: 1, lead 2: 1, lead 3: 0," in ctg and "(no row at lead 3, 4, 5, 6, 7)" in ctg,
      "beside (c): rows by lead under the Collins snow table")
check("**Leads 1-7 are requested, not guaranteed**" in md and md.count("- Rows by lead, ") >= 5 and md.count("- Matched period end minus the window's end, by lead") >= 3
      and "equal weight" not in md and "leads 1-7 with equal weight" not in open(sf.__file__).read()
      and "REQUESTED, not guaranteed" in open(sf.__file__).read(),
      "beside end to end: the page says leads are requested not guaranteed, prints rows and offsets by lead under each table; no equal-weight claim")

print("all checks passed")
