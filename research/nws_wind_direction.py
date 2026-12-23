"""Does the National Weather Service's own forecast help with which way the wind blows on top? (Aybars, Dec 23 2026: "NWS forecast discussions could also yield some directional help")

The discussions, read first: 2,511 saved since Oct 1 (`experts` branch) seldom name a mountain wind's direction (by a word search, 16 of Salt Lake's 431, 8 of Riverton's 620, 36 of Boulder's 481, and many
of those are about something else), so there is too little to test. What the forecasters draw on their maps is kept hour by hour in NOAA's public archive (NDFD, 2.5 km, 10 m wind), and that is tested here.

RULE, written and pushed before any of it is set beside a reading or HRRR. Stations, readings and December test hours of test 1 in research/summit_test.py; HRRR's 00z run at the station's own cell against the
last NDFD issue before 01z the same evening, same hours, the 2.5 km cell nearest the station. Hours measured at 10 mph or more; right means within 45 degrees.
  A. The Weather Service's direction replaces HRRR's if it is right in at least as many of the hours in total, and at no station in over 5 points fewer.
  B. It serves as a warning if HRRR is right in at least 85% of the hours where the two agree within 45 degrees and in at most 60% where they do not, with at least 40 hours apart.
December only: no factor is learned, so November is not needed (about 0.5 GB read, not kept).
Run: python3 research/nws_wind_direction.py <summit-wind checkout> <cache folder of summit_test.py>
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import re
import sys
import tempfile
import urllib.request

import summit_test as t

BUCKET = "https://noaa-ndfd-pds.s3.amazonaws.com/"


def get(url):
    return urllib.request.urlopen(url, timeout=120).read()


def drawn(cache, runs):
    """{(hour, station): direction}: the last hourly CONUS issue stamped before 01z of each run's evening."""
    import pygrib

    def one(run):
        path = cache / f"ndfd-{run:%m%d}.json"
        if path.exists():
            return json.loads(path.read_text())
        keys = re.findall(r"<Key>([^<]+)", get(f"{BUCKET}?list-type=2&prefix=wmo/wdir/{run:%Y/%m/%d}/YBUZ98_KWBN_{run:%Y%m%d}00").decode())
        got = {}
        if keys:
            with tempfile.NamedTemporaryFile(suffix=".grb") as f:
                f.write(get(BUCKET + max(keys)))
                f.flush()
                spot = None
                for g in pygrib.open(f.name):
                    lead = (g.validDate.replace(tzinfo=dt.timezone.utc) - run) / t.H
                    if lead not in t.LEADS:
                        continue
                    if spot is None:
                        lat, lon = g.latlons()
                        spot = {s: int(((lat - p["lat"]) ** 2 + ((lon - p["lon"]) * 0.77) ** 2).argmin()) for s, p in t.POINTS.items() if s in t.ONE}
                    v = g.values
                    got[int(lead)] = {s: float(v.flat[i]) for s, i in spot.items()}
        path.write_text(json.dumps(got))
        return got
    with cf.ThreadPoolExecutor(3) as pool:
        got = dict(zip(runs, pool.map(one, runs)))
    print("evenings with no issue:", [f"{r:%b %d}" for r, x in got.items() if not x])
    return {(r + int(f) * t.H, s): d for r, x in got.items() for f, y in x.items() for s, d in y.items()}


def main(folder, cache):
    obs, fc = t.measured(folder), t.forecasts(cache)
    nws = drawn(cache, [r for r in t.RUNS if r + max(t.LEADS) * t.H >= t.CUT])
    rows = []
    for s in t.ONE:
        if s == "CAABT":
            continue
        new = [(fc[h, s][1], nws[h, s], obs[s][h][1]) for h in sorted(obs[s]) if h >= t.CUT and (h, s) in fc and (h, s) in nws and obs[s][h][0] >= 10 and obs[s][h][1] is not None]
        got = [(t.near(a, o), t.near(b, o), t.near(a, b)) for a, b, o in new]
        rows += [(s, *x) for x in got]
        print(f"   {s:6} of {len(got)}: HRRR {sum(x[0] for x in got)}, Weather Service {sum(x[1] for x in got)}; they part in {sum(not x[2] for x in got)}, HRRR right in {sum(x[0] for x in got if not x[2])} of those")
    a, b = (sum(r[i] for r in rows) for i in (1, 2))
    worse = [s for s in t.ONE if (x := [r for r in rows if r[0] == s]) and sum(r[1] - r[2] for r in x) / len(x) > 0.05]
    print(f"A. of {len(rows)}: HRRR {a}, Weather Service {b}; over 5 points down at {worse} ->", "PASSES" if b >= a and not worse else "fails")
    same, apart = [r[1] for r in rows if r[3]], [r[1] for r in rows if not r[3]]
    print(f"B. HRRR right in {sum(same)} of {len(same)} together, {sum(apart)} of {len(apart)} apart ->",
          "PASSES" if sum(same) >= 0.85 * len(same) and sum(apart) <= 0.6 * len(apart) and len(apart) >= 40 else "fails")


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))


# RESULT (run once, Dec 23 2026; rule 6598f19, code 915b7fa). 578 December hours at seven stations. A: HRRR right in 507, the Weather Service in 432, over 5 points down at five stations: FAILS.
# B: where the two agreed HRRR was right in 424 of 474 (89%), where they parted in 83 of 104 (80%): FAILS, so a disagreement is not a warning either. At Alta they parted in 28 hours and HRRR was right in
#   all 28. The Weather Service draws wind near the ground (10 m), which bends into the canyons; HRRR's is 80 m up. One half-December, one issue an evening.
