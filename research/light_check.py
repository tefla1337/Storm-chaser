#!/usr/bin/env python3
"""Does HRRR's direct sun find flat light better than cloud cover does?   python3 research/light_check.py CACHE_DIR

RULES (fixed Dec 23 2026, before any result was read)
Truth: the hourly mean sunshine measured by NOAA's Climate Reference Network at Boulder 14 W (Niwot Ridge, 9,828 ft, 25 km from Winter Park)
  and Moose 1 NNE (beside Jackson Hole, 6,470 ft). It measures all light on flat ground, not the beam, so the beam is worked out with Erbs
  and others (1982), the usual split by how much of the light above the air gets through. An hour is flat when that beam is under
  120 W/m2 (app_light.py). Hours ending 10 am to 3 pm MST, with the station's quality flag good.
Days: Nov 15 to Dec 21 2026, every one. Dec 22 and 23 had been looked at and are out.
Forecasts, all from the 00z run (5 pm the evening before): the mean of the values at the hour's two ends.
  beam    HRRR VBDSF under 120: flat
  cloud   NBM total sky cover of 87.5% or more: flat (the page's own line for "cloudy"; NBM stands in for the NWS grid, which we hold for resorts only)
  hcloud  HRRR total cloud of 87.5% or more: flat
  Day two (24 h further out): beam and hcloud.
Score: flat hours caught minus clear hours called flat (Peirce skill), both stations pooled. The app takes the beam if it beats `cloud` pooled and is not
  behind by more than 0.05 at either station; otherwise the page keeps the cloud rule. Day two uses the beam too only if it beats hcloud there.
RESULT: see the end of this file.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import app_light as al  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
STATIONS = {"CO_Boulder_14_W": {"lat": 40.04, "lon": -105.54}, "WY_Moose_1_NNE": {"lat": 43.66, "lon": -110.71}}
CRN = "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/2026/CRNH0203-2026-{}.txt"
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.{d:%Y%m%d}/{d:%H}/core/blend.t{d:%H}z.core.f{f:03d}.co.grib2"
FIRST, DAYS, CLOUDY = dt.datetime(2026, 11, 15, tzinfo=UTC), 37, 87.5
LEADS = range(16, 23)              # 9 am to 3 pm MST from a 00z run


def beam(total, t, p):
    """Direct beam from an hour's mean light on flat ground, the hour ending at t (Erbs and others 1982)."""
    s = sum(al.sun(t - dt.timedelta(minutes=m), p["lat"], p["lon"]) for m in range(5, 60, 10)) / 6
    k = total / (1361 * (1 + 0.033 * math.cos(2 * math.pi * t.timetuple().tm_yday / 365)) * s)
    d = 1 - 0.09 * k if k <= 0.22 else 0.9511 - 0.1604 * k + 4.388 * k**2 - 16.638 * k**3 + 12.336 * k**4 if k <= 0.8 else 0.165
    return total * (1 - d) / s


def measured():
    out = {}
    for name, p in STATIONS.items():
        for line in urllib.request.urlopen(CRN.format(name), timeout=60).read().decode().splitlines():
            x = line.split()
            t = dt.datetime.strptime(x[1] + x[2], "%Y%m%d%H%M").replace(tzinfo=UTC)
            if FIRST <= t < FIRST + dt.timedelta(DAYS + 1) and 17 <= t.hour <= 22 and x[14] == "0" and float(x[13]) >= 0:
                out[name, t] = beam(float(x[13]), t, p)
    return out


def pull(job):
    """One forecast file's values, kept in the cache."""
    kind, run, f, cache = job
    path = pathlib.Path(cache) / f"{kind}-{run:%Y%m%d%H}-{f}.json"
    if not path.exists():
        fields = {"nbm": {"cloud": ("TCDC", "surface")}, "hrrr": {"beam": ("VBDSF", "surface"), "hcloud": ("TCDC", "entire atmosphere")}}[kind]
        path.write_text(json.dumps(al.read(run, f, STATIONS, fields, {"nbm": NBM, "hrrr": al.HRRR}[kind])))
    return (kind, run, f), json.loads(path.read_text())


def skill(pairs):
    """(skill, caught, flat hours, false, clear hours) of [(forecast flat, was flat)]."""
    flat, clear = [a for a, b in pairs if b], [a for a, b in pairs if not b]
    return sum(flat) / len(flat) - sum(clear) / len(clear), sum(flat), len(flat), sum(clear), len(clear)


def main(cache):
    pathlib.Path(cache).mkdir(parents=True, exist_ok=True)
    runs = [FIRST + dt.timedelta(k) for k in range(-1, DAYS)]
    jobs = [("hrrr", r, f + d, cache) for r in runs for d in (0, 24) for f in LEADS] + [("nbm", r, f, cache) for r in runs for f in LEADS]
    with cf.ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(pull, jobs, chunksize=7))
    truth = measured()
    lines = {"beam": lambda v: v < al.SHINES, "cloud": lambda v: v >= CLOUDY, "hcloud": lambda v: v >= CLOUDY}
    best = {}
    for (name, t), b in truth.items():
        best[name, t.hour] = max(b, best.get((name, t.hour), 0))
    shaded = {k for k, b in best.items() if b < al.SHINES}
    report(got, truth, lines, set())
    print(f"\nAdded after the first reading: without {sorted(shaded)}, UTC hours when the station never saw the sun on any day (shade, not cloud)")
    report(got, truth, lines, shaded)


def report(got, truth, lines, shaded):
    for when, back, rules in (("day one", 0, ("beam", "cloud", "hcloud")), ("day two", 1, ("beam", "hcloud"))):
        rows = []
        for (name, t), b in sorted(truth.items()):
            if (name, t.hour) in shaded:
                continue
            run = t.replace(hour=0) - dt.timedelta(back)
            f, v = int((t - run) / H), {}
            for r in rules:
                ends = [got.get(("nbm" if r == "cloud" else "hrrr", run, x)) for x in (f - 1, f)]
                if all(ends):
                    v[r] = lines[r](sum(e[r][name] for e in ends) / 2)
            if t < FIRST + dt.timedelta(DAYS) and len(v) == len(rules):         # the same hours for every rule
                rows.append((name, t.date(), b < al.SHINES, v))
        print(f"\n{when}: {len(rows)} hours, {len({x[1] for x in rows})} days")
        for r in rules:
            for place in ("both", *STATIONS):
                s, a, n, c, m = skill([(x[3][r], x[2]) for x in rows if place in ("both", x[0])])
                print(f"  {r:7}{place:17} skill {s:.2f}   flat hours caught {a} of {n}, clear hours called flat {c} of {m}")
        days = {}                               # added after the first reading, like the shade hour
        for name, d, was, v in rows:
            days.setdefault((name, d), []).append((v["beam"], was))
        days = [(sum(a for a, _ in x) > len(x) / 2, sum(b for _, b in x) > len(x) / 2) for x in days.values()]
        print("  days mostly flat, by beam: skill {:.2f}, caught {} of {}, clear days called flat {} of {}".format(*skill(days)))


if __name__ == "__main__":
    main(sys.argv[1])

# RESULT (Dec 23 2026). By the rule above, HRRR's direct sun passed on both days and is what the app uses.
#   Day one, both stations: beam 0.44, NBM cloud 0.06, HRRR cloud 0.37. Day two: beam 0.38, HRRR cloud 0.28. The beam was ahead at each station too.
# READ AFTER THE FIRST RESULT, so description and not part of the test:
#   This does not show that the beam beats cloud cover. NBM cloud seldom reaches 87.5%, and with a 50% line (picked after seeing the data, by the PR 162 reviewer)
#   it scores 0.46 by the hour, no different from the beam. The page's old rule also called flat at 62.5% with snow: scored by whole days in cloud_line_check.py.
#   Whole days (more than half the hours flat; 74 station-days): beam caught 25 of 33 and called 3 of 41 others flat; NBM at 50%, 27 of 33 and 8 of 41.
#   By station the beam caught 20 of 23 at Moose, 5 of 10 at Boulder. A day further out, 22 of 33 and 4 of 41.
#   An hour the beam calls flat was flat 141 times in 167. An hour it gives sun was still flat 104 times in 277 (73 in 246 without the shade hour below).
#   Boulder never sees the sun in the hour ending 3 pm, on any day, so that hour's "flat" is shade. Left out, the beam is at 0.52 and the order is the same.
#   Not tested: good against soft, the page's day words, the resorts, snowy hours apart, any other winter, Erbs over snow-covered ground.
