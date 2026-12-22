#!/usr/bin/env python3
"""NBM water is given only within 36 h of the run (fetch_nbm.py header). Run: python3 pipeline/test_nbm_water_cutoff.py"""
import datetime as dt
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_nbm as fn  # noqa: E402

UTC = dt.timezone.utc
CFG = json.loads((HERE / "flow.json").read_text())
fails = 0


def check(ok, what):
    global fails
    print(("ok   " if ok else "FAIL ") + what)
    fails += not ok


def page_for(run, now, days=6):
    """A storm of 0.02" an hour, 0.2" of snow an hour, at a site with one read and a site with two."""
    t0 = now.replace(hour=0, minute=0) - dt.timedelta(days=1)
    n = 24 * days
    d = {"elevation": 3000, "hourly": {"time": [(t0 + dt.timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)],
                                       "precipitation": [0.02] * n, "snowfall": [0.2] * n}}
    sites = [s for s in CFG["sites"] if s["code"] in ("CLN", "CO070")]
    res = {s["code"]: fn.stored(d, now, CFG["nbm"], fn.point_of(s), run) for s in sites}
    res["CO070"]["gauge_check"] = fn.stored(d, now, CFG["nbm"], fn.plume_point(sites[0]), run)
    return res, fn.render(CFG["nbm"], sites, res, run, now)


# 10z run, fetched 11z (4 am MST): this morning and tomorrow's end 13z, 3 h and 27 h past the run; the next is 51 h.
run = dt.datetime(2026, 12, 23, 10, tzinfo=UTC)
res, page = page_for(run, run + dt.timedelta(hours=1))
days = res["CLN"]["days"]
check([x["water_in"] for x in days[:4]] == [0.48, 0.48, None, None], "water for the two mornings inside 36 h, none after")
check(all(x["snow_in"] == 4.8 for x in days), "snow is untouched on every morning")
check([x["water_in"] for x in res["CO070"]["gauge_check"]["days"][:3]] == [0.48, 0.48, None], "the gauge-check read stops at the same hour")
check(None not in res["CLN"]["hourly_water"]["in"] and len(res["CLN"]["hourly_water"]["in"]) == 144, "every hour is still stored for the scorer")
rows = [x.split("|")[2].strip(" *") for x in page.split("## CO070")[0].splitlines() if x.startswith("| ") and "/" in x[:12]]
check(rows[:3] == ["0.48", "0.48", "–"], f"the page shows a dash, not a low number: {rows[:3]}")
check('" water' not in page and "mornings: 24\" snow" in page, "the several-day totals are snow only")
check('within 36 h of the run; "–" after that is not a dry day' in page, "the page says why")

# The edge: a morning ending exactly 36 h past the run counts, one ending an hour later doesn't.
for hour, want in ((1, 0.48), (0, None)):
    run = dt.datetime(2026, 12, 23, hour, tzinfo=UTC)
    got = page_for(run, run + dt.timedelta(hours=1))[0]["CLN"]["days"][1]
    check(got["morning"] == "2026-12-24" and got["water_in"] == want, f"{hour:02d}z run, morning {36 + 1 - hour} h past it: {want}")

res, page = page_for(None, dt.datetime(2026, 12, 23, 11, tzinfo=UTC))
check(all(x["water_in"] is None and x["snow_in"] == 4.8 for x in res["CLN"]["days"]), "unknown run: no water at all, snow kept")

print(f"{fails} failed" if fails else "all passed")
sys.exit(bool(fails))
