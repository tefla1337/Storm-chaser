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
RD = a checkout of research-data (blend/asnow, blend/core, backtest/prev, hrrr); MAIN = a checkout of this repo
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
    def __init__(self, rd, main, seasons=FIT_SEASONS + DESC_SEASONS, hrrr=True):
        rd, main = pathlib.Path(rd), pathlib.Path(main)
        self.obs_cfg = json.loads((main / "pipeline" / "obs.json").read_text())
        self.clocks = {s: site_clock(self.obs_cfg, s) for s in SITES}
        self.asnow = load_asnow(rd, seasons)
        self.core = rp.load_blend(rd, "core", seasons)
        self.models = rp.load_models(rd / "backtest", SITES)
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
    a = ap.parse_args(argv)
    {"coverage": cmd_coverage, "fit": cmd_fit, "apply": cmd_apply}[a.cmd](a)


if __name__ == "__main__":
    main()
