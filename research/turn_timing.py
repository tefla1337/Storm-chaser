#!/usr/bin/env python3
"""How many hours early or late does HRRR turn the wind on top of the Colorado mountains? Rules: research/PLAN.md §57; the result: research/backtest.md.

  DIR holds hrrr_00z.csv.gz, stations.csv.gz and stations3.csv.gz (storm_map_wind.py says how each is made; saved in the project files, storm-map-wind/ and go-day-wind/)
  python3 research/turn_timing.py count DIR     turns on each side alone, never set side by side: what the rules were sized with
  python3 research/turn_timing.py try DIR       the code on made-up forecasts (the stations' own wind, moved a known number of hours); no HRRR wind is read
  python3 research/turn_timing.py read DIR
  python3 research/turn_timing.py after DIR     looks taken after the reading: which turns HRRR leaves out, and what its side is worth around them
"""
import csv
import datetime as dt
import gzip
import math
import pathlib
import random
import statistics as st
import sys

import top_wind_winters as w
from storm_map_wind import HILLS, toward, turn
from top_wind_winters import H, redraws, spells, winter

# the page's speed factor and southwest turn when this was read, Dec 26 2026; app_wind.py may move on
BY = {"winterpark": (0.92, 0), "copper": (0.81, 45), "abasin": (0.87, 0), "steamboat": (0.70, 45), "snowmass": (0.45, 0), "highlands": (0.60, 0)}

BIG, CALM = 60, 8                 # a turn: degrees between the mean winds of the 3 hours before and after, and the least mph of each
NEAR_BIG, NEAR_CALM = 40, 5       # what is enough on the other side to have had it
SIDE, FIRST, LAST = 3, 3.5, 20.5  # hours each side; the first and last hour of a run where a turn can be seen (it holds hours 1 to 23)
FAR, NEAR = 6, 3                  # hours apart to be the same turn; the page's "about three hours"
HOURLY = {"CAABT", "CAALP", "CAHPK"}   # their rows are the mean of the hour that ends at the stamp, so they stand half an hour earlier
VANE_OFF = {(2023, 12), (2024, 12), (2024, 1), (2024, 2), (2025, 2)}   # (winter, month) Highlands' vane stood 55 degrees or more off (backtest.md); used for the hours-right look only


def turns(s, big, calm):
    """[(time, degrees, + clockwise)] of {hour: (mph, degrees)}. A turn stands between two hours; of turns 3 hours or less apart the biggest stays."""
    xy = {h: (a * math.sin(math.radians(b)), a * math.cos(math.radians(b))) for h, (a, b) in s.items()}
    found, keep = [], []
    for h in s:
        a, b = [xy.get(h - k * H) for k in range(SIDE)], [xy.get(h + (k + 1) * H) for k in range(SIDE)]
        if None in a or None in b:
            continue
        (ae, an), (be, bn) = ([sum(q) / SIDE for q in zip(*x)] for x in (a, b))
        size = (math.degrees(math.atan2(be, bn) - math.atan2(ae, an)) + 180) % 360 - 180
        if min(math.hypot(ae, an), math.hypot(be, bn)) >= calm and abs(size) >= big:
            found.append((h, size))
    for h, size in sorted(found, key=lambda x: (-abs(x[1]), x[0])):
        if all(abs(h - k) > SIDE * H for k, _ in keep):
            keep.append((h, size))
    return sorted((h + H / 2, size) for h, size in keep)


def start(day):
    return dt.datetime.combine(day, dt.time(0), w.UTC)


def by_run(found, days, early=0.0):
    """{day: [(hours into that day's run, degrees)]}, only where a run could show a turn. early: hours the times are moved back first."""
    out = {d: [] for d in days}
    for t, size in found:
        t -= dt.timedelta(hours=early)
        at = (t - start(t.date())) / H
        if t.date() in out and FIRST <= at <= LAST:
            out[t.date()].append((at, size))
    return out


def runs(path):
    """{point: {day: {hour: (mph, degrees, snow)}}} of the runs with all 23 hours."""
    out = {}
    with gzip.open(path, "rt") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["point"], {}).setdefault(dt.date.fromisoformat(r["run_utc"][:10]), {})[dt.datetime.fromisoformat(r["valid_utc"].replace("Z", "+00:00"))] = (
                float(r["mph"]), float(r["dir"]), float(r["snow_in"]))
    return {p: {d: x for d, x in v.items() if len(x) == 23} for p, v in out.items()}


def load(folder, every_zero=False):
    """{mountain: (station, {hour: (mph, degrees)}, its runs with the page's speed factor, storm days, {day: {hour: the degrees the page draws}})}"""
    rows, fc, out = w.stations(folder / "stations.csv.gz") | w.stations(folder / "stations3.csv.gz"), runs(folder / "hrrr_00z.csv.gz"), {}
    for k, (s, _) in HILLS.items():
        seen = {h: (x["mph"], x["dir"]) for h, x in w.clean(w.hourly(rows[s]), every_zero).items() if x["dir"] is not None}
        wind, snow = fc.get(k + "-wind", fc[k + "-top"]), fc[k + "-top"]
        days = wind.keys() & snow.keys()
        out[k] = s, seen, {d: {h: (a * BY[k][0], b) for h, (a, b, _) in wind[d].items()} for d in days}, {
            d for d in days if sum(x[2] for x in snow[d].values()) >= 1}, {
            d: {h: (b - BY[k][1]) % 360 if 203 <= b <= 247 and snow[d][h][2] >= 0.02 else b for h, (_, b, _) in wind[d].items()} for d in days}
    return out


def nearest(at, size, others, far):
    """Hours from `at` to the nearest turn the same way round within `far`, None without one."""
    gaps = [b - at for b, z in others if z * size > 0 and abs(b - at) <= far]
    return min(gaps, key=lambda g: (abs(g), g)) if gaps else None


def pairs(data, moved=True):
    """[{mountain, day, real, at, late, chance}] for each full turn on either side. real: a measured turn, set against HRRR's; else one of HRRR's, set against the measured.
    late: hours HRRR is late (+), None without a partner within FAR. chance: against the same mountain's days of other winters, the share with a partner within NEAR; luck: how late those partners within FAR are."""
    out = []
    for k, (s, seen, fc, storm, _) in data.items():
        early = 0.5 if moved and s in HOURLY else 0.0
        have = {d for d in fc if sum(start(d) + n * H in seen for n in range(1, 24)) >= 18}
        real, real_low = (by_run(turns(seen, a, b), have, early) for a, b in ((BIG, CALM), (NEAR_BIG, NEAR_CALM)))
        said, said_low = ({d: by_run(turns(fc[d], a, b), [d])[d] for d in have} for a, b in ((BIG, CALM), (NEAR_BIG, NEAR_CALM)))
        for is_real, mine, theirs in ((True, real, said_low), (False, said, real_low)):
            for d, xs in mine.items():
                other = [theirs[e] for e in have if winter(e) != winter(d) and (e in storm) == (d in storm)]
                for at, size in xs:
                    sign = 1 if is_real else -1
                    luck = [nearest(at, size, x, FAR) for x in other]
                    gap = nearest(at, size, theirs[d], FAR)
                    out.append({"k": k, "day": d, "storm": d in storm, "real": is_real, "at": at, "size": size, "late": None if gap is None else sign * gap,
                                "chance": sum(g is not None and abs(g) <= NEAR for g in luck) / max(1, len(luck)), "luck": [sign * g for g in luck if g is not None]})
    return out


def heavy(x):
    """A turn n hours off is lost off the end of a run in n of the 18 places it could stand, so it counts for more."""
    return (LAST - FIRST + 1) / (LAST - FIRST + 1 - abs(x["late"]))


def lean(xs):
    """(HRRR's mean hours late, share within NEAR hours) of the measured turns it had, None without any."""
    x = [(heavy(q), q["late"]) for q in xs if q["real"] and q["late"] is not None]
    n = sum(a for a, _ in x)
    return (sum(a * b for a, b in x) / n, sum(a for a, b in x if abs(b) <= NEAR) / n) if x else (None, None)


def whole(xs, real):
    """The turns with NEAR hours of run on both sides, so that a partner there would show."""
    return [q for q in xs if q["real"] == real and FIRST + NEAR <= q["at"] <= LAST - NEAR]


def share(xs, real):
    x = whole(xs, real)
    return sum(q["late"] is not None and abs(q["late"]) <= NEAR for q in x) / len(x) if x else None


def spread(xs, f):
    """The 90% range of f over redraws of whole spells: a front crosses all six mountains, so every mountain's turns of a spell stay together."""
    by = {}
    for q in xs:
        by.setdefault(q["day"], []).append(q)
    r = sorted(v for v in redraws(spells(by), lambda g: f([q for d in g for q in by[d]])) if v is not None)
    return r[len(r) // 20], r[-len(r) // 20 - 1]


def verdict(mean, low, high):
    return "HRRR is late" if low > 0.5 and mean >= 1 else "HRRR is early" if high < -0.5 and mean <= -1 else "No lean seen" if -1 < low and high < 1 else "Not settled"


def few(xs):
    return len(xs) < 40 or len(spells({q["day"] for q in xs})) < 25


def tell(xs, show=print):
    """The verdicts on one set of turns, for questions 1 to 4."""
    out, beats = [], False
    for real, name in ((True, "real turns HRRR had"), (False, "turns HRRR said that came")):
        x = whole(xs, real)
        if few(x):
            out.append("Too few")
            show(f"  {name}, within {NEAR} hours: {sum(q['late'] is not None and abs(q['late']) <= NEAR for q in x)} of {len(x)}: Too few")
            continue
        p, r, luck = share(xs, real), spread(x, lambda g: share(g, real)), st.mean(q["chance"] for q in x)  # noqa: B023
        beats = beats or real and r[0] > luck
        out.append("two in three" if p >= 2 / 3 and r[0] >= 0.6 else "fewer than two in three" if r[1] < 2 / 3 else "Not settled")
        show(f"  {name}, within {NEAR} hours: {p:.0%} of {len(x)} ({r[0]:.0%} to {r[1]:.0%}), {luck:.0%} by luck: {out[-1]}")
    found = [q for q in xs if q["real"] and q["late"] is not None]
    if few(found):
        show(f"  timing: Too few: {len(found)} turns HRRR had")
        return ("Too few", "Too few", *out)
    (mean, near), a, b = lean(xs), spread(xs, lambda g: lean(g)[0]), spread(xs, lambda g: lean(g)[1])
    one, two = verdict(mean, *a), "holds" if near >= 0.8 and b[0] >= 0.7 else "does not hold" if b[1] < 0.8 else "Not settled"
    if not beats:
        one = two = "Not settled: not told apart from luck"
    luck = [(heavy({"late": g}) / len(q["luck"]), g) for q in xs if q["real"] for g in q["luck"]]
    show(f"  timing: {mean:+.1f} hours late ({a[0]:+.1f} to {a[1]:+.1f}), {len(found)} turns HRRR had within {FAR} hours, {len(spells({q['day'] for q in found}))} spells: {one}; "
         f"partners by luck alone {sum(x * g for x, g in luck) / max(1e-9, sum(x for x, _ in luck)):+.1f}")
    show(f"  within {NEAR} hours of the time, of those: {near:.0%} ({b[0]:.0%} to {b[1]:.0%}): the page's sentence {two}")
    show("  hours late, count: " + ", ".join(f"{h:+g} {c}" for h in sorted({q["late"] for q in found}) if (c := sum(q["late"] == h for q in found))))
    return (one, two, *out)


def beside(xs):
    """Printed, deciding nothing."""
    line = lambda x: "{} real ({} had), {} said ({} came), late {}".format(  # noqa: E731
        len(whole(x, True)), round(len(whole(x, True)) * (share(x, True) or 0)), len(whole(x, False)), round(len(whole(x, False)) * (share(x, False) or 0)),
        "-" if lean(x)[0] is None else f"{lean(x)[0]:+.1f} on {sum(q['real'] and q['late'] is not None for q in x)}")
    for k in HILLS:
        print(f"  {k}: {line([q for q in xs if q['k'] == k])}; all but it {lean([q for q in xs if q['k'] != k])[0]:+.1f}")
    for name, f in [(str(y), lambda q, y=y: winter(q["day"]) == y) for y in w.WINTERS] + [("clockwise", lambda q: q["size"] > 0), ("the other way", lambda q: q["size"] < 0), ("stations read every 20 minutes or less", lambda q: HILLS[q["k"]][0] not in HOURLY)]:
        print(f"  {name}: {line([q for q in xs if f(q)])}")


def hours_right(data, xs):
    """A second way to the same answer, no turns paired: on storm days with a measured turn, the share of hours the page's side is right (45 degrees, 10+ mph measured) when its wind is read n hours later than
    the clock. Returns the best n. Where a row is the mean of the hour that ended, the wind is the middle of that hour's two ends."""
    days, got = {(q["k"], q["day"]) for q in xs if q["real"]}, {}
    for k, d in days:
        s, seen, _, _, page = data[k]
        if k == "highlands" and (winter(d), start(d).month) in VANE_OFF:
            continue
        for lead in range(6, 20):
            h = start(d) + lead * H
            if h in seen and seen[h][0] >= 10:
                for n in range(-4, 5):
                    way = toward([(page[d][h + (n - j) * H], 1) for j in ((0, 1) if s in HOURLY else (0,))])
                    got.setdefault(n, []).append(way is not None and turn(way, seen[h][1]) <= 45)
    print(f"  hours right on {len(days)} days with a turn, HRRR read n hours later: " + ", ".join(f"{n:+d} {sum(x) / len(x):.1%}" for n, x in sorted(got.items())) + f" ({len(got[0])} hours)")
    return max(got, key=lambda n: (sum(got[n]), -abs(n)))


def read(folder):
    data = load(folder)
    xs = pairs(data)
    print("On storm days (the verdicts)")
    main = tell([q for q in xs if q["storm"]])
    beside([q for q in xs if q["storm"]])
    best = hours_right(data, [q for q in xs if q["storm"]])
    if best < 0 and main[0] == "HRRR is late" or best > 0 and main[0] == "HRRR is early":
        print("  the second way points the other way: question 1 is Not settled")
    print("With every 0 dropped")
    again = tell([q for q in pairs(load(folder, True)) if q["storm"]], lambda *_: None)
    print("  the same" if main == again else f"  NOT the same, so Not settled where they differ: {again}")
    print("On all days, storm or not (a description)")
    tell(xs)
    beside(xs)


def after(folder):
    """Descriptions, chosen after the reading. Storm days, turns with NEAR hours of run on both sides."""
    data = load(folder)
    xs = whole([q for q in pairs(data) if q["storm"]], True)
    had = lambda q: q["late"] is not None and abs(q["late"]) <= NEAR  # noqa: E731
    line = lambda x: f"{sum(map(had, x))} of {len(x)}"  # noqa: E731
    for q in xs:
        s, seen, fc, _, page = data[q["k"]]
        q["t"] = start(q["day"]) + dt.timedelta(hours=q["at"] + (0.5 if s in HOURLY else 0))
        q["ends"] = [q["t"] - H / 2 - n * H for n in range(SIDE)], [q["t"] + H / 2 + n * H for n in range(SIDE)]
        q["mph"] = min(st.mean(seen[h][0] for h in e) for e in q["ends"])
        run = fc[q["day"]]
        small = by_run(turns(run, 0.01, 0), [q["day"]])[q["day"]]          # HRRR's own biggest swing the same way near then, however small or light
        q["swing"] = max((abs(z) for b, z in small if z * q["size"] > 0 and abs(b - q["at"]) <= NEAR), default=0)
        q["side"] = [(turn(page[q["day"]][h], seen[h][1]) <= 45, seen[h][0] >= 10) for e in q["ends"] for h in e if h in page[q["day"]]]
    others = lambda q: len({p["k"] for p in xs if p["k"] != q["k"] and p["size"] * q["size"] > 0 and abs(p["t"] - q["t"]) <= FAR * H})  # noqa: E731
    print("had within 3 hours, by the lighter side's measured wind: " + "; ".join(f"{a} to {b} mph {line([q for q in xs if a <= q['mph'] < b])}" for a, b in ((8, 12), (12, 18), (18, 99))))
    print("by size: " + "; ".join(f"{a} to {b} degrees {line([q for q in xs if a <= abs(q['size']) < b])}" for a, b in ((60, 75), (75, 100), (100, 181))))
    print("turned the same way within 6 hours at another of the six: " + "; ".join(f"{n} {line([q for q in xs if (others(q) > 0) == y])}" for n, y in (("yes", True), ("no", False))))
    lost = [q for q in xs if not had(q)]
    print(f"the {len(lost)} left out: HRRR's own swing the same way then, " + ", ".join(f"{a} to {b} degrees {sum(a <= q['swing'] < b for q in lost)}" for a, b in ((0, 20), (20, 40), (40, 181))))
    for n, x in (("had", [q for q in xs if had(q)]), ("left out", lost)):
        for m, part in (("before", slice(0, SIDE)), ("after", slice(SIDE, None))):
            v = [a for q in x if len(q["side"]) == 2 * SIDE for a, windy in q["side"][part] if windy]
            print(f"  {n}: the page's side right in the 3 hours {m}: {sum(v)} of {len(v)}")
    days = {(q["k"], q["day"]) for q in pairs(data) if q["real"] and q["storm"]}
    for n, want in (("with a turn", True), ("without", False)):
        v = [turn(page[d][h], seen[h][1]) <= 45 for k, (_, seen, fc, storm, page) in data.items() for d in storm if ((k, d) in days) == want and not (k == "highlands" and (winter(d), start(d).month) in VANE_OFF)
             for h in page[d] if h in seen and seen[h][0] >= 10]
        print(f"storm days {n}: the page's side right in {sum(v) / len(v):.0%} of {len(v)} hours")


def count(folder):
    for k, (s, seen, fc, storm, _) in load(folder).items():
        real = by_run(turns(seen, BIG, CALM), fc, 0.5 if s in HOURLY else 0)
        said = {d: by_run(turns(x, BIG, CALM), [d])[d] for d, x in fc.items()}
        print(f"{k}: {len(fc)} runs, {len(storm)} storm days; " + "; ".join(f"{n} {sum(map(len, x.values()))}, on storm days {sum(len(v) for d, v in x.items() if d in storm)}" for n, x in (("measured", real), ("HRRR's own", said))))


def made_up(folder):
    """The stations' own wind moved n hours stands in for HRRR, each hour jostled by 20 degrees and 20%, whole runs moved by 0 to 3 hours more either way, and 4 days in 10 taken from another winter's day (turns missed and made up)."""
    data = load(folder)
    for n in (0, 1, 2, -2):
        rng, fake = random.Random(57), {}
        for k, (s, seen, fc, storm, _) in data.items():
            days, new = sorted(d for d in fc if sum(start(d) + j * H in seen for j in range(-5, 29)) == 34), {}
            for d in days:
                e = rng.choice(days) if rng.random() < 0.4 else d
                m = n + max(-3, min(3, round(rng.gauss(0, 1.5))))
                new[d] = {}
                for j in range(1, 24):
                    a, b = seen[start(e) + (j - m) * H]
                    new[d][start(d) + j * H] = a * rng.uniform(0.8, 1.2), (b + rng.gauss(0, 20)) % 360
            fake[k] = s, seen, new, storm & new.keys(), None
        print(f"made up {n:+d} hours late")
        tell([q for q in pairs(fake, moved=False) if q["storm"]])


if __name__ == "__main__":
    {"count": count, "try": made_up, "read": read, "after": after}[sys.argv[1]](pathlib.Path(sys.argv[2]))
