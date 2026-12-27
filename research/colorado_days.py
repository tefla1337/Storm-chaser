#!/usr/bin/env python3
"""New snow and good ski days at Winter Park, Copper and Steamboat back to 2004-05, from snow gauges. Rules: research/PLAN.md section 62.

Usage (OUT is research-data's past-storms/colorado/gauges.csv.gz):
    colorado_days.py pull OUT                  water and snow depth of three SNOTEL gauges, daily, from the USDA (public)
    colorado_days.py fit  OUT REPORTS          how a gauge's gain becomes inches at the resort, on six winters of its own reports (private file: only the fit is printed)

No Colorado stake goes back this far. A gauge day runs from 1 am to 1 am (MST), a morning report to about 5 am, so single days are rough and four mornings together are better.
Tests: pipeline/test_past_storms.py. Needs numpy.
"""
import collections
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import urllib.parse
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import storm_ski as ski  # noqa: E402

D1 = dt.timedelta(1)
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?"
GAUGE = {"CABTP": ("335:CO:SNTL", "Winter Park"), "SCEC2": ("415:CO:SNTL", "Copper Mountain"), "STORM": ("825:CO:SNTL", "Steamboat")}          # Berthoud Summit, Copper Mountain, Tower
# `fit`'s answer: inches at the resort for an inch of water, for an inch of new depth, and the inches on that scale that came as often as a report of 6"
FIT = {"CABTP": (5.25, 1.12, 4.94), "SCEC2": (9.00, 1.07, 5.36), "STORM": (4.67, .59, 5.26)}


def pull(out):
    q = {"stationTriplets": ",".join(s for s, _ in GAUGE.values()), "elements": "PREC,SNWD", "duration": "DAILY", "beginDate": "2004-11-01", "endDate": str(dt.date.today()), "periodRef": "START"}
    got = collections.defaultdict(dict)
    with urllib.request.urlopen(AWDB + urllib.parse.urlencode(q), timeout=120) as r:
        for s in json.load(r):
            for e in s["data"]:
                for v in e["values"]:
                    if v.get("value") is not None:
                        got[s["stationTriplet"], v["date"][:10]][e["stationElement"]["elementCode"]] = v["value"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station", "date", "water_in", "depth_in"])          # as they stood at the start of the date: 1 am MST
        w.writerows([s, d, x.get("PREC", ""), x.get("SNWD", "")] for (s, d), x in sorted(got.items()) if d[5:7] in ("11", "12", "01", "02", "03", "04"))


def gains(file):
    """{place: {report morning: (water, new depth)}} gained over the 24 hours before it; a loss counts as nothing."""
    at = collections.defaultdict(dict)
    with gzip.open(file, "rt", newline="") as f:
        for r in csv.DictReader(f):
            if r["water_in"] and r["depth_in"]:
                at[r["station"]][dt.date.fromisoformat(r["date"])] = float(r["water_in"]), float(r["depth_in"])
    return {p: {d: tuple(max(0., b - a) for a, b in zip(at[s][d - D1], v)) for d, v in at[s].items() if d - D1 in at[s]} for p, (s, _) in GAUGE.items()}


class Mountain:
    """What storm_ski.py's Place gives for Alta and Jackson: snow by report morning, and the checks of a ski day, Jackson's way (light by temperature)."""
    def __init__(self, data, name, fit=None):
        a, b, six = (fit or FIT)[name]
        runs = ski.load_runs(data / "storm-ski")[name]
        inches = {d: a * w + b * h for d, (w, h) in gains(data / "past-storms/colorado/gauges.csv.gz")[name].items()}
        self.snow = {d: (v, np.nan) for d, v in inches.items()}
        self.fresh = {d: (v * ski.FRESH / six, np.nan) for d, v in inches.items()}          # so that "fresh" comes as often as it did in the reports
        self.air = lambda t: ski.latest(runs, t)

    def day(self, D):
        return ski.checks(self.fresh, self.air, D, True)


def fitted(x):
    """x: rows of (reported, water, depth). Least squares through 0, scaled so that the sums agree, and the inches that come as often as a report of 6"."""
    k = np.linalg.lstsq(x[:, 1:], x[:, 0], rcond=None)[0]
    k = k * x[:, 0].sum() / (x[:, 1:] @ k).sum()
    return *map(float, k), float(np.sort(x[:, 1:] @ k)[::-1][int((x[:, 0] >= ski.FRESH).sum()) - 1])


def fit(file, reports):
    said, G = collections.defaultdict(dict), gains(file)
    with open(reports) as f:
        for r in csv.DictReader(f):
            if r["estimated"] != "yes" and r["snow_in"]:
                said[r["resort"]][dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    print("| | Mornings | Fit | One morning, r | 6\"+ reported, estimated, both | Four mornings, r | Fresh mornings of four, r |\n|---|---|---|---|---|---|---|")
    for p, (_, name) in GAUGE.items():
        D = sorted(d for d in said[name] if ski.season(d) and d in G[p] and dt.date(2020, 11, 1) < d < dt.date(2026, 5, 1))
        x, w = np.array([(said[name][d], *G[p][d]) for d in D]), np.array([ski.winter(d) for d in D])
        est, fresh = np.zeros(len(D)), np.zeros(len(D), bool)
        for y in set(w):          # each winter by the fit of the others
            a, b, six = fitted(x[w != y])
            est[w == y] = x[w == y, 1:] @ (a, b)
            fresh[w == y] = est[w == y] >= six
        big, at = x[:, 0] >= ski.FRESH, {d: n for n, d in enumerate(D)}
        four = np.array([[sum(v[at[d + j * D1]] for j in range(4)) for v in (x[:, 0], est, big, fresh)] for d in D if all(d + j * D1 in at for j in range(4))], float)
        r = [np.corrcoef(*q)[0, 1] for q in ((x[:, 0], est), four[:, :2].T, four[:, 2:].T)]
        print(f"| {name} | {len(D)} | ({', '.join(f'{v:.2f}' for v in fitted(x))}) | {r[0]:.2f} | {big.sum()}, {fresh.sum()}, {(big & fresh).sum()} | {r[1]:.2f} | {r[2]:.2f} |")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "pull":
        pull(pathlib.Path(a[1]))
    elif len(a) == 3 and a[0] == "fit":
        fit(pathlib.Path(a[1]), pathlib.Path(a[2]))
    else:
        sys.exit(__doc__)
