#!/usr/bin/env python3
"""Does wind make Alta's snow stake read low (or high) for the water that fell? Rules, words and limits: research/PLAN.md section 106. One-off.

Usage:
    wind_stake.py pull    WORK            hourly gauges, the village observer; `alta_ratio_fit.py pull WORK 0|1|2` first, for the balloons
    wind_stake.py table   WORK BOARDS...  WORK/boards106.csv, one row a 12-hour board, dry ones too (BOARDS: Utah's two Collins files, see alta_ratio_fit.py)
    wind_stake.py counts  WORK            how many boards, storms and hours, and the wind lines: opens no amount at the stake
    wind_stake.py trial   WORK            how often each word comes up on invented stakes, with and without a planted loss
    wind_stake.py read    WORK --reviewed the one read at Alta (its gauges turned out unfit: section 106, "What broke")
    wind_stake.py gaugecheck WORK         why the gauges were no good for this: how their hours go beside their snow pillows
    wind_stake.py mended  WORK --reviewed the same words on Snowbird's snow pillow and the village observer (section 106, "What broke")
    wind_stake.py stakewind WORK          wind at the stake itself, last winter (WORK/cln, WORK/climo.csv): wind only
    wind_stake.py elsewhere WORK DATA PRIVATE --reviewed     Jackson and Colorado, descriptions (DATA: a research-data checkout; PRIVATE: the reports' folder). Prints totals and shares, never a day's amount.

Clocks: a board is named by when it starts, MST. SNOTEL's hours are PST all year, one hour behind. Needs numpy.
"""
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import pathlib
import sys
import urllib.request

import numpy as np

HOME = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HOME), str(HOME.parent / "pipeline")]
import alta_ratio_fit as arf  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import storm_map_west as smw  # noqa: E402

H, MPH = dt.timedelta(hours=1), 2.2369363
GAUGES = {"snowbird": ("766",), "north": ("628", "366")}      # Snowbird's; Mill-D North and Brighton averaged, one canyon north
OTHER = {"snowbird": "north", "north": "snowbird"}
WINTERS = tuple(range(2004, 2024))
ENOUGH = .2            # inches of water, stake and gauge added up: a board counts from here
MILD = -10.            # C, 400 m above the stake: the cut between the two temperature groups
FLOWS = {"south": (135, 225), "west": (225, 290), "north": (290, 45)}
CALM_WIND = (11., 18.)     # m/s: Utah's two wind terms are held here, so that wind can't hide inside the ratio
WETTER = np.log2(.92)      # 8% less snow an inch for each doubling of water (section 24)
SMALL, WIDE, HALF, BIG_MORNING, NOTHING, SHARE = .10, .20, .5, .3, 1., .10
DRAWS, SEED = 2000, 20261231
AWDB = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets={}:{}:SNTL&elements=PREC,WTEQ&duration=HOURLY&beginDate={}%2000:00&endDate={}%2023:00"
COLORADO = {"Winter Park": ("335", "0CO"), "Copper Mountain": ("415", "CCU"), "Arapahoe Basin": ("505", "CAABT")}


# ---------- the pull ----------
def pull(work):
    (work / "snotel").mkdir(exist_ok=True)
    jobs = [(s, "UT", y) for y in WINTERS for s in ("766", "628", "366")] + [(s, "CO", y) for y in range(2020, 2026) for s, _ in COLORADO.values()]
    def one(job):
        s, state, y = job
        f, rows = work / "snotel" / f"{s}_{y}.csv", collections.defaultdict(dict)
        if f.exists():
            return
        for a, b in ((f"{y}-10-31", f"{y + 1}-01-31"), (f"{y + 1}-02-01", f"{y + 1}-05-01")):
            for e in json.loads(arf.get(AWDB.format(s, state, a, b)))[0]["data"]:
                if e["stationElement"]["ordinal"] == 1:
                    for v in e["values"]:
                        rows[v["date"]][e["stationElement"]["elementCode"]] = v.get("value")
        with open(f, "w", newline="") as o:
            w = csv.writer(o)
            w.writerow(["pst", "PREC", "WTEQ"])
            w.writerows([t, r.get("PREC"), r.get("WTEQ")] for t, r in sorted(rows.items()))

    with cf.ThreadPoolExecutor(3) as pool:
        list(pool.map(one, jobs))
    q = {"sid": "420072 2", "sdate": "2004-11-01", "edate": "2024-05-01", "elems": [{"name": "pcpn", "add": "t"}, {"name": "snow", "add": "t"}]}
    r = urllib.request.Request("https://data.rcc-acis.org/StnData", json.dumps(q).encode(), {"Content-Type": "application/json", "User-Agent": "storm-app"})
    (work / "village.json").write_bytes(urllib.request.urlopen(r, timeout=90).read())


def hourly(work, station):
    """{hour, MST: (gauge, pillow)}, inches since October."""
    out = {}
    for f in sorted((work / "snotel").glob(f"{station}_*.csv")):
        with open(f) as o:
            for r in list(csv.reader(o))[1:]:
                out[dt.datetime.strptime(r[0], "%Y-%m-%d %H:%M") + H] = (arf.number(r[1]), arf.number(r[2]))
    return out


def gain(hours, a, b, k):
    """Inches from a to b at a gauge (k 0) or a snow pillow (1). A gauge that falls by more than its own jitter, or anything over 5" of water, is a fault."""
    x = hours.get(b, (np.nan,) * 2)[k] - hours.get(a, (np.nan,) * 2)[k]
    return x if (-.3 if k == 0 else -1) <= x <= 5 else np.nan


# ---------- the boards ----------
def table(work, files):
    air, seen, rows = arf.soundings(work), {}, []
    for f in files:
        with open(f) as o:
            for a, snow, water in list(csv.reader(o))[1:]:
                seen.setdefault(dt.datetime.strptime(a, "%Y-%m-%d %H"), (arf.number(snow), arf.number(water)))
    hours = {s: hourly(work, s) for s in ("766", "628", "366")}
    with open(work / "village.json") as o:
        num = lambda v: 0. if v[0].startswith("T") else np.nan if v[0] == "M" or v[0][-1:] in "AS" else float(v[0])  # noqa: E731
        village = {d: (num(p), num(s)) for d, p, s in json.load(o)["data"] if p[1] == 18}      # the snow carries no hour before 2026: it is read with the water
    for y in WINTERS:
        t = dt.datetime(y, 11, 1, 4)
        while t < dt.datetime(y + 1, 4, 16, 4):
            ends = [air.get(f"{t + k * H:%Y-%m-%d %H}") for k in (8, 20)]
            if None not in ends and t in seen:
                m = {k: (ends[0][k] + ends[1][k]) / 2 for k in "tuv"}
                r = {"start": t, "snow": seen[t][0], "water": seen[t][1], "wind": MPH * (ends[0]["w"][1] + ends[1]["w"][1]) / 2,
                     "from": np.degrees(np.arctan2(-m["u"][1], -m["v"][1])) % 360, "t0": m["t"][0], "t400": m["t"][1], "t2400": m["t"][4]}
                for name, who in GAUGES.items():
                    r[name] = np.mean([gain(hours[s], t, t + 12 * H, 0) for s in who])
                    r[name + "_pillow"] = np.mean([gain(hours[s], t, t + 12 * H, 1) for s in who])
                r["vwater"], r["vsnow"] = village.get(f"{t + 12 * H:%Y-%m-%d}", (np.nan, np.nan)) if t.hour == 4 else (np.nan, np.nan)
                rows.append(r)
            t += 12 * H
    with open(work / "boards106.csv", "w", newline="") as o:
        w = csv.DictWriter(o, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows({k: v if k == "start" else round(float(v), 3) for k, v in r.items()} for r in rows)
    print(len(rows), "boards")


def load(work, stake=True):
    """{column: array}. stake=False blanks what the stake and the village say, for whatever runs before the read."""
    with open(work / "boards106.csv") as o:
        rows = list(csv.DictReader(o))
    b = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k != "start"}
    b["start"] = np.array([dt.datetime.fromisoformat(r["start"]) for r in rows])
    if not stake:
        for k in ("snow", "water", "vsnow", "vwater"):
            b[k][:] = np.nan
    return b


def ratio(b):
    """Inches of snow to one of water that temperature alone gives here: Utah's formula with its winds held still, times the bend at Alta."""
    u = am.UTAH
    r = u[0] + u[1] * (b["t400"] + 273.15) + u[2] * (b["t2400"] + 273.15) + u[3] * CALM_WIND[0] + u[4] * CALM_WIND[1]
    return np.clip(r, 2, 35) * ar.bend("CLN", b["t400"])


def heavier(water):
    return (np.clip(water, .1, 2) / .3) ** WETTER


def flow(d):
    out = np.full(len(d), "", dtype=object)
    for k, (a, z) in FLOWS.items():
        out[(d >= a) & (d < z) if a < z else (d >= a) | (d < z)] = k
    return out


def storms(start, gap=24):
    """A number a storm: boards that count no more than `gap` hours apart belong together."""
    return np.cumsum([0] + [(y - x) > (gap + 12) * H for x, y in zip(start, start[1:])]) if len(start) else np.zeros(0, int)


# ---------- windy against calm ----------
def apart(top, under, wind, kind, storm, lines=None, seed=SEED):
    """How top over under changes from the calmest to the windiest third, both as sums, inside each kind of storm and then averaged over kinds.
    kind: a label a board; '' is left out. lines: (calm below, windy from); the thirds if None. Returns the change (-0.1: a tenth less), its 95% range with whole storms redrawn, and counts."""
    lo, hi = lines or np.quantile(wind, (1 / 3, 2 / 3))
    names = [k for k in sorted(set(kind)) if k]
    n = storm.max() + 1 if len(storm) else 0
    sums = np.zeros((n, len(names), 2, 2))
    for j, k in enumerate(names):
        for g, who in enumerate((wind < lo, wind >= hi)):
            i = who & (kind == k)
            np.add.at(sums[:, j, g, 0], storm[i], top[i])
            np.add.at(sums[:, j, g, 1], storm[i], under[i])

    def change(weights):
        s = np.tensordot(weights, sums, 1)                              # draws, kinds, calm or windy, top or under
        e, ok = s[..., 1], (s > 0).all((-1, -2))
        with np.errstate(all="ignore"):
            log = np.log(s[..., 1, 0] / s[..., 1, 1]) - np.log(s[..., 0, 0] / s[..., 0, 1])
            w = np.where(ok, 1 / (1 / e[..., 0] + 1 / e[..., 1]), 0)
            return np.exp(np.where(ok, log * w, 0).sum(-1) / w.sum(-1)) - 1

    draws = np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), DRAWS) if n else np.zeros((1, 0))
    d = change(draws.astype(float))
    use = np.array([bool(k) for k in kind])
    return {"change": float(change(np.ones((1, n)))[0]), "range": tuple(np.nanquantile(d, (.025, .975))), "calm": int((use & (wind < lo)).sum()), "windy": int((use & (wind >= hi)).sum()),
            "storms": len(set(storm[use & ((wind < lo) | (wind >= hi))])), "lines": (float(lo), float(hi))}


def word(found, halves):
    """found: the change against each of the two references; halves: [(even winters, odd winters)] the same way. Section 106's words."""
    if all(f["change"] <= -SMALL and f["range"][1] < 0 for f in found) and all(x < 0 for h in halves for x in h):
        return "Reads low in wind"
    if all(f["change"] >= SMALL and f["range"][0] > 0 for f in found) and all(x > 0 for h in halves for x in h):
        return "Reads high in wind"
    if all(-WIDE <= f["range"][0] and f["range"][1] <= WIDE for f in found):
        return "Small at most"
    return "Not shown"


def cause(water, own, drift):
    """What is missing when the stake reads low: water (its water over each reference's), or snow for its own water. drift: Snowbird's gauge over the north pair's. Section 106's words."""
    dry = all(w["change"] <= -SMALL and w["range"][1] < 0 for w in water)
    packed = own["change"] <= -SMALL and own["range"][1] < 0
    if dry and drift["change"] < np.mean([w["change"] for w in water]) / 2:
        return "cause not told: two sheltered gauges drift apart with wind too"
    return {(True, False): "water is missing", (False, True): "the snow is packed", (True, True): "both"}.get((dry, packed), "cause not told")


def pick(b, ref):
    """The boards that count against one reference: snow, not rain, with enough water between the two."""
    return (b["water"] + b[ref] >= ENOUGH - 1e-9) & (b["t0"] <= 0) & ~np.isnan(b["snow"]) & (flow(b["from"]) != "")


def sets(b, ref, i):
    kind = np.array([f"{a} {'mild' if t >= MILD else 'cold'}" for a, t in zip(flow(b["from"][i]), b["t400"][i])], dtype=object)
    return b["wind"][i], kind, storms(b["start"][i])


def headline(b, ref, extra=None, lines=None):
    """The stake's inches over the inches the reference's water makes at that temperature."""
    i = pick(b, ref) & (extra if extra is not None else True)
    even = .5 * (b["water"] + b[ref])
    return apart(b["snow"][i], (b[ref] * ratio(b) * heavier(even))[i], *sets(b, ref, i), lines=lines)


def answer(b):
    odd = np.array([arf.winter(t) % 2 == 1 for t in b["start"]])
    found = {r: headline(b, r) for r in GAUGES}
    halves = {r: (headline(b, r, ~odd)["change"], headline(b, r, odd)["change"]) for r in GAUGES}
    return found, halves, word(list(found.values()), list(halves.values()))


def mornings(b):
    """Two boards to a morning: the 24 hours to 4 am. {column: array}; the storm's number goes by mornings that count."""
    at = {t: k for k, t in enumerate(b["start"])}
    pairs = [(k, at[t + 12 * H]) for t, k in at.items() if t.hour == 4 and t + 12 * H in at]
    p, q = np.array(pairs).T
    m = {k: b[k][p] + b[k][q] for k in ("snow", "water", "snowbird", "north")} | {k: (b[k][p] + b[k][q]) / 2 for k in ("wind", "t0", "t400", "t2400")}
    m["start"] = b["start"][p]
    m["said"] = .5 * (m["snowbird"] + m["north"]) * ratio(m) * heavier(.5 * (m["snowbird"] + m["north"]))
    i = (m["snowbird"] >= BIG_MORNING - 1e-9) & (m["north"] >= BIG_MORNING - 1e-9) & (m["t0"] <= 0) & ~np.isnan(m["snow"])
    m = {k: v[i] for k, v in m.items()}
    m["said"] *= m["snow"].sum() / m["said"].sum()
    return m


def village_days(b):
    """Two boards to a day, 4 pm to 4 pm, beside the village observer's 6 pm to 6 pm."""
    at = {t: k for k, t in enumerate(b["start"])}
    p, q = np.array([(k, at[t - 12 * H]) for t, k in at.items() if t.hour == 4 and t - 12 * H in at]).T
    d = {k: b[k][p] + b[k][q] for k in ("snow", "water", "snowbird", "snowbird_pillow")} | {k: (b[k][p] + b[k][q]) / 2 for k in ("wind", "t0", "t400", "t2400")}
    return d | {k: b[k][p] for k in ("vsnow", "vwater", "from", "start")}


def missed(m, short, seed=SEED):
    """Share of mornings that came up short: calm, middle and windy third, and windy less calm with its 95% range."""
    lo, hi = np.quantile(m["wind"], (1 / 3, 2 / 3))
    who, s = np.stack([m["wind"] < lo, (m["wind"] >= lo) & (m["wind"] < hi), m["wind"] >= hi]), storms(m["start"])
    n = s.max() + 1
    c = np.zeros((n, 3, 2))
    for g in range(3):
        np.add.at(c[:, g, 0], s[who[g]], short[who[g]].astype(float))
        np.add.at(c[:, g, 1], s[who[g]], 1.)
    d = np.tensordot(np.random.default_rng(seed).multinomial(n, np.full(n, 1 / n), DRAWS).astype(float), c, 1)
    d = d[:, 2, 0] / d[:, 2, 1] - d[:, 0, 0] / d[:, 0, 1]
    t = c.sum(0)
    return {"share": t[:, 0] / t[:, 1], "n": t[:, 1].astype(int), "came": t[:, 0].astype(int), "apart": t[2, 0] / t[2, 1] - t[0, 0] / t[0, 1], "range": tuple(np.quantile(d, (.025, .975))), "lines": (lo, hi)}


def say(name, f):
    print(f"| {name} | {100 * f['change']:+.0f}% ({100 * f['range'][0]:+.0f} to {100 * f['range'][1]:+.0f}) | {f['calm']} / {f['windy']} | {f['storms']} | under {f['lines'][0]:.0f} / {f['lines'][1]:.0f}+ mph |")


HEAD = "| | Windy over calm (95%) | Boards, calm / windy | Storms | Lines |\n|---|---|---|---|---|"


def read(work):
    b = load(work)
    found, halves, said = answer(b)
    print(f"# Wind and the Collins stake\n\nWord: **{said}**\n\n## Inches at the stake for the inches the gauges' water makes\n{HEAD}")
    for r in GAUGES:
        say(f"by {r}", found[r])
        print(f"| ... even winters {100 * halves[r][0]:+.0f}%, odd {100 * halves[r][1]:+.0f}% | | | | |")
    print(f"\n## Taken apart\n{HEAD}")
    water = []
    for r in GAUGES:
        i = pick(b, r)
        water.append(apart(b["water"][i], b[r][i], *sets(b, r, i)))
        say(f"the stake's water over {r}'s", water[-1])
    i = pick(b, "snowbird") & (b["water"] >= .1)
    say("the stake's snow for its own water, temperature and amount taken out", own := apart(b["snow"][i], (b["water"] * ratio(b) * heavier(b["water"]))[i], *sets(b, "snowbird", i)))
    print(f"\n## The gauges by themselves\n{HEAD}")
    i = pick(b, "snowbird") & pick(b, "north")
    say("Snowbird's gauge over the north pair's", drift := apart(b["snowbird"][i], b["north"][i], *sets(b, "north", i)))
    print(f"| ... cause, asked only if the word is \"Reads low\": **{cause(water, own, drift)}** | | | | |")
    for r in GAUGES:
        i = (b[r] + b[r + "_pillow"] >= ENOUGH) & (b["t0"] <= 0) & (flow(b["from"]) != "")
        say(f"{r}: gauge over its own snow pillow", apart(b[r][i], b[r + "_pillow"][i], *sets(b, r, i)))
        i = pick(b, r) & ~np.isnan(b[r + "_pillow"])
        say(f"the stake's water over {r}'s pillow", apart(b["water"][i], b[r + "_pillow"][i], *sets(b, r, i)))
    print(f"\n## Against the village observer, 24 hours (his to 6 pm, the stake's to 4 pm)\n{HEAD}")
    d = village_days(b)
    for name, a, v, least in (("water", "water", "vwater", 2 * ENOUGH), ("snow", "snow", "vsnow", 4)):
        i = (d[a] + d[v] >= least) & (d["t0"] <= 0) & (flow(d["from"]) != "")
        say(f"{name}, stake over village", apart(d[a][i], d[v][i], *sets(d, None, i)))
    print(f"\n## By kind of storm, and the strongest wind (against the same calm third)\n{HEAD}")
    f = flow(b["from"])
    for r in GAUGES:
        lo = found[r]["lines"][0]
        for k in FLOWS:
            say(f"{k}, by {r}", headline(b, r, f == k))
        for k, w in (("cold", b["t400"] < MILD), ("mild", b["t400"] >= MILD)):
            say(f"{k}, by {r}", headline(b, r, w))
        for k, w in (("little water at the other gauge (under 0.2\")", b[OTHER[r]] < .2), ("more (0.2\"+)", b[OTHER[r]] >= .2)):
            say(f"{k}, by {r}", headline(b, r, w))
        say(f"windiest tenth, by {r}", headline(b, r, lines=(lo, np.quantile(b["wind"][pick(b, r)], .9))))
    m = mornings(b)
    print(f"\n## Mornings when both gauges had {BIG_MORNING}\"+ of water in 24 hours\n| | Calm | Middle | Windy | Windy less calm (95%) |\n|---|---|---|---|---|")
    for name, short in ((f"stake under {HALF:.0%} of what the water makes", m["snow"] < HALF * m["said"]), (f"stake {NOTHING:.0f}\" or less", m["snow"] <= NOTHING), ("stake over 1.5 times it", m["snow"] > 1.5 * m["said"])):
        x = missed(m, short)
        print(f"| {name} | " + " | ".join(f"{c} of {n} ({100 * s:.0f}%)" for c, n, s in zip(x["came"], x["n"], x["share"])) + f" | {100 * x['apart']:+.0f} points ({100 * x['range'][0]:+.0f} to {100 * x['range'][1]:+.0f}) |")
        if name.startswith("stake under"):
            more = "commoner" if x["apart"] >= SHARE and x["range"][0] > 0 else "rarer" if x["apart"] <= -SHARE and x["range"][1] < 0 else "no clear difference"
            print(f"| ... word: **{more}**; lines {x['lines'][0]:.0f} and {x['lines'][1]:.0f} mph | | | | |")
    s = m["snow"] < HALF * m["said"]
    print(f"\nOf the {s.sum()} short mornings, the stake's own water was under half the gauges' on {(m['water'][s] < .5 * .5 * (m['snowbird'] + m['north'])[s]).sum()}; mild on {(m['t400'][s] >= MILD).sum()}, of all {len(s)} mornings {(m['t400'] >= MILD).sum()} mild.")


# ---------- the mended read ----------
def gaugecheck(work):
    """Why the gauges can't be asked about 12 hours: beside a snow pillow at the same spot, and beside the stake."""
    print("| Gauge | Jump into and out of midnight PST, on average | Gauge and its own snow pillow over the same 12 hours move at |\n|---|---|---|")
    for f in sorted({p.name.split("_")[0] for p in (work / "snotel").glob("*_*.csv")}):
        h, jump, both = hourly(work, f), ([], []), []
        for t, x in h.items():
            y = h.get(t + H, (np.nan,) * 2)
            if t.hour in (0, 1) and y[0] - x[0] == y[0] - x[0]:
                jump[t.hour].append(y[0] - x[0])
            if t.hour in (4, 16):
                both.append([gain(h, t, t + 12 * H, k) for k in (0, 1)])
        both = np.array(both)
        both = both[~np.isnan(both).any(1)]
        print(f"| {f} | {np.mean(jump[0]):+.2f}, {np.mean(jump[1]):+.2f}\" | {np.corrcoef(both.T)[0, 1]:.2f} |")
    b = load(work)
    for name, d, refs in (("12 hours", b, ("snowbird", "north", "snowbird_pillow", "north_pillow")), ("24 hours", village_days(b), ("snowbird", "snowbird_pillow", "vwater"))):
        print(f"The stake's water over {name} moves with " + ", ".join(f"{k} at {np.corrcoef(d['water'][i], d[k][i])[0, 1]:.2f}" for k in refs for i in [~np.isnan(d["water"] + d[k])]))


def mended(work):
    b = load(work)
    d = village_days(b)
    refs, found, halves, water = (("Snowbird's snow pillow, 12 hours", b, "snowbird_pillow"), ("the village observer, 24 hours", d, "vwater")), [], [], []
    print(f"# The same words on references that work\n\n## Inches at the stake for the inches that water makes\n{HEAD}")
    for name, x, k in refs:
        odd = np.array([arf.winter(t) % 2 == 1 for t in x["start"]])
        found.append(headline(x, k))
        halves.append((headline(x, k, ~odd)["change"], headline(x, k, odd)["change"]))
        say(f"by {name}", found[-1])
        print(f"| ... even winters {100 * halves[-1][0]:+.0f}%, odd {100 * halves[-1][1]:+.0f}% | | | | |")
    print(f"\nWord: **{word(found, halves)}**\n\n## Taken apart\n{HEAD}")
    for name, x, k in refs:
        i = pick(x, k)
        water.append(apart(x["water"][i], x[k][i], *sets(x, k, i)))
        say(f"water: the stake over {name}", water[-1])
    i = pick(b, "snowbird_pillow") & (b["water"] >= .1)
    own = apart(b["snow"][i], (b["water"] * ratio(b) * heavier(b["water"]))[i], *sets(b, None, i))
    say("the stake's snow for its own water", own)
    j = pick(d, "vwater") & (d["vwater"] >= .1) & ~np.isnan(d["vsnow"])
    say("the village's snow for its own water", apart(d["vsnow"][j], (d["vwater"] * ratio(d) * heavier(d["vwater"]))[j], *sets(d, None, j)))
    j = pick(d, "vwater") & (d["snowbird_pillow"] == d["snowbird_pillow"])
    drift = apart(d["snowbird_pillow"][j], d["vwater"][j], *sets(d, None, j))
    say("how far the two references drift apart (pillow over village)", drift)
    print(f"\nCause: **{cause(water, own, drift)}**\n\n## The strongest wind, and by direction\n{HEAD}")
    for name, x, k in refs:
        i, f = pick(x, k), flow(x["from"])
        lines = (np.quantile(x["wind"][i], 1 / 3), np.quantile(x["wind"][i], .9))
        say(f"water, windiest tenth: the stake over {name}", apart(x["water"][i], x[k][i], *sets(x, k, i), lines=lines))
        for w in FLOWS:
            say(f"water, {w}: the stake over {name}", apart(x["water"][i & (f == w)], x[k][i & (f == w)], *sets(x, k, i & (f == w))))
    live = np.clip(am.UTAH[0] + am.UTAH[1] * (b["t400"] + 273.15) + am.UTAH[2] * (b["t2400"] + 273.15) + am.UTAH[3] * b["wind"] / MPH + am.UTAH[4] * CALM_WIND[1], 2, 35) * ar.bend("CLN", b["t400"])
    i = pick(b, "snowbird_pillow") & (b["water"] >= .1)
    say("the stake's snow for its own water, with the ridge wind let into the ratio as our chart does", apart(b["snow"][i], (b["water"] * live * heavier(b["water"]))[i], *sets(b, None, i)))
    m = (d["vwater"] >= BIG_MORNING - 1e-9) & (d["snowbird_pillow"] >= BIG_MORNING - 1e-9) & (d["t0"] <= 0)
    m = {k: v[m] for k, v in d.items()}
    even = .5 * (m["vwater"] + m["snowbird_pillow"])
    said = even * ratio(m) * heavier(even)
    said *= m["snow"].sum() / said.sum()
    print(f"\n## Days when both had {BIG_MORNING}\"+ of water\n| | Calm | Middle | Windy | Windy less calm (95%) |\n|---|---|---|---|---|")
    for name, short in ((f"stake's snow under {HALF:.0%} of what the water makes", m["snow"] < HALF * said), (f"stake's water under {HALF:.0%} of theirs", m["water"] < HALF * even * m["water"].sum() / even.sum()), (f"stake's water over {1 / HALF:.0f} times theirs", m["water"] > even / HALF * m["water"].sum() / even.sum()), (f"stake {NOTHING:.0f}\" or less", m["snow"] <= NOTHING)):
        x = missed(m, short)
        print(f"| {name} | " + " | ".join(f"{c} of {n} ({100 * v:.0f}%)" for c, n, v in zip(x["came"], x["n"], x["share"])) + f" | {100 * x['apart']:+.0f} points ({100 * x['range'][0]:+.0f} to {100 * x['range'][1]:+.0f}) |")


# ---------- before the read ----------
def counts(work):
    b = load(work, stake=False)
    print(len(b["start"]), "boards with a balloon at both ends;", {r: int((~np.isnan(b[r])).sum()) for r in GAUGES}, "with a gauge")
    for r in GAUGES:
        i = (b[r] >= ENOUGH / 2) & (b["t0"] <= 0) & (flow(b["from"]) != "")
        w = b["wind"][i]
        print(f"{r}: {i.sum()} snowy boards of {ENOUGH / 2}\"+, {storms(b['start'][i]).max() + 1} storms; ridge wind thirds {np.quantile(w, (1 / 3, 2 / 3)).round(1)} mph, windiest tenth {np.quantile(w, .9):.1f}+; "
              f"kinds {dict(collections.Counter(sets(b, r, i)[1]))}")


def invent(b, loss, rng, wander=.35, lift=0.):
    """An invented stake and two invented gauges from one invented truth: Snowbird's own gauge says only when it snowed and how much. loss: share taken from the stake's snow and water in the windiest third.
    wander: how far a place strays from the truth on a storm (log), shared by its boards. lift: share the stake's place really gets more in the windiest third."""
    c = dict(b)
    truth = np.maximum(np.nan_to_num(b["snowbird"]), 0) + rng.uniform(0, .05, len(b["wind"]))
    wet = b["snowbird"] >= .1
    s = np.zeros(len(truth), int)
    s[wet] = storms(b["start"][wet]) + 1
    own = lambda: np.exp(rng.normal(0, wander, s.max() + 1)[s] + rng.normal(0, .25, len(s)))  # noqa: E731
    for r in GAUGES:
        c[r] = np.where(np.isnan(b["snowbird"]), np.nan, np.round(truth * own(), 1))
    windy = b["wind"] >= np.quantile(b["wind"][wet], 2 / 3)
    c["water"] = np.round(truth * 1.2 * own() * np.where(windy, (1 - loss) * (1 + lift), 1), 2)
    c["snow"] = np.round(2 * c["water"] * ratio(b) * heavier(c["water"]) * np.exp(rng.normal(0, .25, len(s)))) / 2
    return c


def trial(work, times=60):
    global DRAWS
    keep, DRAWS = DRAWS, 300
    b = load(work, stake=False)
    for loss in (0, .1, .2, .3):
        rng, words, sizes, more = np.random.default_rng(SEED + int(100 * loss)), collections.Counter(), [], 0
        for _ in range(times):
            c = invent(b, loss, rng)
            found, _, w = answer(c)
            words[w] += 1
            sizes.append([f["change"] for f in found.values()])
            m = mornings(c)
            x = missed(m, m["snow"] < HALF * m["said"])
            more += x["apart"] >= SHARE and x["range"][0] > 0
        print(f"planted loss {loss:.0%}: {dict(words)}; change found {np.mean(sizes, 0).round(3)}, spread {np.std(sizes, 0).round(3)}; short mornings 'commoner' {more} of {times}")
    DRAWS = keep


# ---------- the wind at the stake itself ----------
def stakewind(work):
    by = collections.defaultdict(dict)
    for f in sorted((work / "cln").glob("*.json")):
        t = dt.datetime.strptime(f.stem, "%Y%m%d%H")
        for s, _, w, _, _, _, flag in json.loads(f.read_text()):
            if w is not None and flag != "X":
                by[t].setdefault(s, []).append(w * MPH)
    v = {s: np.array([np.mean(h.get(s, [np.nan])) for h in by.values()]) for s in ("CLN", "ALT", "AMB", "HDP", "ATH20")}
    print("| Station | Hours | Middle, mph | Windiest tenth | 10+ mph | 15+ mph |\n|---|---|---|---|---|---|")
    for s, x in v.items():
        x = x[~np.isnan(x)]
        print(f"| {s} | {len(x)} | {np.median(x):.0f} | {np.quantile(x, .9):.0f}+ | {100 * (x >= 10).mean():.0f}% | {100 * (x >= 15).mean():.1f}% |")
    i = ~np.isnan(v["CLN"]) & ~np.isnan(v["AMB"])
    hard = i & (v["AMB"] >= 30)
    print(f"With Mt Baldy at 30+ mph ({hard.sum()} hours): the stake's middle {np.median(v['CLN'][hard]):.1f}, its windiest tenth {np.quantile(v['CLN'][hard], .9):.1f}+, highest {v['CLN'][hard].max():.1f}. Together they move at {np.corrcoef(v['CLN'][i], v['AMB'][i])[0, 1]:.2f}.")


# ---------- elsewhere, descriptions ----------
def average(rows):
    """[(mph, from)] to mean speed and mean direction."""
    a = np.array([(w, d) for w, d in rows if w is not None and d is not None and w == w and d == d], float)
    if not len(a):
        return np.nan, np.nan
    r = np.radians(a[:, 1])
    return a[:, 0].mean(), np.degrees(np.arctan2((a[:, 0] * np.sin(r)).sum(), (a[:, 0] * np.cos(r)).sum())) % 360


def uniced(readings):
    """{hour: [(mph, from, F)]} to {hour: (mph, from, F)}: one reading an hour, long runs of zeros or of one value taken out (storm_map_west.clean)."""
    one = {t: x[0] for t, x in readings.items() if x[0][0] == x[0][0] and x[0][1] == x[0][1]}
    keep = smw.clean({t: {"mph": x[0], "dir": x[1]} for t, x in one.items()})
    return {t: one[t] for t in keep}


def days_apart(name, days, top, under, wind, side, temp):
    i = ~np.isnan(np.stack([top, under, wind, side, temp])).any(0)
    kind = np.array([f"{'north' if 270 <= d or d < 45 else 'south'} {'mild' if t >= m else 'cold'}" for d, t, m in zip(side[i], temp[i], np.full(i.sum(), np.median(temp[i])))], dtype=object)
    say(name, apart(top[i], under[i], wind[i], kind, storms(np.array(days)[i], 24)))


def elsewhere(work, data, private):
    print(f"## Jackson, by the wind on top of the tram\n{HEAD.replace('Boards', 'Days')}")
    tram, num = collections.defaultdict(list), lambda x: float(x) if x not in ("", None) else np.nan
    for f in (work / "west").glob("*.json"):
        for s, t, w, _, d, temp, _ in json.loads(f.read_text())["rows"]:
            if s == "JHS":
                tram[dt.datetime.strptime(t[:13], "%Y-%m-%dT%H") - 7 * H].append((num(w), num(d), num(temp)))
    tram = uniced(tram)
    with open(data / "rendezvous-bowl/rb_daily.csv") as o:
        plots = {dt.date.fromisoformat(r["date"]): [num(r[k]) for k in ("bowl_in", "raymer_in", "midmtn_in")] for r in csv.DictReader(o)}
    rows = []
    for d, p in sorted(plots.items()):
        end = dt.datetime(d.year, d.month, d.day, 11)                    # these plots' day ends at 11 am
        h = [tram[end - k * H] for k in range(1, 25) if end - k * H in tram]
        if len(h) >= 6:
            rows.append((end, *p, *average([x[:2] for x in h]), np.nanmean([x[2] for x in h])))
    if rows:
        day, (bowl, raymer, mid, w, side, temp) = [r[0] for r in rows], np.array([r[1:] for r in rows], float).T
        for name, a, z in (("Rendezvous Bowl (9,580 ft) over mid-mountain (8,180 ft)", bowl, mid), ("Raymer (9,360 ft) over mid-mountain", raymer, mid), ("Rendezvous Bowl over Raymer", bowl, raymer)):
            i = a + z >= 4
            days_apart(name, [x for x, k in zip(day, i) if k], a[i], z[i], w[i], side[i], temp[i])
    print(f"\n## Colorado: the resort's report over the nearest gauge's water\n{HEAD.replace('Boards', 'Days')}")
    air = collections.defaultdict(lambda: collections.defaultdict(list))
    with gzip.open(work / "stations.csv.gz", "rt") as o:
        for r in csv.DictReader(o):
            if r["mph"] and r["dir"]:
                air[r["station"]][dt.datetime.strptime(r["time_utc"][:13], "%Y-%m-%dT%H") - 7 * H].append((float(r["mph"]), float(r["dir"]), num(r["temp_f"])))
    said = collections.defaultdict(dict)
    with open(private / "resort_daily_snow.csv", encoding="utf-8-sig") as o:
        for r in csv.DictReader(o):
            if r["resort"] in COLORADO and r["estimated"] == "no" and r["snow_in"] != "":
                said[r["resort"]][dt.date.fromisoformat(r["date"])] = float(r["snow_in"])
    air = {k: uniced(v) for k, v in air.items()}
    for resort, (gauge, station) in COLORADO.items():
        hours, rows = hourly(work, gauge), []
        for d, snow in sorted(said[resort].items()):
            if d.month in (12, 1, 2, 3) and d < dt.date(2026, 7, 1):
                five = dt.datetime(d.year, d.month, d.day, 5)
                h = [air[station][five - k * H] for k in range(1, 25) if five - k * H in air[station]]
                water = gain(hours, five - 24 * H, five, 0)
                if len(h) >= 12 and snow / 13 + water >= 2 * ENOUGH:
                    rows.append((five, snow, water, *average([x[:2] for x in h]), np.nanmean([x[2] for x in h])))
        if len(rows) >= 30:
            a = np.array([r[1:] for r in rows], float).T
            days_apart(f"{resort} over gauge {gauge}", [r[0] for r in rows], *a)


def main():
    a, work = sys.argv[1:], pathlib.Path(sys.argv[2])
    if a[0] in ("read", "mended", "elsewhere") and "--reviewed" not in a:
        sys.exit("only after the rules are reviewed (section 106): add --reviewed")
    a = [x for x in a if x != "--reviewed"]
    {"pull": pull, "counts": counts, "trial": trial, "read": read, "gaugecheck": gaugecheck, "mended": mended, "stakewind": stakewind}.get(a[0], lambda w: table(w, a[2:]) if a[0] == "table" else elsewhere(w, pathlib.Path(a[2]), pathlib.Path(a[3])))(work)


if __name__ == "__main__":
    main()
