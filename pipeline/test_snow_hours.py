#!/usr/bin/env python3
"""Tests for snow_hours.py (latest/hours.md). Made-up data only; no network, no pygrib, no pytest.
Run from anywhere: python3 pipeline/test_snow_hours.py   (exits 1 on the first failure)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hrrr_archive_fetch as haf  # noqa: E402
import shortrange_save as srs  # noqa: E402
import snow_hours as sh  # noqa: E402

D, H = dt.date, dt.timedelta(hours=1)
quiet = lambda: contextlib.redirect_stdout(io.StringIO())   # noqa: E731


def T(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%HZ") if len(s) == 14 else dt.datetime.strptime(s, "%Y-%m-%dT%H:%MZ")


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


# ------------------------------------------------------------------ the hour windows
def span(day):
    return [(f"{a:%dT%H}", f"{b:%dT%H}") for a, b in sh.windows(day)]


check(span(D(2026, 12, 22)) == [("21T23", "22T12"), ("22T12", "22T16"), ("22T16", "22T19"), ("22T19", "22T23")], "standard time: cut at 23Z, 12Z, 16Z, 19Z, 23Z")
check(span(D(2027, 4, 6)) == [("05T22", "06T11"), ("06T11", "06T15"), ("06T15", "06T18"), ("06T18", "06T22")], "daylight time: an hour earlier in UTC")
check(span(D(2027, 3, 14)) == [("13T23", "14T11"), ("14T11", "14T15"), ("14T15", "14T18"), ("14T18", "14T22")], "the night the clocks go forward is an hour short")
check(span(D(2026, 11, 1))[0] == ("31T22", "01T12"), "the night they go back is an hour long")
check(sh.ski_days(T("2026-12-22T22:59Z"))[0] == D(2026, 12, 22), "3:59 pm MST is still today's ski day")
check(sh.ski_days(T("2026-12-22T23Z")) == [D(2026, 12, 23), D(2026, 12, 24)], "from 4 pm MST the current ski day is tomorrow")
check(sh.ski_days(T("2027-04-06T22Z"))[0] == D(2027, 4, 7), "in daylight time that is 22Z")
check(sh.ski_days(T("2026-12-22T03Z"))[0] == D(2026, 12, 22), "8 pm the evening before, already the next UTC day, is the morning's ski day")
check(set(r.hour for r in sh.candidates("hrrr", T("2026-12-22T12:30Z"))) == {0, 6, 12, 18, 9, 10, 11}, "HRRR's extra runs start at 2, 3 and 4 am MST")
check(set(r.hour for r in sh.candidates("nbm", T("2026-12-22T12:30Z"))) == {0, 6, 12, 18, 9, 11}, "NBM's at 2 and 4 am")
check({8, 9, 10} <= set(r.hour for r in sh.candidates("hrrr", T("2027-04-06T12Z"))), "and an hour earlier in UTC in daylight time")

# ------------------------------------------------------------------ hours, missing hours, straddling hours
R, a, b = T("2026-12-22T11Z"), T("2026-12-22T11Z"), T("2026-12-22T23Z")


def snow(vals):
    return {str(h): {"X": v} for h, v in vals.items()}


tot = {h: h * 0.5 for h in range(1, 13)}
st = sh.steps("hrrr", R, a, b, snow(tot), "X")
check(len(st) == 12 and all(abs(x[2] - 0.5) < 1e-9 for x in st) and st[0][0] == R, "HRRR hours are differences of the run total, the first from zero")
nine, noon, four = T("2026-12-22T16Z"), T("2026-12-22T19Z"), b
check(sh.window(st, nine, noon) == (1.5, 3, 3) and sh.cell(st, nine, noon) == "1.5", "a whole window is a total")
gone = sh.steps("hrrr", R, a, b, snow({h: v for h, v in tot.items() if h != 6}), "X")     # f06 = 17Z, inside 9 to noon
check(sh.window(gone, nine, noon)[0] == 1.5 and sh.cell(gone, nine, noon) == "1.5", "a missing HRRR hour inside a window: its two-hour difference still counts")
cut = sh.steps("hrrr", R, a, b, snow({h: v for h, v in tot.items() if h != 8}), "X")      # f08 = 19Z, the noon cut
check(sh.cell(cut, nine, noon) == "part: 1.0 in 2 of 3 h" and sh.cell(cut, noon, four) == "part: 1.5 in 3 of 4 h",
      "a step that straddles noon counts on neither side, and both sides say so")
nbm = sh.steps("nbm", R, a, b, snow({h: 0.5 for h in range(1, 13) if h != 7}), "X")
check(len(nbm) == 11 and sh.cell(nbm, nine, noon) == "part: 1.0 in 2 of 3 h", "a missing NBM hour is a hole, not a zero")
check(sh.cell([], nine, noon) == "missing" and sh.cell([(nine, noon, 0.0)], nine, noon) == "0.0", "nothing held is \"missing\"; a held zero is 0.0")
bad = sh.steps("hrrr", R, a, b, snow({**tot, 9: 3.0}), "X")
check(sh.cell(bad, noon, four).startswith("part") and min(x[2] for x in bad) >= 0, "a run total that falls is a missing hour, not negative snow")
dip = sh.steps("hrrr", R, a, b, snow({1: 0.5, 2: 0.496}), "X")
check([x[2] for x in dip] == [0.5, 0.0], "a packing-step dip is zero")
check(sh.steps("nbm", R, a, b, {"1": {"Y": 1.0}, "2": {"X": None}}, "X") == [], "a site with no value has no hour")
burst = [(a + i * H, a + (i + 1) * H, v) for i, v in enumerate([0.1, 0.9, 0.1, 0.1, 0.5, 0.6, 0.4, 0, 0, 0, 0, 0])]
check(sh.heaviest(burst, a, b)[:2] == (a + 4 * H, a + 7 * H), "heaviest three hours in a row, not the single peak hour")
check(sh.heaviest([(x[0], x[1], x[2] * (2 if x[0] in (a + 4 * H, a + 6 * H) else 1)) for x in burst if x[0] != a + 5 * H], a, b)[0] == a + 2 * H, "three hours with a gap are never called three in a row")
check(sh.heaviest([(x[0], x[1], 0.0) for x in burst], a, b) is None, "a dry day has no heaviest hours")

# ------------------------------------------------------------------ which run fills which hours
full = {T("2026-12-21T18Z"): 48, T("2026-12-22T00Z"): 48, T("2026-12-22T06Z"): 48, T("2026-12-22T10Z"): 18, T("2026-12-22T11Z"): 18}
held = {r: set(range(1, n + 1)) for r, n in full.items()}
day = T("2026-12-21T23Z")
label = lambda seg: [(f"{r:%H}", f"{s:%H}", f"{e:%H}") for r, s, e in seg]   # noqa: E731
check(label(sh.choose(held, day, b)) == [("18", "23", "00"), ("00", "00", "06"), ("06", "06", "11"), ("11", "11", "23")],
      "the newest run that reaches 4 pm, and earlier 6-hourly runs for the hours before it")
check(label(sh.choose(held, b, b + 24 * H)) == [("06", "23", "23")], "the next ski day comes from the newest run that reaches its end, not an 18 h run")
late = {**held, T("2026-12-22T11Z"): set(range(1, 9))}
check(label(sh.choose(late, day, b))[-1] == ("10", "10", "23"), "a run posted only to noon does not replace one that reaches 4 pm")
check(label(sh.choose({T("2026-12-22T18Z"): set(range(1, 49))}, b + 24 * H, b + 48 * H)) == [("18", "23", "18")], "a run that ends early covers only what it reaches")
check(sh.choose({}, day, b) == [] and sh.choose({R: set()}, day, b) == [], "no run, no hours")
check(sh.leads("hrrr", T("2026-12-22T06Z"), T("2026-12-22T08Z"), T("2026-12-22T10Z")) == [2, 3, 4]
      and sh.leads("nbm", T("2026-12-22T06Z"), T("2026-12-22T08Z"), T("2026-12-22T10Z")) == [3, 4], "HRRR also needs the total where its hours begin")

# ------------------------------------------------------------------ fetch and page, with NOAA faked
SITES = list(sh.SITES)


class NOAA:
    """Every run posted 50 minutes after it starts plus 3 a lead; 0.1" an hour everywhere."""
    def __init__(self, down=(), skip=()):
        self.bytes, self.down, self.skip, self.asked = 0, set(down), set(skip), []

    def src(self):
        return {m: (type("C", (), {"bytes": 0, "get": lambda c, path, m=m: self.listing(m, path)})(), None,
                    lambda c, g, run, todo, cells, m=m: self.read(m, run, todo, cells)) for m in sh.MODELS}

    def listing(self, m, path):
        if m in self.down:
            raise RuntimeError("no network")
        part = path.split("prefix=")[1].split("/")
        run = dt.datetime.strptime(part[0].split(".")[1] + (part[-1].split(".t")[1][:2]), "%Y%m%d%H")
        out = ""
        for h in range(1, sh.length(m, run) + 1):
            f = f"hrrr.t{run:%H}z.wrfsfcf{h:02d}.grib2" if m == "hrrr" else f"blend.t{run:%H}z.core.f{h:03d}.co.grib2"
            when = run + dt.timedelta(minutes=50 + 3 * h)
            out += "".join(f"<Contents><Key>x/{f}{e}</Key><LastModified>{when:%Y-%m-%dT%H:%M:%S}.000Z</LastModified></Contents>" for e in ("", ".idx"))
        return out.encode()

    def read(self, m, run, todo, cells):
        self.asked.append((m, f"{run:%d%H}", list(todo), cells))
        got = {h: {s: round(0.1 * (h if m == "hrrr" else 1), 4) for s in SITES} for h in todo if (m, h) not in self.skip}
        return got, "", {s: 9000 for s in SITES} if cells and m == "hrrr" else None


def build(root, when, noaa):
    with quiet():
        code = sh.main([str(root)], now=T(when), src=noaa.src())
    return code, (root / "latest" / "hours.md").read_text()


def row(text, site, model, nth=0):
    return [ln for ln in text.splitlines() if ln.startswith(f"| {site} | {model} |")][nth]


with tempfile.TemporaryDirectory() as tmp:
    root, n = pathlib.Path(tmp), NOAA()
    code, text = build(root, "2026-12-22T12:30Z", n)
    check(code == 0 and "HRRR: 11z run (started Tue 12/22 4:00 am), read Tue 12/22 5:30 am; stale after Tue 12/22 2:00 pm" in text
          and "**STALE**" not in text, "5:30 am: the 4 am HRRR, with its start, read and stale-after times")
    check(row(text, "Copper", "HRRR").startswith("| Copper | HRRR | 1.3 | 0.4 | 0.3 | 0.4 |") and row(text, "Copper", "NBM").startswith("| Copper | NBM | 1.3 | 0.4 | 0.3 | 0.4 |"),
          "13, 4, 3 and 4 hours add up in both models, across four runs")
    check(not (root / "runs").exists() and not (root / "shortrange").exists() and sorted(p.name for p in root.iterdir()) == ["hours", "latest"],
          "it writes only latest/ and hours/: nothing the archive or the Utah RRFS test reads")
    check(any(ln == "| Copper | 11,250 ft | 9,000 ft | height unknown |" for ln in text.splitlines()), "stake height beside the cell's; an unread height is said so")
    first = len(n.asked)
    build(root, "2026-12-22T12:31Z", n)
    check(len(n.asked) == first and first > 0, "a second check with no new run downloads nothing")
    build(root, "2026-12-22T14:10Z", n)
    new = n.asked[first:]
    every = [(m, r, h) for m, r, todo, _ in n.asked for h in todo]
    check(("hrrr", "2212", list(range(1, 27)), False) in new and len(every) == len(set(every)), "a new run is read as soon as it reaches 4 pm, on to its last posted hour; no hour is read twice, and cell heights once")
    # the job keeps running but NOAA cannot be reached: the page is written from what is held, marked STALE, and the step fails
    code, text = build(root, "2026-12-22T22:30Z", NOAA(down=("hrrr", "nbm")))
    check(code == 1 and "- HRRR: **STALE** 12z run" in text and "- NBM: **STALE** 12z run" in text, "NOAA unreachable all day: a run over 10 h old is STALE")
    check("0.3" in row(text, "Copper", "HRRR"), "and its hours are still shown")
    code, text = build(root, "2026-12-22T22:00Z", NOAA(down=("hrrr", "nbm")))
    check("**STALE**" not in text.split("## Next")[0], "at exactly 10 h it is not")
    build(root, "2026-12-25T13:00Z", NOAA())
    check(min(p.stem[-10:] for p in (root / "hours").glob("*-*.json")) >= "2026122313", "files over 2 days old are dropped")

with tempfile.TemporaryDirectory() as tmp:
    code, text = build(pathlib.Path(tmp), "2026-12-22T12:30Z", NOAA(down=("hrrr",)))
    check(code == 1 and "HRRR: **missing**" in text and row(text, "Copper", "HRRR") == "| Copper | HRRR | missing | missing | missing | missing | missing |"
          and "| Tue 9 am | – / 0.1 |" in text and row(text, "Copper", "NBM").startswith("| Copper | NBM | 1.3"), "HRRR down: missing everywhere, never 0, and NBM still shown")
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    text = build(root, "2026-12-22T12:30Z", NOAA(skip=[("nbm", 8)]))[1]      # f08 of the 11z run = 11 am to noon
    check(row(text, "Copper", "NBM").startswith("| Copper | NBM | 1.3 | 0.4 | part: 0.2 in 2 of 3 h | 0.4 |") and "(of the 23 h held)" in row(text, "Copper", "NBM"),
          "one hour NOAA never gave: that window says part, the others stand")
with tempfile.TemporaryDirectory() as tmp:
    text = build(pathlib.Path(tmp), "2026-12-23T00:17Z", NOAA())[1]
    check("## Current ski day: Wed 12/23" in text and "**ends Thu 12/24 11:00 am, before the lifts close**" in text
          and row(text, "Copper", "HRRR", 1).startswith("| Copper | HRRR | 1.3 | 0.4 | part: 0.2 in 2 of 3 h | missing |"), "5:17 pm: the day after tomorrow stops where the run does")
with tempfile.TemporaryDirectory() as tmp:
    text = build(pathlib.Path(tmp), "2027-03-14T12:30Z", NOAA())[1]
    check(row(text, "Copper", "HRRR").startswith("| Copper | HRRR | 1.2 | 0.4 | 0.3 | 0.4 |") and "| Sun 2 am |" not in text.split("## Next")[0], "clocks forward: 12 hours to the report, 16 before first chair and no 2 am row")
with tempfile.TemporaryDirectory() as tmp:
    n = NOAA()
    code, text = build(pathlib.Path(tmp), "2026-07-10T12:00Z", n)
    check(code == 0 and n.asked == [] and "Off season" in text, "July: no request")

# ------------------------------------------------------------------ what the page says when something is newer, unread or broken
with tempfile.TemporaryDirectory() as tmp:
    text = build(pathlib.Path(tmp), "2026-12-22T12:17Z", NOAA())[1].split("## Next")
    check("HRRR: 10z run" in text[0] and "Newer run (11z) due up by Tue 12/22 5:28 am." in text[0], "5:17 am: the 3 am HRRR, and the 4 am one due up by 5:28")
    early = build(pathlib.Path(tmp) / "early", "2026-12-22T10:40Z", NOAA())[1].split("## Next")[0]
    check("HRRR: 09z run" in early and "NBM: 09z run" in early, "3:40 am, the early check: both 2 am runs")
    check("HRRR: 06z run" in text[1] and "Newer run (12z) due up by Tue 12/22 6:56 am." in text[1], "tomorrow's needs a run that reaches it: the 5 am one, through more hours")
check(sh.next_run("hrrr", T("2026-12-22T11Z"), T("2026-12-22T23Z"), 0)[0] == T("2026-12-22T12Z")
      and sh.next_run("hrrr", T("2027-04-06T06Z"), T("2027-04-06T22Z"), 0)[0] == T("2027-04-06T08Z"), "the next run in standard and in daylight time")
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    fine = build(root, "2026-12-22T12:30Z", NOAA())[1]
    code, text = build(root, "2026-12-22T14:10Z", NOAA(down=("hrrr",)))
    line = next((ln for ln in text.splitlines() if "could not read everything" in ln), "")
    check("could not read" not in fine and "from NOAA: HRRR" in line and "NBM" not in line and "12z" in line, "a NOAA listing that fails is named at the top, for its model only")
with tempfile.TemporaryDirectory() as tmp:
    code, text = build(pathlib.Path(tmp), "2026-12-22T12:30Z", NOAA(skip=[("nbm", 8)]))
    check(code == 1 and "from NOAA: NBM 11z. What" in text, "so is a run NOAA lists but does not give in full")
with tempfile.TemporaryDirectory() as tmp:
    class Broken(NOAA):
        def read(self, m, run, todo, cells):
            if m == "nbm":
                raise RuntimeError("cut off")
            return super().read(m, run, todo, cells)
    check("from NOAA: NBM 18z, 00z, 06z, 09z, 11z. What" in build(pathlib.Path(tmp), "2026-12-22T12:30Z", Broken())[1], "and one whose download fails")

with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp)
    whole = build(root, "2026-12-22T12:30Z", NOAA())[1]
    for f in ("hrrr-2026122211.json", "cells.json"):
        p = root / "hours" / f
        p.write_text(p.read_text()[:40])
    (root / "runs" / "nbm").mkdir(parents=True)
    (root / "runs" / "nbm" / "2026122206.json").write_text('{"sites": {')
    n = NOAA()
    check(build(root, "2026-12-22T12:30Z", n) == (0, whole) and [a[:2] for a in n.asked] == [("hrrr", "2211")], "files cut short are read again, not a crash; the rest stand")
    # a stop while a file is being written leaves the old one whole
    real, keep = sh.os.replace, (root / "latest" / "hours.md").read_text()

    def stop(*_):
        raise KeyboardInterrupt
    sh.os.replace = stop
    try:
        build(root, "2026-12-22T14:10Z", NOAA())
        check(False, "the stop reaches the caller")
    except KeyboardInterrupt:
        pass
    sh.os.replace = real
    check(all(json.loads(p.read_text()) for p in (root / "hours").glob("*.json")) and (root / "latest" / "hours.md").read_text() == keep
          and list((root / "hours").glob("*.tmp")), "stopped part-way: the old files are whole")
    (root / "hours" / "nbm-2026122118.json.tmp").write_text("{")   # one nothing will write again
    build(root, "2026-12-22T14:10Z", NOAA())
    check(not list(root.rglob("*.tmp")), "and the next check clears what was left")

with tempfile.TemporaryDirectory() as tmp:
    root, flag = pathlib.Path(tmp), pathlib.Path(tmp) / "hours" / "page-failed"
    build(root, "2026-12-22T12:30Z", NOAA())
    check(not flag.exists(), "a page written leaves no failure mark")
    real, sh.heaviest = sh.heaviest, None
    seen = []

    class Killed(NOAA):
        def listing(self, m, path):
            seen.append(flag.exists())
            raise KeyboardInterrupt
    try:
        build(root, "2026-12-22T14:10Z", Killed())
    except KeyboardInterrupt:
        pass
    check(seen == [True] and flag.exists(), "stopped while asking NOAA: the mark is already there, and stays")
    code, text = build(root, "2026-12-22T14:10Z", NOAA())
    sh.heaviest = real
    check(code == 1 and "**MISSING: the check at Tue 12/22 7:10 am MT could not build this page" in text and "| Copper |" not in text and flag.exists(),
          "a page that cannot be built says so in place of the old one, and leaves the mark the alarm reads")
    build(root, "2026-12-22T14:11Z", NOAA())
    check(not flag.exists(), "the next good page clears it")

# ------------------------------------------------------------------ the page's first line: HRRR and NBM far apart
def gap(hrrr, nbm, now="2026-12-23T00:17Z", run="2026-12-22T18Z", drop=()):
    """The line with each model's snow falling in the hour from 6 pm; hrrr, nbm: inches, one for all resorts or {site: inches}."""
    r = T(run)
    of = lambda v, s: v.get(s, 0.0) if isinstance(v, dict) else v   # noqa: E731
    hours = {"hrrr": lambda s, h: of(hrrr, s) if r + h * H >= T("2026-12-23T02Z") else 0.0,
             "nbm": lambda s, h: of(nbm, s) if r + h * H == T("2026-12-23T02Z") else 0.0}
    return sh.gap_line({m: {r: {"snow": {str(h): {s: f(s, h) for s in SITES if (m, s, h) not in drop} for h in range(1, 49)}}} for m, f in hours.items()}, T(now))


check(gap({"SCEC2": 3.8, "CLN": 20}, {"SCEC2": 0.2}) == "**HRRR against NBM, Wed 12/23 ski day (4 pm Tue to 4 pm Wed; HRRR 18z, NBM 18z): big gap (3\"+) at A-Basin "
      "(HRRR 3.8\", NBM 0.2\").** Information only: it doesn't say which is right.", "a big gap: the resort, both numbers and the hours; Alta is not a Colorado resort")
check("big gap (3\"+) at Copper (HRRR 0.0\", NBM 3.0\")" in gap(0, {"CO070": 3.0}), "either model can be the wetter; exactly 3 counts")
check("no big gap (3\"+) at Winter Park, Copper, A-Basin, Steamboat summit, Snowmass." in gap(2.94, 0.0), "under 3 as printed is no big gap")
check("big gap" in gap(9.0, 6.0) and "no big gap" not in gap(9.0, 6.0), "both at the bar can still be far apart")
one_off = gap({"SCEC2": 3.8, "CO070": 9}, 0.0, drop={("nbm", "CO070", 20)})
check("at A-Basin (" in one_off and "can't compare Copper (NBM has 23 of 24 h)" in one_off and "at Copper" not in one_off, "one missing hour: can't compare, whatever the rest says")
none = gap(9, 0, run="2026-12-22T10Z", drop={(m, s, h) for m in sh.MODELS for s in SITES for h in range(19, 49)})
check("no big gap" not in none and none.count("HRRR has 5 of 24 h, NBM has 5 of 24 h") == 5, "a run that stops part-way through the day is never \"no big gap\"")
check("HRRR missing, NBM missing): can't compare" in sh.gap_line({m: {} for m in sh.MODELS}, T("2026-12-23T00:17Z")), "nor is no run at all")
check("Tue 12/22 ski day (4 pm Mon" in gap(0, 0, "2026-12-22T15:59Z", "2026-12-21T18Z") and "Wed 12/23 ski day" in gap(0, 0, "2026-12-22T16Z", "2026-12-22T06Z"), "today's ski day until 9 am, then tomorrow's")
check("HRRR 18z STALE, NBM 18z STALE" in gap(0, 0, "2026-12-23T04:01Z") and "STALE" not in gap(0, 0, "2026-12-23T04Z"), "a run over 10 h old is marked in the line too")
old = gap(9.0, 0.0, "2026-12-23T04:01Z")
check("can't compare Winter Park, Copper, A-Basin, Steamboat summit, Snowmass: HRRR's run started over 10 h ago and NBM's run started over 10 h ago.**" in old
      and "big gap" not in old and "big gap" not in gap(0, 0, "2026-12-23T04:01Z"), "a stale run can't be compared, and the line says why: neither a gap nor \"no big gap\"")
half = {m: {T(run): {"snow": {str(h): {s: 0.0 for s in SITES} for h in range(1, 49)}}} for m, run in (("hrrr", "2026-12-22T06Z"), ("nbm", "2026-12-22T18Z"))}
check(": HRRR's run started over 10 h ago.**" in sh.gap_line(half, T("2026-12-23T00:17Z")) and "big gap" not in sh.gap_line(half, T("2026-12-23T00:17Z")),
      "one stale run is enough (HRRR 06z beside NBM 18z)")
with tempfile.TemporaryDirectory() as tmp:
    text = build(pathlib.Path(tmp), "2026-12-23T00:17Z", NOAA())[1].splitlines()
    check(text[0] == sh.BANNER and text[2].startswith("**HRRR against NBM, Wed 12/23") and "no big gap" in text[2], "it is the page's first line")

# ------------------------------------------------------------------ snow still to come, for the early check's message
def come(hrrr, nbm, now="2026-12-22T10:50Z", drop=(), run="2026-12-22T06Z", end=48):
    """Copper's two lines. hrrr, nbm: {hours from 3 am MST: inches in that hour}, from one run; drop: (model, lead) not held."""
    r, store = T(run), {}
    for m, v in (("hrrr", hrrr), ("nbm", nbm)):
        tot, x = 0.0, {}
        for h in range(1, end + 1):
            one = v.get((r + (h - 1) * H - T("2026-12-22T10Z")) // H, 0.0)
            tot += one
            if (m, h) not in drop:
                x[str(h)] = {s: tot if m == "hrrr" else one for s in SITES}
        store[m] = {r: {"snow": x}}
    out = sh.to_come(store, T(now))
    i = next((i for i, x in enumerate(out) if x.startswith("- **Copper:**")), None)
    return ("", "", "") if i is None else (out[0], out[i][len("- **Copper:** "):], out[i + 1])


flat = lambda a, b, v=0.2: {h: v for h in range(a, b)}   # noqa: E731
head, line, own = come(flat(0, 8), flat(0, 10, 0.3))      # HRRR 3 to 11 am, NBM 3 am to 1 pm
check(head == "## Still to come today, from 3 am" and line == 'Should still be snowing. 1–2" more by 9, 1.5–2.5" by noon. Tapers about 1 pm.',
      "from this hour to 9 and to noon, each model to the half inch, as a range; tapers 2 h apart: the later")
check("HRRR 0.20 this hour, 1.2 by 9, 1.6 by noon, 0.0 noon to 4, tapers Tue 12/22 11:00 am; NBM 0.30 this hour, 1.8 by 9, 2.7 by noon, 0.3 noon to 4, tapers Tue 12/22 1:00 pm" in own,
      "each model's own numbers under it")
check(come(flat(0, 8), flat(0, 11))[1].endswith("Tapers 11 am to 2 pm."), "3 h apart: the span")
check([sh.half(x) for x in (0.24, 0.25, 0.74, 0.75, 1.0)] == [0, 0.5, 0.5, 1, 1] and sh.inches([0.1, 0.2]) == 'under 0.5"' and sh.inches([0.1, 0.6]) == '0–0.5"'
      and sh.inches([0.9, 1.1]) == 'about 1"', "halves round up; a trace is said as one, not as none")
check(come(flat(0, 2), {})[1].startswith("Models disagree on snow now.") and come({6: 1.0}, {7: 1.0})[1].startswith("Little falling now."), "snowing now: only when both have it")
check(', another 0–1" by 4' in come(flat(9, 13, 0.25), {})[1] and "by 4" not in come(flat(9, 13), {})[1], "the afternoon is named from 1\" in either model")
lull = {**flat(0, 2), **flat(6, 9)}                        # quiet 5 to 9 am, then 0.6" more
check(come(lull, lull)[1].endswith("Tapers about 12 pm.") and come({**flat(0, 2), 6: 0.4}, {**flat(0, 2), 6: 0.4})[1].endswith("Tapers about 5 am."),
      "a lull with half an inch still to fall by 4 pm is no taper")
check(come({**flat(0, 2), 4: 0.2}, {**flat(0, 2), 4: 0.2})[1].endswith("Tapers about 8 am."), "two quiet hours are not enough")
check(come(flat(0, 60), flat(0, 60))[1].endswith("Tapers past 4 pm Wed.") and come(flat(0, 5), flat(0, 60))[1].endswith("Tapers 8 am to past 4 pm Wed."), "still snowing where the hours end")
check(come({}, {})[1] == 'Little falling now. No more by noon. No real snow through 4 pm.', "a dry morning")
eve = flat(14, 18, 0.5)                                    # 5 to 9 pm
check(come(eve, eve)[1].endswith("No real snow through 4 pm; snow from about 5 pm.") and come(eve, {})[1].endswith("through 4 pm; HRRR has snow from about 5 pm.")
      and come({14: 0.3}, {8: 0.2, 9: 0.25})[1].endswith("No real snow through 4 pm."), "a dry day before evening snow says when it starts, and in which model; a little is not told")


def two_runs(new, old, last=18):
    """Copper's line with HRRR's 2 am run holding `new` to lead `last` and the 11 pm one `old`; NBM quiet. {hours from 3 am MST: inches}."""
    def snow(v, r, n):
        return {str(h): {s: sum(x for k, x in v.items() if T("2026-12-22T10Z") + (k + 1) * H <= r + h * H) for s in SITES} for h in range(1, n + 1)}
    n, o = T("2026-12-22T09Z"), T("2026-12-22T06Z")
    out = sh.to_come({"hrrr": {n: {"snow": snow(new, n, last)}, o: {"snow": snow(old, o, 41)}}, "nbm": {n: {"snow": {str(h): {s: 0.0 for s in SITES} for h in range(1, 39)}}}},
                     T("2026-12-22T10:50Z"))
    i = next(i for i, x in enumerate(out) if x.startswith("- **Copper:**"))
    return out[i].split(". ")[-1], out[i + 1].split(";")[0].split("tapers ")[1]


check(two_runs(flat(0, 15), flat(0, 13)) == ("Tapers any time from now to 6 pm.", "Tue 12/22 6:00 pm"), "after 4 pm: the 2 am run's hours, not the 11 pm run's")
check(two_runs(flat(0, 16), {**flat(0, 13), 17: 0.2})[1] == "Tue 12/22 9:00 pm", "past its end the older run's hours count")
check(two_runs(flat(0, 17), flat(0, 13)) == ("Tapers any time from now to past 8 pm.", "past Tue 12/22 8:00 pm") and two_runs(flat(0, 17), {}, 14)[1] == "past Tue 12/22 4:00 pm",
      "still snowing where the 2 am run ends: past it, whatever the older run says")
check(sh.taper_words([(T("2026-12-23T03Z"), False), (T("2026-12-23T09Z"), True)], T("2026-12-22T10Z"), {}) == "Tapers past 8 pm", "one model's run ends first: past its end")
part = come(flat(0, 8), flat(0, 8), drop=[("nbm", 8)])
check(part[1].startswith("HRRR only, the other not read: ") and "NBM" not in part[2], "a model short of an hour is left out and the line says so")
check(come({}, {}, run="2026-12-22T00Z")[1] == "not read." and come({}, {}, now="2026-12-22T15:59Z", run="2026-12-22T06Z")[0].endswith("from 8 am"), "stale runs give no line")
check(come({}, {}, now="2026-12-22T16Z") == come({}, {}, now="2026-12-23T03Z", run="2026-12-22T18Z") == ("", "", ""), "from 9 am and in the evening the section is not there")
with tempfile.TemporaryDirectory() as tmp:
    n = NOAA()
    text = build(pathlib.Path(tmp), "2026-12-22T10:50Z", n)[1]
    check(any(m == "hrrr" and r == "2209" and todo[-1] == 18 for m, r, todo, _ in n.asked), "the 2 am HRRR is read to its end, 8 pm")
    check("Snow between a gauge's last reading and 3 am is in neither" in text, "the hours in neither number are named")
    check('- **Copper:** Should still be snowing. About 0.5" more by 9, about 1" by noon. Tapers past ' in text and text.index("## Still to come") < text.index("## Current ski day"), "it is on the page")

# ------------------------------------------------------------------ the shared readers
check({p["code"]: (p["lat"], p["lon"]) for p in sh.points()}
      == {p["code"].split("/")[0]: (p["lat"], p["lon"]) for p in srs.points() if p["code"].endswith("/resort")} and len(sh.points()) == 7,
      "read at the seven resort points of the short-range save")
recs = [{"var": v, "level": "surface", "ftime": "0-6 hour acc fcst", "date": "2026122206"} for v in ("APCP", "ASNOW")]
check(set(haf.select_records(recs, T("2026-12-22T06Z"), 6)[0]) == {"apcp", "asnow"}
      and set(haf.select_records(recs, T("2026-12-22T06Z"), 6, ("asnow",))[0]) == {"asnow"}
      and haf.select_records([], T("2026-12-22T06Z"), 6, ("asnow",))[1].keys() == {"asnow"}, "the HRRR reader takes both records by default, snowfall alone when asked")
page = sh.page(pathlib.Path("/nonexistent"), T("2026-12-22T12:30Z"))
check("the same hour's NBM ran high on its bigger days too" in page and "That NBM was v4.x; today's is v5.x." in page, "the record line covers both models and names the NBM versions")
check(not any(w in page.lower() for w in ("verdict", " go ", "watch", "skip", "score")), "the page prints no score or verdict")
print("snow_hours: all tests passed")
