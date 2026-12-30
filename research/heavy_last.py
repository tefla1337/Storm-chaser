#!/usr/bin/env python3
"""Is new snow heavy when the storm's LAST 12 hours were mild, rather than its whole 24 (pipeline/app_days.py, heavy())? Rules: research/PLAN.md section 84.

Usage (DATA: a checkout of the research-data branch; COOP: a folder for the observers' records):
    heavy_last.py pull COOP                     the observers' daily snow and water (NWS co-op stations, ACIS, public, seconds)
    heavy_last.py count DATA COOP               how many days there are and how often the two rules part, no result
    heavy_last.py tries DATA COOP               what the reading can see, on invented ratios
    heavy_last.py read DATA COOP --reviewed     the reading
Needs numpy. Under a minute each.
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import sys
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import app_days as ad  # noqa: E402
import storm_ski as ski  # noqa: E402

D1, H = dt.timedelta(1), dt.timedelta(hours=1)
# the observer and the model's point beside it
COOP = {"Winter Park": ("059175", "CABTP"), "Climax, by Copper": ("051660", "SCEC2"), "Steamboat Springs": ("057936", "STORM")}
SNOW, WATER = 4, .15          # inches on the observer's morning, about a 6" report at the resort; enough water for a ratio to mean something
FULL = 1                      # mm in 6 h that counts whole, as the app's share of wet members does near 1
LINE = ad.HEAVY_C
DRY = .5                      # the last two steps' weights together: under this the storm was over, and its own temperature stands
GAIN = .02                    # in rank match: the smallest gain worth a change
HALVES = 2015                 # winters before and from this one
DRAWS, SEED = 2000, 84


def pull(out):
    out.mkdir(parents=True, exist_ok=True)
    for name, (sid, _) in COOP.items():
        ask = {"sid": sid, "sdate": "2004-11-01", "edate": "2026-04-30", "elems": [{"name": "snow"}, {"name": "pcpn"}], "meta": ["name", "ll", "elev"]}
        r = urllib.request.Request("https://data.rcc-acis.org/StnData", json.dumps(ask).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=60) as f:
            (out / f"{sid}.json").write_bytes(f.read())
        print(name, "ok")


def steps(runs, day):
    """[(700 mb C, weight)] of the four 6 h steps that end at 18z, 00z, 06z and 12z before the report of `day`, or None. The newest 00z run before each, within 48 hours."""
    out = []
    for h in (18, 12, 6, 0):
        t = ski.utc(day, 12) - h * H
        for back in range(3):
            d = t.date() - back * D1
            n = (t - ski.utc(d, 0)) // H
            if 0 < n <= 48 and d in runs and n in runs[d]["t"] and n in runs[d]["p"]:
                out.append((runs[d]["t"][n], min(1., max(0., runs[d]["p"][n]) / FULL)))
                break
        else:
            return None
    return out


def mean(x):
    w = sum(b for _, b in x)
    return sum(a * b for a, b in x) / w if w else np.nan


def air(x):
    """(the whole storm's temperature, its last 12 hours'); a last half with hardly any snow leaves the storm's own."""
    all_ = mean(x)
    return all_, all_ if sum(b for _, b in x[2:]) < DRY else mean(x[2:])


def days(data, coop):
    """[(place, day, winter, whole C, last C, inches per inch of water, a run from the day before the report?)]"""
    runs, out = ski.load_runs(data / "storm-ski"), []
    for name, (sid, site) in COOP.items():
        for d, s, p in json.loads((coop / f"{sid}.json").read_text())["data"]:
            day = dt.date.fromisoformat(d)
            try:
                s, p = float(s), float(p)
            except ValueError:                      # M, T, or a sum of several days (A)
                continue
            if day.month in (11, 12, 1, 2, 3, 4) and s >= SNOW and p >= WATER and (x := steps(runs[site], day)) and not np.isnan(mean(x)):
                out.append((name, day, ski.winter(day), *air(x), s / p, day - D1 in runs[site]))
    return out


def count(data, coop):
    for name in COOP:
        x = [r for r in days(data, coop) if r[0] == name]
        a, b = (np.array([r[k] for r in x]) > LINE for k in (3, 4))
        print(f"{name}: {len(x)} mornings, {len({r[2] for r in x})} winters; whole says heavy {a.mean():.0%}, last says heavy {b.mean():.0%}; "
              f"heavy only by the whole {(a & ~b).sum()}, only by the last {(b & ~a).sum()}; the two within 1 C on {np.mean([abs(r[3] - r[4]) < 1 for r in x]):.0%}")


def share(heavy, dense, place, w):
    """How often the denser of two mornings at one place has the word heavy and the other not, the same word counting half; the mean of the places. w: how often each morning counts."""
    out = []
    for p in np.unique(place):
        a, b = (place == p) & dense, (place == p) & ~dense
        if w[a].sum() and w[b].sum():
            out.append((1 + np.average(heavy[a], weights=w[a]) - np.average(heavy[b], weights=w[b])) / 2)
    return np.mean(out)


def redrawn(winters):
    """One set of counts a draw: whole winters drawn again, all places together."""
    g, y = np.random.default_rng(SEED), np.unique(winters)
    for _ in range(DRAWS):
        yield np.bincount(g.integers(len(y), size=len(y)), minlength=len(y))[np.searchsorted(y, winters)]


def third(ratio, place):
    """Is each morning in its own station's densest third?"""
    out = np.zeros(len(ratio), bool)
    for p in np.unique(place):
        i = place == p
        out[i] = ratio[i] <= np.quantile(ratio[i], 1 / 3)
    return out


def order(ratio, place):
    """Each morning's place among its own station's, 0 the densest snow, 1 the lightest."""
    out = np.zeros(len(ratio))
    for p in np.unique(place):
        i = place == p
        out[i] = (ratio[i][:, None] > ratio[i]).mean(1) + (ratio[i][:, None] == ratio[i]).mean(1) / 2
    return out


def parted(whole, last, rank, winters, draws=DRAWS):
    """(where the mornings only the whole storm calls heavy lie between those both rules call heavy, 0, and those neither does, 1; its 5% and 95%; the gap between the two ends and its 5%)."""
    def one(w):
        only, both, none = (np.average(rank[k], weights=w[k]) if w[k].sum() else np.nan for k in (whole & ~last, whole & last, ~whole & ~last))
        return (only - both) / (none - both), none - both
    d = np.array([one(w) for _, w in zip(range(draws), redrawn(winters))])
    at, gap = one(np.ones(len(rank)))
    return at, *np.nanquantile(d[:, 0], (.05, .95)), gap, np.nanquantile(d[:, 1], .05)


def closer(a, b, rank, place, winters, draws=DRAWS):
    """How much closer the snow's order follows the last 12 hours' temperature (b) than the whole storm's (a): the difference of the two rank matches, each the mean of the stations, colder with lighter counted as a match; its 5% and 95%; the two matches."""
    ra, rb = (1 - order(x, place) for x in (a, b))
    def one(w):
        out = []
        for p in np.unique(place):
            i = place == p
            c = np.cov(np.stack([rank[i], ra[i], rb[i]]), aweights=w[i] + 0.)
            sd = np.sqrt(np.diag(c))
            out.append((c[0, 1] / sd[0] / sd[1], c[0, 2] / sd[0] / sd[2]))
        return np.mean(out, 0)
    m = one(np.ones(len(rank)))
    d = [np.subtract(*one(w)[::-1]) for _, w in zip(range(draws), redrawn(winters))]
    return m[1] - m[0], *np.quantile(d, (.05, .95)), *m


def both(a, b, rank, place, winters):
    """closer()'s gain in the older and the newer winters."""
    return [closer(a[i], b[i], rank[i], place[i], winters[i], 1)[0] for i in (winters < HALVES, winters >= HALVES)]


def verdict(c, q, halves):
    """Section 84's words for reading 1: c from closer(), q from parted(), halves from both()."""
    if c[0] >= GAIN and c[1] > 0 and min(halves) > 0 and q[0] >= .5:
        return "the last hours do better"
    return "the whole storm does better" if c[2] < 0 else "can't tell"


def against(whole, last, dense, place, winters):
    """(whole's share, last's, gain, 5% and 95% of the gain, part of the draws with a gain over 0)"""
    one = np.ones(len(place))
    a, b = (share(x, dense, place, one) for x in (whole, last))
    d = np.array([share(last, dense, place, w) - share(whole, dense, place, w) for w in redrawn(winters)])
    return a, b, b - a, *np.nanquantile(d, (.05, .95)), np.mean(d > 0)


def tell(label, x):
    print(f"{label}: whole {x[0]:.1%}, last {x[1]:.1%}, gain {100 * x[2]:+.1f} points ({100 * x[3]:+.1f} to {100 * x[4]:+.1f}), ahead in {x[5]:.0%} of draws")


def columns(data, coop):
    x = days(data, coop)
    return [np.array([r[k] for r in x]) for k in range(7)]


def rated(data):
    """[(place, winter, whole C, last C, rating)]: the fresh days with a blind rating of what people wrote (all read before: a guard, not a test)."""
    import colorado_days as co
    runs, out = ski.load_runs(data / "storm-ski"), []
    snow = {p: co.Mountain(data, p).snow for p in co.GAUGE} | {p: ski.Place(data / "storm-ski", p).snow for p in ("CLN", "JHRV")}
    for site, name in (("CLN", ""), ("CLN", "rest_"), ("JHRV", "jackson_"), (None, "colorado_")):
        key = {r["id"]: r for r in csv.DictReader(open(data / "storm-ski" / f"{name}words_key.csv"))}
        for r in csv.DictReader(open(data / "storm-ski" / f"{name}ratings.csv")):
            if r["rating"] in ("", "-"):
                continue
            k = key[r["id"]]
            p, D = site or k["place"], dt.date.fromisoformat(k["day"])
            top = D if D in snow[p] and snow[p][D][0] >= ski.LAYER else D - D1          # a dusting: the snow of the report before, as the app has it
            if (x := steps(runs[p], top)) and not np.isnan(mean(x)):
                out.append((p, ski.winter(D), *air(x), float(r["rating"])))
    return out


def rode(heavy, score, place, w):
    """How often the better-rated of two days at one place is the one not called heavy, same word half; places added up."""
    won = n = 0.
    for p in np.unique(place):
        i = place == p
        z = np.sign(score[i][:, None] - score[i]) > 0
        h = heavy[i].astype(float)
        k = z * (w[i][:, None] * w[i])
        won, n = won + (k * (1 + h - h[:, None]) / 2).sum(), n + k.sum()
    return won / n


def read(data, coop):
    place, _, winters, a, b, ratio, fresh = columns(data, coop)
    whole, last, dense = a > LINE, b > LINE, third(ratio, place)
    print("1. MEASURED RATIO")
    rank = order(ratio, place)
    for n, i in (("all three", place != ""), *((p, place == p) for p in COOP)):
        c, q = closer(a[i], b[i], rank[i], place[i], winters[i]), parted(whole[i], last[i], rank[i], winters[i])
        print(f"{n}: rank match with the whole storm's temperature {c[3]:.3f}, the last 12 hours' {c[4]:.3f}, gain {c[0]:+.3f} ({c[1]:+.3f} to {c[2]:+.3f}); the {(whole & ~last & i).sum()} mornings only the whole storm "
              f"calls heavy lie at {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f}) between heavy (0) and not (1), ends {q[3]:.2f} apart")
        if n == "all three":
            half = both(a, b, rank, place, winters)
            print(f"    older winters {half[0]:+.3f}, newer {half[1]:+.3f}. READING: {verdict(c, q, half)}")
    print("beside, no reading: the gain where the air's run started " + ", ".join(f"{n} before the report ({k.sum()} mornings) {closer(a[k], b[k], rank[k], place[k], winters[k], 1)[0]:+.3f}" for n, k in (("the day", fresh), ("two days", ~fresh))))
    own = order(ratio, np.array([f"{p}{y}" for p, y in zip(place, winters)]))
    print(f"beside, no reading: ratios ranked inside each station's own winter: gain {closer(a, b, own, place, winters, 1)[0]:+.3f}")
    print("beside, no reading: the word right, of two mornings")
    tell("all three", against(whole, last, dense, place, winters))
    for p in COOP:
        i = place == p
        tell(f"  {p} ({i.sum()})", against(whole[i], last[i], dense[i], place[i], winters[i]))
    for line in (LINE - 1, LINE + 1):
        tell(f"  beside: line {line} C", against(a > line, b > line, dense, place, winters))
    tell("  beside: heavy is under 11 to 1", against(whole, last, ratio < ad.HEAVY_RATIO, place, winters))
    for n, x in (("whole", a), ("last", b)):
        print(f"  beside: rank of ratio with the {n} temperature " + ", ".join(f"{p} {ski.rank(x[place == p], ratio[place == p]):+.2f}" for p in COOP))
    print("the mornings by what the two rules call them: mornings, middle ratio, part in the densest third, part under 11 to 1")
    for p in (*COOP, None):
        i = place == p if p else np.ones(len(place), bool)
        for n, k in (("both heavy", whole & last), ("heavy only by the whole", whole & ~last), ("heavy only by the last", last & ~whole), ("neither", ~whole & ~last)):
            k = k & i
            if k.any():
                print(f"  {p or 'all'}, {n}: {k.sum()}, {np.median(ratio[k]):.1f}, {dense[k].mean():.0%}, {(ratio[k] < ad.HEAVY_RATIO).mean():.0%}")
    x = rated(data)
    place, winters, a, b, score = (np.array([r[k] for r in x]) for k in range(5))
    print("2. HOW IT RODE (a guard: these ratings were read before)")
    sets = (("Colorado", np.isin(place, ["CABTP", "SCEC2", "STORM"])), ("Alta and Jackson", np.isin(place, ["CLN", "JHRV"])), ("all", np.ones(len(place), bool)))
    for n, i in sets:
        h1, h2, s, p = a[i] > LINE, b[i] > LINE, score[i], place[i]
        d = np.array([rode(h2, s, p, w) - rode(h1, s, p, w) for w in redrawn(winters[i])])
        one = np.ones(i.sum())
        u, v = rode(h1, s, p, one), rode(h2, s, p, one)
        tell(f"{n} ({i.sum()})", (u, v, v - u, *np.nanquantile(d, (.05, .95)), np.mean(d > 0)))
        for m, k in (("both heavy", h1 & h2), ("heavy only by the whole", h1 & ~h2), ("neither", ~h1 & ~h2)):
            print(f"  {m}: {k.sum()} days, average rating {s[k].mean() if k.any() else np.nan:.2f}")


def tries(data, coop):
    """Invented ratios on the real days and temperatures: the ratio follows one of the two, as closely as a rank match of about 0.3, 0.45 or 0.6, or follows nothing."""
    place, _, winters, a, b, *_ = columns(data, coop)
    g = np.random.default_rng(SEED)
    for who, x in (("the last 12 hours", b), ("the whole storm", a), ("both alike", (a + b) / 2), ("neither", None)):
        for r in (.3, .45, .6) if x is not None else (0,):
            told, got = collections.Counter(), []
            for _ in range(100):
                noise = g.normal(size=len(place))
                y = noise if x is None else -r * (x - x.mean()) / x.std() + (1 - r * r) ** .5 * noise
                q = parted(a > LINE, b > LINE, order(y, place), winters, 1)
                c = closer(a, b, order(y, place), place, winters, 100)
                got.append((c[0], q[0]))
                told[verdict(c, q, both(a, b, order(y, place), place, winters))] += 1
            print(f"ratio follows {who}, match {r}: middle gain in match {np.median(got, 0)[0]:+.3f}, middle place {np.median(got, 0)[1]:.2f}; " + ", ".join(f"{k} {v / 100:.0%}" for k, v in told.most_common()))


if __name__ == "__main__":
    what, *p = sys.argv[1:]
    p = [pathlib.Path(x) for x in p if not x.startswith("--")]
    if what == "read" and "--reviewed" not in sys.argv:
        sys.exit("the rules are read by a second model first: --reviewed")
    {"pull": pull, "count": count, "tries": tries, "read": read}[what](*p)
