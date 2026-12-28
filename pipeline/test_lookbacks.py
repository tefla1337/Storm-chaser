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


one = [row("before", "Alta", "2027-01-05", "2027-01-06"), row("before", "Alta", "2027-01-07", "2027-01-08", way="south"), row("before", "Colorado", "2027-01-06", "2027-01-07")]
check(lb.due(one, "2027-01-06") == [] and [r["way"] for r in lb.due(one, "2027-01-08")] == ["south", "north"], "a storm that slid two days is one storm, due by its last row; each place on its own")
check(len(lb.storms(one + [row("before", "Alta", "2027-01-12", "2027-01-13")])) == 3, "a later storm at the same place is another")
done = one + [row("after", "Alta", "2027-01-07", "2027-01-08", miss="cold")]
check(lb.due(done, "2027-01-09") == [one[2]], "an after row settles its own storm only")
check(len(lb.due(one + [row("after", "Alta", "2027-01-05", "2027-01-06", miss="cold")], "2027-01-09")) == 2, "and not on other mornings than the last before row's")
check(lb.due(done + [row("before", "Alta", "2027-01-09", "2027-01-10")], "2027-01-10")[-1]["snow_from"] == "2027-01-09", "a storm told after that is a new one, though it touches")
three = [r for d in ("05", "12", "19") for r in (row("before", "Alta", f"2027-01-{d}", f"2027-01-{d}"), row("after", "Alta", f"2027-01-{d}", f"2027-01-{d}", miss="cold"))]
check(lb.often(three[:4]) == {} and list(lb.often(three)) == ["cold"] and "SAME MISS 3 TIMES, cold" in lb.text(three, "2027-02-01"), "a miss is named the third time, not the second")
wide = [r | {"where": w} for w in ("Alta", "Jackson", "Colorado") for r in three[:2]]
check(lb.often(wide) == {} and lb.often([r | {"miss": m} if r["miss"] else r for m in ("none", "other") for r in three]) == {}, "one system over three places is one storm; none and other are no miss to test")
say = lb.text(one, "2027-01-07")
check(say.startswith("OPEN setup, Alta, reports 2027-01-07 to 2027-01-08.") and "DUE setup, Colorado" in say and lb.text([], "2027-01-01").startswith("No look back is due.\nColumns: row,kind,"), "what is open, what is due, and nothing due is said")
trip = {**row("before", "Alta", "2027-01-05", "2027-01-08", way="Big, not good"), "kind": "trip"}
check(lb.due([trip], "2027-01-08") == [] and lb.due([trip], "2027-01-09") == [trip], "a trip is due the morning after its last ski day, not on it")
check(len(lb.storms([one[0], trip])) == 2 and "OPEN trip, Alta, ski days 2027-01-05 to 2027-01-08." in lb.text([{**trip, "chance": ""}], "2027-01-06") and "chance none" in lb.text([{**trip, "chance": ""}], "2027-01-06"), "a trip and the storm it is for are two, each with its own look back")
both = [r | {"kind": k} for k in ("setup", "trip") for r in three[:4]]
check(lb.often(both) == {}, "one storm told both ways counts once toward the three")
near = [r for d, x in (("05", "05"), ("06", "06"), ("07", "07")) for r in (row("before", "Alta", f"2027-01-{d}", f"2027-01-{x}"), row("after", "Alta", f"2027-01-{d}", f"2027-01-{x}", miss="cold"))]
check(list(lb.often(near)) == ["cold"], "three storms one after another are three, though their mornings touch")
slid = [row("before", "Alta", "2027-01-05", "2027-01-06"), row("before", "Alta", "2027-01-06", "2027-01-07"), row("before", "Alta", "2027-01-08", "2027-01-09")]
check(len(lb.storms(slid)) == 1 and lb.due(slid, "2027-01-08") == [], "a storm is followed from its last row, not its first")
sample = pathlib.Path(__file__).resolve().parent / "fixtures/day/live/lookbacks.csv"
check(lb.read(sample) == [] and sample.read_text().splitlines()[-1] == lb.COLUMNS, "the file's header reads")
print("lookbacks: all passed")
