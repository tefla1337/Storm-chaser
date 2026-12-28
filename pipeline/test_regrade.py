#!/usr/bin/env python3
"""Checks for regrading past storms on each version of our method (research/PLAN.md section 51). Invented data only; no network, no pytest.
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


def row(first=D(2025, 1, 10), lead=4, n=2, utah=10., chart=14., read=-10., place="CLN", warm=-10., y=10., crest=None):
    """first: the date of the first report morning."""
    return g.Row(place, first - dt.timedelta(days=lead), lead, n, o.p15.winter(first), utah, chart, read, warm if crest is None else crest, warm, y)


# ---------- the versions ----------
one = lambda name, r: next(v.number(r) for v in g.VERSIONS if v.name == name)  # noqa: E731
close = lambda a, b: abs(a - b) < 1e-9  # noqa: E731
check([v.name for v in g.VERSIONS][:4] == ["plain", "m13", "m14", "own"], "the versions, oldest first")
for day, up in ((D(2024, 12, 31), 0), (D(2025, 1, 1), 1), (D(2025, 4, 10), 1), (D(2025, 4, 11), 0)):
    check(close(one("m13", row(day)), 11 if up else 10) and close(one("plain", row(day)), 10), f"the tenth on {day}: {bool(up)}")
check(close(one("m13", row(utah=5.)), 5.5) and close(one("m13", row(utah=4.99)), 4.99), "the tenth starts at 5 inches")
for day, used in ((D(2024, 11, 17), 0), (D(2024, 11, 18), 1), (D(2025, 4, 10), 1), (D(2025, 4, 11), 0)):
    check(one("m14", row(day)) == (14 if used else one("m13", row(day))), f"the chart on {day}: {bool(used)}")
small, warm, none = row(chart=4.9), row(read=-7.), row(chart=None)
check(all(close(one("m14", r), 11) for r in (small, none, warm)), "a chart under 5 inches, none at all, or a warm storm: Utah's middle and the tenth")
check(g.chart_or_why(row(chart=4.9, read=-5.)) == "warm" and g.chart_or_why(row(chart=0., read=0.)) == "under 5", "warm is looked at before under 5, but a dry chart isn't a warm storm")
check(one("m14", row(read=-7.1)) == 14 and one("m14", row(chart=4.96)) == 4.96, "the lines at -7 C and 5 inches, rounded as the live command rounds them")
check([one("own", row(read=a, warm=b)) for a, b in ((-10., -7.), (-7., -10.), (-10., -7.1), (-10., -7.04))] == [11, 14, 14, 11] and one("own", row(chart=4.9, warm=-5.)) == one("own", row(chart=None)) == 11, "own: the same line on the model's own temperature")
check(one("own", row(warm=-5., crest=-8.)) == 14 and one("own", row(warm=-8., crest=-5.)) == 11, "weighed as the live rule weighs it, not over all members alike")
check(all(v.number(row(place="JHRV")) == 10 for v in g.VERSIONS), "one number at Jackson")


# ---------- against the live command ----------
def command(first, lead, n, utah, chart=None, read=0., files=None, site="CLN"):
    """What fam_total.py starts at, whole inches from 3 up, on a Utah run whose two lines are 2 inches either side of `utah` over these mornings. files: saved 15-day chart runs, read by its own `chart`; without them that is stood in for by `chart` and the temperature `read`."""
    d = first - dt.timedelta(days=lead)
    run, a, b = f"{d:%Y%m%d}00", (24 * (lead - 1) + 12) // 6 - 1, (24 * (lead + n - 1) + 12) // 6 - 1
    line = lambda x: [0. if i <= a else x if i >= b else x * (i - a) / (b - a) for i in range(40)]  # noqa: E731
    j = live.saved(run, line(utah - 2), line(utah + 2))
    text = {"run": run, "tables": {"snow_total": {"times": j["times"], "rows": {"Min": [0] * 40, "Max": [99] * 40}}}}
    was = ft.chart, ft.CHART_FROM
    if files:
        ft.CHART_FROM = D(2020, 1, 1)                                            # the day it went live isn't part of the rule
    else:
        ft.chart = lambda *_: None if chart is None else (run, {"european": chart + 1, "american": chart - 1}, read, True)
    try:
        code, out, err = live.run(j, first=str(first), last=str(first + dt.timedelta(days=n - 1)), site=site, now=dt.datetime(d.year, d.month, d.day, 17, tzinfo=dt.timezone.utc), text=text if site == "CLN" else None, charts=files or ())
    finally:
        ft.chart, ft.CHART_FROM = was
    assert code == 0, err
    said = re.search(r"ALTA'S START: ([\d.]+)\"" if site == "CLN" else r"the middle of the two is ([\d.]+)\"", out)
    return said.group(1) if said else f"{utah:.0f}"


label = int(re.search(r"\*\*`method`: current `m(\d+)`", (HERE / "SCAN.md").read_text()).group(1))
names = [v.name for v in g.VERSIONS]
now, before = g.VERSIONS[names.index(g.LIVE)], g.VERSIONS[names.index(g.LIVE) - 1]                       # before: what a run saved without its temperature still gets
check([re.fullmatch(r"m\d+", n) is None or int(n[1:]) <= label for n in names[1:]] == [True] * (len(names) - 1) and before.name == "m14", f"no version here has a number past SCAN.md's m{label}; a draft has a word for a name")
cases = [(day, lead, n, utah, chart, read) for day in (D(2027, 11, 17), D(2027, 11, 18), D(2027, 12, 31), D(2028, 1, 1), D(2028, 4, 10), D(2028, 4, 11)) for lead, n in ((3, 2), (4, 3), (8, 2))
         for utah in (4.8, 5.2, 14.) for chart, read in ((22., -10.), (22., -7.), (22., -7.1), (4.9, -10.), (4.9, -5.), (5., -10.), (None, 0.))]
warmer = lambda c: row(*c[:5], read=-11. if c[5] >= -7 else -3., warm=c[5])  # noqa: E731       the ratio says the opposite
off = [c for c in cases if command(*c) != f"{now.number(warmer(c)):.0f}"]
check(not off, f"{now.name}, the one LIVE names, gives the live command's number on {len(cases)} cases at its edges {off[:3]}")
check(all(any(f"{v.number(warmer(c)):.0f}" != f"{now.number(warmer(c)):.0f}" for c in cases) for v in g.VERSIONS if v is not now), "and every other version fails some of them")
check(all(command(D(2028, 1, 9), lead, 2, u, site="JHRV") == f"{now.number(row(D(2028, 1, 9), lead, utah=u, place='JHRV')):.0f}" for lead in (3, 8) for u in (4.8, 5.9)), "at Jackson its middle, where the two lines split (the only time it gives one there)")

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
                    own = -6. if 9 < i < 14 else t                              # warm by the model, and the ratio doesn't show it
                    ratio = (t - ar.FIT[0]) / ar.FIT[1]
                    wet = rng.uniform(.1, .4)
                    for p in ("CLN", "JHRV"):
                        for m in o.MORNINGS:
                            for w, v in (("water", wet), ("chart", wet * ratio * .9), ("utah", wet * ratio), ("warm", wet * own)):
                                h.write(f"{D(s + 1, 1, 2) + dt.timedelta(days=i)},{p},{m},{w},{v:.4f},{v:.4f}\n")
        for i in range(45):
            d = D(s + 1, 1, 1) + dt.timedelta(days=i)
            alta.append(f"{d},{rng.integers(0, 12)},,")
            jackson.append(f"{d},{rng.integers(0, 9)},")
    (root / "backtest/obs/alta_collins_daily.csv").write_text("\n".join(alta) + "\n")
    (root / "rendezvous-bowl/rb_daily.csv").write_text("\n".join(jackson) + "\n")


keep = o.water_factors
o.water_factors = lambda data: {(c, f, s): o.WATER[c][n] for c in o.PLACES for f, n in o.FAMS.items() for s in range(2020, 2030)}


def one_run(root, day):
    """One invented forecast, twice: as the live 15-day chart saves it (snow15/, every 6 h) and as the past forecasts are kept (our-start/, a row a morning). Four members of one family, one far wetter than the rest, so an average isn't a middle member, and two of the other, 1.5 C colder, so members can't be counted alike;
    a temperature a morning, warm on mornings 5 and 6, next to dry on 7 to 9. The model's own is 3 C milder than the one its snow was made at, so the two versions part."""
    rng, warmth = np.random.default_rng(3), [-12., -12., -10., -11.5, -9., -5., -5.5, -10., -12., -11.]
    dry, wetter, files = [1.] * 7 + [.2] * 3, np.array([.3, .6, .9, 2.6]), []
    (root / "our-start").mkdir(parents=True)
    for f, name in o.FAMS.items():
        morning = np.maximum((np.arange(40) * 6 - 12) // 24 + 1, 1)              # the report morning each step ends up in; 12z cuts them
        t = np.array([warmth[min(m, 10) - 1] for m in morning])
        t = t - (0 if f == "ecmwf" else 1.5)
        raw = rng.uniform(.03, .09, (4, 40)) * wetter[:, None] * [dry[min(m, 10) - 1] for m in morning]
        raw = raw if f == "ecmwf" else raw[2:]
        ratio = (t - ar.FIT[0]) / ar.FIT[1] * np.where(np.arange(40) * 6 + 6 <= ar.NEAR["CLN"][0], ar.NEAR["CLN"][1] * ar.bend("CLN", t), ar.TRIM["CLN"])
        hourly = lambda v: np.repeat(v / 6, 6, 1) * o.WATER["CLN"][name]  # noqa: E731,B023
        files.append((name.lower(), {"run": f"{day:%Y%m%d}00", "every_h": 6, "sum": {"CLN": ar.reduce(hourly(raw * ratio))}, "water": {"CLN": ar.reduce(10 * hourly(raw).mean(0, keepdims=True))[0]}, "trim": ar.TRIM, "bend": ar.bent(), "crest": {"CLN": [round(10 * (x + 3)) for x in t]}}))
        with gzip.open(root / f"our-start/{day.year - (day.month < 7)}-{f}.csv.gz", "wt") as h:
            h.write("issue,place,morning,what," + ",".join(f"m{i}" for i in range(len(raw))) + "\n")
            for m in o.MORNINGS:
                k = morning == m
                for w, v in (("water", raw), ("chart", raw * ratio), ("utah", raw * 5), ("warm", raw * (t + 3))):
                    h.write(f"{day},CLN,{m},{w}," + ",".join(f"{x:.4f}" for x in v[:, k].sum(1)) + "\n")
    return files


with tempfile.TemporaryDirectory() as tmp:
    root, day = pathlib.Path(tmp), D(2021, 1, 5)
    files = one_run(root / "past", day)
    chain = g.gather(root / "past", None, (2020,))["CLN"]
    noon = lambda m: dt.datetime(2021, 1, 5, 12, tzinfo=dt.timezone.utc) + dt.timedelta(days=m)  # noqa: E731       5 am in the mountains
    off, kinds = [], {}
    for v, saved in ((now, files), (before, [(f, {k: x for k, x in j.items() if k != "crest"}) for f, j in files])):
        for f, j in saved:
            (root / v.name / "snow15" / f).mkdir(parents=True)
            (root / v.name / "snow15" / f / f"{j['run']}.json").write_text(live.json.dumps(j))
        for r in chain:
            _, inches, read, own = ft.chart(root / v.name, (noon(r.first - 1), noon(r.first + r.n - 1)), noon(0) + dt.timedelta(hours=5))
            said = command(day + dt.timedelta(days=r.first), r.first, r.n, r.utah, files=saved)
            if abs(sum(inches.values()) / 2 - r.chart) > .1 or abs(read - (r.crest if v is now else r.read)) > (.1 if v is now else .3) or own != (v is now) or said != f"{v.number(r):.0f}":
                off.append((v.name, r.first, r.n, inches, r.chart, read, r.read, r.crest, said, v.number(r)))
        kinds[v.name] = {w if isinstance(w := g.chart_or_why(r if v is before else r._replace(read=r.crest)), str) else "used" for r in chain}
check(len(chain) == 11 and not off and all(k == {"used", "warm", "under 5"} for k in kinds.values()) and any(now.number(r) != before.number(r) for r in chain),
      f"one invented forecast, saved as the live chart saves it and as the past ones are kept: the same inches, temperature and start for all {len(chain)} totals, with its temperature ({now.name}) and without ({before.name}) {off[:2]} {kinds}")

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
check(all(r.y is None for r in blind["CLN"]) and [r[:10] for r in blind["CLN"]] == [r[:10] for r in rows["CLN"]], "without the reports, the same rows and nothing of what fell")
check({(r.first, r.n) for r in rows["CLN"]} == {(m, 2) for m in range(3, 9)} | {(m, 3) for m in range(3, 8)}, "totals of 2 or 3 mornings, first due 3 to 8 out")
gone = {(r.day, r.first, r.n) for r in rows["CLN"]} - {(r.day, r.first, r.n) for r in fewer}
check(gone and all(0 <= (D(2025, 1, 20) - d).days - first < n for d, first, n in gone), "a missing report takes out the totals that need it, for every version")
some = next(r for r in rows["CLN"] if r.first == 5 and r.n == 2 and r.day == D(2025, 1, 2))
check(abs(some.read + 10) < .15 and abs(some.warm + 10) < .01 and abs(some.crest + 10) < .01 and some.chart > some.utah > 0, "the storm's temperature read back and the model's own, the chart above Utah's lines")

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
check([g.grade(q, np.full(4, v))["above"] for v in (9., 9.5, 60.)] == [.875, .75, .125], "reports above it: the share over the number, one right on it as half")
v = g.grade(q, np.full(4, 9.))
check(v["n"] == 4 and v["ranged"] == 3 and close(v["miss"], (0 + 21 + 3 + 51) / 4) and close(v["over"], 36 / 111) and close(v["inside"], 2 / 3) and close(v["top"], 1 / 3) and close(v["came"], 2 / 3), "miss and level on every total; the range and the odds only where the rule starts, 4 mornings out")
check(close(v["said"], g.bo.chances(np.array([9.]), np.array([4]))[0, 0]), "the odds are the brief's")
up, down = [1.] * 5 + [-1.], [-1.] * 5 + [1.]
check([g.words(r, by) for r, by in (((.01, .5), up), ((-.5, -.01), down), ((-.1, .1), up), ((0, .5), up), ((-.5, 0), down), ((0, 0), up))] == ["Worse on past storms", "Closer on past storms"] + ["No clear difference"] * 4, "the words: worse or closer only when the whole interval is past 0")
check([g.words((.01, .5), by) for by in ([1.] * 4 + [-1.] * 2, [1.] * 4, [1.] * 4 + [0., 0.], down)] + [g.words((-.5, -.01), [-1.] * 4 + [1.] * 2)] == ["No clear difference"] * 5, "and only when five winters or more go that way: four of six, or four in all, are not enough")
many = [row(D(s, 1, 5) + dt.timedelta(days=i), utah=10., y=10.) for s in range(2021, 2027) for i in range(60)]
y = np.full(len(many), 10.)
far = lambda last: np.array([12. if r.season < last else 10. for r in many])  # noqa: E731
v = g.against(many, y, far(2025))
check(v["words"] == "Worse on past storms" and close(v["gap"], 5 / 3) and (v["closer"], v["winters"], v["changed"]) == (0, 5, 300), "a newer number 2 inches further off in five winters of six: worse, in the winters it changed")
v = g.against(many, far(2025), y)
check(v["words"] == "Closer on past storms" and close(v["gap"], -5 / 3) and v["closer"] == 5, "and the other way round")
v = g.against(many, y, far(2023))
check(v["words"] == "No clear difference" and v["range"][0] > 0 and v["winters"] == 3, "further off in three winters only: no word, though the interval is clear of 0")
check(g.against(many, y, y)["words"] == "No clear difference", "the same number is no difference")
check(g.pairs({"a": np.array([1.]), "b": np.array([2.]), "c": np.array([3.])}) == [("a", "b"), ("b", "c"), ("a", "c")] and g.pairs({"a": np.array([1.]), "b": np.array([1.])}) == [], "each against the one before, the newest against the first, and none where they agree")

make, new = g.inventor(many), y * 1.1
center = g.tied(y, new, make, .2)
gap = lambda c: np.mean([(np.abs(new - z) - np.abs(y - z)).mean() for z in (make(c, k, .2) for k in range(1000))])  # noqa: E731
check(abs(gap(center)) < .015 and gap(y) > .04 and gap(new) < -.04, "invented reports of a true tie: neither number closer on average, on sets it wasn't fitted to")

warms = [row(d, warm=t, place=p) for d in (D(2024, 12, 31), D(2025, 1, 1), D(2025, 4, 10)) for t in (-6., -8.) for p in ("CLN", "JHRV")]
early, late = ([r for r in warms if g.GROUPS[k](r)] for k in ("Warm, November and December", "Warm, January 1 to April 10"))
check([g.due(r) for r in early] == [(12, 31)] and [g.due(r) for r in late] == [(1, 1), (4, 10)] and all(r.place == "CLN" and r.warm == -6 for r in early + late), "warm storms at Alta, the tenth's months apart from the ones before")

# ---------- the page ----------
alta, jackson = page.split("## Jackson")
check(all(f"- **{b} against {a}: " in alta for a, b in (("plain", "m13"), ("m13", "m14"), ("m14", "own"), ("plain", "own"))), "Alta: each version against the one before, and the newest against plain")
check("against" not in jackson and "printed once" in jackson and jackson.count("| All | all versions |") == 1, "Jackson: one number, printed once")
check(all((f"| {k} | m14 | " in alta) == (k != "Warm, November and December") for k in [*g.GROUPS, "Every total"]) and "clears nothing" in page and "The computed number only, not our calls" in page and "flattered" in page, "every kind of storm there is, the totals without a floor, and the limits, on the page")
cells = {k.strip("| "): [c.strip() for c in rest.strip("| ").split("|")] for line in alta.split("by kind of storm")[-1].splitlines() if re.match(r"\| \w+ against", line) for k, rest in [line[1:].split("|", 1)]}
check(len(cells) == 4 and all(len(cs) == len(g.GROUPS) and all(c in ("none", "the same number") or re.search(r"\); closer in \d of \d winters; \d+ storms?$", c) for c in cs) for cs in cells.values()), "every kind's difference has its winters closer and storms changed beside it")
for i, q in ((3, [r for r in ts if g.GROUPS["The rest"](r)]), (-1, rows["CLN"])):
    x = g.numbers(q)
    v = g.against(q, x["m13"], x["m14"])
    check(v["changed"] and f"closer in {v['closer']} of {v['winters']} winters; {v['storms']} storm" in cells["m14 against m13"][i], "and they are that kind's own counts")
check("These lines carry no word" in alta and "isn't a finding" in alta, "and the page says those lines have no word and no five-of-six guard")
check("average 6\"+" in page.split("## ")[0], "the page says what the floor is")
check("--reviewed" in refused(g.main, ["run", "nowhere", "out.md"]) and refused(g.main, ["run"]) == g.__doc__, "no result before the review")
