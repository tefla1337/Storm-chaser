#!/usr/bin/env python3
"""Blind replay of the forecaster (research/PLAN.md section 7): picker, packet builder, the Blend baseline and the
scorer. Standard library, plus pygrib/numpy for `asnow` only.

  pick    --rd RD --main MAIN --out DIR            picks.csv, strata_shares.csv (main pick reads no observation;
                                                   the surprise set reads the public stakes file only)
  packet  --rd RD --main MAIN --out DIR [--cache C] packets/<id>.md + .json, manifest.json (needs picks.csv in DIR)
  asnow   --rd RD --main MAIN --out DIR            baseline.csv: the Blend's own snow and qmd water for the rows
  cases   --main MAIN --picks picks.csv --replay-id R01 --out DIR   a copy of cases/ for one replay, minus its
                                                   excluded cases (their ids carry years, so no packet lists them)
  score   --rows R --picks P --baseline B --snotel S --resort F [--resort F2] --main MAIN
          --private OUT_PRIVATE --public OUT_PUBLIC --summary OUT_MD
RD = a checkout of the research-data branch (blend/, backtest/, hrrr/, stakes/); MAIN = a checkout of this repo.

UNIT (PLAN §7): a replay = one region and one issue day D, issued as at 09:30 MT on D. Per site two rows: lead 1 =
report morning D+1; lead 2 = report mornings D+2 and D+3 summed. Water rows: SNOTEL calendar days D+1, and D+2..D+3.

ELIGIBLE ISSUE DAY (the rule named here; nothing else filters): D in Dec 1 .. Mar 31 of 2023-24, 2024-25, 2025-26,
and (a) the stored Blend qmd run of D (06z, or the 00z fallback blend_archive_fetch logged) has the 24 h p50 for the
three periods ending 12Z on D+1, D+2, D+3 at every site of the region; (b) the stored Blend core run of D exists;
(c) IFS 0.25 and GEM daily water at leads 1 and 2 (the mornings D+1, D+2) rebuild with backtest_score.assemble at
every site of the region. (c) puts 2023-24's first eligible days in late January / early February (the stitched
archive starts 2024-01-19 GEM, 2024-02-03 IFS; backtest_fetch.PREV_FROM).

STRATUM (PLAN §7, read at issue, never the outcome): x = the Blend's p50 water summed over those three periods, in
inches, at the region's "largest site", read here as the site with the LARGEST x in the region (PLAN does not say
which site; one value per region-day, so a storm at any site of the region counts). dry x < 0.10, light 0.10 <= x
< 0.50, storm x >= 0.50.

PICK (seed 20261217): per region (Utah, Jackson, Colorado in that order), strata storm, light, dry in that order
(rarest first), quotas 5 / 4 / 3. Within a stratum the eligible days are sorted by date and shuffled once; first one
day per season (2023-24, 2024-25, 2025-26 in that order), then the rest in shuffled order; a day is taken only if
it is at least MIN_GAP (5) days from every day already taken in the region. Surprise set (separate, never pooled):
eligible days with x < 0.50 and a report of 6"+ in research-data stakes/resort_days_6in.csv at one of the region's
resorts (SURPRISE_RESORTS) on a report morning D+1..D+3; 4 per region, one per season first, the same spacing
against both sets. Replay ids R01.. are given in a shuffled order across both sets, so an id says nothing about
date, region or set. Shares: each stratum's share of all eligible issue days, per region and season and pooled
(strata_shares.csv), for reweighting.

PACKET (PLAN §7 "What the forecaster gets"): no year anywhere; dates are "Dec 14 (day 0)". Inputs, all stored or
public, none valid after issue from an observation:
  Blend   qmd p10/p50/p90 24 h water and core 6 h deterministic water, from the STORED runs of D (qmd 06z, core 07z,
          or their logged 00z/01z fallbacks): the newest runs the research archive holds before issue. NOTE: these are
          ~9.5 h older than the 12z run a live 09:30 brief could read (a deviation from "last run before issue").
  IFS 0.25, GEM daily water per ski morning (24 h to 12Z = 5 am MST) at leads 1..6, GFS at leads 1..2 only
          (backtest_score refuses GFS 3+); "~" = an hour came from a newer run than the 06 MT cutoff allows.
  HRRR    00z and 12z runs of D at the region's SNOTEL points and resort points (research-data hrrr/), window totals.
  700 hPa lead-0 GFS analysis (backtest l0_700) at the sites, from 00 MT on day -2 to the last hour before issue.
  SNOTEL  daily new water (accumulated-precip difference), SWE and depth through day -1 (AWDB DAILY, periodRef
          END: the value at the end of the date, about midnight before day 0's morning).
  NWS AFD the region's offices' area forecast discussion entered last before 09:30 MT on D (IEM AFOS), with years,
          weekdays and MST/MDT replaced (scrub_afd). Offices from the NWS grid each site falls in (flow branch
          latest/nws.md, fetch_nws.py): CLN SLC; JHRV, GTFM RIW; STORM, SMASS GJT; CABTP, SCEC2, CO070 BOU.
  cases   the packet lists the case ids of the region whose dates fall within 14 days of D: they are not given
          (`cases` builds the copy); `in_sample` = that list is not empty.
Missing in every packet (named): MISSING_ALWAYS.

BASELINE (`asnow`, PLAN §7 "Baseline, the raw Blend"): the same runs the packet holds. Snow: the core run's own
24 h ASNOW (deterministic record, plus its 10/50/90% levels) for the period ending 12Z on each report morning
M = D+1..D+3 (one record per morning: "L-24 - L hour acc"). Report morning M at a resort = the 24 h ending at its
report_mt (obs.json); the NBM period is the 24 h ending 12Z on M (05:00 MST): offset_h = report end - 12Z, i.e.
Alta 04:00 MST -1 h, 05:00 MST 0, 05:00 MDT -1 h, Targhee 07:00 +2 h (+1 MDT); sites with no report_mt (Winter
Park, Snowmass) are mapped as 05:00 and marked clock=assumed. Water: qmd p10/p50/p90 for the same mornings (context)
and, for the water rows, per SNOTEL day S (08Z S to 08Z S+1) the qmd period ending 06Z S+1 (-2 h) where the run has
it (leads to f090), else the one ending 12Z S+1 (+4 h). A multi-period sum of p10s (p90s) is not the p10 (p90) of the
sum: the Blend's range for a lead-2 row is wider than its true 80% range (stated in the summary).

SCORE: the live rules (score_forecasts.py): snow against the resort's own report on reported mornings only (any
morning missing or not "reported" makes the row unscorable), counted only with explicit snow_lo..snow_hi; hit =
lo <= obs <= hi; water against the mean of the site's SNOTEL stations (a day missing at any station: unscorable).
Slices, lead slices, independent storms and statuses: PR 51's (score_forecasts.py "Slices"), imported when that
code is present, else the mirror below (test_replay.py checks they agree when both exist). Votes: each storm casts
one vote, the majority of its rows (an even split is tied and dropped); a row under 1" both ways votes with its own
replay. Exact two-sided binomial on non-tied votes: hit against 0.8, over/under and closer-than-Blend against 0.5.
FINDING = slice at reading size (30 rows, 30 storms), 20+ non-tied votes, P < 0.05 AND ROADMAP §3's
season-by-season check passes; anything else is a description.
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
                  "the NWS point forecast", "the Blend's own snowfall", "the 12z Blend run (the packet's Blend is "
                  "the stored 06z qmd / 07z core run)"]
INPUTS_VERSION = "replay-v1"
IFS, GEM, GFS = "ecmwf_ifs025", "gem_global", "gfs_global"
MODEL_LEADS = {IFS: range(1, 7), GEM: range(1, 7), GFS: range(1, 3)}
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
def eligibility(qmd, core, models, days_by_season=None):
    """[{region, day, season, x_in, site_max, stratum}] for eligible days, and {reason: count} for the rest.
    Reads Blend and model forecasts only: never an observation."""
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
                if q is None:
                    reason = "no stored Blend qmd run"
                elif any(v is None for v in xs.values()):
                    reason = "Blend qmd p50 missing for a morning"
                elif day not in core:
                    reason = "no stored Blend core run"
                else:
                    for m in (IFS, GEM):
                        if any(model_morning(m, models[m][s], day, lead) is None for s in sites for lead in (1, 2)):
                            reason = f"{bs.MODELS[m]['label']} lead 1-2 missing"
                            break
                if reason:
                    why[(region, reason)] = why.get((region, reason), 0) + 1
                    continue
                smax = max(sites, key=lambda s: (xs[s], -sites.index(s)))
                x = xs[smax]
                elig.append({"region": region, "day": day, "season": season, "x_in": round(x, 3), "site_max": smax,
                             "stratum": stratum_of(x)})
    return elig, why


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


def cmd_pick(a):
    rd = pathlib.Path(a.rd)
    qmd, core = load_blend(rd, "qmd"), load_blend(rd, "core")
    models = load_models(rd / "backtest", [s for ss in REGIONS.values() for s in ss], (IFS, GEM))
    elig, why = eligibility(qmd, core, models)
    main, short = pick_main(elig)
    surprise = pick_surprise(elig, main, load_stakes(rd / "stakes" / "resort_days_6in.csv"))
    allp = main + surprise
    order = list(range(len(allp)))
    random.Random(f"{SEED}:ids").shuffle(order)
    spans = case_spans(a.main)
    rows = []
    for n, i in enumerate(order, 1):
        e = allp[i]
        near = cases_near(spans, e["region"], e["day"])
        rows.append([f"R{n:02d}", e["set"], e["region"], e["day"].isoformat(), e["season"], e["stratum"],
                     f"{e['x_in']:.2f}", e["site_max"], qmd[e["day"]]["cycle"], core[e["day"]]["cycle"],
                     "yes" if near else "no", ";".join(near), e.get("trigger", "")])
    rows.sort(key=lambda r: r[0])
    out = pathlib.Path(a.out)
    write_csv(out / "picks.csv", PICK_COLS, rows)
    write_csv(out / "strata_shares.csv", ["region", "season", "stratum", "eligible_days", "all_eligible_days", "share"],
              shares(elig))
    print(f"eligible region-days: {len(elig)}; main {len(main)}, surprise {len(surprise)}")
    for (region, reason), k in sorted(why.items()):
        print(f"  not eligible: {region}: {reason}: {k}")
    for s in short:
        print(f"  SHORT: {s}")
    return rows


# ---------------------------------------------------------------- AFD
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
ABBR = {"Mon": 0, "Tue": 1, "Tues": 1, "Wed": 2, "Thu": 3, "Thur": 3, "Thurs": 3, "Fri": 4, "Sat": 5, "Sun": 6}
UNIT_AFTER = r"(?![ \t]*(?:ft|feet|foot|m\b|meters?|mb|hpa|j/kg|kts?\b|knots|utc|z\b|mst|mdt|mt\b|pst|am\b|pm\b|'|\"|in\b|inch))"
YEAR_RE = re.compile(r"(?<![\d/.-])(?:19[5-9]\d|20[0-4]\d)(?!\d)" + UNIT_AFTER, re.I)
SLASH_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b")
ISO_DATE_RE = re.compile(r"\b(?:19|20)\d\d-(\d\d)-(\d\d)\b")


def weekday_map(issued_local_date, day0, span=7):
    """{weekday index: 'day N'} for the `span` days from the AFD's own local date, numbered from the issue day."""
    return {(issued_local_date + k * D1).weekday(): f"day {(issued_local_date + k * D1 - day0).days}"
            for k in range(span)}


def scrub_afd(text, issued_local_date, day0):
    """Removes the year from an AFD: 4-digit years (not followed by a unit), m/d/yy dates, ISO dates; replaces
    weekday names with '[day N]' (counted from the issue day; a name maps to the next such day from the AFD's own
    date, so a reference to a past weekday reads as a future day) and MST/MDT with MT."""
    wm = weekday_map(issued_local_date, day0)
    t = ISO_DATE_RE.sub(lambda m: f"{int(m.group(1))}/{int(m.group(2))}", text)
    t = SLASH_DATE_RE.sub(lambda m: f"{m.group(1)}/{m.group(2)}", t)
    t = YEAR_RE.sub("[year]", t)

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


def leaks(text):
    """Year-like strings left in a text, for the packet check (YEAR_RE's own exceptions apply)."""
    return YEAR_RE.findall(text)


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


def build_packet(pick, ctx):
    """(markdown, json-able dict) for one pick. ctx holds loaded data and fetch hooks."""
    day, region, rid = pick["day"], pick["region"], pick["replay_id"]
    sites = region_sites(ctx["obs"], region)
    codes = [s["code"] for s in sites]
    missing = list(MISSING_ALWAYS)
    L = lambda d: day_label(d, day)  # noqa: E731
    T = lambda t: time_label(t, day)  # noqa: E731
    pj = {"replay_id": rid, "region": region, "issue": T(issue_utc(day)), "inputs": INPUTS_VERSION, "sites": sites}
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

    # Blend qmd
    q = ctx["qmd"].get(day)
    cyc = q["cycle"] if q else None
    md += ["", f"## National Blend (NBM) 24 h water percentiles, run {T(run_start(day, cyc)) if q else '—'}", ""]
    bl = {}
    if not q:
        missing.append("Blend qmd run")
    else:
        md.append("| Site | 24 h ending | p10 | p50 | p90 |")
        md.append("|---|---|---|---|---|")
        r0 = run_start(day, cyc)
        for c in codes:
            for k in range(1, 8):
                for end in (z(day + (k - 1) * D1, 0) + D1, z(day + k * D1, 12)):
                    if end <= r0:
                        continue
                    v = q["vals"].get((c, qmd_lead(r0, end)))
                    if v and None not in v:
                        md.append(f"| {c} | {T(end)} | {v[0] / MM:.2f} | {v[1] / MM:.2f} | {v[2] / MM:.2f} |")
                        bl.setdefault(c, []).append({"end": T(end), "p10": round(v[0] / MM, 3),
                                                     "p50": round(v[1] / MM, 3), "p90": round(v[2] / MM, 3)})
    pj["blend_qmd"] = {"run": T(run_start(day, cyc)) if q else None, "periods": bl}

    co = ctx["core"].get(day)
    md += ["", "## National Blend 6 h water (deterministic), by report morning (24 h to 5 am MST)", ""]
    cj = {}
    if not co:
        missing.append("Blend core run")
    else:
        r0 = run_start(day, co["cycle"])
        md[-2] += f", run {T(r0)}"
        md += ["| Site | Morning | 5-11 am | 11 am-5 pm | 5-11 pm | 11 pm-5 am | 24 h |", "|---|---|---|---|---|---|---|"]
        for c in codes:
            for k in range(1, 8):
                ends = [z(day + (k - 1) * D1, 18), z(day + k * D1, 0), z(day + k * D1, 6), z(day + k * D1, 12)]
                vals = [co["vals"].get((c, qmd_lead(r0, e))) for e in ends]
                tot = None if None in vals else sum(vals) / MM
                md.append(f"| {c} | {L(day + k * D1)} | " + " | ".join(fmt(None if v is None else v / MM) for v in vals)
                          + f" | {fmt(tot)} |")
                cj.setdefault(c, []).append({"morning": L(day + k * D1), "six_hourly": [None if v is None else round(v / MM, 3) for v in vals]})
    pj["blend_core"] = cj

    # global models
    md += ["", "## Global models: water per report morning (24 h to 5 am MST), at the site's grid point", "",
           "Stitched from Open-Meteo's archive as the backtest does; `~` = some hours came from a run newer than "
           "06:00 MT on day 0 allows (approximate); `refused` = lead not trusted in the archive.", "",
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
                if r is None:
                    cells.append("—")
                    missing.append(f"{bs.MODELS[m]['label']} {c} {L(day + k * D1)}")
                    mj.setdefault(c, {}).setdefault(bs.MODELS[m]["label"], []).append(None)
                else:
                    cells.append(("~" if r["approximate"] else "") + f"{r['mm'] / MM:.2f}")
                    mj.setdefault(c, {}).setdefault(bs.MODELS[m]["label"], []).append(
                        {"in": round(r["mm"] / MM, 3), "approximate": r["approximate"]})
            md.append(f"| {c} | {bs.MODELS[m]['label']} | " + " | ".join(cells) + " |")
    pj["models"] = mj

    # HRRR
    season = season_of(day)
    hr = ctx["hrrr"](season, day)
    points = [t["triplet"] for s in sites for t in s["stations"]] + HRRR_RESORT_POINTS[region]
    md += ["", "## HRRR runs of day 0: water and model snow (10:1-free, the model's own) at points", "",
           "| Point | Run | Window | Water | Model snow (in) |", "|---|---|---|---|---|"]
    hj = []
    for cy in (0, 12):
        run = z(day, cy)
        key = f"{day:%Y%m%d}{cy:02d}"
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

    # 700 hPa analysis before issue
    md += ["", "## 700 hPa at the sites (GFS lead-0 analysis, every 3 h, up to issue)", "",
           "| Site | Time | Temp °C | Wind kt | Dir ° |", "|---|---|---|---|---|"]
    start = dt.datetime(day.year, day.month, day.day, tzinfo=MT).astimezone(UTC) - 2 * D1
    cut = issue_utc(day)
    lj = {}
    for c in codes:
        l0 = ctx["l0"](c)
        t = start
        n = 0
        while t <= cut:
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
        text = scrub_afd(raw, t.astimezone(MT).date(), day)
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
    """Refuses a packet showing the year: the issue season's years, any ISO date, or a year-like string."""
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
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    picks = read_picks(out / "picks.csv")
    obs_cfg = json.loads((pathlib.Path(a.main) / "pipeline" / "obs.json").read_text())
    sites = [s for ss in REGIONS.values() for s in ss]
    models = load_models(rd / "backtest", sites)
    refused = {m: set(bs.refused_leads(m, bs.gate_columns(rd / "backtest", m))) for m in (IFS, GEM, GFS)}
    l0 = {}
    hrrr_cache = {}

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
    pdir = out / "packets"
    pdir.mkdir(parents=True, exist_ok=True)
    manifest = {"inputs": INPUTS_VERSION, "seed": SEED, "packets": {}}
    for p in picks:
        md, pj = build_packet(p, ctx)
        bad = check_packet(md, pj, p["day"])
        if bad:
            raise SystemExit(f"{p['replay_id']}: packet shows the year ({bad}); not written")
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


# ---------------------------------------------------------------- cmd: asnow (Blend baseline)
BASE_COLS = ["replay_id", "region", "issue_date", "site", "kind", "date", "nbm_run", "lead_h", "valid_start_utc",
             "valid_end_utc", "offset_h", "clock", "asnow_in", "asnow_p10_in", "asnow_p50_in", "asnow_p90_in",
             "qmd_p10_in", "qmd_p50_in", "qmd_p90_in"]


def report_end_utc(report_mt, m):
    """(UTC end of report morning M, clock). report_mt 'HH:MM' (Mountain local) or 'HH:MM MST' (standard all year);
    a site with none is mapped as 05:00 local and marked 'assumed'."""
    clock = "stated"
    if not report_mt:
        report_mt, clock = "05:00", "assumed"
    hh, mm = (int(x) for x in report_mt.split()[0].split(":"))
    tz = dt.timezone(dt.timedelta(hours=-7)) if report_mt.endswith("MST") else MT
    return dt.datetime(m.year, m.month, m.day, hh, mm, tzinfo=tz).astimezone(UTC), clock


def asnow_records(recs, lead):
    """{name: record} for the 24 h ASNOW ending at `lead`: 'bare' (ftime 'A-B hour acc fcst', no label: the
    deterministic record, template 4.8) and p10/p50/p90 (ftime 'A-B hour acc@(fcst,dt=24 hour),...', label 'N% level').
    Probability records ('prob >x') are skipped. Raises if the bare record is absent or any wanted one is listed twice."""
    out = {}
    for r in recs:
        if r["var"] != "ASNOW" or r["level"] != "surface":
            continue
        m = re.match(r"(\d+)-(\d+) hour acc", r["ftime"])
        if not m or (int(m.group(1)), int(m.group(2))) != (lead - 24, lead):
            continue
        name = None
        if r["ftime"].endswith("hour acc fcst") and r["extra"] == "":
            name = "bare"
        elif "acc@" in r["ftime"]:
            lv = re.fullmatch(r"(\d+)% level", r["extra"])
            if lv and int(lv.group(1)) in (10, 50, 90):
                name = f"p{lv.group(1)}"
        if name is None:
            continue
        if name in out:
            raise ValueError(f"ASNOW {name} ending f{lead:03d} listed twice")
        out[name] = r
    if "bare" not in out:
        raise ValueError(f"no deterministic 24 h ASNOW ending f{lead:03d}")
    return out


def decode_asnow(msg, run, lead, pct, grid):
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    got = (g.analDate, g["stepUnits"], g["startStep"], g["endStep"])
    if got != (run, 1, lead - 24, lead):
        raise ValueError(f"message is {got}, wanted {run} {lead - 24}-{lead} h")
    # GRIB2 0/1/29 is "total snowfall" in metres (WMO table 4.2); pygrib's tables print its units as "unknown"
    if (g["discipline"], g["parameterCategory"], g["parameterNumber"]) != (0, 1, 29):
        raise ValueError(f"parameter {g['discipline']}/{g['parameterCategory']}/{g['parameterNumber']} is not 0/1/29")
    if pct is not None and int(g["percentileValue"]) != pct:
        raise ValueError(f"percentile {g['percentileValue']} != {pct}")
    if pct is None and g["productDefinitionTemplateNumber"] != 8:
        raise ValueError("expected a plain forecast (template 4.8)")
    pts = grid.locate(g)
    v = g.values
    return {c: (None if np.ma.is_masked(v[p["ij"]]) else float(v[p["ij"]])) for c, p in pts.items()}


def cmd_asnow(a):
    import blend_archive_fetch as baf
    rd, out = pathlib.Path(a.rd), pathlib.Path(a.out)
    picks = read_picks(out / "picks.csv")
    obs_cfg = json.loads((pathlib.Path(a.main) / "pipeline" / "obs.json").read_text())
    flow_sites = json.loads((pathlib.Path(a.main) / "pipeline" / "flow.json").read_text())["sites"]
    qmd, core = load_blend(rd, "qmd"), load_blend(rd, "core")
    client, grid = baf.Client(threads=4), baf.Grid(flow_sites)
    rows = []
    for p in picks:
        day = p["day"]
        cyc = core[day]["cycle"]
        run = dt.datetime(day.year, day.month, day.day, int(cyc))
        snow = {}
        for k in (1, 2, 3):
            lead = 24 * k + 12 - int(cyc)
            path = baf.file_path(day, cyc, "core", lead)
            recs = asnow_records(baf.parse_idx(client.get(path + ".idx").decode()), lead)
            for name, r in recs.items():
                vals = decode_asnow(client.get(path, r["offset"], r["end"]), run, lead,
                                    None if name == "bare" else int(name[1:]), grid)
                snow[(k, name)] = vals
            snow[(k, "lead")] = lead
        q = qmd[day]
        r0 = run_start(day, q["cycle"])
        for site in REGIONS[p["region"]]:
            prim = next(r for r in obs_cfg["reports"][site] if r.get("primary"))
            for k in (1, 2, 3):
                m = day + k * D1
                end, clock = report_end_utc(prim.get("report_mt"), m)
                nb_end = z(m, 12)
                qv = qmd_morning(q, day, site, k) or (None, None, None)
                sv = [snow.get((k, n), {}).get(site) for n in ("bare", "p10", "p50", "p90")]
                rows.append([p["replay_id"], p["region"], p["issue_date"], site, "morning", m.isoformat(),
                             f"{day:%Y%m%d}{cyc}z core", snow[(k, "lead")], (nb_end - 24 * H).strftime("%Y-%m-%dT%HZ"),
                             nb_end.strftime("%Y-%m-%dT%HZ"), int((end - nb_end).total_seconds() // 3600), clock,
                             *["" if v is None else f"{v * 39.3701:.2f}" for v in sv],
                             *["" if v is None else f"{v / MM:.3f}" for v in qv]])
                lead, off = snotel_day_lead(q["cycle"], day, m)
                qv = q["vals"].get((site, lead)) or (None, None, None)
                e = r0 + lead * H
                rows.append([p["replay_id"], p["region"], p["issue_date"], site, "snotel_day", m.isoformat(),
                             f"{day:%Y%m%d}{q['cycle']}z qmd", lead, (e - 24 * H).strftime("%Y-%m-%dT%HZ"),
                             e.strftime("%Y-%m-%dT%HZ"), off, "snotel", "", "", "", "",
                             *["" if v is None else f"{v / MM:.3f}" for v in qv]])
        print(f"{p['replay_id']}: ASNOW {day} {cyc}z done ({client.requests} requests, {client.bytes / 1e6:.0f} MB)", flush=True)
    write_csv(out / "baseline.csv", BASE_COLS, rows)


# ---------------------------------------------------------------- scoring
# ---- RESORT RECORD MAPPING: adjust to the real header of private/resort_daily_snow*.csv ----
# The reader takes one row per resort per report morning. Keys are what the scorer needs; values are the
# column names in the file. "status" may be None: then a row with a number counts as reported and a blank as missing.
RESORT_COLUMNS = {"resort": "resort", "date": "date", "snow": "snow_in", "status": "status"}
RESORT_STATUS_OK = {"reported"}        # status values that count as a verified report (anything else: unscorable)
# The name each site's scored stake has in the resort record (obs.json "reports" primary entry).
RESORT_NAME = {"CLN": "Alta", "JHRV": "Jackson Hole Rendezvous Bowl", "GTFM": "Grand Targhee",
               "STORM": "Steamboat Summit", "CABTP": "Winter Park", "SCEC2": "Arapahoe Basin",
               "CO070": "Copper Mountain", "SMASS": "Aspen Snowmass"}
# ---- end of mapping ----

try:  # PR 51's definitions, when merged (score_forecasts.py "Slices")
    from score_forecasts import (SLICE_BIG, SLICE_WET, SLICE_LEADS, SLICE_THIN, READING_ROWS, READING_STORMS,  # noqa: E402
                                 SLICE_REGION, lead_slice)
    SLICES_FROM = "score_forecasts.py"
except ImportError:  # mirror of PR 51 (scorecard/slices, 4e57acd); test_replay.py compares when both exist
    SLICE_BIG, SLICE_WET = 6.0, 1.0
    SLICE_LEADS = (("lead 1", 1, 1), ("lead 2-3", 2, 3), ("lead 4-7", 4, 7))
    SLICE_THIN, READING_ROWS, READING_STORMS = 20, 30, 30
    SLICE_REGION = dict(bs.REGION)
    SLICES_FROM = "mirror of PR 51"

    def lead_slice(lead):
        for name, a_, b_ in SLICE_LEADS:
            if a_ <= lead <= b_:
                return name
        return None


def in_amount_slice(x, t):
    """PR 51: forecast snow_ml or reported snow over the row's mornings at t inches or more."""
    return (x["snow_ml"] is not None and x["snow_ml"] >= t) or x["obs_snow"] >= t


def storm_ids(rows):
    """PR 51 storm_ids: per region, runs of consecutive report mornings holding a 1"+ row; rows under 1" both ways
    get none. Keys: x['key']."""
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


def binom_p(k, n, p):
    """Exact two-sided binomial P (sum of outcomes no more likely than k)."""
    if n == 0:
        return None
    pr = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return min(1.0, sum(x for x in pr if x <= pr[k] * (1 + 1e-9)))


def votes(xs, unit, test):
    """(yes, no) storm-majority votes: test(x) -> True/False/None (None: no vote from that row)."""
    by = {}
    for x in xs:
        v = test(x)
        if v is not None:
            by.setdefault(unit[x["key"]], []).append(v)
    yes = sum(1 for vs in by.values() if sum(vs) * 2 > len(vs))
    no = sum(1 for vs in by.values() if sum(vs) * 2 < len(vs))
    return yes, no


def status(n, storms):
    if n < SLICE_THIN:
        return "thin: counts only"
    return "reading size" if n >= READING_ROWS and storms >= READING_STORMS else "description"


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


def read_resort(paths, cols=None, ok=None):
    cols, ok = cols or RESORT_COLUMNS, ok or RESORT_STATUS_OK
    out = {}
    for p in paths:
        with open(p) as fh:
            for r in csv.DictReader(fh):
                st = r.get(cols["status"], "").strip().lower() if cols.get("status") else None
                v = nnum(r.get(cols["snow"]))
                good = v is not None and (st is None or st in ok)
                out[(r[cols["resort"]].strip(), dt.date.fromisoformat(r[cols["date"]].strip()))] = v if good else None
    return out


def snotel_new_water(path):
    acc = {}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            if r["prec"] != "":
                acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"])
    return {t: bs.snotel_water(a) for t, a in acc.items()}


def score_rows(rows, picks, base, resort, water, obs_cfg):
    """Scores replay rows. Returns the per-row dicts (exact numbers: private)."""
    pk = {p["replay_id"]: p for p in picks}
    stations = {s["code"]: [t["triplet"] for t in s["stations"]] for s in obs_cfg["sites"]}
    bmorn = {(b["replay_id"], b["site"], b["date"]): b for b in base if b["kind"] == "morning"}
    bday = {(b["replay_id"], b["site"], b["date"]): b for b in base if b["kind"] == "snotel_day"}
    out = []
    for i, r in enumerate(rows):
        p = pk[r["replay_id"]]
        d0 = p["day"]
        x = {"key": i, "replay_id": r["replay_id"], "site": r["site"], "set": p["set"], "season": p["season"],
             "stratum": p["stratum"], "region": p["region"], "recognized": (r.get("recognized") or "").lower() == "yes",
             "in_sample": (r.get("in_sample") or p["in_sample"]).lower() == "yes", "method": r.get("method", ""),
             "snow_ml": nnum(r.get("snow_ml")), "snow_lo": nnum(r.get("snow_lo")), "snow_hi": nnum(r.get("snow_hi")),
             "reason": ""}
        x["snow_from"], x["snow_to"] = resolve_day(r["snow_from"], d0), resolve_day(r["snow_to"], d0)
        x["start"], x["end"] = resolve_day(r["start"], d0), resolve_day(r["end"], d0)
        x["lead"] = (x["snow_from"] - d0).days
        mornings = [x["snow_from"] + n * D1 for n in range((x["snow_to"] - x["snow_from"]).days + 1)]
        obs = [resort.get((RESORT_NAME[r["site"]], m)) for m in mornings]
        ranged = None not in (x["snow_ml"], x["snow_lo"], x["snow_hi"]) and x["snow_lo"] <= x["snow_hi"]
        x["counted"] = ranged and None not in obs
        if not ranged:
            x["reason"] = "no snow range"
        elif None in obs:
            x["reason"] = "a morning not reported"
        x["obs_snow"] = sum(obs) if x["counted"] else None
        bs_ = [bmorn.get((r["replay_id"], r["site"], m.isoformat())) for m in mornings]
        x["blend_snow"] = None if None in bs_ or any(b["asnow_in"] == "" for b in bs_) else sum(float(b["asnow_in"]) for b in bs_)
        bp = None if None in bs_ or any(b["asnow_p10_in"] == "" or b["asnow_p90_in"] == "" for b in bs_) else (
            sum(float(b["asnow_p10_in"]) for b in bs_), sum(float(b["asnow_p90_in"]) for b in bs_))
        if x["counted"]:
            o = x["obs_snow"]
            x["hit"] = x["snow_lo"] <= o <= x["snow_hi"]
            x["err"] = x["snow_ml"] - o
            x["blend_err"] = None if x["blend_snow"] is None else x["blend_snow"] - o
            x["closer"] = None if x["blend_err"] is None or abs(x["err"]) == abs(x["blend_err"]) else abs(x["err"]) < abs(x["blend_err"])
            x["blend_hit"] = None if bp is None else bp[0] <= o <= bp[1]
        # water
        wml, wlo, whi = nnum(r.get("water_ml")), nnum(r.get("water_lo")), nnum(r.get("water_hi"))
        days = [x["start"] + n * D1 for n in range((x["end"] - x["start"]).days + 1)]
        per = [[water.get(t, {}).get(dd) for t in stations[r["site"]]] for dd in days]
        x["obs_water"] = None if any(None in v for v in per) else sum(sum(v) / len(v) for v in per)
        bw = [bday.get((r["replay_id"], r["site"], dd.isoformat())) for dd in days]
        bwv = None if None in bw or any(b["qmd_p50_in"] == "" for b in bw) else [
            tuple(float(b[k]) for k in ("qmd_p10_in", "qmd_p50_in", "qmd_p90_in")) for b in bw]
        x["blend_water"] = None if bwv is None else sum(v[1] for v in bwv)
        x["water_counted"] = None not in (wml, wlo, whi, x["obs_water"]) and wlo <= whi
        if x["water_counted"]:
            ow = x["obs_water"]
            x["water_hit"] = wlo <= ow <= whi
            x["water_err"] = wml - ow
            x["blend_water_hit"] = None if bwv is None else sum(v[0] for v in bwv) <= ow <= sum(v[2] for v in bwv)
            x["blend_water_err"] = None if bwv is None else x["blend_water"] - ow
        out.append(x)
    return out


def membership(x, t):
    f = x["snow_ml"] is not None and x["snow_ml"] >= t
    o = x["obs_snow"] is not None and x["obs_snow"] >= t
    return "both" if f and o else "forecast_only" if f else "reported_only" if o else ""


PUBLIC_COLS = ["replay_id", "site", "lead", "set", "stratum", "season", "recognized", "in_sample", "counted",
               "unscorable_reason", "snow_hit", "slice_6in", "slice_1in", "membership_6in", "membership_1in",
               "lead_slice", "closer_than_blend", "blend_snow_hit", "obs_snow_if_6in_plus", "water_hit",
               "blend_water_hit"]
PRIVATE_COLS = ["replay_id", "site", "lead", "set", "stratum", "season", "snow_from", "snow_to", "snow_ml", "snow_lo",
                "snow_hi", "obs_snow", "blend_snow", "err", "blend_err", "hit", "closer", "start", "end",
                "obs_water", "blend_water", "water_err", "blend_water_err", "water_hit", "blend_water_hit", "reason"]


def yn(v):
    return "" if v is None else ("yes" if v else "no")


def public_row(x):
    c = x["counted"]
    return [x["replay_id"], x["site"], x["lead"], x["set"], x["stratum"], x["season"], yn(x["recognized"]),
            yn(x["in_sample"]), yn(c), x["reason"], yn(x.get("hit")) if c else "",
            yn(in_amount_slice(x, SLICE_BIG)) if c else "", yn(in_amount_slice(x, SLICE_WET)) if c else "",
            membership(x, SLICE_BIG) if c else "", membership(x, SLICE_WET) if c else "",
            (lead_slice(x["lead"]) or "") if c else "",
            ("tie" if x.get("closer") is None and x.get("blend_err") is not None else yn(x.get("closer"))) if c else "",
            yn(x.get("blend_hit")) if c else "",
            f"{x['obs_snow']:g}" if c and x["obs_snow"] >= SLICE_BIG else "",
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


def season_check(xs, unit, test, null):
    """ROADMAP §3 per season: (lines, passes). A season counts with 10+ rows from 3+ storm blocks; the check passes
    when 3+ seasons count and none points the other way (at most one when 5+ count)."""
    lines, counting, against = [], 0, 0
    for s in SEASONS:
        ys = [x for x in xs if x["season"] == s]
        blocks = len({unit[x["key"]] for x in ys})
        tv = [test(x) for x in ys if test(x) is not None]
        share = sum(tv) / len(tv) if tv else None
        counts = len(ys) >= 10 and blocks >= 3
        counting += counts
        lines.append(f"{s}: {len(ys)} rows, {blocks} blocks, share {fmt(share)}" + (" (counts)" if counts else ""))
        yield_dir = None if share is None else (share > null) - (share < null)
        lines[-1] += "" if yield_dir is None else f", direction {['under', 'at', 'over'][yield_dir + 1]} {null:g}"
        if counts:
            pooled = [test(x) for x in xs if test(x) is not None]
            pd_ = (sum(pooled) / len(pooled) > null) - (sum(pooled) / len(pooled) < null) if pooled else 0
            if yield_dir is not None and pd_ and yield_dir == -pd_:
                against += 1
    ok = counting >= 3 and against <= (1 if counting >= 5 else 0)
    return lines, ok


def slice_block(title, xs, unit):
    """One summary block for a slice: counts, status, statistics from SLICE_THIN rows, votes and their tests."""
    n = len(xs)
    k = len({unit[x["key"]] for x in xs})
    st_ = status(n, k)
    out = [f"### {title}", f"Rows {n}, independent storms/replays {k}, status: {st_}."]
    if n < SLICE_THIN:
        return out
    hits = sum(x["hit"] for x in xs)
    out.append(f"- Range hit {hits}/{n} = {100 * hits / n:.0f}% (stated ~80%); bias {sum(x['err'] for x in xs) / n:+.1f}\"; "
               f"mean abs err {sum(abs(x['err']) for x in xs) / n:.1f}\".")
    bh = [x for x in xs if x.get("blend_hit") is not None]
    if bh:
        out.append(f"- Blend snow p10-p90 (summed percentiles, wider than its true range on 2-morning rows) hit "
                   f"{sum(x['blend_hit'] for x in bh)}/{len(bh)}.")
    for t in (SLICE_BIG, SLICE_WET):
        ms = [membership(x, t) for x in xs]
        out.append(f"- {t:g}\"+ membership: both {ms.count('both')}, forecast only {ms.count('forecast_only')}, "
                   f"reported only {ms.count('reported_only')}.")
    tests = [("hit against 80%", lambda x: x["hit"], 0.8),
             ("over against under", lambda x: None if x["err"] == 0 else x["err"] > 0, 0.5),
             ("closer than the Blend", lambda x: x.get("closer"), 0.5)]
    for name, f, p0 in tests:
        y, no = votes(xs, unit, f)
        pv = binom_p(y, y + no, p0)
        finding = (st_ == "reading size" and y + no >= 20 and pv is not None and pv < 0.05)
        lines, sc = season_check(xs, unit, f, p0)
        verdict = "FINDING" if finding and sc else "description"
        out.append(f"- Votes, {name}: {y} yes / {no} no (non-tied {y + no}), exact binomial P = {fmt(pv, 3)} → {verdict}"
                   + ("" if not finding or sc else " (season-by-season check fails)") + ".")
        out.append("  - season by season: " + "; ".join(lines) + (" → passes" if sc else " → does not pass"))
    if any(x.get("blend_err") is not None for x in xs):
        pr = [x for x in xs if x.get("blend_err") is not None]
        out.append(f"- Paired with the Blend ({len(pr)} rows): our mean abs err {sum(abs(x['err']) for x in pr) / len(pr):.1f}\" "
                   f"vs Blend {sum(abs(x['blend_err']) for x in pr) / len(pr):.1f}\".")
    return out


def reweighted(xs, shares_rows):
    w = {r["stratum"]: float(r["share"]) for r in shares_rows if r["region"] == "all" and r["season"] == "all"}
    parts = {}
    for s, _ in STRATA:
        ys = [x for x in xs if x["stratum"] == s]
        if ys:
            parts[s] = (sum(x["hit"] for x in ys) / len(ys), w.get(s, 0))
    tw = sum(v[1] for v in parts.values())
    if not tw:
        return "no rows"
    rate = sum(r * ww for r, ww in parts.values()) / tw
    return (f"{100 * rate:.0f}% (strata present: " + ", ".join(f"{s} {100 * r:.0f}% x share {ww:.2f}" for s, (r, ww) in parts.items())
            + ")")


def summary_md(scored, shares_rows):
    out = ["# Replay scores (summary; aggregates only)", "",
           f"Slices and statuses: {SLICES_FROM}. Votes: storm majority (PR 51); rows under 1\" both ways vote with "
           "their replay. A FINDING needs reading size, 20+ non-tied votes, P < 0.05 and ROADMAP §3's season-by-season "
           "check; everything else is a description.", ""]
    for setname in ("main", "surprise"):
        xs = [x for x in scored if x["set"] == setname and x["counted"]]
        out += [f"## {'Main set' if setname == 'main' else 'Surprise set (picked on the outcome; never pooled)'}", "",
                f"Counted snow rows {len(xs)}; unscorable {sum(1 for x in scored if x['set'] == setname and not x['counted'])}."]
        if not xs:
            continue
        for label, ys in (("all replays", xs),
                          ("without recognized and in_sample", [x for x in xs if not x["recognized"] and not x["in_sample"]])):
            unit = storm_ids(ys)
            unit.update({x["key"]: ("replay", x["replay_id"]) for x in ys if x["key"] not in unit})
            out += ["", f"### {label}"]
            wet = [x for x in ys if in_amount_slice(x, SLICE_WET)]
            blocks = [("all rows", ys), (f"{SLICE_BIG:g}\"+ slice", [x for x in ys if in_amount_slice(x, SLICE_BIG)]),
                      (f"{SLICE_WET:g}\"+ slice", wet)]
            blocks += [(f"{SLICE_WET:g}\"+ {name}", [x for x in wet if lead_slice(x["lead"]) == name]) for name, _, _ in SLICE_LEADS]
            if setname == "main":
                blocks += [(f"stratum {s}", [x for x in ys if x["stratum"] == s]) for s, _ in STRATA]
            for s in SEASONS:
                blocks.append((f"season {s}", [x for x in ys if x["season"] == s]))
            for title, zs in blocks:
                out += [""] + slice_block(title, zs, unit)
            if setname == "main":
                out += ["", f"- Range hit reweighted to the strata's share of all eligible issue days: {reweighted(ys, shares_rows)}."]
        ws = [x for x in scored if x["set"] == setname and x["water_counted"]]
        if ws:
            bw = [x for x in ws if x.get("blend_water_hit") is not None]
            out += ["", "### Water (SNOTEL)",
                    f"- Our range hit {sum(x['water_hit'] for x in ws)}/{len(ws)}; bias {sum(x['water_err'] for x in ws) / len(ws):+.2f}\"."
                    + (f" Blend qmd p10-p90 hit {sum(x['blend_water_hit'] for x in bw)}/{len(bw)}; Blend p50 bias "
                       f"{sum(x['blend_water_err'] for x in bw) / len(bw):+.2f}\"." if bw else "")]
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
    scored = score_rows(rows, picks, read_dicts(a.baseline), read_resort(a.resort), snotel_new_water(a.snotel), obs_cfg)
    write_csv(a.private, PRIVATE_COLS, [private_row(x) for x in scored])
    write_csv(a.public, PUBLIC_COLS, [public_row(x) for x in scored])
    shares_rows = read_dicts(a.shares) if a.shares else []
    pathlib.Path(a.summary).write_text(summary_md(scored, shares_rows))
    print(f"scored {len(scored)} rows; private {a.private}; public {a.public}; summary {a.summary}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pick", "packet", "asnow"):
        s = sub.add_parser(name)
        s.add_argument("--rd", required=True)
        s.add_argument("--main", required=True)
        s.add_argument("--out", required=True)
        s.add_argument("--cache")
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
    a = ap.parse_args(argv)
    {"pick": cmd_pick, "packet": cmd_packet, "asnow": cmd_asnow, "cases": cmd_cases, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
