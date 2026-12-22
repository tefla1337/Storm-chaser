#!/usr/bin/env python3
"""Checks for the flow claims (research/PLAN.md section 12) and the 700 hPa-only fetch. Invented data only; no network,
no pytest. Run: python3 pipeline/test_flow_claims.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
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
check([(c["dir"], c["t_max"], c["side"]) for c in fc.CLAIMS.values()] ==
      [((280, 340), -10.0, 1), ((235, 260), None, -1), ((250, 280), None, 1), ((300, 350), None, 1)],
      "the four claims are the ones fixed in the plan")

# --- the report's hours
h = fc.report_hours("CLN", dt.date(2024, 4, 10))
check(len(h) == 24 and h[-1] == dt.datetime(2024, 4, 10, 11, tzinfo=UTC), "Alta's hours end 11Z in April too (standard time)")
check(fc.report_hours("JHRV", dt.date(2024, 1, 10))[-1].hour == 12 and fc.report_hours("JHRV", dt.date(2024, 4, 10))[-1].hour == 11,
      "the Bowl's hours end 12Z in January and 11Z in April")

# --- storms come from NBM's call alone
d0 = dt.date(2024, 1, 1)
calls = {d0 + i * D1: n for i, n in enumerate([2.0, 1.0, 0.99, 5.0, None, 4.0, 4.0])}


def storms(w, r):
    rows = fc.build_rows(lambda s, d: calls.get(d) if s == "CLN" else None, w, r, seasons=(2023,))
    return [x["storm"] for x in rows]


a = storms(lambda s, d: wind(300), lambda s, d: 3.0)
check(len(a) == 5 and [a.index(x) for x in a] == [0, 0, 2, 3, 3], 'a storm is a run of mornings with NBM at 1"+: a drier morning or a missing forecast ends it')
check(a == storms(lambda s, d: None, lambda s, d: None), "reports and wind never change a storm")
both = fc.build_rows(lambda s, d: calls.get(d) if s != "CABTP" else None, lambda s, d: None, lambda s, d: None, seasons=(2023,))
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

# --- the pages
sites = {"A1": 1.5, "J1": 1.5, "W1": 1.0}
rows = [x for cl, m in sites.items() for x in winters(cl, per=3 if cl == "W1" else 7, miss=m, base=1.037)]
page = "\n".join(fc.score_lines(rows, 200))
check("Claims tried: 4." in page and "## J1: pass" in page and "## W1: too thin" in page, "the page says claims tried, too thin and passed")
check("Index" not in page.split("## W1")[1] and "per inch" not in page.split("## W1")[1], "a claim that is too thin prints counts only")
check(not re.search(r"\d{4}-\d{2}-\d{2}", page), "no date in the score page")


# --- from files: right run, right point, right report; `counts` never sees an amount
def put(root, path, header, rows):
    f = root / path
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("w", newline="") as fh:
        csv.writer(fh).writerows([header, *rows])


def tree(root, amount=4.0):
    M = dt.date(2024, 1, 10)
    run = M - D1
    z = lambda cyc, hh: f"{dt.datetime(run.year, run.month, run.day, cyc) + dt.timedelta(hours=hh):%Y-%m-%dT%HZ}"  # noqa: E731
    head = ["run_date", "cycle_utc", "site", "lead_start_h", "lead_end_h", "period_h", "valid_start", "valid_end", "asnow", "units", "grid_km"]
    in_ = 1 / fc.ff.M_TO_IN
    six = {"CLN": range(6, 30), "JHRV": range(7, 31), "CABTP": range(1, 37)}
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
    for s in fc.CLOCK:
        for y in fc.SEASONS:
            put(root, f"backtest/l0_700/{s}_{y}.csv", ["time", "t", "ws", "wd"], [] if y != 2023 else [
                [f"{dt.datetime(2024, 1, 9) + dt.timedelta(hours=i):%Y-%m-%dT%H:%M}", -12, 20, 310] for i in range(48)])


with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    tree(root)
    got = {x["site"]: x for x in fc.load(root, root / "priv", amounts=True)}
    check({s: round(x["n"], 3) for s, x in got.items()} == {"CLN": 6.0, "JHRV": 6.0, "CABTP": 12.0},
          "NBM's call covers exactly the report's hours, and Winter Park's is read at the resort, not Berthoud")
    check({s: x["R"] for s, x in got.items()} == {"CLN": 4.0, "JHRV": 5.0, "CABTP": 6.0},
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
    (root / "backtest/l0_700/CLN_2021.csv").unlink()
    check(refused(["score", tmp, out, "--reviewed", "--private", str(root / "priv")], "CLN_2021.csv"), "score refuses while a wind file is missing")
    check(refused(["counts", tmp, "--private", tmp], "private resort record"), "refused without the private record")

# --- the 700 hPa-only fetch
flow = {"sites": [{"code": c, "lat": 1.0, "lon": 1.0} for c in ("CLN", "JHRV", "CABTP", "GTFM")]}
calls_made, real_get = [], bf.get


def fake_get(fail_after=99, blank=()):
    def get(url, params):
        if len(calls_made) >= fail_after:
            raise bf.RateLimited("limit")
        calls_made.append((url, params["start_date"]))
        a, b = (dt.date.fromisoformat(params[k]) for k in ("start_date", "end_date"))
        n = ((b - a).days + 1) * 24
        v = None if len(calls_made) in blank else 1.0
        return {"hourly": {"time": [str(i) for i in range(n)], **{k: [v] * n for k in params["hourly"].split(",")}}}
    return get


SITES = ["CLN", "JHRV", "CABTP"]
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    bf.get = fake_get(fail_after=4)
    left = bf.fetch_l0_only(flow, root, 2021, 2022, SITES, [])
    check(left == ["JHRV_2022.csv: missing", "CABTP_2022.csv: missing"], "stopped by the daily limit: what is left is named")
    bf.get = fake_get(blank=(6,))
    left = bf.fetch_l0_only(flow, root, 2021, 2022, SITES, [])
    check(len(calls_made) == 6 and {u for u, _ in calls_made} == {bf.HIST}, "a rerun asks only for what is missing: 6 requests in all, 700 hPa only")
    check(left == ["CABTP_2022.csv: 0 of 4368 hours"] and not (root / "l0_700/CABTP_2022.csv").exists(),
          "an empty answer is reported and not kept as done")
    bf.get = fake_get()
    check(bf.fetch_l0_only(flow, root, 2021, 2022, SITES, []) == [] and len(calls_made) == 7, "complete after the next run")
    (root / "flow.json").write_text(json.dumps(flow))
    argv, sys.argv = sys.argv, ["x", "fetch-l0", str(root / "flow.json"), tmp, "2021", "2022", ",".join(SITES)]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            bf.main()
    except SystemExit as e:
        code = e.code
    sys.argv = argv
    check(code == 0 and len(calls_made) == 7 and "700 hPa only" in (root / "fetch-log.md").read_text(), "the command exits 0 when all is there, and logs")
bf.get = real_get

steps = (HERE.parent / ".github/workflows/research-backtest.yml").read_text().split("      - name: ")[1:]
runs = {s.splitlines()[0]: s for s in steps}
winds = [n for n, s in runs.items() if "inputs.job != 'flow-winds'" not in s]
check(len(runs) == 7 and winds == ["Check out this branch (scripts and site lists)", "Check out the research-data branch",
                                   "Fetch 700 hPa wind for the flow claims only", "Publish backtest/"]
      and "if: inputs.job == 'flow-winds'" in runs[winds[2]] and "2021 2022 CLN,JHRV,CABTP" in runs[winds[2]],
      "the workflow's flow-winds choice runs the wind pull and none of the rest of the job; any other start leaves it out")
print("all checks passed")
