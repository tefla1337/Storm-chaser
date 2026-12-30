#!/usr/bin/env python3
"""Checks for before_posts.py. Invented numbers only; no network, no pytest. Run: python3 pipeline/test_before_posts.py"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import before_posts as bp  # noqa: E402
import preflight as pf  # noqa: E402
import score_forecasts as sf  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


FIELDS = sf.FIELDS + sf.SNOW_FIELDS + list(sf.PW) + sf.VERSION_FIELDS
EXPERT = pf.COLUMNS["experts"]
W, AM = "opus-9/morning", dt.datetime(2027, 1, 5, 16, 40, tzinfo=dt.timezone.utc)
tmp = tempfile.TemporaryDirectory()
main = pathlib.Path(tmp.name)
(main / "live").mkdir()


def put(name, cols, rows):
    with (main / "live" / name).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, cols, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def ours(site, a, b, v, issued="2027-01-05", run="scan", source="system"):
    return {"issued": issued, "site": site, "start": a, "end": b, "snow_ml": v, "snow_lo": 0, "snow_hi": 30, "snow_from": a, "snow_to": b, "source": source, "method": "m28", "writer": f"opus-9/{run}"}


def post(author, read="2027-01-05T16:50Z", source="opensnow", scan="morning"):
    return {"issued_utc": "2027-01-05T14:00Z", "read_utc": read, "scan": scan, "source": source, "author": author}


def run(*a, now=AM):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = bp.main(["--main", str(main), *a], now)
    return code, out.getvalue()


def lock(*more, now=AM):
    return run("lock", "--writer", W, "--why", "Utah", "Cold northwest flow.", "--why", "Colorado", "The ensembles agree.", *more, now=now)


night = [ours("CLN", "2027-01-07", "2027-01-08", 9, issued="2027-01-04"), ours("CLN", "2027-01-07", "2027-01-08", 10), ours("CLN", "2027-01-08", "2027-01-08", 6, source="system-day"),
         ours("STORM", "2027-01-05", "2027-01-06", 4), ours("STORM", "2027-01-09", "2027-01-10", 8), ours("CABTP", "2027-01-09", "2027-01-10", 7)]


def fresh():
    put("forecasts.csv", FIELDS, night)
    put("experts.csv", EXPERT, [post("NWS Boulder", "2027-01-05T11:00Z", "nws", "overnight")])
    put("before_posts.csv", bp.COLUMNS.split(","), [])


fresh()
check(bp.ahead(main, "2027-01-05") == {("CABTP", "2027-01-09", "2027-01-10"): 7, ("CLN", "2027-01-07", "2027-01-08"): 10, ("STORM", "2027-01-09", "2027-01-10"): 8},
      "the newest number for each storm wholly ahead: no older row, no single morning, no storm already falling")
code, out = run("lock", "--writer", W, "--why", "Utah", "Evan has it colder.")
check(code == 1 and "names Evan" in out and "--why Colorado" in out and not bp.read(main), "a reason that names a forecaster, or a state without one, writes nothing")
code, out = lock("--number", "CLN", "2027-01-07", "2027-01-08", "12")
rows = bp.read(main)
check(code == 0 and [(r["step"], r["site"], r["inches"]) for r in rows] == [("lock", "CABTP", "7"), ("lock", "CLN", "12"), ("lock", "STORM", "8"), ("reason", "Utah", ""), ("reason", "Colorado", "")],
      "the lock holds what the runs already did to a number this morning, and the reasons")
check(lock()[0] == 1 and bp.read(main) == rows, "a second lock is refused")
check(bp.problems(main, "2027-01-05") == [], "no post read yet: nothing to name")

put("experts.csv", EXPERT, [post("Joel Gratz"), post("Sam Collentine"), post("Evan Thayer")])
put("forecasts.csv", FIELDS, night + [ours("CLN", "2027-01-07", "2027-01-08", 12, run="morning"), ours("STORM", "2027-01-09", "2027-01-10", 10, run="morning")])
check("never closed" in bp.problems(main, "2027-01-05")[0], "posts read and no close: named")
code, out = run("close", "--writer", W)
check(code == 1 and "STORM 2027-01-09..2027-01-10: 8 to 10" in out and "CLN" not in out, "a moved number with no name is asked for; one that is where the runs had it isn't")
check(run("close", "--writer", W, "--moved", "STORM", "2027-01-09", "2027-01-10", "Alan Smith", "setup", "x")[0] == 1, "a forecaster whose post wasn't read is refused")
check(run("close", "--writer", W, "--moved", "STORM", "2027-01-09", "2027-01-10", "Joel Gratz", "hunch", "x")[0] == 1, "and a word that isn't one of the six")
go = ("close", "--writer", W, "--moved", "STORM", "2027-01-09", "2027-01-10", "Joel Gratz+Sam Collentine", "setup", "West wind behind it.")
check(run(*go)[0] == 0 and bp.read(main)[-1]["inches"] == "2" and bp.problems(main, "2027-01-05") == [], "closed: one moved, two held, nothing left to name")
check(pf.before_posts(main) == [], "preflight finds the file whole")
put("forecasts.csv", FIELDS, night + [ours("CLN", "2027-01-07", "2027-01-08", 12, run="morning"), ours("STORM", "2027-01-09", "2027-01-10", 11, run="morning")])
check("moved after" in bp.problems(main, "2027-01-05")[0], "a number moved again after the close is named")
check(run(*go)[0] == 0 and [r["inches"] for r in bp.read(main) if r["step"] in ("moved", "closed")] == ["11", "2"] and bp.read(main)[:5] == rows, "a second close takes the first one's place and leaves the lock")
got = bp.moves(bp.read(main))
check(len(got) == 1 and (got[0]["before"], got[0]["after"], got[0]["region"]) == (8, 11, "Colorado"), "the move, with the number it is held against")
check("Joel Gratz 1, Sam Collentine 1" in "\n".join(bp.count(bp.read(main))), "counted for both")

fresh()
lock()
put("experts.csv", EXPERT, [post("Joel Gratz", "2027-01-05T16:30Z")])
put("forecasts.csv", FIELDS, night + [ours("STORM", "2027-01-09", "2027-01-10", 10, run="morning"), ours("CO070", "2027-01-09", "2027-01-10", 5, run="morning")])
code, out = run("close", "--writer", W, "--moved", "STORM", "2027-01-09", "2027-01-10", "Joel Gratz", "amount", "x", "--not-posts", "CO070", "2027-01-09", "2027-01-10", "owed")
check(code == 0 and any(r["step"] == "new" for r in bp.read(main)) and bp.moves(bp.read(main)) == [], "a post read before the lock: kept, never graded; a number the lock didn't have is new")
check("left out because a post was read first: 1" in "\n".join(bp.count(bp.read(main))), "and it is counted as left out")
fresh()
put("experts.csv", EXPERT, [post("Joel Gratz")])
check("too late to lock" in lock()[1] and "Data gaps" in bp.problems(main, "2027-01-05")[0], "no lock once a post is logged, and the check says what to write")
check(bp.problems(main, "2026-12-30") == [], "mornings before it began aren't asked")
fresh()
lock()
put("experts.csv", EXPERT, [post("Joel Gratz"), post("Evan Thayer")])
put("forecasts.csv", FIELDS, night + [ours("CLN", "2027-01-08", "2027-01-08", 4, run="morning"), ours("STORM", "2027-01-09", "2027-01-10", 10, run="morning")])
code, out = run("close", "--writer", W)
check(code == 1 and 'locked as CLN 2027-01-07..2027-01-08 10", now 4"' in out, "a storm moved to other mornings: asked for, with the number that was locked")
both = ("--moved", "CLN", "2027-01-08", "2027-01-08", "Evan Thayer", "setup", "Later start.", "--moved", "STORM", "2027-01-09", "2027-01-10", "Joel Gratz", "setup", "West wind.")
for who in ("other-5/morning", W, "other-5/morning"):
    check(run("close", "--writer", who, *both)[0] == 0 and bp.problems(main, "2027-01-05") == [] and pf.before_posts(main) == [], f"closed by {who}: the lock is the update's, whichever model wrote it")
said = "\n".join(bp.count(bp.read(main)))
check([r["step"] for r in bp.read(main)[-3:]] == ["days", "moved", "closed"] and len(bp.moves(bp.read(main))) == 1 and "Moved by posts: 1," in said and "other mornings by posts, not graded: 1" in said,
      "other mornings: counted apart, never graded; three closes leave one set of rows")
fresh()
check("opens the posts" in run("lock", "--writer", "opus-9", "--why", "Utah", "x", "--why", "Colorado", "x")[1] and run("lock", "--writer", "opus-9/afternoon")[0] == 1 and not bp.read(main), "only the morning update locks")
fresh()
put("forecasts.csv", FIELDS, [night[3]])
check(run("lock", "--writer", W)[0] == 0 and len(bp.read(main)) == 1, "nothing ahead: one empty lock, so the morning is on file")

check(bp.graded(main, dt.date(2027, 3, 9))[0].startswith("REFUSED"), "no report is opened before Mar 10")
mv = lambda site, day, before, after, brought="setup": {"day": "2027-01-01", "site": site, "region": sf.SLICE_REGION[site], "first": day, "last": day, "before": before, "after": after, "post": "A", "brought": brought}  # noqa: E731
D = dt.date(2027, 1, 10)
reports = {("a", f"{D}"): {"snow": 10.0, "kind": "reported", "window": "report"}, ("b", f"{D}"): {"snow": 5.0, "kind": "reported", "window": "report"}}
votes, no = bp.grade([mv("CLN", D, 6, 8), mv("STORM", D, 5, 7), mv("CABTP", D, 8, 7), mv("JHRV", D, 1, 2)], reports, {"CLN": "a", "STORM": "b", "CABTP": "b", "JHRV": "c"})
check(sorted(v for v, _ in votes) == [-0.5, 2] and no == 1, "2 inches closer at Alta; in Colorado one storm, 2 worse and 1 better make one vote; no report, no vote")
check(bp.verdict([1.0] * 12)[3] == ["The posts help"] and bp.verdict([-1.0] * 12)[3] == ["The posts hurt"] and bp.verdict([1.0] * 9)[3] == ["Can't tell"], "help, hurt, and too few storms")
check(bp.verdict([0.1, -0.1] * 8)[3] == ["No difference that matters"] and bp.verdict([3, -3] * 8)[3] == ["Can't tell"], "no difference, and can't tell")
check(bp.verdict([0.2] * 12)[3] == ["The posts help", "No difference that matters"], "a small steady help gets both sentences")
tmp.cleanup()
print("all checks passed")
