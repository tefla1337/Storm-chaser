#!/usr/bin/env python3
"""Tests of hold_out.py on made-up runs. Run: python3 pipeline/test_hold_out.py"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "research")]
import hold_out as h  # noqa: E402

NOW, KEY = dt.datetime(2026, 12, 26, 5), "2026-12-25T12:00Z"
SEASON = """## Chases used
| Tier | Budget | Used | Notes |
|---|---|---|---|
| 1 (with company) | 1 | {} | The Feb 12–21 trip doesn't count |
| 2 (solo) | 1–2 | {} | |

## Weekly log
| 1 | 9 | 9 |
"""


def radar(rain, runs=None, raised=2.0):
    """A file whose average member gets rain[place][days after the run's date] inches of raw model water that report morning, evenly over its 24 hours."""
    water = {}
    for name in ("European", "European AI", "American"):
        water[name] = {}
        for key in (runs or {}).get(name, [KEY]):
            run, by = dt.datetime.strptime(key, "%Y-%m-%dT%H:%MZ"), {}
            for place, code in h.CODE.items():
                total, t = [0.0], run
                for n in range(360):
                    d = (t + dt.timedelta(hours=1) - dt.timedelta(hours=h.ENDS[place], seconds=1)).date() + h.DAY     # the report this hour belongs to
                    total.append(total[-1] + rain.get(place, {}).get((d - run.date()).days, 0) / 24)
                    t += dt.timedelta(hours=1)
                by[code] = [x * 100 * raised * (9 if name == "European AI" else 1) for x in total[::6]]
            water[name][key] = by
    return {"runs": {n: {k: {} for k in water[n]} for n in water}, "raised": {c: {n: raised for n in water} for c in h.CODE.values()}, "water": water}


def said(j, *args, now=NOW):
    out, err = io.StringIO(), io.StringIO()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        f = pathlib.Path(tmp, "radar.json")
        f.write_text(json.dumps(j))
        h.main([str(f), *args], now=now)
    return out.getvalue(), err.getvalue()


# a morning's inches: raw water times the factor, whatever the file was raised by, on 24 hours that end between two of its steps
for raised in (1.0, 3.05):
    j = radar({"Alta": {7: .5}, "Jackson": {7: .5}}, raised=raised)
    for place in h.CODE:
        fell, d = h.mornings(j, KEY, dt.datetime(2026, 12, 25, 12), place), dt.date(2027, 1, 1)
        want = .5 * sum(h.FACTOR[place].values()) / 2
        assert abs(sum(fell.values()) - want) < 1e-6 and fell[d] > .85 * want, (place, fell[d], want)
        assert min(fell) == dt.date(2026, 12, 27) and max(fell) == dt.date(2027, 1, 9), (min(fell), max(fell))

# the best three in a row inside the trip's own mornings, 3 to 9 days off, and the better place when none is named
j = radar({"Alta": {1: 3, 2: 3, 7: .3, 8: .4, 9: .3, 13: 5}, "Jackson": {4: .5, 5: .5, 6: .5}})
run = dt.datetime(2026, 12, 25, 12)
e, d = h.best(h.mornings(j, KEY, run, "Alta"), run, None, None)
assert d == dt.date(2027, 1, 1) and abs(e - (2.2 + .84 * 1.0 * (34.9 + 25.2) / 2)) < .7, (d, e)      # its edges run into the days beside it: steps are 6 hours
out, err = said(j, "--left", "2")
assert "at Alta on the Jan 1 to 3 reports (12z 12/25" in out and 'expect about 27"' in out and 'is about 23" in three' in out and not err, out
assert "about five trips" in out and "isn't shown to beat" in out and "With two chases left" in out
out, _ = said(j, "--left", "1", "--place", "Jackson")
assert "at Jackson on the Dec 29 to 31 reports" in out and "With one chase left," in out and "did no better" in out, out
out, _ = said(j, "--left", "2", "--place", "Alta", "--from", "2026-12-29", "--to", "2026-12-31")
assert "Dec 29 to 31" in out and 'expect about 2"' in out, out

# no sentence, and why
for args, now, why in ((("--left", "0"), NOW, "no chase left"), (("--left", "2"), NOW + dt.timedelta(days=2), "hours old"),
                       (("--left", "2", "--from", "2026-12-26", "--to", "2026-12-28"), NOW, "no three mornings")):
    out, err = said(j, *args, now=now)
    assert not out and why in err, (out, err)
closed = radar({"Alta": {5: 1, 6: 1, 7: 1}}, {n: ["2027-01-15T00:00Z"] for n in ("European", "European AI", "American")})
out, err = said(closed, "--left", "2", now=dt.datetime(2027, 1, 15, 9))
assert not out and "on open dates" in err, (out, err)

# a bigger storm on closed dates hides neither the open one nor the other place
j = radar({"Alta": {4: .4, 5: .4, 6: .4, 8: 2, 9: 2, 10: 2}, "Jackson": {8: 2, 9: 2, 10: 2}}, {n: ["2027-01-13T00:00Z"] for n in ("European", "European AI", "American")})
out, err = said(j, "--left", "2", now=dt.datetime(2027, 1, 13, 9))
assert "at Alta on the Jan 17 to 19 reports" in out and not err, (out, err)

# 3 to 9 days off, no nearer and no farther, and the answer stops at 30
for days, want in (((2, 3, 4), 3), ((9, 10, 11), 9), ((10, 11, 12), 9)):
    j = radar({"Alta": dict(zip(days, (3, 1, 1)))})
    e, d = h.best(h.mornings(j, KEY, run, "Alta"), run, None, None)
    assert (d - run.date()).days == want, (days, d)
out, _ = said(radar({"Alta": {7: 1, 8: 1, 9: 1}}), "--left", "2")
assert 'about 30" (as high as this count goes) at Alta' in out, out
out, _ = said(radar({"Alta": {5: 2, 6: 2, 7: 2}, "Jackson": {7: 2, 8: 2, 9: 2}}), "--left", "2")      # both past it: still the bigger one
assert "at Alta on the Dec 30 to Jan 1 reports" in out, out

# only a run that both have
both = {"European": ["2026-12-25T12:00Z", "2026-12-25T00:00Z"], "American": ["2026-12-26T00:00Z", "2026-12-25T00:00Z"]}
assert h.pair(radar({}, both), NOW)[0] == "2026-12-25T00:00Z"
out, err = said(radar({}, {"European": ["2026-12-25T12:00Z"], "American": ["2026-12-25T00:00Z"]}), "--left", "2")
assert not out and "no run that both" in err

# the table: its own rows on their dates, higher with fewer chases left, falling as the winter goes, and past its ends the end rows
assert h.bar(dt.date(2027, 1, 14), 2) == (22.1, 3.8) and h.bar(dt.date(2026, 12, 26), 3) == (21.0, 5.1) and h.bar(dt.date(2027, 4, 5), 1) == (14.9, .4)
days = [dt.date(2026, 12, 27) + n * h.DAY for n in range(100)]
for left in (1, 2, 3):
    row = [h.bar(d, left)[0] for d in days]
    assert row[0] > row[50] > row[75] > row[-1] and all(h.bar(d, 1)[0] >= h.bar(d, 2)[0] >= h.bar(d, 3)[0] for d in days)

# the open dates are the study's
import chase_bar as c  # noqa: E402
assert h.OPEN == c.OPEN_NOW and tuple(md for md, *_ in h.TABLE) == (*c.SHOW, c.LAST)
assert h.is_open(dt.date(2027, 1, 17)) and not h.is_open(dt.date(2027, 1, 18)) and h.is_open(dt.date(2026, 12, 31)) and not h.is_open(dt.date(2027, 2, 14))

# chases left
assert h.chases_left(SEASON.format(0, 0)) == 2 and h.chases_left(SEASON.format(1, 0)) == 1 and h.chases_left(SEASON.format(1, 2)) == 0
assert h.chases_left(SEASON.format(0, 2)) == 1 and h.chases_left(SEASON.format("**1** (Jan 1–3)", 0)) == 1
try:
    h.chases_left("## Chases used\nnone yet\n")
    raise AssertionError("a season note with no table should be refused")
except ValueError:
    pass

print("test_hold_out.py: all tests passed")
