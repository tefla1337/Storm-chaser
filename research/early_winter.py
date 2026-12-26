#!/usr/bin/env python3
"""Do Alta's early-winter storms ski worse, and does waiting for later ones pay? Tested on winters before 2004-05. Rules: research/PLAN.md section 43. One-off.

Usage:
    early_winter.py pull   DATA              Salt Lake City's balloons, winters 1957-58 to 2003-04, into DATA/old-raob/ (Iowa State, about 60 MB read, 6 MB kept)
    early_winter.py check  DATA              the winters already read, scored the older winters' way; then how complete the older ones are. No older score
    early_winter.py tries  DATA              invented scores on the older winters' real dates: what the test can see
    early_winter.py score  DATA --reviewed   the test

DATA is chase_quality.py's folder with NOAA's Alta observer (USC00420072.csv). Inches are the observer's times one factor (section 35); trips are section 35's,
days section 34's, with Light from the 700 mb temperature in every winter, because the observer caught too little water from 1986-87 on."""
import csv
import io
import pathlib
import sys
import time

import numpy as np

import chase_bar as c
import chase_quality as q
import storm_ski as s

D1 = c.D1
OLD, NEW = tuple(range(1957, 2004)), c.WINTERS
EVENING = 1986                                     # from this winter on the observer read in the evening
EARLY, WAIT = (1, 10), (2, 15)                     # the first morning that is no longer early; the date section 40 found worth waiting for
DROP, GAIN = .10, .25                              # share of trips; good days a winter
AIRY = .85                                         # share of a winter's soundings that must hold both temperature and wind
STRETCHES = (((12, 15), (1, 10)), ((1, 10), (2, 3)), ((2, 3), (3, 7)), ((3, 7), (4, 11)))
MISSING = (np.nan, np.nan)


def pull(data):
    out = data / "old-raob"
    out.mkdir(exist_ok=True)
    for y in OLD:
        f = out / f"{y}.csv"
        if f.exists():
            continue
        x = s.get(f"https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?station=KSLC&sts={y}-12-10T00:00:00Z&ets={y + 1}-04-18T00:00:00Z")
        rows = [r for r in csv.DictReader(io.StringIO(x.decode())) if r["pressure_mb"] != "M" and 600 <= float(r["pressure_mb"]) <= 760] if x else []
        if not rows:
            print(y, "nothing", flush=True)
            continue
        with open(f, "w", newline="") as o:
            w = csv.DictWriter(o, rows[0])
            w.writeheader()
            w.writerows(rows)
        time.sleep(3)


def balloon(data):
    """{UTC time: (t, speed)} at 700 mb, older winters and newer."""
    out = s.balloons(data / "ski" / "storm-ski")
    (data / "old").mkdir(exist_ok=True)
    link = data / "old" / "raob"
    if not link.exists():
        link.symlink_to((data / "old-raob").resolve())
    return {**s.balloons(data / "old"), **out}


def trips(days, air, winters):
    """({winter: {morning: (inches, good days, the three days' checks)}}, 20"+ trips left out for a day that can't be scored)."""
    have, out = {}, []
    for w in winters:
        have[w] = {}
        for d, (v, _) in c.trips(c.on_offer({"Alta": days}, w, 3, None, ("Alta",))).items():
            near = {d + D1 * i: (days[d + D1 * i], np.nan) for i in range(-2, 3) if d + D1 * i in days}
            x = [s.checks(near, air, d + D1 * i, True) for i in range(3)]
            if any(y is None or y[k] is None for y in x for k in s.CHECKS):      # any check, or bad trips would stay where good ones drop
                out += [d] * (v >= q.SMALLEST)
            else:
                have[w][c.at(w, d)] = (v, sum(y["good"] for y in x), x)
    return have, out


def big(have, a=c.FIRST, b=(4, 11)):
    """[(winter, good days, checks)] of the 20"+ trips whose first morning falls from a up to, not including, b."""
    return [(w, t[1], t[2] if len(t) > 2 else ()) for w, x in have.items() for i, t in x.items() if t[0] >= q.SMALLEST and c.date(w, a) <= c.date(w, c.FIRST) + D1 * i < c.date(w, b)]


def well(x):
    return sum(g >= q.WELL for _, g, _ in x) / len(x) if x else np.nan


def drop(have, draws=c.DRAWS, seed=c.SEED):
    """Later trips' share that skied well less the early ones', and its 90% range, whole winters redrawn."""
    ws = sorted(have)
    n = {k: np.array([[len(y), sum(g >= q.WELL for _, g, _ in y)] for w in ws for y in [big({w: have[w]}, *k)]]) for k in ((c.FIRST, EARLY), (EARLY, (4, 11)))}
    pick = np.random.default_rng(seed).integers(0, len(ws), (draws, len(ws)))
    share = lambda z: z[..., 1].sum(-1) / np.maximum(z[..., 0].sum(-1), 1)  # noqa: E731
    e, l = (n[k] for k in n)
    x = share(l[pick]) - share(e[pick])
    return float(share(l) - share(e)), *np.quantile(x, (.05, .95))


def waited(have, md=WAIT, k=2):
    """Good days a winter from the first k trips of 20"+ on or after a date, less those from the first k of the winter."""
    took = lambda w, a: sum(t[1] for i, t in [z for z in sorted(have[w].items()) if z[1][0] >= q.SMALLEST and z[0] >= a][:k])  # noqa: E731
    first, late = (np.array([took(w, c.at(w, c.date(w, a))) for w in have], float) for a in (c.FIRST, md))
    x = late - first
    return first.mean(), late.mean(), (float(x.mean()), *c.span(x, q=(5, 95))), ((x > 0).sum(), (x == 0).sum(), (x < 0).sum())


def say(r, least):
    """The words for one range: a gap of at least `least` that is clear of 0; one that size ruled out; or neither."""
    return "Holds" if r[0] >= least and r[1] > 0 else "Not there" if r[2] < least else "Not decided"


def whole(days, winters):
    return [w for w in winters if c.long_enough(days, w, .90)]


def airy(air, winters):
    """The winters whose balloon has temperature and wind at 700 mb often enough, Dec 15 to Apr 10, 5 am and 5 pm."""
    out = []
    for w in winters:
        a, n = c.date(w, c.FIRST), (c.date(w, c.LAST) - c.date(w, c.FIRST)).days + 1
        v = [air(s.utc(a + D1 * i, h)) for i in range(n) for h in (0, 12)]
        out += [w] * bool(np.mean([not np.isnan(x).any() for x in v]) >= AIRY)
    return out


def load(data):
    snow, _ = c.load(data)
    old, _, k = c.old_snow(data, snow)
    b = balloon(data)
    return snow["Alta"], old["Alta"], k, lambda t: b.get(t, MISSING)


def table(have):
    out = ["| First morning | Trips of 20\"+ | Skied well | Good days of 3 | Not fresh | Heavy | Windy | Too warm |", "|---|---|---|---|---|---|---|---|"]
    for a, b in ((c.FIRST, EARLY), (EARLY, (4, 11)), *STRETCHES[1:]):
        x = big(have, a, b)
        days = [y for *_, z in x for y in z]
        bad = " | ".join(f"{np.mean([y[k] is False for y in days]):.0%}" if days else "" for k in s.CHECKS)
        out.append(f"| {c.md_name(a)} to {(c.date(2001, b) - D1).strftime('%b %-d')} | {len(x)} | {well(x):.0%} | {np.mean([g for _, g, _ in x]) if x else np.nan:.2f} | {bad} |")
    return out


def gaps(have):
    """{check: points more often failed on the days of early trips than of later ones}, largest first."""
    e, l = ([y for *_, z in big(have, *k) for y in z] for k in ((c.FIRST, EARLY), (EARLY, (4, 11))))
    x = {k: round(100 * float(np.mean([not y[k] for y in e]) - np.mean([not y[k] for y in l]))) for k in s.CHECKS}
    return dict(sorted(x.items(), key=lambda z: -z[1]))


def show(name, have, full):
    d, w = drop(have), waited({y: have[y] for y in full})
    pct = " to ".join(f"{100 * x:+.0f}" for x in d[1:])
    print(f"\n### {name}: {len(have)} winters\n")
    print("\n".join(table(have)))
    print(f"\n- Early against later: later trips skied well {100 * d[0]:+.0f} points more often (90% {pct}). **{say(d, DROP)}**")
    print(f"- Two chases, {len(full)} winters with 90% of their days: the first two {w[0]:.2f} good days, the first two from {c.md_name(WAIT)} {w[1]:.2f}: "
          f"{w[2][0]:+.2f} ({w[2][1]:+.2f} to {w[2][2]:+.2f}), ahead in {w[3][0]}, level in {w[3][1]}, behind in {w[3][2]}. **{say(w[2], GAIN)}**")


def tries(data, n=400):
    """Older winters' real trips with scores drawn from the newer winters' trips: within 20 days of the same date (the pattern is real), or from any date (it is not)."""
    _, old, _, air = load(data)
    ws = airy(air, OLD)
    have, full = trips(old, air, ws)[0], whole(old, ws)
    pool = [(i, t[1]) for x in trips(old, air, NEW)[0].values() for i, t in x.items() if t[0] >= q.SMALLEST]
    rng = np.random.default_rng(42)
    for name, near in (("the pattern is as strong as in the newer winters", 20), ("no pattern", 999)):
        said = {"Early against later": [], "Waiting": []}
        for _ in range(n):
            fake = {w: {i: (t[0], rng.choice([g for j, g in pool if abs(i - j) <= near] or [g for _, g in pool])) for i, t in x.items()} for w, x in have.items()}
            said["Early against later"].append(say(drop(fake, 400), DROP))
            said["Waiting"].append(say(waited({w: fake[w] for w in full})[2], GAIN))
        for k, v in said.items():
            print(f"{name}: {k}: " + ", ".join(f"{x} {v.count(x) / n:.0%}" for x in ("Holds", "Not decided", "Not there")))


def main(argv):
    if len(argv) < 2 or argv[0] not in ("pull", "check", "tries", "score") or (argv[0] == "score" and "--reviewed" not in argv):
        sys.exit(__doc__)
    data = pathlib.Path(argv[1])
    if argv[0] == "pull":
        return pull(data)
    if argv[0] == "tries":
        return tries(data)
    stake, old, k, air = load(data)
    ws = airy(air, OLD)
    if argv[0] == "check":
        for name, days in (("Newer winters, the stake's snow", stake), ("Newer winters, the observer's snow", old)):
            have, out = trips(days, air, NEW)
            show(f"{name} ({len(out)} trips left out)", have, whole(days, NEW))
        have, out = trips(old, air, ws)
        n = [len(big(have, *x)) for x in ((c.FIRST, EARLY), (EARLY, (4, 11)))]
        print(f"\nOlder winters: factor {k:.2f}; trips of 20\"+ that can be scored: {n[0]} early, {n[1]} later; left out {len(out)}; "
              f"winters with 90% of their days: {len(whole(old, ws))} of {len(ws)}; no wind in {', '.join(str(w) for w in OLD if w not in ws)}")
        return None
    have, _ = trips(old, air, ws)
    show("The test: winters 1957-58 to 2003-04", have, whole(old, ws))
    print(f"- What fails more often early, points: {gaps(have)}")
    for name, some in (("Morning readings, to 1985-86 (description)", [w for w in ws if w < EVENING]), ("Evening readings, from 1986-87 (description)", [w for w in ws if w >= EVENING])):
        show(name, {w: have[w] for w in some}, whole(old, some))
    return None


if __name__ == "__main__":
    main(sys.argv[1:])
