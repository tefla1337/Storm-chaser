#!/usr/bin/env python3
"""Backtest fetch for questions 1 and 3 (research/PLAN.md section 1). Standard library only.

Usage (run by .github/workflows/research-backtest.yml on branch research/backtest-code):
    backtest_fetch.py <flow.json> <obs.json> <backtest_dir> <alta_collins_daily.csv>
    backtest_fetch.py extend-snotel <obs.json> <backtest_dir> <first season> <last season>
        adds earlier SNOTEL seasons (start years, e.g. 2020 2022) to obs/snotel_daily.csv (blend_score.py)
    backtest_fetch.py fetch-l0 <flow.json> <backtest_dir> <first season> <last season> <site,site,...>
        lead-0 700 hPa only, for the seasons and sites named (flow_claims.py: 2021 2022 CLN,JHRV,CABTP = 6 requests);
        complete files are skipped, short ones are asked for again, and it exits 1 while any is missing or short

Writes into <backtest_dir> (the `backtest/` folder of the research-data branch) and skips whatever is
already there, so a run stopped by HTTP 429 or the budget resumes on the next run:
    obs/snotel_daily.csv, obs/snotel_meta.json, obs/snotel_clock.md   SNOTEL accumulated precip (AWDB DAILY)
    obs/alta_collins_daily.csv                                        copy of the climo lane's cache
    gate/<model>.json, gate.md        reconstruction gate: stitched precipitation rebuilt from whole runs
    prev/<model>/<site>_<season>.csv  stitched hourly precipitation, previous_day2..7 (mm, UTC)
    l0_700/<site>_<season>.csv        lead-0 700 hPa temperature, wind (kt), direction (GFS, Historical Forecast API)
    fetch-log.md                      one block per run: requests, statuses, 429s
It never compares a forecast with an observation. The coverage counts are made afterwards by
`backtest_score.py coverage`.

Open-Meteo: >= GAP_S s between requests, one site per long request (the per-minute limit counts a request
by locations x two-week spans), at most MAX_REQ requests per run, stop on the first HTTP 429.
"""
import csv
import datetime as dt
import json
import os
import pathlib
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import backtest_score as bs  # noqa: E402

UA = "storm-chaser backtest fetch (github.com/tefla1337/Storm-chaser); one-off research, <600 calls/run"
PREV = "https://previous-runs-api.open-meteo.com/v1/forecast"
SINGLE = "https://single-runs-api.open-meteo.com/v1/forecast"
HIST = "https://historical-forecast-api.open-meteo.com/v1/forecast"
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1"
MAX_REQ = int(os.environ.get("BT_MAX_REQ", "600"))
GAP_S = float(os.environ.get("BT_GAP_S", "4"))
DEADLINE = time.time() + 60 * float(os.environ.get("BT_DEADLINE_MIN", "40"))  # stop cleanly before the step's timeout

# Seasons (start year): Nov 1 to Apr 30, plus May 1 so the last windows' late hours are there.
SEASONS = [2023, 2024, 2025]
# First date with stitched precipitation at lead 1 (probe A2); requests start on or after it.
PREV_FROM = {"ecmwf_ifs025": dt.date(2024, 2, 3), "gfs_global": dt.date(2024, 1, 19),
             "gem_global": dt.date(2024, 1, 19), "ncep_nbm_conus": dt.date(2024, 10, 9)}
L0_MODEL = "gfs_seamless"  # the archive cases/INDEX.md's 700 mb column uses

# Reconstruction gate: whole runs on 2026 dates (Single Runs API has every model from April 2026; GEM
# answered for 2026-11-20). Runs valid 2 to 7 days later cover the Dec 11-14 2026 storm cycle.
# Versions 1-2 used runs of Dec 7-9; IFS 0.25 failed v1 and the stitching rule was refitted on that sample
# (3-hourly steps, 06z/18z runs to 141 h: backtest_score.MODELS), so version 3 checks every model on
# runs versions 1-2 did not use. Single Runs keeps the Blend's 00/03/06/09... runs only (v1: the others
# answered "not available"), so only Blend hours whose predicted run is one of those can be checked.
GATE_RUNS = {
    "ecmwf_ifs025": ["2026-12-06T00", "2026-12-06T06", "2026-12-06T12", "2026-12-06T18", "2026-12-07T00", "2026-12-07T06"],
    "gfs_global": ["2026-12-06T00", "2026-12-06T06", "2026-12-06T12", "2026-12-06T18", "2026-12-07T00", "2026-12-07T06"],
    "gem_global": ["2026-12-05T12", "2026-12-06T00", "2026-12-06T12", "2026-12-07T00"],
    "ncep_nbm_conus": [f"2026-12-07T{h:02d}" for h in range(0, 24, 3)],
}
# Version 4 adds runs inside the backtest's last season (April 2026, valid during the Apr 22-30 wet spell):
# v3 sampled December 2026 only, and GFS's archive is wrong past 120 h in 2024-26 but right in December 2026
# (ARCHIVE_UNTRUSTED in backtest_score), so a December-only sample could not see it. Run Dec 15 (v4): the
# April 2026 Single Runs carry the same GFS error as the stitched archive, so this sample passes it too; the
# GFS refusal rests on NOAA's output, not on this gate. GEM's April runs are not in Single Runs (missing).
GATE_RUNS_SEASON = {
    "ecmwf_ifs025": ["2026-04-20T00", "2026-04-20T06", "2026-04-20T12", "2026-04-20T18", "2026-04-21T00", "2026-04-21T06"],
    "gfs_global": ["2026-04-20T00", "2026-04-20T06", "2026-04-20T12", "2026-04-20T18", "2026-04-21T00", "2026-04-21T06"],
    "gem_global": ["2026-04-19T12", "2026-04-20T00", "2026-04-20T12", "2026-04-21T00"],
    "ncep_nbm_conus": [f"2026-04-21T{h:02d}" for h in range(0, 24, 3)],
}
GATE_SAMPLES = {"December 2026": GATE_RUNS, "April 2026 (in season)": GATE_RUNS_SEASON}
GATE_TOL_MM = 0.051   # values come rounded to 0.1 mm
GATE_WET_MM = 0.1
GATE_PASS = 0.95      # share of wet hours, of all hours, and of hours from 06z runs, that must rebuild
GATE_MIN_WET = 30     # wet hours over the whole model
GATE_MIN_WET_COL = 10  # wet hours in each previous_dayK column (both samples together)
GATE_VERSION = 4      # 2: a predicted run with no value at the hour is a mismatch (v1 skipped it); 3: fresh runs,
                      # IFS 0.25 rule refitted; 4: a verdict per lead column, and an in-season sample
GATE_FETCH_DAYS = 9   # forecast_days asked of each whole run


class RateLimited(Exception):
    pass


class Budget(Exception):
    pass


N = {"req": 0, "429": 0, "status": {}}
_last = [0.0]


def get(url, params, tries=3):
    """GET JSON with spacing, budget and up to two retries on network errors; raises RateLimited on 429."""
    full = url + "?" + urllib.parse.urlencode(params, safe=",:")
    for i in range(tries):
        if N["req"] >= MAX_REQ or time.time() > DEADLINE:
            raise Budget()
        wait = GAP_S - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        N["req"] += 1
        _last[0] = time.time()
        print(f"  #{N['req']} {full[:140]}", flush=True)
        try:
            req = urllib.request.Request(full, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read()
                N["status"][r.status] = N["status"].get(r.status, 0) + 1
                print(f"     {r.status}, {len(body)} bytes, {time.time() - _last[0]:.1f} s", flush=True)
                return json.loads(body)
        except urllib.error.HTTPError as e:
            N["status"][e.code] = N["status"].get(e.code, 0) + 1
            body = e.read()[:400].decode("utf-8", "replace")
            print(f"  HTTP {e.code} {full[:150]} :: {body[:200]}")
            if e.code == 429:
                N["429"] += 1
                raise RateLimited(body)
            if e.code < 500:
                return {"_error": e.code, "_reason": body}
        except Exception as e:  # network (the probe saw TLS handshake timeouts)
            N["status"]["error"] = N["status"].get("error", 0) + 1
            print(f"  error {e} {full[:150]}")
        time.sleep(5 * (i + 1))
    return {"_error": "network", "_reason": "retries exhausted"}


def as_list(d):
    return d if isinstance(d, list) else [d]


def season_range(y, start_floor=None):
    a, b = dt.date(y, 11, 1), dt.date(y + 1, 5, 1)
    if start_floor and start_floor > a:
        a = start_floor
    return a, b


def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    tmp.replace(path)  # a file exists only once complete: the resume test is "file exists"


def fmt(v):
    return "" if v is None else v


# ---------------------------------------------------------------- observations
def fetch_obs(obs_cfg, root, alta_src, log):
    out = root / "obs"
    out.mkdir(parents=True, exist_ok=True)
    if alta_src and pathlib.Path(alta_src).exists():
        shutil.copyfile(alta_src, out / "alta_collins_daily.csv")
    triplets = [s["triplet"] for site in obs_cfg["sites"] for s in site["stations"]]
    if not (out / "snotel_meta.json").exists():
        meta = get(f"{AWDB}/stations", {"stationTriplets": ",".join(triplets), "returnForecastPointMetadata": "false",
                                        "returnReservoirMetadata": "false", "returnStationElements": "false"})
        if isinstance(meta, list):
            (out / "snotel_meta.json").write_text(json.dumps({m["stationTriplet"]: m.get("dataTimeZone", -8) for m in meta}, indent=1))
    if not (out / "snotel_daily.csv").exists():
        d = get(f"{AWDB}/data", {"stationTriplets": ",".join(triplets), "elements": "PREC", "duration": "DAILY",
                                 "periodRef": "END", "returnFlags": "false",
                                 "beginDate": "2023-10-25", "endDate": "2026-05-02"})
        if isinstance(d, list):
            rows = [(st["stationTriplet"], v["date"][:10], fmt(v.get("value")))
                    for st in d for e in st.get("data", []) for v in e.get("values", [])]
            write_csv(out / "snotel_daily.csv", ["triplet", "date", "prec"], rows)
            log.append(f"- SNOTEL daily: {len(rows)} station-days")
    if not (out / "snotel_clock.md").exists():
        clock_check(out, triplets[0], log)


def clock_check(out, triplet, log):
    """Which hour does a DAILY periodRef=END accumulation equal? Compares it with the HOURLY series for one
    station over ten days (observation against observation; nothing is scored)."""
    common = {"stationTriplets": triplet, "elements": "PREC", "periodRef": "END", "returnFlags": "false"}
    d = get(f"{AWDB}/data", dict(common, duration="DAILY", beginDate="2026-02-01", endDate="2026-02-11"))
    h = get(f"{AWDB}/data", dict(common, duration="HOURLY", beginDate="2026-02-01 00:00", endDate="2026-02-12 01:00"))
    if not isinstance(d, list) or not isinstance(h, list):
        return
    dv = {v["date"][:10]: v.get("value") for e in d[0]["data"] for v in e["values"]}
    hv = {v["date"][:16]: v.get("value") for e in h[0]["data"] for v in e["values"]}
    lines = ["# SNOTEL clock check", "", f"Station {triplet}: DAILY (periodRef END) accumulated precipitation against "
             "the HOURLY series at local midnight starting and ending the date (station's own clock).", "",
             "| date | daily | hourly 00:00 that date | hourly 00:00 next date | hourly 23:00 that date |", "|---|---|---|---|---|"]
    start = end = 0
    for day in sorted(dv):
        nd = (dt.date.fromisoformat(day) + dt.timedelta(days=1)).isoformat()
        a, b, c = hv.get(f"{day} 00:00"), hv.get(f"{nd} 00:00"), hv.get(f"{day} 23:00")
        start += a is not None and dv[day] == a
        end += b is not None and dv[day] == b
        lines.append(f"| {day} | {dv[day]} | {a} | {b} | {c} |")
    verdict = ("end of the date (water of date d = value(d) - value(d-1)), as the scorer assumes" if end > start
               else "start of the date: the scorer's assumption is WRONG, shift by one day" if start > end
               else "undecided")
    lines += ["", f"Equal to 00:00 of the date on {start} days, to 00:00 of the next date on {end} days: daily value = {verdict}."]
    (out / "snotel_clock.md").write_text("\n".join(lines) + "\n")
    log.append(f"- SNOTEL clock check: {verdict}")


# ---------------------------------------------------------------- reconstruction gate
def gate_sample(model, sites, run_list, sample, log):
    """Stitched previous_day2..7 hours rebuilt from the whole runs in run_list. Returns (checks, runs missing),
    or None if the previous-runs request failed."""
    lat = ",".join(str(s["lat"]) for s in sites)
    lon = ",".join(str(s["lon"]) for s in sites)
    runs = [dt.datetime.fromisoformat(r).replace(tzinfo=bs.UTC) for r in run_list]
    first = min(runs) + dt.timedelta(days=2)
    last = max(runs) + dt.timedelta(days=7, hours=bs.MODELS[model]["cycle"])
    p = get(PREV, {"latitude": lat, "longitude": lon, "models": model,
                   "hourly": ",".join(f"precipitation_previous_day{k}" for k in range(2, bs.MAX_K + 1)),
                   "start_date": first.date().isoformat(), "end_date": last.date().isoformat()})
    if "_error" in p:
        log.append(f"- gate {model}, {sample}: previous-runs request failed ({p['_reason'][:120]})")
        return None
    stitched = {}
    for s, d in zip(sites, as_list(p)):
        h = d["hourly"]
        for k in range(2, bs.MAX_K + 1):
            for t, v in zip(h["time"], h[f"precipitation_previous_day{k}"]):
                stitched[(s["code"], k, bs.parse_t(t))] = v
    whole = {}
    for r in runs:
        w = get(SINGLE, {"latitude": lat, "longitude": lon, "models": model, "hourly": "precipitation",
                         "run": r.strftime("%Y-%m-%dT%H:00"), "forecast_days": GATE_FETCH_DAYS})
        if "_error" in w:
            whole[r] = None
            continue
        for s, d in zip(sites, as_list(w)):
            h = d["hourly"]
            whole.setdefault(r, {})
            for t, v in zip(h["time"], h["precipitation"]):
                whole[r][(s["code"], bs.parse_t(t))] = v
        if all(v is None for v in whole.get(r, {}).values()):
            whole[r] = None  # an archive without the run can answer with an empty series
    checks = []
    for (code, k, t), v in sorted(stitched.items()):
        r = bs.source_run(model, t, k)
        if r not in whole or whole[r] is None or v is None:
            continue
        x = whole[r].get((code, t))
        if x is None and t - r > dt.timedelta(days=GATE_FETCH_DAYS - 1):
            continue  # past what was fetched of the run
        # A predicted run with no value at t (it does not reach t, e.g. a shorter run than MODELS assumes) is
        # a mismatch, not a skip: skipping would let a wrong run length pass the gate unseen.
        also = [o.strftime("%dT%H") for o in whole if whole[o] and o != r and whole[o].get((code, t)) is not None
                and abs(whole[o][(code, t)] - v) <= GATE_TOL_MM]
        checks.append({"sample": sample, "site": code, "k": k, "t": t.strftime("%Y-%m-%dT%H"),
                       "run": r.strftime("%Y-%m-%dT%H"), "stitched": v, "whole": x,
                       "match": x is not None and abs(v - x) <= GATE_TOL_MM,
                       "wet": max(v, x or 0.0) >= GATE_WET_MM, "run06": r.hour == 6, "other_runs_matching": also})
    return checks, [r.strftime("%Y-%m-%dT%H") for r in runs if whole.get(r) is None]


def _rate(cs):
    return (sum(c["match"] for c in cs) / len(cs)) if cs else None


def column_verdicts(model, checks):
    """One verdict per previous_dayK column. A column passes if the samples together hold >= GATE_MIN_WET_COL
    wet hours in it, and in every sample that checked any hour of it >= GATE_PASS of its hours, of its wet
    hours and (6-hourly and hourly models) of its hours from 06z runs rebuild: a sample from a good epoch
    cannot cover for a bad one."""
    out = {}
    for k in range(2, bs.MAX_K + 1):
        ck = [c for c in checks if c["k"] == k]
        per = {}
        ok = True
        for smp in sorted({c["sample"] for c in ck}):
            cs = [c for c in ck if c["sample"] == smp]
            wet = [c for c in cs if c["wet"]]
            r06 = [c for c in cs if c["run06"]]
            per[smp] = {"checked": len(cs), "matched": sum(c["match"] for c in cs),
                        "wet_checked": len(wet), "wet_matched": sum(c["match"] for c in wet),
                        "run06_checked": len(r06), "run06_matched": sum(c["match"] for c in r06)}
            ok &= _rate(cs) >= GATE_PASS and (not wet or _rate(wet) >= GATE_PASS) and \
                (bs.MODELS[model]["cycle"] == 12 or not r06 or _rate(r06) >= GATE_PASS)
        n_wet = sum(v["wet_checked"] for v in per.values())
        verdict = "pass" if ok and n_wet >= GATE_MIN_WET_COL else ("fail" if not ok else "too few wet hours")
        out[k] = {"verdict": verdict, "samples": per}
    return out


def gate(model, sites, root, log):
    f = root / "gate" / f"{model}.json"
    if f.exists() and json.loads(f.read_text())["result"].get("version") == GATE_VERSION:
        return
    checks, missing = [], {}
    for sample, table in GATE_SAMPLES.items():
        got = gate_sample(model, sites, table[model], sample, log)
        if got is None:
            if sample == "December 2026":
                return
            missing[sample] = "previous-runs request failed"
            continue
        checks += got[0]
        missing[sample] = got[1]
    cols = column_verdicts(model, checks)
    rec = [c for c in checks if c["sample"] == "December 2026"]
    wet = [c for c in rec if c["wet"]]
    r06 = [c for c in rec if c["run06"]]
    ok = (len(wet) >= GATE_MIN_WET and _rate(wet) >= GATE_PASS
          and (bs.MODELS[model]["cycle"] == 12 or (r06 and _rate(r06) >= GATE_PASS)))
    res = {"model": model, "version": GATE_VERSION, "source_rule": bs.MODELS[model],
           "runs": {smp: t[model] for smp, t in GATE_SAMPLES.items()}, "runs_missing": missing,
           "hours_checked": len(checks), "matched": sum(c["match"] for c in checks),
           "wet_checked": sum(c["wet"] for c in checks), "wet_matched": sum(c["match"] for c in checks if c["wet"]),
           "run06_checked": sum(c["run06"] for c in checks), "run06_matched": sum(c["match"] for c in checks if c["run06"]),
           "columns": {str(k): v for k, v in cols.items()},
           "rule": f"model: >= {GATE_MIN_WET} wet hours (>= {GATE_WET_MM} mm) in the December sample, >= {GATE_PASS:.0%} "
                   f"of them rebuild within {GATE_TOL_MM} mm, and (6-hourly and hourly models) >= {GATE_PASS:.0%} of its "
                   f"hours from 06z runs. Column previous_dayK: >= {GATE_MIN_WET_COL} wet hours over both samples, and in "
                   f"each sample >= {GATE_PASS:.0%} of its hours, wet hours and 06z-run hours rebuild",
           "pass": bool(ok)}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"result": res, "checks": checks}, indent=0))
    log.append(f"- gate {model}: {'PASS' if ok else 'FAIL'} — columns passing: "
               f"{', '.join(k for k, v in res['columns'].items() if v['verdict'] == 'pass') or 'none'}; "
               f"wet {res['wet_matched']}/{res['wet_checked']}, all {res['matched']}/{res['hours_checked']}; "
               f"runs missing: {missing}")


def gate_md(root):
    lines = ["# Reconstruction gate (forecast rebuilt from forecast; no observation used)", "",
             "Each stitched `precipitation_previous_dayK` hour (K = 2..7, 8 sites) whose source run, by the rule in "
             "`backtest_score.source_run`, is one of the whole runs fetched is compared with that run's value. Two "
             "samples: runs of December 2026 and runs inside the backtest's last season (April 2026). Each cell: "
             "hours rebuilt / checked, wet hours rebuilt / checked, per sample.", "",
             "| model | column | verdict | December 2026 | April 2026 (in season) | trusted by the scorer |",
             "|---|---|---|---|---|---|"]
    rule = "–"
    for m in bs.FETCHED:
        f = root / "gate" / f"{m}.json"
        if not f.exists():
            lines.append(f"| {bs.MODELS[m]['label']} | – | not run yet | | | |")
            continue
        r = json.loads(f.read_text())["result"]
        if r.get("version") != GATE_VERSION:
            lines.append(f"| {bs.MODELS[m]['label']} | – | stale (version {r.get('version', 1)}; refetched next run) | | | |")
            continue
        rule = r["rule"]
        trusted = bs.trusted_columns(m, bs.gate_columns(root, m))
        for k, c in sorted(r["columns"].items(), key=lambda kv: int(kv[0])):
            cells = []
            for smp in GATE_SAMPLES:
                v = c["samples"].get(smp)
                cells.append(f"{v['matched']}/{v['checked']}, wet {v['wet_matched']}/{v['wet_checked']}" if v else "–")
            lines.append(f"| {bs.MODELS[m]['label']}{'' if r['pass'] else ' (model FAIL)'} | previous_day{k} | "
                         f"{c['verdict']} | {' | '.join(cells)} | {'yes' if int(k) in trusted else 'no'} |")
        miss = "; ".join(f"{smp}: {', '.join(v) if isinstance(v, list) else v}" for smp, v in r["runs_missing"].items()
                         if v)
        if miss:
            lines.append(f"| {bs.MODELS[m]['label']} | runs missing | {miss} | | | |")
    lines += ["", "Rule: " + rule,
              "A lead is scored only if both columns it reads (previous_day(N+1), and (N+2) where it exists) are "
              "trusted: passed here and not marked untrusted in `backtest_score.ARCHIVE_UNTRUSTED` (GFS past 120 h, "
              "checked against NOAA's own GFS output; this gate compares Open-Meteo with Open-Meteo and cannot see "
              "an error both share). Mismatched hours list the other fetched runs that would have matched "
              "(`other_runs_matching` in the JSON)."]
    (root / "gate.md").write_text("\n".join(lines) + "\n")


# ---------------------------------------------------------------- stitched precipitation and lead-0 700 hPa
def fetch_prev(model, site, y, root, log):
    f = root / "prev" / model / f"{site['code']}_{y}.csv"
    if f.exists():
        return
    a, b = season_range(y, PREV_FROM[model])
    cols = [f"precipitation_previous_day{k}" for k in range(2, bs.MAX_K + 1)]
    d = get(PREV, {"latitude": site["lat"], "longitude": site["lon"], "models": model, "hourly": ",".join(cols),
                   "start_date": a.isoformat(), "end_date": b.isoformat()})
    if "_error" in d:
        log.append(f"- prev {model} {site['code']} {y}: HTTP {d['_error']} {d['_reason'][:100]}")
        return
    h = d["hourly"]
    write_csv(f, ["time"] + [f"p{k}" for k in range(2, bs.MAX_K + 1)],
              [[t] + [fmt(h[c][i]) for c in cols] for i, t in enumerate(h["time"])])


def fetch_l0(site, y, root, log):
    f = root / "l0_700" / f"{site['code']}_{y}.csv"
    if f.exists():
        return
    a, b = season_range(y)
    d = get(HIST, {"latitude": site["lat"], "longitude": site["lon"], "models": L0_MODEL, "wind_speed_unit": "kn",
                   "hourly": "temperature_700hPa,wind_speed_700hPa,wind_direction_700hPa",
                   "start_date": a.isoformat(), "end_date": b.isoformat()})
    if "_error" in d:
        log.append(f"- l0 {site['code']} {y}: HTTP {d['_error']} {d['_reason'][:100]}")
        return
    h = d["hourly"]
    write_csv(f, ["time", "t", "ws", "wd"],
              [[t, fmt(h["temperature_700hPa"][i]), fmt(h["wind_speed_700hPa"][i]), fmt(h["wind_direction_700hPa"][i])]
               for i, t in enumerate(h["time"])])


SNOTEL_GAP_S = 10      # AWDB answered 403 to requests 4 s apart (Dec 15); a 60 s pause cleared it
SNOTEL_403_WAIT_S = 60


def extend_snotel(obs_cfg, root, first, last, log, tries=4):
    """Add the seasons first..last (Oct 25 to May 2, one AWDB request per season for every station) to
    obs/snotel_daily.csv. Rows already there are kept; a station-date already there is not replaced."""
    global GAP_S
    GAP_S = max(GAP_S, SNOTEL_GAP_S)
    f = root / "obs" / "snotel_daily.csv"
    with f.open() as fh:
        rows = [tuple(r) for r in csv.reader(fh)][1:]
    have = {(r[0], r[1]) for r in rows}
    triplets = [st["triplet"] for site in obs_cfg["sites"] for st in site["stations"]]
    for y in range(first, last + 1):
        for i in range(tries):
            d = get(f"{AWDB}/data", {"stationTriplets": ",".join(triplets), "elements": "PREC", "duration": "DAILY",
                                     "periodRef": "END", "returnFlags": "false",
                                     "beginDate": f"{y}-10-25", "endDate": f"{y + 1}-05-02"})
            if isinstance(d, dict) and d.get("_error") == 403 and i < tries - 1:
                print(f"  403: waiting {SNOTEL_403_WAIT_S} s", flush=True)
                time.sleep(SNOTEL_403_WAIT_S)
                continue
            break
        if not isinstance(d, list):
            log.append(f"- SNOTEL {y}-{y + 1}: failed ({d})")
            continue
        new = [(st["stationTriplet"], v["date"][:10], str(fmt(v.get("value"))))
               for st in d for e in st.get("data", []) for v in e.get("values", [])]
        new = [r for r in new if (r[0], r[1]) not in have]
        have |= {(r[0], r[1]) for r in new}
        rows += new
        log.append(f"- SNOTEL {y}-{y + 1}: {len(new)} station-days added "
                   f"({len({r[0] for r in new})} stations)")
    rows.sort(key=lambda r: (triplets.index(r[0]) if r[0] in triplets else 99, r[1]))
    write_csv(f, ["triplet", "date", "prec"], rows)


L0_MIN_SHARE = 0.95   # share of a season's hours a fetch-l0 file must hold in full


def l0_hours(f, y):
    """(hours with temperature, speed and direction all there, hours the season has) of a lead-0 file; 0 if there is none."""
    a, b = season_range(y)
    want = ((b - a).days + 1) * 24
    if not f.exists():
        return 0, want
    with f.open() as fh:
        return len({r["time"] for r in csv.DictReader(fh) if all(r[k] for k in ("t", "ws", "wd"))}), want


def fetch_l0_only(flow, root, first, last, codes, log):
    """fetch_l0 for the named seasons and sites and nothing else. Returns the files still missing or short. fetch_l0's
    resume test is "file exists", so a short file is removed, before the pull and after it: a rerun asks for it again."""
    sites = {s["code"]: s for s in flow["sites"]}
    left = []
    todo = [(c, y, root / "l0_700" / f"{c}_{y}.csv") for y in range(first, last + 1) for c in codes]

    def short(f, y):
        full, want = l0_hours(f, y)
        return full < L0_MIN_SHARE * want
    for _, y, f in todo:
        if f.exists() and short(f, y):
            f.unlink()
    try:
        for c, y, _ in todo:
            fetch_l0(sites[c], y, root, log)
    except (RateLimited, Budget) as e:
        log.append(f"- l0: stopped early ({type(e).__name__}); the next run resumes")
    for c, y, f in todo:
        if not f.exists():
            left.append(f"{f.name}: missing")
            continue
        full, want = l0_hours(f, y)
        log.append(f"- l0 {c} {y}: {full} of {want} hours")
        if short(f, y):
            left.append(f"{f.name}: {full} of {want} hours")
            f.unlink()
    return left


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "fetch-l0":
        root, log = pathlib.Path(sys.argv[3]), []
        left = fetch_l0_only(json.loads(pathlib.Path(sys.argv[2]).read_text()), root, int(sys.argv[4]),
                             int(sys.argv[5]), sys.argv[6].split(","), log)
        log.append(f"- requests: {N['req']}; not complete: {', '.join(left) or 'none'}")
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ")
        with (root / "fetch-log.md").open("a") as fh:
            fh.write("\n".join([f"## 700 hPa only {stamp} ({os.environ.get('GITHUB_RUN_ID', 'local')})", "", *log, ""]) + "\n")
        print("\n".join(log))
        sys.exit(1 if left else 0)
    if len(sys.argv) > 1 and sys.argv[1] == "extend-snotel":
        log = []
        extend_snotel(json.loads(pathlib.Path(sys.argv[2]).read_text()), pathlib.Path(sys.argv[3]),
                      int(sys.argv[4]), int(sys.argv[5]), log)
        print("\n".join(log))
        return
    flow = json.loads(pathlib.Path(sys.argv[1]).read_text())
    obs_cfg = json.loads(pathlib.Path(sys.argv[2]).read_text())
    root = pathlib.Path(sys.argv[3])
    alta = sys.argv[4] if len(sys.argv) > 4 else None
    root.mkdir(parents=True, exist_ok=True)
    sites = flow["sites"]
    log, stopped = [], "no"
    try:
        fetch_obs(obs_cfg, root, alta, log)
        for m in bs.FETCHED:
            gate(m, sites, root, log)
        for m in bs.FETCHED:
            for y in SEASONS:
                if season_range(y)[1] <= PREV_FROM[m]:
                    continue
                for s in sites:
                    fetch_prev(m, s, y, root, log)
        for y in SEASONS:
            for s in sites:
                fetch_l0(s, y, root, log)
    except RateLimited as e:
        stopped = f"HTTP 429 ({str(e)[:120]}); the next run resumes"
    except Budget:
        stopped = f"budget ({MAX_REQ} requests) or time limit reached; the next run resumes"
    gate_md(root)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ")
    block = [f"## Run {stamp} ({os.environ.get('GITHUB_RUN_ID', 'local')})", "",
             f"Requests: {N['req']} (cap {MAX_REQ}, >= {GAP_S} s apart); HTTP 429: {N['429']}; statuses: {N['status']}; "
             f"stopped early: {stopped}.", *log, ""]
    with (root / "fetch-log.md").open("a") as fh:
        fh.write("\n".join(block) + "\n")
    print("\n".join(block))


if __name__ == "__main__":
    main()
