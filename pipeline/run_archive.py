#!/usr/bin/env python3
"""Past ECMWF single runs' hourly water at our gauges, from Open-Meteo's Single Runs API (research/PLAN.md section 32). One-off.

Usage:
    run_archive.py pull     <out_dir> [season ...]   writes <season>-hres.csv.gz; run it again to fill what is missing
    run_archive.py coverage <out_dir>                 writes coverage.md: counts, never an amount

Standard library only; not used by any scheduled run. Every 00, 06, 12 and 18z run, 9 km grid, nearest grid point, CC BY 4.0.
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


def main(argv):
    if len(argv) >= 2 and argv[0] == "pull":
        pull(pathlib.Path(argv[1]), [int(a) for a in argv[2:]] or SEASONS)
    elif len(argv) == 2 and argv[0] == "coverage":
        coverage(pathlib.Path(argv[1]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
