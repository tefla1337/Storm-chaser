#!/usr/bin/env python3
"""Past ECMWF single runs' hourly water at our gauges, from Open-Meteo's Single Runs API (research/PLAN.md section 32). One-off.

Usage:
    run_archive.py pull     <out_dir> [season ...]   writes <season>-hres.csv.gz; run it again to fill what is missing
    run_archive.py coverage <out_dir>                 writes coverage.md: counts, never an amount
    run_archive.py check    <out_dir>                 five runs against ECMWF's own files -> source-check.md; no gauge is read

Only `check` needs more than the standard library (numpy, pygrib). Not used by any scheduled run. Every 00, 06, 12 and 18z run, 9 km grid, nearest grid point, CC BY 4.0.
00z and 12z runs are kept to hour 264, 06z and 18z runs to hour 144, where ECMWF stops them.
The free service allows 10,000 calls a day and counts each place as one: two winters are 7,344.

Output rows: run start (YYYY-MM-DDTHH), place, then the water of each hour after the start, mm ("" where blank).
"""
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from ens_archive import places

API = "https://single-runs-api.open-meteo.com/v1/forecast"
SEASONS = (2024, 2025)
GAUGES = ("CLN", "689:WY:SNTL", "825:CO:SNTL", "335:CO:SNTL", "505:CO:SNTL", "415:CO:SNTL")
HOURS = {0: 264, 6: 144, 12: 264, 18: 144}
WORKERS, SAVE_EVERY = 12, 96

# The runs `check` reads: where each start hour falls, and ECMWF's own file. The last is after ECMWF's 0.1 degree files began, so its
# amounts can be held to the 9 km ones; the 0.25 degree files are coarser and are held to timing. A dry run gives way to the next day's.
FILES = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/{grid}/{stream}/{d:%Y%m%d%H}0000-{h}h-{stream}-fc{end}"
CHECKED = ((dt.datetime(2025, 1, 15, 0), "0p25", "oper", ""), (dt.datetime(2025, 3, 5, 18), "0p25", "scda", ""),
           (dt.datetime(2026, 1, 6, 12), "0p25", "oper", ""), (dt.datetime(2026, 2, 10, 6), "0p25", "scda", ""),
           (dt.datetime(2026, 12, 14, 6), "0p1", "oper", "-sfc"))
SHIFTS, DRY_MM, AMOUNT_OFF, LIKE = (-3, -1, 0, 1, 3), 25.4, 0.10, 0.90


def runs(season):
    """Every run section 32 uses: from the oldest that the first issue time (00z Nov 14) looks back to, to 18z on Apr 14."""
    t, end = dt.datetime(season, 11, 13), dt.datetime(season + 1, 4, 14, 18)
    while t <= end:
        yield t
        t += dt.timedelta(hours=6)


def parse(answer, run, n_places):
    """{place index: [mm by hour after the start]}, refusing an answer whose clock is not this run's."""
    answer = answer if isinstance(answer, list) else [answer]
    if len(answer) != n_places:
        raise ValueError(f"{len(answer)} places, wanted {n_places}")
    out = {}
    for i, a in enumerate(answer):
        got = dict(zip(a["hourly"]["time"], a["hourly"]["precipitation"]))
        if a.get("utc_offset_seconds") != 0 or a["hourly_units"]["precipitation"] != "mm":
            raise ValueError("wrong clock or unit")
        # a stamp's value is the hour ending then; a real single run has nothing at its own start
        if got.get(run.strftime("%Y-%m-%dT%H:%M")) is not None:
            raise ValueError("a value at the run's own start: not a single run")
        v = [got.get((run + dt.timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M")) for h in range(1, HOURS[run.hour] + 1)]
        if v[0] is None and any(x is not None for x in got.values()):
            raise ValueError("no first hour: another run's clock")
        out[i] = v
    return out


def fetch(run, pts):
    q = {"latitude": ",".join(str(p[0]) for p in pts), "longitude": ",".join(str(p[1]) for p in pts),
         "hourly": "precipitation", "models": "ecmwf_ifs", "cell_selection": "nearest", "precipitation_unit": "mm",
         "timezone": "GMT", "run": run.strftime("%Y-%m-%dT%H:%M"), "forecast_days": HOURS[run.hour] // 24 + 1}
    url = API + "?" + urllib.parse.urlencode(q, safe=",:")
    for wait in (5, 20, 60, None):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return parse(json.load(r), run, len(pts))
        except urllib.error.HTTPError as e:
            if e.code == 400 and b"not available" in e.read():
                return None
            if wait is None:
                raise
        except (OSError, ValueError):
            if wait is None:
                raise
        time.sleep(wait)


def read(path):
    """{(run stamp, place): [value or None]}"""
    if not path.exists():
        return {}
    with gzip.open(path, "rt") as f:
        return {(r[0], r[1]): [float(v) if v else None for v in r[2:]] for r in csv.reader(f)}


def write(path, rows):
    part = path.with_suffix(".part")
    with gzip.open(part, "wt", newline="") as f:
        w = csv.writer(f)
        for (run, place), v in sorted(rows.items()):
            w.writerow([run, place] + ["" if a is None else f"{a:g}" for a in v])
    part.replace(path)


def pull(out, seasons):
    out.mkdir(parents=True, exist_ok=True)
    pts = places()
    pts = [(c, pts[c]) for c in GAUGES]
    for s in seasons:
        path = out / f"{s}-hres.csv.gz"
        rows = read(path)
        todo = [r for r in runs(s) if (r.strftime("%Y-%m-%dT%H"), GAUGES[0]) not in rows]
        for lo in range(0, len(todo), SAVE_EVERY):
            part = todo[lo:lo + SAVE_EVERY]
            with ThreadPoolExecutor(WORKERS) as ex:
                for run, got in zip(part, ex.map(lambda r: fetch(r, [p for _, p in pts]), part)):
                    for i, v in (got or {}).items():
                        rows[run.strftime("%Y-%m-%dT%H"), pts[i][0]] = v
            write(path, rows)
            print(s, min(lo + SAVE_EVERY, len(todo)), "of", len(todo), flush=True)


def coverage(out):
    L = ["# Past ECMWF single runs: what came back", "", "Counts only. A run is whole when no hour is blank at any place.", "",
         "| Winter | Start | Runs wanted | Whole | Some hours blank | Not in the archive | Days with none |", "|---|---|---|---|---|---|---|"]
    for s in SEASONS:
        rows = read(out / f"{s}-hres.csv.gz")
        for z in HOURS:
            n = {"whole": 0, "blank": 0}
            none = []
            for r in runs(s):
                if r.hour != z:
                    continue
                got = [rows.get((r.strftime("%Y-%m-%dT%H"), p)) for p in GAUGES]
                if None in got:
                    none.append(r.strftime("%b %-d"))
                else:
                    n["blank" if any(None in v for v in got) else "whole"] += 1
            L.append(f"| {s}-{(s + 1) % 100} | {z:02d}z | {sum(n.values()) + len(none)} | {n['whole']} | {n['blank']} | {len(none)} | {', '.join(none)} |")
    (out / "coverage.md").write_text("\n".join(L) + "\n")


def file_water(run, grid, stream, end, pts):
    """({hour: [mm since the start at each place]}) from ECMWF's own files, or None if a file is missing."""
    import numpy as np
    from app_maps import get, grib
    steps = [*range(3, 145, 3), *(range(150, 241, 6) if HOURS[run.hour] > 144 else ())]

    def one(h):
        base = FILES.format(d=run, grid=grid, stream=stream, end=end, h=h)
        row = next((r for r in map(json.loads, (get(base + ".index") or b"").decode().splitlines()) if r["param"] == "tp"), None)
        return h, row and get(base + ".grib2", (row["_offset"], row["_offset"] + row["_length"] - 1))
    with ThreadPoolExecutor(WORKERS) as ex:
        raw = dict(ex.map(one, steps))
    if None in raw.values():
        return None
    out = {}
    for h, b in raw.items():
        v, lat, lon, g = grib(b)
        if (g.year, g.month, g.day, g.hour, g.endStep) != (run.year, run.month, run.day, run.hour, h):
            raise ValueError(f"hour {h} is from another run or hour")
        y, x = lat[:, 0], lon[0]
        out[h] = []
        for la, lo, _ in pts:
            i, j = np.argsort(np.abs(y - la))[:2], np.argsort(np.abs(x - lo))[:2]      # the four points around the place
            wi, wj = np.abs(y[i] - la)[::-1], np.abs(x[j] - lo)[::-1]
            out[h].append(float(wi / wi.sum() @ v[np.ix_(i, j)] @ (wj / wj.sum())) * 1000)
    return out


def compare(api, own):
    """({shift: correlation}, file's total, service's total) over every step and place. api: hourly mm by place; own: file_water()."""
    import numpy as np
    steps, top = sorted(own), len(next(iter(api.values())))
    like, n = {}, len(api)
    for sh in SHIFTS:
        a, b = [], []
        for prev, h in zip([0] + steps, steps):
            if 0 <= prev + sh and h + sh <= top and prev >= 3 and h <= 141 + 99 * (top > 144):     # the same steps for every shift
                a += [sum(api[i][prev + sh:h + sh]) for i in range(n)]
                b += [own[h][i] - own[prev][i] for i in range(n)]
        like[sh] = float(np.corrcoef(a, b)[0, 1])
    last = steps[-1]
    return like, sum(own[last]), sum(sum(api[i][:last]) for i in range(n))


def line(name, grid, like, a, b, good):
    return (f"| {name} | {grid.replace('p', '.')} | {', '.join(f'{v:.3f}' for v in like.values())} | {a / 25.4:.2f}\" / {b / 25.4:.2f}\" | "
            f"{'yes' if good else '**no**'} |")


def around(run, pts, off=(-0.125, 0, 0.125)):
    """fetch(), each place the average of nine points over a quarter degree: what one point of the 0.25 degree file stands for."""
    near = [(p[0] + i, p[1] + j) for p in pts for i in off for j in off]
    got = [v for k in range(0, len(near), 9) for v in fetch(run, near[k:k + 9]).values()]
    return {i: [sum(h) / 9 for h in zip(*got[9 * i:9 * i + 9])] for i in range(len(pts))}


def check(out):
    pts = [places()[c] for c in GAUGES]
    L = ["# Open-Meteo's single runs against ECMWF's own files", "",
         "Six gauges, every 3-hour step to hour 144 and 6-hour step to hour 240. No gauge was read. Rules: research/PLAN.md section 32.", "",
         "| Run | ECMWF's grid | Correlation by hours shifted: " + ", ".join(f"{s:+d}" for s in SHIFTS) + " | Water, all places: file / service | Passes |", "|---|---|---|---|---|"]
    for run, grid, stream, end in CHECKED:
        for _ in range(10):
            api, own = fetch(run, pts), file_water(run, grid, stream, end, pts)
            if api and own and sum(own[max(own)]) >= DRY_MM:
                break
            run += dt.timedelta(days=1)
        like, a, b = compare(api, own)
        good = max(like, key=like.get) == 0 and like[0] >= LIKE and (grid == "0p25" or abs(b / a - 1) <= AMOUNT_OFF)
        name = f"{run:%Y-%m-%d %H}z"
        if like[0] < LIKE and grid == "0p25":              # is it only the coarser grid?
            L.append(line(name + ", one point", grid, like, a, b, good))
            print(L[-1], flush=True)
            like, a, b = compare(around(run, pts), own)
            before = run - dt.timedelta(hours=6)               # and is it this run, not the one before it?
            old = compare({i: v[6:] for i, v in around(before, pts).items()}, own)[0]
            good, name = max(like, key=like.get) == 0 and like[0] >= LIKE and like[0] > old[0], name + f", nine points around (the run before it: {old[0]:.3f})"
        L.append(line(name, grid, like, a, b, good))
        print(L[-1], flush=True)
    (out / "source-check.md").write_text("\n".join(L) + "\n")


def main(argv):
    if len(argv) >= 2 and argv[0] == "pull":
        pull(pathlib.Path(argv[1]), [int(a) for a in argv[2:]] or SEASONS)
    elif len(argv) == 2 and argv[0] == "coverage":
        coverage(pathlib.Path(argv[1]))
    elif len(argv) == 2 and argv[0] == "check":
        check(pathlib.Path(argv[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
