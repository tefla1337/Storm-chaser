#!/usr/bin/env python3
"""Checks for blend_score.py (the Blend from NOAA's archive: question 1's forecast-binned table, question 2's
daily range test, the provider cross-check). Synthetic inputs only; no network, no pytest.
Run: python3 pipeline/test_blend_score.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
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
         (dt.date(2026, 4, 29), "held-out"), (dt.date(2026, 4, 30), None)]
got = [(d, b.qmd_version({"run_date": d})) for d, _ in edges]
check(got == edges, f"a run on each side of every boundary lands in its group; none before v4.0 or from v5.0 ({got})")
check(VKEYS == ["v4.0", "v4.0 fixed", "v4.0 patched", "v4.1", "v4.2", "held-out"] and b.V5_FROM == dt.date(2026, 4, 30),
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

print("all checks passed")
