#!/usr/bin/env python3
"""What mending Colorado's steady misses would have done to the same past mornings: the number as it is, one factor a resort, and factors by setup, side by side. Rules: research/PLAN.md section 76, part 5. One-off.

Usage:
    colorado_regrade.py read DATA REPORTS OUT.md --reviewed

DATA and REPORTS as in colorado_near.py. Totals and shares only leave. Needs numpy. Tests: pipeline/test_colorado_regrade.py.
"""
import collections
import csv
import datetime as dt
import gzip
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402

HELD = 20.                                                                        # inches that hold a factor toward 1
NOW, ONE, SETUP, ASKED = "as it is", "one factor a resort", "by setup", "the proposal"
EAST = {"CABTP": .5, "CO070": .5, "SCEC2": .5, "HIGH": .6}                          # what Aybars is asked: an east-side wind two or more mornings out (Highlands three or more), of the number as it is
MILD = .75                                                                        # and Steamboat's mildest third, three to eight mornings out
CODES = list(cm.PLACES)


def cells(rs, stretch):
    """Each row's setup: 0 the rest; at Steamboat 1 the coldest third, 2 the mildest; at Winter Park and A-Basin 3 the windiest; 4 an east-side wind anywhere, not for the next morning; 5 no forecast weather, which goes by the resort's one factor."""
    sl, out = cm.slices(rs), np.zeros(len(rs.f), int)
    at = lambda *names: np.isin(rs.place, [CODES.index(c) for c in names])  # noqa: E731
    out[(sl["coldest third"] == 1) & at("STORM")] = 1
    out[(sl["mildest third"] == 1) & at("STORM")] = 2
    out[(sl["windiest third"] == 1) & at("CABTP", "SCEC2")] = 3
    if stretch != "A":
        out[sl["east side"] == 1] = 4
    out[np.isnan(rs.t)] = 5
    return out


def factors(rs, cell):
    """Each row's factor: fell over said in its resort's cell in the other winters, held toward 1."""
    out = np.ones(len(rs.f))
    for key in np.unique(rs.place * 10 + cell):
        m = rs.place * 10 + cell == key
        for y in np.unique(rs.winter[m]):
            rest = m & (rs.winter != y)
            out[m & (rs.winter == y)] = (rs.r[rest].sum() + HELD) / (rs.f[rest].sum() + HELD)
    return out


def proposal(rs, stretch):
    """Each row's factor in the round figures an update would use, and nothing else mended. Rounded from the same winters: part 5's factors, each made without the winter it is used on, are the fairer test of their size."""
    sl, out, at = cm.slices(rs), np.ones(len(rs.f)), lambda c: rs.place == CODES.index(c)  # noqa: E731
    for c, k in EAST.items():
        if stretch == "C" or (stretch == "B" and c != "HIGH"):
            out[(sl["east side"] == 1) & at(c)] = k
    if stretch == "C":
        out[(sl["mildest third"] == 1) & at("STORM")] = MILD
    return out


def asked(rs, stretch, draws):
    """Lines: the proposal on the mornings it touches, and winter by winter: a rule that holds only on the average of the winters isn't one."""
    k = proposal(rs, stretch)
    L = cm.head("Resort", "On those mornings", "Average miss as it is, with it", "Smaller or larger by (95%)", *(f"{y}-{(y + 1) % 100:02d}" for y in np.unique(rs.winter)), "Fell over said, before", "6\"+ said / came / both, before", "after", "Forecasts / blocks")
    for p in np.unique(rs.place[k != 1]):
        m = (rs.place == p) & (k != 1)
        miss, change, span = compare(rs, rs.f * k, rs.f, draws, m)
        by = [compare(rs, rs.f * k, rs.f, draws, m & (rs.winter == y))[1] if (m & (rs.winter == y)).any() else np.nan for y in np.unique(rs.winter)]
        L.append(cm.row(cm.WHERE[p], "mildest third" if CODES[p] == "STORM" else "east-side wind", f"{np.abs(rs.r - rs.f)[m].mean():.2f}, {miss:.2f}\"", f"{100 * change:+.0f}% ({100 * span[0]:+.0f} to {100 * span[1]:+.0f})", *("–" if np.isnan(x) else f"{100 * x:+.0f}%" for x in by),
                        f"{rs.r[m].sum() / rs.f[m].sum():.2f}", " / ".join(map(str, cm.said_came(rs.f[m], rs.r[m], 6))), " / ".join(map(str, cm.said_came((rs.f * k)[m], rs.r[m], 6))), f"{m.sum()} / {len(np.unique(draws.block[m]))}"))
    return L


def sizes(rs, draws):
    """Lines: Winter Park's east-side mornings at 0.5 and at 0.6, against the number as it is and against each other (section 76, part 5, "After the last review")."""
    m = (cm.slices(rs)["east side"] == 1) & (rs.place == CODES.index("CABTP"))
    L = cm.head("Winter Park, east-side wind", "Average miss", "Against as it is (95%)", "Against 0.6 (95%)", *(f"{y}-{(y + 1) % 100:02d}" for y in np.unique(rs.winter)), "Above", "6\"+ said / came / both", "6\"+ share right", "Forecasts / blocks")
    for k in (1., .5, .6):
        miss, change, span = compare(rs, rs.f * k, rs.f, draws, m)
        _, against, wide = compare(rs, rs.f * k, rs.f * .6, draws, m)
        by = [compare(rs, rs.f * k, rs.f, draws, m & (rs.winter == y))[1] if (m & (rs.winter == y)).any() else np.nan for y in np.unique(rs.winter)]
        said, came, both, share = right((rs.f * k)[m], rs.r[m], 6)
        L.append(cm.row("as it is" if k == 1 else f"times {k}", f"{miss:.2f}\"", *(f"{100 * c:+.0f}% ({100 * s[0]:+.0f} to {100 * s[1]:+.0f})" for c, s in ((change, span), (against, wide))), *("–" if np.isnan(x) else f"{100 * x:+.0f}%" for x in by),
                        cm.pct(cm.above(rs.f * k, rs.r)[m].mean()), f"{said} / {came} / {both}", cm.pct(share), f"{m.sum()} / {len(np.unique(draws.block[m]))}"))
    return L


def wettest(data, last=cm.LOCK):
    """f(issue date, report morning) -> 700 mb temperature over Steamboat at the wettest 6 hours of the report's 24, as flow's table gives it (there the European members' middle, here the American control run, its 12-hour steps joined by a line); nan without a run."""
    runs = collections.defaultdict(lambda: {"p": {}, "t": {}})
    with gzip.open(data / "storm-ski/gefs.csv.gz", "rt") as h:
        for r in csv.DictReader(h):
            if r["kind"] in "pt" and r["STORM"] and (d := dt.date.fromisoformat(r["run"])) < last:
                runs[d][r["kind"]][int(r["hour"])] = float(r["STORM"])

    def at(issue, morning):
        for run in (issue, issue - cm.D1):
            if run in runs:
                end, wet, air = 24 * (morning - run).days + 12, runs[run]["p"], sorted(runs[run]["t"].items())
                hours = [h for h in range(end - 18, end + 1, 6) if h in wet]
                if len(hours) == 4 and air and air[-1][0] >= end - 6:
                    return float(np.interp(max(hours, key=wet.get), *zip(*air)))
        return np.nan
    return at


def each(rs, air):
    """air(issue date, report morning) for every row."""
    return np.array([air(dt.date.fromordinal(int(d - n)), dt.date.fromordinal(int(d))) for d, n in zip(rs.day, rs.lead)])


EDGES = -9, -5                                                              # C, as the card "Steamboat: a mild storm tends to fall short of the number" reads them


def by_temperature(rs, air):
    """Lines: Steamboat's forecasts of 2" or more by `air`, the temperature at the wettest hours: where the number sat among what came."""
    m, q = (rs.place == CODES.index("STORM")) & ~np.isnan(air) & (rs.f >= 2), rs.r / rs.f
    L = cm.head("Steamboat, at the wettest hours", "Reports above the number", "Half again as much or more", "Under half", "Fell over said", "Each winter", "Forecasts / blocks")
    for name, k in ((f"{EDGES[0]} C or colder", air <= EDGES[0]), ("between", (air > EDGES[0]) & (air < EDGES[1])), (f"{EDGES[1]} C or milder", air >= EDGES[1])):
        k = k & m
        if k.any():
            winters = [f"{rs.r[w].sum() / rs.f[w].sum():.2f}" for y in np.unique(rs.winter[m]) if (w := k & (rs.winter == y)).any()]
            L.append(cm.row(name, cm.pct(cm.above(rs.f, rs.r)[k].mean()), cm.pct((q[k] >= 1.5).mean()), cm.pct((q[k] < .5).mean()), f"{rs.r[k].sum() / rs.f[k].sum():.2f}", ", ".join(winters), f"{k.sum()} / {len(np.unique(cm.blocks(rs)[k]))}"))
    return L


def right(f, r, bar):
    """(said, came, both, the share right: both over either)"""
    said, came, both = cm.said_came(f, r, bar)
    return said, came, both, both / max(said + came - both, 1)


def compare(rs, new, old, dr, m):
    """(average miss of new, its change against old as a share, 95% range): under 0 is nearer."""
    a, b = np.abs(rs.r - new), np.abs(rs.r - old)
    change = a[m].sum() / b[m].sum() - 1
    return a[m].mean(), change, tuple(np.nanquantile(cm.total(a, dr, m) / np.maximum(cm.total(b, dr, m), 1e-9) - 1, [.025, .975]))


def word(change, span, was, now):
    if change == 0:
        return "–"
    return "**Better**" if span[1] < 0 and now >= was else "**Worse**" if span[0] > 0 and now <= was else "No clear difference"


def table(rs, made, bars, dr):
    """Lines: each resort, each version. made: {version: its inches}."""
    L = cm.head("Resort", "Version", "Against the number as it is", "Average miss", "Smaller or larger by (95%)", "Against one factor", "Above", "Fell over said", *(x for b in bars for x in (f"{b}\"+ said / came / both", f"{b}\"+ share right")), "Forecasts / blocks")
    for p in [len(CODES), *range(len(CODES))]:
        m = (rs.place == p) | (p == len(CODES))
        for name, f in made.items():
            miss, change, span = compare(rs, f, made[NOW], dr, m)
            hits = [right(f[m], rs.r[m], b) for b in bars]
            _, over, wide = compare(rs, f, made[ONE], dr, m)
            L.append(cm.row(cm.WHERE[p], name, word(change, span, right(made[NOW][m], rs.r[m], 6)[3], right(f[m], rs.r[m], 6)[3]), f"{miss:.2f}\"", "–" if name == NOW else f"{100 * change:+.0f}% ({100 * span[0]:+.0f} to {100 * span[1]:+.0f})",
                            f"{100 * over:+.0f}% ({100 * wide[0]:+.0f} to {100 * wide[1]:+.0f})" if name in (SETUP, ASKED) else "–", cm.pct(cm.above(f, rs.r)[m].mean()), f"{rs.r[m].sum() / f[m].sum():.2f}",
                            *(x for a, b, c, d in hits for x in (f"{a} / {b} / {c}", cm.pct(d))), f"{m.sum()} / {len(np.unique(dr.block[m]))}"))
    return L


def versions(rs, stretch):
    cell, one = cells(rs, stretch), factors(rs, np.zeros(len(rs.f), int))
    return {NOW: np.ones(len(rs.f)), ONE: one, SETUP: np.where(cell == 5, one, factors(rs, cell))} | ({ASKED: proposal(rs, stretch)} if stretch != "A" else {}), cell


NAMES = {0: "the rest", 1: "coldest third", 2: "mildest third", 3: "windiest third", 4: "east-side wind"}


def by_cell(rs, cell):
    """Lines: the factor of each setup from every winter, and what the number says there against what came."""
    L = cm.head("Resort", "Setup", "Factor, all winters", "Lowest and highest without one winter", "6\"+ said / came / both", "Forecasts / blocks")
    b = cm.blocks(rs)
    for key in np.unique((rs.place * 10 + cell)[cell < 5]):
        m = rs.place * 10 + cell == key
        each = np.unique(factors(rs, cell)[m])
        L.append(cm.row(cm.WHERE[key // 10], NAMES[key % 10], f"{(rs.r[m].sum() + HELD) / (rs.f[m].sum() + HELD):.2f}", f"{each.min():.2f}, {each.max():.2f}", " / ".join(map(str, cm.said_came(rs.f[m], rs.r[m], 6))), f"{m.sum()} / {len(np.unique(b[m]))}"))
    return L


def single(st, air, draws=cm.DRAWS):
    k, cell = versions(st.rs, st.name)
    dr = cm.redraws(st.rs, draws)
    cold, mild = cm.cuts(st.rs)[CODES.index("STORM")][0]
    more = ["", f"**The proposal on the mornings it touches.** Steamboat's mildest third is from {mild:.1f} C at 700 mb (coldest: {cold:.1f} and under).", "", *asked(st.rs, st.name, dr), "", "**The size at Winter Park.** 0.6 is taken, unless 0.5 misses by less with the whole range on that side in B and in C.", "", *sizes(st.rs, dr)] if ASKED in k else []
    return [f"## {st.name}. {st.title}, single mornings", "", *table(st.rs, {n: st.rs.f * v for n, v in k.items()}, (6,), dr), "", *by_cell(st.rs, cell), "", *by_temperature(st.rs, each(st.rs, air)), *more, ""], k


def sums(n, have, rs, k, draws=cm.DRAWS):
    """C's totals of 2 and 3 mornings, each morning at its own factor; a morning under 1", or the ninth out (a fifth of the totals end on it), stays as it is, so the gain is a little too small here. The same totals in every version: those the number itself says 3"+."""
    day, made = cm.dt.date.fromordinal, {}
    ts, size = far.totals(n.ours, have)
    for name, v in k.items():
        new = dict(n.ours) | {(CODES[p], day(d - lead), day(d)): f * x for p, lead, d, f, x in zip(rs.place, rs.lead, rs.day, rs.f, v)}
        made[name] = np.array([sum(new[CODES[p], day(d - lead), day(d + i)] for i in range(j)) for p, lead, d, j in zip(ts.place, ts.lead, ts.day, size)])
    return ["## C. Three to eight mornings out, totals of 2 and 3 mornings", "", "A total's ninth morning out, and one under 1\", keeps the plain number in every version.", "", *table(ts, made, (6, 12), cm.redraws(ts, draws)), ""]


def read(data, have, out, draws=cm.DRAWS):
    n = far.numbers(data)
    st = far.stretch(n, have, cm.weather(data))
    air = wettest(data)
    parts = [single(x, air, draws) for x in (*near.load(data, have), st)]
    cm.write(out, "What mending Colorado's steady misses would have done", "colorado_regrade.py", [(L, []) for L, _ in parts] + [(sums(n, have, st.rs, parts[-1][1], draws), [])])
    out.with_suffix(".csv").unlink()                                              # no rows: the page is all of it


def main(a):
    if len(a) != 5 or a[0] != "read" or a[4] != "--reviewed":
        sys.exit(__doc__)
    read(pathlib.Path(a[1]), cm.reports(a[2]), pathlib.Path(a[3]))


if __name__ == "__main__":
    main(sys.argv[1:])
