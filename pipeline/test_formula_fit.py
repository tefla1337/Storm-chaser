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

print("all checks passed")
