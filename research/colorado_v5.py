#!/usr/bin/env python3
"""Has NBM's level in Colorado moved with its new version (v5, May 2026)? Forecasts only: no report is read (research/PLAN.md section 76). One-off.

NBM's snow for mornings 2 to 4 over the American ensemble's at Utah's ratio and level, which hasn't changed. This fall's 16 days beside every 16-day stretch of the four winters section 76 read.
It can say that an old miss may not carry over, never how large the new one is.

    colorado_v5.py DATA RUNS FALL        DATA a research-data checkout; RUNS a runs-2026-27 checkout; FALL the folder of this fall's raw ensembles (colorado_far.py pull)

The live feed's days end at 6 am Mountain, the saved ones at 5. From Dec 22 2026 it reads Winter Park, Copper and A-Basin at the resort; the saved point is then under `gauge_check`.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402

DAYS, ENOUGH = 16, 25                                                             # a stretch counts when the American says 25" or more over it
CODES = [c for c in cm.PLACES if c != "HIGH"]


def ratio(nbm, us, code, keep=lambda run: True):
    """(NBM over the American, NBM's inches, the American's, runs) at a resort, over the runs that `keep` takes and both have."""
    k = [q for q in nbm if q in us and q[0] == code and keep(q[1])]
    a, b = (sum(t[q] for q in k) for t in (nbm, us))
    return (a / b if b else None), a, b, len({q[1] for q in k})


def stretches(nbm, us, code):
    days = sorted({q[1] for q in nbm if q[0] == code and q in us})
    r = [ratio(nbm, us, code, lambda d, d0=d0: 0 <= (d - d0).days < DAYS) for d0 in days[::4]]
    return np.array([x[0] for x in r if x[2] >= ENOUGH])


def live(runs):
    """This fall's NBM as the live feed saved it, the run nearest 06z each day: {(resort, run's date, report morning): inches}."""
    best = {}
    for f in sorted((runs / "runs/nbm").glob("*.json")):
        j = json.loads(f.read_text())
        t = dt.datetime.fromisoformat(j["run"])
        off = abs(t.hour - 6)
        if off <= 3 and (t.date() not in best or off < best[t.date()][0]):
            best[t.date()] = off, j
    out = {}
    for d, (_, j) in best.items():
        for c in CODES:
            site = j["sites"].get(c) or {}
            for x in (site.get("gauge_check") or site).get("days", ()):
                m = dt.date.fromisoformat(x["morning"])
                if (m - d).days in near.LEADS and x["snow_in"] is not None:
                    out[c, d, m] = x["snow_in"]
    return out


def main(data, runs, fall):
    old = near.ahead(near.ff.load_asnow(data, [near.hs.season_name(y) for y in near.TEST]))
    us, new, now = near.american(data), live(runs), near.american(data, (2026,), fall)
    print(f"NBM's inches over the American's, mornings 2 to 4 out. Forecasts only\n\n| | This fall | Past {DAYS}-day stretches: middle (5% to 95%) | Of them lower than now |\n|---|---|---|---|")
    for c in CODES:
        r, a, b, n = ratio(new, now, c)
        past = stretches(old, us, c)
        print(f'| {cm.SHORT[c]} | {r:.2f} ({a:.0f}" and {b:.0f}", {n} runs) | {np.median(past):.2f} ({np.quantile(past, .05):.2f} to {np.quantile(past, .95):.2f}), {len(past)} | {np.mean(past < r):.0%} |')


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*map(pathlib.Path, sys.argv[1:]))
