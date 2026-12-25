#!/usr/bin/env python3
"""What is missing from Utah's snow ratio formula at Alta? One change at a time on 13 winters, then one read of seven set aside. Rules: research/PLAN.md section 24. One-off.

Usage:
    alta_ratio_fit.py pull  WORK PART             balloons and gauge into WORK/raob and WORK/snotel; PART 0, 1 or 2 takes a third of the winters
    alta_ratio_fit.py table WORK BOARDS...        WORK/boards.csv, tuning winters only (BOARDS: Utah's 12-hour Collins files)
    alta_ratio_fit.py loop  WORK                  every try so far, scored winter by winter with that winter left out
    alta_ratio_fit.py table WORK BOARDS... --reviewed     the set-aside winters too, into WORK/aside.csv
    alta_ratio_fit.py final WORK --reviewed       the one read

BOARDS: CLN_1999_2023_complete_v2.csv and 20250409_CLN_2023_2024_complete_Wasserstein.csv, University of Utah Hive (Alta-Collins 12-hour snow and water; a board is named by when it starts, MST).
Balloons: Salt Lake City, 00Z and 12Z, Iowa State's archive. Gauge: Snowbird SNOTEL (766), 9,170 ft, hourly. Needs numpy. A winter is named by the year it starts in.
"""
import collections
import csv
import datetime as dt
import json
import pathlib
import sys
import time
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "pipeline"))
import app_maps as am  # noqa: E402

ASIDE = (2005, 2007, 2009, 2011, 2013, 2015, 2017)
TUNE = tuple(y for y in range(2004, 2024) if y not in ASIDE)
GROUND = am.STAKE["CLN"] * .3048
UP = np.array([0, 400, 800, 1500, 2400, 3000, 4000, 5000])      # meters above the stake
LEAST, STORM, GAP = .05, .3, 24        # inches on a board that counts; the least a storm holds; hours between boards of one storm
RAOB = "https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?station=KSLC&sts={}T00:00:00Z&ets={}T00:00:00Z"
SNOTEL = "https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/data?stationTriplets=766:UT:SNTL&elements=PREC,TOBS&duration=HOURLY&beginDate={}%2000:00&endDate={}%2023:00"
HOUR = dt.timedelta(hours=1)


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=90) as r:
                return r.read()
        except OSError:
            if k == 3:
                raise
            time.sleep(10)


def pull(work, part):
    for d in ("raob", "snotel"):
        (work / d).mkdir(parents=True, exist_ok=True)
    for y in range(2004 + part, 2024, 3):
        for m in (11, 12, 1, 2, 3, 4):
            a = dt.date(y + (m < 8), m, 1)
            b = (a + dt.timedelta(32)).replace(day=2)           # the last board needs the 1st's balloon
            f = work / "raob" / f"m{a:%Y%m}.csv"
            if not f.exists():
                f.write_bytes(get(RAOB.format(a, b)))
                time.sleep(2)
        f, rows = work / "snotel" / f"{y}.csv", collections.defaultdict(dict)
        if not f.exists():
            for a, b in ((f"{y}-10-31", f"{y + 1}-01-31"), (f"{y + 1}-02-01", f"{y + 1}-05-01")):
                for e in json.loads(get(SNOTEL.format(a, b)))[0]["data"]:
                    if e["stationElement"]["ordinal"] == 1:
                        for v in e["values"]:
                            rows[v["date"]][e["stationElement"]["elementCode"]] = v.get("value")
            with open(f, "w", newline="") as o:
                w = csv.writer(o)
                w.writerow(["mst", "PREC", "TOBS"])
                w.writerows([t, r.get("PREC"), r.get("TOBS")] for t, r in sorted(rows.items()))


def number(x):
    return float(x) if x not in ("", "M", "None", None) else np.nan


def ice_humidity(t, dew):
    """Humidity against ice below freezing, percent, from temperature and dew point in C."""
    e = 6.112 * np.exp(17.67 * dew / (dew + 243.5))
    return 100 * e / np.where(t < 0, 6.112 * np.exp(22.46 * t / (t + 272.62)), 6.112 * np.exp(17.67 * t / (t + 243.5)))


def balloon(q):
    """{t, w, u, v, h}: one sounding's rows read at UP above the stake, straight lines by height between its levels; None where it doesn't reach."""
    q = sorted((r for r in q if r["pressure_mb"] != "M"), key=lambda r: -float(r["pressure_mb"]))
    lp, z = np.array([-np.log(float(r["pressure_mb"])) for r in q]), np.array([number(r["height_m"]) for r in q])
    ok = ~np.isnan(z)
    if ok.sum() < 5:
        return None
    z = np.where(ok, z, np.interp(lp, lp[ok], z[ok]))              # some months list a wind level's pressure but not its height
    kt, to = np.array([number(r["speed_kts"]) for r in q]) * .514444, np.radians([number(r["drct"]) for r in q])
    out = {}
    for k, v in (("t", [number(r["tmpc"]) for r in q]), ("d", [number(r["dwpc"]) for r in q]), ("w", kt), ("u", -kt * np.sin(to)), ("v", -kt * np.cos(to))):
        v = np.array(v)
        a, i = np.unique(z[~np.isnan(v)], return_index=True)
        if len(a) < 4 or a[0] > GROUND or a[-1] < GROUND + UP[-1]:
            return None
        out[k] = np.interp(GROUND + UP, a, v[~np.isnan(v)][i])
    out["h"] = ice_humidity(out["t"], out.pop("d"))
    return out


def soundings(work):
    by = collections.defaultdict(list)
    for f in sorted((work / "raob").glob("m*.csv")):
        with open(f) as o:
            for r in {tuple(r.items()) for r in csv.DictReader(o)}:
                r = dict(r)
                by[r["validUTC"][:13]].append(r)
    return {k: b for k, q in by.items() if k[-2:] in ("00", "12") and (b := balloon(q))}


def gauge(work):
    out = {}
    for f in sorted((work / "snotel").glob("*.csv")):
        with open(f) as o:
            out.update({dt.datetime.strptime(r["mst"], "%Y-%m-%d %H:%M"): (number(r["PREC"]), number(r["TOBS"])) for r in csv.DictReader(o)})
    return out


def winter(t):
    return t.year if t.month > 7 else t.year - 1


def table(work, files, winters, name):
    """One row a board with water: the stake's snow and water, the average of the balloons near its two ends, and the gauge's thirds."""
    air, hours, rows, seen = soundings(work), gauge(work), [], set()
    none, last = (np.nan, np.nan), {}
    for f in files:
        with open(f) as o:
            for a, snow, water in list(csv.reader(o))[1:]:
                t = dt.datetime.strptime(a, "%Y-%m-%d %H")
                last[t] = number(snow)
                if t in seen or winter(t) not in winters or t.month in (5, 6, 7, 8, 9, 10) or not number(water) >= LEAST or np.isnan(number(snow)):
                    continue
                seen.add(t)
                ends = [air.get(f"{t + k * HOUR:%Y-%m-%d %H}") for k in (8, 20)]      # a board from 4 am MST, 11Z: the 12Z and 00Z balloons
                if None in ends:
                    continue
                g = np.array([hours.get(t + k * HOUR, none) for k in range(13)])
                p = g[::4, 0]                       # the gauge at the start, 4 h, 8 h and the end; a missing or falling reading, or far more than the stake's water, leaves the timing unknown
                p = np.maximum.accumulate(p) if not np.isnan(p).any() and p.max() - p[0] <= 2 * number(water) + .3 else np.full(4, np.nan)
                row = {"start": t, "winter": winter(t), "snow": number(snow), "water": number(water), "before": last.get(t - 12 * HOUR, np.nan)}
                row |= {f"{k}{u}": round(float(ends[0][k][i] + ends[1][k][i]) / 2, 2) for k in "twuvh" for i, u in enumerate(UP)}
                row |= {f"part{k + 1}": round(p[k + 1] - p[k], 2) for k in range(3)} | {"air": round((np.nanmean(g[:, 1]) - 32) / 1.8, 2) if np.isfinite(g[:, 1]).any() else np.nan}
                rows.append(row)
    rows.sort(key=lambda r: r["start"])
    with open(work / name, "w", newline="") as o:
        w = csv.DictWriter(o, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows), "boards", dict(sorted(collections.Counter(r["winter"] for r in rows).items())))


def load(path):
    """{column: array}, plus Utah's ratio and each board's storm."""
    with open(path) as o:
        rows = list(csv.DictReader(o))
    b = {k: np.array([number(r[k]) for r in rows]) for k in rows[0] if k != "start"}
    t = [dt.datetime.fromisoformat(r["start"]) for r in rows]
    b["start"], b["storm"] = np.array(t), np.cumsum([0] + [(y - x) > GAP * HOUR for x, y in zip(t, t[1:])])
    u = am.UTAH
    b["utah"] = np.clip(u[0] + u[1] * (b["t400"] + 273.15) + u[2] * (b["t2400"] + 273.15) + u[3] * b["w400"] + u[4] * b["w2400"], 2, 35)
    return b


# ---- the model: Utah's ratio times exp(a sum of terms). Each term is one or more columns.
def tent(x, knots):
    """Straight lines between knots, flat outside: one column a knot."""
    return np.column_stack([np.interp(x, knots, row) for row in np.eye(len(knots))])


def one(x, scale, middle=0.):
    return np.clip((np.nan_to_num(x, nan=middle) - middle) / scale, -3, 3)[:, None]


def settle(b, dt_s=900.):
    """Share of a board's depth left after 12 h by a standard settling law (Anderson 1976: new-snow creep plus the weight above; CLM's constants), water falling as the gauge says."""
    out = []
    n = int(12 * 3600 / dt_s)
    parts = np.column_stack([b["part1"], b["part2"], b["part3"]])
    for mm, t, rho0, p in zip(b["water"] * 25.4, np.minimum(b["t0"], 0), 1000 / b["utah"], parts):
        p = p / p.sum() if np.nansum(p) >= .2 else np.ones(3) / 3
        m, rho = np.repeat(p, n // 3) / (n // 3) * mm, np.full(n, rho0)
        for k in range(1, n + 1):
            above = (np.cumsum(m[:k][::-1])[::-1] - m[:k] / 2)                 # kg/m2, the unit CLM's 9e5 kg s/m2 goes with
            rho[:k] *= 1 + dt_s * (2.777e-6 * np.exp(.04 * t - .046 * np.maximum(rho[:k] - 100, 0)) + above / (9e5 * np.exp(-.08 * t + .023 * rho[:k])))
        out.append((m / rho).sum() * rho0 / mm)
    return np.array(out)


FLAT = lambda b: np.ones((len(b["water"]), 1))  # noqa: E731
BEND = lambda b: tent(b["t400"], [-20, -14.5, -7])  # noqa: E731
WATER = lambda b: np.log(np.clip(b["water"], .1, 2) / .3)[:, None]  # noqa: E731
# name: (the try it is set against, its terms, fixed multiplier or None). Written in the order they were made; a kept try is the next one's rival.
TRIES = {
    "0 Utah x one trim": (None, [FLAT], None),
    "1 bend with temperature at 400 m": ("0 Utah x one trim", [BEND], None),
}
MAIN, WET = None, None      # the frozen forms: the last kept try without water, and with it


def design(b, terms):
    return np.column_stack([t(b) for t in terms])


def fit(b, terms, fixed, tr):
    """Least squares on snow per inch of water beside Utah's ratio; a board counts by its water. Gauss-Newton from no change."""
    x, u = design(b, terms)[tr], b["utah"][tr] * (fixed(b)[tr] if fixed else 1)
    y, w, c = b["snow"][tr] / b["water"][tr] / u, np.sqrt(b["water"][tr]), np.zeros(design(b, terms).shape[1])
    for _ in range(30):
        m = np.exp(x @ c)
        step = np.linalg.lstsq(x * (m * w)[:, None], (y - m) * w, rcond=None)[0]
        c = c + step
        if np.abs(step).max() < 1e-7:
            break
    return c


def snow(b, terms, fixed, c):
    return b["water"] * np.clip(b["utah"] * (fixed(b) if fixed else 1) * np.exp(design(b, terms) @ c), 2, 35)


def left_out(b, terms, fixed):
    out = np.zeros(len(b["snow"]))
    for y in np.unique(b["winter"]):
        te = b["winter"] == y
        out[te] = snow(b, terms, fixed, fit(b, terms, fixed, ~te))[te]
    return out


def by_storm(b, made):
    """[storms: stake snow, made snow, water, winter], storms of STORM or more."""
    k = b["storm"].astype(int)
    s = np.column_stack([np.bincount(k, x) for x in (b["snow"], made, b["water"])] + [np.bincount(k, b["winter"]) / np.bincount(k)])
    return s[s[:, 2] >= STORM - 1e-9]


def miss(s):
    return np.abs(s[:, 1] - s[:, 0])


def gain(new, old, n=4000):
    """Share of the old average miss taken away, its 5th, 2.5th and 97.5th percentiles with storms redrawn, and winters closer."""
    a, b = miss(new), miss(old)
    i = np.random.default_rng(24).integers(0, len(a), (n, len(a)))
    g = 1 - a[i].mean(1) / b[i].mean(1)
    return 1 - a.mean() / b.mean(), *np.percentile(g, [5, 2.5, 97.5]), sum(a[old[:, 3] == y].mean() < b[old[:, 3] == y].mean() for y in np.unique(old[:, 3]))


def heavy(b, made, least=.75):
    q = b["water"] >= least
    return b["snow"][q].sum() / made[q].sum()


def loop(work):
    b = load(work / "boards.csv")
    if set(np.unique(b["winter"])) & set(ASIDE):
        sys.exit("a set-aside winter is in boards.csv")
    made = {"Utah as published": b["water"] * b["utah"]} | {k: left_out(b, t, f) for k, (_, t, f) in TRIES.items()}
    print(f"{len(b['snow'])} boards, {len(by_storm(b, b['snow']))} storms, {len(np.unique(b['winter']))} winters\n")
    print("| Try | Average miss a storm | Against | Gain (90% low end) | Winters closer | Stake over formula, boards of 0.75\"+ | Kept |\n|---|---|---|---|---|---|---|")
    for k, p in made.items():
        rival = TRIES[k][0] if k in TRIES else None
        s, g = by_storm(b, p), None
        if rival:
            g = gain(s, by_storm(b, made[rival]))
        print(f"| {k} | {miss(s).mean():.2f}\" | {rival or ''} | {f'{g[0]:+.1%} ({g[1]:+.1%})' if g else ''} | {f'{g[4]} of {len(np.unique(b["winter"]))}' if g else ''} | {heavy(b, p):.2f} | {('yes' if g[0] >= .01 and g[1] > 0 else 'no') if g else ''} |")
    for k, (_, t, f) in TRIES.items():
        print(k, "terms:", np.exp(fit(b, t, f, np.ones(len(b["snow"]), bool))).round(3))


def final(work):
    """Every form fitted on the 13 tuning winters, read once on the seven set aside."""
    b, q = load(work / "boards.csv"), load(work / "aside.csv")
    if set(np.unique(q["winter"])) != set(ASIDE):
        sys.exit("aside.csv is not the seven set-aside winters")
    whole, trim, first = np.ones(len(b["snow"]), bool), "0 Utah x one trim", "1 bend with temperature at 400 m"
    made = {"Utah as published": q["water"] * q["utah"]} | {k: snow(q, t, f, fit(b, t, f, whole)) for k, (_, t, f) in TRIES.items() if k in (trim, first, MAIN, WET)}
    s = {k: by_storm(q, p) for k, p in made.items()}
    print(f"{len(q['snow'])} boards, {len(s[trim])} storms, {len(np.unique(q['winter']))} winters")
    for k, p in made.items():
        print(f"{k}: average miss a storm {miss(s[k]).mean():.2f}\", all stake snow over all made {q['snow'].sum() / p.sum():.2f}, boards of 0.75\"+ {heavy(q, p):.2f}")
    for word, new, old, bar in (("main form", MAIN, trim, .05), ("first bend alone", first, trim, .05), ("later terms", MAIN, first, 0), ("water line", WET, MAIN, .05)):
        if new and new != old:
            g = gain(s[new], s[old])
            print(f"{word}, {new} against {old}: {'HOLDS' if g[0] >= bar and g[2] > 0 and g[4] >= 5 else 'DOES NOT HOLD'}. Gain {g[0]:+.1%} (95% {g[2]:+.1%} to {g[3]:+.1%}), {g[4]} of 7 winters closer")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("pull", "table", "loop", "final"):
        sys.exit(__doc__)
    WORK, REST = pathlib.Path(sys.argv[2]), [a for a in sys.argv[3:] if a != "--reviewed"]
    if sys.argv[1] == "pull":
        pull(WORK, int(REST[0]))
    elif sys.argv[1] == "table":
        table(WORK, REST, *((ASIDE, "aside.csv") if "--reviewed" in sys.argv else (TUNE, "boards.csv")))
    elif sys.argv[1] == "loop":
        loop(WORK)
    elif "--reviewed" in sys.argv and MAIN:
        final(WORK)
    else:
        sys.exit("the read waits for the frozen forms (MAIN, WET) and a review: PLAN section 24")
