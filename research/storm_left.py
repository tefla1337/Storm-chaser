#!/usr/bin/env python3
"""How much of a falling storm is left: our call less what is reported, or a fresh number from the newest run? Rules: research/PLAN.md section 52.

Usage (the same files as research/day_timing.py: ASNOW, COLLINS and the two private REPORTS, read where they are and never copied):
    python3 research/storm_left.py counts ASNOW COLLINS REPORTS REPORTS              storms and mornings, from forecasts and which reports exist
    python3 research/storm_left.py trial  ASNOW COLLINS REPORTS REPORTS [--tries N]  the rules on the real forecasts with invented snow
    python3 research/storm_left.py score  ASNOW COLLINS REPORTS REPORTS --reviewed   the reading; refuses without the flag

Definitions (section 52):
  Call      NBM's 06z total the day before a storm's first report, as day_timing.py cuts storms, where the run before had that day under WET_IN.
  Case      one report morning of that storm with mornings left after it: what is reported so far, and that morning's 06z run for the mornings left.
  Ways      "call less reports", "fresh", "half and half", "leaned" (fresh, moved by how the storm has run against the call so far) and "call's own
            mornings" (what the call had on the mornings left, whatever fell before).
  Miss      inches between a way's number and what the mornings left then reported.
  Storm     cases whose storms overlap, all mountains together. One vote: the plain average of its cases.
"""
import argparse
import collections
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_timing as d  # noqa: E402

BASE, NEW, OTHERS = "call less reports", "fresh", ("half and half", "leaned", "call's own mornings")
MIN_STORMS, MIN_WINTERS, WINTER_CASES, WINTER_STORMS = 20, 4, 10, 3
TAIL, SEED, BOOT_N = 0.025, 20261226, 10000
TAIL_EACH = TAIL / len(OTHERS)
LEAN_PAD, LEAN_MOST = 2.0, 1.5
STEP, MOST = 0.1, 4.0                         # the range's two widths are looked for in these steps
OVER_OK, UNDER_OK = (0.05, 0.15), 0.15


def build(fc):
    """Cases in order of storm. Forecasts alone."""
    day = {k: d.mornings(k[0], v)[1] for k, v in fc.items()}
    storms = []
    for (run, site), x in sorted(day.items()):
        before = day.get((run - d.D1, site))
        if None in x or before is None or before[0] is None or before[0] >= d.WET_IN:
            continue
        for i, j in d.stretches(x):
            if i == 0:
                storms.append({"site": site, "run": run, "days": [run + d.D1 * (k + 1) for k in range(j + 1)], "call": x[:j + 1], "winter": run.year - (run.month < 9)})
    out = []
    for s in d.draw_storms(storms):
        for n in range(1, len(s["days"])):                                # n mornings are reported
            new = day.get((s["days"][n - 1], s["site"]))
            left = len(s["days"]) - n
            if new and None not in new[:left]:
                out.append(dict(s, n=n, left=left, fresh=sum(new[:left])))
    return out


def reported(cases, fell):
    return [c for c in cases if all((c["site"], x) in fell for x in c["days"])]


def ways(c, got):
    """{way: inches for the mornings left}. got: reported so far."""
    less, fresh, so_far = max(0.0, sum(c["call"]) - got), c["fresh"], sum(c["call"][:c["n"]])
    lean = min(LEAN_MOST, max(1 / LEAN_MOST, math.sqrt((got + LEAN_PAD) / (so_far + LEAN_PAD))))
    return {BASE: less, NEW: fresh, OTHERS[0]: (less + fresh) / 2, OTHERS[1]: fresh * lean, OTHERS[2]: sum(c["call"][c["n"]:])}


class Table:
    """Cases as arrays. snow: {(site, morning): inches}, or for the trial a list of [inches by morning] a case."""

    def __init__(self, cases, snow):
        rows = [[snow[c["site"], x] for x in c["days"]] for c in cases] if isinstance(snow, dict) else snow
        self.got = np.array([sum(r[:c["n"]]) for c, r in zip(cases, rows)])
        self.left = np.array([sum(r[c["n"]:]) for c, r in zip(cases, rows)])
        each = [ways(c, g) for c, g in zip(cases, self.got)]
        self.said = {k: np.array([e[k] for e in each]) for k in (BASE, NEW, *OTHERS)}
        self.miss = {k: np.abs(v - self.left) for k, v in self.said.items()}
        self.storm, self.winter = np.array([c["storm"] for c in cases]), np.array([c["winter"] for c in cases])
        self.site, self.mornings = np.array([c["site"] for c in cases]), np.array([c["left"] for c in cases])
        self.so_far = np.array([sum(c["call"][:c["n"]]) for c in cases])


def compare(t, a, b, tail, n=BOOT_N):
    """How much closer a is than b, in inches a storm (above 0: a is closer), with the reading."""
    gain = t.miss[b] - t.miss[a]
    v = d.by_storm(gain, t.storm)
    res = {"storms": len(v), "winters": {}}
    for y in d.WINTERS:
        at = t.winter == y
        if at.sum() >= WINTER_CASES and len(np.unique(t.storm[at])) >= WINTER_STORMS:
            res["winters"][y] = float(d.by_storm(gain[at], t.storm[at]).mean())
    if len(v) < MIN_STORMS or len(res["winters"]) < MIN_WINTERS:
        return dict(res, words="Too thin")
    w = d.redraw(v, n, SEED)
    res.update(gain=float(v.mean()), low=d.quantile(w, tail), top=d.quantile(w, 1 - tail), won=int((v > 1e-9).sum()), lost=int((v < -1e-9).sum()))
    up, k = sum(x > 0 for x in res["winters"].values()), len(res["winters"])
    down = sum(x < 0 for x in res["winters"].values())
    res["words"] = "Closer" if res["low"] > 0 and up >= k - 1 else "Farther" if res["top"] < 0 and down >= k - 1 else "Not settled"
    return res


def pick(t, n=BOOT_N):
    """(the way the rest starts from, {comparison: result}). Neither of the first two shown closer: half and half, as the middle of the two."""
    first = compare(t, NEW, BASE, TAIL, n)
    out = {f"{NEW} against {BASE}": first}
    if first["words"] != "Closer":
        return (BASE if first["words"] == "Farther" else OTHERS[0]), out
    best = []
    for k in OTHERS:
        out[f"{k} against {NEW}"] = r = compare(t, k, NEW, TAIL_EACH, n)
        if r["words"] == "Closer":
            best.append((r["gain"], k))
    return (max(best)[1] if best else NEW), out


# ---------------------------------------------------------------- the range
def ends(ml, down, up):
    root = np.sqrt(np.asarray(ml) + 1)
    return np.maximum(0, np.floor(ml - down * root + 0.5)), np.floor(ml + up * root + 0.5)


def outside(ml, left, storm, down, up):
    """(share under the range, share over it), a vote a storm."""
    lo, hi = ends(ml, down, up)
    return tuple(float(d.by_storm(x.astype(float), storm).mean()) for x in (left < lo - 1e-9, left > hi + 1e-9))


def widths(ml, left, storm):
    """The smallest down and up that leave a tenth or less under and over."""
    steps = np.round(np.arange(STEP, MOST + STEP / 2, STEP), 1)
    return tuple(next((float(s) for s in steps if outside(ml, left, storm, s, s)[i] <= 0.1), MOST) for i in (0, 1))


def tried(ml, t):
    """The widths made without each winter and tried on it: (shares under, over; {winter: widths})."""
    under, over, used = np.zeros(len(ml)), np.zeros(len(ml)), {}
    for y in np.unique(t.winter):
        a = t.winter == y
        used[int(y)] = w = widths(ml[~a], t.left[~a], t.storm[~a])
        lo, hi = ends(ml[a], *w)
        under[a], over[a] = t.left[a] < lo - 1e-9, t.left[a] > hi + 1e-9
    return float(d.by_storm(under, t.storm).mean()), float(d.by_storm(over, t.storm).mean()), used


# ---------------------------------------------------------------- pages
def counts_lines(cases, fell):
    kept = reported(cases, fell)
    out = ["| | Cases | Storms |", "|---|---|---|", f"| all, by the forecasts | {len(cases)} | {d.storms(cases)} |", f"| with every report | {len(kept)} | {d.storms(kept)} |"]
    for name, key, vals in (("mountain", "site", d.SITES), ("winter", "winter", d.WINTERS), ("mornings left", "left", range(1, 6))):
        for v in vals:
            c = [x for x in kept if x[key] == v]
            out.append(f"| {name} {v} | {len(c)} | {d.storms(c)} |")
    f, o = np.array([c["fresh"] for c in kept]), np.array([sum(c["call"][c["n"]:]) for c in kept])
    return out + ["", f'Middle amount for the mornings left: the newest run {np.median(f):.1f}", the call\'s own {np.median(o):.1f}"; they differ by {np.median(abs(f - o)):.1f}" in the middle case, by 3"+ in {d.pct((abs(f - o) >= 3).mean())}.']


def invent(cases, world, rng):
    """Made-up reports, a storm's luck shared by its cases. fresh: the mornings left fall by the newest run, whatever fell before; hot: the same, but the luck so far
    lasts; call: the storm's total holds to the call, so what fell early comes off the rest; both: half of fresh, half of call;
    days: the mornings left fall as the call had them, whatever fell before."""
    out, luck = [], {}
    for c in cases:
        k = c["storm"]
        if k not in luck:
            early = rng.normal(0, 0.35)
            luck[k] = early, early if world == "hot" else rng.normal(0, 0.35)
        early, late = (np.exp(x + rng.normal(0, 0.35)) for x in luck[k])
        so_far = round(sum(c["call"][:c["n"]]) * early)
        a, b = c["fresh"], max(0.0, sum(c["call"]) - so_far)
        rest = {"fresh": a, "hot": a, "call": b, "both": (a + b) / 2, "days": sum(c["call"][c["n"]:])}[world] * late
        out.append([so_far] + [0] * (c["n"] - 1) + [round(rest)] + [0] * (c["left"] - 1))
    return out


def trial_lines(cases, fell, tries):
    kept, out = reported(cases, fell), ["| Snow really follows | " + " | ".join((NEW, *OTHERS, BASE)) + " |", "|---" * 6 + "|"]
    for world in ("fresh", "hot", "both", "call", "days"):
        rng = np.random.default_rng(SEED)
        got = collections.Counter(pick(Table(kept, invent(kept, world, rng)), 1000)[0] for _ in range(tries))
        out.append(f"| {world} | " + " | ".join(f"{100 * got[k] / tries:.0f}" for k in (NEW, *OTHERS, BASE)) + " |")
    return out


def score_lines(cases, fell):
    kept = reported(cases, fell)
    t = Table(kept, fell)
    way, res = pick(t)
    out = [f"{len(kept)} cases, {d.storms(kept)} storms. Inches for the mornings left; one vote a storm.", "", "| Way | Usual miss | Said less fell |", "|---|---|---|"]
    out += [f'| {k} | {d.by_storm(t.miss[k], t.storm).mean():.2f}" | {d.by_storm(t.said[k] - t.left, t.storm).mean():+.2f}" |' for k in t.said]
    for k, r in res.items():
        out += ["", f"**{k}: {r['words']}**" + (f" by {r['gain']:+.2f}\" ({r['low']:+.2f} to {r['top']:+.2f}); storms won {r['won']}, lost {r['lost']}" if "gain" in r else "") + ". Winters: "
                + ", ".join(f"{y}-{(y + 1) % 100:02d} {v:+.2f}" for y, v in r["winters"].items())]
    out += ["", f"**The start put forward: {way}.**", "", "## Beside, deciding nothing", "", "| Cases | Cases / storms | fell | " + " | ".join(t.said) + " |", "|---" * 8 + "|"]
    less = t.said[BASE]
    groups = [("call reached: 1\" or less of it left", less <= 1), ("more than 1\" of the call left", less > 1), ("running 1.5 times the call or more", t.got + 1 >= 1.5 * (t.so_far + 1)),
              ("running two thirds of it or less", 1.5 * (t.got + 1) <= t.so_far + 1), ("one morning left", t.mornings == 1), ("two or more left", t.mornings > 1),
              *((s, t.site == s) for s in d.SITES), (f"from {d.PATCHED}-{d.PATCHED - 1999}", t.winter >= d.PATCHED)]
    for name, at in groups:
        if at.sum() >= WINTER_CASES:
            v = lambda x: d.by_storm(x[at], t.storm[at]).mean()  # noqa: E731, B023
            out.append(f"| {name} | {at.sum()} / {len(np.unique(t.storm[at]))} | {v(t.left):.1f} | " + " | ".join(f"{v(t.said[k]):.1f} said, {v(t.miss[k]):.1f} off" for k in t.said) + " |")
    ml = np.floor(t.said[way] + 0.5)
    w, (under, over, used) = widths(ml, t.left, t.storm), tried(ml, t)
    ok = OVER_OK[0] <= over <= OVER_OK[1] and under <= UNDER_OK and MOST not in w
    out += ["", f"**The range: {'works' if ok else 'does not work'}.** Down {w[0]:g} and up {w[1]:g} times the root of (most likely + 1), rounded. Made without each winter and tried on it: {d.pct(under)} under, {d.pct(over)} over. Widths by winter left out: {used}.", "",
            "| Most likely | " + " | ".join(str(i) for i in (0, 1, 2, 3, 4, 6, 8, 10, 14)) + " |", "|---" * 10 + "|", "| Range | " + " | ".join("{:g}–{:g}".format(*ends(i, *w)) for i in (0, 1, 2, 3, 4, 6, 8, 10, 14)) + " |"]
    for name, at in (("most likely 0 to 2", ml <= 2), ("3 to 5", (ml > 2) & (ml < 6)), ("6 and up", ml >= 6), ("one morning left", t.mornings == 1), ("two or more", t.mornings > 1), *((s, t.site == s) for s in d.SITES)):
        if at.sum() >= WINTER_CASES:
            u, o = outside(ml[at], t.left[at], t.storm[at], *w)
            out.append(f"- {name}: {at.sum()} cases, {d.pct(u)} under, {d.pct(o)} over")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("counts", "trial", "score"))
    ap.add_argument("asnow", type=pathlib.Path)
    ap.add_argument("collins", type=pathlib.Path)
    ap.add_argument("reports", type=pathlib.Path, nargs=2)
    ap.add_argument("--reviewed", action="store_true")
    ap.add_argument("--tries", type=int, default=200)
    a = ap.parse_args(argv)
    if a.mode == "score" and not a.reviewed:
        sys.exit("refused: `score` sets forecasts beside reports. The rules and the code are reviewed first; then add --reviewed")
    cases = build(d.load_forecasts(a.asnow))
    fell = d.load_fallen(a.collins, a.reports, a.mode == "score")
    print("\n".join(counts_lines(cases, fell) if a.mode == "counts" else trial_lines(cases, fell, a.tries) if a.mode == "trial" else score_lines(cases, fell)))


if __name__ == "__main__":
    main()
