"""Which summit stations could show the wind on Colorado's fresh days (after PLAN section 64). Counts and the wind alone: it reads WHICH days have a rating, never the rating.

  python3 summit_cover.py pull  WORK                     Iowa State's airport stations: 0CO (Mines Peak above Berthoud Pass, 12,480 ft), CCU (Copper's top, 12,030 ft); two minutes, 15 MB
  python3 summit_cover.py count REPO DATA WORK           days each covers (5 of the 8 hours from 16Z), the wind it had, and what the avalanche center's stations fill since 2019-20
  python3 summit_cover.py words REPO DATA REPORTS        fresh days with words within 40 km but none within 25 (REPORTS: pull_colorado_words.py's folder)
  python3 summit_cover.py madis WORK                     which high stations NOAA's archive had at 18Z on Jan 15 and Mar 2, 2011 to 2019 (350 MB; needs scipy)
"""
import collections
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
    {"pull": pull, "count": count, "words": words, "madis": madis}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
