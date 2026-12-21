#!/usr/bin/env python3
"""Checks for formula_fit.py (research/PLAN.md section 8, "Tests before any fit is read"). Synthetic rows made here,
a synthetic archive and a made-up private folder written to a temporary directory, and the made-up packet
pipeline/fixtures/formula/packet_block.json; no real report, no network.
Run: python3 pipeline/test_formula_fit.py   (exits 1 on the first failure)"""
import contextlib
import copy
import csv
import datetime as dt
import io
import json
import math
import pathlib
import random
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import formula_fit as ff  # noqa: E402

D1 = dt.timedelta(days=1)
FIX = HERE / "fixtures" / "formula"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def raises(fn, exc=(ValueError, SystemExit)):
    try:
        fn()
    except exc:
        return True
    return False


# ---------------------------------------------------------------- synthetic rows
def synth(seed=7, days=40, seasons=ff.FIT_SEASONS, big=1.25):
    """Made-up fit rows: N, W and members, and a whole-inch R that runs `big` x N with noise."""
    rng = random.Random(seed)
    rows = []
    for season in seasons:
        y = int(season[:4])
        start = dt.date(2024, 2, 5) if season == "2023-24" else dt.date(y + 1, 1, 6)
        for i in range(days):
            day = start + i * D1
            storm = rng.random() < 0.45
            for lead in ff.LEADS:
                for site in ff.SITES:
                    n = rng.uniform(1, 16) if storm else rng.choice([0.0, 0.0, 0.4])
                    w = n / 13
                    mem = {"ifs": w * rng.uniform(0.6, 1.4), "gem": w * rng.uniform(0.6, 1.4),
                           "gfs": w * 1.1 if lead == 1 else None, "hrrr": w * 0.9 if lead == 1 else None}
                    rows.append({"site": site, "region": ff.REGION[site], "lead": lead, "day": day, "season": season,
                                 "clock": "05:00", "clock_status": "confirmed", "n_in": n, "n_exact": True,
                                 "n_offset_h": 0, "n_periods": 4, "w_in": w, "w_offset_h": 0, "members_in": mem,
                                 "R": float(max(0, round(n * big + rng.uniform(-2, 2))))})
    ff.assign_blocks(rows)
    return rows


# ---------------------------------------------------------------- inputs: N's periods and runs
ps, off, exact = ff.n_plan(dt.date(2024, 1, 10), 1, "05:00")
check(exact and off == 0 and ps == [(6, 12), (12, 18), (18, 24), (24, 30)],
      "N: a 5 am MST morning at lead 1 is tiled exactly by four 6 h periods (it is §7's baseline)")
ps, off, exact = ff.n_plan(dt.date(2024, 1, 10), 2, "04:00 MST")
check(not exact and off == 1 and len(ps) == 8 and ps[0] == (30, 36) and ps[-1] == (72, 78),
      "N: Alta's lead 2 (04:00 MST) cannot be tiled: eight nearest 6 h periods, one hour late")
ps, off, exact = ff.n_plan(dt.date(2024, 1, 10), 2, "07:00")
check(not exact and off == -2 and len(ps) == 8, "N: Grand Targhee's lead 2 (07:00 MT) uses eight periods two hours early")
ps, off, exact = ff.n_plan(dt.date(2024, 1, 10), 1, "04:00 MST")
check(exact and off == 0 and sum(b - a for a, b in ps) == 24, "N: Alta's lead 1 is tiled exactly with the hourly periods")
asn = {dt.date(2024, 1, 10): {"cycles": {"06"}, "vals": {("CLN", a, b): 0.01 for a in range(0, 168) for b in (a + 1, a + 6)}},
       dt.date(2024, 1, 11): {"cycles": {"00"}, "vals": {("CLN", a, b): 0.01 for a in range(0, 168) for b in (a + 1, a + 6)}}}
v, why = ff.n_value(asn, "CLN", dt.date(2024, 1, 10), 2, "04:00 MST")
check(v and v["n_periods"] == 8 and not v["n_exact"] and abs(v["n_in"] - 8 * 0.01 * ff.M_TO_IN) < 1e-9,
      "a lead-2 offset row uses eight periods and is no NBM pair (n_exact false)")
v, why = ff.n_value(asn, "CLN", dt.date(2024, 1, 11), 1, "05:00")
check(v is None and "not the 06z" in why, "a 00z fallback run gives no row")
check(ff.n_value(asn, "CLN", dt.date(2024, 1, 12), 1, "05:00")[0] is None, "a day with no stored run gives no row")
check(ff.w_value({dt.date(2024, 1, 10): {"cycle": "07", "vals": {("CLN", h): 2.54 for h in range(11, 264, 6)}}},
                 "CLN", dt.date(2024, 1, 10), 1, "05:00") == (0.4, 0)
      and ff.w_value({dt.date(2024, 1, 10): {"cycle": "01", "vals": {("CLN", h): 2.54 for h in range(11, 264, 6)}}},
                     "CLN", dt.date(2024, 1, 10), 1, "05:00") == (None, None),
      "W: four 07z core periods tile a 5 am MST morning; a 01z fallback gives no W")


# ---------------------------------------------------------------- the ladder's pieces
check(raises(lambda: ff.g(7, 2.0, 0.95)) and not raises(lambda: ff.g(7, 2.0, 1.0)),
      "g never falls: r6 = 2 with r12 under 1 is refused")
ok_mono = True
for r6 in ff.grid(*ff.KR_BOUNDS):
    for r12 in ff.grid(*ff.KR_BOUNDS):
        if r12 < r6 / 2:
            continue
        ys = [ff.g(x / 4, r6, r12) for x in range(0, 120)]
        ok_mono &= all(b >= a - 1e-12 for a, b in zip(ys, ys[1:]))
check(ok_mono and ff.g(2.5, 2, 2) == 2.5 and abs(ff.g(6, 1.5, 1) - 9) < 1e-12 and abs(ff.g(12, 1, 1.5) - 18) < 1e-12
      and abs(ff.g(20, 1, 1.5) - 30) < 1e-12, "g: N to 3\", through 6 x r6 and 12 x r12, N x r12 above; never falls on the grid")
vals = [ff.n_prime(n, 0.0, c, w) for n in (0, 0.3, 4) for c in (0.0, 0.2) for w in (0, 0.25, 0.5)]
vals += [ff.n_prime(n, 0.03, c, w) for n in (0, 0.1, 0.3, 4) for c in (0.0, 0.03, 0.2) for w in (0, 0.25, 0.5)]
check(all(x >= 0 for x in vals) and ff.n_prime(0.1, 0.03, 0.0, 0.5) == 0.0
      and abs(ff.n_prime(1.0, 0.0, 0.2, 0.5) - 2.2) < 1e-12 and ff.n_prime(1.0, 0.0, 0.0, 0.5) == 1.0,
      "N' >= 0 where W is under 0.05\" (W = 0 with C at 0 and above; W = 0.03 with C below, equal and above)")
check(abs(ff.n_prime(10, 1.0, 2.0, 0.5) - 15) < 1e-12 and ff.n_prime(10, 1.0, 2.0, 0.0) == 10,
      "N' = N x ((1 - w)W + wC) / W where W >= 0.05\"")
coef = {"k": {s: {"1": 1.0, "2": 1.0} for s in ff.SITES}, "r6": {g_: 1.2 for g_ in ff.REGIONS},
        "r12": {g_: 1.2 for g_ in ff.REGIONS}, "w": {g_: 0.5 for g_ in ff.REGIONS},
        "scales": {s: {"1": {m: 1.0 for m in ff.MEMBERS}, "2": {"ifs": 1.0, "gem": 1.0}} for s in ff.SITES}}
one = {"site": "CLN", "lead": 1, "n_in": 8.0, "w_in": 0.6, "day": dt.date(2025, 1, 5),
       "members_in": {"ifs": 1.2, "gem": None, "gfs": None, "hrrr": None}}
two = dict(one, members_in={"ifs": 1.2, "gem": 1.2, "gfs": None, "hrrr": None})
p1, fb1 = ff.predict(one, coef, "F3")
check(fb1 and p1 == ff.predict(one, coef, "F2")[0] and not ff.predict(two, coef, "F3")[1]
      and ff.predict(two, coef, "F3")[0] > p1, "a one-member row falls back to F2 (flagged); two members move N")
check(ff.predict(dict(two, day=dt.date(2024, 2, 2)), coef, "F3")[1] and ff.predict(dict(two, w_in=None), coef, "F3")[1],
      "F3: rows before Feb 3 2024, or with no W, take F2's number (flagged)")

# member rescaling: only rows it shares with W, in the rows it is given (the training seasons)
tr = [{"site": "CLN", "lead": 1, "w_in": 1.0, "members_in": {"ifs": 2.0, "gem": None, "gfs": 1.0, "hrrr": None}},
      {"site": "CLN", "lead": 1, "w_in": 1.0, "members_in": {"ifs": 2.0, "gem": 4.0, "gfs": 1.0, "hrrr": None}},
      {"site": "CLN", "lead": 1, "w_in": None, "members_in": {"ifs": 99.0, "gem": 99.0, "gfs": 99.0, "hrrr": 5.0}}]
sc = ff.member_scales(tr)["CLN"]["1"]
check(sc["ifs"] == 0.5 and sc["gem"] == 0.25 and sc["gfs"] == 1.0 and sc["hrrr"] is None,
      "a member's rescaling uses only the rows it shares with W (a row with no W, or no member, is not used)")

# ---------------------------------------------------------------- search, pooling, fit
order = ["a", "b"]
p, passes = ff.coord_search(order, {"a": ff.grid(0.5, 2), "b": ff.grid(0.5, 2)}, {"a": 1.0, "b": 1.0},
                            {"a": [0], "b": [0]}, lambda i, q: abs(q["a"] - 1.37) + abs(q["b"] - 0.62))
check(p == {"a": 1.35, "b": 0.6} or p == {"a": 1.4, "b": 0.6}, "search: fixed grid of 0.05 steps, settles")
check(ff.coord_search(order, {"a": ff.grid(0.5, 2), "b": ff.grid(0.5, 2)}, {"a": 1.0, "b": 1.0},
                      {"a": [0], "b": [0]}, lambda i, q: abs(q["a"] - 1.37) + abs(q["b"] - 0.62))[0] == p,
      "search: a rerun gives the same numbers")

rows = synth()
pool, rep = ff.pooling(rows)
check(all(pool["k"][(s, lead)] == f"k|{s}|L{lead}" for s in ff.SITES for lead in ff.LEADS),
      "pooling: every site with 40 rows from 20 blocks where k acts keeps its own k")
thin_ = [r for r in rows if not (r["site"] == "CLN" and r["n_in"] >= 1 and r["day"].day % 3)]
ff.assign_blocks(thin_)
pool2, rep2 = ff.pooling(thin_)
cnt = ff.count_at([r for r in thin_ if r["site"] == "CLN" and r["lead"] == 1], 1.0)
check((cnt[0] < ff.POOL_ROWS or cnt[1] < ff.POOL_BLOCKS) and pool2["k"][("CLN", 1)] == "k|all:rows|L1"
      and pool2["wide"]["k|all:rows|L1"] == ("k", 1, None)
      and pool2["k"][("JHRV", 1)] == "k|JHRV|L1" and any(x[:3] == ("k", "CLN lead 1", "site") for x in rep2),
      "pooling: a lone short k is pooled up (Utah has one site and no other site is short, so CLN takes the k fitted "
      "on every lead-1 row)")
# a lone short site in a region with other sites takes the k fitted on its region's rows (PLAN §8: site, region, all)
sm = [r for r in rows if not (r["site"] == "SMASS" and r["lead"] == 2 and r["n_in"] >= 1 and r["day"].day % 3)]
ff.assign_blocks(sm)
psm, _ = ff.pooling(sm)
check(psm["k"][("SMASS", 2)] == "k|Colorado:rows|L2" and psm["wide"]["k|Colorado:rows|L2"] == ("k", 2, "Colorado")
      and psm["k"][("CABTP", 2)] == "k|CABTP|L2",
      "pooling: a lone short site is pooled with its region's rows (Snowmass), not held neutral; the others keep theirs")
fsm = ff.fit_all(sm)
# that k is fitted on every Colorado lead-2 row: equal to a one-k F1 fit on those rows alone
co2 = [r for r in sm if r["region"] == "Colorado" and r["lead"] == 2]
ref, _ = ff.coord_search(["k"], {"k": ff.grid(*ff.KR_BOUNDS)}, {"k": 1.0}, {"k": list(range(len(co2)))},
                         lambda i, q: abs(q["k"] * co2[i]["n_in"] - co2[i]["R"]))
cab = [r for r in sm if r["site"] == "CABTP" and r["lead"] == 2]
ref_c, _ = ff.coord_search(["k"], {"k": ff.grid(*ff.KR_BOUNDS)}, {"k": 1.0}, {"k": list(range(len(cab)))},
                           lambda i, q: abs(q["k"] * cab[i]["n_in"] - cab[i]["R"]))
check(fsm["F1"]["params"]["k|Colorado:rows|L2"] == ref["k"] and fsm["F1"]["coef"]["k"]["SMASS"]["2"] == ref["k"]
      and fsm["F1"]["params"]["k|CABTP|L2"] == ref_c["k"],
      "fit: the pooled-up k is fitted on every row of its region and lead; a site's own k stays fitted on its own rows")
few, kept = [], {}
for r in sorted(rows, key=lambda x: (x["day"], ff.SITES.index(x["site"]), x["lead"])):
    if r["region"] in ("Utah", "Jackson") and r["n_in"] >= 9:
        kept[r["region"]] = kept.get(r["region"], 0) + 1
        if kept[r["region"]] > 25:
            r = dict(r, n_in=8.9)
    few.append(r)
ff.assign_blocks(few)
pool3, rep3 = ff.pooling(few)
check(pool3["r12"]["Jackson"] == pool3["r12"]["Utah"] == "r12|all" and pool3["r12"]["Colorado"] == "r12|Colorado"
      and pool3["r6"]["Jackson"] == "r6|Jackson" and ("r12", "Utah+Jackson", "all", 50) in [x[:4] for x in rep3],
      "pooling: two regions short of 9\"+ rows (25 each) share one r12 at all; Colorado and every r6 keep their own")
lone = [dict(r, n_in=min(r["n_in"], 8.9)) if r["region"] == "Jackson" else r for r in rows]
ff.assign_blocks(lone)
pl, repl = ff.pooling(lone)
check(pl["r12"]["Jackson"] == "r12|all:rows" and pl["r12"]["Utah"] == "r12|Utah"
      and ("r12", "every region", "all rows") in [x[:3] for x in repl],
      "pooling: a lone short region is pooled up to the r12 fitted on every region's rows, not held neutral")
fl = ff.fit_all(lone)
check("r12|all:rows" in fl["F2"]["params"] and fl["F2"]["coef"]["r12"]["Jackson"] == fl["F2"]["params"]["r12|all:rows"]
      and fl["F2"]["coef"]["r12"]["Jackson"] >= fl["F2"]["coef"]["r6"]["Jackson"] / 2,
      "fit: Jackson's r12 takes the value fitted on every region's 6\"+ rows (and g still never falls)")
none_ = [dict(r, n_in=0.5) for r in rows[:200]]
ff.assign_blocks(none_)
pool4, _ = ff.pooling(none_)
check(all(v is None for v in pool4["k"].values()) and all(v is None for v in pool4["r6"].values())
      and not pool4["wide"], "pooling: short even on every row of its kind, a number is not fitted (held neutral)")

fits = ff.fit_all(rows)
check(all(f["numbers"] <= ff.MAX_NUMBERS for f in fits.values()) and fits["F3"]["numbers"] == 25,
      "fit: at most 25 numbers (16 k + 6 r + 3 w)")
ws = [v for k, v in fits["F3"]["params"].items() if k.startswith("w|")]
check(ws and all(0.0 <= v <= 0.5 for v in ws), "w stays in 0 to 0.5")
# members that are the answer: the unbounded best w would be 1; the fit must stop at 0.5
lean = [dict(r, members_in={m: (None if v is None else (r["R"] / 13)) for m, v in r["members_in"].items()},
             R=r["R"]) for r in rows]
ff.assign_blocks(lean)
wl = [v for k, v in ff.fit_all(lean)["F3"]["params"].items() if k.startswith("w|")]
check(wl and max(wl) == 0.5, "w stays in 0 to 0.5 even when the members alone would be the answer")
kr = [v for k, v in fits["F2"]["params"].items() if not k.startswith("w|")]
check(all(0.5 <= v <= 2.0 for v in kr) and all(fits["F2"]["coef"]["r12"][g_] >= fits["F2"]["coef"]["r6"][g_] / 2
                                                 for g_ in ff.REGIONS), "fit: k and r in 0.5..2, r12 >= r6/2")
hi = [dict(r, R=r["R"] * 3 + 2) for r in rows]
ff.assign_blocks(hi)
fh = ff.fit_all(hi)
check(fh["F1"]["bounds"] and all(fh["F1"]["params"][b] == 2.0 for b in fh["F1"]["bounds"]),
      "fit: a k held on a bound (2) is reported")

# a left-out prediction never uses its season (its reports and its members)
small = synth(days=24)
left, _, _, folds = ff.loso(small, ff.FIT_SEASONS)
alt = copy.deepcopy(small)
for r in alt:
    if r["season"] == "2024-25":
        r["R"] = r["R"] * 4 + 3
left2, _, _, folds2 = ff.loso(alt, ff.FIT_SEASONS)
same = all(abs(p_ - q_) < 1e-12 for rung in ff.RUNGS for (ra, p_), (rb, q_) in zip(left[rung], left2[rung])
           if ra["season"] == "2024-25")
moved = any(abs(p_ - q_) > 1e-9 for (ra, p_), (rb, q_) in zip(left["F2"], left2["F2"]) if ra["season"] != "2024-25")
check(same and moved, "a left-out prediction never uses its season's reports (other seasons' predictions do move)")
alt2 = copy.deepcopy(small)
for r in alt2:
    if r["season"] == "2024-25":
        r["members_in"] = {m: (None if v is None else v * 7) for m, v in r["members_in"].items()}
        r["w_in"] = r["w_in"] * 3
_, _, _, folds3 = ff.loso(alt2, ff.FIT_SEASONS)
check(folds["2024-25"]["F3"]["coef"] == folds3["2024-25"]["F3"]["coef"]
      and folds["2025-26"]["F3"]["coef"]["scales"] != folds3["2025-26"]["F3"]["coef"]["scales"],
      "a member's rescaling uses only its training seasons (the left-out season's W and members change no fitted number)")

# rung choice: 5%+ lower pooled and not higher in any season that counts
err = {"F0": {"pooled": 2.0, "a": 2.0, "b": 2.0}, "F1": {"pooled": 1.91, "a": 1.8, "b": 2.0},
       "F2": {"pooled": 1.8, "a": 1.5, "b": 2.1}, "F3": {"pooled": 1.6, "a": 1.6, "b": 1.6}}
check(ff.choose_rung(err, ["a", "b"])[0] == "F3" and ff.choose_rung(dict(err, F3={"pooled": 1.75, "a": 1.6, "b": 2.05}),
                                                                   ["a", "b"])[0] == "F0"
      and ff.choose_rung(dict(err, F3={"pooled": 1.75, "a": 1.6, "b": 2.05}), ["a"])[0] == "F2",
      "rung: 4.5% lower does not replace; higher in a counting season does not; a season that does not count is ignored")

# the loss is absolute, not squared: a long upper tail moves the mean, not the median
tail = []
for r in rows:
    r = dict(r, R=float(round(r["n_in"])))
    if r["n_in"] >= 1 and r["day"].day % 5 == 0:
        r["R"] = float(round(r["n_in"] * 3 + 20))
    tail.append(r)
ff.assign_blocks(tail)
ft = ff.fit_all(tail)
check(ff.mae([(0, 0), (0, 4)]) == 2.0 and ft["F1"]["params"]["k|CLN|L1"] <= 1.1
      and ft["F2"]["params"]["k|CLN|L1"] <= 1.1,
      "loss: mean absolute error (a fifth of wet rows 3N + 20\" leaves k near 1; squared error would chase them)")

# the range table comes from the chosen rung's left-out predictions, not in-sample ones; the description seasons are
# never fitted on
res_s = ff.recipe(small, "all", ff.FIT_SEASONS)
left_s = ff.loso(small, ff.FIT_SEASONS)[0]
fin_s = ff.fit_all(small)
ins = [(ff.predict(r, fin_s[res_s["rung"]]["coef"], res_s["rung"])[0], r["R"], r["lead"], r["block"]) for r in small]
check(res_s["rung"] != "F0" and res_s["range"] == ff.range_table([(p_, r["R"], r["lead"], r["block"])
                                                                  for r, p_ in left_s[res_s["rung"]]])
      and res_s["range"] != ff.range_table(ins),
      "range table: built from the chosen rung's left-out predictions (in-sample predictions give another table)")
desc_s = synth(days=10, seasons=ff.DESC_SEASONS)
desc_odd = [dict(r, R=r["R"] * 5 + 7) for r in desc_s]
ra = ff.recipe(small + desc_s, "all", ff.FIT_SEASONS, desc_s)
rb = ff.recipe(small + desc_odd, "all", ff.FIT_SEASONS, desc_odd)
check(not set(ff.DESC_SEASONS) & {x for _, ss in ff.SETS for x in ss}
      and ra["coef"] == rb["coef"] == res_s["coef"] and ra["errors"] == rb["errors"] and ra["range"] == rb["range"]
      and ra["description"] != rb["description"],
      "2020-21 and 2021-22 are described, never fitted: their rows change no coefficient, error or range")

# ---------------------------------------------------------------- range table
rng = random.Random(3)
pairs = [(rng.uniform(1, 12), rng.uniform(0, 20), lead, f"b{i % 60}") for lead in ff.LEADS for i in range(400)]
pairs += [(13.0, 15.0, 1, f"b{i}") for i in range(5)]                   # a short 12"+ band at lead 1
pairs += [(0.5, float(i % 5), lead, f"u{i}") for lead in ff.LEADS for i in range(30)]   # a short under-1" band
t = ff.range_table(pairs)
b1 = t["bands"]["1"]
check("lead 1 6-12" in b1["12+"]["members"] and b1["12+"]["members"] == b1["6-12"]["members"]
      and b1["12+"]["rows"] > 5, "a short ratio band merges with the band below (12+ into 6-12)")
check(b1["under 1"]["members"] == ["lead 1 under 1", "lead 2 under 1"]
      and all("under" in m for m in b1["under 1"]["members"]) and b1["under 1"]["short"]
      and all("under" not in m for b in ff.RATIO_BANDS for m in b1[b]["members"]),
      "the under-1\" band merges only across leads, never into a ratio band (and is marked short)")
low = [(1.5, 1.0, 1, f"b{i}") for i in range(10)] + [(4, 4.0, 1, f"b{i}") for i in range(200)]
tl = ff.range_table(low)["bands"]["1"]
check(tl["1-3"]["members"][:2] == ["lead 1 1-3", "lead 1 3-6"] and tl["1-3"]["members"] == tl["3-6"]["members"], "a short 1-3\" band merges with the one above (3-6)")
ru = ff.read_range(t, 0.5, 1)
q = t["bands"]["1"]["under 1"]["pcts"]
check(ru["band"] == "under 1" and ru["lo"] == q["10"] and ru["hi"] == q["90"] and ru["hi"] <= 4,
      "the under-1\" band's range is in inches (R's 10th and 90th, not P x a ratio)")
allodds = [x for lead in t["odds"].values() for k, v in lead.items() for y in (v.values() if k != "grid" else
                                                                             [z for g_ in v.values() for z in g_.values()])
           for x in [y] if x is not None]
check(allodds and all(0.05 <= x <= 0.95 for x in allodds), "odds stay within 5 to 95%")
t2 = copy.deepcopy(t)
t2["odds"]["1"]["grid"]["7.0"] = {"6": 0.77, "12": 0.33, "18": 0.11}
r7 = ff.read_range(t2, 7.24, 1)
check(r7["odds"] == {"6": 0.77, "12": 0.33, "18": 0.11} and ff.grid_p(7.25) == 7.5 and ff.grid_p(7.24) == 7.0
      and ff.grid_p(44) == 30.0 and ff.grid_p(1.0) == 1.0,
      "odds come from the frozen rate table: P = 7.24\" reads the 7\" row (halves up, over 30\" reads 30\")")


# ---------------------------------------------------------------- synthetic archive, private folder, CLI
def write_csv(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def synth_archive(root, days, cyc_of=lambda d: "06"):
    rng = random.Random(11)
    arows, crows = [], []
    for day in days:
        for site in ff.SITES:
            snowy = rng.random() < 0.5
            for a, b in sorted(ff.N_PERIODS, key=lambda p: (p[1], p[0])):
                if b > 168:
                    continue
                v = (b - a) * 0.004 if snowy else 0.0
                arows.append([day.isoformat(), cyc_of(day), site, a, b, b - a, "", "", f"{v:.6f}", "m", "1.0"])
            for h in range(11, 264, 6):
                crows.append([day.isoformat(), "07", site, h, "", "", "2.00" if snowy else "0.00", "1.0"])
    write_csv(root / "blend" / "asnow" / "2023-24.csv",
              ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end",
               "asnow", "units", "grid_km"], arows)
    write_csv(root / "blend" / "core" / "2023-24.csv",
              ["run_date", "cycle_utc", "site", "lead_h", "valid_start", "valid_end", "apcp_6h_mm", "grid_km"], crows)


def log_gaps(root, stored, seasons=ff.FIT_SEASONS, skip=()):
    """Mark every other run-day of the seasons a logged gap, as a finished pull leaves them (`skip` stays unaccounted)."""
    import blend_archive_fetch as baf
    for s in seasons:
        write_csv(root / "blend" / "asnow" / f"{s}-log.csv", ["run_date", "status", "cycle_utc", "detail"],
                  [[d.isoformat(), "gap", "", "no 06z run"] for d in baf.season_days(s) if d not in stored and d not in skip])


def synth_private(d, days, estimated=()):
    rows_co, rows_wu = [], []
    for day in days:
        for site in ff.SITES:
            name = ff.rp.RESORT_NAME[site]
            est = "yes" if (name, day) in estimated else "no"
            row = [name, day.isoformat(), str((day.day * 3 + len(name)) % 9), est]
            (rows_wu if ff.REGION[site] in ("Utah", "Jackson") else rows_co).append(row)
    write_csv(d / "resort_daily_snow.csv", ["resort", "date", "snow_in", "estimated"], rows_co)
    write_csv(d / "resort_daily_snow_wy_ut.csv", ["resort", "date", "snow_in", "estimated"], rows_wu)


MAIN = HERE.parent
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    rd, priv = tmp / "rd", tmp / "private"
    days = [dt.date(2024, 1, 5) + i * D1 for i in range(8)]
    synth_archive(rd, days, cyc_of=lambda d: "00" if d == dt.date(2024, 1, 8) else "06")
    synth_private(priv, [d + i * D1 for d in days for i in range(4)],
                  estimated={("Alta", dt.date(2024, 1, 10)), ("Steamboat", dt.date(2024, 1, 7))})
    rep = ff.read_reports(priv)
    arch = ff.Archive(rd, MAIN, seasons=("2023-24",))
    why = {}
    built = ff.build_rows(arch, ("2023-24",), rep, why)
    keyset = {(r["site"], r["day"], r["lead"]) for r in built}
    check(("CLN", dt.date(2024, 1, 9), 1) not in keyset and ("CLN", dt.date(2024, 1, 8), 2) not in keyset
          and ("CLN", dt.date(2024, 1, 7), 2) not in keyset and ("CLN", dt.date(2024, 1, 10), 1) in keyset
          and ("STORM", dt.date(2024, 1, 6), 1) not in keyset and ("STORM", dt.date(2024, 1, 5), 2) not in keyset
          and why.get(("2023-24", "a morning estimated or missing in the resort record"), 0) > 0,
          "an estimated or missing morning is in no fit row (lead 1 and either lead-2 morning)")
    check(not any(r["day"] == dt.date(2024, 1, 8) for r in built)
          and why.get(("2023-24", "stored run is not the 06z run (a fallback run gives no row)"), 0) == 16,
          "a 00z fallback run gives no row (counted by reason)")
    check(all(r["members_in"][m] is None for r in built for m in ff.MEMBERS) and any(r["w_in"] for r in built),
          "a synthetic archive without model files gives no members and does not fail")
    blk = ff.block_rows(arch, "R91", "Jackson", dt.date(2024, 1, 6))
    check(set(blk) == {"version", "rows"} and len(blk["rows"]) == 4 and all(set(x) == set(ff.BLOCK_ROW_FIELDS) for x in blk["rows"])
          and not any(re.search(r"20\d\d", json.dumps(x)) for x in blk["rows"])
          and ff.read_block({ff.PACKET_BLOCK_KEY: blk}) == blk,
          "block_rows writes the schema's rows (no date or year) and read_block accepts them")

    # the ski-day filter: a row is fitted only when every morning is in Nov 15 .. Apr 15
    rd_s, priv_s = tmp / "rd_ski", tmp / "private_ski"
    ski_days = [dt.date(2023, 11, 13), dt.date(2023, 11, 14), dt.date(2024, 4, 12), dt.date(2024, 4, 13),
                dt.date(2024, 4, 14), dt.date(2024, 4, 15)]
    synth_archive(rd_s, ski_days)
    synth_private(priv_s, [d + i * D1 for d in ski_days for i in range(4)])
    got_s = ff.build_rows(ff.Archive(rd_s, MAIN, seasons=("2023-24",), hrrr=False), ("2023-24",),
                          ff.read_reports(priv_s))
    check({(r["day"], r["lead"]) for r in got_s} == {(dt.date(2023, 11, 13), 2), (dt.date(2023, 11, 14), 1),
                                                    (dt.date(2023, 11, 14), 2), (dt.date(2024, 4, 12), 1),
                                                    (dt.date(2024, 4, 12), 2), (dt.date(2024, 4, 13), 1),
                                                    (dt.date(2024, 4, 14), 1)},
          "ski days: a row is fitted only when every morning is in Nov 15 .. Apr 15 (lead 2 needs D+3 in it)")

    # coverage prints counts only
    buf = io.StringIO()
    ff.cmd_coverage(type("A", (), {"rd": str(rd), "main": str(MAIN), "private": str(priv)})(), stdout=buf)
    out = buf.getvalue()
    check("reports: read" in out and not re.search(r"\d\.\d", out) and not re.search(r"20\d\d-\d\d-\d\d", out)
          and "2023-24 | CLN | 1 | " in out, "coverage prints counts only (no decimal, no date, no report value)")
    buf = io.StringIO()
    ff.cmd_coverage(type("A", (), {"rd": str(rd), "main": str(MAIN), "private": str(tmp / "none")})(), stdout=buf)
    check("not read (private files absent)" in buf.getvalue() and not re.search(r"\d\.\d", buf.getvalue()),
          "coverage without the private files counts forecasts only")

    # fit refuses without --reviewed or without the private files
    def run_fit(extra, out):
        with contextlib.redirect_stdout(io.StringIO()):
            ff.main(["fit", "--rd", str(rd), "--main", str(MAIN), "--out", str(out)] + extra)
    check(raises(lambda: run_fit(["--private", str(priv)], tmp / "o0"), SystemExit) and not (tmp / "o0").exists(),
          "fit refuses without --reviewed")
    log_gaps(rd, set(days), skip={dt.date(2025, 3, 2)})
    check(raises(lambda: run_fit(["--private", str(priv), "--reviewed"], tmp / "o0"), SystemExit)
          and not (tmp / "o0").exists(), "fit refuses while a fit season's snowfall pull is unfinished (one run-day "
                                         "neither stored nor logged as a gap)")
    buf = io.StringIO()
    ff.cmd_coverage(type("A", (), {"rd": str(rd), "main": str(MAIN), "private": str(priv)})(), stdout=buf)
    check("  2024-25 | 181 | 0 | 180 | 1" in buf.getvalue() and "  2023-24 | 182 | 8 | 174 | 0" in buf.getvalue(),
          "coverage prints each season's snowfall run-days: expected, stored, logged gaps, unaccounted")
    log_gaps(rd, set(days))
    check(raises(lambda: run_fit(["--private", str(tmp / "none"), "--reviewed"], tmp / "o0"), SystemExit)
          and not (tmp / "o0").exists(), "fit refuses when the private files are absent")
    run_fit(["--private", str(priv), "--reviewed"], tmp / "o1")
    run_fit(["--private", str(priv), "--reviewed"], tmp / "o2")
    f1 = sorted(p.relative_to(tmp / "o1") for p in (tmp / "o1").rglob("*") if p.is_file())
    f2 = sorted(p.relative_to(tmp / "o2") for p in (tmp / "o2").rglob("*") if p.is_file())
    check(f1 == f2 and len(f1) >= 8 and all((tmp / "o1" / p).read_bytes() == (tmp / "o2" / p).read_bytes() for p in f1),
          "fit (CLI, thin synthetic archive): same inputs, byte-identical output")

    # byte-identical on a full recipe, and nothing per row in the outputs
    res_a = [ff.recipe(synth(days=24), n, s, synth(days=10, seasons=ff.DESC_SEASONS)) for n, s in ff.SETS]
    res_b = [ff.recipe(synth(days=24), n, s, synth(days=10, seasons=ff.DESC_SEASONS)) for n, s in ff.SETS]
    ff.write_outputs(tmp / "r1", res_a, "t", {("2023-24", "x"): 3})
    with contextlib.redirect_stdout(io.StringIO()):
        ff.write_outputs(tmp / "r2", res_b, "t", {("2023-24", "x"): 3})
    g1 = sorted(p.relative_to(tmp / "r1") for p in (tmp / "r1").rglob("*") if p.is_file())
    check(g1 and all((tmp / "r1" / p).read_bytes() == (tmp / "r2" / p).read_bytes() for p in g1),
          "same inputs, byte-identical output (four sets, every file)")
    allout = "".join((tmp / "r1" / p).read_text() for p in g1)
    man = json.loads((tmp / "r1" / "manifest.json").read_text())
    check(not re.search(r"20\d\d-\d\d-\d\d", allout) and set(man["files"]) == {p.as_posix() for p in g1 if p.as_posix() != "manifest.json"},
          "fit outputs hold no row (no date anywhere) and a sha256 manifest of every file")
    check({r["set"]: r["seasons"] for r in res_a} == {"all": list(ff.FIT_SEASONS),
                                                      "minus-2023-24": ["2022-23", "2024-25", "2025-26"],
                                                      "minus-2024-25": ["2022-23", "2023-24", "2025-26"],
                                                      "minus-2025-26": ["2022-23", "2023-24", "2024-25"]},
          "cross-fitting: four sets, all four seasons and each batch 2 season removed")
    ec = list(csv.DictReader(open(tmp / "r1" / "errors.csv")))
    check({(e["set"], e["rung"]) for e in ec if e["kind"] == "left-out"} == {(n, r_) for n, _ in ff.SETS for r_ in ff.RUNGS}
          and {e["season"] for e in ec if e["kind"] == "description"} == set(ff.DESC_SEASONS),
          "error table: every candidate by season in every set; description on 2020-21 and 2021-22")

    # apply: the packet block only, the set that never saw the season
    setf = tmp / "r1" / "sets" / "minus-2024-25.json"
    picks = tmp / "picks.csv"
    write_csv(picks, ["replay_id", "season", "region"], [["R90", "2024-25", "Utah"]])
    packet = json.loads((FIX / "packet_block.json").read_text())
    s_ = json.loads(setf.read_text())
    got = ff.apply_rows(ff.read_block(packet), s_, {"R90": "2024-25"})
    bare = ff.apply_rows(ff.read_block({ff.PACKET_BLOCK_KEY: packet[ff.PACKET_BLOCK_KEY]}), s_, {"R90": "2024-25"})
    junk = dict(packet, text="other words", other={"blend": [9]})
    check(got == bare == ff.apply_rows(ff.read_block(junk), s_, {"R90": "2024-25"}) and len(got) == 4,
          "apply reads the packet block only (other packet content changes nothing; a row with no N gives none)")
    bad = copy.deepcopy(packet)
    bad[ff.PACKET_BLOCK_KEY]["rows"][0]["issue_date"] = "2025-01-01"
    check(raises(lambda: ff.read_block(bad), SystemExit) and raises(lambda: ff.read_block({"text": "x"}), SystemExit),
          "apply refuses a block outside the schema (an extra field such as a date) or a packet without one")
    check(raises(lambda: ff.apply_rows(ff.read_block(packet), json.loads((tmp / "r1" / "sets" / "all.json").read_text()),
                                       {"R90": "2024-25"}), SystemExit)
          and raises(lambda: ff.apply_rows(ff.read_block(packet), s_, {}), SystemExit),
          "apply refuses a set that saw the row's season, and a row whose season is unknown")
    all_set = json.loads((tmp / "r1" / "sets" / "all.json").read_text())
    other = json.loads((tmp / "r1" / "sets" / "minus-2023-24.json").read_text())
    check(all(raises(lambda s=s: ff.apply_rows(ff.read_block(packet), cs, {"R90": s}), SystemExit)
              for s in ("2024/25", "2024-2025", " 2024-25", "2024-25 ", "2019-20", "2022-23", "2020-21", "", "2024-26")
              for cs in (s_, all_set, other)),
          "apply fails closed: a malformed season ('2024/25', '2024-2025', ' 2024-25') or one outside batch 2 is refused "
          "with every set, the all-seasons one included")
    forged = dict(s_, seasons=["2022-23", "2023-24"])
    check(raises(lambda: ff.apply_rows(ff.read_block(packet), other, {"R90": "2024-25"}), SystemExit)
          and raises(lambda: ff.apply_rows(ff.read_block(packet), forged, {"R90": "2024-25"}), SystemExit)
          and raises(lambda: ff.apply_rows(ff.read_block(packet), dict(s_, set="all"), {"R90": "2024-25"}), SystemExit)
          and len(ff.apply_rows(ff.read_block(packet), s_, {"R90": "2024-25"})) == 4,
          "apply takes only the set fitted on exactly the four fit seasons minus the row's season")
    lead2 = [x for x in got if x[2] == 2]
    check(all(x[ff.APPLY_COLS.index("nbm_pair")] == "no" and x[ff.APPLY_COLS.index("n_offset_h")] == 1 for x in lead2)
          and all(x[ff.APPLY_COLS.index("nbm_pair")] == "yes" for x in got if x[2] == 1),
          "apply: the offset lead-2 row is no NBM pair; the exact lead-1 row is")
    lead2f = [x for x in lead2 if x[3] == "formula"][0]
    check(s_["rung"] != "F3" or lead2f[ff.APPLY_COLS.index("f3_fallback")] == "yes",
          "apply: the one-member lead-2 row falls back to F2 when the rung is F3")
    out_csv = tmp / "apply.csv"
    with contextlib.redirect_stdout(io.StringIO()):
        ff.main(["apply", "--packet", str(FIX / "packet_block.json"), "--coef", str(setf), "--picks", str(picks),
                 "--out", str(out_csv)])
    ar = list(csv.DictReader(open(out_csv)))
    odds = [float(x[k]) for x in ar for k in ("odds_6", "odds_12", "odds_18") if x[k] not in ("", "–")]
    check(len(ar) == 4 and {x["form"] for x in ar} == {"formula", "F0"} and all(0.05 <= o <= 0.95 for o in odds),
          "apply (CLI): formula and F0 rows, odds within 5 to 95%")

# ================================================================ diagnose (PLAN §9, "Tests before any result is read")
# Synthetic rows, archive, private record, live file and replay-data folder only. S1 (step 2) is tested further down.
check(ff.cell_of(2.99) is None and ff.cell_of(3.00) == "M" and ff.cell_of(5.99) == "M" and ff.cell_of(6.00) == "B6"
      and ff.cell_of(11.99) == "B6" and ff.cell_of(12.00) == "B12" and ff.cell_of(40.0) == "B12",
      "diagnose: edges 2.99 none, 3.00 and 5.99 M, 6.00 and 11.99 B6, 12.00 B12")

# cell counts on a fixture equal range_table's band counts (P = N, bands not merged)
big_rows = synth(seed=5, days=70)
for x in big_rows:
    x["cell"] = ff.cell_of(x["n_in"])
tab = ff.range_table([(x["n_in"], x["R"], x["lead"], x["block"]) for x in big_rows])
same_counts = True
for lead in ff.LEADS:
    for cell, band in (("M", "3-6"), ("B6", "6-12"), ("B12", "12+")):
        e = tab["bands"][str(lead)][band]
        xs = [x for x in big_rows if x["lead"] == lead and x["cell"] == cell]
        same_counts &= (not e["short"] and e["members"] == [f"lead {lead} {band}"]
                        and (len(xs), len({x["block"] for x in xs})) == (e["rows"], e["blocks"]))
check(same_counts, "diagnose: cell counts (rows, blocks) on a fixture equal range_table's band counts")

# a site cell resamples its region's blocks (§8's blocks: a day is wet if any site of the region is)
mk = lambda site, day, n: {"site": site, "region": ff.REGION[site], "lead": 1, "day": dt.date(2024, 1, day),  # noqa: E731
                           "season": "2023-24", "n_in": n, "n_exact": True, "R": 7.0, "cell": ff.cell_of(n)}
reg = [mk("STORM", 1, 7.0), mk("CABTP", 1, 0.0), mk("STORM", 2, 0.5), mk("CABTP", 2, 5.0), mk("STORM", 3, 8.0),
       mk("CABTP", 3, 0.0)]
ff.assign_blocks(reg)
its = [x for x in ff.a_items(reg) if x["site"] == "STORM" and x["cell"] == "B6"]
check(len(its) == 2 and len({x["unit"] for x in its}) == 1 and its[0]["unit"].startswith("Colorado|"),
      "diagnose: a site cell resamples its region's blocks (Steamboat's two B6 days, dry between at Steamboat but wet "
      "at Winter Park, are one unit)")


def items(n, blocks, q=1.0, season="2023-24", f=8.0):
    return [{"F": f, "R": f * q, "unit": f"b{i % blocks}", "season": season, "offset": False} for i in range(n)]


check(ff.label_of(19, 19, (1.3, 1.5)) == "counts only" and ff.label_of(39, 39, (1.3, 1.5)) == "none"
      and ff.label_of(40, 19, (1.3, 1.5)) == "none" and ff.label_of(40, 20, (1.3, 1.5)) == "low"
      and ff.label_of(40, 20, (0.5, 0.89)) == "high" and ff.label_of(40, 20, (0.9, 1.1)) == "level"
      and ff.label_of(40, 20, (0.85, 1.2)) == "not separable" and ff.label_of(40, 20, (1.10, 1.4)) == "not separable",
      "diagnose: 19 rows print counts only, 39 rows or 19 blocks no label; low above 1.10, high below 0.90, level inside")
c19 = ff.cell_stats(items(19, 19), 6.0)
c20 = ff.cell_stats(items(20, 20), 6.0)
check(set(c19) == {"rows", "units", "offset"} and "median" in c20 and c20["ci"] is not None,
      "diagnose: a cell under 20 rows gets counts only (no statistic is computed); at 20 the statistics print")
sc_items = (items(10, 3, 1.2, "2022-23") + items(10, 3, 1.3, "2023-24") + items(10, 3, 1.25, "2024-25")
            + items(9, 9, 0.5, "2025-26"))
s_ok = ff.season_check(sc_items)
s_blk = ff.season_check(sc_items[:30] + items(12, 2, 0.5, "2025-26"))
s_bad = ff.season_check(items(10, 3, 1.2, "2022-23") + items(10, 3, 1.3, "2023-24") + items(10, 3, 0.95, "2024-25"))
check(s_ok["passes"] and "2025-26" not in s_ok["counting"] and s_blk["passes"] and "2025-26" not in s_blk["counting"]
      and not s_bad["passes"] and s_bad["under"] == ["2024-25"] and len(s_bad["counting"]) == 3,
      "diagnose: a season of 9 rows or 2 blocks does not count; three counting seasons with one under 1.00 fail")
check(not ff.season_check(items(10, 3, 1.2, "2022-23") + items(10, 3, 1.3, "2023-24"))["passes"],
      "diagnose: two counting seasons cannot pass the season check")


def vc(labels, passes=True):
    return [{"cell": f"c{i}", "label": lab, "season_passes": passes} for i, lab in enumerate(labels)]


check(ff.name_outcome(vc(["none"] * 10))[0] == 4 and ff.name_outcome(vc(["counts only"] * 10))[0] == 4
      and ff.name_outcome(vc(["none"] * 5 + ["counts only"] * 5))[0] == 4,
      "diagnose: ten unlabelled cells name outcome 4, not 1")
check(ff.name_outcome(vc(["level"] + ["none"] * 9)) == (1, ["c0"])
      and ff.name_outcome(vc(["high", "not separable"] + ["none"] * 8)) == (1, ["c0"])
      and ff.name_outcome(vc(["not separable"] * 10))[0] == 4,
      "diagnose: outcome 1 needs a cell ruling a shortfall out (level or high) and names only those cells")
check(ff.name_outcome(vc(["low", "level"] + ["none"] * 8)) == (2, ["c0"])
      and ff.name_outcome(vc(["low"] * 4 + ["none"] * 6))[0] == 2
      and ff.name_outcome(vc(["low", "level"] + ["none"] * 8, passes=False)) == (1, ["c1"])
      and ff.name_outcome(vc(["low"] + ["none"] * 9, passes=False))[0] == 4,
      "diagnose: one to four lows passing the season check name outcome 2; a low failing it counts as no low")
check(ff.name_outcome(vc(["low"] * 5 + ["none"] * 5))[0] == 3
      and ff.name_outcome(vc(["level"] * 10), reproduced=False)[0] == 3,
      "diagnose: five or more lows, or a reproduction mismatch, name outcome 3")
five_lows = vc(["low"] * 5 + ["none"] * 5, passes=False)
five_lows[0]["season_passes"] = True
check(ff.name_outcome(five_lows) == (2, ["c0"]) and ff.name_outcome(vc(["low"] * 5 + ["none"] * 5, passes=False))[0] == 4
      and ff.name_outcome(vc(["low"] * 5 + ["none"] * 5, passes=False) + vc(["level"]))[0] == 1,
      "diagnose: a low counts only after the season check, for outcome 3's five too (five lows with one passing name "
      "2; five with none passing and nothing ruled out name 4)")
rec10, _ = ff.cell_record("A", "x", "ALTA", "lead 1", "B6", "", items(10, 3, 0.5), season=ff.season_check(items(10, 3, 0.5)))
rec20, _ = ff.cell_record("A", "x", "ALTA", "lead 1", "B6", "", items(20, 5, 0.5), season=ff.season_check(items(20, 5, 0.5)))
check(rec10["season_under"] == rec10["season_counting"] == rec10["season_check"] == "" and rec20["season_under"] == "1",
      "diagnose: a cell under 20 rows prints no season result (a 10-row season under 1.00 would show its median's side)")
check(ff.pct_in(0, 0, 1, 30) is None and ff.yes_no(None) == "unavailable" and ff.yes_no(False) == "NO",
      "diagnose: a bound on 0 rows is unavailable, not yes")
ct_due = [{"site": "CLN", "lead_key": "lead 1", "season": "2026-27", "cell": c, "R": r, "unit": u}
          for c, r, u in ((None, 1.0, "u1"), (None, None, "u1"), ("B6", 7.0, "u2"), ("B6", None, "u3"))]
ct = ff.count_table([x for x in ct_due if x["R"] is not None], ct_due, "units")
check("CLN | lead 1 | 2026-27 | 4 (2) | B6 | 2 of 4 | 1 of 2 | 1 | 1 | 1: 1" in ct
      and "all | lead 1 | all | 4 (2) | M | 0 of 4 | 0 of 0 | 0 | 0 | none" in ct,
      "diagnose --check: pools B and C keep season, and each cell prints over all rows due (rows under 3\" included) "
      "with its missing-truth count")
units_ = {f"b{i}": [1.0 + (i % 7) / 10] for i in range(30)}
check(ff.boot_median(units_) == ff.boot_median(units_), "diagnose: one seed, one interval")


# ---------------------------------------------------------------- diagnose: a synthetic world on disk
def synth_world(root, amounts_seed=1, bowl_every=1, sentinel=True):
    """research-data (asnow 2023-24, rendezvous-bowl), main (obs.json, live files), private, replay-data."""
    rng = random.Random(21)
    rdw, mainw, privw, rpw = root / "rd", root / "main", root / "private", root / "replay"
    days = [dt.date(2024, 1, 5) + i * D1 for i in range(50)]
    mult = {(d_, s): rng.choice([0, 0, 0.5, 1, 1.5, 2, 2.5, 3, 4]) for d_ in days for s in ff.SITES}
    arows = []
    for d_ in days:
        for site in ff.SITES:
            for a_, b_ in sorted(ff.N_PERIODS, key=lambda p: (p[1], p[0])):
                v = (b_ - a_) * 0.004 * mult[(d_, site)]
                arows.append([d_.isoformat(), "06", site, a_, b_, b_ - a_, "", "", f"{v:.6f}", "m", "1.0"])
    write_csv(rdw / "blend" / "asnow" / "2023-24.csv",
              ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end",
               "asnow", "units", "grid_km"], arows)
    morn = sorted({d_ + i * D1 for d_ in days for i in range(4)})
    write_csv(rdw / "rendezvous-bowl" / "rb_daily.csv", ["date", "bowl_in", "raymer_in", "midmtn_in", "base_in"],
              [[m.isoformat(), str((m.day % 7) * 2) if i % bowl_every == 0 else "", "", "", ""]
               for i, m in enumerate(morn)])
    ra = random.Random(amounts_seed)
    co, wu = [], []
    for m in morn:
        for site in ff.SITES:
            name = ff.rp.RESORT_NAME[site]
            est = "yes" if (m.day + len(name)) % 11 == 0 else "no"
            amt = 777 if (sentinel and site == "CLN" and m == dt.date(2024, 1, 20)) else ra.randint(0, 16)
            (wu if ff.REGION[site] in ("Utah", "Jackson") else co).append([name, m.isoformat(), str(amt), est])
    write_csv(privw / "resort_daily_snow.csv", ["resort", "date", "snow_in", "estimated"], co)
    write_csv(privw / "resort_daily_snow_wy_ut.csv", ["resort", "date", "snow_in", "estimated"], wu)
    (mainw / "pipeline").mkdir(parents=True, exist_ok=True)
    (mainw / "pipeline" / "obs.json").write_bytes((MAIN / "pipeline" / "obs.json").read_bytes())
    (mainw / "live").mkdir(parents=True, exist_ok=True)
    fc_head = ("issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,"
               "snow_to,pw_ml,pw_lo,pw_hi,method,writer")
    live_rows = ["2024-01-09,CLN,2024-01-09,2024-01-09,0.6,0.3,0.9,7,medium,system,x,4,11,2024-01-10,2024-01-10,,,,,",
                 "2024-01-09,STORM,2024-01-09,2024-01-09,0.6,0.3,0.9,8,medium,system,x,,,2024-01-10,2024-01-10,,,,,"]
    (mainw / "live" / "forecasts.csv").write_text("# synthetic\n" + fc_head + "\n" + "\n".join(live_rows) + "\n",
                                                  encoding="utf-8")
    (mainw / "live" / "reported.csv").write_text(
        "# synthetic\nresort,morning,snow_24h,kind,window,swe_24h\nalta,2024-01-10,9,reported,report,\n",
        encoding="utf-8")
    pk_head = ["replay_id", "set", "region", "issue_date", "season", "stratum", "blend_p50_in", "blend_site",
               "qmd_cycle", "core_cycle", "in_sample", "cases_excluded", "trigger"]
    write_csv(rpw / "replay" / "picks.csv", pk_head,
              [["R01", "main", "Utah", "2024-01-09", "2023-24", "storm", "", "", "06", "07", "no", "", ""],
               ["R02", "main", "Colorado", "2024-01-20", "2023-24", "storm", "", "", "06", "07", "no", "", ""],
               ["R03", "surprise", "Utah", "2024-01-25", "2023-24", "light", "", "", "06", "07", "no", "", ""]])
    rf_head = ["replay_id", "issued", "site", "start", "end", "water_ml", "water_lo", "water_hi", "snow_ml", "conf",
               "source", "note", "snow_lo", "snow_hi", "snow_from", "snow_to", "method", "inputs"]
    rrow = lambda rid, site, ml, a_, b_: [rid, "day 0", site, f"day {a_ - 1}", f"day {b_ - 1}", "", "", "", ml,  # noqa: E731
                                          "", "replay", "", "1", "20", f"day {a_}", f"day {b_}", "pb", "replay-v1"]
    write_csv(rpw / "replay" / "forecasts.csv", rf_head,
              [rrow("R01", "CLN", "7", 1, 1), rrow("R01", "CLN", "9", 2, 3), rrow("R02", "STORM", "6.5", 1, 1),
               rrow("R02", "CABTP", "2", 1, 1), rrow("R03", "CLN", "13", 1, 1), rrow("R03", "CLN", "13", 2, 3)])
    write_csv(rpw / "replay" / "leak" / "R01.csv", ["replay_id", "recognised"], [["R01", "no"]])
    write_csv(rpw / "batch2" / "picks.csv", pk_head,
              [["B01", "batch2", "Jackson", "2024-02-01", "2023-24", "storm", "", "", "06", "07", "no", "", ""],
               ["B02", "batch2", "Utah", "2024-01-30", "2023-24", "storm", "", "", "06", "07", "yes", "", ""]])
    b2 = []
    for rid, sites in (("B01", ("JHRV", "GTFM")), ("B02", ("CLN",))):
        for site in sites:
            b2 += [rrow(rid, site, "8", 1, 1), rrow(rid, site, "12.5", 2, 3)]
    write_csv(rpw / "batch2" / "forecasts.csv", rf_head, b2)
    fr_head = ["replay_id", "site", "lead", "snow_from", "snow_to", "snow_ml", "snow_lo", "snow_hi", "source", "method",
               "set", "rung", "nbm_pair", "n_offset_h", "clock_status", "f3_fallback", "band"]
    frows, base = [], []
    for rid, day0, sites in (("B01", dt.date(2024, 2, 1), ("JHRV", "GTFM")), ("B02", dt.date(2024, 1, 30), ("CLN",))):
        for site in sites:
            for lead, (a_, b_) in ((1, (1, 1)), (2, (2, 3))):
                frows.append([rid, site, lead, f"day {a_}", f"day {b_}", "7", "3", "12", "replay-formula", "f",
                              "minus-2023-24", "F2", "yes" if lead == 1 else "no", "0", "confirmed", "no", "6-12"])
            for k in (1, 2, 3):
                base.append([rid, "", day0.isoformat(), site, "snow_morning", (day0 + k * D1).isoformat(), "06", "",
                             "", "", "0", "7.5", "", "", ""])
    write_csv(rpw / "batch2" / "formula_rows.csv", fr_head, frows)
    write_csv(rpw / "batch2" / "baseline.csv", ff.rp.BASE_COLS, base)
    write_csv(rpw / "batch2" / "leak.csv", ff.rp.LEAK2_COLS,
              [["B01", "", "", "", "nothing", "", "", ""], ["B02", "", "", "", "nothing", "", "", ""]])
    return rdw, mainw, privw, rpw


def diag_args(rdw, mainw, privw, rpw, **kw):
    a = {"rd": str(rdw), "replay": str(rpw), "main": str(mainw), "private": str(privw), "check": False,
         "reviewed": False, "out": None, "s1": False}
    a.update(kw)
    return type("A", (), a)()


def publish_like(d, rpw):
    """Write formula/summary.md's "Rows left out" as formula-v1 would have for this fixture."""
    write_text_ = "# fit\n\n## Rows left out (counts)\n\n| season | reason | rows |\n|---|---|---|\n" + "".join(
        f"| {s} | {r} | {n} |\n" for (s, r), n in sorted(d["why"].items())) + "\n## Set `all`\n"
    (rpw / "formula").mkdir(parents=True, exist_ok=True)
    (rpw / "formula" / "summary.md").write_text(write_text_, encoding="utf-8")


def as_published(d):
    """Point the bound (1) constants at the fixture, so the run goes past the reproduction stop."""
    pub = {}
    for lead in ff.LEADS:
        pub[lead] = {}
        for c in ff.CELL_NAMES:
            xs = [x for x in d["fit"] if x["lead"] == lead and x["cell"] == c]
            pub[lead][c] = (len(xs), len({x["block"] for x in xs}))
    l1 = [x for x in d["fit"] if x["lead"] == 1]
    b6 = [x["R"] / x["n_in"] for x in l1 if x["cell"] == "B6"]
    return {"F0_PUBLISHED": pub, "F0_B6_MEDIAN": f"{ff.med(b6):.2f}",
            "BIG_LEAD1": (sum(1 for x in l1 if x["cell"] in ("B6", "B12")), len(l1))}


DATE_RE = re.compile(r"20\d\d-\d\d-\d\d")
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    rdw, mainw, privw, rpw = synth_world(tmp / "w1")
    a0 = diag_args(rdw, mainw, privw, rpw)
    d1 = ff.diag_data(a0, ff.read_reports(privw))
    publish_like(d1, rpw)
    d1 = ff.diag_data(a0, ff.read_reports(privw))

    # refusals
    def refused(**kw):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ff.cmd_diagnose(diag_args(rdw, mainw, privw, rpw, **kw), stdout=io.StringIO())
        except SystemExit:
            return True
        return False
    check(refused() and refused(out=str(tmp / "x0")) and not (tmp / "x0").exists(),
          "diagnose: the run refuses without --reviewed (nothing written)")
    check(refused(check=True, private=str(tmp / "none")) and refused(reviewed=True, out=str(tmp / "x1"),
                                                                     private=str(tmp / "none"))
          and not (tmp / "x1").exists(), "diagnose: --check and the run both refuse without private/")
    check(refused(check=True, reviewed=True, out=str(tmp / "x2")) and not (tmp / "x2").exists(),
          "diagnose: one mode at a time")

    # changing R never moves a row's cell
    rdw2, mainw2, privw2, rpw2 = synth_world(tmp / "w2", amounts_seed=99)
    publish_like(d1, rpw2)
    d2 = ff.diag_data(diag_args(rdw2, mainw2, privw2, rpw2), ff.read_reports(privw2))
    k1 = {(x["site"], x["day"], x["lead"]): x["cell"] for x in d1["due"]}
    k2 = {(x["site"], x["day"], x["lead"]): x["cell"] for x in d2["due"]}
    r_moved = any(x["R"] != y["R"] for x, y in zip(d1["fit"], d2["fit"]))
    check(k1 == k2 and r_moved and any(v == "B6" for v in k1.values()) and any(v == "M" for v in k1.values()),
          "diagnose: changing R never moves a row's cell (cells are set by the forecast alone)")

    # --check: counts only, and the same counts whatever the amounts
    def check_text(args):
        buf = io.StringIO()
        ff.cmd_diagnose(args, stdout=buf)
        return buf.getvalue()
    t1 = check_text(diag_args(rdw, mainw, privw, rpw, check=True))
    t2 = check_text(diag_args(rdw2, mainw2, privw2, rpw2, check=True))
    strip = lambda t: [x for x in t.splitlines() if "rounds to" not in x and not x.startswith(("Reproduction",  # noqa: E731
                                                                                                  "Outside a bound"))]
    check(strip(t1) == strip(t2) and "## Bounds" in t1 and "(6) Jackson lead 1" in t1,
          "diagnose --check: the same output whatever the reported amounts (no statistic of R is printed), "
          "apart from the bound (1) median's yes or no")
    check(not re.search(r"\d\.\d", t1.replace(ff.F0_B6_MEDIAN, "")) and not DATE_RE.search(t1) and "777" not in t1
          and not re.search(r"(?i)median q|mean q|90%|\[\d", t1),
          "diagnose --check prints no quantile, mean, share or interval (no decimal number), no date, no amount")
    check("Reproduction (bound 1): NO" in t1, "diagnose --check: the fixture does not reproduce formula-v1 (bound 1 "
                                             "says no)")

    # the run stops on a reproduction mismatch (outcome 3), then runs once the bounds are the fixture's
    check(refused(reviewed=True, out=str(tmp / "o3"))
          and "Outcome 3" in (tmp / "o3" / "summary.md").read_text(encoding="utf-8")
          and sorted(p.name for p in (tmp / "o3").iterdir()) == ["summary.md"],
          "diagnose: a reproduction mismatch stops the run (outcome 3; nothing else is computed)")
    saved = {k: getattr(ff, k) for k in ("F0_PUBLISHED", "F0_B6_MEDIAN", "BIG_LEAD1")}
    for k, v in as_published(d1).items():
        setattr(ff, k, v)
    t1b = check_text(diag_args(rdw, mainw, privw, rpw, check=True))
    check("Reproduction (bound 1): yes" in t1b, "diagnose --check: bound 1 says yes when the counts and the left-out "
                                               "table match")

    def run_to(out):
        with contextlib.redirect_stdout(io.StringIO()):
            ff.cmd_diagnose(diag_args(rdw, mainw, privw, rpw, reviewed=True, out=str(out)), stdout=io.StringIO())
    run_to(tmp / "o1")
    run_to(tmp / "o2")
    g1 = sorted(p.name for p in (tmp / "o1").iterdir())
    check(g1 == ["bounds.txt", "cells.csv", "manifest.json", "script.sha256", "summary.md"]
          and all((tmp / "o1" / p).read_bytes() == (tmp / "o2" / p).read_bytes() for p in g1),
          "diagnose: one seed, byte-identical output (every file)")
    man = json.loads((tmp / "o1" / "manifest.json").read_text(encoding="utf-8"))
    check(set(man["files"]) == set(g1) - {"manifest.json"} and b"\r\n" not in (tmp / "o1" / "summary.md").read_bytes(),
          "diagnose: a sha256 manifest of every file; files written with LF line ends")
    summ = (tmp / "o1" / "summary.md").read_text(encoding="utf-8")
    cells = list(csv.DictReader(open(tmp / "o1" / "cells.csv", encoding="utf-8")))
    texts = summ + (tmp / "o1" / "cells.csv").read_text(encoding="utf-8") + (tmp / "o1" / "bounds.txt").read_text(
        encoding="utf-8")
    check(not DATE_RE.search(texts) and "777" not in texts,
          "diagnose: no date pattern or private per-row value in the output (an Alta morning of 777\" never shows)")
    thin_ok = all(r["median_q"] == "" and r["ci_lo"] == "" and r["q90"] == "" for r in cells if int(r["rows"]) < 20)
    fat = [r for r in cells if int(r["rows"]) >= 20 and r["label"] != "counts only"]
    check(thin_ok and fat and all(r["median_q"] and (r["ci_lo"] or int(r["units"]) < 2) for r in fat)
          and any(r["ci_lo"] for r in fat),
          "diagnose: a cell under 20 rows prints counts only; 20+ rows print the median Q and its interval (none from "
          "one unit)")
    verd = [r for r in cells if r["pool"] == "A" and r["set"] == "archive raw NBM" and r["cell"] == "B6"
            and r["scope"] in ff.VERDICT_SITES]
    other_lab = {r["label"] for r in cells if r not in verd}
    check(len(verd) == 10 and all(bool(r["season_check"]) == (int(r["rows"]) >= 20) for r in verd)
          and other_lab <= {"description", "counts only"},
          "diagnose: labels only on pool A's B6 cells at the five verdict sites and two leads (ten cells)")
    vrows = {r["scope"] + " " + r["lead"]: int(r["rows"]) for r in verd}
    vline = {m.group(1): m.group(2) for m in re.finditer(r"^\| (\S+ lead \d) \| [^|]+ \| (\w+) \|$", summ, re.M)}
    check(len(vline) == 10 and any(n < 20 for n in vrows.values())
          and all((vline[k] == "unavailable") == (n < 20) for k, n in vrows.items()),
          "diagnose: the summary's verdict table shows no season result for a cell under 20 rows (unavailable, "
          "not fails)")
    check("## Outcome (pool A): 4" in summ, "diagnose: the thin fixture (one season, no label) names outcome 4")
    one_season = [r for r in cells if r["set"] == "archive raw NBM, one season (description)"]
    full_of = {(r["scope"], r["lead"], r["cell"]): r["rows"] for r in cells if r["set"] == "archive raw NBM"}
    check(one_season and all(int(r["rows"]) >= 20 and r["seasons"] == "2023-24" and r["median_q"]
                             and full_of[(r["scope"], r["lead"], r["cell"])] == r["rows"] for r in one_season),
          "diagnose: a season with 20+ rows in a pool A site cell prints its own description")
    by_set = {}
    for r in cells:
        if r["scope"] == "JHRV" and r["set"].startswith("archive raw NBM, "):
            by_set.setdefault(r["set"], {})[(r["lead"], r["cell"])] = (r["rows"], r["units"])
    check(by_set["archive raw NBM, headline on the Bowl's rows"] == by_set["archive raw NBM, Rendezvous Bowl target"],
          "diagnose: Jackson's headline line beside the Bowl runs on exactly the Bowl's rows")
    check(": unavailable" in t1 and "(3) 2020-21 CLN lead 1: gaps 0 of 0 rows due, under 40%: unavailable" in t1,
          "diagnose --check: a gap check on 0 rows due says unavailable")

    # pools: a live and a replay row on one site and morning stay in separate tables; no surprise-set row enters
    live_cln = [r for r in cells if r["pool"] == "B" and r["scope"] == "CLN"]
    b1_cln = [r for r in cells if r["pool"] == "C" and r["set"] == "batch 1 forecaster (main set)" and r["scope"] == "CLN"]
    check([(r["lead"], r["cell"], r["rows"]) for r in live_cln] == [("lead 1", "B6", "1")]
          and sum(int(r["rows"]) for r in b1_cln) == len([x for x in d1["C"]["batch 1 forecaster (main set)"][0]
                                                          if x["site"] == "CLN"]),
          "diagnose: a live and a replay row on one site and morning stay in separate tables")
    c1 = d1["C"]["batch 1 forecaster (main set)"]
    check(len(c1[1]) == 4 and not any(x["F"] == 13.0 for x in c1[1]),
          "diagnose: no surprise-set row enters pool C (its 13\" rows are absent)")
    check(any("data row 2: STORM" in line for line in summ.splitlines()) and ff.COMPARE_DROPPED in summ,
          "diagnose: the live row with no snow range is listed (row number, no date), never in a cell; the compare-stake "
          "line is dropped and says why")
    nbm = d1["C"]["batch 2 raw NBM"][1]
    check(sorted((x["site"], x["lead_key"]) for x in nbm) == [("CLN", "lead 1"), ("GTFM", "lead 1"), ("JHRV", "lead 1")],
          "diagnose: batch 2's raw NBM rows are exact-tiling pairs only (offset lead-2 rows have no NBM value)")
    check(all(ff.LEAK_CAVEAT.split(":")[0] in r["note"] for r in cells if r["pool"] == "C" and "forecaster" in r["set"])
          and any("sensitivity rows" in r["set"] for r in cells),
          "diagnose: the leak caveat is on every forecaster line, and its sensitivity rows print again")

    # bound 6: a Bowl record on under 80% of Jackson's rows makes its target line counts only
    rdw3, mainw3, privw3, rpw3 = synth_world(tmp / "w3", bowl_every=3)
    publish_like(d1, rpw3)
    with contextlib.redirect_stdout(io.StringIO()):
        ff.cmd_diagnose(diag_args(rdw3, mainw3, privw3, rpw3, reviewed=True, out=str(tmp / "o4")), stdout=io.StringIO())
    bowl_rows = [r for r in csv.DictReader(open(tmp / "o4" / "cells.csv", encoding="utf-8"))
                 if r["set"].endswith("Rendezvous Bowl target")]
    check(bowl_rows and all(r["label"] == "counts only" and "under 80%" in r["note"] for r in bowl_rows)
          and all(r["label"] != "counts only" or int(r["rows"]) < 20 or r["note"] for r in bowl_rows),
          "diagnose: Jackson's Bowl line is counts only when the Bowl record covers under 80% of its rows")
    # S1 (step 2) through the CLI on the same world: counts-only fold sizes, refusals, and the flag equal to step 1's
    s1c1 = check_text(diag_args(rdw, mainw, privw, rpw, check=True, s1=True))
    s1c2 = check_text(diag_args(rdw2, mainw2, privw2, rpw2, check=True, s1=True))
    check(s1c1 == s1c2 and "JHRV | 2 | 2023-24 |" in s1c1 and not re.search(r"\d\.\d", s1c1)
          and not DATE_RE.search(s1c1.replace("2022-23 to 2025-26", "")) and "777" not in s1c1
          and not re.search(r"(?i)flagged \|| low|median|interval", s1c1),
          "diagnose --check --s1: fold sizes, counts only (no flag, no decimal, no date), the same whatever the amounts")
    check(refused(reviewed=True, s1=True, out=str(tmp / "s1x")) and not (tmp / "s1x").exists(),
          "diagnose --s1: refused unless step 1's logic names outcome 2 on the same data (this world names 4); "
          "nothing written")
    check(refused(s1=True, out=str(tmp / "s1y")) and refused(reviewed=True, s1=True, out=str(tmp / "s1z"),
                                                             private=str(tmp / "none"))
          and not (tmp / "s1y").exists() and not (tmp / "s1z").exists(),
          "diagnose --s1: refuses without --reviewed and without private/")
    _, verd1 = ff.run_records(d1, ff.bounds(d1)[2])
    same_flag = all(ff.cell_flag([x for x in ff.s1_items(d1, c["site"], c["lead"]) if x["cell"] == "B6"])[1]
                    == c["label"] for c in verd1)
    check(len(verd1) == 10 and same_flag, "S1: cell_flag gives step 1's label on every verdict cell")
    for k, v in saved.items():
        setattr(ff, k, v)


# ================================================================ S1 (PLAN §9 step 2; "Tests before any result is read")
def s1fx(b6=10, blocks=5, n=8.0, r=10.0, m=0, m_n=4.0, m_r=4.5, seasons=ff.FIT_SEASONS, by_season=None):
    """Made-up pool A items of one site and lead: per season `b6` rows at N = n, R = r in `blocks` blocks, and `m`
    M rows at N = m_n, R = m_r. by_season: {season: (r, m_r)} overrides."""
    out = []
    for sn in seasons:
        rr, mr = (by_season or {}).get(sn, (r, m_r))
        out += [{"F": n, "R": rr, "unit": f"{sn}|b{i % blocks}", "season": sn, "cell": ff.cell_of(n),
                 "offset": False} for i in range(b6)]
        out += [{"F": m_n, "R": mr, "unit": f"{sn}|b{i % blocks}", "season": sn, "cell": "M", "offset": False}
                for i in range(m)]
    return out


eps = 1e-9
check(abs(ff.s1_n(3 - eps, 1.8) - 3) < 1e-6 and ff.s1_n(3.0, 1.8) == 3.0
      and abs(ff.s1_n(6 - eps, 1.8) - ff.s1_n(6.0, 1.8)) < 1e-6 and abs(ff.s1_n(6.0, 1.8) - 10.8) < 1e-9
      and abs(ff.s1_n(4.5, 2.0) - 6.75) < 1e-9 and ff.s1_n(2.99, 2.0) == 2.99,
      "S1: continuous at 3\" and 6\" (no step), the ramp between, N unchanged under 3\"")
check(ff.s1_n(12.0, 2.0) == 12.0 and ff.s1_n(30.0, 1.7) == 30.0 and abs(ff.s1_n(11.99, 2.0) - 23.98) < 1e-9,
      "S1: nothing applied at 12\"+")
check(ff.s1_fit(s1fx(r=40.0)) == 2.0 and ff.s1_fit(s1fx(r=1.6)) == 1.0 and ff.s1_fit(s1fx(r=10.0)) == 1.25,
      "S1: s kept in 1.0 to 2.0 on §8's grid (a fit wanting 5.0 reads 2.0, one wanting 0.2 reads 1.0)")
b12 = [{"F": 14.0, "R": 40.0, "unit": "x", "season": "2022-23", "cell": "B12", "offset": False}] * 50
low3 = [{"F": 2.0, "R": 9.0, "unit": "x", "season": "2022-23", "cell": None, "offset": False}] * 50
check(ff.s1_fit(s1fx() + b12 + low3) == ff.s1_fit(s1fx()) == 1.25,
      "S1: B12 rows and rows under 3\" cannot move s (S1 leaves them as they are; the fit reads M and B6 rows)")
tb = ff.t_stat([{"unit": "a", "d": 1.0}] * 3 + [{"unit": "b", "d": -3.0}], interval=False)
check(tb["t"] == -1.0 and tb["rows"] == 4 and tb["blocks"] == 2,
      "S1: T is the mean over blocks of the rows' block means (-1 here; a mean over rows would be 0)")

# the four-season fixture of §9: 10 B6 rows in 5 blocks a season, N 8", R 10": the full cell flags, no fold does
four = ff.s1_cell(s1fx())
check(four["flagged"] and four["label"] == "low" and four["s"] == 1.25 and len(four["folds"]) == 4
      and four["n_flagged"] == 0 and all(f["s"] is None for f in four["folds"]) and four["t_b6"]["t"] == 0
      and four["result"] == "C",
      "S1: four seasons of 10 B6 rows in 5 blocks (N 8\", R 10\") flag the full cell but no fold, and read C, not B")
check(ff.s1_result(1, four["t_b6"], four["t_m"], four["seasons_out"]) == "B",
      "S1: the same T with a flagged fold would read B (so C above comes from the no-fold rule)")

# a fixture that passes: 20 B6 rows (Q 1.25) and 20 M rows (N 4", R 4.5") a season in 8 blocks
pas = ff.s1_cell(s1fx(b6=20, blocks=8, m=20))
check(pas["flagged"] and pas["n_flagged"] == 4 and pas["s"] == 1.25 and all(f["s"] == 1.25 for f in pas["folds"])
      and abs(pas["t_b6"]["t"] + 2.0) < 1e-9 and pas["t_b6"]["ci"][1] < 0 and pas["t_m"]["ci"][0] < 0
      and pas["result"] == "A",
      "S1: every fold flagged and closer than raw NBM on B6 and M reads A (T -2\" on B6)")

# no left-out season in the flag or the fit: the left-out season's rows cannot move its fold
alt = s1fx(b6=20, blocks=8, m=20, by_season={"2025-26": (4.0, 12.0)})      # Q 0.5 there: would fail the season check
f_base, f_alt = ff.s1_fold(s1fx(b6=20, blocks=8, m=20), "2025-26"), ff.s1_fold(alt, "2025-26")
f_other = ff.s1_fold(alt, "2022-23")
check(f_base[0] == f_alt[0] is True and f_base[1] == f_alt[1] and f_base[3] == f_alt[3] == 1.25
      and f_base[2]["counting"] == f_alt[2]["counting"] == ["2022-23", "2023-24", "2024-25"]
      and not f_other[0] and f_other[3] is None,
      "S1: a fold's flag and fit never use its left-out season (changing it moves nothing; kept in, it unflags)")
# a season that would move the fit if read: 2025-26 holds 90 B6 rows wanting s 1.75 and the cell's only M rows
not25 = [s for s in ff.FIT_SEASONS if s != "2025-26"]
lk = ff.s1_cell(s1fx(b6=20, blocks=8, seasons=not25) + s1fx(b6=90, blocks=8, r=14.0, m=20, seasons=("2025-26",)))
f25 = next(f for f in lk["folds"] if f["season"] == "2025-26")
check(lk["s"] == 1.75 and f25["flagged"] and f25["s"] == 1.25 and abs(lk["t_m"]["t"] + 1 / 3) < 1e-9,
      "S1: a fold fits on its training seasons only (s 1.25 left out, 1.75 on all) and its held-out M rows get the "
      "fold's s (T on M -1/3\"; the full-set s would give 0)")
check(ff.s1_fit(s1fx(b6=10, m=100, m_r=6.0)) == 2.0
      and ff.s1_fit([x for x in s1fx(b6=10, m=100, m_r=6.0) if x["cell"] == "B6"]) == 1.25,
      "S1: the fit reads M rows as well as B6 (M rows here pull s to 2.0; B6 alone gives 1.25)")
not22 = [s for s in ff.FIT_SEASONS if s != "2022-23"]
nc = ff.s1_cell(s1fx(b6=5, seasons=("2022-23",)) + s1fx(b6=20, blocks=8, m=20, seasons=not22))
check(nc["flagged"] and [f["season"] for f in nc["folds"]] == not22 and nc["not_out"] == ["2022-23"]
      and [sn for sn, _ in nc["seasons_out"]] == not22 and nc["t_b6"]["rows"] == 60
      and all(f["train_b6"][0] == 45 for f in nc["folds"]),
      "S1: a season that does not count (5 B6 rows) is never left out; its rows train every fold")
unfl = ff.s1_cell(s1fx(r=8.0))
check(not unfl["flagged"] and unfl["s"] is None and unfl["folds"] == [] and unfl["result"] is None,
      "S1: an unflagged cell gets no s and no check")

# the result rule as written
T = lambda t, lo, hi, rows=40, blocks=20: {"t": t, "ci": (lo, hi), "rows": rows, "blocks": blocks}  # noqa: E731
so = lambda *v: [(f"s{i}", {"t": x, "rows": 10, "blocks": 3, "ci": None}) for i, x in enumerate(v)]  # noqa: E731
m_ok = T(-0.1, -0.3, 0.1)
check(ff.s1_result(2, T(-1, -1.5, -0.5), m_ok, so(-1, -0.5, 0.0)) == "A"
      and ff.s1_result(0, T(-1, -1.5, -0.5), m_ok, so(-1, -1, -1)) == "C"
      and ff.s1_result(2, T(-1, -1.5, -0.5), m_ok, so(-1, -1, 0.1)) == "C"
      and ff.s1_result(2, T(-1, -1.5, -0.5), m_ok, so(-1, -1)) == "C"
      and ff.s1_result(2, T(-1, -1.5, -0.5), T(0.2, 0.05, 0.4), so(-1, -1, -1)) == "C"
      and ff.s1_result(2, T(-1, -1.5, -0.5), T(-0.1, -0.3, 0.1, rows=19), so(-1, -1, -1)) == "C"
      and ff.s1_result(2, T(-0.2, -0.5, 0.0), m_ok, so(-1, -1, -1)) == "B"
      and ff.s1_result(2, T(0.3, 0.1, 0.5), m_ok, so(-1, -1, -1)) == "B"
      and ff.s1_result(2, T(-1, -1.5, -0.5, rows=19), m_ok, so(-1, -1, -1)) == "C",
      "S1: A needs T's interval below 0, three or four counting seasons none above 0, and M's interval not wholly above "
      "0; B when T's interval holds 0 or lies above it; zero flagged folds, an unread M line or under 20 rows read C")
why = lambda *a: ff.s1_decide(*a)[1]  # noqa: E731
check(four["why"].startswith("no fold flagged")
      and "under 20 held-out B6 rows" in why(2, T(-1, -1.5, -0.5, rows=19), m_ok, so(-1, -1, -1))
      and why(2, T(-0.2, -0.5, 0.0), m_ok, so(-1, -1, -1)).startswith("T's interval on the held-out B6 rows holds 0")
      and "only 2 counting season(s)" in why(2, T(-1, -1.5, -0.5), m_ok, so(-1, -1))
      and "1 counting season(s) with an estimate above 0" in why(2, T(-1, -1.5, -0.5), m_ok, so(-1, -1, 0.1))
      and "M line cannot be read" in why(2, T(-1, -1.5, -0.5), T(-0.1, -0.3, 0.1, rows=19), so(-1, -1, -1))
      and "wholly above 0" in why(2, T(-1, -1.5, -0.5), T(0.2, 0.05, 0.4), so(-1, -1, -1))
      and why(2, T(-1, -1.5, -0.5), m_ok, so(-1, -1, 0.0)).startswith("T's interval on the held-out B6 rows lies below")
      and all(ff.s1_decide(*a)[0] == ff.s1_result(*a) for a in (
          (0, T(-1, -1.5, -0.5), m_ok, so(-1, -1, -1)), (2, T(-1, -1.5, -0.5), m_ok, so(-1, -1, 0.1)),
          (2, T(-0.2, -0.5, 0.0), m_ok, so(-1, -1, -1)), (2, T(-1, -1.5, -0.5), m_ok, so(-1, -1, 0.0)))),
      "S1: the result names the condition that set it (no fold flagged, thin B6, interval holding 0, too few seasons, "
      "a season above 0, an unread M line, M wholly above 0, or all three met)")

# the run's files (cmd_s1 on made-up pool A rows): beside step 1's, every file in the manifest, aggregates only
def raw_rows(items_, site="JHRV", lead=2):
    return [{"site": site, "region": ff.REGION[site], "lead": lead, "n_in": x["F"], "R": x["R"], "block": x["unit"],
             "season": x["season"], "cell": x["cell"], "n_exact": True} for x in items_]


not23 = [s for s in ff.FIT_SEASONS if s != "2023-24"]       # 2023-24: 12 held-out B6 rows, a thin season line
fake = {"fit": raw_rows(s1fx(b6=20, blocks=8, m=20, seasons=not23) + s1fx(b6=12, blocks=4, m=20, seasons=("2023-24",)))
        + raw_rows(s1fx(r=8.0), site="CLN", lead=1), "C": {"batch 2 forecaster": ([], [], True)}}
verd_fx = [{"site": "JHRV", "lead": 2, "label": "low", "season_passes": True},
           {"site": "CLN", "lead": 1, "label": "low", "season_passes": False},
           {"site": "STORM", "lead": 1, "label": "level", "season_passes": True}]
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)

    def seeded(name, outcome=2, version=ff.DIAG_VERSION):
        o = tmp / name
        o.mkdir()
        step1 = {"summary.md": b"step 1\n", "cells.csv": b"cells\n"}
        for f, body in list(step1.items()) + [("check.txt", b"counts\n")]:      # check.txt: not in step 1's manifest
            (o / f).write_bytes(body)
        (o / "manifest.json").write_text(json.dumps({"version": version, "outcome": outcome, "files": {
            f: ff.sha256_bytes(b) for f, b in step1.items()}}), encoding="utf-8")
        return o
    o1, o2 = seeded("a"), seeded("b")
    for o in (o1, o2):
        ff.cmd_s1(fake, verd_fx, 2, o, io.StringIO())
    names = sorted(p.name for p in o1.iterdir())
    man = json.loads((o1 / "manifest.json").read_text(encoding="utf-8"))
    check(names == ["cells.csv", "check.txt", "manifest.json", "s1.csv", "s1.md", "s1_script.sha256", "summary.md"]
          and all((o1 / p).read_bytes() == (o2 / p).read_bytes() for p in names)
          and set(man["files"]) == set(names) - {"manifest.json"} and man["outcome"] == 2
          and man["version"] == ff.DIAG_VERSION and man["s1"]["result"] == {"JHRV lead 2": "A"}
          and man["files"]["check.txt"] == ff.sha256_bytes(b"counts\n")
          and (o1 / "summary.md").read_bytes() == b"step 1\n"
          and b"\r\n" not in (o1 / "s1.md").read_bytes(),
          "S1 run: files beside step 1's (left as they were), one seed byte-identical, every file in the manifest "
          "(check.txt included), outcome kept, LF line ends")
    s1md = (o1 / "s1.md").read_text(encoding="utf-8")
    s1csv = list(csv.DictReader(open(o1 / "s1.csv", encoding="utf-8")))
    check("Folds flagged: 4 of 4" in s1md and "## JHRV lead 2: A" in s1md and "CLN" not in s1md
          and "STORM" not in s1md and {x["site"] for x in s1csv} == {"JHRV"} and "\nWhy A: " in s1md
          and not DATE_RE.search(s1md.replace("2022-23 to 2025-26", ""))
          and ff.S1_LEAK in s1md and "10.00" not in s1md + (o1 / "s1.csv").read_text(encoding="utf-8"),
          "S1 run: only the flagged cell (low and season check passed); prints how many folds flagged; no date, no "
          "observed amount; the forecaster line carries the leak caveat")
    thin = [x for x in s1csv if x["kind"] in ("t", "t season") and int(x["rows"]) < 20]
    check([(x["kind"], x["set"]) for x in thin] == [("t season", "2023-24")]
          and "T by season, 2023-24: counts only (12 rows, 4 blocks)" in s1md
          and all(x["t_in"] == "" for x in thin) and all(x["t_in"] for x in s1csv if x["kind"] == "t season"
                                                     and int(x["rows"]) >= 20),
          "S1 run: a T line under 20 rows prints counts only; 20+ rows print the estimate")
    o3 = seeded("c", outcome=4)
    check(raises(lambda: ff.cmd_s1(fake, verd_fx, 4, tmp / "d", io.StringIO())) and not (tmp / "d").exists()
          and raises(lambda: ff.cmd_s1(fake, verd_fx, 2, o3, io.StringIO()))
          and sorted(p.name for p in o3.iterdir()) == ["cells.csv", "check.txt", "manifest.json", "summary.md"],
          "S1 run: refused (nothing written) under any outcome but 2, or when OUT's manifest names another outcome")
    o4, o5, o6, o7, o8 = (seeded(n) for n in ("e", "f", "g", "h", "i"))
    (o4 / "manifest.json").unlink()
    (o5 / "summary.md").write_bytes(b"step 1, edited\n")
    (o6 / "cells.csv").unlink()
    o9 = seeded("j", version="bigday-v0")
    o10 = tmp / "k"
    o10.mkdir()
    before = {o: sorted(p.name for p in o.iterdir()) for o in (o4, o5, o6, o9, o10)}
    check(all(raises(lambda o=o: ff.cmd_s1(fake, verd_fx, 2, o, io.StringIO())) for o in before)
          and all(sorted(p.name for p in o.iterdir()) == v for o, v in before.items())
          and (o5 / "summary.md").read_bytes() == b"step 1, edited\n",
          "S1 run: refused (nothing written) with no step-1 manifest, an empty OUT, a step-1 file edited or missing "
          "since its manifest, or another version")
    ff.cmd_s1(fake, verd_fx, 2, o7, io.StringIO())
    first = {p.name: p.read_bytes() for p in o7.iterdir()}
    ff.cmd_s1(fake, verd_fx, 2, o7, io.StringIO())
    (o8 / "check.txt").write_bytes(b"counts, edited\n")
    ff.cmd_s1(fake, verd_fx, 2, o8, io.StringIO())
    check({p.name: p.read_bytes() for p in o7.iterdir()} == first
          and json.loads((o8 / "manifest.json").read_text(encoding="utf-8"))["files"]["check.txt"]
          == ff.sha256_bytes(b"counts, edited\n"),
          "S1 run: a second run over its own files gives the same bytes; a file step 1's manifest does not list "
          "(check.txt) is hashed as it stands")

print("all checks passed")
