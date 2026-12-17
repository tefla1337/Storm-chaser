#!/usr/bin/env python3
"""Short-range scorer: HRRR (and the RRFS description) at the gauges, the Alta-Collins stake and the resorts,
against SNOTEL water, the Collins row and the resorts' own daily snow (research/PLAN.md section 6, "Scorer
design", fixed Dec 16 2026 before any result; that subsection is the definition, this file implements it).

Usage:
    hrrr_score.py coverage <data_dir> <out_dir> [--resorts F1 F2 ...]
        counts only: site-days in and out by reason, storm blocks per comparison, each series' step, the cell
        table. Every table of `score` is also built in memory (to prove it renders) and nothing of it is written.
    hrrr_score.py score <data_dir> <out_dir> --reviewed [--resorts F1 F2 ...] [--private-out DIR]
        writes water.md, snow.md, paired.md and rrfs.md to <out_dir>; with --private-out (a folder outside this
        repository, <data_dir> and <out_dir>) also rrfs_resort_days.md, the RRFS day list at the resorts, which holds private daily rows.

"Design before results": `score` refuses to run without --reviewed (as backtest_score.py and blend_score.py).
`coverage` never sets a forecast beside an observation in what it writes.

<data_dir> is a checkout of the research-data branch:
    hrrr/<season>.csv, <season>-block.csv, points-<season>.csv   (pipeline/hrrr_archive_fetch.py; 2020-21..2025-26)
    hrrr/<season>-18z*.csv, <season>-eve*.csv                      (18z runs; the eve leads of the 00z/12z runs)
    rrfs_det/retro-2024*.csv, ops-2026-27*.csv, points-*.csv
    backtest/obs/snotel_daily.csv, alta_collins_daily.csv        (question 1's gauges; the climo lane's Collins cache)
    blend/core/<season>.csv, *-stats.json                          (the Blend's lead 1 for (b); blend_score.py)
    quicklook/stations.csv                                         (gauge positions for the co-located label)
--resorts: the private resort daily-snow files (private/resort_daily_snow.csv, resort_daily_snow_wy_ut.csv:
resort, date = report morning, snow_in, estimated). Never copied, never printed by row. Without them the resort
tables are left out and the reports say so.

Outputs: nothing in PLAN.md names a folder; by the existing scorers' route (blend/score/ on research-data, pushed by
the session that runs the scorer) they belong on research-data under hrrr-score/ (coverage.md at its top,
results/ for the score files). rrfs_resort_days.md never goes there: it holds full daily rows of the private set.

WHAT IS IMPLEMENTED (names from the design; numbers in the constants below)
  Windows and clocks: hrrr_archive_fetch.obs_end / forecast_window / window_total, unchanged. Three windows (first24,
    short, long), never pooled. SNOTEL day S ends 08Z S+1; Collins row S 11Z S+1 all year; a resort report morning M
    5 am Mountain (12Z standard, 11Z daylight); Alta's resort series (check line) on the Collins clock, its morning M
    = Collins row M-1. A clock-change morning (M and M-1 on different sides of daylight time: 23 h or 25 h) is left
    out at the resorts. Where the end is 11Z first24 is f00-f23 and for (e) it is paired with long's f24-f47
    (LONG_23), labelled 23 h against a 24 h report; long's own table keeps f23-f47.
  Population: ski days (backtest_score.in_ski: Nov 15 to Apr 15) from 2020-12-02, seasons 2020-21..2025-26; at the
    resorts the date is the report morning. Inches = mm / 25.4 (APCP water, ASNOW snow).
  Cells: SNOTEL at its nearest cell (0,0). Collins and the resorts at the block cell whose terrain is nearest H; cells
    whose |terrain - H| is within CELL_TOL_M of the best |terrain - H| count as equal and the one nearest the point
    wins (this reading reproduces the design's table, Highlands included; the other reading, within 50 m of the
    best cell's terrain, picks 0,-1 there). H = the first "N,NNN ft" in the 'measures' of the resort's report in
    pipeline/obs.json (REPORT_SLUG), else the point's elev_m in research/hrrr_points.json. Every Collins and resort
    table is printed at that cell and at the nearest cell. RRFS is read at the same (dj, di); its terrain is printed.
  Tables: per series and window, forecast bins (water: backtest_score.FC_BINS; snow: SNOW_BINS), each cell from
    blend_score.binned_cell; columns before 2025-26, 2025-26 held out, single seasons (description). A bias reading
    (bias_reading) per bin. Snow: hit, bust and missed shares per window. Resorts pool by region only where obs.json
    gives the report a report_mt of 05:00, the clock scored here (clock_stated); a pooled cell also needs MIN_DATES
    distinct dates.
  Gauge step: printed per series (series_step). Where it is 0.1" a daily value d stands for [max(d-0.10, 0), d+0.10]:
    medians marked as reported; a mean gap under WITHIN_STEP_IN is "within the step"; in a pair a forecast is closer
    only if closer at both ends, else a tie. A raw SNOTEL difference under -0.10" is a gauge correction: left out of
    every table and pair of this scorer, counted per gauge. (Question 1 keeps it as zero; backtest_score unchanged.)
  Pairs: same site-days, every member present. Shares closer, each side's mean error and median absolute error;
    the exact two-sided binomial counts storm blocks (blocks): drawn once per comparison on its all-days pairs, a
    date wet if any site's observation or either forecast is >= the comparison's wet threshold, runs of consecutive
    wet dates and of consecutive dry dates, a date with no paired site-day ends a run; a block votes the majority of
    its non-tied site-days (none or an even split: tied, dropped). Reading: >= 20 non-tied blocks before 2025-26 with
    P < 0.05, and >= 10 in 2025-26 on the same side of half; else a description.
  Night-before (eve; PLAN section 6, "Night-before window", fixed Dec 17 2026 before any 18z value was read): at an
    11Z or 12Z end (resort mornings, Collins) eve = the 18z run of M-1 from its start to the end, f00-f(6+hE); its
    partners are the same valid hours of first24's, short's and long's runs (EVE_SPANS). Pairs (snow; the resorts, the
    pools and the stake, at each cell, as (e)) are scored against the 24 h report only on quiet mornings: the hours
    before 18Z that eve does not cover were forecast under QUIET_IN of snow by both short's and first24's runs
    (forecasts only, never what fell; decided once at the rule's cell and used at both cells and in the pools).
    Meeting (e)'s block test is a description here until ROADMAP section 3's season-by-season check. On every morning the same pairs are a description, and eve minus each partner
    is printed (forecast only). No binned table: an 18 h forecast against a 24 h report would read as a low bias.
  Missing: a window needs both run totals and a valid observation; else the site-day is out of that window and
    counted by its first reason in this order: clock-change morning, the observation's reason (no row, no value,
    estimated, gauge correction, Alta Feb 13-18 2021 on the check line), then the forecast's (run before the first
    HRRR v4 run, missing run total, run total falls past the fetch's tolerance). Nothing is filled with zero.

HRRR VERSION CHECK (PLAN section 6, "To confirm before scoring"; read Dec 16 2026)
  NCEP's code page lists one package, hrrr.v4.1.22 (https://www.nco.ncep.noaa.gov/pmb/codes/nwprod/), with 22
  release notes (v4.0.0, .2, .4, .5, .10, .11; v4.1.0, .1, .4, .6-.13, .15, .18-.21). Read: v4.0.2 (May 12 2020),
  v4.0.4 (Sep 30 2020: Great Salt Lake temperature fix in WRF source, GSI update) and v4.0.5 (Oct 8 2020: GFSv16
  ensemble files) all precede the v4 start of Dec 2 2020 (NWS SCN20-46). After it: v4.0.10 (May 13 2021, smartinit
  fix files for RTMA/URMA), v4.0.11 (Jun 23 2021, dfi.F "no impact on the model forecast"), v4.1.0 (released to NCO
  Dec 15 2021: the move to WCOSS2, recompiled, outgoing products "None"), v4.1.1 (May 24 2022, Great Lakes elevation
  in geogrid fix files), v4.1.4 (dated Jan 3 2022 in the note; GOES-18 data), v4.1.6-v4.1.11 (Apr-Oct 2023: smoke
  and fire inputs, FVCOM ice mask, smoke boundaries), v4.1.12 (Dec 11 2023, NOMADS archiving), v4.1.13 (Feb 13 2024,
  GSI radial-wind crash fix), v4.1.15 (Jun 26 2024, eFire filenames, "no scientific changes"), v4.1.18 (Jan 9 2025,
  BUFR stations, "no model changes"), v4.1.19 (Apr 17 2025, GOES-19 in GSI convinfo), v4.1.20 (Jun 18 2025, output
  saved to COM), v4.1.21 (Jul 9 2026, FVCOM file-size check). No note changes model physics or dynamics for CONUS
  precipitation or snowfall, the APCP/ASNOW output, the grid, the forecast length or the cycles; several change data
  assimilation inputs (new satellites, GSI fixes), which can change forecasts without a version step. NCEP's change
  table (https://www.nco.ncep.noaa.gov/pmb/changes/) has no HRRR entry after Dec 2 2020; the only later HRRR notice
  found is SCN24-18 (NOMADS file delivery). SCN26-48 (Updated, Oct 2 2026) retires NAM, HREF, SREF and HiresW, not
  HRRR (HRRR becomes two REFS members). NOT confirmed: 13 version numbers have no note in the package (v4.0.1, .3,
  .6-.9; v4.1.2, .3, .5, .14, .16, .17, .22), the notes give release dates, not operational dates, and v4.1.4's
  date predates GOES-18's launch (probably a typo for 2023). So: no documented change to the model or the fields
  scored, not a proof that none happened.
"""
import csv
import datetime as dt
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402
import blend_score as bl  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402

UTC = dt.timezone.utc
DAY = dt.timedelta(days=1)
MM = bs.MM_PER_IN
HRRR_SEASONS = [2020, 2021, 2022, 2023, 2024, 2025]
STRESS = bs.STRESS_FROM                    # 2025-26 is held out ("Fitting"; nothing is fitted here)
POP_FROM = dt.date(2020, 12, 2)            # the first HRRR v4 run (12z); earlier windows are counted as not pulled
FIRST_RUN = hf.SOURCES["hrrr"]["first_run"]
WINDOWS = ("first24", "short", "long")
LONG_23 = "long f24-f47"                   # (e)'s partner of a 23 h first24
EVE_PARTNERS = ("first24", "short", "long")
EVE_KINDS = ("eve",) + tuple(f"{p} eve-hours" for p in EVE_PARTNERS)
QUIET_KINDS = ("short morning", "first24 morning")   # the hours before 18Z of M-1 that eve does not cover
QUIET_IN = 0.5                             # a quiet morning: both runs under half an inch of model snow (a choice)
CELL_TOL_M = 50.0
MIN_N = bs.MIN_N                           # under 20 site-days is thin
MIN_DATES = 20                             # a pooled resort cell also needs 20 distinct dates
ARCHIVE_RESORT_CLOCK = "05:00"             # the only resort report clock the archive windows end on (hf.obs_end)
SNOW_BINS = [1.0, 3.0, 6.0, 12.0]
SNOW_BIN_LABELS = ["< 1", "1–3", "3–6", "6–12", ">= 12"]
SAID_BIG, BUST_UNDER = 6.0, 3.0            # said 6"+: hit if reported 6"+, bust if under 3"
STEP_IN = 0.10                             # the SNOTEL gauge step
WITHIN_STEP_IN = 0.05
CORRECTION_IN = -0.10                      # a raw SNOTEL difference under this is a gauge correction
WET = {"apcp": 0.10, "asnow": 1.0}         # a block's wet date: 0.10" of water, 1" in a snow table
SUBSETS_WATER = [("all days", None), ('either says 0.10"+', 0.10), ('either says 0.50"+', 0.50)]
SUBSETS_SNOW = [("all days", None), ('either says 3"+', 3.0)]
MIN_BLOCKS_PRE, MIN_BLOCKS_HELD, P_MAX = 20, 10, 0.05
ALTA_CHECK_OUT = (dt.date(2021, 2, 13), dt.date(2021, 2, 18))   # stakes/README.md; resort report mornings
# Observation days whose windows can fall in the retro runs: from the first run's date (a SNOTEL or Collins day S has
# first24 from the 12z run of S) to two days after the last run's (a resort morning M has long from the 12z run of M-2).
RETRO_DAYS = (hf.SOURCES["rrfs_retro"]["first_run"].date(), hf.SOURCES["rrfs_retro"]["last_day"] + 2 * DAY)
# Private set name -> (point, obs.json site, report slug for H and the clock, region). Alta is the check line only.
RESORTS = {
    "Alta": ("R-ALTA", "CLN", "alta", "Utah"),
    "Snowbird": ("R-SNOWBIRD", "CLN", "snowbird", "Utah"),
    "Jackson Hole": ("R-JACKSON", "JHRV", "jacksonhole-rendezvous-bowl", "Jackson"),
    "Grand Targhee": ("R-TARGHEE", "GTFM", "grandtarghee", "Jackson"),
    "Steamboat": ("R-STEAMBOAT", "STORM", "steamboat-summit", "Colorado"),
    "Aspen Snowmass": ("R-SNOWMASS-PLUME", "SMASS", "snowmass", "Colorado"),
    "Winter Park": ("R-WINTERPARK", "CABTP", "winterpark", "Colorado"),
    "Arapahoe Basin": ("R-ABASIN", "SCEC2", "arapahoebasin", "Colorado"),
    "Copper Mountain": ("R-COPPER", "CO070", "copper", "Colorado"),
    "Aspen Highlands": ("R-HIGHLANDS", "SMASS", "aspenhighlands", "Colorado"),
}
STAKE = ("CLN-STAKE", "CLN", "alta")
FT = 0.3048


def season_name(y):
    return f"{y}-{str(y + 1)[2:]}"


def run_key(run):
    return f"{run:%Y%m%d%H}"


def pkey(point, cell):
    return f"{point}@{cell[0]},{cell[1]}"


# ---------------------------------------------------------------- cells
def read_points(path):
    """{(point, dj, di): row} of one points-<label>.csv (its first line is a '#' comment)."""
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(line for line in fh if not line.startswith("#")))
    return {(r["point"], int(r["dj"]), int(r["di"])): r for r in rows}


def load_points(files):
    """The cells of every points file, which must agree on each cell's grid index, distance and terrain."""
    out = {}
    for f in files:
        for k, r in read_points(f).items():
            v = {"j": int(r["cell_j"]), "i": int(r["cell_i"]), "km": float(r["km"]), "hgt": float(r["model_hgt_m"]),
                 "elev": float(r["elev_m"])}
            if out.setdefault(k, v) != v:
                raise ValueError(f"{f}: cell {k} differs from another points file")
    if not out:
        raise ValueError("no points file")
    return out


def stated_height(obs_cfg, slug):
    """(metres, feet text) from the first 'N,NNN ft' in the 'measures' of report `slug` in obs.json, or None."""
    for reps in obs_cfg["reports"].values():
        for r in reps:
            if r["slug"] == slug:
                m = re.search(r"(\d{1,2},\d{3}) ft", r.get("measures", ""))
                return (round(int(m.group(1).replace(",", "")) * FT), m.group(1) + " ft") if m else None
    raise KeyError(f"no report {slug} in obs.json")


def target_height(point, slug, obs_cfg, hpoints):
    """H and its source (Scorer design, "Cell")."""
    s = stated_height(obs_cfg, slug)
    if s:
        return s[0], f"stated, {s[1]} ({slug})"
    p = next(x for x in hpoints["points"] if x["code"] == point)
    return p["elev_m"], "point"


def rule_cell(cells, h):
    """(dj, di): the block cell whose terrain is nearest h; cells within CELL_TOL_M of that best mismatch count as
    equal and the one nearest the point wins (then the lower dj, di)."""
    best = min(abs(c["hgt"] - h) for c in cells.values())
    tied = [k for k, c in cells.items() if abs(c["hgt"] - h) <= best + CELL_TOL_M + 1e-9]
    return min(tied, key=lambda k: (cells[k]["km"], k))


def cell_table(points, obs_cfg, hpoints, rrfs_points=None):
    """One row per scored point: H, its source, the rule's cell, its km and terrain, the nearest cell's terrain, and
    RRFS terrain at the rule's cell (where an RRFS points file is given; its grid index must be the same)."""
    rows = []
    for point, slug in [(STAKE[0], STAKE[2])] + [(v[0], v[2]) for v in RESORTS.values()]:
        cells = {(dj, di): c for (p, dj, di), c in points.items() if p == point}
        if not cells:
            continue
        h, src = target_height(point, slug, obs_cfg, hpoints)
        c = rule_cell(cells, h)
        r = {"point": point, "H": h, "H_src": src, "cell": c, "km": cells[c]["km"], "hgt": cells[c]["hgt"],
             "nearest_hgt": cells[(0, 0)]["hgt"], "rrfs_hgt": None}
        if rrfs_points:
            rc = rrfs_points.get((point, c[0], c[1]))
            if rc is None or (rc["j"], rc["i"]) != (cells[c]["j"], cells[c]["i"]):
                raise ValueError(f"RRFS cell of {point} {c} is not HRRR's")
            r["rrfs_hgt"] = rc["hgt"]
        rows.append(r)
    return rows


# ---------------------------------------------------------------- forecasts
def load_totals(root, sub, labels, extra_cells):
    """T for hrrr_archive_fetch.window_total, keyed (run, 'point@dj,di', lead): the nearest cell from <label>.csv,
    other cells (extra_cells: {point: {(dj, di)}}) from <label>-block.csv. A missing file loads nothing."""
    T = {}

    def put(k, v, f):
        if T.setdefault(k, v) != v:
            raise ValueError(f"{f}: {k} differs from another file")
    for lab in labels:
        f = root / sub / f"{lab}.csv"
        if f.exists():
            with f.open(newline="") as fh:
                for r in csv.DictReader(fh):
                    put((r["run_utc"], pkey(r["point"], (0, 0)), int(r["lead_h"])), {"apcp": r["apcp_mm"], "asnow": r["asnow_mm"]}, f)
        fb = root / sub / f"{lab}-block.csv"
        if extra_cells and fb.exists():
            with fb.open(newline="") as fh:
                for r in csv.DictReader(fh):
                    c = (int(r["dj"]), int(r["di"]))
                    if c != (0, 0) and c in extra_cells.get(r["point"], ()):
                        put((r["run_utc"], pkey(r["point"], c), int(r["lead_h"])), {"apcp": r["apcp_mm"], "asnow": r["asnow_mm"]}, fb)
    return T


def eve_span(end, kind):
    """(run datetime UTC naive, start lead, end lead) of eve, a partner's eve hours or a quiet-morning span for an
    observed 24 h ending at 11Z or 12Z (PLAN section 6, "Night-before window"). M = the end's date; eve starts at 18Z
    of M-1."""
    he = end.hour
    if he not in (11, 12) or end.minute:
        raise ValueError(f"no eve window ends at {end:%H:%MZ}")
    m1 = end.date() - DAY
    at = lambda d, h: dt.datetime(d.year, d.month, d.day, h)  # noqa: E731
    spans = {"eve": (at(m1, 18), 0, 6 + he),
             "first24 eve-hours": (at(m1, 12), 6, 12 + he),
             "short eve-hours": (at(m1, 0), 18, 24 + he),
             "long eve-hours": (at(m1 - DAY, 12), 30, 36 + he),
             "short morning": (at(m1, 0), he, 18),
             "first24 morning": (at(m1, 12), 0, 6)}
    return spans[kind]


def window_value(T, end, kind, point, cell, var, first_run=FIRST_RUN):
    """(inches, None) or (None, reason) for one window of one observed 24 h ending at `end`."""
    if kind == LONG_23:
        run, _, _ = hf.forecast_window(end, "long")
        a, b = 24, 47
    elif kind in EVE_KINDS + QUIET_KINDS:
        run, a, b = eve_span(end, kind)
    else:
        run, a, b = hf.forecast_window(end, kind)
    if run < first_run:
        return None, "run before the first HRRR v4 run (not pulled)"
    try:
        v = hf.window_total(T, run_key(run), pkey(point, cell), var, a, b)
    except ValueError:
        return None, "run total falls (fetch's tolerance)"
    if v is None:
        return None, "missing run total"
    return v / MM, None


# ---------------------------------------------------------------- observations
def series_step(values):
    """The largest of 1, 0.1, 0.01, 0.001 that every value is a whole multiple of (None for no values)."""
    vals = list(values)
    if not vals:
        return None
    for s in (1.0, 0.1, 0.01, 0.001):
        if all(abs(v / s - round(v / s)) < 1e-6 for v in vals):
            return s
    return None


def snotel_obs(path):
    """{triplet: (values {date: in}, corrections {date: raw})}: the daily value is the difference of two
    consecutive end-of-day readings; under CORRECTION_IN it is a gauge correction (out of everything here), a
    smaller fall is 0 (as backtest_score.snotel_water). A blank reading or a missing day gives no value."""
    acc = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"]) if r["prec"] != "" else None
    out = {}
    for t, a in acc.items():
        vals, corr = {}, {}
        for d, v in a.items():
            p = a.get(d - DAY)
            if v is None or p is None:
                continue
            raw = round(v - p, 2)
            if raw < CORRECTION_IN - 1e-9:
                corr[d] = raw
            else:
                vals[d] = max(raw, 0.0)
        out[t] = (vals, corr)
    return out


def collins_obs(path):
    """({date: water in}, {date: snow in}) from the Collins cache; a blank stays missing (never 0)."""
    w, s = {}, {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])
            if r.get("new_water", "") != "":
                w[d] = float(r["new_water"])
            if r.get("new_snow", "") != "":
                s[d] = float(r["new_snow"])
    return w, s


def resort_obs(paths):
    """{resort: (values {report morning: in}, why {morning: reason})}: a row counts only with a value and
    estimated = no. Values stay in memory; nothing here is printed by row."""
    out = {}
    for p in paths:
        with open(p, newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                vals, why = out.setdefault(r["resort"], ({}, {}))
                d = dt.date.fromisoformat(r["date"])
                if r["snow_in"] == "":
                    why[d] = "no value"
                elif r["estimated"] != "no":
                    why[d] = "estimated" if r["estimated"] == "yes" else f"estimated = {r['estimated']}"
                else:
                    vals[d] = float(r["snow_in"])
    return out


# ---------------------------------------------------------------- series
def clock_stated(obs_cfg, slug):
    """True only where obs.json states the report time AND it is the clock the resort windows end on (5 am Mountain).
    A stated time at another hour (Targhee, 07:00) is right for the live scorer but has no archive window here:
    the resort stays on the 5 am clock as a description, no reading and no pool."""
    return any(r.get("report_mt") == ARCHIVE_RESORT_CLOCK
               for reps in obs_cfg["reports"].values() for r in reps if r["slug"] == slug)


def obs_end(kind, day):
    """UTC end of the observed 24 h of a series kind on `day` (a report morning at the resorts)."""
    if kind == "snotel":
        return hf.obs_end(day, "snotel")
    if kind == "collins":
        return hf.obs_end(day, "collins")
    if kind == "resort":
        return hf.obs_end(day, "resort")
    if kind == "alta-check":             # the same plot on the Collins clock: morning M = Collins row M-1
        return hf.obs_end(day - DAY, "collins")
    raise ValueError(kind)


def clock_change(morning):
    """A 23 h or 25 h report: daylight time differs between the report morning and the morning before."""
    return hf.is_mdt(morning) != hf.is_mdt(morning - DAY)


def build_series(obs_cfg, cells, snotel, collins, resorts):
    """Every scored series. cells: {point: {"scored": (dj, di), "nearest": (0, 0)}} for the stake and resorts."""
    out = []
    for site in obs_cfg["sites"]:
        for st in site["stations"]:
            vals, corr = snotel.get(st["triplet"], ({}, {}))
            out.append({"name": f"{st['name']} (SNOTEL)", "kind": "snotel", "site": site["code"],
                        "region": bs.REGION.get(site["code"], site["code"]), "point": st["triplet"], "var": "apcp",
                        "cells": {"scored": (0, 0)}, "obs": vals,
                        "why": {d: f"gauge correction ({r:+.2f}\")" for d, r in corr.items()}, "corrections": corr,
                        "step": series_step(vals.values()), "blend_clock": "calendar day"})
    if collins is not None:
        w, s = collins
        for var, vals, lab in (("apcp", w, "water"), ("asnow", s, "snow")):
            out.append({"name": f"Alta-Collins (stake) {lab}", "kind": "collins", "site": "CLN", "region": "Utah",
                        "point": STAKE[0], "var": var, "cells": cells[STAKE[0]], "obs": vals, "why": {},
                        "corrections": {}, "step": series_step(vals.values()), "blend_clock": "stake, 04 MST",
                        "gauge_name": "Alta-Collins (stake)"})
    stated = {v[0]: clock_stated(obs_cfg, v[2]) for v in RESORTS.values()}
    for name, (point, site, slug, region) in RESORTS.items():
        if name not in resorts or point not in cells:
            continue
        vals, why = resorts[name]
        kind = "alta-check" if name == "Alta" else "resort"
        why = dict(why)
        if kind == "alta-check":
            d = ALTA_CHECK_OUT[0]
            while d <= ALTA_CHECK_OUT[1]:
                why[d] = "Alta Feb 13-18 2021 (stakes/README.md)"
                d += DAY
            vals = {d: v for d, v in vals.items() if d not in why}
        out.append({"name": name, "kind": kind, "site": site, "region": region, "point": point, "var": "asnow",
                    "cells": cells[point] if kind == "resort" else {"scored": cells[point]["scored"]},
                    "obs": vals, "why": why, "corrections": {}, "step": series_step(vals.values()),
                    "stated_clock": stated[point]})
    return out


def population(seasons=HRRR_SEASONS, start=POP_FROM):
    """Ski days (Nov 15 to Apr 15) of the seasons, from `start`."""
    out = []
    for y in seasons:
        d = max(dt.date(y, 11, 15), start)
        while d <= dt.date(y + 1, 4, 15):
            out.append(d)
            d += DAY
    return out


def interval_step(s):
    """STEP_IN where the gauge-step rule applies: a series whose daily value is the difference of two readings in
    0.1" steps (SNOTEL water, backtest_score.snotel_water). The Collins stake's snow, read directly in tenths of an
    inch, prints its step but is not such a difference. None elsewhere."""
    return STEP_IN if s["kind"] == "snotel" and s["step"] == STEP_IN else None


def eve_series(s):
    """Eve is compared for snow at the resorts and the stake only (11Z or 12Z ends): no water, no SNOTEL."""
    return s["var"] == "asnow" and s["kind"] in ("resort", "collins")


def build_records(series, T, days, first_run=FIRST_RUN):
    """One record per (series, cell, day): the observation or its reason, and each window's forecast or reason.
    Every window is built from one run and one cell (hrrr_archive_fetch.window_total)."""
    recs = []
    for s in series:
        for cname, cell in s["cells"].items():
            for d in days:
                end = obs_end(s["kind"], d)
                why_obs = None
                if s["kind"] == "resort" and clock_change(d):
                    why_obs = "clock-change morning (23 h or 25 h)"
                elif d not in s["obs"]:
                    why_obs = s["why"].get(d, "no observation")
                fc, why_fc = {}, {}
                kinds = WINDOWS + ((LONG_23,) if end.hour == 11 else ()) + (EVE_KINDS + QUIET_KINDS if eve_series(s) else ())
                for k in kinds:
                    fc[k], why_fc[k] = window_value(T, end, k, s["point"], cell, s["var"], first_run)
                recs.append({"series": s["name"], "kind": s["kind"], "site": s["site"], "region": s["region"],
                             "var": s["var"], "cell": cname, "day": d, "season": bs.season_of(d), "end_h": end.hour,
                             "obs": None if why_obs else s["obs"][d], "why_obs": why_obs, "fc": fc, "why_fc": why_fc,
                             "step": interval_step(s)})
    return recs


def scored(recs, window):
    """Records with an observation and the window's forecast, as rows binned_cell reads (fc_in, obs_in)."""
    return [dict(r, fc_in=r["fc"][window], obs_in=r["obs"]) for r in recs
            if r["obs"] is not None and r["fc"].get(window) is not None]


def out_reason(r, window):
    """The first reason a record is out of a window (None if it is scored)."""
    if r["why_obs"]:
        return r["why_obs"]
    if window not in r["fc"]:
        return "window not defined at this clock"
    return r["why_fc"][window]


# ---------------------------------------------------------------- binned tables
def snow_bin(x):
    x = round(x, 9)
    for edge, lab in zip(SNOW_BINS, SNOW_BIN_LABELS):
        if x < edge:
            return lab
    return SNOW_BIN_LABELS[-1]


def bins_for(var):
    return (bs.FC_BIN_LABELS, bs.fc_bin) if var == "apcp" else (SNOW_BIN_LABELS, snow_bin)


def thin_cell(rs, pooled):
    n = len(rs)
    return n < MIN_N or (pooled and len({r["day"] for r in rs}) < MIN_DATES)


def stepped(rs):
    return bool(rs) and all(r["step"] == STEP_IN for r in rs)


def cell_text(rs, pooled=False):
    """blend_score.binned_cell, with the pooled-dates rule and the gauge-step marks."""
    t = bl.binned_cell(rs)
    if not rs:
        return t
    if pooled and len({r["day"] for r in rs}) < MIN_DATES:
        t += f" **thin: {len({r['day'] for r in rs})} distinct dates**"
    if stepped(rs):
        gap = statistics.fmean(r["fc_in"] for r in rs) - statistics.fmean(r["obs_in"] for r in rs)
        t += " (medians as reported, 0.1\" step" + ("; gap within the step" if abs(gap) < WITHIN_STEP_IN else "") + ")"
    return t


def bias_reading(pre, held, pooled=False):
    """'forecast high' / 'forecast low' if the mean forecast before 2025-26 is outside the observed 25th-75th
    percentile and 2025-26 is not thin with its median on the same side of its own mean forecast; else why not."""
    if not pre:
        return "no reading: no site-days before 2025-26"
    fc = statistics.fmean(r["fc_in"] for r in pre)
    o = [r["obs_in"] for r in pre]
    q25, q75 = bs.percentile(o, 25), bs.percentile(o, 75)
    if fc > q75 + 1e-12:
        side = "high"
    elif fc < q25 - 1e-12:
        side = "low"
    else:
        return "no reading: mean forecast inside the observed 25th-75th"
    if not held or thin_cell(held, pooled):
        return f"no reading: forecast {side} before 2025-26, 2025-26 thin"
    fh = statistics.fmean(r["fc_in"] for r in held)
    med = statistics.median(r["obs_in"] for r in held)
    if (side == "high" and med < fh - 1e-12) or (side == "low" and med > fh + 1e-12):
        return f"forecast {side}" + (" (before 2025-26 thin)" if thin_cell(pre, pooled) else "")
    return f"no reading: forecast {side} before 2025-26, 2025-26 median not on the same side"


def season_cols():
    return ([("before " + season_name(STRESS), lambda r: r["season"] < STRESS),
             (season_name(STRESS) + " (held out)", lambda r: r["season"] >= STRESS)] +
            [(season_name(y), (lambda r, y=y: r["season"] == y)) for y in HRRR_SEASONS if y < STRESS])


def binned_table(rows, var, pooled=False):
    """Rows of one (series or pool, cell, window): one line per forecast bin, the season columns and the bias reading."""
    labels, fn = bins_for(var)
    cols = season_cols()
    out = ["| forecast bin | " + " | ".join(c[0] for c in cols) + " | bias reading |", "|---|" + "---|" * (len(cols) + 1)]
    readings = {}
    for b in labels:
        rb = [r for r in rows if fn(r["fc_in"]) == b]
        readings[b] = bias_reading([r for r in rb if r["season"] < STRESS], [r for r in rb if r["season"] >= STRESS], pooled)
        out.append(f"| {b} | " + " | ".join(cell_text([r for r in rb if c[1](r)], pooled) for c in cols) + f" | {readings[b]} |")
    return out, readings


def big_day_line(rows, pooled=False):
    """Snow: of days said 6"+, the share reported 6"+ (hit) and under 3" (bust); of days reported 6"+, the share
    said under 3" (missed; picked by what fell, so secondary)."""
    def part(rs):
        said = [r for r in rs if r["fc_in"] >= SAID_BIG - 1e-9]
        rep = [r for r in rs if r["obs_in"] >= SAID_BIG - 1e-9]
        h = sum(1 for r in said if r["obs_in"] >= SAID_BIG - 1e-9)
        bu = sum(1 for r in said if r["obs_in"] < BUST_UNDER - 1e-9)
        m = sum(1 for r in rep if r["fc_in"] < BUST_UNDER - 1e-9)
        pct = lambda k, n: f"{100 * k / n:.0f}% ({k})" if n else "–"  # noqa: E731
        return (f"said 6\"+ n={len(said)}{' thin' if thin_cell(said, pooled) else ''}: hit {pct(h, len(said))}, "
                f"bust {pct(bu, len(said))}; reported 6\"+ n={len(rep)}{' thin' if thin_cell(rep, pooled) else ''}: "
                f"missed {pct(m, len(rep))}")
    return ["| span | big days |", "|---|---|"] + [f"| {c[0]} | {part([r for r in rows if c[1](r)])} |" for c in season_cols()]


# ---------------------------------------------------------------- paired comparisons
def closer(obs, a, b, step):
    """'a', 'b' or 'tie'. Where the series' step is 0.1" the observation stands for [max(obs-0.1, 0), obs+0.1] and a
    forecast is closer only if closer at both ends; otherwise the smaller absolute error (equal: tie)."""
    if step == STEP_IN:
        ends = (max(obs - STEP_IN, 0.0), obs + STEP_IN)
    else:
        ends = (obs,)
    da = [abs(a - e) for e in ends]
    db = [abs(b - e) for e in ends]
    if all(x < y - 1e-9 for x, y in zip(da, db)):
        return "a"
    if all(y < x - 1e-9 for x, y in zip(da, db)):
        return "b"
    return "tie"


def binom_p(k, n):
    """Exact two-sided binomial P for k of n at one half (sum of outcomes no likelier than k)."""
    if n == 0:
        return 1.0
    lo = min(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(lo + 1)) / 2 ** n) if 2 * lo != n else 1.0


def blocks(items, thr):
    """{date: block id}: runs of consecutive wet dates and of consecutive dry dates over the dates that have a
    paired site-day; a date is wet if any site's observation or either forecast is >= thr; a missing date ends a
    run. Drawn without regard to which forecast was closer."""
    wet = {}
    for it in items:
        w = max(it["obs"], it["a"], it["b"]) >= thr - 1e-9
        wet[it["day"]] = wet.get(it["day"], False) or w
    out, bid, prev = {}, -1, None
    for d in sorted(wet):
        if prev is None or d - prev != DAY or wet[d] != wet[prev]:
            bid += 1
        out[d] = bid
        prev = d
    return out


def stats_on(rs, bmap):
    """Site-day shares, errors and block votes of one span of a subset."""
    w = [closer(it["obs"], it["a"], it["b"], it["step"]) for it in rs]
    votes = {}
    for it, c in zip(rs, w):
        v = votes.setdefault(bmap[it["day"]], [0, 0])
        if c == "a":
            v[0] += 1
        elif c == "b":
            v[1] += 1
    va = sum(1 for x in votes.values() if x[0] > x[1])
    vb = sum(1 for x in votes.values() if x[1] > x[0])
    ea = [it["a"] - it["obs"] for it in rs]
    eb = [it["b"] - it["obs"] for it in rs]
    return {"n": len(rs), "dates": len({it["day"] for it in rs}), "a": w.count("a"), "b": w.count("b"), "tie": w.count("tie"), "blocks": len(votes),
            "va": va, "vb": vb, "p": binom_p(va, va + vb),
            "mean_a": statistics.fmean(ea) if rs else None, "mean_b": statistics.fmean(eb) if rs else None,
            "mae_a": statistics.median(abs(x) for x in ea) if rs else None,
            "mae_b": statistics.median(abs(x) for x in eb) if rs else None,
            "stepped": stepped(rs)}


def compare(items, thr, subsets, block_items=None):
    """items: [{"site", "day", "season", "obs", "a", "b", "step"}], every member present. Blocks are drawn once, on
    block_items (the comparison's all-days pairs; default: items) and every subset keeps them. {subset: stats}."""
    bmap = blocks(block_items if block_items is not None else items, thr)
    res = {}
    for lab, cut in subsets:
        sub = [it for it in items if cut is None or max(it["a"], it["b"]) >= cut - 1e-9]
        st = {"pre": stats_on([it for it in sub if it["season"] < STRESS], bmap),
              "held": stats_on([it for it in sub if it["season"] >= STRESS], bmap)}
        st["reading"] = pair_reading(st["pre"], st["held"])
        res[lab] = st
    return res


def pair_reading(pre, held):
    """A reading needs MIN_BLOCKS_PRE non-tied blocks before 2025-26 with P under P_MAX, and MIN_BLOCKS_HELD
    non-tied blocks in 2025-26 on the same side of half; anything less is a description."""
    n = pre["va"] + pre["vb"]
    if n < MIN_BLOCKS_PRE or pre["p"] >= P_MAX:
        return "description (before 2025-26: under 20 non-tied blocks, or P not under 0.05)"
    win = "a" if pre["va"] > pre["vb"] else "b"
    nh = held["va"] + held["vb"]
    if nh < MIN_BLOCKS_HELD:
        return "description (2025-26: under 10 non-tied blocks)"
    if (held["va"] if win == "a" else held["vb"]) * 2 > nh:
        return f"reading: {win} closer"
    return "description (2025-26 not on the same side of half)"


def fmt(x, nd=2):
    return "–" if x is None else f"{x:+.{nd}f}"


def compare_lines(res, a_name, b_name, nd=2, pooled=False):
    out = [f"| subset | span | site-days | {a_name} closer | {b_name} closer | tie | mean error {a_name} | mean error "
           f"{b_name} | median abs error {a_name} | median abs error {b_name} | blocks (non-tied votes {a_name} / "
           f"{b_name}) | P (blocks) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab, st in res.items():
        for span, head in (("pre", "before " + season_name(STRESS)), ("held", season_name(STRESS))):
            s = st[span]
            n = s["n"]

            def pct(k, n=n):
                return f"{100 * k / n:.0f}%" if n else "–"

            def mark(m, s=s):
                within = s["stepped"] and m is not None and abs(m) < WITHIN_STEP_IN
                return fmt(m, nd) + (" (within the step)" if within else "")
            thin = " thin" if n < MIN_N else (f" thin: {s['dates']} distinct dates" if pooled and s["dates"] < MIN_DATES else "")
            out.append(f"| {lab} | {head} | {n}{thin} | {pct(s['a'])} | {pct(s['b'])} | "
                       f"{pct(s['tie'])} | {mark(s['mean_a'])} | {mark(s['mean_b'])} | {fmt(s['mae_a'], nd)} | "
                       f"{fmt(s['mae_b'], nd)} | {s['blocks']} ({s['va']} / {s['vb']}) | {s['p']:.3g} |")
    out.append("")
    def named(t):
        return t.replace("reading: a closer", f"reading: {a_name} closer").replace("reading: b closer", f"reading: {b_name} closer")
    out += [f"- {lab}: {named(st['reading'])}" for lab, st in res.items()]
    return out


NO_CLOCK = "description (assumed 5 am clock, not confirmed in obs.json: no reading at this resort)"
NO_PAIRING = "description (not a co-located gauge or the stake: no finding here)"
NO_DATES = "description (pooled: under 20 distinct dates before 2025-26 or in 2025-26)"


def b_verdicts(res, allowed):
    """(b), one gauge: compare() result, changed in place. A finding is allowed only at a co-located gauge and the
    stake (Scorer design, "Paired comparisons"); elsewhere, or where the geometry is unknown, a reading becomes a
    description and every statistic stays."""
    if not allowed:
        for st in res.values():
            if st["reading"].startswith("reading:"):
                st["reading"] = NO_PAIRING
    return res


def pool_dates(res):
    """(e), one pooled comparison at one cell: compare() result, changed in place. A pooled reading also needs
    MIN_DATES distinct dates in each span of the subset (three resorts on ten dates are 30 site-days and can be ten
    unanimous blocks); under that it is a description. Run before e_verdicts."""
    for st in res.values():
        if st["reading"].startswith("reading:") and min(st["pre"]["dates"], st["held"]["dates"]) < MIN_DATES:
            st["reading"] = NO_DATES
    return res


def e_verdicts(by_cell, eligible):
    """(e) snow, one resort, pool or the stake: by_cell = [compare() result per cell], same subsets, changed in place.
    No reading where the report clock is only assumed (Scorer design, "Tables": a description until the clock is
    confirmed). With two cells a reading counts only if it is the same reading at both; else it depends on the cell."""
    for lab in by_cell[0]:
        rd = [res[lab]["reading"] for res in by_cell]
        if not any(r.startswith("reading:") for r in rd):
            continue
        if not eligible:
            new = [NO_CLOCK] * len(rd)
        elif len(rd) == 1:
            new = rd
        elif rd[0] == rd[1]:
            new = [r + " (holds at both cells)" for r in rd]
        else:
            new = [f"depends on the cell (rule's cell: {rd[0]}; nearest cell: {rd[1]})"] * 2
        for res, r in zip(by_cell, new):
            res[lab]["reading"] = r


def pair_items(recs, a_get, b_get):
    """Items for compare: every member present (the observation and both forecasts), else the site-day is dropped
    from both sides."""
    out = []
    for r in recs:
        if r["obs"] is None:
            continue
        a, b = a_get(r), b_get(r)
        if a is None or b is None:
            continue
        out.append({"site": r["series"], "day": r["day"], "season": r["season"], "obs": r["obs"], "a": a, "b": b,
                    "step": r["step"]})
    return out


def said_big_line(items, pooled=False):
    """(e): each member's said-6"+ hits and busts on the paired days."""
    def one(key):
        said = [it for it in items if it[key] >= SAID_BIG - 1e-9]
        h = sum(1 for it in said if it["obs"] >= SAID_BIG - 1e-9)
        bu = sum(1 for it in said if it["obs"] < BUST_UNDER - 1e-9)
        n = len(said)
        th = " thin" if n < MIN_N or (pooled and len({it["day"] for it in said}) < MIN_DATES) else ""
        return f"n={n}{th}, hit {100 * h / n:.0f}% ({h}), bust {100 * bu / n:.0f}% ({bu})" if n else "n=0"
    return f"Said 6\"+ on these paired days, all seasons: first24 {one('a')}; long {one('b')}."


# ---------------------------------------------------------------- the reports
WINDOW_NOTE = {
    "first24": "12z run of the day before the end, f00 to the end",
    "short": "00z run, ending 32 to 36 h out",
    "long": "12z run two days before the end, f23-f47 (11Z end) or f24-f48 (12Z end)",
}
HEAD_NOTES = [
    "Forecasts at a gauge or a resort cell, worded as the forecast there (`DECISIONS.md`, Dec 16): what fell, given "
    "what HRRR said. Windows and clocks: `pipeline/hrrr_archive_fetch.py` header; rules: `research/PLAN.md` section "
    "6, \"Scorer design\". Each window is its own table; the three are never pooled. **None is the night-before "
    "forecast** a day trip is decided on: that is eve (the 18z run), in `paired.md` only, against the same hours of "
    "these runs.",
    "Columns: before 2025-26 pooled, 2025-26 held out (nothing is fitted here), single seasons as a description. Under "
    "20 site-days is **thin** (ROADMAP §3). Each cell: `blend_score.binned_cell` (n, mean forecast, observed mean, "
    "median [25th, 75th], 10th-90th at 30+). A bias reading needs the cell's mean forecast outside the observed "
    "25th-75th before 2025-26, and 2025-26 not thin with its median on the same side of its own mean forecast.",
    "Gauge step: where a series reads in 0.1\" steps (every SNOTEL) a daily value d stands for d - 0.10\" (not below "
    "zero) to d + 0.10\": medians are as reported and marked; a mean gap under 0.05\" is \"within the step\". A raw "
    "SNOTEL fall under -0.10\" is a gauge correction: in no table or pair of this scorer (question 1 keeps it as zero).",
    "HRRR is version 4 throughout (from Dec 2 2020); no NCEP release note changes its physics or the fields scored; "
    "not confirmed for 13 version numbers with no note (`pipeline/hrrr_score.py` header).",
]


def window_head(s, w):
    lab = f"{w}: {WINDOW_NOTE[w]}"
    if w == "first24" and s["kind"] == "snotel":
        lab += "; 20 h of the 24, **a description only**"
    elif w == "first24" and s["kind"] in ("collins", "alta-check"):
        lab += "; 23 h of the 24 (11Z end)"
    elif w == "first24" and s["kind"] == "resort":
        lab += "; 24 h in standard time, 23 h in daylight time"
    return lab


def series_cells(s):
    """[(cell name, label)]: the nearest cell is printed only where it differs from the scored one."""
    out = [("scored", "rule's cell" if s["kind"] != "snotel" else "nearest cell")]
    if "nearest" in s["cells"] and s["cells"]["nearest"] != s["cells"]["scored"]:
        out.append(("nearest", "nearest cell"))
    return out


def readings_note(by_cell):
    """Collins and resort tables: a statement counts only if it holds at both cells."""
    if len(by_cell) < 2:
        return ["The rule's cell is the nearest cell here."]
    (_, r1), (_, r2) = by_cell
    out = ["Bias readings at both cells:", "", "| forecast bin | rule's cell | nearest cell | verdict |", "|---|---|---|---|"]
    for b in r1:
        if r1[b].startswith("no reading") and r2[b].startswith("no reading"):
            v = "no reading"
        elif r1[b] == r2[b]:
            v = "holds at both"
        else:
            v = "depends on the cell"
        out.append(f"| {b} | {r1[b]} | {r2[b]} | {v} |")
    return out


def steps_lines(series):
    out = ["| series | step (in) | gauge corrections left out |", "|---|---|---|"]
    for s in series:
        out.append(f"| {s['name']} | {s['step'] if s['step'] is not None else 'no values'} | "
                   f"{len(s['corrections']) if s['kind'] == 'snotel' else '–'} |")
    return out


def water_md(series, recs):
    out = ["# Short range, water: HRRR at the gauges (SNOTEL) and the Alta-Collins stake", ""]
    out += [x for n in HEAD_NOTES for x in (n, "")]
    out += ["Steps and gauge corrections:", "", *steps_lines([s for s in series if s["var"] == "apcp"]), ""]
    for s in [x for x in series if x["var"] == "apcp"]:
        out += [f"## {s['name']}", ""]
        for w in WINDOWS:
            by_cell = []
            for cname, clab in series_cells(s):
                rows = scored([r for r in recs if r["series"] == s["name"] and r["cell"] == cname], w)
                out += [f"### {window_head(s, w)} ({clab})", ""]
                t, rd = binned_table(rows, "apcp")
                out += t + [""]
                by_cell.append((cname, rd))
            if s["kind"] == "collins":
                out += readings_note(by_cell) + [""]
    return "\n".join(out) + "\n"


def pools_of(series):
    """{region: [resort series]} for resorts whose report has a stated report_mt in obs.json (Scorer design)."""
    out = {}
    for s in series:
        if s["kind"] == "resort" and s.get("stated_clock"):
            out.setdefault(s["region"], []).append(s)
    return out


def fc_only_line(series, recs):
    """Mean forecast snow at each resort's rule cell, every population morning with a forecast (no observation used;
    clock-change mornings left out, as everywhere at the resorts)."""
    out = {}
    for s in series:
        if s["kind"] != "resort":
            continue
        rs = [r for r in recs if r["series"] == s["name"] and r["cell"] == "scored" and not clock_change(r["day"])]
        cells = {}
        for w in WINDOWS:
            v = [r["fc"][w] for r in rs if r["fc"].get(w) is not None]
            cells[w] = f"{statistics.fmean(v):.2f}\" (n={len(v)})" if v else "none"
        out[s["name"]] = cells
    return out


def snow_md(series, recs):
    out = ["# Short range, snow: HRRR's snowfall (ASNOW) against the Collins stake and the resorts' own reports", ""]
    out += [x for n in HEAD_NOTES for x in (n, "")]
    out += ["Resorts: the private set's report mornings (a value and `estimated` = no only; findings carry counts). "
            "Snowbird, Targhee, Winter Park, Snowmass and Highlands are scored on the assumed 5 am clock: **a description "
            "until the clock is confirmed there**. Targhee's resort states 7 am, which no stored window ends on: its 5 am "
            "tables stop two hours early and stay a description. A clock-change morning is left out. Jackson is the resort's headline, "
            "which leans to the snowier of two plots. Every resort table is printed at the rule's cell and at the "
            "nearest cell; a statement counts only if it holds at both, else it \"depends on the cell\". Alta's resort "
            "series is a check on the private set (same plot, Collins clock; Feb 13-18 2021 left out), never pooled. "
            "Pools: by region, resorts whose report time `pipeline/obs.json` states as 5 am; a pooled cell also needs 20 "
            "distinct dates.", "", "Steps:", "", *steps_lines([s for s in series if s["var"] == "asnow"]), ""]
    fo = fc_only_line(series, recs)
    if fo:
        out += ["## Mean forecast snow at each resort (forecast only: every population morning with a forecast, rule's cell)", "",
                "| resort | " + " | ".join(WINDOWS) + " |", "|---|" + "---|" * len(WINDOWS)]
        out += [f"| {n} | " + " | ".join(v[w] for w in WINDOWS) + " |" for n, v in fo.items()] + [""]
    groups = [(s["name"] + (" (check line)" if s["kind"] == "alta-check" else ""), [s], False)
              for s in series if s["var"] == "asnow"]
    groups += [(f"Pool: {reg} ({', '.join(m['name'] for m in mem)})", mem, True) for reg, mem in pools_of(series).items()]
    for title, mem, pooled in groups:
        s0, names = mem[0], {m["name"] for m in mem}
        out += [f"## {title}", ""]
        if s0["kind"] == "resort" and not pooled and not s0.get("stated_clock"):
            out += ["No 5 am report time in `pipeline/obs.json` (not stated, or stated at another hour): the 5 am clock is "
                    "assumed, a description only.", ""]
        for w in WINDOWS:
            by_cell = []
            for cname, clab in series_cells(s0):
                rows = scored([r for r in recs if r["series"] in names and r["cell"] == cname], w)
                out += [f"### {window_head(s0, w)} ({clab})", ""]
                t, rd = binned_table(rows, "asnow", pooled)
                out += t + [""] + big_day_line(rows, pooled) + [""]
                by_cell.append((cname, rd))
            if s0["kind"] in ("resort", "collins"):
                out += readings_note(by_cell) + [""]
    return "\n".join(out) + "\n"


def b_comparisons(series, recs, core):
    """(b): [(gauge name, items)]: HRRR long at the gauge's cell (the stake: the rule's cell) against the Blend's lead
    1 (blend_score.core_daily, its site's grid point), water, every member present."""
    out = []
    for s in series:
        if s["var"] != "apcp":
            continue
        rs = [r for r in recs if r["series"] == s["name"] and r["cell"] == "scored"]
        items = pair_items(rs, lambda r: r["fc"]["long"],
                           lambda r, s=s: bl.core_daily(core, s["site"], r["day"], s["blend_clock"], 1))
        out.append((s["name"], items))
    return out


def e_comparisons(series, recs):
    """(e): [(title, 'snow' | 'water', items, meta)], meta = {"pooled", "eligible", "group"}: a group is one resort,
    pool or the stake (its cells follow each other); eligible is False at a resort whose report clock obs.json does
    not state (a description only). Snow: first24 against long (the 24 h pair at 12Z ends; the
    23 h pair at 11Z ends, against long's f24-f47), per resort, pool and the stake, at each cell; items = {"24 h pair",
    "23 h pair", "together"}. Water at the gauges and the stake: short against long."""
    out = []
    groups = [(s["name"], [s], False, s["kind"] == "collins" or bool(s.get("stated_clock")))
              for s in series if s["var"] == "asnow" and s["kind"] in ("resort", "collins")]
    groups += [(f"Pool: {reg}", mem, True, True) for reg, mem in pools_of(series).items()]
    for title, mem, pooled, eligible in groups:
        names = {m["name"] for m in mem}
        for cname, clab in series_cells(mem[0]):
            rs = [r for r in recs if r["series"] in names and r["cell"] == cname]
            p24 = pair_items([r for r in rs if r["end_h"] == 12], lambda r: r["fc"]["first24"], lambda r: r["fc"]["long"])
            p23 = pair_items([r for r in rs if r["end_h"] == 11], lambda r: r["fc"]["first24"], lambda r: r["fc"].get(LONG_23))
            out.append((f"{title} ({clab})", "snow", {"24 h pair": p24, "23 h pair": p23, "together": p24 + p23},
                        {"pooled": pooled, "eligible": eligible, "group": title}))
    for s in series:
        if s["var"] == "apcp":
            rs = [r for r in recs if r["series"] == s["name"] and r["cell"] == "scored"]
            out.append((f"{s['name']} (water, the weaker test)", "water",
                        pair_items(rs, lambda r: r["fc"]["short"], lambda r: r["fc"]["long"]),
                        {"pooled": False, "eligible": True, "group": s["name"]}))
    return out


def quiet(r):
    """A quiet morning (PLAN section 6, "Night-before window"): short's and first24's runs both forecast under QUIET_IN
    of snow over the hours before 18Z of M-1 that eve does not cover. None if either is missing; never from what fell."""
    v = [r["fc"].get(k) for k in QUIET_KINDS]
    if any(x is None for x in v):
        return None
    return all(x < QUIET_IN - 1e-9 for x in v)


def quiet_mornings(recs):
    """{(series, day): quiet(r)} decided once, at the scored (rule's) cell, and used at both cells and in the pools:
    the two cells are then compared on the same mornings. A morning unknown there (None) is not quiet anywhere."""
    return {(r["series"], r["day"]): quiet(r) for r in recs if r["cell"] == "scored" and "eve" in r["fc"]}


EVE_MET = "block test met"
EVE_PENDING = (": a description, not evidence for a rule, until the season-by-season check is run "
               "(ROADMAP §3: at least three seasons that count)")
NO_EVE_ALL = "description (all mornings: the report's first 6 or 7 h are in neither forecast)"


def eve_comparisons(series, recs):
    """Night-before: [(title, partner, {"quiet mornings": items, "all mornings": items}, agreement, meta)], snow, per
    resort, pool and the stake (the groups of (e)), at each cell, eve against each partner's same valid hours.
    agreement: eve minus the partner on every morning both exist (forecast only; clock-change mornings left out)."""
    out = []
    qmap = quiet_mornings(recs)
    groups = [(s["name"], [s], False, s["kind"] == "collins" or bool(s.get("stated_clock")))
              for s in series if eve_series(s)]
    groups += [(f"Pool: {reg}", mem, True, True) for reg, mem in pools_of(series).items()]
    for title, mem, pooled, eligible in groups:
        names = {m["name"] for m in mem}
        for cname, clab in series_cells(mem[0]):
            rs = [r for r in recs if r["series"] in names and r["cell"] == cname and "eve" in r["fc"]]
            for p in EVE_PARTNERS:
                pk = f"{p} eve-hours"
                get_a, get_b = (lambda r: r["fc"]["eve"]), (lambda r, pk=pk: r["fc"][pk])
                agree = [r["fc"]["eve"] - r["fc"][pk] for r in rs if r["fc"]["eve"] is not None
                         and r["fc"][pk] is not None and not (r["kind"] == "resort" and clock_change(r["day"]))]
                out.append((f"{title} ({clab})", p, {"quiet mornings": pair_items([r for r in rs if qmap.get((r["series"], r["day"])) is True], get_a, get_b),
                                                      "all mornings": pair_items(rs, get_a, get_b)}, agree,
                            {"pooled": pooled, "eligible": eligible, "group": title}))
    return out


def agreement_line(diffs):
    if not diffs:
        return "Eve minus the partner on the same hours (forecast only): no mornings with both."
    return (f"Eve minus the partner on the same hours (forecast only, every morning with both): n={len(diffs)}, "
            f"mean {statistics.fmean(diffs):+.1f}\", median absolute {statistics.median(abs(x) for x in diffs):.1f}\".")


def eve_md(eve_items):
    out = ["## Night-before (eve) against the same hours of earlier runs, snow", "",
           "Eve: the 18z run of the day before the report morning, from its start (18Z) to the report (f00-f18 in standard "
           "time, f00-f17 in daylight time and at Collins). Each partner is the same valid hours of an earlier run: "
           "first24's (12z, 6 h older), short's (00z, 18 h older), long's (12z two days before, 30 h older). The report "
           "covers 24 h; its first 6 h (7 in daylight time and at Collins) are in neither forecast. **Scored only on quiet "
           f"mornings**: short's run over all of those hours, and first24's run over the six from its 12Z start (it has "
           f"no seventh hour at an 11Z end), both forecast under {QUIET_IN}\" of snow (chosen from forecasts at the rule's "
           "cell, never from what fell; the nearest cell and the pools use the same mornings); snow in them anyway still "
           "favours the larger forecast. On all mornings the same pairs are a description. The block test is (e)'s: the "
           "report clock stated, the same at both cells, a pooled comparison 20 distinct dates in each span. Meeting it "
           "is still a description here: `ROADMAP.md` §3's season-by-season check has not been run on these pairs. No binned table: an 18 h forecast against a 24 h report "
           "would read as a low bias. `research/PLAN.md` section 6, \"Night-before window\".", ""]
    labs = ("quiet mornings", "all mornings")
    res = {id(x): {lab: compare(x[2][lab], WET["asnow"], SUBSETS_SNOW) for lab in labs} for x in eve_items}
    for x in eve_items:
        for st in res[id(x)]["all mornings"].values():
            st["reading"] = NO_EVE_ALL
    for key in dict.fromkeys((x[4]["group"], x[1]) for x in eve_items):
        mem = [x for x in eve_items if (x[4]["group"], x[1]) == key]
        if mem[0][4]["pooled"]:
            for x in mem:
                pool_dates(res[id(x)]["quiet mornings"])
        e_verdicts([res[id(x)]["quiet mornings"] for x in mem], mem[0][4]["eligible"])
    for x in eve_items:                 # the pooled-and-2025-26 bar is (e)'s; ROADMAP §3 now asks season by season
        for st in res[id(x)]["quiet mornings"].values():
            if "reading:" in st["reading"]:
                st["reading"] = (st["reading"].replace("reading: a closer", f"{EVE_MET}, eve closer")
                                 .replace("reading: b closer", f"{EVE_MET}, {x[1]} closer") + EVE_PENDING)
    for x in eve_items:
        title, partner, items, agree, meta = x
        out += [f"### {title}: eve against {partner}'s same hours", ""]
        for lab in labs:
            out += [f"#### {lab}", ""]
            out += compare_lines(res[id(x)][lab], "eve", partner, 1, meta["pooled"]) + [""]
        out += [agreement_line(agree), ""]
    return out


def paired_md(b_items, e_items, labels, eve_items=()):
    out = ["# Short range, paired comparisons", "",
           "Same site-days, every member present (a pair missing one member is dropped from both sides). Shares of "
           "site-days closer (at a 0.1\" gauge a forecast is closer only if closer at both ends of the reading's step, "
           "else a tie), each side's mean error and median absolute error (inches). **The binomial counts storm "
           "blocks**, not site-days: blocks are drawn once per comparison on its all-days pairs, without regard to who "
           "was closer (a date is wet if any of the table's sites has an observation or either forecast of 0.10\"+ of "
           "water, 1\"+ in a snow table; each run of consecutive wet dates is a block, and so is each run of dry dates; "
           "a date with no pair ends a run); a block votes the majority of its non-tied site-days, and a block with none "
           "or an even split is tied and dropped. A reading needs 20 non-tied blocks before 2025-26 with P under 0.05, "
           "and 10 non-tied blocks in 2025-26 on the same side of half; anything less is a description.", ""]
    out += ["## (b) HRRR long against the Blend's lead 1, water", "",
            "HRRR: the 12z run of the day before the observation day, at the gauge's own cell (the stake: the rule's "
            "cell), 5 h newer than the Blend's 07z run, which is read at its site's grid point over the four 6 h totals "
            "nearest the day (1 to 2 h offset; `blend_score.core_daily`). No column is the Blend v5.x. **Findings only at "
            "co-located gauges (`CO_LOCATED_KM`) and Collins**; the others are printed for completeness.", ""]
    for name, items in b_items:
        text, allowed = labels.get(name, ("pairing unknown: printed for completeness, not for a finding", False))
        out += [f"### {name}: {text}", ""]
        out += compare_lines(b_verdicts(compare(items, WET["apcp"], SUBSETS_WATER), allowed), "HRRR", "Blend") + [""]
    out += ["## (e) Day 1 against day 2", "",
            "Resorts and Collins, snow: first24 (12z run of the day before the report) against long (12z run two days "
            "before): the 24 h pair (resort mornings in standard time, f00-f24 against f24-f48), the 23 h pair "
            "(daylight-time resort mornings and Collins all year, f00-f23 against long's f24-f47: **23 h against a 24 h "
            "report**) and both together; blocks are drawn on \"together\". At the gauges, water: short against long, "
            "**the weaker test** (a 12-hour difference with short straddling hour 24). A snow reading is printed only where "
            "obs.json states the report clock (the stake, Jackson, Steamboat, Arapahoe Basin, Copper and the pools) and only "
            "if it is the same at the rule's cell and the nearest cell; a pooled reading also needs 20 distinct dates in each "
            "span.", ""]
    labs = ("24 h pair", "23 h pair", "together")
    snow = [x for x in e_items if x[1] == "snow"]
    res = {id(x): {lab: compare(x[2][lab], WET["asnow"], SUBSETS_SNOW, block_items=x[2]["together"]) for lab in labs}
           for x in snow}
    for g in dict.fromkeys(x[3]["group"] for x in snow):       # a verdict is read over a group's cells together
        mem = [x for x in snow if x[3]["group"] == g]
        for lab in labs:
            if mem[0][3]["pooled"]:
                for x in mem:
                    pool_dates(res[id(x)][lab])
            e_verdicts([res[id(x)][lab] for x in mem], mem[0][3]["eligible"])
    for x in e_items:
        title, kind, items, meta = x
        out += [f"### {title}", ""]
        if kind == "snow":
            for lab in labs:
                out += [f"#### {lab}", ""]
                out += compare_lines(res[id(x)][lab], "first24", "long", 1, meta["pooled"]) + [""]
                out += [said_big_line(items[lab], meta["pooled"]), ""]
        else:
            out += compare_lines(compare(items, WET["apcp"], SUBSETS_WATER), "short", "long") + [""]
    if eve_items:
        out += eve_md(eve_items)
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- RRFS: a description only
RRFS_SOURCES = [   # (file label, first run, observation-day span or None for "to two days after the last run", head)
    ("retro-2024", hf.SOURCES["rrfs_retro"]["first_run"], RETRO_DAYS,
     "RRFS v1 retrospective, Jan 8 to Feb 8 2024 (beside HRRR and the Blend)"),
    ("ops-2026-27", hf.SOURCES["rrfs_ops"]["first_run"], None,
     "RRFS 2026-27 (NOAA's pre-launch parallel to Nov 2, operational from Nov 3 2026): unpaired until matching runs are pulled"),
]


def rrfs_days(T, span, first_run):
    """Observation days to try for one RRFS file: the span, or from the date of its first run (a SNOTEL or Collins
    day S takes first24 from the 12z run of S, short from the 00z run of S) to two days after its last run (a resort
    morning M takes long from the 12z run of M-2). A day whose window has no run is counted as missing, not listed."""
    if span:
        a, b = span
    else:
        runs = sorted({k[0] for k in T})
        if not runs:
            return []
        a = first_run.date()
        b = dt.datetime.strptime(runs[-1], "%Y%m%d%H").date() + 2 * DAY
    out, d = [], a
    while d <= b:
        out.append(d)
        d += DAY
    return out


def rrfs_rows(rrecs, hrecs, core, series):
    """Listed RRFS days: one per (series, cell, window, day) with an observation and the RRFS window, with HRRR's
    window and (water) the Blend's lead 1 beside it where they exist, else 'unpaired'."""
    hidx = {(r["series"], r["cell"], r["day"]): r for r in hrecs}
    by = {s["name"]: s for s in series}
    out = []
    for r in rrecs:
        for w in WINDOWS:
            if r["obs"] is None or r["fc"].get(w) is None:
                continue
            h = hidx.get((r["series"], r["cell"], r["day"]))
            s = by[r["series"]]
            bv = bl.core_daily(core, s["site"], r["day"], s["blend_clock"], 1) if s["var"] == "apcp" else None
            out.append({"series": r["series"], "kind": r["kind"], "cell": r["cell"], "window": w, "day": r["day"],
                        "period": r["period"], "rrfs": r["fc"][w], "hrrr": h["fc"].get(w) if h else None, "blend": bv,
                        "obs": r["obs"], "var": r["var"]})
    return out


def rrfs_list_md(rows, title, terrain):
    def v(x, var):
        return "unpaired" if x is None else (f"{x:.2f}" if var == "apcp" else f"{x:.1f}")
    out = [title, "",
           "**A description only:** days listed with n; no bins, no rates, never evidence for a rule card. RRFS at the "
           "same cells and windows as HRRR (same grid; its own terrain there differs, below). The rain/snow line is not "
           "tested by a water total. Inches; snow is each model's own snowfall. \"unpaired\": no matching run pulled.",
           "", *terrain, ""]
    for period in [p[3] for p in RRFS_SOURCES]:
        pr = [r for r in rows if r["period"] == period]
        out += [f"## {period}", ""]
        for key in sorted({(r["series"], r["cell"], r["window"]) for r in pr}):
            g = sorted([r for r in pr if (r["series"], r["cell"], r["window"]) == key], key=lambda r: r["day"])
            var = g[0]["var"]
            cell = "nearest cell" if key[1] == "nearest" or g[0]["kind"] == "snotel" else "rule's cell"
            out += [f"### {key[0]}, {key[2]} ({cell}): n={len(g)}", "",
                    "| day | RRFS | HRRR | Blend lead 1 | observed |", "|---|---|---|---|---|"]
            out += [f"| {r['day']} | {v(r['rrfs'], var)} | {v(r['hrrr'], var)} | "
                    f"{v(r['blend'], var) if var == 'apcp' else '–'} | {v(r['obs'], var)} |" for r in g]
            out.append("")
    return "\n".join(out) + "\n"


def rrfs_counts_lines(rows):
    out = ["| period | series | cell | window | days listed |", "|---|---|---|---|---|"]
    c = {}
    for r in rows:
        k = (r["period"].split(" (")[0], r["series"], r["cell"], r["window"])
        c[k] = c.get(k, 0) + 1
    out += [f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {n} |" for k, n in sorted(c.items())]
    return out


def terrain_lines(ctab_r):
    out = ["| point | HRRR cell (dj, di) | HRRR terrain, m | " + " | ".join(f"RRFS {lab} terrain, m" for lab in ctab_r) + " |",
           "|---|---|---|" + "---|" * len(ctab_r)]
    first = next(iter(ctab_r.values()), [])
    for i, r in enumerate(first):
        out.append(f"| {r['point']} | {r['cell'][0]}, {r['cell'][1]} | {r['hgt']:,.0f} | " +
                   " | ".join(f"{t[i]['rrfs_hgt']:,.0f}" for t in ctab_r.values()) + " |")
    return out


# ---------------------------------------------------------------- coverage (counts only)
def coverage_lines(recs, series, title, split=True, eve=False):
    """Site-days scored (before 2025-26 / 2025-26, or in all with split=False) and out by first reason, per series,
    cell and window. Uses only whether each value exists."""
    head = "scored: before 2025-26 / 2025-26" if split else "scored"
    out = [f"## {title}", "", f"| series | cell | window | {head} | out, by first reason |",
           "|---|---|---|---|---|"]
    for s in series:
        for cname, _ in series_cells(s):
            rs = [r for r in recs if r["series"] == s["name"] and r["cell"] == cname]
            for w in WINDOWS + (LONG_23,) + (EVE_KINDS + QUIET_KINDS if eve else ()):
                if w not in WINDOWS and not any(w in r["fc"] for r in rs):
                    continue
                pre = held = 0
                why = {}
                for r in rs:
                    x = out_reason(r, w)
                    if x is None:
                        if r["season"] < STRESS:
                            pre += 1
                        else:
                            held += 1
                    else:
                        x = re.sub(r"gauge correction \(.*\)", "gauge correction", x)
                        why[x] = why.get(x, 0) + 1
                wl = f"{w} (available, not scored)" if w in EVE_KINDS + QUIET_KINDS else w
                out.append(f"| {s['name']} | {cname} | {wl} | {f'{pre} / {held}' if split else pre + held} | "
                           + ("; ".join(f"{k}: {n}" for k, n in sorted(why.items())) or "none") + " |")
    if eve:
        out += ["", "Eve rows (eve, the eve-hours and the two morning spans; snow at the resorts and the stake only) count "
                "mornings where that one forecast and the report both exist: availability, not what is scored. Eve pairs "
                "are scored on quiet mornings only; their blocks are in the next table."]
    return out


def block_count_lines(b_items, e_items, eve_items=()):
    """Blocks per comparison (all-days pairs), before 2025-26 / 2025-26: counts of runs only (who was closer is not used)."""
    def cnt(items, thr):
        bmap = blocks(items, thr)
        pre = {bmap[it["day"]] for it in items if it["season"] < STRESS}
        held = {bmap[it["day"]] for it in items if it["season"] >= STRESS}
        return f"{len(items)} pairs; {len(pre)} / {len(held)} blocks"
    out = ["## Storm blocks per comparison (all-days pairs; before 2025-26 / 2025-26)", "",
           "| comparison | pairs and blocks |", "|---|---|"]
    out += [f"| (b) {n} | {cnt(items, WET['apcp'])} |" for n, items in b_items]
    for title, kind, items, _ in e_items:
        if kind == "snow":
            out.append(f"| (e) {title}, together (24 h pairs {len(items['24 h pair'])}, 23 h pairs {len(items['23 h pair'])}) | "
                       f"{cnt(items['together'], WET['asnow'])} |")
        else:
            out.append(f"| (e) {title} | {cnt(items, WET['apcp'])} |")
    for title, partner, items, _, _ in eve_items:
        for lab, its in items.items():
            out.append(f"| eve against {partner}, {title}, {lab} | {cnt(its, WET['asnow'])} |")
    return out


def cell_table_lines(ctab):
    out = ["| point | H, m (source) | cell (dj, di) | km | terrain, m | nearest cell terrain, m |", "|---|---|---|---|---|---|"]
    out += [f"| {r['point']} | {r['H']:,} ({r['H_src']}) | {r['cell'][0]}, {r['cell'][1]} | {r['km']:.1f} | "
            f"{r['hgt']:,.0f} | {r['nearest_hgt']:,.0f} |" for r in ctab]
    return out


# ---------------------------------------------------------------- CLI
def check_private_out(path, public=()):
    """The private day list may never be written inside this repository, nor in a public tree (`public`: the data
    checkout and the output folder, both published to research-data)."""
    p = pathlib.Path(path).resolve()
    repo = HERE.parent.resolve()
    if p == repo or repo in p.parents:
        raise SystemExit(f"--private-out {p} is inside the repository: refused (private daily rows are never committed)")
    for q in (pathlib.Path(x).resolve() for x in public):
        if p == q or q in p.parents:
            raise SystemExit(f"--private-out {p} is inside {q}, which is published: refused (private daily rows "
                             "are never mixed with the public results)")
    return p


def pairing_labels(root, series, core):
    """{water series name: (pairing label, finding allowed)} from blend_score's per-gauge geometry; {} if it cannot be
    built (paired_md then allows no finding in (b)). Allowed: the stake, and a gauge labelled co-located."""
    labels = {}
    try:
        meta = bl.gauge_meta(root, [{"name": s.get("gauge_name", s["name"]), "site": s["site"]}
                                    for s in series if s["var"] == "apcp"])
        geo = bl.gauge_geometry(meta, bl.grid_points(root), (core,))
    except (ValueError, KeyError, TypeError) as e:
        print(f"pairing labels unavailable: {type(e).__name__}: {e}", file=sys.stderr)
        return labels
    for s in series:
        if s["var"] != "apcp":
            continue
        g = geo["gauges"].get(s.get("gauge_name", s["name"]))
        if g is None:
            labels[s["name"]] = ("pairing unknown: printed for completeness, not for a finding", False)
            continue
        km = "distance unknown" if g["km"] is None else f"{g['km']:.2f} km to the Blend's grid point"
        if s["kind"] == "collins":
            labels[s["name"]] = (f"{g['cut']} ({km}); the stake: findings allowed", True)
        elif g["label"] == "co-located":
            labels[s["name"]] = (f"{g['cut']} ({km})", True)
        else:
            labels[s["name"]] = (f"{g['cut']} ({km}): printed for completeness, not for a finding", False)
    return labels


def load_everything(root, resort_paths):
    obs_cfg = json.loads((HERE / "obs.json").read_text(encoding="utf-8"))
    hpoints = json.loads((HERE.parent / "research" / "hrrr_points.json").read_text(encoding="utf-8"))
    points = load_points(sorted((root / "hrrr").glob("points-*.csv")))
    ctab = cell_table(points, obs_cfg, hpoints)
    ctab_r = {lab: cell_table(points, obs_cfg, hpoints, load_points([root / "rrfs_det" / f"points-{lab}.csv"]))
              for lab, *_ in RRFS_SOURCES if (root / "rrfs_det" / f"points-{lab}.csv").exists()}
    cells = {r["point"]: {"scored": r["cell"], "nearest": (0, 0)} for r in ctab}
    extra = {p: {c["scored"]} for p, c in cells.items() if c["scored"] != (0, 0)}
    T = load_totals(root, "hrrr", [season_name(y) + x for y in HRRR_SEASONS for x in ("", "-18z", "-eve")], extra)
    obs = root / "backtest" / "obs"
    snotel = snotel_obs(obs / "snotel_daily.csv")
    collins = collins_obs(obs / "alta_collins_daily.csv") if (obs / "alta_collins_daily.csv").exists() else None
    resorts = resort_obs(resort_paths) if resort_paths else {}
    series = build_series(obs_cfg, cells, snotel, collins, resorts)
    recs = build_records(series, T, population())
    core = bl.load_product(root, "core")
    rrecs = []
    for lab, first, span, head in RRFS_SOURCES:
        Tl = load_totals(root, "rrfs_det", [lab], extra)
        for r in build_records(series, Tl, rrfs_days(Tl, span, first), first_run=first):
            r["period"] = head
            r["why_fc"] = {k: (v.replace("the first HRRR v4 run (not pulled)", "the pull's first run") if v else v)
                           for k, v in r["why_fc"].items()}
            rrecs.append(r)
    return {"series": series, "recs": recs, "rrecs": rrecs, "core": core, "ctab": ctab, "ctab_r": ctab_r,
            "labels": pairing_labels(root, series, core), "resorts_given": bool(resorts)}


def build_reports(d):
    series, recs = d["series"], d["recs"]
    b = b_comparisons(series, recs, d["core"])
    e = e_comparisons(series, recs)
    v = eve_comparisons(series, recs)
    rrows = rrfs_rows(d["rrecs"], recs, d["core"], series)
    public = [r for r in rrows if r["kind"] in ("snotel", "collins")]
    private = [r for r in rrows if r["kind"] not in ("snotel", "collins")]
    terrain = terrain_lines(d["ctab_r"])
    rr = rrfs_list_md(public, "# Short range: RRFS beside HRRR and the Blend at the gauges and the stake ((d), (f))", terrain)
    if d["resorts_given"]:
        rr += ("\n## Resorts: days listed (counts; the day list holds private daily rows and is written only with "
               "--private-out, outside the repository)\n\n" + "\n".join(rrfs_counts_lines(private)) + "\n")
    reports = {"water.md": water_md(series, recs), "snow.md": snow_md(series, recs),
               "paired.md": paired_md(b, e, d["labels"], v), "rrfs.md": rr}
    priv = rrfs_list_md(private, "# PRIVATE: RRFS at the resorts, day by day (never publish or commit)", terrain) if private else None
    return reports, priv, b, e, v


def coverage_md(d, b, e, reports, v=()):
    out = ["# Short-range scorer coverage (counts only)", "",
           "Site-days of the population (ski days Nov 15 to Apr 15 from 2020-12-02; resorts by report morning) scored per "
           "series, cell and window, and those left out by their first reason (order: clock-change morning, the "
           "observation's reason, the forecast's). No forecast or observed value is used here except to draw the storm "
           "blocks, whose counts are printed without who was closer.", ""]
    if not d["resorts_given"]:
        out += ["**Resorts not scored: no --resorts files given.**", ""]
    out += ["## Cells (rebuilt from the points files)", "", *cell_table_lines(d["ctab"]), ""]
    if d["ctab_r"]:
        out += ["RRFS terrain at the same cells:", "", *terrain_lines(d["ctab_r"]), ""]
    out += ["## Steps and gauge corrections", "", *steps_lines(d["series"]), ""]
    out += coverage_lines(d["recs"], d["series"], "HRRR, six seasons", eve=True) + [""]
    out += block_count_lines(b, e, v) + [""]
    for _, _, _, head in RRFS_SOURCES:
        out += coverage_lines([r for r in d["rrecs"] if r["period"] == head], d["series"], f"RRFS: {head}", split=False) + [""]
    out += ["## Tables built in memory (not written by `coverage`)", "", "| file | characters |", "|---|---|"]
    out += [f"| {k} | {len(v):,} |" for k, v in sorted(reports.items())]
    return "\n".join(out) + "\n"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Short-range scorer (research/PLAN.md section 6, Scorer design)")
    ap.add_argument("cmd", choices=["coverage", "score"])
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--resorts", nargs="*", default=[])
    ap.add_argument("--private-out")
    a = ap.parse_args(argv)
    if a.cmd == "score" and not a.reviewed:
        sys.exit("score refused: pass --reviewed only after the scoring code has been reviewed (design before results)")
    priv_dir = check_private_out(a.private_out, (a.data, a.out)) if a.private_out else None
    d = load_everything(pathlib.Path(a.data), a.resorts)
    reports, priv, b, e, v = build_reports(d)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "coverage":
        text = coverage_md(d, b, e, reports, v)
        (out / "coverage.md").write_text(text, encoding="utf-8")
        return text
    for name, text in reports.items():
        (out / name).write_text(text, encoding="utf-8")
    if priv_dir and priv:
        priv_dir.mkdir(parents=True, exist_ok=True)
        (priv_dir / "rrfs_resort_days.md").write_text(priv, encoding="utf-8")
    return None


if __name__ == "__main__":
    main()
