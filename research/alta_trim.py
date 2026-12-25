#!/usr/bin/env python3
"""Does the app's 15-day chart make too much snow of its water at Alta, and does one trim fix it? Rules and readings: research/PLAN.md section 23. One-off.

Usage:
    alta_trim.py pull   OUT              GFS weather over the stake, hourly -> OUT/<winter>.csv.gz (about 1 MB in all)
    alta_trim.py counts DATA OUT         rows, gaps, storms; sets no formula beside a stake
    alta_trim.py tries  DATA OUT         how often the rules find a known trim; the stake's snow is invented
    alta_trim.py score  DATA OUT BALLOON.csv --reviewed

BALLOON.csv: date, ratio, ...: the formula on Salt Lake City's two balloons a day, made for PLAN section 22; a second opinion on GFS's weather.
DATA is a research-data checkout (backtest/obs/alta_collins_daily.csv). Needs numpy. A winter is named by the year it starts in.
"""
import collections
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402

API = "https://historical-forecast-api.open-meteo.com/v1/forecast"
WINTERS, FALL = (2021, 2022, 2023, 2024, 2025), 2026
GROUPS = {"2021-22 to 2023-24, Utah's own check of the boards": (2021, 2022, 2023), "2024-25 and 2025-26, never fitted or seen": (2024, 2025)}
START = 11                 # the stake's day D runs 4 am to 4 am MST: 11Z on D to 11Z on D+1
WET, STORM = .1, .3        # inches of water: a wet day, and the least a storm holds
SMALL, MOST = .05, 24      # a trim under 5% is left alone; a day needs all 24 hours
VARS = [f"{v}_{p}hPa" for v in ("temperature", "wind_speed", "geopotential_height") for p in ar.LEVELS]
D1 = dt.timedelta(days=1)


def span(y):
    return dt.date(y, 11, 1), dt.date(y, 12, 14) if y == FALL else dt.date(y + 1, 4, 30)


def pull(out):
    out.mkdir(parents=True, exist_ok=True)
    for y in (*WINTERS, FALL):
        a, b = span(y)
        q = {"latitude": ar.PLACES["CLN"]["lat"], "longitude": ar.PLACES["CLN"]["lon"], "models": "gfs_global", "wind_speed_unit": "ms", "timezone": "GMT",
             "hourly": ",".join(["precipitation", *VARS]), "start_date": a, "end_date": b + 2 * D1}
        with urllib.request.urlopen(f"{API}?{urllib.parse.urlencode(q)}", timeout=90) as r:
            h = json.load(r)["hourly"]
        with gzip.open(out / f"{y}.csv.gz", "wt", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time", "precipitation", *VARS])
            w.writerows(zip(h["time"], *(h[n] for n in ["precipitation", *VARS])))
        print(y, len(h["time"]), "hours")
        time.sleep(3)


def formula(t, wind, z):
    """The chart's own step (app_radar.snow): the ratio from [level, hour] temperature in C, wind in m/s and height in m, above the stake."""
    ground = am.STAKE["CLN"] * .3048
    at = [am.at_height(v, z, ground + up) for v in (t + 273.15, wind) for up in (400, 2400)]
    return np.clip(am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], at)), 2, 35)


def steps(when, ratio):
    """Each hour's ratio as the chart takes it: read every ar.STEP hours, the average of the step's two ends for the hours that end in it."""
    at = {t: x for t, x in zip(when, ratio)}
    first = [t - dt.timedelta(hours=(t.hour - 1) % ar.STEP + 1) for t in when]      # the hour stamped 03Z is in the step 00Z to 03Z
    return np.array([(at.get(a, np.nan) + at.get(a + dt.timedelta(hours=ar.STEP), np.nan)) / 2 for a in first])


def day_ratios(rows):
    """{stake day: ratio}: the 24 hours' ratios weighed by GFS's own water, as the chart weighs them, or their plain average when GFS was dry or its water is missing (Nov 29 to Dec 14 2022)."""
    when = [dt.datetime.fromisoformat(r["time"]) for r in rows]
    num = lambda n: np.array([float(r[n]) if r[n] not in ("", "None") else np.nan for r in rows])  # noqa: E731
    lev = lambda v: np.stack([num(f"{v}_{p}hPa") for p in ar.LEVELS])  # noqa: E731
    ratio, rain = steps(when, formula(lev("temperature"), lev("wind_speed"), lev("geopotential_height"))), num("precipitation")
    by = collections.defaultdict(list)
    for i, t in enumerate(when):
        # an hour's water fell in the hour before its stamp: 12Z on D to 11Z on D+1 is the stake's day D
        by[(t - dt.timedelta(hours=START + 1)).date()].append(i)
    out = {}
    for d, i in by.items():
        r, w = ratio[i], rain[i]
        if len(i) == MOST and not np.isnan(r).any():
            w = np.zeros(MOST) if np.isnan(w).any() else w
            out[d] = float((r * w).sum() / w.sum()) if w.sum() > 0 else float(r.mean())
    return out


def stake(data):
    """{day: (snow, water, water by the density column or None)}, days with both amounts."""
    with open(data / "backtest/obs/alta_collins_daily.csv") as f:
        rows = [r for r in csv.DictReader(f) if r["new_snow"] != "" and r["new_water"] != ""]
    return {dt.date.fromisoformat(r["date"]): (float(r["new_snow"]), float(r["new_water"]),
                                               float(r["new_snow"]) * float(r["density"]) / 100 if r["density"] and float(r["density"]) > 0 else None) for r in rows}


def storms(ratio, fell, y):
    """[[(day, snow, water, formula's ratio, density water)]]: runs of days with WET or more at the stake, STORM or more in all. A wet day without a ratio drops its storm."""
    a, b = span(y)
    out, run = [], []
    for k in range((b - a).days + 2):
        d = a + k * D1
        if d <= b and d in fell and fell[d][1] >= WET:
            run.append((d, *fell[d][:2], ratio.get(d, np.nan), fell[d][2]))
        elif run:
            if sum(x[2] for x in run) >= STORM and not any(np.isnan(x[3]) for x in run):
                out.append(run)
            run = []
    return out


def table(ss):
    """[storm: snow, water, the formula's snow]."""
    return np.array([[sum(x[1] for x in s), sum(x[2] for x in s), sum(x[2] * x[3] for x in s)] for s in ss])


def trim(t):
    """What the formula's snow is multiplied by to total the stake's."""
    return t[:, 0].sum() / t[:, 2].sum()


def spread(t, n=2000):
    rng = np.random.default_rng(23)
    return np.percentile([trim(t[rng.integers(0, len(t), len(t))]) for _ in range(n)], [2.5, 97.5])


def held_out(by):
    """Each winter with the trim and the fixed ratio of the others: {winter: average miss of (formula, trimmed, fixed), trim}."""
    out = {}
    for y, t in by.items():
        rest = np.concatenate([v for k, v in by.items() if k != y])
        c, k = trim(rest), rest[:, 0].sum() / rest[:, 1].sum()
        out[y] = [np.abs(x - t[:, 0]).mean() for x in (t[:, 2], c * t[:, 2], k * t[:, 1])], c
    return out


def verdict(by, others=None):
    """(changed or closed, the trim, its range, the held-out table, average misses, why not). by: {winter: table}; others: {name: a table that must lean the same way}."""
    whole = np.concatenate(list(by.values()))
    c, (lo, hi), h = trim(whole), spread(whole), held_out(by)
    n = {y: len(t) for y, t in by.items()}
    miss = [sum(h[y][0][k] * n[y] for y in by) / sum(n.values()) for k in range(3)]
    side = c < 1
    why = [w for w, bad in (("under 5%", abs(1 - c) < SMALL), ("the range holds 1", lo <= 1 <= hi),
                            ("a group of winters leans the other way", any((trim(np.concatenate([by[y] for y in g])) < 1) != side for g in GROUPS.values())),
                            ("the held-out miss is not smaller", miss[1] >= miss[0]),
                            ("fewer than 4 of 5 winters are closer", sum(h[y][0][1] < h[y][0][0] for y in by) < 4),
            *((f"{k} it leans the other way", (trim(t) < 1) != side) for k, t in (others or {}).items())) if bad]
    return ("CLOSED" if why else "CHANGED"), c, (lo, hi), h, miss, why


def load(data, out):
    fell = stake(data)
    got = {}
    for y in (*WINTERS, FALL):
        with gzip.open(out / f"{y}.csv.gz", "rt") as f:
            got[y] = storms(day_ratios(list(csv.DictReader(f))), fell, y)
    return got


def counts(data, out):
    fell = stake(data)
    for y in (*WINTERS, FALL):
        a, b = span(y)
        with gzip.open(out / f"{y}.csv.gz", "rt") as f:
            r = day_ratios(list(csv.DictReader(f)))
        wet = [d for d in fell if a <= d <= b and fell[d][1] >= WET]
        print(f"{y}: {len(r)} of {(b - a).days + 1} days with weather, {len(wet)} wet days, {sum(d not in r for d in wet)} of them without weather, {len(storms(r, fell, y))} storms")


def tries(data, out):
    """How often the rules say CHANGED when the true trim is known: the real storms' water and formula snow, invented stake snow."""
    by = {y: table(s) for y, s in load(data, out).items() if y in WINTERS}
    print("scatter a storm, a winter | true trim | CHANGED, of 200")
    for storm, winter in ((.25, .03), (.35, .06)):
        for true in (1, .95, .92, .9, .85):
            hit = 0
            for k in range(200):
                rng = np.random.default_rng(k)
                hit += verdict({y: np.column_stack([t[:, 2] * true * (1 + rng.normal(0, winter)) * np.exp(rng.normal(-storm ** 2 / 2, storm, len(t))), t[:, 1:]]) for y, t in by.items()})[0] == "CHANGED"
            print(f"{storm:.0%}, {winter:.0%} | {true:.2f} | {hit / 2:.0f}%")


def score(data, out, balloon):
    got, fell = load(data, out), stake(data)
    with open(balloon) as f:
        air = {dt.date.fromisoformat(r["date"]): float(r["ratio"]) for r in csv.DictReader(f) if r["ratio"]}
    by, other = {y: table(got[y]) for y in WINTERS}, {y: table(storms(air, fell, y)) for y in WINTERS}
    b, days = np.concatenate(list(other.values())), [x for y in WINTERS for s in got[y] for x in s]
    q = [x for x in days if x[4]]
    column = np.array([[x[1], x[4], x[4] * x[3]] for x in q])
    word, c, (lo, hi), h, miss, why = verdict(by, {"with balloon weather": b, "with the density column's water": column})
    print(f"**{word}**{': ' + '; '.join(why) if why else ''}. Trim {c:.3f} (95% {lo:.3f} to {hi:.3f}), {sum(map(len, by.values()))} storms.")
    print(f"Held-out average miss a storm: formula {miss[0]:.2f}\", trimmed {miss[1]:.2f}\", one fixed ratio {miss[2]:.2f}\".\n")
    print("| Winter | Storms | Stake snow | Formula's | Trim it needs | Trim from the others | Miss: formula / trimmed / fixed |\n|---|---|---|---|---|---|---|")
    for y, t in by.items():
        print(f"| {y}-{(y + 1) % 100} | {len(t)} | {t[:, 0].sum():.0f}\" | {t[:, 2].sum():.0f}\" | {trim(t):.2f} | {h[y][1]:.2f} | {' / '.join(f'{x:.2f}' for x in h[y][0])} |")
    for g, ys in GROUPS.items():
        print(f"\n{g}: trim {trim(np.concatenate([by[y] for y in ys])):.3f}")
    both = [(x[3], air[x[0]]) for y in WINTERS for s in got[y] for x in s if x[0] in air]
    print(f"\nBalloon weather: {len(b)} storms, trim {trim(b):.3f} (95% {' to '.join(f'{v:.3f}' for v in spread(b))}). Wet days' ratio, GFS {np.mean([a for a, _ in both]):.1f}, balloon {np.mean([v for _, v in both]):.1f}, correlation {np.corrcoef(np.array(both).T)[0, 1]:.2f} ({len(both)} days)")
    f = table(got[FALL])
    print(f"\nThis fall (seen before, not counted): {len(f)} storms, trim {trim(f):.2f}")
    whole = np.concatenate(list(by.values()))
    print(f"Middle storm: the stake's snow is {np.median(whole[:, 0] / whole[:, 2]):.2f} of the formula's; stake above the formula in {np.mean(whole[:, 0] > whole[:, 2]):.0%}, above the trimmed in {np.mean(whole[:, 0] > c * whole[:, 2]):.0%}")
    print(f"Water by the density column instead, {len(q)} of {len(days)} days: trim {trim(column):.3f}; the same days by the water column {sum(x[1] for x in q) / sum(x[2] * x[3] for x in q):.3f}")
    print("\n| Water in the day | Days | Formula | Stake |\n|---|---|---|---|")
    for a, b in ((.1, .3), (.3, .6), (.6, 1), (1, 9)):
        k = [x for x in days if a <= x[2] < b]
        w = sum(x[2] for x in k)
        print(f"| {a} to {b}\" | {len(k)} | {sum(x[2] * x[3] for x in k) / w:.1f} | {sum(x[1] for x in k) / w:.1f} |")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    paths = [pathlib.Path(p) for p in rest if not p.startswith("--")]
    if what == "score" and "--reviewed" not in rest:
        sys.exit("score needs --reviewed: PLAN section 23 asks for a review before any result")
    {"pull": pull, "counts": counts, "tries": tries, "score": score}[what](*paths)
