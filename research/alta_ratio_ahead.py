#!/usr/bin/env python3
"""Does the bend with temperature (PLAN section 24) still beat the flat 10% on forecasts 3, 6 and 9 days old? Rules: research/PLAN.md section 24, "Forecast temperatures". One-off.

Usage:
    alta_ratio_ahead.py pull WORK [THREADS]     ECMWF's single run over Alta from WeatherBench 2 -> WORK/ahead.csv: temperature and height of four levels (about 30 GB read, 1 MB kept)
    alta_ratio_ahead.py read WORK --reviewed    the one read

WORK is alta_ratio_fit.py's: its boards.csv and aside.csv give the days, the stake, and the wind of the balloons. Needs numpy and numcodecs.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.request

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent / "pipeline")]
import alta_ratio_fit as rf  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

ZARR = "https://storage.googleapis.com/weatherbench2/datasets/hres/2016-2022-0012-240x121_equiangular_with_poles_conservative.zarr"
WINTERS = (2016, 2017, 2018, 2019, 2020, 2021)
FIRST = dt.datetime(2016, 1, 1)
LEADS = {0: 0, 3: 60, 6: 144, 9: 204}     # days ahead: hours from the run to 12Z of the stake's day; the day ends 24 h later, in the same stored block of 48 h
LEVEL = {700: 9, 600: 8, 500: 7, 400: 6}  # place among the file's 13
H = dt.timedelta(hours=1)


def day(start):
    """The stake's day, by its 12Z, of a board that starts at 4 am or 4 pm MST."""
    return (start - (12 * H if start.hour == 16 else 0 * H)).replace(hour=12)


def block(job):
    """(day, days ahead) -> its rows: hour of the stake's day (0, 12, 24), then C and m of each level over Alta."""
    from numcodecs import get_codec
    noon, ahead = job
    run = noon - LEADS[ahead] * H
    i, k = int((run - FIRST) / H) // 12, LEADS[ahead] // 48
    got = []
    for v, unit in (("temperature", lambda x: x - 273.15), ("geopotential", lambda x: x / 9.80665)):
        for left in (3, 2, 1, 0):
            try:
                with urllib.request.urlopen(f"{ZARR}/{v}/{i}.{k}.0.0.0", timeout=60) as r:
                    raw = r.read()
                break
            except OSError:
                if not left:
                    raise
                time.sleep(3)
        x = np.frombuffer(get_codec({"id": "blosc"}).decode(raw), "<f4").reshape(8, 13, 240, 121)
        lon, lat = (am.SITES["CLN"]["lon"] % 360) / 1.5, (am.SITES["CLN"]["lat"] + 90) / 1.5
        a, b = int(lon), int(lat)
        p, q = lon - a, lat - b
        got.append(unit((1 - p) * (1 - q) * x[:, :, a, b] + p * (1 - q) * x[:, :, a + 1, b] + (1 - p) * q * x[:, :, a, b + 1] + p * q * x[:, :, a + 1, b + 1]))
    s = (LEADS[ahead] - 48 * k) // 6
    return [[f"{noon:%Y-%m-%d}", ahead, h, *(round(float(g[s + h // 6, lv]), 2) for g in got for lv in LEVEL.values())] for h in (0, 12, 24)]


def boards(work):
    """Both tables of boards, the six winters the archive covers, in order."""
    a, b = rf.load(work / "boards.csv"), rf.load(work / "aside.csv")
    out = {k: np.concatenate([a[k], b[k]]) for k in ("start", "winter", "snow", "water", "t400", "w400", "w2400")}
    keep = np.isin(out["winter"], WINTERS)
    order = np.argsort(out["start"][keep])
    out = {k: v[keep][order] for k, v in out.items()}
    out["storm"] = np.cumsum([0] + [(y - x) > rf.GAP * H for x, y in zip(out["start"], out["start"][1:])])
    return out


def pull(work, threads=12):
    jobs = [(d, a) for d in sorted({day(t) for t in boards(work)["start"]}) for a in LEADS]
    f = work / "ahead.csv"
    done = set()
    if f.exists():
        with open(f) as o:
            done = {(r["day"], int(r["ahead"])) for r in csv.DictReader(o) if r["hour"] == "24"}
    jobs = [j for j in jobs if (f"{j[0]:%Y-%m-%d}", j[1]) not in done]
    print(len(jobs), "blocks to read", flush=True)
    with open(f, "a", newline="") as o, cf.ThreadPoolExecutor(threads) as pool:
        w = csv.writer(o, lineterminator="\n")
        if not done:
            w.writerow(["day", "ahead", "hour", *(f"t{p}" for p in LEVEL), *(f"z{p}" for p in LEVEL)])
        for rows in pool.map(block, jobs):
            w.writerows(rows)
            o.flush()


def crest(work, b):
    """{days ahead: (C 400 m, C 2,400 m above the stake) for each board}: the average of its two ends, nan where the archive has a gap."""
    col, ground = {}, am.STAKE["CLN"] * .3048
    with open(work / "ahead.csv") as o:
        for r in csv.DictReader(o):
            t, z = (np.array([float(r[f"{v}{p}"]) for p in LEVEL]) for v in "tz")
            col[r["day"], int(r["ahead"]), int(r["hour"])] = [np.interp(ground + up, z, t) for up in (400, 2400)]
    out = {}
    for a in LEADS:
        ends = [[col.get((f"{day(t):%Y-%m-%d}", a, h), [np.nan] * 2) for h in ((0, 12) if t.hour == 4 else (12, 24))] for t in b["start"]]
        out[a] = np.array(ends).mean(1)
    return out


def made(b, t):
    """{"flat": , "bent": } inches before a level, from the stake's water, forecast temperatures and the balloons' wind."""
    u = am.UTAH
    utah = np.clip(u[0] + u[1] * (t[:, 0] + 273.15) + u[2] * (t[:, 1] + 273.15) + u[3] * b["w400"] + u[4] * b["w2400"], 2, 35)
    return {"flat": b["water"] * utah, "bent": b["water"] * np.clip(utah * ar.bend("CLN", t[:, 0]), 2, 35)}


def compare(b, temps):
    """[(days ahead, gain and its range, average misses, all made snow over the stake's, winters closer)]. Each form's one level comes from day 0 of the other winters."""
    ok = ~np.isnan(np.stack([temps[a] for a in LEADS])).any((0, 2))
    b, temps = {k: v[ok] for k, v in b.items()}, {a: t[ok] for a, t in temps.items()}
    start, out = made(b, temps[0]), []
    level = {k: np.array([b["snow"][b["winter"] != y].sum() / v[b["winter"] != y].sum() for y in b["winter"]]) for k, v in start.items()}
    for a, t in temps.items():
        m = {k: v * level[k] for k, v in made(b, t).items()}
        s = {k: rf.by_storm(b, v) for k, v in m.items()}
        out.append({"ahead": a, "gain": rf.gain(s["bent"], s["flat"]), "miss": {k: rf.miss(v).mean() for k, v in s.items()}, "all": {k: v.sum() / b["snow"].sum() for k, v in m.items()},
                    "off": np.sqrt(np.average((t[:, 0] - b["t400"]) ** 2, weights=b["water"])), "lean": np.average(t[:, 0] - b["t400"], weights=b["water"]), "storms": len(s["flat"])})
    return out


def word(g):
    return "BETTER" if g[1] > 0 else "WORSE" if g[5] < 0 else "NO DIFFERENCE SHOWN"


def outcome(rows):
    """PLAN section 24's three outcomes from compare()'s rows."""
    by = {r["ahead"]: r for r in rows}
    if word(by[3]["gain"]) != "BETTER":
        return "WITHDRAWN: the flat 10% stays"
    good = [by[a]["miss"]["bent"] <= by[a]["miss"]["flat"] for a in (6, 9)]
    return "STANDS" if all(good) else f"FADE: the bend out to day {6 if good[0] else 3}, the flat 0.90 after it"


def read(work):
    b = boards(work)
    with open(work / "ahead.csv") as o:
        got = {(r["day"], int(r["ahead"]), int(r["hour"])) for r in csv.DictReader(o)}
    if short := {(f"{day(t):%Y-%m-%d}", a, h) for t in b["start"] for a in LEADS for h in (0, 12, 24)} - got:
        sys.exit(f"ahead.csv is not whole: {len(short)} rows missing; run pull again")
    temps = crest(work, b)
    lost = np.isnan(np.stack(list(temps.values()))).any((0, 2)).sum()
    print(f"{len(b['snow'])} boards, winters {WINTERS[0]}-17 to {WINTERS[-1]}-22; {lost} left out for gaps in the archive")
    rows = compare(b, temps)
    print(outcome(rows))
    for r in rows:
        g = r["gain"]
        print(f"{r['ahead']} days: {word(g)}. {r['storms']} storms, average miss flat {r['miss']['flat']:.2f}\", bent {r['miss']['bent']:.2f}\"; gain {g[0]:+.1%} (90% {g[1]:+.1%} to {g[5]:+.1%}), {g[4]} of {len(WINTERS)} winters closer; "
              f"all snow over the stake's: flat {r['all']['flat']:.2f}, bent {r['all']['bent']:.2f}; temperature off by {r['off']:.1f} C (lean {r['lean']:+.1f})")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("pull", "read"):
        sys.exit(__doc__)
    if sys.argv[1] == "pull":
        pull(pathlib.Path(sys.argv[2]), *map(int, sys.argv[3:4]))
    elif "--reviewed" in sys.argv:
        read(pathlib.Path(sys.argv[2]))
    else:
        sys.exit("the read waits for a review: PLAN section 24")
