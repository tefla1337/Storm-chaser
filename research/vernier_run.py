"""Run Vernier (Ai2's open model that sharpens HRRR's ground wind and temperature to 100 m) over our mountains, and read it at our stations. Forecasts only; no reading is opened here.
What it is for: research/PLAN.md §100, scored by research/vernier_wind.py.

SET UP (Dec 30 2026; Python 3.12, no graphics card, 4 cores and 15 GB are enough)
  git clone https://github.com/allenai/vernier && cd vernier && uv sync --extra hrrr       run everything below with its .venv's python and PYTHONPATH at the clone
  WORK/models/vernier-det-ops/final.pt    1 GB, from https://huggingface.co/allenai/vernier/resolve/main/vernier-det-ops/final.pt
  WORK/MANIFEST.tsv, WORK/PACKS.tsv       from https://huggingface.co/datasets/allenai/vernier-training/resolve/main/
STEPS   python research/vernier_run.py STEP WORK ...
  ground               the terrain and land tiles our mountains need, by byte range out of the 394 GB of tar files: 160 MB, 2 minutes, each file checked against the makers' sha256. The host answers 429 when hurried; it waits.
  hrrr FIRST LAST      HRRR's 00z runs, hours 1 to 23, cut to Colorado, the Wasatch and the Tetons, from Utah's copy (hrrrzarr): about 2 seconds a run. WORK/hrrr/AREA_FIRST.zarr
  jobs                 which hours to run, by HRRR's own snow: WORK/jobs.json
  run ME OF            the model, 24 squares at a time, share ME of OF (two at once on 4 cores: 1.2 squares a second); goes on where it stopped. WORK/fields/TILE_RUN_HOUR.npz: temperature and dew point (C), wind east and north (m/s),
                       100 m, row 0 the south edge; "prior" its physics-only first step, "bg" HRRR's 10 m wind
  points               WORK/points.csv.gz for the scorer
  group ME OF          the makers' group forecast, 4 and 4 members of two models (1.1 GB each, WORK/models/), for the squares in WORK/need.json, [[square, run, hour]]: the mean of the members' speeds, and the mean of their winds'
                       direction, at each station: WORK/group-ME.csv, goes on where it stopped. About eight times the work of `run` a square.
CHECKED Dec 30 2026: Utah's copy against NOAA's GRIB read by Vernier's own code, all eight fields, two hours in three areas: no difference. The wind here equals the model's own output (1e-6 m/s).
  The summit squares' heights are within 100 ft of the stations' but at Snowmass (11,921 for 11,970) and Alta (10,955 for 11,066).
LICENSE. OlmoEarth Artifact License: free use, not for military or mining; name Ai2 wherever its output is shown.
"""
import bisect
import concurrent.futures as cf
import csv
import datetime as dt
import glob
import gzip
import hashlib
import json
import math
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "pipeline")]
import app_wind as aw  # noqa: E402
import summit_wind as sw  # noqa: E402

HF = "https://huggingface.co/datasets/allenai/vernier-training/resolve/main/"
UTAH = "https://hrrrzarr.s3.amazonaws.com/sfc/{d:%Y%m%d}/{d:%Y%m%d_%H}z_fcst.zarr/{v}/{v}/"
FIELDS = {"sp": "surface/PRES", "skin_t": "surface/TMP", "soil_moisture": "0m_underground/MSTAV", "t2m": "2m_above_ground/TMP", "td": "2m_above_ground/DPT", "u10": "10m_above_ground/UGRD",
          "v10": "10m_above_ground/VGRD", "cloud_cover": "entire_atmosphere/TCDC", "u80": "80m_above_ground/UGRD", "v80": "80m_above_ground/VGRD", "snow": "surface/ASNOW_acc_fcst"}
GRID = {"GRIB_Nx": 1799, "GRIB_Ny": 1059, "GRIB_DxInMetres": 3000.0, "GRIB_DyInMetres": 3000.0, "GRIB_LaDInDegrees": 38.5, "GRIB_Latin1InDegrees": 38.5, "GRIB_Latin2InDegrees": 38.5, "GRIB_LoVInDegrees": 262.5,
        "GRIB_latitudeOfFirstGridPointInDegrees": 21.138123, "GRIB_longitudeOfFirstGridPointInDegrees": 237.280472, "GRIB_uvRelativeToGrid": 1, "GRIB_iScansNegatively": 0, "GRIB_jScansPositively": 1, "GRIB_gridType": "lambert"}
HOURS, SQUARE, MODEL = 23, 144, "vernier-det-ops"
TWO = {k: (v["lat"], v["lon"]) for k, v in (("CCU", sw.CAST_POINTS["KCCU"]), ("0CO", sw.CAST_POINTS["K0CO"]))}
# square: (its area, the mountains whose storms it is run for, the stations in it)
TILES = {"ab": ("co", ("abasin",), ("CAABT", "CALVP")), "as": ("co", ("snowmass", "highlands"), ("CAALP", "CABRN", "CAELK", "CAHPK", "CALOG")), "cu": ("co", ("copper",), ("CCU", "CAHSB", "CABP6", "CABP8")),
         "st": ("co", ("steamboat",), ("STORM",)), "wp": ("co", ("winterpark",), ("0CO", "CABTP")), "ut": ("ut", ("alta", "snowbird"), ("AMB", "HDP", "ALT", "CLN", "IFF", "SOLHP")),
         "wy": ("wy", ("jackson",), ("JHS", "JHR", "JHBRG", "JHTTP"))}
OF = {"CAABT": "abasin", "CAALP": "snowmass", "CABRN": "snowmass", "CAELK": "snowmass", "CAHPK": "highlands", "CALOG": "highlands", "CCU": "copper", "STORM": "steamboat", "0CO": "winterpark", "AMB": "alta", "ALT": "alta",
      "CLN": "alta", "HDP": "snowbird", "JHS": "jackson", "JHR": "jackson", "JHBRG": "jackson", "JHTTP": "jackson"}


def place(s):
    return TWO.get(s) or tuple(sw.STATIONS[s][3:5])


def middle(tile):
    at = [place(s) for s in TILES[tile][2]]
    return tuple((min(a) + max(a)) / 2 for a in zip(*at))


def to_xy():
    from pyproj import Transformer
    from vernier.inference import hrrr_fetch as hf
    crs = hf.lcc_crs(GRID)
    return Transformer.from_crs(crs.geodetic_crs, crs, always_xy=True), hf.lcc_axes(GRID)


def get(url, span=None, none=()):
    for k in range(8):
        try:
            head = {"User-Agent": "curl/8"} | ({"Range": f"bytes={span[0]}-{span[1]}"} if span else {})
            return urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code in none:
                return None
        except OSError:
            pass
        time.sleep(3 * (k + 1))
    raise RuntimeError(url)


# ---- ground
def ground(work):
    import zarr
    size, sha, where = {}, {}, {}
    for line in (work / "MANIFEST.tsv").read_text().splitlines():
        if line[0] != "#":
            h, n, p = line.split("\t")
            size[p], sha[p] = int(n), h
    order = sorted(size)
    for line in (work / "PACKS.tsv").read_text().splitlines():
        if line[0] == "#" or "\tstatic/" not in line:
            continue
        _, _, tar, first, last = line.split("\t")
        folder, off = tar.rsplit("/", 1)[0].removesuffix(".pack"), 0
        for p in order[bisect.bisect_left(order, first):bisect.bisect_right(order, last)]:    # files lie in the tar in path order: a 512-byte header, then the file filled up to 512
            if p.rsplit("/", 1)[0] == folder:
                where[p] = tar, off + 512
                off += 512 + (size[p] + 511) // 512 * 512

    def fetch(p):
        f = work / "store" / p
        if not (f.exists() and f.stat().st_size == size[p]):
            b = get(HF + where[p][0], (where[p][1], where[p][1] + size[p] - 1)) if p in where else get(HF + p)
            if hashlib.sha256(b).hexdigest() != sha[p]:
                raise ValueError(f"{p}: not the file the makers list")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b)
    for p in order:
        q = p.split("/")
        if q[0] == "static" and (not q[-1][:1].isdigit() or q[2] in ("x", "y", "year", "band")):
            fetch(p)
    t, e = (zarr.open(str(work / "store/static" / n), "r") for n in ("terrain.zarr", "oe64.zarr"))
    near = lambda axis, v, reach, chunk: range((i := np.flatnonzero(abs(axis - v) <= reach))[0] // chunk, i[-1] // chunk + 1)  # noqa: E731, F841
    want, (tr, _) = set(), to_xy()
    for tile in TILES:
        la, lo = middle(tile)
        x, y = tr.transform(lo, la)
        want |= {f"static/terrain.zarr/{v}/{a}.{b}" for v in ("elevation", "slope", "aspect", "aspect_earth", "normal_e", "normal_n", "normal_up") for a in near(t["y"][:], y, 32000, 300) for b in near(t["x"][:], x, 32000, 300)}
        want |= {f"static/oe64.zarr/embedding/8.0.{a}.{b}" for a in near(e["y"][:], y, 9000, 256) for b in near(e["x"][:], x, 9000, 256)}     # 8: the year 2025, used for all of 2026
    if want - size.keys():
        raise ValueError(f"not in the release: {sorted(want - size.keys())}")
    with cf.ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, sorted(want)))
    print(len(want), "ground files,", round(sum(size[p] for p in want) / 1e6), "MB")


# ---- HRRR
def boxes(pad=24):
    tr, (X, Y) = to_xy()
    out = {}
    for area in ("co", "ut", "wy"):
        q = [tr.transform(place(s)[1], place(s)[0]) for a, _, ss in TILES.values() if a == area for s in ss]
        i, j = [int(round((x - X[0]) / 3000)) for x, _ in q], [int(round((y - Y[0]) / 3000)) for _, y in q]
        out[area] = slice(min(j) - pad, max(j) + pad + 1), slice(min(i) - pad, max(i) + pad + 1)
    return out


def field(run, name, bx):
    """{area: hours x rows x columns}, NaN where Utah has nothing. The snow total starts at hour 2 (research/hrrr_storm_pull.py)."""
    import numcodecs
    base, first = UTAH.format(d=run, v=FIELDS[name]), 2 if name == "snow" else 1
    out, have = {a: np.full((HOURS, s.stop - s.start, c.stop - c.start), np.nan, np.float32) for a, (s, c) in bx.items()}, {}
    z = json.loads(get(base + ".zarray", none=(403, 404)) or "{}")
    n = 45 if name == "snow" else 48
    if not z or z["shape"][0] != n or z["chunks"] != [n, 150, 150]:
        return out
    codec, k = numcodecs.get_codec(z["compressor"]), HOURS + 1 - first
    for a, (s, c) in bx.items():
        for j in range(s.start // 150, (s.stop - 1) // 150 + 1):
            for i in range(c.start // 150, (c.stop - 1) // 150 + 1):
                if (j, i) not in have:
                    b = get(f"{base}0.{j}.{i}", none=(403, 404))
                    q = np.full((n, 150, 150), np.nan, np.float32) if b is None else np.frombuffer(codec.decode(b), z["dtype"]).reshape(n, 150, 150).astype(np.float32)
                    have[j, i] = np.where(q == z["fill_value"], np.nan, q)
                ys, xs = slice(max(s.start, j * 150), min(s.stop, j * 150 + 150)), slice(max(c.start, i * 150), min(c.stop, i * 150 + 150))
                out[a][first - 1:, ys.start - s.start:ys.stop - s.start, xs.start - c.start:xs.stop - c.start] = have[j, i][:k, ys.start - j * 150:ys.stop - j * 150, xs.start - i * 150:xs.stop - i * 150]
    return out


def hrrr(work, first, last):
    import xarray as xr
    from vernier.inference import hrrr_fetch as hf
    a, b = (dt.datetime.fromisoformat(x) for x in (first, last))
    days, bx, (_, (X, Y)) = [a + dt.timedelta(days=k) for k in range((b - a).days + 1)], boxes(), to_xy()
    crs = hf.lcc_crs(GRID)
    with cf.ThreadPoolExecutor(32) as pool:
        got = {k: v.result() for k, v in {(d, n): pool.submit(field, d, n, bx) for d in days for n in FIELDS}.items()}
    from pyproj import Transformer
    for area, (s, c) in bx.items():
        lon, lat = Transformer.from_crs(crs, crs.geodetic_crs, always_xy=True).transform(*np.meshgrid(X[c], Y[s]))
        ds = xr.Dataset({n: (("init_time", "lead_hour", "y", "x"), np.stack([got[d, n][area] for d in days])) for n in FIELDS},
                        coords={"init_time": np.array(days, "datetime64[ns]"), "lead_hour": np.arange(1, HOURS + 1, dtype=np.int32), "y": Y[s], "x": X[c],
                                "latitude": (("y", "x"), lat.astype("f4")), "longitude": (("y", "x"), lon.astype("f4"))}, attrs={"grib_grid_attrs": GRID})
        ds.to_zarr(work / "hrrr" / f"{area}_{first}.zarr", mode="w", encoding={n: {"chunks": (1, HOURS, s.stop - s.start, c.stop - c.start)} for n in FIELDS})
        bad = [f"{d:%m-%d}" for d in days if any(not np.isfinite(got[d, n][area][n == "snow":]).all() for n in FIELDS)]
        print(area, first, last, len(days), "runs; with gaps:", bad, flush=True)


def cell(ds, tr, at):
    x, y = tr.transform(at[1], at[0])
    return int(np.argmin(abs(ds.y.values - y))), int(np.argmin(abs(ds.x.values - x)))


def snowfall(ds, tr, k):
    """Runs x hours of new snow in inches at the mountain's cell, and the run's total to hour 23."""
    j, i = cell(ds, tr, (aw.TOPS[k]["lat"], aw.TOPS[k]["lon"]))
    total = ds.snow.values[:, :, j, i] * 39.3701
    hour = np.concatenate([total[:, 1:2] / 2, total[:, 1:2] / 2, np.diff(total[:, 1:], axis=1)], 1)
    return np.maximum(hour, 0), total[:, 22]


def jobs(work):
    import xarray as xr
    tr, out = to_xy()[0], []
    for tile, (area, hills, _) in TILES.items():
        for f in sorted(glob.glob(str(work / "hrrr" / f"{area}_*.zarr"))):
            if area != "co" and "2026-04" in f:             # no readings there
                continue
            ds = xr.open_zarr(f)
            x = [snowfall(ds, tr, k) for k in hills]
            hour, day = np.max([a for a, _ in x], 0), np.max([b for _, b in x], 0)
            for d, h, total in zip(ds.init_time.values, hour, day):
                out.append([tile, f, str(d)[:10], bool(total >= 1), [n for n in range(1, 24) if h[n - 1] >= 0.02 or n >= 17] if total >= 1 else [18, 20, 21]])
    (work / "jobs.json").write_text(json.dumps(out))
    print(sum(x[3] for x in out), "storm days,", sum(len(x[4]) for x in out), "squares")


# ---- the model
class Model:
    def __init__(self, work, store, name=MODEL):
        from vernier.inference.data import TileReader
        from vernier.inference.model import Predictor
        s = str(work / "store/static") + "/"
        self.p = Predictor(work / "models" / name / "final.pt", device="cpu", paths={"hrrr": store, "terrain": s + "terrain.zarr", "aef": s + "oe64.zarr"})
        self.r, self.tr = TileReader(self.p), to_xy()[0]
        self.x, self.y = (np.sort(self.r.terrain._dataset[d].values) for d in (self.r.terrain.x_dim, self.r.terrain.y_dim))
        self.names = list(next(iter(self.p.cfg.dataset.datasets.hrrr.data_vars.values())))

    def centre(self, tile):
        la, lo = middle(tile)
        x, y = self.tr.transform(lo, la)
        return float(self.x[np.argmin(abs(self.x - x))]) + 50, float(self.y[np.argmin(abs(self.y - y))]) + 50

    def members(self, cases, first, n):
        """n members, numbered from first, one draw of the makers' noise and mask a run: members x squares x (east, north) x rows x columns, m/s"""
        import pandas as pd
        import torch
        from vernier.eval_metrics import _indexed_fgn_latents
        from vernier.inference.searchlight_forecast import member_context
        ids = [int.from_bytes(hashlib.blake2b(f"{t}|{d}".encode(), digest_size=4).digest(), "little") & 0x7FFFFFFF for t, d, _ in cases]
        z = _indexed_fgn_latents(torch.tensor(ids), 1234, self.p.rank, first + n, self.p.device)[first:]
        res, _ = self.p.batch([self.r(self.centre(t), pd.Timestamp(d), h) for t, d, h in cases], z, member_context(self.p.model, ids, 1234, n, self.p.device, member_offset=first))
        return torch.stack([u.float() for u in res["u_final"]], 2).numpy().reshape(n, len(cases), 2, SQUARE, SQUARE)

    def __call__(self, cases):
        """[(tile, run, hour)] -> (squares x 4 x rows x columns in K and m/s, the physics step's wind, HRRR's 10 m wind)"""
        import pandas as pd
        import torch
        from vernier.data.fm_loader import select_frames
        from vernier.data.transforms import denormalize
        res, b = self.p.batch([self.r(self.centre(t), pd.Timestamp(d), n) for t, d, n in cases], torch.zeros(1, 1, 1))
        bg = select_frames(b["bg_lift"].float(), 1, self.p.ref_frame)[:, [self.names.index(v) for v in self.p.variables]]
        out = denormalize(res["final_z"].float(), self.p.cfg.residual_stats_name, self.p.variables, dim=2)[0] + bg
        return out[:, :, 0].numpy(), torch.stack([u.float() for u in res["u_mean"]], 1).numpy().reshape(len(cases), 2, SQUARE, SQUARE), bg[:, 2:, 0].numpy()


def run(work, me, of):
    import torch
    torch.set_num_threads(max(1, (os.cpu_count() or 4) // of))
    todo, out = [], work / "fields"
    out.mkdir(exist_ok=True)
    every = sorted(json.loads((work / "jobs.json").read_text()), key=lambda j: (j[1], j[0], not j[3], j[2]))
    for f in sorted({j[1] for j in every}):
        cases = [(t, d, n) for t, g, d, _, hours in every if g == f for n in hours]
        todo += [(f, cases[i:i + 24]) for i in range(0, len(cases), 24)]
    model = open_ = None
    for f, cases in todo[me::of]:
        cases = [c for c in cases if not (out / "{}_{}_{:02d}.npz".format(*c)).exists()]
        if not cases:
            continue
        if f != open_:
            model, open_ = Model(work, f), f
        got, prior, bg = model(cases)
        for i, c in enumerate(cases):
            q = out / "{}_{}_{:02d}.npz".format(*c)
            np.savez(q.with_suffix(".tmp.npz"), f=np.concatenate([got[i, :2] - 273.15, got[i, 2:]]).astype("f2"), prior=prior[i].astype("f2"), bg=bg[i].astype("f2"), xy=np.array(model.centre(c[0])))
            q.with_suffix(".tmp.npz").replace(q)
        print(cases[0], len(cases), flush=True)


def spot(s, tr, middle_xy):
    """The station's row and column in a square."""
    x, y = tr.transform(place(s)[1], place(s)[0])
    return tuple(int(math.floor((a - c) / 100)) + SQUARE // 2 for a, c in ((y, middle_xy[1]), (x, middle_xy[0])))


def group(work, me, of):
    import torch
    torch.set_num_threads(max(1, (os.cpu_count() or 4) // of))
    path, done = work / f"group-{me}.csv", set()
    if path.exists():
        done = {tuple(line.split(",")[:3]) for line in path.read_text().splitlines()}
    store = {(j[0], j[2]): j[1] for j in json.loads((work / "jobs.json").read_text())}
    need, todo = sorted(json.loads((work / "need.json").read_text()), key=lambda c: (store[c[0], c[1]], c)), []
    for f in sorted({store[t, d] for t, d, _ in need}):
        cases = [c for c in need if store[c[0], c[1]] == f]
        todo += [(f, cases[i:i + 12]) for i in range(0, len(cases), 12)]
    open_, models = None, ()
    for f, cases in todo[me::of]:
        cases = [c for c in cases if (c[0], c[1], str(c[2])) not in done]
        if not cases:
            continue
        if f != open_:
            models, open_ = [Model(work, f, n) for n in ("vernier-prob-hrrr-ops", "vernier-prob-global-ops")], f
        uv = np.concatenate([m.members(cases, 4 * i, 4) for i, m in enumerate(models)])
        with open(path, "a") as g:
            for i, (t, d, h) in enumerate(cases):
                for s in TILES[t][2]:
                    if s in OF:
                        w = uv[(slice(None), i, slice(None), *spot(s, models[0].tr, models[0].centre(t)))]
                        e, n = w.mean(0)
                        g.write(f"{t},{d},{h},{s},{np.hypot(*w.T).mean() * aw.MPH:.2f},{math.degrees(math.atan2(-e, -n)) % 360:.1f}\n")
        print(cases[0], len(cases), flush=True)


def points(work):
    import xarray as xr
    tr, rows, books = to_xy()[0], [], {}
    from_way = lambda e, n: math.degrees(math.atan2(-e, -n)) % 360  # noqa: E731
    for tile, f, day, _, hours in json.loads((work / "jobs.json").read_text()):
        if f not in books:
            books[f] = xr.open_zarr(f).load(), {}
        ds, snow = books[f]
        r = int(np.flatnonzero(ds.init_time.values == np.datetime64(day))[0])
        for n in hours:
            p = work / "fields" / f"{tile}_{day}_{n:02d}.npz"
            if not p.exists():
                print("missing", p.name)
                continue
            z = np.load(p)
            for s in TILES[tile][2]:
                if s not in OF:
                    continue
                k, (j, i) = OF[s], spot(s, tr, z["xy"])
                e, nth = (float(z["f"][q, j, i]) for q in (2, 3))
                blow = np.hypot(z["f"][2].astype(float), z["f"][3].astype(float))
                if k not in snow:
                    snow[k] = snowfall(ds, tr, k)
                w, t = cell(ds, tr, aw.TOPS[k].get("at") or (aw.TOPS[k]["lat"], aw.TOPS[k]["lon"])), cell(ds, tr, (aw.TOPS[k]["lat"], aw.TOPS[k]["lon"]))
                mph, way = aw.wind(float(ds.u80.values[r, n - 1][w]), float(ds.v80.values[r, n - 1][w]), aw.POINTS[k + aw.WIND]["lon"])
                rows.append({"station": s, "mountain": k, "run": day, "valid": f"{dt.datetime.fromisoformat(day) + dt.timedelta(hours=n):%Y-%m-%dT%H:%MZ}",
                             "v_mph": f"{math.hypot(e, nth) * aw.MPH:.2f}", "v_dir": f"{from_way(e, nth):.1f}", "v_f": f"{float(z['f'][0, j, i]) * 1.8 + 32:.2f}",
                             "near_mph": f"{blow[j - 3:j + 4, i - 3:i + 4].max() * aw.MPH:.2f}", "prior_mph": f"{math.hypot(*(float(z['prior'][q, j, i]) for q in (0, 1))) * aw.MPH:.2f}",
                             "h_mph": f"{mph:.2f}", "h_dir": f"{way:.1f}", "h_f": f"{(float(ds.t2m.values[r, n - 1][t]) - 273.15) * 1.8 + 32:.2f}", "snow": f"{snow[k][0][r, n - 1]:.3f}", "snow_day": f"{snow[k][1][r]:.3f}"})
    with gzip.open(work / "points.csv.gz", "wt", newline="") as g:
        w = csv.DictWriter(g, rows[0])
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    step, folder, *rest = sys.argv[1:]
    {"ground": ground, "hrrr": hrrr, "jobs": jobs, "run": lambda w, a, b: run(w, int(a), int(b)), "points": points, "group": lambda w, a, b: group(w, int(a), int(b))}[step](pathlib.Path(folder), *rest)
