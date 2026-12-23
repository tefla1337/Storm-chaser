#!/usr/bin/env python3
"""Daily RRFS save: NOAA's RRFS control and ensemble members at our sites (part A), and the Utah "RRFS Snow
Ensemble" plume picture read by pixel (part B). Kept on the never-pruned runs-<season> branch, under rrfs/.
Approved Dec 15 2026 as a build-hold exception (DECISIONS.md). Nothing here scores anything.
Part H (Dec 16 2026, approved with the build work that day): HRRR at the same points, for the scorecard's HRRR
rows beside RRFS (section PART H below).

  rrfs_save.py run --out DIR --sites flow.json --plumes-cfg plumes.json [--plumes PLUMES_DIR]
                   [--from YYYY-MM-DD --to YYYY-MM-DD] [--max-minutes M] [--publish]
  Without --from/--to: the runs that started 4 h to 10 days ago (the automatic check; idempotent; a done run
  costs no request). --reopen-gaps: retry the part A gaps of done runs in the range once. --reread-unverified:
  read again every chart stored `unverified` or `refused` whose picture is still on `plumes` (the resume rule is otherwise
  unchanged: a chart with a part B line is not read again). --fill-points (needs --from): RESORT POINTS below.
  DIR is a checkout of runs-<season>. PLUMES_DIR a checkout of the `plumes` branch (part B reads its
  rrfs/<YYYYMMDDHH>/<CODE>.png). Sites: `rrfs_sites` in plumes.json, coordinates from flow.json.

WHAT IS STORED (written before any real value was read; Dec 15 2026)

Part A, records. Per cycle (00/06/12/18z), for the control (rrfs.YYYYMMDD/HH/rrfs.tHHz.2dfld.3km.fNNN.conus
.grib2) and every member folder that NOAA lists under rrfsens.YYYYMMDD/HH/ (listed and logged; a member named in
`rrfs_members` in plumes.json that NOAA does not list is a gap, so a change at NOAA shows as a gap until the
config is edited; a listed member not in the config is fetched and named in the log), two run-total records are read by .idx byte range: APCP "0-N hour acc" (water) and ASNOW
"0-N hour acc" (the model's own snowfall). Why run totals: the member files carry ASNOW only as a run total
(no hourly ASNOW in the .idx, checked Dec 15), and a 24 h total is the difference of two run totals, so one
record per variable per stored hour does both variables the same way. Stored hours (leads): every lead
1..60 whose valid clock hour is 06, 07, 08, 11, 12 or 13 UTC, plus f060 (the end of the run): 13 to 18 leads a
cycle. Why those hours: 07Z ends our calendar day MT (MST midnight), 08Z the SNOTEL day (midnight PST, all
year; research-data clocks/CLOCKS.md), 11-13Z the 4-6 am MST report mornings, 06Z the MDT midnight.
(Added Dec 16 after review: 08Z and 13Z.)
Header checks before a value is used: the .idx line (run date, variable, surface, period 0-N, ENS=+n for
member n and no ENS label for the control) and the GRIB message (analysis time = run, step units hours,
steps 0..N, discipline/category/number 0/1/8 for APCP or 0/1/29 for ASNOW, surface, template 8 for the
control or 11 with perturbationNumber n for member n). Units come from the GRIB2 parameter table (pygrib
names ASNOW "unknown"): APCP kg m-2 (= mm), ASNOW m. Inches = mm / 25.4 or m / 0.0254.
A missing cycle, member folder, file or record is a logged gap and no row; never a zero or a guess.

WINDOW RULE (for a later scorer; `window_total` below). The 24 h total ending at valid time E is
T(E) - T(E - 24 h), where T(h) is a stored run total at lead h, and T(0) = 0 by definition (an accumulation
over no time; no record is read for it). A window is built only if 0 <= E - 24 h and E <= 60 h, and only
from stored values of the same run, member and site; a missing value gives no window. Because the stored
leads are those clock hours, every 24 h window ending at 06, 07, 08, 11, 12 or 13Z that fits inside a run
can be built. A window whose difference is negative by more than 0.005" is refused (run totals
cannot fall).

Part B, the picture. From the two top panels ("Accumulated Precipitation", "Accumulated Snow"): the mean
line's value at every whole hour of the run, and the end-of-run value of every member line that is visible
in the last columns of the chart. Axis ranges and the time axis are read from the image: the y tick labels
and x tick labels are read by OCR (tesseract) next to the tick marks found in the pixels, and fitted with a
straight line; a fit that is not straight to within 1 px, fewer than 3 readable labels, an unread first or last time label (Dec 22), a title whose run or
site does not match the file's path, or a layout that is not two top panels with those titles over four
more panels (six frames) refuses the chart with a logged reason. The mean is the centre of the thick line
(black edge, colour fill, black edge); where the line sits on the zero line it is clipped by the frame and
its centre is placed half a line width above its top edge, the edge being found in the pixels like any other
reading. The width is measured on unclipped columns of the same panel, else of the other panel, else (a dry
chart, where the line never leaves the zero line) on the legend's sample of the same line (Dec 16: the sample is
9 px, the plotted line 8-9 px on ten charts; 0.5 px is 0.003" on a 0-3" axis); with none, those hours are left
out and logged `missing`. The legend sample is also used when the measured width, the panel's own or the one
borrowed from the other panel, exceeds it by more than a pixel: that happens when every clear column is on a
steep rise (a run ending as heavy snow starts), which a column cuts obliquely (review of PR 24: 30-42 px
measured, snow stored at -0.2 to -0.3"; borrowed widths of 23 and 14 px against a 9 px sample in its final review).
Guard: an hourly mean read more than one pixel below zero is not stored (logged `missing`) and fails the chart's check, since an
accumulation cannot be negative and such a reading means the line was placed wrongly; within one pixel of
zero it is kept as read (an exact zero reads about -0.001"). A dry chart therefore goes through the same self-check as any other: its hourly
readings (~0.005" for a line on the zero line) must match NOAA's mean within the tolerance. It cannot pass a
wet chart: a clipped line is one whose fill reaches the frame with a dark edge above it, so it reads near zero
and fails against any NOAA mean above ~0.02"; and a line that is not found gives no hour to compare (fewer
than 3 compared hours fails). Such charts are labelled: their rows carry the note "clipped; line width from
the legend" and the log line ends "dry chart". (Fixed Dec 16: until then a dry chart had no width to use, every
hour was `missing` and the chart was stored `unverified`.) A member line that is not visible at the end of the chart (under the mean line, or exactly on top of
another member) is stored as `hidden1`, `hidden2`, ..., value empty: not recoverable, never estimated. Utah's snow is its own
snow-to-liquid ratio applied to these members; it exists only in the picture.

SELF-CHECK AND TOLERANCE. The picture's mean water is compared with part A's mean of the same members
(control + every member part A found; their count must equal the "(N Members)" in the picture's title) at
every part A lead the picture covers, and each visible member's end-of-run water must be within tolerance of
one of part A's members at f060. Part A's point must be the picture's (within 0.5 km). Tolerance: 2.5 pixels of that chart's own water axis (so 0.015" on a
0-3" axis, 0.0025" on a 0-0.5" axis). Why: the line's centre is found to about 1 px (each anti-aliased edge
can move it 0.5 px) and the data point itself sits anywhere within a pixel (0.5 px), so a reading of the
right member set lands within ~2 px; 2.5 px leaves room for that and no more. A different member set, e.g.
dropping the control, moves the mean by several pixels in any run with spread. At least 3 hours must be
compared. Pass: every Utah row of that chart is stored `verified`. Fail, or part A has no complete data for
the run: stored `unverified` with the reason in `note`. In a dry run the check passes trivially (all zero).

PART H, HRRR (written Dec 16 2026 before any real value was read). NOAA's HRRR (noaa-hrrr-bdp-pds,
hrrr.YYYYMMDD/conus/hrrr.tHHz.wrfsfcfNN.grib2), read by .idx byte range with hrrr_archive_fetch.py's own
fetch_run (record choice, duplicate rule, header checks, nearest cell; that script's header), at the same
points as part A (<CODE>, <CODE>-plume, <CODE>-resort; HRRR is on the same 3 km grid, so a point falls in the same cell).
The same two run totals, APCP and ASNOW "0-N hour acc". Only the runs and leads the scorecard's rows can use
(score_forecasts.py header, "HRRR rows"): the same run rule as RRFS, so the same cycles at the same windows.
Those windows end at the stored hours above, and every one of them falls on these leads (HRRR_LEADS):
    06z: f01 f02 f05 f24 f25 f26 f29 f30   (morning-of water, station day 08Z: f02-f26; snow for a report
                                            clock of 06, 07, 08 or 11Z: the run starts at or before the window,
                                            f00-f24 .. f05-f29; f30: a 05:00 MT clock on the November change
                                            morning, a 25 h window from 11Z MDT to 12Z MST)
    12z: f01 f23 f24 f25                   (snow, report clock 12 or 13Z: f00-f24, f01-f25; f23: a 05:00 MT
                                            clock on the March change morning, 23 h, 12Z MST to 11Z MDT)
    18z: f14 f38                           (night-before water, station day 08Z: f14-f38)
No 00z run is read: the rule never picks one at these hours. 14 files a day, two records each, 0.15-1.2 MB a
record (.idx of Dec 8-16 2026 runs). Measured: 10.1 MB for Dec 8 (all 14 leads); 10.7-16.6 MB a day on Dec 9-16
(before f23 and f30 were added: two more files a day). So about 10-20 MB a day, against part A's ~420 MB. test_hrrr_rows.py checks these leads
against the scorer's own run rule for every day of a season and every stored clock. Rows: part H, member
`hrrr`, var apcp / asnow, value_in in inches; file_value in mm (APCP kg m-2 = mm, 2 decimals; ASNOW the file's m
x 1000, 1 decimal, as hrrr_archive_fetch stores them), file_units "mm"; point_* the nearest cell. Log lines
(part H, site *): `fetch` per attempt, `pending` / `gap` / `done` as part A, the same final age (48 h), and a
run not yet posted while younger than that writes nothing. The 3x3 block and the terrain height are not
stored. A missing file or record is a gap, never a zero.

RESORT POINTS (Dec 22 2026, Aybars; fixed before any value was read). Every `rrfs_sites` code whose flow.json site has a
`fcst_point` (Copper, A-Basin, Winter Park: the plume site is 6 to 8 km from the resort) is also saved there, as site
<CODE>-resort: parts A and H, nearest cell, no second list. A record is a whole grid, so a new run costs no extra download.
Part B, <CODE> and <CODE>-plume are unchanged, and the Utah chart is still checked at its own point.
Runs saved before that lack the point:
  A `done` run stays skipped by the automatic check; --reopen-gaps retries its gaps only.
  A `pending` run is not done, and a record counts as stored only when every site has it: its next check reads the run's
    records once more (part A 100 to 140 MB), keeps the stored rows as they are and adds the resort's.
  --fill-points with --from (and --to) fetches again, for each done run in the range, the records that some site holds and
    another configured site lacks, and adds the missing rows. A stored row is never changed or dropped and every log line
    stays (one exception: the `fill` line of an attempt that added no row can be lost when two publishes conflict); a
    run that lacks nothing costs no request. Each attempt adds a `fill` line: rows added, requests and MB (not in
    the `done` totals), records still missing, and stored values that differ from NOAA's file now (kept as stored). A fill
    that stops on a network error stores nothing; a rerun fetches only what is still missing. A record missing at every
    site is a gap, not a fill. Don't run it beside a --reopen-gaps dispatch over the same dates (a merge keeps one of the
    two units, the one with more rows): give both flags to one dispatch.

ROW FORMAT (rrfs/<YYYYMMDD>.csv, one file per UTC day of the run start; all parts)
  run_utc     YYYYMMDDHH of the run start
  site        plume code (CLN, JHRV, ...) at the site's coordinates (flow.json). Part A also writes
              <CODE>-plume, the grid point the Utah plume is drawn for, where that differs (rrfs_plume_points
              in plumes.json; the self-check uses it). Scorers use <CODE>. Parts A and H also write
              <CODE>-resort (RESORT POINTS); its point_km is the distance from the resort's point.
  part        A (NOAA numbers), B (Utah picture) or H (HRRR, member `hrrr`; read like A, see PART H)
  member      A: control, m001, m002, ...   B: mean, vis1..visK (visible members, top to bottom), hidden1..
              (one row per member not visible; numbered only to keep row keys unique)
  var         apcp (water), asnow (NOAA's model snowfall), snow_utah (Utah's snow, picture only)
  lead_h      hours after the run start; A: end of the run total 0..lead_h; B: the hour read (vis/hidden: the
              chart's last hour)
  valid_utc   run start + lead_h, YYYY-MM-DDTHHZ
  value_in    A: run total 0..lead_h in inches (4 decimals). B: the reading in inches (empty for hidden)
  file_value  A: the value in the file's own units. B: the pixel row read (centre, 0.5 px steps)
  file_units  A: kg m-2 or m. B: px
  point_lat, point_lon  A: the nearest 3 km grid point. B: the point printed in the picture's title
  point_km    distance of that point from the site's coordinates (flow.json)
  status      A: ok. B: verified | unverified | not_recoverable (hidden members)
  note        B: why unverified; "clipped" where the line sat on the zero line; tolerance used
Log: rrfs/<YYYYMMDD>-log.csv, columns run_utc, site, part, status, detail. Part A: `members` (count and
names), `fetch` (requests and MB of each attempt), `pending` (missing so far, retried), `gap` (missing
for good), `done` (totals over all attempts), `fill` (RESORT POINTS). Part B: verified / unverified / refused with the reason (a
damaged or non-PNG file is refused too), `missing` (hours where the mean line could not be found, e.g. under
the legend), `absent` (no picture by 96 h after the run, when none can arrive any more; not final: a picture
that does turn up is still read and replaces the line).
Final ages (Dec 16, review round 2). Part A: a run with anything missing keeps what was stored (a record counts
as stored only when every site has it), logs `pending`, and each check fetches only what is still missing; the
first check at or after 48 h (FINAL_AGE_H) fetches once more and makes the rest `gap` with a `done` line. NOAA
keeps the files for months, so a gap is final only for the automatic checks: NOAA posts complete runs ~3.5 h
after the start, and something still missing two days later is not coming; a dispatch with --reopen-gaps
retries the gaps of a date range. Part B: a picture is read once part A is done (or 48 h have passed); `absent`
waits until 96 h (PICTURE_FINAL_H), past the plume fetch's ~72 h look-back and the plumes branch's 4 days.
The automatic look-back (WINDOW_H, 10 days) is longer than both, so a check that lands any time in that span
does what is due; GitHub's cron fires about once a day here, so this does not rely on a check in a narrow band.
A run never seen within 10 days needs a dispatch with --from/--to. A job fetches part A only for the runs in
its range, then reads every picture on `plumes`. So a picture is read without part A (and stays `unverified`)
when part A failed, after an outage of more than 10 days, or when a dated dispatch whose range leaves out the
pictures' runs goes first on a branch that does not hold them yet: the first automatic run must finish before
any dated backfill dispatch.
Concurrent jobs (publish): a rebase conflict, or a rebase that leaves a unit in two states, is resolved by
taking the published branch and folding in this job's units (a run's part A or part H, or its part B at one
site) where they are more final (merge_rrfs); rows of a unit are never mixed. Part H follows part A's rules here
and in the look-back: a dated dispatch (--from/--to) also fetches part H for the range, and a done RRFS run
costs nothing, so the HRRR backfill is one dispatch.
Pictures: the 18z run's plume for each site is also kept, shrunk to a 64-colour palette PNG at full size, as
rrfs/png/<YYYYMMDD>18/<CODE>.png (Aybars, Dec 15). Part B always reads the original from the plumes branch.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import math
import pathlib
import re
import subprocess
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blend_archive_fetch import Client, Grid, NotFound, acc_hours, parse_idx  # noqa: E402
import hrrr_archive_fetch as haf  # noqa: E402  (part H: HRRR reads, header PART H)

BUCKET = "https://noaa-rrfs-ops-pds.s3.amazonaws.com"
CLOCK_HOURS = (6, 7, 8, 11, 12, 13)
MAX_LEAD = 60
CYCLES = (0, 6, 12, 18)
FINAL_AGE_H = 48      # part A: a run with anything missing is retried until this age; then its gaps are final
PICTURE_FINAL_H = 96  # part B: past this a picture can no longer arrive (the plume fetch looks back at most
                      # ~72 h and the plumes branch keeps 4 days), so a site with none is logged `absent`
WINDOW_H = 240        # the automatic check looks back 10 days; a done run costs nothing to pass over, and an
                      # outage shorter than this is caught up without a dispatch
EARLIEST_H = 4        # runs post ~5 h after their start
TOL_PX = 2.5
NEG_WINDOW_IN = 0.005
PNG_KEEP_CYCLE = 18
RESORT = "-resort"    # site suffix of a flow.json fcst_point (header, RESORT POINTS)
COLUMNS = ["run_utc", "site", "part", "member", "var", "lead_h", "valid_utc", "value_in", "file_value",
           "file_units", "point_lat", "point_lon", "point_km", "status", "note"]
LOG_COLUMNS = ["run_utc", "site", "part", "status", "detail"]
KEPT_LOG = {"fetch", "fill"}   # log lines of a unit that stay when it is written again
HRRR_BUCKET = haf.SOURCES["hrrr"]["base"]
HRRR_LEADS = {6: (1, 2, 5, 24, 25, 26, 29, 30), 12: (1, 23, 24, 25), 18: (14, 38)}   # header, PART H
PARAMS = {  # var: (idx name, (discipline, category, number), units, inches per unit)
    "apcp": ("APCP", (0, 1, 8), "kg m-2", 1 / 25.4),
    "asnow": ("ASNOW", (0, 1, 29), "m", 1 / 0.0254),
}


# ================================================================ part A: which records
def stored_leads(cycle_hour, max_lead=MAX_LEAD):
    return sorted({h for h in range(1, max_lead + 1) if (cycle_hour + h) % 24 in CLOCK_HOURS} | {max_lead})


def file_path(run, member, lead):
    d, hh = f"{run:%Y%m%d}", f"{run:%H}"
    if member == "control":
        return f"rrfs.{d}/{hh}/rrfs.t{hh}z.2dfld.3km.f{lead:03d}.conus.grib2"
    return f"rrfsens.{d}/{hh}/{member}/rrfs.t{hh}z.{member}.2dfldnomads.3km.f{lead:03d}.conus.grib2"


def member_number(member):
    return 0 if member == "control" else int(member[1:])


def select_records(recs, run, member, lead, only=None):
    """{var: record} for the run totals (both, or the one named by `only`) in one file's .idx; raises
    ValueError naming what is wrong or missing. Checks the run date, the 0-lead period and the member label."""
    stamp = f"{run:%Y%m%d%H}"
    want_ens = "" if member == "control" else f"ENS=+{member_number(member)}"
    out, problems = {}, []
    for var, (name, _, _, _) in PARAMS.items():
        if only and var != only:
            continue
        hits = [r for r in recs if r["var"] == name and r["level"] == "surface"
                and acc_hours(r["ftime"]) == (0, lead)]
        if not hits:
            problems.append(f"no {name} 0-{lead} h record")
            continue
        if len(hits) > 1:
            problems.append(f"{len(hits)} {name} 0-{lead} h records")
            continue
        r = hits[0]
        if r["date"] != stamp:
            problems.append(f"{name} record is for run {r['date']}, not {stamp}")
        elif r["extra"] != want_ens:
            problems.append(f"{name} record labelled {r['extra']!r}, wanted {want_ens!r}")
        else:
            out[var] = r
    if problems:
        raise ValueError("; ".join(problems))
    return out


def check_header(h, run, member, lead, var):
    """h: dict of GRIB keys (from grib_keys). Raises ValueError if the message is not the record asked for."""
    _, param, units, _ = PARAMS[var]
    got = (h["analDate"], h["stepUnits"], h["startStep"], h["endStep"])
    if got != (run, 1, 0, lead):
        raise ValueError(f"{var} message is {got}, wanted {run} hours 0-{lead}")
    if (h["discipline"], h["parameterCategory"], h["parameterNumber"]) != param:
        raise ValueError(f"{var} message is parameter {(h['discipline'], h['parameterCategory'], h['parameterNumber'])}")
    if h["typeOfFirstFixedSurface"] not in ("sfc", 1):
        raise ValueError(f"{var} message level {h['typeOfFirstFixedSurface']}")
    if member == "control":
        if h["productDefinitionTemplateNumber"] != 8 or h.get("perturbationNumber") is not None:
            raise ValueError("control message is an ensemble member")
    elif h["productDefinitionTemplateNumber"] != 11 or h.get("perturbationNumber") != member_number(member):
        raise ValueError(f"{member} message has template {h['productDefinitionTemplateNumber']}, "
                         f"member {h.get('perturbationNumber')}")
    return units


GRIB_KEYS = ("stepUnits", "startStep", "endStep", "discipline", "parameterCategory", "parameterNumber",
             "typeOfFirstFixedSurface", "productDefinitionTemplateNumber")


def decode(msg, run, member, lead, var, grid):
    """{site: value in file units} from one GRIB2 message, after the header checks."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    h = {k: g[k] for k in GRIB_KEYS}
    h["analDate"] = g.analDate
    h["perturbationNumber"] = g["perturbationNumber"] if g.valid_key("perturbationNumber") else None
    check_header(h, run, member, lead, var)
    pts = grid.locate(g)
    v = g.values
    return {c: (None if np.ma.is_masked(v[p["ij"]]) else float(v[p["ij"]])) for c, p in pts.items()}


def list_members(client, run):
    """Member folders NOAA lists for the run, e.g. ['m001', ...]; [] if none."""
    body = client.get(f"?list-type=2&prefix=rrfsens.{run:%Y%m%d}/{run:%H}/&delimiter=/").decode()
    return sorted(set(re.findall(r"<Prefix>rrfsens\.\d{8}/\d{2}/(m\d{3})/</Prefix>", body)))


def fetch_run(client, run, grid, expected, decoder=decode, have=frozenset(), only=None):
    """(rows, gaps, listed). Fetches the control and every member folder NOAA lists for the run; a member in
    `expected` (config) that is not listed is a gap. Records already stored, `have` = {(member, lead, var)},
    are not fetched again. only: fetch just these records and list nothing (--fill-points). rows are part A rows;
    gaps are strings."""
    listed = list_members(client, run) if only is None else []
    gaps = [f"{m}: member folder not listed" for m in expected if m not in listed] if only is None else []
    if only is None:
        only = {(m, h, v) for m in ["control"] + listed for h in stored_leads(run.hour) for v in PARAMS} - set(have)
    jobs = []
    pairs = sorted({(m, h) for m, h, _ in only})
    idx_futs = {client.pool.submit(client.get, file_path(run, m, h) + ".idx"): (m, h) for m, h in pairs}
    for f in cf.as_completed(idx_futs):
        m, h = idx_futs[f]
        try:
            recs = parse_idx(f.result().decode())
        except NotFound:
            gaps.append(f"{m} f{h:03d}: file missing")
            continue
        for var in PARAMS:  # one variable's missing record does not cost the other
            if (m, h, var) not in only:
                continue
            try:
                jobs += [(m, h, var, r) for r in select_records(recs, run, m, h, var).values()]
            except ValueError as e:
                gaps.append(f"{m} f{h:03d}: {e}")
    futs = {client.pool.submit(client.get, file_path(run, m, h), r["offset"], r["end"]): (m, h, var)
            for m, h, var, r in jobs}
    msgs = {}
    for f in cf.as_completed(futs):
        m, h, var = futs[f]
        try:
            msgs[(m, h, var)] = f.result()
        except NotFound:
            gaps.append(f"{m} f{h:03d} {var}: GRIB missing")
    rows = []
    for (m, h, var) in sorted(msgs):
        try:
            vals = decoder(msgs[(m, h, var)], run, m, h, var, grid)
        except ValueError as e:
            gaps.append(f"{m} f{h:03d} {var}: {e}")
            continue
        _, _, units, to_in = PARAMS[var]
        for code, v in vals.items():
            p = grid.points[code]
            if v is None:
                gaps.append(f"{m} f{h:03d} {var} {code}: masked")
                continue
            rows.append({"run_utc": f"{run:%Y%m%d%H}", "site": code, "part": "A", "member": m, "var": var,
                         "lead_h": str(h), "valid_utc": f"{run + dt.timedelta(hours=h):%Y-%m-%dT%HZ}",
                         "value_in": f"{v * to_in:.4f}", "file_value": f"{v:.6g}", "file_units": units,
                         "point_lat": f"{p['lat']:.4f}", "point_lon": f"{p['lon']:.4f}", "point_km": f"{p['km']:.2f}",
                         "status": "ok", "note": ""})
    return rows, sorted(gaps), listed


# ================================================================ window rule (for the scorer)
def window_total(rows, run_utc, site, member, var, end_utc):
    """24 h total (inches) ending at end_utc (datetime), from stored part A run totals; None if the window
    is not inside the run or a value is missing. Raises ValueError if the difference is clearly negative."""
    run = dt.datetime.strptime(run_utc, "%Y%m%d%H")
    e = (end_utc - run).total_seconds() / 3600
    s = e - 24
    if s < 0 or e > MAX_LEAD or e != int(e):
        return None
    t = {int(r["lead_h"]): float(r["value_in"]) for r in rows
         if r["part"] == "A" and r["run_utc"] == run_utc and r["site"] == site and r["member"] == member
         and r["var"] == var}
    t[0] = 0.0
    if int(e) not in t or int(s) not in t:
        return None
    d = t[int(e)] - t[int(s)]
    if d < -NEG_WINDOW_IN:
        raise ValueError(f"negative 24 h total {d:.4f} for {run_utc} {site} {member} {var} ending {end_utc}")
    return max(d, 0.0)


# ================================================================ part B: the picture
class Refused(Exception):
    pass


def ocr(img, psm, whitelist=None, scale=4):
    """Words with boxes (in img pixels) from tesseract. img: PIL image."""
    from PIL import Image
    im = img.convert("L").resize((img.width * scale, img.height * scale), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "PNG")
    cmd = ["tesseract", "stdin", "stdout", "--psm", str(psm)]
    if whitelist:
        cmd += ["-c", f"tessedit_char_whitelist={whitelist}"]
    out = subprocess.run(cmd + ["tsv"], input=b.getvalue(), capture_output=True, check=True).stdout.decode()
    words = []
    for line in out.splitlines()[1:]:
        p = line.split("\t")
        if len(p) == 12 and p[11].strip() and float(p[10]) >= 0:
            l, t, w, h = (int(v) / scale for v in p[6:10])
            words.append({"text": p[11].strip(), "x": l, "y": t, "w": w, "h": h, "conf": float(p[10])})
    return words


def ocr_text(img, psm=7, whitelist=None, scale=4):
    return " ".join(w["text"] for w in ocr(img, psm, whitelist, scale))


def runs_of(mask):
    """[(start, end_inclusive)] of True runs in a 1-D boolean sequence."""
    out, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def find_frames(a):
    """Axes frames: (left, top, right, bottom) of every rectangle drawn with dark lines >= 300 px long."""
    import numpy as np
    dark = a.sum(axis=2) < 200
    vert = []
    # a plotted line drawn over a spine (e.g. the snow mean at zero) replaces its dark pixels with colour
    spine = dark | ((a.max(axis=2) - a.min(axis=2)) > 150)
    for x in range(a.shape[1]):
        for y0, y1 in runs_of(spine[:, x]):
            if y1 - y0 >= 300:
                vert.append((x, y0, y1))
    vert.sort(key=lambda v: (v[1], v[0]))
    frames = []
    for xl, t, b in vert:
        for xr, t2, b2 in vert:
            # the left spine runs on into the first tick marks, so its end can differ from the right's
            if xr - xl < 300 or abs(t2 - t) > 2 or abs(b2 - b) > 8:
                continue
            across = [y for y in range(max(t, t2) - 2, min(b, b2) + 1) if dark[y, xl:xr + 1].mean() > 0.97]
            if len(across) >= 2 and across[-1] - across[0] >= 300:
                frames.append((xl, across[0], xr, across[-1]))
                break
    # spines can be 2 px thick: keep one frame per corner
    out = []
    for f in frames:
        if not any(abs(f[0] - g[0]) <= 3 and abs(f[1] - g[1]) <= 3 for g in out):
            out.append(f)
    return sorted(out, key=lambda f: (f[1] // 50, f[0]))


def ticks(a, frame, axis):
    """Pixel positions of tick marks outside the frame's left spine (axis 'y') or bottom spine ('x')."""
    import numpy as np
    l, t, r, b = frame
    dark = a.sum(axis=2) < 300
    if axis == "y":
        seg = dark[t - 2:b + 3, l - 4:l].all(axis=1)
        return [t - 2 + (s + e) / 2 for s, e in runs_of(seg)]
    seg = dark[b + 2:b + 5, l - 2:r + 3].all(axis=0)
    return [l - 2 + (s + e) / 2 for s, e in runs_of(seg)]


def fit_line(px, vals):
    """Least-squares vals = a + k*px; returns (a, k, worst residual in px)."""
    n = len(px)
    mx, mv = sum(px) / n, sum(vals) / n
    sxx = sum((x - mx) ** 2 for x in px)
    k = sum((x - mx) * (v - mv) for x, v in zip(px, vals)) / sxx
    a = mv - k * mx
    worst = max(abs((v - a) / k - x) for x, v in zip(px, vals))
    return a, k, worst


MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def read_y_axis(img, a, frame):
    l, t, r, b = frame
    px, vals = [], []
    for y in ticks(a, frame, "y"):
        # the label is the block of ink nearest the tick; the rotated axis title further left is cut off
        y0, y1 = int(y) - 14, int(y) + 15
        ink = (a[y0:y1, l - 90:l - 6].sum(axis=2) < 500).any(axis=0)
        cols = [i for i, v in enumerate(ink) if v]
        if not cols:
            continue
        start = cols[-1]
        while start > 0 and ink[max(0, start - 6):start].any():
            start -= 1
        txt = ocr_text(img.crop((l - 90 + start - 3, y0, l - 6, y1)), 7, "0123456789.")
        if re.fullmatch(r"\d+(\.\d+)?", txt):
            px.append(y)
            vals.append(float(txt))
    if len(px) < 3:
        raise Refused(f"y axis: {len(px)} readable tick labels")
    a0, k, worst = fit_line(px, vals)
    if worst > 1.0 or k >= 0:
        raise Refused(f"y axis labels {vals} are not a straight scale (worst {worst:.1f} px)")
    return {"a": a0, "k": k, "labels": vals}


def read_date_label(img, x, b, run):
    """The "20-Dec" text under the tick at column x of a frame whose bottom spine is row b (spaces dropped), or whatever
    tesseract makes of it: a misreading is never repaired here. Used for the RRFS charts and the 82-member ones
    (utah_fam_read.py): same font, same place, at most 10 days long.
    Nothing but the label is in the crop: it starts at b+28, under the hour label (which ends on b+26), goes to b+55 for the
    letters that hang below the digits' row b+48 ("Jan", "May", "Apr"), and stops at the picture's own edge, 41 px right of
    an 82-member chart's last tick (PIL fills a crop past the edge with black). It gets a 10 px white border: with ink close
    to the crop's edge tesseract read this font's leading 2 as a 5 ("50-Dec") on every RRFS chart that reached Dec 20 2026,
    and "Jan" loses its J.
    Only the letters of the run's month and the next are offered: any others get read for digits ("o1Jan" on all seven 12z
    charts of Dec 22 2026, "0l-Jan", "O6-Apr", "0S-Jan"). At 3x, not ocr's 4x: every date drawn from October to May reads
    right on its own month's charts, where 4x lost "31-Oct"."""
    from PIL import ImageOps
    crop = img.crop((max(int(x) - 42, 0), b + 28, min(int(x) + 43, img.width), b + 56))
    names = list(MONTHS)
    letters = set(names[run.month - 1] + names[run.month % 12])
    return ocr_text(ImageOps.expand(crop, 10, (255, 255, 255)), 7,
                    "0123456789-" + "".join(sorted(letters)), 3).replace(" ", "")


def read_x_axis(img, a, frame, run):
    l, t, r, b = frame
    px, hours, labelled = [], [], []
    for x in ticks(a, frame, "x"):
        if not (a[b + 8:b + 26, int(x) - 6:int(x) + 7].sum(axis=2) < 500).any():
            continue  # no label under this tick (ticks every 3 h, labels every 6 h)
        labelled.append(x)
        hh = ocr_text(img.crop((int(x) - 30, b + 4, int(x) + 31, b + 30)), 7, "0123456789z")
        dd = read_date_label(img, x, b, run)
        # labels are "HHz"; tesseract reads this font's z as 2 or 7 after some digits, so the third
        # character only has to be there. A misread hour cannot pass the straight-line fit below. The charts write days with
        # two digits, so "1-Jan" is a label that lost one, not a date.
        m1, m2 = re.fullmatch(r"(\d\d)[z27]", hh), re.fullmatch(r"(\d\d)-([A-Z][a-z]{2})", dd)
        if not (m1 and m2 and m2.group(2) in MONTHS and int(m1.group(1)) < 24):
            continue
        cands = []
        for y in (run.year - 1, run.year, run.year + 1):
            try:
                cands.append(dt.datetime(y, MONTHS[m2.group(2)], int(m2.group(1)), int(m1.group(1))))
            except ValueError:
                pass
        if not cands:
            continue
        when = min(cands, key=lambda c: abs(c - run))
        px.append(x)
        hours.append((when - run).total_seconds() / 3600)
    if len(px) < 3:
        raise Refused(f"time axis: {len(px)} readable tick labels")
    a0, k, worst = fit_line(px, hours)
    if worst > 1.0 or k <= 0:
        raise Refused(f"time axis labels (hours {hours}) are not a straight scale (worst {worst:.1f} px)")
    # the first and last labels say where the chart starts and ends; with either unread the chart would pass as a shorter
    # one (Dec 17-19 2026: 60 h charts stored as ending at 12 to 54 h)
    if px[0] != labelled[0] or px[-1] != labelled[-1]:
        raise Refused(f"time axis: the first or last label is not readable ({len(px)} of {len(labelled)} read)")
    return {"a": a0, "k": k, "first_h": min(hours), "last_h": max(hours)}


def tint(a, colour):
    """Per pixel: how far (0..1) it lies from white toward `colour`, and how far off that line it is."""
    import numpy as np
    w = np.array([255.0, 255.0, 255.0])
    d = w - np.array(colour, float)
    alpha = ((w - a) @ d) / (d @ d)
    resid = np.linalg.norm(a - (w - alpha[..., None] * d), axis=-1)
    return alpha, resid


def find_legend(a, frame):
    """(left, top, right, bottom) of the legend box drawn in the frame's upper left, or None. Its sample
    of the mean line has the same edges and fill as the line itself, so readings inside it are dropped."""
    l, t, r, b = frame
    d = a.sum(axis=2) < 300
    edges = []
    for y in range(t + 1, min(b, t + 200)):
        for s, e in runs_of(d[y, l:r + 1]):
            if e - s >= 100 and s <= 15:
                edges.append((y, l + s, l + e))
    for i, (y1, s1, e1) in enumerate(edges):
        for y2, s2, e2 in edges[i + 1:]:
            if y2 - y1 >= 10 and abs(s1 - s2) <= 2 and abs(e1 - e2) <= 2 and d[y1:y2 + 1, s1].mean() > 0.9:
                return (s1, y1, e1, y2)
    return None


def find_band(col_rgb, col_alpha, col_resid, top, bottom):
    """The mean line in one pixel column: (centre row, fill top, fill bottom, clipped) or None.
    The line is a colour fill at least 4 px thick between two dark edges. From each end of the fill, up to
    10 px of anti-aliased blend may come before the dark edge; the edge's full dark run is the line's outer
    boundary and the centre is midway between the outer boundaries (where the line is steep the column cuts
    it obliquely; the midpoint still lies on the centre line of a straight stretch). At the zero line the
    frame clips the lower edge (clipped=True; the caller places the centre)."""
    fill = (col_alpha > 0.85) & (col_resid < 40)
    sums = col_rgb.sum(axis=1)
    dark = sums < 120
    background = sums >= 540   # white or grid line

    def edge(start, step, stop):
        y, k = start, 0
        while y != stop and not dark[y] and not background[y] and not fill[y] and k < 10:
            y, k = y + step, k + 1
        if y == stop or not dark[y]:
            return None
        while y + step != stop and dark[y + step]:
            y += step
        return y

    best = None
    for s, e in runs_of(fill):
        if e - s + 1 < 4 or s <= top:
            continue
        clipped = e >= bottom - 2
        ot = edge(s - 1, -1, top)
        ob = None if clipped else edge(e + 1, 1, bottom)
        if ot is None or (ob is None and not clipped):
            continue
        if best is None or e - s > best[2] - best[1]:
            best = (None if clipped else (ot + ob) / 2, s, e, clipped)
    return best


def read_panel(img, a, frame, colour, run):
    """Mean line by hour and member end values for one accumulated panel."""
    import numpy as np
    l, t, r, b = frame
    y_ax, x_ax = read_y_axis(img, a, frame), read_x_axis(img, a, frame, run)
    sub = a[:, :, :].astype(float)
    alpha, resid = tint(sub, colour)
    first, last = math.ceil(x_ax["first_h"]), math.floor(x_ax["last_h"])
    found = {}
    leg = find_legend(a, frame)
    for h in range(first, last + 1):
        x = int(round((h - x_ax["a"]) / x_ax["k"]))
        x = min(max(x, l + 2), r - 2)
        top = leg[3] if leg and leg[0] - 2 <= x <= leg[2] + 2 else t  # below the legend box only
        band = find_band(sub[:, x], alpha[:, x], resid[:, x], top, b)
        if band:
            found[h] = (x, band)
    full = [bd[2] - bd[1] + 1 for _, bd in found.values() if not bd[3]]
    # the legend's "RRFS Mean" sample is the same line, drawn whole: its fill width stands in when the line
    # never leaves the zero line (a dry chart; Dec 16: plotted 8-9 px, sample 9 px on ten charts checked)
    swatch = []
    if leg:
        for x in range(leg[0] + 2, leg[2] - 1):
            fill = (alpha[leg[1] + 1:leg[3], x] > 0.85) & (resid[leg[1] + 1:leg[3], x] < 40)
            swatch += [e - s + 1 for s, e in runs_of(fill) if e - s + 1 >= 4]
    return {"y": y_ax, "x": x_ax, "found": found, "legend": leg, "fill_px": (float(np.median(full)) if full else None),
            "legend_fill_px": (float(np.median(swatch)) if swatch else None),
            "alpha": alpha, "resid": resid, "chroma": max(colour) - min(colour), "first_h": first, "last_h": last}


def value_at(y_ax, row):
    return y_ax["a"] + y_ax["k"] * row


def mean_rows(panel, fill_px, width_note=""):
    """{hour: (row, value, note)} from a read panel; clipped columns use fill_px (None -> left out)."""
    out, b = {}, None
    for h, (x, (centre, s, e, clipped)) in sorted(panel["found"].items()):
        note = ""
        if not clipped and fill_px and e - s + 1 > 1.5 * fill_px:
            note = "steep"   # the column cuts a steep stretch obliquely; not used by the self-check
        if clipped:
            if not fill_px:
                continue
            # the fill sits inside the edges symmetrically: centre is half the full fill below its top
            centre = s + (fill_px - 1) / 2
            note = "clipped" + (f"; {width_note}" if width_note else "")
        out[h] = (round(centre * 2) / 2, value_at(panel["y"], round(centre * 2) / 2), note)
    return out


def member_ends(a, panel, frame):
    """Visible member lines at the chart's end: list of (row, value), top to bottom, mean band excluded.
    A pixel must have the line's own colour, not just its darkness: on charts with wide axis labels the grey "Y" of the
    logo's UNIVERSITY reaches the last columns and passed as a water member ending at 2.644" (8 charts, Dec 18-21 2026,
    snowier ones, all wrongly unverified). Grey has no colour (max - min of RGB ~0); a line drawn at strength alpha
    has alpha times its full colour's."""
    l, t, r, b = frame
    x = r - 3
    alpha, resid = panel["alpha"][:, x], panel["resid"][:, x]
    band = find_band(a[:, x].astype(float), alpha, resid, t, b)
    excl = set()
    if band:
        _, s, e, _ = band
        excl = set(range(s - 6, e + 7))
    tinted = [(t < y < b) and y not in excl and alpha[y] > 0.3 and resid[y] < 45 for y in range(a.shape[0])]
    colour = a[:, x].max(axis=1) - a[:, x].min(axis=1)
    tinted = [v and colour[y] >= 0.5 * alpha[y] * panel["chroma"] for y, v in enumerate(tinted)]
    out = []
    for s, e in runs_of(tinted):
        w = sum(alpha[y] for y in range(s, e + 1))
        row = sum(y * alpha[y] for y in range(s, e + 1)) / w
        out.append((round(row * 2) / 2, value_at(panel["y"], round(row * 2) / 2)))
    return out


def read_title(img, frames):
    top = min(f[1] for f in frames)
    # OCR at 2x, not the usual 4x: at 4x tesseract splits a "7" after a digit into "/7" (A-Basin's "39.679N" read
    # "39.6/79N" on all 10 Utah plumes, Dec 12-18 2026; at 5x and 6x Targhee's and Jackson's titles too). At 2x
    # all 188 plume titles on hand (90 Utah, 98 RRFS) read whole, the same as at 4x wherever 4x read (Dec 18 2026).
    txt = ocr_text(img.crop((0, 0, img.width, top - 38)), 6, scale=2)
    m = re.search(r"Initialized (\d{2})(\d{2}) UTC (\d{1,2}) ([A-Z][a-z]{2}) (\d{4})", txt)
    n = re.search(r"\((\d+) Members?\)", txt)
    p = re.search(r"Guidance for (\d+\.\d+)N (-?\d+\.\d+)W", txt)
    if not (m and n and p and m.group(4) in MONTHS):
        raise Refused(f"title not understood: {txt[:160]!r}")
    run = dt.datetime(int(m.group(5)), MONTHS[m.group(4)], int(m.group(3)), int(m.group(1)), int(m.group(2)))
    lon = float(p.group(2))
    return {"run": run, "members": int(n.group(1)), "lat": float(p.group(1)), "lon": lon if lon < 0 else -lon,
            "text": txt}


SAME_POINT_KM = 0.5  # the title prints 3 decimals (~0.1 km); one 3 km grid step is far more than this
MAX_POINT_KM = 5.0  # the title's grid point must be this close to the site (our sites are >10 km apart)


def line_width(own, other, legend):
    """(width px, note) for a panel's clipped columns: its own clear columns, else the other panel's, else its
    legend sample. A width more than a pixel wider than the legend sample, own or borrowed, was measured on a steep
    stretch that the column cuts obliquely (a run ending as heavy snow starts): the legend sample is used instead
    (review of PR 24; the borrowed case from its final review, Dec 16)."""
    width = own or other
    if legend and (not width or width > legend + 1):
        return legend, "line width from the legend"
    return width, ""


def read_plume(path, run, code, site_ll):
    """Everything part B reads from one picture, or raises Refused with the reason."""
    import numpy as np
    from PIL import Image
    try:
        img = Image.open(path)
        img.load()
        img = img.convert("RGB")
    except (OSError, SyntaxError, ValueError) as e:  # empty, truncated, or not an image (e.g. an error page)
        raise Refused(f"not a readable picture: {type(e).__name__}: {e}") from None
    a = np.asarray(img).astype(int)
    frames = find_frames(a)
    if len(frames) != 6:
        raise Refused(f"layout: {len(frames)} panel frames, expected 6")
    rows_y = sorted({f[1] // 50 for f in frames})
    if len(rows_y) != 3 or any(sum(f[1] // 50 == ry for f in frames) != 2 for ry in rows_y):
        raise Refused("layout: frames are not 3 rows of 2")
    pf, sf = frames[0], frames[1]
    for f, want in ((pf, "accumulated precipitation"), (sf, "accumulated snow")):
        w3 = (f[2] - f[0]) // 5  # the centred title only; the logo and specks near it stay out
        words = ocr_text(img.crop((f[0] + w3, f[1] - 38, f[2] - w3, f[1] - 2)), 7).lower().split()
        got = " ".join(w for w in words if w.isalpha())  # drops specks OCR finds near the logo
        if got != want:
            raise Refused(f"layout: panel title {got!r}, expected {want!r}")
    title = read_title(img, frames)
    if title["run"] != run:
        raise Refused(f"title run {title['run']:%Y%m%d%H} does not match the file's run {run:%Y%m%d%H}")
    # the site code in the title is not checked by text (OCR read CO070 as CO0/0 at the old 4x scale); its grid point is
    km = haversine(site_ll[0], site_ll[1], title["lat"], title["lon"])
    if km > MAX_POINT_KM:
        raise Refused(f"title point {title['lat']}N {title['lon']}W is {km:.1f} km from {code}")
    water = read_panel(img, a, pf, (128, 0, 0), run)
    snow = read_panel(img, a, sf, (0, 0, 255), run)
    out = {"title": title, "panels": {}}
    for var, p, f, q in (("apcp", water, pf, snow), ("snow_utah", snow, sf, water)):
        # line width for clipped columns: this panel's unclipped columns, else the other panel's, else this
        # panel's legend sample; with none of them the clipped hours are left out (logged `missing`)
        fill_px, width_note = line_width(p["fill_px"], q["fill_px"], p["legend_fill_px"])
        means = mean_rows(p, fill_px, width_note)
        res = -p["y"]["k"]  # inches per pixel: the reader's resolution on this axis
        below = sorted(h for h, v in means.items() if v[1] < -res)
        for h in below:  # an accumulation cannot be below zero: such an hour is not stored, and fails the chart
            del means[h]
        out["panels"][var] = {"mean": means, "below_zero": below, "ends": member_ends(a, p, f),
                              "last_h": p["last_h"], "first_h": p["first_h"],
                              "in_per_px": -p["y"]["k"], "y_labels": p["y"]["labels"],
                              "missing": [h for h in range(p["first_h"], p["last_h"] + 1) if h not in means],
                              "dry": bool(means) and all("clipped" in v[2] for v in means.values())}
    return out


def self_check(reading, a_rows, run_utc, code, tol_px=TOL_PX):
    """(verified, reason). Compares the picture's mean water and visible member ends with part A."""
    pw = reading["panels"]["apcp"]
    tol = tol_px * pw["in_per_px"]
    for var, p in reading["panels"].items():
        if p.get("below_zero"):
            return False, f"{var} mean read below zero at hours {p['below_zero']} (not stored)"
    n_title = reading["title"]["members"]
    key = f"{code}-plume" if any(r["site"] == f"{code}-plume" for r in a_rows) else code
    mine = [r for r in a_rows if r["run_utc"] == run_utc and r["part"] == "A" and r["site"] == key and r["var"] == "apcp"]
    members = sorted({r["member"] for r in mine})
    if not mine:
        return False, "part A has no data for this run"
    km = haversine(float(mine[0]["point_lat"]), float(mine[0]["point_lon"]),
                   reading["title"]["lat"], reading["title"]["lon"])
    if km > SAME_POINT_KM:
        return False, (f"the picture's grid point is {km:.1f} km from part A's ({key}); "
                       "add it to rrfs_plume_points in plumes.json")
    if len(members) != n_title:
        return False, f"part A has {len(members)} members, the picture {n_title}"
    by = {(r["member"], int(r["lead_h"])): float(r["value_in"]) for r in mine}
    compared, worst = 0, 0.0
    for h, (_, v, _) in sorted(pw["mean"].items()):
        vals = [by.get((m, h)) for m in members]
        if h == 0 or "steep" in pw["mean"][h][2] or any(x is None for x in vals):
            continue
        d = abs(v - sum(vals) / len(vals))
        worst = max(worst, d)
        compared += 1
        if d > tol:
            return False, f"mean water at f{h:03d}: picture {v:.3f} vs NOAA {sum(vals) / len(vals):.3f} (tolerance {tol:.4f})"
    if compared < 3:
        return False, f"only {compared} hours comparable with part A"
    last = pw["last_h"]
    ends = [by.get((m, last)) for m in members]
    if any(x is None for x in ends):
        return False, f"part A lacks f{last:03d} for some member"
    for _, v in pw["ends"]:
        d = min(abs(v - x) for x in ends)
        if d > tol:
            return False, f"visible member ending {v:.3f} matches no NOAA member (nearest off {d:.3f})"
    return True, f"{compared} hours, worst {worst:.4f} in, tolerance {tol:.4f} in ({tol_px} px)"


def plume_rows(reading, run, code, site_ll, verified, reason):
    t = reading["title"]
    km = haversine(site_ll[0], site_ll[1], t["lat"], t["lon"])
    base = {"run_utc": f"{run:%Y%m%d%H}", "site": code, "part": "B", "point_lat": f"{t['lat']:.3f}",
            "point_lon": f"{t['lon']:.3f}", "point_km": f"{km:.2f}", "file_units": "px"}
    status = "verified" if verified else "unverified"
    rows = []
    for var, p in reading["panels"].items():
        def row(member, h, value, px, st, note):
            return {**base, "member": member, "var": var, "lead_h": str(h),
                    "valid_utc": f"{run + dt.timedelta(hours=h):%Y-%m-%dT%HZ}",
                    "value_in": "" if value is None else f"{value:.4f}", "file_value": "" if px is None else f"{px:g}",
                    "status": st, "note": note}
        for h, (px, v, note) in sorted(p["mean"].items()):
            rows.append(row("mean", h, v, px, status, "; ".join(x for x in (note, "" if verified else reason) if x)))
        for k, (px, v) in enumerate(p["ends"], 1):
            rows.append(row(f"vis{k}", p["last_h"], v, px, status, "" if verified else reason))
        for k in range(1, max(0, t["members"] - len(p["ends"])) + 1):  # numbered so every row key is unique
            rows.append(row(f"hidden{k}", p["last_h"], None, None, "not_recoverable",
                            "member line not visible at the chart's end (under the mean line or on another member)"))
    return rows


def haversine(la1, lo1, la2, lo2):
    p1, p2 = math.radians(la1), math.radians(la2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2)
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def shrink_png(src, dst):
    from PIL import Image
    im = Image.open(src).convert("RGB").quantize(colors=64)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, optimize=True)


# ================================================================ store
class Store:
    """rrfs/<YYYYMMDD>.csv and -log.csv under the archive checkout. Only rrfs/ is ever written."""

    def __init__(self, out):
        self.root = pathlib.Path(out) / "rrfs"
        self.cache = {}
        self.touched = set()  # units written by this process: (run_utc, part, site or "*"), for publish

    def _load(self, day):
        if day not in self.cache:
            rows, log = [], []
            p, q = self.root / f"{day}.csv", self.root / f"{day}-log.csv"
            if p.exists():
                rows = list(csv.DictReader(io.StringIO(p.read_text())))
            if q.exists():
                log = list(csv.DictReader(io.StringIO(q.read_text())))
            self.cache[day] = (rows, log)
        return self.cache[day]

    def rows(self, run_utc):
        return [r for r in self._load(run_utc[:8])[0] if r["run_utc"] == run_utc]

    def log(self, run_utc):
        return [r for r in self._load(run_utc[:8])[1] if r["run_utc"] == run_utc]

    def a_done(self, run_utc):
        return any(r["part"] == "A" and r["status"] == "done" for r in self.log(run_utc))

    def h_done(self, run_utc):
        return any(r["part"] == "H" and r["status"] == "done" for r in self.log(run_utc))

    def b_done(self, run_utc, code):
        return any(r["part"] == "B" and r["site"] == code and r["status"] != "absent" for r in self.log(run_utc))

    def b_absent(self, run_utc, code):
        return any(r["part"] == "B" and r["site"] == code and r["status"] == "absent" for r in self.log(run_utc))

    def put(self, run_utc, part, site, rows, logs, keep_status=()):
        """Replace this run's rows for the part (and site, for B) and its log lines (except those whose status
        is in keep_status), add the new log lines, write the day."""
        self.touched.add((run_utc, part, "*" if site is None else site))
        day = run_utc[:8]
        old_rows, old_log = self._load(day)
        keep = [r for r in old_rows if not (r["run_utc"] == run_utc and r["part"] == part
                                            and (site is None or r["site"] == site))]
        keep_log = [r for r in old_log if r["status"] in keep_status or not (
            r["run_utc"] == run_utc and r["part"] == part and (site is None or r["site"] == site))]
        new = keep + rows
        new.sort(key=lambda r: (r["run_utc"], r["site"], r["part"], r["var"], r["member"], int(r["lead_h"])))
        new_log = keep_log + [{"run_utc": run_utc, "site": s, "part": part, "status": st, "detail": d}
                              for s, st, d in logs]
        new_log.sort(key=lambda r: (r["run_utc"], r["part"], r["site"]))
        self.cache[day] = (new, new_log)
        self.root.mkdir(parents=True, exist_ok=True)
        for name, cols, data in ((f"{day}.csv", COLUMNS, new), (f"{day}-log.csv", LOG_COLUMNS, new_log)):
            buf = io.StringIO()
            w = csv.DictWriter(buf, cols, lineterminator="\n")
            w.writeheader()
            w.writerows(data)
            (self.root / name).write_text(buf.getvalue())

    def write_readme(self):
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "README.md").write_text(
            "# RRFS save (generated)\n\nWritten by `.github/workflows/rrfs_save.yml` with `pipeline/rrfs_save.py` "
            "on main; the row format,\nthe window rule and the self-check tolerance are in that script's header. "
            "Never pruned.\n`<YYYYMMDD>.csv`: NOAA RRFS control and member run totals (part A) and the Utah plume "
            "read by pixel\n(part B) for runs starting that UTC day, and HRRR run totals (part H, Dec 16 2026, "
            "for the scorecard's\nHRRR rows); `<YYYYMMDD>-log.csv`: members found, gaps, downloads, refusals.\n"
            "Site `<CODE>-plume` is the point the Utah plume is drawn for, `<CODE>-resort` the resort itself, each only\n"
            "where it differs from `<CODE>` (`-resort` in runs from Dec 22 2026, earlier ones only where filled in later).\n"
            "`png/<YYYYMMDD>18/<CODE>.png`: the 18z Utah plume, shrunk to 64 colours. Sources: NOAA RRFS\n"
            "(noaa-rrfs-ops-pds), NOAA HRRR (noaa-hrrr-bdp-pds) and the University of Utah Weather Center.\n")


# ================================================================ driver
def due_runs(now, start=None, end=None):
    """Run starts to consider: [start, end] days (UTC) inclusive, else 4 h to WINDOW_H (10 days) before now."""
    if start:
        d0 = dt.datetime.combine(start, dt.time())
        d1 = dt.datetime.combine(end or now.date(), dt.time(23))
        lo, hi = d0, min(d1, now - dt.timedelta(hours=EARLIEST_H))
    else:
        lo, hi = now - dt.timedelta(hours=WINDOW_H), now - dt.timedelta(hours=EARLIEST_H)
    out, r = [], dt.datetime(lo.year, lo.month, lo.day)
    while r <= hi:
        if r >= lo and r.hour in CYCLES:
            out.append(r)
        r += dt.timedelta(hours=6)
    return out


def save_sites(codes, by, plume_points):
    """The points parts A and H are read at: each site, <CODE>-plume where the Utah plume is drawn elsewhere, and
    <CODE>-resort where flow.json gives the site a fcst_point (header, RESORT POINTS). by: {code: flow.json site}."""
    sites = [{"code": c, "lat": by[c]["lat"], "lon": by[c]["lon"]} for c in codes]
    sites += [{"code": f"{c}-plume", "lat": ll[0], "lon": ll[1]} for c, ll in plume_points.items() if c in codes]
    return sites + [{"code": f"{c}{RESORT}", "lat": by[c]["fcst_point"]["lat"], "lon": by[c]["fcst_point"]["lon"]}
                    for c in codes if by[c].get("fcst_point")]


def required(codes, done):
    """The sites a record must be stored at to count as stored: all of them, but a done run (seen again only by
    --reopen-gaps) is not asked for its resort points, which would fetch the whole run (header, RESORT POINTS)."""
    return [c for c in codes if not (done and c.endswith(RESORT))]


def do_fill(store, part, client, grid, run, decoder=decode, fetch=None):
    """--fill-points for one run's part A or H (header, RESORT POINTS). Returns 'filled' (every record now at every
    site) | 'partial' | 'skipped' (not done, or nothing lacking: no request)."""
    ru = f"{run:%Y%m%d%H}"
    if not (store.a_done(ru) if part == "A" else store.h_done(ru)):
        return "skipped"

    def key(r):
        return r["site"], r["member"], int(r["lead_h"]), r["var"]
    codes = [x["code"] for x in (grid.sites if part == "A" else grid.points)]
    old = {key(r): r for r in store.rows(ru) if r["part"] == part}
    records = {k[1:] for k in old}
    lack = {(c, *k) for k in records for c in codes if (c, *k) not in old}
    if not lack:
        return "skipped"
    req0, b0 = client.requests, client.bytes
    if part == "A":
        rows, why, _ = fetch_run(client, run, grid, [], decoder, only={k[1:] for k in lack})
    else:
        _, detail, raw, _, _ = (fetch or haf.fetch_run)(client, "hrrr", run, grid, leads=sorted({k[2] for k in lack}))
        rows, why = hrrr_rows(raw, run, grid), [detail] if detail else []
    got = {key(r): r for r in rows}
    new = [got[k] for k in sorted(lack & set(got))]
    left = lack - set(got)
    differ = sum(got[k]["value_in"] != old[k]["value_in"] for k in set(got) & set(old))
    text = (f"{len(new)} rows added at {' '.join(sorted({r['site'] for r in new})) or 'no site'}; "
            f"requests={client.requests - req0} MB={(client.bytes - b0) / 1e6:.1f}; {differ} stored values differ from the file now")
    if left:
        text += (f"; still missing: {len(left)} rows at {' '.join(sorted({k[0] for k in left}))}"
                 + (f" ({'; '.join(why)[:300]})" if why else ""))
    store.put(ru, part, None, list(old.values()) + new, [("*", "fill", text)],
              keep_status={r["status"] for r in store.log(ru)})
    return "partial" if left else "filled"


def do_part_a(store, client, grid, run, now, expected, decoder=decode, reopen=False):
    """Fetch what is still missing for one run unless it is done. Returns 'done' | 'waiting' | 'skipped'.
    While the run is younger than FINAL_AGE_H, anything missing is logged `pending` and the next check fetches
    only that; a run first seen (or seen again) past that age is fetched once and what is still missing becomes
    a final `gap`. reopen=True (dispatch input) treats a done run with gaps as open again: its gaps are retried
    once and logged afresh; a done run without gaps is still skipped."""
    ru = f"{run:%Y%m%d%H}"
    was_done = store.a_done(ru)
    if was_done:
        if not (reopen and any(r["part"] == "A" and r["status"] == "gap" for r in store.log(ru))):
            return "skipped"
    final = (now - run).total_seconds() / 3600 >= FINAL_AGE_H
    req0, b0 = client.requests, client.bytes
    old = {(r["site"], r["member"], int(r["lead_h"]), r["var"]): r for r in store.rows(ru) if r["part"] == "A"}
    codes = required([x["code"] for x in grid.sites], was_done)
    # a record counts as stored only if every site has it; otherwise it is fetched again (and replaces nothing
    # that is already stored: new rows are merged by key)
    have = {(m, h, v) for (_, m, h, v) in old if all((c, m, h, v) in old for c in codes)}
    try:
        client.get(file_path(run, "control", stored_leads(run.hour)[0]) + ".idx")
        posted = True
    except NotFound:
        posted = bool(list_members(client, run))
    if not posted and not old:
        if not final:
            return "waiting"
        store.put(ru, "A", None, [], [("*", "gap", "cycle missing: no control .idx and no member folders"),
                                      ("*", "done", "requests=0 MB=0.0 fetches=0")], keep_status=KEPT_LOG)
        return "done"
    rows, gaps, listed = fetch_run(client, run, grid, expected, decoder, have)
    merged = dict(old)
    for r in rows:
        merged.setdefault((r["site"], r["member"], int(r["lead_h"]), r["var"]), r)
    extra = [m for m in listed if m not in expected]
    logs = [("*", "members", f"n={len(listed)} listed besides the control: {' '.join(listed) or 'none'}"
                             + (f"; not in rrfs_members: {' '.join(extra)}" if extra else "")),
            ("*", "fetch", f"requests={client.requests - req0} MB={(client.bytes - b0) / 1e6:.1f}")]
    if not gaps or final:
        fetches = [r for r in store.log(ru) if r["part"] == "A" and r["status"] == "fetch"] + [{"detail": logs[1][2]}]
        req = sum(int(re.search(r"requests=(\d+)", f["detail"]).group(1)) for f in fetches)
        mb = sum(float(re.search(r"MB=([\d.]+)", f["detail"]).group(1)) for f in fetches)
        logs += [("*", "gap", g) for g in gaps]
        logs.append(("*", "done", f"requests={req} MB={mb:.1f} fetches={len(fetches)} "
                                  f"leads={','.join(map(str, stored_leads(run.hour)))}"))
        store.put(ru, "A", None, list(merged.values()), logs, keep_status=KEPT_LOG)
        return "done"
    store.put(ru, "A", None, list(merged.values()), logs + [("*", "pending", g) for g in gaps], keep_status=KEPT_LOG)
    return "waiting"


def hrrr_rows(raw, run, grid):
    """hrrr_archive_fetch.fetch_run's nearest-cell rows [run, point, lead, valid, apcp_mm, asnow_mm] -> part H
    rows; an empty cell (a gap there) gives no row."""
    out = []
    for stamp, code, lead, valid, *vals in raw:
        c = grid.cells[code]
        for var, v in zip(haf.VARS, vals):
            if v == "":
                continue
            out.append({"run_utc": stamp, "site": code, "part": "H", "member": "hrrr", "var": var, "lead_h": lead,
                        "valid_utc": valid, "value_in": f"{float(v) / 25.4:.4f}", "file_value": v, "file_units": "mm",
                        "point_lat": f"{c['lat']:.4f}", "point_lon": f"{c['lon']:.4f}", "point_km": f"{c['km']:.2f}",
                        "status": "ok", "note": ""})
    return out


def do_part_h(store, client, grid, run, now, fetch=None, reopen=False):
    """HRRR for one run (header PART H), with part A's final-age rule. Returns 'done' | 'waiting' | 'skipped'.
    fetch: hrrr_archive_fetch.fetch_run, or a stand-in for tests."""
    if run.hour not in HRRR_LEADS:
        return "skipped"
    ru = f"{run:%Y%m%d%H}"
    was_done = store.h_done(ru)
    if was_done:
        if not (reopen and any(r["part"] == "H" and r["status"] == "gap" for r in store.log(ru))):
            return "skipped"
    fetch = fetch or haf.fetch_run
    final = (now - run).total_seconds() / 3600 >= FINAL_AGE_H
    leads = HRRR_LEADS[run.hour]
    codes = required([p["code"] for p in grid.points], was_done)
    old = {(r["site"], int(r["lead_h"]), r["var"]): r for r in store.rows(ru) if r["part"] == "H"}
    need = [h for h in leads if not all((c, h, v) in old for c in codes for v in haf.VARS)]
    req0, b0 = client.requests, client.bytes
    status, detail, raw, _, _ = fetch(client, "hrrr", run, grid, leads=need)
    merged = dict(old)
    for r in hrrr_rows(raw, run, grid):   # what is already stored is kept, as in part A
        merged.setdefault((r["site"], int(r["lead_h"]), r["var"]), r)
    gaps = []
    for h in leads:
        for v in haf.VARS:
            miss = [c for c in codes if (c, h, v) not in merged]
            if miss:
                gaps.append(f"f{h:02d} {v} missing" + ("" if len(miss) == len(codes) else " at " + " ".join(miss)))
    if not merged and not final:
        return "waiting"   # not posted yet (or nothing readable): nothing written, the next check tries again
    logs = [("*", "fetch", f"requests={client.requests - req0} MB={(client.bytes - b0) / 1e6:.1f}"
                           + (f"; {detail[:300]}" if detail else ""))]
    if not gaps or final:
        fetches = [r for r in store.log(ru) if r["part"] == "H" and r["status"] == "fetch"] + [{"detail": logs[0][2]}]
        req = sum(int(re.search(r"requests=(\d+)", f["detail"]).group(1)) for f in fetches)
        mb = sum(float(re.search(r"MB=([\d.]+)", f["detail"]).group(1)) for f in fetches)
        logs += [("*", "gap", g) for g in gaps]
        logs.append(("*", "done", f"requests={req} MB={mb:.1f} fetches={len(fetches)} leads={','.join(map(str, leads))}"))
        store.put(ru, "H", None, list(merged.values()), logs, keep_status=KEPT_LOG)
        return "done"
    store.put(ru, "H", None, list(merged.values()), logs + [("*", "pending", g) for g in gaps], keep_status=KEPT_LOG)
    return "waiting"


def do_part_b(store, plumes_dir, run, code, site_ll, now, reread=False):
    """Read one picture unless done. Returns 'done' | 'waiting' | 'skipped' | 'absent'."""
    ru = f"{run:%Y%m%d%H}"
    src = pathlib.Path(plumes_dir) / "rrfs" / ru / f"{code}.png"
    if not src.exists():
        return "absent"
    if store.b_done(ru, code):
        # reread (dispatch input): a chart stored `unverified` or `refused` is read again while its picture exists, e.g.
        # after a reader fix; others stay as stored. The new reading replaces the site's part B unit whole.
        if not (reread and any(r["part"] == "B" and r["site"] == code and r["status"] in ("unverified", "refused")
                               for r in store.log(ru))):
            return "skipped"
    if not store.a_done(ru) and (now - run).total_seconds() / 3600 < FINAL_AGE_H:
        return "waiting"   # read once part A is in (or has given up), so the self-check can run
    try:
        reading = read_plume(src, run, code, site_ll)
    except Refused as e:
        store.put(ru, "B", code, [], [(code, "refused", str(e))])
    else:
        ok, reason = self_check(reading, store.rows(ru), ru, code)
        rows = plume_rows(reading, run, code, site_ll, ok, reason)
        dry = [v for v, p in reading["panels"].items() if p["dry"] and p["mean"]]
        logs = [(code, "verified" if ok else "unverified",
                 reason + (f"; dry chart ({', '.join(dry)} mean on the zero line every hour)" if dry else ""))]
        miss = {v: p["missing"] for v, p in reading["panels"].items() if p["missing"]}
        if miss:
            logs.append((code, "missing", "; ".join(f"{v} mean not found at hours {m}" for v, m in miss.items())))
        store.put(ru, "B", code, rows, logs)
    if run.hour == PNG_KEEP_CYCLE:
        try:
            shrink_png(src, store.root / "png" / ru / f"{code}.png")
        except (OSError, SyntaxError, ValueError):
            pass  # an unreadable picture is already logged as refused
    return "done"


def unread_charts(store, read):
    """["<run> <site> <status>: <reason>"] for the (run, site) charts in `read` that are not stored `verified`."""
    return [f"{ru} {c} {r['status']}: {r['detail']}" for ru, c in read for r in store.log(ru)
            if r["part"] == "B" and r["site"] == c and r["status"] in ("unverified", "refused")]


def log_absent(store, plumes_dir, run, codes, now):
    """Once a run is past PICTURE_FINAL_H (no picture can arrive any more), a site with no picture and no part
    B line gets an `absent` line, so "no picture" can be told from "the lane did not run". Needs a plumes
    checkout. An `absent` line never stops a picture from being read (Store.b_done). Returns the codes logged."""
    ru = f"{run:%Y%m%d%H}"
    age = (now - run).total_seconds() / 3600
    if age < PICTURE_FINAL_H or not (pathlib.Path(plumes_dir) / "rrfs").is_dir():
        return []
    out = []
    for c in codes:
        if store.b_done(ru, c) or store.b_absent(ru, c) or (pathlib.Path(plumes_dir) / "rrfs" / ru / f"{c}.png").exists():
            continue
        why = ("no picture on the plumes branch by 96 h after the run (none can arrive later)"
               if age < PICTURE_FINAL_H + 24 else
               "no picture on the plumes branch when first checked; the run is older than the pictures' 4 days, "
               "so one may have come and gone")
        store.put(ru, "B", c, [], [(c, "absent", why)])
        out.append(c)
    return out


def git(d, *args, check=True):
    return subprocess.run(["git", "-C", str(d), *args], check=check, capture_output=True, text=True)


B_RANK = {"verified": 4, "unverified": 3, "refused": 2, "absent": 1}


def unit_rank(part, log, n_rows):
    """How complete one unit is: part A of a run, or part B of a run at one site. Higher wins a merge.
    Part A: row count first (a unit's rows only ever grow), then done over pending. Part B: verified, then
    unverified, refused, absent (review of PR 21, round 3)."""
    st = {r["status"] for r in log}
    if part in ("A", "H"):
        return (n_rows, 2 if "done" in st else 1 if st else 0)
    return (max((B_RANK.get(x, 0) for x in st), default=0), n_rows)


def merge_rrfs(ours, theirs, only=None):
    """Fold the rrfs/ tree `ours` into `theirs` (both directories) unit by unit, for a publish whose rebase
    conflicted: two jobs wrote the same day file. A unit is a run's part A, or a run's part B at one site; its
    rows and log lines move together, from whichever side is more final (ties keep theirs, the published one).
    Units are never mixed, so nothing is duplicated and no row is lost. Other files: ours fills what theirs
    lacks. only: the units this job wrote ((run_utc, part, site or "*"), Store.touched); other units in its
    tree are a stale copy of the branch and are never folded in. Returns the number of units taken from ours."""
    ours, theirs = pathlib.Path(ours), pathlib.Path(theirs)
    taken = 0
    day_file = re.compile(r"(\d{8})(-log)?\.csv")
    for src in sorted(ours.rglob("*")):
        dst = theirs / src.relative_to(ours)
        if src.is_file() and not day_file.fullmatch(src.name) and not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src.read_bytes())
    for day in sorted({day_file.fullmatch(p.name).group(1) for p in ours.glob("*.csv") if day_file.fullmatch(p.name)}):
        o, t = Store(ours.parent), Store(theirs.parent)
        o.root, t.root = ours, theirs
        orows, olog = o._load(day)
        trows, tlog = t._load(day)
        units = {(r["run_utc"], r["part"], r["site"] if r["part"] == "B" else "*") for r in orows + olog}
        for run_utc, part, site in sorted(units if only is None else units & set(only)):
            sel = lambda x: x["run_utc"] == run_utc and x["part"] == part and (part != "B" or x["site"] == site)  # noqa: E731
            if (unit_rank(part, [x for x in olog if sel(x)], sum(map(sel, orows)))
                    > unit_rank(part, [x for x in tlog if sel(x)], sum(map(sel, trows)))):
                trows = [x for x in trows if not sel(x)] + [x for x in orows if sel(x)]
                tlog = [x for x in tlog if not sel(x)] + [x for x in olog if sel(x)]
                taken += 1
        trows.sort(key=lambda r: (r["run_utc"], r["site"], r["part"], r["var"], r["member"], int(r["lead_h"])))
        tlog.sort(key=lambda r: (r["run_utc"], r["part"], r["site"]))
        t.cache[day] = (trows, tlog)
        theirs.mkdir(parents=True, exist_ok=True)
        for name, cols, data in ((f"{day}.csv", COLUMNS, trows), (f"{day}-log.csv", LOG_COLUMNS, tlog)):
            buf = io.StringIO()
            w = csv.DictWriter(buf, cols, lineterminator="\n")
            w.writeheader()
            w.writerows(data)
            (theirs / name).write_text(buf.getvalue())
    return taken


def rrfs_consistent(root):
    """False if a day file holds a duplicate row key or a unit in two states (what a line-by-line git merge of
    two jobs' edits to one unit could leave)."""
    for p in pathlib.Path(root).glob("[0-9]" * 8 + ".csv"):
        st = Store(pathlib.Path(root).parent)
        st.root = pathlib.Path(root)
        rows, log = st._load(p.stem)
        keys = [(r["run_utc"], r["site"], r["part"], r["member"], r["var"], r["lead_h"]) for r in rows]
        if len(keys) != len(set(keys)):
            return False
        states = {}
        for r in log:
            unit = (r["run_utc"], r["part"], r["site"] if r["part"] == "B" else "*")
            if r["status"] in ("done", "pending", "verified", "unverified", "refused", "absent"):
                states.setdefault(unit, []).append(r["status"])
        for unit, sts in states.items():
            if unit[1] in ("A", "H") and ("done" in sts and "pending" in sts or sts.count("done") > 1):
                return False
            if unit[1] == "B" and len(sts) > 1:
                return False
    return True


def publish(out, branch, message, tries=8, touched=None):
    """Commit rrfs/ only and push. keep_runs.yml writes other files of the same branch, and two runs of this
    lane can overlap (a backfill dispatch beside the automatic run). If a rebase conflicts, or succeeds but
    leaves a day file inconsistent (rrfs_consistent), the published branch is taken as it is and this job's
    units are folded in by merge_rrfs, then pushed again."""
    import shutil
    import tempfile
    git(out, "add", "rrfs")
    if git(out, "diff", "--cached", "--quiet", check=False).returncode == 0:
        return False
    git(out, "commit", "-q", "-m", message)
    with tempfile.TemporaryDirectory() as tmp:
        snap = pathlib.Path(tmp) / "rrfs"
        shutil.copytree(pathlib.Path(out) / "rrfs", snap)  # this job's tree, kept for a merge
        for k in range(tries):
            if git(out, "fetch", "-q", "origin", branch, check=False).returncode == 0:
                ok = git(out, "rebase", "-q", f"origin/{branch}", check=False).returncode == 0
                if not ok:
                    git(out, "rebase", "--abort", check=False)
                if not ok or not rrfs_consistent(pathlib.Path(out) / "rrfs"):
                    git(out, "reset", "-q", "--hard", f"origin/{branch}")
                    n = merge_rrfs(snap, pathlib.Path(out) / "rrfs", touched)
                    git(out, "add", "rrfs")
                    if git(out, "diff", "--cached", "--quiet", check=False).returncode == 0:
                        return False  # everything this job had was already published
                    git(out, "commit", "-q", "-m", f"{message} (merged {n} units after a concurrent publish)")
                if git(out, "push", "-q", "origin", f"HEAD:{branch}", check=False).returncode == 0:
                    return True
            time.sleep(3 * (k + 1))
    raise RuntimeError("publish failed after retries")


def run_fill(store, part, client, grid, run):
    """do_fill with its line of output; True if it wrote anything. A failure stores nothing and stops nothing else."""
    b0 = client.bytes
    try:
        st = do_fill(store, part, client, grid, run)
    except Exception as e:
        print(f"::warning::{run:%Y%m%d%H} part {part} fill: {e}")
        return False
    print(f"{run:%Y%m%d%H} part {part} fill {st} MB={(client.bytes - b0) / 1e6:.1f}", flush=True)
    return st != "skipped"


def cmd_run(a):
    pc = json.loads(pathlib.Path(a.plumes_cfg).read_text())
    codes = pc["rrfs_sites"]
    by = {s["code"]: s for s in json.loads(pathlib.Path(a.sites).read_text())["sites"]}
    missing = [c for c in codes if c not in by]
    if missing:
        sys.exit(f"no coordinates in {a.sites} for {missing}")
    sites = save_sites(codes, by, pc.get("rrfs_plume_points", {}))   # no extra download: each record is the whole grid
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) if not a.now else dt.datetime.strptime(a.now, "%Y%m%d%H")
    start = dt.date.fromisoformat(a.start) if a.start else None
    end = dt.date.fromisoformat(a.end) if a.end else None
    store, client, grid = Store(a.out), Client(threads=a.threads, base=BUCKET), Grid(sites)
    hclient, hgrid = Client(threads=a.threads, base=HRRR_BUCKET), haf.Grid([dict(x) for x in sites])   # part H
    store.write_readme()
    t0, since = time.time(), 0
    for run in due_runs(now, start, end):
        if time.time() - t0 > a.max_minutes * 60:
            print("::warning::time budget reached; a rerun resumes")
            break
        if run.hour in HRRR_LEADS:
            hb0 = hclient.bytes
            try:
                sth = do_part_h(store, hclient, hgrid, run, now, reopen=a.reopen_gaps)
            except Exception as e:  # nothing stored for this run; the next check retries it
                print(f"::warning::{run:%Y%m%d%H} part H: {e}")
            else:
                print(f"{run:%Y%m%d%H} part H {sth} MB={(hclient.bytes - hb0) / 1e6:.1f}", flush=True)
                since += sth == "done"
            if a.fill_points:
                since += run_fill(store, "H", hclient, hgrid, run)
        b0 = client.bytes
        try:
            st = do_part_a(store, client, grid, run, now, pc["rrfs_members"], reopen=a.reopen_gaps)
        except Exception as e:  # nothing stored for this run; the next check retries it
            print(f"::warning::{run:%Y%m%d%H} part A: {e}")
            continue
        print(f"{run:%Y%m%d%H} part A {st} MB={(client.bytes - b0) / 1e6:.1f}", flush=True)
        since += st == "done"
        if a.fill_points:
            since += run_fill(store, "A", client, grid, run)
        if a.publish and since >= a.batch:
            publish(a.out, a.branch, f"RRFS save to {run:%Y%m%d%H}", touched=store.touched)
            store.cache = {}  # the publish may have folded in another job's files
            since = 0
    if a.plumes:
        read = []   # (run, site) charts read by this check
        for rdir in sorted((pathlib.Path(a.plumes) / "rrfs").glob("[0-9]" * 10)):
            run = dt.datetime.strptime(rdir.name, "%Y%m%d%H")
            for c in codes:
                try:
                    st = do_part_b(store, a.plumes, run, c, (by[c]["lat"], by[c]["lon"]), now, a.reread_unverified)
                except Exception as e:
                    print(f"::warning::{rdir.name} {c} part B: {e}")
                    continue
                if st == "done":
                    read.append((rdir.name, c))
                if st != "absent":
                    print(f"{rdir.name} {c} part B {st}", flush=True)
        bad = unread_charts(store, read)
        if bad:   # shown on the run's page; the alarm that fails is check_freshness.py's "Utah charts" check
            print(f"::warning::{len(bad)} of {len(read)} Utah charts read now did not verify: {'; '.join(bad[:4])}")
        for run in due_runs(now, start, end):
            gone = log_absent(store, a.plumes, run, codes, now)
            if gone:
                print(f"{run:%Y%m%d%H} part B absent: {' '.join(gone)}", flush=True)
    print(f"downloaded {client.bytes / 1e6:.1f} MB in {client.requests} requests (RRFS); "
          f"{hclient.bytes / 1e6:.1f} MB in {hclient.requests} requests (HRRR, part H)")
    if a.publish:
        publish(a.out, a.branch, f"RRFS save {dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%MZ}", touched=store.touched)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--sites", required=True)
    r.add_argument("--plumes-cfg", required=True)
    r.add_argument("--plumes", default="")
    r.add_argument("--from", dest="start", default="")
    r.add_argument("--to", dest="end", default="")
    r.add_argument("--now", default="", help="YYYYMMDDHH, for tests")
    r.add_argument("--threads", type=int, default=4)
    r.add_argument("--batch", type=int, default=8, help="publish every this many runs (backfill)")
    r.add_argument("--max-minutes", type=float, default=300)
    r.add_argument("--branch", default="")
    r.add_argument("--publish", action="store_true")
    r.add_argument("--reopen-gaps", action="store_true", help="retry part A gaps of done runs in the range once")
    r.add_argument("--reread-unverified", action="store_true",
                   help="read again every chart stored unverified or refused whose picture is still on the plumes branch")
    r.add_argument("--fill-points", action="store_true",
                   help="with --from: add the rows of a site that done runs in the range lack (header, RESORT POINTS)")
    a = ap.parse_args(argv)
    if a.fill_points and not a.start:
        ap.error("--fill-points needs --from: it downloads every done run in the range that lacks a site")
    if a.publish and not a.branch:
        ap.error("--publish needs --branch")
    cmd_run(a)


if __name__ == "__main__":
    main()
