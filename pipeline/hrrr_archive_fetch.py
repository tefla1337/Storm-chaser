#!/usr/bin/env python3
"""One-off pull of archived short-range model forecasts (HRRR; RRFS where it exists) at the project's gauges,
the Alta-Collins stake and ten resorts, for the short-range backtest (research/PLAN.md section 6).

Moves forecast numbers only: no observations are read, nothing is compared with what fell, nothing is scored.

  fetch  --source hrrr|rrfs_retro|rrfs_ops --season 2023-24 [--days A/B or D1,D2,...] --data DIR --points P
  size   --source S --days D1,D2,...      (reads .idx files only; prints the bytes a run-day would cost)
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
Cycles read: 00z and 12z only.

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
so that every 24 h window below can be built, plus f24 and f48 (whole-run days 1 and 2 by UTC day; the 12z
run's f24 is 12Z to 12Z starting at the run itself).

OBSERVATION CLOCKS (the end E of the observed 24 h; a later scorer matches these, research/PLAN.md section 1)
    SNOTEL calendar day S       08Z S   -> 08Z S+1   (midnight PST all year; backtest/obs/snotel_meta.json)
    Alta-Collins stake row S    11Z S   -> 11Z S+1   (04:00 MST; pipeline/blend_score.py day_end)
    resort report morning M     5 am Mountain local: 12Z M-1 -> 12Z M in standard time, 11Z -> 11Z in
                                daylight time (research-data stakes/README.md: a date is the report morning;
                                the 5 am clock is pipeline/obs.json 'reports', unconfirmed at some resorts)
SHORT AND LONG FORECAST (PLAN 6(a) "day 1 and day 2" and 6(e) "day 1 against day 2"), for an observed window
ending at E = hour hE (8, 11 or 12) on date dE:
    short = the 00z run of dE-1, leads hE  to 24+hE  (window starts 8-12 h after the run; the evening run)
    long  = the 12z run of dE-2, leads 12+hE to 36+hE (window starts 20-24 h after the run; the morning run
            the day before)
    e.g. SNOTEL day S: short = 00z run of S, f08-f32; long = 12z run of S-1, f20-f44.
         Collins row S: short = 00z run of S, f11-f35; long = 12z run of S-1, f23-f47.
         Resort morning M (standard time): short = 00z run of M-1, f12-f36; long = 12z run of M-2, f24-f48.
Note: "short" is not wholly inside the first 24 h (it ends at 32-36 h); it is the next-day forecast a scan
reads the evening before. "long" is the same day forecast a day and a half earlier.

HEADER CHECKS (every message, before a value is used): the .idx line names the run (d=YYYYMMDDHH), the
variable, level "surface" and the period 0-N for this file's lead N; the GRIB message has analysis time = run,
step units hours, steps 0..N, product template 4.8, discipline/category/number 0/1/8 (APCP) or 0/1/29 (ASNOW),
first surface type 1 (ground), APCP units kg m**-2, and the grid the points were located on (Nx, Ny, first
point). A message failing any check is a logged gap for that variable and lead.
GAPS: a missing .idx or GRIB file, a missing record or a failed header is logged (run, lead, variable, why)
and gives an empty cell; never a zero or a guess. A run with nothing stored is a "gap"; one with some cells
missing is "partial". Network errors that outlast the retries leave the run unstored, so a rerun retries it.
DUPLICATES: a record the .idx lists more than once is read in every copy (blend_archive_fetch.resolve_
duplicates): byte-identical copies -> the first (rule=identical); copies that differ -> the single copy that
passes the header checks (rule=header); otherwise a logged gap. The rule used is logged for the run.

GRID POINTS: the nearest cell centre (great circle) to each point's own coordinates, on the grid of the
first message read; stored once per source in <dir>/points-<source>.csv with the cell (row j, column i), its
lat/lon, its distance, the model terrain height there (HGT surface, read once per source from one file of
the first run fetched) and that height minus the point's own height. A later message on a different grid
stops the run (not stored).

ROW FORMAT  <dir>/<label>.csv; dir = hrrr/ for HRRR, rrfs_det/ for RRFS; label = the season (hrrr) or
retro-2024 / ops-2026-27 (rrfs)
    run_utc    YYYYMMDDHH, start of the run
    point      code from research/hrrr_points.json (SNOTEL triplet, CLN-STAKE, R-<resort>)
    lead_h     hours after the run; the values are run totals over 0..lead_h
    valid_utc  run + lead_h, YYYY-MM-DDTHHZ
    apcp_mm    run-total water, mm (2 decimals); empty if missing (logged)
    asnow_mm   run-total model snowfall, mm of snow depth (1 decimal; the file's m x 1000); empty if missing
Also <label>-log.csv (run_utc, status, detail: gaps, partial cells, duplicate rules) and <label>-stats.json
(requests, bytes, seconds, runs stored). GRIB is never written to disk.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import io
import json
import math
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
HOURS = {0: (8, 11, 12, 24, 32, 35, 36, 48), 12: (20, 23, 24, 44, 47, 48)}
VARS = {  # var: (idx name, (discipline, category, number), units pygrib reports or None, scale to stored unit, decimals)
    "apcp": ("APCP", (0, 1, 8), "kg m**-2", 1.0, 2),
    "asnow": ("ASNOW", (0, 1, 29), None, 1000.0, 1),
}
NEG_TOL = {"apcp": 0.1, "asnow": 0.5}  # mm; see the header, WHAT IS READ
COLUMNS = ["run_utc", "point", "lead_h", "valid_utc", "apcp_mm", "asnow_mm"]
LOG_COLUMNS = ["run_utc", "status", "detail"]
POINT_COLUMNS = ["point", "kind", "name", "lat", "lon", "elev_m", "cell_j", "cell_i", "cell_lat", "cell_lon",
                 "km", "model_hgt_m", "hgt_minus_elev_m", "hgt_read_from"]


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
    """(run datetime UTC naive, start lead, end lead) of the short or long forecast for an observed 24 h
    window ending at end_utc (header, SHORT AND LONG FORECAST)."""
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
def season_runs(source, season, days=None, today=None):
    """Runs (naive UTC datetimes, 00z and 12z) of a season label, optionally limited to the given dates."""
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
            for c in (0, 12):
                run = dt.datetime(d.year, d.month, d.day, c)
                if run >= cfg["first_run"]:
                    out.append(run)
        d += dt.timedelta(days=1)
    return out


def label(source, season):
    return {"hrrr": season, "rrfs_retro": "retro-2024", "rrfs_ops": f"ops-{season}"}[source]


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


def select_records(recs, run, lead):
    """{var: [record, copies...]} for the two run totals in one file's .idx, and {var: why} for those missing.
    A record must name this run, level surface and the period 0-lead."""
    stamp = f"{run:%Y%m%d%H}"
    found, missing = {}, {}
    for var, (name, *_rest) in VARS.items():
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
    """{code: {"j", "i", "lat", "lon", "km"}}: the cell centre nearest each point (great circle)."""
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
                          "lon": round(float(lons[j, i]), 5), "km": round(km, 3)}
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


def decode(msg, run, lead, var, grid):
    """{point: value in the file's units} from one message, after the header checks and the grid check."""
    import numpy as np
    g, h = grib_message(msg)
    check_header(h, run, lead, var)
    cells = grid.check(h, g.latlons)
    v = g.values
    return {c: (None if np.ma.is_masked(v[p["j"], p["i"]]) else float(v[p["j"], p["i"]])) for c, p in cells.items()}


def decode_hgt(msg, grid):
    """{point: model terrain height, m} from an HGT surface message (orography: 0/3/5, m)."""
    import numpy as np
    g, h = grib_message(msg)
    if (h["discipline"], h["parameterCategory"], h["parameterNumber"]) != (0, 3, 5) or h["units"] != "m":
        raise ValueError(f"HGT message is {(h['discipline'], h['parameterCategory'], h['parameterNumber'])} {h['units']}")
    if h["typeOfFirstFixedSurface"] not in (1, "sfc"):
        raise ValueError("HGT message is not at the surface")
    cells = grid.check(h, g.latlons)
    v = g.values
    return {c: float(v[p["j"], p["i"]]) for c, p in cells.items()}


# ---------------------------------------------------------------- one run
def fetch_run(client, source, run, grid, decoder=decode, want_hgt=False, hgt_decoder=decode_hgt):
    """(status, detail, rows, hgt). status ok | partial | gap. rows: [run_utc, point, lead, valid, apcp, asnow].
    hgt: {point: m} if want_hgt and it could be read, else None. Raises GridChanged or network RuntimeError
    (run not stored)."""
    leads = HOURS[run.hour]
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
        found, missing = select_records(idx[h], run, h)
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
    rows = []
    stamp = f"{run:%Y%m%d%H}"
    for h in leads:
        if not any((h, v) in vals for v in VARS):
            continue
        valid = (run + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%HZ")
        for p in grid.points:
            c = p["code"]
            cell = []
            for var, (_, _, _, scale, nd) in VARS.items():
                x = vals.get((h, var), {}).get(c)
                cell.append("" if x is None else f"{x * scale:.{nd}f}")
            rows.append([stamp, c, str(h), valid, *cell])
    if not vals:
        status = "gap"
    elif cell_gaps:
        status = "partial"
    else:
        status = "ok"
    detail = "; ".join(sorted(cell_gaps, key=lambda s: (int(s[1:3]), s)) + notes)
    return status, detail, rows, hgt


# ---------------------------------------------------------------- files
class Store:
    def __init__(self, data_dir, source, season):
        cfg = SOURCES[source]
        self.dir = pathlib.Path(data_dir).resolve() / cfg["dir"]
        self.source, self.label = source, label(source, season)
        self.csv = self.dir / f"{self.label}.csv"
        self.log = self.dir / f"{self.label}-log.csv"
        self.stats_path = self.dir / f"{self.label}-stats.json"
        self.points_path = self.dir / f"points-{source}.csv"
        self.rows, self.logrows = {}, {}
        if self.csv.exists():
            for r in csv.reader(io.StringIO(self.csv.read_text())):
                if r and r[0] != "run_utc":
                    self.rows.setdefault(r[0], []).append(r)
        if self.log.exists():
            for r in csv.DictReader(io.StringIO(self.log.read_text())):
                self.logrows[r["run_utc"]] = r
        self.stats = json.loads(self.stats_path.read_text()) if self.stats_path.exists() else {
            "source": source, "label": self.label, "requests": 0, "bytes": 0, "seconds": 0, "runs": []}

    def done(self):
        """Runs already settled: stored (any status) or logged as a gap. A rerun never fetches them again."""
        return set(self.rows) | {k for k, r in self.logrows.items() if r["status"] == "gap"}

    def add(self, run, status, detail, rows):
        key = f"{run:%Y%m%d%H}"
        self.rows.pop(key, None)
        if rows:
            self.rows[key] = rows
        self.logrows.pop(key, None)
        if status != "ok" or detail:
            self.logrows[key] = {"run_utc": key, "status": status, "detail": detail}

    def write(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(COLUMNS)
        for k in sorted(self.rows):
            w.writerows(self.rows[k])
        self.csv.write_text(buf.getvalue())
        buf = io.StringIO()
        w = csv.DictWriter(buf, LOG_COLUMNS, lineterminator="\n")
        w.writeheader()
        for k in sorted(self.logrows):
            w.writerow(self.logrows[k])
        self.log.write_text(buf.getvalue())
        self.stats["runs_stored"] = len(self.rows)
        for s in ("gap", "partial"):
            self.stats[f"{s}_runs"] = sum(r["status"] == s for r in self.logrows.values())
        self.stats_path.write_text(json.dumps(self.stats, indent=1) + "\n")
        return [self.csv, self.log, self.stats_path]


def read_points_file(path):
    """(grid key, cells, have_hgt) from an existing points-<source>.csv, or (None, {}, False)."""
    if not path.exists():
        return None, {}, False
    text = path.read_text().splitlines()
    key = json.loads(text[0].split("grid=", 1)[1])
    cells, hgt = {}, True
    for r in csv.DictReader(io.StringIO("\n".join(text[1:]))):
        cells[r["point"]] = {"j": int(r["cell_j"]), "i": int(r["cell_i"]), "lat": float(r["cell_lat"]),
                             "lon": float(r["cell_lon"]), "km": float(r["km"])}
        hgt = hgt and r["model_hgt_m"] != ""
    return tuple(key), cells, hgt


def write_points_file(path, source, points, grid, hgt):
    lines = [f"# {source} nearest cells; grid={json.dumps(list(grid.key))}"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(POINT_COLUMNS)
    for p in points:
        c = grid.cells[p["code"]]
        mh = hgt["values"].get(p["code"]) if hgt else None
        w.writerow([p["code"], p["kind"], p["name"], p["lat"], p["lon"], p["elev_m"], c["j"], c["i"], c["lat"],
                    c["lon"], f"{c['km']:.3f}", "" if mh is None else f"{mh:.1f}",
                    "" if mh is None else f"{mh - p['elev_m']:.1f}", hgt["file"] if hgt else ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(lines[0] + "\n" + buf.getvalue())
    return path


# ---------------------------------------------------------------- commands
def cmd_fetch(a, client=None, decoder=decode, hgt_decoder=decode_hgt):
    points = json.loads(pathlib.Path(a.points).read_text())["points"]
    store = Store(a.data, a.source, a.season)
    key, cells, have_hgt = read_points_file(store.points_path)
    if cells and set(cells) != {p["code"] for p in points}:
        sys.exit(f"{store.points_path} lists other points than {a.points}; move it aside to relocate")
    grid = Grid(points, key, cells)
    done = store.done()
    todo = [r for r in season_runs(a.source, a.season, parse_days(a.days)) if f"{r:%Y%m%d%H}" not in done]
    print(f"{a.source} {store.label}: {len(todo)} runs to fetch", flush=True)
    client = client or Client(threads=a.threads, base=SOURCES[a.source]["base"])
    rec = {"run": a.run_id, "started": dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%MZ"), "runs": 0}
    store.stats["runs"].append(rec)
    t0 = start = time.time()
    since, consecutive, errors = 0, 0, []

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

    hgt_now = {"v": None}
    for run in todo:
        if time.time() - start > a.max_minutes * 60:
            print(f"::warning::time budget reached; {a.source} {store.label} is incomplete (rerun resumes)")
            break
        try:
            status, detail, rows, hgt = fetch_run(client, a.source, run, grid, decoder,
                                                  want_hgt=not have_hgt, hgt_decoder=hgt_decoder)
            consecutive = 0
        except Exception as e:  # not stored, so a rerun retries it
            errors.append(f"{run:%Y%m%d%H}: {e}")
            print(f"::warning::{run:%Y%m%d%H}: {e}", flush=True)
            consecutive += 1
            if consecutive >= 5:
                flush(final=True)
                sys.exit("5 runs failed in a row; stopping")
            continue
        if hgt:
            hgt_now["v"], have_hgt = hgt, True
        store.add(run, status, detail, rows)
        rec["runs"] += 1
        since += 1
        print(f"{run:%Y%m%d%H} {status} rows={len(rows)} {detail[:160]} req={client.requests} "
              f"MB={client.bytes / 1e6:.1f}", flush=True)
        if since >= a.batch_runs:
            flush()
            since = 0
    flush(final=True)
    print(f"done: {len(store.rows)} runs stored, {len(errors)} errors", flush=True)
    return store


def cmd_size(a):
    """Bytes one run-day costs (both cycles: the .idx files plus the records), from the .idx files only."""
    client = Client(threads=a.threads, base=SOURCES[a.source]["base"])
    for d in sorted(parse_days(a.days)):
        total, idx_bytes, recs, missing = 0, 0, 0, []
        for c in (0, 12):
            run = dt.datetime(d.year, d.month, d.day, c)
            for h in HOURS[c]:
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
                 "leads, the short/long window definitions, header checks and the gap rule: the script's header.",
                 "Points and their sources: `research/hrrr_points.json`; cells, distances and model terrain:",
                 "`points-<source>.csv` here.", "",
                 "| file | runs stored | partial | gap | requests | GB |", "|---|---|---|---|---|---|"]
        for p in stats:
            s = json.loads(p.read_text())
            lines.append(f"| {s['label']} | {s.get('runs_stored', 0)} | {s.get('partial_runs', 0)} | "
                         f"{s.get('gap_runs', 0)} | {s['requests']} | {s['bytes'] / 1e9:.2f} |")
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
    s.add_argument("--threads", type=int, default=2)
    r = sub.add_parser("readme")
    r.add_argument("--data", required=True)
    r.add_argument("--publish", action="store_true")
    a = ap.parse_args(argv)
    if not 1 <= getattr(a, "threads", 1) <= 4:
        ap.error("--threads must be 1 to 4")
    {"fetch": cmd_fetch, "size": cmd_size, "readme": cmd_readme}[a.cmd](a)


if __name__ == "__main__":
    main()
