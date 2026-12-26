#!/usr/bin/env python3
"""The "hold out for" sentence for a Utah or Jackson trip at WATCH or higher (Aybars, Dec 25 2026: DECISIONS.md).

After fetching branch `site`:  git show origin/site:data/radar.json > /tmp/radar.json
  python3 pipeline/hold_out.py /tmp/radar.json [--place Alta|Jackson] [--from DATE --to DATE] [--left N]
Prints the finished sentence and its caveat, or nothing with the reason on stderr (exit 0 either way; a broken file is exit 1, a wrong argument 2).
  --place       where the trip would go; left out, the place expected to bring more
  --from, --to  the trip's first and last report mornings (at least three); left out, the best three starting 3 to 9 days off
  --left N      chases left, 0 to 3; left out, read from the newest live/season-*.md, "Chases used": the low ends of the Tier 1 and 2 budgets less what is used, each tier on its own

It is a number to talk with, never a pass mark, and not our forecast: it changes no GO, WATCH, SKIP or row in live/forecasts.csv.

WHERE THE NUMBERS COME FROM: research/backtest.md, "When is a storm good enough to spend a chase on?", part 7 (worked out by research/chase_bar.py)
- TABLE: what the best three report mornings in a row had to be expected to bring, by first morning and chases left, and how many trips of 20" and
  up were still to come, on the open dates in OPEN. Between two rows, a straight line. If the open dates in live/season-*.md change, run
  `chase_bar.py bars` with the new ones first; a first morning outside them prints nothing.
- The trip is measured the way the table was, not with the app's chart or our own number: each ensemble's average water at its model point over the
  three mornings, times FACTOR (stake inches per inch of that water, winters 2023-24 to 2025-26), the two averaged, then LINE, because a trip picked for
  its forecast usually brings a little less. FACTOR and LINE: `chase_bar.py live`. LINE was fitted three days ahead; fitted at
  each of 4 to 9 days, it gives an answer within about an inch and a half for calls up to 30".
  Above that it runs high: trips called 30" and up (37" on average) brought 28 to 30" on average in the six winters, so the answer stops at TOP.
- FACTOR is an average storm's, so a warm storm reads too high here. The update says so when our own number is lower.
- radar.json's water has been raised for the app (its "raised"), which is taken back out first. Only the European and the American, never the AI, and
  only a run that both have."""
import argparse
import datetime as dt
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE = {"Alta": "CLN", "Jackson": "JHRV"}
ENDS = {"Alta": 11, "Jackson": 8}                                       # the hour, UTC, a morning's 24 hours end in the study (the Bowl's own report ends later, about 11 am)
FACTOR = {"Alta": {"European": 34.9, "American": 25.2}, "Jackson": {"European": 19.5, "American": 18.2}}
LINE = (2.2, .84)
TOP = 30
AHEAD = (3, 9)                                                          # days from the run's date to the first morning
OLD = 36                                                                # hours after which a pair of runs is too old to talk from
OPEN = (((12, 26), (1, 19)), ((2, 3), (2, 11)), ((2, 22), (4, 12)))     # chase_bar.OPEN_NOW
TABLE = (((12, 27), (29.0, 23.9, 21.0), 5.1), ((1, 5), (28.1, 22.7, 19.5), 4.5), ((1, 14), (27.5, 22.1, 19.0), 3.8), ((2, 3), (26.7, 21.8, 18.6), 3.5),
         ((2, 22), (25.3, 20.3, 17.2), 3.0), ((3, 8), (22.9, 17.3, 14.1), 2.0), ((3, 22), (21.0, 16.5, 15.3), 1.3), ((4, 5), (14.9, 14.2, 14.2), .4), ((4, 10), (12.0, 12.0, 12.0), .1))
DAY = dt.timedelta(days=1)


class Nothing(Exception):
    """There is no sentence to print, and why."""


def in_winter(d, md):
    """The date `md` (month, day) in the winter that holds d."""
    first = d.year if d.month >= 7 else d.year - 1
    return dt.date(first + (md[0] < 7), *md)


def between(x, xs, ys):
    """y at x on straight lines through the points; the end values outside them."""
    if x <= xs[0]:
        return ys[0]
    for (a, ya), (b, yb) in zip(zip(xs, ys), zip(xs[1:], ys[1:])):
        if x <= b:
            return ya + (yb - ya) * (x - a) / (b - a)
    return ys[-1]


def bar(first, left):
    """(inches to hold out for, trips of 20"+ usually still to come) for a trip whose first report morning is `first`."""
    xs = [in_winter(first, md).toordinal() for md, _, _ in TABLE]
    return tuple(between(first.toordinal(), xs, ys) for ys in ([row[min(left, 3) - 1] for _, row, _ in TABLE], [n for _, _, n in TABLE]))


def is_open(first):
    return any(in_winter(first, a) <= first and first + 2 * DAY <= in_winter(first, b) for a, b in OPEN)


def chases_left(text):
    """The low ends of the Tier 1 and Tier 2 budgets less what is used, from the season note's "Chases used" table."""
    rows = re.findall(r"^\|[\s*]*([12])\b[^|]*\|[^|\d]*(\d+)[^|]*\|[^|\d]*(\d+)[^|]*\|", text.partition("## Chases used")[2].partition("\n## ")[0], re.M)
    if sorted(t for t, _, _ in rows) != ["1", "2"]:
        raise ValueError('the season note\'s "Chases used" table has no plain Tier 1 and Tier 2 rows: give --left')
    return sum(max(int(budget) - int(used), 0) for _, budget, used in rows)


def pair(j, now):
    """The newest run that both ensembles have."""
    both = sorted(set(j["runs"]["European"]) & set(j["runs"]["American"]))
    if not both:
        raise Nothing("no run that both ensembles have")
    run = dt.datetime.strptime(both[-1], "%Y-%m-%dT%H:%MZ")
    if now - run > dt.timedelta(hours=OLD):
        raise Nothing(f"the newest run both ensembles have, {run:%H}z {run:%-m/%-d}, is more than {OLD} hours old")
    return both[-1], run


def mornings(j, key, run, place):
    """{report morning: the two ensembles' average inches there}, every morning whose 24 hours are inside the run."""
    code, out = CODE[place], {}
    for i in range(1, 17):
        d = run.date() + i * DAY
        end = (dt.datetime(d.year, d.month, d.day, ENDS[place]) - run).total_seconds() / 3600
        got = []
        for name, factor in FACTOR[place].items():
            total = j["water"][name][key][code]
            hours = [6 * n for n in range(len(total))]
            if end >= 24 and end <= hours[-1]:
                got.append((between(end, hours, total) - between(end - 24, hours, total)) / 100 / j["raised"][code][name] * factor)
        if len(got) == 2:
            out[d] = sum(got) / 2
    return out


def best(fell, run, start, stop):
    """(expected inches, first morning) of the best three report mornings in a row, all on open dates, that the trip could have."""
    reach = [(sum(fell[d + n * DAY] for n in range(3)), d) for d in fell
           if AHEAD[0] <= (d - run.date()).days <= AHEAD[1] and all(d + n * DAY in fell for n in range(3)) and (not start or start <= d and d + 2 * DAY <= stop)]
    if not reach:
        raise Nothing(f"no three mornings in a row that start {AHEAD[0]} to {AHEAD[1]} days after the newest run, {run:%H}z {run:%-m/%-d}")
    if not (got := [g for g in reach if is_open(g[1])]):
        raise Nothing("no three mornings in a row on open dates")
    called, d = max(got, key=lambda g: (g[0], -g[1].toordinal()))
    return LINE[0] + LINE[1] * called, d


def number(n):
    return ("no", "one", "two", "three", "four", "five")[n]


def sentence(expected, first, place, left, run):
    mark, more = bar(first, left)
    top = expected >= TOP
    last = first + 2 * DAY
    days = f"{first:%b} {first.day} to {last.day if last.month == first.month else f'{last:%b} {last.day}'}"
    still = "fewer than one trip" if more < .75 else f"about {number(round(more))} trip{'s' * (round(more) != 1)}"
    return (f"With {number(left)} chase{'s' * (left != 1)} left, the number to hold out for at this point in the winter is about {round(mark)}\" in three mornings; "
            f"the European and American ensembles expect about {TOP if top else round(expected)}\"{' (as high as this count goes)' if top else ''} at {place} on the {days} reports ({run:%H}z {run:%-m/%-d}, trimmed because the biggest forecasts usually come in lower), "
            f"and a winter usually brings {still} of 20\"+ between Alta and Jackson from then on, on your open dates. On real forecasts, "
            + ("holding out with one chase left did no better than going at the first 20\"." if left == 1 else "holding out isn't shown to beat going at the first 20\"."))


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("radar", type=pathlib.Path)
    ap.add_argument("--place", choices=CODE)
    ap.add_argument("--from", dest="start", type=dt.date.fromisoformat)
    ap.add_argument("--to", dest="stop", type=dt.date.fromisoformat)
    ap.add_argument("--left", type=int, choices=range(4))
    a = ap.parse_args(argv)
    if bool(a.start) != bool(a.stop) or a.start and a.stop < a.start + 2 * DAY:
        ap.error("--from and --to go together and hold at least three mornings")
    j = json.loads(a.radar.read_text())
    try:
        left = a.left if a.left is not None else chases_left(max((ROOT / "live").glob("season-*.md")).read_text())
        if left < 1:
            raise Nothing("no chase left")
        key, run = pair(j, now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None))
        expected, first, place = max((*best(mornings(j, key, run, p), run, a.start, a.stop), p) for p in ([a.place] if a.place else CODE))
    except Nothing as why:
        print(f"No \"hold out for\" sentence: {why}.", file=sys.stderr)
        return
    print(sentence(expected, first, place, left, run))


if __name__ == "__main__":
    main()
