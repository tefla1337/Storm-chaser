#!/usr/bin/env python3
"""Checks for Alta claims A2 and A4 (research/PLAN.md section 15). Invented data only; no network, no pytest.
Run: python3 pipeline/test_flow_claims_alta2.py   (exits 1 on the first failure)"""
import contextlib
import datetime as dt
import io
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow_claims as fc  # noqa: E402
import flow_claims_alta2 as f2  # noqa: E402

N = 400


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(argv, say):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f2.main(argv)
    except SystemExit as e:
        return say in str(e)
    return False


def row(season, i, n, fell, nw=0, t=-12.0, wd=300.0, storm=None):
    return {"site": "CLN", "day": dt.date(season, 12, 1) + dt.timedelta(days=i), "season": season, "n": n, "R": fell,
            "wind": {"wd": wd, "t": t}, "nw": nw, "storm": storm or f"{season}-{nw}-{wd}-{t}-{i}"}


def winters(make):
    return [r for y in fc.SEASONS for r in make(y)]


def spread(i):
    return (0.8, 1.0, 1.2)[i % 3]


def a2_rows(cold_long, warm_long, cold_short, warm_short, per=6, n=4.0):
    """per winter: `per` long and 2 x per short days in each class; the numbers are inches that fell per inch called."""
    return winters(lambda y: [row(y, i + 40 * j, n, n * k * spread(i), nw, t) for j, (k, nw, t, m) in enumerate(
        ((cold_long, 20, -14.0, per), (warm_long, 18, -5.0, per), (cold_short, 17, -14.0, 2 * per), (warm_short, 6, -5.0, 2 * per)))
        for i in range(m)])


# --- the definitions fixed in the plan
check((f2.NW, f2.LONG_H, f2.SHORT_H, f2.A4_DIR, f2.A3_DIR) == ((280, 340), 18, 6, (190, 225), (235, 260)), "directions and hours are the plan's")
check((f2.RIGHT, f2.OFF, f2.WINTER, f2.TAIL, fc.TAIL_PASS) == ((0.80, 1.25), (0.90, 1.10), (0.67, 1.50), 0.05, 0.0125), "the limits are the plan's")
hours = list(range(24))
l0 = {h: (-5.0, 10.0, 280.0 if h < 17 else 340.0) for h in hours}
check(f2.nw_hours(l0, hours) == 17, "NW hours count 280 and leave out 340")
check(f2.nw_hours({**l0, 3: (None, 10.0, 300.0)}, hours) is None and f2.nw_hours({h: l0[h] for h in hours[1:]}, hours) is None,
      "an hour missing leaves the count blank")
d = [row(2023, i, 2.0, 1.0, nw) for i, nw in enumerate((5, 6, 17, 18, 24, None))]
a, b = f2.a2_split(d, fc.MAIN)
check([r["nw"] for r in a] == [18, 24] and [r["nw"] for r in b] == [6, 17], "long is 18 hours and up, short 6 to 17, the rest neither")
d = [row(2023, i, 2.0, 1.0, nw, wd=wd) for i, (nw, wd) in enumerate(((18, 279.9), (18, 280), (12, 339.9), (12, 340), (12, 240)))]
check([[r["wind"]["wd"] for r in x] for x in f2.a2_split(d, fc.MAIN)] == [[280], [339.9]], "both groups need a northwest 24 h mean, so direction is matched")
d = [row(2023, i, 2.0, 1.0, wd=wd) for i, wd in enumerate((189.9, 190, 224.9, 225))]
check([r["wind"]["wd"] for r in f2.in_flow(d, fc.MAIN, f2.A4_DIR)] == [190, 224.9], "A4 holds 190 and not 225 deg")
check(f2.usable([dict(row(2021, 0, 2.0, 1.0)), dict(row(2023, 0, 2.0, None)), dict(row(2023, 0, 2.0, 1.0), wind=None)], fc.MAIN) == [],
      "2021-22, a missing report and a missing wind stay out of the test")

# --- A2: duration, not cold and not a low winter
r = f2.evaluate_a2(a2_rows(2.0, 2.0, 1.0, 1.0), N)
check(r["outcome"] == "pass" and abs(r["index"] - 2.0) < 1e-9, "long days at twice the short days' rate pass, index 2.00")
r = f2.evaluate_a2(a2_rows(2.0, 1.0, 2.0, 1.0), N)
check(abs(r["index"] - 1.0) < 1e-9 and r["outcome"] != "pass", "NBM low on cold days whatever the duration: index 1.00, no pass")
check(abs(r["raw"] - 1.5) < 1e-9, "... though long days taken alone look low")
r = f2.evaluate_a2(a2_rows(0.9, 0.9, 1.0, 1.0), N)
check(r["outcome"] == "fail", "long days no worse than short ones fail")
r = f2.evaluate_a2(a2_rows(0.8, 0.8, 0.4, 0.4), N)
check(r["outcome"] == "relative only", "twice the short rate but still under NBM's call is no reason to go above it")
low = [dict(r, R=r["R"] * (3 if r["season"] == 2023 else 1)) for r in a2_rows(1.0, 1.0, 1.0, 1.0)]
r = f2.evaluate_a2(low, N)
check(all(abs(v - 1) < 1e-9 for v in r["winters"].values()), "a winter when NBM ran low on everything does not point the claim's way")
flip = [dict(r, R=r["R"] * (0.3 if r["season"] == 2024 and r["nw"] >= 18 else 1)) for r in a2_rows(2.5, 2.5, 1.0, 1.0)]
r = f2.evaluate_a2(flip, N)
check(not r["checks"]["winters"] and r["outcome"] != "pass", "one winter pointing the other way blocks a pass")
flip = [dict(r, R=r["R"] * (0.1 if r["season"] == 2021 and r["nw"] >= 18 else 1)) for r in a2_rows(1.3, 1.3, 1.0, 1.0)]
check(not f2.evaluate_a2(flip, N)["checks"]["less-used winters"], "the less-used winters can block a pass, 2021-22 included")
small = a2_rows(2.5, 2.5, 1.0, 1.0, n=2.0) + [dict(r, day=r["day"] + dt.timedelta(days=1), storm=r["storm"] + "b")
                                            for r in a2_rows(0.8, 0.8, 1.0, 1.0, per=2)]
check(not f2.evaluate_a2(small, N)["checks"]['3"+ calls'], 'the 3"+ calls can block a pass')
one = [dict(r, R=r["R"] * (60 if r["nw"] >= 18 and r["day"].day == 1 and r["season"] == 2023 else 1)) for r in a2_rows(0.7, 0.7, 1.0, 1.0)]
r = f2.evaluate_a2(one, N)
check(r["index"] > 1.2 and not r["checks"]["storms"], "one huge storm cannot carry the storm votes")
thin = [r for r in a2_rows(2, 2, 1, 1) if r["nw"] < 18 or r["season"] in (2021, 2022)]
check(f2.evaluate_a2(thin, N)["outcome"] == "too thin", "long storms in one test winter only: too thin")
merged = [dict(r, storm=f"{r['season']}-{r['nw'] >= 18}") for r in a2_rows(2, 2, 1, 1)]
check(f2.evaluate_a2(merged, N)["outcome"] == "too thin", "days are not storms")


# --- A4: right, off, or not settled
def a4_rows(k, n=4.0, per=12, wide=spread):
    return winters(lambda y: [row(y, i, n, n * k * wide(i), wd=200.0, t=-5.0) for i in range(per)]
                   + [row(y, 40 + i, n, n * 0.5 * spread(i), wd=240.0, t=-5.0) for i in range(per)])


out = {k: f2.evaluate_a4(a4_rows(k), N) for k in (0.6, 0.93, 1.0, 1.5)}
check([out[k]["outcome"] for k in out] == ["too high", "about right", "about right", "too low"], "A4: off both ways, and right")
check(out[1.0]["versus"][1] > 1, "A4 over A3 is worked out on its own")
check(f2.evaluate_a4(a4_rows(1.0, wide=lambda i: (0.0, 0.0, 3.0)[i % 3]), N)["outcome"] == "not settled", "scattered reports: not settled")
odd = [dict(r, R=r["R"] * (0.6 if r["season"] == 2024 else 1.1)) for r in a4_rows(1.0)]
check(f2.evaluate_a4(odd, N)["outcome"] == "not settled", "one winter far off blocks about right")
check(f2.evaluate_a4([r for r in a4_rows(1.0) if r["season"] < 2024], N)["outcome"] == "too thin", "two winters: too thin")

# --- counts cannot see an amount; score is guarded
rows = a2_rows(2, 2, 1, 1) + a4_rows(1.0)
check(f2.counts_lines(rows) == f2.counts_lines([dict(r, R=True) for r in rows]), "counts read the same whatever fell")
keep = (f2.ff.load_asnow, f2.ff.n_value, f2.bs.load_l0, f2.bs.load_alta)
f2.ff.load_asnow, f2.ff.n_value = lambda *a: {"x": 1}, lambda *a: ({"n_in": 2.0, "n_exact": True}, None)
f2.bs.load_l0 = lambda *a: {}
f2.bs.load_alta = lambda *a: {dt.date(2023, 12, 1): (7.5, 0.5)}
blind, seen = ([r["R"] for r in f2.load(HERE, x) if r["R"] is not None] for x in (False, True))
f2.ff.load_asnow, f2.ff.n_value, f2.bs.load_l0, f2.bs.load_alta = keep
check(blind == [True] and seen == [7.5], "a count is handed True in place of every report")
page = "\n".join(f2.score_lines(rows, N))
check("## A2: " in page and "## A4: " in page and '"Unlike A3"' in page, "the page holds both claims")
check(refused(["score", "x", "y"], "--reviewed"), "score refuses before the review")
check(refused(["score", "x", "--reviewed"], "output folder"), "score needs somewhere to write")
check(refused(["counts", "/nonexistent"], "missing or short"), "missing wind is refused")
print("all checks passed")
