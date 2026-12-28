#!/usr/bin/env python3
"""Checks for lookbacks.py. Invented storms only; no network, no pytest. Run: python3 pipeline/test_lookbacks.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lookbacks as lb  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def row(kind, where, a, b, when="2027-01-01 04:30", miss="", way="north"):
    return dict.fromkeys(("went", "shown", "held", "lesson", "writer"), "") | {"row": kind, "kind": "setup", "when": when, "where": where, "snow_from": a, "snow_to": b, "hangs_on": "the low.", "way": way, "chance": "60", "miss": miss}


one = [row("before", "Alta", "2027-01-05", "2027-01-06"), row("before", "Alta", "2027-01-06", "2027-01-07", way="south"), row("before", "Colorado", "2027-01-06", "2027-01-07")]
check(lb.due(one, "2027-01-06") == [] and [r["way"] for r in lb.due(one, "2027-01-07")] == ["south", "north"], "due on the last report morning, on the last row written, each place on its own")
check(lb.due(one + [row("after", "Alta", "2027-01-06", "2027-01-07", miss="cold")], "2027-01-09") == [one[2]], "an after row settles its own storm only")
back = one[:2] + [row("after", "Alta", "2027-01-06", "2027-01-07", miss="cold"), row("before", "Alta", "2027-01-07", "2027-01-08")]
check(len(lb.storms(back)) == 2 and lb.due(back, "2027-01-08") == [back[3]], "a storm told after that is a new one, though it shares a morning")
three = [r for d in ("05", "12", "19") for r in (row("before", "Alta", f"2027-01-{d}", f"2027-01-{d}"), row("after", "Alta", f"2027-01-{d}", f"2027-01-{d}", miss="cold"))]
check(lb.often(three[:4]) == {} and list(lb.often(three)) == ["cold"] and "SAME MISS 3 TIMES, cold" in lb.text(three, "2027-02-01"), "a miss is named the third time, not the second")
check(lb.often([r | {"miss": "none"} if r["miss"] else r for r in three]) == {} and lb.text([], "2027-01-01") == "No look back is due.", "none is no miss; nothing due is said")
check(isinstance(lb.read(), list) and all(len(r) == 15 and None not in r for r in lb.read()), "the file itself reads")
print("lookbacks: all passed")
