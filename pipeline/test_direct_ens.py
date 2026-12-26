#!/usr/bin/env python3
"""Tests for direct_ens.py and research/direct_snow.py: a grid's first rows out of the start of a message, the snow made from the fewest fields, and how totals and storms are cut. Invented data, no network."""
import datetime as dt
import pathlib
import struct
import sys
import unittest

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "research")]
import app_maps as am  # noqa: E402
import app_radar as ar  # noqa: E402
import direct_ens as de  # noqa: E402
import direct_snow as ds  # noqa: E402


def section(kind, body):
    return struct.pack(">IB", len(body) + 5, kind) + body


# the first six sections of ECMWF's 12z Dec 25 2026 700 mb temperature at hour 24, member 1
HEAD = bytes.fromhex("47524942ffff0002000000000004db5600000015010062000020000107ea0c190c00000004000000110200010001000b040b30303031000000480300000fd7a00000000006ffffffffffffffffffffffffffffff000005a0000002d1"
                     "00000000ffffffff055d4a800aba950030855d4a800ab6c4700003d0900003d09000000000250400000001000004ffa10000000100000018640000011170ffffffffffffff01330000001905000fd7a0002a436c5dbc80030000"
                     "09000e2000800000000606ff")


def ecmwf_message(values):
    """A whole-globe 0.25 degree field packed the way ECMWF posts it."""
    import pygrib
    data = section(7, bytes(8))
    g = pygrib.fromstring(HEAD[:8] + struct.pack(">Q", len(HEAD) + len(data) + 4) + HEAD[16:] + data + b"7777")
    g.values = values
    return g.tostring()


class Cut(unittest.TestCase):
    def test_the_header_says_the_first_rows(self):
        grid = bytearray(67)
        grid[1:5], grid[25:33] = struct.pack(">I", 1440 * 721), struct.pack(">II", 1440, 721)
        grid[41:45], grid[50:54], grid[62:66] = struct.pack(">i", 90_000_000), struct.pack(">i", -90_000_000), struct.pack(">I", 250_000)
        packing = struct.pack(">IH", 1440 * 721, 42) + bytes(14)
        head = b"GRIB" + bytes(12) + section(3, bytes(grid)) + section(5, packing) + section(7, b"abcdef")
        b = de.cut(head, 205, b"\xff")
        self.assertEqual(struct.unpack(">Q", b[8:16])[0], len(b))
        self.assertEqual(struct.unpack(">I", b[16 + 6:16 + 10])[0], 1440 * 205)
        self.assertEqual(struct.unpack(">I", b[16 + 34:16 + 38])[0], 205)
        self.assertEqual(struct.unpack(">i", b[16 + 55:16 + 59])[0], 39_000_000)
        self.assertEqual(struct.unpack(">I", b[88 + 5:88 + 9])[0], 1440 * 205)
        self.assertTrue(b.endswith(b"\xff7777") and b"abcdef\xff" in b)
        other = bytearray(head)
        other[16 + 30:16 + 34] = struct.pack(">I", 720)
        with self.assertRaises(ValueError):
            de.cut(bytes(other), 205, b"\0")
        other = head.replace(struct.pack(">IH", 1440 * 721, 42), struct.pack(">IH", 1440 * 721, 3))
        with self.assertRaises(ValueError):
            de.cut(other, 205, b"\0")

    def test_part_of_a_message_gives_the_rows_or_says_it_cant(self):
        lat = np.linspace(90, -90, 721)[:, None]
        v = 280 + 10 * np.cos(np.radians(lat)) + np.random.default_rng(1).normal(0, 1, (721, 1440))
        b = ecmwf_message(v)
        got = de.decode(b[:int(len(b) * de.CUT)])
        self.assertEqual(got.shape, (de.ROWS, 1440))
        self.assertLess(np.abs(got - v[:de.ROWS]).max(), .04)            # a sixteenth of a degree is its step
        self.assertIsNone(de.decode(b[:len(b) // 5]))

    def test_the_cell_nearest_a_point(self):
        self.assertEqual(de.cell({"lat": 40.577, "lon": -111.638}), (198, 273))        # 40.5 N, 111.75 W: the cell Open-Meteo gives for Alta
        self.assertEqual(de.cell({"lat": 90, "lon": 180}), (0, 0))
        self.assertGreater(de.ROWS, max(de.cell(p)[0] for p in de.POINTS.values()))


def fields(members=3, hours=(0, 6, 12), cold=0., wind=10., rain=2.54):
    """A plain atmosphere: 6.5 C a km, `rain` mm each 6 h."""
    height = {700: 3000., 600: 4200., 500: 5600., 400: 7200.}
    got = {}
    for h in hours:
        for m in range(members):
            got["tp", None, m, h] = dict.fromkeys(de.POINTS, rain * h / 6 * (m + 1))
            got["t", "700", m, h] = dict.fromkeys(de.POINTS, 263. - (cold if m else 0))
        for p, z in height.items():
            got["t", str(p), 0, h] = dict.fromkeys(de.POINTS, 263. - .0065 * (z - 3000))
            got["gh", str(p), 0, h], got["u", str(p), 0, h], got["v", str(p), 0, h] = (dict.fromkeys(de.POINTS, x) for x in (z, wind * .6, wind * .8))
    return got


class Snow(unittest.TestCase):
    def test_the_same_as_the_chart_where_members_share_the_control_s_air(self):
        hours = list(range(0, 97, 6))
        mine = de.snow(fields(51, hours), hours, "CLN", "ecmwf")
        time = [f"{dt.datetime(2026, 12, 26) + dt.timedelta(hours=h):%Y-%m-%dT%H:%M}" for h in range(ar.END + 1)]
        flat = lambda x: np.full((51, ar.END + 1), float(x))  # noqa: E731
        got = {"time": time, "precipitation": np.repeat(np.arange(1, 52)[:, None] * 2.54 / 6, ar.END + 1, 1)}
        for p, z in {700: 3000., 600: 4200., 500: 5600., 400: 7200.}.items():
            got |= {f"temperature_{p}hPa": flat(263 - 273.15 - .0065 * (z - 3000)), f"wind_speed_{p}hPa": flat(10), f"geopotential_height_{p}hPa": flat(z)}
        chart, _ = ar.snow(got, dt.datetime(2026, 12, 26), "CLN", "European")
        np.testing.assert_allclose(mine["raised"], chart[:, :96].reshape(51, 16, 6).sum(2), rtol=1e-6)      # through hour 84, where the bend hands over to the trim

    def test_a_member_s_own_temperature_counts(self):
        v = de.snow(fields(cold=2), [0, 6, 12], "CLN", "ecmwf")
        ratio = v["utah"] / v["water"]
        self.assertAlmostEqual(ratio[1, 0] - ratio[0, 0], 2 * (.63243080 - .00990011), 5)
        self.assertAlmostEqual(v["crest"][0, 0] - v["crest"][1, 0], 2, 6)

    def test_water_is_what_fell_between_the_hours_read(self):
        v = de.snow(fields(hours=(24, 30)), [24, 30], "SMASS", "ecmwf")
        np.testing.assert_allclose(v["water"][:, 0], [.1, .2, .3])
        self.assertNotIn("raised", v)                                                                          # no water factor for Colorado
        got = fields()
        for m in range(3):
            del got["tp", None, m, 0]                                                                          # hour 0 has no water file
        np.testing.assert_allclose(de.snow(got, [0, 6, 12], "CLN", "ecmwf")["water"][0], [.1, .1])
        del got["tp", None, 1, 6]
        with self.assertRaises(KeyError):                                                                      # a missing later one is never read as dry
            de.snow(got, [0, 6, 12], "CLN", "ecmwf")

    def test_american_from_two_levels(self):
        got = {k: v for k, v in fields().items() if k[1] in (None, "700", "500")}
        a, b = (de.snow(g, [0, 6, 12], "JHRV", m)["utah"] for g, m in ((got, "gefs"), (fields(), "ecmwf")))
        np.testing.assert_allclose(a, b, rtol=1e-6)


class Totals(unittest.TestCase):
    RUN = dt.datetime(2026, 12, 20, tzinfo=dt.timezone.utc)

    def test_mornings_and_windows(self):
        self.assertEqual(ds.morning(self.RUN, 1), dt.datetime(2026, 12, 21, 12, tzinfo=dt.timezone.utc))
        self.assertEqual(ds.spells([True, True, False, True]), [(0, 2), (3, 1)])
        w = ds.windows({1: 0, 2: 3, 3: 1, 4: None, 5: 2, 6: 9, 7: 9}, 1)
        self.assertEqual([x for x in w if x[0] == "storm"], [("storm", 2, 2), ("storm", 5, 3)])
        self.assertEqual(sum(x[0] == "72 h" for x in w), 5)
        self.assertEqual(sum(x[0] == "24 h" for x in ds.windows({}, 2)), 6)

    def test_a_wide_range_is_no_total(self):
        self.assertIsNone(ds.one((3, 4.5)))
        self.assertEqual(ds.one((3, 4)), 3.5)
        self.assertIsNone(ds.one(None))

    def test_storms_by_the_calendar(self):
        d = dt.date(2026, 12, 21)
        by = {("CLN", d): [2, 1], ("CLN", d + dt.timedelta(1)): [3], ("CLN", d + dt.timedelta(2)): [0, 1.5], ("CLN", d + dt.timedelta(4)): [5], ("JHRV", d): [9]}
        s = ds.storms(by, "CLN")
        self.assertEqual(len(set(s.values())), 2)
        self.assertNotIn(d + dt.timedelta(2), s)

    def test_the_one_number_never_sees_its_own_storm(self):
        row = lambda day, first, utah, raw: ds.Row("CLN", "ecmwf", "24 h", self.RUN + dt.timedelta(day), first, 1, utah, raw, 0, None)  # noqa: E731
        q = [row(0, 1, 4, 2), row(1, 5, 9, 3)]
        storm = {dt.date(2026, 12, 21): 0, dt.date(2026, 12, 26): 1}
        self.assertEqual(ds.scaled(q, storm), [6, 6])
        self.assertEqual(ds.scaled(q, dict.fromkeys(storm, 0)), [None, None])

    def test_the_past_only_number_waits_for_totals_that_are_over(self):
        row = lambda day, utah, raw: ds.Row("CLN", "ecmwf", "24 h", self.RUN + dt.timedelta(day), 1, 1, utah, raw, 0, None)  # noqa: E731
        q = [row(0, 2, 1), row(1, 2, 1), row(2, 2, 1), row(3, 30, 3), row(4, 9, 3)]
        self.assertEqual(ds.past_only(q), [None, None, None, None, 6])                  # day 3's own total is still falling when day 4's run begins

    def test_the_reading(self):
        self.assertEqual(ds.reading(9, 5, [(1, 9), (1, 9)]), "Too few")
        self.assertEqual(ds.reading(10, 4, [(1, 9), (1, 9)]), "Too few")
        self.assertEqual(ds.reading(10, 5, [(1, 9), (None, None)]), "Too few")
        self.assertEqual(ds.reading(10, 5, [(1.5, 2), (1, 2)]), "Can stand in for Utah's chart")
        self.assertEqual(ds.reading(10, 5, [(1.5, 2), (1.6, 2)]), "No better than the older chart")


if __name__ == "__main__":
    unittest.main()
