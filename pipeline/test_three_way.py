#!/usr/bin/env python3
"""Checks for three_way.py and the scorer's "Three-model start" block. Made-up data only; no network, no pytest. Run from anywhere:
python3 pipeline/test_three_way.py (exits 1 on the first failure)."""
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight as pf  # noqa: E402
import score_forecasts as sf  # noqa: E402
import three_way as tw  # noqa: E402

D, UTC = dt.date, dt.timezone.utc


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def utc(text):
    return dt.datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


# ------------------------------------------------------------------ a made-up archive
def archive(root, runs):
    """runs: {(run, site): {"U": rate, "N": rate, "H": rate, "chart": status}}: steady inches an hour; a member left out is not saved."""
    files = {}
    for (run, site), m in runs.items():
        t0 = dt.datetime.strptime(run, "%Y%m%d%H")
        short, plume, log = (files.setdefault(k, []) for k in (f"shortrange/{run[:8]}.csv", f"rrfs/{run[:8]}.csv", f"rrfs/{run[:8]}-log.csv"))
        for point, k in (("resort", 1), ("chart", 9)):   # the chart's point holds other numbers: never read
            short += [[run, "nbm", site, point, h - 1, h, m["N"] * k] for h in (range(1, 31) if "N" in m else ()) if h not in m.get("gap", ())]
            short += [[run, "hrrr", site, point, 0, h, m["H"] * h * k] for h in ((5, 6, 23, 24, 29, 30) if "H" in m else ())]
        if "U" in m:
            log.append([run, site, "B", m.get("chart", "verified"), "why"])
            plume += [[run, site, "B", "mean", "snow_utah", h, f"{t0 + dt.timedelta(hours=h):%Y-%m-%dT%HZ}", m["U"] * h, "", "px", 0, 0, 0,
                       m.get("chart", "verified"), ""] for h in range(61)]
    heads = {"shortrange": ["run_utc", "model", "site", "point", "lead_start_h", "lead_end_h", "inches"], "log": ["run_utc", "site", "part", "status", "detail"],
             "rrfs": ["run_utc", "site", "part", "member", "var", "lead_h", "valid_utc", "value_in", "file_value", "file_units", "point_lat", "point_lon",
                      "point_km", "status", "note"]}
    for name, rows in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", newline="") as f:
            csv.writer(f).writerows([heads["log" if "-log" in name else name.split("/")[0]], *rows])


ALL = {"U": 0.3, "N": 0.1, "H": 0.2}


def built(runs, now, site="CO070"):
    with tempfile.TemporaryDirectory() as tmp:
        archive(pathlib.Path(tmp), runs)
        return next(x for x in tw.build(HERE.parent, pathlib.Path(tmp), utc(now)) if x["site"] == site)


near = lambda a, b: a is not None and abs(a - b) < 1e-6  # noqa: E731

# ------------------------------------------------------------------ which report, which run
clock = sf.report_clocks(HERE.parent)
check(all(clock[s] for s in tw.SITES) and "CABTP" not in tw.SITES and "SMASS" not in tw.SITES and len(tw.SITES) == 5,
      "five sites, each with a report clock in obs.json; not Winter Park or Snowmass")
check([tw.next_report(utc(t), "05:00")[0] for t in ("2027-01-11 17:00", "2027-01-12 00:15", "2027-01-12 10:59", "2027-01-12 11:05", "2027-01-12 12:00")]
      == [D(2027, 1, 12)] * 3 + [D(2027, 1, 13)] * 2, "10 am, 5:15 pm and 3:59 am MST all read the same next report; at 4:05 am, the overnight update's start, it is tomorrow's")
check(built({("2027011206", "CO070"): ALL}, "2027-01-12 11:40")["average"] is not None, "4:40 am: tomorrow's report from the 06z run, all three members")
check(tw.next_report(utc("2027-01-12 11:30"), "04:00 MST")[0] == D(2027, 1, 13), "Alta's report ends at 4 am MST")
both = {("2027011106", "CO070"): ALL, ("2027011112", "CO070"): {"U": 0.6, "N": 0.2, "H": 0.4}}
x = built(both, "2027-01-12 00:15")
check(x["run"] == "2027011112" and near(x["got"]["N"], 4.8) and near(x["got"]["H"], 9.6) and near(x["got"]["U"], 14.4) and near(x["average"], 9.6),
      "both runs whole: the 12z over its first 24 h, a plain average, NBM and HRRR at the resort's point")
x = built({**both, ("2027011112", "CO070"): {"N": 0.2, "H": 0.4}}, "2027-01-11 17:05")
check(x["run"] == "2027011106" and near(x["average"], 4.8) and near(x["got"]["N"], 2.4),
      "12z chart not in: all three from the 06z, never 12z NBM and HRRR beside a 06z chart")
x = built({("2027011106", "CLN"): ALL, ("2027011112", "CLN"): {"U": 9, "N": 9, "H": 9}}, "2027-01-12 00:15", "CLN")
check(x["run"] == "2027011106" and near(x["average"], 4.8), "Alta's 24 h start at 11Z, so a 12z run is never used there")
x = built({("2027040506", "CO070"): ALL, ("2027040512", "CO070"): {"U": 9, "N": 9, "H": 9}}, "2027-04-06 00:15")
check(x["run"] == "2027040506" and near(x["average"], 4.8), "daylight time: the 5 am report's 24 h start at 11Z, so the 06z run")
x = built({("2027031312", "CO070"): ALL}, "2027-03-14 00:15")
check(near(x["got"]["N"], 2.3) and near(x["average"], 4.6), "the night the clocks change is 23 h for every member")
check(built({("2027011100", "CO070"): ALL, ("2027011006", "CO070"): ALL, ("2027011118", "CO070"): ALL}, "2027-01-12 02:00")["average"] is None,
      "a 00z, an 18z or yesterday's run never stands in")

# ------------------------------------------------------------------ a member missing
for name, m in {"no chart": {"N": 0.1, "H": 0.2}, "unverified chart": {**ALL, "chart": "unverified"}, "no HRRR": {"U": 0.3, "N": 0.1}}.items():
    x = built({("2027011112", "CO070"): m}, "2027-01-12 00:15")
    text = tw.page([x], utc("2027-01-12 00:15"))
    check(x["average"] is None and near(x["got"]["N"], 2.4) and '**2.4"** NBM, NO AVERAGE' in text and "average |" not in text,
          f"{name}: no average, and the start is NBM")
x = built({("2027011112", "CO070"): {**ALL, "gap": (7,)}}, "2027-01-12 00:15")
check(x["got"]["N"] is None and x["average"] is None and "NO AVERAGE: `latest/nbm.md`" in tw.page([x], utc("2027-01-12 00:15")),
      "one NBM hour missing: NBM is missing, not short, and the page points to nbm.md")
check("06z Utah chart" in " ".join(built({("2027011112", "CO070"): {"N": 0.1, "H": 0.2}}, "2027-01-12 00:15")["why"]), "it says what each run lacked")

# ------------------------------------------------------------------ Alta with the Weather Service in (header, ALTA)
def grids(*sums, issued="2027-01-11T10:00:00+00:00", stem="202701111100", days=(12, 13)):
    """One stored fetch of the Weather Service's grid at Alta: sums[i] inches for the report of January days[i], in four even steps."""
    rows = [{"t": t.isoformat(), "snow_in": total / 4} for total, n in zip(sums, days) for t in tw.nr.needed(D(2027, 1, n), D(2027, 1, n))]
    return [(stem, {"sites": {"CLN": {"update": issued, "point": {"lat": 40.577, "lon": -111.638}, "rows": rows}}})]


def nbm(inches, run="2027-01-11T19:00Z", day="2027-01-13"):
    return {"run": run, "sites": {"CLN": {"days": [{"morning": day, "snow_in": inches}]}}}


def alta(g, n, now="2027-01-12 00:15", average=6.0, site="CLN", day=D(2027, 1, 12)):
    x = {"site": site, "day": day, "end": utc("2027-01-12 11:00"), "run": "2027011112", "got": {"N": 9.0, "H": 5.0, "U": 4.0 if average else None}, "average": average, "why": []}
    return tw.with_nws([x], g, n, utc(now))[0]


x = alta(grids(2.0, 20.0), nbm(10.0))
text = tw.page([x], utc("2027-01-12 00:15"))
check(round(x["start"], 6) == 5.0 and x["average"] == 6.0, "Alta tomorrow: (9 + 5 + 4 + 2) / 4, and the average of three is left as it was")
check(x["after"]["start"] == 15.0 and x["after"]["day"] == D(2027, 1, 13), "the report after it: NBM and the Weather Service averaged")
check('| **5.0"** average of four | 9.0" |' in text and 'The three models alone: 6.0"' in text and '(Wed 1/13 report): start from 15.0"**' in text, "the page says both starts")
check("may hold the run before's" in tw.page([alta(grids(2.0, 20.0), {**nbm(10.0), "run_doubt": "x"})], utc("2027-01-12 00:15")) and "may hold" not in text, "a doubted NBM fetch is said")
x = alta([], nbm(10.0))
text = tw.page([x], utc("2027-01-12 00:15"))
check(x["start"] is None and x["after"]["start"] is None and '**6.0"** average |' in text and "no Weather Service number for this report (no stored grid" in text
      and "Missing: the Weather Service" in text, "no grid: the old starts, and the page says why")
x = alta(grids(2.0, 20.0), nbm(10.0), average=None)
check(x["start"] is None and x["after"]["start"] == 15.0 and "NO AVERAGE" in tw.page([x], utc("2027-01-12 00:15")), "no average of three: NBM as before, never NBM and the grid")
check(alta(grids(2.0, 20.0), nbm(10.0, run="2027-01-11T06:00Z"))["after"]["start"] is None and alta(grids(2.0, 20.0), {})["after"]["start"] is None
      and alta(grids(2.0, 20.0), nbm(10.0, run="2027-01-11T12:00Z"))["after"]["start"] is None and alta(grids(2.0, 20.0), nbm(None))["after"]["start"] is None, "an old NBM run, no NBM, no number in it: no average for the later report")
check(alta(grids(2.0), nbm(10.0))["after"]["start"] is None, "a grid that ends early is missing, not short")
check("w" not in alta(grids(2.0, 20.0), nbm(10.0), site="JHRV"), "Jackson is left alone")
last, over = (tw.with_nws([{"site": "CLN", "day": D(2027, 5, n), "average": 6.0}], [], {}, utc(f"2027-05-01 {h}"))[0] for n, h in ((1, "05:59"), (2, "06:01")))
check("w" in last and "w" not in over, "the trial's last issue day is April 30, mountain time")

# ------------------------------------------------------------------ rows
NOON, EVE = utc("2027-01-11 17:20"), utc("2027-01-12 00:30")


def got(n, h, u, run="2027011112", site="CO070", day=D(2027, 1, 12)):
    v = {"N": n, "H": h, "U": u}
    return {"site": site, "day": day, "run": run, "got": v, "average": None if None in v.values() else sum(v.values()) / 3, "why": []}


one = tw.rows_for([got(2.0, 3.0, 2.5)], EVE, [])
check([(r["source"], r["snow_ml"]) for r in one] == [("three-way", "2.50"), ("nbm-alone", "2.00")]
      and all(r["issued"] == "2027-01-11" and r["start"] == r["end"] == r["snow_from"] == r["snow_to"] == "2027-01-12" for r in one)
      and "run=2027011112 " in one[0]["note"] and "read=2027-01-11T17:30MT" in one[0]["note"] and "," not in one[0]["note"],
      "a model at 3\": the average and NBM, for the next report alone, with the run and the time they were read")
check(tw.rows_for([got(2.0, 2.9, 2.5)], EVE, []) == [], "nothing at 3\": no row")
check(tw.rows_for([got(2.0, 3.0, 2.5)], EVE, one) == [], "the same run is not logged twice")
am = tw.rows_for([got(2.0, 3.0, 2.5, run="2027011106")], NOON, [])
check(len(tw.rows_for([got(0.5, 0.2, 0.1)], EVE, am)) == 2, "logged in the morning and gone by the afternoon: the evening's numbers are logged too")
check([r["source"] for r in tw.rows_for([got(4.0, 3.0, None)], EVE, am)] == ["nbm-alone"], "no average: NBM is logged alone")
check(tw.rows_for([got(4.0, 3.0, 3.0)], utc("2027-01-12 08:00"), []) == [], "after midnight that report's rows are not written")
check(tw.rows_for([got(None, 5.0, 5.0)], EVE, []) == [], "no NBM: nothing to compare, no row")
x = alta(grids(2.0, 20.0), nbm(10.0))
two = tw.rows_for([x], EVE, [])
check([(r["source"], r["snow_ml"]) for r in two] == [("three-way", "6.00"), ("nbm-alone", "9.00")] and two[0]["note"].endswith("MT W=2.00 start=5.00 after=15.00"),
      "Alta: the rows are the old ones, the note adds the Weather Service and the start")
check(sf.start_row(two[0])["run"] == "2027011112" and sf.start_in_note(two[0]) == 5.0 and sf.start_in_note(two[0], "after") == 15.0 and sf.start_in_note(one[0]) is None, "the scorer reads both kinds of note")
check([len(tw.rows_for([alta(grids(*g), nbm(n))], EVE, two)) for g, n in (((2.2, 20.0), 10.1), ((4.0, 20.0), 10.0), ((2.0, 20.0), 11.0))] == [0, 2, 2], "the same run again only when one of Alta's starts has moved")
small = lambda *g: tw.rows_for([{**alta(grids(*g), nbm(0.0), average=2.0), "got": {"N": 2.0, "H": 2.0, "U": 2.0}}], EVE, [])  # noqa: E731
check([len(small(*g)) for g in ((10.0, 0.0), (0.0, 8.0), (2.0, 2.0))] == [2, 2, 0], "models under 3\": rows when one of Alta's starts is 3\" or more")
gone = tw.rows_for([alta([], {})], EVE, two)
check(len(gone) == 2 and gone[0]["note"].endswith("W=missing") and tw.rows_for([alta([], {})], EVE, two + gone) == [], "or when the grid is gone, once")

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    archive(t / "runs", {("2027011112", "CO070"): ALL})
    head = ",".join(pf.COLUMNS["forecasts"])
    (t / "live").mkdir()
    log = t / "live" / "forecasts.csv"
    log.write_text(f"# c\n{head}\n")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        for _ in range(2):
            tw.main(["--runs", str(t / "runs"), "--write"], now=EVE, log=log)
    rows = tw.read_log(log)[1]
    check([r["source"] for r in rows] == ["three-way", "nbm-alone"] and rows[0]["snow_ml"] == "4.80" and "Logged 0 rows" in out.getvalue(),
          "--write appends to the log once")
    check(pf.forecasts(t) == [], "the pre-push check takes the rows")
    ran = lambda: [x for x in log.read_text().splitlines() if x.startswith(tw.RAN)]  # noqa: E731
    check(ran() == [tw.RAN + '2027-01-11 17:30 MT: logged 0 rows: no resort has 3"+ in a model, or this run is logged already.'] and tw.last_ran(log)[0] == EVE,
          "two runs leave one line that says it ran, the newest")
    check(log.read_text().splitlines()[2] == head and tw.last_ran(HERE / "fixtures/day/live/forecasts.csv") == (None, ""), "it stands right above the column names")
    quiet = b"# c\n" + head.encode() + b"\n2027-01-10,CLN,x\r\n"                  # the real log has rows ending both ways
    log.write_bytes(quiet)
    archive(t / "dry", {("2027011112", "CO070"): {"N": 0.0, "H": 0.0, "U": 0.0}})
    with contextlib.redirect_stdout(io.StringIO()):
        tw.main(["--runs", str(t / "dry")], now=EVE, log=log)
        check(log.read_bytes() == quiet, "without --write nothing is left")
        tw.main(["--runs", str(t / "dry"), "--write"], now=NOON, log=log)
        check(len(ran()) == 1 and "10:20 MT: logged 0 rows" in ran()[0], "a quiet day leaves the line")
        check(b"".join(x for x in log.read_bytes().splitlines(keepends=True) if not x.startswith(tw.RAN.encode())) == quiet, "and no other byte of the log changes")
        (t / "empty").mkdir()
        archive(t / "old", {("2027010912", "CO070"): ALL})                        # a clone whose newest day file is days old
        for bare in ("empty", "nowhere", "old"):
            tw.main(["--runs", str(t / bare), "--write"], now=EVE, log=log)
            check(tw.last_ran(log)[1].startswith(tw.NO_DATA) and '3"+' not in ran()[0], f"runs folder {bare}: the line says no run data was read, not a quiet day")
        archive(t / "nbm", {("2027011112", "CO070"): {"N": 0.0}})
        tw.main(["--runs", str(t / "nbm"), "--write"], now=EVE, log=log)
        check("logged 0 rows" in ran()[0], "one member read at one resort is run data")
        real_fetch = tw.fetch
        tw.fetch = lambda *a: (_ for _ in ()).throw(ValueError("secret url"))
        code = tw.main(["--write"], now=EVE, log=log)
        tw.fetch = real_fetch
    check(code == 1 and len(ran()) == 1 and "17:30 MT: no run data was read, the season archive could not be fetched." in ran()[0], "an archive it can't reach leaves the line too, saying so")
r = subprocess.run([sys.executable, str(HERE / "three_way.py"), "--now", "2027-01-12T00:15Z", "--write"], capture_output=True, text=True)
check(r.returncode != 0 and "only logged live" in r.stderr, "--write is refused with --now")

# ------------------------------------------------------------------ the scorer
HEAD = pf.COLUMNS["forecasts"]
REP = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n"
SLUG = {s: r for s, r in sf.load_resorts(HERE.parent)[0].items()}


def pair(day, site, avg, nbm, run="12", top=5.0):
    d0 = dt.date.fromisoformat(day) - dt.timedelta(1)
    note = f"run={d0:%Y%m%d}{run} top={top:.2f} N=1 H=1 U=1 read=x"
    return [{**dict.fromkeys(HEAD, ""), "issued": d0.isoformat(), "site": site, "start": day, "end": day, "snow_from": day, "snow_to": day, "snow_ml": str(v),
             "source": s, "note": note} for s, v in (("three-way", avg), ("nbm-alone", nbm)) if v is not None]


def setup(t, rows, reports):
    for p in ("main/live", "main/pipeline", "obs/daily"):
        (t / p).mkdir(parents=True)
    with (t / "main/live/forecasts.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, HEAD, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (t / "main/live/reported.csv").write_text(REP + "".join(f"{m},{SLUG[s]},{v},{kind},,,,,,report,,\n" for m, s, v, kind in reports))
    (t / "main/pipeline/obs.json").write_text((HERE / "obs.json").read_text())
    (t / "obs/daily/2027-01-29.json").write_text(json.dumps({"fetched": "x", "stations": {}}))


NOW = utc("2027-01-30 18:00")
ROWS = (pair("2027-01-12", "CO070", 9, 4, run="06") + pair("2027-01-12", "CO070", 4, 9)      # the afternoon run is the one graded: average closer
        + pair("2027-01-12", "SCEC2", 5, 6)                                                   # tie, 5.5 reported
        + pair("2027-01-13", "CO070", None, 5)                                                # no average: a gap, and it joins the days round it
        + pair("2027-01-14", "CO070", 6, 5) + pair("2027-01-14", "SCEC2", 6, 5)               # NBM closer twice
        + pair("2027-01-20", "JHRV", 6, 2) + pair("2027-01-20", "CLN", 6, 2, top=2.99)        # average closer; under 3": out
        + pair("2027-01-21", "JHRV", 6, 2, top=2.0) + pair("2027-01-25", "STORM", 5, 5.5) + pair("2027-01-29", "STORM", 5, 5))
REPS = [("2027-01-12", "CO070", 4, "reported"), ("2027-01-12", "SCEC2", 5.5, "reported"), ("2027-01-13", "CO070", 5, "reported"),
        ("2027-01-14", "CO070", 4, "reported"), ("2027-01-14", "SCEC2", 4, "reported"), ("2027-01-20", "JHRV", 7, "reported"),
        ("2027-01-20", "CLN", 7, "reported"), ("2027-01-25", "STORM", 5, "estimated")]
with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    bad = pair("2027-01-12", "CABTP", 5, 5)[:1]
    setup(t, ROWS + bad, REPS)
    res = sf.score_start(ROWS + bad, t / "main", NOW)
    got_ = [(str(x["day"])[8:], x["site"], x["run"][-2:], x["closer"]) for x in res["pairs"]]
    check(got_ == [("12", "CO070", "12", 1), ("12", "SCEC2", "12", 0), ("14", "CO070", "12", -1), ("14", "SCEC2", "12", -1), ("20", "JHRV", "12", 1)],
          "one pair a site and morning, off the last run logged; under 3\" and estimates are out")
    check(res["votes"] == {("Colorado", D(2027, 1, 12)): -1, ("Jackson", D(2027, 1, 20)): 1},
          "a storm votes once, by the majority of its untied mornings; the morning without an average holds it together")
    check((res["waiting"], res["no_average"], res["no_report"], len(res["bad"])) == (1, 1, 1, 1), "waiting, no average, no usable report and unreadable are counted")
    text = "\n".join(sf.start_section(res))
    check("the average closer in 1, NBM closer in 1, even 0" in text and "Typical" not in text and "| 2027-01-20 | JHRV | 12z | 6.0 | 2.0 | 7 | average |" in text,
          "the block shows each morning and the storm count; no typical miss under 20 mornings")
    res["pairs"] *= 4
    check('Typical (median) miss: the average 1.0", NBM 1.0"' in "\n".join(sf.start_section(res)), "from 20 mornings the typical miss is printed")


class FakeNow(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


OURS = [{**dict.fromkeys(HEAD, ""), "issued": "2027-01-11", "site": "CO070", "start": "2027-01-11", "end": "2027-01-11", "snow_from": "2027-01-12",
         "snow_to": "2027-01-12", "water_ml": "0.3", "water_lo": "0.1", "water_hi": "0.6", "snow_ml": "5", "snow_lo": "2", "snow_hi": "9", "conf": "low",
         "source": "system", "method": "m12", "writer": "opus-5.6/scan"}]
real, cards, files = dt.datetime, [], []
for extra in ([], ROWS):
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        setup(t, OURS + extra, REPS)
        sys.argv = ["score_forecasts.py", str(t / "main"), str(t / "obs"), ""]
        sf.dt.datetime = FakeNow
        with contextlib.redirect_stdout(io.StringIO()):
            sf.main()
        sf.dt.datetime = real
        cards.append((t / "obs/latest/scorecard.md").read_text())
        files.append({p.name: p.read_bytes() for p in (t / "obs").rglob("*") if p.is_file() and p.name != "scorecard.md"})
title = "### Tomorrow's number: the three-model average"
check(title not in cards[0] and cards[1].count(title) == 1, "the block prints once a row exists")
cut = cards[1].splitlines()
i = next(k for k, ln in enumerate(cut) if ln.startswith(title))
j = max(k for k, ln in enumerate(cut) if ln.startswith("| 2027-01-20 | JHRV | 12z")) + 2
check(cut[:i] + cut[j:] == cards[0].splitlines() and files[0] == files[1], "and changes nothing else: every other line and score file is the same")
