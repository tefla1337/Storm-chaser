#!/usr/bin/env python3
"""Checks for regrading past storms on each version of our method (research/PLAN.md section 49). Invented data only; no network, no pytest.
Run: python3 pipeline/test_regrade.py        (exits 1 on the first failure)"""
import datetime as dt
import gzip
import pathlib
import re
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "research")]
import regrade as g  # noqa: E402
import test_fam_total as live  # noqa: E402

D, o, ft = dt.date, g.o, g.ft


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def refused(f, *a):
    try:
        f(*a)
    except SystemExit as e:
        return str(e)
    return ""


def row(first=D(2025, 1, 10), lead=4, n=2, utah=10., chart=14., read=-10., place="CLN", warm=-10., y=10.):
    """first: the date of the first report morning."""
    return g.Row(place, first - dt.timedelta(days=lead), lead, n, o.p15.winter(first), utah, chart, read, warm, y)


# ---------- the versions ----------
one = lambda name, r: next(v.number(r) for v in g.VERSIONS if v.name == name)  # noqa: E731
close = lambda a, b: abs(a - b) < 1e-9  # noqa: E731
check([v.name for v in g.VERSIONS][:4] == ["plain", "m13", "m14", "m15"], "four versions, oldest first")
for day, up in ((D(2024, 12, 31), 0), (D(2025, 1, 1), 1), (D(2025, 4, 10), 1), (D(2025, 4, 11), 0)):
    check(close(one("m13", row(day)), 11 if up else 10) and close(one("plain", row(day)), 10), f"the tenth on {day}: {bool(up)}")
check(close(one("m13", row(utah=5.)), 5.5) and close(one("m13", row(utah=4.99)), 4.99), "the tenth starts at 5 inches")
for day, used in ((D(2024, 11, 17), 0), (D(2024, 11, 18), 1), (D(2025, 4, 10), 1), (D(2025, 4, 11), 0)):
    check(one("m14", row(day)) == (14 if used else one("m13", row(day))), f"the chart on {day}: {bool(used)}")
small, warm, none = row(chart=4.9), row(read=-7.), row(chart=None)
check(all(close(one(v, r), 11) for v in ("m14", "m15") for r in (small, none)), "a chart under 5 inches or none at all: Utah's middle and the tenth, before and after m15")
check(close(one("m14", warm), 11) and close(one("m15", warm), 10), "a warm storm keeps the tenth in m14 and loses it in m15")
check(close(one("m15", row(chart=4.9, read=-5.)), 10) and close(one("m15", row(chart=0., read=0.)), 11), "warm is looked at before under 5, but a dry chart isn't a warm storm")
check(one("m14", row(read=-7.1)) == 14 and one("m14", row(chart=4.96)) == 4.96, "the lines at -7 C and 5 inches, rounded as the live command rounds them")
check(all(v.number(row(place="JHRV")) == 10 for v in g.VERSIONS), "one number at Jackson")


# ---------- against the live command ----------
def command(first, lead, n, utah, chart, read):
    """What fam_total.py starts Alta at, whole inches from 3 up, on a Utah run whose two lines are 2 inches either side of `utah` over these mornings."""
    d = first - dt.timedelta(days=lead)
    run, a, b = f"{d:%Y%m%d}00", (24 * (lead - 1) + 12) // 6 - 1, (24 * (lead + n - 1) + 12) // 6 - 1
    line = lambda x: [0. if i <= a else x if i >= b else x * (i - a) / (b - a) for i in range(40)]  # noqa: E731
    j = live.saved(run, line(utah - 2), line(utah + 2))
    text = {"run": run, "tables": {"snow_total": {"times": j["times"], "rows": {"Min": [0] * 40, "Max": [99] * 40}}}}
    was, ft.chart = ft.chart, lambda *_: None if chart is None else (run, {"european": chart + 1, "american": chart - 1}, read)
    try:
        code, out, err = live.run(j, first=str(first), last=str(first + dt.timedelta(days=n - 1)), site="CLN", now=dt.datetime(d.year, d.month, d.day, 17, tzinfo=dt.timezone.utc), text=text)
    finally:
        ft.chart = was
    assert code == 0, err
    said = re.search(r"ALTA'S START: ([\d.]+)\"", out)
    return said.group(1) if said else f"{utah:.0f}"


label = int(re.search(r"\*\*`method`: current `m(\d+)`", (HERE / "SCAN.md").read_text()).group(1))
now = [v for v in g.VERSIONS if v.name != "plain" and int(v.name[1:]) <= label][-1]
cases = [(day, lead, n, utah, chart, read) for day in (D(2027, 11, 17), D(2027, 11, 18), D(2027, 12, 31), D(2028, 1, 1), D(2028, 4, 10), D(2028, 4, 11)) for lead, n in ((3, 2), (4, 3), (8, 2))
         for utah in (4.8, 5.2, 14.) for chart, read in ((22., -10.), (22., -7.), (22., -7.1), (4.9, -10.), (4.9, -5.), (5., -10.), (None, 0.))]
off = [c for c in cases if command(*c) != f"{now.number(row(*c)):.0f}"]
check(not off, f"{now.name}, the version SCAN.md names, gives the live command's number on {len(cases)} cases at its edges {off[:3]}")
check(all(any(f"{v.number(row(*c)):.0f}" != f"{now.number(row(*c)):.0f}" for c in cases) for v in g.VERSIONS if v is not now), "and every other version fails some of them")

# ---------- the storm's temperature ----------
ar = o.ar
for c in (-13., -9., -6.):
    ratio = (c - ar.FIT[0]) / ar.FIT[1]
    by = [.94 * float(ar.bend("CLN", c))] * 2 + [.9] * 6                          # mornings 2 and 3 end inside the run's first 84 hours
    got = g.read_back(np.array(by) * ratio * .5, np.full(8, .5))
    check(sorted(got) == list(range(2, 10)) and all(abs(t - c) < .15 and close(w, .5) for t, w in got.values()), f"{c} C comes back from the snow ratio, inside the first 84 hours and after")
check((g.SAVED[0][0], g.SAVED[0][1]) == tuple(ar.BEND["CLN"]) and g.SAVED[1:3] == tuple(ar.NEAR["CLN"]) and g.SAVED[3] == ar.TRIM["CLN"], "the saved rows were made with these corrections; if the live ones change, keep the numbers here and drop this check")


# ---------- the lock, and the rows ----------
def world(root, seasons, bowl=True):
    """A run a day through the first three weeks of January, members around 1 inch of snow a morning before Utah's level or the chart's factor, and a report every morning."""
    rng = np.random.default_rng(1)
    (root / "our-start").mkdir(parents=True), (root / "backtest/obs").mkdir(parents=True), (root / "rendezvous-bowl").mkdir()
    alta, jackson = ["date,new_snow,new_water,density"], ["date,bowl_in,raymer_in"]
    for s in seasons:
        for f in o.FAMS:
            with gzip.open(root / f"our-start/{s}-{f}.csv.gz", "wt") as h:
                h.write("issue,place,morning,what,m0,m1\n")
                for i in range(21):
                    t = -5. if i > 13 else -10.
                    ratio = (t - ar.FIT[0]) / ar.FIT[1]
                    wet = rng.uniform(.1, .4)
                    for p in ("CLN", "JHRV"):
                        for m in o.MORNINGS:
                            for w, v in (("water", wet), ("chart", wet * ratio * .9), ("utah", wet * ratio), ("warm", wet * t)):
                                h.write(f"{D(s + 1, 1, 2) + dt.timedelta(days=i)},{p},{m},{w},{v:.4f},{v:.4f}\n")
        for i in range(45):
            d = D(s + 1, 1, 1) + dt.timedelta(days=i)
            alta.append(f"{d},{rng.integers(0, 12)},,")
            jackson.append(f"{d},{rng.integers(0, 9)},")
    (root / "backtest/obs/alta_collins_daily.csv").write_text("\n".join(alta) + "\n")
    (root / "rendezvous-bowl/rb_daily.csv").write_text("\n".join(jackson) + "\n")


keep = o.water_factors
o.water_factors = lambda data: {(c, f, s): o.WATER[c][n] for c in o.PLACES for f, n in o.FAMS.items() for s in range(2020, 2030)}
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    world(root, (2024, 2025, 2026))
    check("locked" in refused(g.gather, root, None, (2025, 2026)), "a winter past the lock is refused")
    was, g.unlocked = g.unlocked, lambda days: None
    late = g.gather(root, None, (2026,))["CLN"]
    g.unlocked = was
    check(late and "locked" in refused(g.unlocked, [r.day for r in late]) and not refused(g.unlocked, [D(2026, 10, 31)]) and "locked" in refused(g.unlocked, [D(2025, 1, 1), D(2026, 11, 1)]), "so is any single day from November 1 2026 on, and no day before it")
    check(max(g.SEASONS) == 2025 and g.LOCK == D(2026, 11, 1), "the six winters end before it")
    rows, blind = g.gather(root, o.reports(root), (2024, 2025)), g.gather(root, None, (2024, 2025))
    odd = o.reports(root)
    odd["CLN"] = {d: v for d, v in odd["CLN"].items() if d != D(2025, 1, 20)}
    fewer = g.gather(root, odd, (2024, 2025))["CLN"]
    page = g.page(rows)
o.water_factors = keep
check(all(r.y is None for r in blind["CLN"]) and [r[:9] for r in blind["CLN"]] == [r[:9] for r in rows["CLN"]], "without the reports, the same rows and nothing of what fell")
check({(r.first, r.n) for r in rows["CLN"]} == {(m, 2) for m in range(3, 9)} | {(m, 3) for m in range(3, 8)}, "totals of 2 or 3 mornings, first due 3 to 8 out")
gone = {(r.day, r.first, r.n) for r in rows["CLN"]} - {(r.day, r.first, r.n) for r in fewer}
check(gone and all(0 <= (D(2025, 1, 20) - d).days - first < n for d, first, n in gone), "a missing report takes out the totals that need it, for every version")
some = next(r for r in rows["CLN"] if r.first == 5 and r.n == 2 and r.day == D(2025, 1, 2))
check(abs(some.read + 10) < .15 and abs(some.warm + 10) < .01 and some.chart > some.utah > 0, "the storm's temperature read back and the model's own, the chart above Utah's lines")

ts = g.stormy(rows["CLN"])
x = g.numbers(ts)
check(len({len(v) for v in x.values()}) == 1 and set(x) == {v.name for v in g.VERSIONS} and 0 < len(ts) < len(rows["CLN"]), "every version is read on the same rows")
extra = g.VERSIONS + [g.Version("m99", lambda r: 50., "wild")]
swap, g.VERSIONS = g.VERSIONS, extra
check(g.stormy(rows["CLN"]) == ts, "and a new version doesn't change them")
g.VERSIONS = swap
check(g.stormy([row(utah=5., chart=7., y=0.), row(utah=5., chart=6.9, y=30.)]) == [row(utah=5., chart=7., y=0.)], "the floor is on the two raw forecasts, never on what fell")
check(g.separate([row(D(2025, 1, d)) for d in (10, 10, 12, 14, 15, 19, 20)]) == 3, "storms of their own: first mornings five days apart")

# ---------- the grades and the words ----------
q = [row(utah=9., y=9.), row(utah=9., y=30.), row(utah=9., y=12.), row(lead=3, utah=9., y=60.)]
v = g.grade(q, np.full(4, 9.))
check(v["n"] == 4 and v["ranged"] == 3 and close(v["miss"], (0 + 21 + 3 + 51) / 4) and close(v["over"], 36 / 111) and close(v["inside"], 2 / 3) and close(v["top"], 1 / 3) and close(v["came"], 2 / 3), "miss and level on every total; the range and the odds only where the rule starts, 4 mornings out")
check(close(v["said"], g.bo.chances(np.array([9.]), np.array([4]))[0, 0]), "the odds are the brief's")
check([g.words(r) for r in ((.01, .5), (-.5, -.01), (-.1, .1), (0, .5), (-.5, 0), (0, 0))] == ["Worse on past storms", "Closer on past storms"] + ["No clear difference"] * 4, "the words: worse or closer only when the whole interval is past 0")
many = [row(D(s, 1, 5) + dt.timedelta(days=i), utah=10., y=10.) for s in range(2021, 2027) for i in range(60)]
y = np.full(len(many), 10.)
worse = np.array([12. if r.season < 2023 else 10. for r in many])
v = g.against(many, y, worse)
check(v["words"] == "Worse on past storms" and close(v["gap"], 1) and (v["closer"], v["winters"], v["changed"]) == (0, 3, 180), "a newer number 2 inches further off in half the storms: worse by 1, in the winters it changed")
v = g.against(many, worse, y)
check(v["words"] == "Closer on past storms" and close(v["gap"], -1) and v["closer"] == 3, "and the other way round")
check(g.against(many, y, y)["words"] == "No clear difference", "the same number is no difference")
check(g.pairs({"a": np.array([1.]), "b": np.array([2.]), "c": np.array([3.])}) == [("a", "b"), ("b", "c"), ("a", "c")] and g.pairs({"a": np.array([1.]), "b": np.array([1.])}) == [], "each against the one before, the newest against the first, and none where they agree")

# ---------- the page ----------
alta, jackson = page.split("## Jackson")
check(all(f"- **{b} against {a}: " in alta for a, b in (("plain", "m13"), ("m13", "m14"), ("m14", "m15"), ("plain", "m15"))), "Alta: each version against the one before, and the newest against plain")
check("against" not in jackson and "printed once" in jackson and jackson.count("| All | all versions |") == 1, "Jackson: one number, printed once")
check(all(f"| {k} | m14 | " in alta for k in g.GROUPS) and "The computed number only, not our calls" in page and "flattered" in page, "every kind of storm, and the limits, on the page")
check("--reviewed" in refused(g.main, ["run", "nowhere", "out.md"]) and refused(g.main, ["run"]) == g.__doc__, "no result before the review")
