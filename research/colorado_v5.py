#!/usr/bin/env python3
"""Has NBM's level in Colorado moved with its new version (v5, May 2026)? Forecasts only: no report is read (PLAN section 76).

NBM's snow for mornings 2 to 4 over the American ensemble's at Utah's ratio and level, which hasn't changed. This fall's 16 days beside
every 16-day stretch of the four winters section 76 read. It can say that the old miss may not carry over, never how large the new one is.

    python3 research/colorado_v5.py DATA RUNS FALL     DATA research-data; RUNS the runs-2026-27 branch; FALL this fall's raw ensembles
"""
import datetime as dt, json, pathlib, sys
import numpy as np
import colorado_misses as cm, colorado_near as near, our_start as o

DAYS, ENOUGH = 16, 25            # a stretch counts when the American says 25" or more over it


def ratio(nbm, us, code, keep=lambda run: True):
    """(NBM over the American, NBM's inches, the American's, forecasts) at a resort, over runs that `keep` takes and both have."""
    q = [(nbm[k], us[k]) for k in nbm if k in us and k[0] == code and keep(k[1])]
    a, b = map(float, np.sum(q, axis=0)) if q else (0.0, 0.0)
    return (a / b if b else None), a, b, len(q)


def stretches(nbm, us, code):
    days = sorted({k[1] for k in nbm if k[0] == code and k in us})
    r = [ratio(nbm, us, code, lambda d, d0=d0: 0 <= (d - d0).days < DAYS) for d0 in days[::4]]
    return np.array([x[0] for x in r if x[2] >= ENOUGH])


def live(runs, codes):
    """This fall's NBM as the live feed saved it: the run nearest 06z each day, {(resort, run's date, morning): inches}, mornings 2 to 4."""
    best = {}
    for f in sorted(pathlib.Path(runs, "runs", "nbm").glob("*.json")):
        j = json.loads(f.read_text())
        t = dt.datetime.fromisoformat(j["run"])
        off = abs(t.hour - 6)
        if off <= 3 and (t.date() not in best or off < best[t.date()][0]):
            best[t.date()] = (off, j)
    return {(c, d, m): x["snow_in"] for d, (_, j) in best.items() for c in codes if c in j["sites"] for x in j["sites"][c]["days"]
            for m in [dt.date.fromisoformat(x["morning"])] if (m - d).days in (2, 3, 4) and x["snow_in"] is not None}


def main(data, runs, fall):
    codes = [c for c in cm.PLACES if c != "HIGH"]
    old = {k: v for k, v in near.ahead(near.ff.load_asnow(data, [near.hs.season_name(y) for y in cm.SIX[2:]])).items()}
    us, new = near.american(data), live(runs, codes)
    fc = o.load(data, (2026,), ("utah",), folder=fall)
    us26 = {(c, d, d + cm.D1 * m): float(v["utah"][m - o.MORNINGS[0]].mean()) * cm.LEVEL[c, "gefs"]
            for (fam, c, d), v in fc.items() if fam == "gefs" for m in (2, 3, 4)}
    print(f"| NBM over the American, mornings 2 to 4 | This fall, {len({k[1] for k in new})} days | Past {DAYS}-day stretches: middle, 5% to 95% | Of them lower than now |\n|---|---|---|---|")
    for c in codes:
        r, a, b, n = ratio(new, us26, c)
        past = stretches(old, us, c)
        print(f'| {cm.SHORT[c]} | {r:.2f} ({a:.0f}" and {b:.0f}", {n} forecasts) | {np.median(past):.2f}, {np.quantile(past, .05):.2f} to '
              f'{np.quantile(past, .95):.2f} ({len(past)}) | {np.mean(past < r):.0%} |')


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3])
