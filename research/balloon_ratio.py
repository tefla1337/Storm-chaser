#!/usr/bin/env python3
"""Utah's snow-ratio formula at Alta for each stake day, from Salt Lake City's balloon soundings (00 and 12 UTC). research/PLAN.md section 22.

Usage:
    balloon_ratio.py fetch FOLDER          Nov to Apr since 2020, one file a month from Iowa State's archive (25 MB, half a minute)
    balloon_ratio.py daily FOLDER OUT.csv  date, ratio, and its four inputs

The formula is pipeline/app_maps.py's (UTAH): temperature (K) and wind (m/s) 400 and 2,400 m above the Collins stake, between a sounding's levels by
height. Temperature is listed only where its slope changes, so a gap is a straight line; one over 3 km is refused.
A stake day D runs 11z D to 11z D+1: the mean of the soundings at 12z D, 00z and 12z D+1, the middle one counted twice. A missing end is let go, a
missing middle is not.
"""
import collections
import csv
import datetime as dt
import pathlib
import sys
import urllib.request

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "pipeline"))
import app_maps as am  # noqa: E402

URL = "https://mesonet.agron.iastate.edu/cgi-bin/request/raob.py?station=KSLC&sts={}T00:00:00Z&ets={}T00:00:00Z"
UPS = (400, 2400)
GAP = 3000


def fetch(folder, first=2020, today=None):
    today = today or dt.date.today()
    folder.mkdir(parents=True, exist_ok=True)
    for s in range(first, today.year + 1):
        for a in (dt.date(s, 11, 1), dt.date(s, 12, 1), *(dt.date(s + 1, m, 1) for m in (1, 2, 3, 4))):
            if a <= today:
                b = (a + dt.timedelta(days=32)).replace(day=1)
                with urllib.request.urlopen(URL.format(a, b), timeout=60) as r:
                    (folder / f"m{a:%Y%m}.csv").write_bytes(r.read())


def ratio(rows, ground):
    """(the formula's ratio, [t, t, wind, wind]) of one sounding's rows, or None."""
    num = lambda r, c: float(r[c]) if r[c] not in ("M", "") else None  # noqa: E731
    rows = [r for r in rows if num(r, "pressure_mb")]
    p = np.array(sorted({(-np.log(num(r, "pressure_mb")), num(r, "height_m")) for r in rows if num(r, "height_m") is not None}))
    out = []
    for col, by, plus in (("tmpc", 1, 273.15), ("speed_kts", .514444, 0)):
        q = {}
        for r in rows:
            if num(r, col) is not None and len(p):                                   # some months list a wind level's pressure but not its height
                z = num(r, "height_m")
                q[z if z is not None else float(np.interp(-np.log(num(r, "pressure_mb")), p[:, 0], p[:, 1]))] = num(r, col) * by + plus
        z = np.array(sorted(q))
        for up in UPS:
            i = np.searchsorted(z, ground + up)
            if not 0 < i < len(z) or z[i] - z[i - 1] > GAP:
                return None
            out.append(float(np.interp(ground + up, z, [q[h] for h in z])))
    return float(np.clip(am.UTAH[0] + sum(a * b for a, b in zip(am.UTAH[1:], out)), 2, 35)), out


def daily(folder, ground):
    """[(stake day, ratio, inputs)]"""
    at, by = {}, collections.defaultdict(list)
    for f in sorted(folder.glob("m*.csv")):
        with open(f) as h:
            for r in csv.DictReader(h):
                by[r["validUTC"][:13]].append(r)
    for k, rows in by.items():
        if k[11:] in ("00", "12") and (x := ratio(rows, ground)):
            at[k] = x
    out = []
    for d in sorted({dt.date.fromisoformat(k[:10]) - dt.timedelta(days=1) for k in at if k[11:] == "00"}):
        n = d + dt.timedelta(days=1)
        v = [(at[k], w) for k, w in ((f"{d} 12", 1), (f"{n} 00", 2), (f"{n} 12", 1)) if k in at]
        s = sum(w for _, w in v)
        out.append((d, sum(x[0] * w for x, w in v) / s, [sum(x[1][i] * w for x, w in v) / s for i in range(4)]))
    return out


def main(argv):
    if len(argv) == 2 and argv[0] == "fetch":
        fetch(pathlib.Path(argv[1]))
    elif len(argv) == 3 and argv[0] == "daily":
        with open(argv[2], "w", newline="") as h:
            w = csv.writer(h, lineterminator="\n")
            w.writerow(["date", "ratio", "t400_k", "t2400_k", "w400_ms", "w2400_ms"])
            w.writerows([d, round(r, 2), *(round(x, 2) for x in q)] for d, r, q in daily(pathlib.Path(argv[1]), am.STAKE["CLN"] * .3048))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
