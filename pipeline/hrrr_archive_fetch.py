#!/usr/bin/env python3
"""One-off pull of archived short-range model forecasts (HRRR; RRFS where it exists) at the project's gauges,
the Alta-Collins stake and ten resorts, for the short-range backtest (research/PLAN.md section 6).

Moves forecast numbers only: no observations are read, nothing is compared with what fell, nothing is scored.

  fetch  --source hrrr|rrfs_retro|rrfs_ops --season 2023-24 [--days A/B or D1,D2,...] [--cycles 18 | --leads eve]
         --data DIR --points P
  size   --source S --days D1,D2,... [--cycles 18 | --leads eve]  (reads .idx files only; prints a run-day's bytes)
  readme --data DIR                       (rewrites DIR/hrrr/README.md and DIR/rrfs_det/README.md)

SOURCES (all three on the same 3 km Lambert grid, 1799 x 1059; checked on one file of each, Dec 16 2026)
  hrrr        noaa-hrrr-bdp-pds   hrrr.YYYYMMDD/conus/hrrr.tHHz.wrfsfcfNN.grib2
              Six seasons, Nov 1 to Apr 30, 2020-21 to 2025-26. First run: 2020-12-02 12z, the first HRRR v4
              run (NWS SCN20-46: v4 "on or about December 2, 2020, beginning with the 1200 UTC run"; 48 h runs
              at 00/06/12/18z from then). Earlier runs are v3 (36 h at most) and are not read.
  rrfs_retro  noaa-rrfs-pds       retro_output_final/winter/rrfs.YYYYMMDD/HH/rrfs.tHHz.prslev.fNNN.conus.grib2
              RRFS v1 retrospective, 2024-01-08 to 2024-02-08 (the first day has 12z and 18z runs only).
  rrfs_ops    noaa-rrfs-ops-pds   rrfs.YYYYMMDD/HH/rrfs.tHHz.2dfld.3km.fNNN.conus.grib2
              Deterministic RRFS, 2026-10-01 to two days before the fetch. Operational from 2026-11-03 (SCN26-48);
              runs before that are NOAA's pre-launch parallel in the same bucket and are kept, labelled by date only.
Cycles read: 00z and 12z (the default); 18z for hrrr only with --cycles 18 (added Dec 17 2026, a one-week cost
test first). 18z runs are stored apart, under the label <season>-18z (files hrrr/<season>-18z*.csv, own points
file), so a season's 00z/12z files are never rewritten by an 18z pull and an 18z pull never reads their rows.
Eve leads: --leads eve (hrrr only, added Dec 17 2026) reads the extra leads below of the 00z and 12z runs, stored
apart in the same way under <season>-eve; the season's own files are never rewritten and keep their runs.

WHAT IS READ (fixed Dec 16 2026, before any real value was read)
Two run-total records per file, chosen from the .idx: APCP surface "0-N hour acc" (water, kg m-2 = mm) and
ASNOW surface "0-N hour acc" (the model's own snowfall, m; GRIB2 0/1/29 "total snowfall"). Run totals,
because a 24 h total is the difference of two of them, the same way for both variables:
    T(run, point, var, h) = run total from the run's start to lead h; T(0) = 0 by definition (no record read).
    window total (a, b] = T(b) - T(a), from one run, one point, one variable; refused if either T is missing,
    and refused if it is below -NEG_TOL (0.1 mm water, 0.5 mm model snow); a smaller fall is read as 0.
    Why a tolerance (added Dec 16 after the first real read, 5 run-days, 10 runs): the model's ASNOW run total fell
    by 0.1 mm between stored leads on 5 of 1,320 steps (HRRR and both RRFS sources), and RRFS operational
    packs APCP to 1/16 mm (binary scale -4), so a difference of two run totals can dip below zero by a
    packing step. No APCP total fell in the sample.
Stored leads (hours after the run):
    00z runs: 8, 11, 12, 24, 32, 35, 36, 48
    12z runs: 20, 23, 24, 44, 47, 48
    18z runs: 14, 17, 18, 38, 41, 42   (fixed Dec 17 2026, before any 18z value was read)
    eve leads (--leads eve, label <season>-eve): 00z runs 18; 12z runs 6, 30   (fixed Dec 17 2026, before any was read)
so that every 24 h window below can be built, plus f24 and f48 (whole-run days 1 and 2 by UTC day; the 12z
run's f24 is 12Z to 12Z starting at the run itself). The 18z leads are 6+hE and 30+hE for each clock's end hour
hE (8, 11, 12): the 18z run of day D (11 am MST, 12 pm MDT) ends the observed 24 h ending at hE on D+1 at lead
6+hE, and covers the whole observed 24 h ending at hE on D+2 as leads 6+hE to 30+hE. NO WINDOW IS DEFINED ON
18z RUNS HERE: an 18z window is a scorer definition, written and reviewed (research/PLAN.md section 6) before
any 18z value is read; forecast_window below knows short, long and first24 only. The night-before window ("eve",
the 18z run of M-1 to the report morning) and its like-for-like partners are defined in research/PLAN.md section 6,
"Night-before window", and built in pipeline/hrrr_score.py: the eve leads give the earlier runs' totals at 18Z of
M-1 (00z of M-1 at f18, 12z of M-1 at f06, 12z of M-2 at f30) and, with T(0) = 0, the hours before it.

OBSERVATION CLOCKS (the end E of the observed 24 h; a later scorer matches these, research/PLAN.md section 1)
    SNOTEL calendar day S       08Z S   -> 08Z S+1   (midnight PST all year; backtest/obs/snotel_meta.json)
    Alta-Collins stake row S    11Z S   -> 11Z S+1   (04:00 MST; pipeline/blend_score.py day_end)
    resort report morning M     5 am Mountain local: 12Z M-1 -> 12Z M in standard time, 11Z -> 11Z in
                                daylight time (research-data stakes/README.md: a date is the report morning;
                                the 5 am clock is pipeline/obs.json 'reports', unconfirmed at some resorts)
FORECAST WINDOWS (PLAN 6(a), 6(b), 6(e)), for an observed 24 h window ending at E = hour hE (8, 11 or 12 UTC)
on date dE. "Inside" = how many of the window's 24 h fall within the run's first 24 h (leads 0 to 24).
    short   = the 00z run of dE-1, leads hE to 24+hE;    24-hE h inside (16, 13 or 12)
    long    = the 12z run of dE-2, leads 12+hE to 36+hE; 12-hE h inside (4, 1 or 0); issued 12 h before short
    first24 = the 12z run of dE-1, leads 0 to 12+hE;     wholly inside, issued 12 h after short. A full 24 h
              only at hE = 12 (the resort clock in standard time); at 11Z it covers 23 h and at 08Z 20 h,
              because the window starts before the run (the first 1 or 4 h are not forecast by it).
By clock (MST = UTC-7, MDT = UTC-6; the run's issue time is its nominal start, not when files appear):
    SNOTEL day S, 08Z S -> 08Z S+1 (1 am MST to 1 am MST):
        short   00z run of S,   5 pm MST on S-1, f08-f32, 16 h inside
        long    12z run of S-1, 5 am MST on S-1, f20-f44,  4 h inside
        first24 12z run of S,   5 am MST on S,   f00-f20, 20 h of 24
    Collins row S, 11Z S -> 11Z S+1 (4 am MST to 4 am MST):
        short   00z run of S,   5 pm MST on S-1, f11-f35, 13 h inside
        long    12z run of S-1, 5 am MST on S-1, f23-f47,  1 h inside
        first24 12z run of S,   5 am MST on S,   f00-f23, 23 h of 24
    Resort report morning M, standard time, 12Z M-1 -> 12Z M (5 am MST M-1 to 5 am MST M):
        short   00z run of M-1, 5 pm MST on M-2 (36 h before the report), f12-f36, 12 h inside
        long    12z run of M-2, 5 am MST on M-2 (48 h before),            f24-f48,  0 h inside
        first24 12z run of M-1, 5 am MST on M-1 (24 h before),            f00-f24, all 24 h
    Resort report morning M, daylight time, 11Z M-1 -> 11Z M (5 am MDT): short = 00z run of M-1 (6 pm MDT
        on M-2), f11-f35, 13 h inside; long = 12z run of M-2 (6 am MDT on M-2), f23-f47, 1 h inside;
        first24 = 12z run of M-1 (6 am MDT on M-1), f00-f23, 23 h of 24.
So short is not the evening-before forecast of a ski day (at the resort clock it is issued two evenings
before the report morning), and short and long are not "day 1" and "day 2": short straddles hour 24, long
lies (almost) wholly beyond it. The clean day-1 against day-2 pair is first24 against long at the resort
clock in standard time: the same 12z cycle, leads 0-24 against 24-48. For the Blend's lead 1 (its 07z run
of S-1, pipeline/blend_score.py) the nearest window is long (12z of S-1, 5 h newer); short is 17 h newer.

HEADER CHECKS (every message, before a value is used): the .idx line names the run (d=YYYYMMDDHH), the
variable, level "surface" and the period 0-N for this file's lead N; the GRIB message has analysis time = run,
step units hours, steps 0..N, product template 4.8, discipline/category/number 0/1/8 (APCP) or 0/1/29 (ASNOW),
first surface type 1 (ground), APCP units kg m**-2, and the grid the points were located on (Nx, Ny, first
point). A message failing any check is a logged gap for that variable and lead.
GAPS: a missing .idx or GRIB file, a missing record or a failed header is logged (run, lead, variable, why)
and gives an empty cell; never a zero or a guess. A run with nothing stored is a "gap"; one with some cells
missing is "partial". Gaps are final: a rerun does not fetch them again.
UNFINISHED (rev 1): a run lost to network errors that outlast the retries (or a grid change), a run left
when the job stops after 5 failures in a row, and a run not reached within the time budget are logged as
"unfinished" with the reason, and nothing of them is stored. Unlike a gap, an unfinished run is fetched again
by a rerun. The job summary prints the count; the job exits non-zero if any run is unfinished for a reason
other than its own time budget. Runs cut by the budget are logged and warned about but exit 0: the budget is
the job's designed stop and a rerun resumes them (a season takes about 20 minutes, the budget 320).
DUPLICATES: a record the .idx lists more than once is read in every copy (blend_archive_fetch.resolve_
duplicates): byte-identical copies -> the first (rule=identical); copies that differ -> the single copy that
passes the header checks (rule=header); otherwise a logged gap. The rule used is logged for the run.

GRID POINTS: the nearest cell centre (great circle) to each point's own coordinates, on the grid of the
first message read; stored per file label (rev 1: not one file per source, so season jobs running in
parallel never write the same file) in <dir>/points-<label>.csv: one row per point and block cell (dj, di;
the nearest is 0,0) with the point's own lat, lon and height, the cell (row j, column i), its lat/lon, its
distance from the point, the model terrain height there (HGT surface, read once per label from one file of
the first run fetched) and that height minus the point's own height. A later message on a different grid
stops the run (unfinished, not stored). A resumed fetch stops with a message naming the point if
research/hrrr_points.json now lists other codes, or other coordinates or height for a code, than any
points-*.csv in the same directory: cells are never re-resolved under an old code, so old-cell and new-cell
rows cannot mix (to move a point, give it a new code, or move the directory's files aside and pull again).

CELL BLOCK (rev 1): the 3x3 block of cells round the nearest (offsets dj, di of -1, 0, +1 rows and columns)
is read from the same messages, no extra download, and stored in <label>-block.csv. The nearest cell (0,0)
is the scored one; its values in the block file equal <label>.csv. The neighbours are stored so a later
scorer can report how much the answer depends on cell choice; any other use of them (a best cell, a block
maximum or mean, a cell chosen by terrain height) must be defined in that scorer's design before results
are read.

ROW FORMAT  <dir>/<label>.csv; dir = hrrr/ for HRRR, rrfs_det/ for RRFS; label = the season (hrrr; <season>-18z
for its 18z runs, <season>-eve for the eve leads) or retro-2024 / ops-2026-27 (rrfs)
    run_utc    YYYYMMDDHH, start of the run
    point      code from research/hrrr_points.json (SNOTEL triplet, CLN-STAKE, R-<resort>)
    lead_h     hours after the run; the values are run totals over 0..lead_h
    valid_utc  run + lead_h, YYYY-MM-DDTHHZ
    apcp_mm    run-total water, mm (2 decimals); empty if missing (logged)
    asnow_mm   run-total model snowfall, mm of snow depth (1 decimal; the file's m x 1000); empty if missing
<label>-block.csv: run_utc, point, lead_h, dj, di, apcp_mm, asnow_mm, same units, nine rows per point and
lead; the cell's distance and terrain height are in points-<label>.csv under the same (point, dj, di).
Also <label>-log.csv (run_utc, status ok | partial | gap | unfinished, detail: gaps, partial cells,
duplicate rules, why unfinished) and <label>-stats.json
(requests, bytes, seconds; runs stored, partial, gap and unfinished counts). GRIB is never written to disk.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import math
import os
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blend_archive_fetch import (Client, NotFound, Unresolved, acc_hours, parse_idx, publish,  # noqa: E402
                                 resolve_duplicates)

UTC = dt.timezone.utc
SOURCES = {
    "hrrr": {"base": "https://noaa-hrrr-bdp-pds.s3.amazonaws.com", "dir": "hrrr",
             "path": "hrrr.{d}/conus/hrrr.t{hh}z.wrfsfcf{lead:02d}.grib2",
             "first_run": dt.datetime(2020, 12, 2, 12)},
    "rrfs_retro": {"base": "https://noaa-rrfs-pds.s3.amazonaws.com", "dir": "rrfs_det",
                   "path": "retro_output_final/winter/rrfs.{d}/{hh}/rrfs.t{hh}z.prslev.f{lead:03d}.conus.grib2",
                   "first_run": dt.datetime(2024, 1, 8, 0), "last_day": dt.date(2024, 2, 8)},
    "rrfs_ops": {"base": "https://noaa-rrfs-ops-pds.s3.amazonaws.com", "dir": "rrfs_det",
                 "path": "rrfs.{d}/{hh}/rrfs.t{hh}z.2dfld.3km.f{lead:03d}.conus.grib2",
                 "first_run": dt.datetime(2026, 10, 1, 0), "lag_days": 2},
}
HOURS = {0: (8, 11, 12, 24, 32, 35, 36, 48), 12: (20, 23, 24, 44, 47, 48), 18: (14, 17, 18, 38, 41, 42)}
CYCLES = (0, 12)  # the default; (18,) is the only other set, hrrr only, stored under <season>-18z (header)
LEAD_SETS = {"eve": {0: (18,), 12: (6, 30)}}  # --leads eve: hrrr 00z/12z only, stored under <season>-eve (header)
VARS = {  # var: (idx name, (discipline, category, number), units pygrib reports or None, scale to stored unit, decimals)
    "apcp": ("APCP", (0, 1, 8), "kg m**-2", 1.0, 2),
    "asnow": ("ASNOW", (0, 1, 29), None, 1000.0, 1),
}
NEG_TOL = {"apcp": 0.1, "asnow": 0.5}  # mm; see the header, WHAT IS READ
COLUMNS = ["run_utc", "point", "lead_h", "valid_utc", "apcp_mm", "asnow_mm"]
BLOCK_COLUMNS = ["run_utc", "point", "lead_h", "dj", "di", "apcp_mm", "asnow_mm"]
LOG_COLUMNS = ["run_utc", "status", "detail"]
POINT_COLUMNS = ["point", "kind", "name", "lat", "lon", "elev_m", "dj", "di", "cell_j", "cell_i", "cell_lat",
                 "cell_lon", "km", "model_hgt_m", "hgt_minus_elev_m", "hgt_read_from"]
BLOCK = [(dj, di) for dj in (-1, 0, 1) for di in (-1, 0, 1)]  # header, CELL BLOCK; (0, 0) is the nearest cell


# ---------------------------------------------------------------- windows (definitions in the header)
def obs_end(day, clock):
    """UTC end of the observed 24 h window labelled `day` on a clock (header, OBSERVATION CLOCKS)."""
    nd = day + dt.timedelta(days=1)
    if clock == "snotel":
        return dt.datetime(nd.year, nd.month, nd.day, 8, tzinfo=UTC)
    if clock == "collins":
        return dt.datetime(nd.year, nd.month, nd.day, 11, tzinfo=UTC)
    if clock == "resort":  # 5 am Mountain local on the report morning itself
        return dt.datetime(day.year, day.month, day.day, 11 if is_mdt(day) else 12, tzinfo=UTC)
    raise ValueError(f"unknown clock {clock}")


def is_mdt(day):
    """US daylight time on this date: second Sunday of March to the first Sunday of November (at 5 am the
    change has already happened on both changeover Sundays)."""
    def nth_sunday(y, m, n):
        d = dt.date(y, m, 1)
        return d + dt.timedelta(days=(6 - d.weekday()) % 7 + 7 * (n - 1))
    return nth_sunday(day.year, 3, 2) <= day < nth_sunday(day.year, 11, 1)


def forecast_window(end_utc, kind):
    """(run datetime UTC naive, start lead, end lead) of the short, long or first24 forecast for an observed
    24 h window ending at end_utc (header, FORECAST WINDOWS). first24 covers end - start = 12 + hE hours:
    24 only at a 12Z end; 23 at 11Z and 20 at 08Z."""
    he = end_utc.hour
    if he not in (8, 11, 12) or end_utc.minute:
        raise ValueError(f"no stored window ends at {end_utc:%H:%MZ}")
    de = end_utc.date()
    if kind == "short":
        r = de - dt.timedelta(days=1)
        return dt.datetime(r.year, r.month, r.day, 0), he, 24 + he
    if kind == "long":
        r = de - dt.timedelta(days=2)
        return dt.datetime(r.year, r.month, r.day, 12), 12 + he, 36 + he
    if kind == "first24":
        r = de - dt.timedelta(days=1)
        return dt.datetime(r.year, r.month, r.day, 12), 0, 12 + he
    raise ValueError(kind)


def window_total(T, run, point, var, a, b):
    """T: {(run, point, lead): {var: value}}. T(b) - T(a) for one run and point; None if a value is missing;
    raises if the difference is below -NEG_TOL[var]; a smaller negative difference is 0."""
    def get(h):
        if h == 0:
            return 0.0
        v = T.get((run, point, h), {}).get(var)
        return None if v in (None, "") else float(v)
    va, vb = get(a), get(b)
    if va is None or vb is None:
        return None
    d = vb - va
    if d < -NEG_TOL[var]:
        raise ValueError(f"{run} {point} {var} total falls from f{a} to f{b} ({va} -> {vb})")
    return max(d, 0.0)


def load_totals(csv_text):
    """Rows of a season CSV -> {(run_utc, point, lead): {'apcp': str, 'asnow': str}} for window_total."""
    out = {}
    for r in csv.DictReader(io.StringIO(csv_text)):
        out[(r["run_utc"], r["point"], int(r["lead_h"]))] = {"apcp": r["apcp_mm"], "asnow": r["asnow_mm"]}
    return out


# ---------------------------------------------------------------- runs and files
def season_runs(source, season, days=None, today=None, cycles=CYCLES):
    """Runs (naive UTC datetimes, at the given cycles: 00z and 12z by default) of a season, optionally limited
    to the given dates."""
    cfg = SOURCES[source]
    if source == "hrrr":
        y = int(season[:4])
        d0, d1 = dt.date(y, 11, 1), dt.date(y + 1, 4, 30)
    elif source == "rrfs_retro":
        d0, d1 = cfg["first_run"].date(), cfg["last_day"]
    else:
        today = today or dt.datetime.now(UTC).date()
        d0, d1 = cfg["first_run"].date(), today - dt.timedelta(days=cfg["lag_days"])
    out, d = [], d0
    while d <= d1:
        if not days or d in days:
            for c in cycles:
                run = dt.datetime(d.year, d.month, d.day, c)
                if run >= cfg["first_run"]:
                    out.append(run)
        d += dt.timedelta(days=1)
    return out


def label(source, season, cycles=CYCLES, leads=""):
    base = {"hrrr": season, "rrfs_retro": "retro-2024", "rrfs_ops": f"ops-{season}"}[source]
    if leads:
        return f"{base}-{leads}"
    return base if tuple(cycles) == CYCLES else base + "-" + "-".join(f"{c:02d}z" for c in cycles)


def parse_leads(spec, source, cycles=CYCLES):
    """'' -> '' (each cycle's HOURS); 'eve' -> 'eve' (LEAD_SETS), hrrr 00z/12z only. Anything else is refused."""
    spec = (spec or "").strip()
    if spec == "":
        return ""
    if spec not in LEAD_SETS:
        raise ValueError(f"--leads {spec!r}: '' or 'eve' only")
    if source != "hrrr" or tuple(cycles) != CYCLES:
        raise ValueError(f"--leads {spec} is for hrrr 00z and 12z runs only")
    return spec


def run_leads(run, leads=""):
    """The leads read for a run: HOURS by its cycle, or the lead set's."""
    return LEAD_SETS[leads][run.hour] if leads else HOURS[run.hour]


def parse_cycles(spec, source):
    """'' or '00,12' -> the default (0, 12); '18' -> (18,), hrrr only. Anything else is refused (header)."""
    spec = (spec or "").strip()
    if spec in ("", "0,12", "00,12"):
        return CYCLES
    if spec == "18":
        if source != "hrrr":
            raise ValueError(f"--cycles 18 is for hrrr only, not {source}")
        return (18,)
    raise ValueError(f"--cycles {spec!r}: '' (00z and 12z) or '18' only")


def parse_days(spec):
    """'2024-01-15/2024-01-21' (inclusive range) or '2024-01-15,2024-02-01' -> set of dates; '' -> None."""
    spec = (spec or "").strip()
    if not spec:
        return None
    out = set()
    for part in spec.split(","):
        if "/" in part:
            a, b = (dt.date.fromisoformat(x) for x in part.split("/"))
            while a <= b:
                out.add(a)
                a += dt.timedelta(days=1)
        elif part:
            out.add(dt.date.fromisoformat(part))
    return out


def file_path(source, run, lead):
    return SOURCES[source]["path"].format(d=f"{run:%Y%m%d}", hh=f"{run:%H}", lead=lead)


def select_records(recs, run, lead, variables=None):
    """{var: [record, copies...]} for the two run totals in one file's .idx, and {var: why} for those missing.
    A record must name this run, level surface and the period 0-lead."""
    stamp = f"{run:%Y%m%d%H}"
    found, missing = {}, {}
    for var, (name, *_rest) in VARS.items():
        if variables and var not in variables:
            continue
        hits = [r for r in recs if r["var"] == name and r["level"] == "surface" and acc_hours(r["ftime"]) == (0, lead)]
        if not hits:
            missing[var] = f"no {name} 0-{lead} h record"
            continue
        wrong = [r for r in hits if r["date"] != stamp]
        if wrong:
            missing[var] = f"{name} record names run {wrong[0]['date']}, not {stamp}"
            continue
        found[var] = hits
    return found, missing


def find_hgt(recs):
    hits = [r for r in recs if r["var"] == "HGT" and r["level"] == "surface"]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} HGT surface records")
    return hits[0]


# ---------------------------------------------------------------- grid and decoding
def haversine_km(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def grid_key(h):
    return (int(h["Nx"]), int(h["Ny"]), round(float(h["latitudeOfFirstGridPointInDegrees"]), 4),
            round(float(h["longitudeOfFirstGridPointInDegrees"]), 4))


def nearest_cells(lats, lons, points):
    """{code: {"j", "i", "lat", "lon", "km", "block"}}: the cell centre nearest each point (great circle);
    block = the 3x3 cells round it, [{"dj", "di", "j", "i", "lat", "lon", "km"}] in BLOCK order, each km the
    distance from the point (header, CELL BLOCK). An offset off the grid's edge is left out."""
    import numpy as np
    lons = np.where(lons > 180, lons - 360, lons)
    rl, rn = np.radians(lats), np.radians(lons)
    out = {}
    for p in points:
        la, lo = math.radians(p["lat"]), math.radians(p["lon"])
        a = np.sin((rl - la) / 2) ** 2 + math.cos(la) * np.cos(rl) * np.sin((rn - lo) / 2) ** 2
        j, i = np.unravel_index(int(np.argmin(a)), a.shape)
        km = 2 * 6371.0 * math.asin(math.sqrt(float(a[j, i])))
        out[p["code"]] = {"j": int(j), "i": int(i), "lat": round(float(lats[j, i]), 5),
                          "lon": round(float(lons[j, i]), 5), "km": round(km, 3), "block": []}
        for dj, di in BLOCK:
            jj, ii = int(j) + dj, int(i) + di
            if not (0 <= jj < a.shape[0] and 0 <= ii < a.shape[1]):
                continue
            kb = 2 * 6371.0 * math.asin(math.sqrt(float(a[jj, ii])))
            out[p["code"]]["block"].append({"dj": dj, "di": di, "j": jj, "i": ii, "lat": round(float(lats[jj, ii]), 5),
                                            "lon": round(float(lons[jj, ii]), 5), "km": round(kb, 3)})
    return out


class Grid:
    """Nearest cells for the points; located once on the first message, checked on every later one."""

    def __init__(self, points, key=None, cells=None):
        self.points, self.key, self.cells = points, key, cells or {}

    def check(self, h, latlons):
        k = grid_key(h)
        if self.key is None:
            lats, lons = latlons()
            self.cells, self.key = nearest_cells(lats, lons, self.points), k
        elif k != self.key:
            raise GridChanged(f"grid {k} is not the grid the points were located on {self.key}")
        return self.cells


class GridChanged(Exception):
    pass


def check_header(h, run, lead, var):
    """h: dict of GRIB keys. Raises ValueError if the message is not the record asked for."""
    _, param, units, _, _ = VARS[var]
    got = (h["analDate"], h["stepUnits"], h["startStep"], h["endStep"])
    if got != (run, 1, 0, lead):
        raise ValueError(f"{var} message is {got}, wanted {run} hours 0-{lead}")
    if (h["discipline"], h["parameterCategory"], h["parameterNumber"]) != param:
        raise ValueError(f"{var} message is parameter {(h['discipline'], h['parameterCategory'], h['parameterNumber'])}")
    if h["typeOfFirstFixedSurface"] not in (1, "sfc"):
        raise ValueError(f"{var} message level {h['typeOfFirstFixedSurface']}")
    if h["productDefinitionTemplateNumber"] != 8:
        raise ValueError(f"{var} message template {h['productDefinitionTemplateNumber']}, wanted 8")
    if units is not None and h["units"] != units:
        raise ValueError(f"{var} units {h['units']}, wanted {units}")


HKEYS = ("stepUnits", "startStep", "endStep", "discipline", "parameterCategory", "parameterNumber",
         "typeOfFirstFixedSurface", "productDefinitionTemplateNumber", "units", "Nx", "Ny",
         "latitudeOfFirstGridPointInDegrees", "longitudeOfFirstGridPointInDegrees")


def grib_message(msg):
    import pygrib
    g = pygrib.fromstring(msg)
    h = {k: g[k] for k in HKEYS}
    h["analDate"] = g.analDate
    return g, h


def block_values(v, cells):
    """{point: {(dj, di): value or None}} at every block cell, from a decoded 2-D field."""
    import numpy as np
    return {c: {(b["dj"], b["di"]): (None if np.ma.is_masked(v[b["j"], b["i"]]) else float(v[b["j"], b["i"]]))
                for b in p["block"]} for c, p in cells.items()}


def decode(msg, run, lead, var, grid):
    """{point: {(dj, di): value in the file's units}} from one message, after the header checks and the grid
    check; (0, 0) is the nearest cell."""
    g, h = grib_message(msg)
    check_header(h, run, lead, var)
    cells = grid.check(h, g.latlons)
    return block_values(g.values, cells)


def decode_hgt(msg, grid):
    """{point: {(dj, di): model terrain height, m}} from an HGT surface message (orography: 0/3/5, m)."""
    g, h = grib_message(msg)
    if (h["discipline"], h["parameterCategory"], h["parameterNumber"]) != (0, 3, 5) or h["units"] != "m":
        raise ValueError(f"HGT message is {(h['discipline'], h['parameterCategory'], h['parameterNumber'])} {h['units']}")
    if h["typeOfFirstFixedSurface"] not in (1, "sfc"):
        raise ValueError("HGT message is not at the surface")
    cells = grid.check(h, g.latlons)
    return block_values(g.values, cells)


# ---------------------------------------------------------------- one run
def fetch_run(client, source, run, grid, decoder=decode, want_hgt=False, hgt_decoder=decode_hgt, leads=None,
              variables=None):
    """(status, detail, rows, hgt, block). status ok | partial | gap. rows: [run_utc, point, lead, valid, apcp,
    asnow] at the nearest cell; block: [run_utc, point, lead, dj, di, apcp, asnow] at the 3x3 cells.
    hgt: {"values": {point: {(dj, di): m}}, "file"} if want_hgt and it could be read, else None. Raises
    GridChanged or network RuntimeError (run not stored). leads: default HOURS[run.hour]; the daily RRFS save
    (rrfs_save.py, part H) passes its own. variables: default both; a tuple of VARS names downloads only those and
    leaves the others' cells empty (snow_hours.py reads snowfall alone)."""
    leads = HOURS[run.hour] if leads is None else tuple(leads)
    paths = {h: file_path(source, run, h) for h in leads}
    idx, notes, cell_gaps = {}, [], []
    futs = {client.pool.submit(client.get, paths[h] + ".idx"): h for h in leads}
    for f in cf.as_completed(futs):
        h = futs[f]
        try:
            idx[h] = parse_idx(f.result().decode())
        except NotFound:
            cell_gaps.append(f"f{h:02d} file missing")
    jobs = {}  # (lead, var) -> [records]
    for h in sorted(idx):
        found, missing = select_records(idx[h], run, h, variables)
        for var, why in missing.items():
            cell_gaps.append(f"f{h:02d} {var}: {why}")
        for var, recs in found.items():
            jobs[(h, var)] = recs
    futs = {}
    for (h, var), recs in jobs.items():
        for k, r in enumerate(recs):
            futs[client.pool.submit(client.get, paths[h], r["offset"], r["end"])] = (h, var, k)
    hgt_fut = None
    if want_hgt and idx:
        h0 = min(idx)
        try:
            r = find_hgt(idx[h0])
            hgt_fut = (client.pool.submit(client.get, paths[h0], r["offset"], r["end"]), h0)
        except ValueError as e:
            notes.append(f"terrain not read: {e}")
    msgs, lost = {}, set()
    for f in cf.as_completed(futs):
        h, var, k = futs[f]
        try:
            msgs.setdefault((h, var), {})[k] = f.result()
        except NotFound:
            lost.add((h, var))
    vals, rules = {}, {}
    for (h, var) in sorted(jobs):  # decoding happens in this thread only
        if (h, var) in lost:
            cell_gaps.append(f"f{h:02d} {var}: GRIB file missing")
            continue
        copies = [msgs[(h, var)][k] for k in range(len(jobs[(h, var)]))]
        dec = lambda m, h=h, var=var: decoder(m, run, h, var, grid)  # noqa: E731
        use = 0
        if len(copies) > 1:
            try:
                use, rule = resolve_duplicates(copies, dec)
            except Unresolved as e:
                cell_gaps.append(f"f{h:02d} {var}: duplicate records unresolved ({e})")
                continue
            rules.setdefault(rule, []).append(f"f{h:02d} {var}")
        try:
            vals[(h, var)] = dec(copies[use])
        except GridChanged:
            raise
        except ValueError as e:
            cell_gaps.append(f"f{h:02d} {var}: header check failed ({e})")
    hgt = None
    if hgt_fut is not None:
        try:
            hgt = {"values": hgt_decoder(hgt_fut[0].result(), grid), "file": paths[hgt_fut[1]]}
        except (ValueError, NotFound) as e:
            notes.append(f"terrain not read: {e}")
    for rule, where in sorted(rules.items()):
        notes.append(f"duplicate records rule={rule} at {', '.join(where)}")
    rows, block = [], []
    stamp = f"{run:%Y%m%d%H}"
    for h in leads:
        if not any((h, v) in vals for v in VARS):
            continue
        valid = (run + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%HZ")
        for p in grid.points:
            c = p["code"]
            for b in grid.cells[c]["block"]:
                off = (b["dj"], b["di"])
                cell = []
                for var, (_, _, _, scale, nd) in VARS.items():
                    x = vals.get((h, var), {}).get(c, {}).get(off)
                    cell.append("" if x is None else f"{x * scale:.{nd}f}")
                block.append([stamp, c, str(h), str(off[0]), str(off[1]), *cell])
                if off == (0, 0):
                    rows.append([stamp, c, str(h), valid, *cell])
    if not vals:
        status = "gap"
    elif cell_gaps:
        status = "partial"
    else:
        status = "ok"
    detail = "; ".join(sorted(cell_gaps, key=lambda s: (int(s[1:3]), s)) + notes)
    return status, detail, rows, hgt, block


# ---------------------------------------------------------------- files
class Store:
    def __init__(self, data_dir, source, season, cycles=CYCLES, leads=""):
        cfg = SOURCES[source]
        self.dir = pathlib.Path(data_dir).resolve() / cfg["dir"]
        self.source, self.label = source, label(source, season, cycles, leads)
        self.csv = self.dir / f"{self.label}.csv"
        self.block_csv = self.dir / f"{self.label}-block.csv"
        self.log = self.dir / f"{self.label}-log.csv"
        self.stats_path = self.dir / f"{self.label}-stats.json"
        self.points_path = self.dir / f"points-{self.label}.csv"  # per label: parallel jobs share no file
        self.rows, self.block, self.logrows = {}, {}, {}
        for path, into in ((self.csv, self.rows), (self.block_csv, self.block)):
            if path.exists():
                for r in csv.reader(io.StringIO(path.read_text())):
                    if r and r[0] != "run_utc":
                        into.setdefault(r[0], []).append(r)
        if self.log.exists():
            for r in csv.DictReader(io.StringIO(self.log.read_text())):
                self.logrows[r["run_utc"]] = r
        self.stats = json.loads(self.stats_path.read_text()) if self.stats_path.exists() else {
            "source": source, "label": self.label, "requests": 0, "bytes": 0, "seconds": 0, "runs": []}

    def done(self):
        """Runs already settled: stored (any status) or logged as a gap. A rerun never fetches them again;
        an unfinished run is not settled."""
        return set(self.rows) | {k for k, r in self.logrows.items() if r["status"] == "gap"}

    def add(self, run, status, detail, rows, block=()):
        key = f"{run:%Y%m%d%H}"
        self.rows.pop(key, None)
        self.block.pop(key, None)
        if rows:
            self.rows[key] = rows
            self.block[key] = list(block)
        self.logrows.pop(key, None)
        if status != "ok" or detail:
            self.logrows[key] = {"run_utc": key, "status": status, "detail": detail}

    def unfinished(self, run, why):
        """Log a run that was not stored and is not a gap (header, UNFINISHED); a rerun fetches it again."""
        key = f"{run:%Y%m%d%H}"
        if key not in self.rows:
            self.logrows[key] = {"run_utc": key, "status": "unfinished", "detail": why}

    def write(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(COLUMNS)
        for k in sorted(self.rows):
            w.writerows(self.rows[k])
        self.csv.write_text(buf.getvalue())
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(BLOCK_COLUMNS)
        for k in sorted(self.block):
            w.writerows(self.block[k])
        self.block_csv.write_text(buf.getvalue())
        buf = io.StringIO()
        w = csv.DictWriter(buf, LOG_COLUMNS, lineterminator="\n")
        w.writeheader()
        for k in sorted(self.logrows):
            w.writerow(self.logrows[k])
        self.log.write_text(buf.getvalue())
        self.stats["runs_stored"] = len(self.rows)
        for s in ("gap", "partial", "unfinished"):
            self.stats[f"{s}_runs"] = sum(r["status"] == s for r in self.logrows.values())
        self.stats_path.write_text(json.dumps(self.stats, indent=1) + "\n")
        return [self.csv, self.block_csv, self.log, self.stats_path]


def read_points_file(path):
    """(grid key, cells, have_hgt, own) from an existing points-<label>.csv, or (None, {}, False, {}).
    own: {code: (lat, lon, elev_m)} as the points were when their cells were found."""
    if not path.exists():
        return None, {}, False, {}
    text = path.read_text().splitlines()
    key = json.loads(text[0].split("grid=", 1)[1])
    cells, own, hgt = {}, {}, True
    for r in csv.DictReader(io.StringIO("\n".join(text[1:]))):
        b = {"dj": int(r["dj"]), "di": int(r["di"]), "j": int(r["cell_j"]), "i": int(r["cell_i"]),
             "lat": float(r["cell_lat"]), "lon": float(r["cell_lon"]), "km": float(r["km"])}
        c = cells.setdefault(r["point"], {"block": []})
        c["block"].append(b)
        if (b["dj"], b["di"]) == (0, 0):
            c.update({k: b[k] for k in ("j", "i", "lat", "lon", "km")})
        own[r["point"]] = (float(r["lat"]), float(r["lon"]), float(r["elev_m"]))
        hgt = hgt and r["model_hgt_m"] != ""
    return tuple(key), cells, hgt, own


def check_points(points, store):
    """Stop (SystemExit naming the points) if research/hrrr_points.json differs from the points the stored
    cells were found for: in this label's file other codes, or in any points-*.csv of the same directory
    other coordinates or height for a code (header, GRID POINTS). Returns this label's (key, cells, have_hgt)."""
    key, cells, have_hgt, own = read_points_file(store.points_path)
    want = {p["code"]: (float(p["lat"]), float(p["lon"]), float(p["elev_m"])) for p in points}
    if cells and set(cells) != set(want):
        diff = sorted(set(cells) ^ set(want))
        sys.exit(f"{store.points_path} lists other points than the points file (differing codes: {', '.join(diff)}); "
                 "move it aside to relocate")
    moved = []
    for f in sorted(store.dir.glob("points-*.csv")) if store.dir.exists() else []:
        for code, was in read_points_file(f)[3].items():
            if code in want and any(abs(x - y) > 1e-9 for x, y in zip(was, want[code])):
                moved.append(f"{code} in {f.name}: lat, lon, elev_m {was} there, {want[code]} now")
    if moved:
        sys.exit("points moved since their cells were found (give a moved point a new code, or move the "
                 "directory's files aside and pull again): " + "; ".join(moved))
    return key, cells, have_hgt


def write_points_file(path, source, points, grid, hgt):
    lines = [f"# {source} nearest cells and 3x3 blocks; grid={json.dumps(list(grid.key))}"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(POINT_COLUMNS)
    for p in points:
        for c in grid.cells[p["code"]]["block"]:
            mh = hgt["values"].get(p["code"], {}).get((c["dj"], c["di"])) if hgt else None
            w.writerow([p["code"], p["kind"], p["name"], p["lat"], p["lon"], p["elev_m"], c["dj"], c["di"], c["j"],
                        c["i"], c["lat"], c["lon"], f"{c['km']:.3f}", "" if mh is None else f"{mh:.1f}",
                        "" if mh is None else f"{mh - p['elev_m']:.1f}", hgt["file"] if hgt else ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(lines[0] + "\n" + buf.getvalue())
    return path


# ---------------------------------------------------------------- commands
def cmd_fetch(a, client=None, decoder=decode, hgt_decoder=decode_hgt):
    points = json.loads(pathlib.Path(a.points).read_text())["points"]
    cycles = parse_cycles(getattr(a, "cycles", ""), a.source)
    leads = parse_leads(getattr(a, "leads", ""), a.source, cycles)
    store = Store(a.data, a.source, a.season, cycles, leads)
    key, cells, have_hgt = check_points(points, store)
    grid = Grid(points, key, cells)
    done = store.done()
    todo = [r for r in season_runs(a.source, a.season, parse_days(a.days), cycles=cycles)
            if f"{r:%Y%m%d%H}" not in done]
    print(f"{a.source} {store.label}: {len(todo)} runs to fetch", flush=True)
    client = client or Client(threads=a.threads, base=SOURCES[a.source]["base"])
    rec = {"run": a.run_id, "started": dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"), "runs": 0}
    store.stats["runs"].append(rec)
    t0 = start = time.time()
    since, consecutive = 0, 0

    def flush(final=False):
        nonlocal t0
        store.stats["requests"] += client.requests
        store.stats["bytes"] += client.bytes
        store.stats["seconds"] += round(time.time() - t0)
        client.requests = client.bytes = 0
        t0 = time.time()
        paths = store.write()
        if grid.key is not None and (not store.points_path.exists() or hgt_now["v"]):
            paths.append(write_points_file(store.points_path, a.source, points, grid, hgt_now["v"]))
            hgt_now["v"] = None
        if a.publish:
            msg = f"Short-range archive {a.source} {store.label}: {len(store.rows)} runs" + (" (final)" if final else "")
            publish(a.data, paths, msg + (f" (run {a.run_id})" if a.run_id else ""))

    def finish(stop_why=None):
        """Write, report the unfinished runs of this job, exit non-zero unless the only ones were cut by the
        time budget (header, UNFINISHED)."""
        flush(final=True)
        keys = {f"{x:%Y%m%d%H}" for x in todo}
        unf = [r for k, r in store.logrows.items() if k in keys and r["status"] == "unfinished"]
        n_bud = sum(r["detail"].startswith("time budget") for r in unf)
        n_err = len(unf) - n_bud
        line = (f"{a.source} {store.label}: {len(store.rows)} runs stored; this job fetched {rec['runs']}, "
                f"left {len(unf)} unfinished ({n_err} lost to errors or a stop, {n_bud} cut by the time budget); "
                "a rerun fetches the unfinished runs")
        print(line, flush=True)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
                fh.write(line + "\n")
        if n_bud:
            print(f"::warning::time budget reached: {n_bud} runs unfinished (rerun resumes)", flush=True)
        if n_err:
            sys.exit(f"{a.source} {store.label}: {n_err} runs unfinished" + (f"; {stop_why}" if stop_why else ""))
        return store

    hgt_now = {"v": None}
    for k, run in enumerate(todo):
        if time.time() - start > a.max_minutes * 60:
            for r in todo[k:]:
                store.unfinished(r, f"time budget ({a.max_minutes:g} min) reached before this run")
            break
        try:
            status, detail, rows, hgt, block = fetch_run(client, a.source, run, grid, decoder,
                                                         want_hgt=not have_hgt, hgt_decoder=hgt_decoder,
                                                         leads=run_leads(run, leads))
            consecutive = 0
        except Exception as e:  # not stored: logged as unfinished, so a rerun retries it
            store.unfinished(run, f"error: {type(e).__name__}: {e}"[:300])
            print(f"::warning::{run:%Y%m%d%H}: {e}", flush=True)
            consecutive += 1
            if consecutive >= 5:
                for r in todo[k + 1:]:
                    store.unfinished(r, "not reached: the job stopped after 5 runs failed in a row")
                return finish("stopped after 5 runs failed in a row")
            continue
        if hgt:
            hgt_now["v"], have_hgt = hgt, True
        store.add(run, status, detail, rows, block)
        rec["runs"] += 1
        since += 1
        print(f"{run:%Y%m%d%H} {status} rows={len(rows)} {detail[:160]} req={client.requests} "
              f"MB={client.bytes / 1e6:.1f}", flush=True)
        if since >= a.batch_runs:
            flush()
            since = 0
    return finish()


def cmd_size(a):
    """Bytes one run-day costs (its cycles: the .idx files plus the records), from the .idx files only."""
    cycles = parse_cycles(getattr(a, "cycles", ""), a.source)
    leads = parse_leads(getattr(a, "leads", ""), a.source, cycles)
    client = Client(threads=a.threads, base=SOURCES[a.source]["base"])
    for d in sorted(parse_days(a.days)):
        total, idx_bytes, recs, missing = 0, 0, 0, []
        for c in cycles:
            run = dt.datetime(d.year, d.month, d.day, c)
            for h in run_leads(run, leads):
                p = file_path(a.source, run, h)
                try:
                    raw = client.get(p + ".idx")
                except NotFound:
                    missing.append(f"{c:02d}z f{h:02d}")
                    continue
                idx_bytes += len(raw)
                lst = parse_idx(raw.decode())
                found, miss = select_records(lst, run, h)
                missing += [f"{c:02d}z f{h:02d} {v}" for v in miss]
                for v, rs in found.items():
                    for r in rs:
                        recs += 1
                        end = r["end"] if r["end"] is not None else r["offset"]
                        total += end - r["offset"] + 1
        print(f"{a.source} {d} records={recs} record_MB={total / 1e6:.2f} idx_MB={idx_bytes / 1e6:.2f} "
              f"missing={missing}", flush=True)


def cmd_readme(a):
    root = pathlib.Path(a.data).resolve()
    for sub, title in (("hrrr", "HRRR"), ("rrfs_det", "RRFS deterministic")):
        d = root / sub
        stats = sorted(d.glob("*-stats.json"))
        if not stats:
            continue
        lines = [f"# {title} archive pull at points (forecast numbers only)", "",
                 "Written by `pipeline/hrrr_archive_fetch.py` (branch `research/hrrr-fetch`) for `research/PLAN.md`",
                 "section 6. Forecasts only: no observations, nothing compared with what fell. Row format, stored",
                 "leads, the short/long/first24 window definitions, header checks, the gap and unfinished rules",
                 "and the 3x3 cell block: the script's header. Points and their sources: `research/hrrr_points.json`;",
                 "cells (nearest = 0,0), distances and model terrain: `points-<label>.csv` here; nine cells per point:",
                 "`<label>-block.csv`. An unfinished run is not stored and not a gap: rerun the job to fetch it.", "",
                 "| file | runs stored | partial | gap | unfinished | requests | GB |",
                 "|---|---|---|---|---|---|---|"]
        for p in stats:
            s = json.loads(p.read_text())
            lines.append(f"| {s['label']} | {s.get('runs_stored', 0)} | {s.get('partial_runs', 0)} | "
                         f"{s.get('gap_runs', 0)} | {s.get('unfinished_runs', 0)} | {s['requests']} | "
                         f"{s['bytes'] / 1e9:.2f} |")
        out = d / "README.md"
        out.write_text("\n".join(lines) + "\n")
        if a.publish:
            publish(root, [out], f"Short-range archive README ({sub})")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--source", choices=SOURCES, required=True)
    f.add_argument("--season", required=True, help="2020-21 .. 2025-26 (hrrr), 2023-24 (rrfs_retro), 2026-27 (rrfs_ops)")
    f.add_argument("--days", default="", help="YYYY-MM-DD/YYYY-MM-DD or a comma list; empty = the whole season")
    f.add_argument("--cycles", default="", help="empty = 00z and 12z; 18 = 18z runs only (hrrr), label <season>-18z")
    f.add_argument("--leads", default="", help="empty = the stored leads; eve = the eve leads only (hrrr), label <season>-eve")
    f.add_argument("--data", required=True)
    f.add_argument("--points", required=True)
    f.add_argument("--threads", type=int, default=2)
    f.add_argument("--batch-runs", type=int, default=20)
    f.add_argument("--max-minutes", type=float, default=320)
    f.add_argument("--run-id", default="")
    f.add_argument("--publish", action="store_true")
    s = sub.add_parser("size")
    s.add_argument("--source", choices=SOURCES, required=True)
    s.add_argument("--days", required=True)
    s.add_argument("--cycles", default="")
    s.add_argument("--leads", default="")
    s.add_argument("--threads", type=int, default=2)
    r = sub.add_parser("readme")
    r.add_argument("--data", required=True)
    r.add_argument("--publish", action="store_true")
    a = ap.parse_args(argv)
    if not 1 <= getattr(a, "threads", 1) <= 4:
        ap.error("--threads must be 1 to 4")
    try:
        c = parse_cycles(getattr(a, "cycles", ""), getattr(a, "source", "hrrr"))
        parse_leads(getattr(a, "leads", ""), getattr(a, "source", "hrrr"), c)
    except ValueError as e:
        ap.error(str(e))
    {"fetch": cmd_fetch, "size": cmd_size, "readme": cmd_readme}[a.cmd](a)


if __name__ == "__main__":
    main()
