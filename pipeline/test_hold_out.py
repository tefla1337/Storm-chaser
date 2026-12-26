#!/usr/bin/env python3
"""Tests of hold_out.py. Run: python3 pipeline/test_hold_out.py"""
import contextlib
import datetime as dt
import io
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import hold_out as h  # noqa: E402

SEASON = """## Chases used
| Tier | Budget | Used | Notes |
|---|---|---|---|
| 1 (with company) | {} | {} | The Feb 12–21 trip doesn't count |
| 2 (solo) | {} | {} | |

## Weekly log
| 1 | 9 | 9 |
"""
note = lambda one=0, two=0, budget=("1", "1–2"): SEASON.format(budget[0], one, budget[1], two)  # noqa: E731


def said(*args, text=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        h.main(list(args), text or note())
    return out.getvalue(), err.getvalue()


# the sentence: the two things Aybars said yes to and the caveat, with no amount for the trip
out, err = said("2027-01-01")
assert out == ('With two chases left on Jan 1, past winters say to hold out for a trip expected to bring about 23" in three mornings. '
               'Counting from that day, about five trips of 20"+ usually come at Alta or Jackson on your open dates. '
               'On real forecasts, holding out isn\'t shown to beat going at the first 20".\n') and not err, out
out, _ = said("2027-03-22", text=note(one=1))
assert out.startswith('With one chase left on Mar 22, past winters say to hold out for a trip expected to bring about 21" in three mornings. Counting from that day, about one trip of 20"+ usually comes at Alta') and "did no better" in out, out
assert "fewer than one trip of 20\"+ usually comes" in said("2027-04-05")[0]
assert "With three chases left" in said("2027-02-03", "--left", "3")[0] and 'about 19"' in said("2027-02-03", "--left", "3")[0]
assert "With three chases left" in said("2027-02-03", text=note(budget=("2", "2")))[0]            # a bigger budget is read as three

# no sentence, and why
for args, text, why in ((("2027-01-01", "--left", "0"), None, "no chase left"), (("2027-01-01",), note(1, 1), "no chase left"), (("2027-02-14",), None, "Feb 14 are not all on open dates"),
                        (("2027-01-18",), None, "open dates"), (("2027-04-11",), None, "open dates")):
    out, err = said(*args, text=text)
    assert not out and why in err, (args, out, err)
assert said("2027-01-17")[0] and said("2027-04-10")[0] and said("2026-12-26")[0]

# the table: its own rows on their dates, higher with fewer chases left, falling as the winter goes
assert h.bar(dt.date(2027, 1, 14), 2) == (22.1, 3.8) and h.bar(dt.date(2026, 12, 26), 3) == (21.0, 5.1) and h.bar(dt.date(2027, 4, 5), 1) == (14.9, .4)
assert abs(h.bar(dt.date(2027, 1, 1), 1)[0] - (29.0 - .9 * 5 / 9)) < 1e-9
days = [dt.date(2026, 12, 27) + n * h.DAY for n in range(100)]
for left in (1, 2, 3):
    row = [h.bar(d, left)[0] for d in days]
    assert row[0] > row[50] > row[75] > row[-1] and all(h.bar(d, 1)[0] >= h.bar(d, 2)[0] >= h.bar(d, 3)[0] for d in days)

# the open dates and the table's dates are the study's
import chase_bar as c  # noqa: E402
assert h.OPEN == c.OPEN_NOW and tuple(md for md, *_ in h.TABLE) == (*c.SHOW, c.LAST)

# chases left, each tier on its own
assert [h.chases_left(note(*x)) for x in ((0, 0), (1, 0), (1, 2), (0, 2), ("**1** (Jan 1–3)", 0))] == [2, 1, 0, 1, 1]
try:
    h.chases_left("## Chases used\nnone yet\n")
    raise AssertionError("a season note with no table should be refused")
except ValueError:
    pass

print("test_hold_out.py: all tests passed")
