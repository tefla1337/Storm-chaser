#!/usr/bin/env python3
"""When is I-70 crowded, by kind of day? (PLAN.md section 84)

  python3 research/i70_crowds.py fetch DIR             2017-2023 counts (data.transportation.gov) and the snow stations into DIR
  python3 research/i70_crowds.py read DIR TABLE.json   steps 1 to 4; TABLE.json is the yardstick of step 1, kept out of the repo:
                                                       {"w": {"typical": {"Sat 7": 84, ...}, "bad": {...}}, "e": {...}}, minutes
2025 comes as a file geodatabase (National Transportation Atlas Database, "Travel Monitoring Analysis System Volume", 547 MB): unpack it in DIR/ntad; reading it needs `pip install pyogrio`.
All of it is public domain. Directions: 1 north, 3 east, 5 south, 7 west. Hours are local, named by their start.
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import statistics as st
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

IDS = {2017: "354n-8ysa", 2018: "4z2n-nkpd", 2019: "2hya-qc6x", 2020: "ymmm-mwzp", 2021: "9fns-puia", 2022: "ytjj-yht4", 2023: "kv7k-jsg5"}
STATIONS = {"000120": "I-70 Idaho Springs", "000106": "I-70 west of the tunnel", "000201": "CO 9 north of Silverthorne", "000231": "US 40 at Steamboat"}
MAIN = "000120"
WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WINDOW = {"w": range(4, 12), "e": range(10, 22)}
SHARE = 0.75


def fetch(root):
    (root / "vol").mkdir(parents=True, exist_ok=True)

    def one(job):
        y, s = job
        out = root / "vol" / f"{y}_{s}.json"
        if out.exists():
            return
        q = {"$select": "direction,lane,month,day,hours,veh_count", "$where": f"state_cd='8' and station_id='{s}'", "$limit": "200000"}
        url = f"https://data.transportation.gov/resource/{IDS[y]}.json?" + urllib.parse.urlencode(q)
        for k in range(3):
            try:
                out.write_bytes(urllib.request.urlopen(url, timeout=100).read())
                return
            except OSError as e:
                err = e
                time.sleep(3)
        sys.exit(f"{y} {s}: {err}")
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, [(y, s) for y in IDS for s in STATIONS]))
    url = ("https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets=602:CO:SNTL,335:CO:SNTL&elements=PREC&duration=DAILY"
           "&beginDate=2016-12-01&endDate=2025-12-31")
    (root / "snotel.json").write_bytes(urllib.request.urlopen(url, timeout=100).read())


def load(root):
    """{(station, date, direction letter): [24 counts]}; a day missing an hour is dropped."""
    cache = root / "counts.csv"
    if not cache.exists():
        got = collections.defaultdict(lambda: [None] * 24)

        def add(s, d, way, h, n):
            got[s, d, way][h] = (got[s, d, way][h] or 0) + n
        for f in sorted((root / "vol").glob("*.json")):
            y, s = f.stem.split("_")
            if s not in STATIONS or (s == "000106" and y in ("2019", "2020")):
                continue
            for x in json.loads(f.read_text()):
                add(s, dt.date(int(y), int(x["month"]), int(x["day"])), int(x["direction"]), int(x["hours"][:2]), int(float(x["veh_count"])))
        gdb = next((root / "ntad").glob("*.gdb"))
        import pyogrio
        meta, _, _, cols = pyogrio.raw.read(str(gdb), where="state_code IN ('08','8')")
        r = dict(zip(meta["fields"], cols))
        for i in range(len(cols[0])):
            s = str(r["station_id"][i]).zfill(6)
            if s in STATIONS:
                d = dt.date(2025, int(r["month_record"][i]), int(r["day_record"][i]))
                for h in range(24):
                    add(s, d, int(r["travel_dir"][i]), h, int(r[f"hour_{h:02d}"][i]))
        with cache.open("w", newline="") as o:
            w = csv.writer(o)
            for (s, d, way), v in sorted(got.items()):
                if None not in v:
                    w.writerow([s, d, way] + v)
    out = {}
    for row in csv.reader(cache.open()):
        way = {"1": "w", "7": "w", "3": "e", "5": "e"}[row[2]]           # north and west go up to Steamboat, south and east come home
        if row[0] == "000231":                                            # US 40 there: west goes into town, east leaves it
            way = {"7": "w", "3": "e"}[row[2]]
        out[row[0], dt.date.fromisoformat(row[1]), way] = [int(x) for x in row[3:]]
    return out


def third_monday(y, m):
    d = dt.date(y, m, 1)
    return d + dt.timedelta((7 - d.weekday()) % 7 + 14)


def in_season(d):
    return (d.month, d.day) >= (12, 15) or d.month <= 3


def last_sunday(y):
    """The first Sunday from Jan 2 to 6, or None."""
    return next((dt.date(y, 1, k) for k in range(2, 7) if dt.date(y, 1, k).weekday() == 6), None)


def kind(d):
    wd = d.weekday()
    plain = "Mon-Thu" if wd < 4 else WD[wd]
    end = last_sunday(d.year) or dt.date(d.year, 1, 2)
    if (d.month == 12 and d.day >= 23) or (d.month == 1 and d <= end):
        return "holiday " + ("weekday" if wd < 5 else WD[wd])
    for m in (1, 2):
        gap = (third_monday(d.year, m) - d).days
        if gap in (0, 1, 2):
            return "long " + WD[wd]
    return plain


def plain_kind(d):
    return "Mon-Thu" if d.weekday() < 4 else WD[d.weekday()]


def period(d):
    if not in_season(d):
        return None
    if d <= dt.date(2020, 3, 10) or dt.date(2021, 12, 15) <= d <= dt.date(2022, 3, 31):
        return "train"
    if d >= dt.date(2022, 12, 15):
        return "test"
    return None


def clean(counts, s, way):
    """Season days without a closure or fault, and how many were left out."""
    days = {d: v for (a, d, b), v in counts.items() if a == s and b == way and in_season(d)}
    usual = {}
    for wd in range(7):
        rows = [v for d, v in days.items() if d.weekday() == wd]
        usual[wd] = [st.median(r[h] for r in rows) for h in range(24)]
    good = {d: v for d, v in days.items() if all(v[h] >= 0.1 * usual[d.weekday()][h] for h in range(5, 22))}
    return good, len(days) - len(good)


def p99(rows):
    x = sorted(n for r in rows for n in r)
    return x[int(0.99 * len(x))]


def span(v, mark, way):
    hrs = [h for h in WINDOW[way] if v[h] >= mark]
    return (hrs[0], hrs[-1]) if hrs else None


def table_of(days, mark, way, name):
    """kind -> (start, end) or None, by medians on the training days."""
    by = collections.defaultdict(list)
    for d, v in days.items():
        if period(d) == "train":
            by[name(d)].append(span(v, mark, way))
    out = {}
    for k, x in by.items():
        some = [a for a in x if a]
        out[k] = (st.median(a[0] for a in some), st.median(a[1] for a in some)) if len(some) * 2 >= len(x) else None
    return out, {k: (len(x), sum(a is not None for a in x)) for k, x in by.items()}


def right(guess, was, i):
    if guess is None or was is None:
        return guess is was
    return abs(guess[i] - was[i]) <= 1


def step1(days, marks, table):
    print("\n1. Do counts mark delay? (training average for each hour of the week)")
    for share in (0.65, 0.75, 0.85):
        slow = busy = both = 0
        lines = []
        for way in "we":
            mark = marks[way] / SHARE * share
            for wd in range(7):
                rows = [v for d, v in days[way].items() if period(d) == "train" and d.weekday() == wd and "holiday" not in kind(d)]
                for h in range(5, 23):
                    t = table[way]["typical"].get(f"{WD[wd]} {h}")
                    if t is None:
                        continue
                    b, s = st.mean(r[h] for r in rows) >= mark, t >= 60
                    busy += b
                    slow += s
                    both += b and s
                    if b != s:
                        lines.append(f"{way} {WD[wd]} {h}: {'busy, not slow' if b else 'slow, not busy'} ({t} typical, {table[way]['bad'][f'{WD[wd]} {h}']} bad)")
        print(f"  mark {share:.0%}: slow hours {slow}, crowded {busy}, both {both}; caught {both / max(slow, 1):.0%}, of crowded slow {both / max(busy, 1):.0%}")
        if share == SHARE:
            print("   ", "; ".join(lines))


def step2(days, marks):
    print("\n2. Does the kind of day tell the start and end? (within an hour, or rightly not crowded)")
    for share in (0.65, 0.75, 0.85):
        tot = collections.defaultdict(lambda: [0, 0, 0, 0])
        for way in "we":
            mark, i = marks[way] / SHARE * share, 0
            ours, n = table_of(days[way], mark, way, kind)
            plain, _ = table_of(days[way], mark, way, plain_kind)
            if share == SHARE:
                print(f"  {'West' if way == 'w' else 'East'}: crowded from {mark:.0f} cars an hour")
                for k in sorted(ours):
                    print(f"    {k:16} {str(ours[k]):14} training days {n[k][0]}, with a crowded hour {n[k][1]}")
            fixed = (6, None) if way == "w" else (13, None)
            for d, v in days[way].items():
                if period(d) != "test":
                    continue
                was = span(v, mark, way)
                g = "special" if kind(d) != plain_kind(d) else "ordinary"
                for key in (g, "all", f"{way} {g}", f"{way} {kind(d)}"):
                    t = tot[key]
                    t[0] += 1
                    t[1] += right(ours.get(kind(d)), was, i)
                    t[2] += right(plain[plain_kind(d)], was, i)
                    t[3] += right(fixed, was, i)
        print(f"  mark {share:.0%}")
        for k, t in sorted(tot.items()):
            if share == SHARE or k in ("special", "ordinary", "all"):
                print(f"    {k:20} days {t[0]:4}  kind {t[1] / t[0]:.0%}  weekday {t[2] / t[0]:.0%}  6 and 1 {t[3] / t[0]:.0%}")


def step3(days, marks, root):
    print("\n3. Snowy against dry (all winters but 2020-21)")
    water = collections.defaultdict(list)
    for s in json.loads((root / "snotel.json").read_text()):
        vals = {dt.date.fromisoformat(x["date"]): x["value"] for x in s["data"][0]["values"] if x.get("value") is not None}
        for d, x in vals.items():
            if d + dt.timedelta(1) in vals:                               # the reading is of midnight at the day's start
                water[d].append(vals[d + dt.timedelta(1)] - x)
    for way in "we":
        for k in ("Mon-Thu", "Fri", "Sat", "Sun"):
            for name, ok in (("snowy", lambda w: w >= 0.4), ("dry", lambda w: w < 0.1)):
                rows = [v for d, v in days[way].items() if period(d) and kind(d) == k and len(water[d]) == 2 and ok(sum(water[d]) / 2)]
                sp = [span(v, marks[way], way) for v in rows]
                some = [a for a in sp if a]
                if rows:
                    print(f"  {way} {k:8} {name:5} days {len(rows):3}  cars {st.median(sum(v) for v in rows):6.0f}  crowded {len(some) / len(rows):.0%}"
                          + (f"  start {st.median(a[0] for a in some)}, end {st.median(a[1] for a in some)}" if some else ""))


def busy_share(days, marks):
    print("\nHow many days in 10 were crowded, by kind and hour (all winters but 2020-21; the mockup's numbers, made after the reading)")
    for way in "we":
        by = collections.defaultdict(list)
        for d, v in days[way].items():
            if period(d):
                by[kind(d)].append(v)
        for k, rows in sorted(by.items()):
            print(f"  {way} {k:16} {len(rows):3} days  " + " ".join(f"{h}:{10 * sum(r[h] >= marks[way] for r in rows) / len(rows):.1f}" for h in range(5, 21)))


def step4(counts):
    print("\n4. The last Sunday of the holidays against ordinary Sundays (cars an hour)")
    for s, name in STATIONS.items():
        for way in "we":
            good, _ = clean(counts, s, way)
            top = p99([v for d, v in good.items() if period(d) == "train"])
            print(f"  {name}, {'going up' if way == 'w' else 'coming home'} (crowded from {0.75 * top:.0f})\n    {'hour':22}" + "".join(f"{h:6}" for h in range(4, 22)))
            rows = [v for d, v in good.items() if period(d) and kind(d) == "Sun"]
            print(f"    {'usual Sunday (' + str(len(rows)) + ')':22}" + "".join(f"{st.median(r[h] for r in rows):6.0f}" for h in range(4, 22)))
            for y in range(2017, 2026):
                d = last_sunday(y)
                v = counts.get((s, d, way)) if d else None
                if v:
                    print(f"    {str(d) + ('' if d in good else ' (closure?)'):22}" + "".join(f"{v[h]:6}" for h in range(4, 22)))


def main():
    root = pathlib.Path(sys.argv[2])
    if sys.argv[1] == "fetch":
        return fetch(root)
    counts, table = load(root), json.loads(pathlib.Path(sys.argv[3]).read_text())
    days, marks = {}, {}
    for way in "we":
        days[way], out = clean(counts, MAIN, way)
        marks[way] = SHARE * p99([v for d, v in days[way].items() if period(d) == "train"])
        n = collections.Counter(period(d) for d in days[way])
        print(f"{way}: training days {n['train']}, set aside {n['test']}, left out as closed or faulty {out}; crowded from {marks[way]:.0f}")
    step1(days, marks, table)
    step2(days, marks)
    step3(days, marks, root)
    busy_share(days, marks)
    step4(counts)


if __name__ == "__main__":
    main()
