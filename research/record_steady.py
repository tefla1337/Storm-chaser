#!/usr/bin/env python3
"""Is a long snow or water record measured the same way all along, and does it move a rarity number if not? Rules: research/PLAN.md section 49.

Usage: record_steady.py fetch DATA                 the gauges (NRCS), Alta's NOAA observer, MERRA-2 temperature; about two minutes
       record_steady.py coverage DATA              which records and neighbors are used: counts only, no comparison
       record_steady.py trial DATA                 how often a planted 15% step is found
       record_steady.py read DATA [PRIVATE_DIR]    the reading; with the folder of the two private resort files, their part too
DATA also needs alta_collins_daily.csv (branch climo, data/).
"""
import csv
import datetime as dt
import gzip
import json
import math
import pathlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import build_climo as bc  # noqa: E402
import rarity_cycles as rc  # noqa: E402

KM, FEET, NEIGHBORS, FEWEST = 80, 2500, 8, 4
SHORTEST = 5                    # winters in a stretch, and winters left outside it
OFF, CHANCE, AGREE = 1.15, 0.01, 0.75
WARM_OFF = 1.5                  # degrees F
MATTERS, BEST = 0.25, 0.10      # change in rare storms a winter; in the median winter's best
PERMS, SEED = 5000, 20261226
LAST = 2025                     # the last complete season, by its first year
MEASURES = {"water": 0.2, "cold_water": 0.1, "cold_snow": 2}
COLLINS = {"water": ("water", 0.2), "snow": ("gain", 2), "light": ("cold_snow", 2)}         # its measure: the neighbors' measure, the floor
RESORTS = {"Alta": "766:UT:SNTL", "Snowbird": "766:UT:SNTL", "Jackson Hole": "689:WY:SNTL", "Grand Targhee": "1082:WY:SNTL", "Winter Park": "335:CO:SNTL", "Copper Mountain": "415:CO:SNTL",
           "Arapahoe Basin": "505:CO:SNTL", "Steamboat": "825:CO:SNTL", "Aspen Snowmass": "542:CO:SNTL", "Aspen Highlands": "542:CO:SNTL"}
API = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/"


# ---------- fetch ----------
def get(url):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "storm climatology research script"}), timeout=180).read()
        except OSError:
            if i == 3:
                raise
            time.sleep(4 * (i + 1))


def targets():
    return {s["triplet"]: s["name"] for x in json.loads((ROOT / "pipeline" / "obs.json").read_text())["sites"] for s in x["stations"]}


def km(a, b):
    p = math.pi / 180
    return 6371 * math.hypot((a["longitude"] - b["longitude"]) * p * math.cos((a["latitude"] + b["latitude"]) * p / 2), (a["latitude"] - b["latitude"]) * p)


def fetch(data):
    data.mkdir(parents=True, exist_ok=True)
    st = {x["stationTriplet"]: x for s in ("UT", "WY", "CO", "ID", "MT") for x in json.loads(get(f"{API}stations?stationTriplets=*:{s}:SNTL&activeOnly=false"))}
    dist = {t: {k: round(km(st[t], x), 1) for k, x in st.items() if km(st[t], x) <= KM} for t in targets()}
    need = sorted({k for v in dist.values() for k in v})
    (data / "stations.json").write_text(json.dumps({k: {q: st[k].get(q) for q in ("name", "elevation", "latitude", "longitude", "beginDate", "endDate")} for k in need}))
    (data / "dist.json").write_text(json.dumps(dist))
    file = lambda k: data / (k.replace(":", "_") + ".json")
    with ThreadPoolExecutor(8) as p:
        list(p.map(lambda k: file(k).write_bytes(get(f"{API}data?stationTriplets={k}&elements=PREC,TAVG,SNWD&duration=DAILY&beginDate=1978-10-01&endDate={dt.date.today()}")), need))
    (data / "USC00420072.csv.gz").write_bytes(get("https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/USC00420072.csv.gz"))
    with ThreadPoolExecutor(3) as p:
        list(p.map(lambda t: (data / f"merra_{t.replace(':', '_')}.json").write_bytes(get(
            f"https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M&community=RE&longitude={st[t]['longitude']}&latitude={st[t]['latitude']}&start=19810101&end=20261130&format=JSON")), targets()))


# ---------- what is read ----------
def station(data, k):
    """A gauge's days as the climate table reads them (build_climo.snotel_daily), with every day's settled-depth gain and its mean temperature."""
    f = data / (k.replace(":", "_") + ".json")
    got = json.loads(f.read_text()) if f.exists() else []
    s = {e["stationElement"]["elementCode"]: {dt.date.fromisoformat(v["date"][:10]): v["value"] for v in e["values"] if v.get("value") is not None} for e in (got[0]["data"] if got else [])}
    out = bc.snotel_daily(s)
    t, z = s.get("TAVG", {}), s.get("SNWD", {})
    for d, v in out.items():
        p = d - dt.timedelta(1)
        v["gain"] = max(0.0, z[d] - z[p]) if d in z and p in z else None
        v["temp"] = t.get(d)
    return out


def observer(data):
    """Alta's NOAA observer, the known fault: {day: {"water", "snow"}}."""
    out = {}
    for r in csv.reader(gzip.open(data / "USC00420072.csv.gz", "rt")):
        if r[2] in ("PRCP", "SNOW") and not r[5] and r[1] >= "19781001":
            out.setdefault(dt.datetime.strptime(r[1], "%Y%m%d").date(), {})[{"PRCP": "water", "SNOW": "snow"}[r[2]]] = int(r[3]) / (254 if r[2] == "PRCP" else 25.4)
    return out


def winters(daily, key, floor=0.0):
    """{season: a ski day's mean, Nov 15 to Apr 15}, for complete seasons with a value on 90% of ski days, the climate table's own rule."""
    ok, _ = bc.eligible_seasons(daily, key, LAST + 1)
    out = {}
    for y in ok:
        v = [daily[d][key] for d in bc.ski_days(y) if d in daily and daily[d].get(key) is not None]
        if y <= LAST and np.mean(v) > floor:
            out[y] = float(np.mean(v))
    return out


def neighbors(own, at, key, src):
    """The nearest gauges of similar height that measured the same thing in 80% of the record's own winters."""
    feet, out = src["stations"][at]["elevation"], []
    for k, _ in sorted(src["dist"][at].items(), key=lambda x: x[1]):
        if k != at and k in src["days"] and abs(src["stations"][k]["elevation"] - feet) <= FEET:
            w = src["winters"].setdefault((k, key), winters(src["days"][k], key))
            if len(set(w) & set(own)) >= 0.8 * len(own):
                out.append(k)
        if len(out) == NEIGHBORS:
            break
    return out


def beside(own, others):
    """(seasons, log of the record over its neighbors' middle, the same beside each neighbor): each neighbor's own usual level taken out first."""
    ys = sorted(own)
    each = np.array([[math.log(own[y] / w[y]) if y in w else np.nan for y in ys] for w in others])
    each -= np.nanmedian(each, 1, keepdims=True)
    keep = np.isfinite(each).sum(0) >= 3
    return [y for y, k in zip(ys, keep) if k], np.nanmedian(each[:, keep], 0), each[:, keep]


# ---------- the stretch ----------
def runs(n):
    return [(a, b) for a in range(n) for b in range(a + SHORTEST, n + 1) if n - (b - a) >= SHORTEST]


def strength(x, rr):
    """|mean inside less mean outside|, weighed by the winters on each side, for every run; x is (draws, winters)."""
    c = np.concatenate([np.zeros((len(x), 1)), np.cumsum(x, 1)], 1)
    n, tot = x.shape[1], c[:, -1:]
    a, b = np.array(rr).T
    s, m = c[:, b] - c[:, a], b - a
    return (s / m - (tot - s) / (n - m)) * np.sqrt(m * (n - m) / n)


def stretch(x, perms=PERMS, seed=SEED):
    """The run of winters that stands furthest from the rest: (first, past the last, size, p)."""
    x = np.asarray(x, float)
    rr = runs(len(x))
    s = strength(x[None], rr)[0]
    i = int(np.argmax(np.abs(s)))
    a, b = rr[i]
    rng = np.random.default_rng(seed)
    best = np.concatenate([np.abs(strength(rng.permuted(np.tile(x, (500, 1)), axis=1), rr)).max(1) for _ in range(perms // 500)])
    return a, b, x[a:b].mean() - np.delete(x, range(a, b)).mean(), float((1 + (best >= abs(s[i]) - 1e-12).sum()) / (len(best) + 1))


def level(x, a, b, size):
    x = np.array(x, float)
    x[a:b] -= size
    return x


def found(x, bar=math.log(OFF), tries=200, seed=SEED):
    """How often a step of just the bar's size, a third of the record long, would be told from chance: planted on the record's own shuffled wiggles."""
    rng, n = np.random.default_rng(seed), len(x)
    rr, m = runs(n), max(SHORTEST, n // 3)
    line = np.quantile(np.abs(strength(rng.permuted(np.tile(x, (2000, 1)), axis=1), rr)).max(1), 1 - CHANCE)
    y = rng.permuted(np.tile(x, (tries, 1)), axis=1)
    for i, a in enumerate(rng.integers(0, n - m + 1, tries)):
        y[i, a:a + m] += bar
    return float((np.abs(strength(y, rr)).max(1) > line).mean())


def enough(days, key, floor, x):
    """(size, power): the smallest step over a third of the winters that would matter to a rarity number, and how often one that big would be found."""
    ys = sorted(winters(days, key))
    lean = {d: {key: v.get(key)} for d, v in days.items()}
    m = max(SHORTEST, len(ys) // 3)
    for size in (0.15, 0.2, 0.25, 0.3, 0.4, 0.5):
        hits = [r[-1] for a in (0, (len(ys) - m) // 2, len(ys) - m) for r in moved(scaled(lean, key, {y: 1 - size for y in ys[a:a + m]}), key, floor, lean)]
        if np.mean(hits) >= 0.5:
            return size, found(x - x.mean(), -math.log(1 - size))
    return None, None


def judge(x, each, bar=math.log(OFF)):
    """[(first, past the last, size, p, neighbors agreeing, label)], at most two stretches, and the power."""
    out, y, e = [], np.array(x, float), np.array(each, float)
    for _ in range(2):
        a, b, size, p = stretch(y)
        inside = np.zeros(len(y), bool)
        inside[a:b] = True
        own = np.nanmean(e[:, inside], 1) - np.nanmean(e[:, ~inside], 1)
        agree = float(np.mean(own * np.sign(size) >= abs(size) / 2))
        if p >= CHANCE:
            break
        out.append((a, b, size, p, agree, "off" if abs(size) >= bar and agree >= AGREE else "small or not agreed"))
        y, e = level(y, a, b, size), e - np.where(inside, size, 0)[None]
    power = found(y - y.mean(), bar)
    return out, power, "off" if any(o[5] == "off" for o in out) else "small step" if out else "steady" if power >= 0.8 else "can't tell"


def today(steps, n):
    """What each winter's log level must have added to stand at the last winter's level."""
    s = np.zeros(n)
    for a, b, size, *_ in steps:
        s[a:b] += size
    return s[-1] - s


# ---------- what it does to the rarity numbers ----------
def table(daily, key, W, floor):
    """The climate table's cuts, rare storms a winter and median winter's best, on complete seasons."""
    full, _ = bc.eligible_seasons(daily, key, LAST + 1)
    full = [y for y in full if y <= LAST]
    sums = bc.window_sums(daily, key, W)
    vals = [v[key] for d, v in bc.events(daily, key, W, floor, sums) if bc.season_of(d) in full]
    best = [max((v[key] for d, v in sums.items() if bc.season_of(d) == y), default=0.0) for y in full]
    return {"n": len(full), "vals": vals, "cuts": [bc.pct(vals, p) for _, p in bc.TIERS], "best": bc.pct(best, 0.5)}


def scaled(daily, key, by):
    """The record with each season's values of `key` times by[season]; a season not in `by` is left as it is."""
    return {d: {**v, key: v[key] * by.get(bc.season_of(d), 1.0)} if v.get(key) is not None else v for d, v in daily.items()}


def moved(daily, key, floor, other):
    """[(W, as published, corrected, change in rare storms a winter, change in the best, matters)] for a corrected copy of the record."""
    out = []
    for W in (3, 7):
        a, b = table(daily, key, W, floor), table(other, key, W, floor)
        rate = [sum(v >= a["cuts"][1] - 1e-9 for v in t["vals"]) / t["n"] for t in (a, b)]
        dr, db = rate[1] / rate[0] - 1, b["best"] / a["best"] - 1
        out.append((W, a, b, rate, dr, db, abs(dr) >= MATTERS or abs(db) >= BEST))
    return out


def every(days, by):
    """`by` with a season it leaves out (too few neighbors that winter) given the nearest compared season's value."""
    return {y: by[min(by, key=lambda q: (abs(q - y), -q))] for y in {bc.season_of(d) for d in days}}


def smooth(x, half=4):
    return np.array([np.median(x[max(0, i - half):i + half + 1]) for i in range(len(x))])


def show(rows, say, what):
    for W, a, b, rate, dr, db, m in rows:
        cut = lambda t: "/".join(f"{c:.1f}" for c in t["cuts"])
        say(f"      {what}, {W} days: notable/rare/very rare {cut(a)} -> {cut(b)}; at today's rare cut {rate[0]:.2f} -> {rate[1]:.2f} a winter ({dr:+.0%}); median best {a['best']:.1f} -> {b['best']:.1f} ({db:+.0%}){'  MATTERS' if m else ''}")


def load(data):
    src = {"stations": json.loads((data / "stations.json").read_text()), "dist": json.loads((data / "dist.json").read_text()), "winters": {}}
    with ThreadPoolExecutor(4) as p:
        src["days"] = {k: v for k, v in zip(src["stations"], p.map(lambda k: station(data, k), src["stations"])) if v}
    with open(data / "alta_collins_daily.csv") as f:
        src["collins"] = bc.alta_daily({r["date"]: r for r in csv.DictReader(f)})
    src["observer"] = observer(data)
    return src


def records(src):
    """(name, days, measure, neighbors' measure, floor, the gauge its neighbors are found from). The known fault comes first."""
    yield "CONTROL Alta's NOAA observer", src["observer"], "water", "water", 0.2, "766:UT:SNTL"
    for t, name in targets().items():
        if t in src["days"]:
            for key, floor in MEASURES.items():
                if len(winters(src["days"][t], key)) >= 2 * SHORTEST:
                    yield name, src["days"][t], key, key, floor, t
    for key, (other, floor) in COLLINS.items():
        yield "Alta-Collins stake", src["collins"], key, other, floor, "766:UT:SNTL"


def setup(src, r):
    name, days, key, other, floor, at = r
    own = winters(days, key)
    near = neighbors(own, at, other, src)
    if at == "766:UT:SNTL" and not name.startswith("Snowbird"):         # the record is not the gauge at `at`: that gauge is a neighbor too
        w = src["winters"].setdefault((at, other), winters(src["days"][at], other))
        if len(set(w) & set(own)) >= 0.8 * len(own):
            near = [at] + near[:NEIGHBORS - 1]
    return own, near


def coverage(src, say=print):
    for r in records(src):
        own, near = setup(src, r)
        say(f"{r[0]:32} {r[2]:10} {len(own)} winters {min(own)}-{max(own) + 1}; neighbors: " + ", ".join(src["stations"][k]["name"] for k in near) + ("" if len(near) >= FEWEST else "   TOO FEW"))


def warmth(src, data, say):
    """Each target's thermometer beside MERRA-2 (which has none of the network's own changes) and beside its neighbors."""
    fixes = {}
    say(f"\nTHERMOMETERS, winter mean less MERRA-2's, F; off = {WARM_OFF} F")
    for t, name in targets().items():
        f = data / f"merra_{t.replace(':', '_')}.json"
        if t not in src["days"] or not f.exists():
            continue
        m = {dt.datetime.strptime(k, "%Y%m%d").date(): v * 1.8 + 32 for k, v in json.loads(f.read_text())["properties"]["parameter"]["T2M"].items() if v > -900}
        days = src["days"][t]
        gap = {}
        for y in range(1981, LAST + 1):
            v = [days[d]["temp"] - m[d] for d in bc.ski_days(y) if d in m and d in days and days[d].get("temp") is not None and -40 < days[d]["temp"] < 70]
            if len(v) >= 0.9 * len(bc.ski_days(y)):
                gap[y] = float(np.mean(v))
        if len(gap) < 2 * SHORTEST:
            say(f"  {name}: {len(gap)} winters, too few")
            continue
        ys = sorted(gap)
        x = np.array([gap[y] for y in ys])
        steps, power, label = judge(x, x[None], WARM_OFF)
        say(f"  {name:28} {ys[0]}-{ys[-1] + 1}, {len(ys)} winters, power {power:.0%}: {label}. " + "; ".join(f"{ys[a]}-{ys[b - 1] + 1} {s:+.1f} F, p {p:.4f}" for a, b, s, p, *_ in steps) + "  5-winter means " + " ".join(f"{ys[i]}:{x[i:i + 5].mean():+.1f}" for i in range(0, len(x), 5)))
        off = [s for s in steps if s[5] == "off"]
        if off:
            add = every(days, dict(zip(ys, today(off, len(ys)))))
            fixes[t] = add
            other = {}
            for d, v in days.items():
                k = add.get(bc.season_of(d))
                if k is not None and v.get("temp") is not None:
                    cold = v["temp"] + k <= bc.COLD_F
                    v = {**v, "cold_water": v["water"] if cold else 0.0, "cold_snow": None if v["gain"] is None else v["gain"] if cold else 0.0}
                other[d] = v
            for key in ("cold_snow", "cold_water"):
                show(moved(days, key, MEASURES[key], other), say, f"{key} with the thermometer at today's level")
    return fixes


def read(data, private=None, say=print):
    src = load(data)
    say(f"RECORDS beside their neighbors; off = {OFF - 1:.0%}, p under {CHANCE}, {AGREE:.0%} of neighbors")
    for r in records(src):
        name, days, key, other, floor, at = r
        own, near = setup(src, r)
        if len(near) < FEWEST:
            say(f"  {name} {key}: too few neighbors ({len(near)})")
            continue
        ys, x, each = beside(own, [src["winters"][k, other] for k in near])
        steps, power, label = judge(x, each)
        say(f"  {name:30} {key:10} {ys[0]}-{ys[-1] + 1}, {len(ys)} winters, {len(near)} neighbors, wiggle {np.std(x):.0%}, power {power:.0%}: {label.upper()}. " + "; ".join(f"{ys[a]}-{ys[b - 1] + 1} {math.exp(s) - 1:+.0%}, p {p:.4f}, {g:.0%} agree ({l})" for a, b, s, p, g, l in steps)
            + "  5-winter means " + " ".join(f"{ys[i]}:{math.exp(x[i:i + 5].mean()):.2f}" for i in range(0, len(x), 5)))
        if name.startswith("CONTROL"):
            if not any(l == "off" and s < 0 and abs(ys[a] - 1986) <= 2 and abs(ys[b - 1] - 2006) <= 2 for a, b, s, _, _, l in steps):
                raise SystemExit("the known fault was not found: the check does not work, nothing more is read")
            continue
        if label == "can't tell":
            size, sure = enough(days, key, floor, x)
            say("      no step up to 50% would matter here" if size is None else f"      a step big enough to matter ({size:.0%} for a third of the winters) would be found {sure:.0%} of the time" + (": NO FAULT THAT MATTERS" if sure >= 0.8 else ""))
        for some, what in ((["off"], "off winters at today's level"), (["off", "small or not agreed"], "every step at today's level")):
            use = [q for q in steps if q[5] in some]
            if use and (len(some) == 1 or label != "off" or len(use) > sum(q[5] == "off" for q in steps)):
                show(moved(days, key, floor, scaled(days, key, every(days, dict(zip(ys, np.exp(today(use, len(ys)))))))), say, what)
        drift = smooth(x)
        show(moved(days, key, floor, scaled(days, key, every(days, dict(zip(ys, np.exp(drift[-1] - drift)))))), say, "every slow wiggle taken out (no label)")
    c = src["collins"]
    say("\nCOLLINS: days a neighbor gauge (Snowbird) had 0.5\"+ of water and the stake has no snow and no water, by winter: " + " ".join(
        f"{y}:{sum(1 for d in bc.ski_days(y) if (src['days']['766:UT:SNTL'].get(d) or {}).get('water', 0) >= 0.5 and c.get(d, {}).get('snow', 0) == 0 and c.get(d, {}).get('water', 0) == 0)}" for y in range(2004, LAST + 1)))
    say("COLLINS: inches of snow to one of water, by winter: " + " ".join(f"{y}:{winters(c, 'snow')[y] / winters(c, 'water')[y]:.1f}" for y in sorted(winters(c, "snow"))))
    warmth(src, data, say)
    if private:
        resorts(src, private, say)


def resorts(src, private, say):
    """Each resort's reported snow beside the settled-depth gain (and water) of the gauges near it, over its report mornings only: winter ratios, no daily value."""
    rows, _ = rc.read_rows(sorted(pathlib.Path(private).glob("resort_daily_snow*.csv")))
    days = rc.build_days(rows)[0]
    seasons = list(range(2020, LAST + 1))
    say("\nRESORT REPORTS, a winter's ratio over the middle of its other winters; off = 25% and 75% of neighbors")
    for name, at in RESORTS.items():
        d0 = days.get(name) or {}
        if not d0:
            say(f"  {name}: no reports")
            continue
        kind = {d: v for d, (k, v) in d0.items() if k == rc.REPORT}
        near = [k for k, _ in sorted(src["dist"][at].items(), key=lambda q: q[1]) if k in src["days"] and abs(src["stations"][k]["elevation"] - src["stations"][at]["elevation"]) <= FEET]
        lag = {}                # which of the gauge's days a report morning belongs to: the one its water follows best
        for back in (-1, 0, 1):
            q = [(v, (src["days"][at].get(d - dt.timedelta(back)) or {}).get("water")) for d, v in kind.items() if bc.in_ski(d)]
            q = np.array([x for x in q if x[1] is not None])
            lag[back] = np.corrcoef(q.T)[0, 1] if len(q) > 50 else 0
        back = max(lag, key=lag.get)
        gauge = lambda k, d: src["days"][k].get(d - dt.timedelta(back)) or {}
        have = {y: [d for d in bc.ski_days(y) if d in kind] for y in seasons}
        ys = [y for y in seasons if len(have[y]) >= 60]
        off = level_ = None
        for key in ("gain", "water"):
            each = []
            for k in near:
                got = []
                for y in ys:
                    m = [d for d in have[y] if gauge(k, d).get(key) is not None]
                    q = sum(gauge(k, d)[key] for d in m)
                    got.append(math.log(sum(kind[d] for d in m) / q) if len(m) >= 0.9 * len(have[y]) and q > 0 else np.nan)
                if len(got) >= 4 and np.isfinite(got).all():
                    each.append(got)
                if len(each) == NEIGHBORS:
                    break
            e = np.array(each)
            if len(e) < FEWEST:
                say(f"  {name}, {key}: too few neighbors ({len(e)})")
                continue
            rel = np.array([[r[i] - np.median(np.delete(r, i)) for i in range(len(ys))] for r in e])
            mid = np.median(rel, 0)
            odd = [abs(mid[i]) >= math.log(1.25) and np.mean(rel[:, i] * np.sign(mid[i]) >= math.log(1.25) / 2) >= AGREE for i in range(len(ys))]
            if key == "gain":
                off, level_ = odd, np.median(e - np.median(e, 1, keepdims=True), 0)
            say(f"  {name:16} beside {'settled snow' if key == 'gain' else 'water':12} {len(e)} neighbors, day shift {back}: " + "  ".join(f"{y}-{y - 1999}: {math.exp(mid[i]):.2f}{' OFF' if odd[i] and key == 'gain' else ''}" for i, y in enumerate(ys)))
        if off and any(off):
            fine = [v for v, o in zip(level_, off) if not o]
            to = np.median(fine) if len(fine) >= 4 else np.mean(level_[-2:])          # no level most winters share: the newest two stand for today
            fix = {y: math.exp(to - level_[i]) for i, y in enumerate(ys) if len(fine) < 4 or off[i]}
            other = {d: (k, v * fix.get(rc.season_of(d), 1) if k == rc.REPORT else v) for d, (k, v) in d0.items()}
            for W in (3, 5, 7):
                a, b = (rc.summarise(rc.windows_for(q, W), set(seasons)) for q in (d0, other))
                ta, tb = ([w["total"] for w in rc.ranked(rc.windows_for(q, W), set(seasons))] for q in (d0, other))
                cut = a["cuts"]["rare"]
                n = [sum(v >= cut - 1e-9 for v in t) for t in (ta, tb)]
                best = [np.median([max((v["total"] for v in rc.ranked(rc.windows_for(q, W), {y})), default=0) for y in ys]) for q in (d0, other)]
                m = abs(n[1] / n[0] - 1) >= MATTERS or abs(best[1] / best[0] - 1) >= BEST
                say(f"      off winters levelled, {W} days: rare cut {cut:.0f} -> {b['cuts']['rare']:.0f}; storms at today's rare cut {n[0]} -> {n[1]}; median best {best[0]:.0f} -> {best[1]:.0f}{'  MATTERS' if m else ''}")


def main(argv):
    what, data = argv[0], pathlib.Path(argv[1])
    if what == "fetch":
        return fetch(data)
    if what == "read":
        return read(data, argv[2] if len(argv) > 2 else None)
    src = load(data)
    if what == "coverage":
        return coverage(src)
    for r in records(src):          # trial: power only, on shuffled wiggles; says nothing of where a record stands
        own, near = setup(src, r)
        if len(near) >= FEWEST and not r[0].startswith("CONTROL"):
            _, x, _ = beside(own, [src["winters"][k, r[3]] for k in near])
            size, sure = enough(r[1], r[2], r[4], x)
            print(f"{r[0]:30} {r[2]:10} {len(x)} winters: a 15% step for a third of them is found {found(x - x.mean()):.0%} of the time; one that would matter" + (": none up to 50%" if size is None else f" ({size:.0%}) {sure:.0%}"), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
