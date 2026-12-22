#!/usr/bin/env python3
"""Build the web app's fixed map backgrounds (run by hand, once; the results are committed in app/assets/).

Usage: python3 pipeline/app_assets.py --out app/assets [--only flow|states|terrain]
Needs numpy, Pillow, shapely, scipy (for netCDF 3/4 reading: netCDF4) and network. Nothing here changes from day to day:
- outline.json   coast, country and state lines (Natural Earth, public domain), thinned, as [lon, lat, ...] lists;
                 `flow` for the big map, `regions` (states, counties, interstates, lakes) for the state maps.
- normal500.json the 1991-2020 average 500 hPa height for each month on the reanalysis's own 2.5 degree grid
                 (NOAA PSL, NCEP/NCAR Reanalysis 1), so the flow map can show ridges and troughs as a difference
                 from normal. The forecast is ECMWF's; the two systems differ by a few metres, far below what is drawn.
- terrain-<region>.webp  shaded relief for each map in app_maps.REGIONS (AWS terrain tiles), in Web Mercator, so
                 app.js can lay the snow grid straight over it. terrain-track.webp: the same under the storm track map (sea flat).
"""
import argparse
import concurrent.futures as cf
import functools
import io
import json
import math
import pathlib
import sys
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from app_maps import FLOW, REGIONS, TRACK  # noqa: E402

NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
LTM = "https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.derived/pressure/hgt.mon.ltm.1991-2020.nc"
TILE = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"


@functools.lru_cache(None)
def get(url):
    # OpenSkiMap refuses urllib's own name, so say plainly what this is
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-asset-builder/1.0"}), timeout=120) as r:
        return r.read()


def thin(pts, tol):
    """Douglas-Peucker, iterative."""
    keep, stack = {0, len(pts) - 1}, [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        (x0, y0), (x1, y1) = pts[a], pts[b]
        n = math.hypot(x1 - x0, y1 - y0)
        far, at = 0, None
        for i in range(a + 1, b):
            x, y = pts[i]
            d = abs((x1 - x0) * (y0 - y) - (x0 - x) * (y1 - y0)) / n if n else math.hypot(x - x0, y - y0)
            if d > far:
                far, at = d, i
        if far > tol:
            keep.add(at)
            stack += [(a, at), (at, b)]
    return [pts[i] for i in sorted(keep)]


def lines(name, box, tol, keep=lambda p: True):
    w, e, s, n = box
    out = []
    for f in json.loads(get(NE + name + ".geojson"))["features"]:
        g = f["geometry"]
        if not g or not keep(f["properties"]):
            continue
        cs = g["coordinates"]
        parts = {"LineString": lambda: [cs], "MultiLineString": lambda: cs, "Polygon": lambda: cs,
                 "MultiPolygon": lambda: [r for p in cs for r in p]}[g["type"]]()
        for part in parts:
            run = []
            for x, y, *_ in part + [(999, 999)]:
                for lon in ((x, x - 360) if w < -180 else (x,)):
                    if w <= lon <= e and s <= y <= n:
                        run.append((lon, y))
                        break
                else:
                    if len(run) > 1:
                        q = thin(run, tol)
                        if len(q) > 2 or math.dist(q[0], q[-1]) > 4 * tol:
                            out.append([round(v, 3) for p in q for v in p])
                    run = []
    return out


def counties(r):
    """County lines of a region as [lon, lat, ...] lists: each shared border once, none along a state line (needs shapely)."""
    from shapely.geometry import LineString, box, shape
    from shapely.ops import linemerge, unary_union
    b, seg = box(r["w"] - .1, r["s"] - .1, r["e"] + .1, r["n"] + .1), set()
    for f in json.loads(get(NE + "ne_10m_admin_2_counties.geojson"))["features"]:
        g = shape(f["geometry"])
        for p in getattr(g, "geoms", [g]) if g.intersects(b) else ():
            for ring in (p.exterior, *p.interiors):
                c = [(round(x, 5), round(y, 5)) for x, y in ring.coords]
                seg |= {tuple(sorted(q)) for q in zip(c, c[1:]) if q[0] != q[1]}
    states = [shape(f["geometry"]) for f in json.loads(get(NE + "ne_10m_admin_1_states_provinces_lines.geojson"))["features"] if f["geometry"]]
    near = unary_union([s for s in states if s.intersects(b)]).buffer(.004)
    got = linemerge(unary_union([LineString(s) for s in seg]).intersection(b).difference(near))
    return [[round(v, 3) for q in l.simplify(.002).coords for v in q] for l in getattr(got, "geoms", [got]) if l.length > .02]


SKI = "https://tiles.openskimap.org/geojson/ski_areas.geojson"
RESORTS = {"colorado": ("Aspen Snowmass", "Copper Mountain", "Arapahoe Basin", "Steamboat Ski Resort", "Winter Park Resort"),
           "utah": ("Alta Ski Area", "Snowbird", "Solitude Mountain Resort", "Brighton Resort", "Snowbasin Resort"), "wyoming": ("Jackson Hole", "Grand Targhee")}


def resorts(k):
    """Resort boundaries as [lon, lat, ...] rings (needs shapely): OpenStreetMap data (ODbL) by way of OpenSkiMap. The page has to
    credit "(c) OpenStreetMap contributors". Mapped by volunteers: good to look at, not a legal or patrol boundary."""
    from shapely.geometry import box, shape
    r = REGIONS[k]
    b, got = box(r["w"], r["s"], r["e"], r["n"]), {}
    for f in json.loads(get(SKI))["features"]:
        n = f["properties"].get("name") or ""
        name = next((x for x in RESORTS[k] if n.startswith(x)), None)
        if name and f["geometry"]["type"] != "Point" and (g := shape(f["geometry"])).intersects(b):
            if name not in got or g.area > got[name].area:
                got[name] = g
    if len(got) != len(RESORTS[k]):
        raise ValueError(f"{k}: found only {sorted(got)}")
    return [[round(v, 4) for q in p.exterior.simplify(.0003).coords for v in q[:2]] for g in got.values() for p in getattr(g, "geoms", [g])]


def outline(out):
    f = (FLOW["w"], FLOW["e"], FLOW["s"], FLOW["n"])
    res = {"flow": lines("ne_50m_coastline", f, 0.06) + lines("ne_50m_admin_0_boundary_lines_land", f, 0.06),
           "flowStates": lines("ne_50m_admin_1_states_provinces_lines", f, 0.05,
                               lambda p: (p.get("adm0_a3") or p.get("ADM0_A3")) in ("USA", "CAN")), "regions": {}}
    for k, r in REGIONS.items():
        box = (r["w"] - .1, r["e"] + .1, r["s"] - .1, r["n"] + .1)
        res["regions"][k] = {
            "states": lines("ne_10m_admin_1_states_provinces_lines", box, 0.002),
            "roads": lines("ne_10m_roads", box, 0.002, lambda p: "Interstate" in str(p.get("level"))),
            "lakes": lines("ne_10m_lakes", box, 0.002) + lines("ne_10m_lakes_north_america", box, 0.002),
            "counties": counties(r), "resorts": resorts(k)}
    (out / "outline.json").write_text(json.dumps(res, separators=(",", ":")))
    print("outline", {k: len(v) for k, v in res.items()})


def normal(out):
    import netCDF4
    d = netCDF4.Dataset("ltm", memory=get(LTM))
    lev = list(d["level"][:]).index(500)
    lat, lon = np.array(d["lat"][:]), np.array(d["lon"][:])
    z = np.array(d["hgt"][:, lev])
    assert z.shape == (12, 73, 144) and 4600 < z.min() < z.max() < 6000, z.shape
    want_lat = np.arange(FLOW["n"] + (-FLOW["n"]) % 2.5, FLOW["s"] - 2.5, -2.5)
    want_lon = np.arange(FLOW["w"] - FLOW["w"] % 2.5, FLOW["e"] + 2.5, 2.5)
    j = [int(np.where(lat == a)[0][0]) for a in want_lat]
    i = [int(np.where(lon == a % 360)[0][0]) for a in want_lon]
    v = z[:, j][:, :, i]
    (out / "normal500.json").write_text(json.dumps(
        {"what": "500 hPa height, 1991-2020 monthly mean, m", "source": LTM, "n": float(want_lat[0]),
         "w": float(want_lon[0]), "step": 2.5, "ny": len(j), "nx": len(i),
         "months": [[int(round(float(x))) for x in m.ravel()] for m in v]}, separators=(",", ":")))
    print("normal", v.shape)


def terrain(out):
    from PIL import Image
    for k, r in {**REGIONS, "track": {**TRACK, "tile_zoom": 6}}.items():
        if (out / f"terrain-{k}.webp").exists():
            continue                            # delete a picture to make it again
        z = r["tile_zoom"]
        n = 256 * 2 ** z
        px = lambda lon, lat: ((lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
        (x0, y0), (x1, y1) = px(r["w"], r["n"]), px(r["e"], r["s"])
        tx, ty = range(int(x0 // 256), int(x1 // 256) + 1), range(int(y0 // 256), int(y1 // 256) + 1)
        big = np.zeros((256 * len(ty), 256 * len(tx)), "f4")

        def tile(a):
            im = Image.open(io.BytesIO(get(TILE.format(z=z, x=a[0], y=a[1])))).convert("RGB")
            t = np.asarray(im, "f4")
            return a, t[..., 0] * 256 + t[..., 1] + t[..., 2] / 256 - 32768
        with cf.ThreadPoolExecutor(8) as ex:
            for (a, b), t in ex.map(tile, [(a, b) for a in tx for b in ty]):
                big[(b - ty[0]) * 256:(b - ty[0] + 1) * 256, (a - tx[0]) * 256:(a - tx[0] + 1) * 256] = t
        oy, ox = ty[0] * 256, tx[0] * 256
        el = big[round(y0 - oy):round(y1 - oy), round(x0 - ox):round(x1 - ox)]
        if k == "track":
            el = np.maximum(el, 0)
        res = 156543 * math.cos(math.radians((r["n"] + r["s"]) / 2)) / 2 ** z
        gy, gx = np.gradient(el, res)
        ex_ = 7 if k == "track" else 2.2       # a slope looks flatter the bigger the pixel
        sl, az, alt = np.arctan(ex_ * np.hypot(gx, gy)), math.radians(315), math.radians(45)
        asp = np.arctan2(gy, -gx)
        hs = np.clip(math.sin(alt) * np.cos(sl) + math.cos(alt) * np.sin(sl) * np.cos((math.pi / 2 - az) - asp), 0, 1)
        flat = math.sin(alt)                    # flat ground = 128, so app.js can lay it on with "hard-light"
        hs = np.where(hs < flat, hs / flat * 128, 128 + (hs - flat) / (1 - flat) * 127)
        im = Image.fromarray(hs.astype("u1"))
        im.save(out / f"terrain-{k}.webp", quality=62, method=6)
        print("terrain", k, im.size, (out / f"terrain-{k}.webp").stat().st_size)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--only")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, f in (("flow", normal), ("states", outline), ("terrain", terrain)):
        if a.only in (None, name):
            f(out)


if __name__ == "__main__":
    main()
