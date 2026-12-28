#!/usr/bin/env python3
"""The weather setup over Alta, Jackson and the I-70 divide, from the European and the American model side by side: where the trough, any closed low and the
jet are, the wind, how cold and how deep the moisture is, and where the two models or two days' runs part. For words only: it moves no number, since three checks
of the setup didn't tell which storms beat ours (research/backtest.md, "Does a forecaster's read of the weather setup say when our number will be beaten?").

Usage:
    setup_table.py run <flow checkout>      reads each model's newest 00z or 12z run once, writes latest/setup.md (run by .github/workflows/flow.yml)

  runs/setup_ecmwf/<YYYYMMDDHH>.json, runs/setup_gfs/...   what the page needs, every 12 hours to day 7; kept 7 days here and for good on runs-<season> (keep_runs.yml)
  latest/setup.md                                          the same, in a table a place

Models: ECMWF's single run (its open data, from Google's mirror) and NOAA's GFS at half a degree (NOAA's public archive), read over the West, half a degree apart.
Reading a run needs pygrib and numpy; the page does not. A run counts once its last file is up.
  trough   lowest 500 mb heights along the place's latitude (2.5 degrees either side averaged), at least 45 m under the highest within 15 degrees on each side: the nearest one, miles west or east
  low      a 500 mb low with heights at least 15 m higher all round it 4 degrees out, within 1,000 miles: the nearest one
  jet      the 250 mb wind, 2.5 degrees of longitude either side averaged: the nearest of its peaks within 16 degrees of latitude that has 85% of the strongest and, if any does, 70 kt, and how far north or south
  wind, C  at 700 mb; at the divide 600 mb, since the ground there is above the models' 700 mb
  moisture deep: humidity 85% or more at 700 mb and 70% or more at 500; low: only the first; dry: neither (section 77's lines)
  water    the 12 hours to that time on the model's own grid, inches: for when it snows, never how much
Where two runs part (apart()): a trough or low that moved, a low near only one, 4 C or more, water of 0.2" or more that is twice the other's. A trough only one of them has, or two that can't be the same one, is left out,
because the finder comes and goes in a flat flow; the table shows it.
"""
import datetime as dt
import http.client
import json
import math
import pathlib
import sys
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402

PLACES = {"CLN": ("Alta", 40.577, -111.638, 700), "JHRV": ("Jackson", 43.595, -110.87, 700), "I70": ("The I-70 divide (Winter Park, A-Basin, Copper)", 39.65, -105.95, 600)}
NORTH, SOUTH, WEST, EAST, STEP = 62, 22, -155, -88, .5
HOURS, KEEP_DAYS, KT, MILES = range(12, 169, 12), 7, 1.94384, 69.1
APART, MOVED, OTHER, COLDER, FRESH_H = 200, 150, 500, 4, 36          # miles from which the two models, and two days' runs, are said to differ, and past which it is another trough or low; degrees C; hours after which a run is old
WEAK, NEAR, SNOWS, WET = 70, 600, .05, .2                         # knots under which a jet is weak; miles within which a low only one of them has is worth a word; inches of water in 12 hours that make a time one to compare, and that make twice the other's worth a word
MODELS = {"ecmwf": ("European", "https://storage.googleapis.com/ecmwf-open-data"), "gfs": ("American", "https://noaa-gfs-bdp-pds.s3.amazonaws.com")}
FIELDS = {"z5": ("gh", "HGT", 500), "u2": ("u", "UGRD", 250), "v2": ("v", "VGRD", 250), "u7": ("u", "UGRD", 700), "v7": ("v", "VGRD", 700), "t7": ("t", "TMP", 700), "r7": ("r", "RH", 700),
          "r5": ("r", "RH", 500), "u6": ("u", "UGRD", 600), "v6": ("v", "VGRD", 600), "t6": ("t", "TMP", 600), "p": ("tp", "APCP", None)}


# ---------- reading ----------
def path(model, run, h):
    """(the file, its list of records) of one forecast hour."""
    if model == "ecmwf":
        f = f"{run:%Y%m%d}/{run:%H}z/ifs/0p25/oper/{run:%Y%m%d%H}0000-{h}h-oper-fc"
        return f + ".grib2", f + ".index"
    f = f"gfs.{run:%Y%m%d}/{run:%H}/atmos/gfs.t{run:%H}z.pgrb2.0p50.f{h:03d}"
    return f, f + ".idx"


def records(model, text, h):
    """{field: (first byte, last byte)}; water is the total since the run began."""
    if model == "ecmwf":
        names = {(e, lev and str(lev)): k for k, (e, _, lev) in FIELDS.items()}
        out = {names.get((x["param"], x.get("levelist"))): (x["_offset"], x["_offset"] + x["_length"] - 1) for x in map(json.loads, text.splitlines())}
    else:
        since = {f"0-{h} hour acc fcst", f"0-{h // 24} day acc fcst" if h % 24 == 0 else None}
        names = {(v, f"{lev} mb"): k for k, (_, v, lev) in FIELDS.items() if lev}
        out = {"p" if r["var"] == "APCP" and r["level"] == "surface" and r["ftime"] in since else names.get((r["var"], r["level"])): (r["offset"], r["end"]) for r in baf.parse_idx(text)}
    out.pop(None, None)
    if missing := set(FIELDS) - set(out):
        raise RuntimeError(f"hour {h} has no {sorted(missing)}")
    return out


def west(msg):
    """One GRIB message over the West, half a degree apart, north to south and west to east."""
    import numpy as np
    import pygrib
    g = pygrib.fromstring(msg)
    d = g["iDirectionIncrementInDegrees"]
    i = np.rint((g["latitudeOfFirstGridPointInDegrees"] - np.arange(NORTH, SOUTH - .1, -STEP)) / d).astype(int)
    j = np.rint(((np.arange(WEST, EAST + .1, STEP) - g["longitudeOfFirstGridPointInDegrees"]) % 360) / d).astype(int)
    return g.values[np.ix_(i, j)]


def opener(req):
    """One download. The step has 3 minutes for both models, and an hour later there is another, so it doesn't wait long. A reply that is cut off counts as a failed try, like any other."""
    try:
        return urllib.request.urlopen(req, timeout=20).read()
    except http.client.HTTPException as e:
        raise ConnectionError(f"{type(e).__name__}: {e}") from None


def read(model, run, client=None, value=west):
    """{hour: {field: grid}} of one run, whole, or None if it is not all up yet."""
    client = client or baf.Client(threads=16, retries=2, base=MODELS[model][1], opener=opener)
    try:
        client.get(path(model, run, max(HOURS))[1])
        at = dict(zip(HOURS, client.pool.map(lambda h: records(model, client.get(path(model, run, h)[1]).decode(), h), HOURS)))
        jobs = [(h, k, *b) for h, r in at.items() for k, b in r.items()]
        raw = list(client.pool.map(lambda j: client.get(path(model, run, j[0])[0], j[2], j[3]), jobs))
    except baf.NotFound:
        return None
    out = {h: {} for h in HOURS}
    for (h, k, *_), m in zip(jobs, raw):
        out[h][k] = value(m) * ({"ecmwf": 1000}.get(model, 1) if k == "p" else 1)          # mm
    return out


# ---------- what the maps show ----------
def grid():
    import numpy as np
    return np.arange(NORTH, SOUTH - .1, -STEP), np.arange(WEST, EAST + .1, STEP)


def at(v, la, lo):
    """The four points round a place, weighted by distance."""
    y, x = (NORTH - la) / STEP, (lo - WEST) / STEP
    i, j = int(y), int(x)
    a, b = y - i, x - j
    return float((1 - a) * ((1 - b) * v[i, j] + b * v[i, j + 1]) + a * ((1 - b) * v[i + 1, j] + b * v[i + 1, j + 1]))


def trough(z, la, lo):
    """Miles to the nearest trough, west below zero, or None."""
    import numpy as np
    lat, lon = grid()
    line = z[abs(lat - la) <= 2.5].mean(0)
    n, found = round(15 / STEP), []
    for i in range(n // 3, len(line) - n // 3):
        a, b = line[max(0, i - n):i], line[i + 1:i + 1 + n]
        if line[i] <= a[-6:].min() and line[i] < b[:6].min() and min(a.max(), b.max()) - line[i] >= 45:
            found.append((lon[i] - lo) * MILES * math.cos(math.radians(la)))
    found = [m for m in found if -1800 <= m <= 500]
    return round(float(min(found, key=abs))) if found else None


def low(z, la, lo):
    """[miles, bearing it lies on, latitude, longitude, height in m] of the nearest closed low within 1,000 miles, or None."""
    lat, lon = grid()
    n, found = round(4 / STEP), []
    for i in range(n, len(lat) - n):
        for j in range(n, len(lon) - n):
            box = z[i - n:i + n + 1, j - n:j + n + 1]
            if z[i, j] == box.min() and min(box[0].min(), box[-1].min(), box[:, 0].min(), box[:, -1].min()) >= z[i, j] + 15:
                y, x = (lat[i] - la) * MILES, (lon[j] - lo) * MILES * math.cos(math.radians((lat[i] + la) / 2))
                found.append([round(math.hypot(x, y)), round(math.degrees(math.atan2(x, y))) % 360, float(lat[i]), float(lon[j]), round(float(z[i, j]))])
    found = [f for f in found if f[0] <= 1000]
    return min(found) if found else None


def jet(u, v, la, lo):
    """[knots, miles from the place, south below zero]."""
    lat, lon = grid()
    kt = (KT * (u ** 2 + v ** 2) ** .5)[:, abs(lon - lo) <= 2.5].mean(1)
    kt[abs(lat - la) > 16] = 0
    peaks = [i for i in range(1, len(kt) - 1) if kt[i] >= max(kt[i - 1], kt[i + 1], .85 * kt.max(), min(WEAK, kt.max()))]
    i = min(peaks or [int(kt.argmax())], key=lambda i: abs(lat[i] - la))
    return [round(float(kt[i])), round(float((lat[i] - la) * MILES))]


def reduce(x):
    """{place: [one row every 12 hours]} of one run."""
    out = {}
    for c, (_, la, lo, level) in PLACES.items():
        rows, before = [], 0.
        for h in HOURS:
            f, k = x[h], str(level)[0]
            u, v, total = at(f["u" + k], la, lo), at(f["v" + k], la, lo), at(f["p"], la, lo)
            wet, high = at(f["r7"], la, lo) >= 85, at(f["r5"], la, lo) >= 70
            rows.append({"h": h, "trough": trough(f["z5"], la, lo), "low": low(f["z5"], la, lo), "jet": jet(f["u2"], f["v2"], la, lo), "dir": round(math.degrees(math.atan2(-u, -v))) % 360,
                         "kt": round(KT * math.hypot(u, v)), "c": round(at(f["t" + k], la, lo) - 273.15, 1), "moist": "deep" if wet and high else "low" if wet else "dry", "in": round(max(0., total - before) / 25.4, 2)})
            before = total
        out[c] = rows
    return out


# ---------- the page ----------
def compass(d):
    return ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")[round(d / 22.5) % 16]


def ten(m):
    return f"{round(abs(m) / 10) * 10:,} mi"


def cells(r):
    side = lambda m, a, b: "overhead" if abs(m) < 100 else f"{ten(m)} {a if m < 0 else b}"          # noqa: E731
    return ["none" if r["trough"] is None else side(r["trough"], "W", "E"), "none" if r["low"] is None else f"{ten(r['low'][0])} {compass(r['low'][1])}",
            "weak" if r["jet"][0] < WEAK else f"{side(r['jet'][1], 'S', 'N')}, {r['jet'][0]} kt", f"{compass(r['dir'])} {r['kt']} kt", f"{round(r['c'])} C", r["moist"], f"{r['in']:.2f}\""]


def when(run, h):
    t = (run + dt.timedelta(hours=h)).astimezone(ZoneInfo("America/Denver"))
    return f"{t:%a %-m/%-d} {t:%-I %p}".replace("AM", "am").replace("PM", "pm")


def apart(a, b, miles):
    """How row a differs from row b, in words, or '': the trough or the low `miles` or more away, a low near only one, 4 C or more warmer or colder, 0.2" of water or more and twice the other's."""
    out, p, q = [], a["low"], b["low"]
    if None not in (a["trough"], b["trough"]) and miles <= abs(a["trough"] - b["trough"]) <= OTHER:
        out.append(f"trough {ten(a['trough'] - b['trough'])} farther {'west' if a['trough'] < b['trough'] else 'east'}")
    if p and q:
        y, x = (p[2] - q[2]) * MILES, (p[3] - q[3]) * MILES * math.cos(math.radians((p[2] + q[2]) / 2))
        if miles <= math.hypot(x, y) <= OTHER:
            out.append(f"low {ten(math.hypot(x, y))} farther {compass(math.degrees(math.atan2(x, y)) % 360)}")
    elif (p or q) and (p or q)[0] <= NEAR:
        out.append("a closed low" if p else "no closed low")
    if abs(a["c"] - b["c"]) >= COLDER:
        out.append(f"{abs(a['c'] - b['c']):.0f} C {'warmer' if a['c'] > b['c'] else 'colder'}")
    if max(a["in"], b["in"]) >= WET and max(a["in"], b["in"]) >= 2 * min(a["in"], b["in"]):
        out.append(f"much {'wetter' if a['in'] > b['in'] else 'drier'}")
    return ", ".join(out)


def differ(a, b, miles, now):
    """Every time ahead, from 12 hours before it snows in either of a and b ({time: row}) to the end of it, at which they differ."""
    wet = {t for x in (a, b) for t, r in x.items() if r["in"] >= SNOWS}
    ask = sorted(t for t in set(a) & set(b) if t > now and (t in wet or t + dt.timedelta(hours=12) in wet))
    return "; ".join(f"{when(t, 0)}, {w}" for t in ask if (w := apart(a[t], b[t], miles)))


def page(got, old, now):
    """got: {model: (run, rows)} the newest of each; old: the same a day earlier, where there is one."""
    L = ["# The weather setup (generated)", ""]
    if not got:
        return "\n".join(L + ["MISSING: no run of either model could be read.", ""])
    L += ["Runs: " + "; ".join(f"{MODELS[m][0]} {r:%Hz %-m/%-d}" + (" **OLD**" if now - r > dt.timedelta(hours=FRESH_H) else "") for m, (r, _) in got.items()) + ("" if len(got) == 2 else "; the other model is MISSING") + ". One run of each: a story, not odds (`trend.md` has the odds).", "",
          "For words only. In 21 past winters the jet, the moist wind and the stability didn't say which storms beat our number, so nothing here moves inches, a row or a call. Use: `pipeline/SCAN.md`, \"The setup\". What each column is: `pipeline/setup_table.py`.", ""]
    for c, (name, _, _, level) in PLACES.items():
        L += [f"## {name}", "", "| When (MT) | Trough | Closed low | Jet | Wind | Cold | Moisture | Water, 12 h before |", "|---|---|---|---|---|---|---|---|"]
        by = {m: {r + dt.timedelta(hours=x["h"]): x for x in rows[c]} for m, (r, rows) in got.items()}
        for t in sorted(t for t in set().union(*by.values()) if t > now - dt.timedelta(hours=6)):
            has = [m for m in by if t in by[m]]
            each = [cells(by[m][t]) for m in has]
            L.append(f"| {when(t, 0)}{'' if len(has) == len(MODELS) else ', ' + MODELS[has[0]][0] + ' only'} | " + " | ".join(" / ".join(v) if len(set(v)) > 1 else v[0] for v in zip(*each)) + " |")
        L += ["", f"Wind and cold at {level} mb; {' / '.join(MODELS[m][0] for m in got)} where they differ."]
        if len(by) == 2:
            a, b = by.values()
            L += ["", "**Where the two part** (the European against the American): " + (differ(a, b, APART, now) or "no large gap in the trough, a low, the cold or the water while it snows") + "."]
        for m, (r, _) in got.items():
            if m in old:
                q = {old[m][0] + dt.timedelta(hours=x["h"]): x for x in old[m][1][c]}
                L += ["", f"**What moved in the {MODELS[m][0]}** since {old[m][0]:%Hz %-m/%-d}: " + (differ(by[m], q, MOVED, now) or "nothing by much in the trough, a low, the cold or the water while it snows") + "."]
        L.append("")
    return "\n".join(L)


# ---------- the job ----------
def load(folder):
    return {dt.datetime.strptime(f.stem, "%Y%m%d%H").replace(tzinfo=dt.timezone.utc): f for f in folder.glob("*.json")}


def run(flow, now, reader=read):
    """Store each model's newest run if it isn't yet, and the one a day before it; write the page (fetch_flow.py clears latest/, so on every check)."""
    newest = now.replace(hour=now.hour // 12 * 12, minute=0, second=0, microsecond=0)

    def write():
        got, old = {}, {}
        for m in MODELS:
            have = load(flow / f"runs/setup_{m}")
            for r in [r for r in have if now - r > dt.timedelta(days=KEEP_DAYS)]:
                have.pop(r).unlink()
            if have:
                r = max(have)
                got[m] = r, json.loads(have[r].read_text())["places"]
                if (q := r - dt.timedelta(days=1)) in have:
                    old[m] = q, json.loads(have[q].read_text())["places"]
        (flow / "latest").mkdir(exist_ok=True)
        (flow / "latest/setup.md").write_text(page(got, old, now))
        return got

    def get(m, r, folder):
        """Whether the run is in hand: True, or None if it isn't up yet, or False if reading it failed."""
        if r in load(folder):
            return True
        try:
            x = reader(m, r)
            if x is None:
                return None
            text = json.dumps({"run": f"{r:%Y%m%d%H}", "model": m, "places": reduce(x)}, separators=(",", ":"), allow_nan=False)
        except Exception as e:                          # noqa: BLE001  the archive is someone else's: say so, try again next check
            print(f"::warning::setup_table: {m} {r:%Y%m%d%H}: {type(e).__name__}: {e}"[:300])
            return False
        folder.mkdir(parents=True, exist_ok=True)
        tmp = folder / f"{r:%Y%m%d%H}.tmp"          # renamed when whole: a cut-off write must not pass for a stored run
        tmp.write_text(text)
        tmp.replace(folder / f"{r:%Y%m%d%H}.json")
        return True
    write()          # if the step runs out of time below, the page from the runs in hand is there
    for m in MODELS:
        folder = flow / f"runs/setup_{m}"
        for r in (newest - k * dt.timedelta(hours=12) for k in range(3)):
            if (ok := get(m, r, folder)) is None:
                continue
            if ok:
                get(m, r - dt.timedelta(days=1), folder)          # what moved in a day needs it: read only when a check was missed, or on the first day
            break                                       # after a failure not an older run in its place: the time is for the other model and the page
    return write()


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "run":
        sys.exit(__doc__)
    done = run(pathlib.Path(sys.argv[2]), dt.datetime.now(dt.timezone.utc))
    print("setup_table: " + (", ".join(f"{m} {r:%Y%m%d%H}" for m, (r, _) in done.items()) or "no run read"))
