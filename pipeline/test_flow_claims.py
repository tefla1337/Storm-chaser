#!/usr/bin/env python3
"""Checks for the flow claims (research/PLAN.md section 12) and the 700 hPa-only fetch. Invented data only; no network,
no pytest. Run: python3 pipeline/test_flow_claims.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
import math
import pathlib
import random
import re
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import backtest_fetch as bf  # noqa: E402
import flow_claims as fc  # noqa: E402

D1 = dt.timedelta(days=1)
UTC = dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(argv, say):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fc.main(argv)
    except SystemExit as e:
        return say in str(e)
    return False


def wind(wd, t=-12.0):
    return {"wd": wd, "t": t}


# --- which days are in a claim
cases = [("A1", 280, -10.0, "claim"), ("A1", 339.9, -15, "claim"), ("A1", 340, -15, "other"), ("A1", 300, -9.9, "left out"),
         ("A1", 279.9, -15, "other"), ("A1", 240, -15, "left out"), ("A3", 235, 0, "claim"), ("A3", 260, 0, "other"),
         ("A3", 234.9, 0, "other"), ("A3", 300, -5, "left out"), ("A3", 300, -15, "left out"), ("J1", 250, 0, "claim"),
         ("J1", 280, 0, "other"), ("W1", 300, 0, "claim"), ("W1", 350, 0, "other"), ("W1", 299.9, 0, "other")]
check(all(fc.cell(c, wind(d, t)) == want for c, d, t, want in cases),
      "a direction range holds its first number and not its last; A1 needs -10 C or colder; each Alta claim leaves out the other's flow")
check(fc.cell("A1", None) is None, "a day without wind is in no cell")
check([(c["dir"], c["t_max"], c["side"]) for c in (fc.CLAIMS[k] for k in fc.FOUR)] ==
      [((280, 340), -10.0, 1), ((235, 260), None, -1), ((250, 280), None, 1), ((300, 350), None, 1)],
      "the four claims are the ones fixed in the plan")

# --- the report's hours
h = fc.report_hours("CLN", dt.date(2024, 4, 10))
check(len(h) == 24 and h[-1] == dt.datetime(2024, 4, 10, 11, tzinfo=UTC), "Alta's hours end 11Z in April too (standard time)")
check([fc.report_hours(s, dt.date(2024, m, 10))[-1].hour for s in ("JHRV", fc.ALT) for m in (1, 4)] == [18, 18, 12, 11],
      "the Bowl's main window ends 11 am MST all winter, its other one 5 am local")
check(fc.report_hours("JHRV", dt.date(2024, 1, 10))[0] - dt.timedelta(hours=1) - dt.datetime(2024, 1, 9, 6, tzinfo=UTC) == dt.timedelta(hours=12),
      "the 06z run starts 12 h before the Bowl's main window opens")

# --- storms come from NBM's call alone
d0 = dt.date(2024, 1, 1)
calls = {d0 + i * D1: n for i, n in enumerate([2.0, 1.0, 0.99, 5.0, None, 4.0, 4.0])}


def storms(w, r):
    rows = fc.build_rows(lambda s, d: calls.get(d) if s == "CLN" else None, w, r, seasons=(2023,))
    return [x["storm"] for x in rows]


a = storms(lambda s, d: wind(300), lambda s, d: 3.0)
check(len(a) == 5 and [a.index(x) for x in a] == [0, 0, 2, 3, 3], 'a storm is a run of mornings with NBM at 1"+: a drier morning or a missing forecast ends it')
check(a == storms(lambda s, d: None, lambda s, d: None), "reports and wind never change a storm")
both = fc.build_rows(lambda s, d: calls.get(d) if s in ("CLN", "JHRV") else None, lambda s, d: None, lambda s, d: None, seasons=(2023,))
check(len({x["storm"] for x in both}) == 6, "each site has its own storms")


# --- invented winters: storms of two mornings, `other` flow and claim flow in turn
def winter(claim, y, storms_, miss=1.0, base=1.0, wob=0.1, n=(2.0, 4.0, 7.0, 13.0), claim_days=1):
    """Alternate storms: a claim one (claim_days days) and an other-flow one (2 days). fell = call x base (x miss) +/- wob."""
    c = fc.CLAIMS[claim]
    mid = sum(c["dir"]) / 2
    out = []
    for i in range(2 * storms_):
        hit = i % 2 == 0
        for j in range(claim_days if hit else 2):
            call = n[(i // 2 + j) % len(n)]
            f = base * (miss if hit else 1.0) * (1 + wob * (1 if (i // 8 + y) % 2 else -1))   # not in step with the calls
            out.append({"site": c["site"], "day": dt.date(y, 11, 15) + (4 * i + j) * D1, "season": y, "n": call,
                        "storm": f"{y}-{i}", "wind": wind(mid if hit else 100.0), "R": call * f})
    return out


def winters(claim, per=7, **k):
    return [r for y in fc.SEASONS for r in winter(claim, y, per, **k)]


def result(rows, claim="A1"):
    return fc.evaluate(rows, claim, 400)


r = result(winters("A1", miss=1.0, base=0.6))
check(abs(r["index"] - 1) < 0.02 and r["outcome"] == "fail" and r["raw"] < 0.7, "NBM off by the same amount in every flow: index 1.00, a fail")
r = result(winters("A1", miss=1.0, base=1.6))
check(r["raw"] > 1.5 and r["outcome"] == "fail", "NBM low in the flow, and just as low in the others, does not pass")
check(result(winters("A1", miss=1.5))["outcome"] == "pass", "NBM low by half more than in other flows passes")
check(result(winters("A3", miss=0.6), "A3")["outcome"] == "pass", "the too-high claim passes on its own side")
check(result(winters("A3", miss=1.5), "A3")["outcome"] == "fail" and result(winters("A1", miss=0.6))["outcome"] == "fail",
      "a miss on the wrong side is a fail, both ways round")
r = result(winters("A1", miss=1.5, base=0.6))
check(all(r["checks"].values()) and r["raw"] < 1 and r["outcome"] == "relative only",
      "less high than elsewhere but still not low: no reason to go above NBM")

# --- like is compared with like: NBM's miss depends on the size of its call, in every flow alike
rows = winters("A1", per=8)
for x in rows:
    hit = fc.cell("A1", x["wind"]) == "claim"
    x["n"] = (13.0 if x["n"] > 3 else 2.0) if hit else (2.0 if x["n"] < 10 else 13.0)
    x["R"] = x["n"] * (0.5 if x["n"] > 10 else 1.5)
r = result(rows)
check(abs(r["index"] - 1) < 1e-9 and abs(r["raw"] - r["raw_other"]) > 0.05, "a flow with bigger calls is compared at the same size of call")

# --- bands
def others(ns):
    return [{"n": n, "storm": i // 2, "R": n} for i, n in enumerate(ns)]


inf = float("inf")
check(fc.band_groups(others([2] * 10 + [4] * 10 + [8] * 10 + [15] * 10)) == [(1, 3), (3, 6), (6, 12), (12, inf)], "four full bands stay")
check(fc.band_groups(others([2] * 10 + [4] * 10 + [8] * 10 + [15] * 9)) == [(1, 3), (3, 6), (6, inf)], "a band of 9 days joins the band below")
check(fc.band_groups(others([2] * 4 + [4] * 10 + [8] * 10)) == [(1, 6), (6, inf)], "a short lowest band joins the one above")
few = others([2] * 10 + [4] * 10)
for x in few[10:]:
    x["storm"] = 99
check(fc.band_groups(few) == [(1, inf)], "a band of 10 days from one storm is short too")

# --- whole storms are redrawn
rows = winters("A1", per=8, miss=1.3, wob=0.4)
c, o = fc.split(rows, "A1", fc.MAIN)
one = fc.boot_index(c, o, 400)
two = fc.boot_index(c + [dict(x) for x in c], o + [dict(x) for x in o], 400)
check(max(abs(p - q) for p, q in zip(one, two)) < 1e-9, "more days in the same storms do not narrow the range")
check(one == fc.boot_index(c, o, 400), "same seed, same range")
mixed = [dict(x, storm="S") for x in c[:1] + o[:1]]
check(len(fc.boot_index(mixed[:1], mixed[1:], 50)) == 50, "a storm brings its claim days and its other-flow days together")
check(fc.TAIL_PASS == 0.0125 and fc.quantile(list(range(1, 1001)), fc.TAIL_PASS) == 13, "each of four claims gets a quarter of 5%")

# --- too thin
check(result(winters("A1", per=5, miss=2.0))["outcome"] == "pass", "20 storms in four winters are enough")
rows = winters("A1", per=5, miss=2.0)
drop = next(x["storm"] for x in rows if x["season"] == 2025)
r = result([x for x in rows if x["storm"] != drop])
check(r["outcome"] == "too thin" and "19 storms" in r["thin"][0] and "index" not in r, "19 storms: too thin, and no index is worked out")
rows = [x for y, p in ((2021, 7), (2022, 12), (2023, 12), (2024, 4), (2025, 4)) for x in winter("A1", y, p, miss=2.0)]
extra = [x for y in (2024, 2025) for x in winter("A1", y, 8) if fc.cell("A1", x["wind"]) == "other"]
for x in extra:
    x["storm"] += "x"
r = result(rows + extra)
check(r["storms"] == 32 and r["thin"] == ["2 seasons count, needs 3"], "a winter with 4 claim storms does not count, and three must")
less = winter("A1", 2022, 5, miss=2.0)
r = result([x for x in winters("A1", miss=2.0) if x["season"] > 2022] + [x for x in less if x["storm"] != less[0]["storm"]])
check(r["storms"] >= 20 and r["thin"] == ["4 storms in the less-used seasons, needs 5"],
      "no pass without storms from the less-used winters")
rows = winters("A1", miss=2.0)
r = result([x for x in rows if fc.cell("A1", x["wind"]) == "claim"])
check(r["outcome"] == "too thin" and r["thin"][0] == "0 other-flow storms, needs 20",
      "no other-flow storms: too thin")

# --- what can block a pass
def with_season(y, miss):
    return [x for s in fc.SEASONS for x in winter("A1", s, 7, miss=miss if s == y else 2.0)]


r = result(with_season(2024, 0.8))
check(not r["checks"]["seasons"] and r["checks"]["interval"] and r["outcome"] == "not shown", "one winter pointing the other way blocks a pass")
old = {2021: 0.2, 2022: 1.2}
r = result([x for s in fc.SEASONS for x in winter("A1", s, 7, miss=old.get(s, 2.0))])
check(not r["checks"]["less-used seasons"] and r["checks"]["seasons"] and r["outcome"] == "not shown", "the less-used winters pointing the other way block a pass")
check(r["index"] == result([x for s in fc.SEASONS for x in winter("A1", s, 7, miss=9 if s == 2021 else old.get(s, 2.0))])["index"], "2021-22 (older NBM) never enters the test's index")
rows = winters("A1", miss=0.95, wob=0.0)
for y in fc.MAIN:   # two of seven storms each winter carry everything
    for s in [x for x in rows if x["season"] == y and fc.cell("A1", x["wind"]) == "claim"][2:4]:
        s["R"] = s["n"] * 3
r = result(rows)
check(r["index"] > 1.3 and r["votes"] == (8, 28) and not r["checks"]["storms"] and r["outcome"] == "not shown",
      "a few storms carrying the index do not pass: more than half must lean the claimed way")
rows = winters("A1", n=(4.0,), wob=0.0)
for y in fc.SEASONS:
    for x, f in zip([x for x in rows if x["season"] == y and fc.cell("A1", x["wind"]) == "claim"], (1.05, 1.05, 1.05, 1.05, 0.6, 0.6, 2.6)):
        x["R"] = x["n"] * f
r = result(rows)
check([k for k, v in r["checks"].items() if not v] == ["interval"] and r["outcome"] == "not shown",
      "a range that still reaches 1.00 blocks a pass on its own")
yes = {"interval": True, "storms": True, "seasons": True, "less-used seasons": True}
check([fc.outcome(dict(far=f, raw=w, checks=k), s) for f, w, k, s in (
    (1.09, 2, yes, 1), (1.5, 1.10, yes, 1), (1.5, 1.09, yes, 1), (1.5, 2, dict(yes, interval=False), 1),
    (0.91, 0.5, yes, -1), (0.6, 0.90, yes, -1), (0.6, 0.91, yes, -1))]
    == ["fail", "pass", "relative only", "not shown", "fail", "pass", "relative only"], "one outcome for each combination, first match wins")
r = result(winters("A1", miss=1.5, claim_days=2))
check(r["ladder"] and not result(winters("A1", miss=1.5))["ladder"], "the ladder's own bar (10+ days in three winters) is told apart from a pass")
rows = [x for y in fc.SEASONS if y != 2025 for x in winter("A1", y, 7, miss=1.8, claim_days=2)]
last = [x for x in winter("A1", 2025, 4, miss=0.5, claim_days=3)]
r = result(rows + last + [dict(x, storm=x["storm"] + "x") for x in last if fc.cell("A1", x["wind"]) == "other"])
check(r["outcome"] == "pass" and 2025 not in r["seasons"] and not r["ladder"],
      "a winter of 12 claim days from 4 storms pointing the other way takes the ladder's yes away, though it is too few storms to block a pass")

# --- rules set after the review: the storm check, 3"+, the cold comparison, the Bowl's other window
def skewed(claim, seed):
    """No flow effect at all; reports skewed as snow is (many small, a few very large)."""
    rng = random.Random(seed)
    rows = winters(claim, wob=0.0)
    for x in rows:
        x["R"] = x["n"] * rng.lognormvariate(-0.32, 0.8)
    return fc.split(rows, claim, fc.MAIN)


def share_yes(side):
    yes_ = 0
    for i in range(300):
        c, o = skewed("A1", i)
        k, m = fc.votes(c, o, side)
        yes_ += 2 * k > m
    return yes_ / 300


low, high = share_yes(1), share_yes(-1)
check(abs(low - high) < 0.12 and 0.3 < low < 0.6 and 0.3 < high < 0.6,
      f"with no effect and skewed reports the storm check says yes about as often for too low ({low:.2f}) as for too high ({high:.2f})")
one_c = [{"n": 2.0, "storm": "c", "R": r_} for r_ in (1.8, 1.8, 0.5)] + [{"n": 2.0, "storm": "d", "R": 1.8}]
odd = [{"n": 2.0, "storm": i, "R": r_} for i, r_ in enumerate([1.0] * 11 + [7.0] * 4)]
k, m = fc.votes(one_c, odd, 1)
check(abs(k - 5 / 3) < 1e-9 and m == 2 and fc.index(one_c, odd) < 1,
      "days are held to the middle other-flow day, not to the average, and a storm has one vote however many its days")


def small_carry(big_storms):
    """Small calls beat the others by a lot; the claim's 3"+ calls fall short of theirs."""
    rows = [x for y in fc.SEASONS for x in winter("A1", y, 12, n=(2.0,), miss=2.5, wob=0.05)]
    for y in fc.SEASONS:
        for x in winter("A1", y, big_storms, n=(4.0,), miss=0.9, wob=0.0):
            rows.append(dict(x, storm=x["storm"] + "big"))
    return rows


r, few_big = result(small_carry(3)), result(small_carry(2))
check([k for k, v in r["checks"].items() if not v] == ['3"+ calls'] and r["big"] < 1 and r["outcome"] == "not shown",
      '3"+ calls on the wrong side of 1.00 block a pass, from 12 storms')
check(few_big["big"] is None and few_big["outcome"] == "pass" and fc.CUT2_STORMS == 10, 'from 8 storms the 3"+ figure is not worked out and blocks nothing')


def with_cold(per, f):
    """A real miss on cold northwest days, and cold days in other flows where f times the call fell."""
    rows = winters("A1", miss=1.5)
    for y in fc.SEASONS:
        rows += [dict(x, storm=x["storm"] + "cold", wind=wind(100, -14.0), R=x["n"] * f) for x in winter("A1", y, per)
                 if fc.cell("A1", x["wind"]) == "claim"]
    return [x if x["storm"].endswith("cold") or fc.cell("A1", x["wind"]) == "claim" else dict(x, wind=wind(100, -5.0)) for x in rows]


r = result(with_cold(5, 1.7))
check([k for k, v in r["checks"].items() if not v] == ["cold comparison"] and r["cold"][2] == 20 and r["outcome"] == "not shown",
      "A1: when 20 cold storms in other flows run as far over the usual, the pass is blocked")
check(result(with_cold(4, 1.7))["outcome"] == "pass", "A1: 16 cold storms are too few to block")
check(result(with_cold(5, 1.0))["outcome"] == "pass", "A1: cold days in other flows that are no different do not block")
check("cold comparison" not in result(winters("A3", miss=0.6), "A3")["checks"], "only A1 has a cold comparison")


def bowl(alt_miss, per=7):
    return winters("J1", miss=1.5) + [dict(x, site=fc.ALT) for x in winters("J1", per=per, miss=alt_miss)]


check(result(bowl(1.2), "J1")["outcome"] == "pass", "J1 passes when both windows point the same way")
r = result(bowl(0.9), "J1")
check([k for k, v in r["checks"].items() if not v] == ["other window"] and r["outcome"] == "not shown", "J1: the 5 am window pointing the other way blocks")
r = result(bowl(1.5, per=4), "J1")
check(r["alt"] is None and r["outcome"] == "not shown", "J1: a 5 am window with under 20 claim storms cannot confirm, so no pass")
check(result([dict(x, site=fc.ALT if x["site"] == "JHRV" else "JHRV") for x in bowl(1.0)], "J1")["outcome"] == "fail",
      "J1: a strong 5 am window never lifts a main window that shows nothing")

# --- the pages
sites = {"A1": 1.5, "J1": 1.5, "W1": 1.0}
rows = [x for cl, m in sites.items() for x in winters(cl, per=3 if cl == "W1" else 7, miss=m, base=1.037)]
rows += [dict(x, site=fc.ALT) for x in rows if x["site"] == "JHRV"]
page = "\n".join(fc.score_lines(rows, 200))
check("Claims tried: 4." in page and "## J1: pass" in page and "## W1: too thin" in page, "the page says claims tried, too thin and passed")
check("Index" not in page.split("## W1")[1] and "per inch" not in page.split("## W1")[1], "a claim that is too thin prints counts only")
check(not re.search(r"\d{4}-\d{2}-\d{2}", page), "no date in the score page")
a1 = page.split("## A1")[1].split("## ")[0]
check(a1.startswith(": pass") and "cold or the direction does it is not separated" in a1 and "this flow" not in a1 and "northwest flow" not in page,
      "an A1 pass is worded as cold northwest days, never as a flow effect")


# --- from files: right run, right point, right report; `counts` never sees an amount
def put(root, path, header, rows):
    f = root / path
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("w", newline="") as fh:
        csv.writer(fh).writerows([header, *rows])


def tree(root, amount=4.0, hours=4400):
    M = dt.date(2024, 1, 10)
    run = M - D1
    z = lambda cyc, hh: f"{dt.datetime(run.year, run.month, run.day, cyc) + dt.timedelta(hours=hh):%Y-%m-%dT%HZ}"  # noqa: E731
    head = ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end", "asnow", "units", "grid_km"]
    in_ = 1 / fc.ff.M_TO_IN
    six = {"CLN": range(6, 30), "JHRV": range(13, 37), "CABTP": range(1, 37)}
    put(root, "blend/asnow/2023-24.csv", head, [
        [run, "06", s, h_ - 1, h_, 1, z(6, h_ - 1), z(6, h_), (0.25 if h_ in six[s] else 9) * in_, "m", 1]
        for s in six for h_ in range(1, 37)] + [
        [run, "06", s, h_ - 6, h_, 6, z(6, h_ - 6), z(6, h_),
         sum(0.25 if k in six[s] else 9 for k in range(h_ - 5, h_ + 1)) * in_, "m", 1] for s in six for h_ in range(6, 37, 6)])
    put(root, "blend/asnow1h/12z/2023-24.csv", head, [
        [run, "12", s, h_ - 1, h_, 1, z(12, h_ - 1), z(12, h_), v * in_, "m", 1]
        for s, v in (("CABTP", 9), ("R-WINTERPARK", 0.5)) for h_ in range(1, 25)])
    put(root, "backtest/obs/alta_collins_daily.csv", ["date", "new_snow", "new_water", "density"], [[run, amount, 1, 1], [M, 77, 1, 1]])
    put(root, "rendezvous-bowl/rb_daily.csv", ["date", "bowl_in"], [[run, 77], [M, amount + 1]])
    put(root, "priv/resort_daily_snow.csv", ["resort", "date", "snow_in", "estimated"], [["Winter Park", M, amount + 2, "no"]])
    for s in ("CLN", "JHRV", "CABTP"):
        for y in fc.SEASONS:
            put(root, f"backtest/l0_700/{s}_{y}.csv", ["time", "t", "ws", "wd"], [
                [f"{dt.datetime(y, 11, 1) + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}", -12, 20, 310] for i in range(hours)])


with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    tree(root)
    got = {x["site"]: x for x in fc.load(root, root / "priv", amounts=True)}
    check({s: round(x["n"], 3) for s, x in got.items()} == {"CLN": 6.0, "JHRV": 6.0, fc.ALT: 58.5, "CABTP": 12.0},
          "NBM's call covers exactly the report's hours, and Winter Park's is read at the resort, not Berthoud")
    check({s: x["R"] for s, x in got.items()} == {"CLN": 4.0, "JHRV": 5.0, fc.ALT: 5.0, "CABTP": 6.0},
          "Alta's report is the row of the day before; the Bowl's and Winter Park's are the morning's own")
    check(all(round(x["wind"]["wd"]) == 310 for x in got.values()) and got["CLN"]["day"] == dt.date(2024, 1, 10), "wind over the same morning")
    check(all(x["R"] is True for x in fc.load(root, root / "priv", amounts=False)), "`counts` is told only that a report exists")
    args = ["counts", tmp, "--private", str(root / "priv")]
    with contextlib.redirect_stdout(io.StringIO()) as p1:
        fc.main(args)
    tree(root, amount=30.0)
    with contextlib.redirect_stdout(io.StringIO()) as p2:
        fc.main(args)
    check(p1.getvalue() == p2.getvalue() and "| A1 | claim | - | - | 1 / 1 |" in p1.getvalue(), "the counts page is the same whatever fell")
    put(root, "priv/resort_daily_snow.csv", ["resort", "date", "snow_in", "estimated"], [["Winter Park", "2024-01-10", 6, "yes"]])
    check({x["site"]: x for x in fc.load(root, root / "priv", amounts=True)}["CABTP"]["R"] is None, "an estimated morning is no report")
    out = str(root / "out")
    check(refused(["score", tmp, out, "--private", str(root / "priv")], "--reviewed"), "score refuses without --reviewed")
    with contextlib.redirect_stdout(io.StringIO()):
        fc.main(["score", tmp, out, "--reviewed", "--private", str(root / "priv")])
    check((root / "out/flow-claims.md").read_text().count(": too thin\n") == 4, "score runs from the files and writes its page")
    f = root / "backtest/l0_700/CLN_2021.csv"
    lines = f.read_text().splitlines()
    want = bf.l0_hours(f, 2021)[1]
    for keep, ok in ((math.ceil(0.95 * want), True), (math.ceil(0.95 * want) - 1, False)):
        f.write_text("\n".join(lines[:keep + 1] + [x.split(",")[0] + ",,," for x in lines[keep + 1:]]) + "\n")
        check((fc.wind_files_missing(root) == []) is ok, f"a wind file with {keep} of {want} full hours is {'enough' if ok else 'short'}")
    check(refused(["score", tmp, out, "--reviewed", "--private", str(root / "priv")], "CLN_2021.csv (4149 of 4368 hours)"), "score refuses a short wind file")
    f.unlink()
    check(refused(["score", tmp, out, "--reviewed", "--private", str(root / "priv")], "CLN_2021.csv"), "score refuses while a wind file is missing")
    check(refused(["counts", tmp, "--private", tmp], "private resort record"), "refused without the private record")

# --- Steamboat, northwest flow (section 19, Test 1)
def sb(rows, n=400):
    return fc.evaluate_sb(rows, n)


def failing(r_):
    return [k_ for k_, v in r_["checks"].items() if not v]


def nw(x):
    return fc.cell("SB1", x["wind"]) == "claim"


check([fc.cell("SB1", wind(d, 0)) for d in (279.9, 280, 339.9, 340, 235)] == ["other", "claim", "claim", "other", "other"] and fc.cell("SB1", None) is None,
      "Steamboat: northwest is 280 up to but not 340 deg at any temperature, every other direction is other flow, no wind is neither")
check((fc.SB_SEED, fc.BOOT_N, fc.SB_TAIL, fc.SB_DAYS, fc.MIN_STORMS) == (20261224, 10000, 0.05, 40, 20) and fc.CLOCK["STORM"] == "05:00",
      "Steamboat: the plan's seed, redraws, 90% range, bars and 5 am clock")
lean = winters("SB1", miss=1.25, wob=0.0, claim_days=2)
r = sb(lean)
check(all(abs(r[k] - 1.25) < 1e-9 for k in ("index", "low", "top", "big", "raw")) and r["outcome"] == "yes" and set(r["seasons"]) == set(fc.MAIN),
      "Steamboat: a planted 25% lean comes back as 1.25 and reads yes; 2021-22 is not in it")
r = sb(winters("SB1", miss=1.5, claim_days=2))
c, o = fc.split(winters("SB1", miss=1.5, claim_days=2), "SB1", fc.MAIN)
b = fc.boot_index(c, o, 400, 20261224)
check(r["outcome"] == "yes" and (r["low"], r["top"]) == (b[19], b[379]) and r["low"] < r["top"], "Steamboat: the range is the 5th and 95th percent of the redraws, nearest rank, by its own seed")
check([sb(winters("SB1", miss=1.0, base=b_, claim_days=2))["outcome"] for b_ in (0.6, 1.0, 1.6)] == ["no"] * 3,
      "Steamboat: no lean reads no, whether NBM runs high, right or low in every flow")
r = sb(winters("SB1", miss=1.5, base=0.6, claim_days=2))
check(r["outcome"] == "different, no use" and not failing(r) and r["raw"] < 1.1, "Steamboat: less high than elsewhere, but not low: different, no use")
r = sb(winters("SB1", wob=0.0, claim_days=2))
check(r["votes"] == (0, 0) and r["index"] == 1 and failing(r) == ["range", "storms"] and r["outcome"] == "no",
      "Steamboat: every day a tie: no storm votes, 1.00 is not under 1.00 in a winter or at 3\"+, and not above it either")
r = sb(winters("SB1", miss=1.1, wob=0.0, claim_days=2))
check(r["outcome"] == "yes", "Steamboat: exactly 1.10 is not a top under 1.10, and is 1.10 inches per inch called")
check(sb(winters("SB1", miss=1.09, wob=0.0, claim_days=2))["outcome"] == "no", "Steamboat: a top of 1.09 is a no though every check holds")


def with_winters(miss, days=2, per=7):
    return [x for y in fc.MAIN for x in winter("SB1", y, per, miss=miss.get(y, 2.0), wob=0.0, claim_days=days)]


r = sb(with_winters({2024: 0.95}))
check(failing(r) == ["seasons"] and r["outcome"] == "not shown", "Steamboat: one winter under 1.00 blocks a yes")
check(sb(with_winters({2024: 1.0}))["outcome"] == "yes", "Steamboat: a winter at 1.00 does not")
rows = with_winters({2024: 0.5})
drop = [x for x in rows if x["season"] == 2024 and nw(x)][9:]
r = sb([x for x in rows if x not in drop])
check(2024 not in r["seasons"] and r["outcome"] == "yes", "Steamboat: a winter of 9 northwest days does not count, so cannot block")
two = {id(x) for x in rows if x["season"] == 2024 and nw(x)}
r = sb([dict(x, storm="one" if i % 2 else "two") if id(x) in two else x for i, x in enumerate(rows)])
check(2024 not in r["seasons"], "Steamboat: 14 days from 2 storms do not count")
rows = with_winters({}, per=10)
few = [x for x in rows if x["season"] in (2024, 2025) and nw(x)]
r = sb([x for x in rows if x not in few or x["day"].month == 11])
check(len(r["seasons"]) == 2 and r["days"] >= 40 and failing(r) == ["seasons"] and r["outcome"] == "not shown", "Steamboat: with two winters that count there is no yes")
rows = winters("SB1", miss=0.95, wob=0.0, claim_days=2)
for y in fc.MAIN:   # two of seven storms each winter carry everything
    for x in [x for x in rows if x["season"] == y and nw(x)][4:8]:
        x["R"] = x["n"] * 5
r = sb(rows)
check(r["low"] > 1 and r["votes"] == (8, 28) and failing(r) == ["storms"] and r["outcome"] == "not shown", "Steamboat: a few storms carrying the index is not shown")
rows = winters("SB1", wob=0.0, n=(4.0,), claim_days=2)
for i, x in enumerate([x for x in rows if nw(x) and x["season"] in fc.MAIN]):
    x["R"] = x["n"] * (2.0 if i // 2 % 2 else 0.95)
r = sb(rows)
check(r["votes"] == (14, 28) and failing(r) == ["storms"], "Steamboat: exactly half the storm votes is not more than half")
big = [dict(x, storm=x["storm"] + "big") for y in fc.MAIN for x in winter("SB1", y, 3, n=(4.0,), miss=0.9, wob=0.0)]
r = sb([x for y in fc.MAIN for x in winter("SB1", y, 12, n=(2.0,), miss=2.5, wob=0.0)] + big)
check(failing(r) == ['3"+ calls'] and r["outcome"] == "not shown", 'Steamboat: 3"+ calls under 1.00 block a yes')
rows = winters("SB1", miss=1.1, wob=0.0, claim_days=2)
for i, x in enumerate([x for x in rows if nw(x)]):
    x["R"] *= 0.2 if i // 2 % 3 == 0 else 1.5
r = sb(rows)
check("range" in failing(r) and r["top"] > 1.1 and r["outcome"] == "not shown", "Steamboat: a range over both 1.00 and 1.10 is not shown")

rows = [x for y in fc.MAIN for x in winter("SB1", y, 5, miss=2.0, claim_days=2)]
check(sb(rows)["outcome"] == "yes" and (sb(rows)["days"], sb(rows)["storms"], sb(rows)["other_storms"]) == (40, 20, 20), "Steamboat: 40 days, 20 storms and 20 other-flow storms are enough")
c1, o1 = (next(x for x in rows if nw(x) is w) for w in (True, False))
r = sb([x for x in rows if x is not c1])
check(r["thin"] == ["39 northwest days, needs 40"] and r["outcome"] == "too thin" and "index" not in r, "Steamboat: 39 days is too thin, and no index is worked out")
check(sb([dict(x, storm="2022-2") if x["storm"] == c1["storm"] else x for x in rows])["thin"] == ["19 northwest storms, needs 20"], "Steamboat: 19 northwest storms is too thin")
check(sb([x for x in rows if x["storm"] != o1["storm"]])["thin"] == ["19 other-flow storms, needs 20"], "Steamboat: 19 other-flow storms is too thin")
gone = [dict(x, R=99.0, wind=None, storm=x["storm"] + "?") for x in rows] + [dict(x, R=None, storm=x["storm"] + "?") for x in rows]
check(sb(rows + gone) == sb(rows), "Steamboat: a morning without wind, or without a report, is in neither group")
both = [dict(x, storm=f"{x['season']}-{int(x['storm'].split('-')[1]) // 2}") for x in rows]
r = sb(both)
check((r["storms"], r["other_storms"], r["outcome"]) == (20, 20, "yes") and fc.boot_index(*fc.split(both, "SB1", fc.MAIN), 50) != fc.boot_index(*fc.split(rows, "SB1", fc.MAIN), 50),
      "Steamboat: a storm with both flows counts on both sides and is redrawn whole")

page = {k: "\n".join(fc.sb_lines(v, 200)) for k, v in {
    "yes": lean, "no": winters("SB1", claim_days=2), "different, no use": winters("SB1", miss=1.5, base=0.6, claim_days=2),
    "not shown": with_winters({2024: 0.95}), "too thin": with_winters({}, days=1)}.items()}
check(all(v.startswith(f"# Steamboat, northwest flow: {k}\n") and fc.SB_OUTCOMES[k] in v and not re.search(r"\d{4}-\d{2}-\d{2}", v) for k, v in page.items()),
      "Steamboat: the page opens with the outcome and what it changes, and holds no date")
check("Index" not in page["too thin"] and "per inch" not in page["too thin"], "Steamboat: too thin prints counts only")
check("unknown at the summit" in page["no"] and "unknown at the summit" in page["different, no use"] and "nothing for the summit" in page["yes"], "Steamboat: no outcome speaks for the summit")
four = [x for cl in ("A1", "J1", "W1") for x in winters(cl)]
check(fc.score_lines(four, 50) == fc.score_lines(four + lean, 50) and fc.counts_lines(four, []) == fc.counts_lines(four + lean, []), "Steamboat's rows never reach the four claims' pages")

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)

    def sb_tree(amount):
        tree(root)
        f_ = root / "blend/asnow/2023-24.csv"
        f_.write_text(f_.read_text().replace(",CLN,", ",STORM,"))     # Steamboat's hours are 7 to 30: 23 at 0.25", one at 9"
        for y in fc.MAIN:
            (root / f"backtest/l0_700/CLN_{y}.csv").rename(root / f"backtest/l0_700/STORM_{y}.csv")
        for old_ in ("blend/asnow1h", "rendezvous-bowl", "backtest/obs"):
            shutil.rmtree(root / old_)
        put(root, "priv/resort_daily_snow.csv", ["resort", "date", "snow_in", "estimated"],
            [["Winter Park", "2024-01-10", 77, "no"], ["Steamboat", "2024-01-09", 77, "no"], ["Steamboat", "2024-01-10", amount, "no"]])

    sb_tree(5)
    P = ["--claim", "SB1", "--private", str(root / "priv")]
    got = fc.load_sb(root, root / "priv", True)
    check([(x["site"], x["day"], round(x["n"], 3), x["R"], round(x["wind"]["wd"])) for x in got] == [("STORM", dt.date(2024, 1, 10), 14.75, 5.0, 310)],
          "Steamboat: NBM's 06z run over 5 am to 5 am, the morning's own mid-mountain report, wind at STORM, and no other lane's files needed")
    check(fc.load_sb(root, root / "priv", False)[0]["R"] is True, "Steamboat: `counts` is told only that a report exists")
    said = []
    for amount in (5, 0, 40):
        sb_tree(amount)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            fc.main(["counts", tmp, *P])
        said.append(buf.getvalue())
    check(len(set(said)) == 1 and '| NBM 1"+, northwest | 0 / 0 | 1 / 1 | 0 / 0 | 0 / 0 | 1 / 1 |' in said[0], "Steamboat: the counts page is the same whatever fell, a reported 0 included")
    check(refused(["score", tmp, str(root / "out"), *P], "--reviewed"), "Steamboat: score refuses without --reviewed")
    with contextlib.redirect_stdout(io.StringIO()):
        fc.main(["score", tmp, str(root / "out"), "--reviewed", *P])
    check([f_.name for f_ in (root / "out").iterdir()] == ["steamboat-nw.md"], "Steamboat: score writes its own page and not the four claims'")
    (root / "backtest/l0_700/STORM_2022.csv").unlink()
    check(refused(["score", tmp, str(root / "out"), "--reviewed", *P], "STORM_2022.csv"), "Steamboat: score refuses while a wind file is missing")

# --- stress: descriptions of A1 only
def srow(i, n, r, storm, wd=200, t=-5):
    return {"site": "CLN", "day": d0 + i * D1, "season": 2023, "n": n, "R": r, "storm": storm, "wind": wind(wd, t)}


base = [srow(i, 2.0, 2.0, f"o{i % 6}") for i in range(12)] + [srow(20 + i, 8.0, 4.0, f"p{i % 6}") for i in range(12)]
hit = [srow(40, 2.0, 6.0, "c1", 300, -12), srow(41, 8.0, 8.0, "c2", 300, -12)]
check([round(x, 3) for x in fc.paired_index(hit, base, lambda r: (r["R"], r["n"]))] == [round(fc.index(hit, base), 3), 1.4, 2],
      "stress: the day's own snow as the pair gives the scored index, and the raw ratio beside it")
check(fc.paired_index(hit, base, lambda r: None if r["storm"] == "c2" else (r["R"], r["n"]))[2] == 1, "stress: a day with no pair is left out")
check(abs(fc.nearest_index(hit, base) - 14 / (2 * 1 + 8 * 0.5)) < 1e-9, "stress: nearest calls, not bands")
tail = base + hit + [srow(42, 8.0, 0.0, "c2")]          # c2 as a whole: called 16, fell 8
i, a, b, nc, no = fc.storm_total_index(tail, hit)
check((nc, no) == (2, 12) and abs(a - 14 / 18) < 1e-9 and abs(b - 72 / 120) < 1e-9, "stress: a whole storm counts its other days too")
check(fc.case_storms(tail, [((d0 + 39 * D1).isoformat(),) * 2]) == {"c1"}, "stress: a case window is on the day the snow fell, not the report's morning")
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    (root / "blend/core").mkdir(parents=True)
    (root / "backtest/obs").mkdir(parents=True)
    for y in fc.SEASONS:
        got = [("2024-01-01", "07", h) for h in (11, 17, 23, 29, 35)] + [("2024-01-02", "07", h) for h in (11, 17, 23)] \
            + [("2024-01-03", "01", h) for h in (11, 17, 23, 29)]
        (root / f"blend/core/{fc.bs.season_label(y)[:7]}.csv").write_text(
            "run_date,cycle_utc,site,lead_h,apcp_6h_mm\n" + "".join(f"{d},{c},CLN,{h},2.54\n" for d, c, h in got if y == 2023))
    w = fc.load_core_cln(root)
    check(list(w) == [dt.date(2024, 1, 2)] and abs(w[dt.date(2024, 1, 2)] - 0.4) < 1e-9, "stress: NBM water is the four periods of the 07z run, or none")
    (root / "backtest/obs/snotel_daily.csv").write_text("triplet,date,prec\nx,2024-01-01,1.0\nx,2024-01-02,1.5\nx,2024-01-04,2.0\ny,2024-01-03,9\n")
    check(fc.load_gauge(root, "x") == {dt.date(2024, 1, 2): 0.5}, "stress: a gauge day needs the total of the day before it")
    check(refused(["stress", tmp, str(root / "out")], "stress needs --reviewed"), "stress refuses without --reviewed too")

# --- the 700 hPa-only fetch
flow = {"sites": [{"code": c, "lat": 1.0, "lon": 1.0} for c in ("CLN", "JHRV", "CABTP", "GTFM")]}
calls_made, real_get = [], bf.get


def fake_get(fail_after=99, blank={}):  # noqa: B006
    def get(url, params):
        if len(calls_made) >= fail_after:
            raise bf.RateLimited("limit")
        calls_made.append((url, params["start_date"]))
        a, b = (dt.date.fromisoformat(params[k]) for k in ("start_date", "end_date"))
        n = ((b - a).days + 1) * 24
        full = blank.get(len(calls_made), n)   # {request number: hours that hold a value}
        return {"hourly": {"time": [str(i) for i in range(n)], **{k: [1.0] * full + [None] * (n - full) for k in params["hourly"].split(",")}}}
    return get


SITES = ["CLN", "JHRV", "CABTP"]
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    bf.get = fake_get(fail_after=4)
    left = bf.fetch_l0_only(flow, root, 2021, 2022, SITES, [])
    check(left == ["JHRV_2022.csv: missing", "CABTP_2022.csv: missing"], "stopped by the daily limit: what is left is named")
    bf.get = fake_get(blank={6: 0})
    left = bf.fetch_l0_only(flow, root, 2021, 2022, SITES, [])
    check(len(calls_made) == 6 and {u for u, _ in calls_made} == {bf.HIST}, "a rerun asks only for what is missing: 6 requests in all, 700 hPa only")
    check(left == ["CABTP_2022.csv: 0 of 4368 hours"] and not (root / "l0_700/CABTP_2022.csv").exists(),
          "an empty answer is reported and not kept as done")
    bf.get = fake_get()
    check(bf.fetch_l0_only(flow, root, 2021, 2022, SITES, []) == [] and len(calls_made) == 7, "complete after the next run")
    short = root / "l0_700/CLN_2021.csv"
    short.write_text("time,t,ws,wd\n" + "".join(f"{i},1,1,1\n" for i in range(2184)))
    bf.get = fake_get(blank={8: 2184})
    left = bf.fetch_l0_only(flow, root, 2021, 2022, SITES, [])
    check(len(calls_made) == 8 and left == ["CLN_2021.csv: 2184 of 4368 hours"] and not short.exists(),
          "a short file already there is asked for again, and a short answer is named and not kept")
    bf.get = fake_get()
    check(bf.fetch_l0_only(flow, root, 2021, 2022, SITES, []) == [] and len(calls_made) == 9, "the rerun fetches only that one")
    (root / "flow.json").write_text(json.dumps(flow))
    argv, sys.argv = sys.argv, ["x", "fetch-l0", str(root / "flow.json"), tmp, "2021", "2022", ",".join(SITES)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            bf.main()
    except SystemExit as e:
        code = e.code
    sys.argv = argv
    check(code == 0 and len(calls_made) == 9 and "700 hPa only" in (root / "fetch-log.md").read_text(), "the command exits 0 when all is there, and logs")
bf.get = real_get

# --- the forecast-wind log
LOG_DAY = dt.date(2026, 12, 24)                          # its cutoff: Dec 23 11Z
STEPS5 = [f"2026-12-{x}Z" for x in ("23T12:00", "23T18:00", "24T00:00", "24T06:00", "24T12:00")]


def ens_steps(dirs=(300,) * 5, temps=(-15.0,) * 5, kt=(20,) * 5):
    return [{"valid": v, "dir": d, "wind": [1, k, 99], "temp": [-40.0, t, 9.0]} for v, d, t, k in zip(STEPS5, dirs, temps, kt)]


def one_row(nbm=(("2026-12-23T09:00", "2026-12-23T10:20", 4.0),), ens=(("2026122312", "2026-12-24T00:00"), ("2026122218", "2026-12-23T03:17")),
            steps=None, day=LOG_DAY, extra=None):
    """The log's row for a morning, from invented saved runs: nbm (run, fetched, snow), ens (run, fetched[, patched])."""
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        for lane in ("nbm", fc.LOG_ENS):
            (root / "runs" / lane).mkdir(parents=True)
        for i, (run, got, snow) in enumerate(nbm):
            (root / "runs/nbm" / f"{i}.json").write_text(json.dumps(
                {"run": run and run + ":00+00:00", "fetched": got + ":00+00:00", "sites": {"CLN": {"days": [{"morning": day.isoformat(), "snow_in": snow}]}}}))
        for run, got, *patched in ens:
            (root / "runs" / fc.LOG_ENS / f"{run}.json").write_text(json.dumps(
                {"run": run, "fetched": got + "+00:00", **({"patched": patched[0] + "+00:00"} if patched else {}),
                 "sites": {"CLN": {"steps": ens_steps() if steps is None else steps}}}))
        if extra:
            extra(root)
        return next((r for r in fc.log_rows(root) if r["day"] == day), None)


r = one_row()
check((r["n"], r["flow"], r["flag"], r["nbm"], r["ens"]) == (4.0, {"wd": 300.0, "t": -15.0}, (True, False), "Dec 23 09Z", "Dec 22 18Z"),
      "a row: NBM's snow and ECMWF's flow from the newest runs in hand at 4 am MST the day before")
r = one_row(nbm=(("2026-12-23T08:00", "2026-12-23T09:20", 2.0), ("2026-12-23T09:00", "2026-12-23T11:00", 4.0), ("2026-12-23T10:00", "2026-12-23T11:01", 9.0)))
check(r["n"] == 4.0, "a file fetched at the cutoff counts, one a minute later does not")
r = one_row(nbm=(("2027-03-19T09:00", "2027-03-19T10:30", 4.0),), ens=(("2027032000", "2027-03-20T05:00"),), day=dt.date(2027, 3, 20))
check(r["n"] == 4.0, "the cutoff stays at 4 am standard time (11Z) after the clocks change")
r = one_row(nbm=(("2026-12-23T09:00", "2026-12-23T10:20", 4.0), ("2026-12-23T09:00", "2026-12-23T10:40", 5.0), ("2026-12-23T08:00", "2026-12-23T10:50", 6.0), (None, "2026-12-23T10:55", 7.0)))
check(r["n"] == 5.0, "newest run, then its latest fetch; a file without a run time is not used")
r = one_row(ens=(("2026122218", "2026-12-23T03:17", "2026-12-23T11:17"), ("2026122212", "2026-12-22T23:17")))
check(r["ens"] == "Dec 22 12Z", "a run whose missing sites were filled in later is dated by the later fetch")
r = one_row(nbm=(("2026-12-22T11:00", "2026-12-22T12:20", 4.0),), ens=(("2026122206", "2026-12-22T15:17"), ("2026122312", "2026-12-24T00:00")))
check(r["n"] == 4.0 and r["flow"] is None and "over 24 h old" in r["ens"] and r["flag"] == (None, False),
      "a run 24 h old at the cutoff is used, an older one is blank with the reason, and the flag cannot be said")
r = one_row(nbm=(("2026-12-23T10:00", "2026-12-23T11:20", 4.0),))
check(r["n"] is None and "none saved" in r["nbm"] and r["flag"] == (None, False), "nothing saved by the cutoff: blank with the reason")
r = one_row(nbm=(("2026-12-23T08:00", "2026-12-23T09:20", 4.0), ("2026-12-23T09:00", "2026-12-23T10:20", None)))
check(r["n"] is None and "no snow for this morning" in r["nbm"], "a gap in the newest NBM run is a blank, never an older run's number")
check(all(one_row(steps=ens_steps()[:i] + ens_steps()[i + 1:])["flow"] is None for i in range(5)), "any one of the five steps missing: no flow")
bad = [ens_steps() for _ in range(2)]
bad[0][2]["dir"], bad[1][2]["temp"] = None, None
check(all(one_row(steps=b)["flow"] is None and "a step is missing" in one_row(steps=b)["ens"] for b in bad), "a step without direction or temperature is a missing step")
check(one_row(ens=(("2026122218", "2026-12-23T03:17"),), nbm=(("2026-12-23T09:00", "2026-12-23T10:20", 4.0),)) is None,
      "no row until a file fetched after the cutoff shows the row is final")
f = fc.forecast_flow(ens_steps(temps=(-20.0, -10.0, -10.0, -10.0, -10.0)), LOG_DAY)
g = fc.forecast_flow(ens_steps(temps=(-10.0, -20.0, -10.0, -10.0, -10.0)), LOG_DAY)
check((f["t"], g["t"]) == (-11.25, -12.5), "the end steps weigh half")
f = fc.forecast_flow(ens_steps(dirs=(270, 270, 270, 0, 0), kt=(10, 10, 10, 10, 30)), LOG_DAY)
check(f["wd"] == 315.0, "direction is a vector mean on speed, the end steps at half weight there too")
f = fc.forecast_flow(ens_steps(dirs=(350, 350, 0, 10, 10)), LOG_DAY)
check(f["wd"] == 0.0, "directions either side of north average to north")


def flagged(n, wd, t):
    return fc.flag_of(n, {"wd": wd, "t": t})


check([flagged(*a)[0] for a in ((1.0, 280, -10.0), (0.9, 300, -15), (4, 279.999, -15), (4, 339.999, -15), (4, 340, -15), (4, 300, -9.999))]
      == [True, False, False, True, False, False], 'the flag: NBM 1"+, 280 up to but not 340 deg, -10.0 C or colder')
check([fc.flag_of(4, fc.forecast_flow(ens_steps((d,) * 5, (t,) * 5), LOG_DAY))[0] for d, t in ((280, -10.0), (340, -10.0), (280, -9.9))]
      == [True, False, False] and fc.forecast_flow(ens_steps(temps=(-9.7, -9.7, -10.0, -10.3, -10.3)), LOG_DAY)["t"] == -10.0, "five steps sitting on a boundary average to it, not a hair off")
check([flagged(4, *a) for a in ((284.9, -15), (285.1, -15), (335, -15), (334.9, -15), (300, -10.9), (300, -11.0))]
      == [(True, n) for n in (True, False, True, False, True, False)], "a flagged row is near the line when 5 deg or 1 C would lift the flag")
check([flagged(4, *a) for a in ((275, -15), (274.9, -15), (300, -9.0), (300, -8.9), (344.9, -15), (345, -15), (278, -9.5), (278, -8.5))]
      == [(False, n) for n in (True, False, True, False, True, False, True, False)], "an unflagged row is near when 5 deg, 1 C or both would raise it")
check(flagged(0.9, 281, -10.0) == (False, False), "under 1 inch nothing is near the line")
check([one_row(nbm=((f"2026-12-{d - 1}T09:00", f"2026-12-{d - 1}T10:20", 4.0),), day=dt.date(2026, 12, d))["counts"] for d in (22, 23)] == [False, True],
      "rows through Dec 22 are before the log, Dec 23 on count")

seen, real_open = [], pathlib.Path.read_text


def spy(self, *a, **k):
    seen.append(self.parent.name)
    return real_open(self, *a, **k)


def run_log(root):
    """The command itself, beside files that hold what fell, with every report reader taken away."""
    for name in ("scores/obs.csv", "backtest/obs/alta.csv"):
        (root / name).parent.mkdir(parents=True)
        (root / name).write_text("2026-12-24,77.7\n")
    saved, pathlib.Path.read_text = [(o, n, getattr(o, n)) for o, n in ((fc, "load"), (fc.bs, "load_alta"), (fc.rp, "read_resort"))], spy
    for o, n, _ in saved:
        setattr(o, n, None)
    try:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            fc.main(["log", str(root), str(root / "out.md")])
    finally:
        pathlib.Path.read_text = real_open
        for o, n, v in saved:
            setattr(o, n, v)
    page.append((buf.getvalue(), (root / "out.md").read_text()))


page = []
one_row(extra=run_log)
said, written = page[0]
check(set(seen) == {"nbm", fc.LOG_ENS} and "77.7" not in said and said.strip() == written.strip(),
      "the log opens the two saved forecast folders and nothing else, and prints no snow that fell")
check("| Dec 24 2026 | 4.0\" | Dec 23 09Z | 300.0 deg | -15.00 C | Dec 22 18Z | yes | counts |" in said
      and "| Dec 12 2026 | blank | none saved by the cutoff | blank | blank | none saved by the cutoff | can't say | before the log |" in said
      and said.count("| before the log |") == 11,
      "the page starts at Dec 12 and names every blank")
with tempfile.TemporaryDirectory() as tmp:
    check(refused(["log", tmp], "no saved runs"), "a folder that is not the run archive is refused")

steps = (HERE.parent / ".github/workflows/research-backtest.yml").read_text().split("      - name: ")[1:]
runs = {s.splitlines()[0]: s for s in steps}
winds = [n for n, s in runs.items() if "inputs.job != 'flow-winds'" not in s]
check(len(runs) == 7 and winds == ["Check out this branch (scripts and site lists)", "Check out the research-data branch",
                                   "Fetch 700 hPa wind for the flow claims only", "Publish backtest/"]
      and "if: inputs.job == 'flow-winds'" in runs[winds[2]] and "2021 2022 CLN,JHRV,CABTP" in runs[winds[2]],
      "the workflow's flow-winds choice runs the wind pull and none of the rest of the job; any other start leaves it out")
print("all checks passed")
