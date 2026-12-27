#!/usr/bin/env python3
"""research/how_far_south.py on made-up maps."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import how_far_south as h  # noqa: E402

LA, LO = np.meshgrid(h.past.LATS, h.past.LONS, indexing="ij")


def low(lat, lon, deep=150, wide=5):
    return 5600 - 12 * (LA - 40) - deep * np.exp(-((LA - lat) ** 2 + ((LO - lon) * np.cos(np.radians(lat))) ** 2) / 2 / wide ** 2)


for lat in (31.5, 33.4, 37.5, 41, 45.9):          # a low crossing Utah's longitudes is found where it was put
    got = h.center([low(lat, lon) for lon in (-135, -125, -115, -105, -95)])
    assert abs(got[0] - lat) < 1 and -120 <= got[1] <= -105, (lat, got)
got = h.center([low(33, -112), low(45, -112, 80), *[low(45, -140)] * 3])          # two lows: the stronger spin counts
assert got[0] < 34.5 and got[2] == 0, got
assert h.spin(low(40, -110))[8, 16] > 0 and np.isnan(h.spin(low(40, -110))[0]).all()          # a low spins the positive way
w = [2005] * 5 + [2006] * 5 + [2007] * 5
d, lo, hi = h.apart(np.array([-5.0, 1, 1, 1, 1] * 3), np.array([True, False, False, False, False] * 3), w)
assert d == -6 and lo == hi == -6, (d, lo, hi)
import datetime as dt  # noqa: E402
assert h.storms([dt.date(2010, 1, 1), dt.date(2010, 1, 3), dt.date(2010, 1, 5), dt.date(2010, 1, 20)]) == 3
print("ok")
