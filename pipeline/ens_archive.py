#!/usr/bin/env python3
"""Past ECMWF and GEFS ensemble water at our gauges, from dynamical.org's archives (research/PLAN.md section 14). One-off.

Usage:
    ens_archive.py pull  <out_dir> [season ...]    writes <season>-<family>.csv.gz and coverage.md: counts, never an amount
    ens_archive.py check <out_dir>                 one run a family against NOAA's and ECMWF's own files -> source-check.md

Needs numpy, xarray, zarr and icechunk (`check` also eccodes); not used by any scheduled run or by the scorer.
Both archives: 00z runs, every member, 0.25 degrees, CC BY 4.0. Values are the mean rate since the previous step.

Output rows: issue date, place, window, then each member's water in inches over the window ("" where any step is blank).
Window a-b covers the gauge's own days D+a to D+b for the 00z run of D. A SNOTEL day starts 08z, the Collins stake's 11z.
A step across a day's edge is split by hours; past 144 h GEFS is first summed to ECMWF's 6 h steps.
"""
import csv
import datetime as dt
import gzip
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
IDS = {"ecmwf": "ecmwf-ifs-ens-forecast-15-day-0-25-degree", "gefs": "noaa-gefs-forecast-35-day"}
MEMBERS = {"ecmwf": 51, "gefs": 31}
SEASONS = (2020, 2021, 2022, 2023, 2024, 2025)
WINDOWS = ((1, 2), (3, 5), (6, 8))
FINE_H = 144                       # past this ECMWF has 6 h steps only
STAKE = "CLN"                      # its day starts 11z; every SNOTEL day starts 08z
SNOTEL = ("766:UT:SNTL", "689:WY:SNTL", "825:CO:SNTL", "335:CO:SNTL", "505:CO:SNTL", "415:CO:SNTL", "542:CO:SNTL")
IN_MM = 25.4


def places():
    """{code: (lat, lon, hour UTC its day starts)}; the gauges' positions are pipeline/obs.json's, the stake's nbm_points.json's."""
    out = {}
    for p in json.loads((HERE.parent / "research/nbm_points.json").read_text()):
        if p["code"] == STAKE:
            out[STAKE] = (p["lat"], p["lon"], 11)
    for site in json.loads((HERE / "obs.json").read_text())["sites"]:
        for s in site["stations"]:
            if s["triplet"] in SNOTEL:
                out[s["triplet"]] = (s["lat"], s["lon"], 8)
    return out


def issue_days(season, window):
    """Days D whose window D+a to D+b lies in Nov 15 to Apr 15."""
    a, b = window
    d, end = dt.date(season, 11, 15) - dt.timedelta(days=a), dt.date(season + 1, 4, 15) - dt.timedelta(days=b)
    return [d + dt.timedelta(days=i) for i in range((end - d).days + 1)]


def span(window, start_z):
    a, b = window
    return 24 * a + start_z, 24 * (b + 1) + start_z


def to_steps(ends, amounts):
    """(ends, amounts) with every step past FINE_H joined into 6 h steps. amounts: step on axis 0."""
    ends = list(ends)
    keep, out, i = [], [], 0
    while i < len(ends):
        prev = ends[i - 1] if i else 0
        if ends[i] > FINE_H and ends[i] - prev == 3:
            if (ends[i] - FINE_H) % 6 != 3 or i + 1 >= len(ends) or ends[i + 1] - ends[i] != 3:
                raise ValueError(f"cannot join steps at {ends[i]} h")
            keep.append(ends[i + 1])
            out.append(amounts[i] + amounts[i + 1])
            i += 2
        else:
            keep.append(ends[i])
            out.append(amounts[i])
            i += 1
    return keep, np.array(out)


def window_total(ends, amounts, lo, hi):
    """Sum over hours lo to hi; a step that straddles an edge counts by its share of hours. Blank in, blank out."""
    if lo < 0 or hi > ends[-1]:
        raise ValueError(f"window {lo} to {hi} h is outside the run")
    total, prev = np.zeros(amounts.shape[1:]), 0
    for e, a in zip(ends, amounts):
        hours = min(hi, e) - max(lo, prev)
        if hours > 0:
            total = total + a * (hours / (e - prev))
        prev = e
    return total


def corners(lat, lon, lats, lons):
    """[(i, j, weight)] of the four grid points around (lat, lon); lats fall, lons rise."""
    fi = float((lats[0] - lat) / (lats[0] - lats[1]))
    fj = float((lon - lons[0]) / (lons[1] - lons[0]))
    i, j = int(fi), int(fj)
    if not (0 <= i < len(lats) - 1 and 0 <= j < len(lons) - 1):
        raise ValueError("point outside the grid read")
    u, v = fi - i, fj - j
    return [(i, j, (1 - u) * (1 - v)), (i, j + 1, (1 - u) * v), (i + 1, j, u * (1 - v)), (i + 1, j + 1, u * v)]


def run_totals(rates, ends, lats, lons, pts):
    """{(place, window): members' inches} of one run. rates: (step, member, lat, lon) in mm/s for the steps ending at `ends`."""
    hours = np.diff([0] + list(ends))
    out = {}
    for code, (lat, lon, z) in pts.items():
        series = sum(w * rates[:, :, i, j] for i, j, w in corners(lat, lon, lats, lons))
        e, a = to_steps(ends, series * hours[:, None] * 3600 / IN_MM)
        for w in WINDOWS:
            out[code, w] = window_total(e, a, *span(w, z))
    return out


def open_archive(family):
    return open_id(IDS[family])


def open_id(name):
    import icechunk
    import xarray as xr
    with urllib.request.urlopen(f"https://stac.dynamical.org/{name}/collection.json", timeout=60) as r:
        href = json.load(r)["assets"]["icechunk-https"]["href"]
    repo = icechunk.Repository.open(icechunk.http_storage(href))
    return xr.open_zarr(repo.readonly_session("main").store, chunks=None)["precipitation_surface"]


def box(da):
    return (da.sel(latitude=slice(44, 38.75), longitude=slice(-112, -105.25), lead_time=slice("0h", "240h"))
            .transpose("init_time", "lead_time", "ensemble_member", "latitude", "longitude"))


def read_run(b, day):
    r = b.sel(init_time=np.datetime64(day.isoformat()))
    ends = (r.lead_time.values / np.timedelta64(1, "h")).astype(int)
    v = r.values.astype(float)
    if ends[0] != 0:
        raise ValueError("no 0 h step")
    return v[1:], ends[1:].tolist()


def pull(out, seasons):
    out.mkdir(parents=True, exist_ok=True)
    pts = places()
    if len(pts) != 1 + len(SNOTEL):
        sys.exit("a gauge is missing from obs.json or nbm_points.json")
    lines = ["# Ensemble archive: coverage", "",
             "Counts only; no amount is shown. Rules: `research/PLAN.md` section 14. Script: `pipeline/ens_archive.py`.", "",
             "| Winter | Family | Runs due | Read | Not in the archive | Rows (run x place x window) | Rows with a blank member |",
             "|---|---|---|---|---|---|---|"]
    for family in IDS:
        b = box(open_archive(family))
        have = set(b.init_time.values.astype("datetime64[D]").astype(object))
        lats, lons = b.latitude.values, b.longitude.values
        for season in seasons:
            due = {w: set(issue_days(season, w)) for w in WINDOWS}
            days = sorted(set().union(*due.values()))
            todo = [d for d in days if d in have]

            def one(d):
                for tries in range(3):
                    try:
                        return d, run_totals(*read_run(b, d), lats, lons, pts)
                    except (OSError, RuntimeError):
                        if tries == 2:
                            raise
                        time.sleep(5)
            rows = blank = 0
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["issue", "place", "window"] + [f"m{i}" for i in range(MEMBERS[family])])
            with ThreadPoolExecutor(6) as ex:
                for d, tot in ex.map(one, todo):
                    for (code, win), v in tot.items():
                        if d not in due[win]:
                            continue
                        if len(v) != MEMBERS[family]:
                            sys.exit(f"{family} {d}: {len(v)} members")
                        rows += 1
                        blank += bool(np.isnan(v).any())
                        w.writerow([d, code, f"{win[0]}-{win[1]}"] + ["" if np.isnan(x) else f"{x:.4f}" for x in v])
            with open(out / f"{season}-{family}.csv.gz", "wb") as f:
                f.write(gzip.compress(buf.getvalue().encode(), mtime=0))
            lines.append(f"| {season}-{(season + 1) % 100:02d} | {family} | {len(days)} | {len(todo)} | {len(days) - len(todo)} | {rows} | {blank} |")
            print(lines[-1], flush=True)
    (out / "coverage.md").write_text("\n".join(lines) + "\n")


def _get(url, rng=None):
    req = urllib.request.Request(url, headers={"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {})
    for tries in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:      # a busy bucket
            if e.code != 503 or tries == 5:
                raise
            time.sleep(2 ** tries)


def _grid(msg):
    """(field on 0.25 degrees as [lat falling, lon -180 rising]) of one GRIB message."""
    import eccodes as ec
    h = ec.codes_new_from_message(msg)
    ni, nj, west = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj"), ec.codes_get(h, "longitudeOfFirstGridPointInDegrees")
    v = ec.codes_get_values(h).reshape(nj, ni)
    ec.codes_release(h)
    return v if west in (180, -180) else np.roll(v, ni // 2, axis=1)


def gefs_file(day, member, lead):
    name = "gec00" if member == 0 else f"gep{member:02d}"
    u = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{day:%Y%m%d}/00/atmos/pgrb2sp25/{name}.t00z.pgrb2s.0p25.f{lead:03d}"
    idx = _get(u + ".idx").decode().splitlines()
    k = next(i for i, x in enumerate(idx) if ":APCP:" in x)
    start = int(idx[k].split(":")[1])
    end = int(idx[k + 1].split(":")[1]) - 1 if k + 1 < len(idx) else ""
    return _grid(_get(u, (start, end)))


def ecmwf_file(day, member, lead):
    u = f"https://storage.googleapis.com/ecmwf-open-data/{day:%Y%m%d}/00z/ifs/0p25/enfo/{day:%Y%m%d}000000-{lead}h-enfo-ef"
    for line in _get(u + ".index").decode().splitlines():
        r = json.loads(line)
        if r["param"] == "tp" and int(r.get("number", 0)) == member:
            return _grid(_get(u + ".grib2", (r["_offset"], r["_offset"] + r["_length"] - 1))) * 1000   # m to mm
    raise ValueError("tp not in the index")


def check(out):
    """Water over f024 to f030 (GEFS: one 6 h total) and over 0 to 30 h (ECMWF: a running total), member by member."""
    lines = ["# The archive against the original files", "",
             "Every grid point of our box (38.75 to 44 N, 112 to 105.25 W). Differences in mm of water; no forecast amount is shown.", "",
             "| Family | Run | Member | Hours | Points | Largest difference | Mean difference |", "|---|---|---|---|---|---|---|"]
    for family, days in (("gefs", (dt.date(2021, 1, 27), dt.date(2025, 2, 13))), ("ecmwf", (dt.date(2024, 3, 10), dt.date(2025, 2, 13)))):
        b = box(open_archive(family))
        i0, j0 = round((90 - float(b.latitude[0])) / 0.25), round((float(b.longitude[0]) + 180) / 0.25)
        ni, nj = b.sizes["latitude"], b.sizes["longitude"]
        for day in days:
            rates, ends = read_run(b, day)
            hours = np.diff([0] + ends)
            for m in (0, 7, 30):
                lo, hi, field = (24, 30, gefs_file(day, m, 30)) if family == "gefs" else (0, 30, ecmwf_file(day, m, 30))
                pick = [k for k, e in enumerate(ends) if lo < e <= hi]
                mine = sum(rates[k, m] * hours[k] * 3600 for k in pick)
                diff = mine - field[i0:i0 + ni, j0:j0 + nj]
                lines.append(f"| {family} | {day} 00z | {m} | {lo} to {hi} | {diff.size} | {np.abs(diff).max():.3f} | {diff.mean():+.4f} |")
                print(lines[-1], flush=True)
    lines += ["", "The March 2024 run stands for the ones built from ECMWF's MARS archive (all before April 2024). Older ones have no open 0.25 degree copy to compare with."]
    (out / "source-check.md").write_text("\n".join(lines) + "\n")


def main(argv):
    if len(argv) < 2 or argv[0] not in ("pull", "check"):
        sys.exit(__doc__)
    out = pathlib.Path(argv[1])
    if argv[0] == "pull":
        pull(out, [int(s) for s in argv[2:]] or SEASONS)
    else:
        out.mkdir(parents=True, exist_ok=True)
        check(out)


if __name__ == "__main__":
    main(sys.argv[1:])
