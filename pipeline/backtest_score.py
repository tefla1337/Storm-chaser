#!/usr/bin/env python3
"""Backtest scoring for questions 1 (bias) and 3 (ratio) of research/PLAN.md section 1.

Usage:
    backtest_score.py coverage <backtest_dir> <out_dir>          counts only (no forecast-vs-observed number)
    backtest_score.py score <backtest_dir> <out_dir> --reviewed  the tables for questions 1 and 3

"Design before results": `score` refuses to run without --reviewed, which is to be passed only after the
scoring code has been reviewed (PLAN.md, ground rules). `coverage` never subtracts an observation from a
forecast; it counts site-days and hours.

<backtest_dir> is the `backtest/` folder on the research-data branch (written by backtest_fetch.py):
    prev/<model>/<site>_<season>.csv   stitched hourly precipitation, mm: time (UTC), p2..p7 (previous_dayK)
    l0_700/<site>_<season>.csv          lead-0 700 hPa (GFS, Historical Forecast API): time, t, ws (kt), wd
    gate/<model>.json                   reconstruction gate; a model without "pass": true is refused
    obs/snotel_daily.csv                triplet, date, prec (accumulated in, AWDB DAILY periodRef END)
    obs/snotel_meta.json                {triplet: dataTimeZone hours}
    obs/alta_collins_daily.csv          Alta-Collins study plot (the climo lane's cache)

Issue cutoff (PLAN.md): a lead-N forecast for a window whose first day is S is what a scan could read by
06:00 Mountain time on day S-N. Lead N starts from previous_day(N+1); every hour is then checked: its source
run (the stitching rule, `source_run`) must be readable (`readable`). A failing hour is read from
previous_day(N+2); where that column does not exist (lead 6 needs previous_day8) the previous_day7 value is
kept and the site-day goes to the "approximate" table. Lead 7 is refused.

Trusted columns: a lead is scored only if every column it can read (previous_day(N+1) and (N+2)) passed the
reconstruction gate column by column (`gate_columns`) and is not marked untrusted in ARCHIVE_UNTRUSTED (GFS
past 120 h: the archive holds a third of the water there; `refused_leads`). Refused leads are named in
every report.
"""
import csv
import datetime as dt
import json
import pathlib
import statistics
import sys
from zoneinfo import ZoneInfo

MT = ZoneInfo("America/Denver")
UTC = dt.timezone.utc
MST = dt.timezone(dt.timedelta(hours=-7))  # fixed standard time, no daylight shift
H = dt.timedelta(hours=1)
MM_PER_IN = 25.4
MAX_K = 7            # previous_day7 is the last stitched column with data (probe A2b)
MIN_N = 20           # PLAN.md "Counts": cells with fewer site-days are printed but marked "thin"
WATER_FLAG_IN = 0.25  # storm-day subgroup, water test
SNOW_FLAG_IN = 3.0    # storm-day subgroup, stake test
BLEND_MARGIN = dt.timedelta(hours=3)
GATE_MIN_VERSION = 4  # v1 skipped hours its predicted run did not reach; v2 ran the pre-refit IFS 0.25 rule on the v1 runs;
                      # v3 gave one verdict per model, not per lead column, and sampled December 2026 runs only
STAKE_REPORT_HOUR = 4  # Alta-Collins row D = 04:00 MST on D to 04:00 MST on D+1 (research-data clocks/CLOCKS.md)
REGION = {"CLN": "Utah", "JHRV": "Jackson", "GTFM": "Jackson", "STORM": "Colorado", "CABTP": "Colorado",
          "SCEC2": "Colorado", "CO070": "Colorado", "SMASS": "Colorado"}
FC_BINS = [0.10, 0.25, 0.50, 1.00]  # inches, fixed before any result (question 1, forecast-binned table)

# Run cycles and lengths (hours). Lengths are the longest each cycle is known to run, so the rule never
# picks an older run than Open-Meteo would (a too-short length would keep a fresher, unreadable value).
# ecmwf_ifs (HRES) is not fetched for questions 1 and 3; it is here because the plan's tests name it.
MODELS = {
    # IFS 0.25: the gate (Dec 15, runs of Dec 7-8 2026) rebuilt every hour only with 3-hourly steps (an hour
    # takes the run of the step it ends in, e.g. 04Z and 05Z go with 06Z) and the 06z/18z runs used to 141 h.
    "ecmwf_ifs025": {"label": "IFS 0.25", "cycle": 6, "step": 3, "length": {0: 360, 6: 141, 12: 360, 18: 141}},
    "ecmwf_ifs": {"label": "HRES", "cycle": 6, "length": {0: 360, 6: 144, 12: 360, 18: 144}},
    "gfs_global": {"label": "GFS", "cycle": 6, "length": {0: 384, 6: 384, 12: 384, 18: 384}},
    "gem_global": {"label": "GEM", "cycle": 12, "length": {0: 240, 12: 240}},
    "ncep_nbm_conus": {"label": "Blend", "cycle": 1, "length": {h: 264 for h in range(24)}},
}
FETCHED = ["ecmwf_ifs025", "gfs_global", "gem_global", "ncep_nbm_conus"]

# Stitched hours a model's archive cannot be trusted for, whatever the gate says (the gate rebuilds Open-Meteo
# from Open-Meteo, so an error both share passes it). GFS: against NOAA's own GFS output (sflux PRATE, nearest
# grid point), every stitched hour more than 120 h after its run holds the 3-hourly step's water / 9, a third
# of its share, in runs from 2024-02-26 12z to at least 2026-04-24 (December 2026 runs are right). Rounded to
# 0.1 mm, so x3 does not rebuild it (research/gfs_longlead_check.py). Open-Meteo's whole runs of April 2026
# hold the same values (gate v4, April sample), which is why the gate passes GFS. Columns holding such hours
# are refused.
ARCHIVE_UNTRUSTED = {
    "gfs_global": {"max_h": 120, "why": "stitched hours past 120 h hold a third of the model's water "
                                       "(runs 2024-02-26 12z to at least 2026-04-24; checked against NOAA's GFS output)"},
}
# Stitched hours wrong only in a span of runs: dropped (the site-day is then not scored at that lead), not
# corrected. IFS 0.25: against ECMWF's own open-data tp (AWS bucket ecmwf-forecasts, nearest 0.25 cell), the
# 6-hourly steps past 144 h held about twice the run's water in every wet window checked (runs Feb 3 to Feb 26 00z
# 2024); 3-hourly steps (to 144 h) and the later runs checked match. Runs up to "runs_to" that were not checked are
# dropped as a precaution (research/backtest.md, "What looked wrong").
ARCHIVE_DROP = {
    "ecmwf_ifs025": {"after_h": 144, "runs_to": dt.datetime(2024, 2, 26, 0, tzinfo=UTC),
                     "why": "stitched hours past 144 h of runs up to 2024-02-26 00z held about twice the model's water "
                            "in the runs checked against ECMWF open data; those site-days are dropped at the leads "
                            "that read them"},
}


def dropped_hour(model, run, t):
    """True if the archive's value for valid hour t from `run` is in ARCHIVE_DROP's span."""
    u = ARCHIVE_DROP.get(model)
    return bool(u) and run <= u["runs_to"] and t - run > dt.timedelta(hours=u["after_h"])


# ---------------------------------------------------------------- issue cutoff
def cutoff_utc(day):
    """06:00 Mountain time on `day` (13:00Z in standard time, 12:00Z in daylight time)."""
    return dt.datetime(day.year, day.month, day.day, 6, tzinfo=MT).astimezone(UTC)


def stitched_columns(lead):
    """(first column, replacement column or None) for a stitched lead. Lead 7 would need previous_day8 and
    previous_day9, which hold nothing: refused, as is anything outside 1..6."""
    if not 1 <= lead <= MAX_K - 1:
        raise ValueError(f"stitched lead {lead} refused: leads run 1 to {MAX_K - 1}")
    return lead + 1, (lead + 2 if lead + 2 <= MAX_K else None)


def source_run(model, t, k):
    """Run that feeds valid hour t in previous_dayK: the newest run started at least 24*K h before t that
    still reaches t, where t is first moved to the end of the model's native output step ("step", hours).
    Inferred from the probe (A4) and the reconstruction gate's IFS 0.25 sample; checked by the gate."""
    m = MODELS[model]
    step = m.get("step", 1)
    t = t + dt.timedelta(hours=(-t.hour) % step) if step > 1 else t  # end of the native step holding t
    base = t - dt.timedelta(hours=24 * k)
    r = base.replace(minute=0, second=0, microsecond=0)
    r -= dt.timedelta(hours=r.hour % m["cycle"])
    for _ in range(48):
        if t - r <= dt.timedelta(hours=m["length"][r.hour]):
            return r
        r -= dt.timedelta(hours=m["cycle"])
    raise ValueError(f"no run of {model} reaches {t} at previous_day{k}")


def readable(model, run, issue_day):
    """Could a scan have read `run` by the cutoff on issue_day? 6- and 12-hourly models: started no later
    than 00z on issue_day. The hourly Blend: started at least 3 h before the cutoff."""
    if MODELS[model]["cycle"] == 1:
        return run <= cutoff_utc(issue_day) - BLEND_MARGIN
    return run <= dt.datetime(issue_day.year, issue_day.month, issue_day.day, tzinfo=UTC)


# ---------------------------------------------------------------- the two clocks
def snotel_hours(day, tz_hours):
    """Valid-hour labels of a SNOTEL calendar day (station's standard time, no daylight shift). Open-Meteo
    labels precipitation at the end of its hour, so the day is start+1h .. start+24h."""
    start = dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone(dt.timedelta(hours=tz_hours))).astimezone(UTC)
    return [start + H * i for i in range(1, 25)]


def stake_hours(day, report_hour=STAKE_REPORT_HOUR):
    """Valid-hour labels of an Alta-Collins row dated `day`: 04:00 MST on day to 04:00 MST on day+1, snow and
    water alike (research-data clocks/CLOCKS.md), always standard time, so 11Z to 11Z all season. Alta's
    record dates a row by when the snow fell (its Dec 11 value = the Dec 12 report)."""
    nd = day + dt.timedelta(days=1)
    b = dt.datetime(nd.year, nd.month, nd.day, report_hour, tzinfo=MST).astimezone(UTC)
    return [b - H * i for i in range(23, -1, -1)]


def assemble(model, series, hours, first_day, lead):
    """Forecast water (mm) over `hours` at `lead` for a window whose first day is first_day.
    series = {K: {utc datetime: mm or None}}. Returns None if any hour it needs is missing, else
    {"mm", "hours", "failed", "replaced", "approximate"}."""
    k1, k2 = stitched_columns(lead)
    issue = first_day - dt.timedelta(days=lead)
    total, failed, replaced, kept = 0.0, 0, 0, 0
    for t in hours:
        k = k1
        if not readable(model, source_run(model, t, k1), issue):
            failed += 1
            if k2 is not None and readable(model, source_run(model, t, k2), issue):
                k = k2
                replaced += 1
            else:
                kept += 1  # newer than a scan could have read: the day is "approximate"
        v = series.get(k, {}).get(t)
        if v is None or dropped_hour(model, source_run(model, t, k), t):
            return None
        total += v
    return {"mm": total, "hours": len(hours), "failed": failed, "replaced": replaced, "approximate": kept > 0}


# ---------------------------------------------------------------- bins (cases/_template.md)
def temp_bin(c):
    if c is None:
        return None
    if c > 0:
        return "warm"
    if c >= -5:
        return "mild"
    if c >= -10:
        return "cool"
    if c >= -15:
        return "cold"
    return "very cold"


COMPASS8 = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def dir_bin(deg):
    return None if deg is None else COMPASS8[int(((deg % 360) + 22.5) // 45) % 8]


def speed_bin(kt):
    """700 hPa wind speed. 40 kt is the flow lane's wind flag (flow.json, P6); 20 kt splits the rest."""
    if kt is None:
        return None
    return "<20 kt" if kt < 20 else ("20-40 kt" if kt < 40 else ">=40 kt")


def summarize_700(l0, hours, min_hours=20):
    """Mean temperature, mean speed and vector-mean direction over the window's hours."""
    import math
    rows = [l0[t] for t in hours if t in l0 and None not in l0[t]]
    if len(rows) < min_hours:
        return None
    tm = sum(r[0] for r in rows) / len(rows)
    sp = sum(r[1] for r in rows) / len(rows)
    u = sum(-r[1] * math.sin(math.radians(r[2])) for r in rows)
    v = sum(-r[1] * math.cos(math.radians(r[2])) for r in rows)
    wd = (math.degrees(math.atan2(-u, -v)) + 360) % 360
    return {"t": tm, "ws": sp, "wd": wd, "tbin": temp_bin(tm), "dbin": dir_bin(wd), "sbin": speed_bin(sp)}


# ---------------------------------------------------------------- seasons
def season_of(d):
    return d.year if d.month >= 7 else d.year - 1


def in_ski(d):
    return d.month in (12, 1, 2, 3) or (d.month == 11 and d.day >= 15) or (d.month == 4 and d.day <= 15)


STRESS_FROM = 2025  # PLAN.md "Fitting": 2025-26 on is a stress test, kept out of anything pooled for a fit


def season_label(y):
    lab = f"{y}-{str(y + 1)[2:]}"
    return lab + " (stress test)" if y >= STRESS_FROM else lab


# ---------------------------------------------------------------- loading
def parse_t(s):
    return dt.datetime.fromisoformat(s).replace(tzinfo=UTC)


def load_prev(root, model, site):
    """{K: {t: mm}} over every season file of a model at a site."""
    out = {}
    for f in sorted((root / "prev" / model).glob(f"{site}_*.csv")):
        with f.open() as fh:
            for r in csv.DictReader(fh):
                t = parse_t(r["time"])
                for k in range(2, MAX_K + 1):
                    v = r.get(f"p{k}")
                    if v not in (None, ""):
                        out.setdefault(k, {})[t] = float(v)
    return out


def load_l0(root, site):
    out = {}
    for f in sorted((root / "l0_700").glob(f"{site}_*.csv")):
        with f.open() as fh:
            for r in csv.DictReader(fh):
                vals = tuple(float(r[k]) if r[k] not in ("", None) else None for k in ("t", "ws", "wd"))
                out[parse_t(r["time"])] = vals
    return out


def snotel_water(acc):
    """{date: new water (in)} from end-of-day accumulated precipitation {date: in}; only consecutive dates,
    small negative jitter clamped to 0 (as fetch_obs.daily_water)."""
    days = sorted(acc)
    out = {}
    for p, d in zip(days, days[1:]):
        if (d - p).days == 1 and acc[d] is not None and acc[p] is not None:
            out[d] = max(round(acc[d] - acc[p], 2), 0.0)
    return out


def load_snotel(root):
    acc = {}
    with (root / "obs" / "snotel_daily.csv").open() as fh:
        for r in csv.DictReader(fh):
            if r["prec"] != "":
                acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"])
    meta = json.loads((root / "obs" / "snotel_meta.json").read_text())
    return {t: snotel_water(a) for t, a in acc.items()}, meta


def load_alta(root):
    out = {}
    with (root / "obs" / "alta_collins_daily.csv").open() as fh:
        for r in csv.DictReader(fh):
            out[dt.date.fromisoformat(r["date"])] = (float(r["new_snow"] or 0), float(r["new_water"] or 0))
    return out


def load_rb(path):
    """Rendezvous Bowl new snow by report date (research-data rendezvous-bowl/rb_daily.csv)."""
    out = {}
    if path and pathlib.Path(path).exists():
        with open(path) as fh:
            for r in csv.DictReader(fh):
                if r.get("bowl_in"):
                    out[dt.date.fromisoformat(r["date"])] = float(r["bowl_in"])
    return out


def gate_columns(root, model):
    """previous_dayK columns (K = 2..MAX_K) that passed the reconstruction gate one by one; empty if the
    gate has not run, is older than GATE_MIN_VERSION, or failed as a whole."""
    f = root / "gate" / f"{model}.json"
    if not f.exists():
        return set()
    r = json.loads(f.read_text()).get("result", {})
    if not r.get("pass") or r.get("version", 1) < GATE_MIN_VERSION:
        return set()
    return {int(k) for k, c in r.get("columns", {}).items() if c.get("verdict") == "pass"}


def trusted_columns(model, gate_cols):
    """Gate-passed columns minus those that can hold a stitched hour past ARCHIVE_UNTRUSTED's max_h
    (previous_dayK holds hours 24K to 24K + cycle - 1 after their run)."""
    u = ARCHIVE_UNTRUSTED.get(model)
    return {k for k in gate_cols if not u or 24 * k + MODELS[model]["cycle"] - 1 <= u["max_h"]}


def refused_leads(model, gate_cols):
    """Stitched leads (1..MAX_K-1) of a model that read a column not trusted."""
    ok = trusted_columns(model, gate_cols)
    out = []
    for lead in range(1, MAX_K):
        k1, k2 = stitched_columns(lead)
        if k1 not in ok or (k2 is not None and k2 not in ok):
            out.append(lead)
    return out


def gate_passed(root, model):
    """A model enters the tables only if at least one of its leads is trusted."""
    return len(refused_leads(model, gate_columns(root, model))) < MAX_K - 1


def refusal_lines(refused, partial):
    """Report lines naming refused models and refused leads, with the reason."""
    out = []
    if refused:
        out.append("Refused by the reconstruction gate (in no table): " + ", ".join(MODELS[m]["label"] for m in refused) + ".")
    for m, leads in partial.items():
        if leads:
            why = ARCHIVE_UNTRUSTED.get(m, {}).get("why", "a column they read did not pass the reconstruction gate")
            out.append(f"{MODELS[m]['label']}: leads {', '.join(map(str, leads))} refused (in no table): {why}.")
    for m, u in ARCHIVE_DROP.items():
        out.append(f"{MODELS[m]['label']}: {u['why']}.")
    return out


# ---------------------------------------------------------------- observation series
STAKE_CLOCK_DOUBT = ("Alta-Collins stake: 04:00 MST to 04:00 MST is assumed all season; not confirmed whether Alta "
                     "keeps 04:00 on standard time after the March clock change (research-data clocks/CLOCKS.md).")


def obs_series(obs_cfg, snotel, meta, alta, rb):
    """Every observed water series: [{"site", "name", "clock", "water": {date: in}, "snow_flag": {date: bool},
    "hours": f(date)}]. SNOTEL = calendar day; the Alta-Collins stake = its report clock. The stake-snow
    flag on a SNOTEL day uses the site's stake for the day the snow fell: Alta's date as is; Rendezvous
    Bowl's date taken as the report morning (the day after), an assumption (its README: clock unknown)."""
    out = []
    for site in obs_cfg["sites"]:
        code = site["code"]
        if code == "CLN":
            sflag = {d: s >= SNOW_FLAG_IN for d, (s, w) in alta.items()}
        elif code == "JHRV":
            sflag = {d - dt.timedelta(days=1): s >= SNOW_FLAG_IN for d, s in rb.items()}
        else:
            sflag = {}
        for st in site["stations"]:
            tz = meta.get(st["triplet"], -7)
            out.append({"site": code, "name": f"{st['name']} (SNOTEL)", "clock": "calendar day",
                        "water": snotel.get(st["triplet"], {}), "snow_flag": sflag,
                        "hours": (lambda d, tz=tz: snotel_hours(d, tz))})
    if alta:
        out.append({"site": "CLN", "name": "Alta-Collins (stake)", "clock": "stake, 04 MST",
                    "water": {d: w for d, (s, w) in alta.items()},
                    "snow_flag": {d: s >= SNOW_FLAG_IN for d, (s, w) in alta.items()}, "hours": stake_hours})
    return out


def build_rows(models, prev, series_list, l0, leads=range(1, MAX_K)):
    """One row per (model, series, day, lead) with both a complete forecast and an observation, in the ski
    season. prev = {(model, site): {K: {t: mm}}}; l0 = {site: {t: (t, ws, wd)}}."""
    rows = []
    for model in models:
        for s in series_list:
            p = prev.get((model, s["site"]), {})
            if not p:
                continue
            for day in sorted(s["water"]):
                if not in_ski(day):
                    continue
                hours = s["hours"](day)
                bins = summarize_700(l0.get(s["site"], {}), hours) or {}
                for lead in leads:
                    f = assemble(model, p, hours, day, lead)
                    if f is None:
                        continue
                    ob = s["water"][day]
                    rows.append({"model": model, "site": s["site"], "region": REGION.get(s["site"], s["site"]),
                                 "series": s["name"], "clock": s["clock"],
                                 "day": day, "season": season_of(day), "lead": lead,
                                 "fc_in": f["mm"] / MM_PER_IN, "obs_in": ob,
                                 "hours": f["hours"], "failed": f["failed"], "replaced": f["replaced"],
                                 "approximate": f["approximate"],
                                 "water_flag": ob >= WATER_FLAG_IN, "snow_flag": s["snow_flag"].get(day),
                                 "tbin": bins.get("tbin"), "dbin": bins.get("dbin")})
    return rows


def load_all(root, obs_cfg, rb_path, models=FETCHED):
    snotel, meta = load_snotel(root)
    alta = load_alta(root) if (root / "obs" / "alta_collins_daily.csv").exists() else {}
    series_list = obs_series(obs_cfg, snotel, meta, alta, load_rb(rb_path))
    sites = sorted({s["site"] for s in series_list})
    prev = {(m, s): load_prev(root, m, s) for m in models for s in sites}
    l0 = {s: load_l0(root, s) for s in sites}
    return series_list, prev, l0, alta


# ---------------------------------------------------------------- coverage (counts only)
def coverage_md(rows, refused, partial=None):
    """Site-days with a forecast and an observation, by model, lead and season (strict / approximate), and
    hours failed and replaced by model and lead. No forecast or observed value is used."""
    partial = partial or {}
    cnt, hrs = {}, {}
    for r in rows:
        k = (r["model"], r["lead"], r["season"])
        c = cnt.setdefault(k, [0, 0])
        c[1 if r["approximate"] else 0] += 1
        h = hrs.setdefault((r["model"], r["lead"], r["clock"]), [0, 0, 0])
        h[0] += r["hours"]
        h[1] += r["failed"]
        h[2] += r["replaced"]
    seasons = sorted({k[2] for k in cnt})
    out = ["## Site-days with a forecast and an observation (strict / approximate)", "",
           "All observed series pooled (SNOTEL stations and the Alta-Collins stake), Nov 15 to Apr 15. "
           "Refused models and leads are counted here and marked; they enter no table.", "",
           *refusal_lines(refused, partial), "",
           "| model | lead | " + " | ".join(season_label(s) for s in seasons) + " |",
           "|---|---|" + "---|" * len(seasons)]
    for m in sorted({k[0] for k in cnt}):
        for lead in range(1, MAX_K):
            cells = [f"{cnt[(m, lead, s)][0]} / {cnt[(m, lead, s)][1]}" if (m, lead, s) in cnt else "–" for s in seasons]
            if any(c != "–" for c in cells):
                tag = " (gate: refused)" if m in refused else (" (lead refused)" if lead in partial.get(m, []) else "")
                out.append(f"| {MODELS[m]['label']}{tag} | {lead} | " + " | ".join(cells) + " |")
    out += ["", "## Hours used, failed the cutoff check, and read from previous_day(N+2)", "",
            "| model | lead | clock | hours used | failed | replaced |", "|---|---|---|---|---|---|"]
    for (m, lead, clock), (n, f, rep) in sorted(hrs.items()):
        out.append(f"| {MODELS[m]['label']} | {lead} | {clock} | {n} | {f} | {rep} |")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- distributions
def percentile(vals, q):
    """q-th percentile (0..100) by linear interpolation between order statistics (numpy's default)."""
    xs = sorted(vals)
    if not xs:
        return None
    pos = (len(xs) - 1) * q / 100
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)


def thin(n):
    return " **thin**" if n < MIN_N else ""


FC_BIN_LABELS = ["< 0.10", "0.10–0.25", "0.25–0.50", "0.50–1.00", ">= 1.00"]


def fc_bin(x):
    """Forecast daily water bin (inches, FC_BINS); an edge value belongs to the higher bin."""
    x = round(x, 9)  # 12.7 mm / 25.4 must land on 0.50, not just under it
    for edge, lab in zip(FC_BINS, FC_BIN_LABELS):
        if x < edge:
            return lab
    return FC_BIN_LABELS[-1]


# ---------------------------------------------------------------- question 1: bias
def cell(rs):
    """n, mean observed, mean forecast, mean error, median error and its 25th-75th percentile (inches)."""
    if not rs:
        return "none"
    e = [x["fc_in"] - x["obs_in"] for x in rs]
    return (f"n={len(rs)}{thin(len(rs))}: obs {statistics.fmean(x['obs_in'] for x in rs):.2f}, "
            f"fc {statistics.fmean(x['fc_in'] for x in rs):.2f}, err mean {statistics.fmean(e):+.3f}, "
            f"median {statistics.median(e):+.3f} [{percentile(e, 25):+.3f}, {percentile(e, 75):+.3f}]")


def bias_table(rows, keys, title):
    """Forecast minus observed water (in) by `keys`, all days and the two storm-day flags."""
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in keys), []).append(r)
    out = [f"### {title}", "",
           "| " + " | ".join(keys) + " | all days | water >= 0.25\" | stake >= 3\" |",
           "|" + "---|" * (len(keys) + 3)]
    for k in sorted(groups, key=lambda x: tuple(str(i) for i in x)):
        g = groups[k]
        lab = [MODELS[v]["label"] if kk == "model" else (season_label(v) if kk == "season" else str(v))
               for kk, v in zip(keys, k)]
        out.append("| " + " | ".join(lab) + f" | {cell(g)} | {cell([x for x in g if x['water_flag']])} | "
                   f"{cell([x for x in g if x['snow_flag']])} |")
    return out


def obs_cell(rs):
    """n, mean and median observed water, and its 25th-75th percentile (inches)."""
    if not rs:
        return "none"
    o = [x["obs_in"] for x in rs]
    return (f"n={len(rs)}{thin(len(rs))}: mean {statistics.fmean(o):.2f}, median {statistics.median(o):.2f} "
            f"[{percentile(o, 25):.2f}, {percentile(o, 75):.2f}]")


def site_days(rows):
    """One row per (model, site, clock, day, lead). A site with two gauges on one clock (Atwater and Snowbird
    under CLN) has one forecast, so its gauges are one site-day: observed = their mean, not two rows."""
    groups = {}
    for r in rows:
        groups.setdefault((r["model"], r["site"], r["clock"], r["day"], r["lead"]), []).append(r)
    return [dict(g[0], obs_in=statistics.fmean(x["obs_in"] for x in g),
                 fc_in=statistics.fmean(x["fc_in"] for x in g)) for g in groups.values()]


def fc_binned_table(rows):
    """Site-days binned by the forecast's daily water (FC_BINS, fixed in advance), per model and lead, pooled
    over sites within a region (one clock per table), 2025-26 in its own column: what fell, given the forecast."""
    rows = site_days(rows)
    out = ["### Observed water given the forecast (binned by forecast daily water, inches)", "",
           "Days are picked by what the model said, not by what fell. Bin edges fixed before any result; an edge "
           "value belongs to the higher bin. A site with two gauges counts once a day (the gauges' mean).", ""]
    for key in sorted({(r["model"], r["lead"]) for r in rows}, key=lambda x: (MODELS[x[0]]["label"], x[1])):
        g = [r for r in rows if (r["model"], r["lead"]) == key]
        out += [f"#### {MODELS[key[0]]['label']}, lead {key[1]}", "",
                f"| region | clock | forecast bin | before {season_label(STRESS_FROM)[:7]} | {season_label(STRESS_FROM)} |",
                "|---|---|---|---|---|"]
        for reg, clock in sorted({(r["region"], r["clock"]) for r in g}):
            rg = [r for r in g if r["region"] == reg and r["clock"] == clock]
            for b in FC_BIN_LABELS:
                rb = [r for r in rg if fc_bin(r["fc_in"]) == b]
                out.append(f"| {reg} | {clock} | {b} | {obs_cell([r for r in rb if r['season'] < STRESS_FROM])} | "
                           f"{obs_cell([r for r in rb if r['season'] >= STRESS_FROM])} |")
        out.append("")
    return out


def hour_counts(rows):
    c = {}
    for r in rows:
        x = c.setdefault((r["model"], r["lead"]), [0, 0, 0])
        x[0] += r["hours"]
        x[1] += r["failed"]
        x[2] += r["replaced"]
    out = ["| model | lead | hours used | failed the check | read from previous_day(N+2) |", "|---|---|---|---|---|"]
    out += [f"| {MODELS[m]['label']} | {lead} | {n} | {f} | {rep} |" for (m, lead), (n, f, rep) in sorted(c.items())]
    return out


def q1_md(rows, refused, partial=None):
    out = ["# Question 1: bias (stitched)", "",
           "Forecast minus observed water (\"err\"), inches, over site-days: mean, median and [25th, 75th "
           "percentile], beside the mean observed (\"obs\") and forecast (\"fc\") water. Stitched Previous Runs "
           "leads under the issue cutoff (research/PLAN.md). Cells under 20 site-days are marked **thin** and "
           "support no rule-card proposal. Bins come from lead-0 GFS 700 hPa over the same 24 h (mean "
           "temperature, vector-mean direction).", ""]
    lines = refusal_lines(refused, partial or {})
    if lines:
        out += [*lines, ""]
    if any(r["clock"].startswith("stake") for r in rows):
        out += [STAKE_CLOCK_DOUBT, ""]
    for name, part in (("Strict", [r for r in rows if not r["approximate"]]),
                       ("Approximate (supports no rule-card proposal)", [r for r in rows if r["approximate"]])):
        out += [f"## {name}", "", *hour_counts(part), ""]
        out += bias_table(part, ["model", "series", "lead", "season"], "By site, lead and model") + [""]
        out += fc_binned_table(part) + [""]
        out += bias_table(part, ["model", "series", "lead", "dbin"], "By 700 hPa flow direction (all seasons)") + [""]
        out += bias_table(part, ["model", "series", "lead", "tbin"], "By 700 hPa temperature (all seasons)") + [""]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- question 3: ratio
def q3_rows(alta, l0_cln):
    """Alta-Collins days in the ski season with snow and water both > 0, with the 700 hPa summary."""
    rows = []
    for d, (s, w) in sorted(alta.items()):
        if not in_ski(d) or s <= 0 or w <= 0:
            continue
        b = summarize_700(l0_cln, stake_hours(d))
        if b:
            rows.append({"day": d, "season": season_of(d), "snow": s, "water": w, **b})
    return rows


def ratio_cell(rs):
    if not rs:
        return "none"
    r = [x["snow"] / x["water"] for x in rs]
    return (f"n={len(rs)}{thin(len(rs))}: mean {sum(x['snow'] for x in rs) / sum(x['water'] for x in rs):.1f}, "
            f"median {statistics.median(r):.1f} [{percentile(r, 25):.1f}, {percentile(r, 75):.1f}]")


def q3_md(rows):
    out = ["# Question 3: snow-to-water ratio at Alta-Collins", "",
           "Observed snow per inch of observed water from the same row of Alta's daily history, days with both "
           "> 0. \"mean\" = total snow / total water (the water-weighted mean); \"median\" and [25th, 75th "
           "percentile] are of the daily ratios. Cells under 20 days are marked **thin**. 700 hPa = lead-0 GFS "
           "over the row's 24 h. Season columns are all days. The two storm-day tests (PLAN.md) are separate "
           "columns, pooled over the seasons before 2025-26 and shown apart for the stress test.", "",
           STAKE_CLOCK_DOUBT, ""]
    storm = [(f"{flag}, {span}", test, part)
             for span, part in (("before 2025-26", lambda r: r["season"] < STRESS_FROM),
                                ("stress test", lambda r: r["season"] >= STRESS_FROM))
             for flag, test in (("water >= 0.25\"", lambda r: r["water"] >= WATER_FLAG_IN),
                                ("stake >= 3\"", lambda r: r["snow"] >= SNOW_FLAG_IN))]
    seasons = sorted({r["season"] for r in rows})
    for key, title in (("tbin", "temperature"), ("sbin", "wind speed"), ("dbin", "wind direction")):
        out += [f"## By 700 hPa {title}", "",
                "| bin | " + " | ".join([season_label(s) for s in seasons] + [c[0] for c in storm]) + " |",
                "|---|" + "---|" * (len(seasons) + len(storm))]
        for b in sorted({r[key] for r in rows}):
            g = [r for r in rows if r[key] == b]
            cells = [ratio_cell([r for r in g if r["season"] == s]) for s in seasons]
            cells += [ratio_cell([r for r in g if test(r) and part(r)]) for _, test, part in storm]
            out.append(f"| {b} | " + " | ".join(cells) + " |")
        out.append("")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- CLI
def main(argv):
    if len(argv) < 4 or argv[1] not in ("coverage", "score"):
        sys.exit(__doc__)
    root, out = pathlib.Path(argv[2]), pathlib.Path(argv[3])
    if argv[1] == "score" and "--reviewed" not in argv:
        sys.exit("score refused: pass --reviewed only after the scoring code has been reviewed (design before results)")
    here = pathlib.Path(__file__).resolve().parent
    obs_cfg = json.loads((here / "obs.json").read_text())
    rb = root.parent / "rendezvous-bowl" / "rb_daily.csv"
    series_list, prev, l0, alta = load_all(root, obs_cfg, rb)
    refused = [m for m in FETCHED if not gate_passed(root, m)]
    partial = {m: refused_leads(m, gate_columns(root, m)) for m in FETCHED if m not in refused}
    out.mkdir(parents=True, exist_ok=True)
    if argv[1] == "coverage":
        rows = build_rows(FETCHED, prev, series_list, l0)
        (out / "coverage.md").write_text("# Backtest coverage (counts only)\n\n" + coverage_md(rows, refused, partial))
        return
    rows = build_rows([m for m in FETCHED if m not in refused], prev, series_list, l0)
    rows = [r for r in rows if r["lead"] not in partial.get(r["model"], [])]
    (out / "q1_bias.md").write_text(q1_md(rows, refused, partial))
    (out / "q3_ratio.md").write_text(q3_md(q3_rows(alta, l0.get("CLN", {}))))


if __name__ == "__main__":
    main(sys.argv)
