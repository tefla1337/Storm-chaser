#!/usr/bin/env python3
"""Checks for the past storms like the one ahead at Alta (similar_storms.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_similar_storms.py   (exits 1 on the first failure)"""
import datetime as dt
import json
import pathlib
import re
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import similar_storms as s  # noqa: E402


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        sys.exit(1)


D = dt.date(2026, 12, 27)


def answer(day=D, size=10.1, goods=(3, 3, 3, 3, None, 2, 0, 0, 0, 0), tested=True):
    """What past_storms.py `like` writes, cut to what is read: ten storms with their good days."""
    def one(n, g):
        first = dt.date(2010 + n, 1, 5)
        days = [None if g is None and k == 0 else {"good": k < (g or 0)} for k in range(4)]
        return {"mornings": [str(first + k * s.D1) for k in range(4)], "snow": [float(n), 0.5, 0.0, 2.0], "days": days}
    return {"run": str(day), "mornings": [str(day + n * s.D1) for n in range(4, 8)], "places": {"CLN": {
        "tested": tested, "look": {"size": size}, "matches": [one(n, g) for n, g in enumerate(goods)],
        "same_size": [{"total": 10.0, "good": 1}, {"total": 21.25, "good": 2}, {"total": 30.0, "good": None}]}}}


check([s.verdict(g) for g in ([1] * 9 + [0], [1] * 10, [2] * 9 + [1], [2] * 10)] == ["worse", "ordinary", "ordinary", "better"], "under one good day is worse, two or more better, between is ordinary")
check(s.verdict([3] * 7 + [None] * 3) is None and s.verdict([3] * 8 + [None] * 2) == "better", "no word when fewer than eight of the ten have a full record")

root = pathlib.Path(tempfile.mkdtemp())
asked = []


def matcher(up, **k):
    def go(data, d):
        asked.append(d)
        if up is None:
            raise OSError("down")
        return answer(d, **k) if d in up else None
    return go


def text():
    return (root / "latest/similar.md").read_text()


s.run(root, None, D, matcher({D}))
t = text()
check(asked == [D] and "## Reports Thu 12/31 to Sun 1/3, from the 00z 12/27 run" in t and "Counts: the run has 10.1\"" in t, "the newest run's four mornings, named by date")
check("averaged 1.6 good ski days of four, all 3 past storms this size 1.5: **ordinary**" in t, "the average leaves out the storm without a full record")
rows = [ln for ln in t.splitlines() if re.match(r"\| \w{3} \d", ln)]
check(len(rows) == 10 and rows[0] == '| Jan 5, 2019 | 9, 0.5, 0, 2 | 11.5" | 0 |' and rows[-1].startswith("| Jan 5, 2010 | 0*, 0.5*, 0*, 2 | 2.5\""), "ten storms, the most snow first, good mornings starred")
check('| Jan 5, 2014 | 4?, 0.5, 0, 2 | 6.5" | ? |' in rows, "a morning without a record is marked, and so is its storm")
check("Thu 12/31 5, Fri 1/1 5, Sat 1/2 4, Sun 1/3 0." in t and "Middle total of all 3 storms this size: 21.2\"" in t, "good mornings counted by day, and the middle of all storms that size")
s.run(root, None, D, matcher({D}))
check(asked == [D] and text() == t, "the next check matches nothing and writes the page back")

s.run(root, None, D + s.D1, matcher({D + s.D1}, size=5.0, tested=False))
t = text()
check(t.index("00z 12/28 run") < t.index("00z 12/27 run") and "Doesn't count: the run has 5.0\"" in t and t.count("| First morning |") == 1, "a run under 8 inches says it doesn't count and shows no list; the older list stays under it")
s.run(root, None, D + 8 * s.D1, matcher(()))
check("00z 12/27 run" not in text() and "00z 12/28 run" in text(), "a list goes once its last morning is past")
s.run(root, None, D + 9 * s.D1, matcher(None))
check("MISSING" in text() and not (root / "runs/similar/2026122700.json").exists(), "the archive down and nothing ahead: said; the flow branch keeps eight days")
root = pathlib.Path(tempfile.mkdtemp())
asked.clear()
s.run(root, None, D, matcher({D - s.D1}))
check(asked == [D, D - s.D1] and "00z 12/26 run" in text(), "today's not up: yesterday's, by its own date")
bad = matcher({D}, size=float("nan"))
root = pathlib.Path(tempfile.mkdtemp())
s.run(root, None, D, bad)
check("MISSING" in text() and not list(root.glob("runs/similar/*")), "a blank value stores nothing")

# --- where it runs ---
flow = (HERE.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: Past storms like"):flow.index("- name: Cold and calm")]
check(all(x in step for x in ("continue-on-error: true", "timeout-minutes", "similar_storms.py due archive", "similar_storms.py run archive", "set past-storms storm-ski rendezvous-bowl")) and step.count("- name") == 1, "a step of the flow workflow, time-limited, never fatal")
print("all past storm list checks passed")
