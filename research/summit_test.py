#!/usr/bin/env python3
"""Can HRRR's wind be used at the mountains that had no test, and does our terrain simulation spread it across a mountain?
  python3 research/summit_test.py SUMMIT_WIND_CHECKOUT CACHE_DIR

RULES (fixed Dec 23 2026, before any forecast of these days was set beside a reading from these stations)
Seen before: a six-day look (Dec 17 to 22) at eight Jackson and Alta/Snowbird stations and at Storm Peak and Mt Baldy (research/top_wind_check.py, first test),
  and a few readings with no forecast beside them. So the days here stop before Dec 17.
Truth: branch `summit-wind`, wind/. An hour's wind is the mean of the readings within 30 minutes of it, direction weighted by speed; exact 0 is dropped (iced),
  and so is a reading whose speed NOAA failed (X). Forecast: HRRR 80 m wind at the station's nearest cell, 00z runs of Nov 1 to Dec 15 2026, hours 12 to 33 by 3.
Learn on hours before Dec 1, test on hours from Dec 1.

TEST 1, one station a mountain: Steamboat STORM, Alta AMB, Snowbird HDP, Jackson JHS, Snowmass CAALP, Highlands CAHPK, A-Basin CALVP (Loveland Pass, 3 miles
  away; its own summit station CAABT stopped about Dec 12 and is printed only).
  Needs 60 hours to learn and 60 to test, else "too few".
  Speed passes if HRRR times one factor (all measured over all forecast wind, learned in November) misses by at least 10% less than the station's own November mean.
    The pass is called thin if it falls under 10% in more than a quarter of 1,000 redraws of the test days.
  Direction passes if at least 80% of the test hours of 10 mph or more, and at least 30 such hours, are within 45 degrees.
  The two are judged apart: the maps can use a direction without a speed. A stand-in station passes only for "near the mountain".
TEST 2, spread across a mountain: hide one of JHS, JHR, JHBRG, JHTTP (Jackson) or AMB, ALT, CLN, HDP (Alta/Snowbird). From the mountain's other stations, November
  only, learn one factor k = all measured / all predicted. Two predictions for the hidden one in December: `plain` = k x HRRR at its cell; `sim` = k x HRRR x the
  WindNinja speed ratio there for HRRR's direction (research/windninja_stations.csv; between its eight directions, straight-line). For a map of now: `others` = mean of
  the other stations that hour; `live` = median of their readings each divided by its own ratio, times the hidden one's ratio.
  Score: mean miss in mph at each hidden station, averaged over the eight. `sim` passes against `plain`, and `live` against `others`, if it misses at least 10% less, is
  more than 10% worse at no more than two of the eight, and is better in at least 90% of 1,000 redraws of the test days.
  A pass earns a place on the experimental maps as "how strong it is here against there". It is no claim about any one spot's mph.
TEST 3, other models (Aybars, Dec 23 2026: "identify if there are any other models that would make good additions or considerations for our blend"; rules added the
  same day, before any reading was set beside any model in this file). At the stations of test 1 that have enough hours (CAABT left out), same runs, hours, learning and test days, one factor a
  model and station learned in November:
    rrfs  NOAA's RRFS, 3 km, 80 m wind        nbm  National Blend, 2.5 km, 10 m wind        euro  ECMWF IFS open data, 0.25 degrees (about 15 miles), 100 m wind
  Hours with HRRR and all three only. A model `joins` if the plain mean of factored HRRR and factored it misses at least 5% less than factored HRRR, averaged over the
  stations, is more than 10% worse at no more than one of them, and is better in at least 90% of redraws. It `replaces` HRRR if it does that alone by 10%. Three models
  are tried, so one narrow pass is not a finding. `euro` is also asked if it can carry the maps past HRRR's 48 hours: only as a direction (test 1's direction line).
  Direction: share within 45 degrees, each model's own.
  hrdps, Canada's 2.5 km model, 80 m wind, reaches Jackson only and its server keeps 30 days: runs of Nov 25 to Dec 15 at JHS, factors learned on the other two of three
  one-week blocks, beside HRRR treated the same way. One station and three weeks: printed, decides nothing.
RESULT: see the end of this file.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import math
import pathlib
import random
import statistics as st
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import app_light as al  # noqa: E402
import app_maps as am  # noqa: E402
import summit_wind as sw  # noqa: E402
from app_wind import wind  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
RUNS = [dt.datetime(2026, 11, 1, tzinfo=UTC) + dt.timedelta(k) for k in range(45)]
LEADS, CUT = range(12, 34, 3), dt.datetime(2026, 12, 1, tzinfo=UTC)
ONE = {"STORM": "Steamboat", "AMB": "Alta", "HDP": "Snowbird", "JHS": "Jackson", "CAALP": "Snowmass", "CAHPK": "Highlands", "CALVP": "A-Basin (Loveland Pass)",
       "CAABT": "A-Basin summit, printed only"}
SPREAD = {"Jackson": ("JHS", "JHR", "JHBRG", "JHTTP"), "Alta/Snowbird": ("AMB", "ALT", "CLN", "HDP")}
POINTS = {s: {"lat": sw.STATIONS[s][3], "lon": sw.STATIONS[s][4]} for s in dict.fromkeys([*ONE, *SPREAD["Jackson"], *SPREAD["Alta/Snowbird"]])}


def near(a, b):
    return abs((a - b + 180) % 360 - 180) <= 45


def measured(folder):
    """{station: {hour: (mph, direction or None)}}."""
    got = {s: {} for s in POINTS}
    for path in sorted((folder / "wind").glob("20*.csv")):
        for r in csv.DictReader(path.open()):
            if r["station"] not in got or r["mph"] == "" or r["flags"][0] == "X":
                continue
            t = dt.datetime.fromisoformat(r["time_utc"].replace("Z", "+00:00"))
            for h in {(t + H / 2).replace(minute=0, second=0), (t - H / 2).replace(minute=0, second=0) + H}:
                if abs(h - t) <= H / 2:
                    got[r["station"]].setdefault(h, []).append((float(r["mph"]), math.radians(float(r["dir"])) if r["dir"] else None))
    out = {}
    for s, hours in got.items():
        out[s] = {}
        for h, x in hours.items():
            if mph := sum(a for a, _ in x) / len(x):
                w = [(a, b) for a, b in x if b is not None]
                out[s][h] = mph, math.degrees(math.atan2(sum(a * math.sin(b) for a, b in w), sum(a * math.cos(b) for a, b in w))) % 360 if w else None
    return out


def pull(job):
    run, f, cache = job
    path = cache / f"summit-{run:%m%d}-{f}.json"
    if not path.exists():
        got = al.read(run, f, POINTS, {x: (f"{x.upper()}GRD", "80 m above ground") for x in "uv"})
        path.write_text(json.dumps(got))
    return run + f * H, json.loads(path.read_text())


def forecasts(cache):
    """{(hour, station): (mph, direction)}."""
    cache.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as pool:
        got = list(pool.map(pull, [(r, f, cache) for r in RUNS for f in LEADS]))
    return {(t, s): wind(x["u"][s], x["v"][s], p["lon"]) for t, x in got if x for s, p in POINTS.items()}


def ratios():
    table = {(r["station"], int(r["input_dir"])): float(r["speed_ratio"]) for r in csv.DictReader((ROOT / "research/windninja_stations.csv").open())}

    def at(s, way):
        i, w = int(way // 45) * 45 % 360, way % 45 / 45
        return table[s, i] * (1 - w) + table[s, (i + 45) % 360] * w
    return at


def redraws(rows, better, n=1000):
    """Share of redraws of whole test days (a run's hours stay together) in which better(rows) holds."""
    days = {}
    for r in rows:
        days.setdefault((r[0] - 12 * H).date(), []).append(r)
    keys, rng = sorted(days), random.Random(1)
    return sum(better([r for d in rng.choices(keys, k=len(keys)) for r in days[d]]) for _ in range(n)) / n


def test_one(obs, fc):
    print("TEST 1, one station a mountain")
    for s, name in ONE.items():
        rows = [(t, *fc[t, s], *obs[s][t]) for t in sorted(obs[s]) if (t, s) in fc]
        old, new = [r for r in rows if r[0] < CUT], [r for r in rows if r[0] >= CUT]
        print(f"{name} ({s}): {len(old)} hours to learn, {len(new)} to test")
        if len(old) < 60 or len(new) < 60:
            print("   too few")
            if len(old) < 20 or len(new) < 20:
                continue
        k, mean = sum(r[3] for r in old) / sum(r[1] for r in old), st.mean(r[3] for r in old)
        off = lambda x, f: sum(abs(f(r) - r[3]) for r in x) / len(x)  # noqa: E731
        won = lambda x: off(x, lambda r: r[1] * k) <= 0.9 * off(x, lambda r: mean)  # noqa: E731
        way = [near(r[2], r[4]) for r in new if r[3] >= 10 and r[4] is not None]
        print(f"   factor {k:.2f}; November mean {mean:.0f}, December {st.mean(r[3] for r in new):.0f}, most {max(r[3] for r in new):.0f}")
        print(f"   miss: factored {off(new, lambda r: r[1] * k):.1f}, as forecast {off(new, lambda r: r[1]):.1f}, November mean {off(new, lambda r: mean):.1f}"
              f" -> speed {'PASSES' if won(new) else 'fails'} (holds in {redraws(new, won):.0%} of redraws)")
        print(f"   direction within 45: {sum(way)} of {len(way)} -> {'PASSES' if len(way) >= 30 and sum(way) >= 0.8 * len(way) else 'fails'}")


def test_two(obs, fc, ratio):
    print("TEST 2, spread across a mountain")
    miss, rows = {}, []
    for group in SPREAD.values():
        for x in group:
            rest = [s for s in group if s != x]
            learn = [(obs[s][t][0], fc[t, s][0], fc[t, s][0] * ratio(s, fc[t, s][1])) for s in rest for t in obs[s] if t < CUT and (t, s) in fc]
            kp, ks = sum(a for a, *_ in learn) / sum(b for _, b, _ in learn), sum(a for a, *_ in learn) / sum(c for *_, c in learn)
            for t in sorted(obs[x]):
                now = [(obs[s][t][0], ratio(s, fc[t, x][1])) for s in rest if t in obs[s]] if (t, x) in fc else []
                if t < CUT or not now:
                    continue
                v, way = fc[t, x]
                est = {"plain": kp * v, "sim": ks * v * ratio(x, way), "others": st.mean(a for a, _ in now), "live": st.median(a / b for a, b in now) * ratio(x, way)}
                rows.append((t, x, {n: abs(e - obs[x][t][0]) for n, e in est.items()}))
    stations = list(dict.fromkeys(r[1] for r in rows))

    def score(data, n):
        return {s: st.mean(m) for s in stations if (m := [r[2][n] for r in data if r[1] == s])}
    for s in stations:
        miss[s] = {n: score(rows, n)[s] for n in ("plain", "sim", "others", "live")}
        mean = st.mean(obs[s][t][0] for t, x, _ in rows if x == s)
        print(f"   {s:6} {sum(r[1] == s for r in rows):3} hours, mean {mean:4.1f}; miss " + ", ".join(f"{n} {v:.1f}" for n, v in miss[s].items()))
    for new, old in (("sim", "plain"), ("live", "others")):
        a, b = st.mean(miss[s][new] for s in stations), st.mean(miss[s][old] for s in stations)
        worse = [s for s in stations if miss[s][new] > 1.1 * miss[s][old]]
        share = redraws(rows, lambda d: st.mean(score(d, new).values()) < st.mean(score(d, old).values()))
        ok = len(stations) == 8 and a <= 0.9 * b and len(worse) <= 2 and share >= 0.9
        print(f"   {new} {a:.1f} against {old} {b:.1f} ({a / b - 1:+.0%}); more than 10% worse at {worse}; better in {share:.0%} of redraws -> {'PASSES' if ok else 'fails'}")


RRFS = "https://noaa-rrfs-ops-pds.s3.amazonaws.com/rrfs.{d:%Y%m%d}/{d:%H}/rrfs.t{d:%H}z.2dfld.3km.f{f:03d}.conus.grib2"        # HRRR's own grid
NBM = "https://noaa-nbm-grib2-pds.s3.amazonaws.com/blend.{d:%Y%m%d}/{d:%H}/core/blend.t{d:%H}z.core.f{f:03d}.co.grib2"
EURO = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p25/oper/{d:%Y%m%d%H}0000-{f}h-oper-fc"
CANADA = ("https://dd.weather.gc.ca/{d:%Y%m%d}/WXO-DD/model_hrdps/continental/2.5km/{d:%H}/{f:03d}/"
          "{d:%Y%m%d}T{d:%H}Z_MSC_HRDPS_{v}_AGL-80m_RLatLon0.0225_PT{f:03d}H.grib2")
FIRST_HRDPS = dt.datetime(2026, 11, 25, tzinfo=UTC)
MPH = 2.23694


def spot(blob, points):
    v, lat, lon, _ = am.grib(blob)
    return {s: float(v.flat[am.nearest(lat, lon, p)]) for s, p in points.items()}


def rrfs(run, f):
    x = al.read(run, f, POINTS, {c: (f"{c.upper()}GRD", "80 m above ground") for c in "uv"}, RRFS)
    return x and {s: wind(x["u"][s], x["v"][s], p["lon"]) for s, p in POINTS.items()}


def nbm(run, f):
    x = al.read(run, f, POINTS, {"mph": ("WIND", "10 m above ground"), "way": ("WDIR", "10 m above ground")}, NBM)
    return x and {s: (x["mph"][s] * MPH, x["way"][s] % 360) for s in POINTS}


def euro(run, f):
    url = EURO.format(d=run, f=f)
    index = am.get(url + ".index")
    if index is None:
        return None
    at = {r["param"]: (r["_offset"], r["_offset"] + r["_length"] - 1) for r in map(json.loads, index.decode().splitlines()) if r["param"] in ("100u", "100v")}
    u, v = (spot(am.get(url + ".grib2", at[c]), POINTS) for c in ("100u", "100v"))
    return {s: (math.hypot(u[s], v[s]) * MPH, math.degrees(math.atan2(-u[s], -v[s])) % 360) for s in POINTS}


def hrdps(run, f):
    got = [am.get(CANADA.format(d=run, f=f, v=v)) for v in ("WIND", "WDIR")] if run >= FIRST_HRDPS else [None]
    if None in got:
        return None
    mph, way = (spot(b, {"JHS": POINTS["JHS"]})["JHS"] for b in got)
    return {"JHS": (mph * MPH, way % 360)}


def others(cache):
    """{model: {(hour, station): (mph, direction)}}. A run a server no longer has is left out; the count is printed."""
    def one(job):
        model, run, f = job
        path = cache / f"{model.__name__}-{run:%m%d}-{f}.json"
        if not path.exists():
            path.write_text(json.dumps(model(run, f)))
        return model.__name__, run + f * H, json.loads(path.read_text())
    out, gone = {m.__name__: {} for m in (rrfs, nbm, euro, hrdps)}, {}
    with cf.ThreadPoolExecutor(8) as pool:
        for m, t, x in pool.map(one, [(m, r, f) for m in (rrfs, nbm, euro, hrdps) for r in RUNS for f in LEADS]):
            if x:
                out[m] |= {(t, s): tuple(v) for s, v in x.items()}
            else:
                gone[m] = gone.get(m, 0) + 1
    print("forecast hours not on the server:", gone)
    return out


def test_three(obs, fc, more):
    print("TEST 3, other models beside HRRR")
    models, rows, ways = {"hrrr": fc} | {m: more[m] for m in ("rrfs", "nbm", "euro")}, [], []
    for s in ONE:
        have = [t for t in sorted(obs[s]) if all((t, s) in x for x in models.values())]
        old, new = [t for t in have if t < CUT], [t for t in have if t >= CUT]
        if s == "CAABT" or len(old) < 60 or len(new) < 60:
            continue
        k = {m: sum(obs[s][t][0] for t in old) / sum(x[t, s][0] for t in old) for m, x in models.items()}
        for t in new:
            est = {m: k[m] * x[t, s][0] for m, x in models.items()}
            est |= {f"hrrr+{m}": (est["hrrr"] + est[m]) / 2 for m in ("rrfs", "nbm", "euro")}
            rows.append((t, s, {m: abs(e - obs[s][t][0]) for m, e in est.items()}))
            if obs[s][t][0] >= 10 and obs[s][t][1] is not None:
                ways.append((s, {m: near(x[t, s][1], obs[s][t][1]) for m, x in models.items()}))
        print(f"   {s:6} {len(new):3} hours; factors " + ", ".join(f"{m} {v:.2f}" for m, v in k.items()))
    stations = list(dict.fromkeys(r[1] for r in rows))

    def score(data, n):
        return {s: st.mean(m) for s in stations if (m := [r[2][n] for r in data if r[1] == s])}
    base = score(rows, "hrrr")
    for n in rows[0][2]:
        x = score(rows, n)
        a, b = st.mean(x.values()), st.mean(base.values())
        worse = [s for s in stations if x[s] > 1.1 * base[s]]
        share = redraws(rows, lambda d: st.mean(score(d, n).values()) < st.mean(score(d, "hrrr").values()))
        bar = 0.95 if "+" in n else 0.9
        word = "" if n == "hrrr" else (" -> " + ("PASSES" if a <= bar * b and len(worse) <= 1 and share >= 0.9 else "fails"))
        print(f"   {n:10} {a:.2f} ({a / b - 1:+.0%}) " + " ".join(f"{s} {v:.1f}" for s, v in x.items()) + f"; more than 10% worse at {worse}; better in {share:.0%}{word}")
    for s in stations:
        w = [x for z, x in ways if z == s]
        print(f"   direction {s:6} of {len(w)}: " + ", ".join(f"{m} {sum(x[m] for x in w)}" for m in models))
    print("   Canada's model at JHS, three one-week blocks (decides nothing)")
    have = [t for t in sorted(obs["JHS"]) if (t, "JHS") in more["hrdps"] and (t, "JHS") in fc]
    week, both = (lambda t: ((t - 12 * H) - FIRST_HRDPS).days // 7), {"hrrr": fc, "hrdps": more["hrdps"]}
    miss = {"hrrr": [], "hrdps": [], "mean": []}
    for t in have:
        rest = [u for u in have if week(u) != week(t)]
        est = {m: x[t, "JHS"][0] * sum(obs["JHS"][u][0] for u in rest) / sum(x[u, "JHS"][0] for u in rest) for m, x in both.items()}
        for m, e in (est | {"mean": st.mean(est.values())}).items():
            miss[m].append(abs(e - obs["JHS"][t][0]))
    way = [t for t in have if obs["JHS"][t][0] >= 10 and obs["JHS"][t][1] is not None]
    print(f"   {len(have)} hours; miss " + ", ".join(f"{m} {st.mean(v):.1f}" for m, v in miss.items())
          + f"; within 45 of {len(way)}: " + ", ".join(f"{m} {sum(near(x[t, 'JHS'][1], obs['JHS'][t][1]) for t in way)}" for m, x in both.items()))


def main(folder, cache):
    obs, fc = measured(folder), forecasts(cache)
    more = others(cache)
    test_one(obs, fc)
    test_two(obs, fc, ratios())
    test_three(obs, fc, more)


if __name__ == "__main__":
    main(*map(pathlib.Path, sys.argv[1:3]))

# RESULT (run once, Dec 23 2026, on 407 hours of NOAA's archive; code 2e2a072, rules 3ed13b5 and e0f25d7). A December day set of 86 to 123 hours a station.
# Test 1, HRRR times one factor. Average miss against the station's November mean's, mph; then direction within 45 degrees at 10 mph or more.
#   Steamboat 4.1 / 4.8 passes, thin (62% of redraws); 64 of 84, fails (76%).      Alta 9.1 / 9.2 fails; 102 of 108 passes.
#   Snowbird 12.7 / 13.4 fails; 87 of 94 passes.                                    Jackson 6.4 / 5.6 fails; 92 of 103 passes.
#   Snowmass 4.5 / 5.4 passes, thin (69%); 49 of 51 passes.                         Highlands 8.7 / 7.9 fails; 38 of 62 fails.
#   A-Basin by Loveland Pass 3.7 / 6.1 passes; 75 of 76 passes. (A-Basin's own summit station, printed only: 6.1 / 5.7 and 62 of 86.)
# Test 2, spread across a mountain: sim 7.4 against plain 9.0 (-18%), live 6.7 against others 9.2 (-27%); each more than 10% worse only at Raymer; better in every
#   redraw. Both pass. Much of sim's gain is at sheltered spots (Bridger, Collins), where HRRR alone blows far too hard: without those two it is about 8%. Two areas only, with
#   HRRR alone, not the HRRR and NBM mean. The review found a ratio that ignores wind direction does as well (7.41): the simulation shows which spots are windy, not that it knows how
#   that changes with direction.
# Test 3: average miss over the seven stations, mph: HRRR 7.03, RRFS 6.73, NBM 6.57, Euro 8.08; mean of HRRR and RRFS 6.56 (-7%, passes), of HRRR and NBM 6.18
#   (-12%, passes), of HRRR and Euro 6.72 (fails). Nothing replaces HRRR alone. An earlier unreviewed six-day look, not in the repo, had NBM making things worse with one factor shared by a
#   mountain's stations. Here each station has its own, and NBM needs very different ones (0.92 at Snowmass, 3.45 at Hidden Peak): use it only where there is a station to correct it by.
#   Euro's direction: 12 of 103 at Jackson, 60 of 108 at Alta, 57 of 76 at Loveland Pass: under 80% everywhere but Steamboat (68 of 84), so it can't carry the maps past 48 hours.
#   Canada's model at Jackson: miss 4.8 against HRRR's 5.9, direction 130 and 132 of 144.
# Looked at afterwards, so descriptions, not tests: HRRR and NBM together missed by less than the November mean at every station but Alta (9.2, level). Called as under 10, 10 to 25,
#   or 25 and up, they were right in 498 of 779 hours and two steps off in 10. They under-call the strong hours at most places: 8 of Alta's 40 hours at 25+ were called
#   25+, 14 of Snowbird's 55, 2 of Loveland Pass's 10, none of Snowmass's 5, 11 of Highlands' 18, against 12 of Jackson's 14 and 4 of Steamboat's 5. The review found these three words do
#   no better than the November mean's at Alta and Jackson. Adding RRFS as a third gave 6.12, no real gain.
# Zeros: an hour is dropped when its mean is 0, as in research/top_wind_check.py; a 0 among other readings of the hour is averaged in. The review found no verdict changes either way.
# Limits: one fall and one half-December; every third hour; forecasts 12 to 33 hours old; the station's own spot, not the whole ridge.
