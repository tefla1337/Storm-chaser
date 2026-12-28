#!/usr/bin/env python3
"""Checks for which way the low goes (setup_lows.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_setup_lows.py   (exits 1 on the first failure)"""
import datetime as dt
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
check(s.ways([[38.5, -100], [39, -100], None, [45, -99]]) == (3, 1, 2), "south is below 39 N, and a member without one isn't counted")
dry, wet, mixed = [.1, .2, .15, .05, .12, .18], [.5, .4, .6, .45, .55, .7], [.1, .5, .3, .2, .6, .4]
check(s.verdict([(wet, dry)]) == "clear: more on the southern track" and s.verdict([(dry, wet), (mixed, mixed[::-1])]) == "clear: more on the northern track", "a gap that is clear, and which way")
check(s.verdict([(mixed, [.15, .45, .35, .25, .55, .3])]) == "could be luck" and s.verdict([([.3] * 8, [.3] * 8)]) == "could be luck" and s.verdict([(wet, dry), (dry, wet)]) == "the two disagree", "luck, no gap at all, and two ensembles that differ")
gen = np.random.default_rng(5)
flukes = sum(s.verdict([tuple(x.tolist() for x in np.split(gen.gamma(1, .3, 46), [18])), tuple(x.tolist() for x in np.split(gen.gamma(1, .3, 30), [24]))], 400).startswith("clear") for _ in range(300))
check(flukes <= 24, f"with nothing in it, clear about 5 times in 100 or less often ({flukes} of 300)")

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


def archive(m, gone=None):
    """A client on an invented archive. Each record says which model, member, field and hour it is."""
    def opener(req):
        name, rng = req.full_url.removeprefix(s.SOURCES[m][1] + "/"), req.get_header("Range")
        h = int(re.search(r"-(\d+)h-|\.f(\d+)|/(\d{3})/\d{8}T", name).group(1) or re.search(r"\.f(\d+)|/(\d{3})/\d{8}T", name).group(1) or re.search(r"/(\d{3})/\d{8}T", name).group(1))
        if h == gone:
            raise baf.urllib.error.HTTPError(name, 404, "", {}, None)
        if m == "gdps":
            assert rng is None
            return f"{next(k for k, v in s.CANADA.items() if v in name)} {h}".encode()
        extra = [("rain6", None), ("rain0", None)] if m == "gefs" else []
        rows = [("zz", None), *extra, *((k, n) for n in (range(1, 51) if m == "ecmwf_ens" else [None]) for k in st.FIELDS), ("zz", None)]
        if name.endswith("index"):
            f = {**st.FIELDS, "zz": ("u", "", 850)}
            return "\n".join(json.dumps({"param": f[k][0], "type": "pf" if n else "fc", **({"number": str(n)} if n else {}), **({"levelist": str(f[k][2])} if f[k][2] else {}), "_offset": 10 * i, "_length": 10}) for i, (k, n) in enumerate(rows)).encode()
        if name.endswith("idx"):
            f = {**{k: (v[1], f"{v[2]} mb", f"{h} hour fcst") for k, v in st.FIELDS.items()}, "p": ("APCP", "surface", f"0-{h // 24} day acc fcst" if h % 24 == 0 else f"0-{h} hour acc fcst"), "zz": ("UGRD", "850 mb", f"{h} hour fcst"),
                 "rain6": ("APCP", "surface", f"{h - 6}-{h} hour acc fcst"), "rain0": ("APCP", "surface", f"{h - 3}-{h} hour acc fcst")}
            return "\n".join(f"{i + 1}:{10 * i}:d=2027011012:{':'.join(f[k])}:" for i, (k, _) in enumerate(rows)).encode()
        a, b = rng.removeprefix("bytes=").split("-")
        assert int(b) - int(a) == 9
        k, n = rows[int(a) // 10]
        if m == "gefs":
            n = int(re.search(r"ge(?:p(\d\d)|c00)", name).group(1) or 0)
        return f"{k} {h} {n}".encode()
    return baf.Client(threads=4, retries=1, base=s.SOURCES[m][1], opener=opener)


def value(b):
    """Heights with a low that goes north for even members, water that grows a little an hour (more for the north ones), 263.15 K at 700 mb."""
    k, h, n = (b.decode().split() + ["0"])[:3]
    h, n = int(h), 0 if n == "None" else int(n)
    north = n % 2 == 0
    return hole(43 if north else 35, -101) if k == "z5" and h >= 96 else 0 * LAT + {"z5": 5600., "p": h * (.002 if north else .001), "rain6": 1.27 if north else 2.54, "t7": 263.15, "t6": 258.15}[k]


for m in s.SINGLES:
    x = s.read(m, RUN, archive(m), value)
    check(x["lows"][72] is None and x["lows"][96] == [43, -101] and x["places"]["CLN"][96][0] == -10 and x["places"]["I70"][96][0] == -15, f"{m}: the low, 700 mb at Alta, 600 mb at the divide")
    check(x["places"]["CLN"][96][1] == round(24 * .002 * (1000 if m == "ecmwf" else 1) / 25.4, 2), f"{m}: the 24 hours' water, in inches")
    check(s.read(m, RUN, archive(m, gone=192), value) is None, f"{m}: a run whose last file isn't up waits")
g = s.read("gefs", RUN, archive("gefs"), value)
check([len(v) for v in g["lows"].values()] == [31] * 7 and s.ways(g["lows"][120]) == (31, 15, 16) and g["key"] == 96 and s.read("gefs", RUN, archive("gefs", gone=216), value) is None, "31 American members, or none")
check(g["water"]["Copper"][:2] == [.5, 1.] and set(g["water"]) == set(s.SNOW), "each member's water, ten times six hours of it")
e = s.read("ecmwf_ens", RUN, archive("ecmwf_ens"), value)
check(s.ways(e["lows"][96]) == (50, 25, 25) and e["key"] == 96, "50 European members, and the first morning with the most lows")
check(set(e["water"]) == set(s.SNOW) and e["water"]["Alta"][:2] == [round(60 * .001 * 1000 / 25.4, 3), round(60 * .002 * 1000 / 25.4, 3)], "each member's water from 36 hours before to 24 after, in member order")
check(s.read("ecmwf_ens", RUN, archive("ecmwf_ens", gone=216), value) is None, "and not before the hour after the last morning is up")

# --- the job and the page ---
with tempfile.TemporaryDirectory() as d:
    d, asked = pathlib.Path(d), []

    def reader(m, run_, client=None):
        asked.append((m, run_))
        if m == "gdps" and run_ == RUN:
            return None          # not up yet
        if m == "aifs":
            raise OSError("down")
        return s.read(m, run_, archive(m), value)
    s.run(d, NOW, reader)
    text = (d / "latest/setup_lows.md").read_text()
    check("European AI MISSING" in text and "Canadian 00z 1/10" in text and asked.count(("aifs", RUN)) == 1 and ("aifs", RUN - 12 * H) not in asked, "a source that is down is said and tried once; one not up yet stays on its older run")
    check("| Thu 1/14 5 am | 25 / 25 (of 50) | 15 / 16 (of 31) | South Dakota | missing | South Dakota | South Dakota |" in text, "how many go which way, morning by morning")
    check("| Tue 1/12 5 am | no low (of 50) | no low (of 31) | none | missing | none | none |" in text, "no low yet")
    check("European members: 25 south, 25 north, low at Thu 1/14 5 am, water Tue 1/12 5 pm to Fri 1/15 5 am." in text and '| Alta | 2.36" / 4.72" | 1.00" / 0.50" | the two disagree |' in text, "what each way brings in each ensemble, and what the two say together")
    check('| Thu 1/14 5 am | 1.89" / 0.00" / 0.00" | -10 / -10 / -10 C |' in text and "European / American / Canadian." in text, "four models' water and cold, without the one that is missing")
    check(not re.search("[—–]", text) and "never how much falls" in text, "no long dashes, and it says what it can't say")
    n = len(asked)
    s.run(d, NOW + H, reader)
    check(sorted(asked[n:]) == [("aifs", RUN), ("gdps", RUN)], "a stored run isn't read again; the two not in hand are asked for")
    lop = json.loads((d / "runs/lows_ecmwf_ens/2027011012.json").read_text())
    lop["lows"]["96"] = [[43, -101]] * 47 + [[35, -101]] * 3
    alone = s.page({"ecmwf_ens": (RUN, lop), "gefs": (RUN, json.loads((d / "runs/lows_gefs/2027011012.json").read_text()))}, NOW)
    check("European members: not split, 3 go south and 47 north (Thu 1/14 5 am)." in alone and '| Alta | 1.00" / 0.50" | clear: more on the southern track |' in alone, "three members are no group; the other ensemble stands alone")
    check("European members: their time has passed." in s.page({"ecmwf_ens": (RUN, lop)}, RUN + 97 * H), "nor a morning that has gone by")
    check("neither ensemble could be read" in s.page({"ecmwf": (RUN, json.loads((d / "runs/lows_ecmwf/2027011012.json").read_text()))}, NOW), "no ensemble at all")
    check("**OLD**" in s.page({"ecmwf_ens": (RUN, lop)}, RUN + 37 * H) and "MISSING" in s.page({}, NOW), "old and empty are said")
    s.run(d, NOW + 9 * 24 * H, lambda *_: None)
    check(not list(d.glob("runs/*/*")), "old runs are dropped after a week")

flow = (pathlib.Path(__file__).resolve().parent.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: Which way the low goes"):flow.index("- name: Past storms like")]
check("continue-on-error: true" in step and "timeout-minutes" in step and "pygrib" in step and "setup_lows.py run archive" in step and step.count("- name") == 1, "a step of the flow workflow, time-limited, never fatal")
print("setup_lows: all passed")
