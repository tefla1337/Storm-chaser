#!/usr/bin/env python3
"""How many inches an inch of water makes at Alta's Collins stake in a warm, wet storm. Definitions: research/PLAN.md section 30. A description; one-off.
  python3 research/warm_wet_alta.py ALTA_COLLINS_DAILY_CSV BOARDS_DIR L0_DIR [RESEARCH_DATA_CHECKOUT]
BOARDS_DIR holds section 24's boards.csv and aside.csv (alta_ratio_fit.py `table`); L0_DIR holds backtest/l0_700's CLN_*.csv (research-data).
The checkout adds NBM's own ratio on the 33 storms of pick_alta_low.py. Ratios are inches of snow per inch of water, both as recorded.
Bands are 700 mb temperature, C, averaged over the storm by the stake's water; wind in knots. A report day D is 4 am D to 4 am D+1, MST."""
import collections
import csv
import datetime as dt
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import alta_ratio_fit as rf  # noqa: E402

D1, DRY, WET, VERY, WARM, LEAST = dt.timedelta(1), .10, 2., 3., -7.5, 10
EDGES, BANDS = (-10, -7.5, -5), ("-10 and colder", "-7.5 to -10", "-5 to -7.5", "warmer than -5")
UP700, KT = (3000 - rf.GROUND) / 400, 1.94384            # 700 mb as a share of the way from the stake to 400 m over it


def band(t):
    return BANDS[int(np.searchsorted(EDGES, t, side="left"))]        # -10.0 is cold, -7.5 is not warm


def flow(u, v):
    d = np.degrees(np.arctan2(-u, -v)) % 360
    return "NW" if 280 <= d < 340 else "SW-W" if 200 <= d < 280 else "other"


def runs(days):
    """Storms: lists of consecutive dates with DRY or more of water. days: {date: (snow, water)}; an absent date is dry."""
    out = []
    for d in sorted(d for d, (_, w) in days.items() if w >= DRY - 1e-9):
        if out and out[-1][-1] == d - D1:
            out[-1].append(d)
        else:
            out.append([d])
    return [r for r in out if (11, 15) <= (r[0].month, r[0].day) or (r[0].month, r[0].day) <= (4, 15)]


def wettest3(run, days):
    return max((run[i:i + 3] for i in range(max(1, len(run) - 2))), key=lambda r: sum(days[d][1] for d in r))


def storm(run, days, air):
    """One storm's numbers. air: {date: [(water, t, u, v, speed, snow, utah, bent)]}, a half day or a day each. None where the air is known for under 80% of the water."""
    snow, water = (sum(days[d][k] for d in run) for k in (0, 1))
    parts = [p for d in run for p in air.get(d, ())]
    held = sum(p[0] for p in parts)
    if held < .8 * water:
        return None
    a = np.array(parts, float)
    t, u, v, speed = np.average(a[:, 1:5], axis=0, weights=a[:, 0])
    s = {"d": run[0], "n": len(run), "winter": rf.winter(run[0]), "snow": snow, "water": water, "r": snow / water, "t": t, "band": band(t), "warm": t > WARM,
         "flow": flow(u, v), "kt": speed, "perday": water / len(run), "third": None, "finish": None, "utah": None, "bent": None}
    if not np.isnan(a[:, 5]).any():                                # half-day boards
        s["utah"], s["bent"] = ((a[:, 0] * a[:, k]).sum() / held for k in (6, 7))
        s["third"] = thirds(a) if a[:, 5].sum() else None
    if len(run) > 1:
        q = {d: np.average([p[1] for p in air[d]], weights=[p[0] for p in air[d]]) for d in run if d in air}
        if run[-1] in q and len(q) > 1:
            rest = [d for d in run[:-1] if d in q]
            dt_ = q[run[-1]] - np.average([q[d] for d in rest], weights=[days[d][1] for d in rest])
            x = days[run[-1]][0] / days[run[-1]][1] / max(1e-9, sum(days[d][0] for d in run[:-1]) / sum(days[d][1] for d in run[:-1]))
            s["finish"] = "colder" if dt_ <= -1 and x >= 1.1 else "upside" if dt_ >= 1 and x <= 1 / 1.1 else "mixed"
            s["last"], s["x"] = days[run[-1]][0], x
    return s


def thirds(a):
    """Share of the snow in the warmest and the coldest third of the water; a board on a line is split by its water."""
    a = a[np.argsort(-a[:, 1])]
    w, s = np.r_[0, np.cumsum(a[:, 0])] / a[:, 0].sum(), np.r_[0, np.cumsum(a[:, 5])] / a[:, 5].sum()
    return np.interp(1 / 3, w, s), 1 - np.interp(2 / 3, w, s)


def load(alta, boards, l0):
    with open(alta) as f:
        days = {dt.date.fromisoformat(r["date"]): (float(r["new_snow"] or 0), float(r["new_water"] or 0)) for r in csv.DictReader(f)}
    days = {d: x for d, x in days.items() if rf.winter(d) in range(2004, 2026)}
    air, half = collections.defaultdict(list), [rf.load(boards / n) for n in ("boards.csv", "aside.csv")]
    bend = rf.fit(half[0], [rf.BEND], None, np.ones(len(half[0]["snow"]), bool))              # section 24's frozen form, balloon weather
    for b in half:
        at = {k: b[k + "0"] + UP700 * (b[k + "400"] - b[k + "0"]) for k in "tuvw"}
        made = rf.snow(b, [rf.BEND], None, bend) / b["water"]
        for i, t in enumerate(b["start"]):
            air[(t - 4 * rf.HOUR).date()].append((b["water"][i], at["t"][i], *(KT * at[k][i] for k in "uvw"), b["snow"][i], b["utah"][i], made[i]))
    hours = {}
    for y in (2024, 2025):
        with open(l0 / f"CLN_{y}.csv") as f:
            for r in csv.DictReader(f):
                if "" not in (r["t"], r["ws"], r["wd"]):
                    hours[dt.datetime.fromisoformat(r["time"])] = tuple(float(r[k]) for k in ("t", "ws", "wd"))
    for d, (_, w) in days.items():
        if rf.winter(d) >= 2024 and w > 0:
            q = [hours.get(dt.datetime(d.year, d.month, d.day, 12) + k * rf.HOUR) for k in range(24)]
            if None not in q:
                t, ws, wd = np.array(q).T
                air[d].append((w, t.mean(), (-ws * np.sin(np.radians(wd))).mean(), (-ws * np.cos(np.radians(wd))).mean(), ws.mean(), np.nan, np.nan, np.nan))
    return days, air


def line(name, g):
    if not g:
        return f"| {name} | 0 |" + " |" * 7
    r, w = np.array([s["r"] for s in g]), [s["water"] for s in g]
    p = np.percentile(r, [50, 25, 75, 10, 90])
    return (f"| {name} | {len(g)}{'' if len(g) >= LEAST else ' (thin)'} | {len({s['winter'] for s in g})} | **{p[0]:.1f}** | {p[1]:.1f} to {p[2]:.1f} | {p[3]:.1f} to {p[4]:.1f} | "
            f"{sum(s['snow'] for s in g) / sum(w):.1f} | {np.median(w):.1f}\" | {np.median([s['snow'] for s in g]):.0f}\" |")


def apart(a, b, n=10000):
    """Median ratio of a over b's, less 1, and its 90% range with storms redrawn."""
    x, y, g = np.array([s["r"] for s in a]), np.array([s["r"] for s in b]), np.random.default_rng(30)
    z = np.median(x[g.integers(0, len(x), (n, len(x)))], 1) / np.median(y[g.integers(0, len(y), (n, len(y)))], 1) - 1
    return f"{np.median(x) / np.median(y) - 1:+.0%} (90% {np.percentile(z, 5):+.0%} to {np.percentile(z, 95):+.0%}; {len(a)} against {len(b)} storms)"


HEAD = "| | Storms | Winters | Middle | Middle half | 8 in 10 | All snow over all water | Middle water | Middle snow |\n" + "|---" * 9 + "|"


def tables(S):
    for name, lo, hi in (("2\"+ of water", WET, 99), ("3\"+", VERY, 99), ("2 to 3\"", WET, VERY), ("1 to 2\", beside it", 1, WET)):
        g = [s for s in S if lo - 1e-9 <= s["water"] < hi - 1e-9]
        print(f"\n{name}\n{HEAD}")
        for b in BANDS[::-1]:
            print(line(b, [s for s in g if s["band"] == b]))
        print(line("**warm: warmer than -7.5**", [s for s in g if s["warm"]]))
        print(line("the colder ones", [s for s in g if not s["warm"]]))
        for f in ("NW", "SW-W", "other"):
            print(line(f"warm, {f}", [s for s in g if s["warm"] and s["flow"] == f]))


def main(alta, boards, l0, rd=None):
    days, air = load(alta, pathlib.Path(boards), pathlib.Path(l0))
    R = runs(days)
    S = [s for r in R if (s := storm(r, days, air))]
    out = [r for r in R if sum(days[d][1] for d in r) >= WET and not storm(r, days, air)]
    print(f"{len(R)} storms, {len(S)} with their air known. Wet ones left out for it: {', '.join(str(r[0]) for r in out) or 'none'}")
    tables(S)
    wet = [s for s in S if s["water"] >= WET - 1e-9]
    warm, cold = [s for s in wet if s["warm"]], [s for s in wet if not s["warm"]]
    nw, sw = ([s for s in warm if s["flow"] == f] for f in ("NW", "SW-W"))
    r = np.array([s["r"] for s in warm])
    print(f"\n(1) warm against colder wet storms: {apart(warm, cold)}; under 12 to 1: {(r < 12).sum()} of {len(r)}; at 10 or more: {(r >= 10).sum()}")
    mid = np.median([s["r"] for s in cold])
    for y in sorted({s["winter"] for s in warm}):
        g = [s for s in warm if s["winter"] == y]
        n = sum(s["n"] for s in g)
        print(f"    {y}: {len(g)} warm storms, {n} days, middle {np.median([s['r'] for s in g]):.1f} against {mid:.1f}{' COUNTS' if n >= 10 and len(g) >= 3 else ''}")
    print(f"(2) warm northwest against warm southwest and west: {apart(nw, sw)}; middle temperature {np.median([s['t'] for s in nw]):.1f} and {np.median([s['t'] for s in sw]):.1f}")
    print(f"(3) warm, 3\"+ against 2 to 3\": {apart([s for s in warm if s['water'] >= VERY], [s for s in warm if s['water'] < VERY])}")
    print("(4) layers")
    for name, g in (("warm", warm), ("warm NW", nw), ("warm SW-W", sw), ("colder", cold)):
        t = np.array([s["third"] for s in g if s["third"]])
        c = collections.Counter(s["finish"] for s in g if s["finish"])
        print(f"    {name}: snow in the warmest and coldest third of the water {np.median(t, 0).round(2)} ({len(t)} storms); finish {dict(c)} of {sum(c.values())}")
    print("\nBeside them. Warm storms cut in half")
    for k in ("kt", "perday"):
        m = np.median([s[k] for s in warm])
        hi, lo = [s for s in warm if s[k] > m], [s for s in warm if s[k] <= m]
        print(f"    {k} over {m:.2f}: {apart(hi, lo)}; middles {np.median([s['r'] for s in hi]):.1f} and {np.median([s['r'] for s in lo]):.1f}; temperature {np.median([s['t'] for s in hi]):.1f} and {np.median([s['t'] for s in lo]):.1f}")
    for name, g in (("warm", warm), ("colder", cold)):
        g = [s for s in g if s["utah"]]
        x = {k: np.array([s[k] for s in g]) for k in ("r", "utah", "bent", "water")}
        print(f"    {name}, {len(g)} storms with boards: middle ratio {np.median(x['r']):.1f}, Utah's formula {np.median(x['utah']):.1f}, with the bend {np.median(x['bent']):.1f}; "
              f"its snow over the stake's {(x['utah'] * x['water']).sum() / (x['r'] * x['water']).sum():.2f} and {(x['bent'] * x['water']).sum() / (x['r'] * x['water']).sum():.2f}")
    print("\nReport days of 0.25\"+ in wet storms")
    wetdays, D = {d for r in R if sum(days[x][1] for x in r) >= WET - 1e-9 for d in r}, []
    for d in sorted(wetdays):
        if days[d][1] >= .25 - 1e-9 and (s := storm([d], days, air)):
            D.append(s)
    print(HEAD.replace("| Storms |", "| Days |"))
    for b in BANDS[::-1]:
        print(line(b, [s for s in D if s["band"] == b]))
    print(line("warmer than -7.5, 1\"+ of water", [s for s in D if s["warm"] and s["water"] >= 1]))
    print("\nThe storm's wettest three days, 2\"+ in them")
    W = [s for r in R if (s := storm(wettest3(r, days), days, air)) and s["water"] >= WET - 1e-9]
    print(HEAD)
    for b in BANDS[::-1]:
        print(line(b, [s for s in W if s["band"] == b]))
    ww = [s for s in W if s["warm"]]
    print(line("**warm**", ww))
    print(line("the colder ones", [s for s in W if not s["warm"]]))
    for f in ("NW", "SW-W", "other"):
        print(line(f"warm, {f}", [s for s in ww if s["flow"] == f]))
    print("\nWarm wet storms, densest first: first day, days, snow, water, ratio, C, wind, kt, finish, Utah's formula, with the bend")
    for s in sorted(warm, key=lambda s: s["r"]):
        print(f"    {s['d']} {s['n']:2d} {s['snow']:5.1f} {s['water']:5.2f} {s['r']:5.1f} {s['t']:6.1f} {s['flow']:>5} {s['kt']:3.0f} {s['finish'] or '-':>7} "
              + (f"{s['utah']:5.1f} {s['bent']:5.1f}" if s["utah"] else ""))
    after(warm, nw, sw, cold, out, days, air)
    if rd:
        nbm(pathlib.Path(rd), alta)


def after(warm, nw, sw, cold, out, days, air):
    """Looked at after the tables: they can qualify the reading, not decide it."""
    print("\nAfter the look")
    old = [s for s in warm if s["d"] != dt.date(2020, 2, 5)]
    print(f"    without Feb 2020: {np.median([s['r'] for s in old]):.1f}; northwest against southwest and west {apart([s for s in nw if s in old], sw)}")
    print(f"    middle wind, warm northwest {np.median([s['kt'] for s in nw]):.0f} kt, southwest and west {np.median([s['kt'] for s in sw]):.0f}, colder storms {np.median([s['kt'] for s in cold]):.0f}")
    for name, g in (("warm", warm), ("colder", cold)):
        c = [s for s in g if s["finish"] == "colder"]
        print(f"    {name}, colder finishes: {len(c)}, middle last day {np.median([s['last'] for s in c]):.1f}\", 4\"+ on it {sum(s['last'] >= 4 for s in c)} of {len(g)}")
    g = [s for s in warm if s["utah"]]
    fell = np.array([s["snow"] for s in g])
    steps = dict(zip(BANDS, (16, 13, 10, 8)))
    made = {"8 to 1 warmer than -5, 10 to -7.5, 13 to -10, 16 colder, half day by half day": [sum(p[0] * steps[band(p[1])] for k in range(s["n"]) for p in air.get(s["d"] + k * D1, ())) / sum(p[0] for k in range(s["n"]) for p in air.get(s["d"] + k * D1, ())) * s["water"] for s in g],
            "12 to 1": [12 * s["water"] for s in g], "Utah's formula": [s["utah"] * s["water"] for s in g], "with the bend": [s["bent"] * s["water"] for s in g]}
    for k, v in made.items():
        print(f"    {len(g)} warm storms, their own water at {k}: average miss {np.abs(np.array(v) - fell).mean():.1f}\", all of it {np.sum(v) / fell.sum():.2f} of what fell")
    a, y = np.array([[1, s["t"], s["kt"], s["flow"] == "NW"] for s in warm], float), np.log([s["r"] for s in warm])
    g, solve = np.random.default_rng(30), lambda i: np.exp(np.linalg.lstsq(a[i], y[i], rcond=None)[0]) - 1
    z = np.array([solve(g.integers(0, len(y), len(y))) for _ in range(4000)])
    for k, name in ((1, "each C warmer"), (2, "each knot"), (3, "northwest wind")):
        print(f"    warm storms, all three fitted at once, {name}: {solve(slice(None))[k]:+.0%} (90% {np.percentile(z[:, k], 5):+.0%} to {np.percentile(z[:, k], 95):+.0%})")
    print("    storms of 5 days or fewer: warm {:.1f}, colder {:.1f}".format(*(np.median([s["r"] for s in g if s["n"] <= 5]) for g in (warm, cold))))
    print("    wet storms without air: " + ", ".join(f"{r[0]} {sum(days[d][0] for d in r) / sum(days[d][1] for d in r):.1f}" for r in out))


def nbm(rd, alta):
    import pick_alta_low as pk
    with open(alta) as f:
        rows = {dt.date.fromisoformat(r["date"]): (float(r["new_snow"] or 0), float(r["new_water"] or 0)) for r in csv.DictReader(f)}
    cases = [(a, b) for c, (reg, a, b) in pk.rp.case_spans(HERE.parent).items() if reg == "utah" and c[5:] in pk.FILED]
    snow, water = pk.load_nbm(rd)
    wind, by = pk.bs.load_l0(rd / "backtest", pk.SITE), collections.defaultdict(list)
    for d, _ in pk.pool(rows, {a + i * D1 for a, b in cases for i in range((b - a).days + 1)}):
        opens = pk.rp.report_end_utc(pk.fc.CLOCK[pk.SITE], d)
        s, w = pk.nbm(snow, d - D1, pk.ff.N_CYCLE, 0, opens, pk.ff.M_TO_IN), pk.nbm(water, d - D1, pk.ff.W_CYCLE, pk.ff.W_FIRST_END, opens, 1 / pk.ff.MM)
        a = pk.bs.summarize_700(wind, [t for i in range(1, 4) for t in pk.fc.report_hours(pk.SITE, d + i * D1)], pk.MIN_WIND_H)
        if a and s is not None and w:
            by["warm" if a["t"] > WARM else "colder"].append((s / w, sum(rows[x][0] for x in pk.span(d)) / sum(rows[x][1] for x in pk.span(d))))
    print("\nNBM v4 on pick_alta_low.py's 33 storms, those with air on file (a plain average of temperature there, not by water)")
    for k, v in by.items():
        x = np.array(v)
        print(f"    {k}: {len(x)} storms, NBM's ratio {np.median(x[:, 0]):.1f}, the stake's {np.median(x[:, 1]):.1f}; NBM fluffier in {(x[:, 0] > x[:, 1]).sum()}")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(*sys.argv[1:])
