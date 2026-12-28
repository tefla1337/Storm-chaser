#!/usr/bin/env python3
"""Checks for which way the low goes (setup_lows.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_setup_lows.py   (exits 1 on the first failure)"""
import datetime as dt
import http.client
import json
import pathlib
import re
import sys
import tempfile
import types

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend_archive_fetch as baf  # noqa: E402
import setup_lows as s  # noqa: E402
import setup_table as st  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
RUN, NOW = dt.datetime(2027, 1, 10, 12, tzinfo=UTC), dt.datetime(2027, 1, 10, 22, tzinfo=UTC)
LAT, LON = np.meshgrid(*st.grid(), indexing="ij")
hole = lambda la, lo, deep=80: 5600 - deep * np.exp(-((LAT - la) ** 2 + ((LON - lo) * .77) ** 2) / 8)          # noqa: E731

# --- the low, and where it is ---
check(s.low(hole(36, -103)) == [36, -103] and s.low(hole(36, -103, 8)) is None, "a closed low, not a dent")
check(s.low(hole(36, -120)) is None and s.low(hole(41, -92)) is None, "not one off to the west or past the Plains")
check(s.low(np.minimum(hole(34, -109, 60), hole(44, -98, 90))) == [44, -98], "of two, the deeper")
check([s.over(p) for p in ((42.5, -102), (37, -101), (36, -105.5), None)] == ["the Nebraska Panhandle", "western Kansas", "eastern New Mexico", "none"], "in words")
check(s.ways([[38.5, -100], [39, -100], None, [45, -99]]) == ([[38.5, -100]], [[39, -100], [45, -99]]), "south is below 39 N, and a member without one isn't counted")
check(s.blowing([-5, -5], [0, 0]) == [90, 10] and s.blowing([10, 0], [0, -10])[0] == 315 and s.blowing([5, -5], [-3, -3]) == [0, 6], "the average wind, and where it blows from")
check([s.east(d) for d in (350, 355, 0, 90, 179, 180, 270, 349)] == [True] * 5 + [False] * 3, "the east side: 350 degrees round through east to 180")

# --- reading: the hours, the right bytes, whole or not at all ---
check(s.mornings(RUN) == [48, 72, 96, 120, 144, 168, 192] and s.mornings(RUN - 12 * H) == [60, 84, 108, 132, 156, 180], "5 am MST from either run, days 2 to 8")


class Message(dict):
    """A whole-world grid that holds 1000 times its latitude plus its longitude, 0 to 360."""
    def __init__(self, step, first, up):
        n, m = round(180 / step) + 1, round(360 / step)
        lat = (-90 if up else 90) + (step if up else -step) * np.arange(n)
        super().__init__(iDirectionIncrementInDegrees=step, jDirectionIncrementInDegrees=step, jScansPositively=int(up), latitudeOfFirstGridPointInDegrees=lat[0], longitudeOfFirstGridPointInDegrees=first, Ni=m)
        self.values = 1000 * lat[:, None] + (first + step * np.arange(m)) % 360


for step, first, up in ((.25, 180, False), (.5, 0, False), (.15, 180, True)):          # the European, the American and the Canadian files
    sys.modules["pygrib"] = types.SimpleNamespace(fromstring=lambda b, m=Message(step, first, up): m)
    v = s.west(b"")
    la, lo = np.rint(v / 1000), v
    check(v.shape == LAT.shape and abs(v - (1000 * LAT + LON % 360)).max() <= 1000 * step / 2 + step, f"the West out of a {step} degree world, rows {'south to north' if up else 'north to south'}")
del sys.modules["pygrib"]


def archive(m, gone=None, members=50):
    """A client on an invented archive. Each record says which model, member, field and hour it is."""
    def opener(req):
        name, rng = req.full_url.removeprefix(s.SOURCES[m][1] + "/"), req.get_header("Range")
        h = int(re.search(r"-(\d+)h-|\.f(\d+)|/(\d{3})/\d{8}T", name).group(1) or re.search(r"\.f(\d+)|/(\d{3})/\d{8}T", name).group(1) or re.search(r"/(\d{3})/\d{8}T", name).group(1))
        if h == gone:
            raise baf.urllib.error.HTTPError(name, 404, "", {}, None)
        if m == "gdps":
            assert rng is None
            return f"{next(k for k, v in s.CANADA.items() if v in name)} {h}".encode()
        rows = [("zz", None), *((k, n) for n in (range(1, members + 1) if m == "ecmwf_ens" else [None]) for k in st.FIELDS), ("zz", None)]
        if name.endswith("index"):
            f = {**st.FIELDS, "zz": ("u", "", 850)}
            return "\n".join(json.dumps({"param": f[k][0], "type": "pf" if n else "fc", **({"number": str(n)} if n else {}), **({"levelist": str(f[k][2])} if f[k][2] else {}), "_offset": 10 * i, "_length": 10}) for i, (k, n) in enumerate(rows)).encode()
        if name.endswith("idx"):
            f = {**{k: (v[1], f"{v[2]} mb", f"{h} hour fcst") for k, v in st.FIELDS.items()}, "p": ("APCP", "surface", f"0-{h // 24} day acc fcst" if h % 24 == 0 else f"0-{h} hour acc fcst"), "zz": ("UGRD", "850 mb", f"{h} hour fcst")}
            return "\n".join(f"{i + 1}:{10 * i}:d=2027011012:{':'.join(f[k])}:" for i, (k, _) in enumerate(rows)).encode()
        a, b = rng.removeprefix("bytes=").split("-")
        assert int(b) - int(a) == 9
        k, n = rows[int(a) // 10]
        if m == "gefs":
            n = 77 if "geavg" in name else int(re.search(r"ge(?:p(\d\d)|c00)", name).group(1) or 0)
        return f"{k} {h} {n}".encode()
    return baf.Client(threads=4, retries=1, base=s.SOURCES[m][1], opener=opener)


def value(b):
    """Heights with a low that goes north for even members, water that grows a little an hour, 263.15 K at 700 mb, and a wind that turns from west to east at hour 120."""
    k, h, n = b.decode().split() if len(b.split()) == 3 else [*b.decode().split(), "0"]
    h, n = int(h), 0 if n == "None" else int(n)
    return hole(43 if n % 2 == 0 else 35, -101) if k == "z5" and h >= 96 else 0 * LAT + {"z5": 5600., "p": h * .002, "t7": 263.15, "t6": 258.15, "u7": 10. if h < 120 or n == 77 else -10., "v7": 0.}[k]


for m in s.SINGLES:
    x = s.read(m, RUN, archive(m), value)
    check(x["lows"][72] is None and x["lows"][96] == [43, -101] and x["places"]["CLN"][96][0] == -10 and x["places"]["I70"][96][0] == -15, f"{m}: the low, 700 mb at Alta, 600 mb at the divide")
    check(x["places"]["CLN"][96][1] == round(24 * .002 * (1000 if m == "ecmwf" else 1) / 25.4, 2), f"{m}: the 24 hours' water, in inches")
    check(x["wind"][96] == [270, 19] and x["wind"][120] == [270, 6] and x["wind"][144] == [90, 19], f"{m}: the wind at Steamboat over the 24 hours, from its three maps")
    check(s.read(m, RUN, archive(m, gone=192), value) is None, f"{m}: a run whose last file isn't up waits")
g = s.read("gefs", RUN, archive("gefs"), value)
check([len(v) for v in g["lows"].values()] == [31] * 7 and [len(x) for x in s.ways(g["lows"][120])] == [15, 16] and s.read("gefs", RUN, archive("gefs", gone=192), value) is None, "31 American members, or none")
check(g["wind"][120] == [270, 12] and g["wind"][144] == [90, 19] and g["average"][144] == [270, 19], "its control's wind, every 6 hours, and the average of all its members'")
e = s.read("ecmwf_ens", RUN, archive("ecmwf_ens"), value)
check([len(x) for x in s.ways(e["lows"][96])] == [25, 25] and set(e) == {"lows"}, "50 European members")
try:
    s.read("ecmwf_ens", RUN, archive("ecmwf_ens", members=49), value)
    short = False
except RuntimeError:
    short = True
check(short, "49 of them is a file still being written, not a run")


def cut(req, timeout):
    raise http.client.IncompleteRead(b"half")


real, st.urllib.request.urlopen = st.urllib.request.urlopen, cut
try:
    st.opener(None)
    again = False
except OSError:
    again = True
st.urllib.request.urlopen = real
check(again, "a reply that is cut off is tried again like any other failure")

# --- the job and the page ---
with tempfile.TemporaryDirectory() as d:
    d, asked, seen = pathlib.Path(d), [], []

    def reader(m, run_, client=None):
        asked.append((m, run_))
        seen.append((d / "latest/setup_lows.md").exists())
        if m == "gdps" and run_ == RUN:
            return None          # not up yet
        if m == "aifs":
            raise OSError("down")
        return s.read(m, run_, archive(m), value)
    s.run(d, NOW, reader)
    text = (d / "latest/setup_lows.md").read_text()
    check(all(seen), "a page is there before the first read")
    check("European AI **MISSING**" in text and "Canadian 00z 1/10" in text and asked.count(("aifs", RUN)) == 1 and ("aifs", RUN - 12 * H) not in asked, "a source that is down is said and tried once; one not up yet stays on its older run")
    check([r for m, r in asked if m == "gefs"] == [RUN, RUN - 12 * H], "the newest run and one older, no more in one check")
    check("| Morning | South | North | No low | 00z 1/10: S / N / none |" in text and "| Thu 1/14 5 am | 25, the Texas Panhandle | 25, South Dakota | 0 | 25 / 25 / 0 |" in text and "| Thu 1/14 5 am | 15, the Texas Panhandle | 16, South Dakota | 0 | 15 / 16 / 0 |" in text, "how many go which way and over what, each ensemble, beside the run before")
    check("| Tue 1/12 5 am | 0 | 0 | 50 | 0 / 0 / 50 |" in text and "| Mon 1/18 5 am | 25, the Texas Panhandle | 25, South Dakota | 0 | not reached |" in text, "no low yet, and a morning the older run doesn't hold")
    check("| Morning | European | American | Canadian |" in text and "| Thu 1/14 5 am | South Dakota | South Dakota | South Dakota |" in text and "| Mon 1/18 5 am | South Dakota | South Dakota | not reached |" in text, "the single runs' low, without the one that is missing")
    check("| Morning | American average of 31 | one of the 31 (control) | European | American | Canadian |" in text and "| Fri 1/15 5 am | W 19 kt | W 12 kt | W 6 kt | W 6 kt | E 6 kt, **east side** |" in text and "| Sat 1/16 5 am | W 19 kt | E 19 kt, **east side** |" in text, "the wind over Steamboat, and when it is on the east side")
    check('| Thu 1/14 5 am | 1.89" / 0.00" / 0.00" | -10 / -10 / -10 C |' in text and "European / American / Canadian." in text, "water and cold, without the one that is missing")
    check(not re.search("[—–]", text) and "nothing here moves inches" in text, "no long dashes, and it says what it is not for")
    n = len(asked)
    s.run(d, NOW + H, reader)
    check(sorted(asked[n:]) == sorted([("aifs", RUN), ("gdps", RUN)] + [(m, RUN - 24 * H) for m in ("ecmwf", "ecmwf_ens", "gefs", "gfs")] + [("gdps", RUN - 36 * H)]), "a stored run isn't read again; an hour later the two not in hand and the run a day older")
    n = len(asked)
    s.run(d, NOW + 1.5 * H, reader)
    check(set(asked[n:]) == {("aifs", RUN), ("gdps", RUN)}, "then only what is missing")
    got = {"ecmwf_ens": {RUN: json.loads((d / "runs/lows_ecmwf_ens/2027011012.json").read_text())}}
    check("| Thu 1/14 5 am | 25, the Texas Panhandle | 25, South Dakota | 0 |\n" in s.page(got, NOW) and "Four models" not in s.page(got, NOW).split("\n", 1)[1], "one run of one source")
    check("Thu 1/14" not in s.page(got, RUN + 97 * H) and "**OLD**" in s.page(got, RUN + 37 * H) and "MISSING: no run" in s.page({}, NOW), "a morning gone by is left out; old and empty are said")
    asked.clear()
    s.run(d, NOW + 9 * 24 * H, lambda *a: asked.append(a))
    check(not list(d.glob("runs/*/*")) and len(asked) == 3 * len(s.SOURCES), "old runs are dropped after a week; with nothing up, it looks a day back and no further")

flow = (pathlib.Path(__file__).resolve().parent.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: Which way the low goes"):flow.index("- name: Past storms like")]
check("continue-on-error: true" in step and "timeout-minutes" in step and "pygrib" in step and "setup_lows.py run archive" in step and step.count("- name") == 1, "a step of the flow workflow, time-limited, never fatal")
print("setup_lows: all passed")
