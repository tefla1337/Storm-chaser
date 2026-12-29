#!/usr/bin/env python3
"""Would a 4 am alarm have caught the big Colorado mornings nobody had called? Rules: research/PLAN.md section 81.

  surprise_alarm.py DIR pull                 fills DIR from NOAA (HRRR, radar) and AWDB (gauges); needs pygrib. Forecasts and readings only, no report is opened
  surprise_alarm.py DIR counts               mornings, gaps and how many were uncalled; no report is opened
  surprise_alarm.py DIR score --reviewed     the reading; refuses without the flag
DIR holds, from the research-data branch: hrrr/<winter>.csv, hrrr/<winter>-18z.csv, blend/asnow1h/{00z,12z,18z}/<winter>.csv, stakes/resort_days_6in.csv.
Snow in inches, gauge and radar water in inches. Every threshold is in RULES and BAR, copied from section 81 and never fitted.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import http.client
import json
import pathlib
import sys
import tempfile
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import report_hours as rh  # noqa: E402

MT, UTC, H = ZoneInfo("America/Denver"), dt.timezone.utc, dt.timedelta(hours=1)
WINTERS = ("2022-23", "2023-24", "2024-25", "2025-26")
SITES = {"Winter Park": "R-WINTERPARK", "Copper Mountain": "R-COPPER", "Arapahoe Basin": "R-ABASIN", "Steamboat": "R-STEAMBOAT", "Aspen Snowmass": "R-SNOWMASS"}
BAR = dict.fromkeys(SITES, 6.0) | {"Aspen Snowmass": 10.0}
# name: (share of BAR the runs must reach or None, gauge water or None, radar water or None, "and" / "or" between the two waters)
RULES = {"1 runs alone": (1, None, None, "and"), "2 runs, gauges agree": (1, 0.25, None, "and"), "3 runs, radar agrees": (1, None, 0.10, "and"),
         "4 lower runs, gauges strong": (2 / 3, 0.35, None, "and"), "5 lower runs, gauges or radar strong": (2 / 3, 0.35, 0.35, "or"),
         "6 gauges alone": (None, 0.45, None, "and")}
SHARE_RIGHT, SHARE_CAUGHT, FALSE_A_WINTER = 0.5, 1 / 3, 4
HRRR = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{t:%Y%m%d}/conus/hrrr.t{t:%H}z.wrfsfcf{f:02d}.grib2"
RADAR = "https://noaa-mrms-pds.s3.amazonaws.com/CONUS/RadarOnly_QPE_12H_00.00/{t:%Y%m%d}/MRMS_RadarOnly_QPE_12H_00.00_{t:%Y%m%d-%H}0000.grib2.gz"
IN = 1 / 25.4


def mornings():
    """(winter, morning, end of its report in UTC): 5 am Mountain wall clock."""
    for w in WINTERS:
        y = int(w[:4])
        d = dt.date(y, 11, 20)
        while d <= dt.date(y + 1, 4, 15):
            yield w, d, dt.datetime.combine(d, dt.time(5), MT).astimezone(UTC)
            d += dt.timedelta(days=1)


def get(url, rng=None):
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={rng}"} if rng else {}), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 ** n)
        except (OSError, http.client.HTTPException):                               # a cut transfer
            time.sleep(2 ** n)
    raise OSError(url)


GRID = {}                                                                          # a grid's coordinates take longer to work out than its values


def grib(b):
    import pygrib
    with tempfile.NamedTemporaryFile() as f:
        f.write(b)
        f.flush()
        g = pygrib.open(f.name)
        m = g.read(1)[0]
        v = m.values
        k = (v.shape, m.latitudeOfFirstGridPointInDegrees, m.longitudeOfFirstGridPointInDegrees)
        if k not in GRID:
            la, lo = m.latlons()
            GRID[k] = la.astype("f4"), np.where(lo > 180, lo - 360, lo).astype("f4")
        lat, lon = GRID[k]
        g.close()
    return v, lat, lon


POINTS = {p["code"]: (p["lat"], p["lon"]) for p in json.loads((pathlib.Path(__file__).parent / "hrrr_points.json").read_text())["points"]}


def cells(b):
    """{site: snow inches at the nearest cell} of one HRRR total."""
    v, lat, lon = grib(b)
    out = {}
    for s, c in SITES.items():
        la, lo = POINTS[c]
        i = np.unravel_index(np.argmin((lat - la) ** 2 + ((lon - lo) * np.cos(np.radians(la))) ** 2), lat.shape)
        out[s] = float(np.ma.filled(v, np.nan)[i]) * 1000 * IN
    return out


def boxes(b):
    """{site: water inches, the highest pixel within 0.03 degrees}; None where the radar has no coverage."""
    v, lat, lon = grib(gzip.decompress(b))
    v = np.ma.filled(v, -3)
    out = {}
    for s, c in SITES.items():
        la, lo = POINTS[c]
        i, j = np.argmin(abs(lat[:, 0] - la)), np.argmin(abs(lon[0] - lo))
        x = v[i - 3:i + 4, j - 3:j + 4]
        out[s] = float(x[x >= 0].max()) * IN if (x >= 0).any() else None
    return out


def one_hrrr(t, f):
    idx = get(HRRR.format(t=t, f=f) + ".idx")
    if idx is None:
        return None
    L = [x.split(":") for x in idx.decode().splitlines()]
    k = [i for i, x in enumerate(L) if x[3] == "ASNOW" and x[5].startswith(f"0-{f} hour")]
    if len(k) != 1:
        return None
    end = int(L[k[0] + 1][1]) - 1 if k[0] + 1 < len(L) else ""
    return cells(get(HRRR.format(t=t, f=f), f"{L[k[0]][1]}-{end}"))


def job(x):
    kind, t, f = x
    if kind == "hrrr":
        return x, one_hrrr(t, f)
    b = get(RADAR.format(t=t))
    return x, boxes(b) if b else None


def pull(root):
    p = root / "pulled.jsonl"
    done = {tuple(json.loads(x)[0]) for x in p.read_text().splitlines()} if p.exists() else set()
    want = []
    for _, _, end in mornings():
        run = end - 4 * H
        want += [("hrrr", run, 4), ("radar", end - 3 * H, 0)] + ([("hrrr", run.replace(hour=0), run.hour)] if run.hour != 8 else [])
    want = [x for x in want if (x[0], f"{x[1]:%Y%m%d%H}", x[2]) not in done]
    with cf.ProcessPoolExecutor(6) as ex, p.open("a") as out:
        for (k, t, f), got in ex.map(job, want, chunksize=2):
            out.write(json.dumps([[k, f"{t:%Y%m%d%H}", f], got]) + "\n")
            out.flush()
    (root / "gauges").mkdir(exist_ok=True)
    for s in SITES:
        for g in rh.SITES[s][0]:
            rh.series(root / "gauges", g, "CO")


def load(root):
    """{(winter, morning): {site: dict of the evening's number, the 4 am runs' number, gauge water, radar water; None where a part is missing}}"""
    got = {tuple(k): v for k, v in map(json.loads, (root / "pulled.jsonl").read_text().splitlines())}
    hr, nb = {}, {}
    code = {v: k for k, v in SITES.items()}
    for w in WINTERS:
        for f in (f"{w}.csv", f"{w}-18z.csv"):
            for r in csv.DictReader((root / "hrrr" / f).open()):
                if r["point"] in code and r["asnow_mm"]:
                    hr[r["run_utc"], int(r["lead_h"]), code[r["point"]]] = float(r["asnow_mm"]) * IN
        for z in ("00z", "12z", "18z"):
            for r in csv.DictReader((root / "blend/asnow1h" / z / f"{w}.csv").open()):
                if r["site"] in code and r["period_h"] == "1" and r["asnow"]:
                    nb[f"{r['run_date'].replace('-', '')}{z[:2]}", int(r["lead_end_h"]), code[r["site"]]] = float(r["asnow"]) / 0.0254
    gauge = {s: [rh.series(root / "gauges", g, "CO") for g in rh.SITES[s][0]] for s in SITES}

    def total(*x):
        return None if any(v is None for v in x) else sum(x)

    def nbm(t, a, b, s):
        return total(*(nb.get((f"{t:%Y%m%d%H}", k, s)) for k in range(a, b + 1)))

    out = {}
    for w, d, end in mornings():
        run, start = end - 4 * H, end - 24 * H
        mid = run.replace(hour=0)                                                   # 00z of the report's own date
        noon, eve = mid - 12 * H, mid - 6 * H                                       # the 12z and 18z runs of the day before
        n = int((end - mid) / H)                                                    # 12 in standard time, 11 in daylight time
        out[w, d] = row = {}
        for s in SITES:
            morning = nbm(noon, 1, 6, s)                                            # 12z to 18z; the hour before 12z in daylight time is in no run used here
            e_h, e_n = hr.get((f"{eve:%Y%m%d%H}", 6 + n, s)), nbm(eve, 1, 6 + n, s)
            evening = total(morning, None if e_h is None or e_n is None else (e_h + e_n) / 2)
            day = total(morning, nbm(eve, 1, 6, s))
            down = hr.get((f"{mid:%Y%m%d%H}", 8, s)) if n == 12 else (got.get(("hrrr", f"{mid:%Y%m%d%H}", run.hour)) or {}).get(s)
            left = (got.get(("hrrr", f"{run:%Y%m%d%H}", 4)) or {}).get(s)
            h, n00 = total(down, left), nbm(mid, 1, n, s)
            runs = total(day, None if h is None or n00 is None else (h + n00) / 2)
            fell = [g[end - 3 * H] - g[start] for g in gauge[s] if end - 3 * H in g and start in g]
            row[s] = {"evening": evening, "runs": runs, "gauge": round(float(np.mean(fell)), 4) if fell else None,
                      "radar": (got.get(("radar", f"{end - 3 * H:%Y%m%d%H}", 0)) or {}).get(s)}
    return out


def uncalled(row):
    """True where the evening's number is under the bar at every mountain; None where one is missing."""
    return None if any(x["evening"] is None for x in row.values()) else all(x["evening"] < BAR[s] for s, x in row.items())


def rings(rule, row):
    """Mountains the rule wakes him for. A reading that is missing never confirms."""
    share, g, r, how = RULES[rule]
    out = []
    for s, x in row.items():
        a = share is None or (x["runs"] is not None and x["runs"] >= share * BAR[s])
        k = BAR[s] / 6                                                              # Snowmass's bar is 10", so its waters are higher too
        waters = [x[n] is not None and x[n] >= lim * k for n, lim in (("gauge", g), ("radar", r)) if lim is not None]
        if a and (not waters or (all(waters) if how == "and" else any(waters))):
            out.append(s)
    return out


def tally(data, truth, rule, winters=WINTERS):
    c = collections.Counter()
    for (w, d), row in data.items():
        if w not in winters or not uncalled(row):
            continue
        big, woke = {s for s in SITES if truth.get((s, d), 0) >= BAR[s]}, rings(rule, row)
        c["surprises"] += bool(big)
        c["wakes"] += bool(woke)
        c["right"] += bool(big and woke)
        c["same"] += bool(big & set(woke))
        c["surprises I-70, Steamboat"] += bool(big - {"Aspen Snowmass"})
    return c


def good(c, years):
    return bool(c["wakes"]) and c["right"] / c["wakes"] >= SHARE_RIGHT and c["right"] >= SHARE_CAUGHT * c["surprises"] and (c["wakes"] - c["right"]) / years <= FALSE_A_WINTER


def best(data, truth, winters):
    T = {r: tally(data, truth, r, winters) for r in RULES}
    ok = [r for r in RULES if good(T[r], len(winters))]
    return max(ok, key=lambda r: (T[r]["right"], -T[r]["wakes"]), default=None)


def main():
    root, what = pathlib.Path(sys.argv[1]), sys.argv[2]
    if what == "pull":
        return pull(root)
    data = load(root)
    if what == "counts":
        for w in WINTERS:
            rows = [r for (x, _), r in data.items() if x == w]
            u = [uncalled(r) for r in rows]
            gaps = {k: sum(x[k] is None for r in rows for x in r.values()) for k in ("evening", "runs", "gauge", "radar")}
            print(w, "mornings", len(rows), "| uncalled", u.count(True), "| called", u.count(False), "| no evening number", u.count(None), "| mountain-mornings missing", gaps)
        return
    if what != "score" or "--reviewed" not in sys.argv:
        sys.exit("score needs --reviewed")
    truth = {(r["resort"], dt.date.fromisoformat(r["date"])): float(r["reported_snow_in"]) for r in csv.DictReader((root / "stakes/resort_days_6in.csv").open())}
    n = tally(data, truth, "1 runs alone")["surprises"]
    if n < 12:
        return print("too few:", n, "surprises")
    for rule in RULES:
        t = tally(data, truth, rule)
        print(f"{rule}: {t['wakes']} wake-ups, {t['right']} right ({t['same']} for the right mountain), {t['wakes'] - t['right']} for nothing, "
              f"of {t['surprises']} surprises; {'MEETS' if good(t, len(WINTERS)) else 'does not meet'} the bar")
        for w in WINTERS:
            t = tally(data, truth, rule, (w,))
            print(f"   {w}: {t['wakes']} wake-ups, {t['right']} right, {t['surprises']} surprises")
    print("picked on all four:", best(data, truth, WINTERS))
    held = collections.Counter()
    for w in WINTERS:
        r = best(data, truth, tuple(x for x in WINTERS if x != w))
        t = tally(data, truth, r, (w,)) if r else tally(data, truth, "1 runs alone", (w,))
        held["wakes"] += t["wakes"] if r else 0
        held["right"] += t["right"] if r else 0
        held["surprises"] += t["surprises"]
        print(f"left out {w}: picked {r}")
    print("each winter by the rule picked without it:", dict(held), "MEETS" if good(held, len(WINTERS)) else "does not meet", "the bar")
    print("surprises by mountain:", dict(collections.Counter(s for (w, d), row in data.items() if uncalled(row) for s in SITES if truth.get((s, d), 0) >= BAR[s])))


if __name__ == "__main__":
    main()
