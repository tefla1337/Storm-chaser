#!/usr/bin/env python3
"""Would Alta's corrected snow ratio serve better than the ratio inside Utah's RRFS chart? Rules: research/PLAN.md section 27. One-off.

Usage:
    rrfs_chart_ratio.py chart SAVE RAOB           the chart's own ratio at Alta by temperature, from its saved charts; no snow report is read
    rrfs_chart_ratio.py short SAVE RD WORK BOARDS... --reviewed     how much water RRFS leaves out at the stake (Part 3's K), this winter and in early 2024
    rrfs_chart_ratio.py water WORK --reviewed     the one read: both ratios on the stake's own water, the seven winters section 24 set aside

SAVE: a checkout of runs-2026-27 (rrfs/). RD: of research-data (rrfs_snow/). RAOB: a folder of Salt Lake City balloon files (raob/m*.csv, from alta_ratio_fit.RAOB) covering the charts' dates.
WORK: alta_ratio_fit.py's folder, with boards.csv (the 13 tuning winters) and aside.csv (the seven); `short` also needs every winter of WORK/snotel, with 2026.csv the Snowbird gauge since Oct 31 (alta_ratio_fit.SNOTEL, its first sensor, one line an hour, as pull writes it). BOARDS: Utah's two 12-hour files.
"""
import collections
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent.parent / "pipeline")]
import alta_ratio_fit as rf  # noqa: E402
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import rrfs_snow as rs  # noqa: E402

CHART = rs.RATIO["CLN"]         # 16.3, section 20's one number for the chart at Alta, set from charts alone
BANDS = (-40, -18, -15.5, -13, -10, -8, -5, 10)
STEP, LEAST = 12, .1
RAINY = -5.                     # C, 400 m above the stake: from here up the chart turns toward rain, so the reading must stand without these boards


def corrected(t400, t2400, w400, w2400):
    """Utah's formula times the live bend, on balloon weather (so without NEAR's level, which is for GFS weather). C and m/s."""
    u = am.UTAH
    return np.clip(np.clip(u[0] + u[1] * (t400 + 273.15) + u[2] * (t2400 + 273.15) + u[3] * w400 + u[4] * w2400, 2, 35) * ar.bend("CLN", t400), 2, 35)


def charts(save):
    """{run: ({hour: water}, {hour: snow})}: the mean line of every verified Alta chart."""
    out = collections.defaultdict(lambda: ({}, {}))
    for f in sorted((save / "rrfs").glob("*.csv")):
        if not f.stem.endswith("-log"):
            with open(f) as o:
                for r in csv.DictReader(o):
                    if (r["site"], r["part"], r["member"], r["status"]) == ("CLN", "B", "mean", "verified") and r["value_in"]:
                        out[r["run_utc"]][r["var"] == "snow_utah"][int(r["lead_h"])] = float(r["value_in"])
    return out


def steps(got, air):
    """[water, snow, T 400, T 2,400, wind 400, wind 2,400] of each STEP hours of a chart with LEAST water, and when each began. Weather: the balloons, straight lines in time."""
    first = min(air)
    at = np.array([(k - first) / rf.HOUR for k in sorted(air)])
    wx = np.array([air[k] for k in sorted(air)])
    rows, when = [], []
    for run, (a, b) in sorted(got.items()):
        t0 = dt.datetime.strptime(run, "%Y%m%d%H")
        for h in range(0, 60, STEP):
            ends = [0. if k == 0 else x.get(k) for x in (a, b) for k in (h, h + STEP)]
            hours = [(t0 - first) / rf.HOUR + h + k for k in range(0, STEP + 1, 3)]
            if None in ends or ends[1] - ends[0] < LEAST or hours[-1] > at[-1] or hours[0] < 0:
                continue
            rows.append([ends[1] - ends[0], ends[3] - ends[2], *(np.interp(hours, at, wx[:, i]).mean() for i in range(4))])
            when.append(t0 + h * rf.HOUR)
    return np.array(rows), when


def chart(save, raob):
    air = {dt.datetime.strptime(k, "%Y-%m-%d %H"): [b["t"][1], b["t"][4], b["w"][1], b["w"][4]] for k, b in rf.soundings(raob).items()}
    got = charts(save)
    r, when = steps(got, air)
    own, ours = r[:, 1] / r[:, 0], corrected(*r[:, 2:].T)
    print(f"{len(got)} verified charts, {min(got)} to {max(got)}; {len(r)} stretches of {STEP} h with {LEAST}\"+ of water, {len(set(when))} different starts, {len({w.date() for w in when})} different days")
    print("the chart's ratio, 10/50/90%:", np.percentile(own, [10, 50, 90]).round(1), " ours:", np.percentile(ours, [10, 50, 90]).round(1), f" how they move together: {np.corrcoef(own, ours)[0, 1]:+.2f}")
    print("\n| C, 400 m above the stake | Stretches | Chart | Ours |\n|---|---|---|---|")
    for lo, hi in zip(BANDS, BANDS[1:]):
        m = (r[:, 2] >= lo) & (r[:, 2] < hi)
        if m.any():
            print(f"| {lo} to {hi} | {m.sum()} | {r[m, 1].sum() / r[m, 0].sum():.1f} | {np.average(ours[m], weights=r[m, 0]):.1f} |")


def made(b, flat):
    """Each form's snow on a table of boards."""
    return {"the chart's 16.3": b["water"] * CHART, "the best single ratio": b["water"] * flat, "ours": b["water"] * corrected(b["t400"], b["t2400"], b["w400"], b["w2400"])}


def verdict(gains):
    """Section 27's line, which every one of the gains (all boards; without the RAINY ones) must pass. Seven winters."""
    return "HOLDS" if all(g[0] >= .05 and g[2] > 0 and g[4] >= 5 for g in gains) else "DOES NOT HOLD"


def without_rainy(t):
    """The same boards and storms less those at RAINY or warmer; the storms are numbered afresh so none is empty."""
    m = t["t400"] < RAINY
    out = {k: v[m] for k, v in t.items()}
    out["storm"] = np.unique(out["storm"], return_inverse=True)[1]
    return out


def compare(t, flat):
    """Print each form's miss a storm on a table of boards; the gains of ours over the other two."""
    s = {k: rf.by_storm(t, p) for k, p in made(t, flat).items()}
    print(f"  {len(s['ours'])} storms, {len(t['snow'])} boards")
    for k, x in s.items():
        print(f"  {k}: average miss a storm {rf.miss(x).mean():.2f}\", made {x[:, 1].sum() / x[:, 0].sum():.2f} of the stake's snow")
    gains = [rf.gain(s["ours"], s[rival]) for rival in list(s)[:2]]
    for rival, g in zip(s, gains):
        print(f"  ours against {rival}: gain {g[0]:+.1%} (95% {g[2]:+.1%} to {g[3]:+.1%}), {g[4]} of {len(np.unique(t['winter']))} winters closer")
    return gains


def water(work):
    b, q = rf.load(work / "boards.csv"), rf.load(work / "aside.csv")
    if set(np.unique(q["winter"])) != set(rf.ASIDE) or set(np.unique(b["winter"])) != set(rf.TUNE):
        sys.exit("the winters are not section 24's")
    flat = b["snow"].sum() / b["water"].sum()
    print(f"best single ratio, all snow over all water of the 13 tuning winters: {flat:.1f}")
    read = []
    for name, t in (("The seven set aside", q), (f"The seven, without boards at {RAINY:g} C or warmer", without_rainy(q)), ("Beside it, the 13 tuning winters, which the bend was fitted on", b)):
        print(f"\n{name}")
        read.append(compare(t, flat)[0])
    print("\nThe reading:", verdict(read[:2]))
    for word, lo, hi in (("-5 C or warmer", -5, 99), ("-10 to -5 C", -10, -5), ("-18 to -10 C", -18, -10), ("colder than -18 C", -99, -18)):
        m = (q["t400"] >= lo) & (q["t400"] < hi)
        print(f"  the seven, boards {word}: {m.sum()}, the stake's ratio {q['snow'][m].sum() / q['water'][m].sum():.1f}, ours {made(q, flat)['ours'][m].sum() / q['water'][m].sum():.1f}")


def rrfs_days(save, first):
    """{day: inches of water, 08Z to 08Z}: the six runs' mean at Alta, from that day's 06z run, hours 2 to 26. A day short of a run or an hour is left out."""
    got = collections.defaultdict(dict)
    for f in sorted((save / "rrfs").glob("????????.csv")):
        with open(f) as o:
            for r in csv.DictReader(o):
                if (r["site"], r["part"], r["var"], r["status"]) == ("CLN", "A", "apcp", "ok") and r["run_utc"][8:] == "06" and r["lead_h"] in ("2", "26") and r["member"] in rs.FALL_MEMBERS:
                    got[dt.datetime.strptime(r["run_utc"][:8], "%Y%m%d").date()][r["member"], r["lead_h"]] = float(r["value_in"])
    return {d: np.mean([v[m, "26"] - v[m, "2"] for m in rs.FALL_MEMBERS]) for d, v in got.items() if d >= first and len(v) == 2 * len(rs.FALL_MEMBERS)}


def gauge(f):
    """{hour, PST as the gauge stamps it: its running total}."""
    with open(f) as o:
        return {dt.datetime.strptime(r["mst"], "%Y-%m-%d %H:%M"): v for r in csv.DictReader(o) if not np.isnan(v := rf.number(r["PREC"]))}


def gauge_days(f, first):
    """{day: inches}, midnight PST (08Z) to the next. A small fall is the gauge's jitter and stays, or the days would add up to more than it caught."""
    ends = {t.date(): v for t, v in gauge(f).items() if t.hour == 0}
    return {d: ends[d + dt.timedelta(1)] - v for d, v in ends.items() if d >= first and d + dt.timedelta(1) in ends}


def stake(boards):
    """[(a board's start, MST, its water)], every board of Utah's files, the smallest too."""
    rows = []
    for f in boards:
        with open(f) as o:
            rows += [(dt.datetime.strptime(a, "%Y-%m-%d %H"), rf.number(w)) for a, _, w in list(csv.reader(o))[1:]]
    return rows


def stake_over_gauge(work, rows):
    """All the stake's water of November to April over all the Snowbird gauge's rise, the winters of 2004-05 to 2023-24, and each winter's own."""
    water = collections.Counter()
    for t, w in rows:
        if t.month in (11, 12, 1, 2, 3, 4):
            water[rf.winter(t)] += w
    rise = {}
    for y in range(2004, 2024):
        g = gauge(work / f"snotel/{y}.csv")
        rise[y] = g[max(t for t in g if t <= dt.datetime(y + 1, 5, 1))] - g[min(t for t in g if t >= dt.datetime(y, 11, 1))]
    return sum(water[y] for y in rise) / sum(rise.values()), [water[y] / rise[y] for y in rise]


def spells(days, a, b, wet=.1):
    """A number for each day: wet days in a row (either says so) share one, a dry day has its own."""
    out, last = [], None
    for d in days:
        w = max(a[d], b[d]) >= wet
        out.append(out[-1] if w and last == d - dt.timedelta(1) else (out[-1] + 1 if out else 0))
        last = d if w else None
    return np.array(out)


def factor(caught, said, n=4000):
    """(caught over said, its 95% range with spells redrawn, days, inches caught, inches said)."""
    days = sorted(set(caught) & set(said))
    a, b, s = np.array([caught[d] for d in days]), np.array([said[d] for d in days]), spells(days, caught, said)
    a, b = np.bincount(s, a), np.bincount(s, b)
    i = np.random.default_rng(27).integers(0, len(a), (n, len(a)))
    return a.sum() / b.sum(), *np.percentile(a[i].sum(1) / b[i].sum(1), [2.5, 97.5]), len(days), a.sum(), b.sum()


def early_2024(rd, rows):
    """({day: the stake's water}, {day: RRFS's}), 4 am to 4 am, section 20's 2024 mornings, each under the day it began. rows: stake's."""
    with open(rd / "rrfs_snow/points.csv") as o:
        v = {(r["run_utc"], r["end_h"]): float(r["inches"]) for r in csv.DictReader(o) if (r["model"], r["site"], r["var"]) == ("rrfs", "CLN", "apcp") and r["run_utc"][:4] == "2024"}
    said = {dt.datetime.strptime(k[:8], "%Y%m%d").date(): x - v[k, "5"] for (k, h), x in v.items() if h == "29" and (k, "5") in v}
    caught = {d: 0. for d in said}
    for t, w in rows:
        if t.date() in caught:
            caught[t.date()] += w
    return caught, said


def short(save, rd, work, *boards):
    rows = stake(boards)
    times, each = stake_over_gauge(work, rows)
    print(f"the stake's water over the Snowbird gauge's, {len(each)} winters: {times:.2f} (by winter {min(each):.2f} to {max(each):.2f})")
    first = dt.date(2026, 11, 1)
    said, caught = rrfs_days(save, first), gauge_days(work / "snotel/2026.csv", first)
    for name, a, z in (("this winter", first, dt.date(2027, 5, 1)), ("  November", first, dt.date(2026, 12, 1)), ("  December on", dt.date(2026, 12, 1), dt.date(2027, 5, 1))):
        k, lo, hi, n, got, put = factor({d: v for d, v in caught.items() if a <= d < z}, {d: v for d, v in said.items() if a <= d < z})
        print(f"{name}, {n} days: gauge {got:.2f}\", RRFS {put:.2f}\", gauge over RRFS {k:.2f} ({lo:.2f} to {hi:.2f}); K, at the stake, {k * times:.2f} ({lo * times:.2f} to {hi * times:.2f})")
    caught, said = early_2024(rd, rows)
    k, lo, hi, n, got, put = factor(caught, said)
    print(f"early 2024, {n} days: stake {got:.2f}\", RRFS {put:.2f}\", K {k:.2f} ({lo:.2f} to {hi:.2f})")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 2 else ""
    if what == "chart" and len(sys.argv) == 4:
        chart(pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]))
    elif what == "water":
        if "--reviewed" not in sys.argv:
            sys.exit("the one read needs --reviewed: section 27's rules and this file reviewed first")
        water(pathlib.Path(sys.argv[2]))
    elif what == "short" and len(sys.argv) > 6:
        if "--reviewed" not in sys.argv:
            sys.exit("needs --reviewed")
        short(*(pathlib.Path(x) for x in sys.argv[2:] if x != "--reviewed"))
    else:
        sys.exit(__doc__)
