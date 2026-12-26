#!/usr/bin/env python3
"""Checks for hrrr_score.py's section "Short range against NBM, same time" (research/PLAN.md section 10, "The same-time
rerun"): the plan's own list ("Built in") first, then the section's other rules and the CLI. Synthetic inputs only. No
network, no pytest. Run: python3 pipeline/test_hrrr_nbm_same.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import itertools
import json
import pathlib
import re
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
W1, W2Q, W2A, W3 = hs.SAME_VIEWS
HN, XN, XH = hs.NBM_PAIRS
C3, C6 = 'either says 3"+', 'either says 6"+'
STAKE = "Alta-Collins (stake) snow"
EXTRA = ("Snowbird", "Aspen Highlands")


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def ser(name="Copper Mountain", obs=None):
    if name == STAKE:
        point, site, region, kind = hs.STAKE[0], "CLN", "Utah", "collins"
    else:
        (point, site, _, region), kind = hs.RESORTS[name], "resort"
    return {"name": name, "kind": kind, "site": site, "region": region, "point": point, "var": "asnow",
            "cells": {"scored": (0, -1), "nearest": (0, 0)}, "obs": obs or {}, "why": {}, "corrections": {},
            "step": 1.0, "stated_clock": name in hs.NBM_READ}


def near(a, b):
    return a is not None and abs(a - b) < 1e-9


def store(runs, point="R-COPPER", hour=lambda h: 0.1, drop=(), named=()):
    """same_load's shape: every (cycle, date) of `runs` with hour(h) inches in the period ending h."""
    return {"vals": {k: {(point, h): hour(h) * IN for h in range(1, 25) if h not in drop} for k in runs},
            "named": {k: {(None, None)} for k in named}, "grid": {}, "asked": {}, "points": {point}}


# ================================================================ the plan's list
# 1. Each window's run and hours. Each cycle has its own scale and each hour its own weight, so a sum names both.
bit = lambda h: 2.0 ** (h - 20)  # noqa: E731
tot = lambda a, b: sum(bit(h) for h in range(a, b + 1))  # noqa: E731
jan, apr = D(2024, 1, 15), D(2024, 4, 10)
ends = {m: hs.obs_end("resort", m) for m in (jan, apr)}


def only(cyc, day, end, w, point="R-COPPER"):
    return hs.same_value(store([(cyc, day)], point, bit), point, end, w)[0]


check(near(only("12", jan - DAY, ends[jan], "W1"), tot(1, 24)) and near(only("12", apr - DAY, ends[apr], "W1"), tot(1, 23)),
      "W1: a January morning sums N′'s 24 periods ending f01 to f24 of the 12z run of d, an April one 23")
check(near(only("12", jan, hs.obs_end("collins", jan), "W1", "CLN-STAKE"), tot(1, 23)), "a January Collins row sums 23")
check(near(only("18", jan - DAY, ends[jan], "W2"), tot(1, 18)) and near(only("18", apr - DAY, ends[apr], "W2"), tot(1, 17))
      and near(only("00", jan, ends[jan], "W3"), tot(1, 12)) and near(only("00", apr, ends[apr], "W3"), tot(1, 11)),
      "W2 reads the 18z run of d (f01 to f18, f17), W3 the 00z run of d+1 (f01 to f12, f11)")
others = [(c, d) for c in hs.SAME_CYCLES for d in (jan - 2 * DAY, jan - DAY, jan, jan + DAY)]
check(all(hs.same_value(store([k for k in others if k != right]), "R-COPPER", ends[jan], w)[0] is None
          for w, right in (("W1", ("12", jan - DAY)), ("W2", ("18", jan - DAY)), ("W3", ("00", jan)))),
      "no other stored run stands in for the window's own")
v = hs.same_value(store([("12", jan - DAY)], drop=(24,)), "R-COPPER", ends[jan], "W1")
check(v == (None, "no N′: a 1 h period is missing"), "a missing hour gives no value")
check(hs.same_value(store([]), "R-COPPER", ends[jan], "W1")[1].endswith("in neither the data nor the missing list")
      and hs.same_value(store([], named=[("12", jan - DAY)]), "R-COPPER", ends[jan], "W1")[1].endswith("named in the missing list"),
      "a run not stored is told apart by whether the missing list names it")


# 2. The files: the resort's own point, refused rows, the calendar.
def row(day, cyc, site, h, inches, cyc_col=None, shift=0):
    run = dt.datetime(day.year, day.month, day.day, int(cyc))
    at = [f"{run + dt.timedelta(hours=x):%Y-%m-%dT%HZ}" for x in (h - 1 + shift, h + shift)]
    return [day, cyc_col or cyc, site, h - 1, h, 1, *at, f"{inches * IN:.6f}", "m", "1.0"]


def write_1h(root, rows, stored=(), name_rest=True, seasons=hs.NBM_SEASONS, grid=None, asked=None):
    """blend/asnow1h: `rows` {(cycle, season): [row]}; every other run-day named no_run unless name_rest is off."""
    pts = {p["code"]: p for p in json.loads((HERE.parent / "research" / "nbm_points.json").read_text())}
    for cyc in hs.SAME_CYCLES:
        d = root / "blend" / "asnow1h" / f"{cyc}z"
        d.mkdir(parents=True, exist_ok=True)
        for y in seasons:
            s = hs.season_name(y)
            with (d / f"{s}.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(baf.COLUMNS["asnow1h"])
                w.writerows(rows.get((cyc, s), []))
            with (d / f"{s}-missing.csv").open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(baf.MISSING_COLUMNS)
                if name_rest:
                    w.writerows([x, "no_run", "", "", ""] for x in baf.season_days(s) if x not in stored)
            (d / f"{s}-stats.json").write_text(json.dumps(
                {"points": asked or {k: [p["lat"], p["lon"]] for k, p in pts.items()},
                 "grid_points": grid or {k: {"km": 0, "lat": p["lat"], "lon": p["lon"]} for k, p in pts.items()}}))


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    day = jan - DAY
    good = [row(day, "12", p, h, x) for h in range(1, 25) for p, x in (("R-SNOWMASS-PLUME", 0.1), ("R-SNOWMASS", 50), ("SMASS", 90), ("R-COPPER", 0.2), ("CO070", 70))]
    write_1h(tmp, {("12", "2023-24"): good}, stored=(day,))
    st = hs.same_load(tmp, {"R-SNOWMASS-PLUME", "R-COPPER"})
    s_, c_ = ser("Aspen Snowmass"), ser()
    one = hs.build_records([s_, c_], {}, [jan])
    b = {r["series"]: r["N"]["W1"] for r in hs.same_build([s_, c_], one, {}, {}, st)["recs"]}
    check(abs(b["Aspen Snowmass"] - 2.4) < 1e-4 and abs(b["Copper Mountain"] - 4.8) < 1e-4,
          "Snowmass's N′ is read at R-SNOWMASS-PLUME, not R-SNOWMASS; and never at the flow.json point (SMASS, CO070)")
    for what, bad in (("another run hour in the row", dict(cyc_col="06")), ("a valid end off its lead", dict(shift=1))):
        write_1h(tmp, {("12", "2023-24"): [row(day, "12", "R-COPPER", h, 0.2, **(bad if h == 5 else {})) for h in range(1, 25)]}, stored=(day,))
        st = hs.same_load(tmp, {"R-COPPER"})
        cal = {(c["season"], c["cycle"]): c for c in hs.same_calendar(st)}["2023-24", "12"]
        check(hs.same_value(st, "R-COPPER", ends[jan], "W1") == (None, "no N′: a stored row's run hour or valid hours do not fit")
              and cal["refused"] == 1 and cal["short"] == [day], f"a row with {what} is refused, and its run-day is not stored whole")
    write_1h(tmp, {("12", "2023-24"): [row(day, "12", "R-COPPER", h, 0.2) for h in range(1, 25)] + [row(day, "12", "R-COPPER", 3, 0.9)]})
    try:
        hs.same_load(tmp, {"R-COPPER"})
        check(False, "a period stored twice with different values stops the run")
    except ValueError as x:
        check("stored twice" in str(x), "a period stored twice with different values stops the run")
    write_1h(tmp, {("12", "2023-24"): [row(day, "12", "R-COPPER", h, 0.2) for h in range(1, 25)]}, stored=(day, day + DAY))
    cal = {(c["season"], c["cycle"]): c for c in hs.same_calendar(hs.same_load(tmp, {"R-COPPER"}))}
    check(cal["2023-24", "12"]["absent"] == [day + DAY] and cal["2023-24", "12"]["whole"] == 1 and cal["2023-24", "12"]["named"] == 180
          and cal["2023-24", "12"]["days"] == 182 and cal["2022-23", "00"]["days"] == 181 and cal["2023-24", "18"]["absent"] == [day, day + DAY],
          "a run-day absent from both the data and the missing list is reported, per season and cycle (182 days in a leap winter)")
for gone, want in (([5], "short"), ([5, 9], "named")):
    st = store([("12", jan - DAY)], drop=(5, 9))
    st["named"]["12", jan - DAY] = {(h, None) for h in gone}
    c = {(x["season"], x["cycle"]): x for x in hs.same_calendar(st)}["2023-24", "12"]
    check((c["short"], c["named"]) == (([jan - DAY], 0) if want == "short" else ([], 1)),
          f"f05 and f09 missing, {len(gone)} of them in the missing list: the run-day is {want}")
check(hs.day_ranges([D(2025, 1, 3), D(2025, 1, 1), D(2025, 1, 2), D(2025, 2, 1)]) == "2025-01-01 to 2025-01-03, 2025-02-01", "run-day lists print as ranges")
check(hs.same_load("/nonexistent", {"R-COPPER"}) is None, "nothing stored: no section")


# ---------------------------------------------------------------- built records for the reading rules
def nrec(name, day, h, n, obs, w="W1", h_near=None, n06=None):
    out = []
    for cell in ("scored", "nearest"):
        hv = h if cell == "scored" or h_near is None else h_near
        blank = {x: None for x in hs.NBM_H}
        out.append({"series": name, "kind": "resort", "cell": cell, "day": day, "season": hs.bs.season_of(day), "end_h": 12,
                    "obs": obs, "why_obs": None, "H": dict(blank, **{w: hv}), "N": dict(blank, **{w: n}), "N06": dict(blank, **{w: n06}),
                    "why_H": dict.fromkeys(blank, "no H: x"), "why_N": dict(dict.fromkeys(blank, "no N′: x"), **{w: None}),
                    "quiet": {"quiet": True, "quiet day": True, "all": True}, "step": None})
    return out


def storms(name, wins, h=5.0, n=8.0, obs=5.0, w="W1", h_near=None, other=None, n06=None):
    """wins {season: (storms H is closer in, storms N′ is)}: one-day storms two days apart (each its own block)."""
    out = []
    for y, (k, j) in wins.items():
        for i in range(k + j):
            a = (h, n, obs) if i < k else (other or (n, h, obs))
            out += nrec(name, D(y, 12, 1) + 2 * i * DAY, a[0], a[1], a[2], w, h_near if i < k else None, n06)
    return out


ALL = [ser(n) for n in hs.NBM_READ + hs.SAME_DESC]
GROUPS = hs.same_groups(ALL)
CAL = [{"season": "2022-23", "cycle": "00", "days": 181, "whole": 181, "named": 0, "absent": [], "short": [], "refused": 0}]
nd = lambda recs: {"recs": recs, "groups": GROUPS, "km": [], "calendar": CAL}  # noqa: E731
ev = lambda recs: hs.same_evaluate(nd(recs))  # noqa: E731
four, nine = {y: (10, 0) for y in hs.NBM_SEASONS}, {y: (0, 10) for y in hs.NBM_SEASONS}
XWIN = dict(h=2.0, n=8.0, obs=5.0)        # H and N′ equally far, X′ exact


def pool(wins, **k):
    return [x for n in hs.NBM_POOL for x in storms(n, wins, **k)]


def text(recs):
    return "\n".join(hs.same_outcome_lines(ev(recs)))


# 3. 72 reading cells, W3's among them; the descriptions.
cells = {k: c for k, c in ev([]).items() if c["reading"]}
check(sum(len(c["win"]) for c in cells.values()) == 72 and sum(k[0] == "W3" for k in cells) * 2 == 24
      and {k[0] for k in cells} == {"W1", "W2-quiet", "W3"} and not {k[1] for k in cells} & set(hs.SAME_DESC),
      "72 reading cells, W3's 24 among them; W2 on all mornings and the five description sites hold none")
check([g[0] for g in GROUPS][-2:] == list(EXTRA), "Snowbird and Aspen Highlands print as descriptions")

# 4. No age or place label can print; each pass has exactly one evidence label.
labs = []
for name, w, wins in itertools.product(hs.NBM_READ[1:], ("W1", "W2", "W3"), (four, nine)):
    e = ev(storms(name, wins, w=w))
    labs += [(k, p, x, ls) for k, p, x, ls in hs.nbm_passes(e)]
labs += hs.nbm_passes(ev(pool(four) + pool(four, w="W2", **XWIN) + pool(four, w="W3", **XWIN)))
check(len(labs) > 40 and not any(re.search(r"\b(age|place):", x) for *_, ls in labs for x in ls)
      and all(sum(x in (hs.SURVIVES, hs.SECOND_LOOK) for x in ls) == 1 for *_, ls in labs), f"{len(labs)} passes: no age or place label, one evidence label each")
check(all((ls[0] == hs.SURVIVES) == (k in hs.SAME_FIRST and p == XN and x == "X") for k, p, x, ls in labs)
      and any(ls[0] == hs.SURVIVES for *_, ls in labs) and all(ls[0] == hs.SECOND_LOOK for k, *_, ls in labs if k[0] == "W3")
      and len(set(hs.SAME_FIRST)) == 8, "\"survives\" only for X′ against N′ in one of the eight cells X passed before; W3 never")
hi = ev(storms("Jackson Hole", four, h=5.0, n=8.0, obs=4.0))["W1", "Jackson Hole", C3]["labels"]
check(hi[HN] == [hs.SECOND_LOOK, "bias: says less (rule's cell)", "bias: says less (nearest cell)"] and hi[XN][0] == hs.SURVIVES, "the bias label stays")

# 5. The outcome list: one outcome for every combination, in the rerun's own order.
seen = {}
for hn, xn, fav, night in itertools.product(("H", "N", None), ("X", "N", None), ("X", "H", None), (True, False)):
    k = hs.same_outcome(hn, xn, fav, night)
    c2 = hn == "H" and (xn != "X" or fav == "H")            # the plan's conditions, written out
    conds = {1: hn == "N" and xn == "N", 2: c2, 3: xn == "X" and not c2, 4: hn == "N" or xn == "N", 5: hn is None and xn is None and night, 6: True}
    seen[hn, xn, fav, night] = k
    check(k in hs.SAME_OUTCOMES and k == min(i for i, x in conds.items() if x), f"outcome {k} for H/N′ {hn}, X′/N′ {xn}, X′/H {fav}, night {night}")
check(len(seen) == 54 and set(seen.values()) == set(range(1, 7)), "exactly one of the six outcomes for all 54 combinations, and all six occur")
o = {1: text(pool(nine) + pool(four, w="W3")), 2: text(pool(four)), 3: text(pool(four, **XWIN)), 5: text(pool(four, w="W3")), 6: text(pool({2022: (3, 3)}))}
o4 = text(pool(four, h=9.0, n=5.5, obs=5.0) + [])          # N′ nearer than H and than X′: outcome 1
check("Outcome 1: \"NBM closer\"" in o[1] and "Hidden by the first match: H or X′ in W2-quiet or W3: W3" in o[1] and "Outcome 1" in o4,
      "NBM closer: what passed in the night windows is printed")
check("Outcome 2: \"HRRR closer\"" in o[2] and "favours H" in o[2] and "Outcome 3: \"The average closer\"" in o[3]
      and "N′ did not pass against H" in o[3], "HRRR closer and the average closer, by name; under the second, whether N′ passed against H")
check(all("Night-before cell (W3" in x for x in o.values()) and o[1].count(f"**H closer** [{hs.SECOND_LOOK}") >= 1 and "no pass" in o[2].split("Night-before")[1],
      "every outcome says whether the night-before cell passed, for whom and with which label")
check("Outcome 5" in o[5] and "- W3: H (both passed; X′ against H favours H" in o[5] and "00z runs" in o[5] and "- W2-quiet:" not in o[5],
      "the night outcome names the window, its run hour and the member")
elsewhere = storms("Jackson Hole", four, w="W3") + storms("Jackson Hole", four, w="W2")
check({k[:2] for k, _, m, _ in hs.nbm_passes(ev(elsewhere)) if m == "H"} == {("W3", "Jackson Hole"), ("W2-quiet", "Jackson Hole")}
      and "Outcome 6" in text(elsewhere), "the night outcome needs the Colorado pool: passes at Jackson alone, in both windows, are \"not shown\"")
both = text(pool(four, w="W3", **XWIN) + pool(four, w="W2"))
check("- W3: X′ (the member that passed)" in both and "- W2-quiet: H (both" in both and "18z runs" in both, "both windows pass: each member chosen on its own window")
twice = text(pool(four, w="W3", h=4.0, n=9.0, obs=5.6))    # H and X′ both pass, X′ the nearer
check("- W3: X′ (both passed; X′ against H favours X′" in twice, "both pairs pass in a window: X′ unless X′ against H favours H")
check("Outcome 6" in o[6] and "one time in five" in o[6] and "not say the three are equal" in o[6] and "no longer do: W1, Alta-Collins" in o[6],
      "not shown: the power line, and the site cells that stopped passing")
site6 = text(storms("Jackson Hole", four, **XWIN))
check("site cells that passed: W1, Jackson Hole" in site6 and "Jackson Hole, either says 3\"+;" not in site6.split("no longer do")[1], "a site cell that still passes is listed as passed")
check("Not read" in "\n".join(hs.same_outcome_lines(hs.same_evaluate(dict(nd(pool(four)), groups=hs.same_groups(ALL[2:4]))))), "no outcome from a pool missing a resort")

# 6. Seasons before 2022-23 are in no table; a missing hour drops the row; H's records are section 6's.
s = ser(obs={D(2021, 1, 15): 5.0, jan: 5.0})
T = {}
for m in s["obs"]:
    for cell in ((0, -1), (0, 0)):
        for d, c, vals in ((m - DAY, 12, {6: 0, 20: 60, 23: 69, 24: 72}), (m - DAY, 18, {14: 42, 17: 51, 18: 54}), (m - DAY, 0, {11: 0, 12: 0, 18: 0, 24: 0, 35: 50, 36: 50}), (m, 0, {8: 16, 11: 22, 12: 24, 24: 48})):
            for h, x in vals.items():
                T[f"{d:%Y%m%d}{c:02d}", hs.pkey("R-COPPER", cell), h] = {"apcp": "0", "asnow": str(x)}
recs = hs.build_records([s], T, list(s["obs"]))
runs = [(c, d) for m in s["obs"] for c, d in (("12", m - DAY), ("18", m - DAY), ("00", m))]
asnow = {m - DAY: {"cycles": {"06"}, "vals": {("CO070", h - 1, h): 0.3 * IN for h in range(1, 37)}} for m in s["obs"]}
b = hs.same_build([s], recs, T, asnow, store(runs))
rows = {v[0]: hs.nbm_rows(b["recs"], v, {"Copper Mountain"}, "scored") for v in hs.SAME_VIEWS}
check(all(len(r) == 1 and r[0]["season"] == 2023 for r in rows.values()) and near(rows["W1"][0]["N"], 2.4) and near(rows["W1"][0]["H"], 72 / 25.4)
      and near(rows["W1"][0]["X"], (2.4 + 72 / 25.4) / 2) and near(rows["W2-quiet"][0]["N"], 1.8) and near(rows["W3"][0]["N"], 1.2) and near(rows["W3"][0]["H"], 24 / 25.4)
      and near(b["recs"][0]["N06"]["W1"], 7.2), "one row per window from the 2023-24 morning; the 2020-21 one is in no table; X′ is the mean; N is kept beside")
md = hs.same_md(dict(b, km=[]), hs.nbm_build([s], recs, T, asnow))
check("2020-21" not in md and "2021-22" not in md, "no early season is named in the section")
miss = hs.same_build([s], recs, T, asnow, store(runs, drop=(15,)))["recs"]
check(not hs.nbm_rows(miss, W1, {"Copper Mountain"}, "scored") and not hs.nbm_rows(miss, W2Q, {"Copper Mountain"}, "nearest")
      and len(hs.nbm_rows(miss, W3, {"Copper Mountain"}, "scored")) == 1 and hs.nbm_out(miss[0], W1) == "no N′: a 1 h period is missing",
      "a missing hour drops the row in the windows that hold it")
sb = ser("Snowbird", obs={jan: 5.0})
rb = hs.same_build([sb], hs.build_records([sb], {}, [jan]), {}, {jan - DAY: {"cycles": {"06"}, "vals": {("CLN", h - 1, h): IN for h in range(1, 37)}}},
                   store([("12", jan - DAY)], "R-SNOWBIRD"))["recs"][0]
check(near(rb["N"]["W1"], 2.4) and set(rb["N06"].values()) == {None}, "Snowbird has an N′ and no first-reading N (never Collins's)")

# 7. Step 0: counts, bounds, the cells that cannot pass; the closeness code is never called.
saved = hs.closer, hs.stats_on, hs.compare, hs.nbm_test
try:
    def boom(*a, **k):
        raise AssertionError("closeness computed in step 0")
    hs.closer = hs.stats_on = hs.compare = hs.nbm_test = boom
    sh = "\n".join(hs.same_shape_lines(nd(pool(four) + storms("Jackson Hole", {2022: (15, 0), 2023: (15, 0), 2024: (5, 0)}))))
    sm = "\n".join(hs.same_shape_lines(dict(nd(miss), calendar=[dict(CAL[0], absent=[D(2023, 1, 10)])])))
    dup = "\n".join(hs.same_shape_lines(nd(storms("Copper Mountain", four) * 2)))
finally:
    hs.closer, hs.stats_on, hs.compare, hs.nbm_test = saved
check("| Copper Mountain | **2022-23 to 2025-26** | 40 (40) [40 (40)] |" in sh and "- W1, Pool: Colorado" not in sh and "tie" not in sh.replace("no tie count", "")
      and "- W1, Jackson Hole, either says 3\"+: under three counting seasons (both pairs)" in sh
      and "- W3, Pool: Colorado, either says 3\"+: under 20 blocks and under three counting seasons (both pairs)" in sh and "Reading cells: 72 (" in sh,
      "step 0 counts rows and blocks, lists the cells that cannot pass with the reason, and never calls the closeness code")
check("2022-23 00z: 1 run-days in neither the data nor the missing list: 2023-01-10" in sm and "W1, Copper Mountain, 2023-24: N′ is missing on 1 of H's 1 rows (5% or more)" in sm,
      "an unaccounted run-day and a gap rate of 5% or more are outside the bounds")
check("80 rows, over the 40" not in sh and "20 rows, over the 10 H alone gives" in dup, "an all-days table with more rows than H alone gives is outside the bounds")
gap = [x for i in range(25) for x in nrec("Copper Mountain", D(2022, 12, 1) + i * DAY, 5, None if i == 0 else 5, 5)]
for x in gap[:2]:
    x["why_N"]["W1"] = "no N′: x"
check("missing on" not in "\n".join(hs.same_shape_lines(nd(gap))).split("### Bounds")[1].replace("N′ missing on", ""), "1 gap in 25 (4%) is inside")

# 8. Descriptions (a) and (b), and the small-cell rule.
a = "\n".join(hs.same_fresh_lines(nd(storms("Copper Mountain", four, h=1, n=5.0, obs=5.0, n06=9.0))))
check("| W1 | Copper Mountain | N′ or N says 3\"+ | 40 | +0.0 | +4.0 | 0.0 | 4.0 | 40 / 0 |" in a and not re.search(r"\bP\b|closer|met", a) and "Snowbird |" not in a,
      "(a) N′ against N: mean errors, medians and votes, no P and no pass")
now = ev(pool(four, w="W2", **XWIN))
f = "\n".join(hs.same_first_lines(now, hs.nbm_evaluate({"recs": storms("Jackson Hole", four, **XWIN), "groups": hs.nbm_groups(ALL)})))
check(f"| W2-quiet, {hs.POOL_CO}, {C3} | 0 [0] | – [–] | 120 [120] | 40/0 [40/0] | X′ closer |" in f and "| W1, Jackson Hole, either says 3\"+ | 40 [40] | 40/0 [40/0] | 0 [0] | – [–] | no longer passes |" in f
      and f.count("\n| W") == 8 and "WARNING" in f, "(b) the eight cells, both row counts; a rebuild that differs from the published eight is flagged")
few = ev(storms("Copper Mountain", {2023: (4, 0)}, h=7.25, n=9.5, obs=7.77))
c = [(lab, few["W1", "Copper Mountain", lab]) for lab, _ in hs.NBM_CUTS]
small = "\n".join(hs.same_pair_lines(c) + hs.same_member_lines(c) + hs.same_given_lines(c[0][1], "W1", False))
check("7.8" not in small and "7.77" not in small and "%" not in small and "4/0" not in small and "4 / 0" not in small and "| – | – |" in small and "| n=4 |" in small,
      "a cell under five rows prints its count only: no mean report, share, vote, P or big-day count")
tiny = text(storms("Copper Mountain", {2023: (4, 0)}))
check("X′ against H (a sign, not a test): too few rows" in tiny and "%" not in tiny.split("Site-days closer")[1] and "n=4: –" in tiny,
      "nor does the outcome print a sign or a share from a primary cell under five rows")
five = ev(storms("Copper Mountain", {2023: (4, 0), 2024: (5, 0)}, h=7.25, n=9.5, obs=7.77))
c = [(lab, five["W1", "Copper Mountain", lab]) for lab, _ in hs.NBM_CUTS]
pl = "\n".join(hs.same_pair_lines(c))
check("2023-24 (4; 4) x" in pl and "2024-25 5/0 (5; 5) x" in pl and "| 7.8 |" in "\n".join(hs.same_member_lines(c)), "a season under five rows prints no votes; nine rows print the cell")

# ================================================================ the CLI, on a tiny synthetic data dir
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
    for lab, cyc in leads.items():
        with (root / "hrrr" / f"2023-24{lab}.csv").open("w", newline="") as fa, (root / "hrrr" / f"2023-24{lab}-block.csv").open("w", newline="") as fb:
            wa, wb = csv.writer(fa), csv.writer(fb)
            wa.writerow(hf.COLUMNS)
            wb.writerow(hf.BLOCK_COLUMNS)
            for d in alldays:
                for c, hh in cyc.items():
                    for h in hh:
                        for p in pts:
                            wa.writerow([f"{d:%Y%m%d}{c:02d}", p, h, "", "0", f"{h / 10:.2f}"])
                            for dj, di in ((0, 1), (0, -1)):
                                wb.writerow([f"{d:%Y%m%d}{c:02d}", p, h, dj, di, "0", f"{h / 10:.2f}"])
    with (root / "blend" / "asnow" / "2023-24.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(baf.COLUMNS["asnow"])
        w.writerows([d, "06", site, h - 1, h, 1, "", "", f"{0.2 * IN:.6f}", "m", "1.0"] for d in alldays
                    for site in ("CLN", "CO070", "SCEC2", "STORM") for h in range(1, 37))
    h1 = {(c, "2023-24"): [row(d, c, p, h, 0.2) for d in alldays for p in pts for h in range(1, 25)] for c in hs.SAME_CYCLES}
    write_1h(root, h1, stored=alldays)
    (root / "backtest" / "obs" / "snotel_daily.csv").write_text("triplet,date,prec\n")
    (root / "backtest" / "obs" / "alta_collins_daily.csv").write_text("date,new_snow,new_water,density\n" + "".join(f"{d},8,0.6,\n" for d in days))
    rf = tmp / "r.csv"
    rf.write_text("resort,date,snow_in,estimated\n" + "".join(f"{n},{d},7.77,no\n" for n in hs.NBM_POOL for d in days))

    def run(*a):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                return hs.main([*a])
            except SystemExit as x:
                return f"EXIT {x}"

    def read(o):
        return {p.name: p.read_text(encoding="utf-8") for p in (tmp / o).iterdir()}
    hs.closer = hs.stats_on = hs.compare = hs.nbm_test = boom
    try:
        shape = run("nbm-same-shape", str(root), str(tmp / "o0"), "--resorts", str(rf))
    finally:
        hs.closer, hs.stats_on, hs.compare, hs.nbm_test = saved
    check(list(read("o0")) == ["nbm-same-shape.md"] and "| Pool: Colorado | 2023-24 | 18 (1) [18 (1)] |" in shape and "All inside." in shape
          and "| 2023-24 | 12z | 182 | 7 | 175 | 0 | 0 | 0 |" in shape and "Reading cells: 60 (60 of them" in shape,
          "nbm-same-shape writes only its own file, end to end without the closeness code: counts, calendar and bounds")
    pt = {k: r for k, r in hs.read_points(FIXTURE).items() if k[0] == "R-COPPER"}[("R-COPPER", 0, 0)]
    check(f"| Copper Mountain | R-COPPER | 0.0 | " in shape and f" {float(pt['km']):.1f} |" in shape.split("| Copper Mountain | R-COPPER |")[1].split("\n")[0],
          "the distance between H's cells and N′'s grid point is printed per series")
    cov = run("coverage", str(root), str(tmp / "o1"), "--resorts", str(rf))
    check("## Short range against NBM: shape" in cov and "same time: shape" in cov, "coverage.md holds the same counts section, beside the first reading's")
    check("refused" in run("score", str(root), str(tmp / "o2"), "--nbm-same", "--resorts", str(rf)) and not (tmp / "o2").exists(), "score --nbm-same refuses without --reviewed")
    for o_, fl in (("o3", ()), ("o4", ("--nbm",)), ("o5", ("--nbm-same",)), ("o6", ("--nbm", "--nbm-same"))):
        run("score", str(root), str(tmp / o_), "--reviewed", "--resorts", str(rf), *fl)
    f3, f4, f5, f6 = map(read, ("o3", "o4", "o5", "o6"))
    base = f3["paired.md"]
    new = f5["paired.md"][len(base):]
    check(all({k: x for k, x in f.items() if k != "paired.md"} == {k: x for k, x in f3.items() if k != "paired.md"} for f in (f4, f5, f6))
          and "against NBM" not in base and f5["paired.md"].startswith(base) and f6["paired.md"] == f4["paired.md"] + new,
          "--nbm-same adds its own section to paired.md and changes nothing else; the first reading's section is untouched")
    check("**Outcome 6: \"Not shown\".**" in new and "Passed 0 of 60 reading cells tried; of the 0 that could pass" in new and "N′ on W3's rows" in new
          and "N′ on W2-quiet's rows" in new and "all days 18 [18], 18 [18]" in new, "the section: outcome, cells tried against cells that could pass, all three given tables, both row counts")
    check(not any(str(d) in new + shape for d in days), "no report date is in either output")
    (root / "blend" / "asnow1h" / "00z" / "2024-25-missing.csv").write_text(",".join(baf.MISSING_COLUMNS) + "\n")
    check("181 run-days" in run("score", str(root), str(tmp / "o7"), "--reviewed", "--nbm-same", "--resorts", str(rf)) and not (tmp / "o7").exists(),
          "score --nbm-same refuses while a run-day is neither stored nor named")
    write_1h(root, h1, stored=alldays, asked={"R-COPPER": [39.531, -106.216]})
    check("N′ was asked for at another point than H" in run("nbm-same-shape", str(root), str(tmp / "o8"), "--resorts", str(rf)).split("### Bounds")[1],
          "a stored point that is not H's is outside the bounds")
    for p in (root / "blend" / "asnow1h").glob("*/*.csv"):
        p.unlink()
    check("cannot be built" in run("nbm-same-shape", str(root), str(tmp / "o9")) and not (tmp / "o9").exists(), "without the 1 h files the mode stops")

print("all checks passed")
