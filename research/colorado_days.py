#!/usr/bin/env python3
"""New snow and good ski days at Winter Park, Copper and Steamboat back to 2004-05, from snow gauges. Rules: research/PLAN.md section 62; the check of the good day against skiers' words, section 64.

Usage (OUT is research-data's past-storms/colorado/gauges.csv.gz):
    colorado_days.py pull OUT                  water and snow depth of three SNOTEL gauges, daily, from the USDA (public)
    colorado_days.py fit  OUT REPORTS          how a gauge's gain becomes inches at the resort, on six winters of its own reports (private file: only the fit is printed)

    colorado_days.py words DATA REPORTS OUT    a sheet for the blind readers: what people out near each mountain wrote about the snow on its fresh days (REPORTS: storm-ski/pull_colorado_words.py)
    colorado_days.py tries DATA                what the check can see, on invented ratings
    colorado_days.py check DATA --reviewed     the check, once the readers' ratings are in DATA/storm-ski/

No Colorado stake goes back this far. A gauge day runs from 1 am to 1 am (MST), a morning report to about 5 am, so single days are rough and four mornings together are better.
Tests: pipeline/test_past_storms.py. Needs numpy.
"""
import collections
import csv
import datetime as dt
import gzip
import json
import math
import pathlib
import random
import sys
import urllib.parse
import urllib.request
import zoneinfo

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


# ---------- does the good day match how days there skied? (section 64) ----------
NEAR = 25                    # km from the mountain
WINTERS = range(2010, 2026)          # the reports start in November 2010
SHEET = 312, 60              # rows each reader got
HALF = .5                    # points: how far apart the two places' good days may be rated and still be called the same
BAR = .65                    # sections 34 and 47: how often a good day has to be rated above another fresh day


def fresh_days(data):
    """[(mountain, ski day)] that were fresh by the gauge and have all four checks."""
    at = {p: Mountain(data, p) for p in GAUGE}
    return [(p, d) for p, m in at.items() for d in sorted(m.snow) if ski.season(d) and ski.winter(d) in WINTERS and (c := m.day(d)) and c["Fresh"] and c["good"] is not None], at


def km(a, b):
    return 111.2 * math.hypot(a[0] - b[0], (a[1] - b[1]) * math.cos(math.radians(a[0])))


def said(reports):
    """{(mountain, date): [a report's words]}; a report's day is Denver's."""
    out, seen = collections.defaultdict(list), set()
    for f in sorted(reports.glob("*.json")):
        for o in json.loads(f.read_text()):
            if o["id"] in seen or o["latitude"] is None:
                continue
            seen.add(o["id"])
            day = dt.datetime.fromisoformat(o["observed_at"].replace("Z", "+00:00")).astimezone(zoneinfo.ZoneInfo("America/Denver")).date()
            for p in GAUGE:
                if km(ski.PTS[p], (o["latitude"], o["longitude"])) <= NEAR:
                    out[p, day].append(ski.plain(o["description"], *(v for k in ("weather", "snowpack") for x in (*o[k], *o[k + "_detail"]) for v in x.values())))
    return out


def words(data, reports, out):
    days, told = fresh_days(data)[0], said(reports)
    random.Random(6464).shuffle(days)
    pad = " " * 34 + "\n"          # ski.riding skips a page heading of that length
    rows = [[i, " / ".join(dict.fromkeys(s for x in told.get(k, []) for s in ski.riding(pad + x)))] for i, k in enumerate(days)]
    rows = [r for r in rows if r[1]]
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "colorado_words_key.csv", "w", newline="") as f:
        csv.writer(f).writerows([["id", "place", "day"], *([i, *k] for i, k in enumerate(days))])
    for to, q in (("read1", rows), ("read2", sorted(random.Random(640).sample(rows, min(60, len(rows)))))):          # one folder a reader, nothing else in it
        (out / to).mkdir(exist_ok=True)
        with open(out / to / "words.csv", "w", newline="") as f:
            csv.writer(f).writerows([["id", "field_reports"], *q])
    n = collections.Counter(days[r[0]][0] for r in rows)
    print(f"{len(days)} fresh days, {len(rows)} with words on the snow: " + ", ".join(f"{GAUGE[p][1]} {n[p]}" for p in GAUGE))


def wins(place, good, score, w):
    """({place: (pairs won, pairs)} by winter-weights) as a function: pairs of one good and one other fresh day at one mountain, a tie counts half. w: how often each day counts."""
    won = pairs = 0.
    for p in np.unique(place):
        a, b = (place == p) & good, (place == p) & ~good
        z = (np.sign(score[a][:, None] - score[b]) + 1) / 2
        n = w[a][:, None] * w[b]
        won, pairs = won + (z * n).sum(), pairs + n.sum()
    return won / pairs if pairs else np.nan


def redrawn(winter, n, g):
    """How often each day counts when whole winters are redrawn, n times."""
    names, of = np.unique(winter, return_inverse=True)
    return [np.bincount(g.integers(0, len(names), len(names)), minlength=len(names))[of].astype(float) for _ in range(n)]


def above(place, good, score, winter, g, n=2000):
    """(share, 5th, 95th percentile) of pairs in which the good day is rated higher."""
    z = [wins(place, good, score, w) for w in redrawn(winter, n, g)]
    return wins(place, good, score, np.ones(len(score))), *np.nanpercentile(z, [5, 95])


def holds(r):
    return r[0] >= BAR and r[1] > .5


def verdict(alone, both, alta, rated, agree=True):
    """The word of section 64's first reading. alone: {mountain: share}; both, alta: above()'s three numbers; rated: {mountain: rated days}; agree: the two readers met section 34's bars."""
    if not agree or min(rated.values()) < 40:
        return "No test"
    if holds(both) and holds(alta) and min(alone.values()) > .5:
        return "It holds"
    return "Leans the right way, too weak to use" if both[1] > .5 else "Doesn't hold"


def same(one, two, three):
    """The word of the second reading, from three of apart()'s answers: Alta's good days less Colorado's others, Colorado's good days less Alta's others, Alta's good days less Colorado's."""
    return "The word means the same at both" if one[1] > 0 and two[1] > 0 and abs(three[0]) <= HALF else "Not the same word at both"


def apart(x, y, wx, wy, g, n=2000):
    """Average rating of x less y and its 90% range, whole winters redrawn."""
    f = lambda a, w: [np.average(a, weights=k) if k.sum() else np.nan for k in redrawn(w, n, g)]  # noqa: E731
    return float(x.mean() - y.mean()), *np.nanpercentile(np.subtract(f(x, wx), f(y, wy)), [5, 95])


def tries(data, k=200, rated=.7):
    """How often the first reading says "It holds" when a good day truly rides better by so much: the real days and flags, invented ratings."""
    days, at = fresh_days(data)
    g = np.random.default_rng(64)
    place, winter = np.array([p for p, _ in days]), np.array([ski.winter(d) for _, d in days])
    good = np.array([at[p].day(d)["good"] for p, d in days])
    print("fresh days, good ones: " + ", ".join(f"{GAUGE[p][1]} {(place == p).sum()}, {good[place == p].sum()}" for p in GAUGE))
    for lift in (0, .4, .7, 1.0, 1.4):
        got, truth = collections.Counter(), []
        for _ in range(k):
            i = np.flatnonzero(g.random(len(days)) < 312 * rated / len(days))          # `words` finds something on 312 of them, and some of that will say nothing on the snow
            score = np.clip(np.round(3.2 + lift * (good[i] - .5) + g.normal(0, 1, len(i))), 1, 5)
            r = above(place[i], good[i], score, winter[i], g, 200)
            truth.append(r[0])
            alone = {p: wins(place[i][q], good[i][q], score[q], np.ones(q.sum())) for p in GAUGE for q in [place[i] == p]}
            got[verdict(alone, r, (.7, .6, .8), {p: 40 for p in GAUGE})] += 1
        print(f"a good day rides {lift} points better (wins {np.mean(truth):.0%} of pairs): {dict(got)}")


def alta(data):
    """Alta's rated fresh days with the checks made Jackson's way, on the American model: (good, rating, winter)."""
    a, out = ski.Place(data / "storm-ski", "CLN"), []
    for name in ("", "rest_"):
        key, rate = ski.ratings(data / "storm-ski", name)
        for i, v in rate[0].items():
            c = ski.checks(a.snow, a.model, key[i], True)
            if c and c["Fresh"] and c["good"] is not None:
                out.append((c["good"], v, ski.winter(key[i])))
    x, y, z = map(np.array, zip(*out))
    return x.astype(bool), y, z


def check(data, n=2000):
    g = np.random.default_rng(6400)
    at = fresh_days(data)[1]
    with open(data / "storm-ski/colorado_words_key.csv") as f:
        key = {r["id"]: (r["place"], dt.date.fromisoformat(r["day"])) for r in csv.DictReader(f)}
    rate, ids = [], []
    for name in ("colorado_ratings.csv", "colorado_ratings2.csv"):
        with open(data / "storm-ski" / name) as f:
            rows = list(csv.DictReader(f))
        ids.append([r["id"] for r in rows])
        rate.append({r["id"]: float(r["rating"]) for r in rows if r["rating"] not in ("", "-")})
    if not (len(set(ids[0])) == len(ids[0]) == SHEET[0] and len(set(ids[1])) == len(ids[1]) == SHEET[1] and set(ids[1]) <= set(ids[0]) <= set(key)):
        sys.exit("a reader left rows out, or added some")
    both = [i for i in rate[1] if i in rate[0]]
    x, y = (np.array([r[i] for i in both]) for r in rate)
    near, order = np.mean(np.abs(x - y) <= 1), ski.rank(x, y)
    agree = near >= .8 and order >= .5
    print(f"two readers, {len(both)} days: within a point {near:.0%}, rank agreement {order:.2f}" + ("" if agree else " (under section 34's bars)"))
    q = [(*key[i], at[key[i][0]].day(key[i][1]), v) for i, v in rate[0].items()]
    place, day, c, score = (np.array(v, dtype=object) for v in zip(*q))
    score, winter, good = score.astype(float), np.array([ski.winter(d) for d in day]), np.array([v["good"] for v in c], bool)
    say = "{:.0%} (90% {:.0%} to {:.0%})"
    rated = {p: int((place == p).sum()) for p in GAUGE}
    alone = {p: wins(place[k], good[k], score[k], np.ones(k.sum())) for p in GAUGE for k in [place == p]}
    pooled = above(place, good, score, winter, g, n)
    ga, sa, wa = alta(data)
    there = above(np.full(len(ga), "CLN"), ga, sa, wa, g, n)
    print(f"1. a good day is rated above another fresh day at the same mountain: {say.format(*pooled)}, {len(score)} rated days, {good.sum()} good; " + ", ".join(f"{GAUGE[p][1]} {alone[p]:.0%} ({(good & (place == p)).sum()} against {(~good & (place == p)).sum()})" for p in GAUGE))
    print(f"   Alta measured the same way: {say.format(*there)}, {ga.sum()} against {(~ga).sum()}")
    print(f"   **{verdict(alone, pooled, there, rated, agree)}**")
    one, two, three = (apart(*v, g, n) for v in ((sa[ga], score[~good], wa[ga], winter[~good]), (score[good], sa[~ga], winter[good], wa[~ga]), (sa[ga], score[good], wa[ga], winter[good])))
    print(f"2. average rating, good and other fresh days: Colorado {score[good].mean():.2f}, {score[~good].mean():.2f}; Alta {sa[ga].mean():.2f}, {sa[~ga].mean():.2f}")
    print("   Alta's good days less Colorado's others {:+.2f} ({:+.2f} to {:+.2f}); Colorado's good days less Alta's others {:+.2f} ({:+.2f} to {:+.2f}); Alta's good days less Colorado's {:+.2f} ({:+.2f} to {:+.2f})".format(*one, *two, *three))
    print(f"   **{same(one, two, three) if verdict(alone, pooled, there, rated, agree) == 'It holds' else 'not read: the first reading stops it'}**")
    print("beside it, no reading (pairs at one mountain)")
    inch = np.array([v["n1"] + v["n2"] for v in c])
    many = inch > np.array([np.median(inch[place == p]) for p in place])
    for name, k in (*((f"{x} alone", np.array([bool(v[x]) for v in c])) for x in ski.CHECKS[1:]), ("more inches than the mountain's middle day", many)):
        print(f"   {name}: {say.format(*above(place, k, score, winter, g, n))}, {k.sum()} against {(~k).sum()}")
    for name, k in (("winters to 2017-18", winter < 2018), ("winters since", winter >= 2018)):
        print(f"   {name}: {wins(place[k], good[k], score[k], np.ones(k.sum())):.0%} ({good[k].sum()} against {(~good[k]).sum()})")
    print("   ratings 1 to 5: " + "; ".join(f"{t} {[int((v == s).sum()) for s in range(1, 6)]}" for t, v in (("Colorado good", score[good]), ("other", score[~good]), ("Alta good", sa[ga]), ("other", sa[~ga]))))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "pull":
        pull(pathlib.Path(a[1]))
    elif len(a) == 3 and a[0] == "fit":
        fit(pathlib.Path(a[1]), pathlib.Path(a[2]))
    elif len(a) == 4 and a[0] == "words":
        words(*map(pathlib.Path, a[1:]))
    elif len(a) == 2 and a[0] == "tries":
        tries(pathlib.Path(a[1]))
    elif len(a) == 3 and a[0] == "check" and a[2] == "--reviewed":
        check(pathlib.Path(a[1]))
    else:
        sys.exit(__doc__)
