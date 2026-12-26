#!/usr/bin/env python3
"""One ensemble run's water and snow at our sites, member by member, straight from where the run is posted, hours before Open-Meteo or Utah's charts have it.

  python3 pipeline/direct_ens.py 2026122612 OUT.json [--hours 24,30,36] [--from google|ecmwf|aws] [--model ecmwf|gefs]      (needs numpy and pygrib)
A trial (Dec 26 2026): nothing runs it and no number of ours uses it. What it is for, and how its snow compares with Utah's charts: research/PLAN.md section 56.

READ. Every EVERY hours to END (day 10).
- ECMWF: 50 members from the ensemble file, the 51st, the control, from the single run's (ECMWF posts it there; checked against Open-Meteo's member 0). By byte range, and only the first CUT of each message:
  its rows run from the north pole down and are packed in order, so the start holds our latitudes. cut() rewrites the header for those rows. decode() unpacks twice with different filler after the bytes;
  if any value differs the start was too short, and the whole message is read.
- American: NOMADS's own box filter, 31 members, a few KB a file. Its limit was 120 requests a minute when set (NWS Service Change Notice 21-32, 2021), or ten minutes a run, and gefs() keeps no count, so a whole run needs a pause added.
  A spare: our lanes had each 12z American from Open-Meteo by 12:17 pm MT on Dec 17 to 25 2026.
- Where from: Google had the 12z to day 10 between 1:13 and 1:21 pm MT on Dec 17 to 26 2026. ECMWF's own server dates it 12:40 pm, but gave 1.3 MB a second. AWS has it at 12:44 and refused nearly every request (SlowDown), one a second too.

FIELDS, the fewest that will do: each member's water and its 700 mb temperature. Utah's ratio (app_maps.UTAH) wants temperature and wind 400 and 2,400 m above the stake: the control's column gives the wind, and how much colder it is
up there than at 700 mb. Tried on the 06z European and 12z American of Dec 26 2026, ten days, eight sites, against every member's own four levels (Open-Meteo's copy): the average's snow is within 5%, 2.7% at Alta and Jackson, a member's
usually within 5%, 3% there. Each member's own 700 mb wind too would be 2.5 times the download for a point or two. One run each: past day 7 a control unlike the rest can cost more.
Size: 20 to 21 MB a step for ECMWF, so about 0.85 GB for a run's 41 steps, where whole messages would be about 1.9. Google gave 7 MB a second or more, about two minutes a run, here; not tried on a GitHub runner, and no whole run was read.
Checked on 7 steps of the 06z of Dec 26 2026 against Open-Meteo's copy, all 51 members at eight sites: water within 0.011" for every member over 24 h, 0.45" the wettest average; snow against the full four levels within about 4% at Alta, Jackson and Targhee. American: one step, the same.

SNOW. {"utah": water times Utah's ratio, "raised": app_radar's water factors and its bend or trim on top}, inches each 6 hours. "raised" is for Alta and Jackson only, the two places that have factors.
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
STEP = {"ecmwf": .25, "gefs": .5}   # degrees
LEVELS = {"ecmwf": (700, 600, 500, 400), "gefs": (700, 500)}         # the control's column; the American's small files have no 600 or 400
POINTS = {**am.SITES, **ar.PLACES}  # Alta and Jackson at the 15-day chart's own points, where its water factors belong
ROWS = int((90 - min(p["lat"] for p in POINTS.values())) / .25) + 2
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
            nx, _, top, dy, scan = *struct.unpack(">II", s[30:38]), *struct.unpack(">i", s[46:50]), *struct.unpack(">I", s[67:71]), s[71]
            if (nx, top, dy, scan) != (1440, 90_000_000, 250_000, 0):
                raise ValueError("not ECMWF's 0.25 degree grid from the north pole down")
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


def decode(head, rows=ROWS):
    """The grid's first rows, or None when these bytes don't reach that far."""
    import numpy as np
    import pygrib
    try:
        a, b = (np.ma.filled(pygrib.fromstring(cut(head, rows, f)).values.astype(float), np.nan) for f in (b"\0", b"\xff"))
    except RuntimeError:            # pygrib's word for bytes that don't unpack
        return None
    return a if np.array_equal(a, b, equal_nan=True) else None


def cell(p, model="ecmwf", box=(90, 180)):
    """(row, column) nearest a point; box: the grid's first latitude and longitude (ECMWF's starts at the date line)."""
    return round((box[0] - p["lat"]) / STEP[model]), round((p["lon"] - box[1]) % 360 / STEP[model])


# ---------- ECMWF ----------
def get(url, span=None):
    b = am.get(url, span)
    READ[0] += len(b or b"")
    return b


def index(base, want):
    """{(field, level, member): (url, first byte, length)} of the wanted (field, level) pairs in one file; member 0 is the single run's."""
    b = get(base + ".index")
    if b is None:
        raise RuntimeError(f"not posted: {base}")
    rows = (json.loads(x) for x in b.decode().splitlines())
    return {(r["param"], r.get("levelist"), int(r.get("number", 0))): (base + ".grib2", r["_offset"], r["_length"]) for r in rows if (r["param"], r.get("levelist")) in want}


def message(job):
    """{site: value} of one message."""
    url, at, n = job
    first = int(n * CUT)
    head = get(url, (at, at + first - 1))
    v = decode(head)
    if v is None:
        v = decode(head + get(url, (at + first, at + n - 1)))
    if v is None:
        raise ValueError(f"a message that doesn't unpack: {url} {at}")
    return {c: float(v[cell(p)]) for c, p in POINTS.items()}


def ecmwf(run, hours, source="google"):
    """{(field, level, member, hour): {site: value}}: water since the start in mm, temperature in K, the control's height in m and wind parts in m/s."""
    file = lambda s, t, h: BASE[source] + FILE.format(d=run, s=s, t=t, h=h)  # noqa: E731
    column = {(f, str(p)) for f in ("t", "u", "v", "gh") for p in LEVELS["ecmwf"]}

    files = [("oper", "fc", column | {("tp", None)}), ("enfo", "ef", {("tp", None), ("t", "700")})]
    with cf.ThreadPoolExecutor(WORKERS[source]) as pool:
        lists = pool.map(lambda j: (j[0], index(file(*j[1][:2], j[0]), j[1][2])), [(h, f) for h in hours for f in files])
        jobs = {(*k, h): v for h, got in lists for k, v in got.items()}
        out = dict(zip(jobs, pool.map(message, jobs.values())))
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
    """As ecmwf(). NOAA's water is each 6 hours' own, so it is added up over `hours`: only the differences between them mean anything."""
    import numpy as np

    def one(job):
        m, h = job
        b, got = get(gefs_url(run, m, h)), {}
        if not b or b[:4] != b"GRIB":
            raise RuntimeError(f"not posted, or NOMADS refused: member {m} hour {h}")
        for g in messages(b):
            lat, lon = g.latlons()
            v = np.ma.filled(g.values.astype(float), np.nan)
            at = {c: np.unravel_index(np.argmin((lat - p["lat"]) ** 2 + (lon % 360 - p["lon"] % 360) ** 2), v.shape) for c, p in POINTS.items()}
            got[g.shortName, None if g.shortName == "tp" else str(g.level), m, h] = {c: float(v[i]) for c, i in at.items()}
        return got
    out = {}
    with cf.ThreadPoolExecutor(2) as pool:
        for got in pool.map(one, [(m, h) for h in hours for m in members]):
            out |= got
    for m in members:
        run_on = dict.fromkeys(POINTS, 0.)
        for h in hours:
            run_on = out["tp", None, m, h] = {c: run_on[c] + x for c, x in out.get(("tp", None, m, h), dict.fromkeys(POINTS, 0.)).items()}
    return out


# ---------- the snow ----------
def snow(got, hours, code, model):
    """{"water", "utah", and at Alta and Jackson "raised"}: inches [member, step] between one of `hours` and the next; "crest": C 400 m above the stake, [member, hour]."""
    import numpy as np
    members = sorted({k[2] for k in got if k[0] == "t" and k[1] == "700"})
    pick = lambda f, l, m: np.array([got[f, l, m, h][code] for h in hours])  # noqa: E731,E741
    total = np.array([[got[k][code] if (k := ("tp", None, m, h)) in got or h else 0. for h in hours] for m in members])
    fell = np.maximum(np.diff(total, axis=1), 0) / 25.4
    t, z, u, v = (np.stack([pick(f, str(p), 0) for p in LEVELS[model]]) for f in ("t", "gh", "u", "v"))
    own, up = np.stack([pick("t", "700", m) for m in members]), am.STAKE[code] * .3048
    if not (np.diff(z, axis=0) > 0).all() or not 200 < own.min() <= own.max() < 320:
        raise ValueError("heights or temperatures out of range")
    heat = [own + am.at_height(t, z, up + d) - t[0] for d in (400, 2400)]
    wind = [am.at_height(np.hypot(u, v), z, up + d) for d in (400, 2400)]
    utah = np.clip(am.UTAH[0] + sum(a * x for a, x in zip(am.UTAH[1:], heat + wind)), 2, 35)
    crest, half = heat[0] - 273.15, lambda r: (r[:, :-1] + r[:, 1:]) / 2
    out = {"water": fell, "utah": fell * half(utah), "crest": crest}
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
    ap.add_argument("--model", choices=STEP, default="ecmwf")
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
