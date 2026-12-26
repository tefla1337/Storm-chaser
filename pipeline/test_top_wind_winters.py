#!/usr/bin/env python3
"""Tests of research/top_wind_winters.py on made-up readings. Run: python3 pipeline/test_top_wind_winters.py"""
import datetime as dt
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "research"))
import top_wind_winters as t  # noqa: E402

U, H = dt.timezone.utc, dt.timedelta(hours=1)
T0 = dt.datetime(2024, 1, 10, 12, tzinfo=U)

# an hour is the readings within half an hour of it; no gust counts as the speed; the wind's direction goes by its strength
h = t.hourly([(T0 - H / 4, 10., None, 350., 20.), (T0 + H / 4, 20., 31., 10., 22.), (T0 + H * 0.6, 40., 50., 90., 30.), (T0, None, 99., None, None)])
assert h[T0]["mph"] == 15 and h[T0]["gust"] == 31 and h[T0]["temp"] == 21 and h[T0]["dir"] in (3, 4) and h[T0 + H]["mph"] == 40, h

# iced: three 0s in a row, or six alike; two 0s are calm; a gap ends a spell
row = lambda v, d=90, at=0: {T0 + (at + k) * H: {"mph": x, "gust": x, "dir": d if isinstance(d, int) else d[k], "temp": 10} for k, x in enumerate(v)}  # noqa: E731
assert len(t.clean(row([5, 0, 0, 7]))) == 4 and len(t.clean(row([5, 0, 0, 7]), True)) == 2
assert [x["mph"] for x in t.clean(row([5, 0, 0, 0, 7], [1, 0, 90, 0, 1])).values()] == [5, 7]
assert not t.clean(row([8] * 6)) and len(t.clean(row([8] * 5))) == 5 and len(t.clean(row([8] * 6, [1, 2, 3, 4, 5, 6]))) == 6
assert len(t.clean(row([0, 0]) | row([0, 0], at=3))) == 4

# in hand at 3:40: 2:15 to 3:15 local, or the avalanche center's 3:00 row; standard and summer time
at = lambda h, m, mo=1: dt.datetime(2024, mo, 20, h, m, tzinfo=t.MT).astimezone(U)  # noqa: E731
rows = [(at(2, 14), 90., 0, 0, 0), (at(2, 15), 10., 0, 0, 0), (at(3, 0), 20., 0, 0, 0), (at(3, 15), 30., 0, 0, 0), (at(3, 16), 90., 0, 0, 0), (at(3, 0, 3), 7., 0, 0, 0)]
assert t.three_am(rows, "0CO") == {dt.date(2024, 1, 20): 20, dt.date(2024, 3, 20): 7} and t.three_am(rows, "CAABT")[dt.date(2024, 1, 20)] == 20

# the page's lines, as in ski_day.py: 20 mph is just under 35, 21 is possible, 26 just under 45, 27 likely
assert [t.word(m * t.sd.GUST) for m in (20, 21, 26, 27)] == ["none", "possible", "possible", "likely"]

# a morning: the page's own numbers, the height, and the hours both sides have
D = dt.date(2024, 1, 20)
fc = {(D, k, "0CO"): (20., 10.) for k in (3, *t.SKI)}
obs = [(at(k, 0), 10., 30., 90. + k, 5.) for k in (3, *t.SKI[:5])]
got, lost = t.mornings("0CO", obs, fc)
assert not lost and len(got[D]["h"]) == 5 and got[D]["h"][0] == (9, 20., 18, round(10 - 3.6 * 0.957), 10., 5, 30.) and got[D]["now"] == 10 - 18, got
assert t.mornings("0CO", obs[:5], fc) == ({}, [D])
x = t.day(got[D], t.page(got[D], "0CO"))
assert x["said"] == "none" and x["was"] == "none" and x["miss"] == 40 and x["n"] == 5 and x["cold"] == round(t.sd.chill(7, 18)) - round(t.sd.chill(5, 10)), x

assert [len(s) for s in t.spells([D, D + dt.timedelta(2), D + dt.timedelta(5)])] == [2, 1]
assert t.size([1.11] * 1000) == "Runs high" and t.size([0.8] * 1000) == "Runs low" and t.size([1.0] * 1000) == "About right" and t.size([0.7] * 500 + [1.3] * 500) == "Not settled"
W = lambda s, w, n: [{"said": s, "was": w}] * n  # noqa: E731
assert t.holds(W("none", "none", 8) + W("none", "likely", 2) + W("likely", "likely", 6) + W("likely", "none", 4))[0] == "Hold up"
assert t.holds(W("none", "none", 7) + W("none", "likely", 3) + W("likely", "likely", 9))[0] == "Don't hold up: none"
assert t.holds(W("none", "none", 20) + W("likely", "none", 9))[0] == "Too few"
assert t.cold([{"cold": -5}] * 9 + [{"cold": 5}])[0] == "Holds up" and t.cold([{"cold": 0}] * 8 + [{"cold": 11}] * 2)[0] == "Doesn't hold up"

# six made-up winters where the model blows twice as hard as the station: both the right factor and the right verdict come out, each learned on the other winters
rng, got = random.Random(1), {}
for w in t.WINTERS:
    for k in range(0, 100, 4):
        d, true = dt.date(w - 1, 12, 5) + dt.timedelta(k), rng.uniform(5, 30)
        got[d] = {"h": [(q, 2 * true, round(2 * true), 20, true, 20, 1.72 * true) for q in t.SKI], "now": true - round(2 * true)}
said = []
v = t.judge("0CO", got, list(got), said.append)
assert v[0] == "Runs high" and v[2] == "Don't hold up: likely" and v[6] == "helps" and v[4] == "Hold up", (v, said)
ways, taught = t.remedies(got)
assert all(abs(k - 0.5) < 1e-9 and s == [1, 1] for k, s in taught.values()) and v[9] == "helps"
# a station that agrees with the model has nothing to mend
for m in got.values():
    m["h"], m["now"] = [(q, b, round(b), 20, b, 20, 1.72 * b) for q, _, _, _, b, _, _ in m["h"]], 0
v = t.judge("0CO", got, list(got), said.append)
assert v[:3] == ("About right", "Beats the usual", "Hold up") and v[6] == v[9] == "doesn't help", v
print("ok")
