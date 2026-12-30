#!/usr/bin/env python3
"""Would our numbers have picked the right Colorado day trips, one evening at a time? Rules, words and limits: research/PLAN.md section 86.

    day_trips.py counts DATA REPORTS                      evenings, gaps and trips by winter: whether a report exists, never an amount
    day_trips.py tries  DATA REPORTS                      what the readings can see, on invented reports: whether a report exists, never an amount
    day_trips.py read   DATA REPORTS OUT.md --reviewed    the one read. No date and no single report leaves

DATA is a research-data checkout (blend/asnow1h, hrrr). REPORTS is the private Colorado report file, read where it is.
The numbers are colorado_near.py's next-morning ones, the start of a live call: the 12z runs of the day before, at the resort's own point.
"""
import datetime as dt
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import colorado_misses as cm  # noqa: E402
import colorado_near as near  # noqa: E402

SITES = ("CABTP", "CO070", "SCEC2", "STORM", "SMASS")                             # Winter Park, Copper, A-Basin, Steamboat, Snowmass: a tie goes to the first
WP, STEAM, SNOWMASS = 0, 3, 4
NAMES = [cm.SHORT[c] for c in SITES]
WINTERS = (2022, 2023, 2024, 2025)
FIRST, LAST = (11, 20), (4, 15)
BAR = np.array([6., 6., 6., 6., 10.])                                             # Aybars's: 6"+ reported is worth the drive, Snowmass 10"+
EXTRA, EXTRAS = 3., (0., 3., 5.)                                                  # how much more Steamboat has to bring than a near mountain
SNOWMASS_EXTRA = 4.                                                               # its 10" bar against the others' 6"
STORM = 3                                                                         # a storm evening: a near mountain or Steamboat said at this or more, by us or by NBM alone
LINES = (3, 4, 5, 6, 7, 8)
LEVEL = "ours with each mountain's lean taken out"
BLOCK, DRAWS, SEED = 10, 2000, 84
WORTH_IN, WORTH_DAYS = .5, 1.                                                     # the smallest gain worth telling him: inches a storm evening, good days a winter


def whole(x):
    return np.floor(np.asarray(x, float) + .5)


def cost(extra=EXTRA):
    return np.array([0., 0., 0., extra, SNOWMASS_EXTRA])


def evenings(data, have):
    """(winter, block, ours, NBM, reports) of every evening with all five numbers of both kinds; reports nan where there is none."""
    nbm, hrrr = near.hourly(data)
    ours = near.start(nbm, hrrr)
    W, B, O, N, R, lost = [], [], [], [], [], dict.fromkeys(WINTERS, 0)
    for y in WINTERS:
        a, z = dt.date(y, *FIRST), dt.date(y + 1, *LAST)
        for k in range((z - a).days + 1):
            m = a + k * cm.D1
            o, n = ([q.get((c, m - cm.D1, m)) for c in SITES] for q in (ours, nbm))
            if None in o or None in n:
                lost[y] += 1
                continue
            W.append(y), B.append(y * 100 + k // BLOCK), O.append(o), N.append(n)
            R.append([have[c].get(m, np.nan) for c in SITES])
    return *(np.array(x, float) for x in (W, B, O, N, R)), lost


def choose(x, extra=EXTRA, line=None):
    """The mountain picked each evening, -1 for stay. Snowmass only from its own bar. With a line, only mountains said at it (Snowmass at its bar);
    without one, the best-looking whatever it is. Best = the number less what the longer drive must bring."""
    x = np.asarray(x, float)
    ok = np.ones(x.shape, bool) if line is None else whole(x) >= line
    ok[:, SNOWMASS] = whole(x[:, SNOWMASS]) >= BAR[SNOWMASS]
    v = np.where(ok, x - cost(extra), -np.inf)
    return np.where(ok.any(1), v.argmax(1), -1)


def top(x, pick, n):
    """The n evenings on which the picked mountain's number is highest: a habit given as many days as ours."""
    v = np.asarray(x, float)[np.arange(len(x)), pick]
    out = np.full(len(x), -1)
    keep = np.argsort(-v, kind="stable")[:n]
    out[keep] = pick[keep]
    return out


def levelled(W, o, r):
    """Ours with each mountain's own lean taken out: inches fallen over inches said on the other winters' mornings said as 2"+, held toward 1 by 20"."""
    out = o.copy()
    for y in np.unique(W):
        for i in range(o.shape[1]):
            m = (W != y) & (whole(o[:, i]) >= 2) & ~np.isnan(r[:, i])
            out[W == y, i] *= (r[m, i].sum() + 20) / (o[m, i].sum() + 20)
    return out


def at(r, pick):
    """The report where he went; nan when he stayed or there is none."""
    return np.where(pick >= 0, r[np.arange(len(r)), pick], np.nan)


def good(r, pick):
    return at(r, pick) >= BAR[pick]


def any_good(r):
    return (r >= BAR).any(1)                                                      # nan compares False: a missing report is no good morning


def redraws(block, draws=DRAWS, seed=SEED):
    """How often each evening counts in each redraw: ten-day blocks drawn whole, each winter keeping its number of them."""
    g, ids = np.random.default_rng(seed), np.unique(block)
    out = np.zeros((draws, len(block)))
    for y in np.unique(ids // 100):
        mine = ids[ids // 100 == y]
        times = g.multinomial(len(mine), np.full(len(mine), 1 / len(mine)), size=draws)
        for j, b in enumerate(mine):
            out[:, block == b] = times[:, [j]]
    return out


def span(v):
    return tuple(np.nanpercentile(v, [2.5, 97.5]))


def compare(a, b, w, W, per=None):
    """a less b an evening (or in all, over per winters): (difference, low, high, winters a is ahead, winters it is behind, word)."""
    d = np.asarray(a, float) - b
    if per:
        m, v = d.sum() / per, w @ d / per
    else:
        m, v = d.mean(), w @ d / w.sum(1)
    lo, hi = span(v)
    by = [d[W == y].sum() for y in WINTERS]
    up, down = sum(x > 0 for x in by), sum(x < 0 for x in by)
    word = "Better" if lo > 0 and up >= 3 else "Worse" if hi < 0 and down >= 3 else "No difference shown"
    return m, lo, hi, up, down, word


def go_word(share, lo, hi):
    return "Mostly right" if share >= .6 and lo > .5 else "Mostly wrong" if share <= .4 and hi < .5 else "About even"


# ---------- the three readings ----------
def where(E, extra=EXTRA, w=None):
    """Reading 1, on storm evenings with all four reports (and Snowmass's when anyone picks it): inches less the longer drive's extra, ours less each habit."""
    W, B, o, n, r = E
    four = slice(0, SNOWMASS)
    storm = (whole(o[:, four]) >= STORM).any(1) | (whole(n[:, four]) >= STORM).any(1)
    picks = {"ours": choose(o, extra), "always Winter Park": np.zeros(len(W), int), "the highest NBM number": choose(n, 0.),
             "the highest NBM number, Steamboat held to the same extra": choose(n, extra)}
    picks[LEVEL] = choose(levelled(W, o, r), extra)
    seen = ~np.isnan(r[:, four]).any(1)
    for p in picks.values():
        seen &= ~np.isnan(at(r, p))
    m = storm & seen
    worth = {k: (at(r, p) - cost(extra)[p])[m] for k, p in picks.items()}
    w = redraws(B)[:, m] if w is None else w[:, m]
    return m, {k: p[m] for k, p in picks.items()}, worth, {k: compare(worth["ours"], v, w, W[m]) for k, v in worth.items() if k != "ours"}


def when(E, extra=EXTRA, line=6, w=None):
    """Reading 2, on evenings with all four reports: (kept, picks, share of our GOs that were good with its range, good days a winter against each habit on as many days)."""
    W, B, o, n, r = E
    lev = levelled(W, o, r)
    ours, wide, flat = choose(o, extra, line), choose(n, 0.), choose(lev, extra)
    seen = ~np.isnan(r[:, :SNOWMASS]).any(1)
    for p in (ours, wide, flat):
        seen &= ~((p == SNOWMASS) & np.isnan(r[:, SNOWMASS]))
    W, B, o, n, r, lev, ours, wide, flat = (x[seen] for x in (W, B, o, n, r, lev, ours, wide, flat))
    w = redraws(B) if w is None else w[:, seen]
    go = ours >= 0
    picks = {"ours": ours, "Winter Park when its number is highest": top(n, np.zeros(len(W), int), go.sum()), "the highest NBM number": top(n, wide, go.sum()), LEVEL: top(lev, flat, go.sum())}
    hit = {k: good(r, p) & (p >= 0) for k, p in picks.items()}
    v = (w @ hit["ours"]) / np.maximum(w @ go, 1)
    return (W, r, o, seen), picks, hit, (hit["ours"].sum() / max(go.sum(), 1), *span(v)), {k: compare(hit["ours"], h, w, W, len(WINTERS)) for k, h in hit.items() if k != "ours"}


def errors(r, pick):
    """A trip that wasn't good, or a good morning somewhere on a day he stayed: one each."""
    return ((pick >= 0) & ~good(r, pick)) | ((pick < 0) & any_good(r))


def lines(kept, extra=EXTRA):
    """Reading 3: {line: errors}, and the line each winter would have been given by the other three (a tie goes to the line nearest 6)."""
    W, r, o, _ = kept
    e = {k: errors(r, choose(o, extra, k)) for k in LINES}
    out = {y: min(LINES, key=lambda k: (e[k][W != y].sum(), abs(k - 6))) for y in WINTERS}
    return e, out


# ---------- pages ----------
def signed(c, unit):
    m, lo, hi, up, down, word = c
    word += " (too small to act on)" if word != "No difference shown" and abs(m) < (WORTH_IN if unit else WORTH_DAYS) else ""
    return f"{m:+.2f}{unit} ({lo:+.2f} to {hi:+.2f}) | {up} ahead, {down} behind | **{word}**"


def share_of(d, q, w):
    """Of the evenings in q where the two differ, how often the first brought more, with its range."""
    a, b = q & (d > 0), q & (d != 0)
    lo, hi = span((w @ a) / np.maximum(w @ b, 1))
    return f"{a.sum() / max(b.sum(), 1):.0%} ({lo:.0%} to {hi:.0%})"


def page(E):
    out = ["# Colorado day trips, one evening at a time", "", "`research/day_trips.py read`; rules: `research/PLAN.md` section 86. Totals and shares only, no date and no single report.", ""]
    W, B, o, n, r = E
    w = redraws(B)
    full = ~np.isnan(r[:, :SNOWMASS]).any(1)
    out += ["## How often there is a good morning", "", "| | Mornings | " + " | ".join(NAMES) + " | Any of the five |", "|---|---|" + "---|" * 6]
    for y in (*WINTERS, None):
        m = full & ((W == y) | (y is None))
        out.append(f"| {cm_name(y)} | {m.sum()} | " + " | ".join(str(int((r[m, i] >= BAR[i]).sum())) for i in range(5)) + f" | {any_good(r[m]).sum()} |")
    for x in EXTRAS:
        out += ["", f"## Steamboat has to bring {x:.0f}\" more" + (" (the reading)" if x == EXTRA else " (beside, no reading)"), ""]
        m, picks, worth, res = where(E, x, w)
        out += [f"**1. Which mountain.** {m.sum()} storm evenings in {len(np.unique(B[m]))} ten-day blocks. Inches where he went, less the extra for a longer drive.", "",
                "| | Average | Good mornings | " + " | ".join(NAMES) + " | Ours less this (95%) | Winters | Word |", "|---|---|---|" + "---|" * 8]
        for k, p in picks.items():
            out.append(f"| {k} | {worth[k].mean():.2f}\" | {good(r[m], p).sum()} | " + " | ".join(str((p == i).sum()) for i in range(5)) + " | " + (signed(res[k], '"') if k in res else "| |") + " |")
        best = np.nanmax(np.where(np.arange(5) == SNOWMASS, np.where(r[m] >= BAR[SNOWMASS], r[m], np.nan), r[m]) - cost(x), axis=1)
        out += [f"| the best one, known afterward | {best.mean():.2f}\" |" + " |" * 9, ""]
        v = np.sort(np.where(np.arange(5) == SNOWMASS, -np.inf, o[m] - cost(x)), axis=1)
        gap, a = v[:, -1] - v[:, -2], choose(np.where(np.arange(5) == SNOWMASS, 0, o[m]), x)
        second = np.where(np.arange(5) == SNOWMASS, -np.inf, o[m] - cost(x))
        second[np.arange(m.sum()), a] = -np.inf
        b = second.argmax(1)
        d = (at(r[m], a) - cost(x)[a]) - (at(r[m], b) - cost(x)[b])
        out += ["Our first pick beside our second, Snowmass left out:", "", "| Apart in our number | Evenings | First brought more | Same | Second brought more | First less second | Of those that differ, the first (95%) |", "|---|---|---|---|---|---|---|"]
        for name, lo, hi in (('under 1"', 0, 1), ('1 to 3"', 1, 3), ('3"+', 3, np.inf)):
            q = (gap >= lo) & (gap < hi)
            out.append(f"| {name} | {q.sum()} | {(d[q] > 0).sum()} | {(d[q] == 0).sum()} | {(d[q] < 0).sum()} | " + (f"{d[q].mean():+.1f}\" | {share_of(d, q, w[:, m])} |" if q.any() else "– | – |"))
        kept, picks, hit, share, res = when(E, x, 6, w)
        KW, Kr, Ko, seen = kept
        out += ["", f"**2. Go or stay, at 6\" said.** {len(KW)} evenings. Our GOs that were good: {share[0]:.0%} ({share[1]:.0%} to {share[2]:.0%}): **{go_word(*share)}**.", "",
                "| | Days gone | Good | Wrong mountain | Nothing anywhere | Good mornings missed at home | Our good days a winter less this (95%) | Winters | Word |", "|---|---|---|---|---|---|---|---|---|"]
        some = any_good(Kr)
        for k, p in picks.items():
            g = p >= 0
            out.append(f"| {k} | {g.sum()} | {hit[k].sum()} | {(g & ~hit[k] & some).sum()} | {(g & ~some).sum()} | {(~g & some).sum()} | " + (signed(res[k], "") if k in res else "| |") + " |")
        p = picks["ours"]
        g, got = p >= 0, at(Kr, p)
        out += ["", "| Ours, by where it sent him | Days | Good | Wrong mountain | Nothing anywhere | Of those not good: 4 to 5\" (Snowmass 7 to 9\") | under 4\" (7\") |", "|---|---|---|---|---|---|---|"]
        near_miss = got >= np.where(p == SNOWMASS, 7, 4)
        for i in (*range(5), None):
            q = g & ((p == i) | (i is None))
            bad = q & ~hit["ours"]
            out.append(f"| {'All' if i is None else NAMES[i]} | {q.sum()} | {(q & hit['ours']).sum()} | {(bad & some).sum()} | {(bad & ~some).sum()} | {(bad & near_miss).sum()} | {(bad & ~near_miss).sum()} |")
        out += ["", "| Winter | Days gone | Good | Good mornings missed at home |", "|---|---|---|---|"]
        out += [f"| {cm_name(y)} | {(g & (KW == y)).sum()} | {(hit['ours'] & (KW == y)).sum()} | {(~g & some & (KW == y)).sum()} |" for y in WINTERS]
        missed = ~g & some
        near_only = missed & (Kr[:, :STEAM] >= 6).any(1)
        out += ["", f"Of the {missed.sum()} missed, {near_only.sum()} had 6\"+ at Winter Park, Copper or A-Basin; our highest number of the four that evening was " +
                ", ".join(f"{(whole(Ko[missed, :SNOWMASS].max(1)) == k).sum()} times {k}\"" for k in (5, 4, 3)) + f" and {(whole(Ko[missed, :SNOWMASS].max(1)) < 3).sum()} times less."]
        e, held = lines(kept, x)
        out += ["", "**3. Where to draw the line.** A wasted trip and a missed good morning count one each.", "", "| Go at | Days gone a winter | Good | Not good | Missed | Mistakes |", "|---|---|---|---|---|---|"]
        for k in LINES:
            q = choose(Ko, x, k)
            f = good(Kr, q) & (q >= 0)
            out.append(f"| {k}\" | {(q >= 0).sum() / 4:.1f} | {f.sum()} | {((q >= 0) & ~f).sum()} | {((q < 0) & some).sum()} | {e[k].sum()} |")
        mine = np.concatenate([e[held[y]][KW == y] for y in WINTERS])
        six = np.concatenate([e[6][KW == y] for y in WINTERS])
        ww = np.concatenate([w[:, seen][:, KW == y] for y in WINTERS], axis=1)
        out += ["", "The line the other three winters pick: " + ", ".join(f"{cm_name(y)} {k}\"" for y, k in held.items()) + f". Mistakes a winter at 6\" less at that line: {signed(compare(six, mine, ww, np.concatenate([KW[KW == y] for y in WINTERS]), 4), '')}."]
    return "\n".join(out) + "\n"


def cm_name(y):
    return "All" if y is None else f"{y}-{(y + 1) % 100:02d}"


def counts(E, lost):
    W, B, o, n, r = E
    there = ~np.isnan(r)
    print("winter: evenings with every number, without | with a report at", ", ".join(NAMES), "| at the first four | storm evenings of those | GOs at 6\" of those")
    for y in WINTERS:
        m = W == y
        f = m & there[:, :4].all(1)
        s = (whole(o[:, :4]) >= STORM).any(1) | (whole(n[:, :4]) >= STORM).any(1)
        print(cm_name(y), m.sum(), lost[y], "|", *there[m].sum(0), "|", f.sum(), "|", (f & s).sum(), "|", (f & (choose(o, line=6) >= 0)).sum(), "| storm evenings without all four", (m & s & ~f).sum())
    s = (whole(o[:, :4]) >= STORM).any(1)
    print("GOs by mountain:", dict(zip(NAMES, ((choose(o, line=6) == i).sum() for i in range(5)))), "| storm evenings where ours and raw highest NBM differ", (s & (choose(o) != choose(n, 0.))).sum(), "of", s.sum())


def tries(E, k=200):
    """Invented reports where a real one exists. 'Our numbers know': snow falls round ours, a storm's luck shared (0.4) and a mountain's own (0.45).
    'Mountain is luck': every mountain's snow falls round the same number, the evening's average, so no pick is better by skill."""
    W, B, o, n, r = E
    g, w = np.random.default_rng(SEED + 1), redraws(B, 500)
    for world in ("our numbers know", "mountain is luck"):
        base = o if world == "our numbers know" else np.repeat(o[:, :4].mean(1, keepdims=True), 5, 1)
        c = {}
        for _ in range(k):
            y = whole(base * np.exp(g.normal(0, .4, (len(W), 1)) + g.normal(0, .45, o.shape)))
            F = (W, B, o, n, np.where(np.isnan(r), np.nan, y))
            for a, res in (("where", where(F, w=w)[3]), ("when", when(F, w=w)[4])):
                for h, v in res.items():
                    c.setdefault((a, h), []).append((v[5], v[0]))
        for (a, h), v in c.items():
            print(f"{world} | {a} | {h}: better {np.mean([x[0] == 'Better' for x in v]):.0%}, worse {np.mean([x[0] == 'Worse' for x in v]):.0%}, average difference {np.mean([x[1] for x in v]):+.2f}")


def main(a):
    if len(a) < 3 or a[0] not in ("counts", "tries", "read") or (a[0] == "read" and (len(a) != 5 or a[4] != "--reviewed")):
        sys.exit(__doc__ + "\nread sets reports beside forecasts: only after the rules and the code are reviewed, with --reviewed")
    have = cm.reports(a[2])
    *E, lost = evenings(pathlib.Path(a[1]), have if a[0] == "read" else exists(have))
    if a[0] == "read":
        pathlib.Path(a[3]).write_text(page(E))
    else:
        counts(E, lost) if a[0] == "counts" else tries(E)


def exists(have):
    """Every amount taken out: 0 where a report exists."""
    return {c: dict.fromkeys(days, 0.) for c, days in have.items()}


if __name__ == "__main__":
    main(sys.argv[1:])
