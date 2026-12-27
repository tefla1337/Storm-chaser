"""Which summit stations could show the wind on Colorado's fresh days (after PLAN section 64). Counts and the wind alone (they read WHICH days have a rating, never the rating), but for `look`.

  python3 summit_cover.py pull  WORK                     Iowa State's airport stations: 0CO (Mines Peak above Berthoud Pass, 12,480 ft), CCU (Copper's top, 12,030 ft); two minutes, 15 MB
  python3 summit_cover.py count REPO DATA WORK           days each covers (5 of the 8 hours from 16Z), the wind it had, and what the avalanche center's stations fill since 2019-20
  python3 summit_cover.py words REPO DATA REPORTS        fresh days with words within 40 km but none within 25 (REPORTS: pull_colorado_words.py's folder)
  python3 summit_cover.py days  REPO DATA WORK           each fresh day's measured wind, DATA/storm-ski/summit_wind_days.csv: mean of the hourly means from 5 pm the day before to 5 pm (00Z to 00Z), 15 of 24 hours or more
  python3 summit_cover.py tries REPO DATA                what the look can see, on invented ratings
  python3 summit_cover.py look  REPO DATA --ruled        PLAN section 64, "One look at measured wind": the winds beside the days already rated
  python3 summit_cover.py madis WORK                     which high stations NOAA's archive had at 18Z on Jan 15 and Mar 2, 2011 to 2019 (350 MB; needs scipy)
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import shutil
import statistics as st
import subprocess
import sys
import time

H = dt.timedelta(hours=1)
PAIR = {"0CO": ("CABTP", ("CABTP",)), "CCU": ("SCEC2", ("CABP6", "CABP8"))}          # colorado_days.py's name for the mountain (its SCEC2 is Copper), the avalanche center's stations nearby
IOWA = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station={s}&data=sknt&data=drct&data=gust&year1={y}&month1=11&day1=1&year2={z}&month2=4&day2=30"
        "&tz=Etc/UTC&format=onlycomma&latlon=no&missing=empty&trace=T&report_type=3&report_type=4")
CAIC = "https://api.avalanche.state.co.us/api/v2/weather_stations/{s}/measurements?measured_after={a:%Y-%m-%dT%H:%M:%SZ}&measured_before={b:%Y-%m-%dT%H:%M:%SZ}&units=imperial"
MADIS = "https://madis-data.ncep.noaa.gov/madisPublic1/data/archive/{d:%Y/%m/%d}/LDAD/mesonet/netCDF/{d:%Y%m%d}_1800.gz"


def fetch(url, to=None):
    for k in range(4):
        r = subprocess.run(["curl", "-sS", "-f", "-m", "100", *(["-o", str(to)] if to else []), url], capture_output=True)
        if r.returncode == 0:
            return r.stdout
        time.sleep(4 * k + 2)
    return None


def pull(work):
    for s in PAIR:
        for y in range(2010, 2026):
            fetch(IOWA.format(s=s, y=y, z=y + 1), work / f"{s}-{y}.csv")
            time.sleep(1)


def fresh(repo, data):
    sys.path.insert(0, str(repo / "research"))
    import colorado_days as c
    with open(data / "storm-ski/colorado_words_key.csv") as f:
        key = {r["id"]: (r["place"], dt.date.fromisoformat(r["day"])) for r in csv.DictReader(f)}
    with open(data / "storm-ski/colorado_ratings.csv") as f:
        rated = {key[r["id"]] for r in csv.DictReader(f) if r["rating"] not in ("", "-")}
    return c, *c.fresh_days(data), rated


def count(repo, data, work):
    c, days, at, rated = fresh(repo, data)
    for s, (p, near) in PAIR.items():
        hour = collections.defaultdict(list)
        for f in sorted(work.glob(f"{s}-20*.csv")):
            for r in csv.DictReader(open(f)):
                if r["sknt"]:
                    hour[dt.datetime.fromisoformat(r["valid"]).replace(minute=0)].append((float(r["sknt"]), float(r["gust"] or r["sknt"])))
        had, miss, by = {}, [], collections.defaultdict(lambda: [0, 0])
        for D in (d for q, d in days if q == p):
            x = [hour[t] for i in range(8) if (t := dt.datetime.combine(D, dt.time(16)) + i * H) in hour]
            by[c.ski.winter(D)][1] += 1
            if len(x) >= 5:
                had[D] = st.mean(st.mean(v for v, _ in y) for y in x), max(g for y in x for _, g in y)
                by[c.ski.winter(D)][0] += 1
            else:
                miss.append(D)
        kt = [v for v, _ in had.values()]
        print(f"{s} for {c.GAUGE[p][1]}: {len(had)} of {len(had) + len(miss)} fresh days, {sum((p, d) in rated for d in had)} of {sum(q == p for q, _ in rated)} rated ones")
        print("   by winter: " + ", ".join(f"{w} {a}/{b}" for w, (a, b) in sorted(by.items())))
        print(f"   mean wind over the ski day, kt, middle {st.median(kt):.0f}, nine in ten under {st.quantiles(kt, n=10)[-1]:.0f}; top gust, middle {st.median(g for _, g in had.values()):.0f}")
        print("   days at or over " + ", ".join(f"{L} kt: {sum(v >= L for v in kt)}" for L in (20, 25, 30, 35)) + f"; the 700 mb check said windy on {sum(not at[p].day(d)['Calm'] for d in had)} of them")
        late = [d for d in miss if c.ski.winter(d) >= 2019]
        print(f"   missing: {len(late)} since 2019-20, {len(miss) - len(late)} before")
        for u in near:
            got = []
            for d in late:
                a = dt.datetime.combine(d, dt.time(16))
                x = json.loads(fetch(CAIC.format(s=u, a=a - H / 60, b=a + 7 * H + H / 60)) or "[]")
                v = [y["wind_speed_avg"]["value"] for y in (x.get("data", []) if isinstance(x, dict) else x) if y["wind_speed_avg"]["value"] is not None]
                got += [st.mean(v) / 1.151] if len(v) >= 5 else []
            print(f"   {u} has {len(got)} of those {len(late)}" + (f", middle {st.median(got):.0f} kt" if got else ""))


def days_wind(repo, data, work):
    c, days, _, _ = fresh(repo, data)
    rows = []

    def caic(u, t):
        x = json.loads(fetch(CAIC.format(s=u, a=t - H / 60, b=t + 24 * H - H / 60)) or "[]")
        v = {y["measured_at"][:13]: y["wind_speed_avg"]["value"] / 1.151 for y in (x.get("data", []) if isinstance(x, dict) else x) if y["wind_speed_avg"]["value"] is not None}
        return list(v.values())
    for s, (p, near) in PAIR.items():
        hour, D = collections.defaultdict(list), [d for q, d in days if q == p]
        for f in sorted(work.glob(f"{s}-20*.csv")):
            for r in csv.DictReader(open(f)):
                if r["sknt"]:
                    hour[dt.datetime.fromisoformat(r["valid"]).replace(minute=0)].append(float(r["sknt"]))
        start = {d: dt.datetime.combine(d, dt.time(0)) for d in D}
        got = {(s, d): [st.mean(hour[t + i * H]) for i in range(24) if t + i * H in hour] for d, t in start.items()}
        u, late = near[-1], [d for d in D if c.ski.winter(d) >= 2019]          # CABP8 for Copper: CABP6 has long runs of zeros
        with cf.ThreadPoolExecutor(4) as pool:
            got.update({(u, d): v for d, v in zip(late, pool.map(lambda d: caic(u, start[d]), late))})
        rows += [[p, d, k, round(st.mean(v), 1), len(v)] for (k, d), v in got.items() if len(v) >= 15]
    with open(data / "storm-ski/summit_wind_days.csv", "w", newline="") as f:
        csv.writer(f).writerows([["place", "day", "station", "kt", "hours"], *sorted(rows, key=str)])
    print(collections.Counter((r[0], r[2]) for r in rows))


def calm(data, share=.2):
    """{(place, day): (is it outside its station's windiest fifth of fresh days, rank 0 to 1 among them, station)}: the airport station's where it read, else the avalanche center's."""
    import numpy as np
    by = collections.defaultdict(dict)
    with open(data / "storm-ski/summit_wind_days.csv") as f:
        for r in csv.DictReader(f):
            by[r["station"], r["place"]][dt.date.fromisoformat(r["day"])] = float(r["kt"])
    out, line = {}, {}
    for (s, p), x in sorted(by.items(), key=lambda k: k[0][0] in PAIR):          # the airport station's last, so that it stays
        v = np.array(list(x.values()))
        line[s] = float(np.quantile(v, 1 - share))
        out.update({(p, d): (k < line[s], float((v < k).mean() + (v == k).mean() / 2), s) for d, k in x.items()})
    return out, line


def rated_days(repo, data):
    import numpy as np
    c, _, at, _ = fresh(repo, data)
    with open(data / "storm-ski/colorado_words_key.csv") as f:
        key = {r["id"]: (r["place"], dt.date.fromisoformat(r["day"])) for r in csv.DictReader(f)}
    wind, line = calm(data)
    with open(data / "storm-ski/colorado_ratings.csv") as f:
        rows = [(*key[r["id"]], float(r["rating"])) for r in csv.DictReader(f) if r["rating"] not in ("", "-") and key[r["id"]] in wind]
    q = [at[p].day(d) for p, d, _ in rows]
    return c, np.array([r[0] for r in rows]), np.array([c.ski.winter(r[1]) for r in rows]), np.array([r[2] for r in rows]), [wind[r[:2]] for r in rows], q, line


def verdict(share, low):
    """The rule of the look: does wind tell something?"""
    return "Wind tells something" if share >= .6 and low > .5 else "Nothing to go on"


def tries(repo, data, k=300):
    import numpy as np
    c, place, winter, _, wind, _, line = rated_days(repo, data)
    ok, g = np.array([w[0] for w in wind]), np.random.default_rng(642)
    print("lines, kt: " + ", ".join(f"{s} {v:.0f}" for s, v in line.items()) + f"; rated days with a wind {len(ok)}: " + ", ".join(f"{c.GAUGE[p][1]} {(place == p).sum()}, windy {(~ok[place == p]).sum()}" for p in sorted(set(place))))
    for lift in (0, .4, .7, 1., 1.4):
        got, truth = collections.Counter(), []
        for _ in range(k):
            r = c.above(place, ok, np.clip(np.round(3 + lift * (ok - .5) + g.normal(0, 1, len(ok))), 1, 5), winter, g, 200)
            truth.append(r[0])
            got[verdict(*r[:2])] += 1
        print(f"calm days ride {lift} points better (win {np.mean(truth):.0%} of pairs): tells something in {got['Wind tells something'] / k:.0%}")


def look(repo, data, ruled):
    import numpy as np
    assert str(ruled) == "--ruled"
    c, place, winter, score, wind, q, line = rated_days(repo, data)
    ok, rank, g = np.array([w[0] for w in wind]), np.array([w[1] for w in wind]), np.random.default_rng(643)

    def say(name, k, i=slice(None)):
        a, lo, hi = c.above(place[i], k[i], score[i], winter[i], g)
        print(f"{name}: {a:.0%} (90% {lo:.0%} to {hi:.0%}), {k[i].sum()} against {(~k[i]).sum()}")
        return a, lo
    print("lines, kt: " + ", ".join(f"{s} {v:.0f}" for s, v in line.items()))
    word = verdict(*say("calm days rated above windy ones", ok))
    print(f"   **{word}**")
    old = np.array([x["good"] for x in q])
    rest = np.array([x["Light"] and x["Stays cold"] for x in q])
    if word == "Wind tells something":
        say("2. good ski day, 700 mb wind, these days", old)
        say("2. good ski day, measured wind, these days", rest & ok)
    print("beside it, no reading")
    for p in sorted(set(place)):
        say(f"   {c.GAUGE[p][1]}", ok, place == p)
    a = rank < np.median(rank)
    say("   calmer half against windier half", a)
    for lo, hi in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)):
        i = (rank >= lo) & (rank < hi)
        print(f"   wind rank {lo:.1f} to {min(hi, 1):.1f}: {i.sum()} days, average rating {score[i].mean():.2f}, 1 to 5 {[int((score[i] == s).sum()) for s in range(1, 6)]}")


def words(repo, data, reports):
    c, days, _, _ = fresh(repo, data)

    def told():
        x = c.said(reports)
        return {k for k in days if any(c.ski.riding(" " * 34 + "\n" + w) for w in x.get(k, []))}
    near = told()
    c.NEAR = 40
    more = told() - near
    print(f"fresh days with words within 25 km {len(near)}; with none there but some within 40 km {len(more)}: " + ", ".join(f"{c.GAUGE[p][1]} {n}" for p, n in collections.Counter(p for p, _ in more).items()))


def madis(work):
    import numpy as np
    from scipy.io import netcdf_file
    place, seen, files = {"Winter Park": (39.862, -105.777), "Copper": (39.48, -106.15), "Steamboat": (40.455, -106.744)}, collections.defaultdict(set), []
    for d in (dt.date(y, m, n) for y in range(2011, 2020) for m, n in ((1, 15), (3, 2))):
        gz, nc = work / f"{d:%Y%m%d}_1800.gz", work / "one.nc"
        if not gz.exists() and fetch(MADIS.format(d=d), gz) is None:
            continue
        with gzip.open(gz) as a, open(nc, "wb") as b:
            shutil.copyfileobj(a, b)
        n = netcdf_file(nc, "r", mmap=False).variables
        files.append(d)
        la, lo, up, kt = (n[k][:] for k in ("latitude", "longitude", "elevation", "windSpeed"))
        for p, (y, x) in place.items():
            for i in np.flatnonzero((111.2 * np.hypot(la - y, (lo - x) * np.cos(np.radians(y))) <= 14) & (up >= 3100) & (abs(kt) < 200)):
                seen[p, b"".join(n["stationId"][i]).decode("latin1").strip("\0 "), round(float(up[i]) * 3.281)].add(d)
    for k, v in sorted(seen.items()):
        print(*k, f"{len(v)} of {len(files)} files")


if __name__ == "__main__":
    {"pull": pull, "count": count, "words": words, "madis": madis, "days": days_wind, "tries": tries, "look": look}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
