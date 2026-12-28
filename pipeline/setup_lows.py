#!/usr/bin/env python3
"""Which way a low goes, counted over the ensembles' members and from run to run, the wind over northern Colorado, and four models side by side. For the words of
pipeline/SCAN.md, "The setup", beside setup_table.py's page: it moves no number. Asked for by Aybars on Dec 27 2026 ("if you need to to pull other weather models or charts ... you should").

Usage:
    setup_lows.py run <flow checkout>      reads each source's newest 00z or 12z run once, writes latest/setup_lows.md (run by .github/workflows/flow.yml)

  runs/lows_<source>/<YYYYMMDDHH>.json     what the page needs; kept 7 days here and for good on runs-<season> (keep_runs.yml), so a look back can see what was known that day.
                                           At most two runs of a source are read in one check: the newest, then older ones until there is a day of them, for how the count moved

Sources: the members of ECMWF's ensemble and of NOAA's GEFS; the single runs of ECMWF, its AI model (AIFS), NOAA's GFS and Canada's GDPS. All open data, read half a degree
apart over the West at 5 am MST (12z), days 2 to 8. Reading a run needs pygrib and numpy; the page does not.
  low         the deepest closed low at 500 mb from Utah to the eastern Plains (30 to 47 N, 94 to 112 W): heights at least 15 m higher all round it 4 degrees out
  south       below 39 N: over the southern Rockies or the southern Plains; north: from there up. The place named is under the middle of those members' lows
  wind        700 mb over Steamboat, averaged over the 24 hours to 5 am: every 6 hours from the average of the GEFS members and from its control run alone, as in the Colorado finding
              (PR 355, research/PLAN.md section 76), every 12 from the single runs. East side: from 350 degrees round through east to 180

What each track brings at each mountain was here for an evening and came out (Dec 27 2026): on 13 past storms the split mixed in lows of other storms, called a gap clear where nothing
fell, and changed from run to run (pipeline/SCAN-NOTES.md). Before it returns, it needs a test of its own on past storms.
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402
import setup_table as st  # noqa: E402

BOX, LINE, STEAMBOAT = (30, 47, -112, -94), 39, (40.45, -106.75)
EC, GEFS, GFS, MSC = st.MODELS["ecmwf"][1], "https://noaa-gefs-pds.s3.amazonaws.com", st.MODELS["gfs"][1], "https://dd.weather.gc.ca"
SOURCES = {"ecmwf_ens": ("European members", EC), "gefs": ("American members", GEFS), "ecmwf": ("European", EC), "aifs": ("European AI", EC), "gfs": ("American", GFS), "gdps": ("Canadian", MSC)}
MEMBERS, SINGLES = ("ecmwf_ens", "gefs"), ("ecmwf", "aifs", "gfs", "gdps")
OVER = {"western Montana": (47, -112), "eastern Montana": (47, -107), "North Dakota": (47.4, -100.5), "South Dakota": (44.4, -100.5), "Minnesota": (46, -95), "Iowa": (42, -94), "western Wyoming": (43, -110), "eastern Wyoming": (43, -105.8),
        "the Nebraska Panhandle": (41.9, -102.8), "eastern Nebraska": (41.3, -98.3), "Utah": (39.5, -111.5), "western Colorado": (39, -107.6), "eastern Colorado": (39, -103.5), "western Kansas": (38.5, -100.6), "eastern Kansas": (38.5, -96.8),
        "Arizona": (34.3, -111.5), "western New Mexico": (34.5, -107.7), "eastern New Mexico": (34.5, -104.3), "the Texas Panhandle": (35.3, -101.6), "Oklahoma": (35.6, -97.5), "west Texas": (31.7, -102), "central Texas": (31.3, -97.5), "Mexico": (29.5, -107)}
CANADA = {"z5": "GeopotentialHeight_IsbL-0500", "t7": "AirTemp_IsbL-0700", "t6": "AirTemp_IsbL-0600", "u7": "WindU_IsbL-0700", "v7": "WindV_IsbL-0700", "p": "Precip-Accum_Sfc"}


# ---------- reading ----------
def mornings(run):
    """The forecast hours that fall at 12z, days 2 to 8."""
    return [h for h in range(48, 193, 12) if (run.hour + h) % 24 == 12]


def west(msg):
    """One GRIB message over the West, st.grid()'s points, whichever way its rows run."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    y = (st.grid()[0] - g["latitudeOfFirstGridPointInDegrees"]) / g["jDirectionIncrementInDegrees"] * (1 if g["jScansPositively"] else -1)
    x = ((st.grid()[1] - g["longitudeOfFirstGridPointInDegrees"]) % 360) / g["iDirectionIncrementInDegrees"]
    return g.values[np.ix_(np.rint(y).astype(int), np.rint(x).astype(int) % g["Ni"])]


def wanted(client, m, run, h, fields):
    """[(key, file, first byte, last byte)] of one hour; the key is a field, or (member, field)."""
    day, z = f"{run:%Y%m%d}", f"{run:%H}"
    if m in ("ecmwf_ens", "ecmwf", "aifs"):
        kind = {"ecmwf_ens": "ifs/0p25/enfo", "ecmwf": "ifs/0p25/oper", "aifs": "aifs-single/0p25/oper"}[m]
        f = f"{day}/{z}z/{kind}/{day}{z}0000-{h}h-{'enfo-ef' if m == 'ecmwf_ens' else 'oper-fc'}"
        names = {(st.FIELDS[k][0], st.FIELDS[k][2] and str(st.FIELDS[k][2])): k for k in fields}
        out = [((x["number"], k) if m == "ecmwf_ens" else k, f + ".grib2", x["_offset"], x["_offset"] + x["_length"] - 1) for x in map(json.loads, client.get(f + ".index").decode().splitlines())
               if (k := names.get((x["param"], x.get("levelist")))) and (m != "ecmwf_ens" or x["type"] == "pf")]
    elif m == "gdps":
        out = [(k, f"{day}/WXO-DD/model_gdps/15km/{z}/{h:03d}/{day}T{z}Z_MSC_GDPS_{CANADA[k]}_LatLon0.15_PT{h:03d}H.grib2", None, None) for k in fields]
    else:
        f = f"gfs.{day}/{z}/atmos/gfs.t{z}z.pgrb2.0p50.f{h:03d}"
        got = st.records("gfs", client.get(f + ".idx").decode(), h)
        out = [(k, f, *got[k]) for k in fields]
    if len(out) < len(fields) * (50 if m == "ecmwf_ens" else 1):
        raise RuntimeError(f"{m} hour {h}: only {len(out)} fields")
    return out


def member(client, run, n, h, what=("HGT", "500 mb")):
    """One field of one GEFS member at one hour: 0 is the control, "avg" the average of them all."""
    f = f"gefs.{run:%Y%m%d}/{run:%H}/atmos/pgrb2ap5/ge{'avg' if n == 'avg' else f'p{n:02d}' if n else 'c00'}.t{run:%H}z.pgrb2a.0p50.f{h:03d}"
    r = next(r for r in baf.parse_idx(client.get(f + ".idx").decode()) if (r["var"], r["level"]) == what)
    return client.get(f, r["offset"], r["end"])


def read(m, run, client=None, value=west):
    """What the page needs of one run, or None if it isn't all up yet."""
    client = client or baf.Client(threads=16, retries=2, base=SOURCES[m][1], opener=st.opener)
    hours, pool = mornings(run), client.pool
    fetch = lambda jobs: dict(zip([j[0] for j in jobs], pool.map(lambda j: value(client.get(*j[1:])), jobs)))          # noqa: E731
    mean = lambda w, hs: blowing([st.at(w[h, "u7"], *STEAMBOAT) for h in hs], [st.at(w[h, "v7"], *STEAMBOAT) for h in hs])          # noqa: E731
    try:
        if m == "gefs":
            member(client, run, 30, hours[-1])          # the last file first: a run that isn't all up is told at once
            jobs = [(n, h) for h in hours for n in range(31)]
            got = dict(zip(jobs, pool.map(lambda j: low(value(member(client, run, *j))), jobs)))
            jobs = [(n, h, k) for n in ("avg", 0) for h in range(hours[0] - 24, hours[-1] + 1, 6) for k in ("u7", "v7")]
            wind = dict(zip(jobs, pool.map(lambda j: value(member(client, run, *j[:2], (st.FIELDS[j[2]][1], "700 mb"))), jobs)))
            wind = {n: {j[1:]: v for j, v in wind.items() if j[0] == n} for n in ("avg", 0)}
            return {"lows": {h: [got[n, h] for n in range(31)] for h in hours}, "average": {h: mean(wind["avg"], range(h - 24, h + 1, 6)) for h in hours}, "wind": {h: mean(wind[0], range(h - 24, h + 1, 6)) for h in hours}}
        if m == "ecmwf_ens":
            wanted(client, m, run, hours[-1], ("z5",))
            z = {h: fetch(wanted(client, m, run, h, ("z5",))) for h in hours}
            return {"lows": {h: [low(z[h][k]) for k in sorted(z[h], key=lambda k: int(k[0]))] for h in hours}}
        need = {h: ("z5", "t7", "t6", "u7", "v7", "p") if h in hours else ("u7", "v7", "p") if h + 24 in hours else ("u7", "v7") for h in range(hours[0] - 24, hours[-1] + 1, 12)}
        got = fetch([((h, k), *w) for h, x in zip(need, pool.map(lambda h: wanted(client, m, run, h, need[h]), need)) for k, *w in x])
    except baf.NotFound:
        return None
    inch = 1000 / 25.4 if m == "ecmwf" else 1 / 25.4          # ECMWF's own run gives metres, its AI model and the others kg/m2
    return {"lows": {h: low(got[h, "z5"]) for h in hours}, "wind": {h: mean(got, range(h - 24, h + 1, 12)) for h in hours},
            "places": {c: {h: [round(st.at(got[h, f"t{str(lev)[0]}"], la, lo) - 273.15, 1), round(max(0., st.at(got[h, "p"], la, lo) - st.at(got[h - 24, "p"], la, lo)) * inch, 2)] for h in hours} for c, (_, la, lo, lev) in st.PLACES.items()}}


# ---------- what the maps show ----------
def low(z):
    """[latitude, longitude] of the deepest closed low in the box, or None."""
    lat, lon = st.grid()
    n, found = round(4 / st.STEP), []
    for i in range(n, len(lat) - n):
        for j in range(n, len(lon) - n):
            if BOX[0] <= lat[i] <= BOX[1] and BOX[2] <= lon[j] <= BOX[3]:
                box = z[i - n:i + n + 1, j - n:j + n + 1]
                if z[i, j] == box.min() and min(box[0].min(), box[-1].min(), box[:, 0].min(), box[:, -1].min()) >= z[i, j] + 15:
                    found.append((float(z[i, j]), float(lat[i]), float(lon[j])))
    return list(min(found)[1:]) if found else None


def blowing(u, v):
    """[degrees it blows from, knots] of the average wind."""
    u, v = sum(u) / len(u), sum(v) / len(v)
    return [round(math.degrees(math.atan2(-u, -v))) % 360, round(st.KT * math.hypot(u, v))]


def east(degrees):
    """Whether a wind from there is on the east side."""
    return not 180 <= degrees < 350


def over(p):
    """The place a low is over, in words."""
    return "none" if p is None else min(OVER, key=lambda k: (OVER[k][0] - p[0]) ** 2 + ((OVER[k][1] - p[1]) * .77) ** 2)


def ways(lows):
    """[the lows south of the line, the lows north of it]."""
    has = [p for p in lows if p]
    return [p for p in has if p[0] < LINE], [p for p in has if p[0] >= LINE]


# ---------- the page ----------
def page(got, now):
    """got: {source: {run: what read() gave}}, the newest day of runs."""
    L = ["# Which way a low goes, the wind, and four models (generated)", ""]
    if not got:
        return "\n".join(L + ["MISSING: no run could be read.", ""])
    new = {m: max(x) for m, x in got.items()}
    at = {m: {r: {part: ({r + dt.timedelta(hours=int(h)): v for h, v in y.items()} if part != "places" else {c: {r + dt.timedelta(hours=int(h)): v for h, v in q.items()} for c, q in y.items()}) for part, y in x.items() if part in ("lows", "average", "wind", "places")}
                  for r, x in runs.items()} for m, runs in got.items()}
    L += ["Runs: " + "; ".join(f"{SOURCES[m][0]} {new[m]:%Hz %-m/%-d}" + (" **OLD**" if now - new[m] > dt.timedelta(hours=st.FRESH_H) else "") if m in new else f"{SOURCES[m][0]} **MISSING**" for m in SOURCES) + ".", "",
          "For words only: nothing here moves inches, a row or a call. Use: `pipeline/SCAN.md`, \"The setup\". What each word means: `pipeline/setup_lows.py`.", ""]
    ones, days = [m for m in SINGLES if m in new], sorted(t for t in {t for m in new for t in at[m][new[m]]["lows"]} if t > now)
    for m in MEMBERS:
        if m not in new:
            continue
        runs = sorted(got[m], reverse=True)
        L += [f"## {SOURCES[m][0]}: closed lows at 5 am, from Utah to the Plains", "", f"South or north of {LINE} N, and what the middle one is over.", "", "| Morning | South | North | No low |" + "".join(f" {r:%Hz %-m/%-d}: S / N / none |" for r in runs[1:]), "|---|---|---|---|" + "---|" * (len(runs) - 1)]
        for t in days:
            if t not in at[m][runs[0]]["lows"]:
                continue
            all_ = at[m][runs[0]]["lows"][t]
            cell = lambda g: "0" if not g else f"{len(g)}, {over([statistics.median(p[i] for p in g) for i in (0, 1)])}"          # noqa: E731
            south, north = ways(all_)
            was = [(lambda x: f"{len(ways(x)[0])} / {len(ways(x)[1])} / {len(x) - sum(map(len, ways(x)))}")(at[m][r]["lows"][t]) if t in at[m][r]["lows"] else "not reached" for r in runs[1:]]
            L.append(f"| {st.when(t, 0)} | {cell(south)} | {cell(north)} | {len(all_) - len(south) - len(north)} |" + "".join(f" {x} |" for x in was))
        L.append("")
    if ones:
        L += ["## Four models: the low at 5 am", "", "| Morning | " + " | ".join(SOURCES[m][0] for m in ones) + " |", "|---|" + "---|" * len(ones)]
        L += [f"| {st.when(t, 0)} | " + " | ".join(over(x[t]) if t in (x := at[m][new[m]]["lows"]) else "not reached" for m in ones) + " |" for t in days] + [""]
    blow = [(n, at[m][new[m]][part]) for m, part, n in [("gefs", "average", "American average of 31"), ("gefs", "wind", "one of the 31 (control)"), *((m, "wind", SOURCES[m][0]) for m in ones)] if m in new and part in at[m][new[m]]]
    if blow:
        side = lambda w: f"{st.compass(w[0])} {w[1]} kt" + ", **east side**" * east(w[0])          # noqa: E731
        L += ["## The wind over Steamboat, 700 mb, the 24 hours to 5 am", "", "| Morning | " + " | ".join(n for n, _ in blow) + " |", "|---|" + "---|" * len(blow)]
        L += [f"| {st.when(t, 0)} | " + " | ".join(side(x[t]) if t in x else "not reached" for _, x in blow) + " |" for t in days] + [""]
    if ones:
        L += ["## Four models at three places", "", f"Water in the 24 hours to 5 am, on each model's own grid, and how cold: {' / '.join(SOURCES[m][0] for m in ones)}.", "",
              "| 5 am | " + " | ".join(f"{n.split(' (')[0]}: water | cold" for n, *_ in st.PLACES.values()) + " |", "|---|" + "---|" * (2 * len(st.PLACES))]
        for t in days:
            one = lambda c, i, f: " / ".join(f(x[t][i]) if t in (x := at[m][new[m]]["places"][c]) else "?" for m in ones)          # noqa: E731
            L.append(f"| {st.when(t, 0)} | " + " | ".join(f"{one(c, 1, lambda v: f'{v:.2f}' + chr(34))} | {one(c, 0, lambda v: f'{v:.0f}')} C" for c in st.PLACES) + " |")
    return "\n".join(L + [""])


# ---------- the job ----------
def run(flow, now, reader=read):
    """Store each source's newest run if it isn't yet, and older runs of its last day; write the page. A source that fails is left on its older run, or out."""
    first = now.replace(hour=now.hour // 12 * 12, minute=0, second=0, microsecond=0)

    def one(m):
        folder, half = flow / f"runs/lows_{m}", dt.timedelta(hours=12)
        have, read_ = set(st.load(folder)), 0
        newest = None
        for r in (first - k * half for k in range(5)):
            if newest and newest - r > 2 * half or read_ == 2 or not newest and first - r > 2 * half:
                return
            if r in have:
                newest = newest or r
                continue
            try:
                x = reader(m, r)
                if x is None:
                    continue
                text = json.dumps({"run": f"{r:%Y%m%d%H}", "source": m, **x}, separators=(",", ":"), allow_nan=False)
            except Exception as e:                          # noqa: BLE001  the archives are someone else's: say so, try again next check
                print(f"::warning::setup_lows: {m} {r:%Y%m%d%H}: {type(e).__name__}: {e}"[:300])
                return
            folder.mkdir(parents=True, exist_ok=True)
            tmp = folder / f"{r:%Y%m%d%H}.tmp"
            tmp.write_text(text)
            tmp.replace(folder / f"{r:%Y%m%d%H}.json")
            newest, read_ = newest or r, read_ + 1

    def write():
        got = {}
        for m in SOURCES:
            have = st.load(flow / f"runs/lows_{m}")
            for r in [r for r in have if now - r > dt.timedelta(days=st.KEEP_DAYS)]:
                have.pop(r).unlink()
            if have:
                got[m] = {r: json.loads(f.read_text()) for r, f in have.items() if max(have) - r <= dt.timedelta(days=1)}
        (flow / "latest").mkdir(exist_ok=True)
        (flow / "latest/setup_lows.md").write_text(page(got, now))
        return got
    write()          # fetch_flow.py clears latest/: if the step runs out of time below, the page from the runs in hand is there
    with cf.ThreadPoolExecutor(2) as ex:          # two sources at a time: each has 16 threads of its own
        list(ex.map(one, SOURCES))
    return write()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        sys.exit(__doc__)
    done = run(pathlib.Path(sys.argv[2]), dt.datetime.now(dt.timezone.utc))
    print("setup_lows: " + (", ".join(f"{m} {max(x):%Y%m%d%H}" for m, x in done.items()) or "no run read"))
