#!/usr/bin/env python3
"""Checks for hrrr_score.py's section "Short range against NBM" (research/PLAN.md section 10): the plan's own list ("Built
in") first, then the section's other rules and the CLI. Synthetic inputs only. No network, no pytest.
Run: python3 pipeline/test_hrrr_nbm.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import itertools
import pathlib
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
W1, W2Q, W2A, W3 = hs.NBM_VIEWS
HN, XN, XH = hs.NBM_PAIRS
C3, C6 = 'either says 3"+', 'either says 6"+'


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def ser(name="Copper Mountain", kind="resort", obs=None, cells=None):
    point, site, _, region = hs.RESORTS[name] if kind == "resort" else (hs.STAKE[0], "CLN", "alta", "Utah")
    return {"name": name, "kind": kind, "site": site, "region": region, "point": point, "var": "asnow",
            "cells": cells or {"scored": (0, -1), "nearest": (0, 0)}, "obs": obs or {}, "why": {}, "corrections": {},
            "step": 1.0, "stated_clock": name in hs.NBM_READ}


def asnow(d, hour=lambda h: 0.1, site="CO070", drop=()):
    """The 06z run of d: hour(h) inches in the 1 h period ending h, f01 to f36, and 6 h periods of 1000"."""
    v = {(site, h - 1, h): hour(h) * IN for h in range(1, 37) if h not in drop}
    v.update({(site, a, a + 6): 1000 * IN for a in range(0, 163, 6)})
    return {d: {"cycles": {"06"}, "vals": v}}


def near(a, b):
    return a is not None and abs(a - b) < 1e-9


# ================================================================ the plan's list
# 1. January: the 24 periods ending f07 to f30; April: the 23 ending f07 to f29; never f06. Each hour has its own weight.
bit = lambda h: 2.0 ** (h - 20)  # noqa: E731  (a sum names its hours)
jan, apr = D(2024, 1, 15), D(2024, 4, 10)
ej, ea = hs.obs_end("resort", jan), hs.obs_end("resort", apr)
val = lambda m, e, w: hs.nbm_value(asnow(m - DAY, bit), "CO070", e, w)[0]  # noqa: E731
tot = lambda a, b: sum(bit(h) for h in range(a, b + 1))  # noqa: E731
check(near(val(jan, ej, "W1"), tot(7, 30)) and near(val(apr, ea, "W1"), tot(7, 29)),
      "W1: a January morning sums N's 24 periods ending f07 to f30, an April one the 23 ending f07 to f29, never f06")
check(near(val(jan, ej, "W2"), tot(13, 30)) and near(val(apr, ea, "W2"), tot(13, 29))
      and near(val(jan, ej, "W3"), tot(19, 30)) and near(val(apr, ea, "W3"), tot(19, 29)),
      "W2 sums the periods ending f13 to f30 (f29), W3 f19 to f30 (f29)")
ec = hs.obs_end("collins", jan)
check(near(hs.nbm_value(asnow(jan, bit, "CLN"), "CLN", ec, "W1")[0], tot(7, 29)),
      "Collins row S uses the 06z run of S and ends at f29 all year")

# 2. A missing hour drops the row from all three; the 6 h periods are never read; X is the mean at each cell.
check(hs.nbm_value(asnow(jan - DAY, bit, drop=(24,)), "CO070", ej, "W1") == (None, "no N: a 1 h period is missing"),
      "a missing 1 h period gives no value, though the 6 h period over it is stored")
gone = asnow(jan - DAY)
gone[jan - DAY]["cycles"] = {"00"}
check(hs.nbm_value({}, "CO070", ej, "W1")[1].startswith("no N: no 06z") and hs.nbm_value(gone, "CO070", ej, "W1")[0] is None,
      "no stored run, or a run other than 06z, gives no value")


def totals(m, rate, cell, morning=0.0, evening=0.0):
    """Run totals (mm) for report morning m at Copper: every run snows `rate` an hour, except the 00z run of m-1 (the
    quiet tests) with `morning` mm by f18 and `evening` more by f24, and 12z's first six hours, with `morning` mm."""
    T, m1 = {}, m - DAY
    def put(d, c, vals):  # noqa: E306
        for h, x in vals.items():
            T[f"{d:%Y%m%d}{c:02d}", hs.pkey("R-COPPER", cell), h] = {"apcp": "0", "asnow": str(x)}
    put(m1, 12, {h: morning + rate * h for h in (6, 20, 23, 24)} | {6: morning})
    put(m1, 18, {h: rate * h for h in (14, 17, 18)})
    put(m1, 0, {11: 0, 12: 0, 18: morning, 24: morning + evening, 35: 50, 36: 50})
    put(m, 0, {h: 2 * rate * h for h in (8, 11, 12, 24)})
    return T


def recs_for(m, a, obs=5.0, **k):
    s = ser(obs={m: obs})
    T = {**totals(m, 5.08, (0, -1), **k), **totals(m, 2.54, (0, 0), **k)}
    return hs.nbm_records([s], hs.build_records([s], T, [m]), T, a)


r = recs_for(jan, asnow(jan - DAY))
rs, rn = (hs.nbm_rows(r, W1, {"Copper Mountain"}, c) for c in ("scored", "nearest"))
check(near(rs[0]["N"], 2.4) and near(rn[0]["N"], 2.4) and near(rs[0]["H"], 4.8) and near(rn[0]["H"], 2.4)
      and near(rs[0]["X"], 3.6) and near(rn[0]["X"], 2.4), "X is (H + N) / 2 at each cell: H is the cell's own, N the site's one point")
miss = recs_for(jan, asnow(jan - DAY, drop=(8,)))
check(not hs.nbm_rows(miss, W1, {"Copper Mountain"}, "scored") and len(hs.nbm_rows(miss, W2Q, {"Copper Mountain"}, "scored")) == 1
      and [hs.nbm_out(x, W1) for x in miss] == ["no N: a 1 h period is missing"] * 2,
      "a missing NBM hour drops the row from H, N and X in the windows that hold it, counted by reason; W2 keeps it")
check([hs.nbm_out(x, W1) for x in recs_for(jan, asnow(jan - DAY, drop=(8,)), obs=5.0) if x["cell"] == "scored"][0].startswith("no N")
      and all(v == "no observation" for v in (hs.nbm_out(dict(x, obs=None, why_obs="no observation"), W1) for x in miss)),
      "the report's reason comes before the forecasts'")

# 3. W3 uses the 00z run of d+1, on quiet days only, and is in no reading.
w3 = hs.nbm_rows(r, W3, {"Copper Mountain"}, "scored")
check(hs.eve_span(ej, "overnight") == (dt.datetime(2024, 1, 15, 0), 0, 12) and hs.eve_span(ea, "overnight") == (dt.datetime(2024, 4, 10, 0), 0, 11)
      and near(w3[0]["H"], 2 * 5.08 * 12 / 25.4) and near(w3[0]["N"], 1.2), "W3: H is the 00z run of the report's own date, f00 to f12 (f11)")
wet_eve = recs_for(jan, asnow(jan - DAY), evening=20.0)
wet_morn = recs_for(jan, asnow(jan - DAY), morning=20.0)
rowsn = lambda q, v: len(hs.nbm_rows(q, v, {"Copper Mountain"}, "nearest"))  # noqa: E731
check(rowsn(wet_eve, W2Q) == 1 and rowsn(wet_eve, W3) == 0 and rowsn(wet_morn, W2Q) == 0 and rowsn(wet_morn, W3) == 0
      and rowsn(wet_morn, W2A) == 1 and hs.nbm_out(wet_eve[0], W3) == "not a quiet day",
      "a quiet day also needs under 0.5\" on the 00z run of d from 18Z to 00Z; W2-quiet needs only section 6's quiet morning")
check([v[3] for v in hs.NBM_VIEWS] == [True, True, False, False], "W3, and W2 on all mornings, hold no reading")


# ---------------------------------------------------------------- built records for the reading rules
def nrec(name, day, h, n, obs, w="W1", h_near=None):
    out = []
    for cell in ("scored", "nearest"):
        hv = h if cell == "scored" or h_near is None else h_near
        blank = {x: None for x in hs.NBM_H}
        out.append({"series": name, "kind": "resort", "cell": cell, "day": day, "season": hs.bs.season_of(day), "end_h": 12,
                    "obs": obs, "why_obs": None, "H": dict(blank, **{w: hv}), "N": dict(blank, **{w: n}),
                    "why_H": dict.fromkeys(blank, "no H: x"), "why_N": dict(dict.fromkeys(blank, "no N: x"), **{w: None}),
                    "quiet": {"quiet": True, "quiet day": True, "all": True}, "step": None})
    return out


def storms(name, wins, h=5.0, n=8.0, obs=5.0, w="W1", h_near=None, other=None):
    """wins {season: (storms H is closer in, storms N is)}: one-day storms two days apart (each its own block). A storm N
    wins swaps the forecasts (or uses `other` = (h, n, obs))."""
    out = []
    for y, (k, j) in wins.items():
        for i in range(k + j):
            a = (h, n, obs) if i < k else (other or (n, h, obs))
            out += nrec(name, D(y, 12, 1) + 2 * i * DAY, a[0], a[1], a[2], w, h_near if i < k else None)
    return out


ALL = [ser(n) for n in hs.NBM_READ[1:] + hs.NBM_DESC]
GROUPS = hs.nbm_groups(ALL)


def nd(recs):
    f24 = {}
    for x in recs:
        k = (x["series"], x["cell"], x["season"])
        f24[k] = f24.get(k, 0) + 1
    return {"recs": recs, "groups": GROUPS, "first24": f24, "km": [("Copper Mountain", "R-COPPER", "CO070", 7.3)]}


def ev(recs):
    return hs.nbm_evaluate(nd(recs))


check([g[0] for g in GROUPS] == list(hs.NBM_READ[1:]) + [hs.POOL_CO] + list(hs.NBM_DESC)
      and [g[3] for g in GROUPS] == [True] * 5 + [False] * 3 and not hs.nbm_groups(ALL[1:3])[-1][3],
      "readings: Jackson, Steamboat, Arapahoe Basin, Copper and the Colorado pool (and the stake); Targhee, Snowmass and "
      "Winter Park are descriptions, and so is a pool missing a resort")

# 4. Seasons before 2022-23 are in no reading; the pass rule and the season check.
four = {y: (10, 0) for y in hs.NBM_SEASONS}
e = ev(storms("Copper Mountain", four))["W1", "Copper Mountain", C3]
check(e["win"] == {HN: "H", XN: "X"} and e["tests"][HN][0]["all4"]["va"] == 40, "40 storms to none over four seasons passes, H and X against N")
old = storms("Copper Mountain", {2020: (40, 0), 2021: (40, 0), 2022: (10, 0)})
t = ev(old)["W1", "Copper Mountain", C3]
check(t["win"][HN] is None and t["tests"][HN][0]["all4"]["n"] == 10 and t["tests"][HN][0]["early"]["n"] == 80
      and t["tests"][HN][0]["why"] == "under 20 site-days", "2020-21 and 2021-22 are in no reading: 80 won storms there add nothing")
why = lambda wins: ev(storms("Copper Mountain", wins))["W1", "Copper Mountain", C3]["tests"][HN][0]["why"]  # noqa: E731
check(why({2022: (30, 0), 2023: (30, 0), 2024: (9, 0)}) == "under three seasons count"
      and why({2022: (30, 0), 2023: (30, 0), 2024: (4, 6)}) == "a season that counts votes the other way"
      and why({2022: (30, 0), 2023: (30, 0), 2024: (10, 0), 2025: (3, 6)}) is None
      and why({2022: (30, 0), 2023: (30, 0), 2024: (5, 5)}) is None
      and why({2022: (10, 5), 2023: (10, 5), 2024: (10, 8)}) == "P not under 0.05" and why({2022: (10, 0), 2023: (9, 0)}) == "under 20 site-days",
      "season check: three seasons of 10+ site-days, none that counts the other way (one of 9 does not count; an even one is neither)")
split = ev(storms("Copper Mountain", four, h_near=11.5))["W1", "Copper Mountain", C3]
check([x["win"] for x in split["tests"][HN]] == ["H", "N"] and split["win"][HN] is None, "a pass needs the same member at the rule's cell and the nearest")
ten = [r_ for n in hs.NBM_POOL for r_ in storms(n, {2022: (6, 0), 2023: (6, 0), 2024: (7, 0)})]
check(ev(ten)["W1", hs.POOL_CO, C3]["tests"][HN][0]["why"] == "under 20 non-tied blocks", "a pool of 57 site-days on 19 storms is 19 blocks: no pass")

# 5. Cuts are on H or N, also for the X pairs; each pair keeps the blocks drawn from H and N on the all-days table.
cutrow = storms("Copper Mountain", {2022: (1, 0)}, h=1.0, n=3.0)
c = ev(cutrow)
check(c["W1", "Copper Mountain", C3]["tests"][XH][0]["all4"]["n"] == 1 and len(c["W1", "Copper Mountain", C6]["rows"][0][1]) == 0,
      "either says 3\"+ is H or N, for X against H too (X = 2\", H = 1\", N = 3\")")

# 6. Labels.
hi = ev(storms("Copper Mountain", four, h=5.0, n=8.0, obs=4.0, other=(8.0, 5.0, 4.0)))["W1", "Copper Mountain", C3]
check(hi["labels"][HN][0] == "bias: says less (rule's cell)" and "bias: says less (nearest cell)" in hi["labels"][HN]
      and any(x.startswith("age:") for x in hi["labels"][HN]), "a pass by the smaller forecast with the report under both carries 'says less'")
lo = ev(storms("Copper Mountain", four, h=8.0, n=5.0, obs=9.0))["W1", "Copper Mountain", C3]
mid = ev(storms("Copper Mountain", four, h=8.0, n=5.0, obs=7.5))["W1", "Copper Mountain", C3]
check("bias: says more (rule's cell)" in lo["labels"][HN] and not any("bias" in x for x in mid["labels"][HN]),
      "'says more' for the larger forecast with the report above both; no bias label when the report is between them")
nwin = ev(storms("Copper Mountain", {y: (0, 10) for y in hs.NBM_SEASONS}, other=(8.0, 5.0, 4.0)))["W1", "Copper Mountain", C3]
check(nwin["win"][HN] == "N" and nwin["labels"][HN] == ["bias: says less (rule's cell)", "bias: says less (nearest cell)"],
      "a pass for N carries the bias label, never place or age")
place = lambda q, title="Copper Mountain": any(x.startswith("place:") for x in q["W1", title, C3]["labels"][HN])  # noqa: E731
cop = storms("Copper Mountain", four)
check(place(ev(cop)) and not place(ev(cop + storms("Steamboat", {2022: (2, 1)})))
      and place(ev(cop + storms("Steamboat", {2022: (1, 2)}))) and place(ev(cop + storms("Steamboat", {2022: (2, 1)}, h_near=11.5)))
      and not place(ev(storms("Jackson Hole", four)), "Jackson Hole"),
      "a Copper pass for H carries the place label unless Steamboat favours H at both cells; Jackson never does")

# 7. The outcome list: one outcome for every combination, and the plan's order.
seen = {}
for hn, xn, fav, eve in itertools.product(("H", "N", None), ("X", "N", None), ("X", "H", None), (True, False)):
    k = hs.nbm_outcome(hn, xn, fav, eve)
    c3 = hn == "H" and (xn != "X" or fav == "H")            # the plan's conditions, written out
    conds = {1: hn == "N" and xn == "N", 2: xn == "X" and not c3, 3: c3, 4: hn == "N" or xn == "N",
             5: hn is None and xn is None and eve, 6: True}
    seen[hn, xn, fav, eve] = k
    check(k in hs.NBM_OUTCOMES and k == min(i for i, x in conds.items() if x), f"outcome {k} for H/N {hn}, X/N {xn}, X/H {fav}, eve {eve}")
check(len(seen) == 54 and set(seen.values()) == {1, 2, 3, 4, 5, 6}, "exactly one of the six outcomes for all 54 combinations, and all six occur")


def text(recs):
    return "\n".join(hs.nbm_outcome_lines(ev(recs)))


def pool(wins, **k):
    return [x for n in hs.NBM_POOL for x in storms(n, wins, **k)]


nine = {y: (0, 10) for y in hs.NBM_SEASONS}
o3 = text(pool(four))
o1 = text(pool(nine) + [x for x in pool(four, w="W2")])
o5, o6 = text(pool(four, w="W2")), text(pool({2022: (3, 3)}))
o2 = text(pool(four, h=2.0, n=8.0, obs=5.0))                 # H and N equally far, X exact
check("Outcome 3" in o3 and "favours H" in o3 and "place:" not in o3 and "age:" in o3, "H exact, end to end: outcome 3, with its label")
check("Outcome 1" in o1 and "Hidden by the first match: H or X in W2-quiet: W2-quiet" in o1, "outcome 1 prints what passed in W2-quiet")
check("Outcome 2" in o2 and "N did not pass against H" in o2, "outcome 2 prints whether N passed against H")
check("Outcome 5" in o5 and "W2-quiet, Pool: Colorado" in o5 and "Outcome 6" in o6 and "one time in five" in o6 and "Site-days closer" in o6,
      "outcome 5 names the eve cells; outcome 6 gives the power line and the site-day shares")
check("Not read" in "\n".join(hs.nbm_outcome_lines(hs.nbm_evaluate(dict(nd(pool(four)), groups=hs.nbm_groups(ALL[1:3]))))),
      "no outcome is read from a pool missing a resort")
check(len([1 for c in ev([]).values() if c["reading"] for _ in c["win"]]) == 40, "48 reading cells with the stake: 40 here without it (8 a series)")

# 8. Spearman, and step 0.
check(near(hs.spearman([1, 2, 3], [2, 4, 9]), 1.0) and near(hs.spearman([1, 1, 2, 3], [3, 3, 2, 1]), -1.0)
      and hs.spearman([1, 1, 1], [1, 2, 3]) is None and hs.ranks([5, 1, 5]) == [2.5, 1.0, 2.5], "Spearman: tied values share their mean rank; none where constant")
saved = hs.closer, hs.stats_on
try:
    def boom(*a, **k):
        raise AssertionError("closeness computed in step 0")
    hs.closer = hs.stats_on = boom
    sh = "\n".join(hs.nbm_shape_lines(nd(pool(four) + miss)))
finally:
    hs.closer, hs.stats_on = saved
check("| Copper Mountain | **2022-23 to 2025-26** | 40 (40) [40 (40)] | 40 (40) [40 (40)] | 40 (40) [40 (40)] |" in sh
      and "no N: a 1 h period is missing: 1" in sh and "closer |" not in sh and "tie |" not in sh
      and "- W2-quiet, Jackson Hole, either says 3\"+ (both pairs)" in sh and "- W1, Pool: Colorado" not in sh,
      "step 0 counts rows, blocks and gaps, lists the cells that cannot reach 20 blocks, and never calls the closeness code")
check("**OUTSIDE:** W1, Copper Mountain, 2023-24: N is missing on 1 of H's 1 rows" in "\n".join(hs.nbm_shape_lines(nd(miss)))
      and "**OUTSIDE:** W1, Copper Mountain, 2022-23, scored: 10 rows, over section 6's first24 0"
      in "\n".join(hs.nbm_shape_lines(dict(nd(cop), first24={}))), "a gap rate of 15% or more and a count over section 6's are printed as outside the bound")

# ================================================================ the CLI, on a tiny synthetic data dir
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    root = tmp / "data"
    for sub in ("hrrr", "backtest/obs", "blend/asnow"):
        (root / sub).mkdir(parents=True)
    (root / "hrrr" / "points-2023-24.csv").write_text(FIXTURE.read_text())
    days = [D(2024, 1, 10) + i * DAY for i in range(6)]
    leads = {"": {0: (8, 11, 12, 24, 32, 35, 36), 12: (20, 23, 24)}, "-18z": {18: (14, 17, 18)}, "-eve": {0: (18,), 12: (6,)}}
    for lab, cyc in leads.items():
        with (root / "hrrr" / f"2023-24{lab}.csv").open("w", newline="") as fa, (root / "hrrr" / f"2023-24{lab}-block.csv").open("w", newline="") as fb:
            wa, wb = csv.writer(fa), csv.writer(fb)
            wa.writerow(hf.COLUMNS)
            wb.writerow(hf.BLOCK_COLUMNS)
            for d in [days[0] - DAY] + days:
                for c, hh in cyc.items():
                    for h in hh:
                        for p in ("CLN-STAKE", "R-COPPER", "R-ABASIN", "R-STEAMBOAT"):
                            wa.writerow([f"{d:%Y%m%d}{c:02d}", p, h, "", "0", f"{h / 10:.2f}"])
                            for dj, di in ((0, 1), (0, -1)):
                                wb.writerow([f"{d:%Y%m%d}{c:02d}", p, h, dj, di, "0", f"{h / 10:.2f}"])
    with (root / "blend" / "asnow" / "2023-24.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(baf.COLUMNS["asnow"])
        for d in [days[0] - DAY] + days:
            for site in ("CLN", "CO070", "SCEC2", "STORM"):
                for h in range(1, 37):
                    w.writerow([d, "06", site, h - 1, h, 1, "", "", f"{0.2 * IN:.6f}", "m", "1.0"])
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
    shape = run("nbm-shape", str(root), str(tmp / "o0"), "--resorts", str(rf))
    check([p.name for p in (tmp / "o0").iterdir()] == ["nbm-shape.md"] and "| Pool: Colorado | 2023-24 | 18 (1) [18 (1)] |" in shape
          and "| Arapahoe Basin | R-ABASIN | SCEC2 | 6.4 |" in shape and "| Copper Mountain | R-COPPER | CO070 | 7.3 |" in shape
          and "| Steamboat | R-STEAMBOAT | STORM | 0.0 |" in shape and "All inside." in shape,
          "nbm-shape writes only nbm-shape.md: counts and the points' distances (6.4 km at Arapahoe Basin, 7.3 at Copper, 0 at Steamboat)")
    cov = run("coverage", str(root), str(tmp / "o1"), "--resorts", str(rf))
    check("## Short range against NBM: shape" in cov, "coverage.md holds the same counts section")
    check("refused" in run("score", str(root), str(tmp / "o2"), "--nbm", "--resorts", str(rf)) and not (tmp / "o2").exists(),
          "score --nbm still refuses without --reviewed")
    run("score", str(root), str(tmp / "o3"), "--reviewed", "--resorts", str(rf))
    run("score", str(root), str(tmp / "o4"), "--reviewed", "--nbm", "--resorts", str(rf))
    f3, f4 = ({p.name: p.read_text(encoding="utf-8") for p in (tmp / o).iterdir()} for o in ("o3", "o4"))
    check(sorted(f4) == sorted(f3) and all(f3[k] == f4[k] for k in f3 if k != "paired.md") and f4["paired.md"].startswith(f3["paired.md"])
          and "Short range against NBM" not in f3["paired.md"] and "**Outcome 6: \"Not shown\".**" in f4["paired.md"]
          and "Passed 0 of 40 reading cells tried" in f4["paired.md"],
          "score --nbm adds the section to paired.md and changes nothing else; without it nothing of section 10 is written")
    new = f4["paired.md"][len(f3["paired.md"]):]
    check(not any(str(d) in new + shape for d in days) and "N on W1's rows" in new and "Spearman" in new, "no report date is in either output")
    (root / "blend" / "asnow" / "2023-24.csv").unlink()
    check("cannot be built" in run("nbm-shape", str(root), str(tmp / "o5")) and not (tmp / "o5").exists(), "without the NBM files the mode stops")

# a cell under NBM_MIN_PRINT rows prints its count and no report-derived number (PR 115 review)
_few = [{"season": hs.NBM_SEASONS[0], "obs": 7.0, "H": 6.0, "N": 8.0, "X": 7.0, "day": i} for i in range(hs.NBM_MIN_PRINT - 1)]
_one = hs.nbm_member_lines([("all days", {"rows": [("rule's cell", _few)]})])
check(f"| {hs.NBM_MIN_PRINT - 1} | – | – |" in _one[2] and "7.0" not in "".join(_one[2:]), "a cell under five rows prints no mean report")
_full = hs.nbm_member_lines([("all days", {"rows": [("rule's cell", _few + _few[:1])]})])
check("| 7.0 |" in hs.page(_full[2], full=True) and "7.0" not in hs.page(_full[2]) and hs.WITHHELD in hs.page(_full[2]), "a cell of five rows prints its mean report in the private copy only")
_stake = hs.nbm_member_lines([("all days", {"rows": [("rule's cell", [dict(r, site="Alta-Collins (stake) snow") for r in _few + _few[:1]])]})])
check("| 7.0 |" in hs.page(_stake[2]), "the public stake's means print on the public page")

print("all checks passed")
