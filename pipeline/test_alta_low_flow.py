#!/usr/bin/env python3
"""Checks for Alta's water in northwest wind (research/PLAN.md section 26). Invented data only; no network, no pytest. Needs numpy.
Run: python3 pipeline/test_alta_low_flow.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import alta_low_flow as lf  # noqa: E402
import alta_low_flow_fetch as ft  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def raises(kind, f, *a):
    try:
        f(*a)
    except kind:
        return True
    return False


def run(argv):
    """(what it printed, what it refused with)"""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            lf.main([str(a) for a in argv])
    except SystemExit as e:
        return buf.getvalue(), str(e)
    return buf.getvalue(), ""


# --- the rules' own numbers
check((lf.NW, lf.COLD_C, lf.CUT, lf.TAIL, lf.TAIL5, lf.TAIL_OPP, lf.EFFECT) == ((280, 340), -10.0, 0.10, 0.025, 0.05, 0.01, 1.10), "directions, cold line, cutoff, tails and size are the plan's")
check((lf.MIN_DAYS, lf.MIN_STORMS, lf.MIN_WINTERS, lf.WINTER_STORMS, lf.SEED, lf.BOOT_N) == (40, 20, 8, 3, 20261225, 10000), "what is thin, the seed and the redraws are the plan's")
check([lf.flow_class(*x) for x in ((280, -9.9), (339.9, -10), (340, -10), (279.9, 0))] == ["nw warm", "nw cold", "other cold", "other warm"], "280 is in, 340 is out, -10.0 is cold")

# --- wind: vector mean, ends at half weight
wd, t = lf.mean_flow([10] * 5, [0] * 5, [-8, -10, -10, -10, -12])
check(abs(wd - 270) < 1e-9 and abs(t + 10) < 1e-9, "a west wind reads 270; the temperature is the weighted mean")
check(abs(lf.mean_flow([0, 10, 10, 10, 0], [-10, 0, 0, 0, -10], [0] * 5)[0] - 288.435) < 0.01, "ends carry half weight; the direction is the mean wind's")

# --- storms, from forecasts alone
D = dt.date(2004, 12, 1)
fc = {D + dt.timedelta(i): {"n": n, "wd": 300, "t": -5, "cell": "nw warm"} for i, n in enumerate((0.1, 0.5, 0.099, 0.2, 0.2))}
rows = lf.build_days({**fc, D + dt.timedelta(6): fc[D]})
check([r["storm"] for r in rows] == ["2004-12-01"] * 2 + ["2004-12-04"] * 2 + ["2004-12-07"], "a drier day or a missing forecast ends a storm; 0.10 is in")
st = lf.storm_rows(rows, {D + dt.timedelta(i): (1.0, 9.0) for i in range(-3, 9)})
check([s["R"] for s in st] == [4.0, 3.0, 2.0], "a storm takes one morning either side, a shared one goes to the earlier storm")


# --- the index
def world(claim_rate, other_rate=2.0, winters=lf.WINTERS, cell="nw warm", big_rate=None):
    """Each winter: 6 claim storms and 8 other-flow storms (2 of them cold) of 2 days, sizes 0.15 to 1.2 inches, a wobble that is the same on both sides."""
    out = []
    for y in winters:
        for i in range(14):
            for j in range(2):
                n = (0.15, 0.3, 0.6, 1.2)[(i + j) % 4]
                c = cell if i < 6 else ("other cold" if i > 11 else "other warm")
                rate = (big_rate if big_rate and n > 0.5 else claim_rate) if i < 6 else other_rate
                w = (0.8, 1.0, 1.2)[(i + 2 * j + y) % 3]
                out.append({"day": dt.date(y, 12, 1) + dt.timedelta(5 * i + j), "winter": y, "storm": f"{y}-{i}", "n": n, "cell": c, "R": n * rate * w, "S": 12 * n * rate * w})
    return out


def split(rs):
    return lf.pick(rs, "nw warm"), lf.pick(rs, *lf.OTHERS)


one = [dict(r, R=r["n"] * (3.0 if r["cell"] == "nw warm" else 2.0)) for r in world(3)]
check(abs(lf.index(*split(one)) - 1.5) < 1e-9, "half as much again per inch forecast reads 1.50")
dry = [dict(r, R=r["n"] * (4.0 if r["n"] < 0.5 else 1.0)) for r in world(1)]
check(abs(lf.index(*split(dry)) - 1.0) < 1e-9, "a model that is worse on small forecasts in every flow reads 1.00")
few = [r for r in one if not (r["cell"] != "nw warm" and r["n"] > 1 and r["winter"] > 2004)]
check(len(lf.groups(split(few)[1])) == 3, "a band with too few other-flow days joins the one below")
b = lf.redraw(*split(one), n=500)
check(len(b) == 500 and abs(b[0] - 1.5) < 1e-9 and abs(b[-1] - 1.5) < 1e-9, "redraws keep a storm's falls and forecasts together")
check((lf.redraw(*split(world(3)), n=500) == lf.redraw(*split(world(3)), n=500)).all(), "the redraw repeats")

# --- the verdicts
check(lf.evaluate(world(3.0), "N1", 1000)["outcome"] == "shown", "a miss of half again in every winter is shown")
check(lf.evaluate(world(3.0, cell="nw cold"), "N2", 1000)["outcome"] == "shown", "the cold claim reads the cold days")
r = lf.evaluate(world(2.0), "N1", 1000)
check(r["outcome"] == "no" and r["top5"] < 1.10, "the same rate in both flows is a no")
check(lf.evaluate(world(1.0), "N1", 1000)["outcome"] == "opposite", "half the rate is the opposite")
r = lf.evaluate(world(5.0, big_rate=1.8), "N1", 1000)
check(r["outcome"] == "not shown" and not r["checks"]["(f) biggest days"], "a miss that vanishes on the biggest forecast days is not shown")
twin = [dict(x, R=x["R"] * (0.4 if x["cell"] == "other cold" else 1.6 if x["cell"] == "other warm" else 1.0)) for x in world(3.0)]
r = lf.evaluate(twin, "N1", 1000)
check(not r["checks"]["(g) same temperature"] and r["outcome"] != "shown", "a miss that is the temperature's, not the wind's, is not shown")
r = lf.evaluate(world(3.0, winters=range(2004, 2011)), "N1", 200)
check(r["outcome"] == "too thin" and "index" not in r, "seven winters are too thin, and no index is worked out")
base = {"top": 1.5, "top5": 1.4, "checks": {"a": True, "b": True}}
check(lf.outcome(base) == "shown" and lf.outcome(dict(base, checks={"a": True, "b": False})) == "not shown", "one failed check is enough")
check(lf.outcome(dict(base, top=0.99, top5=0.9)) == "opposite" and lf.outcome(dict(base, top5=1.099)) == "no", "opposite, then no, come before shown")

# --- counts and power never open the stake; score refuses
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    f, stake, gauge, page = tmp / "f.csv", tmp / "stake.csv", tmp / "g.csv", tmp / "out.md"
    days = [d for y in lf.WINTERS for d in lf.season_days(y)]
    check(len(days) == 2283 and days == ft.due(), "the fetch and the scorer hold the same 2,283 days")
    with f.open("w", newline="") as fh:
        w = csv.DictWriter(fh, ft.FIELDS)
        w.writeheader()
        for i, d in enumerate(days):
            nw, wet = (i // 7) % 3 == 0, i % 7 < 3
            u, v = (10, -6) if nw else (6, 9)
            temp = -14 if (i // 21) % 2 else -5
            w.writerow({"day": d, "bytes": 1, **{f"p{h}": 25.4 / 4 * (0.15 + 0.2 * (i % 5)) if wet else 0 for h in ft.STARTS}, **{f"n{h}": 2 if wet else 0 for h in ft.STARTS},
                        **{f"u{h}": u for h in ft.HOURS}, **{f"v{h}": v for h in ft.HOURS}, **{f"t{h}": temp for h in ft.HOURS}})
    stake.write_text("date,new_snow,new_water,density\n" + "".join(f"{d},{9 + i % 3},{0.7 + 0.1 * (i % 3)},8\n" for i, d in enumerate(days) if i % 7 < 3))
    gauge.write_text("".join(f"{d},{i * 0.1}\n" for i, d in enumerate(days)))
    text, no = run(["counts", f])
    check(not no and "the stake was never opened" in text and "fell" not in text and "**All**" in text, "counts prints counts only")
    check("refused" in run(["counts", f, stake])[1] and "refused" in run(["power", f, stake, gauge, page])[1], "counts and power will not take the stake")
    check("reviewed" in run(["score", f, stake, gauge, page])[1] and not page.exists(), "score refuses without --reviewed")
    text, no = run(["score", f, stake, gauge, page, "--reviewed"])
    check(not no and "## N1" in page.read_text() and "## N2" in page.read_text() and "At any temperature" in text, "score writes both claims")
    check(all(lf.sha8(p) in text for p in (f, stake, gauge)) and len(lf.sha8(f).split()[1]) == 8, "score prints its inputs' sha256")
    short = tmp / "short.csv"
    short.write_text("".join(f.open().readlines()[:-12]))
    check("missing" in run(["score", short, stake, gauge, page, "--reviewed"])[1], "score refuses a short download")
    check(abs(sum(x["n"] for x in lf.build_days(lf.load_forecasts(f, near=True))[:1]) - 8 / 25.4) < 1e-9, "near reads the nearest point's water")
    check(lf.load_stake(stake).get(days[4]) is None and lf.add_fallen([{"day": days[4]}], {})[0]["R"] == 0.0, "a day not in the stake's file fell dry")
check(lf.load_gauge.__doc__ and [lf.quantile([1, 2, 3, 4], q) for q in (0.025, 0.5, 1)] == [1, 2, 4], "nearest rank")

# --- the fetch: byte ranges and the four points
day = dt.date(2010, 1, 15)
steps = [f"{h}:{'0' if h == 12 else h * 10}:d=2010011500:APCP:surface:{h}-{h + 6} hour acc fcst:ENS=low-res ctl" for h in (12, 18, 24, 30)] + ["9:999:d=2010011500:APCP:surface:36-39 hour acc fcst:x"]
check(ft.ranges("\n".join(steps), "p", day) == {12: (0, 179), 18: (180, 239), 24: (240, 299), 30: (300, 998)}, "each message ends where the next begins")
check(raises(ValueError, ft.ranges, "\n".join(steps[1:]), "p", day) and raises(ValueError, ft.ranges, "\n".join(steps), "p", dt.date(2010, 1, 16)), "a missing message or another run's index is refused")
lats, lons = [90 - 0.25 * i for i in range(721)], [0.25 * i for i in range(1440)]
c = ft.corners(*ft.stake(), lats, lons)
check(abs(sum(w for *_, w in c) - 1) < 1e-9 and abs(sum(w * lats[i] for i, _, w in c) - 40.577) < 1e-9 and abs(sum(w * lons[j] for _, j, w in c) - 248.362) < 1e-9, "the four points' weights land on the stake")
print("all passed")
