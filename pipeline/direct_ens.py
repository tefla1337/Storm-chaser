#!/usr/bin/env python3
"""One ensemble run's water and snow at our sites, member by member, straight from where the run is posted, hours before Open-Meteo or Utah's charts have it.

  python3 pipeline/direct_ens.py 2026122612 OUT.json [--hours 24:36] [--from google|ecmwf|aws] [--model ecmwf|gefs]      (needs numpy and pygrib)
Run by hand it reads any posted run. Since Dec 26 2026 early_ens.py uses it twice a day for the European, as the files are posted (its header says who reads that). No number of ours starts from it. How its snow compares with Utah's charts: research/PLAN.md section 56.

READ. Every EVERY hours to END (day 10).
- ECMWF: 50 members from the ensemble file, the 51st, the control, from the single run's (ECMWF posts it there; checked against Open-Meteo's member 0). By byte range, and only the first CUT of each message:
  its rows run from the north pole down and are packed in order, so the start holds our latitudes. cut() rewrites the header for those rows. decode() unpacks twice with different filler after the bytes;
  if any value differs the start was too short, and the whole message is read.
- A run is refused, never filled in: a field, member or value that isn't there, more or fewer members than MEMBERS, another grid, unit, run or hour than asked for (right), or a member whose water so far goes down by more than FALL.
- American: NOMADS's own box filter, 31 members, a few KB a file. Its limit was 120 requests a minute when set (NWS Service Change Notice 21-32, 2021), or ten minutes a run, and gefs() keeps no count, so a whole run needs a pause added.
  A spare: our lanes had each 12z American from Open-Meteo by 12:17 pm MT on Dec 17 to 25 2026.
- Where from: Google had the 12z to day 10 between 1:13 and 1:21 pm MT on Dec 17 to 26 2026. ECMWF's own server dates it 12:40 pm, but gave 1.3 MB a second. AWS has it at 12:44 and refused nearly every request (SlowDown), one a second too.

FIELDS, the fewest that will do: each member's water and its 700 mb temperature. Utah's ratio (app_maps.UTAH) wants temperature and wind 400 and 2,400 m above the stake: the control's column gives the wind, and how much colder it is
up there than at 700 mb. Tried on the 06z European and 12z American of Dec 26 2026, ten days, eight sites, against every member's own four levels (Open-Meteo's copy): the average's snow is within 5%, 2.7% at Alta and Jackson, a member's
usually within 5%, 3% there. Each member's own 700 mb wind too would be 2.5 times the download for a point or two. One run each: past day 7 a control unlike the rest can cost more.
Size: 20 to 22 MB a step for ECMWF, so about 0.85 GB for a run's 41 steps, where whole messages would be about 1.9. Google gave 7 MB a second or more, about two minutes a run, here; not tried on a GitHub runner, and no whole run was read.
Checked on 7 steps of the 06z of Dec 26 2026 against Open-Meteo's copy, all 51 members at eight sites: water within 0.011" for every member over 24 h, 0.45" the wettest average; snow against the full four levels within about 4% at Alta, Jackson and Targhee. American: one step, the same.

SNOW. {"utah": water times Utah's ratio, "raised": app_radar's water factors and its bend or trim on top}, inches each 6 hours. "raised" is for Alta and Jackson only, the two places that have factors, at the one nearest cell they were made for ("water" too).
The European's "utah" there is read from the four cells around UTAH's points, as research/our_start.py reads them. The American's is one cell: this half-degree file is not the quarter-degree one section 56 used. Morning 6 of the 00z of
Dec 25 2026: 5.3" at Jackson and 3.2" at Alta, where section 56's rebuild has 5.2" and 3.2" and the nearest cell gives 6.4" and 2.7". NO NUMBER IS READY FOR "utah": section 56's belongs to that rebuild, and on one-cell snow it missed by about 1" (research/backtest.md).
Check it on this reader's own totals, or fit one there, before any use.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import pathlib
import struct
import sys
import time
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

BASE = {"ecmwf": "https://data.ecmwf.int/forecasts", "google": "https://storage.googleapis.com/ecmwf-open-data", "aws": "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com"}
FILE = "/{d:%Y%m%d}/{d:%H}z/ifs/0p25/{s}/{d:%Y%m%d%H}0000-{h}h-{s}-{t}"
NOMADS = "https://nomads.ncep.noaa.gov/cgi-bin/filter_gefs_atmos_0p50a.pl"
END, EVERY = 240, 6
CUT = .4                            # of a message
LEVELS = {"ecmwf": (700, 600, 500, 400), "gefs": (700, 500)}         # the control's column; the American's small files have no 600 or 400
POINTS = {**am.SITES, **ar.PLACES}  # Alta and Jackson at the 15-day chart's own points, where its water factors belong
UTAH = {"CLN": (40.577, -111.638), "JHRV": (43.587, -110.871)}       # where Utah draws its lines (research/our_start.py, POINT)
FLOW = {(s["code"], "flow"): {"lat": s["lat"], "lon": s["lon"]} for s in json.loads((HERE / "flow.json").read_text())["sites"]}     # trend.md's points; European only
SPOTS = [*POINTS, *((c, 4) for c in UTAH), *FLOW]
MEMBERS = {m: ar.MEMBERS[n] for m, n in (("ecmwf", "European"), ("gefs", "American"))}
UNITS = {"tp": "m", "t": "K", "gh": "gpm", "u": "m s**-1", "v": "m s**-1"}      # the American's water is in kg m**-2, which is mm
FALL = .5                           # mm. ECMWF packs water in steps of .12 to .49 mm (hours 24 to 240, 00z Dec 26 2026), so a dry member can go down by that much
ROWS = int((90 - min(p["lat"] for p in [*POINTS.values(), *FLOW.values()])) / .25) + 2
WORKERS = {"ecmwf": 8, "google": 24, "aws": 6}  # AWS answers SlowDown when asked fast
READ = [0]                          # bytes


# ---------- a message's first rows ----------
def cut(head, rows, filler):
    """The first bytes of a GRIB2 message on ECMWF's 0.25 degree grid, made into a whole message of the grid's first `rows` rows."""
    out, i, nx = [], 16, 0
    while True:
        n, kind = struct.unpack(">I", head[i:i + 4])[0], head[i + 4]
        s = bytearray(head[i:i + n])
        if kind == 3:
            nx, ny, top, west, low, east, dx, dy, scan = *struct.unpack(">II", s[30:38]), *struct.unpack(">II", s[46:54]), *struct.unpack(">4I", s[55:71]), s[71]
            if (nx, ny, top, west, low, east, dx, dy, scan) != (1440, 721, 90_000_000, 180_000_000, 1 << 31 | 90_000_000, 179_750_000, 250_000, 250_000, 0):      # the first bit is the minus
                raise ValueError("not ECMWF's 0.25 degree grid, from the north pole down and the date line east")
            s[6:10], s[34:38], s[55:59] = struct.pack(">I", nx * rows), struct.pack(">I", rows), struct.pack(">i", top - dy * (rows - 1))
        elif kind == 5:
            if struct.unpack(">H", s[9:11])[0] != 42:
                raise ValueError("not packed the way this expects (CCSDS)")
            s[5:9] = struct.pack(">I", nx * rows)
        elif kind == 7:
            s = bytearray(head[i:]) + filler * 4096
            s[:4] = struct.pack(">I", len(s))
        out.append(bytes(s))
        i += n
        if kind == 7:
            body = b"".join(out) + b"7777"
            return head[:8] + struct.pack(">Q", 16 + len(body)) + body


def right(g, run, field, level, member, h, units=UNITS, since=0):
    """Raise unless a message is the one asked for, in the units expected. since: the hour its water is added up from."""
    said = g.shortName, None if field == "tp" else str(g.level), g.units, g.stepRange, f"{g.dataDate:08d}{g.dataTime:04d}"
    want = field, level, units[field], f"{since}-{h}" if field == "tp" else str(h), f"{run:%Y%m%d%H}00"
    if said != want or member and g.perturbationNumber != member:       # the control's has no number in the single run's file
        raise ValueError(f"asked for {want}, member {member}; got {said}")


def decode(head, rows=ROWS, check=lambda g: None):
    """The grid's first rows, or None when these bytes don't reach that far. check: called with the message."""
    import numpy as np
    import pygrib
    try:
        g, other = (pygrib.fromstring(cut(head, rows, f)) for f in (b"\0", b"\xff"))
        a, b = (np.ma.filled(x.values.astype(float), np.nan) for x in (g, other))
    except RuntimeError:            # pygrib's word for bytes that don't unpack
        return None
    if not np.array_equal(a, b, equal_nan=True):
        return None
    check(g)
    return a


def cell(p):
    """(row, column) of ECMWF's grid nearest a point; it starts at the north pole and the date line."""
    return round((90 - p["lat"]) / .25), round((p["lon"] - 180) % 360 / .25)


def sites(v):
    """{spot: value} for SPOTS: the nearest cell to each of POINTS and FLOW, and (site, 4) from the four around Utah's points. A blank is an error."""
    import ens_archive as ea                # here: it loads numpy at once, and new_runs.py, which has none, imports this file
    import numpy as np
    lats, lons = 90 - .25 * np.arange(len(v)), -180 + .25 * np.arange(1440)
    out = {c: float(v[cell(p)]) for c, p in {**POINTS, **FLOW}.items()}
    out |= {(c, 4): float(sum(w * v[i, j] for i, j, w in ea.corners(*p, lats, lons))) for c, p in UTAH.items()}
    if not np.isfinite(list(out.values())).all():
        raise ValueError("a field with no value at a site")
    return out


def whole(hours):
    """Raise unless `hours` are EVERY apart, on NOAA's 6 h marks: elsewhere its water is for 3 h, and a gap would go unseen."""
    if not len(hours) or any(h % EVERY for h in hours) or any(b - a != EVERY for a, b in zip(hours, hours[1:])):
        raise ValueError(f"hours must be multiples of {EVERY}, in a row: {list(hours)}")


# ---------- ECMWF ----------
def get(url, span=None):
    b = am.get(url, span)
    READ[0] += len(b or b"")
    return b


def index(base, want, members):
    """{(field, level, member): (url, first byte, length)} of the wanted (field, level) pairs in one file, each with exactly `members`; member 0 is the single run's."""
    b = get(base + ".index")
    if b is None:
        raise RuntimeError(f"not posted: {base}")
    rows = (json.loads(x) for x in b.decode().splitlines())
    got = {(r["param"], r.get("levelist"), int(r.get("number", 0))): (base + ".grib2", r["_offset"], r["_length"]) for r in rows if (r["param"], r.get("levelist")) in want}
    if odd := got.keys() ^ {(*w, m) for w in want for m in members}:
        raise ValueError(f"{base}: {len(odd)} fields missing or not expected, such as {min(odd, key=str)}")
    return got


def message(job):
    """sites() of one message. job: (where it is, what it must be)."""
    (url, at, n), what = job
    first = int(n * CUT)
    head = get(url, (at, at + first - 1))
    v = decode(head, check=lambda g: right(g, *what))
    if v is None:
        v = decode(head + get(url, (at + first, at + n - 1)), check=lambda g: right(g, *what))
    if v is None:
        raise ValueError(f"a message that doesn't unpack: {url} {at}")
    return sites(v)


def ecmwf(run, hours, source="google"):
    """{(field, level, member, hour): {site: value}}: water since the start in mm, temperature in K, the control's height in m and wind parts in m/s."""
    file = lambda s, t, h: BASE[source] + FILE.format(d=run, s=s, t=t, h=h)  # noqa: E731
    column = {(f, str(p)) for f in ("t", "u", "v", "gh") for p in LEVELS["ecmwf"]}

    whole(hours)
    files = [("oper", "fc", column, range(1)), ("enfo", "ef", {("t", "700")}, range(1, MEMBERS["ecmwf"]))]
    water = lambda h: {("tp", None)} if h else set()                    # none is posted for hour 0  # noqa: E731
    with cf.ThreadPoolExecutor(WORKERS[source]) as pool:
        lists = pool.map(lambda j: (j[0], index(file(*j[1][:2], j[0]), j[1][2] | water(j[0]), j[1][3])), [(h, f) for h in hours for f in files])
        jobs = {(*k, h): v for h, got in lists for k, v in got.items()}
        out = dict(zip(jobs, pool.map(message, [(v, (run, *k)) for k, v in jobs.items()])))
    out |= {("tp", None, m, 0): dict.fromkeys(SPOTS, 0.) for m in range(MEMBERS["ecmwf"]) if 0 in hours}
    return {k: {c: x * 1000 for c, x in v.items()} if k[0] == "tp" else v for k, v in out.items()}


# ---------- the American ----------
def gefs_url(run, member, h):
    q = {"dir": f"/gefs.{run:%Y%m%d}/{run:%H}/atmos/pgrb2ap5", "file": f"ge{'p' if member else 'c'}{member or 0:02d}.t{run:%H}z.pgrb2a.0p50.f{h:03d}", "subregion": "",
         "toplat": 45, "bottomlat": 39, "leftlon": 247.5, "rightlon": 255, **{f"var_{v}": "on" for v in ("APCP", "TMP", "UGRD", "VGRD", "HGT")}, **{f"lev_{x}": "on" for x in ("surface", "700_mb", "500_mb")}}
    return f"{NOMADS}?{urllib.parse.urlencode(q)}"


def messages(b):
    """The GRIB2 messages in a file."""
    import pygrib
    i = 0
    while i < len(b):
        n = struct.unpack(">Q", b[i + 8:i + 16])[0]
        yield pygrib.fromstring(b[i:i + n])
        i += n


def gefs(run, hours, members=range(31)):
    """As ecmwf(), without the four cells. NOAA's water is each 6 hours' own, so it is added up over `hours`: only the differences between them mean anything."""
    import numpy as np
    whole(hours)

    def one(job):
        m, h = job
        b, got = get(gefs_url(run, m, h)), {}
        want = {("t", "700", m, h)} | ({("tp", None, m, h)} if h else set()) | (set() if m else {(f, str(p), 0, h) for f in ("t", "u", "v", "gh") for p in LEVELS["gefs"]})
        if not b or b[:4] != b"GRIB":
            raise RuntimeError(f"not posted, or NOMADS refused: member {m} hour {h}")
        for g in messages(b):
            k = g.shortName, None if g.shortName == "tp" else str(g.level), m, h
            if k not in want:
                continue
            right(g, run, *k, units=UNITS | {"tp": "kg m**-2"}, since=h - 6)
            lat, lon = g.latlons()
            if lat.shape != (13, 16) or np.abs(lat - 39 - .5 * np.arange(13)[:, None]).max() > .01 or np.abs(lon % 360 - 247.5 - .5 * np.arange(16)).max() > .01:
                raise ValueError("not the box asked for, 39 to 45 N and 112.5 to 105 W, each half degree from the south-west")
            v = np.ma.filled(g.values.astype(float), np.nan)
            got[k] = {c: float(v[round((p["lat"] - 39) / .5), round((p["lon"] % 360 - 247.5) / .5)]) for c, p in POINTS.items()}
        if want - got.keys() or not np.isfinite([x for v in got.values() for x in v.values()]).all():
            raise ValueError(f"a field or a value missing: member {m} hour {h}, {sorted(want - got.keys(), key=str)}")
        return got
    out = {}
    with cf.ThreadPoolExecutor(2) as pool:
        for got in pool.map(one, [(m, h) for h in hours for m in members]):
            out |= got
    for m in members:
        run_on = dict.fromkeys(POINTS, 0.)
        for h in hours:
            run_on = out["tp", None, m, h] = {c: run_on[c] + x for c, x in (out["tp", None, m, h] if h else dict.fromkeys(POINTS, 0.)).items()}
    return out


# ---------- the snow ----------
def water(got, hours, at, model):
    """Every member's water at one of got's places, mm [member, step]: the run is refused when a member is missing, blank or goes down by more than FALL."""
    import numpy as np
    members = sorted({k[2] for k in got if k[0] == "t" and k[1] == "700"})
    if members != list(range(MEMBERS[model])):
        raise ValueError(f"{len(members)} members, not {MEMBERS[model]}")
    total = np.array([[got["tp", None, m, h][at] for h in hours] for m in members])
    if not (np.diff(total, axis=1, prepend=0) >= -FALL).all():         # a blank too
        raise ValueError("a member's water so far goes down, or is blank")
    return np.maximum(np.diff(total, axis=1), 0)


def amounts(got, hours, at, up, model):
    """(inches of water [member, step], Utah's ratio and C 400 m above the stake, both [member, hour]) at one of got's places. up: the stake, m."""
    import numpy as np
    fell = water(got, hours, at, model) / 25.4
    pick = lambda f, l, m: np.array([got[f, l, m, h][at] for h in hours])  # noqa: E731,E741
    t, z, u, v = (np.stack([pick(f, str(p), 0) for p in LEVELS[model]]) for f in ("t", "gh", "u", "v"))
    own = np.stack([pick("t", "700", m) for m in range(len(fell))])
    if not (np.diff(z, axis=0) > 0).all() or not 200 < own.min() <= own.max() < 320:
        raise ValueError("heights or temperatures out of range")
    heat = [own + am.at_height(t, z, up + d) - t[0] for d in (400, 2400)]
    wind = [am.at_height(np.hypot(u, v), z, up + d) for d in (400, 2400)]
    return fell, np.clip(am.UTAH[0] + sum(a * x for a, x in zip(am.UTAH[1:], heat + wind)), 2, 35), heat[0] - 273.15


def snow(got, hours, code, model):
    """{"water", "utah", and at Alta and Jackson "raised"}: inches [member, step] between one of `hours` and the next; "crest": C 400 m above the stake, [member, hour]."""
    import numpy as np
    whole(hours)
    up, half = am.STAKE[code] * .3048, lambda r: (r[:, :-1] + r[:, 1:]) / 2
    fell, utah, crest = amounts(got, hours, code, up, model)
    around, ratio, _ = amounts(got, hours, (code, 4), up, model) if code in UTAH and model == "ecmwf" else (fell, utah, crest)
    out = {"water": fell, "utah": around * half(ratio), "crest": crest}
    if code in ar.WATER:
        last, level = ar.NEAR.get(code, (0, 1))
        near, far = half(np.clip(utah * ar.bend(code, crest), 2, 35) * level), half(utah * ar.TRIM[code])
        out["raised"] = fell * ar.WATER[code][{"ecmwf": "European", "gefs": "American"}[model]] * np.where(np.array(hours[1:]) <= last, near, far)
    return out


def main(argv=None):
    import numpy as np
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("run")
    ap.add_argument("out", type=pathlib.Path)
    ap.add_argument("--hours", default=f"0:{END}", help="24:36 for 24, 30 and 36; all of them, 0:240, by default")
    ap.add_argument("--from", dest="source", choices=BASE, default="google")
    ap.add_argument("--model", choices=MEMBERS, default="ecmwf")
    a = ap.parse_args(argv)
    run, began = dt.datetime.strptime(a.run, "%Y%m%d%H"), time.time()
    first, last = map(int, a.hours.split(":"))
    hours = list(range(first, last + 1, EVERY))
    got = ecmwf(run, hours, a.source) if a.model == "ecmwf" else gefs(run, hours)
    each = {c: snow(got, hours, c, a.model) for c in POINTS}
    print(f"{a.run} {a.model}, hours {first} to {last}: {READ[0] / 1e6:.0f} MB in {time.time() - began:.0f} s, {len(each['CLN']['water'])} members. Averages, inches")
    for c, v in each.items():
        print(f"  {c:6} water {v['water'].sum(1).mean():.2f}, snow at Utah's ratio {v['utah'].sum(1).mean():.1f}" + (f", raised {v['raised'].sum(1).mean():.1f}" if "raised" in v else ""))
    a.out.write_text(json.dumps({"run": a.run, "model": a.model, "hours": hours, "sites": {c: {k: np.round(x, 3).tolist() for k, x in v.items()} for c, v in each.items()}}, separators=(",", ":")))


if __name__ == "__main__":
    main()
