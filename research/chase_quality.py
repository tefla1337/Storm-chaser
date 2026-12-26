#!/usr/bin/env python3
"""Does holding out for a bigger storm get better skiing, and what is knowing how a storm will ski worth? Rules: research/PLAN.md section 40. One-off.

Usage:
    chase_quality.py counts DATA              trips with a full score, by winter; never a score
    chase_quality.py tries  DATA              invented scores on the real sizes: how often questions 1 and 4 would come out right
    chase_quality.py score  DATA --reviewed   questions 1 to 3
    chase_quality.py ahead  DATA --reviewed --lead-held   question 4, only once section 38 has passed

DATA is chase_bar.py's folder (alta_collins_daily.csv, rb_daily.csv) with research-data's storm-ski/ and rendezvous-bowl/ in ski/.
A trip is section 35's: three report mornings in a row with nothing bigger within four days either side. A good day is section 34's, on the ski day of the same morning."""
import pathlib
import sys

import numpy as np

import chase_bar as c
import storm_ski as s

D1 = c.D1
CODE = {"Alta": "CLN", "Jackson": "JHRV"}
BIG, SMALLEST, WELL = 30, 20, 2                    # inches that split big from small, inches a trip must bring to count, good days of three that make it a trip that skied well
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
    n = [sum(v >= SMALLEST and g >= need for i, (v, g) in t.items() if i >= c.at(2025, c.date(2025, md))) for t in have.values()]
    return float(np.mean(n)), sum(x >= 1 for x in n), sum(x >= 2 for x in n)


def flags(a, A, d):
    """Section 34's two flags for a trip's own mornings, 4 or 5 days ahead: True when neither is up, None with no run."""
    r = s.run_for(a.runs, d, s.LEADS[1])
    f = A.flags(r, d) if r else None
    return None if f is None else not any(f)


def by_flag(have, k, sure):
    """Holding out for expected good days: a trip is worth what trips of its size class and flag brought in the other winters. sure: {(winter, morning): neither flag up}."""
    last, out = max(max(t) for t in have.values() if t), {}
    for w, t in have.items():
        cell = {}
        for y, o in have.items():
            for i, (v, g) in o.items():
                if y != w and v >= SMALLEST and (y, i) in sure:
                    cell.setdefault((v >= BIG, sure[y, i]), []).append(g)
        value = lambda y, o: {i: float(np.mean(cell[v >= BIG, sure[y, i]])) for i, (v, _) in o.items() if v >= SMALLEST and (y, i) in sure and (v >= BIG, sure[y, i]) in cell}  # noqa: E731
        b = c.bars([value(y, o) for y, o in have.items() if y != w], k, floor=0, last=last)
        out[w] = [(i, *t[i]) for i, _ in c.walk(value(w, t), k, lambda i, left: b[left - 1, i])]
    return out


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


def tries(data, n=300):
    """Scores dealt to Alta's real trips, two chases. Question 1: each of three days good with chance 40%, `up` more for every 10" past 20", 90% at most.
    Question 4: a flag up on two trips in five, a day good with chance `calm` without it and `rough` with it."""
    _, have, _ = record(data, "Alta")
    rng = np.random.default_rng(40)
    deal = lambda p: {w: {i: (v, int(rng.binomial(3, p(w, i, v)))) for i, (v, _) in t.items()} for w, t in have.items()}  # noqa: E731
    for up in (0, .05, .1, .2):
        said, leads = {}, []
        for _ in range(n):
            got = play(deal(lambda w, i, v: min(.9, .4 + up * max(0, v - 20) / 10)), 2)
            r = lead(days_of(got["Holding out for size"]), days_of(got["First good ones"]))
            leads.append(r[0])
            said[say_size(r)] = said.get(say_size(r), 0) + 1
        print(f"{up:.2f} more a day for every 10 inches: lead {np.mean(leads):+.2f} good days a winter, " + ", ".join(f"{k} {v / n:.0%}" for k, v in sorted(said.items())))
    for calm, rough in ((.45, .45), (.5, .4), (.55, .33), (.6, .25)):
        leads = []
        for _ in range(n):
            sure = {(w, i): bool(rng.random() < .6) for w, t in have.items() for i in t}
            x = deal(lambda w, i, v: calm if sure[w, i] else rough)
            leads.append(lead(days_of(by_flag(x, 2, sure)), days_of(play(x, 2)["First good ones"])))
        print(f"flag {calm:.0%} / {rough:.0%}: lead over the first good ones {np.mean([r[0] for r in leads]):+.2f}, clear of 0 in {np.mean([r[1] > 0 for r in leads]):.0%}")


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
                one, two = (lead(day[way], day["First good ones"]) for way in WAYS[1:3])
                print(f"{k} chases: size over first {one[0]:+.2f} (99% {one[1]:+.2f} to {one[2]:+.2f}; ahead {one[3]}, level {one[4]}, behind {one[5]}): {say_size(one)}")
                print(f"{k} chases: skiing over first {two[0]:+.2f} (99% {two[1]:+.2f} to {two[2]:+.2f}; ahead {two[3]}, level {two[4]}, behind {two[5]})")
            print("still to come, 20\"+ that skied well (average; winters with one or more / two or more):")
            for md in SHOW:
                a1, b1, c1 = left_after(have, md, WELL)
                a0, *_ = left_after(have, md, 0)
                print(f"  {c.md_name(md)}: {a1:.1f} ({b1} / {c1}) of {a0:.1f}")


def ahead(data):
    for place in CODE:
        a, have, _ = record(data, place)
        A = s.Ahead(a)
        sure = {(w, i): f for w, t in have.items() for i in t if (f := flags(a, A, c.date(w, c.FIRST) + D1 * i)) is not None}
        have = {w: {i: x for i, x in t.items() if (w, i) in sure} for w, t in have.items()}
        have = {w: t for w, t in have.items() if t}
        print(f"\n### {place}: {len(sure)} trips with a forecast 4 or 5 days ahead, {len(have)} winters")
        for k in (1, 2, 3):
            size = days_of(play(have, k)["Holding out for size"])
            first = days_of(play(have, k)["First good ones"])
            got = days_of(by_flag(have, k, sure))
            for name, other in (("size", size), ("first", first)):
                r = lead(got, other)
                print(f"{k} chases: cold and calm over {name} {r[0]:+.2f} (99% {r[1]:+.2f} to {r[2]:+.2f}; ahead {r[3]}, level {r[4]}, behind {r[5]}); {np.mean(list(got.values())):.2f} against {np.mean(list(other.values())):.2f}")


def main(argv):
    if len(argv) < 3 or argv[1] not in ("counts", "tries", "score", "ahead"):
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
    if argv[1] == "ahead" and "--lead-held" not in argv:
        sys.exit("Question 4 waits for section 38: add --lead-held only if its test passed.")
    (report if argv[1] == "score" else ahead)(data)


if __name__ == "__main__":
    main(sys.argv)
