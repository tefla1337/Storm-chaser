#!/usr/bin/env python3
"""The newest 00z or 12z European ensemble, read from ECMWF's own files while they are posted, and kept on branch `early` until Open-Meteo's copy is in about three hours later.

  python3 pipeline/early_ens.py DIR --to 240 --state FILE      (numpy and pygrib; DIR: a checkout of `early`)
Run by .github/workflows/early_ens.yml, which new_runs.py starts once the run's hour FROM_H is up. It reads each step as it lands (direct_ens.py), so a part is saved seconds after its last file: first to day 10, then,
with the same command and --to 360, to day 15. FILE carries what was read from one to the next. Exit 0: DIR has a new part to publish. 3: nothing to read (no run is being posted, or it is all in). Anything else: it broke, and what
was published before stands.

POSTED on Google, Dec 17 to 26 2026, Mountain time: hour 120 from 12:59 to 1:04 and day 10 from 1:13 to 1:21, am and pm, day 15 from 1:23 to 1:31, once 1:57 pm (12z Dec 19). Open-Meteo's copy was stored here 3:53 to 4:31.
SIZE: 61 steps of about 22 MB, 1.35 GB a run, two runs a day, on GitHub's side only. Past day 10 costs 0.4 GB of that: the 15-day chart is not drawn from a run without it.

WHAT IS KEPT. european/<run>.json for the last KEEP runs, and manifest.json {"run", "hours", "saved"} of the newest. A run's file:
  hours, every_h    how far it goes and its step
  cells             {flow.json code: every member's running water, hundredths of a millimeter}, at the cells the flow tables use. fetch_flow.py makes trend.md's days from it
  sum, water        Alta and Jackson as in the 15-day chart (app_radar.py): every member's running snow, tenths of an inch, and the average member's water, hundredths, at the factors in raised, trim and bend

WHO READS IT. trend.md and the 15-day chart (only a run to day 15), each only while it is newer than the newest run they have from Open-Meteo, whose copy then takes its place. fam_total.py: one line of information, never a start, while it is
newer than the Utah chart its figures come from, so also after Open-Meteo's copy is in. The season's archive (snow15/) never gets this one. Not in it: wind, temperature and heights for the flow pages (2.5 times the download), so those stay on the last run until Open-Meteo has this one.
HOW CLOSE, on the 12z of Dec 26 2026. The snow uses the control run's air above 700 mb for every member (direct_ens.py): by that shortcut, on Open-Meteo's own numbers, 15 days came to 44.5" against 43.0" at Alta and 34.7" against 34.2"
at Jackson, and no worse past day 10. Read from ECMWF's files, the day that brought Alta most came to 12.3" against 11.6" there and 4.34" against 4.29" at Jackson (6% and 1% more), every member's water within 0.02". Six-hour water in place of hourly moved a day's share of wet members by a tenth of a point on average, 4 points at most.

A run with anything missing or odd is refused by direct_ens.py, never filled in or read as dry. To switch it all off: disable the workflow "Early European ensemble", or delete the branch. Everything then waits for Open-Meteo, as before.
"""
import argparse
import datetime as dt
import json
import pathlib
import pickle
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_radar as ar  # noqa: E402
import direct_ens as de  # noqa: E402

UTC = dt.timezone.utc
FROM_H, LOOK_AFTER_H = 120, 7.5     # the step whose posting starts the job, and how old a run is before it can be there
GIVE_UP_H = 9.5                     # 2:30 pm for a 12z in winter: past it Open-Meteo's copy is near
WAIT, KEEP = 20, 5                  # seconds between looks for a step; runs kept


def posted(run, h):
    """Is the ensemble's file for this hour whole on Google? (It shows once it is; its index comes a minute or two before it.)"""
    return de.get(de.BASE["google"] + de.FILE.format(d=run, s="enfo", t="ef", h=h) + ".grib2", (0, 3)) is not None


def newest(now):
    """The 00z or 12z run being posted, hour FROM_H up, or None. new_runs.py asks it too."""
    run = now.replace(hour=now.hour // 12 * 12, minute=0, second=0, microsecond=0)
    return run if dt.timedelta(hours=LOOK_AFTER_H) <= now - run < dt.timedelta(hours=GIVE_UP_H) and posted(run, FROM_H) else None


def follow(run, hours, got, clock, sleep):
    """Adds each hour's fields to got as it is posted. A step that can't be read is tried three times, then it is an error."""
    for h in hours:
        while not posted(run, h):
            if clock() - run >= dt.timedelta(hours=GIVE_UP_H):
                raise TimeoutError(f"hour {h} of the {run:%Hz %b %-d} was never posted")
            sleep(WAIT)
        for left in (2, 1, 0):
            try:
                got |= de.ecmwf(run, [h])
                break
            except (OSError, RuntimeError, ValueError) as e:
                if not left:
                    raise
                print(f"hour {h}: {type(e).__name__}: {e}; again", flush=True)
                sleep(WAIT)


def running(fell, times):
    """Every member's total so far, from 0 at the run's start, in whole 1/times."""
    import numpy as np
    return np.round(np.concatenate([np.zeros((len(fell), 1)), fell.cumsum(1)], 1) * times).astype(int).tolist()


def content(run, hours, got, now):
    snow = {c: de.snow(got, hours, c, "ecmwf") for c in ar.PLACES}
    up = {c: ar.WATER[c]["European"] for c in ar.PLACES}
    return {"run": f"{run:%Y%m%d%H}", "hours": hours[-1], "every_h": de.EVERY, "saved": ar.am.iso(now), "source": "ECMWF open data (CC BY 4.0), read by pipeline/direct_ens.py", "raised": up, "trim": ar.TRIM, "bend": ar.bent(),
            "sum": {c: running(v["raised"], 10) for c, v in snow.items()}, "water": {c: running(v["water"].mean(0, keepdims=True) * up[c], 100)[0] for c, v in snow.items()},
            "cells": {c: running(de.water(got, hours, (c, k), "ecmwf"), 100) for c, k in de.FLOW}}


def main(argv=None, clock=lambda: dt.datetime.now(UTC), sleep=time.sleep):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir", type=pathlib.Path)
    ap.add_argument("--to", type=int, required=True, help="last hour wanted, a multiple of 6")
    ap.add_argument("--state", type=pathlib.Path, required=True, help="where what was read is kept between two calls of one job")
    a = ap.parse_args(argv)
    run, got = pickle.loads(a.state.read_bytes()) if a.state.exists() else (newest(clock()), {})
    f = a.dir / "european" / f"{run or clock():%Y%m%d%H}.json"
    if run is None or f.exists() and json.loads(f.read_text())["hours"] >= ar.END:
        print("no run is being posted" if run is None else f"{f.stem} is already here to day 15")
        return 3
    began, hours = time.time(), list(range(0, a.to + 1, de.EVERY))
    follow(run, [h for h in hours if ("t", "700", 1, h) not in got], got, clock, sleep)
    j = content(run, hours, got, clock())
    a.state.write_bytes(pickle.dumps((run, got)))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(j, separators=(",", ":")))
    for old in sorted(f.parent.glob("*.json"))[:-KEEP]:
        old.unlink()
    (a.dir / "manifest.json").write_text(json.dumps({k: j[k] for k in ("run", "hours", "saved")}))
    print(f"{j['run']} to hour {a.to}: {de.READ[0] / 1e6:.0f} MB, {time.time() - began:.0f} s with the waiting, {f.stat().st_size / 1000:.0f} KB kept")
    return 0


if __name__ == "__main__":
    sys.exit(main())
