#!/usr/bin/env python3
"""The two Alta flow claims left from the list: A2 (does NBM's shortfall in northwest flow grow the longer it lasts?) and A4 (is NBM about right
in south-southwest flow?). Design, outcomes and limits: research/PLAN.md section 14 (fixed before any result). Standard library only.

Usage:
    flow_claims_alta2.py counts <data_dir>                          days and storms per cell; never a snow amount, ratio or error
    flow_claims_alta2.py score  <data_dir> <out_dir> --reviewed     writes alta-2.md

<data_dir> is a checkout of research-data: blend/asnow, backtest/l0_700, backtest/obs. All of it public; no private file is read.
Rows, report hours, NBM's call, storms, size bands and winters are section 12's, from flow_claims.py. Added here:
  NW hours  hours of the report's 24 with the archived 700 hPa wind from 280 up to but not including 340 deg.
  A2 days   24 h mean wind in NW too. LONG: 18+ NW hours. SHORT, what they are held to: 6 to 17. Each long day is held to short days
            of its own temperature class (24 h mean -10 C or colder, or warmer) and size band. So neither cold nor direction,
            which section 12 already tested, can make the claim look true.
  A4 days   24 h mean wind from 190 up to but not including 225 deg, held to NBM's own number.
"""
import argparse
import math
import pathlib
import random
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_fetch as bf  # noqa: E402
import backtest_score as bs  # noqa: E402
import flow_claims as fc  # noqa: E402
import formula_fit as ff  # noqa: E402

SITE = "CLN"
NW = fc.CLAIMS["A1"]["dir"]
LONG_H, SHORT_H = 18, 6              # NW hours: LONG_H and up; SHORT_H up to LONG_H
A4_DIR, A3_DIR = (190, 225), fc.CLAIMS["A3"]["dir"]
RIGHT = (0.80, 1.25)                 # A4 "about right": the whole range inside
OFF = (0.90, 1.10)                   # A4 "off": the whole range past one of these (section 12's edge)
WINTER = (0.67, 1.50)                # A4: a winter that counts outside this blocks "about right"
TAIL = 0.05                          # A4: each end of its range
A2_TEXT = {
    "too thin": "too thin to say: counts only.",
    "fail": "no: the range leaves no room for a 10% bigger miss on long northwest days.",
    "pass": "yes: NBM fell short by more on long northwest days than on shorter ones in the same temperature class. A proposal to Aybars; no file changes by itself.",
    "relative only": "long days do differ from shorter ones, but NBM's own number there is not low by 10%: no reason to go above it.",
    "not shown": "not shown: a modest effect is still possible. No change.",
}
A4_TEXT = {
    "too thin": "too thin to say: counts only.",
    "too high": "the claim is wrong: NBM called too much in this flow, by 10% or more.",
    "too low": "the claim is wrong: NBM called too little in this flow, by 10% or more.",
    "about right": "yes, to within about a quarter: this flow by itself is no reason to go above or below NBM.",
    "not settled": "not settled: neither right to within a quarter nor off by 10% can be shown. No change.",
}


# ---------------------------------------------------------------- rows and cells
def nw_hours(l0, hours):
    """Hours with the wind in NW, or None when any of the 24 is missing."""
    v = [l0.get(h) for h in hours]
    return None if any(x is None or None in x for x in v) else sum(fc.in_dir(x[2], NW) for x in v)


def load(rd, amounts):
    """Alta's rows with NBM at 1"+. amounts=False replaces every report by True: a count can never see an amount."""
    asnow = ff.load_asnow(rd, [bs.season_label(y)[:7] for y in fc.SEASONS])
    if not asnow:
        raise SystemExit(f"refused: blend/asnow is missing under {rd}")
    l0, alta = bs.load_l0(rd / "backtest", SITE), bs.load_alta(rd / "backtest")

    def n_of(m):
        v = ff.n_value(asnow, SITE, m - fc.D1, 1, fc.CLOCK[SITE])[0]
        return v["n_in"] if v and v["n_exact"] else None

    rows = [{"site": SITE, "day": d, "season": y, "n": n_of(d)} for y in fc.SEASONS for d in fc.mornings(y)]
    rows = [r for r in rows if r["n"] is not None]
    fc.assign_storms(rows)
    rows = [r for r in rows if r["storm"]]
    for r in rows:
        hours = fc.report_hours(SITE, r["day"])
        v = alta.get(r["day"] - fc.D1, (None,))[0]
        r.update(wind=bs.summarize_700(l0, hours), nw=nw_hours(l0, hours), R=v if amounts or v is None else True)
    return rows


def cold(r):
    return r["wind"]["t"] <= fc.COLD_C


def usable(rows, seasons, cut=fc.CUT_IN):
    return [r for r in rows if r["season"] in seasons and r["n"] >= cut and r["R"] is not None and r["wind"]]


def a2_split(rows, seasons, cut=fc.CUT_IN):
    """(long days, short days), both with the 24 h mean wind in NW."""
    use = [r for r in in_flow(rows, seasons, NW, cut) if r["nw"] is not None]
    return [r for r in use if r["nw"] >= LONG_H], [r for r in use if SHORT_H <= r["nw"] < LONG_H]


def in_flow(rows, seasons, lohi, cut=fc.CUT_IN):
    return [r for r in usable(rows, seasons, cut) if fc.in_dir(r["wind"]["wd"], lohi)]


# ---------------------------------------------------------------- A2: long against short
class Rates:
    """Inches that fell per inch NBM called on short days, by temperature class and size band (thin bands joined as in section 12)."""

    def __init__(self, short):
        self.groups = {c: fc.band_groups([r for r in short if cold(r) == c]) for c in (True, False)}
        self.cells = [(c, i) for c in (True, False) for i in range(len(self.groups[c]))]
        tot = [[0.0, 0.0] for _ in self.cells]
        for r in short:
            t = tot[self.at(r)]
            t[0] += r["R"]
            t[1] += r["n"]
        self.k = fc._rates(tot)

    def at(self, r):
        return self.cells.index((cold(r), fc.group_of(r["n"], self.groups[cold(r)])))

    def index(self, rs):
        """What fell on rs / what short days' rates say should have, or None."""
        e = math.fsum(r["n"] * self.k[self.at(r)] for r in rs)
        return math.fsum(r["R"] for r in rs) / e if e else None


def a2_boot(long, short, rt, n, seed=fc.SEED):
    """Sorted index values over redraws of whole storms; the bands stay as the real days set them."""
    g, units = len(rt.cells), {}
    for side, rs in ((0, long), (1, short)):
        for r in rs:
            u, i = units.setdefault(r["storm"], [0.0] * (1 + 3 * g)), 1 + 3 * rt.at(r)
            if side == 0:
                u[0] += r["R"]
                u[i] += r["n"]
            else:
                u[i + 1] += r["R"]
                u[i + 2] += r["n"]
    ks, rng, out = sorted(units), random.Random(seed), []
    for _ in range(n):
        t = [sum(col) for col in zip(*(units[rng.choice(ks)] for _ in ks))]
        k = fc._rates([[t[2 + 3 * i], t[3 + 3 * i]] for i in range(g)])
        if None in k:
            continue
        e = sum(t[1 + 3 * i] * k[i] for i in range(g))
        if e > 0:
            out.append(t[0] / e)
    return sorted(out)


def a2_counts_seasons(rows, seasons):
    """Winters that count: 5+ long storms and 5+ short storms."""
    out = []
    for y in seasons:
        a, b = a2_split(rows, (y,))
        if min(fc.n_storms(a), fc.n_storms(b)) >= fc.SEASON_STORMS:
            out.append(y)
    return out


def a2_thin(rows):
    a, b = a2_split(rows, fc.MAIN)
    out = [f"{n} storms with {what} days, needs {fc.MIN_STORMS}" for n, what in ((fc.n_storms(a), "long"), (fc.n_storms(b), "short"))
           if n < fc.MIN_STORMS]
    k = a2_counts_seasons(rows, fc.MAIN)
    if len(k) < fc.MIN_COUNTING:
        out.append(f"{len(k)} winters count, needs {fc.MIN_COUNTING}")
    less = fc.n_storms(a2_split(rows, fc.LESS_USED)[0])
    if less < fc.SEASON_STORMS:
        out.append(f"{less} long storms in the less-used winters, needs {fc.SEASON_STORMS}")
    return out


def a2_winter(rows, rt, seasons):
    """Long against short in some winters only: their long days' index over their short days' index, both at the test's rates,
    so a winter when NBM ran low on everything does not count for the claim."""
    a, b = a2_split(rows, seasons)
    x, y = rt.index(a), rt.index(b)
    return x / y if x is not None and y else None


def a2_votes(long, short, rt):
    """(votes for "more than the median short day of its class and band", storms voting); one vote a storm, shared among its days."""
    line = [statistics.median(r["R"] / r["n"] for r in short if rt.at(r) == i) for i in range(len(rt.cells))]
    by = {}
    for r in long:
        d = r["R"] / r["n"] - line[rt.at(r)]
        if abs(d) > 1e-9:
            by.setdefault(r["storm"], []).append(d > 0)
    return math.fsum(sum(v) / len(v) for v in by.values()), len(by)


def raw(rs):
    return math.fsum(r["R"] for r in rs) / math.fsum(r["n"] for r in rs)


def evaluate_a2(rows, n=fc.BOOT_N):
    a, b = a2_split(rows, fc.MAIN)
    res = {"long": a, "short": b, "thin": a2_thin(rows)}
    if res["thin"]:
        return dict(res, outcome="too thin")
    rt = Rates(b)
    boot = a2_boot(a, b, rt, n)
    near, far = fc.quantile(boot, fc.TAIL_PASS), fc.quantile(boot, 1 - fc.TAIL_FAIL)
    k, m = a2_votes(a, b, rt)
    a3, b3 = a2_split(rows, fc.MAIN, fc.CUT2_IN)
    big = Rates(b3).index(a3) if min(fc.n_storms(a3), fc.n_storms(b3)) >= fc.CUT2_STORMS else None
    winters = {y: a2_winter(rows, rt, (y,)) for y in a2_counts_seasons(rows, fc.MAIN)}
    less = a2_winter(rows, rt, fc.LESS_USED)
    checks = {"range": near > 1, "storms": 2 * k > m, "winters": all(v > 1 for v in winters.values()), "less-used winters": less > 1,
              '3"+ calls': big is None or big > 1}
    r = raw(a)
    out = ("fail" if far < fc.EFFECT[1] else "not shown" if not all(checks.values()) else "pass" if r >= fc.EFFECT[1] else "relative only")
    return dict(res, outcome=out, index=rt.index(a), near=near, far=far, votes=(k, m), winters=winters, less=less, big=big, checks=checks,
                raw=r, raw_short=raw(b), rates=rt)


# ---------------------------------------------------------------- A4: NBM's own number in south-southwest flow
def ratio_boot(rs, n, versus=(), seed=fc.SEED):
    """Sorted redraws of whole storms of raw(rs), or of raw(rs) / raw(versus)."""
    units = {}
    for i, side in enumerate((rs, versus)):
        for r in side:
            u = units.setdefault(r["storm"], [0.0] * 4)
            u[2 * i] += r["R"]
            u[2 * i + 1] += r["n"]
    ks, rng, out = sorted(units), random.Random(seed), []
    for _ in range(n):
        t = [sum(col) for col in zip(*(units[rng.choice(ks)] for _ in ks))]
        if not versus and t[1]:
            out.append(t[0] / t[1])
        elif versus and t[1] and t[2]:
            out.append((t[0] / t[1]) / (t[2] / t[3]))
    return sorted(out)


def a4_winters(rows):
    return {y: raw(rs) for y in fc.MAIN for rs in [in_flow(rows, (y,), A4_DIR)] if fc.n_storms(rs) >= fc.SEASON_STORMS}


def a4_thin(rows):
    s = fc.n_storms(in_flow(rows, fc.MAIN, A4_DIR))
    k = sum(fc.n_storms(in_flow(rows, (y,), A4_DIR)) >= fc.SEASON_STORMS for y in fc.MAIN)
    return ([f"{s} storms, needs {fc.MIN_STORMS}"] if s < fc.MIN_STORMS else []) + (
        [f"{k} winters count, needs {fc.MIN_COUNTING}"] if k < fc.MIN_COUNTING else [])


def inside(x, lohi):
    return lohi[0] <= x <= lohi[1]


def evaluate_a4(rows, n=fc.BOOT_N):
    c, a3 = in_flow(rows, fc.MAIN, A4_DIR), in_flow(rows, fc.MAIN, A3_DIR)
    res = {"days": c, "a3": a3, "thin": a4_thin(rows)}
    if res["thin"]:
        return dict(res, outcome="too thin")
    b = ratio_boot(c, n)
    lo, hi = fc.quantile(b, TAIL), fc.quantile(b, 1 - TAIL)
    c3 = in_flow(rows, fc.MAIN, A4_DIR, fc.CUT2_IN)
    big = raw(c3) if fc.n_storms(c3) >= fc.CUT2_STORMS else None
    winters = a4_winters(rows)
    checks = {"range": inside(lo, RIGHT) and inside(hi, RIGHT), '3"+ calls': big is None or inside(big, RIGHT),
              "winters": all(inside(v, WINTER) for v in winters.values())}
    out = ("too high" if hi <= OFF[0] else "too low" if lo >= OFF[1] else "about right" if all(checks.values()) else "not settled")
    v = ratio_boot(c, n, a3)
    return dict(res, outcome=out, raw=raw(c), lo=lo, hi=hi, big=big, winters=winters, checks=checks, raw_a3=raw(a3),
                versus=(raw(c) / raw(a3), fc.quantile(v, 0.025), fc.quantile(v, 0.975)))


# ---------------------------------------------------------------- pages
def ds(rs):
    return f"{len(rs)} / {fc.n_storms(rs)}"


def counts_lines(rows):
    out = ["# Alta flow claims A2 and A4: counts only", "", "Report mornings / storms. No snow amount, ratio or error is read or printed.", ""]
    for cut in (fc.CUT_IN, fc.CUT2_IN):
        out += [f'## NBM says {cut:g}"+', "", "| cell | " + " | ".join(bs.season_label(y)[:7] for y in fc.SEASONS) + " | test |",
                "|---|" + "---|" * (len(fc.SEASONS) + 1)]
        for name, pick in (
                ("A2 long, 18+ h", lambda s: a2_split(rows, s, cut)[0]),
                ("A2 long, -10 C or colder", lambda s: [r for r in a2_split(rows, s, cut)[0] if cold(r)]),
                ("A2 short, 6 to 17 h", lambda s: a2_split(rows, s, cut)[1]),
                ("A2 short, -10 C or colder", lambda s: [r for r in a2_split(rows, s, cut)[1] if cold(r)]),
                ("A4, 190 to 225 deg", lambda s: in_flow(rows, s, A4_DIR, cut)),
                ("A3's days, 235 to 260 deg", lambda s: in_flow(rows, s, A3_DIR, cut))):
            out.append(f"| {name} | " + " | ".join(ds(pick((y,))) for y in fc.SEASONS) + f" | {ds(pick(fc.MAIN))} |")
        out.append("")
    a, b = a2_split(rows, fc.MAIN)
    a1 = [r for r in usable(rows, fc.MAIN) if fc.cell("A1", r["wind"]) == "claim"]
    keys = {r["day"] for r in a}
    out += [f"- A1's {len(a1)} days: {sum(r['day'] in keys for r in a1)} are long; {sum(r in b for r in a1)} are short."]
    for c, name in ((True, "-10 C or colder"), (False, "warmer")):
        t = [statistics.mean(r["wind"]["t"] for r in x if cold(r) == c) for x in (a, b)]
        out.append(f"- Mean 700 mb temperature, {name}: long {t[0]:.1f} C, short {t[1]:.1f} C.")
    return out + [f"- A2: {'; '.join(a2_thin(rows)) or 'enough storms: scored'}.", f"- A4: {'; '.join(a4_thin(rows)) or 'enough storms: scored'}."]


def score_lines(rows, n=fc.BOOT_N):
    a, b = evaluate_a2(rows, n), evaluate_a4(rows, n)
    yn = lambda ch: ", ".join(f"{k} {'yes' if v else 'no'}" for k, v in ch.items())   # noqa: E731
    by = lambda w: ", ".join(f"{bs.season_label(y)[:7]} {v:.2f}" for y, v in w.items())   # noqa: E731
    big = lambda x: "too few storms, blocks nothing" if x is None else f"{x:.2f}"   # noqa: E731
    out = ["# Alta flow claims A2 and A4: result", "", "Definitions: `research/PLAN.md` section 14. Alta (Collins), 2022-23 to 2025-26.", "",
           f"## A2: {a['outcome']}", "", f"- **Reading:** {A2_TEXT[a['outcome']]}",
           f"- Days / storms: long {ds(a['long'])}, short {ds(a['short'])}."]
    if a["thin"]:
        out.append(f"- Thin: {'; '.join(a['thin'])}.")
    else:
        rt = a["rates"]
        out += [f"- Index {a['index']:.2f}; pass limit {a['near']:.2f} (has to be above 1.00); far end {a['far']:.2f} (short of 1.10 is a fail).",
                f"- Inches that fell per inch NBM called: long {a['raw']:.2f}, short {a['raw_short']:.2f}.",
                f"- Storm votes above the median short day: {a['votes'][0]:.1f} of {a['votes'][1]}.",
                f"- By winter: {by(a['winters'])}; less-used winters {a['less']:.2f}. At 3\"+: {big(a['big'])}.",
                f"- Checks: {yn(a['checks'])}.", "",
                "Beside it, describing only (index at the short days' rates):", "",
                "| days | days / storms | index | fell per inch called |", "|---|---|---|---|"]
        use = a["long"] + a["short"]
        for name, rs in (("6 to 11 h", [r for r in use if 6 <= r["nw"] < 12]), ("12 to 17 h", [r for r in use if 12 <= r["nw"] < 18]),
                         ("18+ h", a["long"]), ("18+ h, -10 C or colder", [r for r in a["long"] if cold(r)]),
                         ("18+ h, warmer", [r for r in a["long"] if not cold(r)])):
            out.append(f"| {name} | {ds(rs)} | {rt.index(rs):.2f} | {raw(rs):.2f} |")
        out += ["", "| short days: class, NBM call | days / storms | fell per inch called |", "|---|---|---|"]
        for i, (c, g) in enumerate(rt.cells):
            lo, hi = rt.groups[c][g]
            out.append(f"| {'-10 C or colder' if c else 'warmer'}, {lo:g}\"{'+' if hi == math.inf else f' to {hi:g}' + chr(34)} | "
                       f"{ds([r for r in a['short'] if rt.at(r) == i])} | {rt.k[i]:.2f} |")
    out += ["", f"## A4: {b['outcome']}", "", f"- **Reading:** {A4_TEXT[b['outcome']]}", f"- Days / storms: {ds(b['days'])}."]
    if b["thin"]:
        return out + [f"- Thin: {'; '.join(b['thin'])}."]
    v = b["versus"]
    return out + [f"- Inches that fell per inch NBM called: {b['raw']:.2f}, range {b['lo']:.2f} to {b['hi']:.2f}.",
                  f"- By winter: {by(b['winters'])}. At 3\"+: {big(b['big'])}.", f"- Checks: {yn(b['checks'])}.",
                  f"- \"Unlike A3\": A3's days {b['raw_a3']:.2f} ({ds(b['a3'])}); A4 over A3 {v[0]:.2f}, 95% range {v[1]:.2f} to {v[2]:.2f}: "
                  f"{'different' if not inside(1.0, v[1:]) else 'not shown to differ'}."]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Alta flow claims A2 and A4 (research/PLAN.md section 14)")
    ap.add_argument("mode", choices=("counts", "score"))
    ap.add_argument("data_dir", type=pathlib.Path)
    ap.add_argument("out_dir", type=pathlib.Path, nargs="?")
    ap.add_argument("--reviewed", action="store_true")
    a = ap.parse_args(argv)
    if a.mode == "score" and not a.reviewed:
        raise SystemExit("refused: score needs --reviewed, passed only after the design and this code are reviewed")
    if a.mode == "score" and a.out_dir is None:
        raise SystemExit("refused: score needs an output folder")
    for y in fc.SEASONS:
        full, want = bf.l0_hours(a.data_dir / "backtest" / "l0_700" / f"{SITE}_{y}.csv", y)
        if full < bf.L0_MIN_SHARE * want:
            raise SystemExit(f"refused: 700 mb wind missing or short: {SITE}_{y}.csv ({full} of {want} hours)")
    rows = load(a.data_dir, amounts=a.mode == "score")
    text = "\n".join(score_lines(rows) if a.mode == "score" else counts_lines(rows)) + "\n"
    if a.mode == "score":
        a.out_dir.mkdir(parents=True, exist_ok=True)
        (a.out_dir / "alta-2.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
