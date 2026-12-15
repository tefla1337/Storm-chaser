#!/usr/bin/env python3
"""Backtest fetch for questions 1 and 3 (research/PLAN.md section 1). Standard library only.

Usage (run by .github/workflows/research-backtest.yml on branch research/backtest-code):
    backtest_fetch.py <flow.json> <obs.json> <backtest_dir> <alta_collins_daily.csv>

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
GATE_TOL_MM = 0.051   # values come rounded to 0.1 mm
GATE_WET_MM = 0.1
GATE_PASS = 0.95      # share of wet hours, and of hours from 06z runs, that must rebuild
GATE_MIN_WET = 30
GATE_VERSION = 3      # 2: a predicted run with no value at the hour is a mismatch (v1 skipped it); 3: fresh runs, IFS 0.25 rule refitted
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
def gate(model, sites, root, log):
    f = root / "gate" / f"{model}.json"
    if f.exists() and json.loads(f.read_text())["result"].get("version") == GATE_VERSION:
        return
    lat = ",".join(str(s["lat"]) for s in sites)
    lon = ",".join(str(s["lon"]) for s in sites)
    runs = [dt.datetime.fromisoformat(r).replace(tzinfo=bs.UTC) for r in GATE_RUNS[model]]
    first = min(runs) + dt.timedelta(days=2)
    last = max(runs) + dt.timedelta(days=7, hours=bs.MODELS[model]["cycle"])
    p = get(PREV, {"latitude": lat, "longitude": lon, "models": model,
                   "hourly": ",".join(f"precipitation_previous_day{k}" for k in range(2, bs.MAX_K + 1)),
                   "start_date": first.date().isoformat(), "end_date": last.date().isoformat()})
    if "_error" in p:
        log.append(f"- gate {model}: previous-runs request failed ({p['_reason'][:120]})")
        return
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
        checks.append({"site": code, "k": k, "t": t.strftime("%Y-%m-%dT%H"), "run": r.strftime("%Y-%m-%dT%H"),
                       "stitched": v, "whole": x, "match": x is not None and abs(v - x) <= GATE_TOL_MM,
                       "wet": max(v, x or 0.0) >= GATE_WET_MM, "run06": r.hour == 6, "other_runs_matching": also})
    wet = [c for c in checks if c["wet"]]
    r06 = [c for c in checks if c["run06"]]
    rate = lambda cs: (sum(c["match"] for c in cs) / len(cs)) if cs else None  # noqa: E731
    ok = (len(wet) >= GATE_MIN_WET and rate(wet) >= GATE_PASS
          and (bs.MODELS[model]["cycle"] == 12 or (r06 and rate(r06) >= GATE_PASS)))
    res = {"model": model, "version": GATE_VERSION, "source_rule": bs.MODELS[model], "runs": [r.strftime("%Y-%m-%dT%H") for r in runs],
           "runs_missing": [r.strftime("%Y-%m-%dT%H") for r in runs if whole.get(r) is None],
           "hours_checked": len(checks), "matched": sum(c["match"] for c in checks),
           "wet_checked": len(wet), "wet_matched": sum(c["match"] for c in wet),
           "run06_checked": len(r06), "run06_matched": sum(c["match"] for c in r06),
           "rule": f"pass if >= {GATE_MIN_WET} wet hours (>= {GATE_WET_MM} mm), >= {GATE_PASS:.0%} of them rebuild "
                   f"within {GATE_TOL_MM} mm, and (6-hourly and hourly models) >= {GATE_PASS:.0%} of hours from 06z runs",
           "pass": bool(ok)}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"result": res, "checks": checks}, indent=0))
    log.append(f"- gate {model}: {'PASS' if ok else 'FAIL'} — wet {res['wet_matched']}/{res['wet_checked']}, "
               f"06z-run hours {res['run06_matched']}/{res['run06_checked']}, all {res['matched']}/{res['hours_checked']}")


def gate_md(root):
    lines = ["# Reconstruction gate (forecast rebuilt from forecast; no observation used)", "",
             "Each stitched `precipitation_previous_dayK` hour (K = 2..7, 8 sites) whose source run, by the rule in "
             "`backtest_score.source_run`, is one of the whole runs fetched is compared with that run's value.", "",
             "| model | result | wet hours rebuilt | hours from 06z runs rebuilt | all hours rebuilt | runs | runs missing |",
             "|---|---|---|---|---|---|---|"]
    for m in bs.FETCHED:
        f = root / "gate" / f"{m}.json"
        if not f.exists():
            lines.append(f"| {bs.MODELS[m]['label']} | not run yet | | | | | |")
            continue
        r = json.loads(f.read_text())["result"]
        verdict = ('PASS' if r['pass'] else 'FAIL') if r.get("version") == GATE_VERSION else f"stale (version {r.get('version', 1)}; refetched next run)"
        lines.append(f"| {bs.MODELS[m]['label']} | {verdict} | {r['wet_matched']}/{r['wet_checked']} | "
                     f"{r['run06_matched']}/{r['run06_checked']} | {r['matched']}/{r['hours_checked']} | "
                     f"{', '.join(r['runs'])} | {', '.join(r['runs_missing']) or '–'} |")
    lines += ["", "Rule: " + (json.loads((root / "gate" / f"{bs.FETCHED[0]}.json").read_text())["result"]["rule"]
                              if (root / "gate" / f"{bs.FETCHED[0]}.json").exists() else "–"),
              "A failing model is refused by the scorer (`backtest_score.gate_passed`). Mismatched hours list the other "
              "fetched runs that would have matched (`other_runs_matching` in the JSON)."]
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


def main():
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
