"""research/lift_holds.py: what counts as late, whose morning a stake reading is, and the words."""
import csv
import datetime as dt
import pathlib
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import lift_holds as lh  # noqa: E402


def put(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)


class Holds(unittest.TestCase):
    def test_days(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            put(t / "mineral.csv", [("date", "status", "open_mt", "shut_mt"), ("2019-01-05", "open", "11:00", ""), ("2019-01-06", "open", "11:01", ""), ("2019-01-07", "held", "", ""),
                                    ("2019-01-08", "open", "", ""), ("2019-01-09", "repair", "", ""), ("2019-01-10", "open", "13:30", ""), ("2021-01-05", "shut", "", "")])
            put(t / "alta.csv", [("date", "new_snow"), ("2019-01-04", "7"), ("2019-01-05", "0")])
            put(t / "cold_calm.csv", [("place", "ski_day", "lead", "wind_kt", "forecast_snow_in"), ("CLN", "2019-01-05", "2-3", "30", "4"), ("JHRV", "2019-01-06", "2-3", "9", "9"), ("CLN", "2019-01-06", "4-5", "9", "9")])
            put(t / "hrrr_snowbird.csv", [("day", "hour_mt", "mph", "dir", "from")] + [("2019-01-05", h, h, 0, "") for h in lh.HOURS] + [("2019-01-06", 9, 50, 0, "")])
            r = lh.load(t, t)
        self.assertEqual([(x["day"].day, x["late"], x["late1"]) for x in r], [(5, False, False), (6, True, False), (7, True, True), (10, True, True)])
        self.assertEqual((r[0]["snow"], r[0]["wind"], r[0]["fsnow"], r[0]["fwind"]), (7, 13, 4, 30))    # the stake's day named Jan 4 is the Jan 5 report
        self.assertEqual(r[1]["snow"], 0)
        self.assertTrue(np.isnan(r[1]["wind"]) and np.isnan(r[1]["fsnow"]))       # one hour is not a morning; another place or lead is not used

    def test_counts(self):
        late = np.array([1, 1, 0, 0], bool)
        self.assertEqual(lh.rates([1, 0, 1, 0], late), (.5, .5, .5))
        self.assertEqual(lh.pairs(np.array([3., 1, 1, 0]), late), .875)

    def test_words(self):
        self.assertEqual(lh.verdict(.7, .5, .5, 3, 2), "Worth saying as likely")
        self.assertEqual(lh.verdict(.7, .5, .4, 3, 2), "Worth saying as a maybe")
        self.assertEqual(lh.verdict(.7, .5, .4, 3, 1.2), "No use")

    def test_weeks(self):
        days = [dt.date(2019, 1, 7) + dt.timedelta(days=k) for k in range(14)]
        for i in lh.redraw(days, 5):
            self.assertTrue(all((i < 7).sum() % 7 == 0 for _ in (0,)) and len(i) == 14)


if __name__ == "__main__":
    unittest.main()
