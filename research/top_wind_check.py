#!/usr/bin/env python3
"""Which HRRR wind is closest to the wind measured on top of our mountains?   python3 research/top_wind_check.py CACHE_DIR

RULES (fixed Dec 23 2026, before any forecast was set beside a measurement)
Truth: the stations on or beside our summits that the NWS API serves: Copper (KCCU, 12,030 ft), Berthoud Pass for Winter Park (K0CO, 12,480 ft), Storm
  Peak at Steamboat (STORM, 10,530 ft) and Mt Baldy at Alta (AMB, 11,070 ft). Raymer at Jackson (JHR, 9,660 ft, below the summit) is printed and decides
  nothing. An hour's wind is the mean of the readings within 30 minutes of it. An hour reading exactly 0 is dropped: an iced vane.
Times: every third hour, 5 am MST to 2 am the next night, forecast by the 00z run (5 pm the evening before), runs of Dec 17 to 22 2026: all the API still holds.
Forecasts, at the station's nearest HRRR cell:
  low     10 m above the model's ground
  mast    80 m above it
  free    the pressure level (625 to 700 mb by 25) nearest the station's height in the standard atmosphere
  flat    no forecast: the station's own mean over these hours
Score: mean miss in mph, averaged over the four stations. The app shows the best of low, mast and free, or `free` when it is within 1 mph of the best
  (it is the smallest to fetch), and shows no wind at all unless that one beats `flat`. Direction, when 10 mph or more was measured: share within 45 degrees.
Gusts: HRRR's surface gust against the measured one, shown in the app only if it beats the station's own mean gust.
Six days are a first look, not a track record: the app says "forecast" and gives no skill claim.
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
STATIONS = {"KCCU": (39.47523, -106.15228, 3666), "K0CO": (39.79453, -105.76393, 3803), "STORM": (40.455, -106.744, 3210),
            "AMB": (40.5677, -111.6374, 3373), "JHR": (43.603815, -110.855884, 2943)}
DECIDE = ("KCCU", "K0CO", "STORM", "AMB")
RUNS = [dt.datetime(2026, 12, d, tzinfo=UTC) for d in range(17, 23)]
LEADS = range(12, 34, 3)
PRS = al.HRRR.replace("wrfsfcf", "wrfprsf")
LEVELS = (625, 650, 675, 700)
MPH = 2.23694


def level(m):
    """The pressure level nearest a height, standard atmosphere."""
    p = 1013.25 * (1 - 2.25577e-5 * m) ** 5.25588
    return min(LEVELS, key=lambda x: abs(x - p))


def wind(u, v, lon):
    """(mph, direction it comes from): HRRR's u and v run along its own grid, turned here to true north."""
    a = math.radians(math.sin(math.radians(38.5)) * (lon + 97.5))
    e, n = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    return math.hypot(u, v) * MPH, math.degrees(math.atan2(-e, -n)) % 360


def measured(name):
    got, end = {}, RUNS[-1] + 34 * H
    while end > RUNS[0]:
        q = f"https://api.weather.gov/stations/{name}/observations?limit=500&start={RUNS[0]:%Y-%m-%dT%H:%M:%SZ}&end={end:%Y-%m-%dT%H:%M:%SZ}"
        rows = json.load(urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "storm-app"}), timeout=60))["features"]
        new = {r["properties"]["timestamp"]: r["properties"] for r in rows}
        if not new.keys() - got.keys():
            break
        got |= new
        end = min(map(dt.datetime.fromisoformat, new)) - dt.timedelta(seconds=1)
    out = {}
    for t in {r + f * H for r in RUNS for f in LEADS}:
        near = [p for s, p in got.items() if abs(dt.datetime.fromisoformat(s) - t) <= H / 2 and p["windSpeed"]["value"] is not None]
        if not near:
            continue
        mph = sum(p["windSpeed"]["value"] for p in near) / len(near) / 1.609344
        if mph == 0:
            continue
        way = [(p["windSpeed"]["value"], math.radians(p["windDirection"]["value"])) for p in near if p["windDirection"]["value"] is not None]
        gust = [p["windGust"]["value"] / 1.609344 for p in near if p["windGust"]["value"]]
        out[t] = mph, way and math.degrees(math.atan2(sum(s * math.sin(a) for s, a in way), sum(s * math.cos(a) for s, a in way))) % 360, max(gust, default=None)
    return out


def pull(job):
    run, f, cache = job
    path = cache / f"{run:%d}-{f}.json"
    if path.exists():
        return run + f * H, json.loads(path.read_text())
    points = {c: {"lat": a, "lon": o} for c, (a, o, _) in STATIONS.items()}
    low = al.read(run, f, points, {"gust": ("GUST", "surface")} | {f"{x}{m}": (f"{x.upper()}GRD", f"{m} m above ground") for x in "uv" for m in (10, 80)})
    free = al.read(run, f, points, {f"{x}{p}": (f"{x.upper()}GRD", f"{p} mb") for x in "uv" for p in sorted({level(m) for *_, m in STATIONS.values()})}, PRS)
    path.write_text(json.dumps(low | free))
    return run + f * H, low | free


def main(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(6) as pool:
        truth = dict(zip(STATIONS, pool.map(measured, STATIONS)))
        fc = dict(pool.map(pull, [(r, f, cache) for r in RUNS for f in LEADS]))
    total = {}
    for c, (_, lon, m) in STATIONS.items():
        hours, kinds = sorted(set(truth[c]) & set(fc)), {"low": 10, "mast": 80, "free": level(m)}
        obs = [truth[c][t] for t in hours]
        mean = sum(o[0] for o in obs) / len(obs)
        print(f"{c}: {len(hours)} hours, measured mean {mean:.0f} mph, most {max(o[0] for o in obs):.0f}; free = {level(m)} mb")
        miss = {"flat": sum(abs(o[0] - mean) for o in obs) / len(obs)}
        for k, z in kinds.items():
            w = [wind(fc[t][f"u{z}"][c], fc[t][f"v{z}"][c], lon) for t in hours]
            miss[k] = sum(abs(a[0] - o[0]) for a, o in zip(w, obs)) / len(obs)
            way = [abs((a[1] - o[1] + 180) % 360 - 180) <= 45 for a, o in zip(w, obs) if o[0] >= 10 and o[1] is not None and o[1] != []]
            print(f"   {k:5} miss {miss[k]:4.1f}  forecast minus measured {sum(a[0] for a in w) / len(w) - mean:+5.1f}  way within 45: {sum(way)} of {len(way)}")
        g = [(fc[t]["gust"][c] * MPH, truth[c][t][2]) for t in hours if truth[c][t][2]]
        if g:
            gm = sum(o for _, o in g) / len(g)
            miss["gust"], miss["flat gust"] = sum(abs(a - o) for a, o in g) / len(g), sum(abs(o - gm) for _, o in g) / len(g)
            print(f"   gust  miss {miss['gust']:4.1f} over {len(g)}, own mean {miss['flat gust']:4.1f}, forecast minus measured {sum(a - o for a, o in g) / len(g):+5.1f}")
        print(f"   flat  miss {miss['flat']:4.1f}")
        if c in DECIDE:
            for k, x in miss.items():
                total.setdefault(k, []).append(x)
    print("four stations:", {k: round(sum(x) / len(x), 1) for k, x in total.items()})


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
