#!/usr/bin/env python3
"""One-off coverage probe for the backtest (research/PLAN.md section 1, "Feasibility").

Usage (run by .github/workflows/research-probe.yml on branch research/probe):
    probe_archive.py <flow.json> <obs.json> <out_dir>

Asks Open-Meteo's past-forecast archives what they hold at the 8 sites: which models, which leads,
which variables, from which date. COVERAGE ONLY: it never reads an observation and never compares a
forecast with one ("design before results"). The only forecast values it prints are a few raw samples
to show a field is real, and (A4) forecast-vs-forecast matches between two archives of the same run.

Budget: at most MAX_REQ requests to Open-Meteo per run, >= GAP_S seconds apart; the whole probe stops
on the first HTTP 429. Writes <out_dir>/report.md and <out_dir>/raw.json.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "storm-chaser archive coverage probe (github.com/tefla1337/Storm-chaser); one-off, <400 calls"
PREV = "https://previous-runs-api.open-meteo.com/v1/forecast"
SINGLE = "https://single-runs-api.open-meteo.com/v1/forecast"
HIST = "https://historical-forecast-api.open-meteo.com/v1/forecast"
ENS = "https://ensemble-api.open-meteo.com/v1/ensemble"
META = "https://api.open-meteo.com/data/{}/static/meta.json"
META_ENS = "https://ensemble-api.open-meteo.com/data/{}/static/meta.json"
MAX_REQ = int(os.environ.get("PROBE_MAX_REQ", "380"))
GAP_S = float(os.environ.get("PROBE_GAP_S", "1.5"))

# Request name -> meta.json ids to try (first that answers wins).
CANDIDATES = {
    "ecmwf_ifs025": ["ecmwf_ifs025"],
    "ecmwf_ifs": ["ecmwf_ifs"],
    "ecmwf_aifs025_single": ["ecmwf_aifs025_single"],
    "gfs_seamless": [],
    "gfs_global": ["ncep_gfs025", "ncep_gfs013"],
    "gfs_graphcast025": ["ncep_gfs_graphcast025"],
    "ncep_aigfs025": ["ncep_aigfs025"],
    "ncep_nbm_conus": ["ncep_nbm_conus"],
    "ncep_hgefs025_ensemble_mean": ["ncep_hgefs025_ensemble_mean"],
    "gfs_hrrr": ["ncep_hrrr_conus"],
    "gem_global": ["cmc_gem_gdps"],
    "gem_seamless": [],
    "gem_regional": ["cmc_gem_rdps"],
    "icon_global": ["dwd_icon"],
    "icon_seamless": [],
    "jma_gsm": ["jma_gsm"],
    "ukmo_global_deterministic_10km": ["ukmo_global_deterministic_10km"],
    "cma_grapes_global": ["cma_grapes_global"],
    "meteofrance_arpege_world": ["meteofrance_arpege_world025"],
    "best_match": [],
}
# Models the expensive phases (all 8 single-run dates, historical archive) are run for, if valid.
PRIORITY = ["ecmwf_ifs025", "ecmwf_ifs", "ecmwf_aifs025_single", "gfs_global", "gfs_seamless",
            "gfs_graphcast025", "ncep_aigfs025", "ncep_nbm_conus", "gem_global", "icon_global"]
SEASON_WINDOWS = {"Jan 2024": ("2024-01-01", "2024-01-31"), "Nov 2024": ("2024-11-01", "2024-11-30"),
                  "Feb 2025": ("2025-02-01", "2025-02-28"), "Nov 2025": ("2025-11-01", "2025-11-30"),
                  "Feb 2026": ("2026-02-01", "2026-02-28")}
RUN_DATES = ["2024-01-15", "2024-03-20", "2024-12-15", "2025-02-15", "2025-12-15", "2026-02-15",
             "2026-04-10", "2026-11-20"]
HIST_WINDOWS = {"Nov 2020": "2020-11", "Nov 2021": "2021-11", "Nov 2022": "2022-11", "Nov 2023": "2023-11"}


class RateLimited(Exception):
    pass


class Budget(Exception):
    pass


LOG = []          # every request: url, status, reason
N = {"req": 0, "429": 0}
_last = [0.0]


def get(url, params):
    """GET with the budget and spacing; returns (status, json or None, error reason)."""
    if N["req"] >= MAX_REQ:
        raise Budget()
    wait = GAP_S - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    full = url + ("?" + urllib.parse.urlencode(params, safe=",:") if params else "")
    N["req"] += 1
    _last[0] = time.time()
    entry = {"n": N["req"], "url": full}
    LOG.append(entry)
    try:
        req = urllib.request.Request(full, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            entry["status"] = r.status
            entry["bytes"] = len(body)
            return r.status, json.loads(body), None
    except urllib.error.HTTPError as e:
        body = e.read()[:600]
        entry["status"] = e.code
        try:
            reason = json.loads(body).get("reason", body.decode("utf-8", "replace"))
        except Exception:
            reason = body.decode("utf-8", "replace")
        entry["reason"] = reason
        print(f"  HTTP {e.code} {full[:160]} :: {reason[:200]}")
        if e.code == 429:
            N["429"] += 1
            raise RateLimited(reason)
        return e.code, None, reason
    except Exception as e:  # network
        entry["status"] = "error"
        entry["reason"] = str(e)
        print(f"  error {e} {full[:160]}")
        return None, None, str(e)


def as_list(data):
    return data if isinstance(data, list) else [data]


def stats(times, vals):
    """Coverage of one hourly series: counts, first/last non-null, a few raw samples."""
    nn = [(t, v) for t, v in zip(times, vals) if v is not None]
    return {"hours": len(vals), "non_null": len(nn),
            "first": nn[0][0] if nn else None, "last": nn[-1][0] if nn else None,
            "sample": [v for _, v in nn[:3]]}


def sites_params(sites):
    return {"latitude": ",".join(str(s["lat"]) for s in sites),
            "longitude": ",".join(str(s["lon"]) for s in sites)}


def first_nonnull_day(times, vals):
    for t, v in zip(times, vals):
        if v is not None:
            return t[:10]
    return None


def window_cover(times, vals, a, b):
    sel = [v for t, v in zip(times, vals) if a <= t[:10] <= b]
    return (sum(v is not None for v in sel), len(sel))


# ---------------------------------------------------------------- phases

def phase_a1(R, sites):
    """Which models answer, with which leads, for precipitation and snowfall (8 sites, Feb 1-14 2026)."""
    lead_vars = [f"{v}_previous_day{n}" for v in ("precipitation", "snowfall") for n in range(1, 8)]
    for m in CANDIDATES:
        p = {**sites_params(sites), "hourly": ",".join(["precipitation", "snowfall"] + lead_vars),
             "models": m, "start_date": "2026-02-01", "end_date": "2026-02-14"}
        st, data, why = get(PREV, p)
        rec = {"status": st, "reason": why}
        if data:
            rec["sites"] = {}
            for s, d in zip(sites, as_list(data)):
                h = d.get("hourly", {})
                rec["sites"][s["code"]] = {"elevation_default": d.get("elevation"),
                                           "vars": {k: stats(h["time"], h[k]) for k in h if k != "time"}}
        R["A1"][m] = rec


def valid_models(R):
    if not R["A1"] and os.environ.get("PROBE_MODELS"):  # follow-up runs that skip A1: models A1 found valid
        return os.environ["PROBE_MODELS"].split(",")
    return [m for m, r in R["A1"].items() if r.get("status") == 200]


def phase_a2(R, sites):
    """Earliest date with non-null precipitation at lead 1 and lead 7, one long request per model at CLN."""
    cln = sites[0]
    for m in [x for x in PRIORITY if x in valid_models(R)] + \
             [x for x in valid_models(R) if x not in PRIORITY and x != "best_match"]:
        p = {"latitude": cln["lat"], "longitude": cln["lon"], "models": m,
             "hourly": "precipitation_previous_day1,precipitation_previous_day7",
             "start_date": "2022-01-01", "end_date": "2026-12-13"}
        st, data, why = get(PREV, p)
        rec = {"status": st, "reason": why, "mode": "one request 2022-01-01..2026-12-13"}
        if not data and st == 400 and m in PRIORITY:  # range refused: fall back to the five season windows
            rec["mode"] = "season windows (long range refused)"
            rec["windows"] = {}
            for name, (a, b) in SEASON_WINDOWS.items():
                p.update(start_date=a, end_date=b)
                st2, d2, why2 = get(PREV, p)
                w = {"status": st2, "reason": why2}
                if d2:
                    h = d2["hourly"]
                    for n in (1, 7):
                        k = f"precipitation_previous_day{n}"
                        w[f"lead{n}"] = window_cover(h["time"], h[k], a, b)
                        w[f"lead{n}_first"] = first_nonnull_day(h["time"], h[k])
                rec["windows"][name] = w
        elif data:
            h = data["hourly"]
            for n in (1, 7):
                k = f"precipitation_previous_day{n}"
                rec[f"lead{n}_first"] = first_nonnull_day(h["time"], h[k])
                rec[f"lead{n}_stats"] = stats(h["time"], h[k])
                rec[f"lead{n}_windows"] = {name: window_cover(h["time"], h[k], a, b)
                                           for name, (a, b) in SEASON_WINDOWS.items()}
                # gaps: days with any null hour after the first non-null day
                first = rec[f"lead{n}_first"]
                bad = sorted({t[:10] for t, v in zip(h["time"], h[k]) if v is None and first and t[:10] >= first})
                rec[f"lead{n}_null_days_after_first"] = len(bad)
                rec[f"lead{n}_null_days_sample"] = bad[:15]
        R["A2"][m] = rec


def phase_a8(R, sites):
    """Is any lead beyond 7 accepted?"""
    cln = sites[0]
    for m in [x for x in PRIORITY if x in valid_models(R)]:
        out = {}
        for n in (8, 10, 14):
            p = {"latitude": cln["lat"], "longitude": cln["lon"], "models": m,
                 "hourly": f"precipitation_previous_day{n}", "start_date": "2026-02-01", "end_date": "2026-02-07"}
            st, data, why = get(PREV, p)
            o = {"status": st, "reason": why}
            if data:
                h = data["hourly"]
                o["stats"] = stats(h["time"], h[f"precipitation_previous_day{n}"])
            out[n] = o
            if st != 200:
                break  # if 8 is refused, 10 and 14 will be too
        R["A8"][m] = out


def phase_a3(R, sites):
    """700 hPa fields at previous-day leads."""
    base = ["temperature_700hPa", "wind_speed_700hPa", "wind_direction_700hPa"]
    for m in [x for x in PRIORITY if x in valid_models(R)]:
        vs = base + [f"{v}_previous_day{n}" for n in (1, 3, 5, 7) for v in base]
        p = {**sites_params(sites[:2]), "models": m, "hourly": ",".join(vs),
             "start_date": "2026-02-01", "end_date": "2026-02-07"}
        st, data, why = get(PREV, p)
        rec = {"status": st, "reason": why}
        if data:
            rec["sites"] = {}
            for s, d in zip(sites[:2], as_list(data)):
                h = d["hourly"]
                rec["sites"][s["code"]] = {k: stats(h["time"], h[k]) for k in h if k != "time"}
        elif st == 400:  # tell "no previous-day pressure levels" from "no pressure levels at all"
            p["hourly"] = ",".join(base)
            st2, d2, why2 = get(PREV, p)
            rec["lead0_only"] = {"status": st2, "reason": why2}
            if d2:
                h = as_list(d2)[0]["hourly"]
                rec["lead0_only"]["CLN"] = {k: stats(h["time"], h[k]) for k in h if k != "time"}
        R["A3"][m] = rec


def phase_b(R, sites):
    """Single Runs API: which inits answer, how long one run is."""
    sp = sites_params(sites[:2])
    cands = list(CANDIDATES) + ["ecmwf_ifs025_ensemble", "ecmwf_aifs025_ensemble", "ncep_gefs025",
                                "ncep_gefs05", "icon_global_eps"]
    cands = [c for c in cands if c != "best_match"]

    def one(m, date):
        p = {**sp, "models": m, "hourly": "precipitation,snowfall", "run": f"{date}T00:00", "forecast_days": 16}
        st, data, why = get(SINGLE, p)
        if st == 400 and why and "forecast_days" in why.lower():
            p["forecast_days"] = 15
            st, data, why = get(SINGLE, p)
        o = {"status": st, "reason": why}
        if data:
            d = as_list(data)[0]
            h = d["hourly"]
            o["keys"] = [k for k in h if k != "time"][:12]
            k = "precipitation" if "precipitation" in h else next((x for x in h if x.startswith("precipitation")), None)
            if k:
                s = stats(h["time"], h[k])
                o["precipitation"] = s
                if s["last"]:
                    run0 = dt.datetime.fromisoformat(f"{date}T00:00")
                    o["hours_covered"] = (dt.datetime.fromisoformat(s["last"]) - run0).total_seconds() / 3600
                    o["days_covered"] = round(o["hours_covered"] / 24, 2)
            o["n_members_precip"] = sum(1 for x in h if x.startswith("precipitation"))
        return o

    for m in cands:
        R["B"].setdefault(m, {})["2026-11-20"] = one(m, "2026-11-20")
    for m in cands:
        if m not in PRIORITY and not m.endswith(("ensemble", "gefs025", "gefs05", "eps", "mean")):
            continue
        if R["B"][m]["2026-11-20"]["status"] != 200:
            continue
        for date in RUN_DATES[:-1]:
            R["B"][m][date] = one(m, date)


def phase_a4(R, sites):
    """How a previous_day1 value is built: match each valid hour against the single runs that could feed it."""
    cln = sites[0]
    for m in ("ecmwf_ifs", "gfs_global"):
        if m not in valid_models(R):
            continue
        rec = {}
        p = {"latitude": cln["lat"], "longitude": cln["lon"], "models": m,
             "hourly": "temperature_2m,temperature_2m_previous_day1,temperature_2m_previous_day2",
             "start_date": "2026-11-21", "end_date": "2026-11-21"}
        st, data, why = get(PREV, p)
        rec["previous"] = {"status": st, "reason": why}
        if not data:
            R["A4"][m] = rec
            continue
        prev = data["hourly"]
        runs = {}
        for init in ("2026-11-19T18:00", "2026-11-20T00:00", "2026-11-20T06:00", "2026-11-20T12:00",
                     "2026-11-20T18:00", "2026-11-21T00:00"):
            q = {"latitude": cln["lat"], "longitude": cln["lon"], "models": m, "hourly": "temperature_2m",
                 "run": init, "forecast_days": 3}
            st2, d2, why2 = get(SINGLE, q)
            if d2:
                runs[init] = dict(zip(d2["hourly"]["time"], d2["hourly"]["temperature_2m"]))
            else:
                rec.setdefault("run_errors", {})[init] = [st2, why2]
        table = []
        for i, t in enumerate(prev["time"]):
            row = {"time": t}
            for key in ("temperature_2m_previous_day1", "temperature_2m"):
                v = prev[key][i]
                row[key] = v
                row[key + "_matches"] = [init for init, s in runs.items()
                                         if v is not None and s.get(t) is not None and abs(s[t] - v) < 0.051]
            table.append(row)
        rec["table"] = table
        R["A4"][m] = rec


def phase_c(R, sites):
    """Historical Forecast API: earliest non-null precipitation, Nov 2020 to Nov 2023, at CLN and JHRV."""
    sp = sites_params(sites[:2])
    for m in [x for x in PRIORITY if x in valid_models(R)] + ["ecmwf_ifs04"]:
        p = {**sp, "models": m, "hourly": "precipitation", "start_date": "2020-11-01", "end_date": "2024-01-31"}
        st, data, why = get(HIST, p)
        rec = {"status": st, "reason": why}
        if data:
            rec["sites"] = {}
            for s, d in zip(sites[:2], as_list(data)):
                h = d["hourly"]
                v = h["precipitation"]
                rec["sites"][s["code"]] = {
                    "first": first_nonnull_day(h["time"], v),
                    "windows": {k: window_cover(h["time"], v, f"{ym}-01", f"{ym}-30") for k, ym in HIST_WINDOWS.items()},
                    "sample": [x for x in v if x is not None][:3]}
        R["C"][m] = rec


def phase_d(R, sites):
    """Past ensembles anywhere?"""
    cln = sites[0]
    tries = [
        ("ensemble-api, 2025-02-01", ENS, {"models": "ecmwf_ifs025", "start_date": "2025-02-01", "end_date": "2025-02-02"}),
        ("ensemble-api, 2026-10-15", ENS, {"models": "ecmwf_ifs025", "start_date": "2026-10-15", "end_date": "2026-10-16"}),
        ("ensemble-api, past_days=92", ENS, {"models": "ecmwf_ifs025", "past_days": 92, "forecast_days": 1}),
        ("previous-runs, ecmwf_ifs025_ensemble", PREV, {"models": "ecmwf_ifs025_ensemble", "start_date": "2025-02-01", "end_date": "2025-02-02"}),
        ("historical-forecast, ecmwf_ifs025_ensemble", HIST, {"models": "ecmwf_ifs025_ensemble", "start_date": "2025-02-01", "end_date": "2025-02-02"}),
    ]
    for name, url, extra in tries:
        p = {"latitude": cln["lat"], "longitude": cln["lon"], "hourly": "precipitation", **extra}
        st, data, why = get(url, p)
        o = {"status": st, "reason": why, "url_params": extra}
        if data:
            h = data.get("hourly", {})
            keys = [k for k in h if k != "time"]
            o["n_series"] = len(keys)
            o["keys_sample"] = keys[:4]
            if keys:
                o["first_series"] = stats(h["time"], h[keys[0]])
                if len(keys) > 1:
                    o["last_series"] = stats(h["time"], h[keys[-1]])
        R["D"][name] = o


def phase_e(R):
    for m, ids in CANDIDATES.items():
        if m not in valid_models(R) and m not in ("ncep_hgefs025_ensemble_mean",):
            continue
        for mid in ids:
            st, data, why = get(META.format(mid), None)
            if data:
                rec = {"meta_id": mid, **{k: data.get(k) for k in (
                    "last_run_initialisation_time", "last_run_availability_time", "last_run_modification_time",
                    "update_interval_seconds", "data_end_time", "temporal_resolution_seconds")}}
                a, i = data.get("last_run_availability_time"), data.get("last_run_initialisation_time")
                if a and i:
                    rec["lag_h"] = round((a - i) / 3600, 2)
                for k in ("last_run_initialisation_time", "last_run_availability_time"):
                    if data.get(k):
                        rec[k + "_utc"] = dt.datetime.fromtimestamp(data[k], dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ")
                R["E"][m] = rec
                break
            R["E"].setdefault(m + " (tried)", []).append([mid, st, why])


def phase_f(R, sites):
    for m in [x for x in valid_models(R) if x != "best_match"]:
        p = {**sites_params(sites), "models": m, "hourly": "precipitation", "elevation": ",".join(["nan"] * len(sites)),
             "start_date": "2026-02-01", "end_date": "2026-02-01"}
        st, data, why = get(PREV, p)
        rec = {"status": st, "reason": why}
        if data:
            rec["grid_m"] = {s["code"]: d.get("elevation") for s, d in zip(sites, as_list(data))}
        R["F"][m] = rec


def phase_a3b(R, sites):
    """Follow-up to run 1's A3 (every previous-day 700 hPa request refused): which token fails, does lead 0
    hold data, and do single runs carry 700 hPa at long lead."""
    cln = sites[0]
    pl = "temperature_700hPa,wind_speed_700hPa,wind_direction_700hPa"
    tries = [
        ("previous-runs ecmwf_ifs025 temperature_700hPa_previous_day1 alone", PREV,
         {"models": "ecmwf_ifs025", "hourly": "temperature_700hPa_previous_day1", "start_date": "2026-02-01", "end_date": "2026-02-07"}),
        ("previous-runs ecmwf_ifs025 700 hPa lead 0", PREV,
         {"models": "ecmwf_ifs025", "hourly": pl, "start_date": "2026-02-01", "end_date": "2026-02-07"}),
        ("previous-runs gfs_global 700 hPa lead 0", PREV,
         {"models": "gfs_global", "hourly": pl, "start_date": "2026-02-01", "end_date": "2026-02-07"}),
        ("single-runs ecmwf_ifs run 2025-02-15T00 700 hPa", SINGLE,
         {"models": "ecmwf_ifs", "hourly": pl, "run": "2025-02-15T00:00", "forecast_days": 16}),
        ("single-runs gfs_global run 2026-11-20T00 700 hPa", SINGLE,
         {"models": "gfs_global", "hourly": pl, "run": "2026-11-20T00:00", "forecast_days": 16}),
    ]
    for name, url, extra in tries:
        st, data, why = get(url, {"latitude": cln["lat"], "longitude": cln["lon"], **extra})
        o = {"status": st, "reason": why}
        if data:
            h = data["hourly"]
            o["vars"] = {k: stats(h["time"], h[k]) for k in h if k != "time"}
            if "run" in extra:
                run0 = dt.datetime.fromisoformat(extra["run"])
                o["days_covered"] = {k: round((dt.datetime.fromisoformat(v["last"]) - run0).total_seconds() / 86400, 2)
                                     for k, v in o["vars"].items() if v["last"]}
        R["A3b"][name] = o


def phase_bx(R, sites):
    """Follow-up to run 1's B: where the HRES single-run archive starts and when runs became 15 days, the
    length of its 06/12/18z runs, and the start of the other models' single-run archive (docs: 2 Apr 2026)."""
    cln = sites[0]
    tries = [("ecmwf_ifs", r) for r in ("2024-03-13T00:00", "2024-03-14T00:00", "2024-06-15T00:00", "2024-09-15T00:00",
                                         "2024-11-15T00:00", "2025-02-15T06:00", "2025-02-15T12:00", "2025-02-15T18:00")] + \
            [(m, r) for m in ("ecmwf_ifs025", "gfs_global") for r in ("2026-04-01T00:00", "2026-04-02T00:00")]
    for m, run in tries:
        st, data, why = get(SINGLE, {"latitude": cln["lat"], "longitude": cln["lon"], "models": m,
                                     "hourly": "precipitation", "run": run, "forecast_days": 16})
        o = {"status": st, "reason": why}
        if data:
            s = stats(data["hourly"]["time"], data["hourly"]["precipitation"])
            o["precipitation"] = s
            if s["last"]:
                o["days_covered"] = round((dt.datetime.fromisoformat(s["last"]) - dt.datetime.fromisoformat(run)).total_seconds() / 86400, 2)
        R["Bx"][f"{m} {run}"] = o


def phase_e2(R):
    """GEM's meta id in run 1 (cmc_gem_gdps) was stale since May 2026; the single-run error named cmc_gem_gdps_15km."""
    for mid in ("cmc_gem_gdps_15km",):
        st, data, why = get(META.format(mid), None)
        rec = {"status": st, "reason": why}
        if data:
            rec.update({k: data.get(k) for k in ("last_run_initialisation_time", "last_run_availability_time",
                                                 "update_interval_seconds")})
            a, i = data.get("last_run_availability_time"), data.get("last_run_initialisation_time")
            if a and i:
                rec["lag_h"] = round((a - i) / 3600, 2)
                rec["init_utc"] = dt.datetime.fromtimestamp(i, dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ")
        R["E2"][mid] = rec


def phase_x(R, sites):
    """Run 4: retry what run 3 lost to TLS handshake timeouts, plus two gaps it exposed."""
    cln = sites[0]
    pl = "temperature_700hPa,wind_speed_700hPa,wind_direction_700hPa"
    tries = [
        ("previous-runs gfs_global 700 hPa lead 0", PREV,
         {"models": "gfs_global", "hourly": pl, "start_date": "2026-02-01", "end_date": "2026-02-07"}, None),
        ("single-runs ecmwf_ifs025 run 2026-11-20T00 700 hPa", SINGLE,
         {"models": "ecmwf_ifs025", "hourly": pl, "run": "2026-11-20T00:00", "forecast_days": 16}, "2026-11-20T00:00"),
    ] + [(f"single-runs {m} {run}", SINGLE, {"models": m, "hourly": "precipitation", "run": run, "forecast_days": 16}, run)
         for m, run in (("ecmwf_ifs", "2024-03-13T00:00"), ("ecmwf_ifs", "2024-09-15T00:00"),
                        ("ecmwf_ifs", "2024-10-15T00:00"), ("ecmwf_ifs", "2025-02-15T12:00"),
                        ("ecmwf_ifs025", "2026-04-02T00:00"), ("ecmwf_ifs025", "2026-04-03T00:00"))]
    for name, url, extra, run in tries:
        st, data, why = get(url, {"latitude": cln["lat"], "longitude": cln["lon"], **extra})
        o = {"status": st, "reason": why}
        if data:
            h = data["hourly"]
            o["vars"] = {k: stats(h["time"], h[k]) for k in h if k != "time"}
            if run:
                run0 = dt.datetime.fromisoformat(run)
                o["days_covered"] = {k: round((dt.datetime.fromisoformat(v["last"]) - run0).total_seconds() / 86400, 2)
                                     for k, v in o["vars"].items() if v["last"]}
        R["X"][name] = o


# ---------------------------------------------------------------- report

def fmt_cov(c):
    return f"{c[0]}/{c[1]}" if c and c[1] else "-"


def report(R, sites, obs):
    L = ["# Open-Meteo archive coverage probe", "",
         f"Generated {R['generated']} by `pipeline/probe_archive.py` (branch `research/probe`). "
         "Coverage only: no forecast is compared with any observation. Raw details in `raw.json`.", "",
         f"Requests made: **{N['req']}** (cap {MAX_REQ}); HTTP 429 responses: **{N['429']}**. "
         f"Stopped early: {R.get('stopped') or 'no'}. Phases run: {', '.join(R.get('phases_run') or ['all'])}.", ""]
    if R.get("phases_run"):
        L += ["This is a follow-up run: sections for phases not run are empty here. The first run's full report "
              "(every phase; its raw.json was never published) is `run1-report.md`, recovered from that run's log.", ""]

    L += ["## A1. Previous Runs API: models and leads (8 sites, Feb 1-14 2026, 336 h)", "",
          "Cell = sites with all 336 hours non-null / 8 (min non-null hours across sites).", "",
          "| model | status | precip L0 | L1 | L2 | L3 | L4 | L5 | L6 | L7 | snowfall L0 | L1 | L7 |", "|" + "---|" * 13]
    for m, r in R["A1"].items():
        if r.get("status") != 200:
            L.append(f"| {m} | {r.get('status')} {(r.get('reason') or '')[:70]} |" + " |" * 11)
            continue

        def cell(k):
            vals = [r["sites"][c]["vars"].get(k, {}).get("non_null", 0) for c in r["sites"]]
            hrs = max((r["sites"][c]["vars"].get(k, {}).get("hours", 0) for c in r["sites"]), default=0)
            return f"{sum(v == hrs for v in vals)}/8 ({min(vals)})"
        cols = ["precipitation"] + [f"precipitation_previous_day{n}" for n in range(1, 8)] + \
               ["snowfall", "snowfall_previous_day1", "snowfall_previous_day7"]
        L.append(f"| {m} | 200 | " + " | ".join(cell(k) for k in cols) + " |")
    L.append("")

    L += ["## A2. Earliest date with non-null precipitation at lead 1 and lead 7 (CLN)", "",
          "Season-window cells = non-null hours / hours in the window.", "",
          "| model | lead 1 first | lead 7 first | " + " | ".join(f"{w} L1" for w in SEASON_WINDOWS) + " | " +
          " | ".join(f"{w} L7" for w in SEASON_WINDOWS) + " | null days after first (L1/L7) |",
          "|" + "---|" * (4 + 2 * len(SEASON_WINDOWS))]
    for m, r in R["A2"].items():
        if "windows" in r:
            w = r["windows"]
            L.append(f"| {m} | {min([x.get('lead1_first') for x in w.values() if x.get('lead1_first')], default='-')} | "
                     f"{min([x.get('lead7_first') for x in w.values() if x.get('lead7_first')], default='-')} | " +
                     " | ".join(fmt_cov(w[k].get("lead1")) for k in SEASON_WINDOWS) + " | " +
                     " | ".join(fmt_cov(w[k].get("lead7")) for k in SEASON_WINDOWS) + " | (windows mode) |")
        elif r.get("status") == 200:
            L.append(f"| {m} | {r.get('lead1_first')} | {r.get('lead7_first')} | " +
                     " | ".join(fmt_cov(r["lead1_windows"][k]) for k in SEASON_WINDOWS) + " | " +
                     " | ".join(fmt_cov(r["lead7_windows"][k]) for k in SEASON_WINDOWS) +
                     f" | {r.get('lead1_null_days_after_first')}/{r.get('lead7_null_days_after_first')} |")
        else:
            L.append(f"| {m} | {r.get('status')} {(r.get('reason') or '')[:60]} |" + " |" * (2 + 2 * len(SEASON_WINDOWS)))
    L.append("")

    L += ["## A2b. Leads beyond 7 (CLN, Feb 1-7 2026)", "", "| model | day8 | day10 | day14 |", "|---|---|---|---|"]
    for m, r in R["A8"].items():
        def c(n):
            o = r.get(n) or r.get(str(n))
            if not o:
                return "not tried"
            if o["status"] != 200:
                return f"{o['status']} {(o.get('reason') or '')[:50]}"
            return f"200, {o['stats']['non_null']}/{o['stats']['hours']} non-null"
        L.append(f"| {m} | {c(8)} | {c(10)} | {c(14)} |")
    L.append("")

    L += ["## A3. 700 hPa at previous-day leads (CLN, Feb 1-7 2026; non-null hours / 168)", "",
          "| model | status | T700 L0 | T700 L1 | T700 L3 | T700 L5 | T700 L7 | wind L7 | dir L7 |", "|" + "---|" * 9]
    for m, r in R["A3"].items():
        if r.get("status") != 200:
            lo = r.get("lead0_only", {})
            L.append(f"| {m} | {r.get('status')} {(r.get('reason') or '')[:60]} | lead-0-only request: "
                     f"{lo.get('status')} {(lo.get('reason') or '')[:40]} |" + " |" * 6)
            continue
        s = r["sites"]["CLN"]

        def c(k):
            return f"{s.get(k, {}).get('non_null', '-')}"
        L.append(f"| {m} | 200 | {c('temperature_700hPa')} | {c('temperature_700hPa_previous_day1')} | "
                 f"{c('temperature_700hPa_previous_day3')} | {c('temperature_700hPa_previous_day5')} | "
                 f"{c('temperature_700hPa_previous_day7')} | {c('wind_speed_700hPa_previous_day7')} | "
                 f"{c('wind_direction_700hPa_previous_day7')} |")
    L.append("")

    L += ["## A4. How previous_day1 is built (CLN, valid Nov 21 2026, temperature_2m)", "",
          "Each hour's previous_day1 value matched (within 0.05) against single runs from the Single Runs API.", ""]
    for m, r in R["A4"].items():
        L.append(f"**{m}** (previous runs status {r['previous']['status']}; run errors: {r.get('run_errors', {})})")
        L.append("")
        if "table" in r:
            L += ["| valid UTC | prev_day1 | matching runs | lead0 | matching runs |", "|---|---|---|---|---|"]
            for row in r["table"]:
                L.append(f"| {row['time'][11:16]} | {row['temperature_2m_previous_day1']} | "
                         f"{', '.join(x[5:] for x in row['temperature_2m_previous_day1_matches']) or 'none'} | "
                         f"{row['temperature_2m']} | {', '.join(x[5:] for x in row['temperature_2m_matches']) or 'none'} |")
        L.append("")

    L += ["## B. Single Runs API (00z inits; CLN; precipitation)", "",
          "Cell = status, days covered from init to last non-null precipitation hour (series count if >1).", "",
          "| model | " + " | ".join(RUN_DATES) + " |", "|" + "---|" * (1 + len(RUN_DATES))]
    for m, r in R["B"].items():
        cells = []
        for d in RUN_DATES:
            o = r.get(d)
            if not o:
                cells.append("")
            elif o["status"] != 200:
                cells.append(f"{o['status']} {(o.get('reason') or '')[:40]}")
            else:
                cells.append(f"200, {o.get('days_covered', 'no data')} d" +
                             (f" ({o['n_members_precip']} series)" if o.get("n_members_precip", 1) > 1 else ""))
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    L.append("")

    L += ["## C. Historical Forecast API: earliest non-null precipitation (2020-11-01 .. 2024-01-31)", "",
          "| model | status | CLN first | JHRV first | " + " | ".join(f"{k} CLN" for k in HIST_WINDOWS) + " |",
          "|" + "---|" * (4 + len(HIST_WINDOWS))]
    for m, r in R["C"].items():
        if r.get("status") != 200:
            L.append(f"| {m} | {r.get('status')} {(r.get('reason') or '')[:60]} |" + " |" * (2 + len(HIST_WINDOWS)))
            continue
        s = r["sites"]
        L.append(f"| {m} | 200 | {s['CLN']['first']} | {s['JHRV']['first']} | " +
                 " | ".join(fmt_cov(s["CLN"]["windows"][k]) for k in HIST_WINDOWS) + " |")
    L.append("")

    L += ["## D. Past ensembles", "", "| request | status | series | first series non-null | reason |", "|---|---|---|---|---|"]
    for name, o in R["D"].items():
        fs = o.get("first_series", {})
        L.append(f"| {name} | {o['status']} | {o.get('n_series', '-')} | "
                 f"{fs.get('non_null', '-')}/{fs.get('hours', '-')} ({fs.get('first')}) | {(o.get('reason') or '')[:80]} |")
    L.append("")

    L += ["## E. Publication timing (meta.json, latest run only)", "",
          "| model | meta id | last init | available | lag h | update interval h |", "|---|---|---|---|---|---|"]
    for m, r in R["E"].items():
        if isinstance(r, list):
            L.append(f"| {m} | " + "; ".join(f"{a}: {b}" for a, b, _ in r) + " | | | | |")
            continue
        L.append(f"| {m} | {r['meta_id']} | {r.get('last_run_initialisation_time_utc')} | "
                 f"{r.get('last_run_availability_time_utc')} | {r.get('lag_h')} | "
                 f"{(r.get('update_interval_seconds') or 0) / 3600} |")
    L.append("")

    obs_el = {s["code"]: ", ".join(f"{st['name']} {round(st['elev_ft'] * 0.3048)} m" for st in s["stations"])
              for s in obs["sites"]}
    L += ["## F. Grid-cell elevation (m) by model (elevation=nan) vs the site", "",
          "| site | target_m (flow.json) | Open-Meteo default (90 m DEM) | " +
          " | ".join(m for m in R["F"] if R["F"][m].get("grid_m")) + " | SNOTEL stations |",
          "|" + "---|" * (4 + sum(1 for m in R["F"] if R["F"][m].get("grid_m")))]
    any_a1 = next((r for r in R["A1"].values() if r.get("sites")), {"sites": {}})
    for s in sites:
        L.append(f"| {s['code']} | {s.get('target_m')} | {any_a1['sites'].get(s['code'], {}).get('elevation_default')} | " +
                 " | ".join(str(R["F"][m]["grid_m"].get(s["code"])) for m in R["F"] if R["F"][m].get("grid_m")) +
                 f" | {obs_el.get(s['code'], '')} |")
    refused = [f"{m} ({r['status']})" for m, r in R["F"].items() if not r.get("grid_m")]
    if refused:
        L.append(f"\nNo grid elevation: {', '.join(refused)}")
    L.append("")

    for sec, title in (("A3b", "A3b. 700 hPa follow-up (run 2)"), ("Bx", "Bx. Single-run archive follow-up (run 2, CLN)"),
                       ("E2", "E2. GEM metadata follow-up (run 2)"),
                       ("X", "X. Retries and gaps (run 4)")):
        if not R.get(sec):
            continue
        L += [f"## {title}", "", "| request | status | detail |", "|---|---|---|"]
        for name, o in R[sec].items():
            det = o.get("reason") or ""
            if o.get("days_covered") is not None:
                det += f" days covered: {o['days_covered']}"
            if o.get("vars"):
                det += " " + "; ".join(f"{k}: {v['non_null']}/{v['hours']} non-null, sample {v['sample']}" for k, v in o["vars"].items())
            if o.get("precipitation"):
                v = o["precipitation"]
                det += f" precipitation {v['non_null']}/{v['hours']} non-null"
            if o.get("lag_h") is not None:
                det += f" last init {o.get('init_utc')}, lag {o['lag_h']} h, interval {(o.get('update_interval_seconds') or 0) / 3600} h"
            L.append(f"| {name} | {o['status']} | {det.strip()[:400]} |")
        L.append("")

    L += ["## G. Requests", "", f"{N['req']} requests, {N['429']} HTTP 429. Status counts: " +
          ", ".join(f"{k}: {v}" for k, v in sorted(R['status_counts'].items())), ""]
    return "\n".join(L)


def main():
    flow = json.load(open(sys.argv[1]))
    obs = json.load(open(sys.argv[2]))
    out = sys.argv[3]
    os.makedirs(out, exist_ok=True)
    sites = flow["sites"]
    R = {"generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ"),
         "A1": {}, "A2": {}, "A8": {}, "A3": {}, "A4": {}, "B": {}, "C": {}, "D": {}, "E": {}, "F": {},
         "A3b": {}, "Bx": {}, "E2": {}, "X": {}}
    phases = [("A1", lambda: phase_a1(R, sites)), ("A2", lambda: phase_a2(R, sites)),
              ("B", lambda: phase_b(R, sites)), ("A8", lambda: phase_a8(R, sites)),
              ("A3", lambda: phase_a3(R, sites)), ("E", lambda: phase_e(R)),
              ("F", lambda: phase_f(R, sites)), ("A4", lambda: phase_a4(R, sites)),
              ("C", lambda: phase_c(R, sites)), ("D", lambda: phase_d(R, sites)),
              ("A3b", lambda: phase_a3b(R, sites)), ("Bx", lambda: phase_bx(R, sites)), ("E2", lambda: phase_e2(R)), ("X", lambda: phase_x(R, sites))]
    only = [x for x in os.environ.get("PROBE_PHASES", "").split(",") if x]
    if only:
        phases = [p for p in phases if p[0] in only]
        R["phases_run"] = only
    for name, fn in phases:
        print(f"phase {name} (requests so far {N['req']})", flush=True)
        try:
            fn()
        except RateLimited as e:
            R["stopped"] = f"HTTP 429 in phase {name}: {e}"
            print("::warning::" + R["stopped"])
            break
        except Budget:
            R["stopped"] = f"request cap {MAX_REQ} reached in phase {name}"
            print("::warning::" + R["stopped"])
            break
        except Exception as e:  # keep what earlier phases found
            R.setdefault("phase_errors", {})[name] = repr(e)
            print(f"::error::phase {name}: {e!r}")
    counts = {}
    for e in LOG:
        counts[str(e.get("status"))] = counts.get(str(e.get("status")), 0) + 1
    R["status_counts"] = counts
    R["requests"] = {"total": N["req"], "http_429": N["429"], "log": LOG}
    with open(os.path.join(out, "raw.json"), "w") as f:
        json.dump(R, f, indent=1, default=str)
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write(report(R, sites, obs))
    print(f"done: {N['req']} requests, {N['429']} x 429")


if __name__ == "__main__":
    main()
