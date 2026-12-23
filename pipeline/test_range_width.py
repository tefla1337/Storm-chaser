#!/usr/bin/env python3
"""Checks for the range-width test (research/PLAN.md section 16). Invented data only; no network, no pytest.
Run: python3 pipeline/test_range_width.py   (exits 1 on the first failure)
     python3 pipeline/test_range_width.py tries   section 16's "What it can see": 100 invented sets of winters a line"""
import datetime as dt
import json
import pathlib
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ens_score as es  # noqa: E402
import range_width as rw  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def table(seed, spread=1.0, told=True, bias=1.0, wins=("3-5",), n=150, size=.6):
    """Truth and 82 members drawn alike around a centre that lasts 3 days. spread: the members' share of the true scatter. told: the members know which
    days are uncertain; if not, their scatter is unrelated to the day's."""
    rng = np.random.default_rng(seed)
    out = {}
    for ps in es.REGIONS.values():
        for w in wins:
            rows = {p: [] for p in ps}
            for s in es.NEW:
                centre = np.repeat(rng.gamma(1.0, size, n // 3), 3)
                sig = np.repeat(rng.choice([.2, .8], n // 3), 3)
                err = np.repeat(rng.normal(size=n // 3), 3)
                seen = sig if told else np.repeat(rng.choice([.2, .8], n // 3), 3)
                for p in ps:
                    y = centre * np.exp(sig * err)
                    x = centre[:, None] * np.exp(spread * seen[:, None] * rng.normal(size=(n, 82))) / bias
                    rows[p] += [(dt.date(s, 11, 15) + dt.timedelta(days=i), s, y[i], {"ecmwf": x[i, :51], "gefs": x[i, 51:]}) for i in range(n)]
            for p in ps:
                out[p, w] = es.make_rows(rows[p], {s: dt.date(s, 11, 15) for s in es.NEW})
    return out


def run(t, n=150):
    c = rw.Pool(t, "3-5")
    d = rw.ranges(c)
    return c, d, rw.redraw(c, t, "3-5", n)[0]


def one_try(a):
    spread, seed = a
    _, d, r = run(table(1000 + seed, spread, size=.3), 200)
    by = {k: [rw.tally(d, k, d["season"] == s)[0] for s in es.NEW] for k in rw.KINDS}
    fix = [rw.read_fix(rw.tally(d, k)[0], by[k], rw.pct(r["as is"][:, 3] - r[k][:, 3])) for k in rw.KINDS[1:]]
    return spread, len(d["y"]), rw.read_width(rw.tally(d, "as is")[0], rw.pct(r["as is"][:, 0])), *fix, \
        rw.read_spread(rw.pct(r["fixed share"][:, 3] - r["stretched"][:, 3])), np.array([rw.tally(d, k)[0] for k in rw.KINDS])


if sys.argv[1:] == ["tries"]:
    import collections
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as ex:
        got = list(ex.map(one_try, [(s, i) for s in (1.25, 1, .8, .6, .4) for i in range(100)]))
    for s in (1.25, 1, .8, .6, .4):
        g = [x for x in got if x[0] == s]
        print(f"members with {s} of the true scatter, {np.mean([x[1] for x in g]):.0f} wet windows; held as is / stretched / fixed", np.mean([x[5 + 1] for x in g], axis=0).round(2))
        for i, what in ((2, "as is"), (3, "stretched"), (4, "fixed share"), (5, "spread")):
            print("   ", what, dict(collections.Counter(x[i] for x in g).most_common()))
    sys.exit()

# --- the pieces ---
x = np.arange(1, 83.0)[None]
check(np.allclose(rw.quant(x, (.1, .9)), [[8.3, 74.7]]), "percentiles sit at rank/(n+1): 8.3 of 83 and 74.7 of 83")
rng = np.random.default_rng(1)
for m in (31, 51, 82):
    v = rng.gamma(1, 1, (20000, m + 1))
    q = rw.quant(v[:, 1:], (.1, .9))
    check(abs(((v[:, 0] >= q[:, 0]) & (v[:, 0] <= q[:, 1])).mean() - .8) < .012, f"an honest ensemble of {m} holds 80%")
check(rw.wquant(np.array([3., 1, 2]), np.ones(3), .5) == 2 and rw.wquant(np.array([1., 2]), np.array([9., 1]), .9) == 1, "weighted quantile")
w = rw.equal_regions(np.array([0, 0, 0, 1]), np.ones(4))
check(np.isclose(w[:3].sum(), w[3]), "a region with more windows does not count for more")
mid, y = np.full(100, 2.0), np.linspace(.02, 4, 100)
a, b, lo, hi = rw.fit(mid, mid - 1, mid + 1, y, np.ones(100))
e = 1e-9
check(((y >= 2 - a - e) & (y <= 2 + b + e)).sum() == 80 and ((y >= lo * 2 - e) & (y <= hi * 2 + e)).sum() == 80, "each side of a fitted range leaves out a tenth")

# --- nothing is fitted on the winter it is tried on ---
t = table(5)
c = rw.Pool(t, "3-5")
d1 = rw.ranges(c)
c.y = np.where(c.season == 2024, c.y * 7 + 3, c.y)
d2 = rw.ranges(c)
same = all(np.allclose(d1["r"][k][j][d1["season"] == 2024], d2["r"][k][j][d2["season"] == 2024]) for k in rw.KINDS for j in (0, 1))
check(same and d1["fits"][2024] == d2["fits"][2024] and d1["fits"][2023] != d2["fits"][2023], "a winter's own gauge never touches its ranges")
c = rw.Pool(t, "3-5")
once, twice = rw.ranges(c, np.full(len(c.y), 1.0)), rw.ranges(c, np.full(len(c.y), 2.0))
check(np.allclose(once["r"]["stretched"][1], twice["r"]["stretched"][1]) and rw.tally(once, "stretched") == rw.tally(twice, "stretched"), "counting every row twice changes nothing")

# --- planted answers ---
c, d, r = run(table(11, bias=2.5))
h = rw.tally(d, "as is")[0]
check(.72 < h < .88 and rw.read_width(h, rw.pct(r["as is"][:, 0])) != "Too narrow", "an honest ensemble, too dry everywhere, is not called too narrow")
c, d, r = run(table(12, spread=.4))
h = rw.tally(d, "as is")
check(rw.read_width(h[0], rw.pct(r["as is"][:, 0])) == "Too narrow", "an ensemble with 40% of the true scatter is called too narrow")
check(rw.tally(d, "stretched")[0] > h[0] + .15 and rw.pct(r["as is"][:, 3] - r["stretched"][:, 3])[0] > 0, "and stretching it helps on winters it was not fitted on")
c, d, r = run(table(13, spread=1.0))
check(rw.read_spread(rw.pct(r["fixed share"][:, 3] - r["stretched"][:, 3])) == "Follow the day's spread", "members that know the uncertain days beat one fixed share")
c, d, r = run(table(14, spread=1.0, told=False))
check(rw.read_spread(rw.pct(r["fixed share"][:, 3] - r["stretched"][:, 3])) != "Follow the day's spread", "members that do not are not credited")

# --- the words ---
check([rw.read_width(*v) for v in ((.7, (.6, .79)), (.7, (.6, .81)), (.9, (.82, .95)), (.8, (.73, .87)))] == ["Too narrow", "Not settled", "Too wide", "About right"], "width words")
check([rw.read_fix(.8, (.7, .8, .9), (.1, .2)), rw.read_fix(.8, (.7, .8, .9), (-.1, .2)), rw.read_fix(.8, (.5, .9, .9), (.1, .2)), rw.read_fix(.7, (.7,), (.1, .2))]
      == ["Works", "Holds, not shown better", "Does not hold", "Does not hold"], "held-out words")
check([rw.read_side(*v) for v in ((.5, (.2, .4), True), (.3, (.2, .4), True), (.1, (.2, .4), True), (1.7, (1.8, 2), False), (2.1, (1.8, 2), False))]
      == ["narrower", "in line", "wider", "narrower", "wider"], "our ranges' words, side by side")
check([rw.read_utah(9, 0), rw.read_utah(20, 12), rw.read_utah(20, 13), rw.read_utah(20, 20), rw.read_utah(20, 19)]
      == ["Too few", "Too narrow", "Not settled", "Too wide", "Not settled"], "this winter's words, exact chances")

# --- our logged rows, by the test's own clock ---
f = pathlib.Path(tempfile.mkdtemp()) / "f.csv"
f.write_text("# note\nissued,source,snow_ml,snow_lo,snow_hi,snow_from\n" + "".join(f"2027-01-01,system,10,5,{h},2027-01-{d:02d}\n" for h, d in ((11, 2), (12, 3), (13, 4), (14, 5), (17, 7), (18, 8))))
got = rw.briefs(f)
check({k: [round(x[1], 1) for x in v] for k, v in got.items()} == {"1-2": [1.2, 1.3], "3-5": [1.4, 1.7], "6-8": [1.8]}, "a gauge window's first report morning is a day after its first day; tomorrow's is untested")

# --- this winter's rows ---
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "utah/alta").mkdir(parents=True)


def write(run, early=0.0, p50=1.0, hours=240):
    t0 = dt.datetime.strptime(run, "%Y%m%d%H")
    times = [t0 + dt.timedelta(hours=h) for h in range(6, hours + 1, 6)]
    tab = {"times": [f"{x:%Y-%m-%dT%H:%MZ}" for x in times],
           "rows": {p: [early if (x - t0).total_seconds() <= 43200 else f * p50 for x in times] for p, f in (("Min", 0), ("P10", .5), ("P50", 1), ("P90", 2), ("Max", 3))}}
    (tmp / f"utah/alta/{run}.json").write_text(json.dumps({"run": run, "tables": {"water_total": tab, "snow_total": tab}}))


write("2027011012")
write("2027011100", early=0.0)                       # starts, once shown dry, at 12z on Jan 11
write("2027011300", early=0.2)                       # already wet by 12z
write("2027012012", p50=.3)                          # not a wet window
write("2027020112", hours=60)                        # too short for 5 and 8 mornings
rows = rw.utah_rows(tmp)
check(sorted((str(r[0]), r[1]) for r in rows) == [("2027-01-10", 2), ("2027-01-10", 5), ("2027-01-10", 8), ("2027-01-11", 2), ("2027-01-11", 5), ("2027-01-11", 8), ("2027-02-01", 2)],
      "12z runs count from their start; a 00z run only when dry to 12z; dry, wet-start and short runs drop")
check([str(r[0]) for r in rw.votes(rows, 2)] == ["2027-01-10", "2027-02-01"] and len(rw.votes(rows, 8)) == 1, "windows that share a morning give one vote, the earliest")
write("2027011112")
two = [r for r in rw.votes(rw.utah_rows(tmp), 2)] + [r for r in rw.votes([r for r in rw.utah_rows(tmp) if r[0].day == 11], 2)]
check(two[-1][3] == "2027011112", "two runs starting the same day: the later one")

# --- the locks ---
for args, what in ((["past", "x", "y", "z"], "past winters are not scored before the review"), (["utah", str(tmp), "x"], "a daily file without --read is refused")):
    check(subprocess.run([sys.executable, str(HERE / "range_width.py"), *args], capture_output=True).returncode != 0, what)
try:
    rw.utah(tmp, "none.csv", today=dt.date(2027, 4, 29))
    check(False, "this winter is not read before Apr 30")
except SystemExit:
    check(True, "this winter is not read before Apr 30")
print("all range-width checks passed")
