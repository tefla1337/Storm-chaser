#!/usr/bin/env python3
"""Checks for research/fall_reading.py (research/PLAN.md §18) on invented saves and gauges. No network, no real value.
Run from anywhere: python3 pipeline/test_fall_reading.py   (exits 1 on the first failure)"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import fall_reading as fr  # noqa: E402

FIRST, LAST = dt.date(2026, 10, 30), dt.date(2026, 11, 12)     # over the clock change and the operational date
DAY = dt.timedelta(1)
GAUGES = list(fr.PAIRS)
POINT = {"Copper Mountain": (39.48, -106.165), "Grizzly Peak": (39.63, -105.876), "Loveland Basin": (39.68, -105.91),
         "Berthoud Summit": (39.798, -105.777)}
STORMS = {dt.date(2026, 10, 31): 0.5, dt.date(2026, 11, 1): 0.4, dt.date(2026, 11, 5): 0.6, dt.date(2026, 11, 9): 0.5}


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def same(factor):
    return lambda g, d, label: factor * STORMS.get(d, 0)


def gauge_file(path, water=lambda g, d: STORMS.get(d, 0), edit=None):
    """PREC readings that rise by `water` each day; `edit` changes {(gauge, date): reading} before it is written."""
    acc = {}
    for g in GAUGES:
        acc[g, FIRST - DAY] = 5.0
        for i in range((LAST - FIRST).days + 1):
            d = FIRST + i * DAY
            acc[g, d] = round(acc[g, d - DAY] + water(g, d), 2)
    if edit:
        edit(acc)
    st = fr.stations()
    with path.open("w", newline="") as f:
        csv.writer(f).writerows([("triplet", "date", "prec", "fetched_utc")] + [
            (st[g]["triplet"], d, "" if v is None else v, "2026-12-23") for (g, d), v in acc.items()])


def save_files(folder, rrfs, hrrr, skip=()):
    """A runs-<season> checkout: the 18z of D-1 (leads 14, 38) and the 06z of D (leads 2, 26). RRFS members are the wanted
    amount times 0.5, 1 and 1.5, so only their mean is right; 0.3" falls before the window, so a run total read as a day shows."""
    (folder / "rrfs").mkdir(parents=True)
    rows, log = [], []
    for i in range((LAST - FIRST).days + 1):
        d = FIRST + i * DAY
        for label, run, a, b in ((fr.NIGHT, f"{d - DAY:%Y%m%d}18", 14, 38), (fr.MORNING, f"{d:%Y%m%d}06", 2, 26)):
            log.append((run, "*", "A", "members", "n=2 listed besides the control: m001 m002"))
            for g, point in fr.PAIRS.items():
                for part, model, members in (("A", rrfs, {"control": 0.5, "m001": 1, "m002": 1.5}), ("H", hrrr, {"hrrr": 1})):
                    if (part, g, d, label) in skip:
                        continue
                    for m, k in members.items():
                        for lead, v in ((a, 0.3), (b, 0.3 + k * model(g, d, label))):
                            rows.append((run, point, part, m, "apcp", lead, f"{v:.4f}", *POINT[g], 1.0))
    with (folder / "rrfs" / "20261001.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("run_utc", "site", "part", "member", "var", "lead_h", "value_in", "point_lat", "point_lon",
                                  "point_km")] + rows)
    with (folder / "rrfs" / "20261001-log.csv").open("w", newline="") as f:
        csv.writer(f).writerows([("run_utc", "site", "part", "status", "detail")] + log)


def fall(rrfs, hrrr, skip=(), amounts=True, **gauges):
    """{label: (kept, left)} of an invented fall, by the script's own steps."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        gauge_file(t / "g.csv", **gauges)
        save_files(t / "save", rrfs, hrrr, skip)
        acc, fetched = fr.load_gauges(t / "g.csv")
        check(fetched == ["2026-12-23"], "the fetch date is read back")
        fc = fr.forecasts(t / "save", FIRST, LAST, amounts)
        return {label: fr.pair_up(acc, fc, label, FIRST, LAST) for label in (fr.NIGHT, fr.MORNING)}


def label(by, model):
    return fr.lean(by[fr.NIGHT][0], model)[0]


# ---------------------------------------------------------------- the four §18 names, and a dry model
wet = fall(same(1.5), same(1))
kept, left = wet[fr.NIGHT]
check(len(kept) == 4 * 14 and not left and len(wet[fr.MORNING][0]) == 4 * 13, "14 night-before days a pair, morning-of one fewer")
check(kept["Copper Mountain", dt.date(2026, 10, 31)] == (50, 75, 50), "a day is its gauge, the RRFS mean of all members, HRRR")
check(label(wet, "RRFS") == "ran wet" and label(wet, "HRRR") == "neither shown", "a planted wet model is labelled, the other is not")
check(abs(fr.lean(kept, "RRFS")[1] - 1.5) < 1e-9, "the ratio is water over water, all days and pairs")
swapped = fall(same(1), same(1.5))
check([label(swapped, m) for m in fr.MODELS] == ["neither shown", "ran wet"], "swapping the models swaps the labels")
dry = fall(same(0.5), same(1))
check([label(dry, m) for m in fr.MODELS] == ["ran dry", "neither shown"], "a planted dry model is labelled")

BLOWUP = dt.date(2026, 11, 5)
one = fall(lambda g, d, _: STORMS.get(d, 0) * (3 if d == BLOWUP else 1), lambda g, d, _: 0 if d == BLOWUP else STORMS.get(d, 0))
name, ratio, gone, rest = fr.lean(one[fr.NIGHT][0], "RRFS")
check(ratio > 1.33 and name == "neither shown" and gone == [BLOWUP] and rest == 1, "wet through a single storm is not ran wet")
name, ratio, gone, rest = fr.lean(one[fr.NIGHT][0], "HRRR")
check(ratio < 0.75 and name == "neither shown" and gone == [BLOWUP], "dry through a single storm is not ran dry")

miss = {("H", "Copper Mountain", BLOWUP, fr.NIGHT)}
kept, left = fall(same(1), same(1), miss)[fr.NIGHT]
check(list(left) == [("Copper Mountain", BLOWUP)] and "HRRR" in left["Copper Mountain", BLOWUP][0],
      "a missing HRRR day drops for both models, at that pair only")
check(all((g, BLOWUP) in kept for g in GAUGES[1:]), "the other three pairs keep the day")
kept, left = fall(same(1), same(1), {("A", "Copper Mountain", BLOWUP, fr.NIGHT)})[fr.NIGHT]
check(list(left) == [("Copper Mountain", BLOWUP)], "a missing RRFS day drops for both models")

# ---------------------------------------------------------------- the lines, ties, storms
D = [dt.date(2026, 11, n) for n in range(1, 20)]


def days(*rows):
    return {("Copper Mountain", d): fr.Row(*r) for d, r in rows}


check(fr.lean(days((D[0], (100, 133, 75)), (D[4], (100, 133, 75))), "RRFS")[0] == "ran wet", "1.33 exactly is wet")
check(fr.lean(days((D[0], (100, 133, 75)), (D[4], (100, 133, 75))), "HRRR")[0] == "ran dry", "0.75 exactly is dry")
check(fr.lean(days((D[0], (100, 132, 76)), (D[4], (100, 133, 75))), "RRFS")[0] == "neither shown", "just under 1.33 is not")
check(fr.lean(days((D[0], (100, 132, 76)), (D[4], (100, 133, 75))), "HRRR")[0] == "neither shown", "just over 0.75 is not")
tie = days((D[0], (100, 160, 40)), (D[4], (10, 70, 0)), (D[8], (200, 260, 140)))
check([fr.lean(tie, m)[2] for m in fr.MODELS] == [[D[0]], [D[0]]], "in a tie the earlier storm goes, wet and dry")
check(fr.lean(days((D[0], (0, 50, 0)),), "RRFS") == ("neither shown", None, None, None), "no gauge water, no ratio, no label")
check(fr.lean(days((D[0], (50, 100, 50)),), "RRFS")[0] == "neither shown", "one storm in all: nothing left to hold up, no label")
check(fr.storms(days((D[0], (10, 0, 0)), (D[1], (0, 10, 0)), (D[2], (9, 9, 9)), (D[3], (0, 0, 10)))) == [D[:2], [D[3]]],
      'a gauge or either model at 0.1" marks a date; 0.09" does not')
two = {("Copper Mountain", D[0]): fr.Row(10, 10, 60), ("Grizzly Peak", D[1]): fr.Row(10, 60, 10)}
check(fr.storms(two) == [D[:2]], "one set of storms, over all pairs and both models")

# A left-out day does not mark its date: Copper's lone model water on Nov 3 joins two storms only while the day counts
BRIDGE = {dt.date(2026, 11, n): 0.5 for n in (2, 4)}


def bridge(g, d, _):
    return BRIDGE.get(d, 0) + (0.3 if g == "Copper Mountain" and d == dt.date(2026, 11, 3) else 0)


for skip, n in (((), 1), ({("H", "Copper Mountain", dt.date(2026, 11, 3), fr.NIGHT)}, 2)):
    k = fall(bridge, bridge, skip, water=lambda g, d: BRIDGE.get(d, 0))[fr.NIGHT][0]
    check(len(fr.storms(k)) == n, f"left out {len(skip)} day: {n} storm(s)")

# ---------------------------------------------------------------- gauge readings: raw drops, gaps, rounding
X = dt.date(2026, 11, 7)


def shift(g, size):
    """The gauge falls by `size` on X and stays there."""
    def edit(acc):
        for (x, d), v in acc.items():
            if x == g and d >= X:
                acc[x, d] = round(v - size, 2)
    return edit


kept, left = fall(same(1), same(1), edit=shift("Grizzly Peak", 0.2))[fr.NIGHT]
check(list(left) == [("Grizzly Peak", X)] and "fell" in left["Grizzly Peak", X][0], 'a raw drop over 0.10" is left out, at that pair only')
kept, left = fall(same(1), same(1), edit=shift("Grizzly Peak", 0.1))[fr.NIGHT]
check(not left and kept["Grizzly Peak", X].gauge == 0, 'a drop of 0.10" is 0')
for low in (n / 10 for n in range(1, 400)):   # 5.2 - 5.3 is not -0.1 in floating point
    acc = {X - DAY: round(low + 0.1, 1), X: low}
    if fr.gauge_day(acc, fr.bs.snotel_water(acc), X) != (0, None):
        check(False, f"a 0.10 drop to {low} is 0")
    acc = {X - DAY: low, X: round(low + 0.1, 1)}
    if fr.gauge_day(acc, fr.bs.snotel_water(acc), X)[0] < fr.WET:
        check(False, f"0.1 of water on {low} is a wet day")
check(True, "0.1 steps are 0.10 whatever the gauge total")
kept, left = fall(same(1), same(1), edit=lambda acc: acc.update({("Loveland Basin", X): None}))[fr.NIGHT]
check(sorted(left) == [("Loveland Basin", X), ("Loveland Basin", X + DAY)], "one missing reading loses the two days it ends and starts")
check([fr.hundredths(x) for x in (0.0949, 0.0951, 0.2951, 5.3 - 5.2)] == [9, 10, 30, 10], 'water is rounded to 0.01" before a line')

# ---------------------------------------------------------------- the two runs
two = fall(lambda g, d, lab: STORMS.get(d, 0) * (2 if lab == fr.NIGHT else 1), same(1))
check(two[fr.NIGHT][0]["Copper Mountain", BLOWUP].rrfs == 120 and two[fr.MORNING][0]["Copper Mountain", BLOWUP].rrfs == 60,
      "night-before is the 18z before, f14 to f38; morning-of the 06z, f02 to f26")
kept, left = fall(same(1), same(1), {("A", "Copper Mountain", BLOWUP, fr.MORNING)})[fr.NIGHT]
check(not left, "a missing morning-of run leaves the night-before day in")

# ---------------------------------------------------------------- the steps
page = "\n".join(fr.reading_page(wet))
check("RRFS: ran wet. 1.500 times the gauges" in page and "days to 2026-11-03" in page and "days from 2026-11-04" in page,
      "the reading prints label, ratio and the split at Nov 4")


def step(*args):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            fr.main([str(a) for a in args])
    except SystemExit as e:
        return out.getvalue(), e.code
    return out.getvalue(), 0


with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    gauge_file(t / "g.csv")
    save_files(t / "save", same(1.77), same(0.31))
    dates = ("--first", FIRST, "--last", LAST)
    out, code = step("read", t / "save", t / "g.csv", *dates)
    check(code not in (0, None) and "refused" in str(code) and not out, "the reading refuses without its flag, and prints nothing")
    out, code = step("read", t / "none", t / "none.csv")
    check("refused" in str(code), "it refuses before it opens a file")
    out, code = step("read", t / "save", t / "g.csv", "--reviewed", *dates)
    check(code == 0 and "RRFS: ran wet" in out and "HRRR: ran dry" in out, "with the flag it reads")
    counts, code = step("counts", t / "save", t / "g.csv", *dates)
    check(code == 0 and "14 dates" in counts and "4, in 3 runs of gauge-wet days" in counts, "counts: dates, wet dates, runs of wet days")
    save_files(t / "other", same(0), same(9))
    check(step("counts", t / "other", t / "g.csv", *dates)[0] == counts, "the counts page is the same whatever the forecasts say")
    check("storms" not in counts and "storms (a gauge or either model at 0.1\"+): 3" in
          step("counts", t / "save", t / "g.csv", "--model-storms", *dates)[0], "the storm count that needs forecasts is asked for by name")
    check("exists" in str(step("fetch", t / "g.csv")[1]), "the gauges are fetched once: a stored file is not replaced")
    whys = fall(same(1), same(1), amounts=False)[fr.NIGHT][0].values()
    check(all(r.rrfs is None and r.hrrr is None for r in whys), "the counts step holds no forecast amount")

# ---------------------------------------------------------------- the winter check's own dates, over New Year (TODO.md, Jan 2)
FIRST, LAST = dt.date(2026, 12, 12), dt.date(2027, 1, 1)
STORMS = {dt.date(2026, 12, 14): 0.5, dt.date(2026, 12, 23): 0.6, dt.date(2026, 12, 31): 0.4, dt.date(2027, 1, 1): 0.5}
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    gauge_file(t / "g.csv")
    save_files(t / "save", same(1.5), same(1))
    dates = ("--first", FIRST, "--last", LAST)
    counts, code = step("counts", t / "save", t / "g.csv", *dates)
    check(code == 0 and "night-before: 21 dates, 2026-12-12 to 2027-01-01" in counts and "morning-of: 20 dates" in counts and "left out:" not in counts
          and "4, in 3 runs of gauge-wet days" in counts, "winter dates: 21 days, none lost at New Year, Dec 31 and Jan 1 one run")
    out, code = step("read", t / "save", t / "g.csv", "--reviewed", *dates)
    check(code == 0 and "RRFS: ran wet. 1.500" in out and "HRRR: neither shown" in out and "days to" not in out and "| 2027-01-01 |" in out,
          "the winter reading runs, labels the planted wet model, and has no operational split")
    late = ("--first", FIRST, "--last", LAST + dt.timedelta(1))      # one day past what was fetched and saved
    lost = step("counts", t / "save", t / "g.csv", *late)[0].count("  left out: ")
    out, code = step("read", t / "save", t / "g.csv", "--reviewed", *late)
    check(lost > 0 and "refused" in str(code) and f"--left-out {lost}" in str(code) and not out, "a day not in yet stops the one reading, and nothing is printed")
    check("refused" in str(step("read", t / "save", t / "g.csv", "--reviewed", "--left-out", lost + 1, *late)[1]), "a wrong number of lost days stops it too")
    out, code = step("read", t / "save", t / "g.csv", "--reviewed", "--left-out", lost, *late)
    check(code == 0 and "RRFS: ran wet. 1.500" in out, "with the right number it reads")
one = fall(same(1.5), same(1.5), water=lambda g, d: 0.3)[fr.NIGHT][0]
gap = {k: v._replace(rrfs=round(v.gauge * 1.5)) for k, v in one.items()}
check(len(fr.storms(gap)) == 1 and fr.lean(gap, "RRFS")[0] == "neither shown", "wet every day is one storm: 1.5 times wet earns no label")
print("all fall_reading checks passed")
