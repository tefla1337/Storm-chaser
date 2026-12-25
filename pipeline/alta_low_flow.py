#!/usr/bin/env python3
"""Does the water run short at Alta in northwest wind, warm or cold? Fifteen older winters of one global model. Rules: research/PLAN.md section 26.

Usage:
    alta_low_flow.py counts <reforecast.csv>                       days and storms per cell, and what is thin; the stake is never opened
    alta_low_flow.py power  <reforecast.csv> [--tries N]           the rules tried on the real forecasts with invented falls; the stake is never opened
    alta_low_flow.py score  <reforecast.csv> <alta_collins_daily.csv> <snowbird.csv> <out.md> --reviewed

`score` refuses without --reviewed (rules before results) and while more than MAX_GAPS forecast days are missing. Needs numpy.
<reforecast.csv> is pipeline/alta_low_flow_fetch.py's file; <alta_collins_daily.csv> branch climo's; <snowbird.csv> SNOTEL 766's daily accumulated
precipitation (date, inches), read only for the line that leaves out the absent days with 0.3"+ at that gauge.

Definitions (section 26):
  Day     the 00z run's date D, Nov 15 to Apr 15. n = water forecast for hours 12 to 36, inches; R = the Collins water of row D, snow beside it; no row = none fell.
  Flow    direction of the vector-mean 700 mb wind and mean temperature of the run's hours 12 to 36, ends at half weight.
  Storm   a run of consecutive days with n >= CUT. A drier day, or one without a forecast, ends it. Drawn from forecasts alone.
  Vote    one a storm, against the median comparison day in the band; ties are dropped.
  Index   sum(R) on the claim's days / sum(n x k), k = sum(R) / sum(n) of the comparison days in the same band of n.
"""
import argparse
import csv
import datetime as dt
import hashlib
import math
import pathlib
import statistics
import sys

import numpy as np

WINTERS = tuple(range(2004, 2019))
CUT = 0.10
BANDS = ((0.10, 0.25), (0.25, 0.50), (0.50, 1.0), (1.0, math.inf))
STORM_BANDS = ((0.10, 0.50), (0.50, 1.0), (1.0, 2.0), (2.0, math.inf))
BAND_DAYS, BAND_STORMS = 10, 5
NW, COLD_C = (280, 340), -10.0
CLAIMS = {"N1": "nw warm", "N2": "nw cold"}
OTHERS = ("other warm", "other cold")
TWIN = {"N1": "other warm", "N2": "other cold"}      # the same temperature class, for check (g)
NAME = {"N1": "northwest, warmer than -10 C", "N2": "northwest, -10 C or colder"}
MIN_DAYS, MIN_STORMS, MIN_WINTERS, WINTER_STORMS = 40, 20, 8, 3
SIDE_STORMS = 10                                      # check (f)
TAIL, TAIL5, EFFECT = 0.025, 0.05, 1.10               # 5% shared by two claims; the wider tail; a miss worth a reason
TAIL_OPP = 0.01                                       # "opposite" only: at 2.5% it came up 4 to 6 times in 100 with no effect (section 26)
BIG_Q = 0.75
BOOT_N, SEED = 10000, 20261225
MAX_GAPS = 10
GAUGE_IN = 0.3
STARTS, HOURS, WEIGHT = (12, 18, 24, 30), (12, 18, 24, 30, 36), (0.5, 1, 1, 1, 0.5)
D1 = dt.timedelta(days=1)


# ---------------------------------------------------------------- forecasts only
def season_days(y):
    return [dt.date(y, 11, 15) + D1 * i for i in range((dt.date(y + 1, 4, 15) - dt.date(y, 11, 15)).days + 1)]


def flow_class(wd, t):
    return f"{'nw' if NW[0] <= wd < NW[1] else 'other'} {'cold' if t <= COLD_C else 'warm'}"


def mean_flow(us, vs, ts):
    u, v, t = (sum(w * x for w, x in zip(WEIGHT, xs)) / sum(WEIGHT) for xs in (us, vs, ts))
    return math.degrees(math.atan2(-u, -v)) % 360, t


def load_forecasts(path, near=False):
    """{day: {"n", "wd", "t", "cell"}}. near: the nearest grid point's water instead of the four around the stake."""
    out = {}
    for r in csv.DictReader(open(path)):
        wd, t = mean_flow(*([float(r[f"{k}{h}"]) for h in HOURS] for k in "uvt"))
        n = sum(float(r[f"{'n' if near else 'p'}{h}"]) for h in STARTS) / 25.4
        out[dt.date.fromisoformat(r["day"])] = {"n": n, "wd": wd, "t": t, "cell": flow_class(wd, t)}
    return out


def build_days(fc):
    """Days with n >= CUT, each with its winter and storm. Nothing about what fell."""
    rows = []
    for y in WINTERS:
        prev = None
        for d in season_days(y):
            f = fc.get(d)
            if f is None or f["n"] < CUT:
                prev = None
                continue
            prev = dict(f, day=d, winter=y, storm=prev["storm"] if prev else d.isoformat())
            rows.append(prev)
    return rows


def pick(rows, *cells):
    return [r for r in rows if r["cell"] in cells]


def storms(rs):
    return len({r["storm"] for r in rs})


def big_line(rows):
    """The top quarter of all forecast days, any flow."""
    return float(np.quantile([r["n"] for r in rows], BIG_Q))


def counting(rows, claim):
    out = []
    for y in WINTERS:
        c, o = (pick([r for r in rows if r["winter"] == y], *k) for k in ((CLAIMS[claim],), OTHERS))
        if storms(c) >= WINTER_STORMS and len(o) >= BAND_DAYS and storms(o) >= BAND_STORMS:
            out.append(y)
    return out


def thin(rows, claim):
    c, o = pick(rows, CLAIMS[claim]), pick(rows, *OTHERS)
    have = ((len(c), MIN_DAYS, "claim days"), (storms(c), MIN_STORMS, "claim storms"), (storms(o), MIN_STORMS, "other-flow storms"),
            (len(counting(rows, claim)), MIN_WINTERS, "winters that count"))
    return [f"{n} {what}, needs {want}" for n, want, what in have if n < want]


# ---------------------------------------------------------------- the index
def groups(other, bands=BANDS):
    """bands, each with too few comparison days or storms joined to the one below (the lowest joins the one above)."""
    def short(g):
        rs = [r for r in other if g[0] <= r["n"] < g[1]]
        return len(rs) < BAND_DAYS or storms(rs) < BAND_STORMS
    gs = list(bands)
    for i in range(len(gs) - 1, 0, -1):
        if short(gs[i]):
            gs[i - 1:i + 1] = [(gs[i - 1][0], gs[i][1])]
    if len(gs) > 1 and short(gs[0]):
        gs[:2] = [(gs[0][0], gs[1][1])]
    return gs


def band(n, gs):
    return next(i for i, (lo, hi) in enumerate(gs) if lo <= n < hi)


def table(claim_rows, other, gs, key="R", unit="storm"):
    """One line a unit (storm or winter): claim R; per band: claim n, other R, other n."""
    ids = {k: i for i, k in enumerate(sorted({r[unit] for r in claim_rows + other}))}
    m = np.zeros((len(ids), 1 + 3 * len(gs)))
    for r in claim_rows:
        m[ids[r[unit]], 0] += r[key]
        m[ids[r[unit]], 1 + 3 * band(r["n"], gs)] += r["n"]
    for r in other:
        b = 1 + 3 * band(r["n"], gs)
        m[ids[r[unit]], b + 1] += r[key]
        m[ids[r[unit]], b + 2] += r["n"]
    return m


def index_of(t):
    """Index from summed columns (..., 1 + 3 bands). A band without comparison days in a redraw takes the rate of all bands. nan: nothing to divide by."""
    t = np.atleast_2d(t)
    cn, oR, on = t[:, 1::3], t[:, 2::3], t[:, 3::3]
    with np.errstate(divide="ignore", invalid="ignore"):
        whole = oR.sum(1, keepdims=True) / on.sum(1, keepdims=True)
        k = np.where(on > 0, oR / np.where(on > 0, on, 1), whole)
        e = (cn * k).sum(1)
        return np.where(e > 0, t[:, 0] / e, np.nan)


def index(claim_rows, other, key="R", bands=BANDS):
    if not claim_rows or not other:
        return None
    v = float(index_of(table(claim_rows, other, groups(other, bands), key).sum(0))[0])
    return None if math.isnan(v) else v


def redraw(claim_rows, other, unit="storm", n=BOOT_N, seed=SEED, key="R", bands=BANDS):
    """Sorted index over redraws of whole units, bands as set on the real days."""
    m = table(claim_rows, other, groups(other, bands), key, unit)
    rng, out = np.random.default_rng(seed), []
    for i in range(0, n, 1000):
        w = rng.multinomial(len(m), np.full(len(m), 1 / len(m)), size=min(1000, n - i))
        out.append(index_of(w @ m))
    v = np.concatenate(out)
    return np.sort(v[~np.isnan(v)])


def quantile(v, q):
    """Nearest rank."""
    return float(v[min(len(v) - 1, max(0, math.ceil(q * len(v)) - 1))])


def votes(claim_rows, other):
    """(votes over the median comparison day in the band, storms voting): one vote a storm, shared among its claim days."""
    gs, by = groups(other), {}
    line = [statistics.median(r["R"] / r["n"] for r in other if lo <= r["n"] < hi) for lo, hi in gs]
    for r in claim_rows:
        d = r["R"] / r["n"] - line[band(r["n"], gs)]
        if abs(d) > 1e-9:
            by.setdefault(r["storm"], []).append(d > 0)
    return math.fsum(sum(v) / len(v) for v in by.values()), len(by)


# ---------------------------------------------------------------- the verdict
def evaluate(rows, claim, n=BOOT_N):
    c, o = pick(rows, CLAIMS[claim]), pick(rows, *OTHERS)
    res = {"claim": claim, "days": len(c), "storms": storms(c), "thin": thin(rows, claim)}
    if res["thin"]:
        return dict(res, outcome="too thin")
    b, w = redraw(c, o, n=n), redraw(c, o, "winter", n=n)
    res.update(index=index(c, o), low=quantile(b, TAIL), top=quantile(b, 1 - TAIL_OPP), top5=quantile(b, 1 - TAIL5), winter_low=quantile(w, TAIL5))
    res["winters"] = {y: index(*([r for r in rs if r["winter"] == y] for rs in (c, o))) for y in counting(rows, claim)}
    k, m = res["votes"] = votes(c, o)
    line = big_line(rows)
    cb, ob = ([r for r in rs if r["n"] >= line] for rs in (c, o))
    res["big"] = index(cb, ob) if min(storms(cb), storms(ob)) >= SIDE_STORMS else None
    twin = pick(rows, TWIN[claim])
    res["twin"] = index(c, twin) if storms(twin) >= MIN_STORMS else None
    won = [v for v in res["winters"].values() if v is not None]
    res["checks"] = {"(a) storms redrawn": res["low"] > 1, "(b) size": res["index"] >= EFFECT, "(c) winters redrawn": res["winter_low"] > 1,
                     "(d) winters": 2 * sum(v > 1 for v in won) > len(won), "(e) storm votes": 2 * k > m,
                     "(f) biggest days": res["big"] is None or res["big"] > 1, "(g) same temperature": res["twin"] is None or res["twin"] > 1}
    res["outcome"] = outcome(res)
    return res


def outcome(res):
    """First match wins."""
    if res["top"] < 1:
        return "opposite"
    if res["top5"] < EFFECT:
        return "no"
    return "shown" if all(res["checks"].values()) else "not shown"


# ---------------------------------------------------------------- what fell (score only)
def load_stake(path):
    """{date: (water, snow)}. A date without a row had none (section 26)."""
    return {dt.date.fromisoformat(r["date"]): (float(r["new_water"] or 0), float(r["new_snow"] or 0)) for r in csv.DictReader(open(path))}


def add_fallen(rows, stake):
    return [dict(r, R=stake.get(r["day"], (0.0, 0.0))[0], S=stake.get(r["day"], (0.0, 0.0))[1]) for r in rows]


def storm_rows(rows, stake):
    """One row a storm: n = its forecast; R = what fell on its days and the one either side. A side day shared by two storms counts with the earlier.
    A storm's cell: 'nw warm' / 'nw cold' when it holds such a day (cells is the set), 'other' when it holds no northwest day."""
    by, taken = {}, {r["day"] for r in rows}
    for r in rows:
        by.setdefault(r["storm"], []).append(r)
    out = []
    for k in sorted(by):
        rs = by[k]
        days = [r["day"] for r in rs]
        for d in (days[0] - D1, days[-1] + D1):
            if d not in taken:
                taken.add(d)
                days.append(d)
        cells = {r["cell"] for r in rs}
        out.append({"storm": k, "winter": rs[0]["winter"], "n": math.fsum(r["n"] for r in rs), "cells": cells,
                    "R": math.fsum(stake.get(d, (0.0, 0.0))[0] for d in days), "nw": any(c.startswith("nw") for c in cells)})
    return out


def storm_index(rows, claim, stake, n=BOOT_N):
    st = storm_rows(rows, stake)
    c, o = [s for s in st if CLAIMS[claim] in s["cells"]], [s for s in st if not s["nw"]]
    return {"index": index(c, o, bands=STORM_BANDS), "low": quantile(redraw(c, o, n=n, bands=STORM_BANDS), TAIL5), "storms": len(c), "other": len(o)}


# ---------------------------------------------------------------- pages
def counts_lines(rows, gaps):
    line = big_line(rows)
    out = ["# Alta's water in northwest wind: counts only", "", f"Rules: `research/PLAN.md` section 26. Forecasts alone; the stake was never opened. Days / storms with "
           f'{CUT:.2f}"+ of water forecast. Forecast days missing: {len(gaps)}{" (" + ", ".join(map(str, gaps)) + ")" if gaps else ""}.', "",
           f'The biggest forecast days (top quarter): {line:.2f}" and up.', "", "| Winter | " + " | ".join((*CLAIMS.values(), *OTHERS)) + " | counts for |", "|---|---|---|---|---|---|"]

    def ds(rs):
        return f"{len(rs)} / {storms(rs)}"
    for y in WINTERS:
        rs = [r for r in rows if r["winter"] == y]
        out.append(f"| {y}-{(y + 1) % 100:02d} | " + " | ".join(ds(pick(rs, c)) for c in (*CLAIMS.values(), *OTHERS)) + " | "
                   + (", ".join(k for k in CLAIMS if y in counting(rows, k)) or "none") + " |")
    for name, rs in (("All", rows), ("Biggest", [r for r in rows if r["n"] >= line])):
        out.append(f"| **{name}** | " + " | ".join(ds(pick(rs, c)) for c in (*CLAIMS.values(), *OTHERS)) + " | |")
    out += ["", "| Forecast | " + " | ".join((*CLAIMS.values(), *OTHERS)) + " |", "|---|---|---|---|---|"]
    for lo, hi in BANDS:
        out.append(f'| {lo:.2f}"{"+" if hi == math.inf else f" to {hi:.2f}" + chr(34)} | ' + " | ".join(ds(pick([r for r in rows if lo <= r["n"] < hi], c)) for c in (*CLAIMS.values(), *OTHERS)) + " |")
    st = storm_rows(rows, {})
    out += ["", f"Storms: {len(st)}; with no northwest day: {sum(not s['nw'] for s in st)}; with a warm northwest day {sum('nw warm' in s['cells'] for s in st)}, a cold one {sum('nw cold' in s['cells'] for s in st)}.", ""]
    for c in CLAIMS:
        out.append(f"- {c} ({NAME[c]}): {'; '.join(thin(rows, c)) or 'enough to score'}; {len(counting(rows, c))} winters count; bands used {len(groups(pick(rows, *OTHERS)))}; "
                   f"check (g) {'can' if storms(pick(rows, TWIN[c])) >= MIN_STORMS else 'cannot'} block.")
    return out


def invent(rows, effect, sd, rng):
    """Falls with a true index of `effect` on both claims' days. The scatter (sd of the log) is shared: half of its variance by the storm, the rest by the day;
    a fifth of days catch a tenth of their due, and each winter leans by 0.15."""
    wl = {y: rng.normal(0, 0.15) for y in WINTERS}
    sl, out = {}, []
    for r in rows:
        s = sl.setdefault(r["storm"], rng.normal(0, sd * math.sqrt(0.5)))
        x = 2.0 * r["n"] * math.exp(wl[r["winter"]] + s + rng.normal(0, sd * math.sqrt(0.5)))
        out.append(dict(r, R=x * (0.1 if rng.random() < 0.2 else 1.0) * (effect if r["cell"].startswith("nw") else 1.0)))
    return out


def power_lines(rows, tries, n=1000):
    out = ["", "# The rules tried on invented falls", "", f"The real forecasts, falls made up, {tries} tries a cell, {n:,} redraws a try. In 100 tries:", "",
           "| Scatter | True index | " + " | ".join(f"{c}: shown / no / opposite" for c in CLAIMS) + " |", "|---|---|---|---|"]
    for name, sd in (("less", 0.6), ("more", 0.9)):
        for e in (1.0, 1.1, 1.25, 1.5):
            rng, got = np.random.default_rng(SEED), {c: [] for c in CLAIMS}
            for _ in range(tries):
                fake = invent(rows, e, sd, rng)
                for c in CLAIMS:
                    got[c].append(evaluate(fake, c, n)["outcome"])
            out.append(f"| {name} | {e:.2f} | " + " | ".join(" / ".join(f"{100 * got[c].count(k) / tries:.1f}" for k in ("shown", "no", "opposite")) for c in CLAIMS) + " |")
            print(out[-1], flush=True)
    return out


def f2(x):
    return "none" if x is None else f"{x:.2f}"


def score_lines(rows, near_rows, stake, gauge, n=BOOT_N, inputs=()):
    full, res = add_fallen(rows, stake), {}
    out = ["# Alta's water in northwest wind: result", "", "Rules and definitions: `research/PLAN.md` section 26. The index is water that fell over what other-flow days' rates say should have; 1.00 = no different.",
           f'Days the model had {CUT:.2f}" or more. Lines marked "beside it" decide nothing.', *([f"Inputs (sha256, first 8): {', '.join(inputs)}."] if inputs else []), ""]
    for c in CLAIMS:
        r = res[c] = evaluate(full, c, n)
        out += [f"## {c}, {NAME[c]}: {r['outcome']}", "", f"- Days / storms: {r['days']} / {r['storms']}."]
        if r["thin"]:
            out += [f"- Thin: {'; '.join(r['thin'])}.", ""]
            continue
        s = storm_index(full, c, stake, n)
        cl, o = pick(full, CLAIMS[c]), pick(full, *OTHERS)
        k = votes(cl, o)
        drop = {d for d in (x["day"] for x in full) if d not in stake and gauge.get(d, 0) >= GAUGE_IN}
        kept = [x for x in full if x["day"] not in drop]
        nr = add_fallen(near_rows, stake)
        out += [f"- Index {r['index']:.2f}; storms redrawn, 2.5% beyond the bottom {r['low']:.2f}, 1% beyond the top {r['top']:.2f}, 5% beyond the top {r['top5']:.2f}; winters redrawn, 5% beyond the bottom {r['winter_low']:.2f}.",
                "- By winter: " + ", ".join(f"{y}-{(y + 1) % 100:02d} {f2(v)}" for y, v in r["winters"].items()) + ".",
                f"- Storm votes (ties dropped): {k[0]:.1f} of {k[1]}. Biggest forecast days: {f2(r['big'])}. Against its own temperature class: {f2(r['twin'])}.",
                "- Checks: " + ", ".join(f"{a} {'yes' if v else 'no'}" for a, v in r["checks"].items()) + ".",
                f"- Whole storms: index {f2(s['index'])}, 5% beyond the bottom {s['low']:.2f} ({s['storms']} storms against {s['other']} with no northwest day): "
                f"{'counts for storm totals too' if r['outcome'] == 'shown' and s['low'] > 1 else 'nothing for storm totals'}.",
                f"- Beside it: snow index {f2(index(cl, o, 'S'))}; nearest grid point {f2(index(pick(nr, CLAIMS[c]), pick(nr, *OTHERS)))}; without {len(drop)} doubtful dry days {f2(index(pick(kept, CLAIMS[c]), pick(kept, *OTHERS)))}.",
                *([f"- Beside this {r['outcome']}: against other-flow days warmer than -10 C alone {f2(r['twin'])}; it decides nothing."] if c == "N1" and r["outcome"] in ("no", "opposite") else []),
                "", '| Forecast | days | fell per inch forecast: here | other flow |', "|---|---|---|---|"]
        for lo, hi in groups(o):
            a, b = ([x for x in rs if lo <= x["n"] < hi] for rs in (cl, o))
            rate = [f2(math.fsum(x["R"] for x in v) / math.fsum(x["n"] for x in v)) if v else "none" for v in (a, b)]
            out.append(f'| {lo:.2f}"{"+" if hi == math.inf else f" to {hi:.2f}" + chr(34)} | {len(a)}, {len(b)} | {rate[0]} | {rate[1]} |')
        out.append("")
    both = all(r["outcome"] == "shown" for r in res.values())
    out += [f'"At any temperature" may be written: {"yes" if both else "no"}.', "", "## Water or fluff (described, not tested)", "",
            "| Days | n | water per inch of water forecast | snow per inch of water | snow per inch of water forecast |", "|---|---|---|---|---|"]
    for cell in (*CLAIMS.values(), *OTHERS):
        rs = pick(full, cell)
        N, R, S = (math.fsum(x[k] for x in rs) for k in ("n", "R", "S"))
        out.append(f"| {cell} | {len(rs)} | {R / N:.2f} | {f'{S / R:.1f}' if R else 'none'} | {S / N:.1f} |")
    return out


def load_gauge(path):
    """{date: inches caught that day} from daily accumulations stamped at the day's end."""
    acc = {}
    for r in csv.reader(open(path)):
        if len(r) > 1 and r[0][:2] == "20" and r[1]:
            acc[dt.date.fromisoformat(r[0])] = float(r[1])
    return {d: round(v - acc[d - D1], 2) for d, v in acc.items() if d - D1 in acc}


def sha8(path):
    return f"{path.name} {hashlib.sha256(path.read_bytes()).hexdigest()[:8]}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("counts", "power", "score"))
    ap.add_argument("forecasts", type=pathlib.Path)
    ap.add_argument("rest", nargs="*", type=pathlib.Path)
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--tries", type=int, default=400)
    a = ap.parse_args(argv)
    if a.mode == "score" and not a.reviewed:
        sys.exit("refused: the rules and the code are reviewed first; then add --reviewed")
    if (a.mode == "score") != (len(a.rest) == 3) or (a.mode != "score" and a.rest):
        sys.exit("refused: score takes the stake, the gauge and the page to write; counts and power take the forecasts alone")
    fc = load_forecasts(a.forecasts)
    rows, gaps = build_days(fc), [d for y in WINTERS for d in season_days(y) if d not in fc]
    if a.mode == "counts":
        print("\n".join(counts_lines(rows, gaps)))
    elif a.mode == "power":
        power_lines(rows, a.tries)
    else:
        if len(gaps) > MAX_GAPS:
            sys.exit(f"refused: {len(gaps)} forecast days are missing; run the fetch again")
        a.rest[2].write_text("\n".join(score_lines(rows, build_days(load_forecasts(a.forecasts, near=True)), load_stake(a.rest[0]), load_gauge(a.rest[1]),
                                                 inputs=[sha8(p) for p in (a.forecasts, *a.rest[:2])])) + "\n")
        print(a.rest[2].read_text())


if __name__ == "__main__":
    main()
