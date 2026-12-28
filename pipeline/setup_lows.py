#!/usr/bin/env python3
"""Which way a storm's low leaves, counted over the ensembles' members, what each way brings, and four models side by side. For the words of pipeline/SCAN.md,
"The setup", beside setup_table.py's page: it moves no number. Asked for by Aybars on Dec 27 2026 ("if you need to to pull other weather models or charts ... you should").

Usage:
    setup_lows.py run <flow checkout>      reads each source's newest 00z or 12z run once, writes latest/setup_lows.md (run by .github/workflows/flow.yml)

  runs/lows_<source>/<YYYYMMDDHH>.json     what the page needs; kept 7 days here and for good on runs-<season> (keep_runs.yml), so a look back can see what was known that day

Sources: the members of ECMWF's ensemble and of NOAA's GEFS; the single runs of ECMWF, its AI model (AIFS), NOAA's GFS and Canada's GDPS. All open data, read half a degree
apart over the West at 5 am MST (12z), days 2 to 8. Reading a run needs pygrib and numpy; the page needs numpy.
  low         the deepest closed low at 500 mb from western New Mexico and Montana to the eastern Plains (28 to 50 N, 94 to 112 W): heights at least 15 m higher all round it 4 degrees out
  south       below 39 N: over the southern Rockies or the southern Plains; north: from there up. The line was set before any snow was looked at
  key time    the morning on which most members of an ensemble have such a low (the earliest of equals): there its members are split
  each way    the middle member's water on the model's own coarse grid, from 36 hours before the key time to 24 after, for the members that go south and for those that go north, each
              ensemble apart. "clear" when both lean the same way and shuffling the members inside each ensemble gives as big a gap in ranks at most 5 times in 100; with seven places,
              one can still be luck. Says which place gains, never how much falls. An ensemble with fewer than 5 members one way is left out
"""
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402
import setup_table as st  # noqa: E402

BOX, LINE, BEFORE, AFTER, FEW = (28, 50, -112, -94), 39, 36, 24, 5
EC, GEFS, GFS, MSC = st.MODELS["ecmwf"][1], "https://noaa-gefs-pds.s3.amazonaws.com", st.MODELS["gfs"][1], "https://dd.weather.gc.ca"
SOURCES = {"ecmwf_ens": ("European members", EC), "gefs": ("American members", GEFS), "ecmwf": ("European", EC), "aifs": ("European AI", EC), "gfs": ("American", GFS), "gdps": ("Canadian", MSC)}
SINGLES = [m for m in SOURCES if m not in ("ecmwf_ens", "gefs")]
SNOW = {"Alta": (40.577, -111.638), "Jackson": (43.595, -110.87), "Steamboat": (40.45, -106.75), "Winter Park": (39.85, -105.75), "A-Basin": (39.64, -105.87), "Copper": (39.48, -106.15), "Snowmass": (39.19, -106.95)}
OVER = {"western Montana": (47, -112), "eastern Montana": (47, -107), "North Dakota": (47.4, -100.5), "South Dakota": (44.4, -100.5), "Minnesota": (46, -95), "Iowa": (42, -94), "western Wyoming": (43, -110), "eastern Wyoming": (43, -105.8),
        "the Nebraska Panhandle": (41.9, -102.8), "eastern Nebraska": (41.3, -98.3), "Utah": (39.5, -111.5), "western Colorado": (39, -107.6), "eastern Colorado": (39, -103.5), "western Kansas": (38.5, -100.6), "eastern Kansas": (38.5, -96.8),
        "Arizona": (34.3, -111.5), "western New Mexico": (34.5, -107.7), "eastern New Mexico": (34.5, -104.3), "the Texas Panhandle": (35.3, -101.6), "Oklahoma": (35.6, -97.5), "west Texas": (31.7, -102), "central Texas": (31.3, -97.5),
        "Mexico": (29, -106.5), "Alberta": (50.5, -111.5), "Saskatchewan": (50.5, -106), "Manitoba": (50.5, -99)}
CANADA = {"z5": "GeopotentialHeight_IsbL-0500", "t7": "AirTemp_IsbL-0700", "t6": "AirTemp_IsbL-0600", "p": "Precip-Accum_Sfc"}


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


def lines(client, f):
    return [json.loads(x) for x in client.get(f + ".index").decode().splitlines()]


def wanted(client, m, run, h, fields):
    """[(key, file, first byte, last byte)] of one hour; the key is a field, or (member, field)."""
    day, z = f"{run:%Y%m%d}", f"{run:%H}"
    if m in ("ecmwf_ens", "ecmwf", "aifs"):
        kind = {"ecmwf_ens": "ifs/0p25/enfo", "ecmwf": "ifs/0p25/oper", "aifs": "aifs-single/0p25/oper"}[m]
        f = f"{day}/{z}z/{kind}/{day}{z}0000-{h}h-{'enfo-ef' if m == 'ecmwf_ens' else 'oper-fc'}"
        names = {(st.FIELDS[k][0], st.FIELDS[k][2] and str(st.FIELDS[k][2])): k for k in fields}
        out = [((x["number"], k) if m == "ecmwf_ens" else k, f + ".grib2", x["_offset"], x["_offset"] + x["_length"] - 1) for x in lines(client, f)
               if (k := names.get((x["param"], x.get("levelist")))) and (m != "ecmwf_ens" or x["type"] == "pf")]
    elif m == "gdps":
        out = [(k, f"{day}/WXO-DD/model_gdps/15km/{z}/{h:03d}/{day}T{z}Z_MSC_GDPS_{CANADA[k]}_LatLon0.15_PT{h:03d}H.grib2", None, None) for k in fields]
    else:
        f = f"gfs.{day}/{z}/atmos/gfs.t{z}z.pgrb2.0p50.f{h:03d}"
        got = st.records("gfs", client.get(f + ".idx").decode(), h)
        out = [(k, f, *got[k]) for k in fields]
    if len(out) < len(fields):
        raise RuntimeError(f"{m} hour {h}: {len(out)} of {len(fields)} fields")
    return out


def member(client, run, n, h, what=("HGT", "500 mb")):
    """One field of one GEFS member at one hour: 500 mb heights, or the water of the 6 hours before."""
    f = f"gefs.{run:%Y%m%d}/{run:%H}/atmos/pgrb2ap5/ge{f'p{n:02d}' if n else 'c00'}.t{run:%H}z.pgrb2a.0p50.f{h:03d}"
    r = next(r for r in baf.parse_idx(client.get(f + ".idx").decode()) if (r["var"], r["level"]) == what and (what[0] == "HGT" or r["ftime"] == f"{h - 6}-{h} hour acc fcst"))
    return client.get(f, r["offset"], r["end"])


def read(m, run, client=None, value=west):
    """What the page needs of one run, or None if it isn't all up yet."""
    client = client or baf.Client(threads=16, retries=2, base=SOURCES[m][1], opener=lambda req: urllib.request.urlopen(req, timeout=20).read())
    hours, pool = mornings(run), client.pool
    fetch = lambda jobs: dict(zip([j[0] for j in jobs], pool.map(lambda j: value(client.get(*j[1:])), jobs)))          # noqa: E731
    try:
        if m == "gefs":
            jobs = [(n, h) for h in reversed(hours) for n in range(31)]          # the last hour first: a run that isn't all up is told at once
            member(client, run, 30, hours[-1] + AFTER)
            got = dict(zip(jobs, pool.map(lambda j: low(value(member(client, run, *j))), jobs)))
            lows = {h: [got[n, h] for n in range(31)] for h in hours}
            key = most(lows)
            jobs = [(n, h) for n in range(31) for h in range(key - BEFORE + 6, key + AFTER + 1, 6)]
            got = dict(zip(jobs, pool.map(lambda j: here(value(member(client, run, *j, ("APCP", "surface")))), jobs)))
            return {"lows": lows, "key": key, "water": {p: [round(sum(got[j][p] for j in jobs if j[0] == n) / 25.4, 3) for n in range(31)] for p in SNOW}}
        if m == "ecmwf_ens":
            wanted(client, m, run, hours[-1] + AFTER, ("p",))
            z = {h: fetch(wanted(client, m, run, h, ("z5",))) for h in hours}
            lows = {h: [low(z[h][k]) for k in sorted(z[h], key=lambda k: int(k[0]))] for h in hours}
            key = most(lows)
            a, b = ({k: here(v) for k, v in fetch(wanted(client, m, run, h, ("p",))).items()} for h in (key - BEFORE, key + AFTER))
            return {"lows": lows, "key": key, "water": {p: [round((b[k][p] - a[k][p]) * 1000 / 25.4, 3) for k in sorted(a, key=lambda k: int(k[0]))] for p in SNOW}}
        rain = sorted({h - d for h in hours for d in (0, 24)})
        jobs = [((h, k), *w) for h, x in zip(rain, pool.map(lambda h: wanted(client, m, run, h, ("z5", "t7", "t6", "p") if h in hours else ("p",)), rain)) for k, *w in x]
        got = fetch(jobs)
    except baf.NotFound:
        return None
    inch = 1000 / 25.4 if m == "ecmwf" else 1 / 25.4          # ECMWF's own run gives metres, its AI model and the others kg/m2
    return {"lows": {h: low(got[h, "z5"]) for h in hours},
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


def most(lows):
    """The hour at which most members have a low, the earliest of equals."""
    return max(lows, key=lambda h: (sum(x is not None for x in lows[h]), -h))


def here(v):
    """A field at the seven places."""
    return {p: st.at(v, *q) for p, q in SNOW.items()}


def over(p):
    """The place a low is over, in words."""
    return "none" if p is None else min(OVER, key=lambda k: (OVER[k][0] - p[0]) ** 2 + ((OVER[k][1] - p[1]) * .77) ** 2)


def ways(lows):
    """(members with a low, how many of them south of the line, how many north)."""
    has = [p for p in lows if p]
    return len(has), sum(p[0] < LINE for p in has), sum(p[0] >= LINE for p in has)


def verdict(pairs, n=4000):
    """Is one way wetter? pairs: [(south's water, north's), ...], one an ensemble. Members are shuffled inside their own ensemble; the gap is in mean ranks, as shares of the ensemble."""
    import numpy as np
    rng, gaps, shuffled = np.random.default_rng(0), [], np.zeros(n)
    for a, b in pairs:
        x = np.array(a + b)
        rank = ((x[:, None] > x).sum(1) + .5 * (x[:, None] == x).sum(1)) / len(x)          # ties share a rank
        gaps.append(rank[:len(a)].mean() - rank[len(a):].mean())
        y = rng.permuted(np.tile(rank, (n, 1)), axis=1)
        shuffled += y[:, :len(a)].mean(1) - y[:, len(a):].mean(1)
    if min(gaps) < 0 < max(gaps):
        return "the two disagree"
    if (abs(shuffled) >= abs(sum(gaps)) - 1e-9).mean() > .05:
        return "could be luck"
    return f"clear: more on the {'southern' if sum(gaps) > 0 else 'northern'} track"


# ---------- the page ----------
def page(got, now):
    """got: {source: (run, what read() gave)}."""
    import numpy as np
    L = ["# Which way the low goes, and four models (generated)", ""]
    if not got:
        return "\n".join(L + ["MISSING: no run could be read.", ""])
    L += ["Runs: " + "; ".join(f"{SOURCES[m][0]} {got[m][0]:%Hz %-m/%-d}" + (" **OLD**" if now - got[m][0] > dt.timedelta(hours=st.FRESH_H) else "") if m in got else f"{SOURCES[m][0]} MISSING" for m in SOURCES) + ".", "",
          "For words only: nothing here moves inches, a row or a call. Use: `pipeline/SCAN.md`, \"The setup\". What each word means: `pipeline/setup_lows.py`.", "",
          "## Where a closed low is at 5 am, from the Rockies to the Plains", "",
          "| Morning | European members: south / north | American members: south / north | " + " | ".join(SOURCES[m][0] for m in SINGLES) + " |", "|---|---|---|" + "---|" * len(SINGLES)]
    by = {m: {r + dt.timedelta(hours=int(h)): v for h, v in x["lows"].items()} for m, (r, x) in got.items()}
    days = sorted(t for t in set().union(*by.values()) if t > now)
    for t in days:
        row = []
        for m in SOURCES:
            if t not in by.get(m, {}):
                row.append("not reached" if m in by else "missing")
            elif m in SINGLES:
                row.append(over(by[m][t]))
            else:
                n, s, k = ways(by[m][t])
                row.append(f"{s} / {k} (of {len(by[m][t])})" if n else f"no low (of {len(by[m][t])})")
        L.append(f"| {st.when(t, 0)} | " + " | ".join(row) + " |")
    L += ["", f"South: below {LINE} N, the southern Rockies and southern Plains. A member not counted has no closed low there yet, or any more."]
    split, why = {}, []
    for m in ("ecmwf_ens", "gefs"):
        if m in got:
            r, x = got[m]
            t, lows = r + dt.timedelta(hours=x["key"]), {int(h): v for h, v in x["lows"].items()}[x["key"]]
            go = [[i for i, p in enumerate(lows) if p and (p[0] < LINE) == south] for south in (True, False)]
            if t <= now or min(map(len, go)) < FEW:
                why.append(f"{SOURCES[m][0]}: " + (f"not split, {len(go[0])} go south and {len(go[1])} north ({st.when(t, 0)})." if t > now else "their time has passed."))
            else:
                split[m] = t, go, x["water"]
    L += ["", "## What each way brings", ""]
    if split:
        L += ["The middle member's water, south / north, on each model's coarse grid: which place gains, never how much falls. " + " ".join(
              f"{SOURCES[m][0]}: {len(go[0])} south, {len(go[1])} north, low at {st.when(t, 0)}, water {st.when(t - dt.timedelta(hours=BEFORE), 0)} to {st.when(t + dt.timedelta(hours=AFTER), 0)}." for m, (t, go, _) in split.items()), "",
              "| | " + " | ".join(SOURCES[m][0] for m in split) + " | The gap |", "|---|" + "---|" * (len(split) + 1)]
        for p in SNOW:
            pairs = [tuple([w[p][i] for i in g] for g in go) for _, go, w in split.values()]
            L.append(f"| {p} | " + " | ".join(f'{np.median(a):.2f}" / {np.median(b):.2f}"' for a, b in pairs) + f" | {verdict(pairs)} |")
        L += [""] * bool(why)
    L += why or [] if split or why else ["MISSING: neither ensemble could be read."]
    ones = [m for m in SINGLES if m in got]
    L += ["", "## Four models at three places", "", f"Water in the 24 hours to 5 am, on each model's own grid, and how cold: {' / '.join(SOURCES[m][0] for m in ones)}.", "", "| 5 am | " + " | ".join(f"{n.split(' (')[0]}: water | cold" for n, *_ in st.PLACES.values()) + " |", "|---|" + "---|" * (2 * len(st.PLACES))]
    at = {m: {c: {r + dt.timedelta(hours=int(h)): v for h, v in y.items()} for c, y in x["places"].items()} for m, (r, x) in got.items() if m in SINGLES}
    for t in days:
        if any(t in at[m]["CLN"] for m in ones):
            one = lambda c, i, f: " / ".join(f(at[m][c][t][i]) if t in at[m][c] else "?" for m in ones)          # noqa: E731
            L.append(f"| {st.when(t, 0)} | " + " | ".join(f"{one(c, 1, lambda v: f'{v:.2f}' + chr(34))} | {one(c, 0, lambda v: f'{v:.0f}')} C" for c in st.PLACES) + " |")
    return "\n".join(L + [""])


# ---------- the job ----------
def run(flow, now, reader=read):
    """Store each source's newest run if it isn't yet, and write the page. A source that fails is left on its older run, or out."""
    newest, got = now.replace(hour=now.hour // 12 * 12, minute=0, second=0, microsecond=0), {}

    def one(m):
        folder = flow / f"runs/lows_{m}"
        for r in (newest - k * dt.timedelta(hours=12) for k in range(3)):
            if r in st.load(folder):
                return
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
            return
    with cf.ThreadPoolExecutor(2) as ex:          # two sources at a time: each has 16 threads of its own
        list(ex.map(one, SOURCES))
    for m in SOURCES:
        have = st.load(flow / f"runs/lows_{m}")
        for r in [r for r in have if now - r > dt.timedelta(days=st.KEEP_DAYS)]:
            have.pop(r).unlink()
        if have:
            got[m] = max(have), json.loads(have[max(have)].read_text())
    (flow / "latest").mkdir(exist_ok=True)
    (flow / "latest/setup_lows.md").write_text(page(got, now))
    return got


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        sys.exit(__doc__)
    done = run(pathlib.Path(sys.argv[2]), dt.datetime.now(dt.timezone.utc))
    print("setup_lows: " + (", ".join(f"{m} {r:%Y%m%d%H}" for m, (r, _) in done.items()) or "no run read"))
