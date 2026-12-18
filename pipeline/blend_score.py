#!/usr/bin/env python3
"""Scoring the National Blend from NOAA's own archive (research/PLAN.md section 1, "Which source answers which
question": item 1's "same forecast-binned table on six seasons of the Blend" and item 2's "daily range test
from the Blend").

Usage:
    blend_score.py coverage   <data_dir> <out_dir>            counts only (no forecast-vs-observed number)
    blend_score.py crosscheck <data_dir> <out_dir>            NOAA's Blend against Open-Meteo's (forecast vs forecast)
    blend_score.py score      <data_dir> <out_dir> --reviewed the question 1 and question 2 tables, pooled and per gauge
    blend_score.py beside     <data_dir> <out_dir> --reviewed beside.md: the live scorecard's slices on the Blend
                                                          (definitions: score_forecasts.py header, "Backtest beside")

"Design before results": `score` refuses to run without --reviewed, as backtest_score.py does. `coverage` and
`crosscheck` never set a forecast beside an observation.

<data_dir> is a checkout of the research-data branch:
    blend/core/<season>.csv, <season>-log.csv   07z run, 6 h totals (mm) ending 00/06/12/18Z, f011..f263
    blend/qmd/<season>.csv,  <season>-log.csv   06z run, 24 h totals p10/p50/p90/bare (mm)
    backtest/obs/...                            SNOTEL and Alta-Collins (as backtest_score.py reads them)
    backtest/prev/ncep_nbm_conus/, backtest/gate/  Open-Meteo's stitched Blend (crosscheck only)
    stakes/resort_days_6in.csv                  resort-reported 6"+ days (beside only)

Matching (PLAN.md, "Matching the Blend's windows to observation days", fixed before scoring):
  * Lead N for observation day S = the run of day S-N (07z core, 06z qmd; the logged fallback run of that day
    where the log says so). A gap day is missing, never zero.
  * Core: the four 6 h totals ending at the synoptic hour nearest the observation day's own end and the three
    before it. SNOTEL day (00 PST to 00 PST = 08Z to 08Z): totals ending 12Z S .. 06Z S+1 (two hours early).
    Alta stake row (04 MST to 04 MST = 11Z to 11Z): totals ending 18Z S .. 12Z S+1 (one hour late). A day
    missing any of the four is left out.
  * qmd: the 24 h period of that run whose end is nearest the observation day's own end. Where the plan's
    period (06Z / 12Z end) exists it is always the nearest (offset -2 h SNOTEL, +1 h stake); otherwise the
    nearest other one, if within MAX_OFFSET_H. The offset (period end minus the observation day's end, hours)
    is kept on every row and printed beside every table.

Gauge-step column (PLAN.md, "Gauge-step column", reviewed before it is run): every range-test cell of SNOTEL gauges
in 0.1" steps adds below and above as surely-possibly, a day's value d standing for [max(d - 0.10, 0), d + 0.10]
and a gauge correction for [0, inf). The reported columns are unchanged; question 1 is untouched.
"""
import csv
import datetime as dt
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_score as bs  # noqa: E402

UTC = dt.timezone.utc
H6 = dt.timedelta(hours=6)
MODEL = "ncep_nbm_conus"          # rows carry the Blend's key so backtest_score's tables label them "Blend"
SEASONS = [2020, 2021, 2022, 2023, 2024, 2025]   # 2020-21 .. 2025-26
LEADS = range(1, 8)
MAX_OFFSET_H = 6                  # a qmd period ending further than this from the day's end is not matched (at 8 to 11 h off, a quarter to half of the day is the wrong day)
RANGE_WET_IN = 0.10               # range test subset: p50 at least this
XCHECK_SEASONS = [2024, 2025]
XCHECK_WET_IN = 0.10
VERSION_SPLIT = dt.date(2022, 7, 19)   # question 1: runs before this date are the "older Blend" (fixed before any split result: the v4.0 QPF06 patch at 54-168 h, 12z run of Jul 19 2022, NWS SCN22-47)
RANGE_ENDS_MIN_N = 30             # question 1: a forecast-binned cell prints its 10th and 90th percentile only at this many site-days
STEP_IN = 0.10                    # range test's gauge-step column (research/PLAN.md, "Gauge-step column"): the SNOTEL step,
CORRECTION_IN = -0.10             # and a raw SNOTEL difference under this is a gauge correction; both as hrrr_score.py


def season_name(y):
    return f"{y}-{str(y + 1)[2:]}"


def season_run_days(y):
    """Run-days a full season holds (Nov 1 to Apr 30, as blend_archive_fetch.py pulls them)."""
    return (dt.date(y + 1, 5, 1) - dt.date(y, 11, 1)).days


# ---------------------------------------------------------------- the observation day's clock
def day_end(day, clock):
    """UTC end of an observation day. SNOTEL ("calendar day"): midnight PST at the end of the day (08Z on S+1;
    the 11 stations all report in UTC-8, backtest/obs/snotel_meta.json). Alta-Collins stake row: 04:00 MST on
    S+1 = 11Z (research-data clocks/CLOCKS.md)."""
    nd = day + dt.timedelta(days=1)
    if clock == "calendar day":
        return dt.datetime(nd.year, nd.month, nd.day, 8, tzinfo=UTC)
    if clock.startswith("stake"):
        return dt.datetime(nd.year, nd.month, nd.day, 11, tzinfo=UTC)
    raise ValueError(f"unknown clock {clock}")


def matched_end(day, clock):
    """End of the plan's 24 h forecast window: the synoptic hour (00/06/12/18Z) nearest the day's end
    (06Z for SNOTEL's 08Z, 12Z for the stake's 11Z)."""
    e = day_end(day, clock)
    base = e.replace(hour=0)
    return min((base + H6 * i for i in range(-1, 6)), key=lambda t: abs(t - e))


def core_ends(day, clock):
    """valid_end of the four 6 h totals that make the forecast day."""
    e = matched_end(day, clock)
    return [e - H6 * i for i in (3, 2, 1, 0)]


# ---------------------------------------------------------------- loading
def parse_z(s):
    """'2020-11-01T18Z' -> datetime (UTC)."""
    return dt.datetime.strptime(s, "%Y-%m-%dT%HZ").replace(tzinfo=UTC)


def read_log(path):
    """{run_date: (status, cycle, detail)} from a <season>-log.csv (absent file: empty)."""
    out = {}
    if path.exists():
        with path.open() as fh:
            for r in csv.DictReader(fh):
                out[dt.date.fromisoformat(r["run_date"])] = (r["status"], r["cycle_utc"], r["detail"])
    return out


def load_product(root, product):
    """Every season file of a product under root/blend/<product>/.
    Returns {"data": {(site, run_date): {valid_end: record}}, "seasons": {y: info}} where record is
    {"mm": float} (core) or {"p10", "p50", "p90", "bare", "start", "cycle"} in mm (qmd), and info has
    stored / gap / fallback / partial run-days and "present"; "grid_km": {site: set of the grid_km values
    its rows carry (distance from the pull's site point to the grid point read)}. Rows of a run-day the log calls a gap are
    dropped (a gap is missing, never zero); a blank value is missing, never zero."""
    data, seasons, grid_km = {}, {}, {}
    d = root / "blend" / product
    for y in SEASONS:
        f = d / f"{season_name(y)}.csv"
        log = read_log(d / f"{season_name(y)}-log.csv")
        gaps = {k for k, v in log.items() if v[0] == "gap"}
        info = {"present": f.exists(), "gap": sorted(gaps),
                "fallback": sorted(k for k, v in log.items() if v[0] == "fallback"),
                "partial": sorted(k for k, v in log.items() if v[0] == "partial"),
                "stored": set(), "expected": season_run_days(y)}
        seasons[y] = info
        if not f.exists():
            continue
        with f.open() as fh:
            for r in csv.DictReader(fh):
                rd = dt.date.fromisoformat(r["run_date"])
                if rd in gaps:
                    continue
                info["stored"].add(rd)
                end, start = parse_z(r["valid_end"]), parse_z(r["valid_start"])
                if product == "core":
                    if r["apcp_6h_mm"] == "" or end - start != H6:
                        continue
                    rec = {"mm": float(r["apcp_6h_mm"])}
                else:
                    if "" in (r["p10_mm"], r["p50_mm"], r["p90_mm"]) or end - start != 4 * H6:
                        continue
                    rec = {k: float(r[f"{k}_mm"]) for k in ("p10", "p50", "p90")}
                    rec.update(bare=float(r["bare_mm"]) if r["bare_mm"] != "" else None, cycle=r["cycle_utc"])
                data.setdefault((r["site"], rd), {})[end] = rec
                if r.get("grid_km", "") != "":
                    grid_km.setdefault(r["site"], set()).add(float(r["grid_km"]))
        info["stored"] = sorted(info["stored"])
    return {"data": data, "seasons": seasons, "grid_km": grid_km}


def load_obs(root):
    """Observed series as backtest_score builds them (SNOTEL calendar days and the Alta-Collins stake rows).
    Rendezvous Bowl (snow only) is not used."""
    import json
    bt = root / "backtest"
    snotel, meta = bs.load_snotel(bt)
    alta = bs.load_alta(bt) if (bt / "obs" / "alta_collins_daily.csv").exists() else {}
    obs_cfg = json.loads((HERE / "obs.json").read_text())
    series = bs.obs_series(obs_cfg, snotel, meta, alta, {})
    corr = snotel_corrections(bt / "obs" / "snotel_daily.csv")
    names = {f"{st['name']} (SNOTEL)": st["triplet"] for site in obs_cfg["sites"] for st in site["stations"]}
    for s in series:
        if s["name"] in names:
            s["corrections"] = corr.get(names[s["name"]], set())
    return series


def snotel_corrections(path):
    """{triplet: {date}}: days whose raw difference of consecutive end-of-day readings is under CORRECTION_IN (a
    gauge correction; backtest_score.snotel_water scores it as 0). The same rule as hrrr_score.snotel_obs."""
    acc = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            acc.setdefault(r["triplet"], {})[dt.date.fromisoformat(r["date"])] = float(r["prec"]) if r["prec"] != "" else None
    out = {}
    for t, a in acc.items():
        out[t] = {d for d, v in a.items() if v is not None and a.get(d - dt.timedelta(days=1)) is not None
                  and round(v - a[d - dt.timedelta(days=1)], 2) < CORRECTION_IN - 1e-9}
    return out


# ---------------------------------------------------------------- the range test's gauge-step column
def series_step(values):
    """The largest of 1, 0.1, 0.01, 0.001 that every value is a whole multiple of (None for no values); as
    hrrr_score.series_step."""
    vals = list(values)
    if not vals:
        return None
    for s in (1.0, 0.1, 0.01, 0.001):
        if all(abs(v / s - round(v / s)) < 1e-6 for v in vals):
            return s
    return None


def step_fields(s, day, step):
    """The range-test row fields of the gauge-step column for series s on day (step = series_step of its values):
    its step, whether the day is a gauge
    correction, and the interval [step_lo, step_hi] (in) the water that fell lies in. The interval is None unless
    the series is SNOTEL (a difference of two readings) in 0.1" steps: [max(d - 0.10, 0), d + 0.10], rounding or
    truncating alike; a correction day is [0, inf) (what fell is unknown)."""
    corr = day in s.get("corrections", ())
    if s["clock"] != "calendar day" or step is None or abs(step - STEP_IN) > 1e-9:
        return {"step": step, "correction": corr, "step_lo": None, "step_hi": None}
    if corr:
        return {"step": step, "correction": True, "step_lo": 0.0, "step_hi": math.inf}
    d = s["water"][day]
    return {"step": step, "correction": False, "step_lo": max(d - STEP_IN, 0.0), "step_hi": d + STEP_IN}


def step_sides(r):
    """(surely below, possibly below, surely above, possibly above) for a range-test row with an interval; an end
    equal to a bound is inside, compared in mm and rounded as inside()."""
    lo = round(r["step_lo"] * bs.MM_PER_IN, 6)
    hi = math.inf if math.isinf(r["step_hi"]) else round(r["step_hi"] * bs.MM_PER_IN, 6)
    p10, p90 = round(r["p10"], 6), round(r["p90"], 6)
    return hi < p10, lo < p10, lo > p90, hi > p90


def step_text(rs):
    """The gauge-step part of a range cell ('' when no site-day is stepped): below and above as surely–possibly, in %
    of the cell's n, each with its site-day counts (the rounded % cannot carry the 10% rule: 10 of 96 prints as
    10%); a site-day with no interval counts as reported, and the count of stepped ones is given when not all are."""
    st = [r for r in rs if r.get("step_lo") is not None]
    if not st:
        return ""
    n = len(rs)
    c = [0, 0, 0, 0]
    for r in rs:
        if r.get("step_lo") is None:
            k = inside(r["obs_in"], r)
            sides = (k == "below",) * 2 + (k == "above",) * 2
        else:
            sides = step_sides(r)
        c = [a + bool(x) for a, x in zip(c, sides)]
    pc = [f"{100 * k / n:.0f}" for k in c]
    mixed = "" if len(st) == n else f" ({len(st)} of {n} site-days; the rest as reported)"
    return (f"; 0.1\" step{mixed}: below {pc[0]}–{pc[1]}% ({c[0]}–{c[1]} of {n}), "
            f"above {pc[2]}–{pc[3]}% ({c[2]}–{c[3]} of {n})")


def step_lines(rows):
    """Each series' step and its gauge-correction days (distinct days in these rows), printed with the range tables;
    [] when no row carries a step (rows built without the column)."""
    if not any("step" in r for r in rows):
        return []
    steps, stepped, corr = {}, set(), {}
    for r in rows:
        steps[r["series"]] = r.get("step")
        if r.get("step_lo") is not None:
            stepped.add(r["series"])
        if r.get("correction"):
            corr.setdefault(r["series"], set()).add(r["day"])
    st = "; ".join(f"{n} {'none' if s is None else format(s, 'g') + chr(34)}" for n, s in sorted(steps.items()))
    co = "; ".join(f"{n} {len(corr.get(n, ()))}" for n in sorted(stepped)) or "none"
    return [f"Each series' step (`series_step`): {st}.", "",
            f"Gauge corrections (raw daily fall over 0.10\"; scored as 0 in the reported columns, as 0 to no upper limit "
            f"in the step column), distinct days per stepped gauge: {co}.", ""]


STEP_NOTE = ("**Gauge-step column** (`research/PLAN.md`, \"Gauge-step column\"; it can only take a reading away): where "
             "a cell's site-days come from gauges read in 0.1\" steps (SNOTEL), `0.1\" step: below a–b% (i–j of n), above c–d% (k–l of n)` "
             "gives each tail as surely–possibly, with the site-day counts: the 10% rule and any P are read from the "
             "counts, not the rounded %. A SNOTEL day's value d stands for d - 0.10\" (not below zero) to d + "
             "0.10\", whether the gauge rounds or truncates; a gauge correction for 0 to no upper limit; two gauges of "
             "one site for the mean of their ends. Surely outside = the whole interval is past the bound; possibly = "
             "any of it is; equal to a bound is inside. A tail over 10% counts only if the surely share shows it, "
             "within 10% only if the possibly share does; otherwise it depends on the gauge step. The stake has no "
             "step column.")


# ---------------------------------------------------------------- item 1: daily water from the 6 h totals
def core_daily(core, site, day, clock, lead):
    """Forecast daily water (in) at a lead, or None if the run-day is missing or any of the four totals is."""
    run = core["data"].get((site, day - dt.timedelta(days=lead)))
    if not run:
        return None
    vals = [run.get(e) for e in core_ends(day, clock)]
    if any(v is None for v in vals):
        return None
    return sum(v["mm"] for v in vals) / bs.MM_PER_IN


def core_rows(core, series_list, leads=LEADS):
    """One row per (series, day, lead) with a forecast and an observation in the ski season, in the shape
    backtest_score's tables read (model key = the Blend)."""
    rows = []
    for s in series_list:
        for day in sorted(s["water"]):
            if not bs.in_ski(day) or s["water"][day] is None:
                continue
            for lead in leads:
                fc = core_daily(core, s["site"], day, s["clock"], lead)
                if fc is None:
                    continue
                ob = s["water"][day]
                rows.append({"model": MODEL, "site": s["site"], "region": bs.REGION.get(s["site"], s["site"]),
                             "series": s["name"], "clock": s["clock"], "day": day, "season": bs.season_of(day),
                             "run_date": day - dt.timedelta(days=lead), "lead": lead, "fc_in": fc, "obs_in": ob, "water_flag": ob >= bs.WATER_FLAG_IN,
                             "snow_flag": s["snow_flag"].get(day), "approximate": False,
                             "offset_h": (matched_end(day, s["clock"]) - day_end(day, s["clock"])) / dt.timedelta(hours=1)})
    return rows


# ---------------------------------------------------------------- item 2: the matched 24 h period
def qmd_period(qmd, site, day, clock, lead):
    """(record, offset hours) of the 24 h period of the run of day S-N whose end is nearest the observation
    day's end, or None if the run-day is missing or no period ends within MAX_OFFSET_H."""
    run = qmd["data"].get((site, day - dt.timedelta(days=lead)))
    if not run:
        return None
    e = day_end(day, clock)
    end = min(run, key=lambda t: (abs(t - e), t))
    off = (end - e) / dt.timedelta(hours=1)
    if abs(off) > MAX_OFFSET_H:
        return None
    return run[end], off


def inside(obs_in, rec):
    """'inside' if p10 <= observed <= p90 (an observation equal to either is inside), else 'below' / 'above'.
    Compared in mm, rounded to 1e-6 so an observation of 0.00" against a p10 of 0.00 mm is inside."""
    o = round(obs_in * bs.MM_PER_IN, 6)
    if o < round(rec["p10"], 6):
        return "below"
    if o > round(rec["p90"], 6):
        return "above"
    return "inside"


def qmd_rows(qmd, series_list, leads=LEADS):
    rows = []
    for s in series_list:
        step = series_step(s["water"].values())
        for day in sorted(s["water"]):
            if not bs.in_ski(day) or s["water"][day] is None:
                continue
            for lead in leads:
                m = qmd_period(qmd, s["site"], day, s["clock"], lead)
                if m is None:
                    continue
                rec, off = m
                rows.append({"model": MODEL, "site": s["site"], "region": bs.REGION.get(s["site"], s["site"]),
                             "series": s["name"], "clock": s["clock"], "day": day, "season": bs.season_of(day),
                             "run_date": day - dt.timedelta(days=lead),
                             "lead": lead, "obs_in": s["water"][day], "p10": rec["p10"], "p50": rec["p50"],
                             "p90": rec["p90"], "offset_h": off, "fc_in": rec["p50"] / bs.MM_PER_IN,
                             **step_fields(s, day, step)})
    return rows


def qmd_site_days(rows):
    """One row per (site, clock, day, lead): two gauges under one site share one forecast, so their observed
    water is averaged (as backtest_score.site_days) before the range test. The gauge-step interval of the mean is
    the mean of the gauges' lower ends to the mean of their upper ends; if one gauge has no interval, neither has
    the site-day (it counts as reported)."""
    g = {}
    for r in rows:
        g.setdefault((r["site"], r["clock"], r["day"], r["lead"]), []).append(r)
    out = []
    for v in g.values():
        r = dict(v[0], obs_in=statistics.fmean(x["obs_in"] for x in v))
        if "step_lo" in r:
            ok = all(x.get("step_lo") is not None for x in v)
            r["step_lo"] = statistics.fmean(x["step_lo"] for x in v) if ok else None
            r["step_hi"] = statistics.fmean(x["step_hi"] for x in v) if ok else None
        out.append(r)
    return out


def range_cell(rs):
    if not rs:
        return "none"
    c = {k: sum(1 for r in rs if inside(r["obs_in"], r) == k) for k in ("inside", "below", "above")}
    n = len(rs)
    return (f"n={n}{bs.thin(n)}: inside {100 * c['inside'] / n:.0f}%, below {100 * c['below'] / n:.0f}%, "
            f"above {100 * c['above'] / n:.0f}%; p10 = 0 on {100 * sum(1 for r in rs if round(r['p10'], 6) == 0) / n:.0f}%, "
            f"p90 = 0 on {100 * sum(1 for r in rs if round(r['p90'], 6) == 0) / n:.0f}%" + step_text(rs))


def season_note(info, product):
    present = [season_name(y) for y in SEASONS if info[y]["present"]]
    missing = [season_name(y) for y in SEASONS if not info[y]["present"]]
    partial = [f"{season_name(y)} ({len(info[y]['stored'])} of {info[y]['expected']} run-days)"
               for y in SEASONS if info[y]["present"] and len(info[y]["stored"]) + len(info[y]["gap"]) < info[y]["expected"]]
    out = [f"{product} seasons present: {', '.join(present) or 'none'}; **missing (not pulled, not empty): "
           f"{', '.join(missing) or 'none'}**."]
    if partial:
        out.append(f"Seasons only partly pulled: {', '.join(partial)}.")
    return out


EARLY = [y for y in SEASONS if y < bs.STRESS_FROM]
STRESS = [y for y in SEASONS if y >= bs.STRESS_FROM]


# ---------------------------------------------------------------- question 2: the range table by Blend version
# The range table's columns are Blend versions of the percentile (qmd) product, by the RUN date of the forecast
# (not the day it is valid for, not the season). Decided Dec 15 2026 from NOAA's own notices alone, before any
# range-test result was read:
#   * v4.0 from 2020-09-29 (SCN20-78): the qmd files and their QPF24 percentiles start with it.
#   * 2021-05-11, SCN21-27A: a fix to the QMD system itself (a missing check let zero precipitation from the
#     models be quantile-mapped into small non-zero amounts). It was raised for north-west Mexico, but the
#     notice does not say whether CONUS percentiles changed. Unclear, so split: 2020-21 apart from 2021-22.
#     (SCN21-24, 2021-03-29, in season, reweighted the QMD deterministic QPF and fixed the QMD trimean; like
#     SCN22-47 it is silent on the percentiles. It is NOT split, as an exception and not by the rule: a column
#     from Mar 29 to May 10 2021 would hold 13 to 17 Utah site-days a lead, under the 20 a cell needs, so
#     the first column mixes runs before and after it (about 11% after) and the table's header says so.)
#   * 2022-07-19, SCN22-47: the patch replaced the deterministic QPF06 at 54-168 h with v4.1's MMEBC amounts.
#     The notice says nothing about the percentiles, either way. Unclear, so patched v4.0 is its own column.
#   * 2023-01-17, v4.1 (SCN22-131, MDL "NBM Versions"): PQPF calibrated against observed precipitation
#     analyses (MRMS etc.; PNS22-01). A documented change to the percentile product.
#   * 2024-05-15, v4.2 (SCN24-41, PNS23-45): smoothing added to the quantile-mapped precipitation CDFs of
#     the ECMWF ensemble, GEFS and SREF inputs. A documented change to the quantile mapping.
#   * 2025-05-27, v4.3 (the updated v4.3 notice moved it from May 20 after a Critical Weather Day): no
#     documented change to the precipitation percentiles. Its only season, 2025-26, is the held-out one.
#   * v5.0 operational as of 2026-05-05 (NOAA MDL "NBM Versions"; SCN26-24, updated, had "on or about"
#     2026-04-30 with a fallback of May 4 or later): no column includes it. Runs from May 5 are left out (no
#     scored run is that late).
# Notices take effect "starting with the 1200 UTC run" and the range test uses the 06z run (00z fallback),
# which precedes it. A run on an effective date is still assigned to the new version, as question 1 does,
# on what the archive holds and not on the clock: the only in-season case is 2023-01-17, whose 06z percentile
# files already carry v4.1's record set (research-data qmd log; the independent review of PR 20 found the
# archived files for the runs from 12z Jan 16 to 06z Jan 17 were written on Jan 17, after the changeover).
# Sources (weather.gov/media/notification/...): pdf2/scn20-78nbm_v4_aaa.pdf, pdf2/scn21-24nbm_qmd_aaa.pdf,
# pdf2/scn21-27a_v4.0_qmd_pqpf_bug_fix.pdf, pdf2/scn22-47_nbm_v4.0_qpf06_mmebc.pdf, pdf2/scn22-131_nbm_v4.1.pdf,
# pdf2/pns22-01_nbm_v4.1.pdf, pdf_2023_24/pns23-45_nbm_v4.2.pdf, pdf_2023_24/scn24-41_nbm_v4.2.pdf,
# pdf_2025/nbm_v4.3_scn_aaa.pdf, pdf_2026/scn26-24_Updated_NBM_V5.0_aac.pdf; vlab.noaa.gov/web/mdl/nbm-versions.
# Not found: NOAA's per-record qmd change lists for v4.1/v4.2 (NOMADS "ChangesQMD" PDFs), and any notice for the
# record-layout change of 2023-02-03.
QMD_VERSIONS = [   # (key, first run date, first run date of the next group, column head)
    ("v4.0", dt.date(2020, 9, 29), dt.date(2021, 5, 11),
     "v4.0 before the QMD zero-precipitation fix (runs 2020-09-29 to 2021-05-10: 2020-21)"),
    ("v4.0 fixed", dt.date(2021, 5, 11), dt.date(2022, 7, 19),
     "v4.0 after the QMD fix, before the QPF06 patch (runs 2021-05-11 to 2022-07-18: 2021-22)"),
    ("v4.0 patched", dt.date(2022, 7, 19), dt.date(2023, 1, 17),
     "v4.0 after the QPF06 patch (runs 2022-07-19 to 2023-01-16: 2022-23 to Jan 16)"),
    ("v4.1", dt.date(2023, 1, 17), dt.date(2024, 5, 15),
     "v4.1 (runs 2023-01-17 to 2024-05-14: 2022-23 from Jan 17, 2023-24)"),
    ("v4.2", dt.date(2024, 5, 15), dt.date(2025, 5, 27),
     "v4.2 (runs 2024-05-15 to 2025-05-26: 2024-25)"),
    ("held-out", dt.date(2025, 5, 27), dt.date(2026, 5, 5),
     "2025-26 (stress test, held out): v4.3 (runs 2025-05-27 to 2026-05-04)"),
]
V5_FROM = QMD_VERSIONS[-1][2]
assert bs.season_of(QMD_VERSIONS[-1][1]) + 1 == bs.STRESS_FROM == bs.season_of(dt.date(2025, 11, 1)), \
    "the held-out version group must be the stress-test season"


def qmd_version(r):
    """The range-test version group of a row, by the run date of its forecast; None outside every group
    (before v4.0 or from v5.0 on)."""
    rd = r["run_date"]
    for key, first, nxt, _ in QMD_VERSIONS:
        if first <= rd < nxt:
            return key
    return None


def version_seasons(first, nxt):
    """Seasons (Nov 1 to Apr 30 run-days) a version's run-date span overlaps."""
    return [y for y in SEASONS if first < dt.date(y + 1, 5, 1) and nxt > dt.date(y, 11, 1)]


def version_cell(rs, key, info, fn):
    """A version-group cell: 'not pulled' when none of the seasons its span overlaps is present."""
    _, first, nxt, _ = next(v for v in QMD_VERSIONS if v[0] == key)
    if not any(info[y]["present"] for y in version_seasons(first, nxt)):
        return "not pulled"
    return fn([r for r in rs if qmd_version(r) == key])


def offsets_line(rs):
    c = {}
    for r in rs:
        c[r["offset_h"]] = c.get(r["offset_h"], 0) + 1
    return ", ".join(f"{o:+g} h: {n}" for o, n in sorted(c.items())) or "none"


def is_wet(r):
    return r["p50"] >= RANGE_WET_IN * bs.MM_PER_IN - 1e-9


def range_md(rows, info):
    steps = step_lines(rows)
    rows = qmd_site_days(rows)
    outside = sum(1 for r in rows if qmd_version(r) is None)
    out = ["# Question 2: daily range test, the Blend's 24 h percentiles (NOAA archive)", "",
           "Share of observed 24 h water inside the Blend's 10th to 90th percentile (nominally 80%: 10% below, "
           "10% above), below p10 and above p90; an observation equal to p10 or p90 is inside. **Where p10 is 0 "
           "the lower tail cannot occur** (water is never below zero, and a dry day counts as inside), so inside "
           "can run above 80% without the range being too wide. **Both 10% tails are nominal, and each is a "
           "ceiling, not a target**: an observation equal to a bound is inside, so ties cut the strict misses. "
           "Where p90 is 0 as well (a dry forecast) a calibrated product is exceeded on at most 10% of days "
           "(a 97% dry chance gives p90 = 0 and 3% above), so \"above\" under 10% does not show the upper bound "
           "is too high. For calibrated quantiles each strict tail has probability at most 10%; an observed rate "
           "can exceed that by chance, especially in a small sample, so a tail over 10% counts against the "
           "product only when the cell is large enough to rule chance out. Each cell gives the share of its site-days with p10 = 0 and with "
           "p90 = 0 (none in the p50 tables, where p90 is at least p50). 06z run of day S-N (00z where "
           "logged as the fallback). The 24 h period is the one ending nearest the observation day's end; "
           "\"offsets\" = period end minus the day's end, in hours, with the site-days at each. A site with two "
           "gauges counts once a day (their mean). Cells under 20 site-days are marked **thin**. This speaks for "
           "the percentile product alone, not the ensemble envelope or the Blend's 6 h totals.", "",
           "**Columns are Blend versions of the percentile product, by the run date of the forecast** (not the day "
           "it is valid for, not the season); each head gives its version and run-date span. The groups were fixed "
           "from NOAA's service change notices before any result was read (reasons: `pipeline/blend_score.py`, "
           "above QMD_VERSIONS). Where a notice left unclear whether the percentiles changed (the May 2021 QMD fix, "
           "the July 2022 QPF06 patch) the runs either side stay apart, with one exception: the notice of "
           "2021-03-29 (SCN21-24) is equally silent, but the column it would open is too small to read, so the "
           "first column mixes runs before and after it (about 11% after). 2025-26 (v4.3) stays held out. **No "
           "column includes v5.x**, the Blend in operation since spring 2026.", "",
           "**How to read it (fixed before any result):** v4.1 and v4.2 answer the question, each on its own, and "
           "a reading counts only if both show it; 2025-26 is the check; the three v4.0 columns are history. "
           "**A column is also a set of winters** (v4.0 after the patch is early season only: November 2022 to Jan 16 2023), so a "
           "difference between columns cannot be put down to the Blend version alone.", "",
           *season_note(info, "Percentile (qmd)"), ""]
    if any(r.get("step_lo") is not None for r in rows):
        out += [STEP_NOTE, ""]
    out += steps
    if outside:
        out += [f"Site-days whose run falls in no version group (left out): {outside}.", ""]
    heads = [v[3] for v in QMD_VERSIONS]
    for clock in sorted({r["clock"] for r in rows}) or ["calendar day"]:
        out += [f"## {'SNOTEL (calendar day)' if clock == 'calendar day' else 'Alta-Collins stake (' + clock + ')'}", ""]
        rc = [r for r in rows if r["clock"] == clock]
        for sub, keep in (("all days", lambda r: True), (f"p50 >= {RANGE_WET_IN:.2f}\"", is_wet)):
            out += [f"### {sub}", "", "| region | lead | offsets | " + " | ".join(heads) + " |",
                    "|---|---|---|" + "---|" * len(heads)]
            for reg in sorted({r["region"] for r in rc}):
                for lead in LEADS:
                    g = [r for r in rc if r["region"] == reg and r["lead"] == lead]
                    if not g:
                        out.append(f"| {reg} | {lead} | none | no period within {MAX_OFFSET_H} h |" + " |" * (len(heads) - 1))
                        continue
                    s = [r for r in g if keep(r)]
                    out.append(f"| {reg} | {lead} | {offsets_line(s)} | " +
                               " | ".join(version_cell(s, v[0], info, range_cell) for v in QMD_VERSIONS) + " |")
            out.append("")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- question 1: the forecast-binned table by Blend version
VERSION_GROUPS = ["older", "post-patch", "held-out"]


def version_group(r):
    """Which Blend a question 1 row belongs to, by the RUN date of its forecast (not the day it is valid for):
    'held-out' for a run in 2025-26 or later (the stress-test season, as before), 'older' for a run before
    VERSION_SPLIT, 'post-patch' for a run on or after it through 2024-25."""
    rd = r["run_date"]
    if bs.season_of(rd) >= bs.STRESS_FROM:
        return "held-out"
    return "older" if rd < VERSION_SPLIT else "post-patch"


def version_heads():
    last = season_name(bs.STRESS_FROM - 1)
    return [f"older Blend: v4.0 before its QPF06 patch (runs before {VERSION_SPLIT.isoformat()})",
            f"post-patch Blend through {last}: v4.0 patched, v4.1, v4.2 (runs {VERSION_SPLIT.isoformat()} through {last})",
            bs.season_label(bs.STRESS_FROM)]


def binned_cell(rs):
    """A forecast-binned cell: n (thin under bs.MIN_N), the mean forecast, and observed water as mean, median
    [25th, 75th] and 10th to 90th percentile (bs.percentile throughout); the 10th and 90th only at
    RANGE_ENDS_MIN_N site-days or more."""
    if not rs:
        return "none"
    o = [x["obs_in"] for x in rs]
    n = len(rs)
    ends = (f"[{bs.percentile(o, 10):.2f}, {bs.percentile(o, 90):.2f}]" if n >= RANGE_ENDS_MIN_N
            else f"n/a (under {RANGE_ENDS_MIN_N})")
    return (f"n={n}{bs.thin(n)}: fc mean {statistics.fmean(x['fc_in'] for x in rs):.2f}; obs mean {statistics.fmean(o):.2f}, "
            f"median {statistics.median(o):.2f} [{bs.percentile(o, 25):.2f}, {bs.percentile(o, 75):.2f}], "
            f"10th–90th {ends}")


def fc_binned_by_version(rows):
    """backtest_score.fc_binned_table for the Blend alone, with its pooled column split by Blend version
    (version_group) and each cell from binned_cell. Same bins, same site-day collapse."""
    rows = bs.site_days(rows)
    heads = version_heads()
    out = ["### Observed water given the forecast (binned by forecast daily water, inches), by Blend version", "",
           "Days are picked by what the Blend said, not by what fell. Bin edges fixed before any result; an edge value "
           "belongs to the higher bin. A site with two gauges counts once a day (the gauges' mean). Columns go by the "
           "**run date** of the forecast, not the day it is valid for. The split is the v4.0 QPF06 patch (12z run of "
           "Jul 19 2022, NWS SCN22-47), which changed the 6 h totals at 54 to 168 h this table is built from: runs before "
           f"{VERSION_SPLIT.isoformat()} (in practice 2020-21 and 2021-22) are the older Blend; later runs through "
           f"{season_name(bs.STRESS_FROM - 1)} are v4.0 patched, v4.1 (Jan 2023) and v4.2 (May 2024) together; "
           f"{season_name(bs.STRESS_FROM)} (v4.3) stays held out. "
           "**No column includes v5.x**, the Blend in operation since spring 2026 (NWS SCN26-24). Each cell: n; \"fc mean\" = mean forecast water of its "
           "site-days; observed water as mean, median [25th, 75th percentile] and 10th–90th percentile (the ends of an "
           f"80% range; printed only at {RANGE_ENDS_MIN_N} site-days or more).", ""]
    for lead in sorted({r["lead"] for r in rows}):
        g = [r for r in rows if r["lead"] == lead]
        out += [f"#### Blend, lead {lead}", "",
                "| region | clock | forecast bin | " + " | ".join(heads) + " |", "|---|---|---|" + "---|" * len(heads)]
        for reg, clock in sorted({(r["region"], r["clock"]) for r in g}):
            rg = [r for r in g if r["region"] == reg and r["clock"] == clock]
            for b in bs.FC_BIN_LABELS:
                rb = [r for r in rg if bs.fc_bin(r["fc_in"]) == b]
                out.append(f"| {reg} | {clock} | {b} | " +
                           " | ".join(binned_cell([r for r in rb if version_group(r) == v]) for v in VERSION_GROUPS) + " |")
        out.append("")
    return out


def q1_md(rows, info):
    out = ["# Question 1: the Blend from NOAA's archive (07z run, 6 h totals), six seasons", "",
           "Daily forecast water = the four 6 h totals ending at the synoptic hour nearest the observation day's "
           "end and the three before it (SNOTEL day: 06Z to 06Z, offset -2 h; Alta-Collins stake: 12Z to 12Z, "
           "offset +1 h). Lead N = the run of day S-N. \"Blend\" below is this NOAA series, not Open-Meteo's. "
           "Cells under 20 site-days are marked **thin**. The forecast-binned table splits the earlier seasons by "
           f"Blend version (runs before / from {VERSION_SPLIT.isoformat()}); the by-site table is per season and has "
           "no pooled row.", "",
           *season_note(info, "Core"), ""]
    if any(r["clock"].startswith("stake") for r in rows):
        out += [bs.STAKE_CLOCK_DOUBT, ""]
    out += fc_binned_by_version(rows) + [""]
    out += bs.bias_table(rows, ["model", "series", "lead", "season"], "By site, lead and season (all days, and the two storm-day flags)")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- coverage (counts only)
def coverage_md(core, qmd, crows, qrows, geo=None):
    """crows / qrows: the rows of core_rows and qmd_rows; collapsed to site-days here. With geo (gauge_geometry),
    the per-gauge tables' site-days follow the pooled counts, which are unchanged."""
    def by(rows):
        c = {}
        for r in rows:
            k = (r["clock"], r["lead"], r["season"])
            c[k] = c.get(k, 0) + 1
        return c

    out = ["# Blend (NOAA archive) coverage: counts only", "",
           "Site-days (one per site, clock and day; two gauges under one site count once) in the ski season "
           "(Nov 15 to Apr 15) with a forecast at the lead and an observation. No observed value is used here, and "
           "no forecast value except the p50 that splits the last table's wet days.", ""]
    for name, prod, srows in (("Core 6 h totals (question 1)", core, bs.site_days(crows)),
                              ("Percentiles (question 2)", qmd, qmd_site_days(qrows))):
        info = prod["seasons"]
        sd = by(srows)
        out += [f"## {name}", "", *season_note(info, name.split()[0]), "",
                "| season | file | run-days stored | expected | gap days (logged) | fallback days | partial days | not fetched |",
                "|---|---|---|---|---|---|---|---|"]
        for y in SEASONS:
            i = info[y]
            nf = i["expected"] - len(i["stored"]) - len(i["gap"]) if i["present"] else i["expected"]
            out.append(f"| {season_name(y)} | {'yes' if i['present'] else 'missing'} | {len(i['stored'])} | {i['expected']} | "
                       f"{', '.join(map(str, i['gap'])) or 0} | {', '.join(map(str, i['fallback'])) or 0} | "
                       f"{len(i['partial'])} | {nf} |")
        out += ["", "| clock | lead | " + " | ".join(season_name(y) for y in SEASONS) + " | before 2025-26 | 2025-26 |",
                "|---|---|" + "---|" * (len(SEASONS) + 2)]
        for clock in sorted({k[0] for k in sd}):
            for lead in LEADS:
                cells = [sd.get((clock, lead, y), 0) for y in SEASONS]
                out.append(f"| {clock} | {lead} | " + " | ".join(map(str, cells)) +
                           f" | {sum(sd.get((clock, lead, y), 0) for y in EARLY)} | {sum(sd.get((clock, lead, y), 0) for y in STRESS)} |")
        out += ["", "Offsets used (period end minus the observation day's end, hours: site-days):", "",
                "| clock | lead | offsets |", "|---|---|---|"]
        for clock in sorted({r["clock"] for r in srows}):
            for lead in LEADS:
                out.append(f"| {clock} | {lead} | {offsets_line([r for r in srows if r['clock'] == clock and r['lead'] == lead])} |")
        out.append("")
    out += version_coverage(qmd_site_days(qrows))
    text = "\n".join(out) + "\n"
    if geo is not None:
        text += "\n".join(gauge_coverage(crows, qrows, geo)) + "\n"
    return text


def version_coverage(srows):
    """Question 2's site-days per Blend version group (QMD_VERSIONS, by run date), by clock, region and lead:
    all days / days with p50 >= RANGE_WET_IN. Counts only: the wet split reads the forecast p50, never an
    observed value, and nothing is compared."""
    heads = [v[3] for v in QMD_VERSIONS]
    out = ["## Percentiles (question 2) by Blend version: site-days, all days / p50 >= "
           f"{RANGE_WET_IN:.2f}\"", "",
           "The range test's columns (by run date; `QMD_VERSIONS` in `pipeline/blend_score.py`). Cell: all days / "
           f"days whose forecast p50 is at least {RANGE_WET_IN:.2f}\" (a forecast value; no observed value is used). "
           "No column includes v5.x.", ""]
    outside = sum(1 for r in srows if qmd_version(r) is None)
    if outside:
        out += [f"Site-days in no version group: {outside}.", ""]
    out += ["| clock | region | lead | " + " | ".join(heads) + " |", "|---|---|---|" + "---|" * len(heads)]
    for clock in sorted({r["clock"] for r in srows}):
        for reg in sorted({r["region"] for r in srows if r["clock"] == clock}):
            for lead in LEADS:
                g = [r for r in srows if r["clock"] == clock and r["region"] == reg and r["lead"] == lead]
                cells = []
                for v in QMD_VERSIONS:
                    gv = [r for r in g if qmd_version(r) == v[0]]
                    cells.append(f"{len(gv)} / {sum(1 for r in gv if is_wet(r))}")
                out.append(f"| {clock} | {reg} | {lead} | " + " | ".join(cells) + " |")
    out.append("")
    return out


# ---------------------------------------------------------------- per-gauge tables: each gauge against its forecast point
# The pooled tables mix gauges that sit on the Blend grid point they are scored against with gauges kilometres
# away (IMPROVE.md, gauge pairing). These tables score each gauge alone, with its distance printed on every row.
CO_LOCATED_KM = 2.5   # pairing rule: a gauge within this great-circle distance of the grid point its forecast was
                      # read at is "co-located"; beyond it, or with either position unknown, "mismatched". A distance
                      # cut and nothing more. Written down Dec 15-16 2026 on geometry (it separates the gauges at 0.1 to
                      # 2.4 km from those at 4.2 km and beyond), but NOT blind to per-gauge results: the by-series bias
                      # table in q1_blend.md and an exploratory count of lead-1 wet-day range misses for the SNOTEL
                      # gauges (Dec 15; two of its numbers are on research/backtest.md) already existed. Still unseen
                      # per gauge when it was set: the forecast-binned table, the range test at lead 2, its all-days
                      # cells and its v4.0 columns (for the SNOTEL gauges; the stake's tables were already
                      # published whole). Hence the two neighbouring cuts below, printed on every row
                      # (PR 23 review, addition 1): a co-located finding states whether it holds under both.
WIDER_KM = 5.0        # the wider neighbouring cut: mismatched gauges within it are labelled "within 5 km"
# The narrower neighbouring cut, "same cell": the gauge lies in the grid cell of the point its forecast was read at,
# i.e. that point is the gauge's nearest grid point on the grid's own plane (both offsets under half a cell). The scorer
# has the grid points' lat/lon (stats files, 4 decimals) but not the grid's indices, so the offsets come from projecting
# both positions with the NBM CONUS grid's Lambert conformal definition (NBM_LCC; GRIB2 grid template 3.30 of the core
# files: tangent at 25 N, LoV 265 E, spherical earth 6,371,200 m, 2,539.703 m spacing). lattice_check confirms the
# definition on the stored points: every pair of sites' grid points must be a whole number of cells apart (within
# LATTICE_TOL; the 4-decimal rounding of the stored lat/lon leaves about 0.003 cell). A gauge within LATTICE_TOL of a
# cell edge cannot be placed and is not "same cell".
NBM_LCC = {"lat0": 25.0, "lov": -95.0, "r_m": 6371200.0, "dx_m": 2539.703}
LATTICE_TOL = 0.01    # cells
ALTA_COLLINS_ELEV_M = 2945.0   # the Alta-Collins plot (University of Utah, Hive record 6hdjr-stw17, Alta-Collins
                               # 2023-24 dataset: "elevation of 2945 m"; 9,662 ft in pipeline/obs.json's report note)
EARTH_R_KM = 6371.0   # as blend_archive_fetch.Grid, which picked the grid points
PER_GAUGE_LEADS = (1, 2)
STATIONS_CSV = pathlib.PurePosixPath("quicklook/stations.csv")   # on research-data: AWDB station metadata
                      # (triplet, lat, lon, elev_ft), written by quicklook/scripts/fetch_wteq.py from the same AWDB
                      # stations endpoint backtest_fetch.py reads snotel_meta.json from (which keeps only the time zone).
                      # Coordinates only are read; nothing else in quicklook/ is used.
FT = 0.3048


def great_circle_km(lat1, lon1, lat2, lon2):
    """Haversine distance (km) on a sphere of EARTH_R_KM."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_R_KM * math.asin(math.sqrt(a))


def pairing(km):
    """'co-located' within CO_LOCATED_KM (an exact CO_LOCATED_KM is within); else, or unknown, 'mismatched'."""
    return "co-located" if km is not None and km <= CO_LOCATED_KM + 1e-9 else "mismatched"


class GeometryError(ValueError):
    """The per-gauge geometry cannot be trusted: stops the per-gauge tables only, never the pooled ones."""


def lcc_xy(lat, lon):
    """Position (m) on the plane of the NBM CONUS grid (Lambert conformal, NBM_LCC)."""
    p = NBM_LCC
    phi0 = math.radians(p["lat0"])
    n = math.sin(phi0)
    f = math.cos(phi0) * math.tan(math.pi / 4 + phi0 / 2) ** n / n
    rho = p["r_m"] * f / math.tan(math.pi / 4 + math.radians(lat) / 2) ** n
    rho0 = p["r_m"] * f / math.tan(math.pi / 4 + phi0 / 2) ** n
    th = n * math.radians(lon - p["lov"])
    return rho * math.sin(th), rho0 - rho * math.cos(th)


def cell_offset(lat, lon, glat, glon):
    """(dx, dy) of a position from a grid point, in grid cells on the grid's plane."""
    x, y = lcc_xy(lat, lon)
    gx, gy = lcc_xy(glat, glon)
    return (x - gx) / NBM_LCC["dx_m"], (y - gy) / NBM_LCC["dx_m"]


def lattice_check(gp):
    """Raise GeometryError unless every stored grid point is a whole number of cells from the first (NBM_LCC holds)."""
    pts = sorted(gp.items())
    for site, g in pts[1:]:
        for d in cell_offset(g["lat"], g["lon"], pts[0][1]["lat"], pts[0][1]["lon"]):
            if abs(d - round(d)) > LATTICE_TOL:
                raise GeometryError(f"grid point of {site} is {d:.3f} cells from {pts[0][0]}'s: not on the NBM_LCC grid")


def same_cell(off):
    """True if both offsets are under half a cell by more than LATTICE_TOL; None if the offset is unknown."""
    if off is None:
        return None
    return max(abs(off[0]), abs(off[1])) < 0.5 - LATTICE_TOL


def cut_label(km, in_cell):
    """The row label: the pairing plus the neighbouring cut the gauge falls in."""
    if pairing(km) == "co-located":
        return "co-located; same cell" if in_cell else "co-located"
    return "mismatched; within 5 km" if km is not None and km <= WIDER_KM + 1e-9 else "mismatched"


def grid_points(root):
    """{site: {"lat", "lon", "km"}} of the grid point each site's forecast rows were read at, from every
    blend/<product>/<season>-stats.json ("grid_points", written by blend_archive_fetch.py). All files must agree;
    {} if none has it."""
    import json
    found, sets = {}, {}
    for f in sorted((root / "blend").glob("*/*-stats.json")):
        gp = json.loads(f.read_text()).get("grid_points") or {}
        sets[f] = set(gp)
        for site, p in gp.items():
            v = (p["lat"], p["lon"], p["km"])
            if found.setdefault(site, v) != v:
                raise GeometryError(f"grid point of {site} differs between stats files ({f}): per-gauge distances undefined")
    for f, have in sets.items():
        if have != set(found):
            raise GeometryError(f"{f} lacks the grid point of {', '.join(sorted(set(found) - have))}: not agreement")
    return {s: {"lat": v[0], "lon": v[1], "km": v[2]} for s, v in found.items()}


def gauge_meta(root, series_list):
    """{series name: {"site", "lat", "lon", "elev_m", "target_m"}} for every observed series. SNOTEL: position from
    STATIONS_CSV, elevation from pipeline/obs.json (the scorer's own list; STATIONS_CSV's must agree). The Alta-Collins
    stake: the CLN site point of pipeline/flow.json (Alta-Collins), the plot's own elevation ALTA_COLLINS_ELEV_M. target_m: the site
    target's elevation in flow.json (the grid cell's own height is unknown: the Blend archive has no terrain field).
    A gauge without a position gets lat = lon = None."""
    import json
    obs_cfg = json.loads((HERE / "obs.json").read_text())
    flow = {s["code"]: s for s in json.loads((HERE / "flow.json").read_text())["sites"]}
    pos = {}
    p = root / STATIONS_CSV
    if p.exists():
        with p.open() as fh:
            for r in csv.DictReader(fh):
                if r["triplet"] in pos:
                    raise GeometryError(f"{STATIONS_CSV}: two rows for {r['triplet']}")
                pos[r["triplet"]] = r
    by_name = {}
    for site in obs_cfg["sites"]:
        for st in site["stations"]:
            r = pos.get(st["triplet"])
            if r is not None and abs(float(r["elev_ft"]) - st["elev_ft"]) > 1:
                raise GeometryError(f"{st['triplet']}: elevation {r['elev_ft']} ft in {STATIONS_CSV}, {st['elev_ft']} in obs.json")
            by_name[f"{st['name']} (SNOTEL)"] = {
                "site": site["code"], "lat": float(r["lat"]) if r else None, "lon": float(r["lon"]) if r else None,
                "elev_m": st["elev_ft"] * FT, "target_m": flow.get(site["code"], {}).get("target_m")}
    cln = flow.get("CLN", {})
    by_name["Alta-Collins (stake)"] = {"site": "CLN", "lat": cln.get("lat"), "lon": cln.get("lon"),
                                       "elev_m": ALTA_COLLINS_ELEV_M, "target_m": cln.get("target_m")}
    return {s["name"]: by_name.get(s["name"], {"site": s["site"], "lat": None, "lon": None, "elev_m": None, "target_m": None})
            for s in series_list}


def gauge_geometry(meta, gp, products=()):
    """{series name: meta + "km" (gauge to its site's grid point, or None), "dz_m" (gauge minus site target, or
    None), "label" (pairing: decides which table a gauge is in), "cell_offset" ((dx, dy) in cells, or None), "cut"
    (the printed label: pairing plus neighbouring cut)}, plus a "_notes" list: grid_km values in the forecast files that disagree with the
    stats files' grid points."""
    lattice_check(gp)
    geo = {}
    for name, m in meta.items():
        g = gp.get(m["site"])
        known = g is not None and m["lat"] is not None and m["lon"] is not None
        km = great_circle_km(m["lat"], m["lon"], g["lat"], g["lon"]) if known else None
        off = cell_offset(m["lat"], m["lon"], g["lat"], g["lon"]) if known else None
        dz = m["elev_m"] - m["target_m"] if m["elev_m"] is not None and m["target_m"] is not None else None
        geo[name] = dict(m, km=km, dz_m=dz, label=pairing(km), cell_offset=off, cut=cut_label(km, same_cell(off)))
    notes = []
    for prod in products:
        for site, kms in sorted(prod.get("grid_km", {}).items()):
            if site in gp and any(abs(k - gp[site]["km"]) > 0.005 for k in kms):
                notes.append(f"{site}: grid_km in the forecast rows {sorted(kms)} against {gp[site]['km']} in the stats files")
    return {"gauges": geo, "notes": notes}


def gauge_order(geo):
    """Series names, co-located first, then by distance (unknown last), then name."""
    g = geo["gauges"]
    return sorted(g, key=lambda n: (g[n]["label"] != "co-located", g[n]["km"] is None, g[n]["km"] or 0, n))


def fmt_km(km):
    return "unknown" if km is None else f"{km:.2f}"


def fmt_dz(dz):
    return "unknown" if dz is None else f"{dz:+.0f}"


def geometry_table(geo):
    out = ["| gauge | site | km to forecast point | cells from it (x, y) | elevation: gauge minus site target (m) | pairing |",
           "|---|---|---|---|---|---|"]
    for n in gauge_order(geo):
        g = geo["gauges"][n]
        off = "unknown" if g.get("cell_offset") is None else f"{g['cell_offset'][0]:+.2f}, {g['cell_offset'][1]:+.2f}"
        out.append(f"| {n} | {g['site']} | {fmt_km(g['km'])} | {off} | {fmt_dz(g['dz_m'])} | {g['cut']} |")
    out += [""] + [f"Grid point check: {x}." for x in geo["notes"]] + ([""] if geo["notes"] else [])
    return out


def gauge_lead_cell(rs, fn):
    """A per-gauge cell: 'none'; under bs.MIN_N site-days only n and 'thin' (no percentage, no median); else fn."""
    if not rs:
        return "none"
    if len(rs) < bs.MIN_N:
        return f"n={len(rs)} thin"
    return fn(rs)


PER_GAUGE_HEADER = [
    "# Per-gauge tables (each gauge scored alone against its site's forecast point)", "",
    "**Read this before any number below.**", "",
    f"- **Mismatched gauges are printed for completeness and are not to be used for a finding.** A gauge is "
    f"co-located when it lies within {CO_LOCATED_KM} km of the Blend grid point its forecast was read at "
    "(`CO_LOCATED_KM` in `pipeline/blend_score.py`), mismatched beyond that or where a position is unknown: a "
    "distance cut, nothing more. The pooled regional tables (q1_blend.md, q2_range.md) mix both kinds.",
    "- **The 2.5 km cut was not set blind.** It was written down on geometry, but after per-gauge figures existed: "
    "the by-series bias table in q1_blend.md and an exploratory count of lead-1 wet-day range misses for the SNOTEL "
    "gauges (Dec 15 2026; two of its numbers are on `research/backtest.md`). Still unseen per gauge when it was set: "
    "the forecast-binned table, the range test at lead 2, its all-days cells and its v4.0 columns (for the SNOTEL "
    "gauges; the stake's tables were already published whole).",
    f"- **So a finding from the co-located gauges counts only if it is stated together with whether it holds under "
    f"the two neighbouring cuts:** same cell only (label \"co-located; same cell\": the gauge lies in the grid cell "
    f"of its forecast point, from the offsets in cells on the grid's own plane) and the wider cut that adds the "
    f"gauges within {WIDER_KM:g} km (label \"mismatched; within {WIDER_KM:g} km\"). The labels only mark the cuts; "
    "which table a gauge is printed in still follows the 2.5 km rule. Under each cut the finding is read from that "
    "cut's gauges by the same rule; where a cut has no gauge for the place, or adds none, say \"not testable under "
    "that cut\", which is not \"holds\".",
    "- **The range table is read by `research/PLAN.md`'s rule** (\"How the range test is read\"): v4.1 and v4.2 "
    "each answer on their own and a reading counts only if both show it; 2025-26 is the check; the three v4.0 "
    "columns are history; the wet-day tables (p50 at least 0.10\") decide anything about how wide a range should "
    "be, and the all-days tables are context only.",
    "- **One gauge is one place**, and days within one storm are correlated, so a gauge's n overstates the "
    "independent evidence. **No column is today's Blend** (no column includes v5.x).",
    f"- Same matching, clocks, bins, wet-day rule, ties and version groups as the pooled tables; no two gauges are "
    f"averaged (a two-gauge site gives two rows, each against the one forecast). Leads {', '.join(map(str, PER_GAUGE_LEADS))}. "
    f"Cells under {bs.MIN_N} site-days print n and \"thin\" only.",
    "- Distance: great circle from the gauge (SNOTEL: AWDB station metadata; the Alta-Collins stake: the CLN site "
    "point) to the grid point in the pull's stats files. Cells: offset on the NBM grid's Lambert conformal plane "
    "(`NBM_LCC`), in grid cells. Elevation: gauge (the stake: the Alta-Collins plot, 2,945 m) minus the site target's "
    "elevation (`pipeline/flow.json`); the grid cell's own height is unknown (no terrain field in the archive).", ""]


def per_gauge_q1(crows, geo):
    """Question 1's forecast-binned table, one gauge at a time (no site-day collapse), leads PER_GAUGE_LEADS."""
    heads = version_heads()
    out = ["## Question 1 per gauge: observed water given the forecast (07z core), by Blend version", ""]
    for lab, title in (("co-located", "Co-located gauges"),
                       ("mismatched", "Mismatched gauges (printed for completeness; not for any finding)")):
        names = [n for n in gauge_order(geo) if geo["gauges"][n]["label"] == lab]
        for lead in PER_GAUGE_LEADS:
            out += [f"### {title}, lead {lead}", "",
                    "| gauge | km | elev. diff (m) | pairing | forecast bin | " + " | ".join(heads) + " |",
                    "|---|---|---|---|---|" + "---|" * len(heads)]
            for n in names:
                g = geo["gauges"][n]
                rg = [r for r in crows if r["series"] == n and r["lead"] == lead]
                for bn in bs.FC_BIN_LABELS:
                    rb = [r for r in rg if bs.fc_bin(r["fc_in"]) == bn]
                    out.append(f"| {n} | {fmt_km(g['km'])} | {fmt_dz(g['dz_m'])} | {g['cut']} | {bn} | " +
                               " | ".join(gauge_lead_cell([r for r in rb if version_group(r) == v], binned_cell)
                                          for v in VERSION_GROUPS) + " |")
            out.append("")
    return out


def per_gauge_q2(qrows, info, geo):
    """Question 2's range table, one gauge at a time (no two-gauge mean), both subsets, leads PER_GAUGE_LEADS."""
    heads = [v[3] for v in QMD_VERSIONS]
    out = ["## Question 2 per gauge: daily range test (06z percentiles), by Blend version", ""]
    if any(r.get("step_lo") is not None for r in qrows):
        out += [STEP_NOTE, ""]
    out += step_lines(qrows)
    for lab, title in (("co-located", "Co-located gauges"),
                       ("mismatched", "Mismatched gauges (printed for completeness; not for any finding)")):
        names = [n for n in gauge_order(geo) if geo["gauges"][n]["label"] == lab]
        for sub, keep in (("all days (context only)", lambda r: True), (f"p50 >= {RANGE_WET_IN:.2f}\"", is_wet)):
            out += [f"### {title}, {sub}", "",
                    "| gauge | km | elev. diff (m) | pairing | lead | offsets | " + " | ".join(heads) + " |",
                    "|---|---|---|---|---|---|" + "---|" * len(heads)]
            for n in names:
                g = geo["gauges"][n]
                for lead in PER_GAUGE_LEADS:
                    s = [r for r in qrows if r["series"] == n and r["lead"] == lead and keep(r)]
                    out.append(f"| {n} | {fmt_km(g['km'])} | {fmt_dz(g['dz_m'])} | {g['cut']} | {lead} | {offsets_line(s)} | " +
                               " | ".join(version_cell(s, v[0], info, lambda x: gauge_lead_cell(x, range_cell))
                                          for v in QMD_VERSIONS) + " |")
            out.append("")
    return out


def per_gauge_md(crows, qrows, qmd_info, geo):
    out = PER_GAUGE_HEADER + ["## Where each gauge sits", ""] + geometry_table(geo)
    out += per_gauge_q1(crows, geo) + per_gauge_q2(qrows, qmd_info, geo)
    return "\n".join(out) + "\n"


def gauge_coverage(crows, qrows, geo):
    """Counts only: site-days per gauge for the per-gauge tables (leads PER_GAUGE_LEADS). Question 1: by version
    group (all days). Question 2: by version group, all days / p50 wet (a forecast value; no observed value)."""
    out = ["## Per-gauge tables: site-days per gauge (counts only)", "",
           f"Each gauge alone (two gauges of one site are two rows). Pairing: within {CO_LOCATED_KM} km of the forecast "
           "grid point = co-located (`CO_LOCATED_KM`); \"same cell\" and \"within 5 km\" mark the two neighbouring cuts. "
           "Elevation: gauge minus the site target (m).", ""]
    out += geometry_table(geo)
    out += ["### Question 1 (core): site-days by version group", "",
            "| gauge | pairing | lead | " + " | ".join(VERSION_GROUPS) + " |", "|---|---|---|" + "---|" * len(VERSION_GROUPS)]
    for n in gauge_order(geo):
        for lead in PER_GAUGE_LEADS:
            g = [r for r in crows if r["series"] == n and r["lead"] == lead]
            out.append(f"| {n} | {geo['gauges'][n]['cut']} | {lead} | " +
                       " | ".join(str(sum(1 for r in g if version_group(r) == v)) for v in VERSION_GROUPS) + " |")
    out += ["", f"### Question 2 (percentiles): site-days by version group, all days / p50 >= {RANGE_WET_IN:.2f}\"", "",
            "| gauge | pairing | lead | " + " | ".join(v[0] for v in QMD_VERSIONS) + " |", "|---|---|---|" + "---|" * len(QMD_VERSIONS)]
    for n in gauge_order(geo):
        for lead in PER_GAUGE_LEADS:
            g = [r for r in qrows if r["series"] == n and r["lead"] == lead]
            cells = []
            for v in QMD_VERSIONS:
                gv = [r for r in g if qmd_version(r) == v[0]]
                cells.append(f"{len(gv)} / {sum(1 for r in gv if is_wet(r))}")
            out.append(f"| {n} | {geo['gauges'][n]['cut']} | {lead} | " + " | ".join(cells) + " |")
    out.append("")
    return out


# ---------------------------------------------------------------- item 3: NOAA's Blend against Open-Meteo's
def ratio_pct(xs, q):
    """Percentile that tolerates infinite ratios (Open-Meteo 0, NOAA > 0)."""
    s = sorted(xs)
    pos = (len(s) - 1) * q / 100
    lo, hi = int(pos), min(int(pos) + 1, len(s) - 1)
    if s[hi] == float("inf"):
        return float("inf") if pos > lo or s[lo] == float("inf") else s[lo]
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def crosscheck_rows(core, prev, series_list, seasons=XCHECK_SEASONS):
    """For each site, clock and ski-season day of the given seasons and each lead Open-Meteo's strict Blend
    has (1-6): NOAA's lead-N daily water (core_daily) and Open-Meteo's (backtest_score.assemble on the same
    clock's hours), both in inches. No observation is used; a site's days are those of its series' clock."""
    rows, seen = [], set()
    for s in series_list:
        key = (s["site"], s["clock"])
        if key in seen:
            continue
        seen.add(key)
        p = prev.get(s["site"], {})
        if not p:
            continue
        hours_fn = s["hours"]
        d = dt.date(min(seasons), 11, 15)
        last = dt.date(max(seasons) + 1, 4, 15)
        while d <= last:
            if bs.in_ski(d) and bs.season_of(d) in seasons:
                for lead in range(1, bs.MAX_K):
                    a = core_daily(core, s["site"], d, s["clock"], lead)
                    if a is None:
                        continue
                    f = bs.assemble(MODEL, p, hours_fn(d), d, lead)
                    if f is None or f["approximate"]:
                        continue
                    rows.append({"site": s["site"], "clock": s["clock"], "day": d, "season": bs.season_of(d),
                                 "lead": lead, "noaa_in": a, "om_in": f["mm"] / bs.MM_PER_IN})
            d += dt.timedelta(days=1)
    return rows


def ratio_cell(rs):
    w = [r for r in rs if max(r["noaa_in"], r["om_in"]) >= XCHECK_WET_IN - 1e-9]
    if not w:
        return "none"
    rat = [r["noaa_in"] / r["om_in"] if r["om_in"] > 0 else float("inf") for r in w]
    z = sum(1 for r in w if r["om_in"] == 0)
    zn = sum(1 for r in w if r["noaa_in"] == 0)
    f = lambda x: "inf" if x == float("inf") else f"{x:.2f}"  # noqa: E731
    return (f"n={len(w)}{bs.thin(len(w))} (of {len(rs)} days): median {f(ratio_pct(rat, 50))} "
            f"[{f(ratio_pct(rat, 25))}, {f(ratio_pct(rat, 75))}]; Open-Meteo 0: {z}, NOAA 0: {zn}")


def crosscheck_md(rows, refused):
    out = ["# The Blend from NOAA's archive against the Blend from Open-Meteo (forecast against forecast)", "",
           "Ratio = NOAA daily water / Open-Meteo daily water, on site-days where either is at least "
           f"{XCHECK_WET_IN:.2f}\"; median and [25th, 75th percentile]. NOAA: the 07z run of day S-N, four 6 h totals "
           "(SNOTEL clock 06Z to 06Z; stake 12Z to 12Z). Open-Meteo: stitched hourly values at lead N under the "
           "issue cutoff (backtest_score.py), on the observation clock's own hours (SNOTEL 08Z to 08Z; stake 11Z to "
           "11Z); strict days only. Different cycles and windows, so exact agreement is not expected; a stable "
           "ratio near 1 is. A ratio is infinite where Open-Meteo has 0 and NOAA does not. No observation is used.", ""]
    if refused:
        out += [f"Open-Meteo Blend leads refused by the gate (not compared): {', '.join(map(str, refused))}.", ""]
    for clock in sorted({r["clock"] for r in rows}):
        rc = [r for r in rows if r["clock"] == clock]
        sites = sorted({r["site"] for r in rc})
        out += [f"## {clock} ({', '.join(sites)})", "",
                "| lead | " + " | ".join(season_name(y) for y in XCHECK_SEASONS) + " | both seasons |",
                "|---|" + "---|" * (len(XCHECK_SEASONS) + 1)]
        for lead in sorted({r["lead"] for r in rc}):
            g = [r for r in rc if r["lead"] == lead]
            out.append(f"| {lead} | " + " | ".join(ratio_cell([r for r in g if r["season"] == y]) for y in XCHECK_SEASONS)
                       + f" | {ratio_cell(g)} |")
        out.append("")
        if len(sites) > 1:
            leads = sorted({r["lead"] for r in rc})
            out += [f"By site, both seasons pooled ({clock}):", "",
                    "| site | " + " | ".join(f"lead {l}" for l in leads) + " |", "|---|" + "---|" * len(leads)]
            for site in sites:
                out.append(f"| {site} | " + " | ".join(ratio_cell([r for r in rc if r["site"] == site and r["lead"] == l])
                                                     .split(";")[0] for l in leads) + " |")
            out.append("")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- CLI
# ---------------------------------------------------------------- the live scorecard's slices on the backtest ("beside")
# Definitions: pipeline/score_forecasts.py header, "Backtest beside the live card" (fixed Dec 17 2026, before any run).
# Membership, storms and lead slices are score_forecasts' own functions, fed the water times BESIDE_SLR.
BESIDE_SLR = 12.0                 # snow per water, for slice membership only (3" = 0.25", 6" = 0.50", 12" = 1.00" water)
BESIDE_LEADS = range(0, 7)        # blend_score leads 0-6 = the scorecard's leads 1-7 (morning minus run date)
STAKES_CSV = pathlib.PurePosixPath("stakes/resort_days_6in.csv")   # research-data: resort-reported 6"+ days only
STAKE_SITE = {                    # resort in STAKES_CSV -> the live site whose scored stake it is (obs.json "reports", primary)
    "Arapahoe Basin": "SCEC2", "Aspen Snowmass": "SMASS", "Copper Mountain": "CO070", "Grand Targhee": "GTFM",
    "Jackson Hole": "JHRV", "Steamboat": "STORM", "Winter Park": "CABTP"}
STAKE_ELSEWHERE = {"Alta": "table (c), from the Collins plot's full record",
                   "Snowbird": "no live site's scored stake", "Aspen Highlands": "no live site's scored stake"}
POOL = "available rows of leads 1-7"   # a pooled slice's label: every row that exists at the requested leads, each counted once
RESORT_CLOCK = "stake, resort 5 am MST"   # day S = morning - 1; day_end 11Z, so the matched period ends 12Z on the morning


def live_lead(blend_lead):
    """The scorecard's lead (report morning minus issue date) of a blend_score lead (day S minus run date)."""
    return blend_lead + 1


def as_snow(water_in):
    """Water (in) on the slice scale: snow at BESIDE_SLR (rounded so 0.50" is exactly 6.0)."""
    return round(water_in * BESIDE_SLR, 6)


def water_slice_rows(site_days):
    """qmd site-day rows (one observed water per site, clock, day, lead) -> rows in the shape of the live slices
    (key, site, snow_ml, obs_snow, snow_from, snow_to, lead) plus the water statistics, in water inches."""
    import score_forecasts as sf
    out = []
    for r in site_days:
        if r["lead"] not in BESIDE_LEADS:
            continue
        lo, ml, hi, o = r["p10"] / bs.MM_PER_IN, r["p50"] / bs.MM_PER_IN, r["p90"] / bs.MM_PER_IN, r["obs_in"]
        m = r["day"] + dt.timedelta(days=1)
        out.append({"key": (r["site"], r["clock"], r["day"], r["lead"]), "site": r["site"], "season": r["season"],
                    "snow_ml": as_snow(ml), "obs_snow": as_snow(o), "snow_from": m, "snow_to": m,
                    "lead": live_lead(r["lead"]), "hit": inside(o, r) == "inside", "width": hi - lo,
                    "iscore": sf.interval_score(lo, hi, o), "err": ml - o, "offset_h": r.get("offset_h")})
    return out


UNGRADED = "description only (never graded)"   # the 12"+ slice's status, as on the live card


def slice_status(n, k, graded=True):
    """The live slices' status rule (score_forecasts.slice_section) on n rows and k storms. An ungraded slice
    (12"+) is never "reading size": from SLICE_THIN rows its statistics print, labelled UNGRADED."""
    import score_forecasts as sf
    if n < sf.SLICE_THIN:
        return "thin: counts only"
    if not graded:
        return UNGRADED
    return "reading size" if n >= sf.READING_ROWS and k >= sf.READING_STORMS else "description"


def membership(xs, t):
    """(both, forecast only, reported only) of a slice's rows at t on the slice scale."""
    fc = [x for x in xs if x["snow_ml"] >= t]
    both = sum(1 for x in fc if x["obs_snow"] >= t)
    return both, len(fc) - both, len(xs) - len(fc)


def lead_counts_line(title, xs):
    """A pooled slice's rows at each requested lead, zeros included, and how many of the requested leads it holds.
    A lead has no row where no Blend period ends within MAX_OFFSET_H of the window, or the amount bar leaves none."""
    asked = [live_lead(n) for n in BESIDE_LEADS]
    c = {n: sum(1 for x in xs if x["lead"] == n) for n in asked}
    gone = [str(n) for n in asked if not c[n]]
    return (f"- Rows by lead, {title}: " + ", ".join(f"lead {n}: {c[n]}" for n in asked)
            + f". Represented: {len(asked) - len(gone)} of the {len(asked)} requested leads"
            + (f" (no row at lead {', '.join(gone)})" if gone else "") + ".")


def lead_offsets_line(rows):
    """The matched period's end minus the observation window's end, per requested lead, over every row of a table
    (before the amount slices)."""
    cells = [f"lead {live_lead(n)}: " + offsets_line([x for x in rows if x["lead"] == live_lead(n) and x.get("offset_h") is not None])
             for n in BESIDE_LEADS]
    return ("- Matched period end minus the window's end, by lead (every row of this table, before the amount slices): "
            + "; ".join(cells) + ". Where the offset differs between leads, a comparison of leads also compares different hours.")


def beside_slices(rows):
    """[(title, rows, threshold, graded)] of the live slices on backtest rows: 6"+, 12"+ (ungraded) and 3"+
    (the available rows of leads 1-7), then the lead slices inside 3"+."""
    import score_forecasts as sf
    wet = [x for x in rows if sf.in_amount_slice(x, sf.SLICE_WET)]
    amount = [(f"{t:g}\"+ at {BESIDE_SLR:g}:1 ({t / BESIDE_SLR:.2f}\"+ water), {POOL}",
               [x for x in rows if sf.in_amount_slice(x, t)], t, t != sf.SLICE_HUGE)
              for t in (sf.SLICE_BIG, sf.SLICE_HUGE, sf.SLICE_WET)]
    return amount + [(f"{sf.SLICE_WET:g}\"+ at {BESIDE_SLR:g}:1: {name}", [x for x in wet if sf.lead_slice(x["lead"]) == name],
                      sf.SLICE_WET, True) for name, _, _ in sf.SLICE_LEADS]


def season_hits(xs):
    """Range hit by season (the morning's obs day); a season under SLICE_THIN rows prints its n only."""
    import score_forecasts as sf
    cells = []
    for y in sorted({x["season"] for x in xs}):
        g = [x for x in xs if x["season"] == y]
        cells.append(f"{season_name(y)}: " + (f"thin (n={len(g)})" if len(g) < sf.SLICE_THIN
                                               else f"{sf.pct(len(g), sum(1 for x in g if x['hit']))} (n={len(g)})"))
    return " · ".join(cells) or "—"


def water_table(rows, source):
    """A live-shaped slice table on water rows (tables (a) and (b))."""
    import score_forecasts as sf
    if not rows:
        return [f"No rows for {source}.", ""]
    storms = sf.storm_ids(rows)
    out = [f"| Slice ({source}) | Rows | Independent storms | Status | Range hit (p10–p90) | Mean width (in) | Interval score | "
           "Mean abs err of p50 (in) | Bias, p50 minus observed (in) | Range hit by season |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    slices = beside_slices(rows)
    for title, xs, _, graded in slices:
        k = len({storms[x["key"]] for x in xs})
        status = slice_status(len(xs), k, graded)
        if status.startswith("thin"):
            cells = ["—"] * 6
        else:
            cells = [sf.pct(len(xs), sum(1 for x in xs if x["hit"])), f"{statistics.fmean(x['width'] for x in xs):.2f}",
                     f"{statistics.fmean(x['iscore'] for x in xs):.2f}", f"{statistics.fmean(abs(x['err']) for x in xs):.2f}",
                     f"{statistics.fmean(x['err'] for x in xs):+.2f}", season_hits(xs)]
        out.append(f"| {title} | {len(xs)} | {k} | {status} | " + " | ".join(cells) + " |")
    out.append("")
    for title, xs, t, _ in slices[:3]:
        both, fc, rep = membership(xs, t)
        out.append(f"- {title}: both {both}, Blend only {fc}, observed only {rep}.")
    out += [lead_counts_line(title, xs) for title, xs, _, _ in slices[:3]] + [lead_offsets_line(rows)]
    return out + [""]


def collins_snow_rows(qrows, alta):
    """Alta-Collins stake rows with the stake's own snow as the reported side and the Blend's p50 as the forecast."""
    out = []
    for r in qrows:
        if r["series"] != "Alta-Collins (stake)" or r["lead"] not in BESIDE_LEADS or r["day"] not in alta:
            continue
        m = r["day"] + dt.timedelta(days=1)
        out.append({"key": ("CLN", r["day"], r["lead"]), "site": "CLN", "season": r["season"],
                    "snow_ml": as_snow(r["p50"] / bs.MM_PER_IN), "snow_hi": as_snow(r["p90"] / bs.MM_PER_IN),
                    "obs_snow": float(alta[r["day"]][0]), "snow_from": m, "snow_to": m, "lead": live_lead(r["lead"]),
                    "offset_h": r.get("offset_h")})
    return out


def load_stakes(root):
    """[(resort, report morning, snow in)] from STAKES_CSV; [] if absent."""
    p = root / STAKES_CSV
    if not p.exists():
        return []
    with p.open() as fh:
        return [(r["resort"], dt.date.fromisoformat(r["date"]), float(r["reported_snow_in"])) for r in csv.DictReader(fh)]


def resort_rows(qmd, stakes):
    """(rows, counts): one row per scored-stake resort 6"+ morning and lead with a Blend period; counts of
    mornings left out by reason."""
    rows, why = [], {}
    for resort, m, snow in stakes:
        site = STAKE_SITE.get(resort)
        if site is None:
            k = f"{resort}: {STAKE_ELSEWHERE.get(resort, 'not a scored stake')}"
            why[k] = why.get(k, 0) + 1
            continue
        day = m - dt.timedelta(days=1)
        if not bs.in_ski(day):
            k = "outside the ski season (Nov 15 to Apr 15)"
            why[k] = why.get(k, 0) + 1
            continue
        got = 0
        for lead in BESIDE_LEADS:
            p = qmd_period(qmd, site, day, RESORT_CLOCK, lead)
            if p is None:
                continue
            got += 1
            rows.append({"key": (resort, m, lead), "site": site, "season": bs.season_of(day),
                         "snow_ml": as_snow(p[0]["p50"] / bs.MM_PER_IN), "snow_hi": as_snow(p[0]["p90"] / bs.MM_PER_IN),
                         "obs_snow": snow, "snow_from": m, "snow_to": m, "lead": live_lead(lead), "offset_h": p[1]})
        if not got:
            k = "no Blend run at any lead (outside the archive's seasons, or a gap)"
            why[k] = why.get(k, 0) + 1
    return rows, why


def snow_member_table(rows, source, reported_only):
    """Tables (c) and (d): 6"+ membership pooled over the available rows of leads 1-7 and per lead slice, then 12"+ (ungraded) pooled.
    A slice's water bar is its snow bar at BESIDE_SLR (6" = 0.50", 12" = 1.00")."""
    import score_forecasts as sf
    if not rows:
        return [f"No rows for {source}.", ""]
    storms = sf.storm_ids(rows)
    big = [x for x in rows if sf.in_amount_slice(x, sf.SLICE_BIG)]
    groups = [(f"{sf.SLICE_BIG:g}\"+, {POOL}", big, sf.SLICE_BIG, True)] + [
        (f"{sf.SLICE_BIG:g}\"+, {name}", [x for x in big if sf.lead_slice(x["lead"]) == name], sf.SLICE_BIG, True)
        for name, _, _ in sf.SLICE_LEADS] + [
        (f"{sf.SLICE_HUGE:g}\"+, {POOL}", [x for x in rows if sf.in_amount_slice(x, sf.SLICE_HUGE)], sf.SLICE_HUGE, False)]
    bars = f"{sf.SLICE_BIG / BESIDE_SLR:.2f}\" water for {sf.SLICE_BIG:g}\"+, {sf.SLICE_HUGE / BESIDE_SLR:.2f}\" for {sf.SLICE_HUGE:g}\"+"
    if reported_only:   # reported side only: a 12"+ group is the reported 12"+ mornings, never a Blend-only 12" call
        groups = [(title, [x for x in xs if x["obs_snow"] >= t], t, graded) for title, xs, t, graded in groups]
        out = [f"| Slice ({source}) | Reported mornings × leads | Independent storms (runs of 6\"+ mornings) | Status | "
               f"Blend p50 at the slice's water bar (both; {bars}) | Blend p90 at it (range reached it) | Neither |",
               "|---|---|---|---|---|---|---|"]
        for title, xs, t, graded in groups:
            k = len({storms[x["key"]] for x in xs})
            p50 = sum(1 for x in xs if x["snow_ml"] >= t)
            p90 = sum(1 for x in xs if x["snow_hi"] >= t)
            out.append(f"| {title} | {len(xs)} | {k} | {slice_status(len(xs), k, graded)} | {p50} | {p90} | {len(xs) - p90} |")
    else:
        out = [f"| Slice ({source}) | Rows | Independent storms | Status | Both | Blend only (p50 at the slice's water bar; {bars}) | "
               "Stake only (the slice's snow) |", "|---|---|---|---|---|---|---|"]
        for title, xs, t, graded in groups:
            k = len({storms[x["key"]] for x in xs})
            both, fc, rep = membership(xs, t)
            out.append(f"| {title} | {len(xs)} | {k} | {slice_status(len(xs), k, graded)} | {both} | {fc} | {rep} |")
    pooled = [groups[0], groups[-1]]
    return out + [""] + [lead_counts_line(title, xs) for title, xs, _, _ in pooled] + [lead_offsets_line(rows), ""]


def beside_md(qmd, series_list, geo, alta, stakes):
    """research-data blend/score/results/beside.md: the live scorecard's slices on the backtest."""
    import score_forecasts as sf
    qrows = qmd_rows(qmd, series_list, leads=BESIDE_LEADS)
    first, last = season_name(SEASONS[0]), season_name(SEASONS[-1])
    src = f"backtest: the Blend (model only, not our call), seasons {first} to {last}"
    out = ["# Backtest beside the live card: the scorecard's slices on the Blend's six seasons", "",
           f"**Source: {src}.** NOAA's archive, the 06z run's 24 h water p10 / p50 / p90 (`blend/qmd/`); Blend v4.0 to v4.3. "
           "**No row is v5.x**, the Blend the briefs read now, and **no row is our brief.** The live partner is "
           "**live: our forecasts**, the obs branch's `latest/scorecard.md`, \"Slices\". Definitions: `pipeline/score_forecasts.py` "
           "header, \"Backtest beside the live card\". Written by `pipeline/blend_score.py beside`. Nothing here is a finding "
           f"(ROADMAP §3). Status: under {sf.SLICE_THIN} rows counts only; reading size at {sf.READING_ROWS}+ rows and "
           f"{sf.READING_STORMS}+ independent storms, as on the live card; the {sf.SLICE_HUGE:g}\"+ slice is never graded: from "
           f"{sf.SLICE_THIN} rows its statistics print, labelled \"{UNGRADED}\", never reading size. Leads are the live card's (report morning minus "
           f"run date); slices use water at {BESIDE_SLR:g}:1, statistics stay in water inches. **Leads 1-7 are requested, not "
           f"guaranteed**: a pooled row (\"{POOL}\") holds every row that exists, each counted once, so leads do not weigh "
           f"equally and a lead with no Blend period ending within {MAX_OFFSET_H} h of the window has no row at all. Under each "
           "table, \"Rows by lead\" gives the count at every requested lead (zeros included) and the matched period's offset "
           "from the window's end at each lead; a lead slice's name is the leads asked for, not the leads present.", ""]
    out += season_note(qmd["seasons"], "Percentile (qmd)") + [""]
    stake = qmd_site_days([r for r in qrows if r["series"] == "Alta-Collins (stake)"])
    out += ["## (a) Alta-Collins stake, water", ""] + water_table(water_slice_rows(stake), f"{src}; Collins water")
    out += ["## (b) SNOTEL gauges co-located with their Blend grid point, water", ""]
    if geo is None:
        out += ["Stopped: the gauge geometry could not be built, so no gauge can be called co-located.", ""]
    else:
        g = geo["gauges"]
        snotel = [r for r in qrows if r["series"] != "Alta-Collins (stake)"]
        keep = [r for r in snotel if g.get(r["series"], {}).get("label") == "co-located"]
        left = sorted({r["series"] for r in snotel} - {r["series"] for r in keep})
        out += water_table(water_slice_rows(qmd_site_days(keep)), f"{src}; co-located gauges")
        out += [f"- Gauges left out as mismatched (over {CO_LOCATED_KM:g} km from the grid point, or position unknown): "
                f"{', '.join(left) or 'none'}; {len(snotel) - len(keep)} gauge-day-lead rows.", ""]
    out += ["## (c) Alta-Collins stake, snow: 6\"+ and 12\"+ membership (the live \"slice membership\" lines)", ""]
    out += snow_member_table(collins_snow_rows(qrows, alta), f"{src}; Collins snow", reported_only=False)
    rows, why = resort_rows(qmd, stakes)
    out += ["## (d) Resort-reported 6\"+ mornings at the scored stakes (reported side only: misses, never false alarms)", ""]
    out += snow_member_table(rows, f"{src}; stakes/ 6\"+ days", reported_only=True)
    out += [f"- Mornings left out: {'; '.join(f'{k}: {v}' for k, v in sorted(why.items())) or 'none'}."]
    out += ["- The file lists only 6\"+ days: a day absent from it may be under 6\", unreported or an estimate, so "
            "\"Blend only\" cannot be counted here.", ""]
    return "\n".join(out) + "\n"


def main(argv):
    if len(argv) < 4 or argv[1] not in ("coverage", "score", "crosscheck", "beside"):
        sys.exit(__doc__)
    root, out = pathlib.Path(argv[2]), pathlib.Path(argv[3])
    if argv[1] in ("score", "beside") and "--reviewed" not in argv:
        sys.exit(f"{argv[1]} refused: pass --reviewed only after the scoring code has been reviewed (design before results)")
    if argv[1] == "beside":
        qmd, series_list = load_product(root, "qmd"), load_obs(root)
        try:
            geo = gauge_geometry(gauge_meta(root, series_list), grid_points(root), (qmd,))
        except (ValueError, KeyError, TypeError) as e:
            geo = None
            print(f"beside: gauge table stopped: {type(e).__name__}: {e}", file=sys.stderr)
        bt = root / "backtest"
        alta = bs.load_alta(bt) if (bt / "obs" / "alta_collins_daily.csv").exists() else {}
        out.mkdir(parents=True, exist_ok=True)
        (out / "beside.md").write_text(beside_md(qmd, series_list, geo, alta, load_stakes(root)))
        return
    core = load_product(root, "core")
    series_list = load_obs(root)
    out.mkdir(parents=True, exist_ok=True)
    if argv[1] == "crosscheck":
        bt = root / "backtest"
        refused = bs.refused_leads(MODEL, bs.gate_columns(bt, MODEL))
        prev = {s: bs.load_prev(bt, MODEL, s) for s in sorted({x["site"] for x in series_list})}
        rows = [r for r in crosscheck_rows(core, prev, series_list) if r["lead"] not in refused]
        (out / "crosscheck.md").write_text(crosscheck_md(rows, refused))
        return
    qmd = load_product(root, "qmd")
    crows, qrows = core_rows(core, series_list), qmd_rows(qmd, series_list)
    try:
        geo, stop = gauge_geometry(gauge_meta(root, series_list), grid_points(root), (core, qmd)), None
    except (ValueError, KeyError, TypeError) as e:   # GeometryError, or a blank / missing / short field: the per-gauge run stops, nothing else
        geo, stop = None, f"{type(e).__name__}: {e}"
        print(f"per-gauge tables stopped: {stop}", file=sys.stderr)
    if argv[1] == "coverage":
        text = coverage_md(core, qmd, crows, qrows, geo)
        if stop:
            text += f"## Per-gauge tables: stopped\n\n{stop}\n"
        (out / "coverage.md").write_text(text)
        return
    (out / "q1_blend.md").write_text(q1_md(crows, core["seasons"]))
    (out / "q2_range.md").write_text(range_md(qrows, qmd["seasons"]))
    pg = out / "per_gauge.md"
    if stop:
        pg.unlink(missing_ok=True)
    else:
        pg.write_text(per_gauge_md(crows, qrows, qmd["seasons"], geo))


if __name__ == "__main__":
    main(sys.argv)
