#!/usr/bin/env python3
"""Which HRRR wind is closest to the wind measured on top of our mountains?   python3 research/top_wind_check.py CACHE_DIR [--longer]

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

SECOND TEST, --longer (rules fixed Dec 23 2026, after the first test was read and before these days were)
The first test: the free wind ran 12 to 17 mph too strong in Colorado and Utah's was close; 80 m was nearest but beat no station's own mean.
Can the 80 m wind be used once each hill's own lean is taken out? Copper and Berthoud Pass only: the others have no open archive.
Truth: the Iowa archive of the same two stations, same half-hour rule. Runs: 00z of every day Nov 1 to Dec 15 2026, same hours.
Learn on hours before Dec 1: one factor a hill, all measured wind over all forecast wind. Test on hours from Dec 1.
Passes if the factored wind misses by at least 10% less than the hill's own November mean does, at both hills. Then the app may show it at those two
  hills only. Printed beside it, deciding nothing: hours of 25 mph or more caught (forecast 20 or more), and the same way within 45 degrees.
RESULT: see the end of this file.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import app_light as al  # noqa: E402
from app_wind import MPH, wind  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
STATIONS = {"KCCU": (39.47523, -106.15228, 3666), "K0CO": (39.79453, -105.76393, 3803), "STORM": (40.455, -106.744, 3210),
            "AMB": (40.5677, -111.6374, 3373), "JHR": (43.603815, -110.855884, 2943)}
DECIDE = ("KCCU", "K0CO", "STORM", "AMB")
RUNS = [dt.datetime(2026, 12, d, tzinfo=UTC) for d in range(17, 23)]
LEADS = range(12, 34, 3)
PRS = al.HRRR.replace("wrfsfcf", "wrfprsf")
LEVELS = (625, 650, 675, 700)


def level(m):
    """The pressure level nearest a height, standard atmosphere."""
    p = 1013.25 * (1 - 2.25577e-5 * m) ** 5.25588
    return min(LEVELS, key=lambda x: abs(x - p))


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


def iowa(name):
    """{time: (mph, way)} from the Iowa archive."""
    q = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=" + name[1:] + "&data=sknt&data=drct&year1=2026&month1=11&day1=1&year2=2026&month2=12"
         "&day2=17&tz=Etc/UTC&format=onlycomma&missing=M")
    near = {}
    for line in urllib.request.urlopen(q, timeout=60).read().decode().splitlines()[1:]:
        _, when, kt, way = line.split(",")
        t = dt.datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)
        for h in {(t + H / 2).replace(minute=0), (t - H / 2).replace(minute=0) + H}:
            if kt != "M" and abs(h - t) <= H / 2:
                near.setdefault(h, []).append((float(kt) * 1.150779, None if way == "M" else math.radians(float(way))))
    out = {}
    for h, x in near.items():
        if mph := sum(a for a, _ in x) / len(x):
            w = [(a, b) for a, b in x if b is not None]
            out[h] = mph, math.degrees(math.atan2(sum(a * math.sin(b) for a, b in w), sum(a * math.cos(b) for a, b in w))) % 360 if w else None
    return out


def mast(job):
    run, f, cache = job
    path = cache / f"mast-{run:%m%d}-{f}.json"
    if not path.exists():
        points = {c: {"lat": STATIONS[c][0], "lon": STATIONS[c][1]} for c in ("KCCU", "K0CO")}
        got = al.read(run, f, points, {x: (f"{x.upper()}GRD", "80 m above ground") for x in "uv"})
        path.write_text(json.dumps(got))
    return run + f * H, json.loads(path.read_text())


def longer(cache):
    cache.mkdir(parents=True, exist_ok=True)
    runs = [dt.datetime(2026, 11, 1, tzinfo=UTC) + dt.timedelta(k) for k in range(45)]
    with cf.ThreadPoolExecutor(8) as pool:
        fc = {t: x for t, x in pool.map(mast, [(r, f, cache) for r in runs for f in LEADS]) if x}
    cut = dt.datetime(2026, 12, 1, tzinfo=UTC)
    for c in ("KCCU", "K0CO"):
        obs = iowa(c)
        time.sleep(5)          # Iowa refuses quick repeats
        rows = [(t, *wind(fc[t]["u"][c], fc[t]["v"][c], STATIONS[c][1]), *obs[t]) for t in sorted(set(fc) & set(obs))]
        old, new = [r for r in rows if r[0] < cut], [r for r in rows if r[0] >= cut]
        k, mean = sum(r[3] for r in old) / sum(r[1] for r in old), sum(r[3] for r in old) / len(old)
        off = lambda f: sum(abs(f(r) - r[3]) for r in new) / len(new)  # noqa: E731
        windy = [r for r in new if r[3] >= 25]
        said = [r for r in new if r[1] * k >= 20]
        way = [abs((r[2] - r[4] + 180) % 360 - 180) <= 45 for r in new if r[3] >= 10 and r[4] is not None]
        print(f"{c}: {len(old)} hours to learn, {len(new)} to test; factor {k:.2f}, November mean {mean:.0f} mph, December {sum(r[3] for r in new) / len(new):.0f}")
        print(f"   miss: factored {off(lambda r: r[1] * k):.1f}, as forecast {off(lambda r: r[1]):.1f}, November mean {off(lambda r: mean):.1f}")
        print(f"   {len(windy)} hours of 25+ measured, {sum(r[1] * k >= 20 for r in windy)} caught; {len(said)} called 20+, {sum(r[3] >= 20 for r in said)} were; way within 45: {sum(way)} of {len(way)}")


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
    (longer if "--longer" in sys.argv else main)(pathlib.Path(sys.argv[1]))

# RESULT, first test (read once, Dec 23 2026). Average miss over the four stations, mph: low 8.3, mast 7.7, free 13.0, the stations' own means 5.9. Nothing beat the
#   own means, so by the rule the app shows none of them as they come. mast's direction was within 45 degrees in 119 of 131 hours; free ran 12 to 17 mph
#   too strong in Colorado and 2 at Alta. HRRR's gust missed by 13.1 against 7.5. Raymer, below Jackson's summit, had the wrong direction every time.
# RESULT, second test (read once, Dec 23 2026). Factored miss against the November mean's, December hours: Copper 4.0 against 4.8 (factor 0.81, 120 hours),
#   Berthoud Pass 6.6 against 9.2 (factor 0.92, 119 hours). Passes at both. Hours of 25+ mph: 4 of 5 and 34 of 43 caught; of hours called 20 or
#   more, 8 of 10 and 45 of 63 were. Direction within 45 degrees: 62 of 75 and 85 of 95. One station each, and fifteen December days.
#   Copper's pass is thin: 17% better, and the review found it under the 10% bar in about a quarter of redrawn sets of days. The test read hours 12 to 33
#   of a run; the app also shows the rest of its 48.
