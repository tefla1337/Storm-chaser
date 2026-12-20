#!/usr/bin/env python3
"""Blind replay of the forecaster (research/PLAN.md section 7, final text of research/replay-design fd64e0d): eligible
list, picker, packet builder, the NBM baseline and the scorer. Standard library, plus pygrib/numpy for `baseline`.

  eligible --rd RD --out DIR                      eligible.csv, eligible_counts.csv (commit these BEFORE `pick`)
  pick     --rd RD --main MAIN --out DIR          picks.csv, strata_shares.csv, drawn from DIR/eligible.csv only
                                                  (main pick reads no observation; the surprise set reads the public
                                                  stakes file only)
  packet   --rd RD --main MAIN --out DIR [--cache C]  packets/<id>.md + .json, manifest.json (needs DIR/picks.csv)
  baseline --rd RD --main MAIN --out DIR [--cache C]  baseline.csv, baseline_left_out.csv: NBM snow and water
  cases    --main MAIN --picks picks.csv --replay-id R01 --out DIR   a copy of cases/ for one replay, minus its
                                                  excluded cases (their ids carry years, so no packet lists them)
  score    --rows R --picks P --baseline B --snotel S --resort F [--resort F2] --main MAIN
           --private OUT_PRIVATE --public OUT_PUBLIC --summary OUT_MD [--shares strata_shares.csv]
           [--stakes RD/stakes/resort_days_6in.csv] [--leak leak.csv]
RD = a checkout of the research-data branch (blend/, backtest/, hrrr/, stakes/); MAIN = a checkout of this repo.
Batch 2 (PLAN §7 "Batch 2", §8; header section BATCH 2 below; tests test_replay_batch2.py):
  eligible2 --rd RD --batch1 B1/picks.csv [--elig1 B1/eligible.csv] --out DIR2   eligible.csv, eligible_counts.csv
  pick2    --rd RD --main MAIN --out DIR2              picks.csv, strata_shares.csv (needs DIR2/eligible.csv)
  packet2  --rd RD --main MAIN --out DIR2 [--cache C]  packets/<id>.md, .json (the forecaster's), .block.json (§8)
  formula-rows --packets DIR2/packets --sets FIT/sets --picks DIR2/picks.csv --out F.csv   formula and F0 rows
  leak-form --picks DIR2/picks.csv --out FORM.csv      a blank leak form
  score2   --rows R --formula F --picks P --baseline B --shares S --resort F [--resort F2] --main MAIN
           --private OUT --public OUT --summary OUT.md [--leak FORM.csv]

UNIT (PLAN §7): a replay = one region and one issue day D, issued as at 09:30 MT on D. Per site two rows: lead 1 =
report morning D+1; lead 2 = report mornings D+2 and D+3 summed. Water rows: SNOTEL calendar days D+1, and D+2..D+3.

ELIGIBLE ISSUE DAY (PLAN §7 "Picking cases"; nothing else filters): D in Dec 1 .. Mar 31 of 2023-24, 2024-25,
2025-26 where (a) the stored NBM qmd run of D is the 06z run (blend_archive_fetch's 00z fallback does not count) and
has the 24 h p50 for the three periods ending 12Z on D+1, D+2, D+3 at every site of the region (the stratifier);
(b) IFS 0.25 and GEM daily water at leads 1-3 (the mornings D+1..D+3 the rows score) and GFS at leads 1-2 (the only
GFS leads the backtest trusts) rebuild with backtest_score.assemble at every site of the region. A missing HRRR run,
NWS discussion, SNOTEL series or NBM core run does NOT exclude a day (the packet names it). (b) puts 2023-24's first
eligible days in early February (stitched IFS 0.25 starts 2024-02-03). `eligible` writes the list with its count per
region and season; it is committed on replay-data in its own commit before `pick` runs, and `pick` draws from that
file only (it refuses to run without it).

STRATUM (PLAN §7, read at issue, never the outcome): x = the NBM's p50 water summed over those three periods, in
inches, at the region's "largest site", read here as the site with the LARGEST x in the region (PLAN does not say
which site; one value per region-day, so a storm at any site of the region counts). dry x < 0.10, light 0.10 <= x
< 0.50, storm x >= 0.50.

PICK (seed 20261217): per region (Utah, Jackson, Colorado in that order), strata storm, light, dry in that order
(rarest first), quotas 5 / 4 / 3. Within a stratum the eligible days are sorted by date and shuffled once; first one
day per season (2023-24, 2024-25, 2025-26 in that order), then the rest in shuffled order; a day is taken only if
it is at least MIN_GAP (5) days from every day already taken in the region. Surprise set (separate, never pooled):
eligible days with x < 0.50 and a report of 6"+ in research-data stakes/resort_days_6in.csv at one of the region's
resorts (SURPRISE_RESORTS) on a report morning D+1..D+3; 4 per region, one per season first, the same spacing
against both sets. Replay ids R01..R48 are given by a seeded shuffle across both sets together, so an id says
nothing about date, region or set. No packet carries stratum or set. Shares: each stratum's share of all eligible
issue days, per region and season and pooled (strata_shares.csv), for the reweighted description.

PACKET (PLAN §7 "What the forecaster gets"): no year anywhere; dates are "Dec 14 (day 0)". NOTHING PUBLISHED AFTER
09:30 MT ON D GOES IN; an input whose publication time is unknown and not covered by §1's issue-cutoff check is left
out and named. Inputs:
  NBM     qmd p10/p50/p90 24 h water and core 6 h deterministic water, from the STORED runs of D (qmd 06z, core 07z):
          the newest runs the research archive holds before issue. Publication: each NOAA bucket file's
          Last-Modified time (an upper bound on when it was readable there) must be before 09:30 MT on D, else the
          cell is left out. These runs are ~9.5 h older than the 12z run a live brief could read (named as missing).
  IFS 0.25, GEM daily water per ski morning (24 h to 12Z = 5 am MST) at leads 1..6, GFS at leads 1..2 only
          (backtest_score refuses GFS 3+), read under §1's issue-cutoff check counted from D (backtest_score.assemble
          with issue day D: every hour's source run started by 00z on D, published hours before 06:00 MT). A cell
          holding any hour the check could not replace ("approximate" in the backtest) is LEFT OUT, not shown.
  HRRR    00z and 12z runs of D at the region's SNOTEL points and resort points (research-data hrrr/), window totals;
          a run is shown only if every bucket file it uses has a Last-Modified before 09:30 MT on D (the 12z run is
          not covered by §1's check, so this is its only publication evidence; no time = left out).
  700 hPa lead-0 GFS (backtest l0_700, the weather that happened) at the sites, every 3 h from 00Z on day -2 to
          12Z on D only (5 am MST / 6 am MDT): no later hour goes in.
  SNOTEL  daily new water (accumulated-precip difference), SWE and depth through day -1 (AWDB DAILY, periodRef
          END: the value at the end of the date, about midnight before day 0's morning).
  NWS AFD the region's offices' area forecast discussion entered last before 09:30 MT on D (IEM AFOS), with years,
          weekdays and MST/MDT replaced (scrub_afd). Offices from the NWS grid each site falls in (flow branch
          latest/nws.md, fetch_nws.py): CLN SLC; JHRV, GTFM RIW; STORM, SMASS GJT; CABTP, SCEC2, CO070 BOU.
  cases   the packet says how many case files of the region within 14 days of D its cases copy leaves out (the ids
          carry years; `cases` builds the copy); `in_sample` = that list is not empty.
Packet text names the National Blend "NBM (National Blend of Models)", never "the Blend". Missing in every packet
(named): MISSING_ALWAYS.

BASELINE (`baseline`, PLAN §7 "Baseline, the raw Blend"): ONE fixed run for every site, the 06z NBM run of D.
  Snow: the 06z core run's deterministic ASNOW (template 4.8, no percentile) over the same report morning M = the
    24 h ending at the stake's report clock (obs.json "reports" primary entry, report_mt). The run has 1 h periods
    to f036 and 6 h periods ending 00/06/12/18Z; a morning is tiled with them, and a snow row is KEPT ONLY where
    periods start and end exactly on the report hour (e.g. 05:00 MST = 12Z all three mornings; Alta 04:00 MST = 11Z
    morning D+1 only, from the hourly periods). Rows left out, by reason (baseline_left_out.csv): "no confirmed
    report clock" (no report_mt in obs.json: Winter Park, Snowmass), "report clock not confirmed at the resort"
    (CLOCK_UNCONFIRMED: Copper, whose 05:00 is Aybars's and obs.json says is not confirmed), "periods do not start
    and end on the report hour", "record missing in the 06z run". `score` also drops and counts any snow baseline
    row of a CLOCK_UNCONFIRMED site in a baseline file written before that rule (replay-data 3119ef6 holds 36).
    No snow range: summed percentiles are not a percentile.
  Water: qmd of the stored 06z run, per SNOTEL day S (08Z S .. 08Z S+1) the period ending 06Z S+1 (-2 h, §1's
    matched period) where the run has one (to f090), else the nearest, ending 12Z S+1 (+4 h). p50 for every day;
    p10-p90 as the NBM's water range on single days only. The lead-2 row's NBM water = the two days' p50s added
    (a point value, not a two-day median), with no range beside it, AND ONLY where the two periods are contiguous.
    In the 06z run they are not: D+2 ends 06Z on D+3 and D+3 starts 12Z on D+3 (a 6 h hole), so `score` leaves
    that sum out of the paired NBM water bias and counts it; the single-day rows and ranges stay.

SCORE: the live rules (score_forecasts.py): snow against the resort's own report on reported mornings only (any
morning missing or not "reported" makes the row unscorable), counted only with explicit snow_lo..snow_hi; hit =
lo <= obs <= hi; water against the mean of the site's SNOTEL stations (a day missing at any station: unscorable).
Slices, lead slices, independent storms and statuses: PR 51's (score_forecasts.py "Slices"), imported when that
code is present, else the mirror below of scorecard/slices bbbe98b: 6"+, 3"+ (the storm morning), and 12"+ as a
description only (rows, storms, membership). NO SIGNIFICANCE TEST on this batch (PLAN §7): every number is a
description. "Closer than the NBM" = absolute error of our ml against the NBM's on paired rows, counted per storm
(storms where most rows were closer / not / split) as a description. Primary sample = all replays; the same tables
(snow and water) without recognized and in_sample replays are a sensitivity table that decides nothing. Leak check
columns: `recognized` (the leak-check session named the year) and `leak_guess_within_20pct` (its D+1..D+3 snow
guess at the stratifier's site within 20%: a description column only), read from `--leak` (replay_id + the two
columns; the frozen rows file is not edited) or from the rows file. A replay with neither is "not joined", never
"no": the sensitivity table is then marked pending and not printed. Reweighted range hit: rows are averaged within
a replay first, replays within a region x stratum cell, and cells weighted by their eligible region-days
(strata_shares.csv), so a five-site Colorado replay counts as much as a one-site Utah one. An observed amount goes
in the public rows only where `--stakes` (research-data stakes/resort_days_6in.csv) holds the same resort, morning
and amount; without that file, or without a match, it is left blank.

BATCH 2 (PLAN §7 "Batch 2"; what it does not change is batch 1's, above). Readings that are not literal are marked READ.
  ELIGIBLE: §7's list plus, from forecasts and the calendar only: the stored NBM snowfall run of D is the 06z run and
    holds the packet's twelve 6 h periods (mornings D+1..D+3) at every site of the region; D-2..D+7 holds no Feb 29;
    D is 5+ days from every batch 1 pick of its region (READ: main and surprise). Spacing from the other batch 2
    picks is the draw's, per region (READ: "every other batch 2 pick" read with §7's "per region": a 5-day spacing
    across all three regions cannot fit 60 picks, and the clusters below expect replays of different regions close
    together).
  DRAW (seed 20261220): per region (Utah, Jackson, Colorado), 11 storm / 6 light / 3 dry by §7's stratifier; first
    the 2023-24 floor (FLOOR_N: 4, or as many as fit 5 days apart, Utah 3; PLAN amended Dec 20 2026, pending
    Aybars's yes), strata in turn taking their next shuffled 2023-24 day (READ: PLAN does not split the floor), never
    one that would leave the floor out of reach; then as §7, stratum by stratum, one day per season the stratum
    lacks, then the rest. No surprise set. Ids B01..B60.
  PACKET replay-v2: §7's, plus NBM's own snowfall (06z ASNOW) for mornings D+1..D+3 by 6 h period to 5 am MST (the
    core water table's layout), each period shown only if its core bucket file is shown published before issue; the
    AFD scrub adds scrub_batch2. §8's block (formula_fit.block_rows, PACKET_BLOCK_SCHEMA) is <id>.block.json, a third
    file of the frozen packet, hashed with the other two and never copied to the forecaster (READ: its key names the
    formula); check_packet2 refuses the formula, a range table, §8 or the block in the forecaster's two files.
  ROWS: forecaster (§7); raw NBM (§7's baseline.csv, unchanged); formula and F0 by `formula-rows` from each block and
    the set minus-<season> (formula_fit.apply_rows; source replay-formula and replay-f0); score2 refuses a formula or
    F0 row whose set saw its replay's season, any replay not drawn in batch 2, and duplicates.
  SLICES: a row is in comparison (A, B)'s t"+ slice if the report or A's or B's most likely reached t; no other
    forecast is read (T1's never reads the forecaster). NBM pair: §7's exact-tiled baseline row AND the formula
    block's n_exact; an offset row has no NBM value. Verdict sites CLN JHRV GTFM STORM SCEC2; CABTP SMASS CO070 beside.
  STATISTIC: d = |A err| - |B err|; replay mean; weight = eligible region-days of the replay's region x stratum
    (batch 2's strata_shares.csv, season "all"; READ: batch 2's own eligible list) over the replays drawn there; T =
    weighted mean over replays holding slice rows. Clusters: issue days sorted, a step over 2 days starts a new one.
    Interval: 10,000 resamples (seed 20261220, every call) of the clusters holding a replay, drawn whole; nearest-rank
    5th and 95th percentiles. Coverage (hit 1/0) and the interval score (score_forecasts.interval_score, alpha 0.2)
    are read the same way. Result rules 1/2/3, cuts (a)-(d), the season check and the sensitivity table: summary2 and
    result_label. READ: season_named = the guess, normalised to YYYY-YY (a single year or other text is refused),
    equals the replay's season; the forecaster's D+1..D+3 guess = its
    lead-1 plus lead-2 most likely at the stratifier's site; "within 20%" = |guess - report| <= 0.2 x report.
  LEAK FORM (LEAK2_COLS): recall = amount | character | nothing; recognized = amount or character; a blank recall is
    not joined (never "no"), and the sensitivity table waits for every form. Water is not in batch 2's tables (PLAN
    names snow statistics only); `score` still scores batch 1's water.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import math
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402

MT = ZoneInfo("America/Denver")
UTC = dt.timezone.utc
H = dt.timedelta(hours=1)
D1 = dt.timedelta(days=1)
MM = 25.4
SEED = 20261217
SEASONS = ("2023-24", "2024-25", "2025-26")
MIN_GAP = 5
REGIONS = {"Utah": ["CLN"], "Jackson": ["JHRV", "GTFM"], "Colorado": ["STORM", "CABTP", "SCEC2", "CO070", "SMASS"]}
STRATA = (("storm", 5), ("light", 4), ("dry", 3))          # pick order (rarest first) and quotas per region
DRY_IN, STORM_IN = 0.10, 0.50
SURPRISE_N = 4
SURPRISE_BIG = 6.0
SURPRISE_RESORTS = {"Utah": ["Alta"], "Jackson": ["Jackson Hole", "Grand Targhee"],
                    "Colorado": ["Steamboat", "Winter Park", "Arapahoe Basin", "Copper Mountain", "Aspen Snowmass"]}
OFFICE = {"CLN": "SLC", "JHRV": "RIW", "GTFM": "RIW", "STORM": "GJT", "SMASS": "GJT",
          "CABTP": "BOU", "SCEC2": "BOU", "CO070": "BOU"}
HRRR_RESORT_POINTS = {"Utah": ["CLN-STAKE", "R-ALTA"], "Jackson": ["R-JACKSON", "R-TARGHEE"],
                      "Colorado": ["R-STEAMBOAT", "R-WINTERPARK", "R-ABASIN", "R-COPPER", "R-SNOWMASS"]}
CASE_WINDOW = 14
ISSUE_HM = (9, 30)
MISSING_ALWAYS = ["OpenSnow and other expert posts (Evan Thayer, Joel Gratz, Sam Collentine, Alan Smith, Jim "
                  "Steenburgh's blog)", "ensembles and plumes (Utah Snow Ensemble, IFS/AIFS/GEFS members)",
                  "WeatherBell", "RRFS", "upper-air maps and satellite", "avalanche and road reports",
                  "the NWS point forecast", "the NBM's own snowfall", "the 12z NBM run (the packet's NBM is the "
                  "stored 06z qmd / 07z core run)"]
INPUTS_VERSION = "replay-v1"
IFS, GEM, GFS = "ecmwf_ifs025", "gem_global", "gfs_global"
MODEL_LEADS = {IFS: range(1, 7), GEM: range(1, 7), GFS: range(1, 3)}   # shown in a packet
ELIG_LEADS = {IFS: (1, 2, 3), GEM: (1, 2, 3), GFS: (1, 2)}                # must be stored for a day to be eligible
QMD_CYCLE = "06"                                                           # the one NBM run of D (eligibility, baseline)
NBM_NAME = "NBM (National Blend of Models)"
FLOW_SITES = None  # filled from flow.json when needed


# ---------------------------------------------------------------- dates and labels
def season_of(d):
    y = d.year if d.month >= 7 else d.year - 1
    return f"{y}-{str(y + 1)[2:]}"


def season_days(season):
    """Dec 1 .. Mar 31 of a season label."""
    y = int(season[:4])
    d, out = dt.date(y, 12, 1), []
    while d <= dt.date(y + 1, 3, 31):
        out.append(d)
        d += D1
    return out


def issue_utc(day):
    return dt.datetime(day.year, day.month, day.day, *ISSUE_HM, tzinfo=MT).astimezone(UTC)


def day_label(d, day0):
    """'Dec 14 (day 0)': month and day, and the offset from the issue day. Never a year or a weekday."""
    return f"{d:%b} {d.day} (day {(d - day0).days})"


def time_label(t, day0):
    """A UTC instant as Mountain wall-clock time, 'Dec 14 (day 0) 5 am MT'. MST/MDT is not shown."""
    lt = t.astimezone(MT)
    h = lt.hour % 12 or 12
    hm = f"{h}" if lt.minute == 0 else f"{h}:{lt.minute:02d}"
    return f"{day_label(lt.date(), day0)} {hm} {'am' if lt.hour < 12 else 'pm'} MT"


def z(day, hour):
    return dt.datetime(day.year, day.month, day.day, hour, tzinfo=UTC)


def morning_hours(m):
    """Open-Meteo hour labels (end of hour) of the ski morning M: 12Z M-1 to 12Z M (5 am MST)."""
    s = z(m - D1, 12)
    return [s + H * i for i in range(1, 25)]


def qmd_lead(cyc, end):
    """Lead of the qmd 24 h period ending at UTC datetime `end` for a run starting at `cyc`Z on its own day."""
    return None if end is None else int((end - cyc).total_seconds() // 3600)


# ---------------------------------------------------------------- stored data
def load_blend(rd, product, seasons=SEASONS):
    """{date: {"cycle": "06", "vals": {(site, lead): tuple}}} from research-data blend/<product>/<season>.csv."""
    out = {}
    for s in seasons:
        f = pathlib.Path(rd) / "blend" / product / f"{s}.csv"
        if not f.exists():
            continue
        with f.open() as fh:
            for r in csv.DictReader(fh):
                day = dt.date.fromisoformat(r["run_date"])
                e = out.setdefault(day, {"cycle": r["cycle_utc"], "vals": {}})
                if product == "qmd":
                    v = tuple(float(r[k]) if r[k] != "" else None for k in ("p10_mm", "p50_mm", "p90_mm"))
                else:
                    v = float(r["apcp_6h_mm"]) if r["apcp_6h_mm"] != "" else None
                e["vals"][(r["site"], int(r["lead_h"]))] = v
    return out


def run_start(day, cyc):
    return z(day, int(cyc))


def qmd_morning(q, day, site, k):
    """(p10, p50, p90) in mm for the qmd period ending 12Z on D+k, or None."""
    if not q:
        return None
    lead = qmd_lead(run_start(day, q["cycle"]), z(day + k * D1, 12))
    v = q["vals"].get((site, lead))
    return v if v and None not in v else None


def snotel_day_lead(cyc, day, s):
    """(lead, offset_h) of the qmd period standing in for SNOTEL day S (08Z S .. 08Z S+1): ending 06Z S+1 if the run
    has such periods there (to f090), else ending 12Z S+1."""
    r = run_start(day, cyc)
    lead = qmd_lead(r, z(s + D1, 6))
    if lead <= 90:
        return lead, -2
    return qmd_lead(r, z(s + D1, 12)), 4


def load_models(bt_root, sites, models=(IFS, GEM, GFS)):
    return {m: {s: bs.load_prev(pathlib.Path(bt_root), m, s) for s in sites} for m in models}


def model_morning(model, series, day, lead):
    """bs.assemble over ski morning D+lead with issue day D; None if it cannot be built."""
    return bs.assemble(model, series, morning_hours(day + lead * D1), day + lead * D1, lead)


# ---------------------------------------------------------------- picking
def eligibility(qmd, models, days_by_season=None):
    """[{region, day, season, x_in, site_max, stratum}] for eligible days, and {(region, reason): count} for the rest.
    Reads NBM and model forecasts only: never an observation. Rule: the module header, "ELIGIBLE ISSUE DAY"."""
    elig, why = [], {}
    days_by_season = days_by_season or {s: season_days(s) for s in SEASONS}
    for region, sites in REGIONS.items():
        for season, days in days_by_season.items():
            for day in days:
                q = qmd.get(day)
                xs = {}
                for s in sites:
                    vals = [qmd_morning(q, day, s, k) for k in (1, 2, 3)]
                    xs[s] = None if any(v is None for v in vals) else sum(v[1] for v in vals) / MM
                reason = None
                if q is None or q["cycle"] != QMD_CYCLE:
                    reason = f"no stored {QMD_CYCLE}z NBM qmd run"
                elif any(v is None for v in xs.values()):
                    reason = "NBM qmd p50 missing for a morning"
                else:
                    for m, leads in ELIG_LEADS.items():
                        if any(model_morning(m, models[m][s], day, lead) is None for s in sites for lead in leads):
                            reason = f"{bs.MODELS[m]['label']} lead {leads[0]}-{leads[-1]} missing"
                            break
                if reason:
                    why[(region, reason)] = why.get((region, reason), 0) + 1
                    continue
                smax = max(sites, key=lambda s: (xs[s], -sites.index(s)))
                x = xs[smax]
                elig.append({"region": region, "day": day, "season": season, "x_in": round(x, 3), "site_max": smax,
                             "stratum": stratum_of(x)})
    return elig, why


ELIG_COLS = ["region", "issue_date", "season", "stratum", "blend_p50_in", "blend_site"]


def eligible_rows(elig):
    return [[e["region"], e["day"].isoformat(), e["season"], e["stratum"], f"{e['x_in']:.3f}", e["site_max"]]
            for e in elig]


def eligible_counts(elig, why=None):
    """Rows (region, season, eligible days, days in Dec 1 .. Mar 31) for every region and season and the totals."""
    rows = []
    for region in [*REGIONS, "all"]:
        for season in [*SEASONS, "all"]:
            k = sum(1 for e in elig if region in ("all", e["region"]) and season in ("all", e["season"]))
            n = (len(REGIONS) if region == "all" else 1) * (sum(len(season_days(x)) for x in SEASONS) if season == "all"
                                                            else len(season_days(season)))
            rows.append([region, season, k, n])
    return rows


def read_eligible(path):
    """The committed eligible list, as `eligibility` returns it (x_in as written, 3 decimals)."""
    out = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            out.append({"region": r["region"], "day": dt.date.fromisoformat(r["issue_date"]), "season": r["season"],
                        "x_in": float(r["blend_p50_in"]), "site_max": r["blend_site"], "stratum": r["stratum"]})
    return out


def stratum_of(x):
    return "dry" if x < DRY_IN else ("light" if x < STORM_IN else "storm")


def spaced(day, taken):
    return all(abs((day - t).days) >= MIN_GAP for t in taken)


def draw(pool, quota, taken, rng, seasons=SEASONS):
    """Shuffle `pool` (sorted by date first), take one day per season, then the rest, keeping MIN_GAP to `taken`
    (updated in place). Returns the days taken."""
    pool = sorted(pool, key=lambda e: e["day"])
    rng.shuffle(pool)
    got = []
    for s in seasons:
        for e in pool:
            if len(got) < quota and e["season"] == s and e not in got and spaced(e["day"], taken):
                got.append(e)
                taken.append(e["day"])
                break
    for e in pool:
        if len(got) >= quota:
            break
        if e not in got and spaced(e["day"], taken):
            got.append(e)
            taken.append(e["day"])
    return got


def pick_main(elig, seed=SEED):
    """The main pick. Takes only `eligibility`'s output (Blend and model forecasts): no observation can reach it."""
    rng = random.Random(f"{seed}:main")
    out, short = [], []
    for region in REGIONS:
        taken = []
        for stratum, quota in STRATA:
            got = draw([e for e in elig if e["region"] == region and e["stratum"] == stratum], quota, taken, rng)
            if len(got) < quota:
                short.append(f"{region} {stratum}: {len(got)} of {quota}")
            out += [dict(e, set="main") for e in got]
    return out, short


def load_stakes(path):
    out = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            out.setdefault(r["resort"], {})[dt.date.fromisoformat(r["date"])] = float(r["reported_snow_in"])
    return out


def pick_surprise(elig, main, stakes, seed=SEED):
    """4 per region from eligible days with Blend x < 0.50" and a 6"+ resort report on a morning D+1..D+3."""
    rng = random.Random(f"{seed}:surprise")
    out = []
    for region in REGIONS:
        taken = [e["day"] for e in main if e["region"] == region]
        pool = []
        for e in elig:
            if e["region"] != region or e["x_in"] >= STORM_IN:
                continue
            hits = [(r, e["day"] + k * D1) for k in (1, 2, 3) for r in SURPRISE_RESORTS[region]
                    if stakes.get(r, {}).get(e["day"] + k * D1, 0) >= SURPRISE_BIG]
            if hits:
                pool.append(dict(e, trigger=";".join(f"{r} {m}" for r, m in hits)))
        out += [dict(e, set="surprise") for e in draw(pool, SURPRISE_N, taken, rng)]
    return out


def shares(elig):
    rows = []
    for region in [*REGIONS, "all"]:
        for season in [*SEASONS, "all"]:
            xs = [e for e in elig if region in ("all", e["region"]) and season in ("all", e["season"])]
            for stratum, _ in STRATA:
                k = sum(1 for e in xs if e["stratum"] == stratum)
                rows.append([region, season, stratum, k, len(xs), f"{k / len(xs):.4f}" if xs else ""])
    return rows


# ---------------------------------------------------------------- cases near D
def case_spans(main_dir):
    """{case id: (region, first date, last date)} from each case file's front matter `dates:` line."""
    out = {}
    for f in sorted((pathlib.Path(main_dir) / "cases").glob("*/*.md")):
        m = re.search(r"^dates:\s*(\d{4}-\d{2}-\d{2})\s*to\s*(\d{4}-\d{2}-\d{2})", f.read_text(), re.M)
        if m:
            out[f.stem] = (f.parent.name, dt.date.fromisoformat(m.group(1)), dt.date.fromisoformat(m.group(2)))
    return out


def cases_near(spans, region, day, window=CASE_WINDOW):
    """Cases of the region (case folder = region in lower case) with a date within `window` days of D."""
    return sorted(c for c, (reg, a, b) in spans.items()
                  if reg == region.lower() and a - window * D1 <= day <= b + window * D1)


# ---------------------------------------------------------------- cmd: pick
def write_csv(path, header, rows):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


PICK_COLS = ["replay_id", "set", "region", "issue_date", "season", "stratum", "blend_p50_in", "blend_site",
             "qmd_cycle", "core_cycle", "in_sample", "cases_excluded", "trigger"]


def cmd_eligible(a):
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    models = load_models(rd / "backtest", [s for ss in REGIONS.values() for s in ss])
    elig, why = eligibility(load_blend(rd, "qmd"), models)
    write_csv(out / "eligible.csv", ELIG_COLS, eligible_rows(elig))
    write_csv(out / "eligible_counts.csv", ["region", "season", "eligible_days", "calendar_days"], eligible_counts(elig))
    print(f"eligible region-days: {len(elig)}")
    for (region, reason), k in sorted(why.items()):
        print(f"  not eligible: {region}: {reason}: {k}")
    return elig


def assign_ids(allp, seed=SEED):
    """Replay ids R01.. by a seeded shuffle of both sets together: an id says nothing about set, region or date."""
    order = list(range(len(allp)))
    random.Random(f"{seed}:ids").shuffle(order)
    return [(f"R{n:02d}", allp[i]) for n, i in enumerate(order, 1)]


def cmd_pick(a):
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    ef = out / "eligible.csv"
    if not ef.exists():
        raise SystemExit(f"refused: {ef} is missing. Run `eligible` and commit its output before the draw.")
    elig = read_eligible(ef)
    qmd, core = load_blend(rd, "qmd"), load_blend(rd, "core")
    main, short = pick_main(elig)
    surprise = pick_surprise(elig, main, load_stakes(rd / "stakes" / "resort_days_6in.csv"))
    spans = case_spans(a.main)
    rows = []
    for rid, e in assign_ids(main + surprise):
        near = cases_near(spans, e["region"], e["day"])
        rows.append([rid, e["set"], e["region"], e["day"].isoformat(), e["season"], e["stratum"],
                     f"{e['x_in']:.2f}", e["site_max"], qmd[e["day"]]["cycle"], core.get(e["day"], {}).get("cycle", ""),
                     "yes" if near else "no", ";".join(near), e.get("trigger", "")])
    rows.sort(key=lambda r: r[0])
    write_csv(out / "picks.csv", PICK_COLS, rows)
    write_csv(out / "strata_shares.csv", ["region", "season", "stratum", "eligible_days", "all_eligible_days", "share"],
              shares(elig))
    print(f"eligible region-days: {len(elig)} (from {ef}); main {len(main)}, surprise {len(surprise)}")
    for s in short:
        print(f"  SHORT: {s}")
    return rows


# ---------------------------------------------------------------- AFD
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
ABBR = {"Mon": 0, "Tue": 1, "Tues": 1, "Wed": 2, "Thu": 3, "Thur": 3, "Thurs": 3, "Fri": 4, "Sat": 5, "Sun": 6}
UNIT = r"[ \t]*(?:ft|feet|foot|m\b|meters?|mb|hpa|j/kg|kts?\b|knots|utc|z\b|mst|mdt|mt\b|pst|am\b|pm\b|'|\"|in\b|inch)"
UNIT_AFTER = r"(?!" + UNIT + ")"
UNIT_RE = re.compile(UNIT, re.I)
YEAR = r"(?:19[5-9]\d|20[0-4]\d)"
YEAR_RE = re.compile(r"(?<![\d/.-])" + YEAR + r"(?!\d)" + UNIT_AFTER, re.I)
# A year, or a year with a range after it (2022-2023, 2022-23, 2023/24, en dash too), for scrub_years.
YEAR_SPAN_RE = re.compile(r"(?<![\d/.-])(" + YEAR + r")(?:([-\u2013/])(\d+))?(?!\d)")
# What a range scrubbed only in part leaves behind ("[year]-2023", "[year]/24"): refused by leaks().
YEAR_TAIL_RE = re.compile(r"\[year\][-\u2013/](" + YEAR + r"|\d\d)(?!\d)")
SLASH_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b")
ISO_DATE_RE = re.compile(r"\b(?:19|20)\d\d-(\d\d)-(\d\d)\b")


def weekday_map(issued_local_date, day0, span=7):
    """{weekday index: 'day N'} for the `span` days from the AFD's own local date, numbered from the issue day."""
    return {(issued_local_date + k * D1).weekday(): f"day {(issued_local_date + k * D1 - day0).days}"
            for k in range(span)}


def scrub_afd(text, issued_local_date, day0, batch2=False):
    """Removes the year from an AFD: 4-digit years and year ranges (scrub_years), m/d/yy dates, ISO dates; replaces
    weekday names with '[day N]' (counted from the issue day; a name maps to the next such day from the AFD's own
    date, so a reference to a past weekday reads as a future day) and MST/MDT with MT. batch2=True (packet
    replay-v2, PLAN §7 "Batch 2") first runs scrub_batch2: week-position phrases, weekday abbreviations in date
    headers, equinox and solstice times. Batch 1 (batch2=False) is unchanged."""
    wm = weekday_map(issued_local_date, day0)
    t = scrub_batch2(text) if batch2 else text
    t = ISO_DATE_RE.sub(lambda m: f"{int(m.group(1))}/{int(m.group(2))}", t)
    t = SLASH_DATE_RE.sub(lambda m: f"{m.group(1)}/{m.group(2)}", t)
    t = scrub_years(t)

    def full(m):
        return f"[{wm[[w.lower() for w in WEEKDAYS].index(m.group(1).lower())]}]"
    t = re.sub(r"\b(" + "|".join(WEEKDAYS) + r")(?=\b|'s|s\b)", full, t, flags=re.I)

    def ab(m):
        return f"[{wm[ABBR[m.group(1).title()]]}]"
    t = re.sub(r"\b(Mon|Tues?|Wed|Thu(?:rs?)?|Fri|Sat)\b\.?", ab, t)
    t = re.sub(r"\b(MON|TUES?|WED|THU(?:RS?)?|FRI|SAT)\b\.?", ab, t)
    t = re.sub(r"\b(Sun|SUN)\b\.?(?=\s*(?:night|morning|afternoon|evening|aftn|eve|NIGHT|MORNING|AFTERNOON|EVENING"
               r"|[/-]|\d|\[))", ab, t)
    t = re.sub(r"\b(MST|MDT|CST|CDT|PST|PDT)\b", lambda m: m.group(1)[0] + "T", t)
    return t


def _year_span(m):
    """scrub_years' rule for one YEAR_SPAN_RE match: the text it becomes."""
    whole, sep, tail = m.group(0), m.group(2), m.group(3)
    if tail is not None and tail in (str(int(m.group(1)) + 1), f"{(int(m.group(1)) + 1) % 100:02d}"):
        return "[year]"                                     # 2022-23, 2022-2023: a season, even before "in"
    u = UNIT_RE.match(m.string, m.end())
    yearish = tail is None or re.fullmatch(YEAR, tail) or len(tail) == 2
    if u and not (yearish and u.group(0).strip().lower() == "in"):
        return whole                                        # 2000-4000 feet, 5500-6000ft, 2000 ft: a height
    if yearish:
        return "[year]"                                     # 1998; 2022-2023, 2022-23, 2023/24: scrubbed whole
    return "[year]" + sep + tail                            # a year, then some other number: the year alone


def scrub_years(text):
    """Replaces 4-digit years (1950-2049) with "[year]". A range whose last part is a year or two digits (2022-2023,
    2022-23, 2023/24, with a hyphen, en dash or slash) becomes one "[year]"; a range whose last part is followed by a
    unit (2000-4000 feet, 5500-6000ft, 2000-2030Z) is left whole, both numbers, and a single year followed by a unit
    stays, as before. The bare word "in" after a year-shaped last part (a year, or a range's two-digit tail) is not a
    unit: "since 2023 in Utah", "from 2010-2020 in Denver", "2016-18 in Alta" are scrubbed (leaks() flags them if
    left)."""
    return YEAR_SPAN_RE.sub(_year_span, text)


def leaks(text):
    """Year-like strings left in a text, for the packet check: whatever scrub_years would still change (its own
    exceptions apply), and the tail of a range scrubbed only in part ("[year]-2023")."""
    out = [m.group(0) for m in YEAR_SPAN_RE.finditer(text) if _year_span(m) != m.group(0)]
    return out + [m.group(0) for m in YEAR_TAIL_RE.finditer(text)]


IEM = "https://mesonet.agron.iastate.edu"


def http_get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "storm-chaser replay packet builder"})
            return urllib.request.urlopen(req, timeout=60).read()
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            err = e
            time.sleep(2 ** k)
    raise RuntimeError(f"{url}: {err}")


def cached(cache, name, fetch):
    if cache:
        f = pathlib.Path(cache) / name
        if f.exists():
            return f.read_bytes()
        data = fetch()
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
        return data
    return fetch()


def last_afd(office, day, cache=None, get=http_get):
    """(entered UTC, raw text) of the AFD<office> entered last before 09:30 MT on D, or (None, None)."""
    cut = issue_utc(day)
    best = None
    for u in sorted({(cut - D1).date(), cut.date()}):
        raw = cached(cache, f"afd/list-{office}-{u}.json",
                     lambda: get(f"{IEM}/api/1/nws/afos/list.json?pil=AFD{office}&date={u}"))
        for x in json.loads(raw)["data"]:
            t = dt.datetime.fromisoformat(x["entered"].replace("Z", "+00:00"))
            if t < cut and (best is None or t > best[0]):
                best = (t, x["product_id"])
    if not best:
        return None, None
    raw = cached(cache, f"afd/{best[1]}.txt", lambda: get(f"{IEM}/api/1/nwstext/{best[1]}"))
    return best[0], raw.decode("utf-8", "replace")


# ---------------------------------------------------------------- SNOTEL (before issue only)
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"


def snotel_before(triplets, day, ndays=10, cache=None, get=http_get):
    """{triplet: [(date, new water, swe, depth)]} for the dates D-ndays .. D-1 (never D or later)."""
    a, b = day - ndays * D1 - D1, day - D1
    url = (f"{AWDB}/data?stationTriplets={','.join(triplets)}&elements=PREC,WTEQ,SNWD&duration=DAILY&periodRef=END"
           f"&returnFlags=false&beginDate={a}&endDate={b}")
    raw = cached(cache, f"snotel/{'_'.join(t.split(':')[0] for t in triplets)}-{day}.json", lambda: get(url))
    out = {}
    for st in json.loads(raw):
        vals = {}
        for el in st.get("data", []):
            code = el["stationElement"]["elementCode"]
            for v in el.get("values", []):
                d = dt.date.fromisoformat(v["date"][:10])
                if d < day:
                    vals.setdefault(d, {})[code] = v.get("value")
        rows = []
        for d in sorted(vals):
            if d <= a:
                continue
            p, pp = vals[d].get("PREC"), vals.get(d - D1, {}).get("PREC")
            new = round(max(p - pp, 0), 1) if p is not None and pp is not None else None
            rows.append((d, new, vals[d].get("WTEQ"), vals[d].get("SNWD")))
        out[st["stationTriplet"]] = rows
    return out


# ---------------------------------------------------------------- HRRR (stored runs of D)
def load_hrrr(rd, season, runs):
    """{(run_utc str, point): {lead: (apcp_mm, asnow_mm)}} for the given run labels."""
    out = {}
    f = pathlib.Path(rd) / "hrrr" / f"{season}.csv"
    if not f.exists():
        return out
    with f.open() as fh:
        for r in csv.DictReader(fh):
            if r["run_utc"] in runs:
                out.setdefault((r["run_utc"], r["point"]), {})[int(r["lead_h"])] = (
                    float(r["apcp_mm"]) if r["apcp_mm"] else None, float(r["asnow_mm"]) if r["asnow_mm"] else None)
    return out


HRRR_WINDOWS = {0: [(0, 12), (12, 36), (36, 48)], 12: [(0, 24), (24, 48)]}


def hrrr_window(tot, a, b):
    """Run-total difference T(b) - T(a), T(0) = 0; None if either is missing; small negatives (below the fetch's
    NEG_TOL) read as 0, larger ones refused."""
    ta = (0.0, 0.0) if a == 0 else tot.get(a)
    tb = tot.get(b)
    if not ta or not tb or None in ta or None in tb:
        return None
    w, s = tb[0] - ta[0], tb[1] - ta[1]
    if w < -0.1 or s < -0.5:
        return None
    return max(w, 0.0), max(s, 0.0)


# ---------------------------------------------------------------- packet
def fmt(x, nd=2):
    return "—" if x is None else f"{x:.{nd}f}"


def region_sites(obs_cfg, region):
    by = {s["code"]: s for s in obs_cfg["sites"]}
    out = []
    for code in REGIONS[region]:
        prim = next(r for r in obs_cfg["reports"][code] if r.get("primary"))
        out.append({"code": code, "for": by[code]["for"], "resort": prim["slug"],
                    "measures": YEAR_RE.sub("[year]", prim["measures"].split(". ")[0]),
                    "window": prim["window"], "report_mt": prim.get("report_mt", "not stated"),
                    "office": OFFICE[code], "stations": [{"triplet": t["triplet"], "name": t["name"],
                                                          "elev_ft": t["elev_ft"]} for t in by[code]["stations"]]})
    return out


def L0_LAST(day):
    """The last lead-0 700 hPa hour a packet may show: 12Z on D (PLAN §7)."""
    return z(day, 12)


def published_by(t, cut):
    """True only if a publication time is known and not after `cut`."""
    return t is not None and t <= cut


def bucket_path(kind, day, cyc, lead):
    """(base URL, path) of the NOAA bucket file behind a packet input."""
    if kind in ("qmd", "core"):
        return "https://noaa-nbm-grib2-pds.s3.amazonaws.com", (
            f"blend.{day:%Y%m%d}/{cyc}/{kind}/blend.t{cyc}z.{kind}.f{lead:03d}.co.grib2")
    if kind == "hrrr":
        return "https://noaa-hrrr-bdp-pds.s3.amazonaws.com", f"hrrr.{day:%Y%m%d}/conus/hrrr.t{cyc}z.wrfsfcf{lead:02d}.grib2"
    raise ValueError(kind)


class PubTimes:
    """Last-Modified of NOAA bucket files (HEAD requests), cached in <cache>/lastmod.json. None = not known."""

    def __init__(self, cache=None, head=None):
        self.path = pathlib.Path(cache) / "lastmod.json" if cache else None
        self.known = json.loads(self.path.read_text()) if self.path and self.path.exists() else {}
        self.head = head or self._head

    @staticmethod
    def _head(url):
        for k in range(4):
            try:
                req = urllib.request.Request(url, method="HEAD")
                with urllib.request.urlopen(req, timeout=60) as resp:
                    return resp.headers.get("Last-Modified")
            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    return None
            except (urllib.error.URLError, TimeoutError, OSError):
                pass
            time.sleep(2 ** k)
        return None

    def prefetch(self, keys, threads=16):
        import concurrent.futures as cf
        todo = [k for k in keys if "/".join(bucket_path(*k)) not in self.known]
        with cf.ThreadPoolExecutor(threads) as ex:
            for k, v in zip(todo, ex.map(lambda k: self.head("/".join(bucket_path(*k))), todo)):
                self.known["/".join(bucket_path(*k))] = v
        self.save()

    def save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.known, indent=0, sort_keys=True))

    def __call__(self, kind, day, cyc, lead):
        url = "/".join(bucket_path(kind, day, cyc, lead))
        if url not in self.known:
            self.known[url] = self.head(url)
        v = self.known[url]
        if not v:
            return None
        import email.utils
        return email.utils.parsedate_to_datetime(v).astimezone(UTC)


def build_packet(pick, ctx, v2=False):
    """(markdown, json-able dict) for one pick. ctx holds loaded data and fetch hooks. v2=True builds packet
    replay-v2 (PLAN §7 "Batch 2"): adds the 06z NBM snowfall for mornings D+1..D+3 (ctx["asnow"]) and runs the
    batch 2 AFD scrubs; §8's machine-readable block is NOT in these two files (cmd_packet2 writes it apart, so the
    forecaster's packet never shows the formula). v2=False is batch 1, unchanged."""
    day, region, rid = pick["day"], pick["region"], pick["replay_id"]
    sites = region_sites(ctx["obs"], region)
    codes = [s["code"] for s in sites]
    missing = list(MISSING_ALWAYS2 if v2 else MISSING_ALWAYS)
    L = lambda d: day_label(d, day)  # noqa: E731
    T = lambda t: time_label(t, day)  # noqa: E731
    pj = {"replay_id": rid, "region": region, "issue": T(issue_utc(day)), "inputs": INPUTS_VERSION2 if v2 else INPUTS_VERSION,
          "sites": sites}
    md = [f"# Replay {rid}: {region}, issued {T(issue_utc(day))}",
          "",
          f"You are making the morning brief for {region} as at {T(issue_utc(day))}. The year is hidden: dates are "
          "month and day with the issue day as day 0. Use only this packet, the playbook copy and the cases copy in "
          "your folder. Water in inches; times Mountain wall clock.",
          "", "## Sites and what is scored", ""]
    md += ["| Site | For | Scored stake | Report window | Report time (MT) | NWS office | SNOTEL stations |",
           "|---|---|---|---|---|---|---|"]
    for s in sites:
        md.append(f"| {s['code']} | {s['for']} | {s['resort']}: {s['measures']} | {s['window']} | "
                  f"{s['report_mt']} | {s['office']} | " + "; ".join(f"{t['name']} ({t['elev_ft']} ft)" for t in s['stations']) + " |")

    md += ["", "## Rows to write", "",
           "Per site two rows in `live/forecasts.csv` columns (dates as written here; the scorer maps them back): "
           "lead 1 = report morning day 1, water SNOTEL day 1; lead 2 = report mornings day 2 to day 3 summed, "
           "water SNOTEL days 2 to 3. snow_ml/snow_lo/snow_hi in inches at the scored stake (lo-hi ~10th-90th "
           "percentile), water_ml/lo/hi at the SNOTEL station(s). Plus the region's GO/WATCH/SKIP with best day.", "",
           "```", "replay_id,issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,"
           "snow_from,snow_to"]
    for c in codes:
        md.append(f"{rid},day 0,{c},day 1,day 1,,,,,,replay,,,,day 1,day 1")
        md.append(f"{rid},day 0,{c},day 2,day 3,,,,,,replay,,,,day 2,day 3")
    md += ["```"]

    # NBM qmd
    cut = issue_utc(day)
    pub = ctx["pub"]
    q = ctx["qmd"].get(day)
    cyc = q["cycle"] if q else None
    md += ["", f"## {NBM_NAME}: 24 h water percentiles, run {T(run_start(day, cyc)) if q else '—'}", ""]
    bl = {}
    late = set()
    if not q:
        missing.append("NBM qmd run")
    else:
        md.append("| Site | 24 h ending | p10 | p50 | p90 |")
        md.append("|---|---|---|---|---|")
        r0 = run_start(day, cyc)
        for c in codes:
            for k in range(1, 8):
                for end in (z(day + (k - 1) * D1, 0) + D1, z(day + k * D1, 12)):
                    if end <= r0:
                        continue
                    lead = qmd_lead(r0, end)
                    v = q["vals"].get((c, lead))
                    if not v or None in v:
                        continue
                    if not published_by(pub("qmd", day, cyc, lead), cut):
                        late.add(f"NBM qmd {T(end)} period (bucket file not shown published before issue)")
                        continue
                    md.append(f"| {c} | {T(end)} | {v[0] / MM:.2f} | {v[1] / MM:.2f} | {v[2] / MM:.2f} |")
                    bl.setdefault(c, []).append({"end": T(end), "p10": round(v[0] / MM, 3),
                                                 "p50": round(v[1] / MM, 3), "p90": round(v[2] / MM, 3)})
    pj["nbm_qmd"] = {"run": T(run_start(day, cyc)) if q else None, "periods": bl}

    co = ctx["core"].get(day)
    md += ["", "## NBM 6 h water (deterministic), by report morning (24 h to 5 am MST)", ""]
    cj = {}
    if not co:
        missing.append("NBM core run")
    else:
        r0 = run_start(day, co["cycle"])
        md[-2] += f", run {T(r0)}"
        md += ["| Site | Morning | 5-11 am | 11 am-5 pm | 5-11 pm | 11 pm-5 am | 24 h |", "|---|---|---|---|---|---|---|"]
        for c in codes:
            for k in range(1, 8):
                ends = [z(day + (k - 1) * D1, 18), z(day + k * D1, 0), z(day + k * D1, 6), z(day + k * D1, 12)]
                vals = []
                for e in ends:
                    lead = qmd_lead(r0, e)
                    v = co["vals"].get((c, lead))
                    if v is not None and not published_by(pub("core", day, co["cycle"], lead), cut):
                        late.add(f"NBM core 6 h period ending {T(e)} (bucket file not shown published before issue)")
                        v = None
                    vals.append(v)
                tot = None if None in vals else sum(vals) / MM
                md.append(f"| {c} | {L(day + k * D1)} | " + " | ".join(fmt(None if v is None else v / MM) for v in vals)
                          + f" | {fmt(tot)} |")
                cj.setdefault(c, []).append({"morning": L(day + k * D1), "six_hourly": [None if v is None else round(v / MM, 3) for v in vals]})
    pj["nbm_core"] = cj
    if v2:
        smd, sj, slate = snowfall_section(day, codes, ctx["asnow"], pub, cut)
        md += smd
        pj["nbm_snowfall"] = sj
        late |= slate
    missing += sorted(late)

    # global models
    md += ["", "## Global models: water per report morning (24 h to 5 am MST), at the site's grid point", "",
           "Stitched from Open-Meteo's archive as the backtest does, read under its issue cutoff counted from day 0 "
           "(every hour from a run started by 5 pm MT on day -1). `cutoff` = an hour could only come from a newer "
           "run: left out. `refused` = lead not trusted in the archive.", "",
           "| Site | Model | " + " | ".join(L(day + k * D1) for k in range(1, 7)) + " |",
           "|---|---|" + "---|" * 6]
    mj = {}
    for c in codes:
        for m in (IFS, GEM, GFS):
            cells = []
            for k in range(1, 7):
                if k not in MODEL_LEADS[m] or k in ctx["refused"].get(m, ()):
                    cells.append("refused")
                    mj.setdefault(c, {}).setdefault(bs.MODELS[m]["label"], []).append(None)
                    continue
                r = model_morning(m, ctx["models"][m][c], day, k)
                if r is None or r["approximate"]:
                    cells.append("—" if r is None else "cutoff")
                    missing.append(f"{bs.MODELS[m]['label']} {c} {L(day + k * D1)}"
                                   + ("" if r is None else " (newer than the issue cutoff: left out)"))
                    mj.setdefault(c, {}).setdefault(bs.MODELS[m]["label"], []).append(None)
                else:
                    cells.append(f"{r['mm'] / MM:.2f}")
                    mj.setdefault(c, {}).setdefault(bs.MODELS[m]["label"], []).append({"in": round(r["mm"] / MM, 3)})
            md.append(f"| {c} | {bs.MODELS[m]['label']} | " + " | ".join(cells) + " |")
    pj["models"] = mj

    # HRRR
    season = season_of(day)
    hr = ctx["hrrr"](season, day)
    points = [t["triplet"] for s in sites for t in s["stations"]] + HRRR_RESORT_POINTS[region]
    md += ["", "## HRRR runs of day 0: water and model snow (the model's own) at points", "",
           "| Point | Run | Window | Water | Model snow (in) |", "|---|---|---|---|---|"]
    hj = []
    for cy in (0, 12):
        run = z(day, cy)
        key = f"{day:%Y%m%d}{cy:02d}"
        files = sorted({b_ for _, b_ in HRRR_WINDOWS[cy]} | {a_ for a_, _ in HRRR_WINDOWS[cy] if a_})
        if not all(published_by(pub("hrrr", day, f"{cy:02d}", lead), cut) for lead in files):
            missing.append(f"HRRR {cy:02d}z run of day 0 (not shown published before issue)")
            continue
        got = False
        for p in points:
            tot = hr.get((key, p))
            if not tot:
                continue
            for a_, b_ in HRRR_WINDOWS[cy]:
                w = hrrr_window(tot, a_, b_)
                if w is None:
                    continue
                got = True
                lab = f"{T(run + a_ * H)} to {T(run + b_ * H)}"
                md.append(f"| {p} | {T(run)} | {lab} | {w[0] / MM:.2f} | {w[1] / MM:.1f} |")
                hj.append({"point": p, "run": T(run), "window": lab, "water_in": round(w[0] / MM, 3),
                           "snow_in": round(w[1] / MM, 2)})
        if not got:
            missing.append(f"HRRR {cy:02d}z run of day 0 (not stored)")
    pj["hrrr"] = hj

    # 700 hPa lead 0 (the weather that happened): up to 12Z on D only
    md += ["", "## 700 hPa at the sites (GFS lead-0 analysis, every 3 h, up to 12Z on day 0)", "",
           "| Site | Time | Temp °C | Wind kt | Dir ° |", "|---|---|---|---|---|"]
    start = z(day - 2 * D1, 0)
    lj = {}
    for c in codes:
        l0 = ctx["l0"](c)
        t = start
        n = 0
        while t <= L0_LAST(day):
            v = l0.get(t)
            if v and None not in v:
                md.append(f"| {c} | {T(t)} | {v[0]:.1f} | {v[1]:.0f} | {v[2]:.0f} |")
                lj.setdefault(c, []).append({"t": T(t), "temp_c": v[0], "wind_kt": v[1], "dir": v[2]})
                n += 1
            t += 3 * H
        if not n:
            missing.append(f"700 hPa analysis at {c}")
    pj["l0_700"] = lj

    # SNOTEL
    trip = [t["triplet"] for s in sites for t in s["stations"]]
    sn = ctx["snotel"](trip, day)
    md += ["", "## SNOTEL before issue (daily, value at the end of each date; day -1 is the last)", "",
           "| Station | Date | New water | SWE | Depth (in) |", "|---|---|---|---|---|"]
    names = {t["triplet"]: t["name"] for s in sites for t in s["stations"]}
    sj = {}
    for tr in trip:
        rows = sn.get(tr) or []
        if not rows:
            missing.append(f"SNOTEL {names[tr]}")
        for d_, new, swe, dep in rows:
            assert d_ < day
            md.append(f"| {names[tr]} | {L(d_)} | {fmt(new, 1)} | {fmt(swe, 1)} | {fmt(dep, 0)} |")
            sj.setdefault(names[tr], []).append({"date": L(d_), "new_water": new, "swe": swe, "depth": dep})
    pj["snotel"] = sj

    # AFD
    aj = []
    for off in sorted({s["office"] for s in sites}):
        t, raw = ctx["afd"](off, day)
        md += ["", f"## NWS {off} area forecast discussion"]
        if raw is None:
            missing.append(f"NWS AFD {off}")
            md.append("(not found)")
            continue
        text = scrub_afd(raw, t.astimezone(MT).date(), day, batch2=v2)
        md += [f"Entered {T(t)}. Years removed; weekday names replaced by [day N] counted from day 0 (a name is "
               "read as the next such day from the AFD's own date).", "", "```", text.strip(), "```"]
        aj.append({"office": off, "entered": T(t), "text": text.strip()})
    pj["afd"] = aj

    pj["cases_excluded_n"] = len(pick["cases_excluded"])  # the ids carry years: they stay in picks.csv
    md += ["", "## Cases", "", "Your cases copy leaves out " + (f"{len(pick['cases_excluded'])} case(s) of this region "
           f"within {CASE_WINDOW} days of day 0." if pick["cases_excluded"] else f"nothing (no case of this region "
           f"within {CASE_WINDOW} days of day 0).")]
    md += ["", "## Not in this packet", ""] + [f"- {m}" for m in missing]
    pj["missing"] = missing
    text = "\n".join(md) + "\n"
    return text, pj


def check_packet(md, pj, day):
    """Refuses a packet showing the year (the issue season's years, any ISO date, a year-like string), saying "Blend"
    in its own text, or naming a set or stratum."""
    js = json.dumps(pj)
    bad = []
    y0 = day.year
    for s in (md, js):
        for y in {y0 - 1, y0, y0 + 1}:
            for m in re.finditer(rf"(?<!\d){y}(?!\d)", s):
                ctx = s[m.end():m.end() + 8].lower()
                if not re.match(r"[ \t]*(ft|feet|m\b|mb|kt)", ctx):
                    bad.append(str(y))
        if re.search(r"\b(19|20)\d\d-\d\d-\d\d", s):
            bad.append("iso date")
    for s in (md, js):
        if leaks(s):
            bad.append("year-like: " + ",".join(sorted(set(leaks(s)))))
    own = re.sub(r"```.*?```", "", md, flags=re.S)          # our own text: the rows template and AFDs removed
    if "Blend" in own.replace(NBM_NAME, ""):
        bad.append('"Blend" in packet text (say NBM)')
    if set(pj) & {"set", "stratum", "trigger", "blend_p50_in"} or re.search(r"(?i)\b(surprise|stratum|strata)\b", own):
        bad.append("set or stratum shown")
    return sorted(set(bad))


def read_picks(path):
    out = []
    with open(path) as fh:
        for r in csv.DictReader(fh):
            r["day"] = dt.date.fromisoformat(r["issue_date"])
            r["cases_excluded"] = [c for c in r["cases_excluded"].split(";") if c]
            out.append(r)
    return out


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def cmd_packet(a):
    out = pathlib.Path(a.out)
    picks = read_picks(out / "picks.csv")
    ctx = packet_ctx(a, picks)
    pdir = out / "packets"
    pdir.mkdir(parents=True, exist_ok=True)
    manifest = {"code": f"research/replay-code {a.code or '?'} (pipeline/replay.py)", "inputs": INPUTS_VERSION,
                "seed": SEED, "packets": {}}
    for p in picks:
        md, pj = build_packet(p, ctx)
        bad = check_packet(md, pj, p["day"])
        if bad:
            raise SystemExit(f"{p['replay_id']}: packet refused ({bad}); not written")
        (pdir / f"{p['replay_id']}.md").write_text(md)
        (pdir / f"{p['replay_id']}.json").write_text(json.dumps(pj, indent=1, ensure_ascii=False) + "\n")
        manifest["packets"][p["replay_id"]] = {
            "md_sha256": sha256(pdir / f"{p['replay_id']}.md"), "json_sha256": sha256(pdir / f"{p['replay_id']}.json"),
            "missing": [m for m in pj["missing"] if m not in MISSING_ALWAYS]}
        print(f"{p['replay_id']}: {len(md)} chars; missing beyond the fixed list: "
              f"{manifest['packets'][p['replay_id']]['missing'] or 'none'}", flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")


# ---------------------------------------------------------------- cmd: cases
def cmd_cases(a):
    """Copies cases/ (and INDEX.md without the excluded cases' rows) for one packet's forecaster folder."""
    ex = set(next(p for p in read_picks(a.picks) if p["replay_id"] == a.replay_id)["cases_excluded"])
    src, dst = pathlib.Path(a.main) / "cases", pathlib.Path(a.out) / "cases"
    for f in sorted(src.rglob("*.md")):
        if f.stem in ex:
            continue
        t = f.read_text()
        if f.name == "INDEX.md":
            t = "\n".join(line for line in t.splitlines() if not any(line.startswith(f"| {c} ") for c in ex)) + "\n"
        (dst / f.relative_to(src)).parent.mkdir(parents=True, exist_ok=True)
        (dst / f.relative_to(src)).write_text(t)
    print(f"cases copied to {dst}, {len(ex)} excluded")


# ---------------------------------------------------------------- cmd: baseline (NBM snow and water)
BASE_COLS = ["replay_id", "region", "issue_date", "site", "kind", "date", "nbm_run", "periods", "valid_start_utc",
             "valid_end_utc", "offset_h", "asnow_in", "qmd_p10_in", "qmd_p50_in", "qmd_p90_in"]
LEFT_COLS = ["replay_id", "region", "issue_date", "site", "date", "reason"]
NO_CLOCK = "no confirmed report clock (obs.json has no report_mt)"
# PLAN §7: a site with no CONFIRMED report clock has no snow baseline row. obs.json gives Copper a report_mt (05:00,
# from Aybars) but says it is "not confirmed at the resort", so report_mt alone does not meet the rule.
CLOCK_UNCONFIRMED = {"CO070"}
UNCONFIRMED = "report clock not confirmed at the resort (obs.json confidence)"
OFF_HOUR = "the run's snowfall periods do not start and end on the report hour"
NO_RECORD = "ASNOW record missing in the 06z run"
HOURLY_TO = 36      # the 06z core run's 1 h ASNOW periods end at f001..f036 (.idx, checked Jan 2025)
SIX_EVERY = 6       # its 6 h ASNOW periods end every 6 h from the run (00/06/12/18Z for a 06z run)


def report_end_utc(report_mt, m):
    """UTC end of report morning M at a stake, or None when obs.json states no report clock. report_mt 'HH:MM'
    (Mountain local) or 'HH:MM MST' (standard time all year)."""
    if not report_mt:
        return None
    hh, mm = (int(x) for x in report_mt.split()[0].split(":"))
    tz = dt.timezone(dt.timedelta(hours=-7)) if report_mt.endswith("MST") else MT
    return dt.datetime(m.year, m.month, m.day, hh, mm, tzinfo=tz).astimezone(UTC)


def run_periods(hourly_to=HOURLY_TO, six=SIX_EVERY, last=264):
    """{(start lead, end lead)} of the deterministic ASNOW periods a 06z core run holds."""
    return {(h - 1, h) for h in range(1, hourly_to + 1)} | {(h - six, h) for h in range(six, last + 1, six)}


def tile(a, b, periods):
    """The run's periods that exactly cover leads a..b (6 h ones where they fit, 1 h otherwise), or None when the
    window's start or end does not fall on a period boundary the run can reach."""
    if a < 0 or b <= a:
        return None
    out, t = [], a
    while t < b:
        if t + 6 <= b and (t, t + 6) in periods:
            out.append((t, t + 6))
            t += 6
        elif (t, t + 1) in periods:
            out.append((t, t + 1))
            t += 1
        else:
            return None
    return out


def snow_window(day, cyc, report_mt, m, site=None):
    """(periods, reason) for report morning M of a stake from the run `cyc`z of D. reason None = kept."""
    if site in CLOCK_UNCONFIRMED:
        return None, UNCONFIRMED
    end = report_end_utc(report_mt, m)
    if end is None:
        return None, NO_CLOCK
    r0 = run_start(day, cyc)
    if end.minute or (end - r0).total_seconds() % 3600:
        return None, OFF_HOUR
    b = int((end - r0).total_seconds() // 3600)
    ps = tile(b - 24, b, run_periods())
    return (ps, None) if ps else (None, OFF_HOUR)


def asnow_record(recs, a, b):
    """The deterministic ASNOW record for leads a-b in a core file's .idx (ftime 'a-b hour acc fcst', no label;
    percentile and probability records skipped), or None. Raises if it is listed twice."""
    got = [r for r in recs if r["var"] == "ASNOW" and r["level"] == "surface" and r["extra"] == ""
           and r["ftime"] == f"{a}-{b} hour acc fcst"]
    if len(got) > 1:
        raise ValueError(f"ASNOW {a}-{b} h listed twice")
    return got[0] if got else None


def decode_asnow(msg, run, a, b, grid):
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    got = (g.analDate, g["stepUnits"], g["startStep"], g["endStep"])
    if got != (run, 1, a, b):
        raise ValueError(f"message is {got}, wanted {run} {a}-{b} h")
    # GRIB2 0/1/29 is "total snowfall" in metres (WMO table 4.2); pygrib's tables print its units as "unknown"
    if (g["discipline"], g["parameterCategory"], g["parameterNumber"]) != (0, 1, 29):
        raise ValueError(f"parameter {g['discipline']}/{g['parameterCategory']}/{g['parameterNumber']} is not 0/1/29")
    if g["productDefinitionTemplateNumber"] != 8:
        raise ValueError("expected a plain accumulated forecast (template 4.8)")
    pts = grid.locate(g)
    v = g.values
    return {c: (None if np.ma.is_masked(v[p["ij"]]) else float(v[p["ij"]])) for c, p in pts.items()}


def water_rows(pick, q, site):
    """NBM water rows for SNOTEL days D+1..D+3 from the stored 06z qmd run: [(date, lead, offset_h, (p10, p50, p90))]."""
    day = pick["day"]
    out = []
    for k in (1, 2, 3):
        s_ = day + k * D1
        lead, off = snotel_day_lead(q["cycle"], day, s_)
        out.append((s_, lead, off, q["vals"].get((site, lead))))
    return out


def cmd_baseline(a):
    import blend_archive_fetch as baf
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    picks = read_picks(out / "picks.csv")
    obs_cfg = json.loads((pathlib.Path(a.main) / "pipeline" / "obs.json").read_text())
    flow_sites = json.loads((pathlib.Path(a.main) / "pipeline" / "flow.json").read_text())["sites"]
    qmd = load_blend(rd, "qmd")
    client, grid = baf.Client(threads=4), baf.Grid(flow_sites)
    rows, left = [], []
    for p in picks:
        day, cyc = p["day"], QMD_CYCLE
        run = dt.datetime(day.year, day.month, day.day, int(cyc))
        q = qmd[day]
        if q["cycle"] != QMD_CYCLE:
            raise SystemExit(f"{p['replay_id']}: stored qmd run is {q['cycle']}z, not {QMD_CYCLE}z")
        plan = {}
        for site in REGIONS[p["region"]]:
            prim = next(r for r in obs_cfg["reports"][site] if r.get("primary"))
            for k in (1, 2, 3):
                m = day + k * D1
                ps, why = snow_window(day, cyc, prim.get("report_mt"), m, site)
                if why:
                    left.append([p["replay_id"], p["region"], p["issue_date"], site, m.isoformat(), why])
                else:
                    plan[(site, m)] = ps
        idx, vals = {}, {}
        for pa, pb in sorted({x for ps in plan.values() for x in ps}):
            path = baf.file_path(day, cyc, "core", pb)
            if pb not in idx:
                try:
                    idx[pb] = baf.parse_idx(client.get(path + ".idx").decode())
                except baf.NotFound:
                    idx[pb] = []
            rec = asnow_record(idx[pb], pa, pb)
            if rec is not None:
                vals[(pa, pb)] = decode_asnow(client.get(path, rec["offset"], rec["end"]), run, pa, pb, grid)
        r0 = run_start(day, cyc)
        for (site, m), ps in sorted(plan.items()):
            got = [vals.get(x, {}).get(site) for x in ps]
            if None in got:
                left.append([p["replay_id"], p["region"], p["issue_date"], site, m.isoformat(), NO_RECORD])
                continue
            rows.append([p["replay_id"], p["region"], p["issue_date"], site, "snow_morning", m.isoformat(),
                         f"{day:%Y%m%d}{cyc}z core", "+".join(f"f{x:03d}-f{y:03d}" for x, y in ps),
                         (r0 + ps[0][0] * H).strftime("%Y-%m-%dT%HZ"), (r0 + ps[-1][1] * H).strftime("%Y-%m-%dT%HZ"),
                         0, f"{sum(got) * 39.3701:.2f}", "", "", ""])
        for site in REGIONS[p["region"]]:
            for s_, lead, off, v in water_rows(p, q, site):
                e = r0 + lead * H
                v = v if v and None not in v else (None, None, None)
                rows.append([p["replay_id"], p["region"], p["issue_date"], site, "snotel_day", s_.isoformat(),
                             f"{day:%Y%m%d}{q['cycle']}z qmd", f"f{lead - 24:03d}-f{lead:03d}",
                             (e - 24 * H).strftime("%Y-%m-%dT%HZ"), e.strftime("%Y-%m-%dT%HZ"), off, "",
                             *["" if x is None else f"{x / MM:.3f}" for x in v]])
        print(f"{p['replay_id']}: {day} {cyc}z: {sum(1 for r in rows if r[0] == p['replay_id'] and r[4] == 'snow_morning')} "
              f"snow rows ({client.requests} requests, {client.bytes / 1e6:.0f} MB)", flush=True)
    rows.sort(key=lambda r: (r[0], r[4], r[3], r[5]))
    write_csv(out / "baseline.csv", BASE_COLS, rows)
    write_csv(out / "baseline_left_out.csv", LEFT_COLS, left)
    kept = sum(1 for r in rows if r[4] == "snow_morning")
    print(f"NBM snow rows kept {kept}; left out {len(left)}:")
    for why in sorted({x[-1] for x in left}):
        print(f"  {why}: {sum(1 for x in left if x[-1] == why)}")


# ---------------------------------------------------------------- scoring
# ======== RESORT RECORD MAPPING: SET BEFORE SCORING (the real files are private and were not seen) ========
# The reader takes one row per resort per report morning. Keys are what the scorer needs; values are the column names
# in each file. "status" may be None: then a row with a number counts as reported and a blank as missing.
# RESORT_COLUMNS_BY_FILE holds the two real private files (Colorado and WY/UT); a None anywhere in an entry makes
# `score` refuse that file until the mapping is set. Any other file name (the test fixture) uses RESORT_COLUMNS.
RESORT_COLUMNS = {"resort": "resort", "date": "date", "snow": "snow_in", "status": "status"}
RESORT_COLUMNS_BY_FILE = {
    "resort_daily_snow.csv": {"resort": "resort", "date": "date", "snow": "snow_in", "status": "estimated", "ok": {"no"}},
    "resort_daily_snow_wy_ut.csv": {"resort": "resort", "date": "date", "snow": "snow_in", "status": "estimated",
                                    "ok": {"no"}},  # estimated=no is a resort report; yes/unknown: unscorable
}
RESORT_STATUS_OK = {"reported"}        # status values that count as a verified report (anything else: unscorable)
# The name each site's scored stake has in the resort record (obs.json "reports" primary entry): SET/CHECK ME.
# The private record holds resort headlines only: Jackson Hole and Steamboat are the headline, not the live
# scorer's Rendezvous Bowl and summit stakes (a stated deviation of the replay).
RESORT_NAME = {"CLN": "Alta", "JHRV": "Jackson Hole", "GTFM": "Grand Targhee",
               "STORM": "Steamboat", "CABTP": "Winter Park", "SCEC2": "Arapahoe Basin",
               "CO070": "Copper Mountain", "SMASS": "Aspen Snowmass"}
# ======== end of mapping ========
LEAK_YEAR_COL = "recognized"                  # leak check: the session named the year (yes/no)
LEAK_GUESS_COL = "leak_guess_within_20pct"    # leak check: its D+1..D+3 snow guess within 20% (description only)

try:  # PR 51's definitions, when merged (score_forecasts.py "Slices")
    from score_forecasts import (SLICE_BIG, SLICE_WET, SLICE_HUGE, SLICE_LEADS, SLICE_THIN, READING_ROWS,  # noqa: E402
                                 READING_STORMS, SLICE_REGION, lead_slice)
    SLICES_FROM = "score_forecasts.py"
except ImportError:  # mirror of PR 51 at scorecard/slices bbbe98b; test_replay.py compares when both exist
    SLICE_BIG = 6.0                     # the 6"+ slice (ROADMAP §1 Tier 3 bar)
    SLICE_WET = 3.0                     # the 3"+ slice, and a storm morning (was 1")
    SLICE_HUGE = 12.0                   # the 12"+ slice: description only, never graded
    SLICE_LEADS = (("lead 1", 1, 1), ("lead 2-3", 2, 3), ("lead 4-7", 4, 7))
    SLICE_THIN, READING_ROWS, READING_STORMS = 20, 30, 30
    SLICE_REGION = dict(bs.REGION)
    SLICES_FROM = "mirror of PR 51 (scorecard/slices bbbe98b)"

    def lead_slice(lead):
        for name, a_, b_ in SLICE_LEADS:
            if a_ <= lead <= b_:
                return name
        return None


def in_amount_slice(x, t):
    """PR 51: forecast snow_ml or reported snow over the row's mornings at t inches or more."""
    return (x["snow_ml"] is not None and x["snow_ml"] >= t) or x["obs_snow"] >= t


def storm_ids(rows):
    """PR 51 storm_ids: per region, runs of consecutive report mornings holding a 3"+ (SLICE_WET) row; rows under it
    both ways get none. Keys: x['key']."""
    wet = {}
    for x in rows:
        if in_amount_slice(x, SLICE_WET):
            reg = SLICE_REGION.get(x["site"], x["site"])
            for n in range((x["snow_to"] - x["snow_from"]).days + 1):
                wet.setdefault(reg, set()).add(x["snow_from"] + n * D1)
    start = {}
    for reg, days in wet.items():
        for day in sorted(days):
            start[(reg, day)] = start[(reg, day - D1)] if day - D1 in days else day
    return {x["key"]: (SLICE_REGION.get(x["site"], x["site"]), start[(SLICE_REGION.get(x["site"], x["site"]), x["snow_from"])])
            for x in rows if in_amount_slice(x, SLICE_WET)}


def per_storm(xs, unit, test):
    """Description only, no test (PLAN §7): (storms where most rows say yes, most say no, split) and (rows yes, no).
    test(x) -> True/False/None (None: the row says nothing)."""
    by = {}
    for x in xs:
        v = test(x)
        if v is not None:
            by.setdefault(unit[x["key"]], []).append(v)
    yes = sum(1 for vs in by.values() if sum(vs) * 2 > len(vs))
    no = sum(1 for vs in by.values() if sum(vs) * 2 < len(vs))
    rows_yes = sum(sum(vs) for vs in by.values())
    rows_n = sum(len(vs) for vs in by.values())
    return (yes, no, len(by) - yes - no), (rows_yes, rows_n - rows_yes)


def status(n, storms):
    if n < SLICE_THIN:
        return "thin: counts only"
    return "reading size (still a description in this batch)" if n >= READING_ROWS and storms >= READING_STORMS \
        else "description"


def resolve_day(v, day0):
    v = (v or "").strip()
    m = re.fullmatch(r"day\s*(-?\d+)", v)
    return day0 + int(m.group(1)) * D1 if m else dt.date.fromisoformat(v)


def nnum(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) and v >= 0 else None


def resort_columns(path):
    cols = RESORT_COLUMNS_BY_FILE.get(pathlib.Path(path).name, RESORT_COLUMNS)
    if any(cols.get(k) is None for k in ("resort", "date", "snow")) or "status" not in cols:
        raise SystemExit(f"refused: set RESORT_COLUMNS_BY_FILE[{pathlib.Path(path).name!r}] in replay.py to the "
                         "file's real header before scoring")
    return cols


def read_resort(paths, cols=None, ok=None):
    ok = ok or RESORT_STATUS_OK
    out = {}
    for p in paths:
        c = cols or resort_columns(p)
        okp = c.get("ok", ok)
        with open(p) as fh:
            for r in csv.DictReader(fh):
                st = r.get(c["status"], "").strip().lower() if c.get("status") else None
                v = nnum(r.get(c["snow"]))
                good = v is not None and (st is None or st in okp)
                out[(r[c["resort"]].strip(), dt.date.fromisoformat(r[c["date"]].strip()))] = v if good else None
    return out


def snotel_new_water(path):
    acc = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["prec"] != "":
                acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"])
    return {t: bs.snotel_water(a) for t, a in acc.items()}


def yesno(v):
    return (v or "").strip().lower() == "yes"


def tri(v):
    """yes -> True, no -> False, anything else (a missing column, a blank) -> None: not joined, never "no"."""
    return {"yes": True, "no": False}.get((v or "").strip().lower())


def confirmed_clock_only(base):
    """(baseline rows without the snow rows of CLOCK_UNCONFIRMED sites, how many were dropped). PLAN §7: no snow
    baseline row for a site with no confirmed report clock, whatever the baseline file holds."""
    keep = [b for b in base if not (b["kind"] == "snow_morning" and b["site"] in CLOCK_UNCONFIRMED)]
    return keep, len(base) - len(keep)


def contiguous(bw):
    """True when each baseline period starts where the one before ends (valid_start_utc / valid_end_utc)."""
    return all(a.get("valid_end_utc") and a.get("valid_end_utc") == b.get("valid_start_utc") for a, b in zip(bw, bw[1:]))


def read_leak(path):
    """{replay_id: row} from the leak check's file (replay_id, recognized, leak_guess_within_20pct)."""
    return {r["replay_id"]: r for r in read_dicts(path)}


def score_rows(rows, picks, base, resort, water, obs_cfg, leak=None):
    """Scores replay rows. Returns (per-row dicts (exact numbers: private), NBM single-day water ranges beside
    SNOTEL for D+1..D+3 (private))."""
    pk = {p["replay_id"]: p for p in picks}
    leak = leak or {}
    base, _ = confirmed_clock_only(base)
    stations = {s["code"]: [t["triplet"] for t in s["stations"]] for s in obs_cfg["sites"]}
    bmorn = {(b["replay_id"], b["site"], b["date"]): b for b in base if b["kind"] == "snow_morning"}
    bday = {(b["replay_id"], b["site"], b["date"]): b for b in base if b["kind"] == "snotel_day"}

    def obs_day(site, dd):
        v = [water.get(t, {}).get(dd) for t in stations[site]]
        return None if None in v else sum(v) / len(v)

    out = []
    for i, r in enumerate(rows):
        p = pk[r["replay_id"]]
        d0 = p["day"]
        lk = leak.get(r["replay_id"], r)        # the leak file wins; else the rows file's own columns, if any
        x = {"key": i, "replay_id": r["replay_id"], "site": r["site"], "set": p["set"], "season": p["season"],
             "stratum": p["stratum"], "region": p["region"], "recognized": tri(lk.get(LEAK_YEAR_COL)),
             "leak_guess": (lk.get(LEAK_GUESS_COL) or "").strip().lower(),
             "in_sample": yesno(r.get("in_sample") or p["in_sample"]), "method": r.get("method", ""),
             "snow_ml": nnum(r.get("snow_ml")), "snow_lo": nnum(r.get("snow_lo")), "snow_hi": nnum(r.get("snow_hi")),
             "reason": ""}
        x["snow_from"], x["snow_to"] = resolve_day(r["snow_from"], d0), resolve_day(r["snow_to"], d0)
        x["start"], x["end"] = resolve_day(r["start"], d0), resolve_day(r["end"], d0)
        x["lead"] = (x["snow_from"] - d0).days
        mornings = [x["snow_from"] + n * D1 for n in range((x["snow_to"] - x["snow_from"]).days + 1)]
        x["single_morning"] = len(mornings) == 1
        obs = [resort.get((RESORT_NAME[r["site"]], m)) for m in mornings]
        ranged = None not in (x["snow_ml"], x["snow_lo"], x["snow_hi"]) and x["snow_lo"] <= x["snow_hi"]
        x["counted"] = ranged and None not in obs
        if not ranged:
            x["reason"] = "no snow range"
        elif None in obs:
            x["reason"] = "a morning not reported"
        x["obs_snow"] = sum(obs) if x["counted"] else None
        bs_ = [bmorn.get((r["replay_id"], r["site"], m.isoformat())) for m in mornings]
        x["blend_snow"] = None if None in bs_ else sum(float(b["asnow_in"]) for b in bs_)
        if x["counted"]:
            o = x["obs_snow"]
            x["hit"] = x["snow_lo"] <= o <= x["snow_hi"]
            x["err"] = x["snow_ml"] - o
            x["blend_err"] = None if x["blend_snow"] is None else x["blend_snow"] - o
            x["closer"] = None if x["blend_err"] is None or abs(x["err"]) == abs(x["blend_err"]) else abs(x["err"]) < abs(x["blend_err"])
        # water: lead-2 = the two p50s added, no NBM range; a single day gets the NBM's p10-p90 beside ours
        wml, wlo, whi = nnum(r.get("water_ml")), nnum(r.get("water_lo")), nnum(r.get("water_hi"))
        days = [x["start"] + n * D1 for n in range((x["end"] - x["start"]).days + 1)]
        per = [obs_day(r["site"], dd) for dd in days]
        x["obs_water"] = None if None in per else sum(per)
        bw = [bday.get((r["replay_id"], r["site"], dd.isoformat())) for dd in days]
        x["blend_water"] = None if None in bw or any(b["qmd_p50_in"] == "" for b in bw) else sum(float(b["qmd_p50_in"]) for b in bw)
        # a two-day sum of periods with a hole between them is not the NBM's water for those two days: left out
        x["blend_water_gap"] = x["blend_water"] is not None and not contiguous(bw)
        if x["blend_water_gap"]:
            x["blend_water"] = None
        brange = (float(bw[0]["qmd_p10_in"]), float(bw[0]["qmd_p90_in"])) if (
            len(days) == 1 and bw[0] and bw[0]["qmd_p10_in"] != "" and bw[0]["qmd_p90_in"] != "") else None
        x["water_counted"] = None not in (wml, wlo, whi, x["obs_water"]) and wlo <= whi
        if x["water_counted"]:
            ow = x["obs_water"]
            x["water_hit"] = wlo <= ow <= whi
            x["water_err"] = wml - ow
            x["blend_water_hit"] = None if brange is None else brange[0] <= ow <= brange[1]
            x["blend_water_err"] = None if x["blend_water"] is None else x["blend_water"] - ow
        out.append(x)
    days_out = []
    rec = {}
    for x in out:   # a replay is recognized if any of its rows says so; not joined (None) unless every row is joined
        v = rec.get(x["replay_id"], False)
        rec[x["replay_id"]] = True if True in (v, x["recognized"]) else (None if None in (v, x["recognized"]) else False)
    for (rid, site, date), b in sorted(bday.items()):
        if rid not in pk or b["qmd_p10_in"] == "" or b["qmd_p90_in"] == "":
            continue
        dd = dt.date.fromisoformat(date)
        ow = obs_day(site, dd)
        if ow is None:
            continue
        days_out.append({"replay_id": rid, "site": site, "set": pk[rid]["set"], "day": (dd - pk[rid]["day"]).days,
                         "recognized": rec.get(rid), "in_sample": yesno(pk[rid]["in_sample"]),
                         "hit": float(b["qmd_p10_in"]) <= ow <= float(b["qmd_p90_in"])})
    return out, days_out


def membership(x, t):
    f = x["snow_ml"] is not None and x["snow_ml"] >= t
    o = x["obs_snow"] is not None and x["obs_snow"] >= t
    return "both" if f and o else "forecast_only" if f else "reported_only" if o else ""


PUBLIC_COLS = ["replay_id", "site", "lead", "set", "stratum", "season", "recognized", "leak_guess_within_20pct",
               "in_sample", "counted", "unscorable_reason", "snow_hit", "slice_6in", "slice_3in", "slice_12in",
               "membership_6in", "membership_3in", "membership_12in", "lead_slice", "closer_than_nbm",
               "obs_snow_single_morning_6in_plus", "water_hit", "nbm_water_hit_single_day"]
PRIVATE_COLS = ["replay_id", "site", "lead", "set", "stratum", "season", "snow_from", "snow_to", "snow_ml", "snow_lo",
                "snow_hi", "obs_snow", "blend_snow", "err", "blend_err", "hit", "closer", "start", "end",
                "obs_water", "blend_water", "water_err", "blend_water_err", "water_hit", "blend_water_hit", "reason"]


def yn(v):
    return "" if v is None else ("yes" if v else "no")


def public_obs(x, stakes=None):
    """The observed amount a public row may carry: a single report morning of 6"+ that the public stakes file
    ({resort: {date: inches}}, load_stakes) holds for the same resort and morning with the same amount; never a
    sum. No stakes file, or no exact match: blank (being 6"+ in the private record is not proof it is public)."""
    if not (stakes and x["counted"] and x["single_morning"] and x["obs_snow"] >= SLICE_BIG):
        return ""
    pub = stakes.get(RESORT_NAME[x["site"]], {}).get(x["snow_from"])
    return f"{x['obs_snow']:g}" if pub is not None and pub == x["obs_snow"] else ""


def public_row(x, stakes=None):
    c = x["counted"]
    return [x["replay_id"], x["site"], x["lead"], x["set"], x["stratum"], x["season"], yn(x["recognized"]),
            x["leak_guess"], yn(x["in_sample"]), yn(c), x["reason"], yn(x.get("hit")) if c else "",
            *[yn(in_amount_slice(x, t)) if c else "" for t in (SLICE_BIG, SLICE_WET, SLICE_HUGE)],
            *[membership(x, t) if c else "" for t in (SLICE_BIG, SLICE_WET, SLICE_HUGE)],
            (lead_slice(x["lead"]) or "") if c else "",
            ("tie" if x.get("closer") is None and x.get("blend_err") is not None else yn(x.get("closer"))) if c else "",
            public_obs(x, stakes),
            yn(x.get("water_hit")) if x["water_counted"] else "", yn(x.get("blend_water_hit")) if x["water_counted"] else ""]


def private_row(x):
    g = lambda k: "" if x.get(k) is None else (yn(x[k]) if isinstance(x[k], bool) else  # noqa: E731
                                                (f"{x[k]:.3f}" if isinstance(x[k], float) else str(x[k])))
    return [g(k) for k in PRIVATE_COLS[:-1]] + [x["reason"]]


def inside_repo(path):
    p = pathlib.Path(path).resolve()
    for q in [p, *p.parents]:
        if (q / ".git").exists():
            return True
    return p.is_relative_to(HERE.parent)


def slice_block(title, xs, unit, graded=True):
    """One summary block for a slice: counts and status; from SLICE_THIN rows, statistics as a description; the 12"+
    slice (graded=False) gets rows, storms and membership only. No test: PLAN §7."""
    n = len(xs)
    k = len({unit[x["key"]] for x in xs})
    if not graded:
        ms = [membership(x, SLICE_HUGE) for x in xs]
        return [f"### {title}", f"Rows {n}, independent storms/replays {k}, status: description only (never graded). "
                f"Membership: both {ms.count('both')}, forecast only {ms.count('forecast_only')}, reported only "
                f"{ms.count('reported_only')}."]
    st_ = status(n, k)
    out = [f"### {title}", f"Rows {n}, independent storms/replays {k}, status: {st_}."]
    if n < SLICE_THIN:
        return out
    hits = sum(x["hit"] for x in xs)
    out.append(f"- Range hit {hits}/{n} = {100 * hits / n:.0f}% (stated ~80%); bias {sum(x['err'] for x in xs) / n:+.1f}\"; "
               f"mean abs err {sum(abs(x['err']) for x in xs) / n:.1f}\".")
    for t in (SLICE_BIG, SLICE_HUGE, SLICE_WET):
        ms = [membership(x, t) for x in xs]
        out.append(f"- {t:g}\"+ membership: both {ms.count('both')}, forecast only {ms.count('forecast_only')}, "
                   f"reported only {ms.count('reported_only')}.")
    (y, no, split), (ry, rn) = per_storm(xs, unit, lambda x: x.get("closer"))
    pr = [x for x in xs if x.get("blend_err") is not None]
    if pr:
        out.append(f"- Closer than the NBM (paired rows {len(pr)}; ties say nothing): storms where most rows were closer "
                   f"{y}, not {no}, split {split}; rows closer {ry}, not {rn}. Our mean abs err "
                   f"{sum(abs(x['err']) for x in pr) / len(pr):.1f}\" vs NBM {sum(abs(x['blend_err']) for x in pr) / len(pr):.1f}\". "
                   "A description: no test is run on this batch.")
    return out


def reweighted(xs, shares_rows):
    """Range hit reweighted to the eligible issue days (a description). The draw is stratified per region, and a
    replay has one to five sites, so: rows are averaged within a replay, replays within a region x stratum cell,
    and cells are weighted by their eligible region-days (strata_shares.csv, season "all"). Pooling rows first
    would let a five-site Colorado issue outweigh a one-site Utah one."""
    w = {(r["region"], r["stratum"]): float(r["eligible_days"]) for r in shares_rows
         if r["region"] != "all" and r["season"] == "all" and r.get("eligible_days") not in (None, "")}
    by = {}
    for x in xs:
        by.setdefault((x["region"], x["stratum"]), {}).setdefault(x["replay_id"], []).append(x["hit"])
    parts = {c: (sum(sum(v) / len(v) for v in reps.values()) / len(reps), w[c], len(reps))
             for c, reps in by.items() if w.get(c)}
    tw = sum(v[1] for v in parts.values())
    if not tw:
        return "no rows"
    rate = sum(r * ww for r, ww, _ in parts.values()) / tw
    absent = sorted(f"{c[0]} {c[1]}" for c in w if c not in parts)
    return (f"{100 * rate:.0f}% over {len(parts)} of {len(w)} region x stratum cells (cell: mean of its replays' own "
            "hit rates x eligible region-days: "
            + ", ".join(f"{c[0]} {c[1]} {100 * r:.0f}% of {n} replays x {ww:g}" for c, (r, ww, n) in sorted(parts.items()))
            + (f"; no counted replay in: {', '.join(absent)}" if absent else "") + ")")


def water_lines(ws, ds):
    """The water block for one sample: our rows `ws` (water_counted) and the NBM single-day diagnostics `ds`."""
    out = ["", "### Water (SNOTEL)"]
    if not ws and not ds:
        return out + ["No counted water rows."]
    if ws:
        bw = [x for x in ws if x.get("blend_water_err") is not None]
        gap = sum(1 for x in ws if x.get("blend_water_gap"))
        line = f"- Our range hit {sum(x['water_hit'] for x in ws)}/{len(ws)}; bias {sum(x['water_err'] for x in ws) / len(ws):+.2f}\"."
        if bw:
            line += f" NBM p50 bias {sum(x['blend_water_err'] for x in bw) / len(bw):+.2f}\" on {len(bw)} paired rows."
        if gap:
            line += (f" Left out of the NBM pairing: {gap} multi-day rows whose NBM periods are not contiguous (the 06z "
                     "run's D+2 period ends 06Z and its D+3 period starts 12Z: a 6 h hole, so the two p50s are not added).")
        out.append(line)
    for k in (1, 2, 3):
        dk = [d for d in ds if d["day"] == k]
        if dk:
            out.append(f"- NBM qmd p10-p90 on day {k} alone, beside that day's SNOTEL: hit {sum(d['hit'] for d in dk)}/{len(dk)}.")
    return out


def summary_md(scored, shares_rows, days=(), notes=()):
    out = ["# Replay scores (summary; aggregates only)", "",
           f"Slices and statuses: {SLICES_FROM}. No significance test is run on this batch (research/PLAN.md §7): every "
           "number below is a description. Primary sample: all replays. The tables without recognized and in_sample "
           "replays are a sensitivity table, which decides nothing. NBM water days are 06Z to 06Z against SNOTEL's "
           "08Z to 08Z (2 h early; +4 h on day 3, ending 12Z, where the run has no 06Z end).", ""]
    out += [f"- {n}" for n in notes] + ([""] if notes else [])
    for setname in ("main", "surprise"):
        every = [x for x in scored if x["set"] == setname]
        xs = [x for x in every if x["counted"]]
        ws = [x for x in every if x["water_counted"]]
        ds = [d for d in days if d["set"] == setname]
        pending = sorted({x["replay_id"] for x in every if x["recognized"] is None})
        out += [f"## {'Main set' if setname == 'main' else 'Surprise set (picked on the outcome; never pooled)'}", "",
                f"Counted snow rows {len(xs)}; unscorable {len(every) - len(xs)}. Counted water rows {len(ws)}. "
                f"Leak check: replays whose year was named {len({x['replay_id'] for x in every if x['recognized']})}; "
                f"replays whose snow guess was within 20% (description only) "
                f"{len({x['replay_id'] for x in every if x['leak_guess'] == 'yes'})}; replays with no leak check "
                f"joined {len(pending)}."]
        samples = [("Primary: all replays", lambda x: True)]
        if not pending:
            samples.append(("Sensitivity (decides nothing): without recognized and in_sample replays",
                            lambda x: x["recognized"] is False and not x["in_sample"]))
        for label, keep in samples:
            ys = [x for x in xs if keep(x)]
            out += ["", f"### {label}"]
            if not ys:
                out += ["", "No counted snow rows."]
            else:
                unit = storm_ids(ys)
                unit.update({x["key"]: ("replay", x["replay_id"]) for x in ys if x["key"] not in unit})
                wet = [x for x in ys if in_amount_slice(x, SLICE_WET)]
                blocks = [("all rows", ys, True), (f"{SLICE_BIG:g}\"+ slice", [x for x in ys if in_amount_slice(x, SLICE_BIG)], True),
                          (f"{SLICE_HUGE:g}\"+ slice", [x for x in ys if in_amount_slice(x, SLICE_HUGE)], False),
                          (f"{SLICE_WET:g}\"+ slice", wet, True)]
                blocks += [(f"{SLICE_WET:g}\"+ {name}", [x for x in wet if lead_slice(x["lead"]) == name], True)
                           for name, _, _ in SLICE_LEADS]
                if setname == "main":
                    blocks += [(f"stratum {s}", [x for x in ys if x["stratum"] == s], True) for s, _ in STRATA]
                for s in SEASONS:
                    blocks.append((f"season {s}", [x for x in ys if x["season"] == s], True))
                for title, zs, graded in blocks:
                    out += [""] + slice_block(title, zs, unit, graded)
                if setname == "main":
                    out += ["", f"- Range hit reweighted to the eligible issue days (a description): "
                                f"{reweighted(ys, shares_rows)}."]
            out += water_lines([x for x in ws if keep(x)], [d for d in ds if keep(d)])
        if pending:
            out += ["", "### Sensitivity (decides nothing): PENDING",
                    f"Not printed: {len(pending)} replays have no leak check joined (`--leak`), and a missing flag is not "
                    "a \"no\". Score again once the leak check is in."]
        out.append("")
    return "\n".join(out) + "\n"


def read_dicts(path):
    with open(path) as fh:
        return list(csv.DictReader(fh))


def cmd_score(a):
    for p in (a.private,):
        if inside_repo(p):
            raise SystemExit(f"refused: the private file {p} is inside a git checkout")
    picks = read_picks(a.picks)
    rows = [r for r in read_dicts(a.rows) if not r["replay_id"].startswith("#")]
    obs_cfg = json.loads((pathlib.Path(a.main) / "pipeline" / "obs.json").read_text())
    base = read_dicts(a.baseline)
    dropped = confirmed_clock_only(base)[1]
    scored, days = score_rows(rows, picks, base, read_resort(a.resort), snotel_new_water(a.snotel), obs_cfg,
                              read_leak(a.leak) if a.leak else None)
    stakes = load_stakes(a.stakes) if a.stakes else None
    write_csv(a.private, PRIVATE_COLS, [private_row(x) for x in scored])
    write_csv(a.public, PUBLIC_COLS, [public_row(x, stakes) for x in scored])
    shares_rows = read_dicts(a.shares) if a.shares else []
    notes = [f"NBM snow pairing: {dropped} baseline site-mornings dropped ({', '.join(sorted(CLOCK_UNCONFIRMED))}: "
             f"{UNCONFIRMED}); those rows are scored against the report but have no NBM beside them."] if dropped else []
    if not stakes:
        notes.append("No --stakes file: the public rows carry no observed amount.")
    pathlib.Path(a.summary).write_text(summary_md(scored, shares_rows, days, notes))
    print(f"scored {len(scored)} rows; private {a.private}; public {a.public}; summary {a.summary}")


# ================================================================ BATCH 2 (PLAN §7 "Batch 2"; §8 for the formula)
# Batch 1 above is unchanged. Readings of the plan that are not literal are marked "READ:" here and in the header.
SEED2 = 20261220
INPUTS_VERSION2 = "replay-v2"
SET2 = "batch2"
ID2_PREFIX = "B"                    # ids B01..B60: a seeded shuffle, saying nothing about region, stratum or date
STRATA2 = (("storm", 11), ("light", 6), ("dry", 3))     # per region, 20; pick order as §7 (rarest first)
FLOOR_SEASON, FLOOR_MAX = "2023-24", 4
# PLAN §7 Batch 2 "Draw", amended Dec 20 2026 before the draw (PR 81's review; Aybars's yes Dec 20, DECISIONS.md): at least 4 of
# each region's 20 from 2023-24, or as many as fit 5 days apart. Utah's batch 2 days there (Mar 18-31 2024) fit 3.
FLOOR_N = {"Utah": 3, "Jackson": 4, "Colorado": 4}
PACKET_SPAN = (-2, 7)               # the packet's dates D-2 .. D+7 hold no Feb 29
SNOW_MORNINGS = (1, 2, 3)           # the packet's NBM snowfall: mornings D+1 .. D+3
ROW_MORNINGS = {1: (1,), 2: (2, 3)}
MISSING_ALWAYS2 = [m for m in MISSING_ALWAYS if m != "the NBM's own snowfall"]
VERDICT_SITES = ("CLN", "JHRV", "GTFM", "STORM", "SCEC2")    # Alta, Jackson Hole, Grand Targhee, Steamboat, A-Basin
BESIDE_SITES = ("CABTP", "SMASS", "CO070")                   # Winter Park, Snowmass, Copper: printed beside
UNION_T = (3.0, 6.0, 12.0)
CLUSTER_GAP = 2                     # replays of any region with issue days within 2 days, chained
BOOT_N = 10000
BOOT_TAIL = 0.05                    # a 90% interval: the 5th and 95th percentiles (nearest rank) of the resamples
RANGE_TARGET = 0.80
HALF_INCH = 0.5
SEASON_ROWS, SEASON_CLUSTERS, POOLED_ROWS = 10, 3, 20      # ROADMAP §3 as PLAN §7 words it for T1
SENS_CLUSTERS = 20
FC, FORMULA, F0, NBM = "forecaster", "formula", "F0", "NBM"
FORMULA_SOURCE, F0_SOURCE = "replay-formula", "replay-f0"
LEAK2_COLS = ["replay_id", "season_guess", "confidence", "clue", "recall", "recall_text", "site", "snow_guess_in"]
RECALL = ("amount", "character", "nothing")
FORBIDDEN2 = re.compile(r"(?i)formula|§\s*8|section 8|range table|\bF0\b|cross-?fit|coefficient")


def ff_module():
    import formula_fit  # noqa: E402  (imports this module: loaded lazily, never at import time)
    return formula_fit


# ---------------------------------------------------------------- batch 2: scrubs
WEEK_RE = re.compile(
    r"\b(?:(?:early|mid|middle|late|later|end|start|beginning|rest|remainder|first half|second half|latter part)"
    r"(?:\s+(?:of|in|into))?\s+)?(?:(?:the|this|next|last|coming|upcoming|following|previous)\s+)+"
    r"(?:week\s*-?\s*ends?|work\s*-?\s*weeks?|weeks?)\b"
    r"|\b(?:mid\s*-?\s*week|week\s*-?\s*ends?|week\s*-?\s*nights?|week\s*-?\s*days?|work\s*-?\s*weeks?)\b"
    r"|\b(?:early|mid|late)\s*-?\s*week\b", re.I)
MONTHS = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?"
HEADER_DAY_RE = re.compile(r"\b(?:Mon|Tue|Tues|Wed|Thu|Thur|Thurs|Fri|Sat|Sun)[a-z]*\.?,?\s+(?=" + MONTHS + r"\s+\d)", re.I)
SOLSTICE_WORD_RE = re.compile(r"\b(?:solstice|equinox)\b", re.I)
PARAGRAPH_RE = re.compile(r"\n[ \t]*\n")
# a sentence ends at . ! ? before whitespace and a capital or "(", or at the paragraph's end; never after "a.m"/"p.m"
# (so "At 2:21 a.m. MST the winter solstice occurs" stays one sentence). Single line breaks do not end one: discussions
# are hard-wrapped, and a time on the line before the word is in the same sentence.
SENTENCE_END_RE = re.compile(r"(?<![aApP]\.[mM])[.!?](?=\s+[A-Z(])")


def scrub_solstice(text):
    """Every sentence that names the solstice or the equinox and holds a digit becomes "[solstice/equinox time
    removed]". A sentence runs across single line breaks (hard-wrapped text) up to its end or the paragraph's (a blank
    line); one that names neither, or names one with no digit, stays as written."""
    out = []
    parts = PARAGRAPH_RE.split(text)
    seps = PARAGRAPH_RE.findall(text)
    for i, para in enumerate(parts):
        if SOLSTICE_WORD_RE.search(para):
            bits, start = [], 0
            for m in SENTENCE_END_RE.finditer(para):
                bits.append(para[start:m.end()])
                start = m.end()
            bits.append(para[start:])
            para = "".join(_drop_solstice(b) for b in bits)
        out.append(para)
        if i < len(seps):
            out.append(seps[i])
    return "".join(out)


def _drop_solstice(sentence):
    if not (SOLSTICE_WORD_RE.search(sentence) and re.search(r"\d", sentence)):
        return sentence
    lead = re.match(r"\s*", sentence).group(0)
    return lead + "[solstice/equinox time removed]"


def scrub_batch2(text):
    """PLAN §7 Batch 2's scrubs, run before batch 1's: (1) week-position phrases ("weekend", "next week", "this
    week", "midweek", "early next week", "end of the week", "work week", "weeknight", "weekday") become
    "[week phrase removed]" (READ: "week 2"/"weeks 3-4", "a week" and "the week" alone say nothing of the calendar and
    stay); (2) a weekday abbreviation or name standing before a month and day (an AFD's date header, "405 AM MST Sun
    Dec 15 2024") is removed; (3) any sentence or line naming the solstice or the equinox with a digit in it (its time
    or date), across wrapped lines, becomes "[solstice/equinox time removed]"."""
    t = scrub_solstice(text)
    t = HEADER_DAY_RE.sub("", t)
    return WEEK_RE.sub("[week phrase removed]", t)


# ---------------------------------------------------------------- batch 2: eligibility and the draw
def snowfall_periods(k):
    """The 06z run's four 6 h ASNOW periods (start lead, end lead) of ski morning D+k (12Z D+k-1 .. 12Z D+k)."""
    a = 6 + 24 * (k - 1)
    return [(a + 6 * i, a + 6 * i + 6) for i in range(4)]


def snowfall_stored(asnow, day, sites):
    """True when the stored NBM snowfall run of D is the 06z run (a fallback run does not count, §8) and holds the
    packet's periods (mornings D+1 .. D+3) at every site of the region."""
    e = asnow.get(day)
    if not e or e["cycles"] != {QMD_CYCLE}:
        return False
    return all(e["vals"].get((s, a, b)) is not None for s in sites for k in SNOW_MORNINGS for a, b in snowfall_periods(k))


def feb29_in_packet(day):
    return any((day + k * D1).month == 2 and (day + k * D1).day == 29 for k in range(PACKET_SPAN[0], PACKET_SPAN[1] + 1))


def batch1_days(picks):
    """{region: [issue days]} of every batch 1 pick, main and surprise (READ: "every batch 1 pick" = both sets)."""
    out = {}
    for p in picks:
        out.setdefault(p["region"], []).append(p["day"])
    return out


def eligibility2(elig1, asnow, b1days):
    """Batch 2's eligible days: §7's (elig1, `eligibility`'s output or the committed list) plus, from forecasts and
    the calendar only: the 06z NBM snowfall is stored; the packet's dates hold no Feb 29; D is MIN_GAP+ days from
    every batch 1 pick of its region. (Spacing from the other batch 2 picks is the draw's.) Returns (eligible,
    {(region, reason): count})."""
    out, why = [], {}
    for e in elig1:
        sites = REGIONS[e["region"]]
        if not snowfall_stored(asnow, e["day"], sites):
            reason = "06z NBM snowfall not stored for mornings D+1..D+3"
        elif feb29_in_packet(e["day"]):
            reason = "packet dates D-2..D+7 hold Feb 29"
        elif not spaced(e["day"], b1days.get(e["region"], [])):
            reason = f"within {MIN_GAP - 1} days of a batch 1 pick of the region"
        else:
            out.append(e)
            continue
        why[(e["region"], reason)] = why.get((e["region"], reason), 0) + 1
    return out, why


def max_spaced(days, taken=(), gap=MIN_GAP):
    """How many of `days` can be held at once, each `gap`+ days from the others and from every day in `taken` (earliest
    first is optimal on a line)."""
    n, held = 0, list(taken)
    for d in sorted(days):
        if spaced(d, held):
            held.append(d)
            n += 1
    return n


def draw2(pool, taken, rng, floor_n, guard=True):
    """One region's batch 2 draw. pool: the region's eligible days. Each stratum's days are sorted by date and
    shuffled once. Then (1) the 2023-24 floor: strata in turn (storm, light, dry, storm, ...) each take their next
    2023-24 day until `floor_n` are held or none can be taken (READ: PLAN does not split the floor among strata; round
    robin is this script's choice). With `guard`, the floor step refuses a day after which the 2023-24 days still
    free (in strata with room, spaced from every day taken) could no longer bring the region to `floor_n`, so a
    floor that fits is reached on any seed; (2) as §7, stratum by stratum: one day of each
    season the stratum does not hold yet, in season order, then the rest in shuffled order. A day is taken only if it
    is MIN_GAP+ days from every day already taken in the region (`taken`, updated). Returns {stratum: [days]}."""
    quota = dict(STRATA2)
    order = {}
    for st, _ in STRATA2:
        p = sorted((e for e in pool if e["stratum"] == st), key=lambda e: e["day"])
        rng.shuffle(p)
        order[st] = p
    got = {st: [] for st, _ in STRATA2}

    def take(st, ok):
        for e in order[st]:
            if len(got[st]) < quota[st] and e not in got[st] and ok(e) and spaced(e["day"], taken):
                got[st].append(e)
                taken.append(e["day"])
                return True
        return False

    def reachable(e, n):
        need = floor_n - n - 1
        if not guard or need <= 0:
            return True
        free = [f["day"] for st in order for f in order[st] if f["season"] == FLOOR_SEASON and f is not e
                and f not in got[st] and len(got[st]) + (st == e["stratum"]) < quota[st]]
        return max_spaced(free, taken + [e["day"]]) >= need

    n, moved = 0, True
    while n < floor_n and moved:
        moved = False
        for st, _ in STRATA2:
            if n < floor_n and take(st, lambda e, n=n: e["season"] == FLOOR_SEASON and reachable(e, n)):
                n += 1
                moved = True
    for st, _ in STRATA2:
        for s in SEASONS:
            if not any(e["season"] == s for e in got[st]):
                take(st, lambda e, s=s: e["season"] == s)
        while take(st, lambda e: True):
            pass
    return got


def pick_batch2(elig2, seed=SEED2, floor_n=None, guard=True):
    """60 replays (20 per region, 11 storm / 6 light / 3 dry). Takes only eligibility2's output: no observation can
    reach it. No surprise set. floor_n: {region: floor} (default FLOOR_N) or one number for every region. A region whose
    floor is not "4, or as many as fit 5 days apart" on this list is reported, as is one that misses its floor.
    Returns (picks, shortfalls)."""
    rng = random.Random(f"{seed}:batch2")
    out, short = [], []
    for region in REGIONS:
        pool = [e for e in elig2 if e["region"] == region]
        fls = FLOOR_N if floor_n is None else floor_n if isinstance(floor_n, dict) else dict.fromkeys(REGIONS, floor_n)
        fl = fls[region]
        fits = min(FLOOR_MAX, max_spaced([e["day"] for e in pool if e["season"] == FLOOR_SEASON]))
        if floor_n is None and fl != fits:
            short.append(f"{region}: floor {fl} from {FLOOR_SEASON}, but this list fits {fits} (PLAN: 4, or as many as "
                         "fit 5 days apart)")
        got = draw2(pool, [], rng, fl, guard)
        for st, q in STRATA2:
            if len(got[st]) < q:
                short.append(f"{region} {st}: {len(got[st])} of {q}")
            out += [dict(e, set=SET2) for e in got[st]]
        k = sum(1 for st in got for e in got[st] if e["season"] == FLOOR_SEASON)
        if k < fl:
            short.append(f"{region}: {k} of at least {fl} from {FLOOR_SEASON}")
    return out, short


def assign_ids2(picks, seed=SEED2):
    order = list(range(len(picks)))
    random.Random(f"{seed}:ids").shuffle(order)
    return [(f"{ID2_PREFIX}{n:02d}", picks[i]) for n, i in enumerate(order, 1)]


def cmd_eligible2(a):
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    if a.elig1:
        elig1 = read_eligible(a.elig1)
    else:
        elig1, _ = eligibility(load_blend(rd, "qmd"), load_models(rd / "backtest", [s for ss in REGIONS.values() for s in ss]))
    b1 = batch1_days(read_picks(a.batch1))
    elig, why = eligibility2(elig1, ff_module().load_asnow(rd, SEASONS), b1)
    write_csv(out / "eligible.csv", ELIG_COLS, eligible_rows(elig))
    write_csv(out / "eligible_counts.csv", ["region", "season", "eligible_days", "calendar_days"], eligible_counts(elig))
    print(f"§7 eligible region-days: {len(elig1)}; batch 2 eligible: {len(elig)}")
    for (region, reason), k in sorted(why.items()):
        print(f"  not eligible: {region}: {reason}: {k}")
    for row in eligible_counts(elig):
        print("  " + ",".join(str(x) for x in row))
    return elig


def cmd_pick2(a):
    out = pathlib.Path(a.out)
    ef = out / "eligible.csv"
    if not ef.exists():
        raise SystemExit(f"refused: {ef} is missing. Run `eligible2` and commit its output before the draw.")
    elig = read_eligible(ef)
    rd = pathlib.Path(a.rd)
    qmd, core = load_blend(rd, "qmd"), load_blend(rd, "core")
    picks, short = pick_batch2(elig)
    spans = case_spans(a.main)
    rows = []
    for rid, e in assign_ids2(picks):
        near = cases_near(spans, e["region"], e["day"])
        rows.append([rid, e["set"], e["region"], e["day"].isoformat(), e["season"], e["stratum"], f"{e['x_in']:.2f}",
                     e["site_max"], qmd[e["day"]]["cycle"], core.get(e["day"], {}).get("cycle", ""),
                     "yes" if near else "no", ";".join(near), ""])
    rows.sort(key=lambda r: r[0])
    write_csv(out / "picks.csv", PICK_COLS, rows)
    write_csv(out / "strata_shares.csv", ["region", "season", "stratum", "eligible_days", "all_eligible_days", "share"],
              shares(elig))
    print(f"batch 2: eligible region-days {len(elig)} (from {ef}); drawn {len(picks)}")
    for s in short:
        print(f"  SHORT: {s}")
    return rows


# ---------------------------------------------------------------- batch 2: packet replay-v2
def snowfall_section(day, codes, asnow, pub, cut):
    """The NBM's own snowfall (deterministic ASNOW, the 06z run of D) for mornings D+1..D+3, by 6 h period and 24 h
    to 5 am MST, as the core water table. A period whose core bucket file is not shown published before issue is
    left out. Returns (markdown lines, json, set of late notes)."""
    T = lambda t: time_label(t, day)  # noqa: E731
    e = asnow.get(day)
    late, sj = set(), {}
    if not e or e["cycles"] != {QMD_CYCLE}:
        return ["", "## NBM snowfall (the model's own, deterministic)", "", "(not stored)"], {}, {"NBM snowfall run"}
    r0 = run_start(day, QMD_CYCLE)
    md = ["", f"## NBM snowfall (the model's own, deterministic), run {T(r0)}, by report morning (24 h to 5 am MST)", "",
          "Inches of snow, 6 h periods. Your scored stakes' own mornings may end at another hour (see the sites table).",
          "", "| Site | Morning | 5-11 am | 11 am-5 pm | 5-11 pm | 11 pm-5 am | 24 h |", "|---|---|---|---|---|---|---|"]
    for c in codes:
        for k in SNOW_MORNINGS:
            vals = []
            for a_, b_ in snowfall_periods(k):
                v = e["vals"].get((c, a_, b_))
                if v is not None and not published_by(pub("core", day, QMD_CYCLE, b_), cut):
                    late.add(f"NBM snowfall period ending {T(r0 + b_ * H)} (bucket file not shown published before issue)")
                    v = None
                vals.append(None if v is None else v * 39.3701)
            tot = None if None in vals else sum(vals)
            md.append(f"| {c} | {day_label(day + k * D1, day)} | " + " | ".join(fmt(v, 1) for v in vals)
                      + f" | {fmt(tot, 1)} |")
            sj.setdefault(c, []).append({"morning": day_label(day + k * D1, day),
                                         "six_hourly_in": [None if v is None else round(v, 2) for v in vals]})
    return md, sj, late


def check_packet2(md, pj, day):
    """check_packet plus: replay-v2 only, and no sign of the formula, its range table or §8 in the forecaster's two
    files (our own text and every JSON value outside the AFD texts)."""
    bad = check_packet(md, pj, day)
    own = re.sub(r"```.*?```", "", md, flags=re.S)
    js = json.dumps({k: v for k, v in pj.items() if k != "afd"})
    if FORBIDDEN2.search(own) or FORBIDDEN2.search(js) or ff_module().PACKET_BLOCK_KEY in pj:
        bad.append("formula, range table or §8 shown to the forecaster")
    if pj.get("inputs") != INPUTS_VERSION2:
        bad.append(f"inputs is not {INPUTS_VERSION2}")
    return sorted(set(bad))


def packet_ctx(a, picks, v2=False):
    """Loaded data and fetch hooks for build_packet (batch 1's cmd_packet body, shared)."""
    rd = pathlib.Path(a.rd)
    obs_cfg = json.loads((pathlib.Path(a.main) / "pipeline" / "obs.json").read_text())
    sites = [s for ss in REGIONS.values() for s in ss]
    models = load_models(rd / "backtest", sites)
    refused = {m: set(bs.refused_leads(m, bs.gate_columns(rd / "backtest", m))) for m in (IFS, GEM, GFS)}
    l0, hrrr_cache = {}, {}

    def hrrr(season, day):
        if season not in hrrr_cache:
            runs = {f"{p['day']:%Y%m%d}{c:02d}" for p in picks for c in (0, 12) if season_of(p["day"]) == season}
            hrrr_cache[season] = load_hrrr(rd, season, runs)
        return hrrr_cache[season]

    def l0f(code):
        if code not in l0:
            l0[code] = bs.load_l0(rd / "backtest", code)
        return l0[code]

    ctx = {"obs": obs_cfg, "qmd": load_blend(rd, "qmd"), "core": load_blend(rd, "core"), "models": models,
           "refused": refused, "hrrr": hrrr, "l0": l0f,
           "snotel": lambda trip, day: snotel_before(trip, day, cache=a.cache),
           "afd": lambda off, day: last_afd(off, day, cache=a.cache)}
    if v2:
        ctx["asnow"] = ff_module().load_asnow(rd, SEASONS)
    pub = PubTimes(a.cache)
    keys = set()
    for p in picks:
        d = p["day"]
        for kind, store in (("qmd", ctx["qmd"]), ("core", ctx["core"])):
            if d in store:
                keys |= {(kind, d, store[d]["cycle"], lead) for (_, lead) in store[d]["vals"]}
        keys |= {("hrrr", d, f"{cy:02d}", lead) for cy, ws in HRRR_WINDOWS.items() for w in ws for lead in w if lead}
        if v2:
            keys |= {("core", d, QMD_CYCLE, b_) for k in SNOW_MORNINGS for _, b_ in snowfall_periods(k)}
    pub.prefetch(sorted(keys))
    ctx["pub"] = pub
    return ctx


def cmd_packet2(a):
    """packets/<id>.md and <id>.json (the forecaster's two files) and <id>.block.json (§8's machine-readable block
    under formula_fit.PACKET_BLOCK_KEY, built by formula_fit.block_rows; `formula_fit.py apply --packet` reads it),
    all three hashed in manifest.json. READ: PLAN puts the block in the packet and says the forecaster never sees
    the formula; the block's own key names it, so it is a third file of the frozen packet that is not copied into
    the forecaster's folder."""
    ff = ff_module()
    out = pathlib.Path(a.out)
    picks = read_picks(out / "picks.csv")
    if any(p["set"] != SET2 for p in picks):
        raise SystemExit(f"refused: {out / 'picks.csv'} holds a row whose set is not {SET2}")
    ctx = packet_ctx(a, picks, v2=True)
    arch = ff.Archive(a.rd, a.main)
    pdir = out / "packets"
    pdir.mkdir(parents=True, exist_ok=True)
    manifest = {"code": f"pipeline/replay.py {a.code or '?'}", "inputs": INPUTS_VERSION2, "seed": SEED2,
                "block_version": ff.PACKET_BLOCK_VERSION, "packets": {}}
    for p in picks:
        md, pj = build_packet(p, ctx, v2=True)
        bad = check_packet2(md, pj, p["day"])
        if bad:
            raise SystemExit(f"{p['replay_id']}: packet refused ({bad}); not written")
        blk = {ff.PACKET_BLOCK_KEY: ff.block_rows(arch, p["replay_id"], p["region"], p["day"])}
        ff.read_block(blk)
        rid = p["replay_id"]
        (pdir / f"{rid}.md").write_text(md)
        (pdir / f"{rid}.json").write_text(json.dumps(pj, indent=1, ensure_ascii=False) + "\n")
        (pdir / f"{rid}.block.json").write_text(json.dumps(blk, indent=1, sort_keys=True) + "\n")
        manifest["packets"][rid] = {k: sha256(pdir / f"{rid}{x}") for k, x in
                                    (("md_sha256", ".md"), ("json_sha256", ".json"), ("block_sha256", ".block.json"))}
        manifest["packets"][rid]["missing"] = [m for m in pj["missing"] if m not in MISSING_ALWAYS2]
        print(f"{rid}: {len(md)} chars; block rows {len(blk[ff.PACKET_BLOCK_KEY]['rows'])}; missing beyond the fixed "
              f"list: {manifest['packets'][rid]['missing'] or 'none'}", flush=True)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")


# ---------------------------------------------------------------- batch 2: formula and F0 rows (by script)
FORMULA_COLS = ["replay_id", "site", "lead", "snow_from", "snow_to", "snow_ml", "snow_lo", "snow_hi", "source", "method",
                "set", "rung", "nbm_pair", "n_offset_h", "clock_status", "f3_fallback", "band"]


def set_for(season):
    """The cross-fit set that never saw `season` (§8 "Cross-fitting")."""
    return f"minus-{season}"


def formula_rows(blocks, sets, picks):
    """Formula (source replay-formula) and F0 (source replay-f0) rows from each replay's frozen block and the set
    lacking its season, through formula_fit.apply_rows (which refuses a set that saw the season)."""
    ff = ff_module()
    seasons = {p["replay_id"]: p["season"] for p in picks}
    ix = {c: i for i, c in enumerate(ff.APPLY_COLS)}
    out = []
    for rid in sorted(blocks):
        if rid not in seasons:
            raise SystemExit(f"refused: {rid} is not in the picks file")
        name = set_for(seasons[rid])
        if name not in sets:
            raise SystemExit(f"refused: no frozen set {name} for {rid}")
        for r in ff.apply_rows(ff.read_block(blocks[rid]), sets[name], seasons):
            lead = int(r[ix["lead"]])
            a_, b_ = ROW_MORNINGS[lead][0], ROW_MORNINGS[lead][-1]
            out.append([r[ix["replay_id"]], r[ix["site"]], lead, f"day {a_}", f"day {b_}", r[ix["p_in"]], r[ix["lo_in"]],
                        r[ix["hi_in"]], FORMULA_SOURCE if r[ix["form"]] == "formula" else F0_SOURCE, r[ix["label"]],
                        r[ix["set"]], r[ix["rung"]], r[ix["nbm_pair"]], r[ix["n_offset_h"]], r[ix["clock_status"]],
                        r[ix["f3_fallback"]], r[ix["band"]]])
    return out


def cmd_formula_rows(a):
    picks = read_picks(a.picks)
    pdir, sdir = pathlib.Path(a.packets), pathlib.Path(a.sets)
    blocks = {p["replay_id"]: json.loads((pdir / f"{p['replay_id']}.block.json").read_text()) for p in picks}
    sets = {f.stem: json.loads(f.read_text()) for f in sorted(sdir.glob("*.json"))}
    rows = formula_rows(blocks, sets, picks)
    write_csv(a.out, FORMULA_COLS, rows)
    print(f"wrote {len(rows)} formula and F0 rows to {a.out}")


# ---------------------------------------------------------------- batch 2: leak form
def cmd_leak_form(a):
    """A blank leak form, one row per replay (PLAN §7 Batch 2 "Leak check, redefined"): season_guess, confidence
    (none/low/medium/high), clue; recall = amount | character | nothing (what it recalls of days 1 to 3 from memory)
    and recall_text; site and snow_guess_in = its packet-only guess of D+1..D+3 snow at the stratifier's site.
    season_guess is a season written 2024-25 (2024-2025 and 2024/25 are read the same), or blank."""
    picks = read_picks(a.picks)
    write_csv(a.out, LEAK2_COLS, [[p["replay_id"]] + [""] * (len(LEAK2_COLS) - 1) for p in picks])
    print(f"blank leak form for {len(picks)} replays: {a.out}")


SEASON_GUESS_RE = re.compile(r"^(?:(?:winter|season|ski season)\s+(?:of\s+)?)?(?:(20)?(\d\d))\s*[-/–]\s*(?:20)?(\d\d)"
                             r"(?:\s+(?:winter|season|ski season))?$", re.I)
NO_GUESS = ("", "none", "unknown", "no guess", "not sure", "n/a", "-")


def season_norm(v, rid=""):
    """A leak form's season_guess as "YYYY-YY" (2024-25, 2024-2025, 2024/25, 24-25, "winter 2024-25" all give
    2024-25), or "" for no guess. A single year ("winter 2025") names no one season and is refused, as is anything
    else, so a guess never silently counts as not named."""
    t = (v or "").strip()
    if t.lower() in NO_GUESS:
        return ""
    m = SEASON_GUESS_RE.match(t)
    if not m or (int(m.group(2)) + 1) % 100 != int(m.group(3)):
        raise SystemExit(f"refused: leak form {rid}: season_guess {t!r} is not a season such as 2024-25 (or blank)")
    return f"20{m.group(2)}-{m.group(3)}"


def read_leak2(rows, picks):
    """{replay_id: {"recognized", "season_named", "guess", "joined"}} for every pick. recognized = the session
    recalled an amount or the character of the scored days from memory; a form with no recall answer (or no row) is
    not joined: recognized None, never "no". season_named = its season guess is the replay's season (logged; decides
    nothing)."""
    by = {r["replay_id"]: r for r in rows}
    out = {}
    for p in picks:
        r = by.get(p["replay_id"], {})
        rec = (r.get("recall") or "").strip().lower()
        if rec and rec not in RECALL:
            raise SystemExit(f"refused: leak form {p['replay_id']}: recall {rec!r} is not one of {RECALL}")
        joined = rec in RECALL
        sg = season_norm(r.get("season_guess"), p["replay_id"])
        out[p["replay_id"]] = {"joined": joined, "recognized": (rec != "nothing") if joined else None,
                               "season_named": (sg == p["season"]) if joined and sg else None,
                               "guess": nnum(r.get("snow_guess_in")) if joined else None}
    return out


# ---------------------------------------------------------------- batch 2: rows, pairs, slices
def lead_from(snow_from, snow_to, d0):
    a_, b_ = (resolve_day(snow_from, d0) - d0).days, (resolve_day(snow_to, d0) - d0).days
    for lead, ms in ROW_MORNINGS.items():
        if (a_, b_) == (ms[0], ms[-1]):
            return lead
    return None


def assemble2(picks, fc_rows, f_rows, base, resort):
    """{(replay_id, site, lead): row} for every site of every batch 2 replay, leads 1 and 2: the report (obs: the
    resort's reports summed over the row's mornings, None if any is not reported), raw NBM (§7's baseline, unchanged:
    snow_morning rows of confirmed clocks, summed; None if any morning has none), and the forecaster's, formula's and
    F0's (ml, lo, hi). Refuses: a pick that is not batch 2, a row of a replay not drawn in batch 2 (no batch 1 row is
    pooled), a duplicate row, a formula or F0 row whose set saw its replay's season."""
    ff = ff_module()
    set_seasons = dict(ff.SETS)
    pk = {p["replay_id"]: p for p in picks}
    if any(p["set"] != SET2 for p in picks):
        raise SystemExit(f"refused: a pick whose set is not {SET2} (no batch 1 replay is pooled)")
    base, _ = confirmed_clock_only(base)
    bm = {(b["replay_id"], b["site"], b["date"]): float(b["asnow_in"]) for b in base
          if b["kind"] == "snow_morning" and b["asnow_in"] != ""}
    rows = {}
    for p in picks:
        for site in REGIONS[p["region"]]:
            for lead, ks in ROW_MORNINGS.items():
                ms = [p["day"] + k * D1 for k in ks]
                ob = [resort.get((RESORT_NAME[site], m)) for m in ms]
                nb = [bm.get((p["replay_id"], site, m.isoformat())) for m in ms]
                rows[(p["replay_id"], site, lead)] = {
                    "key": (p["replay_id"], site, lead), "replay_id": p["replay_id"], "site": site, "lead": lead,
                    "region": p["region"], "season": p["season"], "stratum": p["stratum"], "day": p["day"],
                    "in_sample": yesno(p["in_sample"]), "obs": None if None in ob else sum(ob),
                    "nbm": None if None in nb else sum(nb), FC: None, FORMULA: None, F0: None}

    def put(r, name, val):
        if r["replay_id"] not in pk:
            raise SystemExit(f"refused: {name} row of {r['replay_id']}, which is not a batch 2 replay")
        lead = lead_from(r["snow_from"], r["snow_to"], pk[r["replay_id"]]["day"])
        k = (r["replay_id"], r["site"], lead)
        if k not in rows:
            raise SystemExit(f"refused: {name} row {k} is not a row of its replay")
        if rows[k][name] is not None:
            raise SystemExit(f"refused: duplicate {name} row {k}")
        rows[k][name] = val

    for r in fc_rows:
        if r["replay_id"].startswith("#"):
            continue
        ml, lo, hi = nnum(r.get("snow_ml")), nnum(r.get("snow_lo")), nnum(r.get("snow_hi"))
        # §7: counted only with an explicit range; an unranged row is left out (as batch 1's "no snow range")
        put(r, FC, {"ml": ml, "lo": lo, "hi": hi} if None not in (ml, lo, hi) and lo <= hi else False)
    for r in f_rows:
        season = pk[r["replay_id"]]["season"] if r["replay_id"] in pk else None
        if season is None or season in set_seasons.get(r["set"], (season,)):
            raise SystemExit(f"refused: {r['source']} row {r['replay_id']} {r['site']} was made with set {r['set']!r}, "
                             f"which saw {season}")
        name = FORMULA if r["source"] == FORMULA_SOURCE else F0 if r["source"] == F0_SOURCE else None
        if name is None:
            raise SystemExit(f"refused: source {r['source']!r}")
        ml, lo, hi = nnum(r.get("snow_ml")), nnum(r.get("snow_lo")), nnum(r.get("snow_hi"))
        put(r, name, {"ml": ml, "lo": lo, "hi": hi, "pair": r.get("nbm_pair") == "yes"})
    for x in rows.values():   # an unranged forecaster row was marked False to catch duplicates; it is no forecast
        if x[FC] is False:
            x[FC] = None
    return rows


def point(x, name):
    """The row's most likely number from `name`, or None. NBM is a pair only with exact tiling: where the formula's
    block says its N is offset (nbm_pair no), the row has no NBM value, whatever the baseline holds (§7, §8)."""
    if name == NBM:
        f = x[FORMULA]
        return x["nbm"] if x["nbm"] is not None and (f is None or f["pair"]) else None
    v = x[name]
    return None if v is None else v["ml"]


def union_rows(rows, names, t, sites=VERDICT_SITES, keep=lambda x: True):
    """Rows where the report and every forecast in `names` exist, in the t"+ union slice: the report or ANY ONE of
    those forecasts' most likely numbers reached t (PLAN §7 Batch 2). A forecast not in `names` is never read."""
    out = []
    for x in rows.values():
        if x["site"] not in sites or x["obs"] is None or not keep(x):
            continue
        vs = [point(x, n) for n in names]
        if None in vs:
            continue
        if x["obs"] >= t or any(v >= t for v in vs):
            out.append(x)
    return out


def pair_d(x, a, b):
    """d = A's absolute error minus B's, inches (a tie is 0)."""
    return abs(point(x, a) - x["obs"]) - abs(point(x, b) - x["obs"])


def interval_score(lo, hi, o, alpha=0.2):
    """score_forecasts.interval_score (central 80% interval), restated so this module imports no scorer state."""
    return (hi - lo) + (2 / alpha) * max(lo - o, 0) + (2 / alpha) * max(o - hi, 0)


# ---------------------------------------------------------------- batch 2: the statistic
def replay_weights(picks, shares_rows):
    """{replay_id: weight}: the eligible region-days of its region and stratum (strata_shares.csv, season "all")
    over the replays drawn in that cell. READ: "drawn there" = drawn, whether or not they hold slice rows."""
    e = {(r["region"], r["stratum"]): float(r["eligible_days"]) for r in shares_rows
         if r["region"] != "all" and r["season"] == "all"}
    n = {}
    for p in picks:
        n[(p["region"], p["stratum"])] = n.get((p["region"], p["stratum"]), 0) + 1
    return {p["replay_id"]: e.get((p["region"], p["stratum"]), 0.0) / n[(p["region"], p["stratum"])] for p in picks}


def storm_clusters(picks, gap=CLUSTER_GAP):
    """{replay_id: cluster}: replays of any region whose issue days are within `gap` days of each other, chained (a
    run of issue days with no step over `gap` is one cluster)."""
    out, cid, last = {}, 0, None
    for p in sorted(picks, key=lambda p: (p["day"], p["replay_id"])):
        if last is not None and (p["day"] - last).days > gap:
            cid += 1
        out[p["replay_id"]] = cid
        last = p["day"]
    return out


def t_stat(per, w):
    """T: replays' own means of the row values, weighted (per = {replay_id: [values]})."""
    den = math.fsum(w[r] for r in per)
    return math.fsum(w[r] * math.fsum(v) / len(v) for r, v in per.items()) / den if den else None


def boot(per, w, cl, seed=SEED2, n=BOOT_N):
    """(lo, hi) of T's 90% interval: `n` resamples, with replacement, of the storm clusters holding a replay in
    `per`, drawn whole; seeded with SEED2 every call (one seed, one interval)."""
    cells = {}
    for r, v in per.items():
        a_, b_ = cells.get(cl[r], (0.0, 0.0))
        cells[cl[r]] = (a_ + w[r] * math.fsum(v) / len(v), b_ + w[r])
    keys = sorted(cells)
    if not keys:
        return None, None
    rng = random.Random(seed)
    k, vals = len(keys), []
    for _ in range(n):
        num = den = 0.0
        for _ in range(k):
            a_, b_ = cells[keys[rng.randrange(k)]]
            num += a_
            den += b_
        vals.append(num / den if den else 0.0)
    vals.sort()
    return vals[math.ceil(round(n * BOOT_TAIL, 9)) - 1], vals[math.ceil(round(n * (1 - BOOT_TAIL), 9)) - 1]


def stat(xs, f, w, cl):
    """{T, lo, hi, rows, replays, clusters} of the row values f(x) over rows xs, read as PLAN §7 Batch 2 says."""
    per = {}
    for x in xs:
        per.setdefault(x["replay_id"], []).append(f(x))
    lo, hi = boot(per, w, cl) if per else (None, None)
    return {"T": t_stat(per, w) if per else None, "lo": lo, "hi": hi, "rows": len(xs), "replays": len(per),
            "clusters": len({cl[r] for r in per})}


def season_rule(rows_by_season, f, w, cl):
    """ROADMAP §3 as PLAN §7 words it for T1: a season counts at SEASON_ROWS+ slice rows from SEASON_CLUSTERS+
    clusters; passes when the pooled slice has POOLED_ROWS+ rows, all three seasons count and none has T above 0.
    Returns (passes, {season: (stat, counts)})."""
    per = {}
    for s in SEASONS:
        xs = rows_by_season.get(s, [])
        st_ = stat(xs, f, w, cl) if xs else {"T": None, "rows": 0, "clusters": 0}
        per[s] = (st_, st_["rows"] >= SEASON_ROWS and st_["clusters"] >= SEASON_CLUSTERS)
    pooled = sum(v[0]["rows"] for v in per.values())
    ok = pooled >= POOLED_ROWS and all(c for _, c in per.values()) and all(v["T"] <= 0 for v, _ in per.values())
    return ok, per


def result_label(t1, t2, t1_6, t2_6, season_ok, sens):
    """Which of PLAN §7 Batch 2's three results a reading may be called. t1, t2: 3"+ stats; t1_6, t2_6: 6"+ stats;
    sens: ("pending" | "not separable" | stat of T2 without recognized and in_sample replays). Returns (n, words)."""
    def wholly_below(s, x=0.0):
        return s["hi"] is not None and s["hi"] < x

    def wholly_above(s, x=0.0):
        return s["lo"] is not None and s["lo"] > x
    if None in (t1["T"], t1["lo"]):
        return 3, "not decided (T1 has no rows)"
    one = (wholly_below(t1) and t2["lo"] is not None and not wholly_above(t2) and t1_6["T"] is not None
           and t1_6["T"] < 0 and t2_6["lo"] is not None and not wholly_above(t2_6) and season_ok)
    if one:
        if sens == "pending":
            return 1, ("the formula is the better starting point: PENDING, the leak forms are not all joined, so the "
                       "sensitivity check (T2 without recognized and in_sample replays) is not read yet")
        if sens == "not separable":
            return 1, ("the formula is the better starting point; sensitivity: not separable (under "
                       f"{SENS_CLUSTERS} clusters)")
        if sens["T"] is None or sens["T"] <= 0:
            return 1, "the formula is the better starting point"
    if t1["hi"] >= 0 and wholly_above(t1, -HALF_INCH):
        return 2, "no better than NBM"
    return 3, "not decided"


# ---------------------------------------------------------------- batch 2: the summary
def fmt_stat(s):
    if s["T"] is None:
        return "no rows"
    iv = "—" if s["lo"] is None else f"[{s['lo']:+.2f}, {s['hi']:+.2f}]"
    return f"T {s['T']:+.2f}\" 90% {iv}; rows {s['rows']}, replays {s['replays']}, clusters {s['clusters']}"


def fmt_share(s):
    if s["T"] is None:
        return "no rows"
    iv = "—" if s["lo"] is None else f"[{100 * s['lo']:.0f}%, {100 * s['hi']:.0f}%]"
    return f"{100 * s['T']:.0f}% 90% {iv}; rows {s['rows']}, replays {s['replays']}, clusters {s['clusters']}"


def hit(x, name):
    v = x[name]
    return 1.0 if v["lo"] <= x["obs"] <= v["hi"] else 0.0


def ranged(x, name):
    v = x[name]
    return v is not None and v["lo"] is not None and v["hi"] is not None


def membership3(xs, name, t):
    b = fo = ro = 0
    for x in xs:
        f, o = point(x, name) >= t, x["obs"] >= t
        b, fo, ro = b + (f and o), fo + (f and not o), ro + (o and not f)
    return f"both {b}, forecast only {fo}, reported only {ro} (rows {len(xs)})"


def within20(g, o):
    """The guess is within 20% of the report (the base is the report)."""
    return abs(g - o) <= 0.2 * o


def too_narrow(cov):
    """Cut (a): a range is too narrow when its coverage interval lies wholly below 80% (the interval's upper end, not
    the estimate)."""
    return cov["hi"] is not None and cov["hi"] < RANGE_TARGET


def moved_off_nbm(x, side):
    """Cut (c): the forecaster's number is 0.5"+ under NBM's (side "under") or 0.5"+ over it ("over")."""
    f, n = point(x, FC), point(x, NBM)
    return f <= n - HALF_INCH if side == "under" else f >= n + HALF_INCH


def sens_keep(leak):
    """The sensitivity table's rows: replays whose leak form says not recognized and that are not in_sample."""
    return lambda x: leak.get(x["replay_id"], {}).get("recognized") is False and not x["in_sample"]


def leak_lines(picks, rows, leak, resort):
    """Leak check lines: not-joined replays, recognized, season_named (logged, decides nothing), and the leak
    session's and the forecaster's share of D+1..D+3 guesses at the stratifier's site within 20%, side by side."""
    nj = sorted(r for r, v in leak.items() if not v["joined"])
    out = ["", "## Leak check (forecaster cuts only; NBM and the formula need none)", ""]
    out.append(f"- Leak forms not joined: {len(nj)}" + (f" ({', '.join(nj)}): not joined" if nj else "") + ".")
    out.append(f"- recognized (an amount or the character of days 1 to 3 from memory): "
               f"{sum(1 for v in leak.values() if v['recognized'])} of {sum(1 for v in leak.values() if v['joined'])} "
               "joined.")
    out.append(f"- season_named (logged; decides nothing): {sum(1 for v in leak.values() if v['season_named'])}.")
    lk, fc = [], []
    for p in picks:
        site = p["blend_site"]
        ob = [resort.get((RESORT_NAME[site], p["day"] + k * D1)) for k in SNOW_MORNINGS]
        if None in ob:
            continue
        o = sum(ob)
        v = leak.get(p["replay_id"], {})
        if v.get("guess") is not None:
            lk.append(within20(v["guess"], o))
        f1, f2 = (rows.get((p["replay_id"], site, ld), {}).get(FC) for ld in (1, 2))
        if f1 and f2:
            fc.append(within20(f1["ml"] + f2["ml"], o))
    sh = lambda v: f"{sum(v)} of {len(v)}" if v else "not computed"  # noqa: E731
    out.append(f"- D+1..D+3 snow at the stratifier's site within 20% of the report (a description): leak session "
               f"{sh(lk)}; forecaster {sh(fc)}.")
    return out


def summary2(rows, picks, shares_rows, leak, resort, notes=()):
    w, cl = replay_weights(picks, shares_rows), storm_clusters(picks)
    S = lambda xs, f: stat(xs, f, w, cl)  # noqa: E731
    d = lambda a, b: (lambda x: pair_d(x, a, b))  # noqa: E731
    T1 = (FORMULA, NBM)
    T2 = (FORMULA, FC)
    out = ["# Replay batch 2: formula, forecaster and raw NBM (summary; aggregates only)", "",
           f"Packet {INPUTS_VERSION2}. Statistic (research/PLAN.md §7 Batch 2): d = A's absolute error minus B's, inches "
           "(below 0: A closer); rows averaged within a replay, replays weighted by eligible region-days of their region "
           "and stratum over the replays drawn there (batch 2's own eligible list, strata_shares.csv, not §7's 894: T "
           f"is weighted to batch 2's eligible days); 90% interval from {BOOT_N} resamples (seed {SEED2}) of storm "
           f"clusters (issue days within {CLUSTER_GAP} days, any region, chained). Slices are unions: a row is in a "
           "comparison's slice if the report or either of its two most likely numbers reached the bar. Verdict sites: "
           "Alta, Jackson Hole, Grand Targhee, Steamboat, Arapahoe Basin (Jackson Hole and Steamboat: the resort "
           "headline). NBM pairs: exact tiling only. Archive NBM v4.1 to v4.3 and a thin packet.", ""]
    out += [f"- {n}" for n in notes] + ([""] if notes else [])
    c = lambda names, t, **k: union_rows(rows, names, t, **k)  # noqa: E731
    t1 = S(c(T1, 3.0), d(*T1))
    t2 = S(c(T2, 3.0), d(*T2))
    t1_6, t2_6 = S(c(T1, 6.0), d(*T1)), S(c(T2, 6.0), d(*T2))
    by_season = {s: [x for x in c(T1, 3.0) if x["season"] == s] for s in SEASONS}
    season_ok, per_season = season_rule(by_season, d(*T1), w, cl)
    joined = all(v["joined"] for v in leak.values()) and len(leak) == len(picks)
    keep_s = sens_keep(leak)
    t2_s = S(c(T2, 3.0, keep=keep_s), d(*T2)) if joined else None
    sens = "pending" if not joined else ("not separable" if t2_s["clusters"] < SENS_CLUSTERS else t2_s)
    n, words = result_label(t1, t2, t1_6, t2_6, season_ok, sens)
    out += ["## Primary", "",
            f"- **T1** (formula against raw NBM, 3\"+ union slice, NBM-pair rows; primary): {fmt_stat(t1)}.",
            f"- **T2** (formula against forecaster, 3\"+ union slice): {fmt_stat(t2)}.",
            f"- 6\"+: T1 {fmt_stat(t1_6)}; T2 {fmt_stat(t2_6)}.",
            f"- Season check on T1 (ROADMAP §3; a season counts at {SEASON_ROWS}+ rows from {SEASON_CLUSTERS}+ "
            f"clusters; all three must count and none be above 0; pooled {POOLED_ROWS}+ rows): "
            + ("passes" if season_ok else "does not pass") + "; "
            + "; ".join(f"{s} {fmt_stat(v)}{'' if ok else ' (does not count)'}" for s, (v, ok) in per_season.items()) + ".",
            f"- 2023-24 counts for the season check: {'yes' if per_season['2023-24'][1] else 'no'} "
            f"({per_season['2023-24'][0]['rows']} rows from {per_season['2023-24'][0]['clusters']} clusters; its "
            "eligible days hold few NBM pairs, so a season that does not count is a thin season, not the formula "
            "failing).",
            f"- Sensitivity, T2 without recognized and in_sample replays: "
            + ("PENDING (leak forms not joined)" if sens == "pending" else
               f"not separable ({t2_s['clusters']} clusters, under {SENS_CLUSTERS})" if sens == "not separable"
               else fmt_stat(t2_s)) + ".",
            "", f"**Result {n}: {words}.**", ""]
    if n == 3:
        out.append(f"Practical reading (labelled as one): T1 fell {'below' if (t1['T'] or 0) < 0 else 'at or above'} 0 "
                   f"and T2 {'below' if (t2['T'] or 0) < 0 else 'at or above'} 0; seasons with T1 below 0: "
                   f"{sum(1 for v, _ in per_season.values() if v['T'] is not None and v['T'] < 0)} of {len(SEASONS)}.")
    # (a) ranges
    out += ["", "## Cut (a): ranges (secondary; cannot make result 1)", ""]
    for name in (FC, FORMULA, F0):
        own = [x for x in rows.values() if x["site"] in VERDICT_SITES and x["obs"] is not None and ranged(x, name)
               and x[name]["ml"] >= 3.0]
        s_own = S(own, lambda x, n_=name: hit(x, n_))
        uni = [x for x in c((FC, FORMULA, NBM), 3.0) if ranged(x, name)]
        narrow = too_narrow(s_own)
        out.append(f"- {name} coverage on rows its own most likely put at 3\"+: {fmt_share(s_own)}"
                   + ("; too narrow" if narrow else "") + f". In the three-way 3\"+ union slice (lowered by its "
                   f"membership): {fmt_share(S(uni, lambda x, n_=name: hit(x, n_)))}.")
        if name != FC:
            pr = [x for x in c((name, FC), 3.0) if ranged(x, name) and ranged(x, FC)]
            isd = S(pr, lambda x, n_=name: interval_score(x[n_]["lo"], x[n_]["hi"], x["obs"])
                    - interval_score(x[FC]["lo"], x[FC]["hi"], x["obs"]))
            ok = s_own["hi"] is not None and not narrow and isd["hi"] is not None and isd["hi"] < 0
            out.append(f"  - interval score, {name} against forecaster (paired, 3\"+ union): {fmt_stat(isd)}"
                       + ("; supports taking the brief's range from the table" if ok else "") + ".")
    # (b) membership
    three = c((FC, FORMULA, NBM), 6.0)
    out += ["", "## Cut (b): membership, three-way union (a description)", ""]
    for t in (6.0, 12.0):
        xs3 = c((FC, FORMULA, NBM), t)
        out.append(f"- {t:g}\"+: " + "; ".join(f"{n_} {membership3(xs3, n_, t)}" for n_ in (FC, FORMULA, NBM)) + ".")
    out.append(f"- T1 and T2 at 6\"+: above. Three-way 6\"+ union rows: {len(three)}.")
    out.append("- The three-way union needs an NBM pair, so every Alta and Grand Targhee lead-2 row, and every lead-2 "
               "row in daylight time, is in none of these counts (the forecaster's and the formula's included).")
    # (c) the forecaster's move off NBM
    six = c((FC, NBM), 6.0)
    under = [x for x in six if moved_off_nbm(x, "under")]
    over = [x for x in six if moved_off_nbm(x, "over")]
    su, so = S(under, d(FC, NBM)), S(over, d(FC, NBM))
    out += ["", "## Cut (c): the forecaster's move off NBM, 6\"+ paired rows", "",
            f"- 0.5\"+ under NBM: {fmt_stat(su)}" + ("; the playbook pulls big days down" if su["lo"] is not None
                                                     and su["lo"] > 0 else "") + ".",
            f"- 0.5\"+ over NBM: {fmt_stat(so)}."]
    # (d) descriptions
    out += ["", "## Cut (d): seasons, regions, leads, sites (descriptions)", ""]
    for label, f_ in ([(f"season {s}", lambda x, s=s: x["season"] == s) for s in SEASONS]
                      + [(f"region {g}", lambda x, g=g: x["region"] == g) for g in REGIONS]
                      + [(f"lead {ld}", lambda x, ld=ld: x["lead"] == ld) for ld in (1, 2)]
                      + [(f"site {s} ({RESORT_NAME[s]})", lambda x, s=s: x["site"] == s) for s in VERDICT_SITES]):
        out.append(f"- {label}: T1 {fmt_stat(S([x for x in c(T1, 3.0) if f_(x)], d(*T1)))}; "
                   f"T2 {fmt_stat(S([x for x in c(T2, 3.0) if f_(x)], d(*T2)))}.")
    out.append(f"- Storms and replay units apart: T1 3\"+ holds {t1['replays']} replays in {t1['clusters']} clusters; "
               f"T2 {t2['replays']} replays in {t2['clusters']} clusters.")
    out += ["", "### Beside: Winter Park, Snowmass, Copper (no confirmed report clock; in no verdict)", ""]
    for s in BESIDE_SITES:
        out.append(f"- {s} ({RESORT_NAME[s]}): T1 {fmt_stat(S(c(T1, 3.0, sites=(s,)), d(*T1)))}; "
                   f"T2 {fmt_stat(S(c(T2, 3.0, sites=(s,)), d(*T2)))}.")
    # sensitivity table
    out += ["", "## Sensitivity (decides nothing; can remove a reading, never make one): forecaster cuts without "
            "recognized and in_sample replays", ""]
    if not joined:
        out.append("PENDING: not printed until every leak form is joined (an unfilled form is not joined, never \"no\").")
    else:
        for t in (3.0, 6.0):
            s_ = S(c(T2, t, keep=keep_s), d(*T2))
            out.append(f"- T2 {t:g}\"+: " + (f"not separable ({s_['clusters']} clusters, under {SENS_CLUSTERS})"
                                             if s_["clusters"] < SENS_CLUSTERS else fmt_stat(s_)) + ".")
        fco = [x for x in rows.values() if keep_s(x) and x["site"] in VERDICT_SITES and x["obs"] is not None
               and ranged(x, FC) and x[FC]["ml"] >= 3.0]
        out.append(f"- forecaster coverage, own 3\"+: {fmt_share(S(fco, lambda x: hit(x, FC)))}.")
        for name in (FORMULA, F0):
            pr = [x for x in c((name, FC), 3.0, keep=keep_s) if ranged(x, name) and ranged(x, FC)]
            isd = S(pr, lambda x, n_=name: interval_score(x[n_]["lo"], x[n_]["hi"], x["obs"])
                    - interval_score(x[FC]["lo"], x[FC]["hi"], x["obs"]))
            out.append(f"- cut (a) interval score, {name} against forecaster (paired, 3\"+ union): {fmt_stat(isd)}.")
        six_s = c((FC, NBM), 6.0, keep=keep_s)
        for side in ("under", "over"):
            out.append(f"- cut (c) 0.5\"+ {side} NBM: "
                       f"{fmt_stat(S([x for x in six_s if moved_off_nbm(x, side)], d(FC, NBM)))}.")
    out += leak_lines(picks, rows, leak, resort)
    return "\n".join(out) + "\n"


PUBLIC2_COLS = ["replay_id", "site", "lead", "region", "season", "stratum", "verdict_site", "reported",
                "t1_pair", "t1_union_3in", "t1_union_6in", "t2_union_3in", "t2_union_6in", "closer_t1", "closer_t2",
                "forecaster_hit", "formula_hit", "f0_hit"]
PRIVATE2_COLS = ["replay_id", "site", "lead", "obs", "nbm", "forecaster_ml", "forecaster_lo", "forecaster_hi",
                 "formula_ml", "formula_lo", "formula_hi", "formula_nbm_pair", "f0_ml", "f0_lo", "f0_hi"]


def public2_row(x):
    """Per-row public result: slice membership, which side was closer and hits; no amount, no error."""
    def ins(names, t):
        return yn(x["obs"] is not None and None not in [point(x, n) for n in names]
                  and (x["obs"] >= t or any(point(x, n) >= t for n in names)))

    def closer(a, b):
        if x["obs"] is None or point(x, a) is None or point(x, b) is None:
            return ""
        dd = pair_d(x, a, b)
        return "tie" if dd == 0 else (a if dd < 0 else b)
    return [x["replay_id"], x["site"], x["lead"], x["region"], x["season"], x["stratum"], yn(x["site"] in VERDICT_SITES),
            yn(x["obs"] is not None), yn(point(x, NBM) is not None and x[FORMULA] is not None),
            ins((FORMULA, NBM), 3.0), ins((FORMULA, NBM), 6.0), ins((FORMULA, FC), 3.0), ins((FORMULA, FC), 6.0),
            closer(FORMULA, NBM), closer(FORMULA, FC),
            *[yn(hit(x, n) == 1.0) if x["obs"] is not None and ranged(x, n) else "" for n in (FC, FORMULA, F0)]]


def private2_row(x):
    g = lambda v: "" if v is None else f"{v:.2f}"  # noqa: E731
    out = [x["replay_id"], x["site"], x["lead"], g(x["obs"]), g(x["nbm"])]
    for n in (FC, FORMULA, F0):
        v = x[n] or {}
        out += [g(v.get("ml")), g(v.get("lo")), g(v.get("hi"))] + ([yn(v.get("pair")) if v else ""] if n == FORMULA else [])
    return out


def cmd_score2(a):
    if inside_repo(a.private):
        raise SystemExit(f"refused: the private file {a.private} is inside a git checkout")
    picks = read_picks(a.picks)
    rows = assemble2(picks, read_dicts(a.rows), read_dicts(a.formula), read_dicts(a.baseline), read_resort(a.resort))
    leak = read_leak2(read_dicts(a.leak) if a.leak else [], picks)
    resort = read_resort(a.resort)
    ks = sorted(rows, key=lambda k: (k[0], k[1], k[2]))
    write_csv(a.private, PRIVATE2_COLS, [private2_row(rows[k]) for k in ks])
    write_csv(a.public, PUBLIC2_COLS, [public2_row(rows[k]) for k in ks])
    pathlib.Path(a.summary).write_text(summary2(rows, picks, read_dicts(a.shares), leak, resort))
    print(f"scored {len(rows)} batch 2 rows; private {a.private}; public {a.public}; summary {a.summary}")



def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("eligible")
    e.add_argument("--rd", required=True)
    e.add_argument("--out", required=True)
    for name in ("pick", "packet", "baseline"):
        s = sub.add_parser(name)
        s.add_argument("--rd", required=True)
        s.add_argument("--main", required=True)
        s.add_argument("--out", required=True)
        s.add_argument("--cache")
        s.add_argument("--code", help="short SHA of the replay.py commit, recorded in manifest.json")
    c = sub.add_parser("cases")
    c.add_argument("--main", required=True)
    c.add_argument("--picks", required=True)
    c.add_argument("--replay-id", required=True)
    c.add_argument("--out", required=True)
    s = sub.add_parser("score")
    for k in ("rows", "picks", "baseline", "snotel", "main", "private", "public", "summary"):
        s.add_argument(f"--{k}", required=True)
    s.add_argument("--resort", action="append", required=True)
    s.add_argument("--shares")
    s.add_argument("--stakes", help="research-data stakes/resort_days_6in.csv: an amount is public only if it is there")
    s.add_argument("--leak", help="leak check file: replay_id, recognized, leak_guess_within_20pct")
    # batch 2 (PLAN §7 "Batch 2")
    e2 = sub.add_parser("eligible2")
    e2.add_argument("--rd", required=True)
    e2.add_argument("--batch1", required=True, help="batch 1 picks.csv (replay-data replay/picks.csv)")
    e2.add_argument("--elig1", help="§7's committed eligible.csv; without it §7's list is rebuilt from RD")
    e2.add_argument("--out", required=True)
    for name in ("pick2", "packet2"):
        s2 = sub.add_parser(name)
        s2.add_argument("--rd", required=True)
        s2.add_argument("--main", required=True)
        s2.add_argument("--out", required=True)
        s2.add_argument("--cache")
        s2.add_argument("--code", help="short SHA of the replay.py commit, recorded in manifest.json")
    fr = sub.add_parser("formula-rows")
    for k in ("packets", "sets", "picks", "out"):
        fr.add_argument(f"--{k}", required=True)
    lf = sub.add_parser("leak-form")
    lf.add_argument("--picks", required=True)
    lf.add_argument("--out", required=True)
    s3 = sub.add_parser("score2")
    for k in ("rows", "formula", "picks", "baseline", "shares", "main", "private", "public", "summary"):
        s3.add_argument(f"--{k}", required=True)
    s3.add_argument("--resort", action="append", required=True)
    s3.add_argument("--leak", help="the filled leak form (LEAK2_COLS); without it every replay is not joined")
    a = ap.parse_args(argv)
    {"eligible": cmd_eligible, "pick": cmd_pick, "packet": cmd_packet, "baseline": cmd_baseline, "cases": cmd_cases,
     "score": cmd_score, "eligible2": cmd_eligible2, "pick2": cmd_pick2, "packet2": cmd_packet2,
     "formula-rows": cmd_formula_rows, "leak-form": cmd_leak_form, "score2": cmd_score2}[a.cmd](a)


if __name__ == "__main__":
    main()
