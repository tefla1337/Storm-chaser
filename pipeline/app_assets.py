#!/usr/bin/env python3
"""Build the web app's fixed map backgrounds (run by hand, once; the results are committed in app/assets/).

Usage: python3 pipeline/app_assets.py --out app/assets [--only flow|states|terrain]
Needs numpy, Pillow, shapely, scipy (for netCDF 3/4 reading: netCDF4) and network. Nothing here changes from day to day:
- outline.json   coast, country and state lines (Natural Earth, public domain), thinned, as [lon, lat, ...] lists;
                 `flow` for the big maps and `west` finer for the storm track, `regions` (states, counties, interstates, lakes) for the state maps.
- normal500.json the 1991-2020 average 500 hPa height for each month on the reanalysis's own 2.5 degree grid
                 (NOAA PSL, NCEP/NCAR Reanalysis 1), so the flow map can show ridges and troughs as a difference
                 from normal. The forecast is ECMWF's; the two systems differ by a few metres, far below what is drawn.
- terrain-<picture>-<day|night|shade>.webp  the ground under the maps in PICTURES (AWS terrain tiles, Natural Earth lakes), in Web
                 Mercator, so maps.js can lay the snow grid straight over a state and turn the big ones to its own projection.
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
    # the same, finer, for the storm track map, which comes in closer
    t = (TRACK["w"], TRACK["e"], TRACK["s"], TRACK["n"])
    res["west"] = lines("ne_10m_coastline", t, .01) + lines("ne_10m_admin_0_boundary_lines_land", t, .01)
    res["westStates"] = lines("ne_10m_admin_1_states_provinces_lines", t, .01, lambda p: (p.get("adm0_a3") or p.get("ADM0_A3")) in ("USA", "CAN"))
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


# Ground colour by height in metres, for a light page and a dark one. No green or blue on land: those are rain and snow on these maps.
GROUND = {"day": ((0, "#efebe2"), (700, "#ebe4d6"), (1500, "#e3d9c8"), (2200, "#d8ccb9"), (2900, "#cbbeab"), (3400, "#d6cec2"), (4000, "#f3f1ed")),
          "night": ((0, "#303132"), (700, "#353637"), (1500, "#3c3d3f"), (2200, "#444547"), (2900, "#4d4f51"), (3400, "#5b5d60"), (4000, "#75777a"))}
WATER = {"day": "#d3dfe8", "night": "#191a1d"}
# picture: (box, tile zoom). "wide" and "near" lie under the storm and flow maps.
PICTURES = {**{k: (r, r["tile_zoom"]) for k, r in REGIONS.items()}, "wide": (TRACK, 6), "near": ({"w": -121, "e": -98, "s": 33.5, "n": 49}, 7)}


def heights(r, z):
    """Ground height in metres on the Web Mercator pixels of a box at a tile zoom (AWS terrain tiles)."""
    from PIL import Image
    n = 256 * 2 ** z
    px = lambda lon, lat: ((lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    (x0, y0), (x1, y1) = px(r["w"], r["n"]), px(r["e"], r["s"])
    tx, ty = range(int(x0 // 256), int(x1 // 256) + 1), range(int(y0 // 256), int(y1 // 256) + 1)
    big = np.zeros((256 * len(ty), 256 * len(tx)), "f4")

    def tile(a):
        t = np.asarray(Image.open(io.BytesIO(get(TILE.format(z=z, x=a[0], y=a[1])))).convert("RGB"), "f4")
        return a, t[..., 0] * 256 + t[..., 1] + t[..., 2] / 256 - 32768
    with cf.ThreadPoolExecutor(8) as ex:
        for (a, b), t in ex.map(tile, [(a, b) for a in tx for b in ty]):
            big[(b - ty[0]) * 256:(b - ty[0] + 1) * 256, (a - tx[0]) * 256:(a - tx[0] + 1) * 256] = t
    oy, ox = ty[0] * 256, tx[0] * 256
    return big[round(y0 - oy):round(y1 - oy), round(x0 - ox):round(x1 - ox)]


def water(r, shape):
    """Lakes as a 0..1 mask on the same pixels, drawn at three times the size so their shores are smooth."""
    from PIL import Image, ImageDraw
    h, w = shape
    im = Image.new("L", (3 * w, 3 * h))
    m = lambda lat: math.asinh(math.tan(math.radians(lat)))
    to = lambda x, y: ((x - r["w"]) / (r["e"] - r["w"]) * 3 * w, (m(r["n"]) - m(max(-80, min(80, y)))) / (m(r["n"]) - m(r["s"])) * 3 * h)
    for name in ("ne_10m_lakes", "ne_10m_lakes_north_america"):
        for f in json.loads(get(NE + name + ".geojson"))["features"]:
            g = f["geometry"]
            for p in ([] if not g else [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
                x, y = zip(*(c[:2] for c in p[0]))
                if max(x) > r["w"] and min(x) < r["e"] and max(y) > r["s"] and min(y) < r["n"]:
                    for k, ring in enumerate(p):
                        ImageDraw.Draw(im).polygon([to(*c[:2]) for c in ring], fill=0 if k else 255)
    return np.asarray(im.resize((w, h), Image.BOX), "f4") / 255


def terrain(out):
    """terrain-<picture>-<day|night|shade>.webp: ground coloured by height under soft light from four sides, and that light alone."""
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    for k, (r, z) in PICTURES.items():
        if all((out / f"terrain-{k}-{t}.webp").exists() for t in (*GROUND, "shade")):
            continue                            # delete a picture to make it again
        el = heights(r, z)
        sea = gaussian_filter((el <= 0).astype("f4"), .6) if k == "wide" else np.zeros_like(el)
        wet = np.maximum(sea, water(r, el.shape))
        el = np.maximum(el, 0)
        gy, gx = np.gradient(gaussian_filter(el, .7))
        steep = np.hypot(gx, gy)
        up = .75 / np.percentile(steep[wet < .5], 95)       # the steep twentieth of each picture gets the same contrast at any zoom
        sl, asp = np.arctan(up * steep), np.arctan2(gy, -gx)
        lit = lambda az: math.sin(math.radians(50)) * np.cos(sl) + math.cos(math.radians(50)) * np.sin(sl) * np.cos(math.pi / 2 - math.radians(az) - asp)
        shade = .5 * lit(315) + .2 * lit(270) + .2 * lit(360) + .1 * lit(225) - math.sin(math.radians(50))
        dip = el - gaussian_filter(el, 14)                  # valleys a little darker, ridges lighter
        shade = (shade + .05 * np.clip(dip / np.percentile(abs(dip), 95), -1, 1)) * (1 - wet)
        # the light alone, middle gray = flat ground: the page lays it over the snow colours, so the mountains show through them
        Image.fromarray(np.clip(128 * (1 + shade), 0, 255).astype("u1")).save(out / f"terrain-{k}-shade.webp", quality=75, method=6)
        for tone, stops in GROUND.items():
            hexes = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], "f4")
            rgb = np.stack([np.interp(el, [m for m, _ in stops], hexes[:, i]) for i in range(3)], -1)
            lake = np.array([int(WATER[tone][i:i + 2], 16) for i in (1, 3, 5)], "f4")
            rgb = rgb * (1 - wet[..., None]) + lake * wet[..., None]
            rgb = rgb * (1 + (.75 if tone == "day" else 1.1) * shade[..., None])
            im = Image.fromarray(np.clip(rgb, 0, 255).astype("u1"))
            p = out / f"terrain-{k}-{tone}.webp"
            im.save(p, quality=80, method=6)
            print("terrain", k, tone, im.size, p.stat().st_size)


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
