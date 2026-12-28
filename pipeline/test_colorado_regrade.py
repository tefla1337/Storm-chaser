#!/usr/bin/env python3
"""Checks for the regrade of Colorado's past mornings (research/PLAN.md section 76, part 5). Invented data only; no network, no pytest.
Run: python3 pipeline/test_colorado_regrade.py        (exits 1 on the first failure)"""
import gzip
import datetime as dt
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "research"))
import colorado_misses as cm  # noqa: E402
import colorado_regrade as h  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


g, out = np.random.default_rng(2), []
for y in (2022, 2023, 2024, 2025):
    for i in range(0, 150, 2):
        t, u, v = g.normal(-9, 4), g.normal(6, 4), g.normal(0, 5)
        for p in range(6):
            out.append((p, y, 1, (dt.date(y, 11, 12) + dt.timedelta(days=i)).toordinal(), g.uniform(1, 9), 0, t, u, v))
a = np.array(out, float).T
rs = cm.Rows(*(x.astype(int) for x in a[:4]), *a[4:])
sl, cell, next_ = cm.slices(rs), h.cells(rs, "C"), h.cells(rs, "A")
storm, east = rs.place == 0, sl["east side"] == 1
check(set(cell[storm]) == {0, 1, 2, 4} and set(cell[rs.place == 1]) == {0, 3, 4} == set(cell[rs.place == 3]) and set(cell[rs.place == 2]) == {0, 4} and (cell[east] == 4).all() and not (next_ == 4).any(),
      "temperature at Steamboat, wind at Winter Park and A-Basin, an east side everywhere but for the next morning")
world = rs._replace(r=rs.f * np.where(storm & (sl["mildest third"] == 1), .5, 1.))
k = h.factors(world, next_)
check(abs(k[storm & (next_ == 2)].mean() - .55) < .06 and np.allclose(k[~storm], 1) and np.allclose(k[storm & (next_ == 0)], 1), "a setup that brings half gets a factor near a half, held toward 1, and no other is touched")
blank = rs._replace(t=np.where(np.arange(len(rs.f)) % 7, rs.t, np.nan), r=rs.f * np.where(rs.place == 0, 2., 1.))
kk, bare = h.versions(blank, "C")
check((bare[np.isnan(blank.t)] == 5).all() and np.array_equal(kk[h.SETUP][bare == 5], kk[h.ONE][bare == 5]) and not any("| – |" in x for x in h.by_cell(blank, bare)), "a forecast without weather goes by the resort's one factor, and is in no setup")
odd = rs._replace(r=rs.f * np.where(rs.winter == 2023, 3., 1.))
check(np.allclose(h.factors(odd, next_)[rs.winter == 2023], 1) and (h.factors(odd, next_ * 0)[rs.winter == 2022] > 1.4).all(), "a factor never learns from the winter it is used on")
check(h.right(np.array([5.5, 7, 2]), np.array([6, 3, 6]), 6) == (2, 2, 1, 1 / 3), "the share right is the mornings both said and came over those either did")
dr = cm.redraws(world, 100)
made = {n: world.f * v for n, v in h.versions(world, "A")[0].items()}
lines = [x for x in h.table(world, made, (6,), dr) if x.startswith("| Steamboat")]
check("**Better**" in lines[2] and lines[0].startswith(f"| Steamboat | {h.NOW} | –") and h.word(.1, (.05, .2), .5, .4) == "**Worse**" and h.word(-.1, (-.2, -.05), .5, .4) == "No clear difference", "nearer on average and no worse at 6\" is better; nearer but worse at 6\" is not")
far_, near_ = (h.proposal(rs, s) for s in "CB")
check((far_[east & (rs.place == 1)] == .5).all() and (far_[east & (rs.place == 5)] == .6).all() and (near_[(rs.place == 5) | storm] == 1).all() and (far_[storm & (sl["mildest third"] == 1)] == .75).all() and (far_[~east & ~storm] == 1).all() and (h.proposal(rs, "A") == 1).all(),
      "the proposal halves an east-side wind at the Divide, takes a quarter off Steamboat's mild storms far out, and touches nothing else")
half = rs._replace(r=rs.f * np.where(east & (rs.place == 1), .5, 1.))
lines = [x for x in h.asked(half, "B", cm.redraws(half, 50)) if x.startswith("| Winter Park")]
check(lines[0].count("-100%") >= 5, "and is a perfect fix, every winter, where an east-side wind brings just half")
lines = h.sizes(half, cm.redraws(half, 50))[-3:]
check(lines[1].startswith("| times 0.5 | 0.00\" | -100%") and "+0% (+0 to +0)" in lines[2] and "+0% (+0 to +0)" in lines[0] and lines[0].endswith(lines[1].split(" | ")[-1]), "the sizes at Winter Park are scored on the same mornings, against the number as it is and against 0.6")
air = np.r_[np.repeat([-9., -8., -5.], 40), -9., -9.]                             # the last two must not count: another resort, and under 2"
warm = cm.Rows(np.r_[np.zeros(120, int), 1, 0], np.full(122, 2023), np.full(122, 3), np.arange(122) * 3 + 738800, np.r_[np.full(121, 4.), 1.9], np.r_[np.repeat([8., 2.4, 1.], 40), 0, 0], air, np.full(122, 5.), np.zeros(122))
check(h.CODES.index("STORM") == 0, "place 0 is Steamboat")
L = h.by_temperature(warm, air)[-3:]
check(L[0].startswith("| -9 C or colder | 100% | 100% | 0% | 2.00 | 2.00 | 40") and L[1].startswith("| between | 0% | 0% | 0% | 0.60 | 0.60 | 40") and L[2].startswith("| -5 C or milder | 0% | 0% | 100% | 0.25 | 0.25 | 40"), "Steamboat by temperature: above, half again, under half, each edge on its own side, no other resort and nothing under 2\"")
with tempfile.TemporaryDirectory() as d:
    (pathlib.Path(d) / "storm-ski").mkdir()
    with gzip.open(pathlib.Path(d) / "storm-ski/gefs.csv.gz", "wt") as g:
        g.write("run,kind,hour,STORM\n" + "".join(f"2023-01-01,p,{x},{9 if x == 54 else 99 if x == 36 else 1}\n" for x in range(6, 85, 6)) + "".join(f"2023-01-01,t,{x},{-x / 6}\n" for x in (36, 48, 60, 72))
                + "".join(f"2023-01-02,p,{x},{x}\n2023-01-02,t,{x},-20\n" for x in range(6, 61, 6)))
    at = h.wettest(pathlib.Path(d))
D = h.dt.date
check(at(D(2023, 1, 1), D(2023, 1, 3)) == -9, "the temperature at the wettest 6 hours of the report's own 24, between two 12-hour steps")
check(at(D(2023, 1, 2), D(2023, 1, 3)) == -20 and at(D(2023, 1, 3), D(2023, 1, 4)) == -20, "the issue date's own run comes first, and the day before's when there is none")
check(np.isnan(at(D(2023, 1, 1), D(2023, 1, 4))) and np.isnan(at(D(2023, 1, 1), D(2023, 1, 5))) and np.isnan(at(D(2023, 1, 9), D(2023, 1, 10))), "nothing where the run's temperatures or its snow end first, nothing without a run")
check(list(h.each(warm, lambda issue, morning: (morning - issue).days * 1000 + issue.toordinal() % 1000)[:2]) == [3000 + 738797 % 1000, 3000 + 738800 % 1000], "each row asks for its own issue date and morning")
r = subprocess.run([sys.executable, str(ROOT / "research/colorado_regrade.py"), "read", "x", "y", "z.md"], capture_output=True, text=True)
check(r.returncode != 0 and "--reviewed" in r.stderr, "read refuses without --reviewed")
print("all good")
