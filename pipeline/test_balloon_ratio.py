"""python3 pipeline/test_balloon_ratio.py: research/balloon_ratio.py on an invented sounding. No network."""
import datetime as dt
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
import balloon_ratio as b  # noqa: E402


def check(ok, what):
    if not ok:
        raise AssertionError(what)
    print("ok", what)


HEAD = "station,validUTC,levelcode,pressure_mb,height_m,tmpc,dwpc,drct,speed_kts,bearing,range_sm\n"
line = lambda t, z, c, w, known=True: f"KSLC,{t}:00:00,5,{1000 * np.exp(-z / 8000):.4f},{z if known else 'M'},{c},M,M,{w},M,M\n"  # noqa: E731
G = 2945


def sounding(t, warm=0., known=True):
    """10 C at sea level and 6.5 C colder a km; wind 10 kt and 5 kt more a km, on levels of its own."""
    return "".join(line(t, z, round(10 + warm - .0065 * z, 3), "M") for z in (1300, 3000, 4500, 7000)) + "".join(line(t, z, "M", 10 + .005 * z, known) for z in (1300, 2500, 4000, 6500))


want = [283.15 - .0065 * (G + 400), 283.15 - .0065 * (G + 2400), .514444 * (10 + .005 * (G + 400)), .514444 * (10 + .005 * (G + 2400))]
with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    (t / "m202401.csv").write_text(HEAD + sounding("2024-01-10 12") + sounding("2024-01-11 00", 4) + sounding("2024-01-11 12") + sounding("2024-01-12 00", known=False) + sounding("2024-01-13 12"))
    got = b.daily(t, G)
    (t / "m202401.csv").write_text(HEAD + "".join(line("2024-01-11 00", z, -10, 20) for z in (1300, 3000, 6500)))
    gap = b.daily(t, G)
check([r[0] for r in got] == [dt.date(2024, 1, 10), dt.date(2024, 1, 11)], "a stake day needs its middle sounding, 00z of the next date, and can miss an end")
check(np.allclose(got[1][2], want, atol=.02), "temperature and wind 400 and 2,400 m above the stake, also where a wind level gives only its pressure")
check(abs(got[0][2][0] - want[0] - 2) < .01, "the middle sounding counts twice")
check(abs(got[1][1] - (b.am.UTAH[0] + sum(p * q for p, q in zip(b.am.UTAH[1:], want)))) < .05, "the app's own formula")
check(gap == [], "a gap over 3 km is refused")
