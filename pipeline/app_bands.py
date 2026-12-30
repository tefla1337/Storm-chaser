#!/usr/bin/env python3
"""Snow bands for the storm maps: each model's snowfall at its own grid points around the eight mapped mountains, a report morning at a time.

Usage: python3 pipeline/app_bands.py SITE [--now 2026-12-25T04:00Z]      (needs numpy, pygrib and pillow)
Run by .github/workflows/app.yml after app_data.py. Reads SITE/data (storm.json, total.json and the runs kept beside it) and NOAA's files by byte
range; writes SITE/data/bands.json and nothing else. The storm maps' page (branch storm-maps, make/RULE-16.md, there once the view is live) turns it into colored bands. EXPERIMENTAL:
a picture of a forecast. No brief, call or score reads it.

OUR CALL (Dec 28 2026) rides along so the maps can open on it: windows() copies each storm's most likely number and likely range from data/app.json, the file
the app itself shows, and never works out a number of its own. Its day and night boxes (day_split.py) are cut into 6 h steps by NBM's 6 h snow, evenly where
NBM doesn't hold them, for playing the storm through; the last step is always our number. Beside the steps ride the wind up top and the snow's density (upper_wind(), density()). A storm under way with a number for the mornings left gives that one.
It is written last and on every run, also onto a file kept because a model failed, so an old call never stays on the maps with newer ones in the app. If this
copy itself fails, the job warns, or ends red if the build before failed there too (app_missed.py), and a new file goes out without "call": the maps then show the models.

A MORNING is the 24 h from 12Z to 12Z (5 am MST), the report day the app uses. The list starts with the one under way and holds MORNINGS.
WHICH RUN. For each morning and model: the newest run posted that holds all of its 24 h, so one that started by the morning's own start. Runs are
never mixed inside a morning. Runs looked at: 00, 06, 12 and 18z (HRRR reaches 48 h, RRFS 84 h). A morning no run holds whole is null.
OUR AVERAGE is made on the page from NBM, HRRR and RRFS of ONE run, the newest that all three have for that morning (three_way.py's rule); where that
is not each model's own newest, those older values are under "avg". It uses RRFS's own snowfall, not the Utah chart, so it is not the logged start.
ECMWF: the app's total snow (total.json; 00z and 12z runs), at Kuchera's ratio like the Total snow map (closer than Utah's at all ten resorts tried: research/backtest.md, PLAN §39), at the resort's own point and stake height, so often above that map's colors, which use the model's own ground; Aspen Highlands, which has none, from the total map.
WIND, for the page's lean: snow-weighted share of the day's wind from each of 8 directions, times how far it may move snow (nothing below 12 mph, all
of LEAN from 30 mph). From storm.json's hours where they hold the whole morning and have snow; else ECMWF at 700 hPa every 6 h (600 hPa times 0.6 where 700 hPa is under the
model's ground, HIGH), weighted by its own snow. Null: no snow to time the wind by.
A MODEL WITH NO RUN AT ALL in the last LOOK_BACK_H hours ends the job red. The last file stays until it is KEEP_H old; then the rest is written without that model.

app_bands.json (fixed, made once): "grids" {model: [rows, columns, first cell's lat, lon, last cell's]}, checked on every read, so a changed grid stops the
job instead of reading the wrong places; "maps" {map: site, g (rise of winter water per 1,000 ft, PRISM), ref ft, center, size m, points {model: [[cell, x, y, ground
ft]]} (x, y in m from the map's north-west corner), curve [[ft, share of the stake's snow]] in place of g where new snow is measured at several heights (Jackson only: the
Avalanche Center's plots, 26 winters; research/backtest.md, "Where does new snow land by height on each mountain?"), stake [x, y on ground at the stake's height (the resort's forecast point, but A-Basin's
and Steamboat's own spots, where that point stood too high), height of its snow stake in ft], cell {model: the cell our numbers read at the stake}}.
bands.json: {"made", "ends": [ISO], "lean", "maps": {map: {"g", "ref", "size", "stake", "curve" where set, "p": {model: [[x, y, ground ft, [inches or null per morning]]]},
"s": {model: [inches at the stake's cell]}, "r": {model: [run or null]}, "avg": {"r": [run], "k": {morning: {model: [inches per point]}}, "s": {...}}, "wind": [...],
"call": [{"first", "last": report mornings, "days": in words, "issued", "in": most likely inches at the stake, "likely": [low, high] or null, "t": [ISO], "so_far": [inches by each t],
"wind": [{"mph", "deg" it comes from, "f": air temperature} or null per t] or null, "density": [inches of snow to one of water, or null, per step between two t] or null}]}},
"as_of": when the app's data was made, "update": when we made the update the calls are from, or null where a number has moved since}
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
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402
import day_split  # noqa: E402

FIXED = pathlib.Path(__file__).with_name("app_bands.json")
MORNINGS = 7
LEAN = 0.6
KUCHERA = 1      # its place in total.json's "sites" and in the colors of its pictures, after Utah's
HIGH = ("copper", "winterpark", "abasin", "snowmass", "highlands")
SOURCE = {"hrrr": "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.{d:%Y%m%d}/conus/hrrr.t{d:%H}z.wrfsfcf{f:02d}.grib2",
          "rrfs": "https://noaa-rrfs-ops-pds.s3.amazonaws.com/rrfs.{d:%Y%m%d}/{d:%H}/rrfs.t{d:%H}z.2dfld.3km.f{f:03d}.conus.grib2",
          "nbm": am.NBM}
LAST = {"nbm": 264, "hrrr": 48, "rrfs": 84}
LOOK_BACK_H = 48
KEEP_H = 12
DAY, H6 = dt.timedelta(days=1), dt.timedelta(hours=6)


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
    a = np.asarray(Image.open(data / img).convert("RGB"))[..., KUCHERA] / 255.
    x, y = (center[1] - j["w"]) / j["step"], (j["n"] - center[0]) / j["step"]
    return float(am.between(a * a * 150, np.array([x]), np.array([y]))[0])


def ecmwf(data, runs, start, m):
    """(run, inches in the morning's four 6 h) from the newest run that holds it whole, or None."""
    for run, j in runs:
        a, held = lead(run, start), {f["h"] for f in j["frames"]} | {0}
        if a < 0 or not all(a + 6 * k in held for k in range(5)):
            continue
        if m["site"]:
            s = dict(zip([f["h"] for f in j["frames"]], [v[KUCHERA] for v in j["sites"][m["site"]]])) | {0: 0.}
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
        o = {"g": m["g"], "ref": m["ref"], "size": m["size"], "stake": m.get("stake"), **({"curve": m["curve"]} if "curve" in m else {}),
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
    write(f, j)
    return gone


# ------------------------------------------------------------------ our own call
def so_far(total, boxes, nbm):
    """([time], [our inches by then]) every 6 h over the boxes [(start, 6 h steps, share)]: our total by their shares, inside a box by NBM's 6 h snow."""
    start = nbm and am.when(nbm["from"])
    snow = {start + k * H6: x for k, x in enumerate(nbm["in"])} if nbm else {}
    whole, t, got = sum(b[2] for b in boxes), [boxes[0][0]], [0.]
    for at, n, share in boxes:
        q = [snow.get(at + k * H6) for k in range(n)]
        q = q if None not in q and sum(q) > 0 else [1] * n
        for k, x in enumerate(q):
            t.append(at + (k + 1) * H6)
            got.append(got[-1] + total * share / whole * x / sum(q))
    return [am.iso(x) for x in t], [round(x, 2) for x in got]


def upper_wind(site, times):
    """The wind near 10,000 ft at each of these times, from the app's own upper-air table: the ensemble's middle, sustained, and the air's temperature. None where it has none."""
    flow = {am.when(x["t"]): x for x in site.get("flow") or []}
    got = [flow.get(am.when(t)) for t in times]
    return [x and {"mph": round(x["kt"][1] * 1.15078), "deg": x["dir"], "f": round(x["c"][1] * 1.8 + 32)} for x in got]


def density(radar, code, times):
    """Inches of snow to one of water in each step between these times, the European and American ensembles together, as the app sums it (v2/pages.js, quality();
    radar.json has snow in tenths, water in hundredths).
    The run is the app's too: the newest that all three ensembles hold, the European AI's included. For a whole day use quality(): steps don't add up.
    None where a step has under half an inch, and None in all for a resort the 15-day chart doesn't hold (all but Alta and Jackson)."""
    snow, water = ([(radar.get(k) or {}).get(m) or {} for m in ("European", "American")] for k in ("runs", "water"))
    held = set((radar.get("runs") or {}).get("European AI") or {}).intersection(*snow, *water)
    run = max((x for x in held if all(q[x].get(code) for q in snow + water)), default=None)
    if run is None:
        return None
    mean = lambda v: sum(v) / len(v)                                        # noqa: E731
    at = [(am.when(t) - am.when(run)) / H6 for t in times]
    out = []
    for a, b in zip(at, at[1:]):
        held = a >= 0 and a == int(a) and b == int(b) and b < min(len(m) for q in snow for m in q[run][code]) and b < min(len(q[run][code]) for q in water)
        fell = mean([mean([m[int(b)] - m[int(a)] for m in q[run][code]]) / 10 for q in snow]) if held else 0
        wet = mean([q[run][code][int(b)] - q[run][code][int(a)] for q in water]) / 100 if held else 0
        out.append(round(fell / wet) if fell >= .5 and wet > 0 else None)
    return out


def extra(what, *a):
    """What rides beside our call never costs the call: anything odd in its source leaves it out, with a line in the job's log."""
    try:
        return what(*a)
    except Exception as e:                                                  # noqa: BLE001
        print(f"{what.__name__} left out: {type(e).__name__}: {e}")
        return None


def named(updates):
    """When we made the update these numbers are from. "at" is None once the words on the page were edited after it was saved; if no number or call moved since, it is still that one."""
    since = updates.get("changed") or {}
    return updates.get("at") or (since.get("since") if not since.get("calls") and not since.get("numbers") else None)


def to_the_table(k):
    """A number's half days, with each morning's shares scaled to the inches the app's table prints for it, so the running count meets the table every morning.
    As they are where the table's mornings don't add up to the number (a storm under way without its own row for the rest)."""
    split, table = k.get("split") or [], day_split.by_morning(k)
    raw = {d: sum(x["share"] for x in split if day_split.morning(x) == d) for d in table}
    if sum(table.values()) != k["ml"] or any(v and not raw[d] for d, v in table.items()):
        return split
    return [{**x, "share": x["share"] * table[d] / raw[d] if raw.get(d) else 0} for x in split for d in [day_split.morning(x)]]


def windows(site, radar=None, code=None):
    """Our numbers at one stake (its entry in app.json), as the maps show them: the storms' cards, and the mornings a storm gained. With what a page that plays
    the storm shows beside it: "wind" at each time and "density" of each step."""
    out = []
    for card in site.get("calls") or []:
        k = card.get("rest") or card
        for c in (k, *(x for x in card.get("added") or [] if x["first"] > k["last"])):
            if not c["ml"] or None in (c["lo"], c["hi"]):
                continue
            first, last = (dt.date.fromisoformat(c[x]) for x in ("first", "last"))
            boxes = [(am.when(x["at"]), x["steps"], x["share"]) for x in to_the_table(c)]
            if not sum(b[2] for b in boxes):
                boxes = [(t, n, 1) for t, n in day_split.pieces(first, last, first)]        # no model to time it by: evenly
            t, got = so_far(c["ml"], boxes, site.get("nbm6"))
            out.append({"first": c["first"], "last": c["last"], "days": c.get("head") or bv.window_text(first, last)[0], "issued": k["issued"], "in": c["ml"],
                        "likely": c["band"] if "band" in c else None if bs.na_reason(c["lo"], c["ml"], c["hi"]) else bs.band(c["lo"], c["ml"], c["hi"]), "t": t, "so_far": got,
                        "wind": extra(upper_wind, site, t), "density": extra(density, radar or {}, code, t)})
    return sorted(out, key=lambda x: x["first"])


def put_calls(data):
    """Our newest call onto the bands file there is, with when the app it is from was made ("as_of") and when we made that update ("update", None when a
    number moved after the last one saved)."""
    f, app = data / "bands.json", json.loads((data / "app.json").read_text())
    if not f.exists():
        return
    j, sites = json.loads(f.read_text()), app["sites"]
    j["as_of"], j["update"] = app.get("made"), extra(named, app.get("updates") or {})
    try:
        radar = json.loads((data / "radar.json").read_text())
    except (OSError, ValueError):
        radar = {}                                                          # the density is an extra: our call goes out without it
    for n, m in json.loads(FIXED.read_text())["maps"].items():
        if n in j["maps"]:
            j["maps"][n]["call"] = windows(sites.get(m["site"]) or {}, radar, m["site"])
    write(f, j)


def write(f, j):
    f.with_suffix(".tmp").write_text(json.dumps(j, separators=(",", ":"), allow_nan=False))
    f.with_suffix(".tmp").replace(f)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("site")
    p.add_argument("--now")
    a = p.parse_args(argv)
    now = am.when(a.now) if a.now else dt.datetime.now(am.UTC)
    data = pathlib.Path(a.site) / "data"
    try:
        j = build(a.site, now)
        gone = save(data / "bands.json", j, now)
    finally:
        put_calls(data)
    first = next(iter(j["maps"].values()))
    print("bands:", {k: [r and r[5:13] for r in v] for k, v in {**first["r"], "avg": first["avg"]["r"]}.items()})
    if gone:
        sys.exit(f"no run of {', '.join(gone)} in the last {LOOK_BACK_H} hours")


if __name__ == "__main__":
    main()
