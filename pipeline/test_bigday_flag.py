#!/usr/bin/env python3
"""Checks for the big-day warning at Alta (bigday_flag.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_bigday_flag.py   (exits 1 on the first failure)"""
import datetime as dt
import json
import pathlib
import re
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bigday_flag as b  # noqa: E402
from bigday_ens import SITE  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


D = dt.date(2026, 12, 22)
# --- mornings and hours ---
check([str(m) for w in b.WINDOWS for m in b.mornings(D, w)] == ["2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-28"],
      "the 00z run of the 22nd warns for the reports of the 24th and 25th, then the 26th to 28th")
check([b.hours(D, w) for w in b.WINDOWS] == [(37, 85), (85, 157)], "6 am to 6 am in winter is 13z to 13z")
check(b.hours(dt.date(2027, 3, 12), "1-2") == (37, 84), "and 12z once the clocks change, so that window has 47 hours")

# --- ensemble water: split at the edges, blank in, nothing out ---
ends, lats, lons = list(range(3, 145, 3)) + list(range(150, 241, 6)), np.array([41., 40.]), np.array([-112., -111.])
pts = {"P": (40.5, -111.5, 0)}


def rates(at=None):
    r = np.zeros((len(ends), 2, 2, 2))
    r[slice(None) if at is None else ends.index(at)] = 25.4 / 3600        # an inch an hour
    return r


def total(at=None):
    return b.water(rates(at), ends, lats, lons, pts, D)


check(np.allclose([total()["P", w] for w in b.WINDOWS], [48, 72]), "an inch an hour gives each window its hours")
check(np.allclose([total(39)["P", "1-2"], total(87)["P", "1-2"], total(87)["P", "3-5"], total(36)["P", "1-2"], total(162)["P", "3-5"]], [2, 1, 2, 0, 1]),
      "a step across 6 am counts by its share of hours on each side")
blank = rates()
blank[ends.index(60), 1] = np.nan
check(b.water(blank, ends, lats, lons, pts, D) is None, "a run with a blank step is not whole, so it is not used")

# --- the flag's edges ---
f = b.flag
check([f(4, .2, .2, 25)["on"], f(4, .1, .3, 25)["on"], f(4, .1999, .1999, 25)["on"]] == [True, True, False], "on at 1.25 times NBM, on the plain mean of the two families")
check([(f(n, 9, 9, 25)["size"], f(n, 9, 9, 25)["on"]) for n in (2.9, 3, 11.9, 12, 0)] == [(False, False), (True, True), (True, True), (False, False), (False, False)],
      "only with NBM at 3 to under 12 inches")


# --- a day's run ---
def world(nbm_run="2026-12-22T06:00:00+00:00", snow=2.0):
    root = pathlib.Path(tempfile.mkdtemp())
    (root / "runs/nbm").mkdir(parents=True)
    days = [{"morning": f"2026-12-{d}", "snow_in": snow} for d in range(23, 32)]
    sites = {c: {"days": days} for c in SITE.values()} | {"CO070": {"days": days, "gauge_check": {"days": [dict(x, snow_in=7.0) for x in days]}}, "SCEC2": {"days": days, "gauge_check": None}}
    late = json.dumps({"run": "2026-12-22T08:00:00+00:00", "fetched": "x", "sites": {}})
    (root / "runs/nbm/202612220900.json").write_text(late)
    (root / "runs/nbm/202612220717.json").write_text(json.dumps({"run": nbm_run, "fetched": "2026-12-22T07:17", "sites": sites}))
    return root


def reader(amount, out=()):
    calls = []

    def read(family, day):
        calls.append((family, day))
        if family in out:
            return None
        if amount is None:
            raise OSError("down")
        return {(p, w): amount for p in SITE for w in b.WINDOWS}
    return read, calls


def text(root):
    return (root / "latest/bigday.md").read_text()


root = world()
read, calls = reader(.2)                                  # 0.2 x 26.55 = 5.3 against NBM's 4: on
rec, missing = b.run(root, D, read)
check(rec["alta"]["1-2"]["on"] and not missing and b.line(rec, D) in text(root) and "no line" not in text(root), "on: the page holds the line")
check(rec["places"]["CLN"]["1-2"]["nbm_snow"] == [2, 2] and rec["places"]["CO070"]["3-5"]["nbm_snow"] == [7, 7, 7] and rec["places"]["SCEC2"]["1-2"]["nbm_snow"] == [None, None],
      "elsewhere NBM is the plume site's own read, blank when that failed")
check(set(rec["places"]) == set(SITE.values()) and all("on" not in p and "on" not in p["1-2"] for p in rec["places"].values()) and set(rec["alta"]) == set(b.WINDOWS),
      "every place is logged raw; only Alta has an on or off")
(root / "latest/bigday.md").unlink()
b.run(root, D, read)
check(len(calls) == 2 and b.line(rec, D) in text(root), "a second check reads nothing again and writes the page back from the stored day")
words = b.line(rec, D)
check("Thu Dec 24 and Fri Dec 25" in words and " in 10" not in words and "does not change our number" in words, "the line names the right mornings and quotes no rate")


def one(ecmwf, gefs):
    v = {"ecmwf": ecmwf / b.FACTOR["1-2"], "gefs": gefs / b.FACTOR["1-2"]}
    return b.line({"places": {"CLN": {"1-2": v}}, "alta": {"1-2": {"nbm": 6.0}}}, D)


check("All of that comes from the American; the European is under NBM" in one(5, 14) and "comes from the European; the American is under" in one(14, 5)
      and "All of that" not in one(9, 9), "one family doing it all is named")
check(not re.search("[-\u2013\u2014]|ECMWF|GEFS|CLN|00z", words), "and has no dashes or codes")
root = world()
b.run(root, D, reader(.15)[0])                            # 4.0 against 4
check("\nno line\n" in text(root) and "Big day watch, Alta:" not in text(root), "off: no line")
b.run(root := world(snow=6.0), D, reader(.9)[0])
check("\nno line\n" in text(root) and "only size tested" in text(root), "NBM already at 12 inches: no line, and why")

w = world(snow=2.0)                                       # 07:17 whole; an earlier 06z fetch in which Alta failed
(w / "runs/nbm/202612220710.json").write_text(json.dumps({"run": "2026-12-22T06:00:00+00:00", "fetched": "early", "sites": {"CLN": {"days": []}}}))
check(b.run(w, D, reader(.2)[0])[0]["nbm_fetched"] == "2026-12-22T07:17" and not list((w / "runs/bigday").glob("*.tmp")), "a fetch in which Alta failed is passed over for the next one")

# --- a missing or older run ---
for what, w, r, name in (("no NBM 06z", world("2026-12-22T05:00:00+00:00"), reader(.2)[0], "NBM 06z"), ("yesterday's NBM 06z", world("2026-12-21T06:00:00+00:00"), reader(.2)[0], "NBM 06z"),
                         ("no GEFS", world(), reader(.2, ("gefs",))[0], "GEFS 00z"), ("the archive down", world(), reader(None)[0], "ECMWF 00z, GEFS 00z"),
                         ("an NBM fetch with a gap", world(snow=None), reader(.2)[0], "NBM 06z")):
    rec, _ = b.run(w, D, r)
    check(rec is None and f"MISSING: {name} of 2026-12-22" in text(w) and "\nno line\n" in text(w) and not b.stored(w, D).exists(), f"{what}: named, nothing stored, no line")
rec, _ = b.run(root := world(), D, reader(.2)[0])
b.run(root, D + b.D1, reader(.2)[0])
check("MISSING: NBM 06z of 2026-12-23" in text(root) and b.line(rec, D) not in text(root), "yesterday's line never stands in for today's")
b.stored(root, D - 8 * b.D1).write_text("{}")
b.run(root, D, reader(.2)[0])
check(b.stored(root, D).exists() and not b.stored(root, D - 8 * b.D1).exists(), "the flow branch keeps 7 days")

# --- score ---
runs = pathlib.Path(tempfile.mkdtemp())
(runs / "runs/bigday").mkdir(parents=True)
rep = ["# a note", "morning,resort,snow_24h,kind,window"]
for k in range(40):
    day = D + 2 * k * b.D1
    r = {"run": str(day), "mornings": {"1-2": [str(m) for m in b.mornings(day, "1-2")]}, "alta": {"1-2": f(4, .2, .2, 25) if k % 2 else f(4, .1, .1, 25)}}
    b.stored(runs, day).write_text(json.dumps(r))
    rep += [f"{m},alta,{5 if k % 2 else 2},reported,report" for m in r["mornings"]["1-2"][:1 if k == 39 else 2]]
rep.append(f"{b.mornings(D + 78 * b.D1, '1-2')[1]},alta,9,estimated,report")
(runs / "reported.csv").write_text("\n".join(rep))
early, late = (b.score(runs, runs / "reported.csv", d) for d in (dt.date(2027, 4, 29), b.OPENS))
check("39, 19 warned" in early and "No value is shown" in early and "|" not in early, "19 warned rows before the date: counts only, and an estimate is not a report")
check("Warned: 19 big misses in 19; fell over NBM 2.50" in late and "Not warned: 0 big misses in 20; fell over NBM 1.00" in late, "it opens on Apr 30 2027")
with open(runs / "reported.csv", "a") as g:
    g.write(f"\n{b.mornings(D + 78 * b.D1, '1-2')[1]},alta,5,history,report")
check("20 big misses in 20" in b.score(runs, runs / "reported.csv", D), "or at 20 warned rows")

# --- where it runs ---
flow = (HERE.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: Big day watch"):flow.index("- name: Publish")]
check("continue-on-error: true" in step and "timeout-minutes" in step and all(f"{p}==" in step for p in ("numpy", "xarray", "zarr", "icechunk")) and step.count("- name") == 1,
      "the flow workflow's last step before the publish, time-limited, pinned, never fatal")
print("all big day flag checks passed")
