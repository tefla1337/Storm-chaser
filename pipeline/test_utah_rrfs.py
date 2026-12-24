#!/usr/bin/env python3
"""Tests for shortrange_save.py and utah_rrfs_score.py (research/PLAN.md section 11, "Tests first"). Made-up data only;
no network, no pytest. Run from anywhere: python3 pipeline/test_utah_rrfs.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import itertools
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shortrange_save as ss  # noqa: E402
import utah_rrfs_score as ur  # noqa: E402

D = dt.date


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


CLOCK = {"CLN": "04:00 MST", "JHRV": "05:00", "STORM": "05:00", "SCEC2": "05:00", "CO070": "05:00"}
SLUG = {"CLN": "alta", "JHRV": "jacksonhole-rendezvous-bowl", "STORM": "steamboat-summit", "SCEC2": "arapahoebasin",
        "CO070": "copper"}


# ------------------------------------------------------------------ windows
def leads(site, day, early=False):
    run, s, e = ur.window(day, CLOCK[site], early)
    a, b = ur.sf._leads(run, s, e)
    return run[-2:], a + 1, b


check(leads("CO070", D(2027, 1, 12)) == ("12", 1, 24), "a January Copper morning sums N's hours f01 to f24 of the 12z run")
check(leads("CO070", D(2027, 4, 6)) == ("06", 6, 29), "a daylight-time Copper morning: the 06z run's f06 to f29")
check(leads("CLN", D(2027, 1, 12)) == ("06", 6, 29) == leads("CLN", D(2027, 4, 6)), "Alta: 06z f06 to f29 all year")
check(leads("CO070", D(2027, 3, 14)) == ("12", 1, 23), "Mar 14 2027 is 23 h: 12z f01 to f23")
check(leads("CLN", D(2027, 3, 14)) == ("06", 6, 29), "Mar 14 2027 at Alta stays 24 h (standard time all year)")
check(leads("CO070", D(2027, 1, 12), True) == ("06", 7, 30), "the 06z table reads f07 to f30 in standard time")
check(leads("CO070", D(2027, 3, 14), True) == ("06", 7, 29), "the 06z table on Mar 14: f07 to f29")


def night(day):
    run, s, e = ur.night_window(day, "05:00")
    return (run[-2:], *ur.sf._leads(run, s, e))


check(night(D(2027, 1, 12)) == ("18", 5, 18), "the night before in standard time: 18z, 23Z to 12Z")
check(night(D(2027, 4, 6)) == ("18", 4, 17), "the night before in daylight time: 18z, 22Z to 11Z")
check(night(D(2027, 3, 14)) == ("18", 5, 17), "the night into Mar 14: 23Z to 11Z")

day, short = ur.FIRST, []
while day <= ur.LAST:
    for clock in set(CLOCK.values()):
        for run, s, e in (ur.window(day, clock), ur.window(day, clock, True), ur.night_window(day, "05:00")):
            a, b = ur.sf._leads(run, s, e)
            h = int(run[-2:])
            if not (set(range(a + 1, b + 1)) <= set(ss.NBM_ENDS[h]) and {a, b} - {0} <= set(ss.HRRR_LEADS[h])):
                short.append((day, run))
    day += dt.timedelta(1)
check(not short, "every window of every morning, Dec 15 to Apr 30, is built from hours the save keeps")


# ------------------------------------------------------------------ made-up season
class World:
    """Members set per site-morning; written to files in the real formats, so the real readers run."""

    def __init__(self):
        self.v, self.rep, self.chart, self.drop, self.kind = {}, {}, {}, set(), {}

    def put(self, site, day, u, n, h, rep=5.0, chart="verified", kind="reported"):
        self.v[(site, day)] = (u, n, h)
        self.rep[(site, day)] = rep
        self.chart[(site, day)] = chart
        self.kind[(site, day)] = kind

    def write(self, root, reps=None):
        root = pathlib.Path(root)
        main, runs, arch = root / "main", root / "runs", root / "archive"
        for p in (main / "live", main / "pipeline", runs / "rrfs", runs / "shortrange", arch):
            p.mkdir(parents=True, exist_ok=True)
        (main / "pipeline/obs.json").write_text(json.dumps({"reports": {
            s: [{"slug": SLUG[s], "primary": True, "report_mt": CLOCK[s]}] for s in SLUG}}))
        b, log, sh = {}, {}, {}
        for (site, day), (u, n, h) in self.v.items():
            for early in (False, True):
                run, s, e = ur.window(day, CLOCK[site], early)
                if early and run == ur.window(day, CLOCK[site])[0]:
                    continue
                lo, hi = ur.sf._leads(run, s, e)
                for x in range(0, 61):
                    b.setdefault((run, site, x), u * min(max(x - lo, 0), hi - lo) / (hi - lo))
                log[(run, site)] = self.chart[(site, day)]
                for point in ("resort", "chart"):
                    for x in range(lo + 1, hi + 1):
                        if (site, day, "nbm", x) not in self.drop and n is not None:
                            sh[(run, "nbm", site, point, x - 1, x)] = n / (hi - lo)
                    for x in (lo, hi):
                        if x and h is not None and (site, day, "hrrr", x) not in self.drop:
                            sh[(run, "hrrr", site, point, 0, x)] = 1.0 + (h if x == hi else 0) if lo else h
        cols = ["run_utc", "site", "part", "member", "var", "lead_h", "value_in", "point_lat", "point_lon", "point_km"]
        for d8 in {k[0][:8] for k in log}:
            with (runs / f"rrfs/{d8}.csv").open("w") as fh:
                w = csv.writer(fh)
                w.writerow(cols)
                w.writerows([r, s, "B", "mean", "snow_utah", x, f"{v!r}", 0, 0, 0] for (r, s, x), v in b.items() if r[:8] == d8)
            with (runs / f"rrfs/{d8}-log.csv").open("w") as fh:
                w = csv.writer(fh)
                w.writerow(["run_utc", "site", "part", "status", "detail"])
                w.writerows([r, s, "B", st, ""] for (r, s), st in log.items() if r[:8] == d8 and st)
            with (runs / f"shortrange/{d8}.csv").open("w") as fh:
                w = csv.writer(fh)
                w.writerow(ss.COLUMNS)
                w.writerows([*k, f"{v!r}"] for k, v in sh.items() if k[0][:8] == d8)
        with (main / "live/reported.csv").open("w") as fh:
            w = csv.writer(fh)
            w.writerow(["morning", "resort", "snow_24h", "kind", "window", "swe_24h", "snow_since_close"])
            for (site, day), r in (reps or self.rep).items():
                if r is not None:
                    w.writerow([day, SLUG[site], r, self.kind[(site, day)], "report", "", ""])
        return main, arch, runs

    def rows(self, today, reps=None):
        with tempfile.TemporaryDirectory() as t:
            main, _, runs = self.write(t, reps)
            return ur.build(main, runs, today)


def at(rows, site, day):
    return next(r for r in rows if r["site"] == site and r["day"] == day)


J = [D(2027, 1, 1) + dt.timedelta(i) for i in range(0, 60)]

w = World()
w.put("CO070", J[0], 4, 5, 6)
w.put("CO070", J[2], 4, 5, 6); w.drop.add(("CO070", J[2], "nbm", 13))
w.put("CO070", J[4], 4, 5, 6, chart="unverified")
w.put("CO070", J[6], 4, 5, 6, kind="history")
w.put("CO070", J[8], 4, 5, 6); w.drop.add(("CO070", J[8], "hrrr", 24))
w.put("CO070", J[10], 4, 5, 6, rep=None)
w.put("CO070", J[12], 1, 1, 1)
rs = w.rows(J[20])
r0 = at(rs, "CO070", J[0])
check(all(abs(r0["main"][k] - v) < 1e-3 for k, v in (("U", 4), ("N", 5), ("H", 6))) and r0["selected"],
      "U, N and H come back over the report's own 24 h")
check([at(rs, "CO070", J[i])["selected"] for i in (2, 4, 6, 8, 10, 12)] == [False] * 6,
      "a missing NBM hour, an unverified chart, an uncounted report, a missing HRRR hour, no report, or nobody at 3\": not selected")
check([at(rs, "CO070", J[i])["lost"] for i in (2, 4, 6, 8, 10)] ==
      [["nbm"], ["chart"], ["report-uncounted"], ["hrrr"], ["report-none"]], "each loss carries its reason")
check(all(p["n"] == 1 for (a, b), p in ur.pair_table(rs, "main", ur.storm_ids(rs)).items() if b != "R"),
      "an incomplete row is dropped from every member's figures")

# R: NOAA's snowfall for the same members, at the chart's point where that is saved apart
run_, s_, e_ = ur.window(J[0], "05:00")
st = {"members": {run_: ["control", "m001"]}, "runs": {run_}, "bstat": {}, "b": {},
      "a": {(run_, site, m, "asnow"): {24: v} for site, m, v in (("X", "control", 9), ("X", "m001", 9), ("X-plume", "control", 2), ("X-plume", "m001", 4))}}
st["a"] = {(k[0], k[1].replace("X", "CO070"), *k[2:]): v for k, v in st["a"].items()}
real_load, ur.sf.load_rrfs = ur.sf.load_rrfs, lambda runs: st
check(at(w.rows(J[0]), "CO070", J[0])["main"]["R"] == 3.0, "R is the member mean at the chart's own point")
ur.sf.load_rrfs = real_load

# membership never depends on what was reported
w = World()
for i, (u, n, h) in enumerate([(2, 2.99, 1), (3, 1, 1), (0, 3.2, 0), (0, 0, 7), (8, 8, 8)]):
    for s in ("CLN", "STORM"):
        w.put(s, J[2 * i], u, n, h, rep=1.0)
a = w.rows(J[20])
b = w.rows(J[20], {k: 30.0 * (i % 2) for i, k in enumerate(w.rep)})
pick = lambda rs: [(r["site"], r["day"], r["selected"], r["complete"]) for r in rs]  # noqa: E731
check(pick(a) == pick(b) and ur.storm_ids(a) == ur.storm_ids(b), "changing every report changes no row's membership and no storm")
check([at(a, "CLN", J[2 * i])["selected"] for i in range(5)] == [False, True, True, True, True],
      "3\"+ from any one member selects the row; 2.99 does not")


# ------------------------------------------------------------------ votes
def season(spec, site="CLN", start=J[0]):
    """spec: one letter a day. W: UN closer than N, L: N closer, T: tie, x: chart lost with N at 4", s: chart lost, all
    small, .: dry."""
    w = World()
    for i, c in enumerate(spec):
        add(w, site, start + dt.timedelta(i), c)
    return w


def add(w, site, day, c):
    u, n, h, rep = {"W": (8, 4, 4, 8), "L": (8, 4, 4, 4), "T": (4, 4, 4, 6), "x": (4, 4, 4, 8), "s": (4, 1, 1, 8),
                    ".": (0, 0, 0, 0)}[c]
    w.put(site, day, u, n, h, rep, "unverified" if c in "xs" else "verified")


def votes(w, today=J[-1]):
    rs = w.rows(today)
    p = ur.pair_table(rs, "main", ur.storm_ids(rs))["UN", "N"]
    return p["votes"], p["storms"]


check(votes(season("WTW")) == ((1, 0), 1), "a storm of win, tie, win is one vote")
check(votes(season("WxW")) == ((1, 0), 1), "a storm with its middle chart lost, N still 3\"+, is one vote")
check(votes(season("WsW")) == ((2, 0), 2), "a lost chart that alone would have said 3\"+ splits the storm")
check(votes(season("W.L")) == ((1, 1), 2), "a dry day splits two storms")
check(votes(season("WL")) == ((0, 0), 1), "an even split is no vote")
check(votes(season("TT")) == ((0, 0), 1), "all ties is no vote")
check(votes(season("x")) == ((0, 0), 0), "a storm with no selected row casts no vote and is not counted")
w = season("W")
add(w, "STORM", J[1], "L"); add(w, "JHRV", J[2], "L")
rs = w.rows(J[-1])
check(ur.pair_table(rs, "main", ur.storm_ids(rs))["UN", "N"]["votes"] == (1, 2)
      and ur.pair_table(rs, "main", ur.storm_ids(rs, joined=True))["UN", "N"]["votes"] == (0, 1),
      "three regions on consecutive days: three region votes, one joined vote")

# ------------------------------------------------------------------ pass rule
P = lambda a, b, ja, jb: ur.passed({"votes": (a, b), "a": "UN", "b": "N"}, {"votes": (ja, jb)})  # noqa: E731
check([P(16, 4, 9, 2), P(15, 5, 9, 2), P(22, 8, 9, 2), P(21, 9, 9, 2), P(28, 12, 9, 2), P(27, 13, 9, 2),
       P(34, 16, 9, 2), P(33, 17, 9, 2)] == ["UN", "", "UN", "", "UN", "", "UN", ""], "the bar is 16 of 20, 22 of 30, 28 of 40, 34 of 50")
check(P(19, 0, 9, 0) == "", "19 votes never pass")
check(P(16, 4, 5, 5) == "" and P(16, 4, 4, 5) == "", "a joined tie, or the joined votes on the other side, blocks a pass")
check(P(4, 16, 2, 9) == "N", "a pass the other way is N's")

# ------------------------------------------------------------------ outcomes, every state
states = [dict(zip((1, 2, 3), x)) for x in itertools.product(("UN", "N", ""), ("U", "N", ""), ("UHN", "HN", ""))]
for l1, l2 in itertools.product([None] + states, [None] + states):
    o = ur.outcome(l1, l2)
    if l1 is None and l2 is None or l2 is None and not l1[1]:
        ok = o is None
    else:
        src = l1 if l1 and l1[1] else l2
        ok = o == {"UN": (1, "UHN" if src[3] == "UHN" else "UN"), "N": (2, None), "": (3, None)}[src[1]]
    if not ok:
        check(False, f"outcome for {l1} then {l2}: {o}")
check(True, f"one outcome for each of the {28 * 28} combinations; none before a pass or look 2")
check(all(ur.outcome(l1, l2) == ur.outcome(l1, None) for l1 in states if l1[1] for l2 in states),
      "a pass at look 1 is not undone at look 2")


# ------------------------------------------------------------------ the page before a look, and the looks
WITHHELD = re.compile(r"\b(errors?|votes?|voted|tie[sd]?|closer|wins?|won|lost to N|P =|median|miss(es)?|outcome [123])\b", re.I)


def run(w, today, root, reps=None):
    main, arch, runs = w.write(root, reps)
    with contextlib.redirect_stdout(io.StringIO()) as out:
        ur.run(main, arch, runs, today)
    files = {p.relative_to(arch).as_posix(): p.read_text() for p in arch.rglob("*") if p.is_file()}
    return files, out.getvalue()


def storms(n, letters="W", start=ur.FIRST):
    """n one-day Alta storms two days apart."""
    w = World()
    for i in range(n):
        add(w, "CLN", start + dt.timedelta(2 * i), letters[i % len(letters)])
        add(w, "CLN", start + dt.timedelta(2 * i + 1), ".")
    return w


def daily(w, last):
    """Fill the other days so reports for a look's last morning are in."""
    d = ur.FIRST
    while d <= last:
        for s in SLUG:
            if (s, d) not in w.v:
                add(w, s, d, ".")
        d += dt.timedelta(1)
    return w


PAGE, CSV_, LEDGER = "latest/utah-rrfs.md", "scores/utah-rrfs-counts.csv", "scores/utah-rrfs-looks.csv"
w = daily(storms(10, "WLTx"), D(2027, 1, 5))
with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
    f1, o1 = run(w, D(2027, 1, 5), t1)
    f2, o2 = run(w, D(2027, 1, 5), t2, {k: (v * 3 + 2) for k, v in w.rep.items()})
    body = f1[PAGE] + f1[CSV_] + o1
    check(set(f1) == {PAGE, CSV_}, "before a look: the page and the counts file, nothing else")
    check(not WITHHELD.search(body), f"before a look: no error, vote or tie on the page, in the file or in the log "
          f"({WITHHELD.search(body)})")
    check((f1, o1) == (f2, o2), "before a look: changing every reported amount changes no byte of the output")
    check("rows lost to an unread chart" in f1[PAGE] and "| Alta" in f1[PAGE], "before a look: the counts and the forecast means are there")

check(ur.TENTHS == [D(2027, m, 10) for m in (1, 2, 3, 4)], "the 10ths are Jan to Apr 2027")

# 29 storms on Feb 10: settled as not reached, still blind; 30+ on Mar 10: look 1
w = daily(storms(29), D(2027, 2, 9))
check(sum(1 for (s, d), v in w.v.items() if v[0] == 8 and d <= D(2027, 2, 9)) == 29, "fixture: 29 storms through Feb 9")
with tempfile.TemporaryDirectory() as t:
    f, o = run(w, D(2027, 2, 10), t)
    led = list(csv.DictReader(io.StringIO(f[LEDGER])))
    check([(r["date"], r["kind"], r["storms"]) for r in led][-1] == ("2027-02-10", "count only", "29")
          and not WITHHELD.search(f[PAGE] + o) and "look1" not in " ".join(f), "29 storms on a 10th: no look, still counts only")
    # a later backfill that would have made it 30 does not reopen that 10th
    add(w, "JHRV", D(2027, 1, 20), "W")
    f, _ = run(w, D(2027, 2, 12), t)
    check("scores/utah-rrfs-look1.md" not in f, "a settled 10th is never reopened by data that arrives later")
    w = daily(w, D(2027, 3, 9))
    add(w, "CLN", D(2027, 3, 3), "W")
    f, _ = run(w, D(2027, 3, 9), t)
    check("scores/utah-rrfs-look1.md" not in f, "Mar 9: not a look date")
    w2 = daily(w, D(2027, 3, 9))
    w2.rep[("STORM", D(2027, 3, 9))] = None
    f, _ = run(w2, D(2027, 3, 10), t)
    check("scores/utah-rrfs-look1.md" not in f and "waits" in f[PAGE], "Mar 10 before every Mar 9 report is in: the look waits")
    w2.rep[("STORM", D(2027, 3, 9))] = 0
    f, _ = run(w2, D(2027, 3, 10), t)
    look1 = f["scores/utah-rrfs-look1.md"]
    led = list(csv.DictReader(io.StringIO(f[LEDGER])))
    check(led[-1]["kind"] == "look 1" and led[-1]["pair1"] == "UN" and "Outcome 1" in look1 and look1 in f[PAGE], "Mar 10 with 30+ storms: look 1, a pass")
    # everything turns against UN afterwards: look 1 stands
    reps = {k: (4 if v == 8 else v) for k, v in w2.rep.items()}
    w3 = daily(w2, D(2027, 4, 30))
    reps = {**w3.rep, **reps}
    f, _ = run(w3, D(2027, 4, 29), t, reps)
    check(f["scores/utah-rrfs-look1.md"] == look1 and "scores/utah-rrfs-look2.md" not in f, "reports corrected later do not change a look")
    f, _ = run(w3, D(2027, 4, 30), t, reps)
    look2 = f["scores/utah-rrfs-look2.md"]
    check(f["scores/utah-rrfs-look1.md"] == look1 and "Outcome 1" in f[PAGE] and "description" in look2.split("\n")[2]
          and "Outcome 2" not in f[PAGE] and "Outcome 3" not in f[PAGE], "look 2 after a pass at look 1 is a description and undoes nothing")

w = daily(storms(12, "WL"), D(2027, 4, 30))
with tempfile.TemporaryDirectory() as t:
    f, _ = run(w, D(2027, 5, 1), t)
    led = list(csv.DictReader(io.StringIO(f[LEDGER])))
    check([r["kind"] for r in led] == ["count only"] * 4 + ["look 2"] and "Outcome 3" in f[PAGE] and "Too few storms" in f[PAGE],
          "look 1 never reached: Apr 30 is the only look, whatever the count; under 20 votes is too few storms")

# the night before: the sites section 11 names, no other, whatever the file prints
w = World()
for s, d in (("STORM", J[0]), ("CO070", J[0]), ("CO070", J[2]), ("JHRV", J[0]), ("SCEC2", J[0])):
    w.put(s, d, 4, 5, 6)
rs = w.rows(J[4])
for r in rs:
    if (r["site"], r["day"]) in w.v:
        r["night"] = {"U": 4.0, "N": 5.0, "H": 6.0, "R": None}
        r["since_close"] = 0.0 if r["day"] == J[2] else 40.0 if r["site"] in ("JHRV", "SCEC2") else 2.0
text = ur.hold_look(rs, 1, J[9], J[4], None)[0].split("### The night before")[1]
got = [[c.strip() for c in x.split("|")[2:4]] + [x.split("|")[-2].strip()] for x in text.splitlines() if x.startswith("| UN against N ")]
check(ur.NIGHT == ("STORM", "CO070") and got == [["All", "3", "1.3"], ["Steamboat", "1", "2.0"], ["Copper", "2", "1.0"]],
      f"the night table: Steamboat and Copper, a printed 0 counted, one line each and all; a third site's since-close number does not enter ({got})")

# grace is for reports; a missing NBM or HRRR hour holds a look until its morning is SAVE_LIMIT days old
LOOK1, LOOK2 = "scores/utah-rrfs-look1.md", "scores/utah-rrfs-look2.md"
gap = ("CLN", D(2027, 2, 5), "nbm", 10)
w = daily(storms(27), D(2027, 2, 28))
for i in range(6):
    add(w, "JHRV", ur.FIRST + dt.timedelta(4 * i), "W")
w.drop.add(gap)
with tempfile.TemporaryDirectory() as t:
    f, o = run(w, D(2027, 2, 18), t)
    line = next((x for x in f[PAGE].splitlines() if "waits" in x), "")
    check(LOOK1 not in f and "2027-02-10" not in f[LEDGER] and line == "The Feb 10 check waits for NBM or HRRR hours that are not saved yet."
          and not WITHHELD.search(f[PAGE] + f[CSV_] + o), "an unsaved NBM hour 13 days old, 9 days after the look's last morning: the look waits, no figure")
with tempfile.TemporaryDirectory() as t:
    f, _ = run(w, D(2027, 2, 19), t)
    check(LOOK1 in f and re.search(r"^mornings lost: nbm,All,1$", f[CSV_], re.M),
          "the same hour still missing at 14 days: the look is held and the morning is a counted loss")
w.drop.clear()
w.drop.add(("CLN", D(2027, 2, 9), "hrrr", 29))
with tempfile.TemporaryDirectory() as t:
    f, _ = run(w, D(2027, 2, 15), t)
    check(LOOK1 not in f, "an HRRR value missing past the 3 days a report gets: the look still waits")
    w.drop.clear()
    f, _ = run(w, D(2027, 2, 15), t)
    check(LOOK1 in f, "and is held once the save has caught up")
w = daily(storms(12, "WL"), D(2027, 4, 30))
w.drop.add(("CO070", D(2027, 4, 30), "nbm", 20))
with tempfile.TemporaryDirectory() as t:
    f, _ = run(w, D(2027, 5, 13), t)
    check(LOOK2 not in f and "The Apr 30 check waits" in f[PAGE], "look 2 waits for a missing hour")
    f, _ = run(w, D(2027, 5, 14), t)
    check(LOOK2 in f, "an hour NOAA never has cannot hold look 2 past May 14")

# P only where section 11 reads a pair
w = daily(storms(40), D(2027, 3, 9))
w.v = {k: (u, n, 6 if u else h) for k, (u, n, h) in w.v.items()}   # so HN against N has votes too
with tempfile.TemporaryDirectory() as t:
    f, _ = run(w, D(2027, 3, 10), t)
    parts = f[LOOK1].split("### ")
    rowp = [x.split("|")[6].strip() for x in parts[1].splitlines() if x.startswith("| ") and "All" in x]
    check("| P |" in parts[1] and all(rowp[:6]) and not any(rowp[6:]) and len(rowp) == 10, "the reading table prints P for the three pairs only")
    check(len(parts) == 6 and all("(description)" in x.splitlines()[0] and "| Votes | Mean error |" in x and "| P |" not in x for x in parts[2:]),
          "every other table is labelled a description and has votes but no P")
    widths = {x.count("|") for x in parts[1].splitlines() if x.startswith("|")}, {x.count("|") for q in parts[2:] for x in q.splitlines() if x.startswith("|")}
    check(widths == ({11}, {10}), "every table line has its header's columns")
    # killed after the look file, before its ledger line: the look is not held again, whatever the reports say by then
    led = f[LEDGER]
    ledger_p = pathlib.Path(t) / "archive" / LEDGER
    ledger_p.write_text("".join(x for x in led.splitlines(True) if "look 1" not in x))
    g, _ = run(w, D(2027, 3, 11), t, {k: 1.0 for k in w.rep})
    check(g[LOOK1] == f[LOOK1] and g[LEDGER] == led, "a look file without its ledger line keeps its result and gets the line back")

# the season is over: RUNS is next season's branch
w = daily(storms(4), D(2027, 1, 5))
with tempfile.TemporaryDirectory() as t:
    main, arch, runs = w.write(t)
    (arch / "latest").mkdir()
    (arch / PAGE).write_text("old page")
    with contextlib.redirect_stdout(io.StringIO()):
        rc = ur.run(main, arch, runs, D(2027, 7, 1))
    check(rc == 0 and [p.name for p in arch.rglob("*") if p.is_file()] == ["utah-rrfs.md"] and (arch / PAGE).read_text() == "old page",
          "Jul 1 2027: the page stays as it is and nothing is written")
    with contextlib.redirect_stdout(io.StringIO()):
        ur.run(main, arch, runs, D(2027, 6, 30))
    check((arch / PAGE).read_text() != "old page", "Jun 30 2027: the page is still written")

w = daily(storms(4), D(2027, 1, 5))
with tempfile.TemporaryDirectory() as t:
    main, arch, runs = w.write(t)
    (arch / "latest").mkdir()
    (arch / PAGE).write_text("old page")
    r = subprocess.run([sys.executable, str(HERE / "utah_rrfs_score.py"), str(main), str(arch), str(runs / "none")], capture_output=True, text=True)
    over = dt.datetime.now(ur.sf.MT).date() > ur.ss.SEASON_END        # the command takes today's date, and ends quietly after Jun 30 2027
    check(r.returncode == (0 if over else 1) and (arch / PAGE).read_text() == "old page" and not (arch / LEDGER).exists(),
          "no saved runs to read: exit 1, the last page stays and nothing is settled")

# a site joins only from the first morning entered for it
check(ur.JOINED["CABTP"] is None and ur.JOINED["SMASS"] is None and "GTFM" not in ur.JOINED,
      "Winter Park and Snowmass are out until a first morning is entered; Targhee never")


# ------------------------------------------------------------------ the save
class FakeClient:
    bytes = requests = 0


def fake(model, miss=()):
    calls = []

    def fetch(client, grid, run_, todo):
        calls.append((f"{run_:%Y%m%d%H}", list(todo)))
        return {p: {c["code"]: 0.1 for c in ss.points()} for p in todo if (run_.hour, p) not in miss}, []
    return calls, fetch


now = dt.datetime(2026, 12, 16, 15, 30)
check([f"{r:%d%H}" for r in ss.due_runs(now)] == ["1406", "1412", "1418", "1506", "1512", "1518", "1606", "1612"],
      "the catch-up starts on Dec 14 and takes runs that started 3 h ago or more")
with tempfile.TemporaryDirectory() as t:
    def go(miss=()):
        ch, fh = fake("hrrr"); cn, fn = fake("nbm", miss)
        with contextlib.redirect_stdout(io.StringIO()):
            rc = ss.main(["--out", t, "--last", "2026-12-14"], now, {"hrrr": (FakeClient(), None, fh), "nbm": (FakeClient(), None, fn)})
        return rc, ch, cn
    go(miss={(12, (3, 4))})
    p = pathlib.Path(t) / "shortrange/20261214.csv"
    first = p.read_text()
    check(first.startswith(",".join(ss.COLUMNS)) and len(first.splitlines()) == 1 + 14 * (4 + 2 + 4 + 25 + 24 + 14 - 1),
          "one row per run, model, site, point and period; an unposted hour has none")
    rc, ch, cn = go()
    second = p.read_text()
    check(ch == [] and cn == [("2026121412", [(3, 4)])], "a rerun asks only for what is missing")
    check(second.startswith(first) and len(second.splitlines()) == len(first.splitlines()) + 14, "rows are only added at the end")
    rc, ch, cn = go()
    check((ch, cn, p.read_text()) == ([], [], second), "a third run fetches nothing and changes nothing")

    with contextlib.redirect_stdout(io.StringIO()), tempfile.TemporaryDirectory() as t2:
        calls, fetch = fake("nbm")
        src = {"hrrr": (FakeClient(), None, fetch), "nbm": (FakeClient(), None, fetch)}
        rc = ss.main(["--out", t2], dt.datetime(2027, 7, 1, 0), src)
        left = list(pathlib.Path(t2).iterdir())
        ss.main(["--out", t2, "--first", "2027-04-30"], dt.datetime(2027, 6, 30, 23), src)
    check(rc == 0 and left == [] and len(calls) == 6, "from Jul 1 2027 the save asks for nothing and exits 0; on Jun 30 it still fills gaps")

    def boom(*a):
        raise RuntimeError("network")
    _, fn = fake("nbm")
    with contextlib.redirect_stdout(io.StringIO()):
        rc = ss.main(["--out", t, "--first", "2026-12-15", "--last", "2026-12-15"], now, {"hrrr": (FakeClient(), None, boom), "nbm": (FakeClient(), None, fn)})
    check(rc == 1 and "nbm" in (pathlib.Path(t) / "shortrange/20261215.csv").read_text(), "a network loss of one model exits 1 and keeps the other")


class IdxClient:
    """Serves .idx text; a ranged read returns the lead as bytes."""
    def __init__(self, idx):
        self.idx, self.pool = idx, ss.baf.cf.ThreadPoolExecutor(2)

    def get(self, path, start=None, end=None):
        h = int(re.search(r"\.f(\d{3})\.", path).group(1))
        if h not in self.idx:
            raise ss.baf.NotFound(path)
        return self.idx[h].encode() if start is None else str(start).encode()


line = "1:{o}:d=2026121412:ASNOW:surface:{a}-{b} hour acc fcst:\n2:9000:d=2026121412:ASNOW:surface:{a}-{b} hour acc@(fcst,dt=1 hour),missing=0:50% level\n"
idx = {1: line.format(o=100, a=0, b=1), 2: line.format(o=200, a=1, b=2) + line.format(o=300, a=1, b=2),
       3: "1:0:d=2026121412:TMP:surface:3 hour fcst:\n"}
real, seen = ss.replay.decode_asnow, []
ss.replay.decode_asnow = lambda msg, run_, a, b, grid: seen.append((msg, a, b)) or {"x": 0.0254, "masked": None}
got, notes = ss.nbm_hours(IdxClient(idx), None, dt.datetime(2026, 12, 14, 12), [(0, 1), (1, 2), (2, 3), (3, 4)])
ss.replay.decode_asnow = real
check(got == {(0, 1): {"x": 1.0}} and seen == [(b"100", 0, 1)] and len(notes) == 3,
      "NBM: the plain ASNOW record in inches; a record listed twice, absent, or a missing file gives no value and a note")

# ------------------------------------------------------------------ workflows
wf = HERE.parent / ".github/workflows"
save, obs = (wf / "shortrange_save.yml").read_text(), (wf / "obs.yml").read_text()
grp = lambda s: re.search(r"concurrency:\n  group: (\S+)", s).group(1)  # noqa: E731
check(grp(save) == grp((wf / "keep_runs.yml").read_text()) and "cancel-in-progress: false" in save, "the save shares keep_runs.yml's group")
check(not re.search(r"push[^\n]*(--force|-f\b|\+HEAD)", save), "the save never force-pushes")
step = obs[obs.index("utah_rrfs_score.py") - 60:obs.index("- name: Publish")]
check("'/shortrange/*.csv'" in obs and "timeout" in step and "|| echo" in step and obs.index("utah_rrfs_score.py") < obs.index("- name: Publish"),
      "obs.yml reads shortrange/ and a failed or stuck page cannot stop the publish")
print("\nutah_rrfs: all tests pass")
