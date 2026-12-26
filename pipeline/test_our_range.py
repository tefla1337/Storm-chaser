#!/usr/bin/env python3
"""Checks for the test of our own ranges at Alta and Jackson (research/PLAN.md section 43). Invented data only; no network, no pytest.
Run: python3 pipeline/test_our_range.py        (exits 1 on the first failure)"""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import our_range as k  # noqa: E402
import our_start as o  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def total(day, first, inches, n=2, place="JHRV", warm=-9.):
    return o.Total(place, day, first, n, o.p15.winter(day), {f: inches for f in o.FAMS}, {f: 0. for f in o.FAMS}, 0., warm)


# ---------- the calls ----------
day = dt.date(2022, 12, 1)
have = {day + dt.timedelta(days=i): 5. for i in range(12)}
got = k.calls([total(day, m, 9) for m in range(3, 9)] + [total(day, 5, 5.4), total(day, 5, 5.5)], have)
check([(c.first, c.ml) for c in got] == [(4, 9), (5, 9), (6, 9), (7, 9), (8, 9), (5, 6)], "a call needs 6\" most likely in whole inches, first due 4 to 8 mornings out")
check([(c.lo, c.hi) for c in got[:4]] == [(3, 20)] * 3 + [(1, 23)] and k.bs.range_text(9, 4) == "start at 3\u201320\", most likely 9\"", "its range is the one the brief starts from")
check(all(c.y == 10 for c in got), "what fell is the sum over its mornings")
check(len(k.calls([total(day, 8, 9, 5)], have)) == 0 and k.calls([total(day, 8, 9, 5)], None)[0].y == 0, "a missing report drops the call; without reports nothing is looked up")
late = dt.date(2023, 1, 10)
check(k.calls([total(late, 5, 10, place="CLN")], None)[0].ml == 11 and k.calls([total(late, 5, 10)], None)[0].ml == 10, "Alta's January tenth is in the start, and not Jackson's")
check([(c.first, c.lo, c.hi) for c in k.calls([total(day, m, 10) for m in (3, 4)], None, k.flat)] == [(4, 5, 17)], "the old habit is put on the same calls")

# ---------- past an end, and the reading ----------
c = k.Call(day, 5, 2, 2022, -9., 10, 4, 21, 0)
over, under = k.past([c._replace(y=y) for y in (3.5, 4, 21, 21.5)])
check(over.tolist() == [0, 0, 0, 1] and under.tolist() == [1, 0, 0, 0], "a report on an end is inside")
six = [.2] * 4 + [.05] * 2
check(k.verdict(.18, (.12, .25), six) == "Too low", "too many over the top: too low")
check([k.verdict(*v) for v in ((.14, (.11, .18), six), (.18, (.09, .25), six), (.18, (.12, .25), [.2] * 3 + [.05] * 3))] == ["Not settled"] * 3, "that takes 15%, a range clear of 10%, and four winters")
check(k.verdict(.04, (.02, .08), [.04] * 6) == "Too high" and k.verdict(.04, (.02, .08), [.04] * 3 + [.2] * 3) == "Not settled", "too few over the top: too high")
check(k.verdict(.10, (.05, .15), six) == "About right" and k.verdict(.10, (.04, .15), six) == "Not settled", "about right needs the whole range inside 5 to 15%")

# ---------- the raise ----------
g = np.random.default_rng(3)
cs = [k.Call(dt.date(s, 12, 1) + dt.timedelta(days=i % 90), 4 + i % 5, 2, s, -9., ml := int(g.integers(6, 25)), *(k.bs.half_up(ml * x) for x in k.by_rule(ml, 4 + i % 5)), 0) for s in range(2020, 2026) for i in range(300)]
z = g.standard_normal(len(cs)) / 1.2816
low = [c._replace(y=c.ml * (1.3 * k.by_rule(c.ml, c.first)[1]) ** x if x > 0 else c.ml * k.by_rule(c.ml, c.first)[0] ** -x) for c, x in zip(cs, z)]
check(abs(k.fit(low) - 1.3) < .11, "a top that is 1.3 times too low gets about that raise")
new, ks = k.left_out(low)
check(set(ks) == set(range(2020, 2026)) and k.works(new, low) and .07 < k.past(new)[0].mean() < .13, "and it works on winters it wasn't made on")
odd = [c._replace(y=c.ml * 6.) if c.season == 2022 and i % 2 else c for i, c in enumerate(low)]
check(k.left_out(odd)[1][2022] == ks[2022], "a winter's own reports never reach its own raise")
right = [c._replace(y=c.ml) for c in cs]
check(k.fit(right) == 1 and k.left_out(right)[0] == right, "a top nobody beats isn't raised")
check(not k.works([k.raised(c, 2) for c in right], right) and k.cost([c._replace(ml=10, lo=4, hi=20, y=22)])[0] == (16 + 20) / 10, "a wider range pays for its width")
wide = [k.raised(c, 1.6) for c in low]
check(k.cost(wide).mean() > 0 and k.raised(low[0], 1) == low[0], "no raise leaves the range as it is")

# ---------- a most likely that runs low ----------
short = [c._replace(y=(c.ml * (k.by_rule(c.ml, c.first)[1] ** x if x > 0 else k.by_rule(c.ml, c.first)[0] ** -x)) * 1.35) for c, x in zip(cs, z)]
check(k.above(low).mean() < .53 and k.above(short).mean() > .55 and k.past(short)[0].mean() > .13, "a low top alone leaves half over the most likely; a low most likely doesn't, and beats the top too")
mid, ms = k.left_out(short, "middle")
check(all(1.2 <= v <= 1.45 for v in ms.values()) and .45 < k.above(mid).mean() < .53 and k.past(mid)[0].mean() < .13, "moving the most likely mends both")
check(k.moved(c._replace(ml=10), 1.1)[5:8] == (11, 4, 23), "a moved call carries the rule's range for its new size")

# ---------- beside ----------
a = [c._replace(ml=10, lo=4, hi=15, y=y) for y in (5, 13)]
said = {v[0]: v[1:] for v in k.odds(a, [x._replace(hi=26) for x in a])}
check(said[12.0][:2] == (2, .5) and np.allclose(said[12.0][2:], [k.bs.chance(12, 4, 10, h) for h in (15, 26)]), "the odds are the brief's own, both ranges on the same calls, and how often they came")
check(said[24.0][0] == 2 and np.isnan(said[24.0][2]) and np.isfinite(said[24.0][3]), "a line only the raised range shows is kept apart")
v = k.views(k.calls([total(dt.date(2022, 12, 27), m, 9) for m in (4, 5)], None))
check(v["from January 1"].tolist() == [False, True], "a call belongs to January by its first report")
with tempfile.TemporaryDirectory() as tmp:
    log = pathlib.Path(tmp) / "f.csv"
    log.write_text("# a note\nissued,site,snow_from,snow_to,source,snow_ml,snow_lo,snow_hi\n2026-12-25,CLN,2027-01-02,2027-01-03,system,14,4,31\n2026-12-25,CLN,2026-12-27,2026-12-27,system,14,4,31\n"
                   "2026-12-25,CLN,2027-01-02,2027-01-03,nbm,14,4,31\n2026-12-25,CO070,2027-01-02,2027-01-03,system,14,4,31\n2026-12-25,JHRV,2027-01-02,2027-01-03,system,14,,\n")
    check(k.logged(log) == [("CLN", "2026-12-25", 8, 14., 4., 31., 4, 31)], "of the log, only our own ranges at the two places that the rule covers")
print("all ok")
