#!/usr/bin/env python3
"""Checks for the day-timing test (research/PLAN.md section 28). Invented data only; no network, no pytest. Needs numpy.
Run: python3 pipeline/test_day_timing.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research"))
import day_timing as d  # noqa: E402

DAY = dt.date(2023, 1, 10)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def near(a, b):
    return bool(np.allclose(a, b))


def steps(run, inches):
    """6 h steps from the 06z run: `inches` a report morning, all in its second step (11 am to 5 pm); the hours before the first one hold 9 inches."""
    start = dt.datetime(run.year, run.month, run.day, 6, tzinfo=d.UTC)
    out = {d.ds.iso(start + i * d.ds.H6): 0.0 for i in range(27)}
    out[d.ds.iso(start)] = 9.0
    for k, x in enumerate(inches):
        out[d.ds.iso(start + (2 + 4 * k) * d.ds.H6)] = x
    return out


def main(argv):
    """(what it printed, what it refused with)"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            d.main([str(a) for a in argv])
    except SystemExit as e:
        return buf.getvalue(), str(e)
    return buf.getvalue(), ""


# --- the plan's numbers
check((d.WET_IN, d.TOTAL_IN, d.FELL_IN, d.MORNINGS) == (1, 3, 2, 6), "what a case is, the plan's")
check((d.MIN_STORMS, d.MIN_WINTERS, d.WINTER_CASES, d.WINTER_STORMS) == (20, 3, 10, 3), "what is thin, the plan's")
check((d.TAIL, d.TAIL5, d.WORTH, d.BOOT_N, d.SEED) == (0.025, 0.05, 0.02, 10000, 20261225), "tails, a gain worth showing, redraws and seed, the plan's")
check(d.SITES == ("CLN", "JHRV", "STORM", "SCEC2", "CO070") and d.AHEAD == {"1 to 2": (1, 2), "3 to 4": (3, 4), "5": (5,)}, "mountains and distances, the plan's")

# --- mornings and stretches, from forecasts alone
cut, day = d.mornings(DAY, steps(DAY, [1, 2, 0, 0, 0, 4]))
check(day == [1, 2, 0, 0, 0, 4] and cut[0][0] == dt.datetime(2023, 1, 10, 12, tzinfo=d.UTC), "a morning is 5 am to 5 am MST; the hours before the first are out")
check(d.stretches([1, 2, 0, 0.99, 3, 3]) == [(0, 1), (4, 5)], '1" is in, 0.99" ends a stretch')
check(d.stretches([5, 0, 1, 1.9, 0, 3]) == [], 'one morning is no case; nor is 2.9" together')
cases, gaps = d.build({(DAY, "CLN"): steps(DAY, [0, 1, 3, 0, 0, 0]), (DAY, "JHRV"): {}})
check(len(cases) == 1 and gaps == [(DAY, "JHRV")], "a run short of a step is left out and named")
check(cases[0]["ahead"] == 2 and cases[0]["days"] == [DAY + d.D1 * 2, DAY + d.D1 * 3] and near(cases[0]["nbm"], [0.25, 0.75]), "days ahead is the first report morning's; the shares are day_split's")

# --- storms


def case(site, first, n, nbm=None, ahead=1):
    return {"site": site, "run": DAY, "ahead": ahead, "days": [DAY + d.D1 * (first + i) for i in range(n)], "total": 10.0, "nbm": nbm or [1 / n] * n, "winter": 2022}


got = d.draw_storms([case("JHRV", 1, 2), case("CLN", 0, 2), case("CLN", 2, 3), case("STORM", 5, 2)])
check([c["storm"] for c in got] == ["2023-01-10"] * 3 + ["2023-01-15"], "mornings that overlap join, mountains too; the next morning along starts a new storm")

# --- measures on planted snow
t = d.Table(d.draw_storms([case("CLN", 0, 3, [0.2, 0.6, 0.2]), case("CLN", 9, 2, [0.75, 0.25]), case("CLN", 19, 2, [0.75, 0.25])]))
fell = np.array([[1, 8, 1, 0, 0, 0], [0, 4, 0, 0, 0, 0], [1, 0.9, 0, 0, 0, 0]], float)
ok, m = d.measures(t, fell)
check(list(ok) == [True, True, False], 'under 2" on the ground is not graded')
check(near(m["nbm"][:2], [0.2, 0.75]) and near(m["even"][:2], [0.8 - 1 / 3, 0.5]), "misplaced: the part of the storm on the wrong day")
check(near(m["gain"][:2], [0.8 - 1 / 3 - 0.2, -0.25]) and list(m["right"][:2]) == [1, 0], "the gain is against the even split; the biggest morning")
check(near(m["late"][:2], [0, 0.75]), "snow a day after NBM's reads as later")
_, tie = d.measures(d.Table(d.draw_storms([case("CLN", 0, 2, [0.6, 0.4])])), np.array([[3, 3, 0, 0, 0, 0]], float))
check(tie["right"][0] == 1 and tie["chance"][0] == 1, "two mornings tied for biggest: either is right, and chance says so")
_, tie = d.measures(d.Table(d.draw_storms([case("CLN", 0, 4, [0.4, 0.4, 0.1, 0.1]), case("CLN", 0, 4, [0.1, 0.4, 0.4, 0.1]), case("CLN", 0, 4), case("CLN", 0, 4, [0.1, 0.4, 0.4, 0.1])])),
                    np.array([[1, 5, 1, 1, 0, 0], [5, 1, 1, 1, 0, 0], [5, 1, 1, 1, 0, 0], [1, 5, 1, 5, 0, 0]], float))
check(list(tie["right"]) == [1, 0, 1, 1], "NBM's own tie counts for either of its mornings, not just the first")
check(near(tie["chance"], [1 / 2, 1 / 2, 1, 5 / 6]), "chance gets as many picks as NBM tied: 2 of 4 for one biggest, all of an even split, 5 of 6 pairs when two fell biggest")
check(near(d.by_storm(np.array([1.0, 0, 0, 5]), np.array(["a", "a", "a", "b"])), [1 / 3, 5]), "one vote a storm, however many cases")

# --- the usual shape never reads its own winter
cs = [dict(case("CLN", 3 * i, 2), winter=2021 + i % 2) for i in range(24)]
t = d.Table(d.draw_storms(cs))
share = np.where((t.winter == 2021)[:, None], [1.0, 0, 0, 0, 0, 0], [0, 1.0, 0, 0, 0, 0])
shape = d.usual(t, share, np.ones(24, bool))
check(near(shape[t.winter == 2021][0][:2], [0, 1]) and near(shape[t.winter == 2022][0][:2], [1, 0]), "the usual shape comes from the other winters")
check(near(d.usual(t, share, np.zeros(24, bool)), t.even), "with too few cases elsewhere it is the even split")


# --- verdicts on planted snow
def world(storms=20, winters=d.WINTERS):
    """Two mountains a storm, `storms` storms a winter, 2 mornings, NBM three quarters on one of them."""
    out = []
    for y in winters:
        for i in range(storms):
            for s in ("CLN", "STORM"):
                days = [dt.date(y, 11, 5) + d.D1 * (4 * i + k) for k in (0, 1)]
                out.append({"site": s, "run": days[0] - d.D1, "ahead": 1, "days": days, "total": 10.0, "nbm": [0.75, 0.25] if i % 2 else [0.25, 0.75], "winter": y})
    return d.Table(d.draw_storms(out))


def snow(t, good):
    """Falls by NBM's shares where good(i, winter), by the opposite elsewhere. i counts storms."""
    ids = {s: i for i, s in enumerate(np.unique(t.storm))}
    return np.array([(c["nbm"] if good(ids[c["storm"]], c["winter"]) else c["nbm"][::-1]) + [0] * 4 for c in t.cases]) * 10


w = world()
r = d.evaluate(w, snow(w, lambda i, y: i % 5 != 0), 500)
check(r["outcome"] == "shown" and r["storms"] == 120 and near(r["gain"], 0.25 * 0.8 - 0.25 * 0.2), "NBM right in 4 storms of 5 is shown, one vote a storm")
check(d.evaluate(w, snow(w, lambda i, y: i % 5 == 0), 500)["outcome"] == "worse", "right in 1 of 5 is worse")
check(d.evaluate(w, snow(w, lambda i, y: i % 9 < 4), 500)["outcome"] == "no gain worth showing", "right in 4 of 9 is no gain")
check(d.evaluate(w, snow(w, lambda i, y: i % 13 < 7), 500)["outcome"] == "not shown", "right in 7 of 13 is not shown")
bad = d.evaluate(w, snow(w, lambda i, y: y not in (2020, 2021)), 500)
check(bad["outcome"] == "not shown" and [k for k, v in bad["checks"].items() if not v] == ["(b) winters"], "two winters the other way block it, and only that")
one = d.evaluate(w, snow(w, lambda i, y: y != 2020), 500)
check(one["outcome"] == "shown", "one winter of six the other way does not")
patch = d.evaluate(w, snow(w, lambda i, y: y < 2022), 200)["checks"]
check(not patch["(c) since the 2022 patch"] and near(d.evaluate(w, snow(w, lambda i, y: y >= 2022), 200)["new"], 0.25), "the winters since the 2022 patch are read alone")
first = np.tile([7.5, 2.5, 0, 0, 0, 0], (len(w.n), 1))
check(not d.evaluate(w, first, 200)["checks"]["(d) the usual shape"], "a storm that always falls the same way is the usual shape's, not NBM's")
three = d.Table([dict(c, days=[*c["days"], c["days"][-1] + d.D1], nbm=[0.45, 0.5, 0.05]) for c in w.cases])
near_miss = d.evaluate(three, np.tile([5, 4.5, 0.5, 0, 0, 0], (len(w.n), 1)), 200)
check([k for k, v in near_miss["checks"].items() if not v and k[1] in "abe"] == ["(e) biggest morning"], "a gain with the biggest morning wrong every time is held back")
old = d.evaluate(world(200, (2019, 2020)), snow(world(200, (2019, 2020)), lambda i, y: True), 200)
check(old["outcome"] == "too thin", "too few winters is too thin")
small = world(3)
check(d.evaluate(small, snow(small, lambda i, y: True), 200)["outcome"] == "too thin", "18 storms is too thin")
base = {"top": 0.1, "top5": 0.09, "checks": {"a": True}}
check(d.outcome(base) == "shown" and d.outcome({**base, "checks": {"a": True, "b": False}}) == "not shown", "every check must hold")
check(d.outcome({**base, "top": -0.01, "top5": -0.02}) == "worse" and d.outcome({**base, "top5": 0.019}) == "no gain worth showing", "worse first, then no gain, before shown")
seq = d.in_order({"a": {"outcome": "shown"}, "b": {"outcome": "not shown"}, "c": {"outcome": "shown"}, "d": {"outcome": "worse"}})
check([x["outcome"] for x in seq.values()] == ["shown", "not shown", "not shown", "worse"] and seq["c"]["held"], "past the first distance not shown, none is shown")
check(all("not" in d.USE[k].lower() and 'Not "no use"' in d.USE[k] for k in ("not shown", "too thin")), "thin and not shown never read as no use")

# --- files: clocks, estimates, and what each step may read
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    for y in d.WINTERS:
        with (tmp / f"{y}-{(y + 1) % 100:02d}.csv").open("w", newline="") as fh:
            out = csv.writer(fh)
            out.writerow("run_date,cycle_utc,site,lead_start_h,lead_end_h,period_h,valid_start,valid_end,asnow,units,grid_km".split(","))
            for i in range(30):
                for s in ("CLN", "JHRV"):
                    run = dt.date(y, 12, 1) + d.D1 * (4 * i)
                    for h in range(0, 168, 6):
                        x = {12: 3, 36: 6}.get(h, 0) if i % 2 else {12: 6, 36: 3}.get(h, 0)
                        out.writerow([run, "06", s, h, h + 6, 6, "", "", f"{x * 0.0254:.6f}", "m", 0])
                    out.writerow([run, "06", s, 12, 13, 1, "", "", "9", "m", 0])       # an hourly record of the same hours: never added
    collins, co, wy = tmp / "collins.csv", tmp / "resort_daily_snow.csv", tmp / "resort_daily_snow_wy_ut.csv"
    with collins.open("w") as a, wy.open("w") as b:
        a.write("date,new_snow,new_water,total\n")
        b.write("resort,date,snow_in,estimated\n")
        for y in d.WINTERS:
            for i in range(30):
                run = dt.date(y, 12, 1) + d.D1 * (4 * i)
                for k, x in enumerate((3, 6) if i % 2 else (6, 3)):
                    a.write(f"{run + d.D1 * k},{x},0.1,0\n")                            # the stake: dated the day it fell
                    b.write(f"Jackson Hole,{run + d.D1 * (k + 1)},{x},{'yes' if i == 2 else 'no'}\n")
    co.write_text("resort,date,snow_in,estimated\n" + "".join(f"{r},2020-10-01,0,no\n" for r in ("Steamboat", "Arapahoe Basin", "Copper Mountain")))
    args = [tmp, collins, co, wy]
    fell = d.load_fallen(collins, [co, wy], True)
    check(fell["CLN", dt.date(2020, 12, 2)] == 6 and fell["JHRV", dt.date(2020, 12, 2)] == 6, "the stake's row counts for the next morning's report")
    check(("JHRV", dt.date(2020, 12, 10)) not in fell, "an estimated report is no report")
    check(set(d.load_fallen(collins, [co, wy], False).values()) == {True}, "counts and power know a morning was reported, never how much")
    renamed = tmp / "wy.csv"
    renamed.write_text(wy.read_text())
    check("no reports for JHRV" in main(["counts", tmp, collins, co, renamed])[1], "a resort file under another name is refused, not read as empty")
    fc = d.load_forecasts(tmp)
    check(len(fc) == 360 and near(d.mornings(dt.date(2020, 12, 1), fc[dt.date(2020, 12, 1), "CLN"])[1], [6, 3, 0, 0, 0, 0]), "the 6 h records only, inches")
    counts, _ = main(["counts", *args])
    check("| 1 to 2 | 360 | 180 | 354 | 180 |" in counts, "the counts: cases, storms, and those with every report")
    page, why = main(["score", *args])
    check(not page and "reviewed" in why, "score refuses without --reviewed and prints nothing")
    page, _ = main(["score", *args, "--reviewed"])
    check("## Storms starting today or tomorrow (first report 1 to 2 ahead): shown" in page and "## Storms starting 4 days out (first report 5 ahead): too thin" in page, "planted snow that follows NBM is shown; an empty distance is too thin")
    check("| today or tomorrow (1 to 2) | 180 | 10 of 10 | 5.0 of 10 | 0.0\" |" in page, "the app's table")
    (tmp / "2020-21.csv").write_text("\n".join(x for x in (tmp / "2020-21.csv").read_text().splitlines() if ",CLN,12,18," not in x) + "\n")
    with (tmp / "2021-22.csv").open() as fh:
        text = [x for x in fh.read().splitlines() if ",12,18," not in x]
    (tmp / "2021-22.csv").write_text("\n".join(text) + "\n")
    check("lack a step" in main(["counts", *args])[1], "a folder with many short runs is refused")

# --- invented snow: no skill is no gain, full skill is the most there is
w = world(30)
rng = np.random.default_rng(1)
check(d.true_gain(w, 0, 0.3, False, rng) < 0 < d.true_gain(w, 1, 0.3, False, rng), "invented snow: without skill NBM loses to even, with it NBM wins")
print("all checks passed")
