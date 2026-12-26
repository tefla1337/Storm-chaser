#!/usr/bin/env python3
"""The "hold out for" sentence for a Utah or Jackson trip at WATCH or higher (Aybars, Dec 25 2026: DECISIONS.md).

  python3 pipeline/hold_out.py 2027-01-01 [--left N]
The date is the first report morning of the trip's storm. Prints the finished sentence and its caveat, or nothing with the reason on stderr (exit 0 either
way; a wrong argument is exit 2).
  --left N   chases left, 0 to 3; left out, read from the newest live/season-*.md, "Chases used": the low ends of the Tier 1 and 2 budgets less what is
             used, each tier on its own

It gives what past winters held out for on that date and how many 20"+ trips usually remain, and on purpose no amount for the trip: the update already has
our own number, and a third one beside it would only conflict. It is a number to talk with, never a pass mark: it changes no GO, WATCH, SKIP or row in
live/forecasts.csv.

TABLE is from research/backtest.md, "When is a storm good enough to spend a chase on?", part 7 (`research/chase_bar.py bars`): what the best three report
mornings in a row had to be expected to bring, by first morning and chases left, and how many trips of 20" and up were still to come, on the open dates in
OPEN. Between two rows, a straight line. If the open dates in live/season-*.md change, run that command with the new ones first."""
import argparse
import datetime as dt
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OPEN = (((12, 26), (1, 19)), ((2, 3), (2, 11)), ((2, 22), (4, 12)))     # chase_bar.OPEN_NOW
TABLE = (((12, 27), (29.0, 23.9, 21.0), 5.1), ((1, 5), (28.1, 22.7, 19.5), 4.5), ((1, 14), (27.5, 22.1, 19.0), 3.8), ((2, 3), (26.7, 21.8, 18.6), 3.5),
         ((2, 22), (25.3, 20.3, 17.2), 3.0), ((3, 8), (22.9, 17.3, 14.1), 2.0), ((3, 22), (21.0, 16.5, 15.3), 1.3), ((4, 5), (14.9, 14.2, 14.2), .4), ((4, 10), (12.0, 12.0, 12.0), .1))
DAY = dt.timedelta(days=1)
WORDS = ("no", "one", "two", "three", "four", "five")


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
    return tuple(between(first.toordinal(), xs, ys) for ys in ([row[left - 1] for _, row, _ in TABLE], [n for _, _, n in TABLE]))


def is_open(first):
    """All three mornings on open dates, the first no later than the table's last row."""
    return first <= in_winter(first, TABLE[-1][0]) and any(in_winter(first, a) <= first and first + 2 * DAY <= in_winter(first, b) for a, b in OPEN)


def chases_left(text):
    """The low ends of the Tier 1 and Tier 2 budgets less what is used, from the season note's "Chases used" table."""
    rows = re.findall(r"^\|[\s*]*([12])\b[^|]*\|[^|\d]*(\d+)[^|]*\|[^|\d]*(\d+)[^|]*\|", text.partition("## Chases used")[2].partition("\n## ")[0], re.M)
    if sorted(t for t, _, _ in rows) != ["1", "2"]:
        raise ValueError('the season note\'s "Chases used" table has no plain Tier 1 and Tier 2 rows: give --left')
    return sum(max(int(budget) - int(used), 0) for _, budget, used in rows)


def sentence(first, left):
    mark, more = bar(first, left)
    n = round(more)
    still = f"about {WORDS[n]} trip{'s' * (n != 1)} of 20\"+ at Alta or Jackson usually still come{'s' * (n == 1)}" if more >= .75 else "fewer than one trip of 20\"+ at Alta or Jackson usually still comes"
    return (f"With {WORDS[left]} chase{'s' * (left != 1)} left on {first:%b} {first.day}, past winters say to hold out for about {round(mark)}\" in three mornings, and {still} on your open dates. On real forecasts, "
            + ("holding out with one chase left did no better than going at the first 20\"." if left == 1 else "holding out isn't shown to beat going at the first 20\"."))


def main(argv=None, note=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("first", type=dt.date.fromisoformat)
    ap.add_argument("--left", type=int, choices=range(4))
    a = ap.parse_args(argv)
    left = a.left if a.left is not None else chases_left(note or max((ROOT / "live").glob("season-*.md")).read_text())
    if left < 1 or not is_open(a.first):
        why = "no chase left" if left < 1 else f"the three mornings from {a.first:%b} {a.first.day} are not all on open dates"
        print(f'No "hold out for" sentence: {why}.', file=sys.stderr)
        return
    print(sentence(a.first, min(left, 3)))


if __name__ == "__main__":
    main()
