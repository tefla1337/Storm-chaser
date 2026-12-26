#!/usr/bin/env python3
"""Does the Total snow map's European single run read low at four Colorado resorts? Rules, labels and limits: research/PLAN.md section 33.

Usage (DATA: a folder for the pull, kept on branch research-data as single-run-snow/; REPORTS: the private resort file, read where it is and never copied):
    single_run_snow.py pull    DATA                      the runs' snow water and the snow ratio at the resorts; run it again to fill what is missing
    single_run_snow.py check   DATA                      five of this fall's runs against the map's own code -> check.md; no report is read
    single_run_snow.py counts  DATA REPORTS              which mornings have a report, never how much
    single_run_snow.py power   DATA [--tries N]          the labels on the real runs with invented reports
    single_run_snow.py score   DATA REPORTS --reviewed   the reading -> results.md; refuses without the flag

Needs numpy; `check` needs pygrib and omfiles too. Not used by any scheduled run. No daily report leaves this script, only totals over a winter.

Definitions (section 33):
  Morning k  the 24 h to 12Z (5 am MST), k days after a 00z run's date: its hours 24k - 12 to 24k + 12.
  The map's number   snow water at the resort's point, every 6 h, times Utah's ratio at the stake's height (app_maps.py `total`).
  R          reported inches over the map's inches, both only on mornings with a report. Whole season: every run, mornings 1 to 5.
  Storm R    the same over the runs whose own mornings 1 to 5 come to STORM_IN+.
"""
import argparse
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import app_maps as am  # noqa: E402

RUNS = "https://single-runs-api.open-meteo.com/v1/forecast"
PAST = "https://historical-forecast-api.open-meteo.com/v1/forecast"      # its upper air is the first hours of each run, end to end
SITES = {"CO070": "Copper Mountain", "SCEC2": "Arapahoe Basin", "CABTP": "Winter Park", "STORM": "Steamboat"}
WINTERS, FALL = (2024, 2025), 2026
FIRST, LAST = (11, 14), (4, 15)          # the first and last report morning
END, MORNINGS, STEP = 252, 10, 6
WORKERS = 4
LEAST = 0.04                             # the model's own points that carry less of the map's number than this are left out
STORM_IN, SHORT = 3.0, 1.10
MIN_REPORTS, MIN_STORM_BLOCKS = 60, 6
BLOCK_DAYS, DRAWS, SEED = 10, 10_000, 20261227
CHECK_RUNS, CHECK_GAP, CHECK_OFF = 5, 5, 0.10
LATE = {"CO070": 0.95, "SCEC2": 0.93, "CABTP": 0.91, "STORM": 0.88}      # check.md: our inches over the map's past hour 132, where its forecast air is colder than ours
DAY = dt.timedelta(days=1)


# ---------- the pull ----------
def ask(url, q):
    for wait in (5, 61, 61, 300, 900, None):
        try:
            with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(q, safe=",:"), timeout=90) as r:
                j = json.load(r)
                return j if isinstance(j, list) else [j]
        except urllib.error.HTTPError as e:
            said = e.read()
            if e.code == 400 and b"not available" in said:
                return None
            if wait is None or e.code == 400:
                raise RuntimeError(f"{e.code}: {said[:200]}") from None
        except (OSError, ValueError):
            if wait is None:
                raise
        time.sleep(wait)


def points(code):
    """[(lat, lon, weight)]: the model's own points behind the map's number at a resort. The map goes from them to 0.1 degree cells and from four cells to the resort."""
    lat, count, first = am.native_rows()
    x, y = am.spot(am.SITES[code], am.FINE)
    i, j = int(x), int(y)
    lo, _, ids, ws = am.native_cells(*(am.FINE[k] for k in ("w", "e", "s", "n", "step")))
    part = collections.Counter()
    for jj, wy in ((j, 1 - (y - j)), (j + 1, y - j)):
        for ii, wx in ((i, 1 - (x - i)), (i + 1, x - i)):
            for k in range(4):
                part[int(ids[k, jj, ii]) + lo] += float(wy * wx * ws[k, jj, ii])
    kept = {g: w for g, w in part.items() if w >= LEAST}
    out = []
    for g, w in sorted(kept.items(), key=lambda t: -t[1]):
        r = int(np.searchsorted(first, g, side="right")) - 1
        out.append((float(lat[r]), float((g - first[r]) / count[r] * 360 - 360), w / sum(kept.values())))
    return out


def days(season):
    """The 00z runs of a season: every one with a morning 1 to MORNINGS inside it."""
    d, last = dt.date(season, *FIRST) - DAY, dt.date(season + 1, *LAST) - DAY
    if season == FALL:
        last = dt.date(2026, 12, 14)      # the private file ends with the report of Dec 15
    while d <= last:
        yield d
        d += DAY


def pull_water(out):
    path, rows = out / "water.csv.gz", read_water(out)
    pts = {c: points(c) for c in SITES}
    flat = [(c, *p) for c, v in pts.items() for p in v]
    todo = [d for s in (*WINTERS, FALL) for d in days(s) if (d, "CO070") not in rows]
    def one(d):
        return ask(RUNS, {"latitude": ",".join(f"{p[1]:.5f}" for p in flat), "longitude": ",".join(f"{p[2]:.5f}" for p in flat), "hourly": "snowfall_water_equivalent",
                          "models": "ecmwf_ifs", "cell_selection": "nearest", "precipitation_unit": "mm", "timezone": "GMT", "run": f"{d}T00:00", "forecast_days": END // 24 + 1})
    with cf.ThreadPoolExecutor(WORKERS) as ex:
        answers = ex.map(one, todo)
        for n, (d, got) in enumerate(zip(todo, answers), 1):
            if got is None:
                print("no run", d, flush=True)
                continue
            if len(got) != len(flat):
                raise ValueError(f"{d}: {len(got)} places, wanted {len(flat)}")
            sums = {c: np.zeros(END // STEP) for c in SITES}
            for (c, la, lo, w), a in zip(flat, got):
                if abs(a["latitude"] - la) > 0.01 or abs(a["longitude"] - lo) > 0.01 or a["hourly_units"]["snowfall_water_equivalent"] != "mm" or a["utc_offset_seconds"] != 0:
                    raise ValueError(f"{d}: another point, unit or clock at {c}: {a['latitude']}, {a['longitude']}")
                h = dict(zip(a["hourly"]["time"], a["hourly"]["snowfall_water_equivalent"]))
                t0 = dt.datetime.combine(d, dt.time())
                v = [h.get((t0 + dt.timedelta(hours=k)).strftime("%Y-%m-%dT%H:%M")) for k in range(1, END + 1)]
                sums[c] += w * np.array([np.nan if x is None else x for x in v], float).reshape(-1, STEP).sum(1) / 25.4
            rows.update({(d, c): v for c, v in sums.items()})
            if n % 20 == 0 or n == len(todo):
                save(path, [[d, c, *(f"{x:.4f}" for x in v)] for (d, c), v in sorted(rows.items())])
                print("water", n, "of", len(todo), flush=True)


def pull_ratio(out):
    """Both snow ratios at each resort's stake every 6 h, by the map's own code from the four 0.25 degree points around it."""
    rows, box = [], am.TRACK
    names = {"t": "temperature_{}hPa", "wind": "wind_speed_{}hPa", "z": "geopotential_height_{}hPa"}
    for s in (*WINTERS, FALL):
        a, b = dt.date(s, *FIRST) - DAY, (dt.date(s + 1, *LAST) if s != FALL else dt.date(2026, 12, 25))
        for c in SITES:
            x, y = am.spot(am.SITES[c], box)
            i, j = int(x), int(y)
            corners = [(box["n"] - (j + q) * box["step"], box["w"] + (i + p) * box["step"]) for q in (0, 1) for p in (0, 1)]
            got = ask(PAST, {"latitude": ",".join(str(p[0]) for p in corners), "longitude": ",".join(str(p[1]) for p in corners), "models": "ecmwf_ifs025", "cell_selection": "nearest",
                             "hourly": ",".join(n.format(lv) for n in names.values() for lv in am.LEVELS), "wind_speed_unit": "ms", "timezone": "GMT", "start_date": a, "end_date": b})
            if [(g["latitude"], g["longitude"]) for g in got] != corners:
                raise ValueError(f"{c}: other points than asked for")
            f = {k: np.array([[g["hourly"][n.format(lv)] for lv in am.LEVELS] for g in got], dtype=float)[:, :, ::STEP] for k, n in names.items()}      # [corner, level, time]
            when = got[0]["hourly"]["time"][::STEP]
            w = np.array([(1 - (y - j)) * (1 - (x - i)), (1 - (y - j)) * (x - i), (y - j) * (1 - (x - i)), (y - j) * (x - i)])
            t, wind, z = (np.tensordot(w, f[k], 1) for k in names)
            utah, kuchera = am.ratios(t + 273.15, wind, z, np.full(len(when), am.STAKE[c] * .3048))
            rows += [[c, k, f"{u:.2f}", f"{q:.2f}"] for k, u, q in zip(when, utah, kuchera)]
            print("ratio", s, c, len(when), "blank", int(np.isnan(utah).sum()), flush=True)
    save(out / "ratio.csv.gz", rows)


def save(path, rows):
    part = path.with_suffix(".part")
    with gzip.open(part, "wt", newline="") as f:
        csv.writer(f).writerows(rows)
    part.replace(path)


def read_water(data):
    f = data / "water.csv.gz"
    if not f.exists():
        return {}
    with gzip.open(f, "rt") as h:
        return {(dt.date.fromisoformat(r[0]), r[1]): np.array(r[2:], float) for r in csv.reader(h)}


def read_ratio(data):
    """{(resort, time): (Utah, Kuchera)}"""
    with gzip.open(data / "ratio.csv.gz", "rt") as h:
        return {(r[0], dt.datetime.fromisoformat(r[1])): (float(r[2]), float(r[3])) for r in csv.reader(h)}


# ---------- the map's number ----------
def steps(water, ratio, code, run):
    """[[Utah snow, Kuchera snow, water], ...] of each 6 h step of a run, inches: the step's water times the average of the ratios at its two ends (app_maps.add_up)."""
    t0 = dt.datetime.combine(run, dt.time())
    r = np.array([ratio.get((code, t0 + dt.timedelta(hours=STEP * k)), (np.nan, np.nan)) for k in range(END // STEP + 1)])
    w = water[run, code]
    return np.column_stack([w[:, None] * (r[:-1] + r[1:]) / 2, w])


def mornings(water, ratio, code, season):
    """(runs, [run, morning, kind]) with the snow of each 24 h to 12Z; nan past the season's last morning."""
    runs = [d for d in days(season) if (d, code) in water]
    out = np.full((len(runs), MORNINGS, 3), np.nan)
    for i, d in enumerate(runs):
        s = steps(water, ratio, code, d)
        for k in range(1, MORNINGS + 1):
            if d + k * DAY <= last_report(season):
                out[i, k - 1] = s[(24 * k - 12) // STEP:(24 * k + 12) // STEP].sum(0)
    return runs, out


def last_report(season):
    return dt.date(2026, 12, 15) if season == FALL else dt.date(season + 1, *LAST)


def reports(path, code, runs):
    """[run, morning]: the resort's own number that morning, nan where it gave none or the page marks it estimated."""
    import replay
    got = replay.read_resort([path])
    v = [[got.get((SITES[code], d + k * DAY)) for k in range(1, MORNINGS + 1)] for d in runs]
    return np.array([[np.nan if x is None else x for x in r] for r in v], float)


def paired(run, rep):
    """Both sides blank wherever either is."""
    off = np.isnan(run) | np.isnan(rep)
    return np.where(off, 0, run), np.where(off, 0, rep), ~off


# ---------- the score ----------
def storms(run):
    """The runs whose own mornings 1 to 5 come to STORM_IN+, from the run alone: before any morning is blanked for want of a report."""
    return np.nansum(run[:, :5], 1) >= STORM_IN


def ratio_of(run, rep, pick, weight=None):
    """Reported over the map's, over the picked runs. weight: [draw, run]."""
    a, b = (run[:, :5].sum(1) * pick), (rep[:, :5].sum(1) * pick)
    return b.sum() / a.sum() if weight is None else (weight @ b) / np.maximum(weight @ a, 1e-9)


def draws(runs, n, rng):
    """[draw, run]: how often each run is in a draw of whole BLOCK_DAYS blocks of issue dates."""
    block = np.array([(d - runs[0]).days // BLOCK_DAYS for d in runs])
    k = block.max() + 1
    return np.stack([np.bincount(row, minlength=k) for row in rng.integers(0, k, (n, k))])[:, block].astype(float)


def read(sides, late=1, n=DRAWS, seed=SEED):
    """One resort's reading. sides: {winter: (runs, map inches [run, morning], reports [run, morning], storm runs)}, both amounts already paired."""
    rng = np.random.default_rng(seed)
    o = {"all": {}, "storm": {}, "miss": {}, "square": {}, "far": {}}
    logs = {"all": 0, "storm": 0}
    for s, (runs, run, rep, storm) in sides.items():
        w = draws(runs, n, rng)
        for name, pick in (("all", np.ones(len(runs), bool)), ("storm", storm)):
            o[name][s] = ratio_of(run, rep, pick)
            logs[name] = logs[name] + np.log(np.maximum(ratio_of(run, rep, pick, w), 1e-3)) / 2
    a, b = sides
    for name in ("all", "storm"):
        o[name]["both"] = float(np.sqrt(o[name][a] * o[name][b]))
        o[name]["range"] = tuple(np.exp(np.percentile(logs[name], (2.5, 97.5))))
    for s, other in ((a, b), (b, a)):
        _, run, rep, k = sides[s]
        x, y = run[:, :5].sum(1), rep[:, :5].sum(1)
        o["miss"][s] = tuple(float(np.abs(f * x - y)[k].mean()) for f in (1, o["storm"][other]))
        o["square"][s] = tuple(float(((f * x - y)[k] ** 2).mean()) for f in (1, o["storm"][other]))
        o["far"][s] = float(run[:, 5:].sum() / late), float(rep[:, 5:].sum())
    o["label"] = label(o, (a, b))
    o["factor"] = round(o["storm"]["both"] * 20) / 20
    o["helps"] = bool(sum(o["square"][s][1] for s in (a, b)) < sum(o["square"][s][0] for s in (a, b)))
    o["far_ok"] = all(abs(o["factor"] * x - y) < abs(x - y) for x, y in o["far"].values())
    return o


def label(o, winters):
    """Low, high or neither: `up` turns both ways of reading into one, so that the two labels mirror each other."""
    for name, up in (("Reads low", 1), ("Reads high", -1)):
        each = {k: [o[k][s] ** up for s in winters] for k in ("all", "storm")}
        ends = [min(e ** up for e in o[k]["range"]) for k in ("all", "storm")]
        if min(each["all"]) >= SHORT and min(each["storm"]) > 1 and o["storm"]["both"] ** up >= SHORT and min(ends) > 1:
            return name
    return "Not decided"


def date_check(run, rep, runs):
    """Correlation of the map's morning 1 with the report a day early, on the day and a day late."""
    by = {d + DAY: (x, y, ok) for d, x, y, ok in zip(runs, run[:, 0], rep[:, 0], ~np.isnan(run[:, 0]) & ~np.isnan(rep[:, 0]))}
    out = []
    for off in (-1, 0, 1):
        p = [(by[d][0], by[d + off * DAY][1]) for d in by if d + off * DAY in by and not np.isnan(by[d][0]) and by[d + off * DAY][2]]
        out.append(float(np.corrcoef(np.array(p).T)[0, 1]))
    return out


def side(runs, run, rep):
    """What read() takes of one winter. A storm run with no report at all in its first five mornings has nothing to miss, so it is out."""
    x, y, ok = paired(run, rep)
    return runs, x, y, storms(run) & ok[:, :5].any(1)


def gate(run, rep, runs):
    """Why a winter can't be read, or None."""
    if np.argmax(date_check(run, rep, runs)) != 1:
        return "Dates do not match"
    have = {d + (k + 1) * DAY for i, d in enumerate(runs) for k in range(5) if not np.isnan(rep[i, k]) and not np.isnan(run[i, k])}
    blocks = {(d - runs[0]).days // BLOCK_DAYS for d, i in zip(runs, storms(run)) if i}
    return "Too thin" if len(have) < MIN_REPORTS or len(blocks) < MIN_STORM_BLOCKS else None


# ---------- commands ----------
def check(data):
    import tempfile
    water, ratio, fall = read_water(data), read_ratio(data), [d for d in days(FALL)]
    wet = {d: sum(steps(water, ratio, c, d)[:132 // STEP, 2].sum() for c in SITES) for d in fall if all((d, c) in water for c in SITES)}
    pick = []
    for d in sorted(wet, key=wet.get, reverse=True):
        if all(abs((d - p).days) >= CHECK_GAP for p in pick) and len(pick) < CHECK_RUNS and dt.datetime.combine(d, dt.time()) + dt.timedelta(hours=END) <= dt.datetime(2026, 12, 25):
            pick.append(d)
    L = ["# Our past numbers against the map's own code", "", "The five wettest 00z runs of this fall by the run itself, 5+ days apart, built again with `app_maps.total`. Inches at Utah's ratio, hours 12 to 132 "
         "and 132 to 252; no report was read. Rules: research/PLAN.md section 33.", "", "| Run | Resort | Snow, ours / map | Water, ours / map | Later: snow | Water |", "|---|---|---|---|---|---|"]
    sums = collections.defaultdict(lambda: np.zeros(8))
    for d in sorted(pick):
        with tempfile.TemporaryDirectory() as t:
            am.total(pathlib.Path(t), dt.datetime.now(dt.timezone.utc), True, dt.datetime.combine(d, dt.time(), dt.timezone.utc))
            j = json.loads((pathlib.Path(t) / "total.json").read_text())
        at = {f["h"]: i for i, f in enumerate(j["frames"])}
        for c in SITES:
            s, m = steps(water, ratio, c, d), j["sites"][c]
            v = []
            for lo, hi in ((12, 132), (132, 252)):
                for k in (0, 2):
                    v += [s[lo // STEP:hi // STEP, k].sum(), m[at[hi]][k] - m[at[lo]][k]]
            sums[c] += v
            L.append(f"| {d} | {SITES[c]} | {v[0]:.1f} / {v[1]:.1f} | {v[2]:.2f} / {v[3]:.2f} | {v[4]:.1f} / {v[5]:.1f} | {v[6]:.2f} / {v[7]:.2f} |")
    good = True
    for c, v in sums.items():
        off = v[0] / v[1]
        good &= abs(off - 1) <= CHECK_OFF
        L.append(f"| **All five** | {SITES[c]} | {v[0]:.1f} / {v[1]:.1f} ({off:.2f}) | {v[2]:.2f} / {v[3]:.2f} | {v[4]:.1f} / {v[5]:.1f} ({v[4] / v[5]:.2f}) | {v[6]:.2f} / {v[7]:.2f} |")
    L += ["", f"Every resort's five runs together within {CHECK_OFF:.0%} to hour 132: {'yes' if good else '**no**'}."]
    (data / "check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def load(data, path, seasons):
    water, ratio = read_water(data), read_ratio(data)
    out = {}
    for c in SITES:
        for s in seasons:
            runs, m = mornings(water, ratio, c, s)
            out[c, s] = runs, m, None if path is None else reports(path, c, runs)
    return out


def counts(data, path):
    print("| Resort | Winter | Runs | Mornings with a report | Without | Share without, by the map's own next-morning snow: under 1\" / 1 to 3\" / 3\"+ | Storm runs | Their 10-day blocks | Blank model mornings |\n|---|---|---|---|---|---|---|---|---|")
    for (c, s), (runs, m, rep) in load(data, path, (*WINTERS, FALL)).items():
        there = [(m[i, 0, 0], np.isnan(rep[i, 0])) for i, d in enumerate(runs) if d + DAY <= last_report(s)]
        x, gone = np.array([a for a, _ in there]), np.array([b for _, b in there])
        share = " / ".join(f"{gone[k].mean():.0%} of {k.sum()}" if k.any() else "-" for k in (x < 1, (x >= 1) & (x < 3), x >= 3))
        k = storms(m[:, :, 0])
        blank = sum(np.isnan(m[i, n, 0]) and d + (n + 1) * DAY <= last_report(s) for i, d in enumerate(runs) for n in range(MORNINGS))
        print(f"| {SITES[c]} | {s}-{(s + 1) % 100} | {len(runs)} | {(~gone).sum()} | {gone.sum()} | {share} | {k.sum()} | {len({(d - runs[0]).days // BLOCK_DAYS for d, i in zip(runs, k) if i})} | {blank} |")


def invent(runs, m, true, rng, gone=0.3):
    """Reports with a known R: each day's snow by the run a day before, a storm's luck and a day's luck, a tenth of the snow unforecast, `gone` of the mornings unreported in stretches."""
    lead = {d + DAY: m[i, 0, 0] for i, d in enumerate(runs) if not np.isnan(m[i, 0, 0])}
    n = (max(lead) - min(lead)).days + 1
    x = np.array([lead.get(min(lead) + i * DAY, 0) for i in range(n)])
    storm, day = np.repeat(rng.normal(0, 0.45, n // 4 + 1), 4)[:n], rng.normal(0, 0.6, n)
    y = x * np.exp(storm + day - (0.45 ** 2 + 0.6 ** 2) / 2)
    y = 0.9 * y + 0.1 * x.sum() * rng.dirichlet(np.full(n, 0.2))
    y = np.round(true * y)
    off = np.repeat(rng.random(n // 3 + 1) < gone, 3)[:n]
    y[off] = np.nan
    return np.array([[y[(d + k * DAY - min(lead)).days] if 0 <= (d + k * DAY - min(lead)).days < n else np.nan for k in range(1, MORNINGS + 1)] for d in runs])


def power(data, tries, pairs=tuple((x, x) for x in (0.8, 1.0, 1.1, 1.25, 1.5, 1.8)) + ((1.6, 1.0),)):
    got = load(data, None, WINTERS)
    rng = np.random.default_rng(SEED)
    print("Of 100 tries, by the true R: how often each label comes out, how often a low reading also passes the line for whether it helps, and the middle factor given.\n")
    print("| Resort | True R | Reads low | and the factor helps | Reads high | Not decided | Factor given, middle and 8 in 10 |\n|---|---|---|---|---|---|---|")
    for c in SITES:
        for true in pairs:
            n, helps, fac = collections.Counter(), 0, []
            for t in range(tries):
                sides = {}
                for s, r in zip(WINTERS, true):
                    runs, m, _ = got[c, s]
                    sides[s] = side(runs, m[:, :, 0], invent(runs, m, r, rng))
                o = read(sides, 1, 400, t)
                n[o["label"]] += 1
                if o["label"] == "Reads low":
                    helps += o["helps"]
                    if o["helps"]:
                        fac.append(o["factor"])
            f = f"{np.median(fac):.2f}, {np.percentile(fac, 10):.2f} to {np.percentile(fac, 90):.2f}" if fac else ""
            print(f"| {SITES[c]} | {' then '.join(map(str, dict.fromkeys(true)))} | " + " | ".join(f"{100 * v / tries:.0f}" for v in (n["Reads low"], helps, n["Reads high"], n["Not decided"])) + f" | {f} |", flush=True)


def score(data, path):
    got = load(data, path, (*WINTERS, FALL))
    yr = lambda s: f"{s}-{(s + 1) % 100}"  # noqa: E731
    L = ["# The European single run's snow at four Colorado resorts, against what they reported", "", "Rules: `research/PLAN.md` section 33. Script: `research/single_run_snow.py`. R is reported inches over the Total snow map's inches; "
         "over 1, the map reads low. Totals only; no daily report is here.", "", "## Dates", "", "Correlation of the map's next-morning snow with the report a day early / on the day / a day late.", "", "| Resort | " + " | ".join(map(yr, WINTERS)) + " | |", "|---|---|---|---|"]
    stop = {}
    for c in SITES:
        r = [date_check(got[c, s][1][:, :, 0], got[c, s][2], got[c, s][0]) for s in WINTERS]
        stop[c] = next((g for g in (gate(got[c, s][1][:, :, 0], got[c, s][2], got[c, s][0]) for s in WINTERS) if g), None)
        L.append(f"| {SITES[c]} | " + " | ".join(" / ".join(f"{v:.2f}" for v in x) for x in r) + f" | {stop[c] or 'reads'} |")
    L += ["", "## The reading (Utah's ratio, mornings 1 to 5)", "", f"| Resort | Label | Storm R: {yr(WINTERS[0])} / {yr(WINTERS[1])} | Both, 95% range | Whole-season R: each, both (range) | Factor | With the other winter's factor, on {STORM_IN:.0f}\"+ runs: squared miss (average miss) | Mornings 6 to 10: R each | Factor good there too |", "|---|---|---|---|---|---|---|---|---|"]
    a, b = WINTERS
    more = []
    for c in SITES:
        sides, kinds = {}, collections.defaultdict(dict)
        for s in WINTERS:
            runs, m, rep = got[c, s]
            for k, name in enumerate(("Utah", "Kuchera", "water")):
                kinds[name][s] = paired(m[:, :, k], rep)[:2]
            sides[s] = side(runs, m[:, :, 0], rep)
        if stop[c]:
            L.append(f"| {SITES[c]} | **{stop[c]}** | | | | | | | |")
            continue
        o = read(sides, LATE[c])
        name = "Not settled (reads high at mid-mountain)" if (c, o["label"]) == ("STORM", "Reads high") else o["label"]
        L.append(f"| {SITES[c]} | **{name}** | {o['storm'][a]:.2f} / {o['storm'][b]:.2f} | {o['storm']['both']:.2f}, {o['storm']['range'][0]:.2f} to {o['storm']['range'][1]:.2f} | "
                 f"{o['all'][a]:.2f} / {o['all'][b]:.2f}, {o['all']['both']:.2f} ({o['all']['range'][0]:.2f} to {o['all']['range'][1]:.2f}) | {o['factor']:.2f} | "
                 + "; ".join(f"{np.sqrt(o['square'][s][0]):.1f}\" to {np.sqrt(o['square'][s][1]):.1f}\" ({o['miss'][s][0]:.1f}\" to {o['miss'][s][1]:.1f}\")" for s in WINTERS) + f" **{'helps' if o['helps'] else 'does not help'}** | {o['far'][a][1] / o['far'][a][0]:.2f} / {o['far'][b][1] / o['far'][b][0]:.2f} | {'yes' if o['far_ok'] else 'no'} |")
        for s in WINTERS:
            runs, x, y, storm = sides[s]
            (q, _), (w, _) = kinds["Kuchera"][s], kinds["water"][s]
            cold = np.array([(d.month in (12, 1, 2, 3)) for d in runs])
            big = np.nansum(got[c, s][1][:, :5, 0], 1) >= 2 * STORM_IN
            one = lambda pick: f"{ratio_of(x, y, pick):.2f}" if (x[:, :5].sum(1) * pick).sum() > 0 else "-"  # noqa: E731
            lead = " / ".join(f"{y[:, k].sum() / x[:, k].sum():.2f}" for k in range(5))
            more.append(f"| {SITES[c]} | {yr(s)} | {storm.sum()} | {x[:, 0].sum():.0f}\" / {y[:, 0].sum():.0f}\" | {lead} | {ratio_of(q, y, storm):.2f} | {x[:, :5].sum() / w[:, :5].sum():.1f} | {one(cold)} | {one(big)} |")
    L += ["", "## Beside, no verdict", "", "| Resort | Winter | Runs of 3\"+ | Next-morning totals: map / reported | R by morning, 1 to 5 | Storm R by Kuchera's ratio | Utah's ratio, average | R, December to March | R, runs of 6\"+ |", "|---|---|---|---|---|---|---|---|---|", *more]
    L += ["", "**This fall, on the model version now live** (reports of Nov 14 to Dec 15 2026; one month, no verdict)", "", "| Resort | Mornings with a report | R, mornings 1 to 5 | Runs of 3\"+ | Storm R |", "|---|---|---|---|---|"]
    for c in SITES:
        if stop[c] == "Dates do not match":
            L.append(f"| {SITES[c]} | {stop[c]} | | | |")
            continue
        runs, m, rep = got[c, FALL]
        x, y, ok = paired(m[:, :, 0], rep)
        n = len({d + (k + 1) * DAY for i, d in enumerate(runs) for k in range(5) if ok[i, k]})
        k = storms(m[:, :, 0])
        L.append(f"| {SITES[c]} | {n} | {ratio_of(x, y, np.ones(len(runs), bool)):.2f} | {k.sum()} | {ratio_of(x, y, k) if k.any() else float('nan'):.2f} |")
    (data / "results.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("pull", "check", "counts", "power", "score"))
    p.add_argument("data", type=pathlib.Path)
    p.add_argument("reports", type=pathlib.Path, nargs="?")
    p.add_argument("--tries", type=int, default=100)
    p.add_argument("--reviewed", action="store_true")
    a = p.parse_args(argv)
    if a.what in ("counts", "score") and not a.reports:
        p.error("needs the private resort file")
    if a.what == "score" and not a.reviewed:
        p.error("the rules come first: --reviewed once section 33 has been reviewed")
    a.data.mkdir(parents=True, exist_ok=True)
    if a.what == "pull":
        if not (a.data / "ratio.csv.gz").exists():
            pull_ratio(a.data)
        pull_water(a.data)
    else:
        {"check": lambda: check(a.data), "counts": lambda: counts(a.data, a.reports), "power": lambda: power(a.data, a.tries), "score": lambda: score(a.data, a.reports)}[a.what]()


if __name__ == "__main__":
    main()
