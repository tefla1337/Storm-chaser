#!/usr/bin/env python3
"""Checks for the big-day warning test (research/PLAN.md section 17). Invented data only; no network, no pytest.
Run: python3 pipeline/test_bigday_ens.py   (exits 1 on the first failure)"""
import collections
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bigday_ens as b  # noqa: E402
import ens_score as es  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def ends_of(*a):
    return [x for x, _ in b.nbm_periods(*a)]


def close(x, y):
    return np.allclose(x, y, atol=1e-9)


def world(seed, pull, sd=.3, days=150, win="1-2"):
    """({(place, window): Rows}, nbm, built). What fell is N (E/N)^pull times scatter; both raw forecasts run at half."""
    rng = np.random.default_rng(seed)
    table, nbm = {}, {}
    for ps in es.REGIONS.values():
        got = collections.defaultdict(list)
        for s in b.SEASONS:
            n = np.repeat(rng.gamma(1.2, .4, days // 3), 3)
            e = n * np.exp(np.repeat(rng.normal(0, .35, days // 3), 3))
            y = n ** (1 - pull) * e ** pull * np.exp(np.repeat(rng.normal(0, sd, days // 3), 3))
            for p in ps:
                for i in range(days):
                    day = dt.date(s, 11, 14) + i * es.D1
                    got[p].append((day, s, float(y[i]), {f: np.full(2, e[i] / 2) for f in es.FAMILIES}))
                    ends = sorted({x for k in (-1, 0, 1) for x in ends_of(p, day, win, k)})
                    six = n[i] / 2 / (len(ends) - 2)
                    nbm.update({(b.SITE[p], str(day), x): six for x in ends})
        for p in ps:
            table[p, win] = es.make_rows(got[p], {s: dt.date(s, 11, 14) for s in b.SEASONS})
    return table, nbm, b.build(table, nbm, win)


# --- NBM's window, by hand ---
D = dt.date(2024, 1, 10)
for p, win, n, first, last, a, c, what in (
        ("CLN", "1-2", 9, "2024-01-11T12Z", "2024-01-13T12Z", 1, 5, "Alta, days 1 to 2: 11z on the 11th to 11z on the 13th"),
        ("CLN", "3-5", 13, "2024-01-13T12Z", "2024-01-16T12Z", 1, 5, "Alta, days 3 to 5: 11z on the 13th to 11z on the 16th"),
        ("689:WY:SNTL", "1-2", 9, "2024-01-11T12Z", "2024-01-13T12Z", 4, 2, "a SNOTEL gauge, days 1 to 2: 08z on the 11th to 08z on the 13th"),
        ("689:WY:SNTL", "3-5", 13, "2024-01-13T12Z", "2024-01-16T12Z", 4, 2, "a SNOTEL gauge, days 3 to 5: 08z on the 13th to 08z on the 16th")):
    z = b.nbm_periods(p, D, win)
    check((len(z), z[0][0], z[-1][0]) == (n, first, last) and close([v for _, v in z], [a / 6] + [1] * (n - 2) + [c / 6]), what + ", end periods by their share of hours")
z = [ends_of(p, D, "1-2", k) for p, k in (("CLN", 0), ("CLN", 1), ("CLN", -1), ("689:WY:SNTL", 0))]
check([(len(v), v[0], v[-1]) for v in z] == [(8, "2024-01-11T18Z", "2024-01-13T12Z"), (8, "2024-01-12T00Z", "2024-01-13T18Z"), (8, "2024-01-11T12Z", "2024-01-13T06Z"),
                                            (8, "2024-01-11T12Z", "2024-01-13T06Z")], "the descriptions' windows: nearest edges, 6 h later, 6 h earlier")
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "blend/core").mkdir(parents=True)
(tmp / "blend/core/2023-24.csv").write_text("run_date,cycle_utc,site,lead_h,valid_start,valid_end,apcp_6h_mm,grid_km\n"
                                            "2024-01-10,01,CLN,41,a,2024-01-11T18Z,25.4,0\n2024-01-10,07,CLN,47,a,2024-01-12T00Z,,0\n")
check(b.read_nbm(tmp, (2023,)) == {("CLN", "2024-01-10", "2024-01-11T18Z"): 1.0}, "NBM in inches; a run-day kept from 01z stays; a blank is missing")

# --- rows and factors ---
t, nbm, d = world(1, .5)
wet = dict(nbm)
for p, k in (("CLN", 0), ("689:WY:SNTL", -1)):
    wet[b.SITE[p], "2023-12-01", ends_of(p, dt.date(2023, 12, 1), "1-2")[k]] += .6
i = d.day.index(dt.date(2023, 12, 1))
check(close((b.build(t, wet, "1-2").n - d.n)[:2, i], [.1, .2]), "0.60\" in an end period adds its share of hours: 0.10\" at Alta's start, 0.20\" at a SNOTEL gauge's end")
gap = dict(nbm)
del gap["SCEC2", "2023-12-01", ends_of("505:CO:SNTL", dt.date(2023, 12, 1), "1-2")[-1]]
g = b.build(t, gap, "1-2")
q, qg = b.rows(d, lo=-1, hi=99), b.rows(g, lo=-1, hi=99)
lost = {(r, d.day[j]) for r, j in zip(q.r, q.j)} - {(r, g.day[j]) for r, j in zip(qg.r, qg.j)}
check(sum(g.gaps.values()) == 1 and lost == {(2, dt.date(2023, 12, 1))}, "one gauge's missing part period drops that region row only, and is counted")
f0 = b.factors(d, d.n, np.ones((1, len(d.bs))))[0]
y2 = d.y.copy()
y2[:, d.season == 2024] *= 5
f1 = b.factors(d._replace(y=y2), d.n, np.ones((1, len(d.bs))))[0]
check(close(f0[:, :3], f1[:, :3]) and not np.isclose(f0[:, 3:], f1[:, 3:]).any(), "a factor uses every winter of its era, its own included, and none of the other era")
k = np.isin(d.season, es.NEW)
check(close(f0[1, 4], d.y[1, k].sum() / d.n[1, k].sum()), "a factor is gauge total over forecast total, by hand")
j = int(b.rows(d).j[np.flatnonzero(d.season[b.rows(d).j] == 2024)[0]])
y3 = d.y.copy()
y3[:, j] += 9
q0, q3 = b.rows(d), b.rows(d._replace(y=y3))
s0, s3 = (np.flatnonzero(np.isin(d.season[q.j], es.OLD)) for q in (q0, q3))
same = all(close(getattr(q0, v)[s0], getattr(q3, v)[s3]) for v in "rjne") and close(b.warned(q0)[s0], b.warned(q3)[s3])
check(same and q3.y[q3.j == j].min() > 9 and not close(q0.n[d.season[q0.j] == 2023][:5], q3.n[d.season[q3.j] == 2023][:5]),
      "a gauge value moves N, E and the warned flag only in its own era")
far = [es.PLACES.index(p) for p in ("689:WY:SNTL", "825:CO:SNTL")]
bad = d._replace(**{v: getattr(d, v).copy() for v in ("n", "y", "ok")})
bad.n[far], bad.y[far], bad.ok[far] = 7, 9, False
qn, qb = b.rows(d, reg=b.NEAR), b.rows(bad, reg=b.NEAR)
check(set(qn.r) == {0, 2} and all(close(u, v) for u, v in zip(qn, qb)), "without the two far gauges: no Jackson, and Colorado is its other three")


def by_hand(*rs):
    """Rows from (count, region, N, E, Y)."""
    v = [r[1:] for r in rs for _ in range(r[0])]
    return b.Row(np.zeros(len(v), int), np.ones(len(v)), np.array([x[0] for x in v]), np.arange(len(v)), *np.array([x[1:] for x in v], float).T)


real = b.factors
b.factors = lambda d, x, w: np.ones((len(w), len(x), len(b.SEASONS)))
x = np.zeros_like(d.n)
x[0, :5] = .2499, .25, .9999, 1.0, .6
q = b.rows(d._replace(n=x, e=np.array([x, x])))
check(q.j.tolist() == [1, 2, 4] and set(q.r) == {0}, "in the test: N 0.25 to under 1.00")
x[2:, 0], x[2, 0] = .4, 1.2
q = b.rows(d._replace(n=x, e=np.array([x, 3 * x])))
check(close(q.n[q.r == 2], .6) and close(q.e[q.r == 2], 1.2), "Colorado is its four gauges averaged; E is the plain average of the families")
b.factors = real
q = by_hand((1, 0, .4, .5, .7), (1, 0, .4, .4999, .69), (1, 0, .8, 1.0, 1.19))
check(b.warned(q).tolist() == [True, False, True] and b.big(q).tolist() == [True, False, False], "warned from exactly 1.25; big needs both 1.5 times and 0.30\"")
check(b.warned(by_hand((1, 0, .5, .4, 0), (1, 0, .5, .41, 0)), .8).tolist() == [True, False], "the mirror case: E at 0.8 of N or less")

# --- weighting by cell ---
# Unwarned and warned fall short alike within a cell, but Utah gets twice NBM, Jackson's small calls half, and warned rows are mostly Utah.
plant = [(30, 0, .4, .6, .8), (5, 1, .4, .6, .2), (6, 1, .8, 1.2, .8), (10, 0, .4, .4, .8), (60, 1, .4, .4, .2), (40, 1, .8, .8, .8)]
q = by_hand(*plant)
w = b.warned(q)
raw = q.y[w].sum() / q.n[w].sum() / (q.y[~w].sum() / q.n[~w].sum())
m = b.measure(q)
check(raw > 1.5 and close(m["lift"], 1) and close(m["big"], 0), f"a region or size-of-call effect is taken out (plain {raw:.2f}, weighted {m['lift'][0]:.2f})")
m4, m5 = (b.measure(by_hand((9, 0, .4, .6, .6), (20, 0, .4, .4, .4), (7, 2, .4, .6, 4), (n, 2, .4, .4, .4))) for n in (4, 5))
check(close(m4["lift"], 1.5) and m4["kept"].sum() == 29 and m5["lift"] > 3 and m5["kept"].all(), "under 5 unwarned rows a cell leaves both sides")
check(close(b.measure(by_hand((9, 0, .4, .6, .5), (9, 0, .4, .4, .4)))["mid"], -.1), "the halfway number's miss less NBM's, by hand")

# --- redraws ---
w = b.draws(d, 60)
check(all(close(w[:, d.bs == s].sum(axis=1), (d.bs == s).sum()) for s in b.SEASONS), "whole blocks are redrawn within each winter")
i = 7
twice = d._replace(**{k: np.concatenate([np.repeat(getattr(d, k)[..., d.blk == c], int(w[i, c]), axis=-1) for c in range(len(d.bs)) if w[i, c]], axis=-1)
                      for k in ("season", "block", "blk", "n", "e", "y", "ok")})
one_by_one = b.measure(b.rows(twice))
got = b.redraw(d, w, {"all": (None, b.WARN)})["all"]
check(all(close(got[k][i], one_by_one[k][0]) for k in ("lift", "big", "mid")), "a redraw equals the whole test run on the redrawn days, factors included")

# --- planted answers ---
got = b.read(d, b.draws(d, 400))
check(got[0] == "They warn", f"a planted warning is found (lift {got[2]['lift'][0]:.2f})")
null = collections.Counter()
for k in range(30):
    d0 = b.invent(d, "1-2", 0, .4, np.random.default_rng(100 + k))
    null[b.read(d0, b.draws(d0, 200))[0]] += 1
check(null["They warn"] <= 1, f"a planted nothing is rarely called ({dict(null)})")

# --- the words ---
six = [(9, 4, 1.3)] * 6
ok = (40, 1.3, (1.1, 1.5), six, 1.2, .1)


def word(**k):
    v = dict(zip(("blocks", "lift", "rng", "winters", "new", "more_big"), ok)) | k
    return b.label(**v)


check([word(), word(blocks=20), word(blocks=19), word(rng=(.9, 1.14)), word(rng=(.9, 1.15))] ==
      ["They warn", "They warn", "Too thin", "No useful warning", "Not decided"], "each label is reached")
check(word(lift=1.10) == "They warn" and {word(**k) for k in ({"lift": 1.09}, {"rng": (1, 1.5)}, {"new": 1.0}, {"more_big": 0}, {"new": np.nan})} == {"Not decided"},
      "They warn needs each of its conditions")
check([word(winters=[(9, 4, 1.3)] * a + [(9, 4, .9)] * c + [(4, 4, 1.3)] + [(9, 2, 1.3)]) for a, c in ((4, 0), (3, 1), (3, 0))] ==
      ["They warn", "Not decided", "Not decided"], "four winters above 1, and only those with 5 warned rows from 3 blocks count")

# --- the page and the lock ---
b.WINDOWS = ("1-2",)
t, nbm, _ = world(1, .6, sd=.2)
page = b.report(t, nbm, 200)
check("Days 1-2: They warn\n" in page and "\"Start at the middle\" may be proposed" in page, "a planted warning reaches the page, and may start at the middle")
check("| Without Phillips Bench and Tower" in page and "nearest the gauge day: lift" in page and "clock" not in page, "the far gauges and the older windows are printed, with no label")
real = b.label
for name in b.LABELS[1:]:
    b.label = lambda *a, name=name: name
    other = b.report(t, nbm, 50)
    check(f"Days 1-2: {name}\n" in other and "Start at the middle" not in other, f"\"{name}\" never says start at the middle")
b.label = real
check(page == b.report(t, nbm, 200), "the same seed gives the same page")
r1, r2 = (b.one_try((d, "1-2", .5, .5, 3, 100)) for _ in range(2))
check(r1 == r2, "and the same power try")
flat = b.invent(d._replace(n=d.n * 0 + 1, e=d.e * 0 + 1, y=d.y * 0 + 1), "1-2", 0, .5, np.random.default_rng(2)).y[0]
lv = np.log(flat)
check(.4 < lv.std() < .6 and .5 < np.corrcoef(lv[1:], lv[:-1])[0, 1] < .85, "invented scatter has the asked size, and overlapping days share it")
run = subprocess.run([sys.executable, str(HERE / "bigday_ens.py"), "score", str(tmp), str(tmp / "out.md")], capture_output=True, text=True)
check(run.returncode != 0 and "--reviewed" in run.stderr and not (tmp / "out.md").exists(), "score refuses without --reviewed")

# --- the carry-over to NBM's snow at Alta ---
flat = {(h, h + 1): 1. for h in range(36)} | {(h, h + 6): 6. for h in range(36, 168, 6)} | {(h, h + 6): 99. for h in range(0, 36, 6)}
check(close([b.snow_window(flat, w) for w in ("1-2", "3-5")], [48, 72]), "an inch an hour gives the window's hours, and the 6 h periods inside f036 are not added again")
only = dict.fromkeys(flat, 0.)
check(close([b.snow_window(only | {k: 6.}, "1-2") for k in ((28, 29), (29, 30), (72, 78), (78, 84))], [0, 6, 5, 0])
      and close(b.snow_window(only | {(72, 78): 6.}, "3-5"), 1), "11z to 11z: the 06z to 12z period is 5/6 inside the first window and 1/6 inside the next")
check(b.snow_window({k: v for k, v in flat.items() if k != (72, 78)}, "1-2") is None and b.snow_window({k: v for k, v in flat.items() if k != (78, 84)}, "1-2") == 48,
      "a missing period drops the row, a period outside the window doesn't")


def snow_world(pull, seed=5):
    root = pathlib.Path(tempfile.mkdtemp())
    for x in ("blend/asnow", "ensembles", "backtest/obs"):
        (root / x).mkdir(parents=True)
    rng, fell = np.random.default_rng(seed), {}
    for s in b.SEASONS:
        a, e = ["run_date,cycle_utc,site,lead_start_h,lead_end_h,asnow"], ["issue,place,window,m0,m1"]
        for k in range(0, 150, 3):                       # one storm every third run, and its two mornings
            day, n = dt.date(s, 11, 14) + k * es.D1, rng.uniform(2, 13)
            ratio = np.exp(rng.normal(0, .35))
            a += [f"{day},06,CLN,{h},{h2},{n * .0254 * (h2 - h) / 48}" for h, h2 in flat if h >= 36 or h2 == h + 1]
            e.append(f"{day},CLN,1-2,{n * ratio / 10},{n * ratio / 10}")
            for i in (1, 2):
                fell[day + i * es.D1] = n / 2 * ratio ** pull * np.exp(rng.normal(0, .2))
        (root / f"blend/asnow/{s}-{(s + 1) % 100}.csv").write_text("\n".join(a))
        for f in es.FAMILIES:
            with b.gzip.open(root / f"ensembles/{s}-{f}.csv.gz", "wt") as g:
                g.write("\n".join(e))
    (root / "backtest/obs/alta_collins_daily.csv").write_text("date,new_snow\n" + "\n".join(f"{d},{v}" for d, v in fell.items()))
    return root


with_it, without = (b.carry_build(snow_world(p), "1-2") for p in (1, 0))
check(len(with_it.day) == 300 and with_it.n.shape == (1, 300) and with_it.blk.max() + 1 == len(with_it.bs), "every invented run becomes a row")
r1, r0 = b.carry_read(with_it, 300), b.carry_read(without, 300)
check(r1["lift"] > 1.3 and r1["lift95"][0] > 1 and r1["big"] > 0 and r0["lift95"][0] < 1 < r0["lift95"][1], "a planted warning is found on snow, a planted nothing is not")
q = b.rows(with_it, lo=b.S_LO, hi=b.S_HI, reg=[[0]], raw=True)
check(close(q.n, with_it.n[0][q.j]) and q.n.min() >= 3 and q.n.max() < 12, "NBM's snow enters as issued, 3 to under 12 inches")
check([b.carry_word(*v) for v in ((1.1, 1.01, .01, 20), (1.09, 1.01, .01, 20), (1.1, 1, .01, 20), (1.1, 1.01, 0, 20), (1.1, 1.01, .01, 19))] == ["HOLDS"] + ["DOES NOT CARRY OVER"] * 4,
      "HOLDS needs each of its conditions")
print("all big-day warning checks passed")
