#!/usr/bin/env python3
"""Checks for considering.py. Invented trips only; no network, no pytest. Run: python3 pipeline/test_considering.py"""
import contextlib
import datetime as dt
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import considering as cs  # noqa: E402

HEAD = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def call(at, region, a, b, word="WATCH", tier=2):
    return f"call,{at[:10]},{at[11:]},{region},CLN,,2027-{a},2027-{b},,{word},low,{tier},m23,m/scan,,,,\n"


def run(calls, said="", args=(), today="2027-02-01 12:20"):
    """(exit code, what it prints, considering.csv afterward)"""
    with tempfile.TemporaryDirectory() as t:
        live = pathlib.Path(t) / "live"
        live.mkdir()
        (live / "decisions.csv").write_text("# a log\n" + HEAD + calls, encoding="utf-8")
        (live / "considering.csv").write_text(f"# his answers\n{cs.COLUMNS}\n{said}", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = cs.main(list(args), dt.datetime.strptime(today, "%Y-%m-%d %H:%M"), pathlib.Path(t))
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), (live / "considering.csv").read_text(encoding="utf-8")


ask = lambda calls, said="", day="2027-02-01": run(calls, said, ["--due"], f"{day} 12:20")[1].startswith("ASK")          # noqa: E731
trip = call("2027-01-31 04:30", "Utah", "02-06", "02-08") + call("2027-01-31 04:30", "Jackson", "02-06", "02-09")
out = run(trip, args=["--due"])[1]
check(out.count("ASK") == 1 and "Alta/Snowbird or Jackson Hole, Sat Feb 6 to Tue Feb 9?" in out and "days 2027-02-06..2027-02-09" in out and "Yes, solo | Yes, with company | Not sure yet | No" in out, "one trip with two places is one question")
check(not ask(call("2027-01-31 04:30", "Utah", "02-06", "02-08", "SKIP")) and not ask(call("2027-01-31 04:30", "Colorado", "02-06", "02-06", tier=3)), "never a WATCH or GO, or a day trip: not asked")
check(ask(trip + call("2027-01-31 13:20", "Utah", "02-06", "02-08", "SKIP") + call("2027-01-31 13:20", "Jackson", "02-06", "02-09", "SKIP")), "our SKIP doesn't end it")
one = "2027-02-01 12:20,2027-02-06,2027-02-09,asked,\n"
check(not ask(trip, one) and "he hasn't said, asked 2027-02-01: take it as yes" in run(trip, one)[1], "asked once; no answer counts as yes")
check(ask(trip, one, "2027-02-03") and not ask(trip, one, "2027-02-02") and not ask(call("2027-01-31 04:30", "Utah", "02-16", "02-18"), one.replace("02-06,2027-02-09", "02-16,2027-02-18"), "2027-02-11"),
      "once more four days ahead or less, two days after the first")
check(not ask(trip, one + one.replace("02-01 12", "02-02 12"), "2027-02-04") and not ask(trip, "", "2027-02-06"), "never a third time, nor once it has begun")
yes, no = (f"2027-02-01 14:00,2027-02-06,2027-02-08,{x}\n" for x in ("yes,solo", "no,"))
check(not ask(trip, one + yes, "2027-02-03") and "he is considering it; solo, so Tier 2" in run(trip, one + yes)[1], "answered: not asked again")
check(not ask(trip, one + no, "2027-02-03") and "no second opinion" in run(trip, one + no)[1] and "is considering it" in run(trip, one + no + yes)[1], "a no holds until he says otherwise")
slid = trip + call("2027-02-01 04:30", "Utah", "02-08", "02-10") + call("2027-02-01 04:30", "Jackson", "02-08", "02-10")
check(not ask(slid, one + yes, "2027-02-03") and ask(trip + call("2027-02-01 04:30", "Utah", "02-20", "02-22"), one + yes, "2027-02-02"), "a window that slides two days is the same trip; one two weeks on is another")
moved = call("2027-01-31 04:30", "Utah", "02-05", "02-07") + call("2027-02-01 04:30", "Utah", "02-09", "02-11")
out = run(moved, args=["--due"])[1]
check(out.count("ASK") == 1 and "02-09..2027-02-11" in out, "a trip that moves off its old days leaves none behind")
near = call("2027-02-01 04:30", "Jackson", "02-08", "02-11")
check(ask(near, no) and "he hasn't said, asked never" in run(near, no)[1] and not ask(near, yes), "a no for one of its four days was about another trip; a yes still holds")
out = run(call("2027-01-31 04:30", "Utah", "02-06", "02-08", tier=1), args=["--due"])[1]
check("Tier 1.\n  Yes, with company | Yes, solo" in out and "Tier 2.\n  Yes, solo |" in run(trip, args=["--due"])[1], "the tier, and its own answer first")
code, said, file = run(trip, one, ["--log", "yes", "--days", "2027-02-06..2027-02-08", "--who", "solo"])
check(code == 0 and file.endswith(one + "2027-02-01 12:20,2027-02-06,2027-02-08,yes,solo\n"), "an answer is one row, stamped now")
for days in ("", "2027-02-08..2027-02-06", "2027-05-01..2027-05-02", "2027-01-20..2027-01-22", "Feb 6"):
    code, said, file = run(trip, one, ["--log", "yes", "--days", days])
    check(code == 2 and file.endswith(one), f"nothing is written for days {days!r}")
code, said, file = run("", "", ["--log", "no", "--days", "2027-02-12..2027-02-14"])
check(code == 0 and "right for a heads-up" in said and file.endswith("2027-02-12,2027-02-14,no,\n"), "his answer on a heads-up is kept, with a word to check the days")
code, said, file = run(trip, "", ["--log", "asked", "--days", "2027-02-12..2027-02-14"])
check(code == 2, "but he is only asked about a WATCH or GO")
check(run(trip, "2027-02-01 12:20,2027-02-06,2027-02-09,asked,", ["--log", "no", "--days", "2027-02-06..2027-02-09"])[2].endswith("asked,\n2027-02-01 12:20,2027-02-06,2027-02-09,no,\n"), "a last line with no end gets one")
with tempfile.TemporaryDirectory() as t:
    (pathlib.Path(t) / "live").mkdir()
    (pathlib.Path(t) / "live/decisions.csv").write_text(HEAD, encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        cs.main(["--log", "yes", "--days", "2027-02-06"], dt.datetime(2027, 2, 1), pathlib.Path(t))
    check((pathlib.Path(t) / "live/considering.csv").read_text(encoding="utf-8").startswith(cs.COLUMNS + "\n2027"), "no file yet: it starts with its header")
rows = [dict(zip(cs.COLUMNS.split(","), x.split(","))) for x in ("2027-02-02 12:20,2027-02-06,2027-02-08,maybe,", "2027-02-01 12:20,2027-02-06,2027-02-08,yes,Dana", "today,2027-02-06,2027-02-08,yes,")]
check([n for n, _ in cs.problems(rows)] == [0, 1, 1, 2], "a word it doesn't know, a name, a row out of order and a bad time are each named")
print("considering: all passed")
