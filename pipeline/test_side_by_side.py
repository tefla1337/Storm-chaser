#!/usr/bin/env python3
"""Tests for side_by_side.py. Made-up forecasts, reports and charts only; no network, no pytest.
Run from anywhere: python3 pipeline/test_side_by_side.py   (exits 1 on the first failure)"""
import csv
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import side_by_side as sb  # noqa: E402

D = dt.date
BEFORE, EARLY, OPEN = D(2027, 2, 9), D(2027, 2, 10), D(2027, 5, 1)


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ------------------------------------------------------------------ a made-up season
COLS = ["issued", "site", "source", "note", "snow_ml", "nbm_snow", "nbm_old_point", "obs_snow", "snow_from", "snow_to", "counted"]
DAYS = [D(2027, 1, 6) + dt.timedelta(3 * i) for i in range(24)]       # 24 storms of one morning each, at Jackson
FELL = [3 + i % 5 for i in range(24)]


def chart(day, euro=5.0, amer=8.0, flat=False):
    """The 00z run of `day`: totals that climb steadily to give `euro` and `amer` per 24 h; flat: both lines lie on each other."""
    t0 = dt.datetime.combine(day, dt.time(0), dt.timezone.utc)
    n = 40
    e, g = ([round(x / 4 * (i + 1), 2) for i in range(n)] for x in ((amer, amer) if flat else (euro, amer)))
    flags = ["overlap" if flat else ""] * n
    return {"run": f"{day:%Y%m%d}00", "status": "read", "reason": "", "title": {"lat": 43.587, "lon": -110.871, "members": 82}, "in_per_px": 0.1,
            "y_range": [0.0, 200.0], "T": {"gefs": 15.0, "ecmwf": 15.0}, "ecmwf": e, "gefs": g, "flags": {"ecmwf": flags, "gefs": flags},
            "times": [f"{t0 + dt.timedelta(hours=6 * i + 6):%Y-%m-%dT%H:%MZ}" for i in range(n)]}


def snow(day, ours, fell, lead=1, site="JHRV", source="system", nbm=4.0, to=None, note="", old=False, counted=True):
    return {"issued": day - dt.timedelta(lead), "site": site, "source": source, "note": note, "snow_ml": ours, "nbm_snow": nbm, "nbm_old_point": old,
            "obs_snow": fell, "snow_from": day, "snow_to": to or day, "counted": counted}


def season(root, rows, charts, short=(), log=(), late=()):
    """Write a main checkout, an obs archive, a runs archive and a posting log under root; returns side_by_side's four arguments."""
    main, archive, runs, posts = (root / x for x in ("main", "archive", "runs", "posts.csv"))
    for p in (main / "live", main / "pipeline", archive / "scores", archive / "latest", runs / "utah" / "jhrv-fam"):
        p.mkdir(parents=True)
    shutil.copy(HERE / "obs.json", main / "pipeline")
    shutil.copy(HERE / "flow.json", main / "pipeline")
    with (archive / "scores" / "scored_snow.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(rows)
    for name in ("hrrr", "rrfs"):
        with (archive / "scores" / f"scored_{name}.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerows([["source", "site", "day", "forecast", "obs", "counted"], *(x for x in short if x[0].startswith(name))])
    (main / "live" / "forecasts.csv").write_text("# made up\nissued,site,start,end,snow_ml,source,note,snow_from,snow_to\n" + "".join(f"{x}\n" for x in log))
    for c in charts:
        (runs / "utah" / "jhrv-fam" / f"{c['run']}.json").write_text(json.dumps(c))
    with posts.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["product", "run", "first_last_modified", "first_fetched", "sites_at_first_seen"])
        for c in charts:
            when = f"{c['run'][:4]}-{c['run'][4:6]}-{c['run'][6:8]}T{'20:00' if c['run'] in late else '12:00'}Z"
            w.writerow(["ens-JHRV", c["run"], when, when, ""])
    return main, archive, runs, posts


def rows_of(*a, **k):
    with tempfile.TemporaryDirectory() as t:
        return sb.build(*season(pathlib.Path(t), *a, **k))


def full(fell=FELL):
    """The 24 storms with every source there: ours 5, NBM 4, European 5, American 8, NWS 6, HRRR 3, RRFS 7, the average 4.5."""
    rows, short, log = [], [], []
    for day, x in zip(DAYS, fell):
        rows += [snow(day, 5, x), snow(day, 6, x, source="nws", note="n; point 43.6 -110.9; x")]
        short += [["hrrr-model", "JHRV", day, 3, x, True], ["rrfs-model", "JHRV", day, 7, x, True], ["rrfs-utah", "JHRV", day, 7, x, True]]
        a = day - dt.timedelta(1)
        log += [f"{a},JHRV,{day},{day},{v},{s},run={a:%Y%m%d}12 top=5.0 x,{day},{day}" for s, v in (("three-way", 4.5), ("nbm-alone", 4))]
    return rows, [chart(d - dt.timedelta(1)) for d in DAYS], short, log


A = rows_of(*full())
check(len(A) == 24 and all(set(r["f"]) == {"ours", "nbm", "ecmwf", "gefs", "nws", "hrrr", "rrfs", "rrfs-utah", "three-way"} for r in A),
      "every source lands on the row it belongs to")
check({m: round(v, 2) for m, v in A[0]["f"].items()} == {"ours": 5, "nbm": 4, "ecmwf": 5, "gefs": 8, "nws": 6, "hrrr": 3, "rrfs": 7, "rrfs-utah": 7, "three-way": 4.5},
      "with its own number: the charts give 24 h, not the total since the run began")

# ------------------------------------------------------------------ nothing can be read early
B = rows_of(*full([x + 9 for x in FELL]))
check(sb.page(A, BEFORE) == sb.page(B, BEFORE), "before Feb 10 the page is the same to the byte whatever fell")
lines = [x for x in sb.page(A, BEFORE).splitlines() if " said" in x and x.startswith("|")]
check(len(lines) > 20 and all(re.search(r"said \| \d+ \| \d+ \| — \| — \| — \| — \|$", x) for x in lines), "and every line of it is two counts and no miss")
early = sb.page(A, EARLY)
check(sb.EARLY_FROM == EARLY and sb.OPEN == OPEN and sb.page(B, EARLY) != early, "from Feb 10 the misses print")
for m in sb.HELD:
    lines = [x for x in early.splitlines() if re.match(rf"\| {re.escape(sb.NAMES[m])}, \d", x)]
    check(len(lines) == 2 and lines[0].endswith("| 24 | 24 | — | — | — | — |") and lines[1].endswith("| — | — | — | — |"), f"{sb.NAMES[m]} stays counts only until May 1")
check(all(f"| {sb.NAMES[m]}, 3\"+ said: **" in sb.page(A, OPEN) for m in sb.HELD), "and prints on May 1")
check(set(sb.HELD) < set(sb.OTHERS) and not set(sb.HELD) & set(sb.TOGETHER), "no held model sits in the table of four")
check(all(x in early for x in ('| All four, 3"+ said: **Our call**', '| NWS point forecast, 3"+ said: **NBM**')), "the four and NWS print from Feb 10")
fig = sb.figures(A, sb.TOGETHER)
want = sum(abs(8 - x) for x in FELL) / 24
check(abs(fig["gefs"][0] - want) < 1e-9 and f'**Utah charts, American** | 24 | 24 | {want:.1f}"' in early, "the American miss is the one worked out by hand")
closer = sum(abs(5 - x) < abs(4 - x) for x in FELL)
check(fig["ours"][2:] == (closer, 24 - closer, 0), "so are the storms closer and farther than NBM")

# ------------------------------------------------------------------ the same rows for all
gone = [dict(r, f={m: v for m, v in r["f"].items() if m != "ecmwf"}) if i < 3 else r for i, r in enumerate(A)]
check(len(sb.pick(gone, sb.TOGETHER, 3)) == 21, "a row one of the four lacks is left out for all four")
check(len(sb.pick(gone, ("ours", "nbm", "nws"), 3)) == 24, "and stays where that one isn't compared")


def one(n, first, last=None, region="Jackson", rep=0, **f):
    return {"site": n, "region": region, "first": D(2027, 1, first), "last": D(2027, 1, last or first), "lead": 1, "rep": rep, "guess": False, "f": f, "why": {}}


quiet = one("a", 5, ours=1, nbm=2, rep=12)
check(sb.pick([quiet], ("ours", "nbm"), 3) == [] and sb.pick([one("a", 5, ours=1, nbm=3)], ("ours", "nbm"), 3) != [],
      "a row is in when any member said 3\", never because 12\" fell")

# ------------------------------------------------------------------ storms
xs = [one("a", 5, 6), one("b", 6, 7), one("a", 8), one("a", 10), one("c", 6, region="Utah")]
check(sorted(map(len, sb.storms(xs))) == [1, 1, 3], "mornings that touch or overlap in one region are one storm; a dry morning or another region splits them")
check(sorted(map(len, sb.storms([one("a", 1, 9), one("a", 2), one("a", 8)]))) == [3], "a long call holds the later ones inside it")
two = [one("a", 5, ours=4, nbm=4, rep=0), one("b", 5, ours=4, nbm=4, rep=0), one("c", 5, ours=4, nbm=4, rep=0), one("a", 15, ours=4, nbm=4, rep=4)]
f2 = sb.figures(two, ("ours", "nbm"))
check(f2["ours"][:2] == (2, 2) and f2["ours"][2:] == (0, 0, 2) and f2["rep"] == 2, "three rows of one storm weigh as much as one row of another")

few = sb.page(A[:19], OPEN)
check("| All four, 3\"+ said | 19 | 19 | — |" in few, "19 rows print counts only")
packed = [dict(A[0], first=D(2027, 1, 1 + 3 * (i % 9)), last=D(2027, 1, 1 + 3 * (i % 9))) for i in range(27)]
check("| All four, 3\"+ said | 27 | 9 | — |" in sb.page(packed, OPEN), "nor do 27 rows of 9 storms")

# ------------------------------------------------------------------ what a row may use
day = DAYS[0]
C = [chart(day - dt.timedelta(1))]


def only(row, charts=C, **k):
    got = rows_of([row], charts, **k)
    return got[0] if got else None


old = only(snow(day, 5, 4, old=True))
check("nbm" not in old["f"] and "km from the resort" in old["why"]["nbm"] and not sb.pick([old], sb.TOGETHER, 0), "NBM read at the old point gives no number, so no line")
check("nbm" not in only(snow(day, 5, 4, nbm=""))["f"], "nor does a row with none saved")
late = only(snow(day, 5, 4), late=(C[0]["run"],))
check("ecmwf" not in late["f"] and "10 am" in late["why"]["ecmwf"], "a chart that came up after 10 am isn't used")
check("not saved" in only(snow(day, 5, 4), charts=[])["why"]["gefs"] or "10 am" in only(snow(day, 5, 4), charts=[])["why"]["gefs"], "a chart we don't have gives none")
hid = only(snow(day, 5, 4), charts=[chart(day - dt.timedelta(1), flat=True)])
check("ecmwf" not in hid["f"] and hid["why"]["ecmwf"] == "hidden under the other line", "two lines on top of each other, known only within inches, give no number")
sm = only(snow(day, 5, 4, site="SMASS"))
check(sm["why"]["ecmwf"] == sm["why"]["gefs"] == sb.NO_HOUR and "ours" in sm["f"] and not sm["guess"], "Snowmass has no stated hour, so no chart number, and says why")
gt = only(snow(day, 5, 4, site="GTFM"))
check("ours" in gt["f"] and gt["why"]["gefs"] == "no Utah chart saved for this resort", "a Targhee call, which has a stated hour but no saved chart, builds without one")
three = only(snow(day, 9, 9, to=day + dt.timedelta(2)))
check(round(three["f"]["ecmwf"], 1) == 15 and round(three["f"]["gefs"], 1) == 24, "a call over three mornings adds the charts up over the same three")
next_day = [["hrrr-model", "JHRV", day, 3, 4, True]]
check("hrrr" in only(snow(day, 5, 4), short=next_day)["f"] and "hrrr" not in only(snow(day, 5, 4, lead=2), short=next_day)["f"]
      and "hrrr" not in only(snow(day, 5, 4, to=day + dt.timedelta(1)), short=next_day)["f"], "HRRR joins only a call for the next morning alone")
at = [["hrrr-model", "CO070", day, 3, 4, True], ["hrrr-model-resort", "CO070", day, 6, 4, True]]
check(only(snow(day, 5, 4, site="CO070"), short=at)["f"]["hrrr"] == 6, "at Copper HRRR is read at the resort")
check(only(snow(D(2026, 12, 17), 5, 4)) is None and only(snow(D(2026, 12, 18), 5, 4)) is not None, "our calls count from those made Dec 17")
check(only(snow(D(2027, 4, 30), 5, 4)) is not None and only(snow(D(2027, 4, 30), 5, 4, to=D(2027, 5, 1))) is None, "up to the Apr 30 report")
check(only(snow(day, 5, 4, counted=False)) is None and only(snow(day, 5, 4, source="nws")) is None, "only our counted calls make a row")

# ------------------------------------------------------------------ Winter Park, on inferred hours
check(sb.INFERRED == {"CABTP": "05:00"} and not sb.sf.report_clocks(HERE.parent)["CABTP"], "Winter Park's 5 am is this page's guess; obs.json still states none")
check([p.name for p in HERE.glob("*.py") if re.search(r"import side_by_side|side_by_side import", p.read_text())] == [HERE.joinpath("test_side_by_side.py").name],
      "and no other script can read it")
RUN = f"{day - dt.timedelta(1):%Y%m%d}12"      # 12z the day before = 5 am MST, so the report's 24 h are its hours 0 to 24
SAVE = ["run_utc", "site", "part", "member", "var", "lead_h", "value_in", "point_lat", "point_lon", "point_km", "status", "note"]


def at_wp(change=lambda main, runs: None, **k):
    """The one row of a Winter Park call, from a made-up save: at the resort RRFS 6 (members 5 and 7) and HRRR 3, at the plume point 20 and 30, Utah's chart 9."""
    def line(site, part, member, v, var="asnow"):
        return [[RUN, site, part, member, var, h, v * h / 24, 39.9, -105.8, 1, "ok", ""] for h in ((0, 24) if part == "B" else (24,))]
    with tempfile.TemporaryDirectory() as t:
        paths = season(pathlib.Path(t), [snow(day, 5, 4, site="CABTP", **k)], [])
        main, _, runs, posts = paths
        (runs / "utah" / "cabtp-fam").mkdir()
        (runs / "utah" / "cabtp-fam" / f"{C[0]['run']}.json").write_text(json.dumps(C[0]))
        posts.write_text(posts.read_text() + f"ens-CABTP,{C[0]['run']},{day - dt.timedelta(1)}T12:00Z,{day - dt.timedelta(1)}T12:00Z,\n")
        (runs / "rrfs").mkdir()
        with (runs / "rrfs" / "20270105.csv").open("w", newline="") as f:
            csv.writer(f).writerows([SAVE, *line("CABTP-resort", "A", "control", 5), *line("CABTP-resort", "A", "m001", 7), *line("CABTP", "A", "control", 20),
                                     *line("CABTP", "A", "m001", 20), *line("CABTP-resort", "H", "hrrr", 3), *line("CABTP", "H", "hrrr", 30),
                                     *line("CABTP", "B", "mean", 9, "snow_utah")])
        (runs / "rrfs" / "20270105-log.csv").write_text(f"run_utc,site,part,status,detail\n{RUN},*,A,members,n=1 listed besides the control: m001\n{RUN},CABTP,B,verified,made up\n")
        change(main, runs)
        return sb.build(*paths)[0]


wp = at_wp()
check({m: round(v, 2) for m, v in wp["f"].items()} == {"ours": 5, "nbm": 4, "ecmwf": 5, "gefs": 8, "hrrr": 3, "rrfs": 6, "rrfs-utah": 9} and wp["guess"],
      "Winter Park's models are summed over the 24 h to 5 am, HRRR and RRFS at the resort, and the row is marked")
check(set(at_wp(lead=2)["f"]) == {"ours", "nbm"}, "HRRR and RRFS still join only a call for the next morning")


def stated(main, runs):
    p = main / "pipeline" / "obs.json"
    x = json.loads(p.read_text())
    x["reports"]["CABTP"][0]["report_mt"] = "05:00"
    p.write_text(json.dumps(x))


told = at_wp(stated)
check(not told["guess"] and "ecmwf" in told["f"] and "hrrr" not in told["f"], "an hour stated in obs.json wins: no guess, and HRRR and RRFS come from the scorer's files")
mixed = [dict(r, guess=i < 3) for i, r in enumerate(A)]
text = sb.page(mixed, BEFORE)
check('| All four, 3"+ said | 24 (3 by guessed hours) | 24 | — |' in text and '| HRRR, 3"+ said | 24 (3 by guessed hours) |' in text and '| NWS point forecast, 3"+ said | 24 | 24 |' in text,
      "a line says how many of its rows are on guessed hours, where that touches it")
check("= Winter Park, which" in text and "= Winter Park, which" not in sb.page(A, BEFORE), "and the page explains the guess only while a row rests on it")
check('**NBM** | 24 (3 by guessed hours) | 24 | ' in sb.page(mixed, EARLY), "also once misses print")

a = day - dt.timedelta(1)


def avg(run, source, v):
    return f"{a},JHRV,{day},{day},{v},{source},run={a:%Y%m%d}{run} top=5.0 x,{day},{day}"


both = [avg("06", "three-way", 3), avg("06", "nbm-alone", 2), avg("12", "nbm-alone", 2), avg("12", "three-way", 6)]
check(only(snow(day, 5, 4), log=both)["f"]["three-way"] == 6, "the average is the day's last run's")
check("three-way" not in only(snow(day, 5, 4), log=both[:3])["f"], "a last run without an average gives none, not an older run's")

# ------------------------------------------------------------------ the command itself
with tempfile.TemporaryDirectory() as t:
    paths = season(pathlib.Path(t), *full())
    out = paths[1] / "latest" / "side-by-side.md"
    before = {p: p.read_bytes() for p in pathlib.Path(t).rglob("*") if p.is_file()}

    def run(*args):
        return subprocess.run([sys.executable, str(HERE / "side_by_side.py"), *map(str, args)], capture_output=True, text=True)
    ok = run(*paths)
    check(ok.returncode == 0 and out.read_text().startswith("# Our call and the models"), "the command writes its page")
    check({p: p.read_bytes() for p in pathlib.Path(t).rglob("*") if p.is_file() and p != out} == before, "and nothing else")
    out.write_text("yesterday's page")
    for i, what in ((1, "scores"), (2, "charts"), (3, "posting log")):
        bad = [*paths]
        bad[i] = pathlib.Path(t) / "nowhere"
        check(run(*bad).returncode == 1 and out.read_text() == "yesterday's page", f"without the {what} it fails and leaves the last page")
print("all passed")
