#!/usr/bin/env python3
"""Agreed with Aybars Dec 13 2026 (first run Dec 13; rerun after verifications to add live calls): archived 700 hPa temperature and wind for every phase row
in the case index, plus two checks, before anything goes into cases/INDEX.md.

Usage (run by .github/workflows/archive700.yml): fetch_case_700.py <repo_root> <out_dir>

Source: Open-Meteo Historical Forecast API (archived first hours of each model run, not observations).
GFS (gfs_seamless, pressure levels from Mar 2021) for every case it covers. The first run (Dec 13)
found no 700 hPa archive before 2021 in any model, so the 2017–18 cases stay blank. Per row: 06 MT on the phase date to 12 MT the next day, start → end and the window's min/max, so a
front shows as a change rather than a blurred average, and night-starting phases get their cold air.

Checks written to CHECK.md:
  1. GFS vs ECMWF IFS on up to 12 case dates from Nov 2022 on (both archived). Pass: mean absolute
     difference ≤ 2 °C in temperature and ≤ 5 kt in wind speed.
  2. Archive vs the 700 mb temperatures the case texts themselves quote (mostly NWS or forecaster
     numbers, so forecasts, not observations). Pass: the quoted value falls inside the archived
     day's min–max ± 2 °C.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
UA = "storm-chaser case archive (github.com/tefla1337/Storm-chaser); one-off, ~60 calls"
VARS = "temperature_700hPa,wind_speed_700hPa,wind_direction_700hPa"
SITES = {"CLN": (40.577, -111.638), "JHRV": (43.595, -110.87), "CABTP": (39.798, -105.777),
         "SMASS": (39.19, -106.95)}
ECMWF = ["ecmwf_ifs", "ecmwf_ifs025", "ecmwf_ifs04"]   # first one that returns data wins
GFS_FROM = dt.date(2021, 3, 23)
COMPASS = "N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()

# 700 mb temperatures quoted in the case texts (°C): (case, MM-DD, low, high, what the case says)
QUOTED = [
    ("utah-2017-02-06", "02-10", 3, 5, "700 mb near +4 °C (second AR)"),
    ("utah-2018-02-18", "02-19", -18, -16, "~-17 °C Mon evening"),
    ("utah-2018-02-18", "02-20", -23, -20, "-20 to -23 °C Tue morning"),
    ("utah-2022-11-28", "11-28", -16, -14, "-14 to -16 °C post-frontal"),
    ("utah-2023-02-21", "02-21", -5, -3, "about -3/-5 °C before the front"),
    ("utah-2023-02-21", "02-22", -12, -12, "falling to -12 °C"),
    ("utah-2024-01-12", "01-12", -13, -13, "~-13 °C arctic boundary"),
    ("utah-2024-01-12", "01-13", -6, -4, "rising to -4 to -6 °C"),
    ("utah-2024-02-15", "02-15", -9, -4, "cooling from about -4 to -9 °C"),
    ("utah-2025-03-17", "03-18", -14, -12, "-12 to -14 °C"),
    ("utah-2025-12-24", "12-28", -16, -16, "-16 °C by Sunday morning"),
    ("utah-2026-01-02", "01-08", -17, -15, "-15 to -17 °C"),
    ("jackson-2025-02-13", "02-12", -29, -20, "in the -20s °C"),
    ("jackson-2026-01-03", "01-03", -4, -4, "NWS 700 mb -4 °C (forecast)"),
    ("jackson-2025-02-01", "02-02", -4, -3, "NWS -4 to -3 °C (forecast, Star Valley)"),
]


def site_for(region, sites):
    if region == "utah":
        return "CLN"
    if region == "jackson":
        return "JHRV"
    return "SMASS" if any(s.startswith(("aspen", "snowmass")) for s in sites) else "CABTP"


def case_rows(root):
    out = {}
    live = [f for f in sorted(glob.glob(os.path.join(root, "live/*.md")))
            if re.search(r"^verified:\s*yes", open(f).read(), re.M)]
    for f in sorted(glob.glob(os.path.join(root, "cases/*/*.md"))) + live:
        cid = os.path.basename(f)[:-3]
        if cid.startswith("_"):
            continue
        t = open(f).read()
        if "## Index" not in t:
            continue
        sites = re.findall(r"[\w-]+", (re.search(r"^sites:\s*\[(.*)\]", t, re.M) or [None, ""])[1])
        y0 = int(cid[-10:-6])
        m0 = int(cid[-5:-3])
        dates = []
        for l in t.split("## Index", 1)[1].splitlines():
            m = re.match(r"\|\s*(\d\d)-(\d\d)\s*\|", l)
            if m:
                mm, dd = int(m.group(1)), int(m.group(2))
                dates.append(dt.date(y0 + (1 if mm < m0 - 6 else 0), mm, dd))
        if dates:
            out[cid] = {"region": cid.split("-")[0], "site": site_for(cid.split("-")[0], sites),
                        "dates": sorted(set(dates))}
    return out


def fetch(site, start, end, model):
    lat, lon = SITES[site]
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "start_date": start.isoformat(),
                                "end_date": end.isoformat(), "hourly": VARS, "wind_speed_unit": "kn",
                                "timezone": "America/Denver", "models": model})
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": UA})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                d = json.loads(r.read())
            time.sleep(1.5)
            h = d.get("hourly", {})
            if not h or all(v is None for v in h.get("temperature_700hPa", [])):
                return None
            return d
        except Exception as e:
            print(f"  {site} {model} {start}: {e}")
            time.sleep(5 * (i + 1))
    return None


def nw_hours(directions):
    """Hours with 700 hPa wind from 290° to 340° inclusive, and hours that had a direction at all.
    Missing hours (None) are not counted and not guessed (Aybars, Dec 15: measure NW-flow duration)."""
    have = [x for x in directions if x is not None]
    return sum(1 for x in have if 290 <= x <= 340), len(have)


def day_summary(d, day):
    """Phase window: 06 MT on the phase date to 12 MT the next day (30 h, 31 hourly samples). Rows carry only a start
    date and many phases start at night ("Thu night – Fri"); a calendar day missed their cold air
    (first run, Dec 13: utah-2022-11-28, utah-2024-12-13, utah-2026-01-02)."""
    h = d["hourly"]
    a_t = f"{day.isoformat()}T06:00"
    b_t = f"{(day + dt.timedelta(days=1)).isoformat()}T12:00"
    idx = [i for i, t in enumerate(h["time"]) if a_t <= t <= b_t]
    T = [h["temperature_700hPa"][i] for i in idx]
    S = [h["wind_speed_700hPa"][i] for i in idx]
    D = [h["wind_direction_700hPa"][i] for i in idx]
    ok = [i for i in range(len(idx)) if None not in (T[i], S[i], D[i])]
    if len(ok) < 24:
        return None
    a, b = ok[0], ok[-1]
    nw, n = nw_hours(D)
    return {"nw_h": nw, "nw_n": n, "t0": round(T[a], 1), "t1": round(T[b], 1), "tmin": round(min(T[i] for i in ok), 1),
            "tmax": round(max(T[i] for i in ok), 1), "d0": round(D[a]), "s0": round(S[a]),
            "d1": round(D[b]), "s1": round(S[b]),
            "hourly": {"t": [T[i] for i in ok], "s": [S[i] for i in ok], "d": [D[i] for i in ok]}}


def compass(deg):
    return COMPASS[round(deg / 22.5) % 16]


def main():
    root, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    cases = case_rows(root)
    result, ecmwf_model, cmp_pool = {}, {}, []
    for cid, c in cases.items():
        start, end = c["dates"][0], c["dates"][-1] + dt.timedelta(days=1)
        model, d = None, None
        if start >= GFS_FROM:
            model, d = "gfs_seamless", fetch(c["site"], start, end, "gfs_seamless")
        if d is None and start >= dt.date(2021, 3, 23):  # Dec 13 run: no 700 hPa archive before 2021 in any model
            for m in ECMWF:
                d = fetch(c["site"], start, end, m)
                if d:
                    model = m
                    break
        print(f"{cid}: {c['site']} {start}–{end} → {model if d else 'no data'}")
        result[cid] = {"site": c["site"], "model": model if d else None,
                       "grid": [d.get("latitude"), d.get("longitude"), d.get("elevation")] if d else None,
                       "days": {}}
        for day in c["dates"]:
            s = day_summary(d, day) if d else None
            result[cid]["days"][day.strftime("%m-%d")] = s
        if d and model == "gfs_seamless" and start >= dt.date(2022, 11, 8):
            cmp_pool.append((cid, c, d))

    # Check 1: GFS vs ECMWF IFS on up to 12 case dates, spread across the pool
    pick = cmp_pool[:: max(1, len(cmp_pool) // 12)][:12]
    rows1, dT, dS = [], [], []
    for cid, c, dg in pick:
        day = c["dates"][0]
        de, me = None, None
        for m in ECMWF:
            de = fetch(c["site"], day, day + dt.timedelta(days=1), m)
            if de:
                me = m
                break
        g, e = day_summary(dg, day), (day_summary(de, day) if de else None)
        if not g or not e:
            rows1.append(f"| {cid} | {day} | {c['site']} | – | no ECMWF data |")
            continue
        n = min(len(g["hourly"]["t"]), len(e["hourly"]["t"]))
        at = sum(abs(g["hourly"]["t"][i] - e["hourly"]["t"][i]) for i in range(n)) / n
        aS = sum(abs(g["hourly"]["s"][i] - e["hourly"]["s"][i]) for i in range(n)) / n
        aD = sum(min(abs(g["hourly"]["d"][i] - e["hourly"]["d"][i]), 360 - abs(g["hourly"]["d"][i] - e["hourly"]["d"][i]))
                 for i in range(n)) / n
        dT.append(at)
        dS.append(aS)
        rows1.append(f"| {cid} | {day} | {c['site']} | {me} | {at:.1f} °C | {aS:.1f} kt | {aD:.0f}° | "
                     f"GFS {g['t0']}→{g['t1']} / IFS {e['t0']}→{e['t1']} |")
    p1 = bool(dT) and sum(dT) / len(dT) <= 2 and sum(dS) / len(dS) <= 5

    # Check 2: archive vs the case texts' own 700 mb numbers
    rows2, hits, tried = [], 0, 0
    for cid, day, lo, hi, note in QUOTED:
        s = result.get(cid, {}).get("days", {}).get(day)
        if not s:
            rows2.append(f"| {cid} | {day} | {note} | – | not available |")
            continue
        tried += 1
        ok = lo >= s["tmin"] - 2 and hi <= s["tmax"] + 2
        hits += ok
        rows2.append(f"| {cid} | {day} | {note} | {s['tmin']} to {s['tmax']} °C ({result[cid]['model']}) | "
                     f"{'agrees' if ok else '**disagrees**'} |")
    p2 = tried > 0 and hits >= 0.8 * tried

    cov = sum(1 for r in result.values() if r["model"])
    lines = ["# Archived 700 mb data: checks before it goes into the index", "",
             f"Cases with data: {cov} of {len(result)}. Models used: "
             + ", ".join(sorted({r['model'] for r in result.values() if r['model']})) + ".", "",
             f"## 1. GFS vs ECMWF IFS ({'PASS' if p1 else 'FAIL'}: mean |ΔT| "
             f"{(sum(dT) / len(dT)) if dT else float('nan'):.1f} °C, mean |Δwind| "
             f"{(sum(dS) / len(dS)) if dS else float('nan'):.1f} kt; pass ≤ 2 °C and ≤ 5 kt)", "",
             "Hourly, 06 MT on each case's first phase date to 12 MT the next day.", "",
             "| Case | Day | Site | ECMWF model | mean abs ΔT | mean abs Δwind | mean abs Δdir | 00→23 MT |",
             "|---|---|---|---|---|---|---|---|", *rows1, "",
             f"## 2. Archive vs the case texts' own 700 mb numbers ({'PASS' if p2 else 'FAIL'}: "
             f"{hits} of {tried} agree within ±2 °C of the window's range; pass ≥ 80%)", "",
             "The case numbers are mostly forecasts quoted by NWS or forecasters, not observations.", "",
             "| Case | Day | Case text says | Archive window min–max | Result |", "|---|---|---|---|---|", *rows2, ""]
    open(os.path.join(out, "CHECK.md"), "w").write("\n".join(lines))
    for r in result.values():
        for s in r["days"].values():
            if s:
                s.pop("hourly", None)
                s["cell"] = (f"{s['t0'] + 0:.0f}→{s['t1']:.0f} °C (min {s['tmin']:.0f}), {compass(s['d0'])} {s['s0']}→"
                             f"{compass(s['d1'])} {s['s1']} kt")
    json.dump({"source": "Open-Meteo Historical Forecast API (archived model first hours, not observations)",
               "built": dt.datetime.utcnow().isoformat(timespec="minutes") + "Z",
               "checks": {"gfs_vs_ifs": p1, "case_text": p2}, "cases": result},
              open(os.path.join(out, "archive700.json"), "w"), indent=1)
    print(open(os.path.join(out, "CHECK.md")).read())


if __name__ == "__main__":
    main()
