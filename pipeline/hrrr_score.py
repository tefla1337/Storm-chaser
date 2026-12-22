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

    hrrr_score.py nbm-shape <data_dir> <out_dir> --resorts F1 F2
        PLAN section 10, step 0: writes nbm-shape.md (counts only; no closeness is computed anywhere in this mode).
        `coverage` prints the same section in coverage.md where <data_dir> holds blend/asnow.
    hrrr_score.py score ... --reviewed --nbm
        also adds section 10 ("Short range against NBM") to paired.md; only after its step 0 was reviewed. Without --nbm
        the four files are as before.

    hrrr_score.py nbm-same-shape <data_dir> <out_dir> --resorts F1 F2
        PLAN section 10, "The same-time rerun", step 0: writes nbm-same-shape.md (counts only; no closeness and no tie
        count). `coverage` prints the same section in coverage.md where <data_dir> holds blend/asnow1h.
    hrrr_score.py score ... --reviewed --nbm-same
        also adds "Short range against NBM, same time" to paired.md; only after that step 0 was reviewed. Refused while a
        run-day of the four seasons is neither stored whole nor named in the missing list.

    hrrr_score.py nbm-storm-shape <data_dir> <out_dir> --resorts F1 F2
        PLAN section 10, "Storm nights", step 0: writes nbm-storm-shape.md (counts, and forecast against forecast; no
        report's value is read, only whether a report exists).
    hrrr_score.py score ... --reviewed --nbm-storm
        also adds "Short range against NBM, storm nights" to paired.md; only after that step 0 was reviewed. Refused as
        --nbm-same is.

"Design before results": `score` refuses to run without --reviewed (as backtest_score.py and blend_score.py).
`coverage` never sets a forecast beside an observation in what it writes.

<data_dir> is a checkout of the research-data branch:
    hrrr/<season>.csv, <season>-block.csv, points-<season>.csv   (pipeline/hrrr_archive_fetch.py; 2020-21..2025-26)
    hrrr/<season>-18z*.csv, <season>-eve*.csv                      (18z runs; the eve leads of the 00z/12z runs)
    rrfs_det/retro-2024*.csv, ops-2026-27*.csv, points-*.csv
    backtest/obs/snotel_daily.csv, alta_collins_daily.csv        (question 1's gauges; the climo lane's Collins cache)
    blend/core/<season>.csv, *-stats.json                          (the Blend's lead 1 for (b); blend_score.py)
    blend/asnow/<season>.csv                                       (section 10's N: NBM's snowfall, 06z run, metres)
    blend/asnow1h/<00|12|18>z/<season>.csv, -missing.csv, -stats.json   (the rerun's N': the same field, 1 h periods, by run)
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
  Short range against NBM (PLAN section 10, fixed Dec 22 2026 before any pair was computed; the nbm_* functions): H (HRRR),
    N (NBM 06z of d, exact 1 h periods, formula_fit.load_asnow) and X = (H + N) / 2 on the same rows in W1 (first24), W2 (eve)
    and W3 (overnight: the 00z run of d+1). Not in the plan's words, chosen here: a season that counts with an even block
    vote is not "the other way" (as the eve recount); a pass's bias label prints if the pattern holds at either cell, named; N's
    gap rate is over mornings with a report and H (and quiet, in a quiet view); reasons out are in the order report, H,
    not quiet, N; under 20 blocks at either cell puts a cell on step 0's list; no outcome is read unless the
    Colorado pool holds all three resorts.
  Short range against NBM, same time (PLAN section 10, "The same-time rerun", fixed Dec 22 2026 before any same-time value
    was set beside a report; the same_* functions): N' is NBM's run of H's own start hour at H's own point, X' = (H + N') / 2;
    inside the code the members keep the letters H, N and X. Not in the plan's words, chosen here: "survives" needs the
    same member to pass again, not only the same cell and pair; the eight first-reading passes are the published ones
    (SAME_FIRST), checked against a rebuild; (a)'s rows need the report, N' and N, not H, its cuts are on either of N' and N
    and its blocks are drawn from those three; where H and X' pass in one night window at different cuts, X' against H is
    read at 3"+; (c) prints for W1, W2-quiet and W3; any cell, season or big-day group under NBM_MIN_PRINT rows prints its
    count only, votes and shares included; a stored row whose run hour or valid hours do not fit its lead is refused.
  Short range against NBM, storm nights (PLAN section 10, "Storm nights", fixed Dec 22 2026 before any value of its kind was
    set beside a report; the storm_* functions). Not in the plan's words, chosen here: step 0 draws its blocks from H* and
    N* alone, because it may print nothing built from a report's value (the scored page draws them from the report too, as
    the plan says); all nights and afternoon snow leave out mornings whose quiet-day flag is unknown; afternoon snow is
    decided at the rule's cell, as storm nights are; a vote that goes to or from a tie between D_H and D_N counts as
    changed; the noise rule is not read on under NBM_MIN_PRINT rows; blocks stay those of D under every other daytime
    estimate; gaps are counted over storm nights with a report and O_H; no given-the-forecast table prints (none is asked for);
    means built from reports print from STORM_MIN_VALUES rows, not five; the power line prints this page's own counts, not the design review's looser 135 on 91.
  Private reports (PR 131 review; every section since Dec 22 2026): a mean, median, percentile or correlation built from a private
    resort's reports is withheld from the public page at every row count (counts, votes, shares, P and labels stay; the public
    stake prints whole). The whole pages are written as snow-full.md and paired-full.md to --private-out only.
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
NBM_KINDS = ("overnight", "short evening")           # PLAN section 10: W3's H, and the 18Z-00Z test of a quiet day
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
             "first24 morning": (at(m1, 12), 0, 6),
             "overnight": (at(end.date(), 0), 0, he),
             "short evening": (at(m1, 0), 18, 24)}
    return spans[kind]


def window_value(T, end, kind, point, cell, var, first_run=FIRST_RUN):
    """(inches, None) or (None, reason) for one window of one observed 24 h ending at `end`."""
    if kind == LONG_23:
        run, _, _ = hf.forecast_window(end, "long")
        a, b = 24, 47
    elif kind in EVE_KINDS + QUIET_KINDS + NBM_KINDS:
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


def binned_table(rows, var, pooled=False, private=True):
    """Rows of one (series or pool, cell, window): one line per forecast bin, the season columns and the bias reading."""
    labels, fn = bins_for(var)
    cols = season_cols()
    out = ["| forecast bin | " + " | ".join(c[0] for c in cols) + " | bias reading |", "|---|" + "---|" * (len(cols) + 1)]
    readings = {}
    for b in labels:
        rb = [r for r in rows if fn(r["fc_in"]) == b]
        readings[b] = bias_reading([r for r in rb if r["season"] < STRESS], [r for r in rb if r["season"] >= STRESS], pooled)
        out.append(f"| {b} | " + " | ".join((hide_cell if private else cell_text)([r for r in rb if c[1](r)], pooled) for c in cols) + f" | {readings[b]} |")
    return out, readings


def big_day_line(rows, pooled=False, cols=None):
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
    return ["| span | big days |", "|---|---|"] + [f"| {c[0]} | {part([r for r in rows if c[1](r)])} |" for c in cols or season_cols()]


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


WITHHELD = "withheld (private reports)"
PUBLIC_STAKE = "Alta-Collins (stake) snow"                 # the only snow series here whose daily values are public
_HIDE = re.compile("\u27e6([^\u27e6\u27e7]*)\u27e7")          # marks a value built from private reports until the page is written


def hide(text, sites):
    """`text`, a value built from reports, marked to be withheld unless every report is the public stake's."""
    return text if set(sites) == {PUBLIC_STAKE} else f"\u27e6{text}\u27e7"


def hide_cell(rs, pooled):
    """cell_text with its count kept and the rest under hide()."""
    if not rs:
        return "none"
    n, rest = cell_text(rs, pooled).split(": ", 1)
    return f"{n}: " + hide(rest, (r.get("site") for r in rs))


def page(text, full=False):
    """The page as published (marked values withheld), or whole for --private-out."""
    return _HIDE.sub(r"\1" if full else WITHHELD, text)


def compare_lines(res, a_name, b_name, nd=2, pooled=False, private=True):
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
                       f"{pct(s['tie'])} | " + hide(f"{mark(s['mean_a'])} | {mark(s['mean_b'])} | {fmt(s['mae_a'], nd)} | "
                       f"{fmt(s['mae_b'], nd)}", () if private else (PUBLIC_STAKE,)) + f" | {s['blocks']} ({s['va']} / {s['vb']}) | {s['p']:.3g} |")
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
                t, rd = binned_table(rows, "apcp", private=False)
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


def snow_md(series, recs, full=False):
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
                t, rd = binned_table(rows, "asnow", pooled, private=names != {PUBLIC_STAKE})
                out += t + [""] + big_day_line(rows, pooled) + [""]
                by_cell.append((cname, rd))
            if s0["kind"] in ("resort", "collins"):
                out += readings_note(by_cell) + [""]
    return page("\n".join(out) + "\n", full)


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
            out += compare_lines(res[id(x)][lab], "eve", partner, 1, meta["pooled"], meta["group"] != PUBLIC_STAKE) + [""]
        out += [agreement_line(agree), ""]
    return out


def paired_md(b_items, e_items, labels, eve_items=(), full=False):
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
        out += compare_lines(b_verdicts(compare(items, WET["apcp"], SUBSETS_WATER), allowed), "HRRR", "Blend", private=False) + [""]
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
                out += compare_lines(res[id(x)][lab], "first24", "long", 1, meta["pooled"], meta["group"] != PUBLIC_STAKE) + [""]
                out += [said_big_line(items[lab], meta["pooled"]), ""]
        else:
            out += compare_lines(compare(items, WET["apcp"], SUBSETS_WATER), "short", "long", private=False) + [""]
    if eve_items:
        out += eve_md(eve_items)
    return page("\n".join(out) + "\n", full)


# ---------------------------------------------------------------- short range against NBM (PLAN section 10)
NBM_CYCLE = "06"                           # N is the 06z run of d only
NBM_SEASONS = (2022, 2023, 2024, 2025)     # readings; the two seasons before print beside as a description
NBM_EARLY = (2020, 2021)
NBM_SPAN, NBM_EARLY_SPAN = "2022-23 to 2025-26", "2020-21 and 2021-22"
NBM_READ = ("Alta-Collins (stake) snow", "Jackson Hole", "Steamboat", "Arapahoe Basin", "Copper Mountain")
NBM_DESC = ("Grand Targhee", "Aspen Snowmass", "Winter Park")
NBM_POOL = ("Steamboat", "Arapahoe Basin", "Copper Mountain")
POOL_CO = "Pool: Colorado"
NBM_H = {"W1": "first24", "W2": "eve", "W3": "overnight"}      # each window's HRRR span
NBM_START_H = {"W1": 6, "W2": 12, "W3": 18}                    # the window's start, hours after 06Z of d
NBM_VIEWS = (   # (key, window, which mornings, may hold readings, heading)
    ("W1", "W1", "all", True, "W1, morning before (12Z of the day before to the report; N 6 h older than H): all mornings"),
    ("W2-quiet", "W2", "quiet", True, "W2, eve (18Z to the report; N 12 h older than H): quiet mornings"),
    ("W2-all", "W2", "all", False, "W2, eve: all mornings (a description: the report's first 6 or 7 h are in neither forecast)"),
    ("W3", "W3", "quiet day", False, "W3, overnight (00Z to the report; N 18 h older than H): quiet days (a description, never a reading)"),
)
NBM_CUTS = (("all days", None), ('either says 3"+', 3.0), ('either says 6"+', 6.0))   # either of H or N, never X
NBM_PAIRS = (("H", "N"), ("X", "N"), ("X", "H"))               # the third is a description
NBM_PRIMARY = ("W1", POOL_CO, 'either says 3"+')
SEASON_MIN_N, SEASON_MIN_BLOCKS, SEASONS_COUNT = 10, 3, 3      # ROADMAP section 3
NBM_GAP_MAX = 0.15
NBM_QUIET_MAX = {"Alta-Collins (stake) snow": 693, "Jackson Hole": 595, POOL_CO: 1993}   # section 6's quiet pairs, six seasons
NBM_POWER = (
    "**Power, stated before the run (independent blocks, simulated).** The nearest published cell (Colorado pool, 3\"+, day 1 against "
    "day 2) had 92 non-tied blocks in six seasons, so about 60 in four; a pass then needs 39 to 21. If one side truly wins "
    "60% of blocks the full rule passes about one time in five; at 65%, about half; at 70%, three in four. \"Not shown\" "
    "is the likely result even for a real, modest edge, and is never read as \"equal\".")
NBM_PULL = ("the same-time NBM pull (1 h snowfall from the 12z, 18z and 00z runs at the resort points HRRR uses, forecast "
            "only, sized first; never dispatched without Aybars's yes)")
NBM_OUTCOMES = {
    1: ("NBM closer", "Proposal: a morning-before amount leans on NBM, and the brief's short-range wording says the older NBM "
        "run was closer than HRRR and the mix; HRRR and RRFS stay for timing. The wording quotes NBM at its `flow.json` point "
        "(up to 7 km from two of the resorts); a different place may be part of why it sat nearer. No pull."),
    2: ("The mix closer than NBM", f"Proposal: a scored shadow line for the mix on the live card, not a rule, and {NBM_PULL}."),
    3: ("HRRR closer than NBM", f"Proposal: a shadow line for HRRR's number and {NBM_PULL}. A `model-trust.md` line only after a "
        "same-time, same-place comparison."),
    4: ("NBM closer than one of them", "Proposal: no change to current practice."),
    5: ("Shown only in the eve window", "Not separable from 12 h of newer information; other mornings than W1's. Proposal: "
        f"{NBM_PULL}."),
    6: ("Not shown", "No change to current practice. This does not say the three are equal."),
}


def nbm_value(asnow, site, end, window):
    """(inches, None) or (None, reason): NBM's 06z run of d (the date before the end's), the exact 1 h periods from
    the window's start to `end`, summed at the site's one grid point. asnow: formula_fit.load_asnow (metres). A
    6 h period is never read; a missing hour gives no value."""
    d = end.date() - DAY
    last = end.hour + 18                                       # hours from 06Z of d to the end: 30 or 29
    e = asnow.get(d)
    if e is None:
        return None, "no N: no 06z run stored"
    if e["cycles"] != {NBM_CYCLE}:
        return None, "no N: the stored run is not the 06z run"
    v = [e["vals"].get((site, h, h + 1)) for h in range(NBM_START_H[window], last)]
    if any(x is None for x in v):
        return None, "no N: a 1 h period is missing"
    return math.fsum(v) * _ff().M_TO_IN, None


def _ff():
    import formula_fit                                         # reads this module lazily too; NBM's asnow reader and factor
    return formula_fit


def nbm_records(series, recs, T, asnow, first_run=FIRST_RUN, names=NBM_READ + NBM_DESC):
    """The records of build_records at the section's series, each with H and N (or the reason) per window and, decided at the
    rule's cell from forecasts only, whether the morning is quiet (section 6) and the day is quiet (W3)."""
    by = {s["name"]: s for s in series if s["name"] in names and eve_series(s)}
    qm, qd, out, nval = quiet_mornings(recs), {}, [], {}
    for r in recs:
        s = by.get(r["series"])
        if s is None:
            continue
        end, cell = obs_end(s["kind"], r["day"]), s["cells"][r["cell"]]
        fc, why = dict(r["fc"]), dict(r["why_fc"])
        for k in NBM_KINDS:
            fc[k], why[k] = window_value(T, end, k, s["point"], cell, s["var"], first_run)
        key = (r["series"], r["day"])
        if r["cell"] == "scored":
            q, ev = qm.get(key), fc["short evening"]
            qd[key] = False if q is False or (ev is not None and ev >= QUIET_IN - 1e-9) else None if q is None or ev is None else True
        H = {w: fc[k] for w, k in NBM_H.items()}
        for w in NBM_H:
            if (key, w) not in nval:
                nval[key, w] = nbm_value(asnow, s["site"], end, w)
        out.append(dict(r, H=H, why_H={w: f"no H: {why[k]}" for w, k in NBM_H.items()},
                        N={w: nval[key, w][0] for w in NBM_H}, why_N={w: nval[key, w][1] for w in NBM_H}))
    for r in out:
        r["quiet"] = {"quiet": qm.get((r["series"], r["day"])), "quiet day": qd.get((r["series"], r["day"])), "all": True}
    return out


def nbm_out(r, view):
    """The first reason a record is out of a view, None if it is a row: the report's reason, H's, not a quiet morning, N's."""
    _, w, which, _, _ = view
    if r["why_obs"]:
        return r["why_obs"]
    if r["H"][w] is None:
        return r["why_H"][w]
    if r["quiet"][which] is not True:
        return f"not a {which}{'' if which == 'quiet day' else ' morning'}" + (" (unknown)" if r["quiet"][which] is None else "")
    return r["why_N"][w]


def nbm_rows(nrecs, view, names, cell):
    """The rows of one view, series (or pool) and cell: every one has the report, H, N and X = (H + N) / 2."""
    out = []
    for r in nrecs:
        if r["series"] in names and r["cell"] == cell and nbm_out(r, view) is None:
            h, n = r["H"][view[1]], r["N"][view[1]]
            out.append({"site": r["series"], "day": r["day"], "season": r["season"], "end_h": r["end_h"], "obs": r["obs"],
                        "H": h, "N": n, "X": (h + n) / 2, "step": r["step"]})
    return out


def nbm_cut(rows, cut):
    return [r for r in rows if cut is None or max(r["H"], r["N"]) >= cut - 1e-9]


def nbm_blocks(rows):
    """Section 6's blocks, drawn once on a view's all-days table from the report, H and N; every cut and pair keeps them."""
    return blocks([dict(r, a=r["H"], b=r["N"]) for r in rows], WET["asnow"])


def nbm_groups(series):
    """[(title, [series], pooled, may hold readings)]: the five reading series, the Colorado pool, the descriptions."""
    by = {s["name"]: s for s in series if eve_series(s)}
    out = [(n, [by[n]], False, by[n]["kind"] == "collins" or bool(by[n].get("stated_clock"))) for n in NBM_READ if n in by]
    mem = [s for s in pools_of(series).get("Colorado", []) if s["name"] in NBM_POOL]
    if mem:
        out.append((POOL_CO, mem, True, {m["name"] for m in mem} == set(NBM_POOL)))
    return out + [(n, [by[n]], False, False) for n in NBM_DESC if n in by]


def nbm_test(rows, pair, bmap, pooled):
    """One pair at one cell (rows already cut): the four reading seasons together, each season, and the two earlier
    ones; win = the member that meets the pass rule at this cell, else None with why."""
    a, b = pair
    its = [dict(r, a=r[a], b=r[b]) for r in rows]
    all4 = stats_on([i for i in its if i["season"] in NBM_SEASONS], bmap)
    seas = {y: stats_on([i for i in its if i["season"] == y], bmap) for y in NBM_EARLY + NBM_SEASONS}
    win = why = None
    lead, trail = ("va", "vb") if all4["va"] > all4["vb"] else ("vb", "va")
    counts = [y for y in NBM_SEASONS if seas[y]["n"] >= SEASON_MIN_N and seas[y]["blocks"] >= SEASON_MIN_BLOCKS]
    if all4["n"] < MIN_N:
        why = "under 20 site-days"
    elif all4["va"] + all4["vb"] < MIN_BLOCKS_PRE:
        why = "under 20 non-tied blocks"
    elif all4["p"] >= P_MAX:
        why = "P not under 0.05"
    elif pooled and all4["dates"] < MIN_DATES:
        why = "under 20 distinct dates"
    elif len(counts) < SEASONS_COUNT:
        why = "under three seasons count"
    elif any(seas[y][trail] > seas[y][lead] for y in counts):
        why = "a season that counts votes the other way"
    else:
        win = a if lead == "va" else b
    return {"all4": all4, "seasons": seas, "early": stats_on([i for i in its if i["season"] in NBM_EARLY], bmap),
            "counts": counts, "win": win, "why": why}


def nbm_winner(tests):
    """The member that passes at every cell given (the rule's and the nearest), or None."""
    w = {t["win"] for t in tests}
    return w.pop() if len(w) == 1 else None


def nbm_favours(tests, pair):
    """The member with more non-tied block votes at every cell given (a sign, not a test), or None."""
    side = {pair[0] if t["all4"]["va"] > t["all4"]["vb"] else pair[1] if t["all4"]["vb"] > t["all4"]["va"] else None for t in tests}
    return side.pop() if len(side) == 1 else None


def nbm_bias(rows, pair, win):
    """'says less', 'says more' or None for a pass, on one cell's rows of the reading seasons."""
    rs = [r for r in rows if r["season"] in NBM_SEASONS]
    lose = pair[1] if win == pair[0] else pair[0]
    w, l, o = (statistics.fmean(r[k] for r in rs) for k in (win, lose, "obs"))
    if w < l and o < min(w, l):
        return "says less"
    if w > l and o > max(w, l):
        return "says more"
    return None


def nbm_labels(rows_by_cell, pair, win, title, steamboat):
    """The labels of a pass. steamboat: the member Steamboat alone favours at both cells (same view, cut and pair)."""
    out = []
    for clab, rows in rows_by_cell:
        b = nbm_bias(rows, pair, win)
        if b:
            out.append(f"bias: {b} ({clab})")
    if win in ("H", "X"):
        if title in ("Arapahoe Basin", "Copper Mountain", POOL_CO) and steamboat != win:
            out.append("place: N is read 6 to 7 km from two of the resorts, and Steamboat does not agree")
        out.append("age: N is the older run")
    return out


def nbm_outcome(h_n, x_n, x_h_favours, eve_pass):
    """The ordered list of section 10, first match wins: 1 to 6, for any combination. h_n: who passes H against N in the primary
    cell ('H', 'N' or None); x_n: X against N ('X', 'N' or None); x_h_favours: who X against H favours there ('X', 'H'
    or None); eve_pass: H or X passes against N in W2-quiet, Colorado pool, either cut."""
    hrrr = h_n == "H" and (x_n != "X" or x_h_favours == "H")
    if h_n == "N" and x_n == "N":
        return 1
    if x_n == "X" and not hrrr:
        return 2
    if hrrr:
        return 3
    if h_n == "N" or x_n == "N":
        return 4
    return 5 if eve_pass else 6


def ranks(v):
    """Average ranks (ties share their mean rank)."""
    order, out, i = sorted(range(len(v)), key=lambda k: v[k]), [0.0] * len(v), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(x, y):
    """Spearman rank correlation, None under three rows or where either side is constant."""
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    return statistics.correlation(ranks(x), ranks(y))


def nbm_build(series, recs, T, asnow):
    """What the shape and the comparison read: the records, the groups, section 6's first24 counts and the distances."""
    flow = {s["code"]: s for s in json.loads((HERE / "flow.json").read_text(encoding="utf-8"))["sites"]}
    pts = {p["code"]: p for p in json.loads((HERE.parent / "research" / "hrrr_points.json").read_text(encoding="utf-8"))["points"]}
    f24, km = {}, []
    for r in scored(recs, "first24"):
        f24[r["series"], r["cell"], r["season"]] = f24.get((r["series"], r["cell"], r["season"]), 0) + 1
    groups = nbm_groups(series)
    for title, mem, pooled, _ in groups:
        if not pooled:
            p, f = pts[mem[0]["point"]], flow[mem[0]["site"]]
            km.append((title, mem[0]["point"], mem[0]["site"], hf.haversine_km(p["lat"], p["lon"], f["lat"], f["lon"])))
    return {"recs": nbm_records(series, recs, T, asnow), "groups": groups, "first24": f24, "km": km}


NBM_MEMBERS_NOTE = (
    "H = HRRR's snowfall; N = NBM's deterministic snowfall, the 06z run of the day before the report, its exact 1 h "
    "periods summed at the site's one grid point; X = (H + N) / 2, never fitted. A row exists only where the report, H and N "
    "all exist. A window is 1 h shorter where the report ends at 11Z (daylight time, Collins all year).")


def nbm_km_lines(nd):
    out = ["Distance between the point H is asked for (`research/hrrr_points.json`) and the one N is (`pipeline/flow.json`):", "",
           "| series | H's point | N's site | km |", "|---|---|---|---|"]
    return out + [f"| {t} | {p} | {s} | {k:.1f} |" for t, p, s, k in nd["km"]]


def nbm_unreachable(nd):
    """[(view key, series, cut)] of the reading cells with under 20 blocks in all, at either cell, in the reading seasons."""
    out = []
    for v in NBM_VIEWS:
        for title, mem, _, reading in nd["groups"]:
            if not (v[3] and reading):
                continue
            few = set()
            for cname, _ in series_cells(mem[0]):
                rows = nbm_rows(nd["recs"], v, {m["name"] for m in mem}, cname)
                bmap = nbm_blocks(rows)
                few |= {lab for lab, cut in NBM_CUTS if cut is not None and
                        len({bmap[r["day"]] for r in nbm_cut(rows, cut) if r["season"] in NBM_SEASONS}) < MIN_BLOCKS_PRE}
            out += [(v[0], title, lab) for lab, _ in NBM_CUTS if lab in few]
    return out


def nbm_shape_lines(nd):
    """Step 0: counts only. Which forecast was closer, and ties, are neither computed nor printed."""
    out = ["## Short range against NBM: shape (`research/PLAN.md` section 10, step 0; counts only)", "", NBM_MEMBERS_NOTE, "",
           "No closeness and no tie count is computed here. Cuts are by forecast (either of H or N); blocks are section 6's, "
           "drawn on each view's all-days table from the report, H and N.", "", *nbm_km_lines(nd), ""]
    bounds = []
    for v in NBM_VIEWS:
        out += [f"### {v[4]}", "", "Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.", "",
                "| series | season | " + " | ".join(c[0] for c in NBM_CUTS) + " | N gaps of H's rows | out, by first reason |",
                "|---|---|" + "---|" * (len(NBM_CUTS) + 2)]
        for title, mem, pooled, _ in nd["groups"]:
            names, data = {m["name"] for m in mem}, []
            for cname, _ in series_cells(mem[0]):
                rows = nbm_rows(nd["recs"], v, names, cname)
                data.append((cname, rows, nbm_blocks(rows)))
            for lab, ys in [(season_name(y), (y,)) for y in HRRR_SEASONS] + [(f"**{NBM_SPAN}**", NBM_SEASONS)]:
                cells = []
                for _, cut in NBM_CUTS:
                    t = []
                    for _, rows, bmap in data:
                        rs = [r for r in nbm_cut(rows, cut) if r["season"] in ys]
                        t.append(f"{len(rs)} ({len({bmap[r['day']] for r in rs})})")
                    cells.append(t[0] + (f" [{t[1]}]" if len(t) > 1 else ""))
                why = {}
                for r in nd["recs"]:
                    if r["series"] in names and r["cell"] == "scored" and r["season"] in ys:
                        x = nbm_out(r, v)
                        if x:
                            why[x] = why.get(x, 0) + 1
                gap = sum(n for k, n in why.items() if k.startswith("no N:"))
                nh = gap + sum(1 for r in data[0][1] if r["season"] in ys)
                if len(ys) == 1:
                    if nh and gap / nh >= NBM_GAP_MAX:
                        bounds.append(f"{v[0]}, {title}, {lab}: N is missing on {gap} of H's {nh} rows (15% or more)")
                    if v[0] == "W1":
                        for cname, rows, _ in data:
                            n, m = sum(1 for r in rows if r["season"] in ys), sum(nd["first24"].get((x, cname, ys[0]), 0) for x in names)
                            if n > m:
                                bounds.append(f"W1, {title}, {lab}, {cname}: {n} rows, over section 6's first24 {m}")
                out.append(f"| {title} | {lab} | " + " | ".join(cells) + f" | {f'{gap} of {nh} ({100 * gap / nh:.0f}%)' if nh else '–'} | "
                           + ("; ".join(f"{k}: {n}" for k, n in sorted(why.items())) or "none") + " |")
            if v[0] == "W2-quiet" and title in NBM_QUIET_MAX:
                bounds += [f"W2-quiet, {title}, {cname}: {len(rows)} rows in six seasons, over section 6's {NBM_QUIET_MAX[title]}"
                           for cname, rows, _ in data if len(rows) > NBM_QUIET_MAX[title]]
        out.append("")
    few = nbm_unreachable(nd)
    out += ["### Bounds", "", "W1 no more rows than section 6's first24 table (series, season, cell); W2-quiet no more than section 6's "
            "quiet pairs (" + ", ".join(f"{k} {n:,}" for k, n in NBM_QUIET_MAX.items()) + "); N missing on under 15% of H's rows per "
            "season.", ""] + ([f"- **OUTSIDE:** {b}" for b in bounds] or ["All inside."])
    out += ["", f"### Reading cells that cannot reach 20 non-tied blocks (under 20 blocks in all, {NBM_SPAN}, at either cell)", ""]
    out += [f"- {v}, {t}, {c} (both pairs)" for v, t, c in few] or ["None."]
    n = 2 * len([1 for v in NBM_VIEWS for g in nd["groups"] if v[3] and g[3]]) * 2
    out += ["", f"Reading cells: {n} ({2 * len(few)} of them on this list)."]
    return out


def nbm_evaluate(nd):
    """{(view key, series, cut label): {"rows": [(cell label, rows)], "tests": {pair: [test per cell]}, "win": {pair: member
    or None}, "labels": {pair: [..]}, "reading": bool}}. win is filled for the two reading pairs of a reading cell only."""
    out = {}
    for v in NBM_VIEWS:
        for title, mem, pooled, reading in nd["groups"]:
            data = []
            for cname, clab in series_cells(mem[0]):
                rows = nbm_rows(nd["recs"], v, {m["name"] for m in mem}, cname)
                data.append((clab, rows, nbm_blocks(rows)))
            for lab, cut in NBM_CUTS:
                rb = [(clab, nbm_cut(rows, cut)) for clab, rows, _ in data]
                tests = {p: [nbm_test(rs, p, bmap, pooled) for (_, rs), (_, _, bmap) in zip(rb, data)] for p in NBM_PAIRS}
                rd = v[3] and reading and cut is not None
                out[v[0], title, lab] = {"rows": rb, "tests": tests, "reading": rd, "labels": {},
                                         "win": {p: nbm_winner(tests[p]) if rd else None for p in NBM_PAIRS[:2]}}
    for (vk, title, lab), c in out.items():
        st = out.get((vk, "Steamboat", lab))
        for p, w in c["win"].items():
            if w:
                c["labels"][p] = nbm_labels(c["rows"], p, w, title, nbm_favours(st["tests"][p], p) if st else None)
    return out


def nbm_passes(ev):
    """[(key, pair, member, labels)] of every reading cell passed."""
    return [(k, p, w, c["labels"][p]) for k, c in ev.items() for p, w in c["win"].items() if w]


def nbm_pass_text(x):
    (vk, title, lab), (a, b), w, labels = x
    return f"{vk}, {title}, {lab}, {a} against {b}: **{w} closer**" + (f" [{'; '.join(labels)}]" if labels else " [no label]")


def nbm_outcome_lines(ev):
    c = ev.get(NBM_PRIMARY)
    if c is None or not c["reading"]:
        return ["**Not read:** the Colorado pool needs Steamboat, Arapahoe Basin and Copper Mountain (`--resorts`)."]
    hn, xn, xh = NBM_PAIRS
    passes = nbm_passes(ev)
    eve = [x for x in passes if x[0][0] == "W2-quiet" and x[2] in ("H", "X")]
    pool_eve = [x for x in eve if x[0][1] == POOL_CO]
    fav = nbm_favours(c["tests"][xh], xh)
    k = nbm_outcome(c["win"][hn], c["win"][xn], fav, bool(pool_eve))
    name, text = NBM_OUTCOMES[k]
    out = [f"**Outcome {k}: \"{name}\".** {text}", "",
           "Primary cells (W1, Colorado pool, either says 3\"+), the forecast made the morning before. Labels print beside an outcome and "
           "never change which fires; a labelled pass supports \"this number sat nearer on these days\", not \"this model knows more\".", ""]
    for p in (hn, xn):
        w = c["win"][p]
        out.append(f"- {p[0]} against {p[1]}: " + (nbm_pass_text((NBM_PRIMARY, p, w, c["labels"][p])) if w else "no pass"))
    out.append(f"- X against H (a sign, not a test): favours {fav or 'neither at both cells'}")
    if k == 2:
        out.append(f"- Hidden by the first match: N {'passed' if c['win'][hn] == 'N' else 'did not pass'} against H.")
    if k in (1, 4):
        out.append("- Hidden by the first match: H or X in W2-quiet: " + ("; ".join(map(nbm_pass_text, eve)) or "no pass") + ".")
    if k == 5:
        out += [f"- {nbm_pass_text(x)}" for x in pool_eve]
    if k == 6:
        out += ["", NBM_POWER, "", "Site-days closer in the primary cells: " + "; ".join(
            f"{p[0]} against {p[1]}, {clab}: " + nbm_shares(t["all4"], p) for p in (hn, xn) for (clab, _), t in zip(c["rows"], c["tests"][p])) + "."]
    return out


def nbm_shares(s, p):
    if not s["n"]:
        return "no rows"
    return f"{p[0]} {100 * s['a'] / s['n']:.0f}%, {p[1]} {100 * s['b'] / s['n']:.0f}%, tie {100 * s['tie'] / s['n']:.0f}% of {s['n']}"


def nbm_pair_lines(c, pooled):
    out = ["| cut | pair | cell | span | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; "
           "blocks; x: does not count) | pass rule at this cell |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab, x in c:
        for p in NBM_PAIRS:
            for (clab, rows), t in zip(x["rows"], x["tests"][p]):
                for span, s, ys in ((NBM_SPAN, t["all4"], NBM_SEASONS), (NBM_EARLY_SPAN + " (description)", t["early"], NBM_EARLY)):
                    n11 = sum(1 for r in rows if r["season"] in ys and r["end_h"] == 11)
                    thin = " thin" if s["n"] < MIN_N else f" thin: {s['dates']} distinct dates" if pooled and s["dates"] < MIN_DATES else ""
                    sea = "; ".join(f"{season_name(y)} {q['va']}/{q['vb']} ({q['n']}; {q['blocks']}){'' if y in t['counts'] or ys == NBM_EARLY else ' x'}"
                                    for y, q in t["seasons"].items() if y in ys)
                    res = ("description" if ys == NBM_EARLY or not x["reading"] or p not in x["win"]
                           else f"met, {t['win']} closer" if t["win"] else f"not met: {t['why']}")
                    out.append(f"| {lab} | {p[0]} against {p[1]} | {clab} | {span} | {s['n']}{thin} ({n11}) | {nbm_shares(s, p)} | "
                               f"{s['blocks']} ({s['va']} / {s['vb']}) | {s['p']:.3g} | {sea} | {res} |")
    return out


NBM_MIN_PRINT = 5   # under this many rows a cell prints its count only: one or a few private reports could be read
                    # back from a mean set beside public forecasts (PR 115 review)


def nbm_member_lines(c):
    out = ["| cut | cell | span | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |",
           "|---|---|---|---|---|---|"]
    for lab, x in c:
        for clab, rows in x["rows"]:
            for span, ys in ((NBM_SPAN, NBM_SEASONS), (NBM_EARLY_SPAN, NBM_EARLY)):
                rs = [r for r in rows if r["season"] in ys]
                if len(rs) < NBM_MIN_PRINT:
                    out.append(f"| {lab} | {clab} | {span} | {len(rs)} | – | – |")
                    continue
                o, t = [r["obs"] for r in rs], []
                for m in "HNX":
                    f = [r[m] for r in rs]
                    e = [a - b for a, b in zip(f, o)]
                    t.append(f"{m} {statistics.fmean(f):.1f}, {statistics.fmean(e):+.1f}, {statistics.median(map(abs, e)):.1f}, {fmt(spearman(f, o))}")
                out.append(f"| {lab} | {clab} | {span} | {len(rs)} | " + hide(f"{statistics.fmean(o):.1f} | {'; '.join(t)}", (r.get("site") for r in rs)) + " |")
    return out


def nbm_given_lines(x, pooled):
    """W1, all days: what was reported given what each member said (section 6's binned cell), and the big-day shares."""
    cols = [(NBM_SPAN, lambda r: r["season"] in NBM_SEASONS), (season_name(STRESS), lambda r: r["season"] == STRESS),
            (NBM_EARLY_SPAN + " (description)", lambda r: r["season"] in NBM_EARLY)]
    out = []
    for clab, rows in x["rows"]:
        for m in "HNX":
            rs = [dict(r, fc_in=r[m], obs_in=r["obs"]) for r in rows]
            out += [f"{m} on W1's rows ({clab}):", "", "| forecast bin | " + " | ".join(c[0] for c in cols) + " | status |",
                    "|---|" + "---|" * (len(cols) + 1)]
            for b in SNOW_BIN_LABELS:
                g = [[r for r in rs if snow_bin(r["fc_in"]) == b and c[1](r)] for c in cols]
                st = ("description (thin)" if thin_cell(g[0], pooled) else "description (2025-26 thin)" if thin_cell(g[1], pooled)
                      else "20+ rows, 2025-26 not thin")
                out.append(f"| {b} | " + " | ".join(hide_cell(c, pooled) if len(c) >= NBM_MIN_PRINT else "none" if not c else f"n={len(c)}"
                                                    for c in g) + f" | {st} |")
            out += [""] + big_day_line(rs, pooled, cols) + [""]
    return out


def nbm_md(nd, full=False):
    """The section of paired.md: the outcome, the cells passed, and every table."""
    ev = nbm_evaluate(nd)
    few, passes = nbm_unreachable(nd), nbm_passes(ev)
    tried = [(k, p) for k, c in ev.items() if c["reading"] for p in c["win"]]
    out = ["## Short range against NBM: HRRR (H), NBM (N) and their average (X) on the same hours (PLAN section 10)", "",
           NBM_MEMBERS_NOTE + " **N is the older run in every window (6, 12 and 18 h), so nothing here is a night-before claim** "
           "and a pass for H or X cannot be told from newer information. NBM takes HRRR as an input, so N already holds some "
           "of it. Where H is closer than N, X is too: the two pairs against N are not independent chances. Both models are "
           "read near Steamboat's summit; its report is the mid-mountain headline.", "", *nbm_km_lines(nd), "",
           f"Pass rule: {NBM_SPAN} together 20+ site-days, 20+ non-tied blocks, exact two-sided P under 0.05 (a pool also 20 distinct "
           "dates), at the rule's cell and the nearest; at least three seasons count (10+ site-days from 3+ blocks) and none of them votes "
           "the other way. Anything less is a description, as are all days, X against H, W2 on all mornings, W3, Targhee, "
           "Snowmass and Winter Park.", "", NBM_POWER, "", "### Outcome", "", *nbm_outcome_lines(ev), "", "### Cells tried and passed", "",
           f"Passed {len(passes)} of {len(tried)} reading cells tried; leaving out those that cannot reach 20 non-tied blocks, "
           f"{len([x for x in passes if x[0] not in few])} of {len([1 for k, _ in tried if k not in few])}. At 5% about two of 48 would "
           "pass by chance (cells share storms and the two pairs move together, so they are not independent).", ""]
    out += [f"- {nbm_pass_text(x)}" for x in passes] + [""]
    for v in NBM_VIEWS:
        out += [f"### {v[4]}", ""]
        for title, _, pooled, _ in nd["groups"]:
            c = [(lab, ev[v[0], title, lab]) for lab, _ in NBM_CUTS]
            out += [f"#### {v[0]}: {title}", "", *nbm_pair_lines(c, pooled), "", *nbm_member_lines(c), ""]
            if v[0] == "W1":
                out += nbm_given_lines(c[0][1], pooled)
    return page("\n".join(out) + "\n", full)


# ---------------------------------------------------------------- short range against NBM, same time (PLAN section 10, the rerun)
SAME_DESC = NBM_DESC + ("Snowbird", "Aspen Highlands")         # the last two have an N' point now
SAME_CYCLES = ("00", "12", "18")
SAME_LAST_H = 24                           # no window reads past f24
SAME_VIEWS = (   # as NBM_VIEWS
    ("W1", "W1", "all", True, "W1, morning before (12Z of the day before to the report; both from the 12z run): all mornings"),
    ("W2-quiet", "W2", "quiet", True, "W2, eve (18Z to the report; both from the 18z run): quiet mornings"),
    ("W2-all", "W2", "all", False, "W2, eve: all mornings (a description: the report's first 6 or 7 h are in neither forecast)"),
    ("W3", "W3", "quiet day", True, "W3, overnight (00Z to the report; both from the 00z run of the report's date): quiet days"),
)
SAME_GAP_MAX = 0.05
SAME_NIGHT = ("W3", POOL_CO, 'either says 3"+')                 # the night-before cell, both pairs
SAME_SHOW = {"H": "H", "N": "N′", "X": "X′"}
SAME_REFUSED = "refused"
SURVIVES, SECOND_LOOK = "survives a same-time, same-place NBM", "shown on a second look at the same storms"
# The first reading's passes, all X against N for X (research/backtest.md, "Short range against NBM", "What reaches the bar").
SAME_FIRST = tuple((v, t, f'either says {c}"+') for v, t, c in (
    ("W1", "Alta-Collins (stake) snow", 3), ("W1", "Alta-Collins (stake) snow", 6), ("W1", "Jackson Hole", 3), ("W1", "Steamboat", 3),
    ("W2-quiet", "Alta-Collins (stake) snow", 3), ("W2-quiet", "Steamboat", 3), ("W2-quiet", "Steamboat", 6), ("W2-quiet", POOL_CO, 3)))
SAME_OUTCOMES = {
    1: ("NBM closer", "Proposal: a morning-before Colorado amount leans on NBM; no shadow line for the average for the morning "
        "before; HRRR stays for timing."),
    2: ("HRRR closer", "Proposal: a scored shadow line for HRRR's number on the live card."),
    3: ("The average closer", "Proposal: a scored shadow line for the average on the live card, not a rule."),
    4: ("NBM closer than one of them", "No change."),
    5: ("Shown the night before or at eve only", "No primary cell passes. Proposal: a scored shadow line for the member that passed, "
        "scored only on forecasts issued from the run hour of the window that passed."),
    6: ("Not shown", "For the Colorado pool, no gain over an NBM of the same hour and place is shown, and no Colorado shadow line is "
        "proposed. This does not say the three are equal."),
}
SAME_NOTE = (
    "H = HRRR's snowfall; N′ = NBM's deterministic snowfall from the run that starts when H's does, the exact 1 h periods from "
    "f01 that tile the window, summed at the one grid point nearest the resort point H uses (`research/nbm_points.json`); "
    "X′ = (H + N′) / 2, never fitted. A row exists only where the report, H and N′ all exist; \"either says\" is H or N′. A window is 1 h shorter where "
    "the report ends at 11Z (daylight time, Collins all year). \"Same time\" is the same run hour, not the same input: NBM is "
    "normally built from model runs older than its own hour and holds some HRRR.")


def same_load(root, points):
    """N' as stored: {"vals": {(cycle, run date): {(point, h): metres | None | SAME_REFUSED}}, "named": {(cycle, run date):
    {(h or None, point or None)}}, "grid", "asked"}, for the reading seasons and `points` only, or None where nothing is
    stored. The period (h-1, h) is keyed by h. A row is refused unless its run hour is its folder's and its valid hours are
    the run's plus its leads. named: the missing list's periods (None = all of them)."""
    vals, named, grid, asked, base = {}, {}, {}, {}, pathlib.Path(root) / "blend" / "asnow1h"
    for cyc in SAME_CYCLES:
        for y in NBM_SEASONS:
            f = base / f"{cyc}z" / f"{season_name(y)}.csv"
            if f.exists():
                with f.open(newline="") as fh:
                    for r in csv.DictReader(fh):
                        if r["site"] not in points:
                            continue
                        if r["units"] != "m":
                            raise ValueError(f"{f}: asnow units {r['units']!r}, expected m")
                        day, a, h = dt.date.fromisoformat(r["run_date"]), int(r["lead_start_h"]), int(r["lead_end_h"])
                        run = dt.datetime(day.year, day.month, day.day, int(cyc))
                        at = [f"{run + dt.timedelta(hours=x):%Y-%m-%dT%HZ}" for x in (h - 1, h)]
                        ok = (r["cycle_utc"], a, r["valid_start"], r["valid_end"]) == (cyc, h - 1, *at)
                        v = SAME_REFUSED if not ok else float(r["asnow"]) if r["asnow"] != "" else None
                        e = vals.setdefault((cyc, day), {})
                        if e.setdefault((r["site"], h), v) != v:
                            raise ValueError(f"{f}: {day} f{h:02d} {r['site']} is stored twice with different values")
            f = base / f"{cyc}z" / f"{season_name(y)}-missing.csv"
            if f.exists():
                with f.open(newline="") as fh:
                    for r in csv.DictReader(fh):
                        named.setdefault((cyc, dt.date.fromisoformat(r["run_date"])), set()).add(
                            (int(r["lead_end_h"]) if r["lead_end_h"] else None, r["site"] or None))
            f = base / f"{cyc}z" / f"{season_name(y)}-stats.json"
            if f.exists():
                st = json.loads(f.read_text(encoding="utf-8"))
                for p in points:
                    if p in st.get("grid_points", {}):
                        grid.setdefault(p, set()).add((st["grid_points"][p]["lat"], st["grid_points"][p]["lon"]))
                    if p in st.get("points", {}):
                        asked.setdefault(p, set()).add(tuple(st["points"][p]))
    return {"vals": vals, "named": named, "grid": grid, "asked": asked, "points": set(points)} if vals else None


def same_value(store, point, end, window):
    """(inches, None) or (None, reason): N' over one window of the report ending at `end`: the run H's window starts with."""
    kind = NBM_H[window]
    return same_sum(store, point, *(hf.forecast_window(end, kind) if kind in WINDOWS else eve_span(end, kind)))


def same_sum(store, point, run, a, b):
    """(inches, None) or (None, reason): one stored run's 1 h periods ending f(a+1) to f(b), summed at `point`."""
    key = f"{run:%H}", run.date()
    e = store["vals"].get(key)
    if e is None:
        return None, "no N′: run not stored, " + ("named in the missing list" if key in store["named"] else "in neither the data nor the missing list")
    v = [e.get((point, h)) for h in range(a + 1, b + 1)]
    if SAME_REFUSED in v:
        return None, "no N′: a stored row's run hour or valid hours do not fit"
    if any(x is None for x in v):
        return None, "no N′: a 1 h period is missing"
    return math.fsum(v) * _ff().M_TO_IN, None


def same_km(root, series, store):
    """[(title, point, km from the point to N's grid point, {cell name: km from H's cell to it}, warning)] per series."""
    if not store:
        return []
    pts = {p["code"]: p for p in json.loads((HERE.parent / "research" / "hrrr_points.json").read_text(encoding="utf-8"))["points"]}
    ll = {}
    for f in sorted((root / "hrrr").glob("points-*.csv")):
        for k, r in read_points(f).items():
            ll[k] = float(r["cell_lat"]), float(r["cell_lon"])
    out = []
    for title, mem, pooled, _ in same_groups(series):
        if pooled:
            continue
        s, p = mem[0], pts[mem[0]["point"]]
        g, warn = store["grid"].get(s["point"], set()), []
        if store["asked"].get(s["point"], set()) - {(p["lat"], p["lon"])}:
            warn.append("N′ was asked for at another point than H")
        if len(g) != 1:
            warn.append(f"{len(g) or 'no'} N′ grid points in the stats files")
            out.append((title, s["point"], None, {}, "; ".join(warn)))
            continue
        g = next(iter(g))
        out.append((title, s["point"], hf.haversine_km(p["lat"], p["lon"], *g),
                    {c: hf.haversine_km(*ll[s["point"], *s["cells"][c]], *g) for c, _ in series_cells(s)}, "; ".join(warn)))
    return out


def same_groups(series):
    """nbm_groups, plus Snowbird and Aspen Highlands as descriptions."""
    by = {s["name"]: s for s in series if eve_series(s)}
    return nbm_groups(series) + [(n, [by[n]], False, False) for n in SAME_DESC if n in by and n not in NBM_DESC]


def same_build(series, recs, T, asnow, store, km=(), first_run=FIRST_RUN):
    """The rerun's records: the reading seasons only, H and the quiet flags as nbm_records gives them, "N" = N' and "N06" =
    the first reading's N (None at Snowbird and Highlands, which had no point)."""
    point = {s["name"]: s["point"] for s in series}
    out, seen = [], {}
    for r in nbm_records(series, [r for r in recs if r["season"] in NBM_SEASONS], T, asnow, first_run, NBM_READ + SAME_DESC):
        key = r["series"], r["day"]
        if key not in seen:
            end = obs_end(r["kind"], r["day"])
            seen[key] = {w: same_value(store, point[r["series"]], end, w) for w in NBM_H}
        out.append(dict(r, N={w: v[0] for w, v in seen[key].items()}, why_N={w: v[1] for w, v in seen[key].items()},
                        N06=r["N"] if r["series"] in NBM_READ + NBM_DESC else dict.fromkeys(NBM_H)))
    return {"recs": out, "groups": same_groups(series), "km": list(km), "calendar": same_calendar(store)}


def same_calendar(store):
    """One row per season and cycle, Nov 1 to Apr 30: run-days in the calendar, stored whole (every point, f01 to f24), named
    (whatever is not stored is in the missing list), and the dates left: absent (no row at all) or short."""
    import blend_archive_fetch as baf
    out = []
    for y in NBM_SEASONS:
        for cyc in SAME_CYCLES:
            c = {"season": season_name(y), "cycle": cyc, "days": 0, "whole": 0, "named": 0, "absent": [], "short": [], "refused": 0}
            for d in baf.season_days(season_name(y)):
                e, nm = store["vals"].get((cyc, d), {}), store["named"].get((cyc, d), set())
                gone = [(p, h) for p in store["points"] for h in range(1, SAME_LAST_H + 1) if e.get((p, h)) in (None, SAME_REFUSED)]
                c["days"] += 1
                c["refused"] += sum(1 for v in e.values() if v == SAME_REFUSED)
                if not gone:
                    c["whole"] += 1
                elif all({(None, None), (h, None), (h, p)} & nm for p, h in gone):
                    c["named"] += 1
                else:
                    c["short" if e else "absent"].append(d)
            out.append(c)
    return out


def same_unaccounted(nd):
    return sum(len(c["absent"]) + len(c["short"]) for c in nd["calendar"])


def day_ranges(days):
    out = []
    for d in sorted(days):
        if out and d - out[-1][1] == DAY:
            out[-1][1] = d
        else:
            out.append([d, d])
    return ", ".join(f"{a}" if a == b else f"{a} to {b}" for a, b in out)


def same_calendar_lines(nd):
    out = ["| season | run | run-days, Nov 1 to Apr 30 | stored whole | named in the missing list | in neither | stored in part, not named | rows refused |",
           "|---|---|---|---|---|---|---|---|"]
    out += [f"| {c['season']} | {c['cycle']}z | {c['days']} | {c['whole']} | {c['named']} | {len(c['absent'])} | {len(c['short'])} | {c['refused']} |"
            for c in nd["calendar"]]
    return out


def same_km_lines(nd):
    out = ["Both are asked for at the same point; each reads its own grid (HRRR's rule cell is chosen by height, so the nearest "
           "cell is the like-for-like one):", "",
           "| series | point | point to N′'s grid point, km | H's rule cell to it, km | H's nearest cell to it, km |", "|---|---|---|---|---|"]
    for t, p, k, c, warn in nd["km"]:
        x = [f"{v:.1f}" if v is not None else "–" for v in (k, c.get("scored"), c.get("nearest", c.get("scored")))]
        out.append(f"| {t} | {p} | {' | '.join(x)} |" + (f" **{warn}**" if warn else ""))
    return out


def same_reach(nd):
    """{(view key, series, cut): [why it cannot pass]} for the reading cells that cannot: under 20 blocks in all, or under
    three seasons of 10+ site-days from 3+ blocks, at either cell. Counts only."""
    out = {}
    for v in SAME_VIEWS:
        for title, mem, _, reading in nd["groups"]:
            for lab, cut in NBM_CUTS if v[3] and reading else ():
                if cut is None:
                    continue
                why = set()
                for cname, _ in series_cells(mem[0]):
                    rows = nbm_rows(nd["recs"], v, {m["name"] for m in mem}, cname)
                    bmap, rs = nbm_blocks(rows), nbm_cut(rows, cut)
                    if len({bmap[r["day"]] for r in rs}) < MIN_BLOCKS_PRE:
                        why.add("under 20 blocks")
                    sea = [[r for r in rs if r["season"] == y] for y in NBM_SEASONS]
                    if sum(1 for q in sea if len(q) >= SEASON_MIN_N and len({bmap[r["day"]] for r in q}) >= SEASON_MIN_BLOCKS) < SEASONS_COUNT:
                        why.add("under three counting seasons")
                if why:
                    out[v[0], title, lab] = sorted(why)
    return out


def same_shape_lines(nd):
    """Step 0 of the rerun: counts only. Which forecast was closer, and ties, are neither computed nor printed."""
    out = ["## Short range against NBM, same time: shape (`research/PLAN.md` section 10, \"The same-time rerun\", step 0; counts only)", "",
           SAME_NOTE, "", "No closeness and no tie count is computed here. Cuts are by forecast (either of H or N′); blocks are "
           "section 6's, drawn on each view's all-days table from the report, H and N′.", "", "### Stored run-days against the calendar", "",
           *same_calendar_lines(nd), "", "### Where each is read", "", *same_km_lines(nd), ""]
    bounds = []
    for c in nd["calendar"]:
        for k, what in (("absent", "in neither the data nor the missing list"), ("short", "stored in part, the rest not named")):
            if c[k]:
                bounds.append(f"{c['season']} {c['cycle']}z: {len(c[k])} run-days {what}: {day_ranges(c[k])}")
        if c["refused"]:
            bounds.append(f"{c['season']} {c['cycle']}z: {c['refused']} rows refused (run hour or valid hours do not fit)")
    bounds += [f"{t}: {w}" for t, _, _, _, w in nd["km"] if w]
    for v in SAME_VIEWS:
        out += [f"### {v[4]}", "", "Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.", "",
                "| series | season | " + " | ".join(c[0] for c in NBM_CUTS) + " | N′ gaps of H's rows | out, by first reason |",
                "|---|---|" + "---|" * (len(NBM_CUTS) + 2)]
        for title, mem, _, _ in nd["groups"]:
            names, data = {m["name"] for m in mem}, []
            for cname, _ in series_cells(mem[0]):
                rows = nbm_rows(nd["recs"], v, names, cname)
                have = {(r["series"], r["day"]) for r in nd["recs"] if r["series"] in names and r["cell"] == cname and r["obs"] is not None
                        and r["H"][v[1]] is not None and r["quiet"][v[2]] is True}
                data.append((cname, rows, nbm_blocks(rows), have))
            for lab, ys in [(season_name(y), (y,)) for y in NBM_SEASONS] + [(f"**{NBM_SPAN}**", NBM_SEASONS)]:
                cells = []
                for _, cut in NBM_CUTS:
                    t = []
                    for _, rows, bmap, _ in data:
                        rs = [r for r in nbm_cut(rows, cut) if r["season"] in ys]
                        t.append(f"{len(rs)} ({len({bmap[r['day']] for r in rs})})")
                    cells.append(t[0] + (f" [{t[1]}]" if len(t) > 1 else ""))
                why = {}
                for r in nd["recs"]:
                    if r["series"] in names and r["cell"] == "scored" and r["season"] in ys:
                        x = nbm_out(r, v)
                        if x:
                            why[x] = why.get(x, 0) + 1
                gap = sum(n for k, n in why.items() if k.startswith("no N′:"))
                hn = [sum(1 for _, d in have if bs.season_of(d) in ys) for *_, have in data]
                if len(ys) == 1:
                    if hn[0] and gap / hn[0] >= SAME_GAP_MAX:
                        bounds.append(f"{v[0]}, {title}, {lab}: N′ is missing on {gap} of H's {hn[0]} rows (5% or more)")
                    for (cname, rows, _, _), m in zip(data, hn):
                        n = sum(1 for r in rows if r["season"] in ys)
                        if n > m:
                            bounds.append(f"{v[0]}, {title}, {lab}, {cname}: {n} rows, over the {m} H alone gives")
                out.append(f"| {title} | {lab} | " + " | ".join(cells) + f" | {f'{gap} of {hn[0]} ({100 * gap / hn[0]:.0f}%)' if hn[0] else '–'} | "
                           + ("; ".join(f"{k}: {n}" for k, n in sorted(why.items())) or "none") + " |")
        out.append("")
    few = same_reach(nd)
    out += ["### Bounds", "", "Every run-day stored whole or named; N′ missing on under 5% of H's rows per season and window; no all-days "
            "table with more rows than H alone gives; both asked for at the same point.", ""] + ([f"- **OUTSIDE:** {b}" for b in bounds] or ["All inside."])
    out += ["", "### Reading cells that cannot pass (under 20 blocks in all, or under three seasons with 10+ site-days from 3+ blocks, at either cell)", ""]
    out += [f"- {v}, {t}, {c}: {' and '.join(w)} (both pairs)" for (v, t, c), w in few.items()] or ["None."]
    n = sum(4 for v in SAME_VIEWS for g in nd["groups"] if v[3] and g[3])
    out += ["", f"Reading cells: {n} ({2 * len(few)} of them on this list)."]
    return out


def same_labels(key, pair, win, rows_by_cell):
    """A pass's labels: the evidence label, then the bias label per cell where the pattern holds. No age or place label."""
    first = key in SAME_FIRST and tuple(pair) == ("X", "N") and win == "X"
    return [SURVIVES if first else SECOND_LOOK] + [f"bias: {b} ({clab})" for clab, rows in rows_by_cell for b in [nbm_bias(rows, pair, win)] if b]


def same_evaluate(nd):
    """As nbm_evaluate, for the rerun's views, groups and labels."""
    out = {}
    for v in SAME_VIEWS:
        for title, mem, pooled, reading in nd["groups"]:
            data = []
            for cname, clab in series_cells(mem[0]):
                rows = nbm_rows(nd["recs"], v, {m["name"] for m in mem}, cname)
                data.append((clab, rows, nbm_blocks(rows)))
            for lab, cut in NBM_CUTS:
                key, rb = (v[0], title, lab), [(clab, nbm_cut(rows, cut)) for clab, rows, _ in data]
                tests = {p: [nbm_test(rs, p, bmap, pooled) for (_, rs), (_, _, bmap) in zip(rb, data)] for p in NBM_PAIRS}
                rd = v[3] and reading and cut is not None
                win = {p: nbm_winner(tests[p]) if rd else None for p in NBM_PAIRS[:2]}
                out[key] = {"rows": rb, "tests": tests, "reading": rd, "win": win,
                            "labels": {p: same_labels(key, p, w, rb) for p, w in win.items() if w}}
    return out


def same_outcome(h_n, x_n, x_h_favours, night_pass):
    """The rerun's ordered list, 1 to 6 as SAME_OUTCOMES: section 10's conditions (nbm_outcome) with "HRRR closer" and "the
    average closer" numbered the other way round. night_pass: H or X' passes against N' in the W3 or the W2-quiet Colorado
    pool, either cut."""
    return {2: 3, 3: 2}.get(k := nbm_outcome(h_n, x_n, x_h_favours, night_pass), k)


def same_member(ev, vk):
    """(the member whose shadow line outcome 5 proposes for one night window's Colorado pool, or None; why): the one that
    passed at either cut; both: X', unless X' against H favours H, read at the cut where both passed (3"+ first; 3"+ if none)."""
    cells = [ev[vk, POOL_CO, lab] for lab, cut in NBM_CUTS if cut is not None and (vk, POOL_CO, lab) in ev]
    got = [{w for w in c["win"].values() if w in ("H", "X")} for c in cells]
    m = set().union(*got)
    if len(m) < 2:
        return next(iter(m), None), "the member that passed"
    i = next((i for i, g in enumerate(got) if len(g) == 2), 0)
    f = nbm_favours(cells[i]["tests"][NBM_PAIRS[2]], NBM_PAIRS[2])
    at = [lab for lab, cut in NBM_CUTS if cut is not None][i]
    return ("H" if f == "H" else "X"), f"both passed; X′ against H favours {SAME_SHOW.get(f, 'neither at both cells')}, {at}"


def same_pass_text(x):
    (vk, title, lab), (a, b), w, labels = x
    return f"{vk}, {title}, {lab}, {SAME_SHOW[a]} against {SAME_SHOW[b]}: **{SAME_SHOW[w]} closer** [{'; '.join(labels)}]"


def same_shares(s, p, show=SAME_SHOW):
    if s["n"] < NBM_MIN_PRINT:
        return "–"
    return ", ".join(f"{k} {100 * s[c] / s['n']:.0f}%" for k, c in ((show[p[0]], "a"), (show[p[1]], "b"), ("tie", "tie")))


def same_votes(tests):
    """Block votes at the rule's cell [nearest cell]; a cell under NBM_MIN_PRINT rows gives its count only."""
    t = [f"{q['all4']['va']}/{q['all4']['vb']}" if q["all4"]["n"] >= NBM_MIN_PRINT else "–" for q in tests]
    return t[0] + (f" [{t[1]}]" if len(t) > 1 else "")


def same_counts(rows_by_cell):
    """Rows of the reading seasons at the rule's cell [nearest cell]."""
    n = [sum(1 for r in rows if r["season"] in NBM_SEASONS) for _, rows in rows_by_cell]
    return f"{n[0]}" + (f" [{n[1]}]" if len(n) > 1 else "")


def same_outcome_lines(ev):
    c = ev.get(NBM_PRIMARY)
    if c is None or not c["reading"]:
        return ["**Not read:** the Colorado pool needs Steamboat, Arapahoe Basin and Copper Mountain (`--resorts`)."]
    hn, xn, xh = NBM_PAIRS
    passes = nbm_passes(ev)
    night = [x for x in passes if x[0][0] in ("W2-quiet", "W3") and x[2] in ("H", "X")]
    fav = nbm_favours(c["tests"][xh], xh)
    k = same_outcome(c["win"][hn], c["win"][xn], fav, any(x[0][1] == POOL_CO for x in night))
    name, text = SAME_OUTCOMES[k]
    show = f"favours {SAME_SHOW[fav] if fav else 'neither at both cells'}" if min(t["all4"]["n"] for t in c["tests"][xh]) >= NBM_MIN_PRINT else "too few rows"
    out = [f"**Outcome {k}: \"{name}\".** {text}", "", "A proposal for Aybars; it edits no brief or card. Labels print beside an outcome and never "
           "change which fires.", "", "Primary cells (W1, Colorado pool, either says 3\"+), the forecast made the morning before:", ""]

    def line(key, p):
        q = ev[key]
        w = q["win"][p]
        return f"- {SAME_SHOW[p[0]]} against {SAME_SHOW[p[1]]}: " + (same_pass_text((key, p, w, q["labels"][p])) if w else "no pass")
    out += [line(NBM_PRIMARY, p) for p in (hn, xn)] + [f"- X′ against H (a sign, not a test): {show}"]
    out += ["", "Night-before cell (W3, Colorado pool, either says 3\"+; storms under way before 00Z are left out):", ""]
    out += [line(SAME_NIGHT, p) for p in (hn, xn)]
    if k == 3:
        out += ["", f"Hidden by the first match: N′ {'passed' if c['win'][hn] == 'N' else 'did not pass'} against H in the primary cell."]
    if k in (1, 4):
        out += ["", "Hidden by the first match: H or X′ in W2-quiet or W3: " + ("; ".join(map(same_pass_text, night)) or "no pass") + "."]
    if k == 5:
        out += ["", "Shadow line proposed, each window on its own run hour:", ""]
        for vk, z, what in (("W2-quiet", "18z", "18Z"), ("W3", "00z", "00Z")):
            m, why = same_member(ev, vk)
            if m:
                out.append(f"- {vk}: {SAME_SHOW[m]} ({why}), scored only on forecasts issued from the {z} runs; it was tested only on mornings with "
                           f"no storm forecast to be under way before {what}. "
                           + "; ".join(same_pass_text(x) for x in night if x[0][0] == vk and x[0][1] == POOL_CO))
    if k == 6:
        site = [x for x in passes if x[0][1] != POOL_CO]
        gone = [key for key in SAME_FIRST if key[1] != POOL_CO and key in ev and ev[key]["win"][xn] != "X"]
        out += ["", "Not covered by this outcome, site cells that passed: " + ("; ".join(map(same_pass_text, site)) or "none") + ". Site cells that "
                "passed in the first reading (X against N) and no longer do: " + ("; ".join(", ".join(g) for g in gone) or "none") + ".",
                "", NBM_POWER, "", "Site-days closer in the primary cells: " + "; ".join(
                    f"{SAME_SHOW[p[0]]} against {SAME_SHOW[p[1]]}, {clab}, n={t['all4']['n']}: {same_shares(t['all4'], p)}"
                    for p in (hn, xn) for (clab, _), t in zip(c["rows"], c["tests"][p])) + "."]
    return out


def same_pair_lines(c, show=SAME_SHOW):
    out = ["| cut | pair | cell | site-days (11Z end) | closer | blocks (non-tied votes) | P (blocks) | votes by season (site-days; blocks; x: does "
           "not count) | pass rule at this cell |", "|---|---|---|---|---|---|---|---|---|"]
    for lab, x in c:
        for p in NBM_PAIRS:
            for (clab, rows), t in zip(x["rows"], x["tests"][p]):
                s, few = t["all4"], t["all4"]["n"] < NBM_MIN_PRINT
                sea = "; ".join(f"{season_name(y)} " + (f"{q['va']}/{q['vb']} " if q["n"] >= NBM_MIN_PRINT else "") +
                                f"({q['n']}; {q['blocks']}){'' if y in t['counts'] else ' x'}" for y, q in t["seasons"].items() if y in NBM_SEASONS)
                res = ("description" if not x["reading"] or p not in x["win"]
                       else f"met, {show[t['win']]} closer" if t["win"] else f"not met: {t['why']}")
                out.append(f"| {lab} | {show[p[0]]} against {show[p[1]]} | {clab} | {s['n']}{' thin' if s['n'] < MIN_N else ''} "
                           f"({sum(1 for r in rows if r['end_h'] == 11)}) | {same_shares(s, p, show)} | {s['blocks']}"
                           + (" | – | " if few else f" ({s['va']} / {s['vb']}) | {s['p']:.3g} | ") + f"{sea} | {res} |")
    return out


def same_member_lines(c, show=SAME_SHOW, least=NBM_MIN_PRINT):
    out = ["| cut | cell | site-days | mean report | member: mean forecast, mean error, median abs error, Spearman with the report |", "|---|---|---|---|---|"]
    for lab, x in c:
        for clab, rs in x["rows"]:
            if len(rs) < least:
                out.append(f"| {lab} | {clab} | {len(rs)} | – | – |")
                continue
            o, t = [r["obs"] for r in rs], []
            for m in "HNX":
                f = [r[m] for r in rs]
                e = [a - b for a, b in zip(f, o)]
                t.append(f"{show[m]} {statistics.fmean(f):.1f}, {statistics.fmean(e):+.1f}, {statistics.median(map(abs, e)):.1f}, {fmt(spearman(f, o))}")
            out.append(f"| {lab} | {clab} | {len(rs)} | " + hide(f"{statistics.fmean(o):.1f} | {'; '.join(t)}", (r.get("site") for r in rs)) + " |")
    return out


def same_given_lines(x, vk, pooled):
    """(c): what was reported given what each member said, all days, and the big-day shares; a group under NBM_MIN_PRINT rows
    prints its count only."""
    cols = [(NBM_SPAN, lambda r: True), (season_name(STRESS), lambda r: r["season"] == STRESS)]

    def big(rs):
        if len(rs) < NBM_MIN_PRINT:
            return f"n={len(rs)}"
        said, rep = ([r for r in rs if r[k] >= SAID_BIG - 1e-9] for k in ("fc_in", "obs_in"))
        def part(g, tests):  # noqa: E306
            if len(g) < NBM_MIN_PRINT:
                return f"n={len(g)}"
            return f"n={len(g)}{' thin' if thin_cell(g, pooled) else ''}: " + ", ".join(
                f"{w} {100 * k / len(g):.0f}% ({k})" for w, k in ((w, sum(map(f, g))) for w, f in tests))
        return ("said 6\"+ " + part(said, (("reported 6\"+", lambda r: r["obs_in"] >= SAID_BIG - 1e-9), ("reported under 3\"", lambda r: r["obs_in"] < BUST_UNDER - 1e-9)))
                + "; reported 6\"+ " + part(rep, (("said under 3\"", lambda r: r["fc_in"] < BUST_UNDER - 1e-9),)))
    out = []
    for clab, rows in x["rows"]:
        for m in "HNX":
            rs = [dict(r, fc_in=r[m], obs_in=r["obs"]) for r in rows]
            out += [f"{SAME_SHOW[m]} on {vk}'s rows ({clab}), a description:", "", "| forecast bin | " + " | ".join(c[0] for c in cols) + " | status |",
                    "|---|" + "---|" * (len(cols) + 1)]
            for b in SNOW_BIN_LABELS:
                g = [[r for r in rs if snow_bin(r["fc_in"]) == b and c[1](r)] for c in cols]
                st = "thin" if thin_cell(g[0], pooled) else "2025-26 thin" if thin_cell(g[1], pooled) else "20+ rows, 2025-26 not thin"
                out.append(f"| {b} | " + " | ".join(hide_cell(q, pooled) if len(q) >= NBM_MIN_PRINT else "none" if not q else f"n={len(q)}" for q in g) + f" | {st} |")
            out += ["| big days | " + " | ".join(big([r for r in rs if c[1](r)]) for c in cols) + " | |", ""]
    return out


def same_fresh_lines(nd):
    """(a): N' against N (the 06z run at its old point), on rows with the report and both; no P and no pass."""
    out = ["### (a) N′ against the first reading's N (a description: what a fresher, better-placed NBM is worth by itself)", "",
           "N is the 06z run at the `flow.json` point. Rows hold the report, N′ and N, whether or not H exists; cuts and blocks are drawn from "
           "these two. Neither depends on H's cell. Snowbird and Aspen Highlands had no N.", "",
           "| window | series | cut | site-days | mean error N′ | mean error N | median abs error N′ | median abs error N | block votes N′ / N |",
           "|---|---|---|---|---|---|---|---|---|"]
    for v in SAME_VIEWS:
        for title, mem, _, _ in nd["groups"]:
            names = {m["name"] for m in mem}
            if not names <= set(NBM_READ + NBM_DESC):
                continue
            its = [{"day": r["day"], "obs": r["obs"], "a": r["N"][v[1]], "b": r["N06"][v[1]], "step": r["step"]} for r in nd["recs"]
                   if r["series"] in names and r["cell"] == "scored" and r["obs"] is not None and r["quiet"][v[2]] is True
                   and r["N"][v[1]] is not None and r["N06"][v[1]] is not None]
            bmap = blocks(its, WET["asnow"])
            for lab, cut in NBM_CUTS:
                q = [i for i in its if cut is None or max(i["a"], i["b"]) >= cut - 1e-9]
                s = stats_on(q, bmap)
                out.append(f"| {v[0]} | {title} | {lab.replace('either says', 'N′ or N says')} | {s['n']} | " + (
                    hide(f"{s['mean_a']:+.1f} | {s['mean_b']:+.1f} | {s['mae_a']:.1f} | {s['mae_b']:.1f}", names) + f" | {s['va']} / {s['vb']} |"
                    if s["n"] >= NBM_MIN_PRINT else "– | – | – | – | – |"))
    return out


def same_first_lines(ev, first):
    """(b): the first reading's eight passes, the same cell now, with both row counts; first: its cells, rebuilt here."""
    xn = NBM_PAIRS[1]
    got = {(k, p, w) for k, p, w, _ in nbm_passes(first)}
    want = {(k, xn, "X") for k in SAME_FIRST}
    out = ["### (b) The eight cells that passed in the first reading (X against N), now", "",
           "Rows at the rule's cell [nearest cell]. The rows differ because the cut now uses N′, so a cell can change because its days did.", "",
           "| cell | rows then | votes then, X / N | rows now | votes now, X′ / N′ | now |", "|---|---|---|---|---|---|"]
    for k in SAME_FIRST:
        a, b = first.get(k), ev.get(k)
        w = b["win"][xn] if b else None
        out.append(f"| {', '.join(k)} | " + (f"{same_counts(a['rows'])} | {same_votes(a['tests'][xn])}" if a else "– | –") + " | "
                   + (f"{same_counts(b['rows'])} | {same_votes(b['tests'][xn])} | {f'{SAME_SHOW[w]} closer' if w else 'no longer passes'}" if b else "– | – | not built")
                   + " |")
    return out + ["", "The first reading, rebuilt here, passes the same eight cells." if got == want else
                  f"**WARNING:** the first reading, rebuilt here, does not pass the eight published cells ({len(got & want)} of them, and {len(got - want)} "
                  "others). The labels follow the published eight."]


def same_md(nd, first_nd, full=False):
    """The rerun's section of paired.md. first_nd: the first reading's nbm_build, for its rows and passes."""
    ev, first = same_evaluate(nd), nbm_evaluate(first_nd)
    few, passes = same_reach(nd), nbm_passes(ev)
    tried = [k for k, c in ev.items() if c["reading"] for _ in c["win"]]
    out = ["## Short range against NBM, same time: HRRR (H), the same hour's NBM at the same point (N′) and their average (X′) (PLAN section 10, the rerun)", "",
           SAME_NOTE + " **A second look on the first reading's storms, not a fresh test:** no pass here is an independent confirmation; the live "
           "card is the unseen test. Where H is closer than N′, X′ is too: the two pairs against N′ are not independent chances.", "",
           *same_km_lines(nd), "", *same_calendar_lines(nd), "",
           f"Pass rule: {NBM_SPAN} together 20+ site-days, 20+ non-tied blocks, exact two-sided P under 0.05 (a pool also 20 distinct dates), at the "
           "rule's cell and the nearest; at least three seasons count (10+ site-days from 3+ blocks) and none of them votes the other way. "
           f"Anything less is a description, as are all days, X′ against H, W2 on all mornings, {', '.join(SAME_DESC)}. Every pass carries \"{SURVIVES}\" "
           f"(X passed that cell against the older N) or \"{SECOND_LOOK}\". A bias label (says less, says more) supports \"this number sat "
           "nearer on these days\", not \"this model knows more\".", "", NBM_POWER, "", "### Outcome", "", *same_outcome_lines(ev), "",
           "### Cells tried and passed", "",
           f"Passed {len(passes)} of {len(tried)} reading cells tried; of the {len([k for k in tried if k not in few])} that could pass (20 blocks and three "
           f"counting seasons), {len([x for x in passes if x[0] not in few])}. At 5% about four of 72 would pass by chance (cells share storms and the "
           "two pairs move together, so they are not independent).", ""]
    out += [f"- {same_pass_text(x)}" for x in passes] + ["", *same_first_lines(ev, first), "", *same_fresh_lines(nd), ""]
    for v in SAME_VIEWS:
        out += [f"### {v[4]}", ""]
        for title, _, pooled, _ in nd["groups"]:
            c = [(lab, ev[v[0], title, lab]) for lab, _ in NBM_CUTS]
            out += [f"#### Same time, {v[0]}: {title}", "", "Rows now, and in the first reading (rule's cell [nearest]): " + "; ".join(
                f"{lab} {same_counts(x['rows'])}, " + (same_counts(first[v[0], title, lab]["rows"]) if (v[0], title, lab) in first else "not in it")
                for lab, x in c) + ".", "", *same_pair_lines(c), "", *same_member_lines(c), ""]
            if v[3]:
                if v[0] != "W1":
                    out += ["The forecast covers only the window's hours and the report all 24, so these tables lean toward a low forecast.", ""]
                out += same_given_lines(c[0][1], v[0], pooled)
    return page("\n".join(out) + "\n", full)


# ---------------------------------------------------------------- storm nights (PLAN section 10, "Storm nights")
STORM_VIEWS = (   # (key, may hold readings, heading)
    ("storm", True, "Storm nights (HRRR said 0.5\"+ by day, any one of the quiet-day flag's three totals)"),
    ("afternoon", False, "Afternoon snow (a description: of all nights, those with 0.5\"+ in D's 18Z to 00Z part, 11 am to 5 pm MST: a "
     "six-hour total, not snow at 5 pm itself)"),
    ("all", False, "All nights (a description: storm nights and quiet days together, each with its D)"),
)
STORM_CUTS = (("every night", None), ('either says 3"+ overnight', 3.0), ('either says 6"+ overnight', 6.0))   # O_H or O_N, never a total
STORM_PRIMARY = ("storm", POOL_CO, 'either says 3"+ overnight')
STORM_SHOW = {"H": "H∗", "N": "N∗", "X": "X∗"}                  # U+2217: a plain asterisk would be read as Markdown
STORM_D = {   # the daytime estimate each run of the pairs uses; the first decides, the next two guard, the last two describe
    "D": lambda r: r["D"], "D_H alone": lambda r: r["DH"], "D_N alone": lambda r: r["DN"],
    "0.75 × D": lambda r: 0.75 * r["D"], "1.25 × D": lambda r: 1.25 * r["D"]}
STORM_GUARD = ("D_H alone", "D_N alone")
STORM_NIGHT = {False: "storm", True: "quiet", None: "unknown"}  # the rerun's quiet-day flag
STORM_OUTCOMES = {
    1: ("NBM closer", "A Colorado number decided the night before from the 00z runs (in hand at about 7 pm MST, 8 pm MDT; section 10's "
        "nominal times) on a storm night leans on NBM."),
    2: ("HRRR closer", "Proposal: a scored shadow line for daytime snow so far plus HRRR's overnight number, storm nights only."),
    3: ("The average closer", "Proposal: a scored shadow line for daytime snow so far plus the average of the two overnight numbers, storm nights only."),
    4: ("NBM closer than one of them", "No change."),
    5: ("Not shown", "For the Colorado pool on storm nights, no gain over the same hour's NBM is shown. This does not say the three are equal."),
}
STORM_POWER = "The primary cell holds {} before a report is asked for, so a modest edge is unlikely to show."
STORM_MIN_VALUES = 20                      # means built from reports print from this many rows, and only for the public stake (hide)
STORM_NOTE = (
    "O_H and O_N = HRRR's and N′'s snowfall from 00Z to the report, both from the 00z run (the rerun's W3 members). D = one estimate of "
    "the snow from 12Z to 00Z before it, the mean of D_H (HRRR: 12z run f00 to f06, 00z run f18 to f24, at the cell being scored) and D_N "
    "(NBM: 12z run f01 to f06, 18z run f01 to f06, at N′'s resort point). H∗ = D + O_H, N∗ = D + O_N, X∗ = D + (O_H + O_N) / 2: the same D in "
    "all three. D is not an observation. A row exists only where the report, both overnight numbers and all four pieces of D exist. Cuts read the "
    "overnight number (either O_H or O_N), never the total. Where the report ends at 11Z (daylight time, Collins all year) its first hour, 11Z to 12Z, "
    "is in no member.")


def storm_build(nd, series, T, store, first_run=FIRST_RUN):
    """same_build's records with D's four pieces: "D" = {"DH", "DN"} or None, "why_D" its first missing piece, "night" =
    storm, quiet or unknown (the rerun's quiet-day flag) and "aft" = D's 18Z to 00Z part is 0.5" or more; both at the rule's cell."""
    by, aft, out = {s["name"]: s for s in series}, {}, []
    for r in nd["recs"]:
        s = by[r["series"]]
        end = obs_end(s["kind"], r["day"])
        ev = window_value(T, end, "short evening", s["point"], s["cells"][r["cell"]], s["var"], first_run)
        pieces = [("HRRR's 12z run", (r["fc"]["first24 morning"], r["why_fc"]["first24 morning"])), ("HRRR's 00z run", ev),
                  ("NBM's 12z run", same_sum(store, s["point"], eve_span(end, "first24 morning")[0], 0, 6)),
                  ("NBM's 18z run", same_sum(store, s["point"], eve_span(end, "eve")[0], 0, 6))]
        why = next((f"no D: {k}: {w.replace('no N′: ', '')}" for k, (v, w) in pieces if v is None), None)
        h12, h00, n12, n18 = (v for _, (v, _) in pieces)
        if r["cell"] == "scored":
            aft[r["series"], r["day"]] = None if why else (h00 + n18) / 2 >= QUIET_IN - 1e-9
        out.append(dict(r, D=None if why else {"DH": h12 + h00, "DN": n12 + n18}, why_D=why, night=STORM_NIGHT[r["quiet"]["quiet day"]]))
    for r in out:
        r["aft"] = aft.get((r["series"], r["day"]))
    return {"recs": out, "groups": nd["groups"], "km": nd["km"], "calendar": nd["calendar"]}


def storm_out(r, view, report=True):
    """The first reason a record is out of a view, None if it is a row: the report's, O_H's, the kind of night, O_N's, D's."""
    if report and r["why_obs"]:
        return r["why_obs"]
    if r["H"]["W3"] is None:
        return r["why_H"]["W3"]
    if r["night"] == "unknown" or (view == "storm" and r["night"] == "quiet"):
        return "quiet day" if r["night"] == "quiet" else "kind of night unknown"
    if r["N"]["W3"] is None or r["D"] is None:
        return r["why_N"]["W3"] or r["why_D"]
    if view == "afternoon" and not r["aft"]:
        return 'under 0.5" from 18Z to 00Z' if r["aft"] is False else "no D at the rule's cell"
    return None


def storm_with(rows, d):
    """The rows with the members' totals under one daytime estimate."""
    return [dict(r, H=r["OH"] + d(r), N=r["ON"] + d(r), X=r["OX"] + d(r)) for r in rows]


def storm_rows(srecs, view, names, cell, report=True, blind=False):
    """The rows of one view, series (or pool) and cell. blind (step 0): the report's value is never carried, so nothing drawn
    from these rows can hold it; report=False also keeps the mornings with no report."""
    out = []
    for r in srecs:
        if r["series"] in names and r["cell"] == cell and storm_out(r, view, report) is None:
            h, n, d = r["H"]["W3"], r["N"]["W3"], r["D"]
            out.append({"site": r["series"], "day": r["day"], "season": r["season"], "end_h": r["end_h"], "step": r["step"],
                        "obs": None if blind or not report else r["obs"], "OH": h, "ON": n, "OX": (h + n) / 2, **d, "D": (d["DH"] + d["DN"]) / 2})
    return storm_with(out, STORM_D["D"])


def storm_cut(rows, cut):
    return [r for r in rows if cut is None or max(r["OH"], r["ON"]) >= cut - 1e-9]


def storm_blocks(rows):
    """Drawn once on a view's every-night table from the report, H* and N*; every cut, pair and daytime estimate keeps them. In
    step 0 the rows carry no report and the two totals alone draw them."""
    return blocks([dict(r, a=r["H"], b=r["N"], obs=0.0 if r["obs"] is None else r["obs"]) for r in rows], WET["asnow"])


def storm_reach(nd, blind=False):
    """{("storm", series, cut): [why it cannot pass]}, as same_reach. blind: on step 0's blocks."""
    out = {}
    for title, mem, _, reading in nd["groups"]:
        if not reading:
            continue
        data = [storm_rows(nd["recs"], "storm", {m["name"] for m in mem}, cname, blind=blind) for cname, _ in series_cells(mem[0])]
        for lab, cut in STORM_CUTS[1:]:
            why = set()
            for rows in data:
                bmap, rs = storm_blocks(rows), storm_cut(rows, cut)
                if len({bmap[r["day"]] for r in rs}) < MIN_BLOCKS_PRE:
                    why.add("under 20 blocks")
                sea = [[r for r in rs if r["season"] == y] for y in NBM_SEASONS]
                if sum(1 for q in sea if len(q) >= SEASON_MIN_N and len({bmap[r["day"]] for r in q}) >= SEASON_MIN_BLOCKS) < SEASONS_COUNT:
                    why.add("under three counting seasons")
            if why:
                out["storm", title, lab] = sorted(why)
    return out


def storm_spread(rows):
    """Forecast against forecast: ((mean, median) of |D_H - D_N|, (mean, median) of |O_H - O_N|, D's is the larger in either), or
    None under NBM_MIN_PRINT rows."""
    if len(rows) < NBM_MIN_PRINT:
        return None
    d, o = ([abs(r[a] - r[b]) for r in rows] for a, b in (("DH", "DN"), ("OH", "ON")))
    d, o = ((statistics.fmean(v), statistics.median(v)) for v in (d, o))
    return d, o, any(x > y + 1e-9 for x, y in zip(d, o))


def storm_noise(rows_by_cell):
    """The line step 0's noise rule prints beside a cell, or None: the rule holds at either grid cell."""
    at = [(clab, s) for clab, rows in rows_by_cell for s in [storm_spread(rows)] if s and s[2]]
    return ("the daytime uncertainty is larger than the difference tested (" + "; ".join(
        f"{clab}: |D_H − D_N| mean {d[0]:.2f}\", median {d[1]:.2f}\"; |O_H − O_N| {o[0]:.2f}\", {o[1]:.2f}\"" for clab, (d, o, _) in at) + ")") if at else None


def storm_forecast_lines(nd, report):
    """Step 0's forecast-against-forecast table on storm nights; report=False: before a report is asked for."""
    out = ["| series | cut | cell | site-mornings (dates) | mean D_H, D_N | mean O_H, O_N | O_H the larger | D_H − D_N apart: mean, median | "
           "O_H − O_N apart: mean, median | daytime uncertainty the larger |", "|---|---|---|---|---|---|---|---|---|---|"]
    for title, mem, _, _ in nd["groups"]:
        data = [(clab, storm_rows(nd["recs"], "storm", {m["name"] for m in mem}, cname, report, blind=True)) for cname, clab in series_cells(mem[0])]
        for lab, cut in STORM_CUTS:
            for clab, rows in data:
                rs = storm_cut(rows, cut)
                sp, head = storm_spread(rs), f"| {title} | {lab} | {clab} | {len(rs)} ({len({r['day'] for r in rs})}) | "
                if sp is None:
                    out.append(head + "– | – | – | – | – | – |")
                    continue
                m = {k: statistics.fmean(r[k] for r in rs) for k in ("DH", "DN", "OH", "ON")}
                (d, o, noisy), up = sp, sum(1 for r in rs if r["OH"] > r["ON"] + 1e-9)
                out.append(head + f"{m['DH']:.2f}, {m['DN']:.2f} | {m['OH']:.2f}, {m['ON']:.2f} | {100 * up / len(rs):.0f}% | "
                           f"{d[0]:.2f}, {d[1]:.2f} | {o[0]:.2f}, {o[1]:.2f} | {'yes' if noisy else 'no'} |")
    return out


def storm_shape_lines(nd):
    """Step 0: counts, and forecast against forecast. No report's value is read (storm_rows, blind) and no closeness computed."""
    out = ["## Short range against NBM, storm nights: shape (`research/PLAN.md` section 10, \"Storm nights\", step 0; counts and forecasts only)", "",
           STORM_NOTE, "", "Nothing here is built from a report's value: a report only has to exist. So blocks are drawn from the totals H∗ and "
           "N∗ alone, and the scored page, which also draws them from the report, can differ by a few.", "", "### Kinds of night", "",
           "Mornings with an overnight HRRR number at the rule's cell [nearest cell]: storm + quiet + unknown = the rerun's W3 candidates.", "",
           "| series | season | storm | quiet | unknown | W3 candidates | before a report is asked for: storm, quiet, unknown |", "|---|---|---|---|---|---|---|"]
    bounds, spans = [], [(season_name(y), (y,)) for y in NBM_SEASONS] + [(f"**{NBM_SPAN}**", NBM_SEASONS)]
    w3 = SAME_VIEWS[-1]
    for title, mem, _, _ in nd["groups"]:
        names, cells = {m["name"] for m in mem}, [c for c, _ in series_cells(mem[0])]
        for lab, ys in spans:
            got, cand, pre = [], [], []
            for cname in cells:
                rs = [r for r in nd["recs"] if r["series"] in names and r["cell"] == cname and r["season"] in ys and r["H"]["W3"] is not None]
                k = [[sum(1 for r in q if r["night"] == n) for n in STORM_NIGHT.values()] for q in ([r for r in rs if not r["why_obs"]], rs)]
                # the rerun's own reasons, from its own function: a row, a W3 gap of N', or "not a quiet day"
                why = [nbm_out(r, w3) for r in nd["recs"] if r["series"] in names and r["cell"] == cname and r["season"] in ys]
                q3, rest = sum(1 for x in why if x is None or x.startswith("no N′:")), sum(1 for x in why if x and x.startswith("not a quiet day"))
                got.append(k[0])
                pre.append(k[1])
                cand.append(q3 + rest)
                if len(ys) == 1 and (k[0][1] != q3 or k[0][0] + k[0][2] != rest):
                    bounds.append(f"{title}, {lab}, {cname}: {k[0][0]} storm + {k[0][1]} quiet + {k[0][2]} unknown against the rerun's {q3} quiet and {rest} left out")
            two = lambda v: f"{v[0]}" + (f" [{v[1]}]" if len(v) > 1 else "")  # noqa: E731
            out.append(f"| {title} | {lab} | " + " | ".join(two([g[i] for g in got]) for i in range(3)) + f" | {two(cand)} | "
                       + ", ".join(two([g[i] for g in pre]) for i in range(3)) + " |")
    out.append("")
    for vk, _, head in STORM_VIEWS:
        out += [f"### {head}", "", "Rows (blocks) at the rule's cell [nearest cell]; reasons out at the rule's cell, first reason only.", "",
                "| series | season | " + " | ".join(c[0] for c in STORM_CUTS) + " | gaps (no O_N or no D) of O_H's rows | out, by first reason |",
                "|---|---|" + "---|" * (len(STORM_CUTS) + 2)]
        for title, mem, _, _ in nd["groups"]:
            names, data = {m["name"] for m in mem}, []
            for cname, _ in series_cells(mem[0]):
                rows = storm_rows(nd["recs"], vk, names, cname, blind=True)
                data.append((cname, rows, storm_blocks(rows)))
            for lab, ys in spans:
                cells = []
                for _, cut in STORM_CUTS:
                    t = []
                    for _, rows, bmap in data:
                        rs = [r for r in storm_cut(rows, cut) if r["season"] in ys]
                        t.append(f"{len(rs)} ({len({bmap[r['day']] for r in rs})})")
                    cells.append(t[0] + (f" [{t[1]}]" if len(t) > 1 else ""))
                shown = None
                for cname, _, _ in data:
                    why = {}
                    for r in nd["recs"]:
                        if r["series"] in names and r["cell"] == cname and r["season"] in ys:
                            x = storm_out(r, vk) or "row"
                            why[x] = why.get(x, 0) + 1
                    gap = sum(n for k, n in why.items() if k.startswith(("no N′:", "no D")))
                    nh = gap + why.get("row", 0) + why.get('under 0.5" from 18Z to 00Z', 0)
                    if vk == "storm" and len(ys) == 1 and nh and gap / nh >= SAME_GAP_MAX:
                        bounds.append(f"{title}, {lab}, {cname}: O_N or D is missing on {gap} of O_H's {nh} rows (5% or more)")
                    shown = shown or (gap, nh, {k: n for k, n in why.items() if k != "row"})
                gap, nh, why = shown
                out.append(f"| {title} | {lab} | " + " | ".join(cells) + f" | {f'{gap} of {nh} ({100 * gap / nh:.0f}%)' if nh else '–'} | "
                           + ("; ".join(f"{k}: {n}" for k, n in sorted(why.items())) or "none") + " |")
        out.append("")
    out += ["### How far apart the forecasts sit, storm nights", "", "Forecast against forecast, inches. Last column: the mean or the median of |D_H − D_N| "
            "is larger than the same statistic of |O_H − O_N|; a \"yes\" at either cell prints beside that cut's result. A check that flatters: "
            "the two daytime estimates share errors.", "", "The rows above (a report exists):", "", *storm_forecast_lines(nd, True), "",
            "Before a report is asked for:", "", *storm_forecast_lines(nd, False), ""]
    few = storm_reach(nd, blind=True)
    out += ["### Bounds", "", "Storm, quiet and unknown mornings add up to the rerun's W3 candidates (series, season, cell); O_N or D missing on under 5% of "
            "O_H's storm-night rows per season.", ""] + ([f"- **OUTSIDE:** {b}" for b in bounds] or ["All inside."])
    out += ["", "### Reading cells that cannot pass (under 20 blocks in all, or under three seasons with 10+ site-days from 3+ blocks, at either cell)", ""]
    out += [f"- {t}, {c}: {' and '.join(w)} (both pairs)" for (_, t, c), w in few.items()] or ["None."]
    out += ["", f"Reading cells: {4 * sum(1 for g in nd['groups'] if g[3])} ({2 * len(few)} of them on this list)."]
    return out


def storm_labels(pair, win, rows_by_cell):
    """A pass's labels: always a second look; the bias label per cell, read on the overnight means against the mean of (report - D)."""
    out = [SECOND_LOOK]
    for clab, rows in rows_by_cell:
        b = nbm_bias([dict(r, H=r["OH"], N=r["ON"], X=r["OX"], obs=r["obs"] - r["D"]) for r in rows], pair, win)
        if b:
            out.append(f"bias: {b} ({clab}" + (", read as possibly D's bias)" if b == "says less" and win != "N" else ")"))
    return out


def storm_evaluate(nd):
    """As same_evaluate, for the storm views: "tests" with D, "by_d" {estimate: {pair: [test per cell]}}, "win" after the D guard and
    "refused" {pair: (member, [the estimates that do not keep it])} for a pass the guard takes away."""
    out = {}
    for vk, may, _ in STORM_VIEWS:
        for title, mem, pooled, reading in nd["groups"]:
            data = []
            for cname, clab in series_cells(mem[0]):
                rows = storm_rows(nd["recs"], vk, {m["name"] for m in mem}, cname)
                data.append((clab, rows, storm_blocks(rows)))
            for lab, cut in STORM_CUTS:
                rb = [(clab, storm_cut(rows, cut)) for clab, rows, _ in data]
                by_d = {k: {p: [nbm_test(storm_with(rs, d), p, bmap, pooled) for (_, rs), (_, _, bmap) in zip(rb, data)] for p in NBM_PAIRS}
                        for k, d in STORM_D.items()}
                rd = may and reading and cut is not None
                win, refused = dict.fromkeys(NBM_PAIRS[:2]), {}
                for p in win if rd else ():
                    w = nbm_winner(by_d["D"][p])
                    lost = [k for k in STORM_GUARD if w and nbm_favours(by_d[k][p], p) != w]
                    if lost:
                        refused[p] = w, lost
                    else:
                        win[p] = w
                out[vk, title, lab] = {"rows": rb, "blocks": [b for *_, b in data], "tests": by_d["D"], "by_d": by_d, "reading": rd, "win": win,
                                       "refused": refused, "labels": {p: storm_labels(p, w, rb) for p, w in win.items() if w}}
    return out


def storm_outcome(h_n, x_n, x_h_favours):
    """The ordered list, 1 to 5 as STORM_OUTCOMES: the rerun's first four conditions, then "not shown". A refused pass comes in as None."""
    return {6: 5}.get(k := same_outcome(h_n, x_n, x_h_favours, False), k)


def storm_pass_text(x):
    (_, title, lab), (a, b), w, labels = x
    return f"{title}, {lab}, {STORM_SHOW[a]} against {STORM_SHOW[b]}: **{STORM_SHOW[w]} closer** [{'; '.join(labels)}]"


def storm_refused(ev):
    """One line per pass the D guard took away."""
    return [f"{title}, {lab}, {STORM_SHOW[p[0]]} against {STORM_SHOW[p[1]]}: {STORM_SHOW[w]} met the pass rule with D, but does not hold more "
            f"block votes at both cells with {' or '.join(lost)}: **refused by the D guard, counts as no pass**"
            for (_, title, lab), c in ev.items() for p, (w, lost) in c["refused"].items()]


def storm_power(nd):
    """The power line with this page's own counts: the primary cell's rows and dates before a report is asked for."""
    vk, title, lab = STORM_PRIMARY
    mem = next((m for t, m, _, _ in nd["groups"] if t == title), None)
    if mem is None:
        return ""
    got = []
    for cname, clab in series_cells(mem[0]):
        rs = storm_cut(storm_rows(nd["recs"], vk, {m["name"] for m in mem}, cname, report=False), dict(STORM_CUTS)[lab])
        got.append(f"{len(rs)} site-mornings on {len({r['day'] for r in rs})} dates ({clab})")
    return " " + STORM_POWER.format(" and ".join(got))


def storm_outcome_lines(ev, power=""):
    c = ev.get(STORM_PRIMARY)
    if c is None or not c["reading"]:
        return ["**Not read:** the Colorado pool needs Steamboat, Arapahoe Basin and Copper Mountain (`--resorts`)."]
    hn, xn, xh = NBM_PAIRS
    fav = nbm_favours(c["tests"][xh], xh)
    k = storm_outcome(c["win"][hn], c["win"][xn], fav)
    name, text = STORM_OUTCOMES[k]
    show = f"favours {STORM_SHOW[fav] if fav else 'neither at both cells'}" if min(t["all4"]["n"] for t in c["tests"][xh]) >= NBM_MIN_PRINT else "too few rows"
    out = [f"**Outcome {k}: \"{name}\".** {text}", "", "A proposal for Aybars; it edits no brief or card. Labels print beside an outcome and never "
           "change which fires.", "", "Primary cells (Colorado pool, storm nights, either says 3\"+ overnight):", ""]
    for p in (hn, xn):
        w = c["win"][p]
        out.append(f"- {STORM_SHOW[p[0]]} against {STORM_SHOW[p[1]]}: " + (storm_pass_text((STORM_PRIMARY, p, w, c["labels"][p])) if w else
                   "no pass (refused by the D guard)" if p in c["refused"] else "no pass"))
    out.append(f"- {STORM_SHOW['X']} against {STORM_SHOW['H']} (a sign, not a test): {show}")
    noise = storm_noise(c["rows"])
    if noise:
        out.append(f"- **In this cell {noise}.**")
    if k == 3:
        hid = "passed" if c["win"][hn] == "N" else "did not pass (refused by the D guard)" if c["refused"].get(hn, (None,))[0] == "N" else "did not pass"
        out += ["", f"Hidden by the first match: {STORM_SHOW['N']} {hid} against {STORM_SHOW['H']}."]
    out += ["", "Passes refused by the D guard, any reading cell: " + ("; ".join(storm_refused(ev)) or "none") + "."]
    if k == 5:
        site = [x for x in nbm_passes(ev) if x[0][1] != POOL_CO]
        out += ["", "Not covered by this outcome, site cells that passed: " + ("; ".join(map(storm_pass_text, site)) or "none") + ".",
                "", NBM_POWER + power, "", "Site-days closer in the primary cells: " + "; ".join(
                    f"{STORM_SHOW[p[0]]} against {STORM_SHOW[p[1]]}, {clab}, n={t['all4']['n']}: {same_shares(t['all4'], p, STORM_SHOW)}"
                    for p in (hn, xn) for (clab, _), t in zip(c["rows"], c["tests"][p])) + "."]
    return out


def storm_changed(rows, pair, bmap):
    """(rows, blocks) whose vote differs between D_H alone and D_N alone; to or from a tie counts as a change."""
    def votes(k):
        w = [closer(r["obs"], r[pair[0]], r[pair[1]], r["step"]) for r in storm_with(rows, STORM_D[k])]
        net = {}
        for r, c in zip(rows, w):
            net[bmap[r["day"]]] = net.get(bmap[r["day"]], 0) + {"a": 1, "b": -1, "tie": 0}[c]
        return w, {b: (n > 0) - (n < 0) for b, n in net.items()}
    (wh, bh), (wn, bn) = map(votes, STORM_GUARD)
    return sum(x != y for x, y in zip(wh, wn)), sum(bh[b] != bn[b] for b in bh)


def storm_day_lines(c):
    """What is left for the night: the mean of (report - D) beside each member's overnight mean, and the noise rule."""
    out = ["| cut | cell | site-days | mean of report − D | mean overnight O_H, O_N, average | report − D below zero (each a vote for the drier member) |",
           "|---|---|---|---|---|---|"]
    for lab, x in c:
        for clab, rs in x["rows"]:
            left = [r["obs"] - r["D"] for r in rs]
            out.append(f"| {lab} | {clab} | {len(rs)} | " + (
                hide(f"{statistics.fmean(left):+.1f}", (r.get("site") for r in rs)) + " | " + ", ".join(f"{statistics.fmean(r[k] for r in rs):.1f}" for k in ("OH", "ON", "OX"))
                + " | " + hide(f"{100 * sum(v < -1e-9 for v in left) / len(left):.0f}%", (r.get("site") for r in rs)) + " |" if len(rs) >= STORM_MIN_VALUES else "– | – | – |"))
    return out + [""] + [f"- **{lab}: {n}.**" for lab, x in c for n in [storm_noise(x["rows"])] if n]


def storm_guard_lines(c):
    """Every pair with each daytime estimate: block votes only; the last two are descriptions, never a pass."""
    out = ["| cut | pair | cell | site-days | block votes with " + " | ".join(STORM_D) + " | rows, blocks whose vote changes from D_H to D_N | D guard |",
           "|---|---|---|---|" + "---|" * (len(STORM_D) + 2)]
    for lab, x in c:
        for p in NBM_PAIRS:
            g = (f"refused: {STORM_SHOW[x['refused'][p][0]]} not kept with {' or '.join(x['refused'][p][1])}" if p in x["refused"]
                 else f"kept: {STORM_SHOW[x['win'][p]]}" if x["win"].get(p) else "–")
            for i, (clab, rs) in enumerate(x["rows"]):
                few = len(rs) < NBM_MIN_PRINT
                out.append(f"| {lab} | {STORM_SHOW[p[0]]} / {STORM_SHOW[p[1]]} | {clab} | {len(rs)} | "
                           + " | ".join(same_votes([x["by_d"][k][p][i]]) for k in STORM_D) + " | "
                           + ("–" if few else "{}, {}".format(*storm_changed(rs, p, x["blocks"][i]))) + f" | {g} |")
    return out


def storm_md(nd, full=False):
    """The storm-nights section of paired.md."""
    ev = storm_evaluate(nd)
    few, passes, refused = storm_reach(nd), nbm_passes(ev), storm_refused(ev)
    tried = [k for k, c in ev.items() if c["reading"] for _ in c["win"]]
    out = ["## Short range against NBM, storm nights: the night before with snow already falling (PLAN section 10, \"Storm nights\")", "",
           STORM_NOTE + " Because the three hold the same D, a pair is decided by which overnight number is nearer to (report − D).", "",
           f"**A second look on the same storms, not a fresh test:** every pass carries \"{SECOND_LOOK}\". Where H∗ is closer than N∗, X∗ is too: the two "
           "pairs against N∗ are not independent chances. On the real evening the resort's own report of the day so far is better than D; none is in the "
           "archive, so this tests the overnight number, not the total.", "",
           "**What an error in D does.** Random error pushes votes toward a coin flip, and rows won narrowly move most, so a pass decided by a few votes is "
           "read with that in mind. A bias tilts the test: D too low favours the member with more overnight snow, too high the one with less. Expected before "
           "any result: D more likely high than low, and NBM the wetter overnight member in the pool, which favours H∗ and X∗. A pass for either with "
           "\"says less\" is read as possibly D's bias; a pass for N∗ is against that lean.", "",
           f"Pass rule: {NBM_SPAN} together 20+ site-days, 20+ non-tied blocks, exact two-sided P under 0.05 (a pool also 20 distinct dates), at the rule's "
           "cell and the nearest; at least three seasons count (10+ site-days from 3+ blocks) and none of them votes the other way; **and the D guard:** the "
           "same winner holds more non-tied block votes at both cells with D_H alone and with D_N alone. The guard does not cover a bias the two estimates "
           "share; for that the pairs also print with 0.75 × D and 1.25 × D (a description, never a pass). Anything less is a description, as are every night "
           f"without a cut, X∗ against H∗, afternoon snow, all nights, {', '.join(SAME_DESC)}. The bias label is read on the overnight means against the "
           "mean of (report − D).", "", NBM_POWER + storm_power(nd), "", "### Outcome", "", *storm_outcome_lines(ev, storm_power(nd)), "", "### Cells tried and passed", "",
           f"Passed {len(passes)} of {len(tried)} reading cells tried; of the {len([k for k in tried if k not in few])} that could pass (20 blocks and three "
           f"counting seasons), {len([x for x in passes if x[0] not in few])}. Refused by the D guard: {len(refused)}. At 5% about one of 24 would pass by "
           "chance (cells share storms and the two pairs move together, so they are not independent).", ""]
    out += [f"- {storm_pass_text(x)}" for x in passes] + [f"- {x}" for x in refused] + [""]
    for vk, _, head in STORM_VIEWS:
        out += [f"### {head}", ""]
        for title, _, _, _ in nd["groups"]:
            c = [(lab, ev[vk, title, lab]) for lab, _ in STORM_CUTS]
            out += [f"#### {head.split(' (')[0]}: {title}", "", *same_pair_lines(c, STORM_SHOW), "", *storm_day_lines(c), "", *storm_guard_lines(c), "",
                    "Totals (D plus the overnight number) against the report:", "", *same_member_lines(c, STORM_SHOW, STORM_MIN_VALUES), ""]
    return page("\n".join(out) + "\n", full)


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


def load_everything(root, resort_paths, nbm=False, same=False, storm=False):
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
    asnow = _ff().load_asnow(root, [season_name(y) for y in HRRR_SEASONS]) if nbm else {}
    store = same_load(root, {s["point"] for s in series if s["name"] in NBM_READ + SAME_DESC}) if same else None
    same = same_build(series, recs, T, asnow, store, same_km(root, series, store)) if store else None
    return {"same": same, "storm": storm_build(same, series, T, store) if storm and same else None,
            "nbm": nbm_build(series, recs, T, asnow) if asnow else None, "series": series, "recs": recs, "rrecs": rrecs, "core": core, "ctab": ctab, "ctab_r": ctab_r,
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
    if d["nbm"]:
        out += nbm_shape_lines(d["nbm"]) + [""]
    if d["same"]:
        out += same_shape_lines(d["same"]) + [""]
    for _, _, _, head in RRFS_SOURCES:
        out += coverage_lines([r for r in d["rrecs"] if r["period"] == head], d["series"], f"RRFS: {head}", split=False) + [""]
    out += ["## Tables built in memory (not written by `coverage`)", "", "| file | characters |", "|---|---|"]
    out += [f"| {k} | {len(v):,} |" for k, v in sorted(reports.items())]
    return "\n".join(out) + "\n"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Short-range scorer (research/PLAN.md section 6, Scorer design)")
    ap.add_argument("cmd", choices=["coverage", "nbm-shape", "nbm-same-shape", "nbm-storm-shape", "score"])
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--resorts", nargs="*", default=[])
    ap.add_argument("--private-out")
    ap.add_argument("--nbm", action="store_true", help="score: add section 10 to paired.md (only after its step 0 was reviewed)")
    ap.add_argument("--nbm-same", action="store_true", help="score: add section 10's same-time rerun to paired.md (only after its step 0 was reviewed)")
    ap.add_argument("--nbm-storm", action="store_true", help="score: add section 10's storm nights to paired.md (only after its step 0 was reviewed)")
    a = ap.parse_args(argv)
    storm = a.cmd == "nbm-storm-shape" or (a.cmd == "score" and a.nbm_storm)
    if a.cmd == "score" and not a.reviewed:
        sys.exit("score refused: pass --reviewed only after the scoring code has been reviewed (design before results)")
    priv_dir = check_private_out(a.private_out, (a.data, a.out)) if a.private_out else None
    d = load_everything(pathlib.Path(a.data), a.resorts, nbm=a.nbm or a.nbm_same or a.cmd not in ("score", "nbm-storm-shape"),
                        same=a.nbm_same or storm or a.cmd in ("coverage", "nbm-same-shape"), storm=storm)
    if (a.nbm or a.cmd == "nbm-shape") and not d["nbm"]:
        sys.exit(f"no NBM snowfall under {a.data}/blend/asnow: section 10 cannot be built")
    if (a.nbm_same or a.cmd == "nbm-same-shape") and not d["same"]:
        sys.exit(f"no NBM 1 h snowfall under {a.data}/blend/asnow1h: section 10's same-time rerun cannot be built")
    if storm and not d["storm"]:
        sys.exit(f"no NBM 1 h snowfall under {a.data}/blend/asnow1h: section 10's storm nights cannot be built")
    if a.cmd == "score" and (a.nbm_same or a.nbm_storm):
        if a.nbm_same and not d["nbm"]:
            sys.exit(f"no NBM snowfall under {a.data}/blend/asnow: the first reading's rows, set beside the rerun's, cannot be built")
        left = same_unaccounted(d["same"])
        if left:
            sys.exit(f"score --nbm-{'same' if a.nbm_same else 'storm'} refused: {left} run-days of {NBM_SPAN} are neither stored whole nor named in the missing "
                     "list (research/PLAN.md section 10; nbm-same-shape lists them)")
    out = pathlib.Path(a.out)
    if a.cmd == "nbm-same-shape":          # step 0 of the rerun: as below, no closeness
        text = "# Short range against NBM, same time: step 0\n\n" + "\n".join(same_shape_lines(d["same"])) + "\n"
        out.mkdir(parents=True, exist_ok=True)
        (out / "nbm-same-shape.md").write_text(text, encoding="utf-8")
        return text
    if a.cmd == "nbm-storm-shape":         # step 0 of the storm nights: no report's value is read, no closeness
        text = "# Short range against NBM, storm nights: step 0\n\n" + "\n".join(storm_shape_lines(d["storm"])) + "\n"
        out.mkdir(parents=True, exist_ok=True)
        (out / "nbm-storm-shape.md").write_text(text, encoding="utf-8")
        return text
    if a.cmd == "nbm-shape":               # step 0: no table of section 6 or 10 is built, so no closeness is computed
        text = "# Short range against NBM, step 0\n\n" + "\n".join(nbm_shape_lines(d["nbm"])) + "\n"
        out.mkdir(parents=True, exist_ok=True)
        (out / "nbm-shape.md").write_text(text, encoding="utf-8")
        return text
    reports, priv, b, e, v = build_reports(d)
    sections = []
    if a.cmd == "score" and a.nbm:
        sections.append(lambda full: nbm_md(d["nbm"], full))
    if a.cmd == "score" and a.nbm_same:
        sections.append(lambda full: same_md(d["same"], d["nbm"], full))
    if storm:
        sections.append(lambda full: storm_md(d["storm"], full))
    whole = {}
    if priv_dir and a.cmd == "score" and d["resorts_given"]:
        whole = {"snow-full.md": snow_md(d["series"], d["recs"], full=True),
                 "paired-full.md": "\n".join([paired_md(b, e, d["labels"], v, full=True), *(f(True) for f in sections)])}
    if sections:
        reports["paired.md"] = "\n".join([reports["paired.md"], *(f(False) for f in sections)])
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "coverage":
        text = coverage_md(d, b, e, reports, v)
        (out / "coverage.md").write_text(text, encoding="utf-8")
        return text
    for name, text in reports.items():
        (out / name).write_text(text, encoding="utf-8")
    for name, text in whole.items():
        priv_dir.mkdir(parents=True, exist_ok=True)
        (priv_dir / name).write_text(text, encoding="utf-8")
    if priv_dir and priv:
        priv_dir.mkdir(parents=True, exist_ok=True)
        (priv_dir / "rrfs_resort_days.md").write_text(priv, encoding="utf-8")
    return None


if __name__ == "__main__":
    main()
