#!/usr/bin/env python3
"""Does NBM put a storm's snow on the right morning better than an even split, and how many days ahead? Rules: research/PLAN.md section 29.

Usage (ASNOW: a folder with branch research-data's blend/asnow/<winter>.csv; COLLINS: branch climo's data/alta_collins_daily.csv; REPORTS: the two private
resort files, read where they are and never copied; amounts leave this script only as shares averaged over storms):
    python3 research/day_timing.py counts ASNOW COLLINS REPORTS REPORTS              cases and storms; which mornings have a report, never how much
    python3 research/day_timing.py power  ASNOW COLLINS REPORTS REPORTS [--tries N]  the rules on the real forecasts with invented snow
    python3 research/day_timing.py score  ASNOW COLLINS REPORTS REPORTS --reviewed   the reading; refuses without the flag

Definitions (section 29):
  Case      one 06z run at one mountain and a stretch of 2+ report mornings, each with WET_IN+ of NBM snow and TOTAL_IN+ together, cut from mornings 1 to 6.
  Ahead     the stretch's first report morning minus the run's date, 1 to 5. The app names a box by the day its snow falls, one day earlier: STARTS.
  Storm     cases of one distance whose mornings overlap, all mountains together. One vote: the plain average of its cases.
  Misplaced half the sum of |a split's share - what fell's share| over the mornings: the part of the storm on the wrong day, 0 to 1.
  Gain      misplaced by the even split less misplaced by NBM.
  Right     a biggest morning of NBM's is a biggest morning of what fell; a tie counts for either. Chance: the same number of mornings drawn at random
            hits at least one of the actual biggest, so where NBM ties, chance is given the same extra picks.
"""
import argparse
import collections
import csv
import datetime as dt
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import day_split as ds  # noqa: E402
import replay  # noqa: E402

WINTERS = tuple(range(2020, 2026))
SITES = ("CLN", "JHRV", "STORM", "SCEC2", "CO070")            # a stated report clock (section 10)
REGIONS = {"Alta": ("CLN",), "Jackson": ("JHRV",), "Colorado": ("STORM", "SCEC2", "CO070"), "all but Copper": ("CLN", "JHRV", "STORM", "SCEC2")}
MORNINGS, WET_IN, TOTAL_IN, FELL_IN = 6, 1.0, 3.0, 2.0
AHEAD = {"1 to 2": (1, 2), "3 to 4": (3, 4), "5": (5,)}
STARTS = {"1 to 2": "today or tomorrow", "3 to 4": "2 to 3 days out", "5": "4 days out"}    # the same distances as the app says them
MIN_STORMS, MIN_WINTERS, WINTER_CASES, WINTER_STORMS, SHAPE_CASES = 20, 3, 10, 3, 10
TAIL, TAIL5, WORTH = 0.025, 0.05, 0.02
PATCHED = 2022                                                # winters from here on follow NBM's July 2022 patch
BOOT_N, SEED = 10000, 20261225
MAX_GAPS = 40                                                 # runs without all six mornings, any mountain (of about 1,085)
D1, UTC = dt.timedelta(days=1), dt.timezone.utc


# ---------------------------------------------------------------- forecasts only
def load_forecasts(folder, winters=WINTERS):
    """{(run date, site): {step start: inches}} of NBM's 6 h snow, day_split's own form."""
    out = collections.defaultdict(dict)
    for y in winters:
        with (folder / f"{y}-{(y + 1) % 100:02d}.csv").open() as fh:
            for r in csv.DictReader(fh):
                if r["site"] in SITES and r["period_h"] == "6":
                    if r["cycle_utc"] != "06" or r["units"] != "m":
                        raise ValueError(f"not a 06z row in metres: {r}")
                    d = dt.date.fromisoformat(r["run_date"])
                    t = dt.datetime(d.year, d.month, d.day, 6, tzinfo=UTC) + dt.timedelta(hours=int(r["lead_start_h"]))
                    out[d, r["site"]][ds.iso(t)] = float(r["asnow"]) / 0.0254
    return out


def mornings(run, steps):
    """[(start, 4)] and inches of report mornings 1 to 6 after the run, 5 am to 5 am MST. A morning short of a step is None."""
    start = dt.datetime(run.year, run.month, run.day, 12, tzinfo=UTC)
    cut = [(start + D1 * k, 4) for k in range(MORNINGS)]
    got = [[steps.get(ds.iso(t + i * ds.H6)) for i in range(4)] for t, _ in cut]
    return cut, [None if None in g else sum(g) for g in got]


def stretches(day):
    """[(first, last)] of every run of 2+ mornings at WET_IN or more, TOTAL_IN together."""
    out, i = [], 0
    while i < len(day):
        j = i
        while j < len(day) and day[j] >= WET_IN:
            j += 1
        if j - i >= 2 and sum(day[i:j]) >= TOTAL_IN:
            out.append((i, j - 1))
        i = max(j, i + 1)
    return out


def build(fc):
    """(cases, runs left out for a missing step). Nothing about what fell."""
    cases, gaps = [], set()
    for (run, site), steps in sorted(fc.items()):
        cut, day = mornings(run, steps)
        if None in day:
            gaps.add((run, site))
            continue
        for i, j in stretches(day):
            cases.append({"site": site, "run": run, "ahead": i + 1, "days": [run + D1 * (k + 1) for k in range(i, j + 1)], "total": sum(day[i:j + 1]),
                          "nbm": ds.shares(cut[i:j + 1], [steps]), "winter": run.year - (run.month < 9)})
    return cases, sorted(gaps)


def draw_storms(cases):
    """The cases in order of first morning, each with its storm: a case that starts by the last morning so far joins it."""
    out, end = [], None
    for c in sorted(cases, key=lambda c: (c["days"][0], c["days"][-1], c["site"], c["run"])):
        if end is None or c["days"][0] > end:
            storm, end = c["days"][0].isoformat(), c["days"][-1]
        end = max(end, c["days"][-1])
        out.append(dict(c, storm=storm))
    return out


# ---------------------------------------------------------------- what fell
def load_fallen(collins, reports, amounts):
    """{(site, report morning): inches}. Without `amounts` a reported morning is True and nothing more. Estimated or blank: absent."""
    site = {replay.RESORT_NAME[s]: s for s in SITES if s != "CLN"}
    out = {(site[r], d): x for (r, d), x in replay.read_resort(reports).items() if r in site and x is not None}
    with collins.open() as fh:                                # the stake's row is dated the day it fell: 4 am to 4 am the next morning
        out.update({("CLN", dt.date.fromisoformat(r["date"]) + D1): float(r["new_snow"]) for r in csv.DictReader(fh) if r["new_snow"] != ""})
    if missing := set(SITES) - {s for s, _ in out}:           # read_resort knows the files by name; a renamed one reads as no reports
        sys.exit(f"refused: no reports for {', '.join(sorted(missing))}; are these the two resort files, under their own names?")
    return out if amounts else {k: True for k in out}


def reported(cases, fell):
    return [c for c in cases if all((c["site"], d) in fell for d in c["days"])]


class Table:
    """Cases as arrays: n mornings, NBM's share by morning (0 past the end), storm and winter."""

    def __init__(self, cases):
        self.cases, self.n = cases, np.array([len(c["days"]) for c in cases], int)
        self.nbm = np.array([c["nbm"] + [0.0] * (MORNINGS - len(c["nbm"])) for c in cases]).reshape(-1, MORNINGS)
        self.on = np.arange(MORNINGS) < self.n[:, None]
        self.even = self.on / np.maximum(self.n, 1)[:, None]
        self.winter = np.array([c["winter"] for c in cases], int)
        self.storm = np.array([c["storm"] for c in cases], str)
        self.site = np.array([c["site"] for c in cases], str)
        self.ahead = np.array([c["ahead"] for c in cases], int)


def actual(cases, fell):
    return np.array([[fell[c["site"], d] for d in c["days"]] + [0.0] * (MORNINGS - len(c["days"])) for c in cases]).reshape(-1, MORNINGS)


def usual(t, share, ok):
    """Each case's average shape: what fell, by place in a stretch of its length, over the other winters. Even where they hold under SHAPE_CASES."""
    out = t.even.copy()
    for n in np.unique(t.n):
        for y in np.unique(t.winter):
            there = ok & (t.n == n) & (t.winter != y)
            if there.sum() >= SHAPE_CASES:
                out[(t.n == n) & (t.winter == y)] = share[there].mean(0)
    return out


def biggest(x, on):
    """The biggest morning of each case, every one of a tie."""
    top = np.where(on, x, -1)
    return top >= top.max(1)[:, None] - 1e-9


def right_and_chance(split, fell, on):
    """1 where a biggest morning of the split is a biggest morning of what fell, and how often as many mornings drawn at random would manage it."""
    a, b, n = biggest(split, on), biggest(fell, on), on.sum(1)
    miss = [math.comb(int(k - y), int(x)) / math.comb(int(k), int(x)) for k, x, y in zip(n, a.sum(1), b.sum(1))]
    return (a & b).any(1).astype(float), 1 - np.array(miss)


def measures(t, fell):
    """Per case, and which cases can be graded (FELL_IN or more fell on those mornings). fell: inches by case and morning."""
    whole = fell.sum(1)
    ok = whole >= FELL_IN - 1e-9
    share = fell / np.where(ok, whole, 1)[:, None]
    mis = {k: np.abs(s - share).sum(1) / 2 for k, s in (("nbm", t.nbm), ("even", t.even), ("shape", usual(t, share, ok)))}
    hit, chance = right_and_chance(t.nbm, fell, t.on)
    place = np.arange(MORNINGS)
    return ok, {**mis, "gain": mis["even"] - mis["nbm"], "over shape": mis["shape"] - mis["nbm"], "right": hit, "chance": chance,
                "late": ((share - t.nbm) * place).sum(1)}


def by_storm(x, storm):
    """One number a storm: the plain average of its cases."""
    ids, at = np.unique(storm, return_inverse=True)
    return np.bincount(at, x) / np.bincount(at) if len(ids) else np.array([])


def redraw(v, n=BOOT_N, seed=SEED):
    """Sorted averages over redraws of whole storms."""
    w = np.random.default_rng(seed).multinomial(len(v), np.full(len(v), 1 / len(v)), size=n)
    return np.sort(w @ v / len(v))


def quantile(v, q):
    return float(v[min(len(v) - 1, max(0, math.ceil(q * len(v)) - 1))])


# ---------------------------------------------------------------- the verdict
def evaluate(t, fell, n=BOOT_N):
    """One distance on its own. `in_order` then holds the farther ones to the nearer."""
    ok, m = measures(t, fell)
    storm, winter = t.storm[ok], t.winter[ok]
    m = {k: v[ok] for k, v in m.items()}
    each = {k: by_storm(v, storm) for k, v in m.items()}
    res = {"cases": int(ok.sum()), "dry": int((~ok).sum()), "storms": len(each["gain"]), "winters": {}}
    for y in WINTERS:
        at = winter == y
        if at.sum() >= WINTER_CASES and len(np.unique(storm[at])) >= WINTER_STORMS:
            res["winters"][y] = float(by_storm(m["gain"][at], storm[at]).mean())
    if res["storms"] < MIN_STORMS or len(res["winters"]) < MIN_WINTERS:
        return dict(res, outcome="too thin")
    res.update({k: float(v.mean()) for k, v in each.items()})
    b = redraw(each["gain"], n)
    res.update(low=quantile(b, TAIL), top=quantile(b, 1 - TAIL), top5=quantile(b, 1 - TAIL5))
    new = winter >= PATCHED
    res["new"] = float(by_storm(m["gain"][new], storm[new]).mean()) if new.any() else None
    against = sum(v <= 0 for v in res["winters"].values())
    res["checks"] = {"(a) storms redrawn": res["low"] > 0, "(b) winters": against <= (1 if len(res["winters"]) >= 5 else 0),
                     "(c) since the 2022 patch": res["new"] is not None and res["new"] > 0, "(d) the usual shape": res["over shape"] > 0,
                     "(e) biggest morning": res["right"] > res["chance"]}
    res["outcome"] = outcome(res)
    return res


def outcome(res):
    """First match wins."""
    if res["top"] < 0:
        return "worse"
    if res["top5"] < WORTH:
        return "no gain worth showing"
    return "shown" if all(res["checks"].values()) else "not shown"


def in_order(results):
    """{distance: result}, near to far: past the first distance not shown, none is shown."""
    out, still = {}, True
    for k, r in results.items():
        held = r["outcome"] == "shown" and not still
        out[k] = dict(r, outcome="not shown", held=True) if held else r
        still = still and r["outcome"] == "shown"
    return out


USE = {"shown": 'the day boxes stay, with one line: "the biggest day was right X of 10, Y by guessing" (table below). The day and night halves stay untested.',
       "worse": "propose the whole storm's total only for storms that start this far out.",
       "no gain worth showing": "propose the whole storm's total only for storms that start this far out.",
       "not shown": 'the boxes stay, and at this distance say "timing this far out is not shown to beat an even split". Not "no use".',
       "too thin": 'the boxes stay, and at this distance say "timing this far out is untested". Not "no use".'}


# ---------------------------------------------------------------- pages
def groups(cases):
    """{distance: its cases with storms drawn}, from forecasts alone."""
    return {k: draw_storms([c for c in cases if c["ahead"] in v]) for k, v in AHEAD.items()}


def singles(cases):
    return {a: draw_storms([c for c in cases if c["ahead"] == a]) for a in range(1, MORNINGS)}


def storms(cases):
    return len({c["storm"] for c in cases})


def apart(cases):
    """How far NBM's split is from even, one vote a storm: the most NBM could gain, were it exactly right. Forecasts alone."""
    if not cases:
        return 0.0
    t = Table(cases)
    return float(by_storm(np.abs(t.nbm - t.even).sum(1) / 2, t.storm).mean())


def middle(xs):
    return float(np.median(xs)) if len(xs) else math.nan


def counts_lines(cases, gaps, fell):
    out = [f'Cases: 2+ mornings of {WET_IN:g}"+ in a row, {TOTAL_IN:g}"+ together, by NBM alone. {len(gaps)} site-runs left out for a missing step. No amount that fell is read.', "",
           "| First morning, days ahead | Cases | Storms | With every report | Storms | 2 / 3 / 4 / 5+ mornings | Middle storm by NBM | Longest storm, days | Reach morning 6 | NBM and even apart |", "|---" * 10 + "|"]
    for k, cs in [*groups(cases).items(), *((f"only {a}", c) for a, c in singles(cases).items())]:
        kept, days = reported(cs, fell), collections.defaultdict(set)
        for c in cs:
            days[c["storm"]] |= set(c["days"])
        n = collections.Counter(min(len(c["days"]), 5) for c in kept)
        out.append(f"| {k} | {len(cs)} | {storms(cs)} | {len(kept)} | {storms(kept)} | {' / '.join(str(n[i]) for i in (2, 3, 4, 5))} | {middle([c['total'] for c in kept]):.1f}\" | "
                   f"{max((len(d) for d in days.values()), default=0)} | {sum(c['ahead'] + len(c['days']) > MORNINGS for c in kept)} | {pct(apart(kept))} |")
    out += ["", "Cases / storms with every report, by winter and mountain:", "", "| Days ahead | " + " | ".join(f"{y}-{(y + 1) % 100:02d}" for y in WINTERS) + " | " + " | ".join(SITES) + " |",
            "|---" * (1 + len(WINTERS) + len(SITES)) + "|"]
    for k, cs in groups(cases).items():
        kept = reported(cs, fell)
        cells = [[c for c in kept if c["winter"] == y] for y in WINTERS] + [[c for c in kept if c["site"] == s] for s in SITES]
        out.append(f"| {k} | " + " | ".join(f"{len(x)} / {storms(x)}" for x in cells) + " |")
    return out


def invent(t, hit, sd, whole_storm, rng):
    """Made-up snow. With chance `hit` a storm falls by NBM's shares; otherwise by the shares NBM gave some other case of that length.
    whole_storm: one draw for all of a storm's cases (and one other shape a length); otherwise each case draws alone. Then scatter by morning, whole inches."""
    n = len(t.n)
    ids, at = np.unique(t.storm, return_inverse=True)
    yes = rng.random(len(ids))[at] if whole_storm else rng.random(n)
    pick = rng.random((len(ids), MORNINGS + 1))[at, t.n] if whole_storm else rng.random(n)
    other = np.empty(n, int)
    for k in np.unique(t.n):
        same = np.flatnonzero(t.n == k)
        other[t.n == k] = same[(pick[t.n == k] * len(same)).astype(int)]
    share = np.where((yes < hit)[:, None], t.nbm, t.nbm[other])
    total = np.array([c["total"] for c in t.cases])
    return np.round(total[:, None] * share * np.exp(rng.normal(0, sd, share.shape)) * t.on)


def true_gain(t, hit, sd, whole_storm, rng, tries=60):
    got = []
    for _ in range(tries):
        ok, m = measures(t, invent(t, hit, sd, whole_storm, rng))
        got.append(by_storm(m["gain"][ok], t.storm[ok]).mean())
    return float(np.mean(got))


POWER_GAINS, POWER_SD = (-0.03, 0.0, 0.02, 0.03, 0.05), 0.5
ENDS = ("shown", "not shown", "no gain worth showing", "worse")


def power_lines(cases, fell, tries, n=1000):
    """The gain grows in step with the chance of a hit, so the chance for a wanted gain is read off its two ends."""
    out = [f"Invented snow on the real forecasts and real report mornings, {tries} tries a cell. Each distance alone, before the near-to-far order.", "",
           "| Days ahead | Luck shared by | True gain | " + " | ".join(ENDS) + " |", "|---" * (3 + len(ENDS)) + "|"]
    for k, cs in groups(cases).items():
        t = Table(reported(cs, fell))
        for whole_storm in (True, False):
            rng = np.random.default_rng(SEED)
            none, all_ = (true_gain(t, h, POWER_SD, whole_storm, rng) for h in (0, 1))
            for want in POWER_GAINS:
                hit = (want - none) / (all_ - none)
                if not 0 <= hit <= 1:
                    out.append(f"| {k} | {'the storm' if whole_storm else 'nothing'} | {want:+.2f} | out of reach here ({none:+.2f} to {all_:+.2f}) |" + " |" * (len(ENDS) - 1))
                    continue
                got = collections.Counter(evaluate(t, invent(t, hit, POWER_SD, whole_storm, rng), n)["outcome"] for _ in range(tries))
                out.append(f"| {k} | {'the storm' if whole_storm else 'nothing'} | {want:+.2f} | " + " | ".join(f"{100 * got[e] / tries:.0f}" for e in ENDS) + " |")
    return out


def pct(x):
    return f"{100 * x:.0f}%"


def points(x):
    return "none" if x is None else f"{100 * x:+.1f}"


def average(t, fell, keep):
    """(storms, {measure: average over storms}) of some of the cases; nothing under WINTER_CASES cases or WINTER_STORMS storms."""
    ok, m = measures(t, fell)
    at = ok & keep
    k = len(np.unique(t.storm[at]))
    return k, {x: float(by_storm(v[at], t.storm[at]).mean()) for x, v in m.items()} if at.sum() >= WINTER_CASES and k >= WINTER_STORMS else None


def score_lines(cases, fell, n=BOOT_N):
    tables = {k: Table(reported(cs, fell)) for k, cs in groups(cases).items()}
    snow = {k: actual(t.cases, fell) for k, t in tables.items()}
    res = in_order({k: evaluate(t, snow[k], n) for k, t in tables.items()})
    out = ["Rules: research/PLAN.md section 29. Gain: points (hundredths of the storm's snow) NBM keeps off the wrong day against an even split."]
    for k, r in res.items():
        out += ["", f"## Storms starting {STARTS[k]} (first report {k} ahead): {r['outcome']}" + (" (a nearer distance was not shown)" if r.get("held") else ""), "",
                f"- {r['cases']} cases in {r['storms']} storms; {r['dry']} cases left out because under {FELL_IN:g}\" fell."]
        if r["outcome"] != "too thin":
            out += [f"- On the wrong day: NBM {pct(r['nbm'])}, even {pct(r['even'])}, the usual shape {pct(r['shape'])}.",
                    f"- Gain {points(r['gain'])}; 2.5% beyond each end {points(r['low'])} to {points(r['top'])}; 5% beyond the top {points(r['top5'])}. Since the 2022 patch {points(r['new'])}.",
                    f"- Biggest morning right {pct(r['right'])}, chance {pct(r['chance'])}. What fell came {r['late']:+.2f} mornings later than NBM on average.",
                    "- Checks: " + ", ".join(f"{a} {'yes' if v else 'no'}" for a, v in r["checks"].items()) + "."]
        out += ["- By winter: " + ", ".join(f"{y}-{(y + 1) % 100:02d} {points(v)}" for y, v in r["winters"].items()) + ".", f"- Use: {USE[r['outcome']]}"]
        t = tables[k]
        for name, keep in [*((a, np.isin(t.site, b)) for a, b in REGIONS.items()), ("2 mornings", t.n == 2), ("3+ mornings", t.n > 2)]:
            c, a = average(t, snow[k], keep)
            out.append(f"- Beside it, {name}: " + (f"{c} storms, gain {points(a['gain'])}, biggest right {pct(a['right'])} (chance {pct(a['chance'])})." if a else "too few."))
    out += ["", "## For the app", "", "| Storm starts (first report, mornings ahead) | Storms | Biggest day right | By chance | On the wrong day, of a 10\" storm: NBM | even |", "|---" * 6 + "|"]
    for a, cs in [*groups(cases).items(), *((f"only {a}", cs) for a, cs in singles(cases).items())]:
        t = Table(reported(cs, fell))
        c, m = average(t, actual(t.cases, fell), np.ones(len(t.n), bool))
        start = STARTS.get(a) or f"{int(a.split()[1]) - 1} days out"
        out.append(f"| {start} ({a}) | {c} | " + (f"{10 * m['right']:.0f} of 10 | {10 * m['chance']:.1f} of 10 | {10 * m['nbm']:.1f}\" | {10 * m['even']:.1f}\" |" if m else "too few | | | |"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("counts", "power", "score"))
    ap.add_argument("asnow", type=pathlib.Path)
    ap.add_argument("collins", type=pathlib.Path)
    ap.add_argument("reports", type=pathlib.Path, nargs=2)
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--tries", type=int, default=150)
    a = ap.parse_args(argv)
    if a.mode == "score" and not a.reviewed:
        sys.exit("refused: `score` sets forecasts beside reports. The rules and the code are reviewed first; then add --reviewed")
    cases, gaps = build(load_forecasts(a.asnow))
    if len({r for r, _ in gaps}) > MAX_GAPS:
        sys.exit(f"refused: {len({r for r, _ in gaps})} runs lack a step; is the folder whole?")
    fell = load_fallen(a.collins, a.reports, a.mode == "score")
    print("\n".join(counts_lines(cases, gaps, fell) if a.mode == "counts" else power_lines(cases, fell, a.tries) if a.mode == "power" else score_lines(cases, fell)))


if __name__ == "__main__":
    main()
