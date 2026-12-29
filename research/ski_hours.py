#!/usr/bin/env python3
"""Is the hour-by-hour shape of a ski morning, 9 am to 1 pm, real enough to show? Rules: research/PLAN.md section 82; the result: research/backtest.md.

  DIR holds hrrr_00z.csv.gz and stations3.csv.gz (project files, storm-map-wind/) and stations.csv.gz (go-day-wind/)
  python3 research/ski_hours.py pull DIR              HRRR's direct sun and the sunshine stations' files, into DIR/sun.json and DIR/crn/
  python3 research/ski_hours.py count DIR             days in hand; no forecast is set beside a reading
  python3 research/ski_hours.py try DIR               the scoring on made-up mornings: a perfect forecast, and one with no idea
  python3 research/ski_hours.py read DIR --reviewed
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import random
import statistics as st
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "pipeline"), str(HERE)]
import app_light as al  # noqa: E402
import app_wind as aw  # noqa: E402
import light_check as lc  # noqa: E402
import storm_map_wind as sm  # noqa: E402
import top_wind_winters as w  # noqa: E402

UTC, MT, H, D1 = dt.timezone.utc, al.MT, dt.timedelta(hours=1), dt.timedelta(1)
STAMPS, EARLY, LATE = range(9, 14), (9, 10), (12, 13)
CALL, MOVED = 5, 2.5                                     # mph
WINTERS = range(2023, 2027)                              # the light's
CRN = "https://www.ncei.noaa.gov/pub/data/uscrn/products/hourly02/{y}/CRNH0203-{y}-{s}.txt"
CALLS, WEEKS, RIGHT, OVER, STATION = 60, 25, 0.60, 0.15, 15
DRAWS, SEED = 1000, 82


def winter(d):
    return d.year + (d.month == 12)


def week(d):
    return d - dt.timedelta(d.weekday())


# ---- light
def light_days():
    for y in WINTERS:
        d = dt.date(y - 1, 12, 1)
        while d <= dt.date(y, 3, 31):
            yield d
            d += D1


def local(d, h):
    return dt.datetime.combine(d, dt.time(h), MT).astimezone(UTC)


def one(job):
    d, h = job
    t, run = local(d, h), dt.datetime.combine(d, dt.time(0), UTC)
    for go in range(4):
        try:
            x = al.read(run, int((t - run) / H), lc.STATIONS, {"beam": ("VBDSF", "surface")})
            return f"{d} {h}", x and x["beam"]
        except Exception as e:  # noqa: BLE001  a cut transfer; tried again
            why = e
    return f"{d} {h}", f"failed: {why}"


def pull(out):
    path = out / "sun.json"
    got = json.loads(path.read_text()) if path.exists() else {}
    jobs = [(d, h) for d in light_days() for h in STAMPS if not isinstance(got.get(f"{d} {h}"), dict)]
    with cf.ProcessPoolExecutor(12) as pool:
        for n, (k, v) in enumerate(pool.map(one, jobs, chunksize=4), 1):
            got[k] = v
            if n % 200 == 0 or n == len(jobs):
                path.write_text(json.dumps(got))
    print(len(got), "stamps;", sum(not isinstance(v, dict) for v in got.values()), "without a forecast")
    (out / "crn").mkdir(exist_ok=True)
    for s in lc.STATIONS:
        for y in range(WINTERS[0] - 1, WINTERS[-1] + 1):
            p = out / "crn" / f"{y}-{s}.txt"
            if not p.exists():
                p.write_text(w.get(CRN.format(y=y, s=s)))


def sunshine(out):
    """{(station, day, local hour the hour ends): beam}, quality flag good, shade hours left out."""
    got, best = {}, {}
    for s, p in lc.STATIONS.items():
        for y in range(WINTERS[0] - 1, WINTERS[-1] + 1):
            for line in (out / "crn" / f"{y}-{s}.txt").read_text().splitlines():
                x = line.split()
                t = dt.datetime.strptime(x[1] + x[2], "%Y%m%d%H%M").replace(tzinfo=UTC)
                m = t.astimezone(MT)
                if m.month in (12, 1, 2, 3) and winter(m.date()) in WINTERS and m.hour in STAMPS[1:] and x[14] == "0" and float(x[13]) >= 0:
                    b = lc.beam(float(x[13]), t, p)
                    got[s, m.date(), m.hour] = b
                    k = s, winter(m.date()), t.hour
                    best[k] = max(best.get(k, 0), b)
    return {k: b for k, b in got.items() if best[k[0], winter(k[1]), local(k[1], k[2]).hour] >= al.SHINES}


def light(out):
    """{station: {day: {hour: (forecast flat, measured flat)}}}, days with all four hours the station can see."""
    sun, real, days = json.loads((out / "sun.json").read_text()), sunshine(out), {}
    for s in lc.STATIONS:
        for d in light_days():
            x = {}
            for h in STAMPS[1:]:
                ends = [sun.get(f"{d} {k}") for k in (h - 1, h)]
                if (s, d, h) in real and all(isinstance(e, dict) for e in ends):
                    x[h] = sum(e[s] for e in ends) / 2 < al.SHINES, real[s, d, h] < al.SHINES
            if len(x) == 4:
                days.setdefault(s, {})[d] = x
    return days


def light_calls(days):
    """[(station, day, way, score, usual)]: way +1 when the flat hours come first on the whole."""
    out = []
    for s, by in days.items():
        for d, x in by.items():
            pairs = [(a, b) for a in x for b in x if x[a][0] and not x[b][0]]           # (called flat, called sunny)
            if not pairs:
                continue
            others = [y for e, y in by.items() if winter(e) != winter(d)]
            if not others:
                continue
            hit = lambda y, a, b: y[a][1] and not y[b][1]  # noqa: E731

            def habit(a, b):                         # 0 when the two were alike that day; else how often they stood this way when they differed
                split = [hit(y, a, b) for y in others if y[a][1] != y[b][1]]
                return st.mean(split) if x[a][1] != x[b][1] and split else 0
            out.append((s, d, 1 if sum(b - a for a, b in pairs) > 0 else -1, st.mean(hit(x, a, b) for a, b in pairs),
                        st.mean(habit(a, b) for a, b in pairs), None, st.mean(hit(x, b, a) for a, b in pairs)))
    return out


# ---- wind
def wind(out):
    """{mountain: {day: (forecast late less early, measured, day's gust 5 to 5, 9 to 1's gust)}}"""
    fc = sm.forecasts(out / "hrrr_00z.csv.gz")
    rows = w.stations(out / "stations.csv.gz") | w.stations(out / "stations3.csv.gz")
    days = {}
    for k, (station, _) in sm.HILLS.items():
        hours = w.clean(w.hourly(rows[station]))
        cell = fc[k + "-wind" if k + "-wind" in fc else k + "-top"]
        for d, x in cell.items():
            at = {h: local(d, h) for h in range(5, 18)}
            if not all(at[h] in x and at[h] in hours for h in EARLY + LATE):
                continue
            by = aw.TOPS[k]["by"]
            f, m = ((st.mean(v(at[h]) for h in LATE) - st.mean(v(at[h]) for h in EARLY)) for v in (lambda t: x[t][0] * by, lambda t: hours[t]["mph"]))
            gust = [max((hours[at[h]]["gust"] for h in hs if at[h] in hours), default=None) for hs in (range(5, 18), STAMPS)]
            days.setdefault(k, {})[d] = f, m, *gust
    return days


def wind_calls(days):
    out = []
    for k, by in days.items():
        for d, (f, m, *_) in by.items():
            if abs(f) < CALL:
                continue
            way = 1 if f > 0 else -1
            moved = [x[1] * way > 0 for e, x in by.items() if winter(e) != winter(d) and abs(x[1]) >= MOVED]
            if moved:
                out.append((k, d, way, float(m * way >= MOVED), st.mean(moved) if abs(m) >= MOVED else 0, abs(f), float(m * way <= -MOVED)))
    return out


# ---- the reading
def verdict(calls):
    weeks = {}
    for c in calls:
        weeks.setdefault(week(c[1]), []).append(c)
    n, right = len(calls), st.mean(c[3] for c in calls) if calls else 0
    if n < CALLS or len(weeks) < WEEKS:
        return "Too few", f"{n} calls in {len(weeks)} weeks"
    usual = st.mean(c[4] for c in calls)
    rng, keys = random.Random(SEED), sorted(weeks)
    draws = []
    for _ in range(DRAWS):
        x = [c for _ in keys for c in weeks[rng.choice(keys)]]
        draws.append(st.mean(c[3] - c[4] for c in x))
    draws.sort()
    sure = sum(x > 0 for x in draws) / DRAWS
    own = {}
    for c in calls:
        own.setdefault(c[0], []).append(c[3] - c[4])
    big = [st.mean(x) > 0 for x in own.values() if len(x) >= STATION]
    word = "Not shown" if sure < 0.95 or right <= st.mean(c[6] for c in calls) else "Holds" if right >= RIGHT and right - usual >= OVER and big and sum(big) * 3 >= 2 * len(big) else "Leans"
    return word, (f"{n} calls in {len(weeks)} weeks; right {right:.3f}, the usual {usual:.3f}, over it by {right - usual:+.3f} ({draws[50]:+.3f} to {draws[949]:+.3f}), "
                  f"above 0 in {sure:.1%} of redraws; over the usual at {sum(big)} of {len(big)} stations")


def table(name, calls):
    word, line = verdict(calls)
    print(f"\n{name}: {word}. {line}")
    groups = [(s, [c for c in calls if c[0] == s]) for s in sorted({c[0] for c in calls})]
    groups += [("later is " + ("windier" if name == "WIND" else "sunnier"), [c for c in calls if c[2] > 0]), ("later is " + ("calmer" if name == "WIND" else "flatter"), [c for c in calls if c[2] < 0])]
    if name == "WIND":
        groups.append(("10 mph or more", [c for c in calls if c[5] >= 10]))
    groups += [(f"winter {y}", [c for c in calls if winter(c[1]) == y]) for y in sorted({winter(c[1]) for c in calls})]
    for g, x in groups:
        if x:
            print(f"  {g:24}{len(x):4} calls   right {st.mean(c[3] for c in x):.2f}   usual {st.mean(c[4] for c in x):.2f}   the other way {st.mean(c[6] for c in x):.2f}")


def made_up(kind):
    """Mornings nobody measured, to see that a perfect forecast holds and an idle one doesn't."""
    r = random.Random(kind)
    wind_, light_ = {}, {}
    for d in light_days():
        for k in sm.HILLS:
            m = r.gauss(1, 6)
            wind_.setdefault(k, {})[d] = (m if kind == "perfect" else r.gauss(1, 6)), m, 0, 0
        for s in lc.STATIONS:
            real, idle = [[r.random() < p for p in (.6, .5, .4, .3)] for _ in "ab"]
            light_.setdefault(s, {})[d] = {h: ((real if kind == "perfect" else idle)[i], real[i]) for i, h in enumerate(STAMPS[1:])}
    return wind_, light_


def main():
    what, *rest = sys.argv[1:]
    out = pathlib.Path(rest[0])
    if what == "pull":
        return pull(out)
    if what == "try":
        for kind in ("perfect", "idle"):
            a, b = made_up(kind)
            print(kind, "| wind", *verdict(wind_calls(a)), "| light", *verdict(light_calls(b)))
        return None
    a, b = wind(out), light(out)
    if what == "count":
        for name, x in (("wind", a), ("light", b)):
            print(name, {k: len(v) for k, v in x.items()})
        print("forecast calls:", {k: sum(abs(v[0]) >= CALL for v in x.values()) for k, x in a.items()}, {k: sum(len({f for f, _ in v.values()}) == 2 for v in x.values()) for k, x in b.items()})
        return None
    if what != "read" or "--reviewed" not in rest:
        raise SystemExit("read needs --reviewed: the rules and this file are checked by another model first")
    table("WIND", wind_calls(a))
    quiet = [abs(v[1]) >= CALL for x in a.values() for v in x.values() if abs(v[0]) < CALL]
    print(f"  no call: {len(quiet)} days, the wind changed by {CALL}+ on {st.mean(quiet):.2f} of them")
    for k, x in a.items():
        g = [v for v in x.values() if v[2] is not None and v[3] is not None]
        big = [v for v in g if v[2] >= 35]
        print(f"  {k}: day gust 35+ on {len(big)} of {len(g)} days; under 35 from 9 to 1 on {sum(v[3] < 35 for v in big)} of those")
    table("LIGHT", light_calls(b))
    return None


if __name__ == "__main__":
    main()
