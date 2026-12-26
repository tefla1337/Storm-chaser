#!/usr/bin/env python3
"""Does holding out for a bigger storm get better skiing, and what is knowing how a storm will ski worth? Rules: research/PLAN.md section 40. One-off.

Usage:
    chase_quality.py counts DATA              trips with a full score, by winter; never a score
    chase_quality.py tries  DATA              invented scores on the real sizes: what questions 1 and 4 can see
    chase_quality.py score  DATA --reviewed   questions 1 to 3
    chase_quality.py flag   DATA --reviewed   question 4: choosing by "cold and calm" 4 or 5 days out

DATA is chase_bar.py's folder (alta_collins_daily.csv, rb_daily.csv) with research-data's storm-ski/ and rendezvous-bowl/ in ski/.
A trip is section 35's: three report mornings in a row with nothing bigger within four days either side. A good day is section 34's, on the ski day of the same morning."""
import pathlib
import sys

import numpy as np

import chase_bar as c
import storm_ski as s

D1 = c.D1
CODE = {"Alta": "CLN", "Jackson": "JHRV"}
CALM, OFFER = 20, .25                              # kt at 700 mb: the line that was tested; good days a winter
BIG, SMALLEST, WELL = 30, 20, 2                    # inches that split the two sizes printed, inches a trip must bring to count, good days of three that make it a trip that skied well
WAYS = ("First good ones", "Holding out for size", "Holding out for skiing", "First that will ski well", "Best in hindsight")
SHOW = c.SHOW


def record(data, place, windows=None):
    """(what is scored, {winter: {morning: (inches, good days)}}, trips left out for a missing day): the winter's trips at one place."""
    a, (snow, _) = s.Place(data / "ski" / "storm-ski", CODE[place]), c.load(data)
    have, out = {}, []
    for w in c.WINTERS:
        have[w] = {}
        for d, (v, _) in c.trips(c.on_offer(snow, w, 3, windows, (place,))).items():
            q = [a.day(d + D1 * i) for i in range(3)]
            if any(x is None or x["good"] is None for x in q):
                out.append((d, v))
            else:
                have[w][c.at(w, d)] = (v, sum(x["good"] for x in q))
        if place == "Jackson" and w == 2019:                # no model run covers that winter's days (section 34)
            del have[w]
    return a, have, out


def play(have, k, last=None):
    """{way: {winter: [(morning, inches, good days)]}}. Every bar comes from the other winters; sizes and scores are known when a trip comes up, never what comes after it."""
    last = last or max((max(t) for t in have.values() if t), default=0)
    out = {way: {} for way in WAYS}
    for w, t in have.items():
        size = {i: v for i, (v, _) in t.items()}
        good = {i: g for i, (v, g) in t.items() if v >= SMALLEST}
        others = [have[y] for y in have if y != w]
        inches = c.bars([{i: v for i, (v, _) in o.items()} for o in others], k, last=last)
        days = c.bars([{i: g for i, (v, g) in o.items() if v >= SMALLEST} for o in others], k, floor=0, last=last)
        full = lambda got: [(i, *t[i]) for i, _ in got]  # noqa: E731
        out["First good ones"][w] = full(c.walk(size, k, lambda i, left: SMALLEST))
        out["Holding out for size"][w] = full(c.walk(size, k, lambda i, left: inches[left - 1, i]))
        out["Holding out for skiing"][w] = full(c.walk(good, k, lambda i, left: days[left - 1, i]))
        out["First that will ski well"][w] = full(c.walk(good, k, lambda i, left: WELL))
        out["Best in hindsight"][w] = full(sorted(sorted(good.items(), key=lambda x: (-x[1], -t[x[0]][0], x[0]))[:k]))
    return out


def days_of(got):
    return {w: sum(g for *_, g in x) for w, x in got.items()}


def lead(a, b):
    """Average lead a winter of one way over another, and its 99% range (section 35: ways share winters, so a 95% range is too narrow)."""
    x = [a[w] - b[w] for w in a]
    return float(np.mean(x)), *c.wide(x), sum(v > 0 for v in x), sum(v == 0 for v in x), sum(v < 0 for v in x)


def say_size(r):
    """Question 1's words, from the range of holding out for size less taking the first good ones."""
    return "Holding out for size gets better skiing too" if r[1] > 0 else "Holding out for size costs good days" if r[2] < 0 else "Not shown"


def left_after(have, md, need):
    """(average a winter, winters with one or more, two or more) of 20\"+ trips from a date on that had `need` good days."""
    n = [sum(v >= SMALLEST and g >= need for i, (v, g) in t.items() if i >= c.at(w, c.date(w, md))) for w, t in have.items()]
    return float(np.mean(n)), sum(x >= 1 for x in n), sum(x >= 2 for x in n)


def offered(alta, jackson):
    """Is the flag offered to Aybars as a way to choose between storms? From holding out by the flag's average leads over the first good ones: two chases, every date, unrounded."""
    return alta >= OFFER and jackson >= 0


def looks(a, A, d):
    """Do two or more of a trip's three days look cold and calm (the lines section 34 tested, 20 kt) in one run, 4 days before its first morning or else 5? None without a run."""
    r = s.run_for(a.runs, d, s.LEADS[1])
    v = [s.cold_calm(A, d + D1 * i, ((d - r).days + i,)) for i in range(3)] if r else [None]
    return None if None in v else bool(sum(t <= s.WARM and kt < CALM for t, kt, _ in v) >= 2)


def by_look(have, k, look):
    """{plan: {winter: [(morning, inches, good days)]}} for the two plans that see the flag. look: {(winter, morning): cold and calm}. What a flag is worth comes from the other winters."""
    last, out = max(max(t) for t in have.values() if t), {"First cold and calm ones": {}, "Holding out by the flag": {}}
    for w, t in have.items():
        seen = {f: [g for y, o in have.items() if y != w for i, (v, g) in o.items() if v >= SMALLEST and look[y, i] is f] for f in (True, False)}
        value = lambda y, o: {i: float(np.mean(seen[look[y, i]])) for i, (v, _) in o.items() if v >= SMALLEST and seen[look[y, i]]}  # noqa: E731
        b = c.bars([value(y, o) for y, o in have.items() if y != w], k, floor=0, last=last)
        out["Holding out by the flag"][w] = [(i, *t[i]) for i, _ in c.walk(value(w, t), k, lambda i, left: b[left - 1, i])]
        out["First cold and calm ones"][w] = [(i, *t[i]) for i in sorted(t) if t[i][0] >= SMALLEST and look[w, i]][:k]
    return out


def passes_until(have, look, k):
    """[last morning on which a trip that doesn't look cold and calm is passed, or None] with 1 to k chases left, the bars from every winter. Added after the reading, to say what the plan does."""
    worth = {f: float(np.mean([g for w, t in have.items() for i, (v, g) in t.items() if v >= SMALLEST and look[w, i] is f])) for f in (True, False)}
    b = c.bars([{i: worth[look[w, i]] for i, (v, _) in t.items() if v >= SMALLEST} for w, t in have.items()], k, floor=0, last=max(max(t) for t in have.values()))
    return [max((i for i, x in enumerate(row) if x > worth[False]), default=None) for row in b]


def table(have, ks=(1, 2, 3)):
    """Rows for the page: good days a winter, chases used, winters with none, for each way."""
    out = []
    plays = {k: play(have, k) for k in ks}
    for way in WAYS:
        cells = []
        for k in ks:
            got = plays[k][way]
            used, d = sum(len(x) for x in got.values()), days_of(got)
            cells.append(f"{np.mean(list(d.values())):.2f} ({used / len(got):.1f} used, {sum(v == 0 for v in d.values())} with none)")
        out.append(f"| {way} | " + " | ".join(cells) + " |")
    return out, plays


def tries(data, n=100):
    """Scores dealt to Alta's real trips, two chases: each of three days good with chance 45%, `up` more for every 10" past 20", 90% at most."""
    _, have, _ = record(data, "Alta")
    rng = np.random.default_rng(40)
    for up in (0, .05, .1, .2):
        said, leads = {}, []
        for _ in range(n):
            deal = {w: {i: (v, int(rng.binomial(3, min(.9, .45 + up * max(0, v - 20) / 10)))) for i, (v, _) in t.items()} for w, t in have.items()}
            got = play(deal, 2)
            r = lead(days_of(got["Holding out for size"]), days_of(got["First good ones"]))
            leads.append(r[0])
            said[say_size(r)] = said.get(say_size(r), 0) + 1
        print(f"{up:.2f} more a day for every 10 inches: lead {np.mean(leads):+.2f} good days a winter, " + ", ".join(f"{k} {v / n:.0%}" for k, v in sorted(said.items())))
    trips = {place: {w: t for w, t in record(data, place)[1].items() if w != 2019} for place in CODE}
    for calm, rough in ((.47, .47), (.56, .40), (.65, .33)):                    # 47% of trips look cold and calm; the middle line is about what section 34 saw
        got = {place: [] for place in CODE}
        for _ in range(n):
            for place, t in trips.items():
                look = {(w, i): bool(rng.random() < .47) for w in t for i in t[w]}
                x = {w: {i: (v, int(rng.binomial(3, calm if look[w, i] else rough))) for i, (v, _) in t[w].items()} for w in t}
                got[place].append([lead(days_of(plan), days_of(play(x, 2)["First good ones"])) for plan in by_look(x, 2, look).values()])
        a = got["Alta"]
        print(f"flag, {calm:.0%} of days good against {rough:.0%}: Alta, holding out by it {np.mean([r[1][0] for r in a]):+.2f}, clear of 0 in {np.mean([r[1][1] > 0 for r in a]):.0%}; "
              f"first cold and calm ones {np.mean([r[0][0] for r in a]):+.2f}; offered in {np.mean([offered(x[1][0], y[1][0]) for x, y in zip(a, got['Jackson'])]):.0%}")


def report(data):
    for windows, label in ((None, "every date"), (c.OPEN_NOW, "this winter's open dates")):
        for place in CODE:
            _, have, out = record(data, place, windows)
            g = [(v, d) for t in have.values() for v, d in t.values() if v >= SMALLEST]
            print(f"\n### {place}, {label}: {len(g)} trips of {SMALLEST}\"+ in {len(have)} winters, {len(out)} trips left out for a missing day ({sum(v >= SMALLEST for _, v in out)} of them {SMALLEST}\"+)")
            print(f"good days of three, average: 20 to 30\" {np.mean([d for v, d in g if v < BIG]):.2f} ({sum(v < BIG for v, _ in g)}), 30\"+ {np.mean([d for v, d in g if v >= BIG]):.2f} ({sum(v >= BIG for v, _ in g)}); two or more: {np.mean([d >= WELL for _, d in g]):.0%}")
            rows, plays = table(have)
            print("\n".join(rows))
            for k, p in plays.items():
                day = {way: days_of(p[way]) for way in WAYS}
                leads = [lead(day[way], day["First good ones"]) for way in WAYS[1:4]]
                for way, r in zip(WAYS[1:4], leads):
                    word = f": {say_size(r)}" if (place, windows, k, way) == ("Alta", None, 2, WAYS[1]) else ""       # the one reading; the rest are beside it
                    print(f"{k} chases, {way.lower()} over the first good ones: {r[0]:+.2f} (99% {r[1]:+.2f} to {r[2]:+.2f}; ahead {r[3]}, level {r[4]}, behind {r[5]}){word}")
            print("still to come, 20\"+ that skied well (average; winters with one or more / two or more):")
            for md in SHOW:
                a1, b1, c1 = left_after(have, md, WELL)
                a0, *_ = left_after(have, md, 0)
                print(f"  {c.md_name(md)}: {a1:.1f} ({b1} / {c1}) of {a0:.1f}")


def flag(data):
    read = {}
    for windows, label in ((None, "every date"), (c.OPEN_NOW, "this winter's open dates")):
        for place in CODE:
            a, have, _ = record(data, place, windows)
            A = s.Ahead(a)
            look = {(w, i): x for w, t in have.items() for i in t if (x := looks(a, A, c.date(w, c.FIRST) + D1 * i)) is not None}
            have = {w: got for w, t in have.items() if (got := {i: x for i, x in t.items() if (w, i) in look})}
            big = [(look[w, i], g) for w, t in have.items() for i, (v, g) in t.items() if v >= SMALLEST]
            print(f"\n### {place}, {label}: {len(big)} trips of {SMALLEST}\"+ with a run, {len(have)} winters")
            for f, name in ((True, "cold and calm"), (False, "the rest")):
                g = [x for q, x in big if q is f]
                print(f"{name}: {len(g)} trips, {np.mean(g):.2f} good days of three, two or more {np.mean([x >= WELL for x in g]):.0%}")
            for k in (1, 2, 3):
                plans = play(have, k)
                plans = {way: plans[way] for way in ("First good ones", "Holding out for size", "First that will ski well")} | by_look(have, k, look)
                first = days_of(plans["First good ones"])
                for way, got in plans.items():
                    d, used = days_of(got), sum(len(x) for x in got.values()) / len(got)
                    r = lead(d, first)
                    if (windows, k, way) == (None, 2, "Holding out by the flag"):
                        read[place] = r[0]
                    print(f"{k} chases, {way.lower()}: {np.mean(list(d.values())):.2f} good days, {used:.1f} used, {sum(v == 0 for v in d.values())} winters with none"
                          + ("" if way == "First good ones" else f"; over the first good ones {r[0]:+.2f} (99% {r[1]:+.2f} to {r[2]:+.2f}; ahead {r[3]}, level {r[4]}, behind {r[5]})"))
            print("passes on the rest until: " + ", ".join(f"{k} left " + ("never" if i is None else f"{c.dt.date(2026, 12, 15) + D1 * i:%b %d}") for k, i in enumerate(passes_until(have, look, 3), 1)))
    print(f"\nThe reading: {read['Alta']:+.3f} at Alta, {read['Jackson']:+.3f} at Jackson: " + ("offered" if offered(read["Alta"], read["Jackson"]) else "not offered"))


def main(argv):
    if len(argv) < 3 or argv[1] not in ("counts", "tries", "score", "flag"):
        sys.exit(__doc__)
    data = pathlib.Path(argv[2])
    if argv[1] == "counts":
        for place in CODE:
            _, have, out = record(data, place)
            print(place, {w: f"{len(t)} trips, {sum(v >= SMALLEST for v, _ in t.values())} of 20\"+" for w, t in have.items()}, "left out:", [f"{d} {v:.0f}\"" for d, v in out if v >= SMALLEST])
        return
    if argv[1] == "tries":
        return tries(data)
    if "--reviewed" not in argv:
        sys.exit("The rules (research/PLAN.md section 40) are reviewed before any result is read: add --reviewed once they are.")
    (flag if argv[1] == "flag" else report)(data)


if __name__ == "__main__":
    main(sys.argv)
