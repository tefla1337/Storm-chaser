#!/usr/bin/env python3
"""Checks for the cold and calm flag at Alta (cold_calm.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_cold_calm.py   (exits 1 on the first failure)"""
import datetime as dt
import json
import pathlib
import random
import re
import sys
import tempfile
import types
import urllib.error

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "research")]
import blend_archive_fetch as baf  # noqa: E402
import cold_calm as c  # noqa: E402
import storm_ski as s  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


D, ZERO = dt.date(2026, 12, 26), ((0, 0),) * 10


# --- reading: the right records of the right files, whole or not at all ---
def archive(gone=()):
    """A client on an invented archive: every file holds five records of ten bytes, named by what they are."""
    asked = []

    def opener(req):
        name, rng = req.full_url.removeprefix(c.BUCKET + "/"), req.get_header("Range")
        h = int(re.search(r"\.f(\d+)", name)[1])
        asked.append(name)
        if h in gone or not name.startswith(f"gefs.{D:%Y%m%d}/00/atmos/pgrb2ap5/gec00.t00z."):
            raise urllib.error.HTTPError(name, 404, "no", {}, None)
        recs = [("TMP", "850 mb", f"{h} hour fcst"), ("TMP", "700 mb", f"{h} hour fcst"), ("UGRD", "700 mb", f"{h} hour fcst"), ("VGRD", "700 mb", f"{h} hour fcst"),
                ("APCP", "surface", f"{h - 6}-{h} hour acc fcst")]
        if name.endswith(".idx"):
            return "\n".join(f"{n + 1}:{n * 10}:d={D:%Y%m%d}00:{':'.join(r)}:ENS=low-res ctl" for n, r in enumerate(recs)).encode()
        n = int(rng.removeprefix("bytes=").split("-")[0]) // 10
        assert rng.split("-")[1] == ("" if n == 4 else str(n * 10 + 9)), rng
        return f"{n} {h}".encode()
    return baf.Client(threads=4, base=c.BUCKET, opener=opener), asked


def value(msg):
    n, h = map(int, msg.split())
    return {1: 273.15 - h / 10, 2: h, 3: -h, 4: h / 100}[n]          # an 850 mb record would be a KeyError


client, asked = archive()
x = c.read(D, client, value)
check({k: set(v) for k, v in x.items()} == {k: set(v) for k, v in c.NEED.items()} and x["t"][96] == -9.6 and x["u"][96] == 96 and x["v"][96] == -96 and x["p"][90] == .9,
      "a run is read by byte range: 700 mb temperature in C, wind, and the six hours of water ending at each hour")
client, asked = archive(gone=(192,))
check(c.read(D, client, value) is None and len(asked) == 1, "a run whose last file isn't up costs one request and is not used")
check(c.read(D, archive(gone=(102,))[0], value) is None, "nor is one with a file missing in the middle")

# --- the point: the same four grid points and weights as the tested code ---
lats, lons = np.arange(90, -90.5, -.5), np.arange(0, 360, .5)
grid = {"latitudeOfFirstGridPointInDegrees": 90.0, "longitudeOfFirstGridPointInDegrees": 0.0, "iDirectionIncrementInDegrees": .5}


class Msg(dict):
    values = lats[:, None] * 2 + lons[None, :]


sys.modules["pygrib"] = types.SimpleNamespace(fromstring=lambda m: Msg(grid))
check(abs(c.alta(b"") - (40.5763 * 2 + 360 - 111.6383)) < 1e-9, "a field that is a plain slope is read exactly at Alta")
Msg.values = np.random.default_rng(1).normal(size=(361, 720))
check(c.alta(b"") == s.at(b"")[list(s.PTS).index("CLN")], "and any field as research/storm_ski.py reads it")


# --- the flag ---
def world(t=-10., kt=10., mm=2.):
    return {"t": {h: t for h in c.NEED["t"]}, "u": {h: kt / c.KT for h in c.WINDS}, "v": {h: 0. for h in c.WINDS}, "p": {h: mm for h in c.NEED["p"]}}


def says(x, n=4, usual=ZERO):
    r = c.row(D, n, x, usual)
    return r["cold"], r["calm"], r["cold_calm"]


check([says(world(t=t))[0] for t in (-7.51, -7.5, -7.49)] == [True, True, False], "cold at -7.5 C or colder")
check([says(world(kt=k))[1] for k in (19.9, 20.1)] == [True, False], "calm under 20 kt")
check([says(world(t, k)) for t, k in ((-10, 10), (-10, 30), (0, 10), (0, 30))] == [(True, True, True), (True, False, False), (False, True, False), (False, False, False)], "cold and calm is both")
check([says(world(mm=m)) for m in (0, .3, .32)] == [(None,) * 3, (None,) * 3, (True, True, True)], "under 0.1 inch in the 48 hours: no flag of any kind")
check(c.row(D, 4, world(mm=0))["temp_c"] is None and c.row(D, 4, world(mm=.3))["temp_c"] is not None, "and with no water at all, no temperature either")

x = world(mm=0)
x["p"].update({60: 50, 114: 50})
check(says(x) == (None,) * 3, "water before the 48 hours or after them doesn't count")
x["p"].update({66: 5, 108: 5})
check(c.row(D, 4, x)["water_in"] == .39 and says(x) == (True, True, True), "the first and last six hours do: 5 am two days before to 5 am")
x = world(t=0, mm=0)
x["p"][84], x["t"][72], x["t"][84] = 5, -20, -10
check(c.row(D, 4, x, ZERO)["temp_c"] == -12.5, "the temperature is that of the hours when it falls, between the run's 12-hourly steps")
x = world(kt=0)
x["u"].update({84: 90 / c.KT, 96: 30 / c.KT, 108: 15 / c.KT, 120: 9 / c.KT, 132: 90 / c.KT})
check(c.row(D, 4, x, ZERO)["wind_kt"] == 18, "the wind is the average of 5 pm the day before, 5 am and 5 pm")

usual = [(0, 0)] * 10
usual[3], usual[4] = (-3, -6), (0, -9)                   # day 4 of the run holds its hours 73 to 96, day 5 its hours 97 to 120
r = c.row(D, 4, world(t=-9, kt=14), usual)
check((r["temp_raw_c"], r["temp_c"], r["wind_raw_kt"], r["wind_kt"]) == (-9, -7.5, 14, 22) and (r["cold"], r["calm"]) == (True, False), "the usual error comes out by day of the run, and both sides are kept")
check(len(c.USUAL) == 10 and all(abs(t) < .5 and -5 < k < -3.5 for t, k in c.USUAL), "ten days of usual error: the model close on temperature, 4 to 5 kt slow on wind")

rnd, tried, yes = random.Random(7), 0, 0
for _ in range(300):
    x = world()
    x = {k: {h: rnd.uniform(*{"t": (-14, -2), "p": (0, 4)}.get(k, (-9, 9))) for h in v} for k, v in x.items()}
    A = s.Ahead.__new__(s.Ahead)                        # the tested code on the same invented run, with the same usual error
    A.runs = {D: {"t": x["t"], "w": {h: s.KT * np.hypot(x["u"][h], x["v"][h]) for h in x["u"]}, "p": x["p"]}}
    A.off = {(k, s.winter(D)): v for k, v in enumerate(c.USUAL)}
    for n in c.DAYS:
        (t, kt, _), r = s.cold_calm(A, D + n * c.D1, (n,)), c.row(D, n, x)
        tried, yes = tried + 1, yes + r["cold_calm"]
        if r["cold_calm"] != (t <= s.WARM and kt < 20) or max(abs(r["temp_c"] - t), abs(r["wind_kt"] - kt)) > .0051:
            check(False, f"{n} days out the tested code says {t:.2f} C and {kt:.2f} kt, this one {r}")
check(tried == 1800 and 100 < yes < 1700, f"the same answer as research/storm_ski.py `cold_calm` on {tried} invented days, {yes} of them cold and calm")


# --- a day's check ---
def reader(up, x=None):
    calls = []

    def read(day):
        calls.append(day)
        if up is None:
            raise OSError("down")
        return (x or world()) if day in up else None
    return read, calls


def folder():
    return pathlib.Path(tempfile.mkdtemp())


def text(root):
    return (root / "latest/cold_calm.md").read_text()


Y = D - c.D1
root = folder()
x = world()
x["p"].update({h: 0 for h in range(18, 109, 6)})         # dry until late on day 5
read, calls = reader((D, Y), x)
rec = c.run(root, D, read)
check(calls == [D] and "Run: 00z 12/26," in text(root) and json.loads((root / "runs/coldcalm/2026122600.json").read_text()) == rec, "the newest run is stored and named")
check([(r["ski_day"], r["days_out"]) for r in rec["rows"]] == [(f"{D + n * c.D1}", n) for n in range(2, 8)] and set(rec["rows"][5]) == {
    "ski_day", "days_out", "water_in", "temp_raw_c", "temp_c", "wind_raw_kt", "wind_kt", "cold", "calm", "cold_calm"}, "one row a ski day, 2 to 7 days out, before and after the usual error")
table = [ln for ln in text(root).splitlines() if ln.startswith("| ") and "/" in ln]
check(table[2] == '| Wed 12/30 | 4, the tested lead | 0.00" | - | - | no snow forecast |' and table[4] == '| Fri 1/1 | 6, beside | 0.63" | yes | yes | yes |'
      and ["tested" in ln for ln in table] == [False, False, True, True, False, False], "days 4 and 5 are marked as tested, and a dry day has no flag")
check("a powder day not called so in 57% of pairs, the same in 27% and worse in 17%, Alta only, 13 past winters" in text(root) and "On trial" in text(root), "what it means, and that it is on trial")
(root / "latest/cold_calm.md").unlink()
before = json.dumps(rec)
check(json.dumps(c.run(root, D, read)) == before and calls == [D] and "00z 12/26" in text(root), "the next check reads nothing and writes the page back")

root = folder()
read, calls = reader((Y,))
c.run(root, D, read)
c.run(root, D, read)
check(calls == [D, Y, D] and "Run: 00z 12/25," in text(root) and not (root / "runs/coldcalm/2026122600.json").exists(), "today's not up: yesterday's, by its own date, and today's is asked for again")
bad = world()
bad["t"][96] = float("nan")
for what, (read, _) in (("the archive down", reader(None)), ("a blank value", reader((D, Y), bad))):
    root = folder()
    check(c.run(root, D, read) is None and "MISSING" in text(root) and "| yes |" not in text(root) and not list(root.glob("runs/coldcalm/*")), f"{what}: said, nothing stored, no flag")
root = folder()
c.run(root, D - 8 * c.D1, reader((D - 8 * c.D1,))[0])
c.run(root, D, reader((D,))[0])
check([f.name for f in (root / "runs/coldcalm").iterdir()] == ["2026122600.json"], "the flow branch keeps 7 days")

# --- where it runs ---
flow = (HERE.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: Cold and calm"):flow.index("- name: Big day watch")]
check("continue-on-error: true" in step and "timeout-minutes" in step and "pygrib" in step and "cold_calm.py run archive" in step and step.count("- name") == 1, "a step of the flow workflow, time-limited, never fatal")
minutes = [int(m) for m in re.findall(r"timeout-minutes: (\d+)", flow)]
check(minutes[0] >= sum(minutes[1:]) + 4, "and the job's own limit still leaves time to publish if every step runs to its end")
print("all cold and calm checks passed")
