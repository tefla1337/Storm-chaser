#!/usr/bin/env python3
"""Two counts behind pipeline/SECOND-OPINION.md, Dec 28 2026. Descriptions of past winters, no test: they set no bar and move no number.

  python3 research/second_opinion.py <work>     work: a folder with the research-data branch's folders at its top, the climo branch's data/alta_collins_daily.csv
                                                and a copy of rendezvous-bowl/rb_daily.csv

described: the storm Aybars said would make a trip a yes (Dec 27 2026; "I don't want you to look at this and then be like ... this was the standard"), at Alta, 22 winters. Three report
  mornings in a row on open dates (chase_bar.OPEN_NOW), earliest first, at least 5 days apart: 18"+ in all; 12:1 or lighter over all, or a first morning of 3"+ at 10:1 or lighter with most of
  the snow and the last such morning at 12:1 or lighter; under 25 kt at 700 mb over the three days. `gets one`: 1 - 0.5^n, since he makes about two of four; not the chance that one comes.
  Counted again from each date. Picked once from Jan 6 instead, it reads 1 to 5 points lower.
letdowns: Alta and Jackson, six winters of past ensembles, calls of 15"+ for three mornings, 4 days before the first; first mornings under 5 days apart are one storm, read at its biggest call.
  Let down: the best three mornings within a day brought under two thirds of the call. Short bad side: the 10th percentile over the call at or above the median. Steady: the average change in the
  call over the runs 7, 6, 5 and 4 days before, over the call, under the median.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chase_bar as c  # noqa: E402
import storm_ski as s  # noqa: E402

D1, SITES = dt.timedelta(1), {"CLN": "Alta", "689:WY:SNTL": "Jackson"}


def described(work, snow):
    air, water = s.Place(work / "storm-ski", "CLN"), {}
    for r in csv.DictReader((work / "alta_collins_daily.csv").open(encoding="utf-8")):
        water[dt.date.fromisoformat(r["date"]) + D1] = float(r["new_water"])        # dated by the day it fell; reported the next morning

    def fits(d):
        days = [d + D1 * i for i in range(3)]
        v = [snow["Alta"].get(x) for x in days]
        if None in v or sum(v) < 18:
            return False
        w = [water.get(x, 0) for x in days]
        ratio = [a / max(b, .01) for a, b in zip(v, w)]
        big = [i for i in range(3) if v[i] >= 3]
        light = sum(v) / max(sum(w), .01) >= 12 or ratio[big[0]] >= 10 and sum(a for a, r in zip(v, ratio) if r >= 12) > sum(v) / 2 and ratio[big[-1]] >= 12
        kt = [k for k in ((air.day(x) or {}).get("kt", np.nan) for x in days) if not np.isnan(k)]
        return bool(light and kt and np.mean(kt) < 25)

    def left(w, since):
        out, d = [], c.date(w, since)
        while d <= c.date(w, c.LAST):
            if c.open_day(d, 3, c.OPEN_NOW) and (not out or (d - out[-1]).days >= 5) and fits(d):
                out.append(d)
            d += D1
        return len(out)
    for md in ((1, 6), *c.SHOW[1:]):
        n = [left(w, md) for w in c.WINTERS]
        print(f"from {md[0]}/{md[1]}: one or more in {sum(x > 0 for x in n)} of {len(n)} winters, two or more in {sum(x > 1 for x in n)}; he gets one {np.mean([1 - .5 ** x for x in n]):.0%}")


def letdowns(work, snow):
    fc = c.forecasts(work)
    fac, members = c.factors(fc, snow), collections.defaultdict(dict)
    for w in c.SIX:
        for fam in ("ecmwf", "gefs"):
            with gzip.open(work / f"ensembles/daily/{w}-{fam}.csv.gz", "rt") as h:
                for issue, p, k, read, *v in list(csv.reader(h))[1:]:
                    if read == "chart" and int(k) <= 6 and "" not in v:
                        members[SITES[p], w, dt.date.fromisoformat(issue), fam][int(k)] = np.array([float(x) for x in v])

    def low(p, w, i):
        x, weight = [], []
        for f, fam in enumerate(("ecmwf", "gefs")):
            m = members.get((p, w, i, fam), {})
            if not {3, 4, 5} <= m.keys():
                return None
            v = (m[3] + m[4] + m[5]) * fac[p, w, "near"][f]
            x, weight = [*x, *v], [*weight, *[1 / len(v)] * len(v)]
        at = np.argsort(x)
        return x[at[np.searchsorted(np.cumsum(np.array(weight)[at]) / 2, .10)]]
    storms = []
    for p in c.PLACES:
        for w in c.SIX:
            last = None
            for i in c.issues(fc, w):
                d, v = i + D1 * 4, c.call(fc, fac, p, w, i, 3)
                if not (c.date(w, c.FIRST) <= d <= c.date(w, c.LAST) and v >= 15):
                    continue
                if last is None or (d - last).days >= 5:
                    storms.append([])
                last, got, lo = d, c.fell(snow, p, d), low(p, w, i)
                runs = [c.call(fc, fac, p, w, i - D1 * j, 3 + j) for j in (3, 2, 1, 0)]
                if got is not None and lo is not None and np.isfinite(runs).all():
                    storms[-1].append((v, lo / v, -float(np.mean(np.abs(np.diff(runs)))) / v, got < 2 / 3 * v))
    x = np.array([max(e) for e in storms if e], float)
    print(f"{len(x)} storms, {x[:, 3].sum():.0f} let down")
    for k, name in ((1, "short bad side"), (2, "steady")):
        good = x[:, k] >= np.median(x[:, k]) if k == 1 else x[:, k] > np.median(x[:, k])
        print(f"{name}: {x[good, 3].sum():.0f} of {good.sum()} let down, the others {x[~good, 3].sum():.0f} of {(~good).sum()}")


def main(argv):
    work = pathlib.Path(argv[1])
    snow = c.load(work)[0]
    described(work, snow)
    letdowns(work, snow)


if __name__ == "__main__":
    main(sys.argv)
