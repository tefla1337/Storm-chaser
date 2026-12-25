#!/usr/bin/env python3
"""Past GEFSv12 reforecasts at Alta: the day-ahead water and the run's own 700 mb wind and temperature (research/PLAN.md section 26). One-off.

Usage:
    alta_low_flow_fetch.py <out.csv> [--minutes M] [--days N] [--workers W]

NOAA's public bucket noaa-gefs-retrospective, control member, 00z run, one model version for every winter. Each day: four 6 h water totals (hours
12 to 36, 0.25 degrees) and u, v and temperature at 700 mb at hours 12, 18, 24, 30 and 36 (0.5 degrees), read by byte range and thrown away:
about 4.4 MB a day, 10 GB in all. Resumable: a day already in the file is skipped, so run it again until one is left (NOAA has no v wind file for Feb 6 2006). It stops itself at CAP_GB.
It never opens the stake. Needs numpy, pygrib and requests.

One row a run: day (the run's date), p12 to p30 (mm over the 6 h that start there, the four grid points around the stake, weighted by distance, as
pipeline/ens_archive.py reads GEFS), n12 to n30 (the same at the one nearest point), u, v (m/s) and t (C) at each hour, bytes read.
"""
import argparse
import csv
import datetime as dt
import json
import os
import pathlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed

HERE = pathlib.Path(__file__).resolve().parent
BASE = "https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast"
WINTERS = range(2004, 2019)              # the year a winter starts in
STARTS = (12, 18, 24, 30)                # each 6 h water total starts here
HOURS = (12, 18, 24, 30, 36)             # the 700 mb steps
FILES = {"p": "apcp_sfc", "u": "ugrd_pres_abv700mb", "v": "vgrd_pres_abv700mb", "t": "tmp_pres_abv700mb"}
FIELDS = (["day"] + [f"p{h}" for h in STARTS] + [f"n{h}" for h in STARTS] + [f"{k}{h}" for k in "uvt" for h in HOURS] + ["bytes"])
CAP_GB = 15.0
TRIES = 5
_session = None


def due():
    out = []
    for y in WINTERS:
        d = dt.date(y, 11, 15)
        while d <= dt.date(y + 1, 4, 15):
            out.append(d)
            d += dt.timedelta(days=1)
    return out


def url(day, kind):
    return f"{BASE}/{day:%Y}/{day:%Y%m%d}00/c00/Days%3A1-10/{FILES[kind]}_{day:%Y%m%d}00_c00.grib2"


def ranges(idx, kind, day):
    """{hour: (first byte, last byte)} of the messages wanted. Raises when one is missing, doubled or from another run."""
    lines = [x.split(":") for x in idx.strip().splitlines()]
    want = {f"{h}-{h + 6} hour acc fcst": h for h in STARTS} if kind == "p" else {f"{h} hour fcst": h for h in HOURS}
    var, level = {"p": ("APCP", "surface"), "u": ("UGRD", "700 mb"), "v": ("VGRD", "700 mb"), "t": ("TMP", "700 mb")}[kind]
    out = {}
    for i, x in enumerate(lines):
        if x[3] == var and x[4] == level and x[5] in want:
            if x[2] != f"d={day:%Y%m%d}00" or want[x[5]] in out or i + 1 >= len(lines):
                raise ValueError(f"{day} {kind}: index not as expected at {x[5]}")
            out[want[x[5]]] = (int(x[1]), int(lines[i + 1][1]) - 1)
    if len(out) != len(want):
        raise ValueError(f"{day} {kind}: {len(out)} of {len(want)} messages in the index")
    return out


def corners(lat, lon, lats, lons):
    """[(i, j, weight)] of the four points around (lat, lon); lats fall, lons (0 to 360) rise."""
    lon %= 360
    fi, fj = float((lats[0] - lat) / (lats[0] - lats[1])), float((lon - lons[0]) / (lons[1] - lons[0]))
    i, j = int(fi), int(fj)
    if not (0 <= i < len(lats) - 1 and 0 <= j < len(lons) - 1):
        raise ValueError("point outside the grid")
    a, b = fi - i, fj - j
    return [(i, j, (1 - a) * (1 - b)), (i, j + 1, (1 - a) * b), (i + 1, j, a * (1 - b)), (i + 1, j + 1, a * b)]


def stake():
    p = next(p for p in json.loads((HERE.parent / "research/nbm_points.json").read_text()) if p["code"] == "CLN")
    return p["lat"], p["lon"]


def _get(u, rng=None):
    global _session
    import requests
    if _session is None:
        _session = requests.Session()
        _session.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=24))
    for k in range(TRIES):
        try:
            r = _session.get(u, headers={"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {}, timeout=60)
            if r.status_code == 404:
                raise FileNotFoundError(u)
            if r.status_code == (206 if rng else 200) and (not rng or len(r.content) == rng[1] - rng[0] + 1):
                return r.content
        except requests.RequestException:
            pass
        time.sleep(2 ** k)
    raise OSError(f"gave up on {u}")


def at_point(msg, kind, hour, day):
    """(four-point value, nearest point's value), checked against the message's own labels."""
    import pygrib
    g = pygrib.fromstring(msg)
    end = hour + 6 if kind == "p" else hour
    if g.dataDate != int(f"{day:%Y%m%d}") or g.dataTime != 0 or int(g["endStep"]) != end or (kind == "p" and int(g["startStep"]) != hour):
        raise ValueError(f"{day} {kind} {hour}: the message is for another time")
    v = g.values
    nj, ni = v.shape
    step = 360 / ni
    if float(g["latitudeOfFirstGridPointInDegrees"]) != 90 or float(g["longitudeOfFirstGridPointInDegrees"]) != 0 or nj != 180 / step + 1:
        raise ValueError(f"{day} {kind}: unexpected grid")
    c = corners(*stake(), [90 - step * i for i in range(nj)], [step * j for j in range(ni)])
    i, j, _ = max(c, key=lambda x: x[2])
    return sum(w * float(v[a, b]) for a, b, w in c), float(v[i, j])


def one(day):
    n, row = 0, {"day": day.isoformat()}
    with ThreadPoolExecutor(19) as ex:
        idx = dict(zip(FILES, ex.map(lambda k: _get(url(day, k) + ".idx").decode(), FILES)))
        jobs = [(k, h, r) for k in FILES for h, r in ranges(idx[k], k, day).items()]
        msgs = list(ex.map(lambda j: _get(url(day, j[0]), j[2]), jobs))
    n = sum(map(len, idx.values())) + sum(map(len, msgs))
    for (k, h, _), m in zip(jobs, msgs):
        four, near = at_point(m, k, h, day)
        if k == "p":
            row[f"p{h}"], row[f"n{h}"] = f"{max(0.0, four):.3f}", f"{max(0.0, near):.3f}"
        else:
            row[f"{k}{h}"] = f"{four - (273.15 if k == 't' else 0):.2f}"
    row["bytes"] = n
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--minutes", type=float, default=8)
    ap.add_argument("--days", type=int, default=10 ** 6)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args(argv)
    rows = list(csv.DictReader(a.out.open())) if a.out.exists() else []
    have, used = {r["day"] for r in rows}, sum(int(r["bytes"]) for r in rows)
    todo = [d for d in due() if d.isoformat() not in have]
    batch, t0, new, bad = todo[:a.days], time.time(), 0, []
    fresh = not a.out.exists()
    with a.out.open("a", newline="") as fh, ProcessPoolExecutor(a.workers) as ex:
        w = csv.DictWriter(fh, FIELDS, lineterminator="\n")
        if fresh:
            w.writeheader()
        it, live = iter(batch), {}
        while True:
            while len(live) < a.workers * 2 and time.time() - t0 < a.minutes * 60 and used < CAP_GB * 1e9:
                d = next(it, None)
                if d is None:
                    break
                live[ex.submit(one, d)] = d
            if not live:
                break
            f = next(as_completed(live))
            d = live.pop(f)
            try:
                r = f.result()
            except (OSError, ValueError, RuntimeError) as e:
                bad.append(f"{d}: {type(e).__name__} {e}")
                continue
            w.writerow(r)
            fh.flush()
            new, used = new + 1, used + r["bytes"]
    print(f"{new} days in {time.time() - t0:.0f} s; {used / 1e9:.2f} GB so far; {len(todo) - new} days left; {len(bad)} failed")
    print("\n".join(bad[:20]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
