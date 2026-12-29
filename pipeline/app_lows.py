#!/usr/bin/env python3
"""What each model does with the upper low, for the new app's "What it hangs on": the European and the American side by side.

Usage: python3 pipeline/app_lows.py --out DIR [--run YYYYMMDDHH] [--force]      (needs numpy and pygrib)
Run by .github/workflows/app.yml after app_maps.py, whose reader it uses. A run already read is left alone. Nothing here is a forecast of ours.

DIR/flow-euro1-height.json, flow-amer1-height.json: 500 hPa height of each family's one main run (ECMWF IFS and NOAA GFS), every 12 h to
hour 240, in flow-height.json's own format, so the page draws them with the same code.
DIR/lows.json: {"run", "hours", "models": {"European": {"n": 50, "at": [[low or null, a member], an hour], "one": [the main run's low or null, an hour]}, "American": {"n": 31, ...}}}
  low = [lon, lat, depth in m]: the deepest closed low at 500 hPa whose center is in BOX. Depth is how far the height would have to rise at the
  center before it spilled out to somewhere lower, so a dip in the jet stream that isn't cut off has none. Under SHALLOW m it counts as none.
Both families are always the same 00z or 12z run, the newest that has all of its files. ECMWF open data, CC BY 4.0; NOAA, public domain.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import heapq
import json
import pathlib

from app_maps import EC1, FLOW, UTC, crop, get, grib, index_of, iso, old_run, pack_delta, when

HOURS = list(range(36, 193, 12))
ONE_HOURS = list(range(0, 241, 12))
BOX = {"w": -130, "e": -98, "s": 25, "n": 50}
ROOM = {"w": -150, "e": -80, "s": 15, "n": 62, "step": 0.5}       # what a member's low may fill before it spills
SHALLOW = 20
ECENS = "https://storage.googleapis.com/ecmwf-open-data/{d:%Y%m%d}/{d:%H}z/ifs/0p25/enfo/{d:%Y%m%d%H}0000-{f}h-enfo-ef"
GEFS = "https://noaa-gefs-pds.s3.amazonaws.com/gefs.{d:%Y%m%d}/{d:%H}/atmos/pgrb2ap5/{m}.t{d:%H}z.pgrb2a.0p50.f{f:03d}"
GFS = "https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.{d:%Y%m%d}/{d:%H}/atmos/gfs.t{d:%H}z.pgrb2.0p50.f{f:03d}"


def ec_spans(base):
    """[(url, (first, last byte))] of the 500 hPa heights in one of ECMWF's files; [] when it isn't posted."""
    rows = [json.loads(x) for x in (index_of(base, wait=20) or b"").decode().splitlines() if '"gh"' in x]
    return [(base + ".grib2", (r["_offset"], r["_offset"] + r["_length"] - 1)) for r in rows if r["param"] == "gh" and r.get("levelist") == "500" and r["type"] in ("cf", "pf", "fc")]


def noaa_span(url):
    """The same for one of NOAA's files; None when it isn't posted."""
    rows = [x.split(":") for x in (get(url + ".idx", wait=20) or b"").decode().splitlines()]
    for a, b in zip(rows, rows[1:]):
        if a[3] == "HGT" and a[4] == "500 mb":
            return url, (int(a[1]), int(b[1]) - 1)
    return None


def field(raw, run, h, *boxes):
    v, lat, lon, g = grib(raw)
    if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=UTC) != run or g.endStep != h:
        raise ValueError(f"hour {h}: a field from another run or hour")
    out = [crop(v, lat, lon, b) for b in boxes]
    if not 4300 < out[0].min() < out[0].max() < 6100:
        raise ValueError(f"500 hPa height out of range at {h} h: {out[0].min()} {out[0].max()}")
    return out


def low(z, box=ROOM, inside=BOX):
    """[lon, lat, depth] of the deepest closed low centered inside, or None."""
    ny, nx = z.shape
    best = None
    for i in range(1, ny - 1):
        lat = box["n"] - i * box["step"]
        if not inside["s"] <= lat <= inside["n"]:
            continue
        for j in range(1, nx - 1):
            lon = box["w"] + j * box["step"]
            if not inside["w"] <= lon <= inside["e"] or z[i, j] > z[i - 1:i + 2, j - 1:j + 2].min():
                continue
            seen, edge, top = {(i, j)}, [(z[i, j], i, j)], z[i, j]
            while edge:
                v, a, b = heapq.heappop(edge)
                if v < z[i, j]:
                    break                       # spilled out to somewhere lower
                top = max(top, v)
                if a in (0, ny - 1) or b in (0, nx - 1):
                    break
                for k in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if k not in seen:
                        seen.add(k)
                        heapq.heappush(edge, (z[k], *k))
            if top - z[i, j] >= SHALLOW and (best is None or top - z[i, j] > best[2]):
                best = [round(lon, 1), round(lat, 1), round(float(top - z[i, j]))]
    return best


def names():
    return ["gec00"] + [f"gep{m:02d}" for m in range(1, 31)]


def spans(run, h):
    """{model: the members' spans} for one hour, or None when a family isn't whole."""
    eu = ec_spans(ECENS.format(d=run, f=h))
    with cf.ThreadPoolExecutor(12) as ex:
        am = list(ex.map(lambda m: noaa_span(GEFS.format(d=run, f=h, m=m)), names()))
    return {"European": eu, "American": am} if len(eu) in (50, 51) and all(am) else None


def newest(now, run=None):
    """The newest 00z or 12z run whose last hour is posted by both."""
    want = run or now.replace(minute=0, second=0, microsecond=0, hour=now.hour // 12 * 12)
    for k in range(1 if run else 4):
        r = want - dt.timedelta(hours=12 * k)
        if spans(r, HOURS[-1]) and ec_spans(EC1.format(d=r, f=ONE_HOURS[-1])) and noaa_span(GFS.format(d=r, f=ONE_HOURS[-1])):
            return r
    raise RuntimeError("no run that both have in full")


def put(path, data):
    """Written whole or not at all: under another name first, then put in place."""
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, separators=(",", ":")))
    part.replace(path)


def build(out, now, force=False, run=None):
    have = old_run(out / "lows.json")
    if have and not run and not force and now - when(have) < dt.timedelta(hours=12):
        print("lows: already has", have)
        return
    run = newest(now, run)
    if have == iso(run) and not force:
        print("lows: already has", have)
        return
    models = {k: {"n": 0, "at": [], "one": []} for k in ("European", "American")}
    for h in HOURS:
        got = spans(run, h)
        if not got:
            raise RuntimeError(f"hour {h} isn't whole")
        for k, s in got.items():
            with cf.ThreadPoolExecutor(12) as ex:
                raw = list(ex.map(lambda x: get(*x), s))
            z = [field(b, run, h, ROOM)[0] for b in raw]
            models[k]["n"] = len(z)
            models[k]["at"].append([low(a) for a in z])
        print("lows: hour", h, {k: sum(x is not None for x in m["at"][-1]) for k, m in models.items()}, flush=True)
    head = {"run": iso(run), "made": iso(now), "w": FLOW["w"], "n": FLOW["n"], "dx": 1, "dy": 1, "nx": FLOW["e"] - FLOW["w"] + 1, "ny": FLOW["n"] - FLOW["s"] + 1, "delta": True}
    ones = {"euro1": [], "amer1": []}
    for h in ONE_HOURS:
        eu = ec_spans(EC1.format(d=run, f=h))
        for k, m, s in (("euro1", "European", eu and eu[0]), ("amer1", "American", noaa_span(GFS.format(d=run, f=h)))):
            if not s:
                raise RuntimeError(f"{k} hour {h} isn't posted")
            a, b = field(get(*s), run, h, FLOW, ROOM)
            ones[k].append({"h": h, "b": pack_delta(a)})
            if h in HOURS:
                models[m]["one"].append(low(b))
    for k, frames in ones.items():
        put(out / f"flow-{k}-height.json", {**head, "frames": frames})
    put(out / "lows.json", {"run": iso(run), "made": iso(now), "hours": HOURS, "source": "ECMWF, open data, CC BY 4.0, and NOAA", "models": models})
    print("lows: wrote", iso(run))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=pathlib.Path, required=True)
    ap.add_argument("--run", type=lambda s: dt.datetime.strptime(s, "%Y%m%d%H").replace(tzinfo=UTC))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    build(a.out, dt.datetime.now(UTC), a.force, a.run)


if __name__ == "__main__":
    main()
