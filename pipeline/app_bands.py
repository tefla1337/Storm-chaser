#!/usr/bin/env python3
"""Snow bands for the storm maps: each model's snowfall at its own grid points around the eight mapped mountains, a report morning at a time.

Usage: python3 pipeline/app_bands.py SITE [--now 2026-12-25T04:00Z]      (needs numpy, pygrib and pillow)
Run by .github/workflows/app.yml after app_data.py. Reads SITE/data (storm.json, total.json and the runs kept beside it) and NOAA's files by byte
range; writes SITE/data/bands.json and nothing else. The storm maps' page (branch storm-maps, make/RULE-16.md, there once the view is live) turns it into colored bands. EXPERIMENTAL:
a picture of a forecast. No brief, call or score reads it.

A MORNING is the 24 h from 12Z to 12Z (5 am MST), the report day the app uses. The list starts with the one under way and holds MORNINGS.
WHICH RUN. For each morning and model: the newest run posted that holds all of its 24 h, so one that started by the morning's own start. Runs are
never mixed inside a morning. Runs looked at: 00, 06, 12 and 18z (HRRR reaches 48 h, RRFS 84 h). A morning no run holds whole is null.
OUR AVERAGE is made on the page from NBM, HRRR and RRFS of ONE run, the newest that all three have for that morning (three_way.py's rule); where that
is not each model's own newest, those older values are under "avg". It uses RRFS's own snowfall, not the Utah chart, so it is not the logged start.
ECMWF: the app's total snow (total.json, Utah ratio; 00z and 12z runs) at the resort's own point and stake height; Aspen Highlands, which has none, from the total map.
WIND, for the page's lean: snow-weighted share of the day's wind from each of 8 directions, times how far it may move snow (nothing below 12 mph, all
of LEAN from 30 mph). From storm.json's hours where they hold the whole morning and have snow; else ECMWF at 700 hPa every 6 h (600 hPa times 0.6 where 700 hPa is under the
model's ground, HIGH), weighted by its own snow. Null: no snow to time the wind by.
A MODEL WITH NO RUN AT ALL in the last LOOK_BACK_H hours ends the job red. The last file stays until it is KEEP_H old; then the rest is written without that model.

app_bands.json (fixed, made once): "grids" {model: [rows, columns, first cell's lat, lon, last cell's]}, checked on every read, so a changed grid stops the
job instead of reading the wrong places; "maps" {map: site, g (rise of winter water per 1,000 ft, PRISM), ref ft, center, size m, points {model: [[cell, x, y, ground
ft]]} (x, y in m from the map's north-west corner), curve [[ft, share]] in place of g where new snow is measured at several heights (Jackson: the Avalanche
Center's four plots, 26 winters) and top (ft; snow is held flat above it: in NASA's flights over Colorado it stops rising near the treeline), research/backtest.md "Where new
snow lands by height", stake [x, y of the resort's forecast point, height of its snow stake in ft], cell {model: the cell our numbers read at the stake}}.
bands.json: {"made", "ends": [ISO], "lean", "maps": {map: {"g", "ref", "size", "stake", "curve" and "top" where set, "p": {model: [[x, y, ground ft, [inches or null per morning]]]},
"s": {model: [inches at the stake's cell]}, "r": {model: [run or null]}, "avg": {"r": [run], "k": {morning: {model: [inches per point]}}, "s": {...}}, "wind": [...]}}}
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import math
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_maps as am  # noqa: E402

FIXED = pathlib.Path(__file__).with_name("app_bands.json")
MORNINGS = 7
LEAN = 0.6
HIGH = ("copper", "winterpark", "abasin", "snowmass", "highlands")
SOURCE = {"hrrr": "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{d:%Y%m%d}/conus/hrrr.t{d:%H}z.wrfsfcf{f:02d}.grib2",
          "rrfs": "https://noaa-rrfs-ops-pds.s3.amazonaws.com/rrfs.{d:%Y%m%d}/{d:%H}/rrfs.t{d:%H}z.2dfld.3km.f{f:03d}.conus.grib2",
          "nbm": am.NBM}
LAST = {"nbm": 264, "hrrr": 48, "rrfs": 84}
LOOK_BACK_H = 48
KEEP_H = 12
DAY = dt.timedelta(days=1)


def mornings(now):
    """Starts (12Z) of the mornings, the one under way first."""
    start = now.replace(minute=0, second=0, microsecond=0) - dt.timedelta(hours=(now.hour - 12) % 24)
    return [start + k * DAY for k in range(MORNINGS)]


def lead(run, t):
    return round((t - run).total_seconds() / 3600)


def candidates(now, start, model):
    """Runs that would hold the whole morning, newest first."""
    run = min(now, start)
    run = run.replace(hour=run.hour // 6 * 6, minute=0, second=0, microsecond=0)
    out = []
    while now - run <= dt.timedelta(hours=LOOK_BACK_H) and lead(run, start) + 24 <= LAST[model]:
        out.append(run)
        run -= dt.timedelta(hours=6)
    return out


def hours(model, run, start):
    """Forecast hours whose files a morning needs: NBM's four 6 h amounts, or the run totals at the two ends."""
    a = lead(run, start)
    return [a + 6 * k for k in (1, 2, 3, 4)] if model == "nbm" else [f for f in (a, a + 24) if f]


def span(model, run, f):
    """Byte span of the model's own snowfall record in one file; None while the file isn't posted."""
    if model == "nbm":
        return am.asnow_span(run, f)
    b = am.get(SOURCE[model].format(d=run, f=f) + ".idx")
    if b is None:
        return None
    lines, hit = b.decode().splitlines(), []
    for i, l in enumerate(lines):
        p = l.split(":")
        t = re.fullmatch(r"0-(\d+) (hour|day) acc fcst", p[5])
        if p[3] == "ASNOW" and p[4] == "surface" and t and int(t[1]) * (24 if t[2] == "day" else 1) == f:
            hit.append(i)
    if len(hit) != 1 or hit[0] + 1 >= len(lines):
        raise ValueError(f"{model} f{f}: {len(hit)} matching ASNOW records")
    return int(lines[hit[0]].split(":")[1]), int(lines[hit[0] + 1].split(":")[1]) - 1


class Reader:
    """Snowfall by file, each looked up and read once; only our own cells are kept, since a whole field is 30 MB."""

    def __init__(self, fixed):
        self.grids, self.spans, self.fields = fixed["grids"], {}, {}
        self.cells = {k: sorted({p[0] for m in fixed["maps"].values() for p in m["points"][k]} | {m["cell"][k] for m in fixed["maps"].values() if m.get("cell")})
                      for k in LAST}

    def posted(self, model, run, start):
        need = [(model, run, f) for f in hours(model, run, start)]
        new = [k for k in need if k not in self.spans]
        with cf.ThreadPoolExecutor(4) as ex:
            self.spans.update(zip(new, ex.map(lambda k: span(*k), new)))
        return all(self.spans[k] for k in need)

    def load(self, keys):
        keys = [k for k in dict.fromkeys(keys) if k not in self.fields]
        with cf.ThreadPoolExecutor(6) as ex:
            raw = list(ex.map(lambda k: am.get(SOURCE[k[0]].format(d=k[1], f=k[2]), self.spans[k]), keys))
        for k, b in zip(keys, raw):
            self.fields[k] = self.decode(k, b)

    def decode(self, key, b):
        import numpy as np
        v, lat, lon, g = am.grib(b)
        if dt.datetime(g.year, g.month, g.day, g.hour, tzinfo=am.UTC) != key[1]:
            raise ValueError(f"{key} is from another run")
        rows, cols, *ends = self.grids[key[0]]
        lon = np.where(lon > 180, lon - 360, lon)
        if v.shape != (rows, cols) or max(abs(a - b) for a, b in zip(ends, (lat.flat[0], lon.flat[0], lat.flat[-1], lon.flat[-1]))) > .002:
            raise ValueError(f"{key[0]}'s grid has changed: app_bands.json has to be made again")
        cells = self.cells[key[0]]
        return dict(zip(cells, np.ma.filled(np.ma.asarray(v, "f8"), np.nan).ravel()[cells]))

    def inches(self, model, run, start, cells):
        import numpy as np
        f = [np.array([self.fields[model, run, h][c] for c in cells]) for h in hours(model, run, start)]
        v = sum(f) if model == "nbm" else np.maximum(f[-1] - f[0], 0) if len(f) == 2 else f[0]
        v = v * 39.3701
        if not (v < 100).all():
            raise ValueError(f"{model} {am.iso(run)}: snowfall missing or out of range")
        return [round(float(x), 2) for x in v]


def choose(posted, now, days):
    """{model: [run or None per morning]}, and under "avg" the newest run all three hold."""
    out = {m: [next((r for r in candidates(now, d, m) if posted(m, r, d)), None) for d in days] for m in LAST}
    out["avg"] = [None if any(out[m][k] is None for m in LAST) else
                  next((r for r in candidates(now, d, "hrrr") if r <= min(out[m][k] for m in LAST) and all(posted(m, r, d) for m in LAST)), None)
                  for k, d in enumerate(days)]
    return out


# ------------------------------------------------------------------ ECMWF: the app's own total snow
def totals(data):
    """[(run, total.json)] newest first, of the 00z and 12z runs the app keeps."""
    out = [json.loads(p.read_text()) for p in [data / "total.json", *(data / "runs").glob("*/total.json")] if p.exists()]
    return sorted(((r, j) for j in out if not am.is_short(r := am.when(j["run"]))), key=lambda x: x[0], reverse=True)


def at_center(data, j, h, center):
    """Inches of total snow at a point, from the total map's picture."""
    import numpy as np
    from PIL import Image
    if h == 0:
        return 0.
    img = next(f["img"] for f in j["frames"] if f["h"] == h)
    a = np.asarray(Image.open(data / img).convert("RGB"))[..., 0] / 255.
    x, y = (center[1] - j["w"]) / j["step"], (j["n"] - center[0]) / j["step"]
    return float(am.between(a * a * 150, np.array([x]), np.array([y]))[0])


def ecmwf(data, runs, start, m):
    """(run, inches in the morning's four 6 h) from the newest run that holds it whole, or None."""
    for run, j in runs:
        a, held = lead(run, start), {f["h"] for f in j["frames"]} | {0}
        if a < 0 or not all(a + 6 * k in held for k in range(5)):
            continue
        if m["site"]:
            s = dict(zip([f["h"] for f in j["frames"]], [v[0] for v in j["sites"][m["site"]]])) | {0: 0.}
            t = [s[a + 6 * k] for k in range(5)]
        else:
            t = [at_center(data, j, a + 6 * k, m["center"]) for k in range(5)]
        return run, [max(y - x, 0) for x, y in zip(t, t[1:])]
    return None


def upper(run, h, maps):
    """{map: (u, v) in m/s} at the level that stands for its top."""
    import numpy as np
    v = am.ec_fields(am.EC1.format(d=run, f=h), {(p, l): p + l for p in "uv" for l in ("700", "600")}, run, h, am.TRACK)
    out = {}
    for n, m in maps.items():
        x, y = am.spot({"lat": m["center"][0], "lon": m["center"][1]}, am.TRACK)
        out[n] = [float(am.between(v[p + ("600" if n in HIGH else "700")], np.array([x]), np.array([y]))[0]) for p in "uv"]
    return out


# ------------------------------------------------------------------ the wind's lean
def lean(rows):
    """[(mph, from, snow)] -> {"q": [8 shares], "mph", "dir"}; None without snow."""
    total = sum(r[2] for r in rows)
    if total <= 0:
        return None
    q, u, v = [0.] * 8, 0., 0.
    for mph, way, snow in rows:
        far, x = LEAN * min(1, max(0, (mph - 12) / 18)), way % 360 / 45
        i, part = int(x) % 8, x - int(x)
        q[i] += snow / total * far * (1 - part)
        q[(i + 1) % 8] += snow / total * far * part
        u += snow * mph * math.sin(math.radians(way))
        v += snow * mph * math.cos(math.radians(way))
    return {"q": [round(x, 3) for x in q], "mph": round(sum(r[0] * r[2] for r in rows) / total), "dir": round(math.degrees(math.atan2(u, v))) % 360}


def summit(storm, name, start):
    """The morning's 24 hours from storm.json, whose snow is the hour's ending at its time, or None if it doesn't hold them all. Snowbird's wind stands for Alta and Snowbird."""
    m = (storm or {}).get("maps", {}).get("snowbird" if name == "altabird" else name) or {}
    got = {h["t"]: h for h in m.get("hours", [])}
    rows = [got.get(am.iso(start + dt.timedelta(hours=k))) for k in range(1, 25)]
    if not all(h and None not in (h["mph"], h["dir"], h["snow"]) for h in rows) or not sum(h["snow"] for h in rows):
        return None
    return [(h["mph"], h["dir"], h["snow"]) for h in rows]


def build(site, now, reader=None, winds=upper):
    data, fixed = pathlib.Path(site) / "data", json.loads(FIXED.read_text())
    maps, days, read = fixed["maps"], mornings(now), reader or Reader(fixed)
    runs = choose(read.posted, now, days)
    read.load([(m, r, f) for m in LAST for which in (m, "avg") for r, d in zip(runs[which], days) if r for f in hours(m, r, d)])
    old, storm = totals(data), json.loads((data / "storm.json").read_text()) if (data / "storm.json").exists() else None
    names, out, need = lambda a: [am.iso(r) if r else None for r in a], {}, set()
    for n, m in maps.items():
        cells = {k: [p[0] for p in v] for k, v in m["points"].items()}

        def amounts(which, k, model):
            v = read.inches(model, runs[which][k], days[k], cells[model] + ([m["cell"][model]] if m.get("cell") else []))
            return v if m.get("cell") else v + [None]
        o = {"g": m["g"], "ref": m["ref"], "size": m["size"], "stake": m.get("stake"), **{k: m[k] for k in ("curve", "top") if k in m},
             "p": {}, "s": {}, "r": {k: names(runs[k]) for k in LAST}, "avg": {"r": names(runs["avg"]), "k": {}, "s": {}}, "wind": []}
        for model in LAST:
            by = [amounts(model, k, model) if runs[model][k] else None for k in range(len(days))]
            o["p"][model] = [[*p[1:], [b and b[i] for b in by]] for i, p in enumerate(m["points"][model])]
            o["s"][model] = [b and b[-1] for b in by]
        for k, r in enumerate(runs["avg"]):
            if r and any(runs[x][k] != r for x in LAST):
                got = {x: amounts("avg", k, x) for x in LAST}
                o["avg"]["k"][k], o["avg"]["s"][k] = {x: v[:-1] for x, v in got.items()}, {x: v[-1] for x, v in got.items()}
        ec = [ecmwf(data, old, d, m) for d in days]
        w, h = m["size"]
        x, y, ft = m.get("stake") or (w // 2, h // 2, m["ref"])
        o["p"]["ecmwf"] = [[x, y, ft, [e and round(sum(e[1]), 2) for e in ec]]]
        o["r"]["ecmwf"] = names([e and e[0] for e in ec])
        out[n] = o, ec
        need |= {(e[0], lead(e[0], d) + 6 * j) for e, d in zip(ec, days) if e and sum(e[1]) > 0 and not summit(storm, n, d) for j in range(5)}
    need = sorted((r, max(h, 3)) for r, h in need)          # the first hours have no 0 h wind worth a request: 3 h stands in
    with cf.ThreadPoolExecutor(6) as ex:
        air = dict(zip(need, ex.map(lambda k: winds(*k, maps), need)))
    for n, (o, ec) in out.items():
        for d, e in zip(days, ec):
            rows = summit(storm, n, d)
            if rows is None and e and sum(e[1]) > 0:
                rows = []
                for j, snow in enumerate(e[1]):
                    u, v = (sum(air[e[0], max(lead(e[0], d) + 6 * q, 3)][n][i] for q in (j, j + 1)) / 2 for i in (0, 1))
                    rows.append((math.hypot(u, v) * 2.23694 * (.6 if n in HIGH else 1), math.degrees(math.atan2(-u, -v)) % 360, snow))
            o["wind"].append(lean(rows) if rows else None)
    return {"made": am.iso(now), "ends": [am.iso(d + DAY) for d in days], "lean": LEAN, "maps": {n: o for n, (o, _) in out.items()}}


def silent(j):
    """Models without a single morning."""
    m = next(iter(j["maps"].values()))
    return [k for k in (*LAST, "ecmwf") if not any(m["r"][k])]


def save(f, j, now):
    """Write the file, unless a model has just gone silent and the last file, which had it, is still fresh. Returns the silent models."""
    gone = silent(j)
    if gone and f.exists():
        old = json.loads(f.read_text())
        if set(LAST) <= set(gone) or not set(gone) <= set(silent(old)) and now - am.when(old["made"]) < dt.timedelta(hours=KEEP_H):
            return gone
    f.with_suffix(".tmp").write_text(json.dumps(j, separators=(",", ":"), allow_nan=False))
    f.with_suffix(".tmp").replace(f)
    return gone


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("site")
    p.add_argument("--now")
    a = p.parse_args(argv)
    now = am.when(a.now) if a.now else dt.datetime.now(am.UTC)
    j = build(a.site, now)
    gone = save(pathlib.Path(a.site) / "data" / "bands.json", j, now)
    first = next(iter(j["maps"].values()))
    print("bands:", {k: [r and r[5:13] for r in v] for k, v in {**first["r"], "avg": first["avg"]["r"]}.items()})
    if gone:
        sys.exit(f"no run of {', '.join(gone)} in the last {LOOK_BACK_H} hours")


if __name__ == "__main__":
    main()
