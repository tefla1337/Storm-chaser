#!/usr/bin/env python3
"""The good storm passed over for a bigger one behind it, and picking on real forecasts. Rules, readings and limits: research/PLAN.md section 37. One-off.

Usage:
    passed_over.py pull   OUT WINTER ...     read NOAA's past forecasts (about 2.3 GB a winter, forecasts only); writes OUT/WINTER-gefsv12.csv.gz
    passed_over.py counts DATA               runs, gaps and how many cases there are; never what fell
    passed_over.py tries                     invented winters: how often each reading would come out
    passed_over.py score  DATA OUT.md --reviewed

DATA holds what research/chase_bar.py `older` needs, storm-ski/storms.csv (research-data), and reforecast/ (this script's `pull`, kept on research-data as chase-bar/reforecast/).
Source of the past forecasts: NOAA's GEFS version 12 reforecast, 00z, five members, https://noaa-gefs-retrospective.s3.amazonaws.com/ (0.25 degrees to 240 h, 0.5 after).
A day k of a 00z run is in the report of the morning k+1 days after the run's date, as in chase_bar.py.
"""
import collections
import csv
import datetime as dt
import gzip
import multiprocessing
import pathlib
import re
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import chase_bar as c  # noqa: E402

D1, PLACES = c.D1, c.PLACES
TEST = (2000, 2001, 2002, *range(2004, 2019))           # winters with forecasts and snow at both places
ALL = (*TEST, *c.SIX)                                   # question 1 also reads the six winters of the full ensembles
MEMBERS = ("c00", "p01", "p02", "p03", "p04")
ENDS = tuple(range(54, 361, 6))                         # the 6-hour totals kept, by the hour they end
DAY_START = {"Alta": 11, "Jackson": 8}                  # hour UTC a report day starts, as in the six winters' files (pipeline/ens_archive.py)
# Cells on both grids. Alta's and Jackson's are the ones the 15-day chart reads from the American ensemble (research/plume15.py); the others are kept for later questions
CELL = {"Alta": (40.5, -111.5), "Jackson": (43.5, -111.0), "Steamboat": (40.5, -106.5), "Winter Park": (40.0, -106.0), "Copper": (39.5, -106.0), "Snowmass": (39.0, -107.0)}
FIRST_RUN, LAST_RUN, STEP = (12, 11), (4, 7), 3         # so first mornings 3, 4 and 5 days off cover every date once
BLOCKS = ((2, 6), (7, 8), (9, 13))                      # days that share a snow factor; the grid gets coarser in day 9
NEAR, FAR = (2, 3, 4), tuple(range(7, 12))              # day k of a trip's first morning: 3 to 5 days off, 8 to 12 days off
FLASHY = 1.25                                            # "a quarter bigger or more", shown beside the main reading
LAST_DAY = 13


# ---------- the past forecasts ----------
def runs(w):
    a, b = dt.date(w, *FIRST_RUN), dt.date(w + 1, *LAST_RUN)
    return [a + D1 * i for i in range(0, (b - a).days + 1, STEP)]


def get(s, url, part=None):
    import requests
    for wait in (1, 3, 9, 27, None):
        try:
            r = s.get(url, headers={"Range": f"bytes={part[0]}-{part[1]}"} if part else {}, timeout=60)
            if r.status_code == 404:
                return None
            r.raise_for_status()
            return r.content
        except requests.RequestException:
            if wait is None:
                raise
            time.sleep(wait)


def read(message):
    """The hour a 6-hour total ends, and {place: inches}."""
    import eccodes as ec
    h = ec.codes_new_from_message(message)
    try:
        ni, res = ec.codes_get(h, "Ni"), ec.codes_get(h, "iDirectionIncrementInDegrees")
        grid = tuple(ec.codes_get(h, x) for x in ("latitudeOfFirstGridPointInDegrees", "longitudeOfFirstGridPointInDegrees", "jScansPositively", "units"))
        a, b = map(int, ec.codes_get(h, "stepRange", str).split("-"))
        if grid != (90.0, 0.0, 0, "kg m**-2") or b - a != 6:
            raise ValueError("not the grid or the step expected")
        v = ec.codes_get_values(h)
        return b, {p: v[round((90 - la) / res) * ni + round((lo + 360) / res)] / 25.4 for p, (la, lo) in CELL.items()}
    finally:
        ec.codes_release(h)


def one_run(job):
    import requests
    issue, m = job
    s, out, size = requests.Session(), {}, 0
    for folders in (("1-10",), ("10-16", "10-35")):      # Wednesday's runs go to day 35, in a folder of that name
        for days in folders:
            url = f"https://noaa-gefs-retrospective.s3.amazonaws.com/GEFSv12/reforecast/{issue:%Y}/{issue:%Y%m%d}00/{m}/Days:{days}/apcp_sfc_{issue:%Y%m%d}00_{m}.grib2"
            idx = get(s, url + ".idx")
            if idx is not None:
                break
        if idx is None:
            return issue, m, None, size
        rows = [x.split(":") for x in idx.decode().splitlines()]
        for i, x in enumerate(rows):
            a, b = map(int, re.match(r"(\d+)-(\d+) hour acc", x[5]).groups())
            if b - a == 6 and b in ENDS:
                raw = get(s, url, (int(x[1]), int(rows[i + 1][1]) - 1 if i + 1 < len(rows) else ""))
                size += len(raw)
                end, got = read(raw)
                if end != b:
                    raise ValueError(f"{url}: {end} h where {b} h was listed")
                out[b] = got
    return issue, m, out if tuple(sorted(out)) == ENDS else None, size


def pull(out, winters):
    out.mkdir(parents=True, exist_ok=True)
    with multiprocessing.Pool(12) as pool:
        for w in winters:
            t, size, n, gaps = time.time(), 0, 0, []
            part = out / f"{w}.part"
            with gzip.open(part, "wt", newline="") as h:
                wr = csv.writer(h)
                wr.writerow(["issue", "member", "place", *ENDS])
                for issue, m, got, k in pool.imap(one_run, [(d, m) for d in runs(w) for m in MEMBERS]):
                    size += k
                    if got is None:
                        gaps.append(f"{issue} {m}")
                        continue
                    n += 1
                    for p in CELL:
                        wr.writerow([issue, m, p, *(f"{max(0, got[b][p]):.3f}" for b in ENDS)])
            part.rename(out / f"{w}-gefsv12.csv.gz")
            print(f"{w}: {n} members' runs, {size / 1e9:.2f} GB read, {time.time() - t:.0f} s; missing: {gaps or 'none'}", flush=True)


def day_water(six_hours, start):
    """[day 0 to 13] inches of water by report day from the 6-hour totals ending at ENDS; one that straddles two days counts by its hours. Days before 2 are blank."""
    out = np.full(LAST_DAY + 1, np.nan)
    for k in range(2, LAST_DAY + 1):
        lo, hi = 24 * k + start, 24 * (k + 1) + start
        out[k] = sum(v * max(0, min(hi, e) - max(lo, e - 6)) / 6 for e, v in zip(ENDS, six_hours))
    return out


def reforecasts(data):
    """{(place, winter, issue): [day 0 to 13] mean water of the five members}; a run counts only with all five."""
    part = collections.defaultdict(list)
    for w in TEST:
        f = data / f"reforecast/{w}-gefsv12.csv.gz"
        with gzip.open(f, "rt") as h:
            rd = csv.reader(h)
            next(rd)
            for issue, _, p, *v in rd:
                if p in PLACES:
                    part[p, w, dt.date.fromisoformat(issue)].append(day_water([float(x) for x in v], DAY_START[p]))
    return {k: np.mean(v, 0) for k, v in part.items() if len(v) == len(MEMBERS)}


# ---------- from water to a call ----------
def block(k):
    return next(i for i, (a, b) in enumerate(BLOCKS) if a <= k <= b)


def factors(fc, snow):
    """{(place, winter, block): inches of snow that fell for an inch of forecast water}, from the other winters."""
    top, under = collections.Counter(), collections.Counter()
    for (p, w, issue), x in fc.items():
        for k in range(2, LAST_DAY + 1):
            got = snow[p].get(issue + D1 * (k + 1))
            if got is not None:
                top[p, w, block(k)] += got
                under[p, w, block(k)] += x[k]
    winters = sorted({w for _, w, _ in fc})
    return {(p, w, b): sum(top[p, y, b] for y in winters if y != w) / sum(under[p, y, b] for y in winters if y != w) for p in PLACES for w in winters for b in range(len(BLOCKS))}


def match(data, snow):
    """{k: (a, b)}: what the two full ensembles' average says, on average, when five American members say x inches for the trip that starts on day k: a + b x.
    From the six winters' members, six groups of five a run; forecasts against forecasts, never what fell. Five members swing more than 82, so a storm they show is trimmed to the full set's best guess, which swings a little less than the full set itself."""
    full, fac = c.forecasts(data), None
    fac = c.factors(full, snow)
    xs, ys, name = collections.defaultdict(list), collections.defaultdict(list), {"CLN": "Alta", "689:WY:SNTL": "Jackson"}
    for w in c.SIX:
        run = collections.defaultdict(dict)
        with gzip.open(data / f"ensembles/daily/{w}-gefs.csv.gz", "rt") as h:
            rd = csv.reader(h)
            next(rd)
            for issue, place, k, how, *v in rd:
                if how == "chart":
                    run[name[place], dt.date.fromisoformat(issue)][int(k)] = np.array([float(x) if x else np.nan for x in v[1:31]]).reshape(6, 5).mean(1)
        for (p, issue), days in run.items():
            for k in range(2, 12):
                y = c.call(full, fac, p, w, issue, k)
                if not np.isfinite(y) or any(j not in days for j in range(k, k + 3)):
                    continue
                x = sum(days[j] for j in range(k, k + 3)) * fac[p, w, "near" if k <= 4 else "far"][1]
                xs[k] += [float(v) for v in x if np.isfinite(v)]
                ys[k] += [y] * int(np.isfinite(x).sum())
    out = {}
    for k in xs:
        x, y = np.array(xs[k]), np.array(ys[k])
        b = float(((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum())
        out[k] = float(y.mean() - b * x.mean()), b
    return out


def calls(fc, fac, trim):
    """{(winter, issue): {(place, k): inches called for the three mornings from day k on}}, trimmed to what the full ensembles would say."""
    out = collections.defaultdict(dict)
    for (p, w, issue), x in fc.items():
        for k in range(2, LAST_DAY - 1):
            a, b = trim[k]
            out[w, issue][p, k] = a + b * sum(x[j] * fac[p, w, block(j)] for j in range(k, k + 3))
    return dict(out)


def six_said(data, snow):
    """The same for the six winters of section 21, every day's run, from the two full ensembles (section 35's calls; nothing to trim)."""
    fc = c.forecasts(data)
    fac, out = c.factors(fc, snow), collections.defaultdict(dict)
    for p, w, issue in fc:
        for k in range(2, 12):
            v = c.call(fc, fac, p, w, issue, k)
            if np.isfinite(v):
                out[w, issue][p, k] = v
    return dict(out)


def best(view, ks, issue, w):
    """(inches, place, k) of the biggest trip called for these days, first morning Dec 15 to Apr 10."""
    got = [(v, p, k) for (p, k), v in view.items() if k in ks and c.date(w, c.FIRST) <= issue + D1 * (k + 1) <= c.date(w, c.LAST)]
    return max(got, key=lambda g: (g[0], -g[2])) if got else None


# ---------- question 1: the near one or the bigger one behind it ----------
def cases(said, snow=None):
    """A trip of 12"+ called for 3 to 5 days off while a bigger one is called for 8 to 12 days off, five days behind it at least. The first such run counts; the next can come 10 days later.
    Without snow, only the calls."""
    out, skip = [], {}
    for (w, issue), view in sorted(said.items()):
        if w in skip and issue < skip[w]:
            continue
        a = best(view, NEAR, issue, w)
        b = a and best(view, [k for k in FAR if k >= a[2] + 5], issue, w)
        if not a or not b or a[0] < c.FLOOR or b[0] <= a[0]:
            continue
        skip[w] = issue + D1 * 10
        x = {"winter": w, "issue": issue, "near": a, "far": b}
        if snow:
            x["near fell"], x["far fell"] = (c.fell(snow, g[1], issue + D1 * (g[2] + 1)) for g in (a, b))
            if x["near fell"] is None or x["far fell"] is None:
                continue
            x["near usual"], x["far usual"] = (usual(snow, g[1], issue + D1 * (g[2] + 1)) for g in (a, b))
            x["far, once near"] = next((max(said[w, i][b[1], j] for j in range(k - 1, k + 2) if (b[1], j) in said[w, i]) for y, i in sorted(said) if y == w and (k := (issue - i).days + b[2]) in NEAR), None)
        out.append(x)
    return out


def skied(data):
    """{(place, first ski day)} of the storms of 20"+ that skied well by section 34's list (research-data, storm-ski/storms.csv; 2004-05 on)."""
    with open(data / "storm-ski/storms.csv") as h:
        return {({"CLN": "Alta", "JHRV": "Jackson"}[r["place"]], dt.date.fromisoformat(r["first_ski_day"])) for r in csv.DictReader(h) if r["verdict"] == "skied well"}


def usual(snow, p, d):
    """What the same dates at the same place brought in the other winters on record, read the same way."""
    w, v = c.winter(d), []
    for y in range(1975, 2026):
        if y != w and (t := c.fell(snow, p, dt.date(y, *c.FIRST) + D1 * c.at(w, d))) is not None:
            v.append(t)
    return float(np.mean(v))


def by_winter(rows, stat, winters=ALL):
    """(average of stat over the rows, its 95% range with whole winters redrawn)."""
    n = np.array([sum(r["winter"] == w for r in rows) for w in winters], float)
    s = np.array([sum(stat(r) for r in rows if r["winter"] == w) for w in winters], float)
    pick = np.random.default_rng(c.SEED).integers(0, len(winters), (c.DRAWS, len(winters)))
    got = s[pick].sum(1) / np.maximum(n[pick].sum(1), 1)
    return float(s.sum() / n.sum()), tuple(float(q) for q in np.percentile(got, (2.5, 97.5)))


def later_won(r):
    return float(r["far fell"] > r["near fell"]) + .5 * (r["far fell"] == r["near fell"])


# ---------- question 2: holding out, on real forecasts ----------
def looks(said, w):
    """[(first morning, inches called, place)]: at each run the best trip 3 to 5 days off, unless a bigger one is called within four days behind it."""
    out = []
    for (y, issue), view in sorted(said.items()):
        if y != w:
            continue
        a = best(view, NEAR, issue, w)
        b = a and best(view, [k for k in range(a[2] + 1, a[2] + 5)], issue, w)
        if a and not (b and b[0] > a[0]):
            out.append((issue + D1 * (a[2] + 1), a[0], a[1]))
    return out


def call_pairs(said, snow, winters):
    """[(winter, first morning, inches called, inches that fell)], every look."""
    return [(w, d, v, t) for w in winters for d, v, p in looks(said, w) if (t := c.total(snow[p], d)) is not None]


def play(w, said, snow, k, need, honest):
    """The chases taken in winter w: [(first morning, expected, fell)]. need(morning, chases left) -> inches a trip must be expected to bring."""
    out, skip = [], None
    for d, v, p in looks(said, w):
        fell = c.total(snow[p], d)
        if len(out) == k or fell is None or (skip and d < skip):
            continue
        e = honest[0] + honest[1] * v
        if e > c.FLOOR and e >= need(c.at(w, d), k - len(out)):
            out.append((d, e, fell))
            skip = d + D1 * 5
    return out


def holding_out(said, snow, outside, winters, k, seed=c.SEED):
    """{way: [worth in each test winter]}, the chases of the falling bar, and the fixed bars. The bars come from trips of winters outside the test, seen through calls that miss as the other test winters' calls did."""
    pairs = call_pairs(said, snow, winters)
    last = max(max(max(t) for t in outside.values()), c.at(2000, c.date(2000, c.LAST)))
    pay, took, ones = collections.defaultdict(list), [], []
    for w in winters:
        ps = [p for p in pairs if p[0] != w]
        honest = c.line(ps)
        copies = [t for v in c.as_called(outside, ps, seed).values() for t in v]
        fall, one = c.bars(copies, k, last=last), c.fixed_bar(copies, k)
        ones.append(one)
        ways = {"Falling bar": lambda i, left: fall[left - 1, i], "One fixed bar": lambda i, left: one}
        ways |= {f'{b}"': (lambda i, left, b=b: b) for b in (12, 14, 16, 18, 20, 22, 24, 26, 28, 30)}
        for way, need in ways.items():
            got = play(w, said, snow, k, need, honest)
            pay[way].append(sum(c.worth(x[2]) for x in got))
            if way == "Falling bar":
                took += [(w, *x) for x in got]
    return {way: np.array(v) for way, v in pay.items()}, took, ones


def say_holding(d):
    """d: the falling bar's lead in each winter. The 95% range decides the word; if the 99% one doesn't clear 0 as well, it is said as thin."""
    r, wide = c.span(d), c.wide(d)
    if r[0] > 0:
        return "On real forecasts, holding out beats going at the first 20 inches" + ("" if wide[0] > 0 else ", but thinly")
    if r[1] < 0:
        return "On real forecasts, holding out does worse than going at the first 20 inches" + ("" if wide[1] < 0 else ", but thinly")
    return "Not shown"


# ---------- question 3: did the winter's best stand out while it was still ahead ----------
def stood_out(said, snow, winters):
    """For each winter's three biggest trips, at the run that had it 3 to 5 days off and the first that had it 8 to 12: what was called for it there (best start within a day),
    and the biggest thing called anywhere in view more than two days away from it."""
    out = []
    for w in winters:
        top = sorted(c.trips(c.on_offer(snow, w)).items(), key=lambda x: -x[1][0])[:3]
        for rank, (d, (size, p)) in enumerate(top, 1):
            for name, (lo, hi) in (("3 to 5", (3, 5)), ("8 to 12", (8, 12))):
                issue = next((i for y, i in sorted(said) if y == w and lo <= (d - i).days <= hi), None)
                if issue is None:
                    continue
                view, k = said[w, issue], (d - issue).days - 1
                own = max(view[p, j] for j in (k - 1, k, k + 1) if (p, j) in view)
                other = max((v for (_, j), v in view.items() if abs(j - k) > 2), default=0)
                out.append({"winter": w, "rank": rank, "size": size, "off": name, "own": own, "other": other})
    return out


# ---------- the page ----------
def f1(x):
    return f"{x:.1f}"


def skied_line(rows, well):
    """How the two of each case skied. Alta behind Alta only: the list judges Jackson more kindly, so the two places can't be set side by side."""
    got = [tuple(any((x[w][1], x["issue"] + D1 * (x[w][2] + 1 + j)) in well for j in (-1, 0, 1)) for w in ("near", "far")) for x in rows]
    return f"- Skied well (a storm of 20\"+ on section 34's list, starting within a day; Alta behind Alta, {len(got)} cases): " + ", ".join(
        f"{name} {got.count(want)}" for name, want in (("both", (True, True)), ("only the near one", (True, False)), ("only the later one", (False, True)), ("neither", (False, False)))) + "."


def rng_text(r, d=1):
    return f"{r[0]:+.{d}f} to {r[1]:+.{d}f}"


def load_all(data):
    snow, _ = c.load(data)
    old, winters, _ = c.old_snow(data, snow)
    both = {p: {**{d: v for d, v in old[p].items() if c.winter(d) < c.WINTERS[0]}, **{d: v for d, v in snow[p].items() if p == "Jackson" or c.winter(d) >= c.WINTERS[0]}} for p in PLACES}
    fc = reforecasts(data)
    trim = match(data, snow)
    outside = {w: {c.at(w, d): v for d, (v, _) in c.trips(c.on_offer(both, w)).items()} for w in (*winters, *c.WINTERS) if w not in TEST}
    return both, fc, trim, outside


def said_by(fc, snow, trim):
    return calls(fc, factors(fc, snow), trim)


def counts(data):
    snow, fc, trim, outside = load_all(data)
    said = said_by(fc, snow, trim)
    rows = cases({**said, **six_said(data, snow)})
    n, where = collections.Counter(x["winter"] for x in rows), collections.Counter((x["near"][1], x["far"][1]) for x in rows)
    out = [f"{len(TEST)} winters, {len(said)} runs with all five members (of {sum(len(runs(w)) for w in TEST)}); {len(outside)} winters outside the test for the bars",
           "Trim, day of the first morning's report less one: full ensembles' call = a + b x five members' call: " + "; ".join(f"{k}: {a:.1f} + {b:.2f}x" for k, (a, b) in sorted(trim.items())),
           f"Question 1: {sum(n.values())} cases ({sum(n[w] for w in TEST)} in the 18 winters, {sum(n[w] for w in c.SIX)} in the six), {min(n[w] for w in ALL)} to {max(n.values())} a winter; a quarter bigger or more {sum(x['far'][0] >= FLASHY * x['near'][0] for x in rows)}; near then later: " + ", ".join(f"{a} then {b} {v}" for (a, b), v in where.most_common()),
           f"Question 2: {sum(len(looks(said, w)) for w in TEST)} looks"]
    return out


def score(data):
    snow, fc, trim, outside = load_all(data)
    said = said_by(fc, snow, trim)
    out = ["# The good storm passed over for a bigger one, and holding out on real forecasts", "",
           f"Rules: `research/PLAN.md` section 37. Script: `research/passed_over.py`. {len(TEST)} winters: 2000-01 to 2002-03 and 2004-05 to 2018-19. Inches of snow in three mornings at the Collins stake and Rendezvous Bowl. Question 1 also reads the six winters from 2020-21. 95% ranges, whole winters redrawn.", ""]
    rows = cases({**said, **six_said(data, snow)}, snow)
    share, r = by_winter(rows, later_won)
    gain, g = by_winter(rows, lambda x: x["far fell"] - x["near fell"])
    word = c.say_episodes(len(rows), r)
    out += [f"## 1. A decent trip 3 to 5 days off, a bigger one 8 to 12 days off: **{word}**", "", f"- {len(rows)} cases."]
    if word != "Counts only":
        still = [x for x in rows if x["far, once near"] is not None]

        def mean(f):
            return np.mean([f(x) for x in rows])
        out += [f"- The later one brought more in {share:.0%} of them ({r[0]:.0%} to {r[1]:.0%}).",
                f"- Called / fell: the near one {f1(mean(lambda x: x['near'][0]))}\" / {f1(mean(lambda x: x['near fell']))}\"; the later one {f1(mean(lambda x: x['far'][0]))}\" / {f1(mean(lambda x: x['far fell']))}\". Later less near: {gain:+.1f} ({rng_text(g)}).",
                f"- The same dates and places in other winters brought {f1(mean(lambda x: x['near usual']))}\" and {f1(mean(lambda x: x['far usual']))}\".",
                f"- Once the later one was 3 to 5 days off it was still called for 12\"+, at that place within a day of that date, in {np.mean([x['far, once near'] >= 12 for x in still]):.0%}, and for as much as the near one had been in {np.mean([x['far, once near'] >= x['near'][0] for x in still]):.0%} (of {len(still)}).",
                "- Fell 20\"+: " + ", ".join(f"{name} {sum((x['near fell'] >= 20, x['far fell'] >= 20) == want for x in rows)}" for name, want in (("both", (True, True)), ("only the near one", (True, False)), ("only the later one", (False, True)), ("neither", (False, False)))) + ".",
                "- The same share, by itself (description): " + "; ".join(f"{name} {np.mean([later_won(x) for x in v]):.0%} of {len(v)}" for name, v in (
                    ("the 18 winters", [x for x in rows if x["winter"] in TEST]), ("the six", [x for x in rows if x["winter"] in c.SIX]),
                    ("later one a quarter bigger or more", [x for x in rows if x["far"][0] >= FLASHY * x["near"][0]]), ("less than that", [x for x in rows if x["far"][0] < FLASHY * x["near"][0]]),
                    *((f"later one at {p}", [x for x in rows if x["far"][1] == p]) for p in PLACES)) if v) + ".",
                skied_line([x for x in rows if x["near"][1] == x["far"][1] == "Alta" and x["winter"] >= 2004], skied(data)),
                f"- Under 12\": the near one {mean(lambda x: x['near fell'] < 12):.0%}, the later one {mean(lambda x: x['far fell'] < 12):.0%}.", "",
                "| Run | Near: called, fell | Later: called, fell |", "|---|---|---|",
                *(f"| {x['issue']} | {x['near'][1]}, {x['near'][2] + 1} days off: {x['near'][0]:.0f}\", {x['near fell']:.0f}\" | {x['far'][1]}, {x['far'][2] + 1} days off: {x['far'][0]:.0f}\", {x['far fell']:.0f}\" |" for x in rows)]
    out += ["", "## 2. Holding out, on real forecasts", ""]
    for k in (2, 1, 3):
        pay, took, ones = holding_out(said, snow, outside, TEST, k)
        d = pay["Falling bar"] - pay['20"']
        r, r1 = c.span(d), c.span(pay["Falling bar"] - pay["One fixed bar"])
        again = [(q["Falling bar"] - q['20"']).mean() for q in (holding_out(said, snow, outside, TEST, k, c.SEED + i)[0] for i in range(1, 5))]
        out += [f"### {k} chase{'s' * (k > 1)}{' (main)' if k == 2 else ''}: **{say_holding(d)}**", "",
                f"- Falling bar over the first 20\" expected: {d.mean():+.1f} a winter ({rng_text(r)}; 99%: {rng_text(c.wide(d))}; with the misses drawn four other ways {min(again):+.1f} to {max(again):+.1f}), ahead in {(d > 0).sum()}, level in {(d == 0).sum()}, behind in {(d < 0).sum()}.",
                f"- Over one fixed bar ({min(ones)} to {max(ones)}\"): {(pay['Falling bar'] - pay['One fixed bar']).mean():+.1f} ({rng_text(r1)}).",
                f"- Its trips: {len(took)}, expected {f1(np.mean([x[2] for x in took]))}\", brought {f1(np.mean([x[3] for x in took]))}\" on average, 20\"+ in {np.mean([x[3] >= 20 for x in took]):.0%}, under 12\" in {np.mean([x[3] < 12 for x in took]):.0%}.", "",
                "| " + " | ".join(pay) + " |", "|" + "---|" * len(pay), "| " + " | ".join(f1(v.mean()) for v in pay.values()) + " |", ""]
    out += ["## 3. Did the winter's three biggest trips stand out while they were still ahead?", "", "| Days off | Trips | Called for it: middle (1 in 10 under, 1 in 10 over) | Called 12\"+ | Called 20\"+ | Something else in view looked bigger |", "|---|---|---|---|---|---|"]
    seen = stood_out(said, snow, TEST)
    for name in ("3 to 5", "8 to 12"):
        for ranks, label in (((1, 2, 3), name), ((1,), f"{name}, the biggest alone")):
            v = [x for x in seen if x["off"] == name and x["rank"] in ranks]
            own = np.array([x["own"] for x in v])
            lo, mid, hi = np.percentile(own, (10, 50, 90))
            out.append(f"| {label} | {len(v)} | {mid:.0f}\" ({lo:.0f} to {hi:.0f}) | {np.mean(own >= 12):.0%} | {np.mean(own >= 20):.0%} | {np.mean([x['other'] > x['own'] for x in v]):.0%} |")
    out += ["", "What a call brought, every look and every place:", "", "| Called | 3 to 5 days off: times, brought, 20\"+ | 8 to 12 days off: times, brought, 20\"+ |", "|---|---|---|"]
    for lo, hi in ((12, 16), (16, 20), (20, 26), (26, 99)):
        cells = []
        for ks in (NEAR, FAR):
            v = [t for (w, i), view in said.items() if (g := best(view, ks, i, w)) and lo <= g[0] < hi and (t := c.total(snow[g[1]], i + D1 * (g[2] + 1))) is not None]
            cells.append(f"{len(v)}, {np.mean(v):.0f}\", {np.mean([x >= 20 for x in v]):.0%}" if v else "0")
        out.append(f"| {lo}\" to {hi}\" | " + " | ".join(cells) + " |" if hi < 99 else f"| {lo}\"+ | " + " | ".join(cells) + " |")
    return out


# ---------- invented winters ----------
def invent(rng, skill=(.9, .75, .5, .25), winters=TEST, spread=.35):
    """Winters of storms (chase_bar.invent) and calls for them: each day's water is part truth, part another winter's weather on that date, times luck. skill: the true part on days 2-3, 4-6, 7-9, 10-13."""
    every = sorted({*winters, *range(1976, 2000), *range(2019, 2026)})
    snow = c.invent(rng, .15, every)
    fc = {}
    for w in winters:
        for issue in runs(w):
            y = int(rng.choice([v for v in winters if v != w]))
            for p in PLACES:
                x = np.full(LAST_DAY + 1, np.nan)
                for k in range(2, LAST_DAY + 1):
                    d = issue + D1 * (k + 1)
                    s = skill[0 if k <= 3 else 1 if k <= 6 else 2 if k <= 9 else 3]
                    other = snow[p].get(c.date(y, (d.month, min(d.day, 28))), 0.0)
                    x[k] = (s * snow[p].get(d, 0.0) + (1 - s) * other) / 12 * rng.lognormal(0, spread)
                fc[p, w, issue] = x
    return snow, fc, {w: {c.at(w, d): v for d, (v, _) in c.trips(c.on_offer(snow, w)).items()} for w in every if w not in winters}


NO_TRIM = {k: (0.0, 1.0) for k in range(2, 12)}
LIKE_REAL = dict(zip(range(2, 12), ((.8, .90), (1.0, .89), (1.3, .87), (1.6, .81), (1.9, .78), (2.4, .71), (3.0, .66), (3.4, .61), (4.0, .55), (4.6, .49))))      # what `match` gives


def one_try(job):
    name, skill, seed = job
    rng = np.random.default_rng(seed)
    snow, fc, outside = invent(rng, skill)
    said = said_by(fc, snow, LIKE_REAL)
    rows = cases(said, snow)
    r = by_winter(rows, later_won)[1] if rows else (0, 1)
    pay, _, _ = holding_out(said, snow, outside, TEST, 2)
    d = pay["Falling bar"] - pay['20"']
    return name, len(rows), c.say_episodes(len(rows), r), by_winter(rows, later_won)[0] if rows else np.nan, d.mean(), d.std(ddof=1), c.span(d), say_holding(d)


def tries(n=60):
    kinds = {"Good near and far": (.95, .9, .8, .7), "As today, about": (.9, .75, .5, .25), "Far part worthless": (.9, .75, .1, 0), "No skill at all": (0, 0, 0, 0)}
    with multiprocessing.Pool() as pool:
        got = pool.map(one_try, [(name, s, 100 + i) for name, s in kinds.items() for i in range(n)])
    print("| Invented forecasts | Cases a set | Later one brought more | Reads: later / nearer / not decided / counts only | Holding out over the first 20\": average lead, its spread by winter | Reads: beats / beats, thinly / worse, either way / not shown | 95% range holds the average lead |")
    print("|---|---|---|---|---|---|---|")
    for name in kinds:
        g = [x for x in got if x[0] == name]
        words = [sum(x[2] == w for x in g) / n for w in ("The later, bigger one usually won", "The nearer one usually won", "Not decided", "Counts only")]
        lead = np.mean([x[4] for x in g])
        read = [np.mean([x[7].endswith("beats going at the first 20 inches") for x in g]), np.mean(["beats" in x[7] and "thinly" in x[7] for x in g]), np.mean(["worse" in x[7] for x in g])]
        print(f"| {name} | {np.mean([x[1] for x in g]):.0f} | {np.nanmean([x[3] for x in g]):.0%} | {' / '.join(f'{v:.0%}' for v in words)} | {lead:+.1f}, {np.mean([x[5] for x in g]):.0f} | {read[0]:.0%} / {read[1]:.0%} / {read[2]:.0%} / {1 - sum(read):.0%} | {np.mean([x[6][0] <= lead <= x[6][1] for x in g]):.0%} |")


def main(argv):
    if argv[1:] == ["tries"]:
        return tries()
    if len(argv) < 3 or argv[1] not in ("pull", "counts", "score"):
        sys.exit(__doc__)
    if argv[1] == "pull":
        return pull(pathlib.Path(argv[2]), list(map(int, argv[3:])) or TEST)
    data = pathlib.Path(argv[2])
    if argv[1] == "counts":
        return print("\n".join(counts(data)))
    if "--reviewed" not in argv or len(argv) < 5:
        sys.exit("The rules (research/PLAN.md section 37) are reviewed before any result is read: score DATA OUT.md --reviewed once they are.")
    pathlib.Path(argv[3]).write_text("\n".join(score(data)) + "\n")


if __name__ == "__main__":
    main(sys.argv)
