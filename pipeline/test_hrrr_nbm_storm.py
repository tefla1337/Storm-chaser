#!/usr/bin/env python3
"""Checks for hrrr_score.py's section "Short range against NBM, storm nights" (research/PLAN.md section 10, "Storm nights"):
the plan's own list ("Built in") first, then the section's other rules and the CLI. Synthetic inputs only. No network, no
pytest. Run: python3 pipeline/test_hrrr_nbm_storm.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import itertools
import json
import pathlib
import re
import statistics
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blend_archive_fetch as baf  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402

D, DAY = dt.date, dt.timedelta(days=1)
FIXTURE = HERE / "fixtures" / "hrrr" / "points-2020-21-resorts.csv"
IN = 1 / 39.3701                          # an inch in metres
HN, XN, XH = hs.NBM_PAIRS
ALLN, C3, C6 = (c[0] for c in hs.STORM_CUTS)
STAKE, CU = "Alta-Collins (stake) snow", "Copper Mountain"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def near(a, b):
    return a is not None and abs(a - b) < 1e-9


def ser(name=CU, obs=None):
    if name == STAKE:
        point, site, region, kind = hs.STAKE[0], "CLN", "Utah", "collins"
    else:
        (point, site, _, region), kind = hs.RESORTS[name], "resort"
    return {"name": name, "kind": kind, "site": site, "region": region, "point": point, "var": "asnow",
            "cells": {"scored": (0, -1), "nearest": (0, 0)}, "obs": obs or {}, "why": {}, "corrections": {},
            "step": 1.0, "stated_clock": name in hs.NBM_READ}


# ================================================================ the plan's list, on records built from raw values
RUNS = lambda m: [(c, d) for d in (m - 2 * DAY, m - DAY, m) for c in ("00", "12", "18")]  # noqa: E731
SCALE = {k: 0.001 * 3 ** i for i, k in enumerate(itertools.product((2, 1, 0), ("00", "12", "18")))}   # its own size for every run


def built(name, m, hrrr=None, nbm=None, drop_h=(), drop_n=(), obs=5.0, near_x=2.0):
    """storm_build's two records (rule's cell, nearest) for the report ending on m. Hour h of a run is worth scale * h (HRRR in mm, twice that at
    the nearest cell; NBM in inches) unless hrrr / nbm give {(cycle, days before m): inches in every hour}. drop_*: (cycle, days before, lead)."""
    day = m - DAY if name == STAKE else m                 # Collins row S ends on S+1
    s, T, vals = ser(name, {day: obs}), {}, {}
    for c, d in RUNS(m):
        k = ((m - d).days, c)
        for cell, f in (((0, -1), 1.0), ((0, 0), near_x)):
            tot = 0.0
            for h in range(1, 37):
                tot += f * (SCALE[k] * h if hrrr is None else 25.4 * hrrr(c, k[0], h))
                if (c, k[0], h) not in drop_h:
                    T[f"{d:%Y%m%d}{c}", hs.pkey(s["point"], cell), h] = {"apcp": "0", "asnow": repr(tot)}
        vals[c, d] = {(p, h): v * IN for h in range(1, 25) if (c, k[0], h) not in drop_n
                      for p, v in ((s["point"], SCALE[k] * h if nbm is None else nbm(c, k[0], h)), (s["site"], 900.0))}
    store = {"vals": vals, "named": {}, "grid": {}, "asked": {}, "points": {s["point"]}}
    base = hs.same_build([s], hs.build_records([s], T, [day]), T, {}, store)
    return {r["cell"]: r for r in hs.storm_build(base, [s], T, store)["recs"]}


tri = lambda a, b: sum(range(a, b + 1))  # noqa: E731
jan, apr = D(2024, 1, 15), D(2024, 4, 10)
# 1. D's four pieces: the run, the hours and the point, at each cell and each report end.
for name, m, e, what in ((CU, jan, 12, "standard time"), (CU, apr, 11, "daylight time"), (STAKE, jan, 11, "Collins in January")):
    r = built(name, m)
    dh = (SCALE[1, "12"] * tri(1, 6) + SCALE[1, "00"] * tri(19, 24)) / 25.4
    dn = SCALE[1, "12"] * tri(1, 6) + SCALE[1, "18"] * tri(1, 6)
    check(near(r["scored"]["D"]["DH"], dh) and near(r["nearest"]["D"]["DH"], 2 * dh),
          f"{what}: D_H = the 12z run of d f00 to f06 plus the 00z run of d f18 to f24, at the cell being scored")
    check(near(r["scored"]["D"]["DN"], dn) and near(r["nearest"]["D"]["DN"], dn),
          f"{what}: D_N = the 12z and 18z runs of d, f01 to f06 each, at N′'s resort point (never the site's)")
    check(near(r["scored"]["H"]["W3"], SCALE[0, "00"] * tri(1, e) / 25.4) and near(r["scored"]["N"]["W3"], SCALE[0, "00"] * tri(1, e)),
          f"{what}: O_H and O_N are the rerun's W3 members, the 00z run of d+1 to f{e}")

# 2. The same D enters all three members; X* holds the average overnight number.
wet = lambda c, k, h: 0.3  # noqa: E731
r = built(CU, jan, wet, lambda c, k, h: 0.5)
row = hs.storm_rows([r["scored"]], "storm", {CU}, "scored")[0]
check(near(row["D"], (3.6 + 6.0) / 2) and all(near(row[t] - row[o], row["D"]) for t, o in (("H", "OH"), ("N", "ON"), ("X", "OX")))
      and near(row["OH"], 3.6) and near(row["ON"], 6.0) and near(row["OX"], 4.8), "the same D, the mean of D_H and D_N, is in all three members")

# 3. A missing piece drops the row, by name; hours outside the pieces do not.
for kw, why in ((dict(drop_h=[("12", 1, 6)]), "HRRR's 12z run: missing run total"), (dict(drop_h=[("00", 1, 24)]), "HRRR's 00z run: missing run total"),
                (dict(drop_n=[("12", 1, 6)]), "NBM's 12z run: a 1 h period is missing"), (dict(drop_n=[("18", 1, 1)]), "NBM's 18z run: a 1 h period is missing")):
    x = built(CU, jan, wet, wet, **kw)["scored"]
    check(x["D"] is None and x["why_D"] == f"no D: {why}" and not any(hs.storm_rows([x], v[0], {CU}, "scored") for v in hs.STORM_VIEWS), f"no row, {why}")
x = built(CU, jan, wet, wet, drop_n=[("12", 1, 7), ("18", 1, 7)], drop_h=[("18", 1, 6)])["scored"]
check(hs.storm_out(x, "storm") is None, "a missing hour outside the pieces costs nothing")
check(hs.storm_out(built(CU, jan, wet, wet, drop_n=[("00", 0, 5)])["scored"], "storm").startswith("no N′:")
      and hs.storm_out(built(CU, jan, wet, wet, drop_h=[("00", 0, 12)])["scored"], "storm").startswith("no H:"), "a missing overnight number drops the row too")


# 4. Every morning is storm, quiet or unknown, exactly one, by the rerun's flag: any one HRRR total at 0.5", never their sum, never NBM's.
def hours(**k):
    """HRRR inches by span: morn = 00z of d f13 to f18, noon = 12z of d f01 to f06, eve = 00z of d f19 to f24."""
    at = {("00", 1): lambda h: "morn" if 12 < h <= 18 else "eve" if 18 < h <= 24 else "", ("12", 1): lambda h: "noon" if h <= 6 else ""}
    return lambda c, d, h: k.get(at.get((c, d), lambda h: "")(h), 0.0) / 6


kind = {}
for lab, kw in (("morn", dict(hrrr=hours(morn=0.5))), ("noon", dict(hrrr=hours(noon=0.5))), ("eve", dict(hrrr=hours(eve=0.5))),
                ("sum", dict(hrrr=hours(morn=0.4, noon=0.4, eve=0.4))), ("nbm", dict(hrrr=hours(), nbm=wet)),
                ("gap", dict(hrrr=hours(), drop_h=[("00", 1, 12)])), ("gap, eve wet", dict(hrrr=hours(eve=2.0), drop_h=[("00", 1, 12)]))):
    b = built(CU, jan, near_x=1.0, **dict(dict(nbm=lambda c, d, h: 0.0), **kw))["scored"]
    kind[lab] = b["night"]
    in3 = [v for v in ("storm", "quiet", "unknown") if b["night"] == v]
    check(len(in3) == 1 and (hs.storm_out(b, "storm") is None) == (b["night"] == "storm") and (hs.nbm_out(b, hs.SAME_VIEWS[-1]) is None) == (b["night"] == "quiet")
          and (hs.storm_out(b, "all") is None) == (b["night"] != "unknown"), f"{lab}: {b['night']}, in exactly one of the three; all nights = storm + quiet")
check(kind == {"morn": "storm", "noon": "storm", "eve": "storm", "sum": "quiet", "nbm": "quiet", "gap": "unknown", "gap, eve wet": "storm"},
      "each of HRRR's three totals makes a storm night alone; three under 0.5\" do not add up to one, and NBM's snow makes none")
b = built(CU, jan, hours(noon=0.4), lambda c, d, h: 0.2 if (c, d) == ("18", 1) else 0.0, near_x=9.0)
check(b["scored"]["night"] == b["nearest"]["night"] == "quiet" and b["scored"]["aft"] is True and hs.storm_out(b["scored"], "afternoon") is None,
      "decided at the rule's cell for both; a quiet day can hold afternoon snow, from NBM's part")
half = lambda e, n: built(CU, jan, hours(eve=e, noon=9.0), lambda c, d, h: n / 6 if (c, d) == ("18", 1) else 9.0 if (c, d) == ("12", 1) else 0.0, near_x=1.0)["scored"]["aft"]  # noqa: E731
check(half(0.6, 0.4) is True and half(0.6, 0.3) is False, "afternoon snow reads the 18Z to 00Z part of D only: the mean of the two at 0.5\"")


# ---------------------------------------------------------------- made records for the reading rules
def nrec(name, day, oh, on, left, dh=5.0, dn=5.0, night="storm", oh_near=None):
    """One morning at both cells; the report is the mean daytime estimate plus `left`."""
    out, no = [], dict.fromkeys(hs.NBM_H)
    for cell in ("scored", "nearest"):
        out.append({"series": name, "kind": "resort", "cell": cell, "day": day, "season": hs.bs.season_of(day), "end_h": 12,
                    "obs": left + (dh + dn) / 2, "why_obs": None, "H": dict(no, W3=oh if cell == "scored" or oh_near is None else oh_near),
                    "N": dict(no, W3=on), "why_H": dict(no), "why_N": dict(no), "D": {"DH": dh, "DN": dn}, "why_D": None, "night": night, "aft": True,
                    "quiet": {"quiet day": {"storm": False, "quiet": True, "unknown": None}[night]}, "step": None})
    return out


def storms(name, wins, oh=4.0, on=8.0, left=5.0, **k):
    """wins {season: (nights as given, nights with the two overnight numbers swapped)}: one-day storms two days apart."""
    return [x for y, (a, b) in wins.items() for i in range(a + b)
            for x in nrec(name, D(y, 12, 1) + 2 * i * DAY, *((oh, on) if i < a else (on, oh)), left, **k)]


day_lines = lambda c: [hs.page(x, full=True) for x in hs.storm_day_lines(c)]  # noqa: E731  (the private copy)
member_lines = lambda *a: [hs.page(x, full=True) for x in hs.same_member_lines(*a)]  # noqa: E731
ALL = [ser(n) for n in hs.NBM_READ + hs.SAME_DESC]
GROUPS = hs.same_groups(ALL)
nd = lambda recs: {"recs": recs, "groups": GROUPS, "km": [], "calendar": []}  # noqa: E731
ev = lambda recs: hs.storm_evaluate(nd(recs))  # noqa: E731
four, nine = {y: (10, 0) for y in hs.NBM_SEASONS}, {y: (0, 10) for y in hs.NBM_SEASONS}


def pool(wins, **k):
    return [x for n in hs.NBM_POOL for x in storms(n, wins, **k)]


def text(recs):
    return "\n".join(hs.storm_outcome_lines(ev(recs), hs.storm_power(nd(recs))))


# 5. The cut reads the overnight number, not the total; blocks keep every storm night and a quiet day ends a run.
rows = hs.storm_rows(nrec(CU, jan, 2.9, 1.0, 1.0, dh=9.0, dn=9.0) + nrec(CU, jan + DAY, 1.0, 3.0, 1.0), "storm", {CU}, "scored")
check([len(hs.storm_cut(rows, c)) for _, c in hs.STORM_CUTS] == [2, 1, 0] and max(rows[0]["H"], rows[0]["N"]) > 11,
      "a night with 11.9\" in all but 2.9\" overnight is outside the 3\"+ cut")
trio = [nrec(CU, jan + i * DAY, 4.0, 8.0, 5.0, night="quiet" if i == 1 else "storm") for i in range(3)]
rows = hs.storm_rows(sum(trio, []), "storm", {CU}, "scored")
check(len(rows) == 2 and len(set(hs.storm_blocks(rows).values())) == 2, "a quiet day between two storm nights ends the run")
dry = hs.storm_rows(nrec(CU, jan, 0.1, 0.1, 0.0, dh=0.1, dn=0.1) + nrec(CU, jan + DAY, 0.6, 0.1, 0.0, dh=0.5, dn=0.5), "storm", {CU}, "scored")
check(len(set(hs.storm_blocks(dry).values())) == 2, "a date is wet on the totals (D plus the overnight number)")
rep = [dict(dry[0], obs=2.0), dry[1]]
check(len(set(hs.storm_blocks(rep).values())) == 1, "or on the report")

# 6. The D guard: a pass that flips under D_H or D_N is refused and says so.
keep, = [ev(pool(four))[hs.STORM_PRIMARY]]
check(keep["win"] == {HN: "H", XN: "X"} and not keep["refused"], "H∗ and X∗ pass and keep it under both daytime estimates")
for dh, dn, lost in ((2.0, 8.0, "D_H alone"), (8.0, 2.0, "D_N alone")):
    recs = pool(four, dh=dh, dn=dn)       # with the estimate at 2" the report leaves 8", N's number
    c = ev(recs)[hs.STORM_PRIMARY]
    t = text(recs)
    check(c["tests"][HN][0]["win"] == "H" and c["win"] == {HN: None, XN: None} and c["refused"] == {HN: ("H", [lost]), XN: ("X", [lost])}
          and not hs.nbm_passes({hs.STORM_PRIMARY: c}) and "Outcome 5" in t and t.count("no pass (refused by the D guard)") == 2
          and f"with {lost}: **refused by the D guard" in t, f"a pass that flips under {lost} is refused, counts as no pass and is listed")
one = storms("Jackson Hole", four, oh_near=4.5)
for i, x in enumerate(one):                # one cell only: D_N alone turns the nearest cell's votes
    if x["cell"] == "nearest":
        x["D"], x["obs"] = {"DH": 8.0, "DN": 2.0}, 10.0
check(ev(one)["storm", "Jackson Hole", C3]["refused"][HN] == ("H", ["D_N alone"]), "the guard needs both cells")

# 7. The bias label reads report - D against the overnight means.
lab = lambda recs, p: ev(recs)["storm", "Jackson Hole", C3]["labels"].get(p)  # noqa: E731
check(lab(storms("Jackson Hole", four, left=3.0), HN) == [hs.SECOND_LOOK] + [f"bias: says less ({c}, read as possibly D's bias)" for c in ("rule's cell", "nearest cell")],
      "H∗ with less overnight and the mean of report − D under both: says less, though the report itself is above both")
check(lab(storms("Jackson Hole", nine, left=3.0), HN) == [hs.SECOND_LOOK, "bias: says less (rule's cell)", "bias: says less (nearest cell)"],
      "N∗ on the same terms carries the label without D's lean")
check(lab(storms("Jackson Hole", nine, left=9.0), HN)[1:] == ["bias: says more (rule's cell)", "bias: says more (nearest cell)"]
      and lab(storms("Jackson Hole", four), HN) == [hs.SECOND_LOOK], "says more; and none where report − D lies between the two")

# 8. Step 0 prints nothing built from a report and never calls the closeness code.
saved = hs.closer, hs.stats_on, hs.compare, hs.nbm_test, hs.nbm_bias


def boom(*a, **k):
    raise AssertionError("closeness computed in step 0")


@contextlib.contextmanager
def no_closeness():
    hs.closer = hs.stats_on = hs.compare = hs.nbm_test = hs.nbm_bias = boom
    try:
        yield
    finally:
        hs.closer, hs.stats_on, hs.compare, hs.nbm_test, hs.nbm_bias = saved


def shape(recs):
    with no_closeness():
        return "\n".join(hs.storm_shape_lines(nd(recs)))


thin = pool(four, oh=0.1, on=0.1, dh=0.1, dn=0.1, left=0.0)
mix = pool(four, dh=1.0, dn=3.0) + storms("Jackson Hole", {2022: (15, 0), 2023: (15, 0), 2024: (5, 0)}) + thin[:0]
quiets = [x for i in range(3) for x in nrec(CU, D(2023, 2, 1) + 2 * i * DAY, 4, 8, 5, night="quiet")]
noob = [dict(x, obs=None, why_obs="no observation") for x in nrec(CU, D(2023, 3, 1), 4, 8, 5)]
low = [x for i in range(6) for x in nrec(CU, D(2024, 3, 1) + i * DAY, 0.1, 0.1, 0.0, dh=0.1, dn=0.1)]
recs = mix + quiets + noob + low
sh = shape(recs)
fake = [dict(x, obs=None if x["obs"] is None else 40.0 * (i // 2 % 2)) for i, x in enumerate(recs)]
check(sh == shape(fake) and [x["obs"] for x in recs] != [x["obs"] for x in fake], "step 0 is the same page whatever the reports say, and runs without the closeness code")
check(f"| {CU} | 2022-23 | 10 [10] | 3 [3] | 0 [0] | 13 [13] | 11 [11], 3 [3], 0 [0] |" in sh and "All inside." in sh, "storm, quiet and unknown add up to the W3 candidates")
check(f"| {CU} | **2022-23 to 2025-26** | 46 (41) [46 (41)] | 40 (40) [40 (40)] | 40 (40) [40 (40)] |" in sh and "- Pool: Colorado" not in sh.split("cannot pass")[1]
      and "- Jackson Hole, either says 3\"+ overnight: under three counting seasons (both pairs)" in sh and "Reading cells: 24 (" in sh, "rows, blocks, 24 reading cells and the ones that cannot pass")
check(f"| {CU} | {C3} | rule's cell | 40 (40) | 1.00, 3.00 | 4.00, 8.00 | 0% | 2.00, 2.00 | 4.00, 4.00 | no |" in sh
      and f"| {CU} | {C3} | rule's cell | 41 (41) |" in sh, "the two daytime estimates beside the two overnight numbers, with and without a report asked for")
bad = [dict(x, D=None, why_D="no D: x") if x["day"].month == 12 and x["day"].day < 3 else x for x in storms(CU, four)]
check(f"- **OUTSIDE:** {CU}, 2022-23, scored: O_N or D is missing on 1 of O_H's 10 rows (5% or more)" in shape(bad), "a gap rate of 5% or more is outside")
odd = [dict(x, night="unknown") if x["day"] == D(2022, 12, 1) else x for x in quiets + storms(CU, four)]
check("OUTSIDE" not in shape(odd), "an unknown morning is counted with those the rerun left out")
odd = [dict(x, night="storm") for x in quiets]
check("**OUTSIDE:** Copper Mountain, 2022-23, scored: 3 storm + 0 quiet + 0 unknown against the rerun's 3 quiet and 0 left out" in shape(odd), "a morning the rerun scored and this block takes is outside")

# 9. The noise rule: the mean or the median, at either cell, beside that cell's result.
rb = lambda *v: [(c, [{"DH": a, "DN": 0.0, "OH": b, "ON": 0.0} for a, b in rows]) for c, rows in zip(("rule's cell", "nearest cell"), v)]  # noqa: E731
calm, mean_only, med_only = [(1, 2)] * 5, [(0, 1)] * 4 + [(9, 1)], [(2, 1)] * 3 + [(0, 9)] * 2
check(hs.storm_noise(rb(calm, calm)) is None and all("nearest cell: " in hs.storm_noise(rb(calm, x)) and "rule's" not in hs.storm_noise(rb(calm, x)) for x in (mean_only, med_only))
      and hs.storm_noise(rb([(9, 1)] * 4)) is None, "the noise rule fires on the mean alone or the median alone, at either cell, never under five rows")
noisy = pool(four, dh=1.0, dn=9.0, left=5.0)
check("In this cell the daytime uncertainty is larger than the difference tested" in text(noisy) and "daytime uncertainty" not in text(pool(four)), "and prints beside the primary cell's result")

# 10. Cells under five rows print a count only.
few = [x for i, dh in enumerate((3.3, 3.5, 3.1, 3.9)) for x in nrec(CU, D(2023, 12, 1) + 2 * i * DAY, 7.25, 9.5, 4.44, dh=dh)]
e = ev(few)
c = [(lab, e["storm", CU, lab]) for lab, _ in hs.STORM_CUTS]
body = "\n".join(ln for f in (lambda c: hs.same_pair_lines(c, hs.STORM_SHOW), day_lines, hs.storm_guard_lines, lambda c: member_lines(c, hs.STORM_SHOW)) for ln in f(c)[2:])
nums = set(re.findall(r"\d+(?:\.\d+)?", re.sub(r"20\d\d-\d\d|[36]\"|0\.75|1\.25|under 20", "", body)))
check(nums == {"4", "0"} and "%" not in body and not re.search(r"\d/\d|\d / \d|\d, \d", body), f"four rows: only the count prints ({sorted(nums)})")
row4 = [ln for ln in shape(few).split("\n") if ln.startswith(f"| {CU} | {C3} | rule's")]
check(len(row4) == 2 and all(ln.endswith("| 4 (4) | – | – | – | – | – | – |") for ln in row4) and "too few rows" in text(few) and "%" not in text(few).split("Site-days")[1],
      "in step 0 and in the outcome too")

# 11. One outcome for every combination, in the plan's order; cells; what a first match hides.
seen = {}
for hn, xn, fav in itertools.product(("H", "N", None), ("X", "N", None), ("X", "H", None)):
    k = hs.storm_outcome(hn, xn, fav)
    c2 = hn == "H" and (xn != "X" or fav == "H")
    conds = {1: hn == "N" and xn == "N", 2: c2, 3: xn == "X" and not c2, 4: hn == "N" or xn == "N", 5: True}
    seen[hn, xn, fav] = k
    check(k in hs.STORM_OUTCOMES and k == min(i for i, x in conds.items() if x), f"outcome {k} for H∗/N∗ {hn}, X∗/N∗ {xn}, X∗/H∗ {fav}")
check(len(seen) == 27 and set(seen.values()) == set(range(1, 6)), "one of the five outcomes for all 27 combinations, and all five occur")
cells = {k: c for k, c in ev([]).items() if c["reading"]}
check(sum(len(c["win"]) for c in cells.values()) == 24 and {k[0] for k in cells} == {"storm"} and not {k[1] for k in cells} & set(hs.SAME_DESC), "24 reading cells, storm nights only")
o = {1: text(pool(nine, left=4.0)), 4: text(pool(nine)), 2: text(pool(four, left=4.0)), 3: text(pool(four, oh=2.0)), 5: text(pool({2022: (3, 3)}) + storms("Jackson Hole", four))}
check(all(f"**Outcome {k}: \"{hs.STORM_OUTCOMES[k][0]}\"" in x for k, x in o.items()) and "about 7 pm MST" in o[1] and "storm nights only" in o[2] and "favours H∗" in o[2], "the outcomes by name")
check("Hidden by the first match: N∗ did not pass against H∗" in o[3] and "Hidden" not in o[2] + o[1], "the average closer: whether N∗ passed against H∗")
check("site cells that passed: Jackson Hole" in o[5] and "one time in five" in o[5] and "site-mornings on" in o[5] and "before a report is asked for" in o[5] and "135" not in o[5] and "not say the three are equal" in o[5], "not shown: site passes and the power line")
check("Not read" in "\n".join(hs.storm_outcome_lines(hs.storm_evaluate(dict(nd(pool(four)), groups=hs.same_groups(ALL[2:4]))))), "no outcome from a pool missing a resort")
quiet_too = ev(pool(four, night="quiet") + storms("Jackson Hole", four))
check(quiet_too[hs.STORM_PRIMARY]["win"] == {HN: None, XN: None} and quiet_too["all", hs.POOL_CO, C3]["tests"][HN][0]["win"] == "H" and not quiet_too["all", hs.POOL_CO, C3]["reading"],
      "quiet days are in no reading cell; all nights is a description")

# 12. The descriptions beside: the bracket, the votes that change, the share below zero.
recs = [x for i in range(6) for x in nrec("Jackson Hole", D(2023, 12, 1) + 2 * i * DAY, 4.0, 8.0, 5.0, dh=2.0 if i < 2 else 5.0, dn=8.0 if i < 2 else 5.0)]
c = [(C3, ev(recs)["storm", "Jackson Hole", C3])]
g = [ln for ln in hs.storm_guard_lines(c) if "| H∗ / N∗ | rule's" in ln][0]
check(g.endswith("| 6/0 | 4/2 | 6/0 | 0/6 | 6/0 | 2, 2 | – |"), "votes with D, D_H, D_N, 0.75 D and 1.25 D, and the two rows and blocks that change between D_H and D_N")
recs = [x for i in range(20) for x in nrec("Jackson Hole", D(2023, 12, 1) + 2 * i * DAY, 4.0, 8.0, -1.0 if i < 8 else 3.0)]
g = day_lines([(C3, ev(recs)["storm", "Jackson Hole", C3])])[2]
check(g == f"| {C3} | rule's cell | 20 | +1.4 | 4.0, 8.0, 6.0 | 40% |", "the mean of report − D beside the overnight means, and the share of rows below zero")
check(near(statistics.fmean(r["obs"] for r in recs), 6.4), "(the reports there average 6.4\")")
c19 = [(C3, ev([r for r in recs if r["day"] != D(2023, 12, 1)])["storm", "Jackson Hole", C3])]
body = "\n".join(day_lines(c19)[2:] + member_lines(c19, hs.STORM_SHOW, hs.STORM_MIN_VALUES)[2:])
check(set(re.findall(r"\d+(?:\.\d+)?", body.replace(C3, ""))) == {"19"}, "19 rows: no mean built from a report prints, so none can be subtracted from the 20-row one")


# ================================================================ the CLI, on a tiny synthetic data dir
def h1row(day, cyc, site, h, inches):
    run = dt.datetime(day.year, day.month, day.day, int(cyc))
    return [day, cyc, site, h - 1, h, 1, *(f"{run + dt.timedelta(hours=x):%Y-%m-%dT%HZ}" for x in (h - 1, h)), f"{inches * IN:.6f}", "m", "1.0"]


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    root = tmp / "data"
    for sub in ("hrrr", "backtest/obs", "blend/asnow"):
        (root / sub).mkdir(parents=True)
    (root / "hrrr" / "points-2023-24.csv").write_text(FIXTURE.read_text())
    days = [D(2024, 1, 10) + i * DAY for i in range(6)]
    alldays = [days[0] - DAY] + days
    leads = {"": {0: (8, 11, 12, 24, 32, 35, 36), 12: (20, 23, 24)}, "-18z": {18: (14, 17, 18)}, "-eve": {0: (18,), 12: (6,)}}
    pts = ("CLN-STAKE", "R-COPPER", "R-ABASIN", "R-STEAMBOAT")
    amt = lambda h: f"{6.0 * h:.2f}"  # noqa: E731
    for lb, cyc in leads.items():
        with (root / "hrrr" / f"2023-24{lb}.csv").open("w", newline="") as fa, (root / "hrrr" / f"2023-24{lb}-block.csv").open("w", newline="") as fb:
            wa, wb = csv.writer(fa), csv.writer(fb)
            wa.writerow(hf.COLUMNS)
            wb.writerow(hf.BLOCK_COLUMNS)
            for d in alldays:
                for c, hh in cyc.items():
                    for h in hh:
                        for p in pts:
                            wa.writerow([f"{d:%Y%m%d}{c:02d}", p, h, "", "0", amt(h)])
                            wb.writerows([f"{d:%Y%m%d}{c:02d}", p, h, dj, di, "0", amt(h)] for dj, di in ((0, 1), (0, -1)))
    with (root / "blend" / "asnow" / "2023-24.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(baf.COLUMNS["asnow"])
        w.writerows([d, "06", site, h - 1, h, 1, "", "", f"{0.2 * IN:.6f}", "m", "1.0"] for d in alldays
                    for site in ("CLN", "CO070", "SCEC2", "STORM") for h in range(1, 37))
    ask = {k: p for p in json.loads((HERE.parent / "research" / "nbm_points.json").read_text()) for k in [p["code"]]}
    for cyc in hs.SAME_CYCLES:
        f1 = root / "blend" / "asnow1h" / f"{cyc}z"
        f1.mkdir(parents=True)
        for y in hs.NBM_SEASONS:
            s = hs.season_name(y)
            with (f1 / f"{s}.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(baf.COLUMNS["asnow1h"])
                w.writerows(h1row(d, cyc, p, h, 0.35) for d in (alldays if y == 2023 else ()) for p in pts for h in range(1, 25))
            with (f1 / f"{s}-missing.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(baf.MISSING_COLUMNS)
                w.writerows([x, "no_run", "", "", ""] for x in baf.season_days(s) if x not in alldays)
            (f1 / f"{s}-stats.json").write_text(json.dumps({"points": {k: [p["lat"], p["lon"]] for k, p in ask.items()},
                                                            "grid_points": {k: {"km": 0, "lat": p["lat"], "lon": p["lon"]} for k, p in ask.items()}}))
    (root / "backtest" / "obs" / "snotel_daily.csv").write_text("triplet,date,prec\n")
    (root / "backtest" / "obs" / "alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n" + "".join(f"{d},8,0.6,\n" for d in days))

    def resort_file(name, x):
        (tmp / name).write_text("resort,date,snow_in,estimated\n" + "".join(f"{n},{d},{x},no\n" for n in hs.NBM_POOL for d in days))
        return str(tmp / name)
    rf, rf2 = resort_file("r.csv", 7), resort_file("r2.csv", 0)

    def run(*a):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                return hs.main([*a])
            except SystemExit as x:
                return f"EXIT {x}"

    def read(o):
        return {p.name: p.read_bytes() for p in (tmp / o).iterdir()}
    with no_closeness():
        s1, s2 = (run("nbm-storm-shape", str(root), str(tmp / o), "--resorts", f) for o, f in (("o0", rf), ("o1", rf2)))
    check(list(read("o0")) == ["nbm-storm-shape.md"] and s1 == s2 and "| Pool: Colorado | 2023-24 | 18 [18] | 0 [0] | 0 [0] | 18 [18] | " in s1
          and "| Pool: Colorado | 2023-24 | 18 (1) [18 (1)] |" in s1 and "All inside." in s1,
          "nbm-storm-shape writes only its own file, end to end without the closeness code, the same for any report")
    check("refused" in run("score", str(root), str(tmp / "o2"), "--nbm-storm", "--resorts", rf) and not (tmp / "o2").exists(), "score --nbm-storm refuses without --reviewed")
    for o_, fl in (("o3", ()), ("o4", ("--nbm", "--nbm-same")), ("o5", ("--nbm-storm",)), ("o6", ("--nbm", "--nbm-same", "--nbm-storm"))):
        run("score", str(root), str(tmp / o_), "--reviewed", "--resorts", rf, *fl)
    f3, f4, f5, f6 = map(read, ("o3", "o4", "o5", "o6"))
    new = f5["paired.md"][len(f3["paired.md"]):]
    check(all({k: x for k, x in f.items() if k != "paired.md"} == {k: x for k, x in f3.items() if k != "paired.md"} for f in (f4, f5, f6))
          and f5["paired.md"] == f3["paired.md"] + new and f6["paired.md"] == f4["paired.md"] + new and b"storm nights" in new and b"storm nights" not in f4["paired.md"],
          "--nbm-storm adds its own section to paired.md; every other byte is as without it")
    new = new.decode()
    check("**Outcome 5: \"Not shown\".**" in new and "Passed 0 of 20 reading cells tried; of the 0 that could pass" in new and "#### All nights: Pool: Colorado" in new, "the section: outcome, cells tried, the three views")
    check(not any(str(d) in new + s1 for d in alldays), "no report date is in either output")
    (root / "blend" / "asnow1h" / "00z" / "2024-25-missing.csv").write_text(",".join(baf.MISSING_COLUMNS) + "\n")
    check("--nbm-storm refused: 181 run-days" in run("score", str(root), str(tmp / "o7"), "--reviewed", "--nbm-storm", "--resorts", rf) and not (tmp / "o7").exists(),
          "score --nbm-storm refuses while a run-day is neither stored nor named")
    for p in (root / "blend" / "asnow1h").glob("*/*.csv"):
        p.unlink()
    check("cannot be built" in run("nbm-storm-shape", str(root), str(tmp / "o9")) and not (tmp / "o9").exists(), "without the 1 h files the mode stops")

c19p = [(C3, ev(recs)["storm", "Jackson Hole", C3])]
pub = hs.page("\n".join(hs.storm_day_lines(c19p) + hs.same_member_lines(c19p, hs.STORM_SHOW)))
whole = hs.page("\n".join(hs.storm_day_lines(c19p) + hs.same_member_lines(c19p, hs.STORM_SHOW)), full=True)
check(hs.WITHHELD in pub and hs.WITHHELD not in whole and "\u27e6" not in pub + whole, "the public storm section withholds a private resort's means; the private copy has them")

print("all checks passed")
