"""research/lift_holds.py: what counts as late, whose morning a stake reading is, and the words."""
import csv
import datetime as dt
import json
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
            put(t / "alta.csv", [("date", "new_snow"), ("2019-01-04", "7"), ("2019-01-05", "0"), ("2019-01-20", "3")])
            (t / "snotel.json").write_text(json.dumps([{"stationTriplet": "766:UT:SNTL", "data": [{"stationElement": {"elementCode": "PREC"}, "values": [
                {"date": f"2019-01-0{k}", "value": v} for k, v in ((5, 1.0), (6, 1.0), (7, 1.5))]}]}]))
            put(t / "cold_calm.csv", [("place", "ski_day", "lead", "wind_kt", "forecast_snow_in"), ("CLN", "2019-01-05", "2-3", "30", "4"), ("JHRV", "2019-01-06", "2-3", "9", "9"), ("CLN", "2019-01-06", "4-5", "9", "9")])
            put(t / "hrrr_snowbird.csv", [("day", "hour_mt", "mph", "dir", "from")] + [("2019-01-05", h, h, 0, "") for h in lh.HOURS] + [("2019-01-06", 9, 50, 0, "")])
            r = lh.load(t, t)
        self.assertEqual([(x["day"].day, x["late"], x["late1"]) for x in r], [(5, False, False), (6, True, False), (7, True, True), (10, True, True)])
        self.assertEqual((r[0]["snow"], r[0]["wind"], r[0]["fsnow"], r[0]["fwind"]), (7, 13, 4, 30))    # the stake's day named Jan 4 is the Jan 5 report
        self.assertEqual((r[1]["snow"], r[2]["snow"]), (0, 0))                    # Jan 7: not at the stake, and the gauge didn't move over Jan 6
        self.assertTrue(np.isnan(r[3]["snow"]))                                  # Jan 10: no stake, no gauge
        self.assertTrue(np.isnan(r[1]["wind"]) and np.isnan(r[1]["fsnow"]))       # one hour is not a morning; another place or lead is not used

    def test_states(self):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "x_days.txt"
            p.write_text("# lifts: A, B\n190105 o c\n190106 DOO d w\n190114 _ o\n")
            names, days = lh.states(p)
        self.assertEqual((names, days[dt.date(2019, 1, 6)]), (["A", "B"], ["DOO", "DDD"]))
        self.assertTrue(lh.in_service(days, 0, dt.date(2019, 1, 13)))
        self.assertFalse(lh.in_service(days, 0, dt.date(2019, 1, 14)))       # 8 days after it last ran
        self.assertFalse(lh.in_service(days, 1, dt.date(2019, 1, 7)))

    def test_counts(self):
        late = np.array([1, 1, 0, 0], bool)
        self.assertEqual(lh.rates([1, 0, 1, 0], late), (.5, .5, .5))
        self.assertEqual(lh.pairs(np.array([3., 1, 1, 0]), late), .875)

    def test_words(self):
        self.assertEqual(lh.verdict(.7, .5, .5, 3, 2), "Worth saying as likely")
        self.assertEqual(lh.verdict(.7, .5, .4, 3, 2), "Worth saying as a maybe")
        self.assertEqual(lh.verdict(.7, .5, .4, 3, 1.2), "No use")

    def test_never_late_otherwise(self):
        self.assertEqual((lh.times(.5, .25), lh.times(.2, 0)), (2, np.inf))
        self.assertTrue(np.isnan(lh.times(0, 0)))
        self.assertEqual(lh.verdict(.3, .1, 1, np.inf, np.inf), "Worth saying as a maybe")

    def test_weeks(self):
        days = [dt.date(2019, 1, 7) + dt.timedelta(days=k) for k in range(14)]
        for i in lh.redraw(days, 5):
            self.assertTrue((i < 7).sum() % 7 == 0 and len(i) == 14)


if __name__ == "__main__":
    unittest.main()
