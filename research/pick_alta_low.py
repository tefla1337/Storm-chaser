#!/usr/bin/env python3
"""Picks two past Alta storms the forecasts under-called, and prints the whole pool they came from. Rule, and how its loose
points are read: cases/BACKLOG.md, "Alta storms the forecasts under-called" (committed before this was written or run).
  python3 research/pick_alta_low.py RESEARCH_DATA_CHECKOUT ALTA_COLLINS_DAILY_CSV
The checkout needs blend/asnow, blend/core and backtest/l0_700; the csv is data/alta_collins_daily.csv on the climo branch.
Clock, wind mean and NBM archive reading are pipeline/'s (flow_claims, formula_fit, backtest_score, replay).
In the table, snow and water are inches; "x" is stake over NBM; x snow = x water times x ratio (ratio = inches of snow per inch
of water). "Next run" is the run a day later, dated the storm's first date: shown only, it picks nothing.
A description of few storms, picked on being low, so a shortfall in the "low" class is there by construction."""
import csv
import datetime as dt
import math
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
import backtest_score as bs  # noqa: E402
import flow_claims as fc  # noqa: E402
import formula_fit as ff  # noqa: E402
import replay as rp  # noqa: E402

SITE, D1, DAYS, HOURS = "CLN", dt.timedelta(days=1), 3, 72
SEASONS = range(2020, 2026)
WATER_MIN, LOW, WELL, NW, MIN_WIND_H = 2.2, 1.5, (0.8, 1.25), (280, 340), 60
CLASSES = ("low", "between", "called well", "high")


def span(first, reach=0):
    return {first + i * D1 for i in range(-reach, DAYS + reach)}


def pool(rows, filed_days):
    """[(first date, filed)]: the unfiled windows wettest down, then the filed ones in what room is left."""
    wins = []
    for y in SEASONS:
        ski = set(fc.mornings(y))
        wins += [(-round(sum(rows[x][1] for x in span(d)), 2), -sum(rows[x][0] for x in span(d)), d)
                 for d in sorted(ski) if span(d) <= ski and span(d) <= rows.keys()]
    taken, out = set(), []
    for filed in (False, True):
        for w, _, d in sorted(wins):
            if -w >= WATER_MIN and bool(span(d, 1) & filed_days) == filed and not span(d, 1) & taken:
                taken |= span(d)
                out.append((d, filed))
    return out


def nbm(stored, run_date, cycle, first_end, opens, factor):
    """Inches from one run over the 72 h of 6 h periods nearest the window (leads first_end + 6j), or None."""
    r = stored.get(run_date)
    if r is None or r["cycle"] != cycle:
        return None
    a = ff.nearest_end(ff.hours_between(ff.run_dt(run_date, int(cycle)), opens), first_end)
    vals = [r["ends"].get(a + 6 * i) for i in range(1, HOURS // 6 + 1)]
    return None if any(v is None for v in vals) else math.fsum(vals) * factor


def load_nbm(rd):
    labels = [bs.season_label(y)[:7] for y in SEASONS]
    snow = {d: {"cycle": ff.N_CYCLE if e["cycles"] == {ff.N_CYCLE} else None,
                "ends": {b: v for (s, a, b), v in e["vals"].items() if s == SITE and b - a == 6}}
            for d, e in ff.load_asnow(rd, labels).items()}
    water = {d: {"cycle": e["cycle"], "ends": {h: v for (s, h), v in e["vals"].items() if s == SITE}}
             for d, e in rp.load_blend(rd, "core", labels).items()}
    return snow, water


def class_of(x):
    if x is None:
        return "no NBM"
    return "low" if x >= LOW else "high" if x < WELL[0] else "called well" if x <= WELL[1] else "between"


def off_nw(wd):
    """Degrees outside the northwest range, 0 inside it."""
    return 0 if NW[0] <= wd <= NW[1] else min(abs((wd - e + 180) % 360 - 180) for e in NW)


def over(a, b):
    return a / b if a is not None and b else None


def f(x, nd=1):
    return "-" if x is None else f"{x:.{nd}f}"


def main(rd, alta_csv):
    rd = pathlib.Path(rd)
    with open(alta_csv, newline="") as fh:
        rows = {dt.date.fromisoformat(r["date"]): (float(r["new_snow"] or 0), float(r["new_water"] or 0)) for r in csv.DictReader(fh)}
    cases = {c: (a, b) for c, (reg, a, b) in rp.case_spans(HERE.parent).items() if reg == "utah"}
    filed_days = {a + i * D1 for a, b in cases.values() for i in range((b - a).days + 1)}
    snow, water = load_nbm(rd)
    wind = bs.load_l0(rd / "backtest", SITE)

    out = []
    for d, filed in pool(rows, filed_days):
        opens = rp.report_end_utc(fc.CLOCK[SITE], d)
        s = {"d": d, "snow": sum(rows[x][0] for x in span(d)), "water": sum(rows[x][1] for x in span(d)),
             "case": ", ".join(c for c, (a, b) in sorted(cases.items()) if any(a <= x <= b for x in span(d, 1))) if filed else "no"}
        for tag, run in (("", d - D1), ("2", d)):
            s["ns" + tag] = nbm(snow, run, ff.N_CYCLE, 0, opens, ff.M_TO_IN)
            s["nw" + tag] = nbm(water, run, ff.W_CYCLE, ff.W_FIRST_END, opens, 1 / ff.MM)
            s["xs" + tag], s["xw" + tag] = over(s["snow"], s["ns" + tag]), over(s["water"], s["nw" + tag])
        s["r"], s["nr"] = over(s["snow"], s["water"]), over(s["ns"], s["nw"])
        s["xr"] = over(s["r"], s["nr"])
        hours = [t for i in range(1, DAYS + 1) for t in fc.report_hours(SITE, d + i * D1)]
        s["wind"] = bs.summarize_700(wind, hours, MIN_WIND_H)
        s["class"], s["class2"] = class_of(s["xs"]), class_of(s["xs2"])
        s["match"] = bool(s["wind"]) and off_nw(s["wind"]["wd"]) == 0 and s["wind"]["t"] > fc.COLD_C
        out.append(s)

    low = [s for s in out if s["class"] == "low" and s["case"] == "no"]
    picks = [(s, "match") for s in sorted((s for s in low if s["match"]), key=lambda s: -s["water"])[:2]]
    rest = sorted((s for s in low if not s["match"] and s["wind"]), key=lambda s: (off_nw(s["wind"]["wd"]), -s["water"]))
    picks += [(s, "FILL") for s in rest[:2 - len(picks)]]

    print("| First date | Stake snow | Water | Ratio | NBM snow | Water | Ratio | x snow | x water | x ratio | From | kt | C | Warm NW | Class | "
          "Next run x snow | x water | Class | Filed |\n" + "|---" * 19 + "|")
    for s in sorted(out, key=lambda s: -s["water"]):
        w = s["wind"] or {}
        print(f"| {s['d']} | {s['snow']:.1f} | {s['water']:.2f} | {f(s['r'])} | {f(s['ns'])} | {f(s['nw'], 2)} | {f(s['nr'])} | {f(s['xs'], 2)} | "
              f"{f(s['xw'], 2)} | {f(s['xr'], 2)} | {f(w.get('wd'), 0)} | {f(w.get('ws'), 0)} | {f(w.get('t'))} | "
              f"{'?' if not w else 'yes' if s['match'] else 'no'} | {s['class']} | {f(s['xs2'], 2)} | {f(s['xw2'], 2)} | {s['class2']} | {s['case']} |")

    print("\nPicks:")
    for s, how in picks:
        print(f"  {s['d']} to {s['d'] + 2 * D1}: {how}; {s['water']:.2f}\" of water, {s['xs']:.2f} times NBM's snow")
    print(f"Matches in the pool, unfiled: {sum(s['match'] for s in low)}. Low and unfiled without wind: "
          + (", ".join(str(s["d"]) for s in low if not s["wind"]) or "none"))
    print("Controls: " + ", ".join(f"{s['d']} ({s['case']})" if s["case"] != "no" else str(s["d"])
                                   for s in sorted(out, key=lambda s: s["d"]) if s["class"] == "called well"))
    for y in SEASONS:
        gone = [str(d) for d in fc.mornings(y) if d not in rows]
        no_wind = sum(1 for s in out if bs.season_of(s["d"]) == y and not s["wind"])
        if gone or no_wind:
            print(f"{bs.season_label(y)[:7]}: dates not in Alta's record: {', '.join(gone) or 'none'}; pool storms without wind: {no_wind}")

    print("\nMedians by class (n; with wind):")
    for c in CLASSES:
        g = [s for s in out if s["class"] == c]
        def md(k, xs=g):
            v = [s[k] for s in xs if s[k] is not None]
            return statistics.median(v) if v else None
        winds = [s["wind"] for s in g if s["wind"]]
        print(f"  {c}: n {len(g)}; x snow {f(md('xs'), 2)}, x water {f(md('xw'), 2)}, x ratio {f(md('xr'), 2)}; stake ratio {f(md('r'))}, NBM ratio "
              f"{f(md('nr'))}; {len(winds)} with wind: {f(statistics.median(w['t'] for w in winds) if winds else None)} C, northwest "
              f"{sum(off_nw(w['wd']) == 0 for w in winds)}, warmer than {fc.COLD_C:g} C {sum(w['t'] > fc.COLD_C for w in winds)}, both {sum(s['match'] for s in g)}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
