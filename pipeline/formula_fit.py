#!/usr/bin/env python3
"""Combining formula (research/PLAN.md section 8, design fixed Dec 20 2026): coverage, fit and apply. Standard library
only (the loaders it reuses read CSV); no network.

  coverage --rd RD [--main MAIN] [--private DIR]       counts only: rows, inputs found, reported mornings, pooling
                                                       counts. Without DIR (or with DIR lacking the two files) the
                                                       report counts are "not read".
  fit      --rd RD --private DIR --out OUT --reviewed [--main MAIN] [--label L]
                                                       the whole recipe four times (CROSS-FITTING); writes only
                                                       coefficients, tables, counts, error aggregates and a sha256
                                                       manifest. Refuses without --reviewed, without both files, or
                                                       while a fit season's NBM snowfall pull is unfinished (a run-day
                                                       of Nov 1 to Apr 30 neither stored nor logged as a gap).
  apply    --packet P.json --coef SET.json --picks picks.csv --out OUT.csv
                                                       formula and F0 rows for one packet, from its machine-readable
                                                       block (PACKET_BLOCK_SCHEMA) and one frozen set only; refuses a
                                                       season that is not a batch 2 season exactly as written
                                                       ("2024-25"), and any set but the one lacking that season.
  diagnose --rd RD --replay RPD [--main MAIN] [--private DIR] (--check | --reviewed --out OUT) [--s1]
                                                       research/PLAN.md §9 (big-day under-call), steps 0, 1 and 2.
                                                       --check prints counts and a yes or no per bound only; the run
                                                       writes aggregates, a sha256 manifest and the outcome to OUT
                                                       (for replay-data bigday/). Both refuse without DIR's two files;
                                                       the run refuses without --reviewed, and stops (outcome 3) when
                                                       pool A does not reproduce formula-v1. RPD = a checkout of
                                                       replay-data (formula/summary.md, replay/, batch2/).
                                                       With --s1 (step 2): --check --s1 prints S1's fold sizes (counts
                                                       only, for the ten verdict cells, no flag); --reviewed --s1 --out
                                                       OUT redoes step 1 on the same data, refuses unless it names
                                                       outcome 2, fits S1 on the flagged cells and runs the held-out
                                                       check, and writes s1.md, s1.csv and s1_script.sha256 beside
                                                       step 1's files (refused unless they match step 1's
                                                       manifest.json), rehashing every file in OUT into manifest.json.
RD = a checkout of research-data (blend/asnow, blend/core, backtest/prev, hrrr, rendezvous-bowl); MAIN = a checkout of this repo
(pipeline/obs.json, research/hrrr_points.json); DIR = the untracked private/ folder (CLAUDE.md): resort_daily_snow.csv
and resort_daily_snow_wy_ut.csv, read with replay.read_resort (estimated=no is a report; anything else, or a blank,
is not).

ROW (PLAN §7/§8). One site, issue day D (as at 09:30 MT on D), lead 1 = report morning D+1, lead 2 = report mornings
D+2 and D+3 summed. Target R = the private record's resort-reported snow at the site's resort (replay.RESORT_NAME:
Jackson Hole and Steamboat are the resort headline), summed over the row's mornings; a morning estimated or missing
makes NO fit row. A row's season is D's (Jul-Jun). Fit rows: §1's ski days (Nov 15 to Apr 15), read here as every
morning of the row inside them. Report clock: obs.json "reports" primary report_mt (Alta 04:00 MST, Targhee 07:00 MT,
05:00 MT elsewhere); Winter Park and Snowmass have none and use the assumed 05:00 (clock_status "assumed"); Copper's
05:00 is "unconfirmed" (replay.CLOCK_UNCONFIRMED). Both kinds are fitted and labelled; §7's verdicts use the five
confirmed sites (not decided here).

INPUTS (PLAN §8 table; one stated run each, nothing later than 09:30 MT on D):
  N  NBM deterministic snowfall (ASNOW), blend/asnow/<season>.csv, the 06z run of D only (metres; x 39.3701 to
     inches, replay.cmd_baseline's factor, so an exact N equals §7's snow baseline). A day stored from any other run
     gives no row (never the 00z fallback); a missing run or period gives no row. Periods: where every morning of the
     row is tiled exactly by the run's periods (replay.tile over replay.run_periods(last=168): 6 h periods where they
     fit, 1 h to f036) N is that sum, n_exact = true. Otherwise the WHOLE row uses the nearest 6 h periods, four per
     report morning (eight at lead 2): for each morning the 24 h ending at the 6 h boundary nearest its report end
     (a tie takes the earlier), n_offset_h = that boundary minus the report end (Alta lead 2 +1, Targhee lead 2 -2 in
     standard time). An offset row is never an NBM pair (n_exact false).
  W  NBM core 6 h water, blend/core/<season>.csv, the 07z run of D only (a 01z fallback gives no W). Its periods end
     on synoptic hours (f011, f017, ...); a morning ending on one is tiled exactly, else the four periods ending at the
     nearest synoptic hour (tie: earlier); w_offset_h as for N. PLAN gives no tiling rule for W: this mirrors N's.
  IFS 0.25, GEM, GFS daily water: backtest/prev via backtest_score.assemble with issue day D (§1's issue-cutoff check
     counted from D: every hour's source run started by 00z of D), over the 24 hours ending at the report end of each
     morning (the report clock, not the 12Z ski morning). A morning holding an hour the check could not replace
     ("approximate") or any missing hour gives no value. GFS at lead 1 only; IFS and GEM at leads 1 and 2.
  HRRR water: the 00z run of D, lead 1 only, at §6's resort cell (hrrr_score.RESORTS point, rule_cell on the stated
     stake height), window total from stored run totals (hrrr_archive_fetch.window_total). The 00z run stores leads
     8, 11, 12, 24, 32, 35, 36, 48 only, so Grand Targhee's 07:00 morning (leads 14-38 or 13-37) has NO HRRR value.
  Not used: NBM water percentiles, 700 hPa, month.

LADDER (declared in PLAN; no other is tried). Inches of snow; water in inches.
  F0 = N.   F1 = k x N, k per site and lead.   F2 = k x g(N), g(N) = N to 3", then straight lines through 6 x r6 at
  6" and 12 x r12 at 12", N x r12 above; r6, r12 per region; g refuses r12 < r6/2 (it would fall), and the search
  skips such pairs.   F3 = k x g(N') with F2's k and r: C = plain mean of the members' rescaled water (IFS, GEM; at
  lead 1 also GFS and HRRR); a member's scale = sum of W / sum of the member over the training seasons' fit rows of
  that site and lead where both are complete (no scale when that sum is 0: the member is then unused there).
  N' = N x ((1 - w)W + wC) / W where W >= 0.05", else max(0, N + 12 w (C - W)). w per region in 0..0.5. A row with
  fewer than two members covering all its mornings, or no W, takes F2's number and is flagged (f3_fallback). Rows
  before Feb 3 2024 take F2's number too, flagged, in the fit and in left-out predictions ("F3's w on rows from Feb 3
  2024"; read as the domain of F3, so it is fitted and tested on the same kind of rows). The archive's first IFS
  row is D = Feb 5 2024 (research-data cdd6b67, checked at Alta), so lead-1 rows of Feb 3 and 4 run F3 on GEM, GFS
  and HRRR alone. apply cannot enforce the Feb 3 2024 cut, since the packet block holds no date; batch 2 does not
  reach it (its eligible days need IFS, replay.ELIG_LEADS).
  At most 25 fitted numbers (16 k + 6 r + 3 w); the fit stops if more would be fitted.

POOLING (from counts alone, on the training rows of each fit, before it runs). A number needs POOL_ROWS (40) rows from
POOL_BLOCKS (20) storm blocks where it acts: N >= 1" for k, 3" for r6, 9" for r12; for w (PLAN names no threshold)
N >= 1" among the rows F3 acts on. Storm blocks (§6's): per region and lead, over issue days with a fit row, a day is
wet if any site of the region has N >= 1" at that lead; each run of consecutive wet days is one block, each run of
dry days one block, a day without a row ends a run; "storm blocks" counts the distinct blocks holding the qualifying
rows. Short at its own level, a number is pooled one level up (PLAN: site, region, all). k: the region's short sites
share one k per lead if their rows are enough; else, if the region has a site with its own k, they take a k fitted on
every row of the region at that lead ("k|<region>:rows|L<lead>"); else they go to "all", where every still-short site
of that lead shares one k if their rows are enough, else takes a k fitted on every row of that lead
("k|all:rows|L<lead>"). r6, r12, w: the short regions share one number if their rows are enough, else take one fitted
on every region's rows ("<kind>|all:rows"; for w, every row F3 acts on). A number fitted on a wider level's rows is
fitted on all of them, the rows of sites or regions that keep their own number included (those rows move only it).
Only a number short on every row of its kind is not fitted: held at its neutral value (k = r = 1, w = 0), reported.

LOSS AND SEARCH. Mean absolute error over every fit row, dry days included (math.fsum). Fixed grid of 0.05 steps
(k, r in 0.5..2, w in 0..0.5) from k = r = 1, w = 0; parameters in a fixed order (k by lead then site order, r6 and
r12 by region, w by region); each is set to the grid value with the lowest loss (a tie keeps the current value, else
the lowest value); passes repeat until none moves. A rerun gives the same numbers.

RUNG (leave-one-season-out over the set's fit seasons). For each season s, every rung is fitted (pooling included) on
the set's other seasons and predicts s. Starting from F0, F1, F2, F3 in turn replace the standing rung if their
pooled left-out MAE is 5%+ lower AND not higher in any season that counts (10+ left-out rows of N >= 1" from 3+
blocks); else the standing rung stays (read: each candidate is compared with the rung standing at that point). Every
candidate's left-out error by season is written. The chosen rung, refitted on all the set's seasons, is also run on
2020-21 and 2021-22 (description).

RANGE TABLE (from the chosen rung's left-out predictions P and reports R of the set's fit rows; F0's own table from
P = N). Bands of P: under 1", 1-3, 3-6, 6-12, 12+; per lead, regions pooled. Ratio bands store percentiles 10, 25, 50,
75, 90 of R/P; the under-1" band stores R itself, in inches. A band needs BAND_ROWS (100) rows from BAND_BLOCKS (40)
blocks ("ten a tail" read as the reason for 100: ten rows beyond each of the 10th and 90th, not a second count). A
short ratio band merges with the ratio band below (1-3 with 3-6, the one above), repeatedly, highest short band first,
until none is short or the lead's ratio bands are one; still short, it pools with the same bands of the other lead;
still short, it is used and marked short. The under-1" band merges only across leads. Bands merged within a lead
share one entry. Across leads it is one-sided: a short group takes the other lead's rows of the same bands into its
own entry, and the other lead keeps its own entries unless it is short too.
Odds of 6, 12, 18": per lead and P on the 1..30" grid (0.5" steps), the share of the band's ratios with P x ratio >= the
bar, clipped to 5..95%; the under-1" band: the share of R >= the bar, same clip. apply rounds P to the nearest grid
step (halves up; over 30" reads 30"); P under 1" reads the under-1" band. Range = P x the 10th and 90th (under 1": R's
10th and 90th in inches); likely band = the 25th and 75th.

CROSS-FITTING. The recipe (pooling, fit, rung, range table) runs on SETS: all four fit seasons, and each of 2023-24,
2024-25, 2025-26 removed. A batch 2 row is predicted by the set lacking its season; apply refuses any other.

PRIVACY. fit writes coefficients, pooling counts, error aggregates (MAE and counts by set, rung and season), band
percentiles and odds rates, and a sha256 manifest: no row, date or residual. coverage prints integers only.

PACKET BLOCK (PACKET_BLOCK_SCHEMA): the machine-readable §8 block a replay-v2 packet carries under PACKET_BLOCK_KEY;
`block_rows` builds it from the archive (replay.py's batch 2 builder is to call it). It holds no date or season (the
packet hides the year), so apply takes the row's season from the committed picks file by replay_id.

Not here: T1's slice (batch 2's scorer in replay.py, PLAN §8 order of work step 3); leads past 2; any observation
beyond the resort record; NBM water percentiles.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402
import replay as rp  # noqa: E402

UTC = dt.timezone.utc
D1 = dt.timedelta(days=1)
H = dt.timedelta(hours=1)
MM = 25.4
M_TO_IN = 39.3701                 # replay.cmd_baseline's metres-to-inches factor (N exact = §7's baseline)
SITES = tuple(bs.REGION)          # CLN JHRV GTFM STORM CABTP SCEC2 CO070 SMASS
REGION = dict(bs.REGION)
REGIONS = ("Utah", "Jackson", "Colorado")
LEADS = (1, 2)
MORNINGS = {1: (1,), 2: (2, 3)}
FIT_SEASONS = ("2022-23", "2023-24", "2024-25", "2025-26")
DESC_SEASONS = ("2020-21", "2021-22")
BATCH2_SEASONS = ("2023-24", "2024-25", "2025-26")
SETS = (("all", FIT_SEASONS),) + tuple((f"minus-{s}", tuple(x for x in FIT_SEASONS if x != s)) for s in BATCH2_SEASONS)
ASSUMED_CLOCK = "05:00"
N_CYCLE, W_CYCLE, HRRR_CYCLE = "06", "07", 0
N_LAST = 168                       # the asnow product's last period end (blend_archive_fetch.ASNOW_LAST)
W_FIRST_END = 11                   # the 07z core run's first 6 h period ends at f011 (blend_archive_fetch header)
F3_FROM = dt.date(2024, 2, 3)
MEMBERS = ("ifs", "gem", "gfs", "hrrr")
MEMBER_MODEL = {"ifs": rp.IFS, "gem": rp.GEM, "gfs": rp.GFS}
MEMBER_LEADS = {"ifs": (1, 2), "gem": (1, 2), "gfs": (1,), "hrrr": (1,)}
MIN_MEMBERS = 2
W_MIN_IN = 0.05
SNOW_PER_WATER = 12.0
STEP = 0.05
KR_BOUNDS = (0.5, 2.0)
W_BOUNDS = (0.0, 0.5)
NEUTRAL = {"k": 1.0, "r6": 1.0, "r12": 1.0, "w": 0.0}
POOL_ROWS, POOL_BLOCKS = 40, 20
ACTS = {"k": 1.0, "r6": 3.0, "r12": 9.0, "w": 1.0}
WET_N = 1.0
RUNG_GAIN = 0.05
COUNT_ROWS, COUNT_BLOCKS, COUNT_N = 10, 3, 1.0
RUNGS = ("F0", "F1", "F2", "F3")
UNDER1 = "under 1"
BANDS = ((UNDER1, 0.0, 1.0), ("1-3", 1.0, 3.0), ("3-6", 3.0, 6.0), ("6-12", 6.0, 12.0), ("12+", 12.0, math.inf))
RATIO_BANDS = tuple(b[0] for b in BANDS[1:])
PCTS = (10, 25, 50, 75, 90)
BARS = (6, 12, 18)
ODDS_GRID = tuple(x / 2 for x in range(2, 61))      # 1.0 .. 30.0
ODDS_CLIP = (0.05, 0.95)
BAND_ROWS, BAND_BLOCKS = 100, 40
MAX_NUMBERS = 25
MAX_PASSES = 1000
PRIVATE_FILES = ("resort_daily_snow.csv", "resort_daily_snow_wy_ut.csv")
SET_VERSION = "formula-set-v1"

# ---------------------------------------------------------------- the packet's machine-readable §8 block
PACKET_BLOCK_KEY = "formula_inputs"
PACKET_BLOCK_VERSION = "formula-block-v1"
BLOCK_ROW_FIELDS = {
    "replay_id": "str: the replay's id; carries no date",
    "site": "str: one of SITES",
    "lead": "int: 1 (report morning D+1) or 2 (report mornings D+2 and D+3 summed)",
    "clock": "str: the report clock used (obs.json report_mt, or the assumed 05:00)",
    "clock_status": "str: confirmed | unconfirmed | assumed",
    "n_in": "number >= 0 or null: N, NBM ASNOW of the 06z run of D over the row's mornings, inches; null = no row",
    "n_exact": "bool: the run's periods tile every morning exactly (then the row is an NBM pair)",
    "n_offset_h": "int: hours the nearest 6 h periods end after (+) or before (-) the report end; 0 when exact",
    "n_periods": "int: periods summed (exact: as tiled; otherwise 4 per morning, 8 at lead 2)",
    "w_in": "number >= 0 or null: W, NBM core 6 h water of the 07z run of D over the row's mornings, inches",
    "w_offset_h": "int or null: as n_offset_h, for W's periods",
    "members_in": "object, keys exactly ifs, gem, gfs, hrrr: each member's raw water over the row's mornings, inches, "
                  "or null (not stored, not readable by the cutoff, or not used at this lead)",
}
PACKET_BLOCK_SCHEMA = {
    "key": PACKET_BLOCK_KEY,
    "version": PACKET_BLOCK_VERSION,
    "object": {"version": "str, exactly PACKET_BLOCK_VERSION", "rows": "list of row objects, keys exactly BLOCK_ROW_FIELDS"},
    "row": BLOCK_ROW_FIELDS,
}


# ---------------------------------------------------------------- dates and clocks
def season_of(d):
    return rp.season_of(d)


def season_issue_days(season):
    """Issue days D of a season whose every row morning (D+1 .. D+3) is a §1 ski day (Nov 15 .. Apr 15)."""
    y = int(season[:4])
    d, out = dt.date(y, 11, 1), []
    while d <= dt.date(y + 1, 4, 30):
        out.append(d)
        d += D1
    return out


def row_in_ski(day, lead):
    return all(bs.in_ski(day + k * D1) for k in MORNINGS[lead])


def site_clock(obs_cfg, site):
    """(report clock, status): obs.json primary report_mt; none stated -> the assumed 05:00."""
    prim = next(r for r in obs_cfg["reports"][site] if r.get("primary"))
    mt = prim.get("report_mt")
    if not mt:
        return ASSUMED_CLOCK, "assumed"
    return mt, ("unconfirmed" if site in rp.CLOCK_UNCONFIRMED else "confirmed")


def run_dt(day, hour):
    return dt.datetime(day.year, day.month, day.day, hour, tzinfo=UTC)


def hours_between(a, b):
    return (b - a).total_seconds() / 3600


def nearest_end(b, first, every=6):
    """The boundary first + every*j nearest lead b (a tie takes the earlier)."""
    lo = first + every * math.floor((b - first) / every)
    hi = lo + every
    return lo if (b - lo) <= (hi - b) else hi


def as_int(x):
    return int(x) if float(x).is_integer() else x


# ---------------------------------------------------------------- N: NBM snowfall, 06z run of D
N_PERIODS = rp.run_periods(last=N_LAST)


def load_asnow(rd, seasons):
    """{date: {"cycles": {..}, "vals": {(site, a, b): metres or None}}} from blend/asnow/<season>.csv."""
    out = {}
    for s in seasons:
        f = pathlib.Path(rd) / "blend" / "asnow" / f"{s}.csv"
        if not f.exists():
            continue
        with f.open(newline="") as fh:
            for r in csv.DictReader(fh):
                if r["units"] != "m":
                    raise ValueError(f"{f}: asnow units {r['units']!r}, expected m")
                e = out.setdefault(dt.date.fromisoformat(r["run_date"]), {"cycles": set(), "vals": {}})
                e["cycles"].add(r["cycle_utc"])
                e["vals"][(r["site"], int(r["lead_start_h"]), int(r["lead_end_h"]))] = \
                    float(r["asnow"]) if r["asnow"] != "" else None
    return out


def asnow_accounting(rd, asnow, seasons):
    """{season: (run-days expected, stored, logged as gaps, unaccounted)}. Expected = the pull's season
    (blend_archive_fetch.season_days, Nov 1 to Apr 30); stored = run-days in blend/asnow/<season>.csv (any run);
    gaps = run-days blend/asnow/<season>-log.csv marks "gap". Unaccounted run-days mean the pull has not finished."""
    import blend_archive_fetch as baf
    out = {}
    for s in seasons:
        exp = set(baf.season_days(s))
        stored = exp & set(asnow)
        gaps = set()
        log = pathlib.Path(rd) / "blend" / "asnow" / f"{s}-log.csv"
        if log.exists():
            with log.open(newline="") as fh:
                gaps = {dt.date.fromisoformat(r["run_date"]) for r in csv.DictReader(fh) if r["status"] == "gap"}
        gaps = (gaps & exp) - stored
        out[s] = (len(exp), len(stored), len(gaps), len(exp - stored - gaps))
    return out


def n_plan(day, lead, clock):
    """(periods [(a, b)], offset_h, exact) of N for a row, or (None, None, False) when no period set reaches it."""
    r0 = run_dt(day, int(N_CYCLE))
    ends = [hours_between(r0, rp.report_end_utc(clock, day + k * D1)) for k in MORNINGS[lead]]
    if all(float(b).is_integer() for b in ends):
        tiles = [rp.tile(int(b) - 24, int(b), N_PERIODS) for b in ends]
        if all(tiles):
            return [p for t in tiles for p in t], 0, True
    out, offs = [], []
    for b in ends:
        x = nearest_end(b, 0)
        if x - 24 < 0 or x > N_LAST:
            return None, None, False
        out += [(x - 24 + 6 * i, x - 18 + 6 * i) for i in range(4)]
        offs.append(x - b)
    return out, as_int(max(offs, key=abs)), False


def n_value(asnow, site, day, lead, clock):
    """({n_in, n_exact, n_offset_h, n_periods}, None) or (None, reason)."""
    e = asnow.get(day)
    if e is None:
        return None, "no 06z NBM snowfall run stored"
    if e["cycles"] != {N_CYCLE}:
        return None, "stored run is not the 06z run (a fallback run gives no row)"
    ps, off, exact = n_plan(day, lead, clock)
    if ps is None:
        return None, "no periods reach the mornings"
    vals = [e["vals"].get((site, a, b)) for a, b in ps]
    if any(v is None for v in vals):
        return None, "a snowfall period is missing"
    return {"n_in": math.fsum(vals) * M_TO_IN, "n_exact": exact, "n_offset_h": off, "n_periods": len(ps)}, None


# ---------------------------------------------------------------- W: NBM core water, 07z run of D
def w_value(core, site, day, lead, clock):
    """(w_in, w_offset_h) or (None, None)."""
    q = core.get(day)
    if not q or q["cycle"] != W_CYCLE:
        return None, None
    r0 = run_dt(day, int(W_CYCLE))
    ends, offs = [], []
    for k in MORNINGS[lead]:
        b = hours_between(r0, rp.report_end_utc(clock, day + k * D1))
        x = nearest_end(b, W_FIRST_END)
        if x - 24 < W_FIRST_END - 6:
            return None, None
        ends += [x - 18, x - 12, x - 6, x]
        offs.append(x - b)
    vals = [q["vals"].get((site, h)) for h in ends]
    if any(v is None for v in vals):
        return None, None
    return math.fsum(vals) / MM, as_int(max(offs, key=abs))


# ---------------------------------------------------------------- members
def morning_hours(clock, m):
    e = rp.report_end_utc(clock, m)
    return [e - H * i for i in range(23, -1, -1)]


def model_value(models, member, site, day, lead, clock):
    """Raw member water (in) over the row's mornings under §1's check from D, or None."""
    if lead not in MEMBER_LEADS[member]:
        return None
    series = models.get(MEMBER_MODEL[member], {}).get(site)
    if not series:
        return None
    tot = []
    for k in MORNINGS[lead]:
        m = day + k * D1
        a = bs.assemble(MEMBER_MODEL[member], series, morning_hours(clock, m), m, k)
        if a is None or a["approximate"]:
            return None
        tot.append(a["mm"])
    return math.fsum(tot) / MM


class HrrrCells:
    """The 00z HRRR run totals at each site's §6 resort cell."""

    def __init__(self, rd, main, seasons, obs_cfg):
        import hrrr_score as hs
        self.hs = hs
        rd, main = pathlib.Path(rd), pathlib.Path(main)
        files = sorted((rd / "hrrr").glob("points-*.csv"))
        self.cells, self.T = {}, {}
        if not files:
            return
        points = hs.load_points(files)
        hpoints = json.loads((main / "research" / "hrrr_points.json").read_text())
        extra = {}
        for site in SITES:
            point, _, slug, _ = hs.RESORTS[rp.RESORT_NAME[site]]
            cells = {(dj, di): c for (p, dj, di), c in points.items() if p == point}
            if not cells:
                continue
            h, _ = hs.target_height(point, slug, obs_cfg, hpoints)
            cell = hs.rule_cell(cells, h)
            self.cells[site] = (point, cell)
            extra.setdefault(point, set()).add(cell)
        self.T = hs.load_totals(rd, "hrrr", list(seasons), extra)

    def value(self, site, day, lead, clock):
        import hrrr_archive_fetch as hf
        if lead not in MEMBER_LEADS["hrrr"] or site not in self.cells:
            return None
        r0 = run_dt(day, HRRR_CYCLE)
        b = hours_between(r0, rp.report_end_utc(clock, day + D1))
        if not float(b).is_integer():
            return None
        point, cell = self.cells[site]
        try:
            v = hf.window_total(self.T, f"{day:%Y%m%d}{HRRR_CYCLE:02d}", self.hs.pkey(point, cell), "apcp",
                                int(b) - 24, int(b))
        except ValueError:
            return None
        return None if v is None else v / MM


# ---------------------------------------------------------------- the archive and its rows
class Archive:
    def __init__(self, rd, main, seasons=FIT_SEASONS + DESC_SEASONS, hrrr=True, members=True):
        """members False (diagnose, which reads N alone): no W, IFS, GEM or GFS is loaded; N is unchanged."""
        rd, main = pathlib.Path(rd), pathlib.Path(main)
        self.obs_cfg = json.loads((main / "pipeline" / "obs.json").read_text())
        self.clocks = {s: site_clock(self.obs_cfg, s) for s in SITES}
        self.asnow = load_asnow(rd, seasons)
        self.core = rp.load_blend(rd, "core", seasons) if members else {}
        self.models = rp.load_models(rd / "backtest", SITES) if members else {}
        self.hrrr = HrrrCells(rd, main, seasons, self.obs_cfg) if hrrr else None

    def inputs(self, site, day, lead):
        """Every input of one row (no report): a dict; n_in None with n_reason when there is no N."""
        clock, status = self.clocks[site]
        n, why = n_value(self.asnow, site, day, lead, clock)
        w, woff = w_value(self.core, site, day, lead, clock)
        mem = {m: model_value(self.models, m, site, day, lead, clock) for m in ("ifs", "gem", "gfs")}
        mem["hrrr"] = self.hrrr.value(site, day, lead, clock) if self.hrrr else None
        row = {"site": site, "region": REGION[site], "lead": lead, "day": day, "season": season_of(day),
               "clock": clock, "clock_status": status, "n_in": None, "n_exact": False, "n_offset_h": None,
               "n_periods": 0, "n_reason": why, "w_in": w, "w_offset_h": woff, "members_in": mem}
        if n:
            row.update(n)
        return row


def block_rows(arch, replay_id, region, day):
    """The packet's §8 block (PACKET_BLOCK_SCHEMA) for one replay: every site of the region, leads 1 and 2."""
    rows = []
    for site in rp.REGIONS[region]:
        for lead in LEADS:
            x = arch.inputs(site, day, lead)
            rows.append({"replay_id": replay_id, "site": site, "lead": lead, "clock": x["clock"],
                         "clock_status": x["clock_status"], "n_in": rnd(x["n_in"]), "n_exact": x["n_exact"],
                         "n_offset_h": x["n_offset_h"] if x["n_offset_h"] is not None else 0,
                         "n_periods": x["n_periods"], "w_in": rnd(x["w_in"]), "w_offset_h": x["w_offset_h"],
                         "members_in": {m: rnd(x["members_in"][m]) for m in MEMBERS}})
    return {"version": PACKET_BLOCK_VERSION, "rows": rows}


def read_reports(private_dir):
    d = pathlib.Path(private_dir)
    paths = [d / f for f in PRIVATE_FILES]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        raise SystemExit("refused: the private resort record is not staged here (CLAUDE.md, 'Private data'); "
                         f"missing {', '.join(missing)}")
    return rp.read_resort([str(p) for p in paths])


def report_value(rep, site, day, lead):
    vals = [rep.get((rp.RESORT_NAME[site], day + k * D1)) for k in MORNINGS[lead]]
    return None if any(v is None for v in vals) else math.fsum(vals)


def build_rows(arch, seasons, rep=None, why=None):
    """Rows of the given seasons with an N (and, with rep, a reported value for every morning: R). `why` counts the
    rows left out, {(season, reason): n}."""
    why = {} if why is None else why
    out = []
    for season in seasons:
        for day in season_issue_days(season):
            for lead in LEADS:
                if not row_in_ski(day, lead):
                    continue
                for site in SITES:
                    x = arch.inputs(site, day, lead)
                    if x["n_in"] is None:
                        why[(season, x["n_reason"])] = why.get((season, x["n_reason"]), 0) + 1
                        continue
                    if rep is not None:
                        x["R"] = report_value(rep, site, day, lead)
                        if x["R"] is None:
                            k = (season, "a morning estimated or missing in the resort record")
                            why[k] = why.get(k, 0) + 1
                            continue
                    out.append(x)
    assign_blocks(out)
    return out


def assign_blocks(rows):
    """§6's blocks per region and lead over issue days: consecutive wet days (any site N >= 1") are one block, as are
    consecutive dry days; a day without a row ends a run. Sets row["block"]."""
    wet = {}
    for r in rows:
        k = (r["region"], r["lead"], r["day"])
        wet[k] = wet.get(k, False) or r["n_in"] >= WET_N
    bid, prev = {}, None
    for k in sorted(wet, key=lambda x: (REGIONS.index(x[0]), x[1], x[2])):
        reg, lead, day = k
        if prev and prev[:2] == (reg, lead) and day - prev[2] == D1 and wet[prev] == wet[k]:
            bid[k] = bid[prev]
        else:
            bid[k] = f"{reg}|{lead}|{day.isoformat()}"
        prev = k
    for r in rows:
        r["block"] = bid[(r["region"], r["lead"], r["day"])]


# ---------------------------------------------------------------- the ladder
def g(n, r6, r12):
    """F2's curve. Refuses r12 < r6/2 (g would fall between 6" and 12")."""
    if r12 < r6 / 2 - 1e-9:
        raise ValueError(f"g refused: r12 {r12} < r6/2 ({r6}/2) would make g fall")
    if n <= 3:
        return n
    if n <= 6:
        return 3 + (n - 3) * (6 * r6 - 3) / 3
    if n <= 12:
        return 6 * r6 + (n - 6) * (12 * r12 - 6 * r6) / 6
    return n * r12


def n_prime(n, w_in, c_in, w):
    """N moved toward the members: N x ((1 - w)W + wC) / W where W >= 0.05", else max(0, N + 12 w (C - W))."""
    if w_in >= W_MIN_IN:
        return n * ((1 - w) * w_in + w * c_in) / w_in
    return max(0.0, n + SNOW_PER_WATER * w * (c_in - w_in))


def member_mean(members_in, scales):
    """(C, members used): the plain mean of rescaled members present with a scale."""
    vals = [scales[m] * members_in[m] for m in MEMBERS
            if members_in.get(m) is not None and scales.get(m) is not None]
    return (math.fsum(vals) / len(vals) if vals else None), len(vals)


def f3_inputs(row, scales):
    """(C, ok): ok False = the row takes F2's number (flagged)."""
    if row.get("day") is not None and row["day"] < F3_FROM:
        return None, False
    if row["w_in"] is None:
        return None, False
    c, m = member_mean(row["members_in"], scales or {})
    return c, m >= MIN_MEMBERS


def predict(row, coef, rung):
    """(prediction in inches, f3_fallback). coef: the expanded coefficients of a fit (fit_rung's "coef")."""
    n = row["n_in"]
    if rung == "F0":
        return n, False
    site, lead, reg = row["site"], str(row["lead"]), REGION[row["site"]]
    k = coef["k"][site][lead]
    if rung == "F1":
        return k * n, False
    r6, r12 = coef["r6"][reg], coef["r12"][reg]
    fb = False
    if rung == "F3":
        c, ok = f3_inputs(row, coef["scales"].get(site, {}).get(lead, {}))
        if ok:
            n = n_prime(n, row["w_in"], c, coef["w"][reg])
        else:
            fb = True
    return k * g(n, r6, r12), fb


# ---------------------------------------------------------------- pooling
def count_at(rows, thr):
    rs = [r for r in rows if r["n_in"] >= thr]
    return len(rs), len({r["block"] for r in rs})


def pooling(train, scales=None):
    """Group names per number, from counts on the training rows: {"k": {(site, lead): name|None}, "r6": {region:
    name|None}, "r12": ..., "w": ..., "wide": {name: (kind, lead, region)}} and a report [(kind, who, level, rows,
    blocks)]. None = held neutral (short even on every row of its kind). A name in "wide" is fitted on every row of
    its level (lead None for r and w; region None = all regions), not only on the rows it predicts (POOLING)."""
    out = {"k": {}, "r6": {}, "r12": {}, "w": {}, "wide": {}}
    rep = []

    def note(kind, who, level, rows, thr):
        n, b = count_at(rows, thr)
        rep.append((kind, who, level, n, b))
        return n >= POOL_ROWS and b >= POOL_BLOCKS

    for lead in LEADS:
        at_lead = [r for r in train if r["lead"] == lead]
        left = []
        for site in SITES:
            if note("k", f"{site} lead {lead}", "site", [r for r in at_lead if r["site"] == site], ACTS["k"]):
                out["k"][(site, lead)] = f"k|{site}|L{lead}"
            else:
                left.append(site)
        left2 = []
        for reg in REGIONS:
            ss = [s for s in left if REGION[s] == reg]
            if not ss:
                continue
            if note("k", f"{'+'.join(ss)} lead {lead}", "region", [r for r in at_lead if r["site"] in ss], ACTS["k"]):
                for s in ss:
                    out["k"][(s, lead)] = f"k|{reg}|L{lead}"
            elif len(ss) < sum(REGION[s] == reg for s in SITES) and note(
                    "k", f"{reg} lead {lead}", "region rows", [r for r in at_lead if r["region"] == reg], ACTS["k"]):
                name = f"k|{reg}:rows|L{lead}"
                out["wide"][name] = ("k", lead, reg)
                for s in ss:
                    out["k"][(s, lead)] = name
            else:
                left2 += ss
        if left2:
            name = None
            if note("k", f"{'+'.join(left2)} lead {lead}", "all", [r for r in at_lead if r["site"] in left2],
                    ACTS["k"]):
                name = f"k|all|L{lead}"
            elif len(left2) < len(SITES) and note("k", f"lead {lead}", "all rows", at_lead, ACTS["k"]):
                name = f"k|all:rows|L{lead}"
                out["wide"][name] = ("k", lead, None)
            for s in left2:
                out["k"][(s, lead)] = name
    f3rows = [r for r in train if f3_inputs(r, (scales or {}).get(r["site"], {}).get(str(r["lead"]), {}))[1]]
    for kind, pool in (("r6", train), ("r12", train), ("w", f3rows)):
        left = []
        for reg in REGIONS:
            if note(kind, reg, "region", [r for r in pool if r["region"] == reg], ACTS[kind]):
                out[kind][reg] = f"{kind}|{reg}"
            else:
                left.append(reg)
        if left:
            name = None
            if note(kind, "+".join(left), "all", [r for r in pool if r["region"] in left], ACTS[kind]):
                name = f"{kind}|all"
            elif len(left) < len(REGIONS) and note(kind, "every region", "all rows", pool, ACTS[kind]):
                name = f"{kind}|all:rows"
                out["wide"][name] = (kind, None, None)
            for reg in left:
                out[kind][reg] = name
    return out, rep


# ---------------------------------------------------------------- the search
def grid(lo, hi):
    return [round(lo + i * STEP, 2) for i in range(int(round((hi - lo) / STEP)) + 1)]


def coord_search(order, grids, init, affected, row_loss, valid=lambda p: True):
    """Deterministic coordinate search on fixed grids (module header, LOSS AND SEARCH). Returns (params, passes)."""
    p = dict(init)
    for passes in range(1, MAX_PASSES + 1):
        moved = False
        for name in order:
            idx = affected[name]
            cur = p[name]

            def loss(v):
                q = dict(p)
                q[name] = v
                return math.fsum(row_loss(i, q) for i in idx)
            best_v, best_l = cur, loss(cur)
            for v in grids[name]:
                if v == cur:
                    continue
                q = dict(p)
                q[name] = v
                if not valid(q):
                    continue
                lv = loss(v)
                if lv < best_l - 1e-9:
                    best_v, best_l = v, lv
            if best_v != cur:
                p[name] = best_v
                moved = True
        if not moved:
            return p, passes
    raise RuntimeError("coordinate search did not settle")


def member_scales(train):
    """{site: {lead: {member: scale}}}: sum of W / sum of the member over the training rows of that site and lead where
    both are complete; None where the member's sum is 0 or there is no such row."""
    out = {}
    for site in SITES:
        for lead in LEADS:
            for m in MEMBERS:
                if lead not in MEMBER_LEADS[m]:
                    continue
                rs = [r for r in train if r["site"] == site and r["lead"] == lead
                      and r["w_in"] is not None and r["members_in"].get(m) is not None]
                sm = math.fsum(r["members_in"][m] for r in rs)
                sw = math.fsum(r["w_in"] for r in rs)
                out.setdefault(site, {}).setdefault(str(lead), {})[m] = (sw / sm) if rs and sm > 0 else None
    return out


def expand(params, pool, scales=None):
    """Per-site and per-region coefficients from group values (held numbers at neutral)."""
    val = lambda kind, name: params.get(name, NEUTRAL[kind]) if name else NEUTRAL[kind]  # noqa: E731
    return {"k": {s: {str(lead): val("k", pool["k"][(s, lead)]) for lead in LEADS} for s in SITES},
            "r6": {reg: val("r6", pool["r6"][reg]) for reg in REGIONS},
            "r12": {reg: val("r12", pool["r12"][reg]) for reg in REGIONS},
            "w": {reg: val("w", pool["w"][reg]) for reg in REGIONS},
            "scales": scales or {}}


def fit_all(train):
    """F1, F2, F3 fitted on `train` (each with its own pooling from counts). {rung: {"coef", "pool", "pool_report",
    "numbers", "passes", "bounds"}}."""
    scales = member_scales(train)
    pool, report = pooling(train, scales)
    # A wide name (POOLING) is fitted on every row of its level: the rows it predicts, plus a copy of each other row
    # of that level that carries the wide name for that one number only. A copy enters only its wide name's search.
    rows = list(train)
    virt = {}
    for nm, (kind, lead, reg) in pool["wide"].items():
        for r in train:
            if (lead is not None and r["lead"] != lead) or (reg is not None and r["region"] != reg):
                continue
            own = pool["k"][(r["site"], r["lead"])] if kind == "k" else pool[kind][r["region"]]
            if own != nm:
                virt[len(rows)] = nm
                rows.append(dict(r, over={kind: nm}))
    out = {}

    def nm_of(r, kind):
        o = r.get("over", {}).get(kind)
        if o:
            return o
        return pool["k"][(r["site"], r["lead"])] if kind == "k" else pool[kind][r["region"]]

    def rows_of(nm, kind, cond=lambda r: True):
        return [i for i, r in enumerate(rows) if virt.get(i, nm) == nm and nm_of(r, kind) == nm and cond(r)]

    def kname(r):
        return nm_of(r, "k")

    korder = []
    for lead in LEADS:
        for s in SITES:
            nm = pool["k"][(s, lead)]
            if nm and nm not in korder:
                korder.append(nm)
    kr = grid(*KR_BOUNDS)
    # F1
    aff = {nm: rows_of(nm, "k") for nm in korder}
    p1, n1 = coord_search(korder, {nm: kr for nm in korder}, {nm: 1.0 for nm in korder}, aff,
                          lambda i, q: abs(q[kname(rows[i])] * rows[i]["n_in"] - rows[i]["R"]))
    out["F1"] = {"coef": expand(p1, pool), "params": p1, "passes": n1}
    # F2
    r6o = sorted({pool["r6"][g_] for g_ in REGIONS if pool["r6"][g_]}, key=lambda x: _order(x))
    r12o = sorted({pool["r12"][g_] for g_ in REGIONS if pool["r12"][g_]}, key=lambda x: _order(x))
    order2 = korder + r6o + r12o
    aff2 = dict(aff)
    for nm in r6o:
        aff2[nm] = rows_of(nm, "r6", lambda r: r["n_in"] > 3)
    for nm in r12o:
        aff2[nm] = rows_of(nm, "r12", lambda r: r["n_in"] > 6)

    def rv(q, kind, r):
        nm = nm_of(r, kind)
        return q[nm] if nm else NEUTRAL[kind]
    pairs = sorted({(nm_of(r, "r6") or "", nm_of(r, "r12") or "") for r in rows})

    def valid2(q):
        return all(q.get(b, 1.0) >= q.get(a, 1.0) / 2 - 1e-9 for a, b in pairs)

    def loss2(i, q):
        r = rows[i]
        k = q[kname(r)] if kname(r) else 1.0
        return abs(k * g(r["n_in"], rv(q, "r6", r), rv(q, "r12", r)) - r["R"])
    init2 = {nm: (0.0 if nm.startswith("w|") else 1.0) for nm in order2}
    p2, n2 = coord_search(order2, {nm: kr for nm in order2}, init2, aff2, loss2, valid2)
    out["F2"] = {"coef": expand(p2, pool), "params": p2, "passes": n2}
    # F3: F2's k and r fixed, w per region on the rows F3 acts on
    wo = sorted({pool["w"][g_] for g_ in REGIONS if pool["w"][g_]}, key=lambda x: _order(x))
    c2 = out["F2"]["coef"]
    pre = {}
    for i, r in enumerate(rows):
        c, ok = f3_inputs(r, scales.get(r["site"], {}).get(str(r["lead"]), {}))
        if ok and nm_of(r, "w"):
            pre[i] = c
    aff3 = {nm: [i for i in rows_of(nm, "w") if i in pre] for nm in wo}

    def loss3(i, q):
        r = rows[i]
        reg, k = r["region"], c2["k"][r["site"]][str(r["lead"])]
        n = n_prime(r["n_in"], r["w_in"], pre[i], q[nm_of(r, "w")])
        return abs(k * g(n, c2["r6"][reg], c2["r12"][reg]) - r["R"])
    p3, n3 = coord_search(wo, {nm: grid(*W_BOUNDS) for nm in wo}, {nm: 0.0 for nm in wo}, aff3, loss3)
    allp = dict(p2)
    allp.update(p3)
    out["F3"] = {"coef": expand(allp, pool, scales), "params": allp, "passes": n3}
    for rung, f in out.items():
        f["numbers"] = len(f["params"])
        if f["numbers"] > MAX_NUMBERS:
            raise SystemExit(f"refused: {rung} would fit {f['numbers']} numbers (at most {MAX_NUMBERS})")
        f["bounds"] = sorted(nm for nm, v in f["params"].items()
                             if not nm.startswith("w|") and v in KR_BOUNDS)
        f["pool"] = pool
        f["pool_report"] = report
    return out


def _order(name):
    kind, who = name.split("|")[:2]
    return (["r6", "r12", "w"].index(kind), (REGIONS + ("all",)).index(who.split(":")[0]), ":" in who)


# ---------------------------------------------------------------- errors, rung and the range table
def mae(pairs):
    return math.fsum(abs(p - r) for p, r in pairs) / len(pairs) if pairs else None


def season_counts(rows):
    rs = [r for r in rows if r["n_in"] >= COUNT_N]
    return len(rs), len({r["block"] for r in rs})


def choose_rung(err, counting):
    """err {rung: {"pooled": x, season: x}}; counting: seasons that count. Returns (rung, decisions)."""
    cur, notes = "F0", []
    for rung in RUNGS[1:]:
        a, b = err[rung]["pooled"], err[cur]["pooled"]
        gain = None if (a is None or not b) else 1 - a / b
        worse = [s for s in counting if err[rung].get(s) is not None and err[cur].get(s) is not None
                 and err[rung][s] > err[cur][s] + 1e-12]
        ok = gain is not None and gain >= RUNG_GAIN - 1e-12 and not worse
        notes.append({"candidate": rung, "against": cur, "gain": gain, "higher_in": worse, "replaces": ok})
        if ok:
            cur = rung
    return cur, notes


def band_of(p):
    for name, lo, hi in BANDS:
        if lo <= p < hi:
            return name
    return BANDS[-1][0]


def band_ok(items):
    return len(items) >= BAND_ROWS and len({b for _, b in items}) >= BAND_BLOCKS


def range_table(pairs):
    """pairs: [(P, R, lead, block)]. The frozen table: {"bands": {lead: {band: entry}}, "odds": {lead: {...}}}."""
    raw = {(lead, b): [] for lead in LEADS for b, _, _ in BANDS}
    for p, r, lead, blk in pairs:
        b = band_of(p)
        raw[(lead, b)].append((r if b == UNDER1 else r / p, blk))
    groups = {}          # (lead, band) -> tuple of member keys
    # under-1": per lead, merged across leads only
    u = [(lead, UNDER1) for lead in LEADS]
    if any(not band_ok(raw[k]) for k in u):
        for k in u:
            groups[k] = tuple(u)
    else:
        for k in u:
            groups[k] = (k,)
    # ratio bands: within the lead, highest short band into the one below (1-3 into 3-6), then across leads
    per_lead = {}
    for lead in LEADS:
        gs = [[(lead, b)] for b in RATIO_BANDS]
        items = lambda grp: [x for k in grp for x in raw[k]]  # noqa: E731
        while len(gs) > 1:
            short = [i for i, grp in enumerate(gs) if not band_ok(items(grp))]
            if not short:
                break
            i = max(short)
            j = i - 1 if i > 0 else 1
            lo_, hi_ = min(i, j), max(i, j)
            gs[lo_:hi_ + 1] = [gs[lo_] + gs[hi_]]
        per_lead[lead] = gs
    for lead in LEADS:
        for grp in per_lead[lead]:
            mem = tuple(grp)
            if not band_ok([x for k in mem for x in raw[k]]):
                other = [o for o in LEADS if o != lead][0]
                bands = {b for _, b in grp}
                mem = tuple(grp) + tuple((other, b) for b in RATIO_BANDS if b in bands)
            for k in grp:
                groups[k] = tuple(sorted(set(mem), key=lambda x: (x[0], [b for b, _, _ in BANDS].index(x[1]))))
    entries = {}
    for (lead, b), mem in groups.items():
        items = [x for k in mem for x in raw[k]]
        vals = [v for v, _ in items]
        entries.setdefault(str(lead), {})[b] = {
            "kind": "inches" if b == UNDER1 else "ratio",
            "members": [f"lead {lo} {bb}" for lo, bb in mem],
            "rows": len(items), "blocks": len({x for _, x in items}), "short": not band_ok(items),
            "pcts": {str(q): bs.percentile(vals, q) for q in PCTS} if vals else None,
            "_vals": vals}
    odds = {}
    for lead in LEADS:
        e = entries[str(lead)]
        o = {UNDER1: {str(bar): clip_share([v >= bar for v in e[UNDER1]["_vals"]]) for bar in BARS}, "grid": {}}
        for pg in ODDS_GRID:
            vals = e[band_of(pg)]["_vals"]
            o["grid"][f"{pg:.1f}"] = {str(bar): clip_share([pg * v >= bar - 1e-9 for v in vals]) for bar in BARS}
        odds[str(lead)] = o
    for lead in entries.values():
        for e in lead.values():
            del e["_vals"]
    return {"bands": entries, "odds": odds}


def clip_share(flags):
    if not flags:
        return None
    return min(ODDS_CLIP[1], max(ODDS_CLIP[0], sum(flags) / len(flags)))


def grid_p(p):
    """P rounded to the odds grid: nearest 0.5" (halves up), 1 to 30 (over 30 reads 30)."""
    x = math.floor(round(p, 6) * 2 + 0.5) / 2
    return min(ODDS_GRID[-1], max(ODDS_GRID[0], x))


def read_range(table, p, lead):
    """{"band", "lo", "hi", "likely_lo", "likely_hi", "odds": {bar: rate}} from a frozen table."""
    lead = str(lead)
    if p < 1:
        e = table["bands"][lead][UNDER1]
        q = e["pcts"] or {}
        return {"band": UNDER1, "lo": q.get("10"), "hi": q.get("90"), "likely_lo": q.get("25"),
                "likely_hi": q.get("75"), "odds": table["odds"][lead][UNDER1]}
    b = band_of(p)
    q = table["bands"][lead][b]["pcts"] or {}
    mul = lambda x: None if x is None else p * x  # noqa: E731
    return {"band": b, "lo": mul(q.get("10")), "hi": mul(q.get("90")), "likely_lo": mul(q.get("25")),
            "likely_hi": mul(q.get("75")), "odds": table["odds"][lead]["grid"][f"{grid_p(p):.1f}"]}


# ---------------------------------------------------------------- the recipe
def loso(fit_rows, seasons):
    """Leave-one-season-out: each season predicted by every rung fitted (pooling included) on the other seasons only.
    ({rung: [(row, P)]}, {season: F3 fallback rows}, fold reports, {season: fold fits})."""
    left = {rung: [] for rung in RUNGS}
    fb = {s: 0 for s in seasons}
    reports, folds = {}, {}
    for s in seasons:
        tr = [r for r in fit_rows if r["season"] != s]
        te = [r for r in fit_rows if r["season"] == s]
        if not tr or not te:
            continue
        fits = folds[s] = fit_all(tr)
        reports[s] = {rung: {"numbers": fits[rung]["numbers"], "bounds": fits[rung]["bounds"]}
                      for rung in ("F1", "F2", "F3")}
        for r in te:
            left["F0"].append((r, r["n_in"]))
            for rung in ("F1", "F2", "F3"):
                p, f = predict(r, fits[rung]["coef"], rung)
                left[rung].append((r, p))
                if rung == "F3" and f:
                    fb[s] += 1
    return left, fb, reports, folds


def recipe(rows, name, seasons, desc_rows=()):
    """One coefficient set (CROSS-FITTING): pooling, fits, rung by leave-one-season-out, range tables."""
    fit_rows = [r for r in rows if r["season"] in seasons]
    left, fb, fold_reports, _ = loso(fit_rows, seasons)
    err = {}
    for rung in RUNGS:
        err[rung] = {"pooled": mae([(p, r["R"]) for r, p in left[rung]])}
        for s in seasons:
            err[rung][s] = mae([(p, r["R"]) for r, p in left[rung] if r["season"] == s])
    counts = {s: season_counts([r for r in fit_rows if r["season"] == s]) for s in seasons}
    counting = [s for s in seasons if counts[s][0] >= COUNT_ROWS and counts[s][1] >= COUNT_BLOCKS]
    rung, decisions = choose_rung(err, counting)
    final = fit_all(fit_rows) if fit_rows else None
    coef = final[rung]["coef"] if (final and rung != "F0") else None
    table = range_table([(p, r["R"], r["lead"], r["block"]) for r, p in left[rung]])
    table_f0 = range_table([(p, r["R"], r["lead"], r["block"]) for r, p in left["F0"]])
    desc = {}
    for s in DESC_SEASONS:
        rs = [r for r in desc_rows if r["season"] == s]
        desc[s] = {"rows": len(rs),
                   "F0": mae([(r["n_in"], r["R"]) for r in rs]),
                   rung: mae([(predict(r, coef, rung)[0] if coef else r["n_in"], r["R"]) for r in rs])}
    return {
        "set": name, "seasons": list(seasons), "rung": rung, "decisions": decisions, "errors": err,
        "season_counts": {s: {"rows_n1": counts[s][0], "blocks_n1": counts[s][1], "counts": s in counting}
                          for s in seasons},
        "rows": {s: sum(1 for r in fit_rows if r["season"] == s) for s in seasons},
        "f3_fallback_rows": fb, "fold_reports": fold_reports,
        "final": None if not final else {x: {"numbers": final[x]["numbers"], "bounds": final[x]["bounds"],
                                             "passes": final[x]["passes"], "params": final[x]["params"]}
                                         for x in ("F1", "F2", "F3")},
        "pool_report": final["F1"]["pool_report"] if final else [],
        "coef": coef, "range": table, "range_f0": table_f0, "description": desc}


# ---------------------------------------------------------------- output (deterministic)
def rnd(x, nd=4):
    if x is None:
        return None
    return round(float(x), nd) + 0.0


def clean(o):
    if isinstance(o, float):
        return rnd(o)
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o


def dump(obj):
    return json.dumps(clean(obj), sort_keys=True, indent=1) + "\n"


def frozen_set(res, label):
    return {"version": SET_VERSION, "label": label, "set": res["set"], "seasons": res["seasons"], "rung": res["rung"],
            "coef": res["coef"], "range": res["range"], "range_f0": res["range_f0"],
            "numbers": (res["final"] or {}).get(res["rung"], {}).get("numbers", 0),
            "bounds_hit": (res["final"] or {}).get(res["rung"], {}).get("bounds", []),
            "block_version": PACKET_BLOCK_VERSION}


def fmt(x, nd=3):
    return "–" if x is None else f"{x:.{nd}f}"


def errors_csv(results):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["set", "kind", "season", "rung", "rows", "mae_in", "rows_n1", "blocks_n1", "season_counts",
                "f3_fallback_rows"])
    for res in results:
        for rung in RUNGS:
            for s in res["seasons"]:
                c = res["season_counts"][s]
                w.writerow([res["set"], "left-out", s, rung, res["rows"][s], fmt(res["errors"][rung][s], 4),
                            c["rows_n1"], c["blocks_n1"], "yes" if c["counts"] else "no",
                            res["f3_fallback_rows"][s] if rung == "F3" else ""])
            w.writerow([res["set"], "left-out", "pooled", rung, sum(res["rows"].values()),
                        fmt(res["errors"][rung]["pooled"], 4), "", "", "", ""])
        for s, d in res["description"].items():
            for rung in ("F0", res["rung"]):
                w.writerow([res["set"], "description", s, rung, d["rows"], fmt(d.get(rung), 4), "", "", "", ""])
    return buf.getvalue()


def pooling_csv(results):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["set", "number", "who", "level", "rows_where_it_acts", "blocks_where_it_acts", "enough"])
    for res in results:
        for kind, who, level, n, b in res["pool_report"]:
            w.writerow([res["set"], kind, who, level, n, b, "yes" if n >= POOL_ROWS and b >= POOL_BLOCKS else "no"])
    return buf.getvalue()


def summary_md(results, label, why):
    out = [f"# Combining formula fit ({label})", "",
           "research/PLAN.md section 8. Aggregates only: no row, date or residual. Errors are mean absolute errors in "
           "inches of reported snow over every fit row, dry days included; left-out = predicted by a fit on the set's "
           "other seasons.", ""]
    out += ["## Rows left out (counts)", "", "| season | reason | rows |", "|---|---|---|"]
    out += [f"| {s} | {r} | {n} |" for (s, r), n in sorted(why.items())] or ["| – | none | 0 |"]
    for res in results:
        out += ["", f"## Set `{res['set']}` (seasons {', '.join(res['seasons'])}): rung **{res['rung']}**", ""]
        out += ["| rung | " + " | ".join(res["seasons"]) + " | pooled |", "|---" * (len(res["seasons"]) + 2) + "|"]
        for rung in RUNGS:
            out.append(f"| {rung} | " + " | ".join(fmt(res["errors"][rung][s]) for s in res["seasons"])
                       + f" | {fmt(res['errors'][rung]['pooled'])} |")
        out.append("| rows (N 1\"+ / blocks; counts?) | " + " | ".join(
            f"{res['rows'][s]} ({res['season_counts'][s]['rows_n1']}/{res['season_counts'][s]['blocks_n1']}; "
            f"{'yes' if res['season_counts'][s]['counts'] else 'no'})" for s in res["seasons"]) + " | |")
        out += ["", "Rung decisions:"]
        for d in res["decisions"]:
            out.append(f"- {d['candidate']} against {d['against']}: pooled gain {fmt(d['gain'])}, higher in "
                       f"{', '.join(d['higher_in']) or 'no counting season'}: "
                       f"{'replaces' if d['replaces'] else 'does not replace'}")
        if res["final"]:
            f = res["final"].get(res["rung"])
            if f:
                out += ["", f"Fitted numbers: {f['numbers']} (at most {MAX_NUMBERS}); on a bound (0.5 or 2): "
                        f"{', '.join(f['bounds']) or 'none'}; search passes {f['passes']}."]
                out += ["", "| number | value |", "|---|---|"] + [f"| {k} | {v:.2f} |" for k, v in sorted(f["params"].items())]
        out += ["", "Description (older NBM, not a test): " + "; ".join(
            f"{s}: {d['rows']} rows, F0 {fmt(d.get('F0'))}, {res['rung']} {fmt(d.get(res['rung']))}"
            for s, d in res["description"].items())]
        for tname, t in (("formula", res["range"]), ("F0", res["range_f0"])):
            out += ["", f"Range table ({tname}): percentiles of R/P (under 1\": R in inches)", "",
                    "| lead | band | rows | blocks | short | p10 | p25 | p50 | p75 | p90 | merged |", "|---" * 11 + "|"]
            for lead in LEADS:
                for b, _, _ in BANDS:
                    e = t["bands"][str(lead)][b]
                    q = e["pcts"] or {}
                    out.append(f"| {lead} | {b} | {e['rows']} | {e['blocks']} | {'yes' if e['short'] else 'no'} | "
                               + " | ".join(fmt(q.get(str(x)), 2) for x in PCTS) + f" | {', '.join(e['members'])} |")
    return "\n".join(out) + "\n"


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def cmd_fit(a):
    if not a.reviewed:
        raise SystemExit("refused: fit needs --reviewed (research/PLAN.md section 8, 'Private data')")
    rep = read_reports(a.private)
    main = pathlib.Path(a.main)
    arch = Archive(a.rd, main)
    acc = asnow_accounting(a.rd, arch.asnow, FIT_SEASONS)
    short = [f"{s}: {u} of {e} run-days neither stored nor logged as a gap" for s, (e, _, _, u) in acc.items() if u]
    if short:
        raise SystemExit("refused: the NBM snowfall pull is unfinished for a fit season (run coverage; finish the "
                         "pull first): " + "; ".join(short))
    why = {}
    rows = build_rows(arch, FIT_SEASONS, rep, why)
    desc = build_rows(arch, DESC_SEASONS, rep, why)
    results = [recipe(rows, name, seasons, desc) for name, seasons in SETS]
    write_outputs(pathlib.Path(a.out), results, a.label, why)


def write_outputs(out, results, label, why):
    out.mkdir(parents=True, exist_ok=True)
    files = {f"sets/{res['set']}.json": dump(frozen_set(res, label)) for res in results}
    files["errors.csv"] = errors_csv(results)
    files["pooling.csv"] = pooling_csv(results)
    files["decisions.json"] = dump({res["set"]: {"rung": res["rung"], "decisions": res["decisions"],
                                                 "fold_reports": res["fold_reports"],
                                                 "f3_fallback_rows": res["f3_fallback_rows"]} for res in results})
    files["summary.md"] = summary_md(results, label, why)
    files["script.sha256"] = sha256_bytes(pathlib.Path(__file__).read_bytes()) + "  pipeline/formula_fit.py\n"
    for name, text in files.items():
        p = out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode())
    man = {name: sha256_bytes(text.encode()) for name, text in sorted(files.items())}
    (out / "manifest.json").write_bytes(dump({"label": label, "files": man}).encode())
    print(f"wrote {len(files) + 1} files to {out}")


# ---------------------------------------------------------------- coverage
def cmd_coverage(a, stdout=None):
    stdout = stdout or sys.stdout
    main = pathlib.Path(a.main)
    rep = None
    if a.private and all((pathlib.Path(a.private) / f).exists() for f in PRIVATE_FILES):
        rep = read_reports(a.private)
    arch = Archive(a.rd, main)
    p = lambda s="": print(s, file=stdout)  # noqa: E731
    p("# formula_fit coverage (counts only)")
    p(f"reports: {'read' if rep is not None else 'not read (private files absent)'}")
    p("season | site | lead | candidate rows | N exact | N offset | no N | W | IFS | GEM | GFS | HRRR | 2+ members"
      " | reported rows")
    why, allrows = {}, {}
    for season in FIT_SEASONS + DESC_SEASONS:
        for site in SITES:
            for lead in LEADS:
                c = {"cand": 0, "ex": 0, "off": 0, "non": 0, "w": 0, "m2": 0, "rep": 0,
                     **{m: 0 for m in MEMBERS}}
                for day in season_issue_days(season):
                    if not row_in_ski(day, lead):
                        continue
                    c["cand"] += 1
                    x = arch.inputs(site, day, lead)
                    if x["n_in"] is None:
                        c["non"] += 1
                        why[(season, x["n_reason"])] = why.get((season, x["n_reason"]), 0) + 1
                        continue
                    c["ex" if x["n_exact"] else "off"] += 1
                    c["w"] += x["w_in"] is not None
                    for m in MEMBERS:
                        c[m] += x["members_in"][m] is not None
                    c["m2"] += sum(v is not None for v in x["members_in"].values()) >= MIN_MEMBERS
                    if rep is not None:
                        x["R"] = report_value(rep, site, day, lead)
                        if x["R"] is None:
                            continue
                        c["rep"] += 1
                    allrows.setdefault(season, []).append(x)
                p(f"{season} | {site} | {lead} | {c['cand']} | {c['ex']} | {c['off']} | {c['non']} | {c['w']} | "
                  + " | ".join(str(c[m]) for m in MEMBERS) + f" | {c['m2']} | "
                  + (str(c["rep"]) if rep is not None else "not read"))
    p("")
    p("NBM snowfall run-days (Nov 1 to Apr 30): season | expected | stored | logged gaps | unaccounted "
      "(fit refuses while a fit season has any)")
    for s, (e, st, gp, u) in asnow_accounting(a.rd, arch.asnow, FIT_SEASONS + DESC_SEASONS).items():
        p(f"  {s} | {e} | {st} | {gp} | {u}")
    p("")
    p("rows without N, by reason:")
    for (s, r), n in sorted(why.items()):
        p(f"  {s} | {r} | {n}")
    rows = [x for s in FIT_SEASONS for x in allrows.get(s, [])]
    assign_blocks(rows)
    p("")
    p(f"pooling counts on set 'all' ({'fit rows' if rep is not None else 'forecast rows; reports not read'}): "
      f"rows and blocks where each number acts (needs {POOL_ROWS} from {POOL_BLOCKS})")
    _, report = pooling(rows, member_scales(rows) if rows else {})
    for kind, who, level, n, b in report:
        p(f"  {kind} | {who} | {level} | {n} | {b}")


# ---------------------------------------------------------------- apply
def read_block(packet):
    """The §8 block of a packet JSON, validated against PACKET_BLOCK_SCHEMA. Nothing else in the packet is read."""
    blk = packet.get(PACKET_BLOCK_KEY) if isinstance(packet, dict) else None
    if not isinstance(blk, dict) or set(blk) != {"version", "rows"} or blk["version"] != PACKET_BLOCK_VERSION:
        raise SystemExit(f"refused: the packet has no {PACKET_BLOCK_KEY} block of version {PACKET_BLOCK_VERSION}")
    num = lambda v: v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0)  # noqa: E731
    for r in blk["rows"]:
        if not isinstance(r, dict) or set(r) != set(BLOCK_ROW_FIELDS):
            raise SystemExit(f"refused: a block row's keys are not {sorted(BLOCK_ROW_FIELDS)}")
        ok = (r["site"] in SITES and r["lead"] in LEADS and isinstance(r["n_exact"], bool) and num(r["n_in"])
              and num(r["w_in"]) and isinstance(r["members_in"], dict) and set(r["members_in"]) == set(MEMBERS)
              and all(num(v) for v in r["members_in"].values())
              and r["clock_status"] in ("confirmed", "unconfirmed", "assumed"))
        if not ok:
            raise SystemExit(f"refused: block row {r.get('replay_id')} {r.get('site')} lead {r.get('lead')} does not "
                             "match PACKET_BLOCK_SCHEMA")
    return blk


APPLY_COLS = ["replay_id", "site", "lead", "form", "set", "label", "rung", "p_in", "lo_in", "hi_in", "likely_lo_in",
              "likely_hi_in", "odds_6", "odds_12", "odds_18", "band", "f3_fallback", "nbm_pair", "n_offset_h",
              "clock_status"]


def apply_rows(blk, coef_set, seasons_by_id):
    """Formula and F0 rows for a block. Refuses a set that saw a row's season."""
    if coef_set.get("version") != SET_VERSION:
        raise SystemExit(f"refused: coefficient set version {coef_set.get('version')!r}, expected {SET_VERSION}")
    out = []
    for r in blk["rows"]:
        season = seasons_by_id.get(r["replay_id"])
        if season is None:
            raise SystemExit(f"refused: {r['replay_id']} is not in the picks file (its season is unknown)")
        # fail closed: only a batch 2 season, spelled exactly as the sets spell it, with the set that holds the four
        # fit seasons minus that one (CROSS-FITTING)
        if season not in BATCH2_SEASONS:
            raise SystemExit(f"refused: {r['replay_id']}'s season {season!r} is not one of the batch 2 seasons "
                             f"{', '.join(BATCH2_SEASONS)} (exactly as written)")
        want = [x for x in FIT_SEASONS if x != season]
        if list(coef_set.get("seasons") or ()) != want or coef_set.get("set") != f"minus-{season}":
            raise SystemExit(f"refused: set {coef_set.get('set')} (seasons {coef_set.get('seasons')}) is not the set "
                             f"minus-{season} fitted on {', '.join(want)}, which {r['replay_id']} ({season}) needs")
        if r["n_in"] is None:
            continue
        row = {"site": r["site"], "lead": r["lead"], "n_in": r["n_in"], "w_in": r["w_in"],
               "members_in": r["members_in"], "day": None}
        for form, rung, table in (("formula", coef_set["rung"], coef_set["range"]), ("F0", "F0", coef_set["range_f0"])):
            p, fb = predict(row, coef_set["coef"], rung) if rung != "F0" else (r["n_in"], False)
            rr = read_range(table, p, r["lead"])
            out.append([r["replay_id"], r["site"], r["lead"], form, coef_set["set"], coef_set["label"], rung,
                        fmt(p, 2), fmt(rr["lo"], 2), fmt(rr["hi"], 2), fmt(rr["likely_lo"], 2),
                        fmt(rr["likely_hi"], 2), *[fmt(rr["odds"].get(str(b)), 2) for b in BARS], rr["band"],
                        "yes" if fb else "no", "yes" if r["n_exact"] else "no", r["n_offset_h"], r["clock_status"]])
    return out


def cmd_apply(a):
    blk = read_block(json.loads(pathlib.Path(a.packet).read_text()))
    coef_set = json.loads(pathlib.Path(a.coef).read_text())
    with open(a.picks, newline="") as fh:
        seasons = {r["replay_id"]: r["season"] for r in csv.DictReader(fh)}
    rows = apply_rows(blk, coef_set, seasons)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(APPLY_COLS)
    w.writerows(rows)
    pathlib.Path(a.out).write_text(buf.getvalue())
    print(f"wrote {len(rows)} rows to {a.out}")


# ================================================================ diagnose (research/PLAN.md §9, big-day under-call)
# Fixed in PLAN §9 before any result; readings that are not literal are marked READ (listed in the PR):
# READ 1: --check prints the largest block and the count of blocks of each size, not a median rows-per-block (the
#   check's test forbids any quantile). READ 2: bound (2)'s season and site shares are read at lead 1 (as its pooled
#   figure); "counting season" = each of the four fit seasons. READ 3: bound (3)'s gap rate is checked on all six
#   seasons; a gap is a row with an N and no R; the B6 flag compares B6 with all rows per site and lead over the fit
#   seasons. READ 4: a cell rules a shortfall out only when labelled level or high; a low counts (outcomes 2 and 3)
#   only when it passes the season check (§9: "A low counts only with" it). READ 5: the run stops (outcome 3, nothing else computed) when bound (1) fails. READ 6: the
#   live compare-stake line is dropped (the live scorer never scores a compare stake). READ 7: pool B splits windows
#   by their length as well as by lead group; pool C's clusters come from each batch's main-set picks only. READ 8:
#   bound (5) counts forecaster rows with most likely 6"+ that have a report (truth as band_score reads it). READ 9:
#   the season check prints counting seasons and how many fall under 1.00, never a season's own median, and only on a
#   cell of 20+ rows; a season with 20+ rows in a pool A site cell prints its own description. A bound whose
#   denominator is 0 prints "unavailable", not yes or no.
DIAG_VERSION = "bigday-v1"
DIAG_FOLDER = "bigday"            # replay-data folder the run's aggregates go to (PLAN §9 order of work, step 3)
DIAG_SEED, DIAG_BOOT = 20261221, 10000      # 90% interval: band_score.boot (nearest rank, 5th and 95th)
CELLS = (("M", 3.0, 6.0, 6.0), ("B6", 6.0, 12.0, 6.0), ("B12", 12.0, math.inf, 12.0))   # name, from, under, bar
CELL_NAMES = tuple(c[0] for c in CELLS)
CELL_BAR = {c[0]: c[3] for c in CELLS}
THIN_ROWS = 20                    # under 20 rows: counts only
LABEL_ROWS, LABEL_BLOCKS = POOL_ROWS, POOL_BLOCKS          # a label needs §8's bar: 40 rows from 20 blocks
LOW_ABOVE, HIGH_BELOW = 1.10, 0.90
SEASON_FLOOR = 1.00
SEASON_POOLED = 20                # ROADMAP §3: the pooled cell needs 20+ site-days
VERDICT_SITES = rp.VERDICT_SITES  # Alta, Jackson Hole, Grand Targhee, Steamboat, Arapahoe Basin
# bound (1): formula-v1's F0 table (set all, eight sites pooled) as PLAN §9 quotes it: rows, blocks
F0_PUBLISHED = {1: {"M": (493, 176), "B6": (335, 155), "B12": (124, 75)},
                2: {"M": (736, 139), "B6": (543, 122), "B12": (242, 77)}}
F0_B6_MEDIAN = "0.87"
BIG_LEAD1 = (459, 4552)           # bound (2): B6 + B12 rows of all lead-1 rows, pooled
SEASON_SHARE_PCT, SITE_SHARE_PCT = (4, 20), (1, 30)
GAP_MAX_PCT, GAP_EXEMPT, GAP_FLAG_POINTS = 40, ("GTFM",), 15
GAP_FLAG = "estimated mornings may be the big ones"
B6_BLOCK_MAX = 15
POOL_C_B1_BIG, POOL_C_B2_BIG_MIN = 30, 37
BOWL_MIN_PCT = 80
LIVE_LEADS = (("1", 1, 1), ("2-3", 2, 3), ("4-5", 4, 5))
LEFT_OUT_R = "a morning estimated or missing in the resort record"        # build_rows's reason (reproduced)
GAP_EST = "a morning marked estimated (or no valid amount)"
GAP_ABSENT = "a morning absent from the record"
GAP_NO_TRUTH = "no truth (a morning not reported, or not a verified report)"
LEAK_CAVEAT = ("leak caveat: the forecaster may remember a storm (PLAN §7 leak check); the sensitivity rows "
               "(without recognized and in-sample replays) are printed again below")
COMPARE_DROPPED = ("Steamboat summit against mid and Jackson's Rendezvous Bowl against Raymer on live rows: dropped. "
                   "The live scorer shows a compare stake beside the scored one and never scores it "
                   "(score_forecasts.py, \"Snow score\"), so it is not kept as scored truth (PLAN §9, \"Site against "
                   "target\").")


def cell_of(f):
    """The cell a forecast puts a row in, read off the forecast alone, unrounded: M 3 to under 6, B6 6 to under 12,
    B12 12+; None under 3."""
    for name, lo, hi, _ in CELLS:
        if lo <= f < hi:
            return name
    return None


def report_gap(rep, site, day, lead):
    """(R, None) or (None, reason): report_value's rule, with the reason a row has no R."""
    keys = [(rp.RESORT_NAME[site], day + k * D1) for k in MORNINGS[lead]]
    if any(k in rep and rep[k] is None for k in keys):
        return None, GAP_EST
    if any(k not in rep for k in keys):
        return None, GAP_ABSENT
    return math.fsum(rep[k] for k in keys), None


def bowl_value(bowl, day, lead):
    """The Rendezvous Bowl record (research-data rendezvous-bowl/rb_daily.csv, by report morning) over the row's
    mornings, or None when a morning has no value."""
    vals = [bowl.get(day + k * D1) for k in MORNINGS[lead]]
    return None if any(v is None for v in vals) else math.fsum(vals)


def pool_a(arch, rep, bowl):
    """Pool A: §8's rows exactly. Returns (due, fit, desc, why): due = every row with an N (each with R or a gap
    reason), fit and desc = the rows with R in 2022-23..2025-26 and in 2020-21..2021-22, blocks assigned on each as
    formula-v1's fit assigned them; why = build_rows's "Rows left out" counts, reproduced."""
    why = {}
    due = build_rows(arch, FIT_SEASONS + DESC_SEASONS, None, why)
    for x in due:
        x["R"], x["gap"] = report_gap(rep, x["site"], x["day"], x["lead"])
        if x["R"] is None:
            k = (x["season"], LEFT_OUT_R)
            why[k] = why.get(k, 0) + 1
        x["R_bowl"] = bowl_value(bowl, x["day"], x["lead"]) if x["site"] == "JHRV" else None
        x["cell"] = cell_of(x["n_in"])
        x["block"] = None
    fit = [x for x in due if x["R"] is not None and x["season"] in FIT_SEASONS]
    desc = [x for x in due if x["R"] is not None and x["season"] in DESC_SEASONS]
    assign_blocks(fit)
    assign_blocks(desc)
    return due, fit, desc, why


def a_items(rows, target="R"):
    """Pool A rows in the common shape: F = N, R, unit = §8's block (region and lead: a site cell resamples its
    region's blocks)."""
    return [{"site": x["site"], "region": x["region"], "lead_key": f"lead {x['lead']}", "lead": x["lead"],
             "F": x["n_in"], "R": x[target], "unit": x["block"], "season": x["season"], "cell": x["cell"],
             "offset": not x["n_exact"], "keep": True} for x in rows if x[target] is not None]


def lead_key(lead, mornings, groups=None):
    if groups:
        g_ = next((n for n, a, b in groups if a <= lead <= b), None)
        if g_ is None:
            return None
        name = f"lead {g_}"
    else:
        name = f"lead {lead}"
    return name + (f" ({mornings} mornings)" if mornings > 1 else "")


def pool_b(main):
    """Pool B, live: band_score.load_live (source system, ranged rows; truth = verified reports at the primary stake).
    Returns (rows with truth in the common shape, rows due, rows outside leads 1 to 5)."""
    import band_score as bsc
    rows, due, outside = [], [], 0
    for x in bsc.load_live(main):
        k = lead_key(x["lead"], x["mornings"], LIVE_LEADS)
        if k is None:
            outside += 1
            continue
        if x["ml"] is None or x["site"] not in SITES:
            continue
        y = {"site": x["site"], "region": REGION[x["site"]], "lead_key": k, "F": x["ml"], "R": x["obs"],
             "unit": "|".join(str(u) for u in x["unit"]), "season": season_of(x["unit"][1]), "cell": cell_of(x["ml"]),
             "offset": False, "keep": True}
        due.append(y)
        if x["obs"] is not None:
            rows.append(y)
    return rows, due, outside


def live_unranged(main):
    """The live system rows band_score's live pool skips (no snow range): (data row number, site, lead, mornings,
    most likely). Public rows, listed one by one and never in a cell; no date is printed."""
    import score_forecasts as sf
    out = []
    with (pathlib.Path(main) / "live" / "forecasts.csv").open(encoding="utf-8") as fh:
        data = [r for r in csv.DictReader(line for line in fh if line.strip() and not line.startswith("#"))]
    for i, r in enumerate(data, 1):
        if (r.get("source") or "").strip() != "system":
            continue
        if (r.get("snow_lo") or "").strip() and (r.get("snow_hi") or "").strip():
            continue
        first, last, _ = sf.snow_window(r)
        out.append((i, r["site"].strip(), (first - sf.d(r["issued"])).days, (last - first).days + 1,
                    sf.num(r.get("snow_ml"))))
    return out


def pool_c(rdp, resort):
    """Pool C, replay: {set name: (rows with truth, rows due, leak)} for batch 1's main set (forecaster), batch 2's
    forecaster and batch 2's raw NBM (§7's baseline as replay.assemble2 and replay.point read it: exact tiling only).
    Truth as band_score.load_replay reads it. Units: §7 batch 2's storm clusters (replay.storm_clusters) of each
    batch's own picks. No surprise-set pick or row enters."""
    import band_score as bsc
    rdp = pathlib.Path(rdp)
    out = {}
    p1 = [p for p in rp.read_picks(str(rdp / "replay" / "picks.csv")) if p["set"] == "main"]
    p2 = rp.read_picks(str(rdp / "batch2" / "picks.csv"))
    un1 = bsc.batch1_unrecognised(rdp / "replay" / "leak")
    b1 = bsc.load_replay(str(rdp / "replay" / "forecasts.csv"), str(rdp / "replay" / "picks.csv"), resort,
                         keep=lambda rid: rid in un1)
    b2 = bsc.load_replay(str(rdp / "batch2" / "forecasts.csv"), str(rdp / "batch2" / "picks.csv"), resort,
                         keep=bsc.batch2_keep(rdp))
    asm = rp.assemble2(p2, rp.read_dicts(str(rdp / "batch2" / "forecasts.csv")),
                       rp.read_dicts(str(rdp / "batch2" / "formula_rows.csv")),
                       rp.read_dicts(str(rdp / "batch2" / "baseline.csv")), resort)
    nbm = [{"unit": x["replay_id"], "site": x["site"], "lead": x["lead"], "mornings": len(MORNINGS[x["lead"]]),
            "ml": rp.point(x, rp.NBM), "obs": x["obs"], "keep": True, "set": rp.SET2} for x in asm.values()]
    main_ids = {p["replay_id"] for p in p1}
    day_of = {p["replay_id"]: p["day"] for p in p1 + p2}
    for name, xs, picks, leak in (("batch 1 forecaster (main set)", [x for x in b1 if x["set"] == "main"
                                                                      and x["unit"] in main_ids], p1, True),
                                  ("batch 2 forecaster", b2, p2, True),
                                  ("batch 2 raw NBM", nbm, p2, False)):
        cl = rp.storm_clusters(picks)
        due, rows = [], []
        for x in xs:
            if x["ml"] is None or x["site"] not in SITES:
                continue
            y = {"site": x["site"], "region": REGION[x["site"]], "lead_key": lead_key(x["lead"], x["mornings"]),
                 "F": x["ml"], "R": x["obs"], "unit": cl[x["unit"]], "season": season_of(day_of[x["unit"]]), "cell": cell_of(x["ml"]),
                 "offset": False, "keep": x["keep"]}
            due.append(y)
            if x["obs"] is not None:
                rows.append(y)
        out[name] = (rows, due, leak)
    return out


# ---------------------------------------------------------------- diagnose: statistics
def med(vals):
    return bs.percentile(vals, 50)


def boot_median(units):
    """90% interval of the median Q: band_score.boot over the units (10,000 resamples, seed 20261221, nearest rank)."""
    import band_score as bsc
    return bsc.boot(units, lambda gs: med([v for g_ in gs for v in g_]), seed=DIAG_SEED, n=DIAG_BOOT)


def cell_stats(items, bar):
    """items: common-shape rows of one cell. Counts always; the statistics (Q = R / forecast) only at 20+ rows."""
    units = {}
    for x in items:
        units.setdefault(x["unit"], []).append(x["R"] / x["F"])
    c = {"rows": len(items), "units": len(units), "offset": sum(1 for x in items if x["offset"])}
    if len(items) < THIN_ROWS:
        return c
    n = len(items)
    qs = [x["R"] / x["F"] for x in items]
    c.update(median=med(qs), ci=boot_median(units), mean=math.fsum(qs) / n,
             at_or_over=sum(1 for x in items if x["R"] >= x["F"] - 1e-9) / n,
             med_diff=med([x["R"] - x["F"] for x in items]),
             pcts={q: bs.percentile(qs, q) for q in (10, 25, 75, 90)},
             reach=sum(1 for x in items if x["R"] >= bar - 1e-9) / n)
    return c


def label_of(rows, units, ci):
    """PLAN §9 labels (pool A B6 verdict cells only): low, high, level, not separable; none under the label bar."""
    if rows < THIN_ROWS:
        return "counts only"
    if rows < LABEL_ROWS or units < LABEL_BLOCKS:
        return "none"
    if ci is None:
        return "not separable"
    lo, hi = ci
    if lo > LOW_ABOVE:
        return "low"
    if hi < HIGH_BELOW:
        return "high"
    if lo >= HIGH_BELOW and hi <= LOW_ABOVE:
        return "level"
    return "not separable"


def season_check(items):
    """ROADMAP §3 on the median Q: a season counts with 10+ rows from 3+ blocks; passes with 20+ pooled rows, three
    or more counting seasons and none under 1.00 (at most one when five or more count)."""
    by = {}
    for x in items:
        by.setdefault(x["season"], []).append(x)
    counting, under = [], []
    for s in sorted(by):
        xs = by[s]
        if len(xs) >= COUNT_ROWS and len({x["unit"] for x in xs}) >= COUNT_BLOCKS:
            counting.append(s)
            if med([x["R"] / x["F"] for x in xs]) < SEASON_FLOOR:
                under.append(s)
    allowed = 1 if len(counting) >= 5 else 0
    return {"counting": counting, "under": under, "rows_by_season": {s: len(v) for s, v in sorted(by.items())},
            "passes": len(items) >= SEASON_POOLED and len(counting) >= 3 and len(under) <= allowed}


def name_outcome(verdict, reproduced=True):
    """PLAN §9 outcomes 1 to 4 from pool A's ten verdict cells: [{"cell", "label", "season_passes"}]. Returns
    (outcome, cells named). A low counts only when it passes the season check (PLAN §9), for outcome 3's five as for
    outcome 2's one to four; a cell rules a shortfall out only with the label level or high."""
    lows_ok = [c for c in verdict if c["label"] == "low" and c["season_passes"]]
    ruled = [c for c in verdict if c["label"] in ("level", "high")]
    if not reproduced:
        return 3, []
    if len(lows_ok) >= 5:
        return 3, [c["cell"] for c in lows_ok]
    if 1 <= len(lows_ok) <= 4:
        return 2, [c["cell"] for c in lows_ok]
    if not lows_ok and ruled:
        return 1, [c["cell"] for c in ruled]
    return 4, []


OUTCOME_TEXT = {
    1: "No material under-call where tested (only the cells named; every other cell: not decided). No number "
       "correction is built; step 2 does not run. The upper-tail prints go to the odds decision.",
    2: "A site-specific under-call in the cells named (season check passed). Step 2 (S1) runs on those only, as a "
       "later PR.",
    3: "Contradiction: the code is checked before anything else is read.",
    4: "Not decided: a description with counts and intervals; nothing concluded or built; the live card is next.",
}


# ---------------------------------------------------------------- diagnose: the data and the bounds
def diag_data(a, rep):
    rd, main = pathlib.Path(a.rd), pathlib.Path(a.main)
    arch = Archive(rd, main, hrrr=False, members=False)
    bowl = bs.load_rb(rd / "rendezvous-bowl" / "rb_daily.csv")
    due, fit, desc, why = pool_a(arch, rep, bowl)
    b_rows, b_due, b_out = pool_b(main)
    return {"due": due, "fit": fit, "desc": desc, "why": why, "bowl_read": bool(bowl),
            "B": (b_rows, b_due, b_out), "unranged": live_unranged(main), "C": pool_c(a.replay, rep),
            "published": read_left_out(pathlib.Path(a.replay) / "formula" / "summary.md")}


def read_left_out(path):
    """formula-v1's "Rows left out" table from replay-data formula/summary.md: {(season, reason): rows}, or None."""
    if not path.exists():
        return None
    out, on = {}, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            on = line.strip() == "## Rows left out (counts)"
            continue
        if on and line.startswith("| ") and not line.startswith("| season") and not line.startswith("|---"):
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) == 3 and parts[2].isdigit():
                out[(parts[0], parts[1])] = int(parts[2])
    return out


def pct_in(num, den, lo, hi):
    """lo% <= num/den <= hi%, in integers (no ratio is formed); None (unavailable) when den is 0."""
    return None if den == 0 else lo * den <= 100 * num <= hi * den


def yes_no(ok):
    return "unavailable" if ok is None else ("yes" if ok else "NO")


def bounds(d):
    """[(bound, text, yes)] for PLAN §9 step 0 bounds (1) to (6), plus the reproduction flag and the gap flags."""
    fit, due = d["fit"], d["due"]
    out = []
    reproduced = True
    for lead in LEADS:
        for cell in CELL_NAMES:
            xs = [x for x in fit if x["lead"] == lead and x["cell"] == cell]
            got = (len(xs), len({x["block"] for x in xs}))
            ok = got == F0_PUBLISHED[lead][cell]
            reproduced &= ok
            out.append(("1", f"F0 table, lead {lead} {cell}: rows {got[0]} blocks {got[1]} here; published "
                             f"{F0_PUBLISHED[lead][cell][0]} / {F0_PUBLISHED[lead][cell][1]}", ok))
    pub = d["published"]
    here = {k: v for k, v in d["why"].items()}
    ok = pub is not None and pub == here
    reproduced &= ok
    diff = "published table not found" if pub is None else \
        f"{len(here)} lines here, {len(pub)} published, {len(set(here.items()) ^ set(pub.items()))} differing"
    out.append(("1", f"\"Rows left out\" table equals formula/summary.md's ({diff})", ok))
    b6 = [x["R"] / x["n_in"] for x in fit if x["lead"] == 1 and x["cell"] == "B6"]
    ok = bool(b6) and f"{med(b6):.2f}" == F0_B6_MEDIAN
    reproduced &= ok
    out.append(("1", f"pooled lead-1 B6 median R/N rounds to {F0_B6_MEDIAN}", ok))
    l1 = [x for x in fit if x["lead"] == 1]
    big = lambda xs: sum(1 for x in xs if x["cell"] in ("B6", "B12"))  # noqa: E731
    out.append(("2", f"lead-1 B6 + B12 rows, pooled: {big(l1)} of {len(l1)} here; {BIG_LEAD1[0]} of {BIG_LEAD1[1]} "
                     "published", (big(l1), len(l1)) == BIG_LEAD1))
    for s in FIT_SEASONS:
        xs = [x for x in l1 if x["season"] == s]
        out.append(("2", f"lead 1, {s}: B6 + B12 {big(xs)} of {len(xs)} rows, within {SEASON_SHARE_PCT[0]}% to "
                         f"{SEASON_SHARE_PCT[1]}%", pct_in(big(xs), len(xs), *SEASON_SHARE_PCT)))
    for site in VERDICT_SITES:
        xs = [x for x in l1 if x["site"] == site]
        out.append(("2", f"lead 1, {site}: B6 + B12 {big(xs)} of {len(xs)} rows, within {SITE_SHARE_PCT[0]}% to "
                         f"{SITE_SHARE_PCT[1]}%", pct_in(big(xs), len(xs), *SITE_SHARE_PCT)))
    for s in FIT_SEASONS + DESC_SEASONS:
        for site in SITES:
            for lead in LEADS:
                xs = [x for x in due if x["season"] == s and x["site"] == site and x["lead"] == lead]
                g_ = sum(1 for x in xs if x["R"] is None)
                if site in GAP_EXEMPT:
                    out.append(("3", f"{s} {site} lead {lead}: gaps {g_} of {len(xs)} rows due (excepted)", True))
                    continue
                out.append(("3", f"{s} {site} lead {lead}: gaps {g_} of {len(xs)} rows due, under {GAP_MAX_PCT}%",
                            100 * g_ < GAP_MAX_PCT * len(xs) if xs else None))
    flags = gap_flags(due)
    for (site, lead), (gb, db, ga, da, flag) in sorted(flags.items(), key=lambda k: (SITES.index(k[0][0]), k[0][1])):
        out.append(("3", f"{site} lead {lead}, {FIT_SEASONS[0]} to {FIT_SEASONS[-1]}: B6 gaps {gb} of {db} due; all "
                         f"rows {ga} of {da}; B6 15+ points above (\"{GAP_FLAG}\")", not flag))
    for lead in LEADS:
        sizes = block_sizes([x for x in fit if x["lead"] == lead and x["cell"] == "B6"])
        mx = max(sizes.values()) if sizes else 0
        out.append(("4", f"lead {lead}: largest B6 block {mx} rows; none over {B6_BLOCK_MAX}", mx <= B6_BLOCK_MAX))
    c = d["C"]
    n1 = sum(1 for x in c["batch 1 forecaster (main set)"][0] if x["F"] >= 6)
    n2 = sum(1 for x in c["batch 2 forecaster"][0] if x["F"] >= 6)
    out.append(("5", f"batch 1 main set rows with most likely 6\"+ and a report: {n1}; {POOL_C_B1_BIG} expected",
                n1 == POOL_C_B1_BIG))
    out.append(("5", f"batch 2 forecaster rows with most likely 6\"+ and a report: {n2}; at least {POOL_C_B2_BIG_MIN}",
                n2 >= POOL_C_B2_BIG_MIN))
    for lead in LEADS:
        num, den = bowl_cover(fit, lead)
        out.append(("6", f"Jackson lead {lead}: Rendezvous Bowl record on {num} of {den} pool A rows "
                         f"({BOWL_MIN_PCT}%+; else its target line is counts only)",
                    100 * num >= BOWL_MIN_PCT * den if den else None))
    return out, reproduced, flags


def bowl_cover(fit, lead):
    xs = [x for x in fit if x["site"] == "JHRV" and x["lead"] == lead]
    return sum(1 for x in xs if x["R_bowl"] is not None), len(xs)


def gap_flags(due):
    """{(site, lead): (B6 gaps, B6 due, all gaps, all due, flag)} over the fit seasons; flag = the B6 gap rate is 15+
    points above the site's all-row rate (in integers)."""
    out = {}
    for site in SITES:
        for lead in LEADS:
            xs = [x for x in due if x["site"] == site and x["lead"] == lead and x["season"] in FIT_SEASONS]
            b6 = [x for x in xs if x["cell"] == "B6"]
            gb, db = sum(1 for x in b6 if x["R"] is None), len(b6)
            ga, da = sum(1 for x in xs if x["R"] is None), len(xs)
            flag = db > 0 and da > 0 and 100 * gb * da - 100 * ga * db >= GAP_FLAG_POINTS * db * da
            out[(site, lead)] = (gb, db, ga, da, flag)
    return out


def block_sizes(xs, key="block"):
    sizes = {}
    for x in xs:
        sizes[x[key]] = sizes.get(x[key], 0) + 1
    return sizes


def size_hist(sizes):
    h = {}
    for v in sizes.values():
        h[v] = h.get(v, 0) + 1
    return ", ".join(f"{k}: {h[k]}" for k in sorted(h)) or "none"


# ---------------------------------------------------------------- diagnose --check (counts only)
def check_lines(d):
    """Step 0's print: numerators, denominators, counts and a yes or no per bound. No ratio, quantile, mean, share or
    interval. READ: "rows per block (median, max)" prints the max and the count of blocks of each size (a median of
    counts would be a quantile, which the check's test forbids)."""
    bl, reproduced, flags = bounds(d)
    L = [f"# diagnose --check ({DIAG_VERSION}; research/PLAN.md §9 step 0): counts only", "",
         "Numerators, denominators, counts and a yes or no per bound; no ratio, quantile, mean, share or interval. "
         "Pool A = §8's rows (N = NBM 06z snowfall, R = the private record); blocks = §8's (region and lead).", "",
         "## Bounds", ""]
    L += [f"- ({b}) {t}: {yes_no(ok)}" for b, t, ok in bl]
    outside = sorted({b for b, _, ok in bl if ok is False})
    L += ["", f"Reproduction (bound 1): {'yes' if reproduced else 'NO: the run stops until explained'}.",
          f"Outside a bound: {', '.join('(' + b + ')' for b in outside) if outside else 'none'}"
          + (" (named and reviewed before rates)." if outside else "."), ""]
    L += ["## Pool A: rows by season, site and lead", "",
          "season | site | lead | rows due (N) | rows (R) | gaps by reason | N offset rows | "
          + " | ".join(f"{c} rows of all rows / blocks / largest block / gaps of due" for c in CELL_NAMES)]
    rows_all = d["fit"] + d["desc"]
    for s in FIT_SEASONS + DESC_SEASONS:
        for site in SITES:
            for lead in LEADS:
                du = [x for x in d["due"] if x["season"] == s and x["site"] == site and x["lead"] == lead]
                rs = [x for x in rows_all if x["season"] == s and x["site"] == site and x["lead"] == lead]
                gaps = {}
                for x in du:
                    if x["gap"]:
                        gaps[x["gap"]] = gaps.get(x["gap"], 0) + 1
                parts = []
                for c in CELL_NAMES:
                    cr = [x for x in rs if x["cell"] == c]
                    cd = [x for x in du if x["cell"] == c]
                    sz = block_sizes(cr)
                    parts.append(f"{len(cr)} of {len(rs)} / {len(sz)} / {max(sz.values()) if sz else 0} / "
                                 f"{sum(1 for x in cd if x['R'] is None)} of {len(cd)}")
                L.append(f"{s} | {site} | {lead} | {len(du)} | {len(rs)} | "
                         + ("; ".join(f"{k} {v}" for k, v in sorted(gaps.items())) or "none") + f" | "
                         f"{sum(1 for x in rs if not x['n_exact'])} | " + " | ".join(parts))
    L += ["", "## Pool A: blocks of each size (rows per block: number of blocks)", ""]
    for name, rs in (("2022-23 to 2025-26", d["fit"]), ("2020-21 and 2021-22 (description)", d["desc"])):
        for lead in LEADS:
            for c in CELL_NAMES:
                L.append(f"{name} | lead {lead} | {c} | "
                         + size_hist(block_sizes([x for x in rs if x["lead"] == lead and x["cell"] == c])))
    L += ["", "## Pool A: rows without N, by reason (and rows with no R), as formula-v1's \"Rows left out\"", ""]
    L += [f"{s} | {r} | {n}" for (s, r), n in sorted(d["why"].items())] or ["none"]
    L += ["", "## Pool A: Jackson against the Rendezvous Bowl record", "",
          f"Bowl record read: {'yes' if d['bowl_read'] else 'NO (file absent or empty)'}"]
    for lead in LEADS:
        num, den = bowl_cover(d["fit"], lead)
        L.append(f"lead {lead}: Bowl on {num} of {den} rows; " + "; ".join(
            f"{c} {sum(1 for x in d['fit'] if x['site'] == 'JHRV' and x['lead'] == lead and x['cell'] == c and x['R_bowl'] is not None)}"
            f" of {sum(1 for x in d['fit'] if x['site'] == 'JHRV' and x['lead'] == lead and x['cell'] == c)}"
            for c in CELL_NAMES))
    b_rows, b_due, b_out = d["B"]
    L += ["", "## Pool B: live (source system)", "",
          f"Ranged rows due {len(b_due)}; with truth {len(b_rows)}; outside leads 1 to 5: {b_out}. "
          f"Rows with no snow range (skipped by band_score's live pool; never in a cell): {len(d['unranged'])}.", ""]
    L += count_table(b_rows, b_due, "site report windows")
    L += ["", COMPARE_DROPPED]
    for name, (rows, due_c, leak) in d["C"].items():
        L += ["", f"## Pool C: {name}" + (f" ({LEAK_CAVEAT})" if leak else ""), "",
              f"Rows with a most likely {len(due_c)}; with truth {len(rows)}.", ""]
        L += count_table(rows, due_c, "storm clusters")
        if leak:
            keep = [x for x in rows if x["keep"]]
            L += ["", f"Sensitivity rows: {len(keep)} of {len(rows)} with truth."]
    return L


def count_table(rows, due, unit_name):
    """Per site, lead and season (and each pooled as "all"): every row due (rows under 3" included) and, per cell, the
    cell's rows of all rows due, the rows missing truth of the cell's rows due, and the units. Counts only."""
    L = [f"site | lead | season | all rows due (with truth) | cell | cell rows of all rows due | missing truth of cell "
         f"rows due | {unit_name} | largest unit (rows) | units of each size"]
    seasons = sorted({x["season"] for x in due})
    for site in [s for s in SITES if any(x["site"] == s for x in due)] + ["all"]:
        for lk in sorted({x["lead_key"] for x in due}):
            for sn in seasons + ["all"]:
                at = lambda x: ((site == "all" or x["site"] == site) and x["lead_key"] == lk  # noqa: E731
                                and (sn == "all" or x["season"] == sn))
                da = [x for x in due if at(x)]
                if not da:
                    continue
                head = f"{site} | {lk} | {sn} | {len(da)} ({sum(1 for x in da if x['R'] is not None)})"
                for c in CELL_NAMES:
                    rs = [x for x in rows if at(x) and x["cell"] == c]
                    ds = [x for x in da if x["cell"] == c]
                    sz = block_sizes(rs, "unit")
                    L.append(f"{head} | {c} | {len(ds)} of {len(da)} | {len(ds) - len(rs)} of {len(ds)} | {len(sz)} | "
                             f"{max(sz.values()) if sz else 0} | {size_hist(sz)}")
    return L


# ---------------------------------------------------------------- diagnose --reviewed (the run)
CELL_COLS = ["pool", "set", "scope", "lead", "cell", "seasons", "rows", "units", "offset_rows", "median_q", "ci_lo",
             "ci_hi", "mean_q", "share_r_at_or_over_f", "median_r_minus_f_in", "q10", "q25", "q75", "q90",
             "share_reaching_bar", "label", "season_counting", "season_under", "season_check", "note"]


def f2(x):
    return "" if x is None else f"{x:.2f}"


def cell_record(pool, set_, scope, lk, cell, seasons, items, label=None, note="", season=None):
    c = cell_stats(items, CELL_BAR[cell])
    stats = "median" in c
    lab = label if label is not None else ("counts only" if not stats else "description")
    if not stats:
        lab = "counts only"
    ci = c.get("ci") or (None, None)
    p = c.get("pcts", {})
    rec = {"pool": pool, "set": set_, "scope": scope, "lead": lk, "cell": cell, "seasons": seasons,
           "rows": c["rows"], "units": c["units"], "offset_rows": c["offset"], "median_q": f2(c.get("median")),
           "ci_lo": f2(ci[0]), "ci_hi": f2(ci[1]), "mean_q": f2(c.get("mean")),
           "share_r_at_or_over_f": f2(c.get("at_or_over")), "median_r_minus_f_in": f2(c.get("med_diff")),
           "q10": f2(p.get(10)), "q25": f2(p.get(25)), "q75": f2(p.get(75)), "q90": f2(p.get(90)),
           "share_reaching_bar": f2(c.get("reach")), "label": lab, "season_counting": "", "season_under": "",
           "season_check": "", "note": note}
    if season is not None and stats:      # under 20 rows the cell prints counts only, season check included
        rec["season_counting"] = str(len(season["counting"]))
        rec["season_under"] = str(len(season["under"]))
        rec["season_check"] = "passes" if season["passes"] else "fails"
    return rec, c


def scopes_a():
    return [(s, lambda x, s=s: x["site"] == s) for s in SITES] + \
        [(r, lambda x, r=r: x["region"] == r) for r in REGIONS] + [("all", lambda x: True)]


def run_records(d, flags):
    """Every cell of every pool as a record (aggregates only), and the ten verdict cells."""
    recs, verdict = [], []
    fit_items = a_items(d["fit"])
    for scope, pred in scopes_a():
        for lead in LEADS:
            lk = f"lead {lead}"
            for cell in CELL_NAMES:
                items = [x for x in fit_items if pred(x) and x["lead"] == lead and x["cell"] == cell]
                note = GAP_FLAG if scope in SITES and flags[(scope, lead)][4] else ""
                if scope in VERDICT_SITES and cell == "B6":
                    sc = season_check(items)
                    rec, c = cell_record("A", "archive raw NBM", scope, lk, cell, "2022-23 to 2025-26", items,
                                         note=note, season=sc)
                    lab = label_of(c["rows"], c["units"], c.get("ci"))
                    rec["label"] = lab
                    # under 20 rows the season result is withheld here too (counts only): None prints "unavailable"
                    verdict.append({"cell": f"{scope} {lk}", "site": scope, "lead": lead, "label": lab,
                                    "season_passes": sc["passes"] if "median" in c else None})
                else:
                    rec, _ = cell_record("A", "archive raw NBM", scope, lk, cell, "2022-23 to 2025-26", items,
                                         note=note)
                recs.append(rec)
                if scope in SITES:    # by season: a description where the season holds 20+ of the cell's rows
                    for sn in FIT_SEASONS:
                        xs = [x for x in items if x["season"] == sn]
                        if len(xs) >= THIN_ROWS:
                            recs.append(cell_record("A", "archive raw NBM, one season (description)", scope, lk, cell,
                                                    sn, xs, note=note)[0])
    # Jackson against the Rendezvous Bowl record: the same rows, a description (its clock matched once in three)
    bowl_items = a_items([x for x in d["fit"] if x["site"] == "JHRV"], target="R_bowl")
    # and against the headline on exactly the rows the Bowl covers ("the same rows", §9), beside it
    head_items = a_items([x for x in d["fit"] if x["site"] == "JHRV" and x["R_bowl"] is not None])
    for lead in LEADS:
        num, den = bowl_cover(d["fit"], lead)
        thin = not (den > 0 and 100 * num >= BOWL_MIN_PCT * den)
        for cell in CELL_NAMES:
            for set_, src in (("archive raw NBM, Rendezvous Bowl target", bowl_items),
                              ("archive raw NBM, headline on the Bowl's rows", head_items)):
                items = [x for x in src if x["lead"] == lead and x["cell"] == cell]
                if thin:
                    rec = {k: "" for k in CELL_COLS}
                    rec.update(pool="A", set=set_, scope="JHRV", lead=f"lead {lead}", cell=cell,
                               seasons="2022-23 to 2025-26", rows=len(items), units=len({x["unit"] for x in items}),
                               offset_rows=sum(1 for x in items if x["offset"]), label="counts only",
                               note=f"Bowl record on {num} of {den} rows (under {BOWL_MIN_PCT}%)")
                else:
                    rec, _ = cell_record("A", set_, "JHRV", f"lead {lead}", cell, "2022-23 to 2025-26", items,
                                         note="target gap (outcome 6): Bowl and headline on the same rows")
                recs.append(rec)
    desc_items = a_items(d["desc"])
    for scope, pred in scopes_a():
        for lead in LEADS:
            for cell in CELL_NAMES:
                items = [x for x in desc_items if pred(x) and x["lead"] == lead and x["cell"] == cell]
                rec, _ = cell_record("A", "archive raw NBM (older NBM, description)", scope, f"lead {lead}", cell,
                                     "2020-21 and 2021-22", items)
                recs.append(rec)
    b_rows = d["B"][0]
    recs += other_records("B", "live (source system)", b_rows, "")
    for name, (rows, _, leak) in d["C"].items():
        recs += other_records("C", name, rows, "leak caveat" if leak else "")
        if leak:
            recs += other_records("C", name + ", sensitivity rows", [x for x in rows if x["keep"]], "leak caveat")
    return recs, verdict


def other_records(pool, set_, rows, note):
    out = []
    for site in [s for s in SITES if any(x["site"] == s for x in rows)] + ["all"]:
        for lk in sorted({x["lead_key"] for x in rows}):
            for cell in CELL_NAMES:
                items = [x for x in rows if (site == "all" or x["site"] == site) and x["lead_key"] == lk
                         and x["cell"] == cell]
                if items:
                    out.append(cell_record(pool, set_, site, lk, cell, "", items, note=note)[0])
    return out


SEASON_WORD = {True: "passes", False: "fails", None: "unavailable"}


def run_summary(recs, verdict, outcome, named, unranged, b_out):
    L = [f"# Big-day under-call: the diagnosis ({DIAG_VERSION})", "",
         "research/PLAN.md §9 step 1. Aggregates only: no row, date, residual or observed amount; a cell under 20 rows "
         "prints counts only. Q = report / forecast; the primary statistic is a cell's median Q with its 90% interval "
         "(10,000 resamples of the cell's units, seed 20261221, nearest rank); the rest are descriptions. Units: pool A "
         "§8's blocks (a site cell resamples its region's blocks), pool B site report windows, pool C §7 batch 2's "
         "storm clusters. Pools are never pooled with each other; leads are never pooled.", "",
         f"## Outcome (pool A): {outcome}", "", OUTCOME_TEXT[outcome]]
    if named:
        L.append("Cells: " + ", ".join(named) + ".")
    if outcome == 1:
        L.append("Every other verdict cell: not decided.")
    L += ["", "Outcomes 5 and 6 build nothing: pool B and C cells below are calibration only, each pool on its own "
          "(no \"ours lower\"; a comparison needs paired calls, the live card's system against NBM on 6\"+ rows); "
          "Jackson's Bowl and headline lines print side by side with no label. " + COMPARE_DROPPED, "",
          "## Verdict cells (pool A, B6, five sites, two leads)", "",
          "| cell | label | season check |", "|---|---|---|"]
    L += [f"| {c['cell']} | {c['label']} | {SEASON_WORD[c['season_passes']]} |" for c in verdict]
    head = ("| scope | lead | cell | rows | units | N offset | median Q (90%) | mean Q | R ≥ F | median R − F (in) | "
            "Q p10 / p25 / p75 / p90 | reaching bar | label | season check | note |")
    groups = []
    for r in recs:
        k = (r["pool"], r["set"], r["seasons"])
        if k not in groups:
            groups.append(k)
    for k in groups:
        L += ["", f"## Pool {k[0]}: {k[1]}" + (f", {k[2]}" if k[2] else ""), "", head, "|---" * 15 + "|"]
        for r in [r for r in recs if (r["pool"], r["set"], r["seasons"]) == k]:
            if r["label"] == "counts only":
                stats = "counts only | | | | | |"
            else:
                iv = f"[{r['ci_lo']}, {r['ci_hi']}]" if r["ci_lo"] else "(no interval: one unit)"
                stats = (f"{r['median_q']} {iv} | {r['mean_q']} | {r['share_r_at_or_over_f']} | "
                         f"{r['median_r_minus_f_in']} | {r['q10']} / {r['q25']} / {r['q75']} / {r['q90']} | "
                         f"{r['share_reaching_bar']} |")
            sc = (f"{r['season_check']} ({r['season_counting']} counting, {r['season_under']} under 1.00)"
                  if r["season_check"] else "")
            lab = r["label"] if r["label"] != "counts only" else ""
            L.append(f"| {r['scope']} | {r['lead']} | {r['cell']} | {r['rows']} | {r['units']} | {r['offset_rows']} | "
                     f"{stats} {lab} | {sc} | {r['note']} |")
    L += ["", "## Live rows with no snow range (band_score's live pool skips them; public, never in a cell)", "",
          f"Rows outside leads 1 to 5: {b_out}.", ""]
    L += [f"- live/forecasts.csv data row {i}: {site}, lead {lead}, {m} morning{'s' if m > 1 else ''}, most likely "
          f"{'' if ml is None else f'{ml:g}'}\"" for i, site, lead, m, ml in unranged] or ["- none"]
    return "\n".join(L) + "\n"


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ================================================================ diagnose --s1 (research/PLAN.md §9 step 2, S1)
# Fixed in PLAN §9 before any result ("Step 2, only under outcome 2. One candidate, S1"). Readings that are not literal
# are marked READ S1-n (listed in the PR):
# READ S1-1: "counting season" = a season that counts in step 1's season check on the full cell's B6 rows (10+ rows
#   from 3+ blocks); only those are left out in turn. A season that does not count is never left out: its rows train
#   every fold and give no held-out row.
# READ S1-2: a fold's flag = that cell's own step-1 flag (label "low" from the same median-Q interval, seed and label
#   bar, and the season check passing) computed on the fold's training rows only; the ten-cell outcome is not named
#   again inside a fold.
# READ S1-3: T = rows' differences averaged within a §8 block, then the plain mean over blocks (as §7's T averages
#   within a replay first); 90% interval = band_score.boot over those blocks (10,000 resamples, seed 20261221).
# READ S1-4: a season's estimate is the same statistic on that season's held-out B6 rows; "three or four count" =
#   at least three seasons held out; an estimate of exactly 0 (a fold that kept raw NBM) is not above 0.
# READ S1-5: the M-row condition is read on the held-out M rows with each fold's own s (raw NBM in an unflagged fold).
#   Under 20 M rows, or no interval (one block), the condition cannot be read and the result is C, never A.
# READ S1-6: B6's pooled T under 20 rows, or with no interval, prints counts only and reads C.
# READ S1-7: the fit is §8's search (coord_search): grid 1.00 to 2.00 in 0.05 steps from s = 1.0, a tie keeps the
#   current value, else the lowest; loss = sum of |R − N'| (fsum) over the training seasons' M and B6 rows of the
#   site and lead (cells set by N). B12 rows and rows under 3" never enter the fit.
# READ S1-8: the full-set s (all four fit seasons) is printed as the number a rule card would carry; the folds' s are
#   the check's. The full set's flag must equal step 1's verdict (asserted).
# READ S1-9: --s1 runs only when step 1's logic on the same data names outcome 2 (else refused, nothing written); a
#   manifest.json already in OUT naming another outcome is refused too. A reproduction mismatch stops without writing
#   (step 1's summary.md is never overwritten).
# READ S1-10: OUT must hold step 1's manifest.json (listing summary.md, version bigday-v1, outcome 2), and every file
#   it lists (S1's own files aside) must match its hash, else refused, nothing written. manifest.json then keeps step
#   1's version and outcome, hashes every file in OUT (check.txt included when it is there) and adds an "s1" block.
# READ S1-11: "Against the forecaster": batch 2's forecaster rows at the site and lead whose own most likely is in B6,
#   counts only (rows, clusters, sensitivity rows) with the leak caveat; §9 names no statistic and no result needs it.
S1_VERSION = "bigday-s1-v1"
S1_FROM, S1_FULL, S1_UNDER = 3.0, 6.0, 12.0     # ramp from 3", full s from 6", nothing applied at 12"+
S1_BOUNDS = (1.0, 2.0)
S1_FIT_CELLS = ("M", "B6")
S1_TEXT = {
    "A": "Pass (A): T's interval wholly below 0, no counting season's estimate above 0 (three or four count), and on M "
         "rows T's interval not wholly above 0. Supports one proposal: a `working` rule card in "
         "playbook/model-trust.md's site section, naming the stake, rechecked live; never a silent change.",
    "B": "Fail (B): T's interval holds 0 or lies above it. Closed for this site and lead; the evidence goes to the odds "
         "decision.",
    "C": "Not decided (C): a description.",
}
S1_LEAK = LEAK_CAVEAT.split(";")[0]      # the caveat without step 1's "printed again below"
S1_FILES = ("s1.md", "s1.csv", "s1_script.sha256")
S1_COLS = ["kind", "site", "lead", "set", "rows", "blocks", "m_rows", "m_blocks", "fit_rows", "label", "season_check",
           "flagged", "s", "t_in", "ci_lo", "ci_hi", "result", "note"]


def s1_n(n, s):
    """S1: N' = N × (1 + (s − 1) × min(1, (N − 3) ÷ 3)) for N of 3" to under 12"; N unchanged outside."""
    if S1_FROM <= n < S1_UNDER:
        return n * (1 + (s - 1) * min(1.0, (n - S1_FROM) / (S1_FULL - S1_FROM)))
    return n


def s1_fit(items):
    """One s on the items' M and B6 rows (cells set by N), by absolute error on §8's grid, held in 1.0 to 2.0."""
    rows = [x for x in items if x["cell"] in S1_FIT_CELLS]
    if not rows:
        return None
    p, _ = coord_search(["s"], {"s": grid(*S1_BOUNDS)}, {"s": S1_BOUNDS[0]}, {"s": range(len(rows))},
                        lambda i, q: abs(rows[i]["R"] - s1_n(rows[i]["F"], q["s"])))
    return p["s"]


def cell_flag(b6):
    """Step 1's flag on one site and lead's B6 rows: (flagged, label, season check). Same statistics as run_records."""
    c = cell_stats(b6, CELL_BAR["B6"])
    lab = label_of(c["rows"], c["units"], c.get("ci"))
    sc = season_check(b6)
    return lab == "low" and sc["passes"], lab, sc


def t_block_mean(groups):
    return math.fsum(math.fsum(g_) / len(g_) for g_ in groups) / len(groups)


def t_stat(rows, interval=True):
    """T over rows carrying "d" (|R − N'| − |R − N|) and "unit": rows averaged within a block, then the mean over
    blocks; 90% interval from block resamples. Counts always; the estimate and interval only at 20+ rows (printed),
    the estimate alone with interval=False (the season condition)."""
    units = {}
    for x in rows:
        units.setdefault(x["unit"], []).append(x["d"])
    out = {"rows": len(rows), "blocks": len(units), "t": None, "ci": None}
    if not units:
        return out
    out["t"] = t_block_mean(list(units.values()))
    if interval and len(rows) >= THIN_ROWS:
        import band_score as bsc
        out["ci"] = bsc.boot(units, t_block_mean, seed=DIAG_SEED, n=DIAG_BOOT)
    return out


def s1_fold(items, season):
    """One fold: (flagged, label, season check, s) from the rows of every season but `season` (training only); s is
    None when the fold does not flag the cell (raw NBM is kept for the left-out season)."""
    train = [x for x in items if x["season"] != season]
    flagged, lab, sc = cell_flag([x for x in train if x["cell"] == "B6"])
    return flagged, lab, sc, (s1_fit(train) if flagged else None)


def s1_cell(items):
    """S1 on one site and lead: items = pool A fit rows (a_items) of that site and lead, every cell. An unflagged cell
    gets no s and no check. Else: the full set's s, then each counting season left out in turn, the flag and the fit
    redone on the training seasons only; an unflagged fold keeps raw NBM for its season."""
    b6 = [x for x in items if x["cell"] == "B6"]
    flagged, lab, sc = cell_flag(b6)
    res = {"flagged": flagged, "label": lab, "s": None, "fit_rows": 0, "folds": [], "seasons_out": [],
           "not_out": sorted({x["season"] for x in b6} - set(sc["counting"])), "result": None}
    if not flagged:
        return res
    res["s"] = s1_fit(items)
    res["fit_rows"] = sum(1 for x in items if x["cell"] in S1_FIT_CELLS)
    held = {"B6": [], "M": []}
    for sn in sc["counting"]:
        train = [x for x in items if x["season"] != sn]
        test = [x for x in items if x["season"] == sn and x["cell"] in held]
        tb6 = [x for x in train if x["cell"] == "B6"]
        f_flag, f_lab, f_sc, s = s1_fold(items, sn)
        for x in test:
            np_ = s1_n(x["F"], s) if s is not None else x["F"]
            held[x["cell"]].append({"unit": x["unit"], "season": sn, "d": abs(x["R"] - np_) - abs(x["R"] - x["F"])})
        hb = [x for x in test if x["cell"] == "B6"]
        hm = [x for x in test if x["cell"] == "M"]
        res["folds"].append({"season": sn, "flagged": f_flag, "label": f_lab, "season_passes": f_sc["passes"], "s": s,
                             "train_b6": (len(tb6), len({x["unit"] for x in tb6})),
                             "fit_rows": sum(1 for x in train if x["cell"] in S1_FIT_CELLS) if f_flag else 0,
                             "held_b6": (len(hb), len({x["unit"] for x in hb})),
                             "held_m": (len(hm), len({x["unit"] for x in hm}))})
    res["t_b6"] = t_stat(held["B6"])
    res["t_m"] = t_stat(held["M"])
    for sn in sc["counting"]:
        st = t_stat([x for x in held["B6"] if x["season"] == sn], interval=False)
        res["seasons_out"].append((sn, st))
    res["n_flagged"] = sum(1 for f in res["folds"] if f["flagged"])
    res["result"], res["why"] = s1_decide(res["n_flagged"], res["t_b6"], res["t_m"], res["seasons_out"])
    return res


def s1_result(n_flagged, t_b6, t_m, seasons_out):
    """PLAN §9 step 2's A, B or C. No fold flagged: C, never B (T is 0 by construction; nothing was tested)."""
    return s1_decide(n_flagged, t_b6, t_m, seasons_out)[0]


def s1_decide(n_flagged, t_b6, t_m, seasons_out):
    """s1_result's letter and the condition that set it (printed in s1.md)."""
    if n_flagged == 0:
        return "C", "no fold flagged the cell, so nothing was applied to a held-out season"
    ci = t_b6["ci"]
    if t_b6["rows"] < THIN_ROWS:
        return "C", f"under {THIN_ROWS} held-out B6 rows"
    if ci is None:
        return "C", "no interval on the held-out B6 rows (one block)"
    if ci[1] >= 0:                       # holds 0 or lies above it
        return "B", "T's interval on the held-out B6 rows holds 0 or lies above it"
    seasons_ok = len(seasons_out) >= 3 and all(st["t"] is not None and st["t"] <= 0 for _, st in seasons_out)
    m_ok = t_m["rows"] >= THIN_ROWS and t_m["ci"] is not None and not t_m["ci"][0] > 0
    if seasons_ok and m_ok:
        return "A", ("T's interval on the held-out B6 rows lies below 0, no counting season's estimate is above 0 "
                     f"({len(seasons_out)} count), and on M rows T's interval is not wholly above 0")
    why = []
    if len(seasons_out) < 3:
        why.append(f"only {len(seasons_out)} counting season(s) held out (three or four needed)")
    above = sum(1 for _, st in seasons_out if st["t"] is None or st["t"] > 0)
    if above:
        why.append(f"{above} counting season(s) with an estimate above 0")
    if t_m["rows"] < THIN_ROWS or t_m["ci"] is None:
        why.append(f"the M line cannot be read (under {THIN_ROWS} held-out M rows, or one block)")
    elif t_m["ci"][0] > 0:
        why.append("on M rows T's interval lies wholly above 0")
    return "C", "T's interval on the held-out B6 rows lies below 0, but " + "; ".join(why)


def s1_items(d, site, lead):
    return [x for x in a_items(d["fit"]) if x["site"] == site and x["lead"] == lead]


def s1_check_lines(d):
    """--check --s1: S1's fold sizes for the ten verdict cells, counts only (no flag, which needs rates)."""
    L = [f"# diagnose --check --s1 ({S1_VERSION}; research/PLAN.md §9 step 2): counts only", "",
         "Pool A rows (2022-23 to 2025-26) at each verdict site and lead; a season counts (and is left out in turn) "
         f"with {COUNT_ROWS}+ B6 rows from {COUNT_BLOCKS}+ blocks. Whether a cell or a fold is flagged needs rates and "
         "is not printed here.", "",
         "site | lead | season left out | counts | held-out B6 rows / blocks | held-out M rows / blocks | training B6 "
         "rows / blocks | training M + B6 rows (fit rows)"]
    for site in VERDICT_SITES:
        for lead in LEADS:
            its = s1_items(d, site, lead)
            for sn in FIT_SEASONS:
                hb = [x for x in its if x["season"] == sn and x["cell"] == "B6"]
                hm = [x for x in its if x["season"] == sn and x["cell"] == "M"]
                tb = [x for x in its if x["season"] != sn and x["cell"] == "B6"]
                counts = len(hb) >= COUNT_ROWS and len({x["unit"] for x in hb}) >= COUNT_BLOCKS
                L.append(f"{site} | {lead} | {sn} | {'yes' if counts else 'no'} | {len(hb)} / "
                         f"{len({x['unit'] for x in hb})} | {len(hm)} / {len({x['unit'] for x in hm})} | {len(tb)} / "
                         f"{len({x['unit'] for x in tb})} | "
                         f"{sum(1 for x in its if x['season'] != sn and x['cell'] in S1_FIT_CELLS)}")
    return L


def s1_forecaster(d, site, lead):
    """READ S1-11: batch 2 forecaster rows at the site and lead in B6 by their own most likely, counts only."""
    rows, _, _ = d["C"]["batch 2 forecaster"]
    lk = lead_key(lead, len(MORNINGS[lead]))
    xs = [x for x in rows if x["site"] == site and x["lead_key"] == lk and x["cell"] == "B6"]
    return len(xs), len({x["unit"] for x in xs}), sum(1 for x in xs if x["keep"])


def s1_records(site, lead, r, fc):
    base = {k: "" for k in S1_COLS}
    base.update(site=site, lead=f"lead {lead}")
    recs = [dict(base, kind="cell", set="2022-23 to 2025-26", label=r["label"], flagged="yes" if r["flagged"] else "no",
                 s=f2(r["s"]), fit_rows=r["fit_rows"], result=r["result"] or "",
                 note=f"folds flagged {r['n_flagged']} of {len(r['folds'])}" if r["flagged"] else "not flagged: no s")]
    for f in r["folds"]:
        recs.append(dict(base, kind="fold", set=f"{f['season']} left out", rows=f["held_b6"][0], blocks=f["held_b6"][1],
                         m_rows=f["held_m"][0], m_blocks=f["held_m"][1], fit_rows=f["fit_rows"], label=f["label"],
                         season_check="passes" if f["season_passes"] else "fails",
                         flagged="yes" if f["flagged"] else "no", s=f2(f["s"]),
                         note=f"training B6 {f['train_b6'][0]} rows / {f['train_b6'][1]} blocks"
                         + ("" if f["flagged"] else "; raw NBM kept for this season")))
    for name, t in (("T, B6 held-out rows", r.get("t_b6")), ("T, M held-out rows", r.get("t_m"))):
        if t is None:
            continue
        thin = t["rows"] < THIN_ROWS
        ci = t["ci"] or (None, None)
        recs.append(dict(base, kind="t", set=name, rows=t["rows"], blocks=t["blocks"],
                         t_in="" if thin else f2(t["t"]), ci_lo="" if thin else f2(ci[0]),
                         ci_hi="" if thin else f2(ci[1]), note="counts only" if thin else
                         ("" if t["ci"] else "no interval: one block")))
    for sn, st in r["seasons_out"]:
        thin = st["rows"] < THIN_ROWS
        recs.append(dict(base, kind="t season", set=sn, rows=st["rows"], blocks=st["blocks"],
                         t_in="" if thin else f2(st["t"]), note="counts only" if thin else "description"))
    if r["seasons_out"] and r["t_b6"]["rows"] >= THIN_ROWS:
        above = sum(1 for _, st in r["seasons_out"] if st["t"] is not None and st["t"] > 0)
        recs.append(dict(base, kind="season condition", set="counting seasons", rows=len(r["seasons_out"]),
                         note=f"{above} with an estimate above 0"))
    recs.append(dict(base, kind="forecaster", set="batch 2 forecaster, B6 by its own most likely", rows=fc[0],
                     blocks=fc[1], note=f"storm clusters; sensitivity rows {fc[2]}; counts only; {S1_LEAK}"))
    return recs


def s1_summary(cells):
    L = [f"# Big-day under-call: S1's fit and held-out check ({S1_VERSION})", "",
         "research/PLAN.md §9 step 2, run because step 1's logic on the same data names outcome 2; the cells are the "
         "ones it flags. Aggregates only: no row, date, residual or observed amount; under 20 rows, counts only.",
         "S1: N' = N × (1 + (s − 1) × min(1, (N − 3) ÷ 3)) for N of 3\" to under 12\", N unchanged outside; one s per "
         "flagged cell in 1.0 to 2.0 (§8's grid, 0.05 steps), fitted by absolute error on the cell's M and B6 rows.",
         "Held-out check: each counting season left out in turn; the flag (step 1's label and season check) and the fit "
         "redone on the training seasons only; a fold that does not flag the cell keeps raw NBM for its season. T = mean "
         "over §8 blocks (rows averaged within a block) of |R − N'| minus |R − N| on held-out B6 rows, in inches; 90% "
         "interval from 10,000 block resamples, seed 20261221. Negative T: S1 closer than raw NBM.", ""]
    for site, lead, r, recs in cells:
        L += [f"## {site} lead {lead}: {r['result']}", "", S1_TEXT[r["result"]], "",
              f"Why {r['result']}: {r['why']}.", "",
              f"Full set (2022-23 to 2025-26): s = {f2(r['s'])}, fitted on {r['fit_rows']} M and B6 rows. "
              f"Folds flagged: {r['n_flagged']} of {len(r['folds'])}."
              + (f" Seasons not left out (they do not count): {', '.join(r['not_out'])}." if r["not_out"] else ""), "",
              "| season left out | held-out B6 rows / blocks | held-out M rows / blocks | training label | training "
              "season check | flagged | s | note |", "|---|---|---|---|---|---|---|---|"]
        L += [f"| {x['set']} | {x['rows']} / {x['blocks']} | {x['m_rows']} / {x['m_blocks']} | {x['label']} | "
              f"{x['season_check']} | {x['flagged']} | {x['s'] or 'none'} | {x['note']} |"
              for x in recs if x["kind"] == "fold"]
        L.append("")
        for x in recs:
            if x["kind"] == "t":
                val = "counts only" if x["note"] == "counts only" else (
                    f"{x['t_in']} [{x['ci_lo']}, {x['ci_hi']}]" if x["ci_lo"] else f"{x['t_in']} ({x['note']})")
                L.append(f"- {x['set']}: {val} ({x['rows']} rows, {x['blocks']} blocks)")
            elif x["kind"] == "t season":
                val = "counts only" if x["note"] == "counts only" else f"{x['t_in']} (description)"
                L.append(f"- T by season, {x['set']}: {val} ({x['rows']} rows, {x['blocks']} blocks)")
            elif x["kind"] == "season condition":
                L.append(f"- Counting seasons left out: {x['rows']}; {x['note']}.")
            elif x["kind"] == "forecaster":
                L.append(f"- Against the forecaster ({x['set']}): {x['rows']} rows with a report in {x['blocks']} "
                         f"{x['note']}.")
        L.append("")
    return "\n".join(L)


def cmd_s1(d, verdict, outcome, out, stdout):
    """--reviewed --s1: S1 on the cells step 1's logic flags on this data; files beside step 1's, manifest rehashed."""
    if outcome != 2:
        raise SystemExit(f"refused: step 1's logic names outcome {outcome} on this data; S1 runs only under outcome 2 "
                         "(research/PLAN.md §9); nothing written")
    man_path = out / "manifest.json"
    old = json.loads(man_path.read_text(encoding="utf-8")) if man_path.exists() else None
    if old is None or "summary.md" not in (old.get("files") or {}):
        raise SystemExit(f"refused: {out} holds no step-1 manifest (manifest.json listing summary.md); S1 writes beside "
                         "step 1's files only; nothing written")
    if old.get("version") != DIAG_VERSION or old.get("outcome") != outcome:
        raise SystemExit(f"refused: {man_path} names {old.get('version')}, outcome {old.get('outcome')}; this run "
                         f"{DIAG_VERSION}, outcome {outcome}; nothing written")
    for name, h in sorted(old["files"].items()):          # step 1's files must be as its manifest hashed them
        p = out / name
        if name not in S1_FILES and (not p.is_file() or sha256_bytes(p.read_bytes()) != h):
            raise SystemExit(f"refused: {p} is missing or differs from the hash in {man_path}; nothing written")
    flagged = [(c["site"], c["lead"]) for c in verdict if c["label"] == "low" and c["season_passes"]]
    cells, recs = [], []
    for site, lead in flagged:
        r = s1_cell(s1_items(d, site, lead))
        if not r["flagged"]:
            raise RuntimeError(f"S1: {site} lead {lead} is flagged by step 1 but not by cell_flag")
        rs = s1_records(site, lead, r, s1_forecaster(d, site, lead))
        cells.append((site, lead, r, rs))
        recs += rs
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(S1_COLS)
    w.writerows([[x[k] for k in S1_COLS] for x in recs])
    files = dict(zip(S1_FILES, (s1_summary(cells), buf.getvalue(),
                                sha256_bytes(pathlib.Path(__file__).read_bytes()) + "  pipeline/formula_fit.py\n")))
    for name, text in files.items():
        write_text(out / name, text)
    man = dict(old)
    man["files"] = {p.name: sha256_bytes(p.read_bytes()) for p in sorted(out.iterdir())
                    if p.is_file() and p.name != "manifest.json"}
    man["s1"] = {"version": S1_VERSION, "result": {f"{s} lead {ld}": r["result"] for s, ld, r, _ in cells}}
    write_text(man_path, dump(man))
    print(f"wrote {len(files)} S1 files to {out} and rehashed manifest.json; "
          + "; ".join(f"{s} lead {ld}: {r['result']} ({r['n_flagged']} of {len(r['folds'])} folds flagged)"
                      for s, ld, r, _ in cells), file=stdout)


def cmd_diagnose(a, stdout=None):
    stdout = stdout or sys.stdout
    s1 = getattr(a, "s1", False)
    if a.check and a.reviewed:
        raise SystemExit("refused: diagnose runs one mode at a time (--check, or --reviewed)")
    if not a.check and not a.reviewed:
        raise SystemExit("refused: the diagnosis needs --reviewed (research/PLAN.md §9; --check prints counts only)")
    if a.reviewed and not a.out:
        raise SystemExit("refused: the run needs --out")
    rep = read_reports(a.private)
    d = diag_data(a, rep)
    if a.check:
        print("\n".join(s1_check_lines(d) if s1 else check_lines(d)), file=stdout)
        return
    bl, reproduced, flags = bounds(d)
    out = pathlib.Path(a.out)
    if not reproduced and s1:
        raise SystemExit("stopped: pool A does not reproduce formula-v1 (bound 1); S1 not run, nothing written")
    if s1:
        _, verdict = run_records(d, flags)
        outcome, _ = name_outcome(verdict, reproduced)
        cmd_s1(d, verdict, outcome, out, stdout)
        return
    if not reproduced:
        text = (f"# Big-day under-call ({DIAG_VERSION})\n\nOutcome 3: reproduction mismatch (bound 1). "
                f"{OUTCOME_TEXT[3]} Nothing else is computed.\n")
        write_text(out / "summary.md", text)
        raise SystemExit("stopped: pool A does not reproduce formula-v1 (bound 1); outcome 3, nothing else computed")
    recs, verdict = run_records(d, flags)
    outcome, named = name_outcome(verdict, reproduced)
    files = {"summary.md": run_summary(recs, verdict, outcome, named, d["unranged"], d["B"][2])}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CELL_COLS)
    w.writerows([[r[k] for k in CELL_COLS] for r in recs])
    files["cells.csv"] = buf.getvalue()
    files["bounds.txt"] = "\n".join(f"({b}) {t}: {yes_no(ok)}" for b, t, ok in bl) + "\n"
    files["script.sha256"] = sha256_bytes(pathlib.Path(__file__).read_bytes()) + "  pipeline/formula_fit.py\n"
    for name, text in files.items():
        write_text(out / name, text)
    man = {name: sha256_bytes(text.encode("utf-8")) for name, text in sorted(files.items())}
    write_text(out / "manifest.json", dump({"version": DIAG_VERSION, "outcome": outcome, "files": man}))
    print(f"wrote {len(files) + 1} files to {out}; outcome {outcome}", file=stdout)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coverage")
    c.add_argument("--rd", required=True)
    c.add_argument("--main", default=str(HERE.parent))
    c.add_argument("--private", default=str(HERE.parent / "private"))
    f = sub.add_parser("fit")
    f.add_argument("--rd", required=True)
    f.add_argument("--main", default=str(HERE.parent))
    f.add_argument("--private", default=str(HERE.parent / "private"))
    f.add_argument("--out", required=True)
    f.add_argument("--label", default="formula-v1")
    f.add_argument("--reviewed", action="store_true")
    p = sub.add_parser("apply")
    p.add_argument("--packet", required=True)
    p.add_argument("--coef", required=True)
    p.add_argument("--picks", required=True)
    p.add_argument("--out", required=True)
    g_ = sub.add_parser("diagnose")
    g_.add_argument("--rd", required=True)
    g_.add_argument("--replay", required=True, help="a checkout of replay-data (formula/, replay/, batch2/)")
    g_.add_argument("--main", default=str(HERE.parent))
    g_.add_argument("--private", default=str(HERE.parent / "private"))
    g_.add_argument("--check", action="store_true", help="step 0: counts only")
    g_.add_argument("--reviewed", action="store_true", help="step 1: the diagnosis, after the check is reviewed")
    g_.add_argument("--out", help=f"the run's output folder (for replay-data {DIAG_FOLDER}/)")
    g_.add_argument("--s1", action="store_true", help="step 2 (S1): with --check, fold sizes (counts only); with "
                                                       "--reviewed --out, the fit and held-out check beside step 1")
    a = ap.parse_args(argv)
    {"coverage": cmd_coverage, "fit": cmd_fit, "apply": cmd_apply, "diagnose": cmd_diagnose}[a.cmd](a)


if __name__ == "__main__":
    main()
