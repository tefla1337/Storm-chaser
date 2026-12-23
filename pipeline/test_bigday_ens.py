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


def close(x, y):
    return np.allclose(x, y, atol=1e-9)


def world(seed, pull, sd=.3, days=150, clock=False, win="1-2"):
    """({(place, window): Rows}, nbm, built). What fell is N (E/N)^pull times scatter; both raw forecasts run at half. clock: the water E sees and
    N lacks falls in the 6 h just after NBM's window, so the later window has it."""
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
                    ends = [b.nbm_ends(p, day, win, -1)[0], *b.nbm_ends(p, day, win), b.nbm_ends(p, day, win, 1)[-1]]
                    six = n[i] / 2 / (len(ends) - 2)
                    nbm.update({(b.SITE[p], str(day), x): six for x in ends})
                    nbm[b.SITE[p], str(day), ends[-1]] += (e[i] - n[i]) / 2 * clock
        for p in ps:
            table[p, win] = es.make_rows(got[p], {s: dt.date(s, 11, 14) for s in b.SEASONS})
    return table, nbm, b.build(table, nbm, win)


# --- NBM's window, by hand ---
D = dt.date(2024, 1, 10)
z = b.nbm_ends("CLN", D, "1-2")
check((len(z), z[0], z[-1]) == (8, "2024-01-11T18Z", "2024-01-13T12Z"), "Alta, days 1 to 2: 12z on the 11th to 12z on the 13th")
z = b.nbm_ends("CLN", D, "3-5")
check((len(z), z[0], z[-1]) == (12, "2024-01-13T18Z", "2024-01-16T12Z"), "Alta, days 3 to 5: 12z on the 13th to 12z on the 16th")
z = b.nbm_ends("689:WY:SNTL", D, "1-2")
check((len(z), z[0], z[-1]) == (8, "2024-01-11T12Z", "2024-01-13T06Z"), "a SNOTEL gauge, days 1 to 2: 06z on the 11th to 06z on the 13th")
z = b.nbm_ends("689:WY:SNTL", D, "3-5")
check((len(z), z[0], z[-1]) == (12, "2024-01-13T12Z", "2024-01-16T06Z"), "a SNOTEL gauge, days 3 to 5: 06z on the 13th to 06z on the 16th")
check([b.nbm_ends("CLN", D, "1-2", k)[0] for k in (1, -1)] == ["2024-01-12T00Z", "2024-01-11T12Z"], "the guard's windows: one 6 h step later, one earlier")
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "blend/core").mkdir(parents=True)
(tmp / "blend/core/2023-24.csv").write_text("run_date,cycle_utc,site,lead_h,valid_start,valid_end,apcp_6h_mm,grid_km\n"
                                            "2024-01-10,01,CLN,41,a,2024-01-11T18Z,25.4,0\n2024-01-10,07,CLN,47,a,2024-01-12T00Z,,0\n")
check(b.read_nbm(tmp, (2023,)) == {("CLN", "2024-01-10", "2024-01-11T18Z"): 1.0}, "NBM in inches; a run-day kept from 01z stays; a blank is missing")

# --- rows and factors ---
t, nbm, d = world(1, .5)
gap = dict(nbm)
del gap["SCEC2", "2023-12-01", b.nbm_ends("505:CO:SNTL", dt.date(2023, 12, 1), "1-2")[3]]
g = b.build(t, gap, "1-2")
q, qg = b.rows(d, lo=-1, hi=99), b.rows(g, lo=-1, hi=99)
lost = {(r, d.day[j]) for r, j in zip(q.r, q.j)} - {(r, g.day[j]) for r, j in zip(qg.r, qg.j)}
check(sum(g.gaps.values()) == 1 and lost == {(2, dt.date(2023, 12, 1))}, "one gauge's missing 6 h period drops that region row only, and is counted")
f0 = b.factors(d, d.n, np.ones((1, len(d.bs))))[0]
y2 = d.y.copy()
y2[:, d.season == 2024] *= 5
f1 = b.factors(d._replace(y=y2), d.n, np.ones((1, len(d.bs))))[0]
check(close(f0[:, [0, 1, 2, 4]], f1[:, [0, 1, 2, 4]]) and not np.isclose(f0[:, [3, 5]], f1[:, [3, 5]]).any(), "a factor uses neither its own winter nor the other era")
k = np.isin(d.season, (2023, 2025))
check(close(f0[1, 4], d.y[1, k].sum() / d.n[1, k].sum()), "a factor is gauge total over forecast total, by hand")
j = int(b.rows(d).j[np.flatnonzero(d.season[b.rows(d).j] == 2024)[0]])
y3 = d.y.copy()
y3[:, j] += 9
q0, q3 = b.rows(d), b.rows(d._replace(y=y3))
s0, s3 = (np.flatnonzero(~np.isin(d.season[q.j], (2023, 2025))) for q in (q0, q3))
same = all(close(getattr(q0, v)[s0], getattr(q3, v)[s3]) for v in "rjne") and close(b.warned(q0)[s0], b.warned(q3)[s3])
check(same and q3.y[q3.j == j].min() > 9 and not close(q0.n[d.season[q0.j] == 2023][:5], q3.n[d.season[q3.j] == 2023][:5]),
      "a gauge value moves N, E and the warned flag only in the era's other winters")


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

# --- the page, the guard and the lock ---
b.WINDOWS = ("1-2",)
t, nbm, _ = world(1, .6, sd=.2, clock=True)
page = b.report(t, nbm, 200)
check("Days 1-2: They warn, but resting on the clock" in page, "a warning that goes when NBM's window moves 6 h is said to rest on the clock")
check("Days 1-2: They warn\n" in b.report(*world(1, .6, sd=.2)[:2], 200), "... and one that stays is not")
check(page == b.report(t, nbm, 200), "the same seed gives the same page")
r1, r2 = (b.one_try((d, "1-2", .5, .5, 3, 100)) for _ in range(2))
check(r1 == r2, "and the same power try")
flat = b.invent(d._replace(n=d.n * 0 + 1, e=d.e * 0 + 1, y=d.y * 0 + 1), "1-2", 0, .5, np.random.default_rng(2)).y[0]
lv = np.log(flat)
check(.4 < lv.std() < .6 and .5 < np.corrcoef(lv[1:], lv[:-1])[0, 1] < .85, "invented scatter has the asked size, and overlapping days share it")
run = subprocess.run([sys.executable, str(HERE / "bigday_ens.py"), "score", str(tmp), str(tmp / "out.md")], capture_output=True, text=True)
check(run.returncode != 0 and "--reviewed" in run.stderr and not (tmp / "out.md").exists(), "score refuses without --reviewed")
print("all big-day warning checks passed")
