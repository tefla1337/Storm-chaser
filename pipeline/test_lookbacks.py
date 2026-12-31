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
named = {**trip, "when": "2027-01-03 09:50", "writer": "m/morning", "turns_if": "Utah's European members at 15 inches or more", "known": "2027-01-04 04:35", "decide_by": "2027-01-04 20:00"}
no = [{"when": "2027-01-03 12:00", "ski_from": "2027-01-05", "ski_to": "2027-01-08", "said": "no", "who": ""}]
at = lambda now, rows=(named,), **k: lb.tests(list(rows), now, **k)          # noqa: E731
check("15 inches or more. Can be read from 2027-01-04 04:35" in at("2027-01-03 13:10")[0] and "1 of 3 opinions" in at("2027-01-03 13:10")[0] and "TEST, Alta" in lb.text([named], "2027-01-03"), "a main update is told the test, before its run is in too")
check(at("2027-01-04 20:01") == at("2027-01-03 13:10", said=no) == at("2027-01-03 13:10", [{**named, "turns_if": "", "known": ""}]) == at("2027-01-03 13:10", [trip]) == [], "none once he has had to decide, after his no, with no test named, or in a row from before the columns")
check(at("2027-01-04 04:00", short=True) == at("2027-01-04 12:20", [{**named, "known": "2027-01-04 13:20"}], short=True) == at("2027-01-04 12:20", short=True) == [], "a short update: not before it can be read, nor when a main update comes before he decides")
check(len(at("2027-01-04 16:40", short=True)) == 1 and at("2027-01-04 16:40", [{**named, "decide_by": "2027-01-05 11:00"}], short=True) == [] and len(at("2027-01-04 16:40", [{**named, "decide_by": "2027-01-05 07:00"}], short=True)) == 1, "but the last look before he decides is a short update's; the overnight update sends him nothing")
moved = {**named, "where": "Jackson", "when": "2027-01-03 13:20", "turns_if": "", "known": ""}
check(at("2027-01-03 14:00", [named, moved]) == [] and "2 of 3" in at("2027-01-03 14:00", [named, {**moved, "turns_if": "9 inches", "known": "2027-01-04 04:35"}])[0] and len(at("2027-01-03 14:00", [named, {**moved, "snow_from": "2027-01-15", "snow_to": "2027-01-17"}])) == 1, "a pick that moved ends the old place's test, and its opinions count together")
again = [{**named, "when": f"2027-01-03 {h}", "writer": w, "turns_if": f"{n} inches"} for n, (h, w) in enumerate((("10:00", "m/morning"), ("11:00", "m/chat"), ("11:30", "m/chat@11:30"), ("13:20", "m/afternoon"), ("14:00", "m/pm@14:00")))]
check("turns on: 3 inches" in at("2027-01-03 13:30", again[:4])[0] and "2 of 3" in at("2027-01-03 13:30", again[:4])[0] and "no second look" in at("2027-01-03 14:10", again)[0], "the last opinion's test counts, his own asks aren't counted, and after three the sentence alone")
sample = pathlib.Path(__file__).resolve().parent / "fixtures/day/live/lookbacks.csv"
check(lb.read(sample) == [] and sample.read_text().splitlines()[-1] == lb.COLUMNS, "the file's header reads")
# a number that moved with no reason saved
def f(issued, site, a, b, ml, water, start=None):
    before = lambda x: f"{lb.dt.date.fromisoformat(x) - lb.dt.timedelta(1)}"          # noqa: E731
    return {"issued": issued, "site": site, "source": "system", "snow_from": a, "snow_to": b, "snow_ml": str(ml), "water_ml": str(water), "start": start or before(a), "end": before(b), "writer": "m/scan"}


A, B = ("2027-01-10", "CABTP", "2027-01-12", "2027-01-13"), ("2027-01-11", "CABTP", "2027-01-12", "2027-01-13")
saved = lambda way, where="Winter Park", b="2027-01-13": {**row("before", where, "2027-01-12", b, way=way), "kind": "move"}          # noqa: E731
owes = lambda rows, looks=(), calls=(), got=None, today="2027-01-11": lb.moves(rows, list(calls), got or {}, list(looks), today)          # noqa: E731
check(owes([f(*A, 10, 0.8), f(*B, 7, 0.6)])[0].startswith("Winter Park, reports 2027-01-12 to 2027-01-13: 10 to 7. By our own rows, water 0.8\" to 0.6\" is -2.4\" of it, and snow to water 12 to 12 is -0.6\""), "a number that moved with no reason is named, with its water and its ratio")
check(owes([f(*A, 10, 0.8), f(*B, 9, 0.7)]) == owes([f(*A, 20, 1.6), f(*B, 17, 1.4)]) == [] and len(owes([f(*A, 10, 1), f(*B, 9, 1), f(*B, 8, 1)])) == 1, "an inch owes none, nor 3 inches of 20; small steps add up")
check(owes([f(*A, 10, 0.8), f(*B, 7, 0.6)], [saved("10 to 7")]) == [] and "7 to 4" in owes([f(*A, 10, 0.8), f(*B, 7, 0.6), f(*B, 4, 0.4)], [saved("10 to 7")])[0], "its reason saved, none is owed until it moves on from there")
check(len(owes([f(*A, 10, 0.8), f(*B, 7, 0.6)], [saved("10 to 7", "Copper")])) == 1 and owes([f("2027-01-08", *A[1:], 14, 1), f(*B, 10, 0.8)]) == [], "another place's reason doesn't count, and a number from over 3 days out starts nothing")
check(owes([f(*A, 10, 0.8), f("2027-01-11", "CABTP", "2027-01-12", "2027-01-14", 15, 1.2)]) == [] and len(owes([f(*A, 10, 0.8), f(*B, 7, 0.6), f("2027-01-11", "CABTP", "2027-01-14", "2027-01-15", 7, 0.6)])) == 1, "a storm that grew starts again; one whose mornings only touch is another")
call = {"kind": "call", "region": "Utah", "call": "GO", "tier": "2", "ski_from": "2027-01-14", "ski_to": "2027-01-16"}
alta = [f("2027-01-10", "CLN", "2027-01-12", "2027-01-13", 20, 2), f("2027-01-11", "CLN", "2027-01-12", "2027-01-13", 18, 2)]
check(len(owes(alta, calls=[call])) == 1 and owes(alta) == owes(alta, calls=[call, {**call, "call": "SKIP"}]) == owes(alta, calls=[{**call, "ski_from": "2027-01-15"}]) == [], "2 inches is enough for a trip's storm or the one right before it, while the trip is on")
rest = [f(*A, 10, 0.8), f("2027-01-12", "CABTP", "2027-01-13", "2027-01-13", 2, 0.2)]
check("10 to 6 (4\" of that already reported, 0\" before)" in owes(rest, got={("CABTP", "2027-01-12"): 4.0}, today="2027-01-12")[0] and owes(rest, got={("CABTP", "2027-01-12"): 8.0}, today="2027-01-12") == [], "a falling storm counts what is reported and what is left")
check(owes(rest, today="2027-01-12") == owes(rest, got={("CABTP", "2027-01-12"): 4.0}, today="2027-01-13") == [], "a report that is missing says nothing, and on the last report morning it is past saving")
longer = [f("2027-01-11", "CABTP", "2027-01-14", "2027-01-14", 4, 0.2), f("2027-01-11", "CABTP", "2027-01-12", "2027-01-14", 14, 0.8)]
fewer = f("2027-01-11", "CABTP", "2027-01-12", "2027-01-14", 8, 0.6)
check(owes([f(*A, 10, 1), *longer]) == owes([f(*A, 10, 1), *longer, *longer]) == owes([f(*A, 10, 1), *longer, f("2027-01-11", "CABTP", "2027-01-14", "2027-01-14", 7, 0.2), longer[1]]) == [], "lasting longer is no move by itself, nor is a new split of the same total")
check("2027-01-14: 14 to 8" in owes([f(*A, 10, 1), *longer, fewer])[0] and owes([f(*A, 10, 1), *longer, fewer], [saved("14 to 8", b="2027-01-14")]) == [], "and it keeps its history, with one row or two")
check("14 to 8" in owes([f(*A, 13, 1), f(*B, 10, 1), *longer, fewer], [saved("13 to 10")])[0], "a reason saved before it grew still counts")
left = [f(*A, 10, 1), f("2027-01-12", "CABTP", "2027-01-14", "2027-01-14", 4, 0.2), f("2027-01-12", "CABTP", "2027-01-13", "2027-01-14", 9, 0.6), f("2027-01-12", "CABTP", "2027-01-13", "2027-01-14", 3, 0.2)]
check(owes(left[:3], got={("CABTP", "2027-01-12"): 5.0}, today="2027-01-12") == [] and "14 to 8" in owes(left, got={("CABTP", "2027-01-12"): 5.0}, today="2027-01-12")[0], "the same while it falls")
check(len(owes([f(*A, 10, 0.8), f(*B, 12, 1)])) == 1 and owes([f(*A, 11, 0.8), f(*B, 13, 1)]) == [], "a fifth is of the number it moved from, up or down")
check(len(owes([f(*A, 10, 0.8), f(*B, 7, 0.6)], [saved("10-7")])) == 1, "a row that can't be read is no reason, and breaks nothing")
check("Water isn't comparable" in owes([f(*A, 10, 0.8, start="2027-01-12"), f(*B, 7, 0.6)])[0], "water for other days than the snow is never split")

print("lookbacks: all passed")
