#!/usr/bin/env python3
"""What mending Colorado's steady misses would have done to the same past mornings: the number as it is, one factor a resort, and factors by setup, side by side. Rules: research/PLAN.md section 76, part 5. One-off.

Usage:
    colorado_regrade.py read DATA REPORTS OUT.md --reviewed

DATA and REPORTS as in colorado_near.py. Totals and shares only leave. Needs numpy. Tests: pipeline/test_colorado_regrade.py.
"""
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402

HELD = 20.                                                                        # inches that hold a factor toward 1
NOW, ONE, SETUP = "as it is", "one factor a resort", "by setup"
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
                            f"{100 * over:+.0f}% ({100 * wide[0]:+.0f} to {100 * wide[1]:+.0f})" if name == SETUP else "–", cm.pct(cm.above(f, rs.r)[m].mean()), f"{rs.r[m].sum() / f[m].sum():.2f}",
                            *(x for a, b, c, d in hits for x in (f"{a} / {b} / {c}", cm.pct(d))), f"{m.sum()} / {len(np.unique(dr.block[m]))}"))
    return L


def versions(rs, stretch):
    cell, one = cells(rs, stretch), factors(rs, np.zeros(len(rs.f), int))
    return {NOW: np.ones(len(rs.f)), ONE: one, SETUP: np.where(cell == 5, one, factors(rs, cell))}, cell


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


def single(st, draws=cm.DRAWS):
    k, cell = versions(st.rs, st.name)
    return [f"## {st.name}. {st.title}, single mornings", "", *table(st.rs, {n: st.rs.f * v for n, v in k.items()}, (6,), cm.redraws(st.rs, draws)), "", *by_cell(st.rs, cell), ""], k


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
    parts = [single(x, draws) for x in (*near.load(data, have), st)]
    cm.write(out, "What mending Colorado's steady misses would have done", "colorado_regrade.py", [(L, []) for L, _ in parts] + [(sums(n, have, st.rs, parts[-1][1], draws), [])])
    out.with_suffix(".csv").unlink()                                              # no rows: the page is all of it


def main(a):
    if len(a) != 5 or a[0] != "read" or a[4] != "--reviewed":
        sys.exit(__doc__)
    read(pathlib.Path(a[1]), cm.reports(a[2]), pathlib.Path(a[3]))


if __name__ == "__main__":
    main(sys.argv[1:])
