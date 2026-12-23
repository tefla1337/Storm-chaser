#!/usr/bin/env python3
"""Where should the web app's cloud line for a flat-light day sit, past HRRR's reach?   python3 research/cloud_line_check.py CACHE_DIR

WHY. For days 3 to 7 the app calls a day flat when the mean cloud from 8 am to 5 pm is over 87.5%, or over 62.5% with 0.1"+ of snow. The PR 162 review
found that 87.5% almost never fires, and that 50% did far better by the hour. But 50% was picked on the days it was scored on.

RULES (fixed Dec 23 2026, before any day-level result past the evening before, and any day before Nov 15 2026, was read)
Truth: a station-day is flat when more than half its measured hours are, hours and beam as in light_check.py (Boulder 14 W and Moose 1 NNE, the hours
  ending 10 am to 3 pm MST). An hour of the day at a station whose beam never reached 120 W/m2 in a calendar month is shade and is left out for that
  month. A day needs four hours left.
Forecast: NBM's 00z run 3 days before (5 pm, four evenings ahead of the day's own), the mean cloud at 8 am, 11 am and 2 pm MST, and the snow of its two 6 h
  steps from 5 am to 5 pm. NBM stands in for the NWS grid the app reads, which nobody keeps for these stations.
Lines: old (above); 75 (over 75%, or over 62.5% with 0.1"+ of snow); 62.5; 50.
Pick: on Nov 15 to Dec 21 2026, the line with the best Peirce skill (share of flat days caught minus share of others called flat), both stations pooled. A
  higher line within 0.03 of the best wins, because calling a good day flat costs more than missing one.
Test: that one line on Jan 1 to Mar 31 2026. It replaces the old one if
  (a) its skill beats the old line's there, with the 90% range of the difference above zero (whole weeks drawn again 2,000 times, seed 1), and
  (b) at least two thirds of the days it calls flat were flat.
  Otherwise the app keeps the old line. The other lines are printed for the test months afterwards, as description, and can't be chosen from them.
Limits known now: Jan to Mar 2026 is NBM v4.3 and the app's days are v5.1; two stations, neither a resort; one lead. In March the shade differs from December's.
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import random
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import light_check as lc  # noqa: E402

UTC = dt.timezone.utc
SPANS = {"pick": (dt.date(2026, 11, 15), dt.date(2026, 12, 21)), "test": (dt.date(2026, 1, 1), dt.date(2026, 3, 31))}
BACK, SNOW = 3, 0.1
LINES = {"old": lambda c, s: c > 87.5 or c > 62.5 and s >= SNOW, "75": lambda c, s: c > 75 or c > 62.5 and s >= SNOW,
         "62.5": lambda c, s: c > 62.5, "50": lambda c, s: c > 50}


def days(span):
    a, b = SPANS[span]
    return [a + dt.timedelta(k) for k in range((b - a).days + 1)]


def measured():
    """{(station, day): was it flat}"""
    hours = {}
    for name, p in lc.STATIONS.items():
        for line in urllib.request.urlopen(lc.CRN.format(name), timeout=60).read().decode().splitlines():
            x = line.split()
            t = dt.datetime.strptime(x[1] + x[2], "%Y%m%d%H%M").replace(tzinfo=UTC)
            if 17 <= t.hour <= 22 and x[14] == "0" and float(x[13]) >= 0 and any(a <= t.date() <= b for a, b in SPANS.values()):
                hours[name, t] = lc.beam(float(x[13]), t, p)
    best, out = {}, {}
    for (name, t), b in hours.items():
        k = name, t.month, t.hour
        best[k] = max(b, best.get(k, 0))
    for (name, t), b in hours.items():
        if best[name, t.month, t.hour] >= lc.al.SHINES:
            out.setdefault((name, t.date()), []).append(b < lc.al.SHINES)
    print("shade left out (station, month, UTC hour):", sorted(k for k, b in best.items() if b < lc.al.SHINES))
    return {k: sum(v) > len(v) / 2 for k, v in out.items() if len(v) >= 4}


def pull(job):
    """One NBM file's cloud (%) or snow (inches) at the stations, kept in the cache."""
    kind, run, f, cache = job
    path = pathlib.Path(cache) / f"{kind}-{run:%Y%m%d}-{f}.json"
    if not path.exists():
        path.write_text(json.dumps(cloud(run, f) if kind == "cloud" else snow(run, f)))
    return (kind, run.date(), f), json.loads(path.read_text())


def cloud(run, f):
    x = lc.al.read(run, f, lc.STATIONS, {"cloud": ("TCDC", "surface")}, lc.NBM)
    return x and x["cloud"]


def snow(run, f):
    link = lc.NBM.format(d=run, f=f)
    index = lc.al.am.get(link + ".idx")
    if index is None:
        return None
    lines = [x.split(":") for x in index.decode().splitlines()]
    hit = [i for i, p in enumerate(lines) if p[3] == "ASNOW" and p[5] == f"{f - 6}-{f} hour acc fcst" and not "".join(p[6:]).strip()]
    if len(hit) != 1:
        raise ValueError(f"{link}: {len(hit)} records of snow")
    v, lat, lon, _ = lc.al.am.grib(lc.al.am.get(link, (int(lines[hit[0]][1]), int(lines[hit[0] + 1][1]) - 1)))
    return {c: float(v.flat[lc.al.cell(lat, lon, c, p)]) * 39.3701 for c, p in lc.STATIONS.items()}


def skill(rows, line):
    return lc.skill([(LINES[line](c, s), was) for _, _, c, s, was in rows])


def show(rows, line, place="both"):
    s, a, n, c, m = skill([r for r in rows if place in ("both", r[0])], line)
    print(f"  {line:5}{place:17} skill {s:.2f}   flat days caught {a} of {n}, others called flat {c} of {m}")


def gather(cache, truth, spans=SPANS, back=BACK):
    """{span: [(station, day, cloud, snow, was it flat)]}"""
    start = lambda d: dt.datetime(d.year, d.month, d.day, tzinfo=UTC) - dt.timedelta(back)
    h, rows = 24 * back, {}
    jobs = [(k, start(d), f, cache) for s in spans for d in days(s) for k, f in (("cloud", h + 15), ("cloud", h + 18), ("cloud", h + 21), ("snow", h + 18), ("snow", h + 24))]
    with cf.ProcessPoolExecutor(4) as pool:
        got = dict(pool.map(pull, jobs, chunksize=5))
    for s in spans:
        rows[s] = []
        for d in days(s):
            r = start(d).date()
            c, w = [got["cloud", r, h + x] for x in (15, 18, 21)], [got["snow", r, h + x] for x in (18, 24)]
            for name in lc.STATIONS:
                if all(c) and all(w) and (name, d) in truth:
                    rows[s].append((name, d, sum(x[name] for x in c) / 3, sum(x[name] for x in w), truth[name, d]))
        print(f"{s}, {back} days back: {len(rows[s])} station-days on {len({r[1] for r in rows[s]})} days, {sum(r[4] for r in rows[s])} flat")
    return rows


def evening_before(cache, light, truth):
    """Added after the result: the cloud lines and HRRR's direct sun on the same days from the same evening. light: light_check.py's cache."""
    rows = gather(cache, truth, ["pick"], 0)["pick"]
    for line in LINES:
        show(rows, line)
    sun = lambda name, d: [json.loads((pathlib.Path(light) / f"hrrr-{d:%Y%m%d}00-{f}.json").read_text())["beam"][name] for f in lc.LEADS]
    s, a, n, c, m = lc.skill([(sum(b < lc.al.SHINES for b in sun(r[0], r[1])) >= 4, r[4]) for r in rows])
    print(f"  direct sun, the app's day rule: skill {s:.2f}   flat days caught {a} of {n}, others called flat {c} of {m}")


def main(cache, light=None):
    pathlib.Path(cache).mkdir(parents=True, exist_ok=True)
    truth = measured()
    if light:
        return evening_before(cache, light, truth)
    rows = gather(cache, truth)
    print("\nPICK")
    for line in LINES:
        show(rows["pick"], line)
    by = {line: skill(rows["pick"], line)[0] for line in LINES}
    pick = next(line for line in LINES if by[line] >= max(by.values()) - 0.03)          # highest line first
    print(f"picked: {pick}\n\nTEST")
    if pick == "old":
        return
    for line in ("old", pick):
        for place in ("both", *lc.STATIONS):
            show(rows["test"], line, place)
    weeks, draw = {}, random.Random(1)
    for r in rows["test"]:
        weeks.setdefault((r[1] - SPANS["test"][0]).days // 7, []).append(r)
    gaps = []
    for _ in range(2000):
        x = [r for k in draw.choices(list(weeks), k=len(weeks)) for r in weeks[k]]
        gaps.append(skill(x, pick)[0] - skill(x, "old")[0])
    gaps.sort()
    _, a, _, c, _ = skill(rows["test"], pick)
    print(f"  ahead of the old line by {skill(rows['test'], pick)[0] - skill(rows['test'], 'old')[0]:.2f}, 90% range {gaps[100]:.2f} to {gaps[1899]:.2f}; {a} of {a + c} days called flat were flat")
    print("  RESULT:", f"use {pick}" if gaps[100] > 0 and 3 * a >= 2 * (a + c) else "keep the old line")
    print("\nDescription only, test months")
    for line in LINES:
        show(rows["test"], line)


if __name__ == "__main__":
    main(*sys.argv[1:3])

# RESULT (Dec 23 2026): the app keeps its line. 50 was picked, and on Jan to Mar 2026 it was ahead by 0.15 (90% range 0.03 to 0.27) but failed (b): only 37 of
#   the 84 days it called flat were flat. The old line caught 21 of 42 flat days there and called 15 of 138 others flat; three days ahead on Nov 15 to
#   Dec 21, 20 of 33 and 2 of 41. So the snow clause does the work that the 87.5% line alone does not (light_check.py scored that line alone, by the hour).
# DESCRIPTION, seen after the test: no line would have passed (b) there. Of the days each called flat, these were: old 21 of 36, 75 28 of 46, 62.5 30 of 54,
#   50 37 of 84. 75, 62.5 and 50 all score 0.54. On Nov 15 to Dec 21, 75 and the old line differ on one station-day, so another five weeks of this winter
#   can't choose between them (PR 167 review). Two test days sit near the 120 W/m2 line and flip with another sun-height formula (40 flat, not 42); same result.
#   With light_check.py's cache as a second argument: from the evening before, Nov 15 to Dec 21, the old line caught 15 of 33 flat days and called 1 of 41
#   others flat; HRRR's direct sun, by the app's day rule, 26 of 33 and 3 of 41.
