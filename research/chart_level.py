#!/usr/bin/env python3
"""Do the 15-day chart's ranges and days 10 to 14 hold up with its members at Utah's level instead of the gauge's?
Rules, readings and limits: research/PLAN.md section 42. One-off, on section 41's code (our_start.py).

Usage:
    chart_level.py pull   OUT [season ...]     section 41's pull for report mornings 10 to 14 -> OUT/<season>-<family>.csv.gz (forecasts only)
    chart_level.py counts DATA RUNS            how many windows, how far apart the two levels are: opens no report
    chart_level.py trial  DATA RUNS            how often each reading comes up on invented reports: opens no report
    chart_level.py score  DATA RUNS OUT.md --reviewed

DATA is a research-data checkout with our-start/ (mornings 2 to 9) and our-start/far/ (10 to 14), backtest/obs/, rendezvous-bowl/, ensembles/daily/. RUNS is a runs-<season> checkout with utah/<name>-fam.
"""
import collections
import datetime as dt
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import our_start as o  # noqa: E402
import plume15 as p15  # noqa: E402

NEAR, FAR = range(2, 10), range(10, 15)                                           # report mornings; Utah's chart ends inside morning 10
AIMS = {"possible": (.1, .9, .8), "likely": (.25, .75, .5)}                       # app/app.js: the members' 10 to 90% and 25 to 75%
OFF, BIG = .05, 12                                                                # how much further from its aim the share over the top must be to count, 5 points; inches in three mornings
BARE = .05                                                                        # inches: under this the chart's average morning can't set its own ratio
VIEWS = {"the whole run, mornings 2 to 14": (range(2, 3), 13, 0), "three mornings, first due 10 to 12": (range(10, 13), 3, 5), "three mornings, first due 3 to 7": (range(3, 8), 3, 5),
         "one morning, 10 to 14": (range(10, 15), 1, 1), "one morning, 2 to 9": (range(2, 10), 1, 1)}                  # first mornings, how many, least inches (the two levels' averages averaged)
MAIN = list(VIEWS)[:2]


def pull(out, seasons):
    o.MORNINGS, o.LAST = FAR, 360
    o.pull(out, seasons)


def at_utahs(chart, utah, by_morning=True):
    """The chart's members (mornings 2 to 14, member) moved to Utah's level as the app would: each morning times Utah's average over the chart's; past Utah's last morning, and where the chart has next to nothing,
    times the two totals' ratio over mornings 2 to 9. utah: its averages, mornings 2 to 9."""
    mean = chart[:len(utah)].mean(1)
    whole = utah.sum() / mean.sum() if mean.sum() > 0 else 1.
    ratio = np.full(len(chart), whole)
    if by_morning:
        ratio[:len(utah)] = np.divide(utah, mean, out=np.full(len(utah), whole), where=mean >= BARE)
    return chart * ratio[:, None]


def runs(data, runs_):
    """[(place, issue date, {level: {family: (mornings 2 to 14, member)}})]"""
    level, _ = o.utah_level(data, runs_)
    factors, winters, out = o.water_factors(data), p15.OLD + p15.NEW, []
    near, far = o.load(data, winters), o.load(data, winters, folder="our-start/far", mornings=FAR)
    for f0, c, d in sorted(near):
        if f0 != "ecmwf" or c not in o.PLACES or not all((f, c, d) in x for f in o.FAMS for x in (near, far)):
            continue
        s, got = p15.winter(d), {"gauge": {}, "utah": {}, "one": {}}
        for f in o.FAMS:
            up = factors[c, f, s] * np.concatenate([o.trim_left_out(c, s), np.full(len(FAR), o.TRIM_LEFT_OUT.get(s, .9) / .9 if c == "CLN" else 1.)])
            chart = np.concatenate([near[f, c, d]["chart"], far[f, c, d]["chart"]]) * up[:, None]
            utah = near[f, c, d]["utah"].mean(1) * level[c, f]
            got["gauge"][f], got["utah"][f], got["one"][f] = chart, at_utahs(chart, utah), at_utahs(chart, utah, False)
        out.append((c, d, got))
    return out


def quantiles(sets, qs):
    """app/app.js share(): every ensemble weighs the same and the value is a member's."""
    v, w = np.concatenate(sets), np.concatenate([np.full(len(x), 1 / len(x) / len(sets)) for x in sets])
    k = np.argsort(v, kind="stable")
    return v[k][np.minimum(np.searchsorted(np.cumsum(w[k]), np.asarray(qs) - 1e-9), len(v) - 1)]


def windows(rows, have, place, view):
    """[(issue date, what fell, {level: {family: members' inches}})]; have None leaves what fell out."""
    firsts, n, least = VIEWS[view]
    out = []
    for c, d, got in rows:
        if c != place:
            continue
        for m in firsts:
            sums = {k: {f: x[m - 2:m - 2 + n].sum(0) for f, x in v.items()} for k, v in got.items()}
            if np.mean([x.mean() for k in ("gauge", "utah") for x in sums[k].values()]) < least:
                continue
            y = 0 if have is None else [have.get(d + dt.timedelta(days=m + i)) for i in range(n)]
            if have is not None:
                if None in y:
                    continue
                y = sum(y)
            out.append((d, y, sums))
    return out


def verdict(change, r):
    """change: how much further from its aim the share over the top is at Utah's level, r its 95% range."""
    return "Worse" if change >= OFF and r[0] > 0 else "Better" if change <= -OFF and r[1] < 0 else "No difference shown"


def read(ws, level, fams=tuple(o.FAMS)):
    """How one level did on some windows: the share of reports inside each range, under and over it, and beside the average."""
    y, sets = np.array([w[1] for w in ws]), [[w[2][level][f] for f in fams] for w in ws]
    avg = np.array([np.mean([x.mean() for x in s]) for s in sets])
    out = dict(avg=avg, y=y, miss=np.abs(avg - y).mean(), over=(y > avg).mean(), total=avg.sum() / y.sum())
    for name, (lo, hi, _) in AIMS.items():
        ends = np.floor(np.array([quantiles(s, (lo, hi)) for s in sets]) + .5)    # whole inches, as the page shows them
        out[name] = (y >= ends[:, 0]) & (y <= ends[:, 1])
        out[name + " over"] = y > ends[:, 1]
        out[name + " ends"] = (y < ends[:, 0]).mean(), (y > ends[:, 1]).mean(), (ends[:, 1] - ends[:, 0]).mean()
    out["said"] = np.array([np.mean([(x >= BIG).mean() for x in s]) for s in sets])
    return out


def redraws(ws, view, n):
    """Whole 10-day blocks of issue dates; 20 for the whole run, whose 13 mornings reach past one (as section 21 does for its totals)."""
    return p15.Draws([w[0] for w in ws], length=20 if VIEWS[view][1] > 10 else 10, n=n, seed=o.SEED)


def change(a, b, name, dr):
    """Reports over the top of a range: (their share at the gauge's level, its range, at Utah's, its range, how much further from the aim, its range). The bottom end isn't read: it often sits at 0", and a dry report there counts as inside."""
    aim, one = 1 - AIMS[name][1], np.ones(len(a["y"]))
    (n, nn), (p, pp), (q, qq) = dr.sums(one, a[name + " over"] * 1., b[name + " over"] * 1.)
    return p / n, p15.span(pp / nn), q / n, p15.span(qq / nn), abs(q / n - aim) - abs(p / n - aim), p15.span(np.abs(qq / nn - aim) - np.abs(pp / nn - aim))


def counts(data, runs_):
    rows = runs(data, runs_)
    for c, name in o.PLACES.items():
        for view in VIEWS:
            ws = windows(rows, None, c, view)
            a, b = (np.array([np.mean([x.mean() for x in w[2][k].values()]) for w in ws]) for k in ("gauge", "utah"))
            print(f"{name}, {view}: {len(ws)} windows, {len(redraws(ws, view, 1).blocks)} blocks, Utah's level over the gauge's {b.sum() / a.sum():.2f}, average {a.mean():.1f}\" and {b.mean():.1f}\"")


def trial(data, runs_, tries=60, draws=400):
    """Invented reports that behave like one more member of one of the two levels, spells of five days hanging together: how often each reading of the possible range comes up. Opens no report."""
    rows = runs(data, runs_)
    for c, name in o.PLACES.items():
        for view in MAIN:
            ws = windows(rows, None, c, view)
            dr = redraws(ws, view, draws)
            _, spell = np.unique([w[0].toordinal() // 5 for w in ws], return_inverse=True)
            for truth in ("gauge", "utah"):
                got = collections.Counter()
                for k in range(tries):
                    g = np.random.default_rng(k)
                    z = .8 * g.standard_normal(spell.max() + 1)[spell] + .6 * g.standard_normal(len(ws))
                    q = [.5 * (1 + math.erf(x / 2 ** .5)) for x in z]
                    y = [float(quantiles([w[2][truth][f] for f in o.FAMS], [u])[0]) for w, u in zip(ws, q)]
                    a, b = (read([(w[0], v, w[2]) for w, v in zip(ws, y)], x) for x in ("gauge", "utah"))
                    d, r = change(a, b, "possible", dr)[4:]
                    got[verdict(d, r)] += 1
                print(f"{name}, {view}, reports like the {truth}'s level: " + ", ".join(f"{w} {n}" for w, n in got.most_common()), flush=True)


def score(data, runs_, n=o.DRAWS):
    rows, have, pc = runs(data, runs_), o.reports(data), p15.pc
    rg = lambda r: f"{100 * r[0]:.0f} to {100 * r[1]:.0f}"  # noqa: E731
    L = ["# The 15-day chart at the gauge's level and at Utah's", "", "Rules: `research/PLAN.md` section 42. Script: `research/chart_level.py`. European and American together unless said. Bold rows are the readings, the rest are supporting. Figures in brackets are 95% intervals.", ""]
    for c, name in o.PLACES.items():
        L += [f"## {name}", "", "| | Range | Reports over its top (aim), gauge's level | Utah's level | Further from the aim by | Reading | Under it, gauge's / Utah's | Inside it | Its width | Windows / blocks |", "|---|---|---|---|---|---|---|---|---|---|"]
        more = []
        for view in VIEWS:
            ws = windows(rows, have[c], c, view)
            dr = redraws(ws, view, n)
            a, b, one = (read(ws, k) for k in ("gauge", "utah", "one"))
            for kind, (_, top, _) in AIMS.items():
                h0, r0, h1, r1, d, r = change(a, b, kind, dr)
                (u0, _, w0), (u1, _, w1) = a[kind + " ends"], b[kind + " ends"]
                bold = "**" * (view in MAIN and kind == "possible")
                L.append(f"| {bold}{view[0].upper() + view[1:]}{bold} | {kind} | {pc(h0)} ({rg(r0)}) of {100 * (1 - top):.0f}% | {pc(h1)} ({rg(r1)}) | {100 * d:+.0f} points ({rg(r)}) | {verdict(d, r)} | "
                         f"{pc(u0)} / {pc(u1)} | {pc(a[kind].mean())} / {pc(b[kind].mean())} | {w0:.1f}\" / {w1:.1f}\" | {len(ws)} / {len(dr.blocks)} |")
            alone = [f"{o.FAMS[f]} " + ", ".join(f"{k} {pc(g[k].mean())} / {pc(u[k].mean())}" for k in AIMS) for f in o.FAMS for g, u in [[read(ws, x, (f,)) for x in ("gauge", "utah")]]]
            came = (a["y"] >= BIG).mean()
            said = f"{pc(a['said'].mean())} / {pc(b['said'].mean())}, came {pc(came)}" if VIEWS[view][1] == 3 else "–"
            more.append(f"| {view[0].upper() + view[1:]} | {a['total']:.2f} / {b['total']:.2f} | {pc(a['over'])} / {pc(b['over'])} | {a['miss']:.2f}\" / {b['miss']:.2f}\" | {said} | {'; '.join(alone)} | {pc(one['possible over'].mean())} |")
        L += ["", "Gauge's level / Utah's:", "", f"| | The average over what fell | Reports above the average | Average miss | Members with {BIG}\"+ | Range held, each model alone | One ratio for the whole run: reports over the possible top |", "|---|---|---|---|---|---|---|", *more, ""]
    return "\n".join(L)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "pull":
        pull(pathlib.Path(a[1]), [int(s) for s in a[2:]])
    elif len(a) == 3 and a[0] in ("counts", "trial"):
        globals()[a[0]](*map(pathlib.Path, a[1:]))
    elif len(a) == 5 and a[0] == "score" and a[4] == "--reviewed":
        pathlib.Path(a[3]).write_text(score(*map(pathlib.Path, a[1:3])))
    else:
        sys.exit(__doc__)
