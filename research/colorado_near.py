#!/usr/bin/env python3
"""Does our snow number miss in a steady way in Colorado, the next morning and two to four mornings out? Stretches A and B of research/PLAN.md section 76. Tests and words: colorado_misses.py.

Usage:
    colorado_near.py counts DATA REPORTS                       forecasts and blocks by resort, stretch, winter and slice: whether a report exists, never an amount
    colorado_near.py tries  DATA REPORTS [A|B]                 what the tests can see, on invented reports: whether a report exists, never an amount
    colorado_near.py read   DATA REPORTS OUT.md --reviewed     the one read; every slice also in OUT.csv. No date and no single report leaves

DATA is a research-data checkout (blend/asnow, blend/asnow1h/12z, hrrr, storm-ski, colorado-chart). REPORTS is the private report file, read where it is.

The clock. A report is the 24 hours to 5 am Mountain: 12Z to 12Z in standard time, 11Z to 11Z in daylight time.
    A, the 12z run of the day before: its hours 1 to 24. In daylight time its hours 1 to 23, so the first of the report's 24 hours is missing: it was over before the run began.
    B, the 06z run: four six-hour periods to 12Z. Past hour 36 there is nothing finer, so in daylight time the 24 hours end an hour late (6 am).
A missing hour, period or run gives no number: nothing is filled in, and no other run stands in. Where the start is an average, both have to be there.
"""
import csv
import datetime as dt
import gzip
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pipeline")]
import colorado_far as far  # noqa: E402
import colorado_misses as cm  # noqa: E402
import formula_fit as ff  # noqa: E402
import hrrr_archive_fetch as hf  # noqa: E402
import hrrr_score as hs  # noqa: E402
import replay as rp  # noqa: E402

AT = {"STORM": "R-STEAMBOAT", "CABTP": "R-WINTERPARK", "CO070": "R-COPPER", "SCEC2": "R-ABASIN", "SMASS": "R-SNOWMASS", "HIGH": "R-HIGHLANDS"}
AVERAGED = ("STORM", "SCEC2", "CO070")                                            # three_way.py starts these from an average, the rest from NBM alone
FIVE = {c: "SMASS" if c == "HIGH" else c for c in cm.PLACES}                      # B and the American have no point at Highlands: Snowmass's number
CLOCK, LEADS = "05:00", (2, 3, 4)
TEST, BEFORE = (2022, 2023, 2024, 2025), (2020, 2021)                             # winters by the year they start
TITLE = {"A": "The next morning", "B": "Two to four mornings out"}
NUMBER = {"A": "The number: the average of NBM and HRRR at Steamboat, A-Basin and Copper, NBM alone at the others; each the 12z run of the day before, at the resort. In daylight time the run holds 23 of the 24 hours, so March and April read a little low by themselves.",
          "B": "The number: NBM's 06z run, a morning at a time, at the points it was saved at (Winter Park, Copper and A-Basin 6 to 8 km off the resort). Highlands is read against Snowmass's number, so they are not two confirmations. A forecast counts once for each run that reaches a morning, so up to three times."}
DAYS = {"A": None, "B": {f"{k} mornings out": (k,) for k in LEADS}}
SIZES = {'2"': (1.5, 2.5), '3 to 5"': (2.5, 5.5), '6"+': (5.5, np.inf)}           # as the number is said, in whole inches


# ---------- the numbers: {(place, issue date, report morning): inches} ----------
def hourly(data, first=(11, 2), last=(5, 1)):
    """(NBM, HRRR) for the next morning, each its 12z run of the day before at the resort's own point."""
    store, nbm, hrrr = hs.same_load(data, set(AT.values())) or {"vals": {}, "named": {}}, {}, {}
    totals = hs.load_totals(data, "hrrr", [hs.season_name(y) for y in cm.SIX], {})
    for y in cm.SIX:
        for k in range((dt.date(y + 1, *last) - dt.date(y, *first)).days + 1):
            m = dt.date(y, *first) + k * cm.D1
            end = rp.report_end_utc(CLOCK, m)
            run, a, b = hf.forecast_window(end, "first24")
            for c, point in AT.items():
                n, h = hs.same_value(store, point, end, "W1")[0], hf.window_total(totals, f"{run:%Y%m%d%H}", hs.pkey(point, (0, 0)), "asnow", a, b)
                if n is not None:
                    nbm[c, m - cm.D1, m] = n
                if h is not None:
                    hrrr[c, m - cm.D1, m] = h / ff.MM
    return nbm, hrrr


def start(nbm, hrrr):
    """What a call starts from: the plain average of the two where both are there, NBM alone at the others."""
    return {k: (v + hrrr[k]) / 2 if k[0] in AVERAGED else v for k, v in nbm.items() if k[0] not in AVERAGED or k in hrrr}


def ahead(asnow):
    """NBM's 06z run, report mornings 2 to 4 after its date. asnow: formula_fit.load_asnow's."""
    out = {}
    for d, run in asnow.items():
        if run["cycles"] == {ff.N_CYCLE}:
            for k in LEADS:
                m = d + k * cm.D1
                end = ff.nearest_end(ff.hours_between(ff.run_dt(d, int(ff.N_CYCLE)), rp.report_end_utc(CLOCK, m)), 0)
                for c, point in FIVE.items():
                    v = [run["vals"].get((point, end - 24 + 6 * i, end - 18 + 6 * i)) for i in range(4)]
                    if None not in v:
                        out[c, d, m] = sum(v) * ff.M_TO_IN
    return out


def american(data):
    """The American ensemble's average, water times Utah's ratio at the level of Utah's own chart (colorado-chart/, 00z), mornings 2 to 4 after its date."""
    out = {}
    for y in cm.SIX:
        with gzip.open(data / f"colorado-chart/{y}-gefs.csv.gz", "rt") as h:
            for issue, place, m, what, *v in csv.reader(h):
                if what == "snow" and int(m) in LEADS and "" not in v:
                    d = dt.date.fromisoformat(issue)
                    for c in (c for c, p in FIVE.items() if p == place):
                        out[c, d, d + int(m) * cm.D1] = float(np.mean(np.array(v, float))) * cm.LEVEL[place, "gefs"]
    return out


def load(data, have):
    """[Stretch A, Stretch B]. Another forecast is sorted by the weather of the run the number itself would have had."""
    sky, (nbm, hrrr), us = cm.weather(data), hourly(data), american(data)
    late = ahead(ff.load_asnow(data, [hs.season_name(y) for y in cm.SIX]))
    in_ = lambda numbers, ys=cm.SIX: cm.rows({k: v for k, v in numbers.items() if cm.winter(k[2]) in ys}, have, sky)  # noqa: E731
    day2 = {(c, d + cm.D1, m): v for (c, d, m), v in us.items() if (m - d).days == 2}      # its files start at morning 2: for the next morning, the run of the day before
    twice = lambda rs, now: (rs, rs, now)  # noqa: E731
    a, b = in_(start(nbm, hrrr), TEST), in_(late, TEST)
    return [cm.Stretch("A", TITLE["A"], NUMBER["A"], a, a, 0, SIZES, None, (6,), {"NBM alone": twice(in_(nbm, TEST), False), "HRRR alone, 6 winters": twice(in_(hrrr), True), "The American ensemble, a day older, 6 winters": twice(in_(day2), True)}),
            cm.Stretch("B", TITLE["B"], NUMBER["B"], b, b, 0, SIZES, DAYS["B"], (6,), {"NBM in the two winters before": twice(in_(late, BEFORE), False), "The American ensemble, 6 winters": twice(in_(us), True)})]


def read(data, have, out, shifts=cm.SHIFTS, draws=cm.DRAWS):
    old = far.old_rows(data, far.gauged(data), LEADS)
    back = far.older(old, cm.redraws(old, draws))
    parts = [cm.section(st._replace(extra=far.checked(back)), shifts, draws) for st in load(data, have)]
    cm.write(out, "Does our snow number miss in a steady way in Colorado? The next morning, and two to four mornings out", "colorado_near.py", [*parts, (far.beside(back, "2 to 4"), [])])


def main(a):
    if len(a) >= 3 and a[0] in ("counts", "tries") and set(a[3:]) <= set(TITLE):
        got = [st for st in load(pathlib.Path(a[1]), cm.exists(cm.reports(a[2]))) if st.name in a[3:] or not a[3:]]
        with ProcessPoolExecutor(4) as ex:
            for st in got:
                print("\n".join(cm.counts(st) if a[0] == "counts" else cm.tries(ex, st)) + "\n", flush=True)
        return None
    if a[:1] == ["read"]:
        if len(a) != 5 or a[4] != "--reviewed":
            sys.exit("read sets reports beside forecasts: only after the rules and the code are reviewed, with --reviewed")
        return read(pathlib.Path(a[1]), cm.reports(a[2]), pathlib.Path(a[3]))
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
