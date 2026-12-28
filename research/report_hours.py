#!/usr/bin/env python3
"""Which 24 hours three Colorado resorts' morning snow numbers cover (research/PLAN.md section 74, where the rules are).

  report_hours.py CACHE COLORADO_CSV WY_UT_CSV     CACHE: a folder for the gauges' hourly files, filled from AWDB when empty.
The two files are the private daily reports: nothing by day is printed. No forecast is read.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import sys
import urllib.request
from zoneinfo import ZoneInfo

import numpy as np

SITES = {"Winter Park": ((335, 1186, 970), "CO", None), "Aspen Snowmass": ((669, 737, 1101, 542), "CO", None), "Aspen Highlands": ((669, 737, 1101, 542), "CO", None),
         "Copper Mountain": ((415, 485, 531), "CO", 5), "Arapahoe Basin": ((505, 602, 935), "CO", 5), "Steamboat": ((825, 709, 457), "CO", 5),
         "Alta": ((766, 366, 628), "UT", 4), "Jackson Hole": ((689, 1082), "WY", 5)}
KNOWN = [k for k, v in SITES.items() if v[2] is not None]
ASKED = [k for k, v in SITES.items() if v[2] is None]
WINTERS = range(2020, 2026)
MT, PST, UTC = ZoneInfo("America/Denver"), dt.timezone(dt.timedelta(hours=-8)), dt.timezone.utc
HOUR, URL = dt.timedelta(hours=1), "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={}&elements=PREC&duration=HOURLY&beginDate={}-11-15&endDate={}-04-17"
ENDS, DRAWS, WEEK = range(0, 13), 1000, 168


def pull(cache, station, state, w):
    p = cache / f"{station}-{w}.json"
    if not p.exists():
        with urllib.request.urlopen(URL.format(f"{station}:{state}:SNTL", w, w + 1), timeout=120) as r:
            p.write_bytes(r.read())
    return json.loads(p.read_text())


def series(cache, station, state):
    """{UTC hour: highest total so far that winter}, false readings out first (PLAN 74, "Changed after the first run")."""
    out = {}
    for w in WINTERS:
        j = pull(cache, station, state, w)
        got = [(x["date"], x["value"]) for x in (j[0]["data"][0]["values"] if j and j[0]["data"] else []) if x.get("value") is not None]
        v, top = np.array([x[1] for x in got]), 0.0
        for i, (t, x) in enumerate(got):
            later, before = v[i + 1:i + 1 + WEEK], v[max(0, i - WEEK):i]
            if len(later) and x > np.median(later) + 0.15 or len(before) and x < np.median(before) - 0.3:
                continue
            top = max(top, x)
            out[dt.datetime.fromisoformat(t).replace(tzinfo=PST).astimezone(UTC)] = top
    return out


def wall(day, hour):
    return (dt.datetime.combine(day, dt.time(0)) + hour * HOUR).replace(tzinfo=MT).astimezone(UTC)


def table(name, reports, gauges):
    """Rows (week, winter, report, night, day, old, [24 h ending at each of ENDS])"""
    def fell(a, b):
        got = [g[b] - g[a] for g in gauges if a in g and b in g]
        return float(np.mean(got)) if len(got) >= 2 else None
    rows = []
    for d, snow in reports[name].items():
        w = d.year - (d.month < 7)
        if w not in WINTERS or not dt.date(w, 11, 20) <= d <= dt.date(w + 1, 4, 15):
            continue
        y = d - dt.timedelta(1)
        xs = [fell(wall(y, 16), wall(d, 5)), fell(wall(y, 5), wall(y, 16)), fell(wall(y - dt.timedelta(1), 5), wall(y, 5)), *(fell(wall(y, h), wall(d, h)) for h in ENDS)]
        if None not in xs:
            rows.append([d.toordinal() // 7, w, snow, *xs])
    return np.array(rows)


def share(t, cut=False):
    """(b2 - b3)/b1 of PLAN 74's Test 1; cut: the report cut to its night share, the made-up 'since 4 pm' resort"""
    y = t[:, 2]
    if cut:
        both = t[:, 3] + t[:, 4]
        y = y * np.divide(t[:, 3], both, out=np.zeros_like(both), where=both > 0)
    b = np.linalg.lstsq(np.column_stack([np.ones(len(t)), t[:, 3:6]]), y, rcond=None)[0]
    return (b[2] - b[3]) / b[1]


def best_end(t):
    return ENDS[int(np.argmax([np.corrcoef(t[:, 2], t[:, 6 + i])[0, 1] for i in range(len(ENDS))]))]


def redraw(t, rng):
    weeks = np.unique(t[:, 0])
    at = {w: np.flatnonzero(t[:, 0] == w) for w in weeks}
    return t[np.concatenate([at[w] for w in rng.choice(weeks, len(weeks))])]


def main():
    cache = pathlib.Path(sys.argv[1])
    cache.mkdir(exist_ok=True)
    reports = {}
    for p in sys.argv[2:4]:
        for r in csv.DictReader(open(p, newline="")):
            if r["snow_in"] and r["estimated"].strip().lower() not in ("1", "true", "yes"):
                reports.setdefault(r["resort"], {})[dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    ids = sorted({(s, v[1]) for v in SITES.values() for s in v[0]})
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda a: pull(cache, *a), [(s, st, w) for s, st in ids for w in WINTERS]))
    g = {s: series(cache, s, st) for s, st in ids}
    T = {n: table(n, reports, [g[s] for s in v[0]]) for n, v in SITES.items()}
    rng = np.random.default_rng(74)
    D = {n: [redraw(t, rng) for _ in range(DRAWS)] for n, t in T.items()}
    raw, draws = {n: share(t) for n, t in T.items()}, {n: np.array([share(x) for x in D[n]]) for n in T}

    def against(n, others, value, vals):
        q = vals / np.median([draws[o] for o in others], axis=0)
        return value / np.median([raw[o] for o in others]), *np.percentile(q, [2.5, 97.5])
    print("mornings used:", {n: len(t) for n, t in T.items()}, "| with 3\"+:", {n: int((t[:, 2] >= 3).sum()) for n, t in T.items()})
    print("\nMethod check, known resorts: q as it is, then with the report cut to its night share")
    bad = 0
    for n in KNOWN:
        rest = [k for k in KNOWN if k != n]
        a, c = against(n, rest, raw[n], draws[n]), against(n, rest, share(T[n], True), np.array([share(x, True) for x in D[n]]))
        ok = a[1] <= 1 <= a[2] and c[2] < 0.5
        bad += not ok
        print(f"  {n:16} {a[0]:.2f} [{a[1]:.2f}, {a[2]:.2f}]   cut {c[0]:.2f} [{c[1]:.2f}, {c[2]:.2f}]  {'ok' if ok else 'FAILS'}")
    print("  method", "NOT usable" if bad >= 3 else "usable", f"({bad} of {len(KNOWN)} fail)")
    if bad >= 3:
        return
    print("\nMornings the gauges caught 0.25\" or more by day (5 am to 4 pm) and at most 0.05\" by night, then the other way round (added after Tests 1 and 2)")
    for n, t in T.items():
        for word, a, b in (("day", 4, 3), ("night", 3, 4)):
            x = t[(t[:, a] >= 0.25) & (t[:, b] <= 0.05), 2]
            print(f"  {n:16} {word:5} {len(x):3} mornings, report {x.mean():.1f}\" on average, 3\" or more on {(x >= 3).sum()}")
    print("\nTest 1, share of daytime snow counted (1 = 24 h, 0 = since 4 pm)")
    for n in ASKED:
        q = against(n, KNOWN, raw[n], draws[n])
        said = "24 hours" if q[1] > 0.5 else "since 4 pm" if q[2] < 0.5 else "not settled"
        yearly = " ".join(f"{w}-{(w + 1) % 100}: {share(T[n][T[n][:, 1] == w]) / np.median([raw[o] for o in KNOWN]):.1f}" for w in WINTERS)
        print(f"  {n:16} {q[0]:.2f} [{q[1]:.2f}, {q[2]:.2f}]  {said}   by winter {yearly}")
    ends = {n: np.array([best_end(x) for x in D[n]]) for n in T}
    off = np.median([ends[n] - SITES[n][2] for n in KNOWN], axis=0)
    off0 = np.median([best_end(T[n]) - SITES[n][2] for n in KNOWN])
    print("\nTest 2, best-fitting end of the 24 h (hour, MT); known resorts", {n: best_end(T[n]) for n in KNOWN}, "stated", {n: SITES[n][2] for n in KNOWN})
    for n in ASKED:
        lo, hi = np.percentile(ends[n] - off, [2.5, 97.5])
        print(f"  {n:16} raw {best_end(T[n])}, corrected {best_end(T[n]) - off0:.0f} [{lo:.0f}, {hi:.0f}]")


if __name__ == "__main__":
    main()
