#!/usr/bin/env python3
"""Vernier's 100 m wind and temperature at our stations against what the maps use. Rules: research/PLAN.md §100; the result: research/backtest.md.

  python3 research/vernier_wind.py counts DIR            hours in hand, nothing scored
  python3 research/vernier_wind.py tries DIR             the scorer on invented readings
  python3 research/vernier_wind.py read DIR --reviewed   the one read
  python3 research/vernier_wind.py group DIR             question 2 by the makers' group forecast (group-0.csv, group-1.csv of vernier_run.py)

DIR (project files, vernier/):
  points.csv.gz    one row an hour and station: Vernier (single forecast) at the station's 100 m square, HRRR at the page's cells. Made by research/vernier_run.py, whose header says how to run the model.
  stations, stations3, stations_fresh, stations_fresh_all and second .csv.gz (storm-map-wind/, go-day-wind/), stations_fall.csv.gz (Winter Park and Copper from Iowa State, Nov 1 to Dec 29 2026, by top_wind_winters.IOWA), west/ (its west.tgz), sw/ (wind/2026-11.csv and 2026-12.csv of branch summit-wind), utah_00z.json
"""
import csv
import datetime as dt
import gzip
import json
import math
import pathlib
import random
import statistics as st
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[1] / "pipeline")]
import app_wind as aw  # noqa: E402
import ski_day as sd  # noqa: E402

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
# mountain: (its station, the station's height in feet)
TOPS = {"winterpark": ("0CO", 12480), "copper": ("CCU", 12030), "abasin": ("CAABT", 12462), "steamboat": ("STORM", 10531), "snowmass": ("CAALP", 11970), "highlands": ("CAHPK", 12392),
        "alta": ("AMB", 11066), "snowbird": ("HDP", 11000), "jackson": ("JHS", 10328)}
NEW = ("abasin", "snowmass", "highlands")                    # the avalanche center's stations: in none of Vernier's samples
# spot: (the mountain it is on, its height)
SPOTS = {"CABRN": ("snowmass", 11933), "CAELK": ("snowmass", 11379), "CALOG": ("highlands", 11625), "ALT": ("alta", 10443), "CLN": ("alta", 9662), "JHR": ("jackson", 9657), "JHBRG": ("jackson", 9080),
         "JHTTP": ("jackson", 8900)}
FALL, DEEP = 0.48, 150 / 0.3048
STRONG, DAYS, DRAWS, SEED = 25, 15, 1000, 100


# ---- the readings
def readings(folder):
    """{station: {time: (mph, dir, temp F)}}"""
    out, num = {}, lambda x: float(x) if x not in ("", None) else None

    def put(s, t, mph, way, temp, flags="VV"):
        t = dt.datetime.fromisoformat(t.replace("Z", "+00:00"))
        if t.year == 2026 and num(mph) is not None and "X" not in (flags or "")[:1]:
            out.setdefault(s, {})[t] = num(mph), num(way), num(temp)
    for f in ("stations", "stations3", "stations_fresh", "stations_fresh_all", "second", "stations_fall"):
        with gzip.open(folder / f"{f}.csv.gz", "rt") as g:
            for r in csv.DictReader(g):
                put(r["station"], r["time_utc"], r["mph"], r["dir"], r["temp_f"])
    for p in sorted((folder / "west").glob("2026*.json")):
        for s, t, mph, _, way, temp, flags in json.loads(p.read_text())["rows"]:
            put(s, t, mph, way, temp, flags)
    for p in sorted((folder / "sw").glob("2026-*.csv")):
        with open(p) as g:
            for r in csv.DictReader(g):
                put(r["station"], r["time_utc"], r["mph"], r["dir"], r["temp_f"], r["flags"])
    return out


def hourly(rows):
    """{hour: (mph, dir, temp)} from the readings within 30 minutes."""
    near, out = {}, {}
    for t, x in rows.items():
        for h in {(t + H / 2).replace(minute=0, second=0), (t - H / 2).replace(minute=0, second=0) + H}:
            if abs(h - t) <= H / 2:
                near.setdefault(h, []).append(x)
    for h, x in near.items():
        w, temps = [(m, math.radians(d)) for m, d, _ in x if d is not None], [t for *_, t in x if t is not None]
        e, n = sum(m * math.sin(a) for m, a in w), sum(m * math.cos(a) for m, a in w)
        out[h] = sum(a[0] for a in x) / len(x), math.degrees(math.atan2(e, n)) % 360 if math.hypot(e, n) > 1e-9 else None, sum(temps) / len(temps) if temps else None
    return out


def clean(hours, every_zero=False):
    """Without the iced hours. Readings over 3 hours apart are not one spell."""
    bad, spell = set(), []

    def close():
        if len(spell) > 1:
            wide = min(b - a for a, b in zip(spell, spell[1:])) > H
            if len(spell) >= ((2 if wide else 3) if hours[spell[0]][0] == 0 else (3 if wide else 6)):
                bad.update(spell)
    like = lambda x: (round(x[0], 2), None if x[0] == 0 or x[1] is None else round(x[1]))  # noqa: E731
    for h in sorted(hours):
        if spell and (h - spell[-1] > 3 * H or like(hours[h]) != like(hours[spell[-1]])):
            close()
            spell = []
        spell.append(h)
    close()
    return {h: x for h, x in hours.items() if h not in bad and not (every_zero and x[0] == 0)}


# ---- the forecasts beside them
def turn(a, b):
    return abs((a - b + 180) % 360 - 180)


def share(feet_below):
    return 1 - (1 - FALL) * min(max(feet_below, 0) / DEEP, 1)


def table(folder, every_zero=False, invent=None):
    """[hour]: a dict of station, mountain, spot or top, day, time, storm, lift, both forecasts and the reading."""
    seen = {s: clean(hourly(x), every_zero) for s, x in readings(folder).items()}
    with gzip.open(folder / "points.csv.gz", "rt") as f:
        rows = list(csv.DictReader(f))
    total = {}
    for r in rows:                                            # snow by day is the mountain's own, the whole run's
        total[r["mountain"], r["run"]] = float(r["snow_day"])
    utah = json.loads((folder / "utah_00z.json").read_text())
    want = {s: k for k, (s, _) in TOPS.items()} | {s: k for s, (k, _) in SPOTS.items()}
    out = []
    for r in rows:
        s, k = r["station"], r["mountain"]
        if want.get(s) != k:
            continue
        t = dt.datetime.fromisoformat(r["valid"].replace("Z", "+00:00"))
        x = seen.get(s, {}).get(t)
        if x is None:
            continue
        p, n = aw.TOPS[k], {a: float(r[a]) for a in ("v_mph", "v_dir", "v_f", "near_mph", "prior_mph", "h_mph", "h_dir", "h_f", "snow")}
        way, spot = n["h_dir"], s in SPOTS
        if n["snow"] >= 0.02 and 203 <= way <= 247:
            way -= p.get("turn", 0)
        feet = SPOTS[s][1] if spot else TOPS[k][1]
        ours = hrrr = n["h_mph"] * p["by"]
        if k == "alta":
            ours = (utah.get(r["run"]) or {}).get(r["valid"], ours)
        row = {"s": s, "k": k, "spot": spot, "day": dt.date.fromisoformat(r["run"]), "t": t, "month": r["run"][:7], "snow": n["snow"], "storm": total[k, r["run"]] >= 1 and n["snow"] >= 0.02,
               "lift": 17 <= t.hour <= 23, "ours": ours * (share(TOPS[k][1] - feet) if spot else 1), "hrrr": hrrr, "way": way % 360, "v": n["v_mph"], "vway": n["v_dir"], "near": n["near_mph"], "prior": n["prior_mph"],
               "of": n["h_f"] - 3.6 * (feet - p["ground"]) / 1000, "vf": n["v_f"], "mph": x[0], "side": x[1], "f": x[2]}
        if invent:
            invent(row)
        out.append(row)
    return out


def enough(rows):
    """The storm hours of days with 3 or more in hand."""
    n = {}
    for r in rows:
        if r["storm"]:
            n[r["s"], r["day"]] = n.get((r["s"], r["day"]), 0) + 1
    return [r for r in rows if r["storm"] and n[r["s"], r["day"]] >= 3]


def learn(rows, key, by="s", shift=False):
    """{(station, month): factor, or shift, from that station's other months}."""
    out = {}
    for s in {r[by] for r in rows}:
        mine = [r for r in rows if r[by] == s]
        for m in {r["month"] for r in mine}:
            use = [r for r in mine if r["month"] != m]
            if shift:
                out[s, m] = st.mean(r["f"] - r[key] for r in use) if use else 0
            else:
                out[s, m] = sum(r["mph"] for r in use) / sum(r[key] for r in use) if use else 1
    return out


def week(d):
    return d.isocalendar()[:2]


def judge(cells, better=0.10, need=6, points=False):
    """cells: {place: {week: [sum for Vernier, sum for ours, count]}}. The verdict on the mean of the places' averages; points: more is better, in shares."""
    places, weeks_ = sorted(cells), sorted({w for x in cells.values() for w in x})

    def sums(pick):
        v, o, each = [], [], {}
        for p in places:
            a = [cells[p][w] for w in pick if w in cells[p]]
            n = sum(x[2] for x in a)
            if n:
                each[p] = sum(x[0] for x in a) / n, sum(x[1] for x in a) / n
                v.append(each[p][0])
                o.append(each[p][1])
        return st.mean(v), st.mean(o), each
    v, o, each = sums(weeks_)
    rng, gaps = random.Random(SEED), []
    for _ in range(DRAWS):
        a, b, _e = sums(rng.choices(weeks_, k=len(weeks_)))
        gaps.append(a - b if points else (b - a) / b)
    gaps.sort()
    lo, hi, up = gaps[DRAWS // 20], gaps[-DRAWS // 20 - 1], sum(g > 0 for g in gaps) / DRAWS
    gain = v - o if points else (o - v) / o
    ahead = sum((a > b) if points else (a < b) for a, b in each.values())
    behind = sum((a < b) if points else (a > b) for a, b in each.values())
    say = "Better" if gain >= better and up >= 0.9 and ahead >= need else "Worse" if gain <= -better and up <= 0.1 and behind >= need else "No real difference"
    return {"v": v, "ours": o, "gain": gain, "range": (lo, hi), "up": up, "ahead": ahead, "of": len(each), "each": each, "say": say}


def cells(rows, a, b):
    """judge()'s cells from two functions of a row that give a miss (or a hit)."""
    out = {}
    for r in rows:
        c = out.setdefault(r["s"], {}).setdefault(week(r["day"]), [0, 0, 0])
        c[0] += a(r)
        c[1] += b(r)
        c[2] += 1
    return out


def csi(rows, kv, ko):
    """{station: (Vernier's, ours)}: hours both forecast and measured strong over hours either."""
    out = {}
    for s in sorted({r["s"] for r in rows}):
        x = [r for r in rows if r["s"] == s]
        got = []
        for key, k in (("v", kv), ("ours", ko)):
            f = [r[key] * k[s, r["month"]] >= STRONG for r in x]
            true = [r["mph"] >= STRONG for r in x]
            either = sum(a or b for a, b in zip(f, true))
            got.append(sum(a and b for a, b in zip(f, true)) / either if either else None)
        if None not in got:
            out[s] = tuple(got)
    return out


def show(title, j, unit="mph"):
    f = (lambda x: f"{x:5.1f}") if unit != "share" else (lambda x: f"{100 * x:4.0f}%")
    print(f"\n{title}\n  Vernier {f(j['v'])}, ours {f(j['ours'])} {unit}; gain {100 * j['gain']:+.0f}% ({100 * j['range'][0]:+.0f} to {100 * j['range'][1]:+.0f}); ahead in {100 * j['up']:.0f}% of redraws, at {j['ahead']} of {j['of']}: {j['say']}")
    print("   " + ", ".join(f"{s} {f(a).strip()} v {f(b).strip()}" for s, (a, b) in j["each"].items()))


def storm_days(rows):
    return {s: len({r["day"] for r in rows if r["s"] == s}) for s in sorted({r["s"] for r in rows})}


def score(rows):
    """Every question, printed; returns the verdicts."""
    storm, out = enough(rows), {}
    n = storm_days(storm)
    drop = [s for s, d in n.items() if d < DAYS]
    if drop:
        print("Left out, too few storm days:", ", ".join(f"{s} ({n[s]})" for s in drop))
    top, spot = ([r for r in storm if r["spot"] == b and r["s"] not in drop] for b in (False, True))
    if len({r["s"] for r in top}) < 7:
        print("Too few tops")
        return {}
    kv, ko = learn(top, "v"), learn(top, "ours")
    miss = lambda key, k=None: lambda r: abs(round(r[key] * (k[r["s"], r["month"]] if k else 1)) - r["mph"])  # noqa: E731
    out[1] = judge(cells(top, miss("v"), miss("ours")))
    show("1. Strength on top, as it comes, storm hours", out[1])
    out[2] = judge(cells(top, miss("v", kv), miss("ours", ko)))
    show("2. Strength on top, level taken out: decides", out[2])
    print("   factors, Vernier's then ours:", ", ".join(f"{s} {sum(r['mph'] for r in x) / sum(r['v'] for r in x):.2f} {sum(r['mph'] for r in x) / sum(r['ours'] for r in x):.2f}" for s in sorted({r["s"] for r in top}) for x in [[r for r in top if r["s"] == s]]))
    full = csi(top, kv, ko)
    wk, rng, wins = sorted({week(r["day"]) for r in top}), random.Random(SEED), 0
    byweek = {}
    for r in top:
        byweek.setdefault(week(r["day"]), []).append(r)
    for _ in range(DRAWS):
        c = csi([r for w in rng.choices(wk, k=len(wk)) for r in byweek[w]], kv, ko)
        wins += st.mean(a - b for a, b in c.values()) > 0 if c else 0
    a, b, ahead = st.mean(x[0] for x in full.values()), st.mean(x[1] for x in full.values()), sum(x > y for x, y in full.values())
    out[3] = {"say": "Better" if wins >= 0.9 * DRAWS and ahead >= 5 else "Worse" if wins <= 0.1 * DRAWS and len(full) - ahead >= 5 else "No real difference", "v": a, "ours": b}
    print(f"\n3. Strong hours, both over either: Vernier {a:.2f}, ours {b:.2f}; ahead in {100 * wins / DRAWS:.0f}% of redraws, at {ahead} of {len(full)}: {out[3]['say']}\n   " + ", ".join(f"{s} {x:.2f} v {y:.2f}" for s, (x, y) in full.items()))
    side = [r for r in top if r["mph"] >= 10 and r["side"] is not None]
    out[4] = judge(cells(side, lambda r: turn(r["vway"], r["side"]) <= 45, lambda r: turn(r["way"], r["side"]) <= 45), 0.05, 5, True)
    show("4. Direction, within 45 degrees", out[4], "share")
    out[5] = judge(cells(spot, miss("v"), miss("ours")))
    show("5. Down the mountain, storm hours", out[5])
    use = {r["s"] for r in top}
    air = [r for r in rows if not r["spot"] and r["lift"] and r["f"] is not None and r["s"] in use]
    out["6 as it comes"] = judge(cells(air, lambda r: abs(r["vf"] - r["f"]), lambda r: abs(r["of"] - r["f"])))
    show("6. Temperature, lift hours, as it comes", out["6 as it comes"], "F")
    show("   the same without Copper", judge(cells([r for r in air if r["s"] != "CCU"], lambda r: abs(r["vf"] - r["f"]), lambda r: abs(r["of"] - r["f"]))), "F")
    sv, so = learn(air, "vf", shift=True), learn(air, "of", shift=True)
    out[6] = judge(cells(air, lambda r: abs(r["vf"] + sv[r["s"], r["month"]] - r["f"]), lambda r: abs(r["of"] + so[r["s"], r["month"]] - r["f"])))
    show("6. Temperature, lift hours, one shift a mountain: decides", out[6], "F")
    print("   shifts, Vernier's then ours:", ", ".join(f"{s} {st.mean(r['f'] - r['vf'] for r in x):+.1f} {st.mean(r['f'] - r['of'] for r in x):+.1f}" for s in sorted(use) for x in [[r for r in air if r["s"] == s]] if x))
    days = {}
    for r in air:
        days.setdefault((r["s"], r["day"]), []).append(r)
    mid = []
    for (s, d), x in days.items():
        if len(x) >= 2:
            c = lambda t, m: st.median(sd.chill(round(r[t]), round(r[m] * (kv if m == "v" else ko)[s, r["month"]] if m != "mph" else r["mph"])) for r in x)  # noqa: E731, B023
            if (s, x[0]["month"]) in kv:
                mid.append({"s": s, "day": d, "a": abs(c("vf", "v") - c("f", "mph")), "b": abs(c("of", "ours") - c("f", "mph"))})
    show("   feels-like, each day's middle value (no say)", judge(cells(mid, lambda r: r["a"], lambda r: r["b"])), "F")

    print("\nPrinted, no say")
    for name, x in (("tops it never learned from", [r for r in top if r["k"] in NEW]), ("the other tops", [r for r in top if r["k"] not in NEW])):
        show(f"2, {name}", judge(cells(x, miss("v", kv), miss("ours", ko)), need=2))
    lift = [r for r in rows if not r["spot"] and r["lift"] and (r["s"], r["month"]) in kv]
    show("lift hours, wind, question 2's factors", judge(cells(lift, miss("v", kv), miss("ours", ko))))
    show("strongest within 300 m, own factor, against ours", judge(cells(top, miss("near", learn(top, "near")), miss("ours", ko))))
    show("Vernier's physics-only first step, own factor, against ours", judge(cells(top, miss("prior", learn(top, "prior")), miss("ours", ko))))
    print("\nBy measured strength, storm hours, tops: forecast less measured, mph (as it comes, then level taken out)")
    for lo, hi in ((0, 12), (12, 25), (25, 35), (35, 200)):
        x = [r for r in top if lo <= r["mph"] < hi]
        if x:
            d = lambda key, k=None: st.mean(r[key] * (k[r["s"], r["month"]] if k else 1) - r["mph"] for r in x)  # noqa: E731, B023
            print(f"  {lo:3} to {hi:3}: {len(x):5} hours, Vernier {d('v'):+5.1f} {d('v', kv):+5.1f}, ours {d('ours'):+5.1f} {d('ours', ko):+5.1f}")
    x = [r for r in top if r["s"] == "AMB"]
    if x:
        kh = learn(x, "hrrr")
        print(f"\nAlta, {len(x)} storm hours, {sum(r['ours'] != r['hrrr'] for r in x)} with Utah's own forecast; average miss as each comes, then level taken out: Vernier {st.mean(map(miss('v'), x)):.1f} {st.mean(map(miss('v', kv), x)):.1f}, "
              f"the page {st.mean(map(miss('ours'), x)):.1f} {st.mean(map(miss('ours', ko), x)):.1f}, HRRR alone {st.mean(map(miss('hrrr'), x)):.1f} {st.mean(map(miss('hrrr', kh), x)):.1f} mph")
    return {q: x["say"] for q, x in out.items()}


def counts(rows):
    storm = enough(rows)
    n = storm_days(storm)
    for s in sorted({r["s"] for r in rows}):
        x = [r for r in rows if r["s"] == s]
        print(f"{s:6} {x[0]['k']:10} storm days {n.get(s, 0):3}, storm hours {sum(r['s'] == s for r in storm):4}, lift hours {sum(r['lift'] for r in x):4}, with temperature {sum(r['f'] is not None for r in x):4}; months {' '.join(sorted({r['month'][5:] for r in x}))}")


def tries(folder):
    """Invented readings: the truth is ours, or Vernier's, or half and half, times 1.3 at every place, with a miss shared by a day and one by the hour."""
    for name, w in (("truth is ours", 0), ("half and half", 0.5), ("truth is Vernier's", 1)):
        rng, day = random.Random(7), {}

        def invent(r, w=w, rng=rng, day=day):
            e = day.setdefault((r["k"], r["day"]), rng.gauss(0, 0.15))
            f = lambda a, b: 1.3 * (w * a + (1 - w) * b) * (1 + e + rng.gauss(0, 0.25))  # noqa: E731
            r["mph"] = max(0, f(r["v"], r["ours"]))
            r["side"] = (r["vway"] if rng.random() < w else r["way"]) + rng.gauss(0, 30)
            r["f"] = None if r["f"] is None else w * r["vf"] + (1 - w) * r["of"] + 2 + 10 * e + rng.gauss(0, 2)
        print(f"\n######## {name}")
        print(score(table(folder, invent=invent)))


def group(folder):
    """Question 2 again, on every third hour of each run (PLAN §100, "Added after the first read")."""
    got = {}
    for p in sorted(folder.glob("group-*.csv")):
        for line in p.read_text().splitlines():
            t, d, h, s, mph, way = line.split(",")
            if int(h) % 3 == 0:
                got[s, d, int(h)] = float(mph), float(way)
    for zero in (False, True):
        rows = enough(table(folder, zero))
        n = storm_days(rows)
        top = []
        for r in rows:
            g = got.get((r["s"], r["day"].isoformat(), round((r["t"] - dt.datetime.combine(r["day"], dt.time(0), UTC)) / H)))
            if g and not r["spot"] and n[r["s"]] >= DAYS:
                top.append(r | {"g": g[0], "gway": g[1]})
        k = {a: learn(top, a) for a in ("g", "v", "ours")}
        miss = lambda a: lambda r: abs(round(r[a] * k[a][r["s"], r["month"]]) - r["mph"])  # noqa: E731, B023
        print(f"\n######## {len(top)} hours{', every zero dropped' if zero else ''}")
        show("2 by the group: decides", judge(cells(top, miss("g"), miss("ours"))))
        show("the single one on the same hours", judge(cells(top, miss("v"), miss("ours"))))
        show("the group, tops it never learned from", judge(cells([r for r in top if r["k"] in NEW], miss("g"), miss("ours")), need=2))
        print("strong hours, both over either, group v ours:", ", ".join(f"{s} {a:.2f} v {b:.2f}" for s, (a, b) in csi([r | {"v": r["g"]} for r in top], k["g"], k["ours"]).items()))


def main(argv):
    what, folder = argv[0], pathlib.Path(argv[1])
    if what == "counts":
        counts(table(folder))
    elif what == "tries":
        tries(folder)
    elif what == "group":
        group(folder)
    elif what == "read":
        if "--reviewed" not in argv:
            sys.exit("The rules and this code are reviewed first (PLAN §100); then add --reviewed.")
        first = score(table(folder))
        print("\n================ every zero dropped")
        second = score(table(folder, True))
        print("\nVerdicts:", {q: a if a == second.get(q) else "Not settled" for q, a in first.items()})
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
