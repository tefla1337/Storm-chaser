#!/usr/bin/env python3
"""Checks for the weather setup table (setup_table.py). Invented data only; no network, no pytest.
Run: python3 pipeline/test_setup_table.py   (exits 1 on the first failure)"""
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
import setup_table as s  # noqa: E402


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
RUN, NOW = dt.datetime(2027, 1, 10, 12, tzinfo=UTC), dt.datetime(2027, 1, 10, 20, tzinfo=UTC)
lat, lon = s.grid()
LAT, LON = np.meshgrid(lat, lon, indexing="ij")
ALTA, JACKSON = s.PLACES["CLN"][1:3], s.PLACES["JHRV"][1:3]
MI = s.MILES * np.cos(np.radians(ALTA[0]))


# --- reading: the right bytes of the right files, whole or not at all ---
def archive(model, gone=(), short=()):
    """A client on an invented archive: records of ten bytes, named by field and hour, with others nobody asked for between them."""
    def opener(req):
        name, rng = req.full_url.removeprefix(s.MODELS[model][1] + "/"), req.get_header("Range")
        h = int(re.search(r"-(\d+)h-|\.f(\d+)", name)[1] or re.search(r"\.f(\d+)", name)[1])
        if h in gone:
            raise baf.urllib.error.HTTPError(name, 404, "", {}, None)
        names = ["zz", *(k for k in s.FIELDS if k not in short), "yy"]
        if name.endswith("index"):
            f = {**s.FIELDS, "zz": ("u", "", 850), "yy": ("tcwv", "", None)}
            return "\n".join(json.dumps({"param": f[k][0], **({"levelist": str(f[k][2])} if f[k][2] else {}), "_offset": 10 * i, "_length": 10}) for i, k in enumerate(names)).encode()
        if name.endswith("idx"):
            f = {**{k: (v[1], f"{v[2]} mb", f"{h} hour fcst") for k, v in s.FIELDS.items()}, "p": ("APCP", "surface", f"0-{h // 24} day acc fcst" if h % 24 == 0 else f"0-{h} hour acc fcst"), "zz": ("APCP", "surface", f"{h - 6}-{h} hour acc fcst"), "yy": ("UGRD", "850 mb", f"{h} hour fcst")}
            return "\n".join(f"{i + 1}:{10 * i}:d=2027011012:{':'.join(f[k])}:" for i, k in enumerate(names)).encode()
        a, b = rng.removeprefix("bytes=").split("-")
        assert int(b) - int(a) == 9
        return f"{names[int(a) // 10]} {h}".encode()
    return baf.Client(threads=4, retries=1, base=s.MODELS[model][1], opener=opener)


for m in s.MODELS:
    x = s.read(m, RUN, archive(m), value=lambda b: np.array([float(b.split()[1])]) if b.startswith(b"p ") else b.decode())
    check(set(x) == set(s.HOURS) and all(x[h][k] == f"{k} {h}" for h in s.HOURS for k in s.FIELDS if k != "p"), f"{m}: every field of every hour, and nothing else")
    check(all(x[h]["p"] == h * (1000 if m == "ecmwf" else 1) for h in s.HOURS), f"{m}: water since the run began, in mm")
    check(s.read(m, RUN, archive(m, gone=(168,)), value=len) is None, f"{m}: a run whose last file isn't up waits")
    try:
        s.read(m, RUN, archive(m, short=("r5",)), value=len)
        check(False, f"{m}: a file without a field")
    except RuntimeError as e:
        check("r5" in str(e), f"{m}: a file without one of the fields is said, not guessed")

check({k: v[2] for k, v in s.FIELDS.items()} == {"z5": 500, "u2": 250, "v2": 250, "u7": 700, "v7": 700, "t7": 700, "r7": 700, "r5": 500, "u6": 600, "v6": 600, "t6": 600, "p": None}, "every field at its own height")


class Message(dict):
    """A whole-world grid that holds 1000 times its latitude plus its longitude, 0 to 360."""
    def __init__(self, step, first):
        super().__init__(iDirectionIncrementInDegrees=step, latitudeOfFirstGridPointInDegrees=90, longitudeOfFirstGridPointInDegrees=first)
        self.values = 1000 * (90 - step * np.arange(round(180 / step) + 1))[:, None] + (first + step * np.arange(round(360 / step))) % 360


for step, first in ((.25, 180), (.5, 0)):          # as the European and the American files are laid out
    sys.modules["pygrib"] = types.SimpleNamespace(fromstring=lambda b, m=Message(step, first): m)
    v = s.west(b"")
    check(v.shape == LAT.shape and np.allclose(v, 1000 * LAT + LON % 360), f"the West out of a {step} degree world, north first, west first")
del sys.modules["pygrib"]

# --- what the maps show ---
check(abs(s.at(LAT * 10 + LON, *JACKSON) - (JACKSON[0] * 10 + JACKSON[1])) < 1e-6, "a place's value, between the points round it")
wave = lambda west: 5600 + 8 * (LAT - 40) * -1 + 120 * np.cos((LON - (ALTA[1] - west)) / 20 * np.pi + np.pi)          # noqa: E731
check(abs(s.trough(wave(10), *ALTA) + 10 * MI) < 40 and abs(s.trough(wave(-4), *ALTA) - 4 * MI) < 40 and abs(s.trough(wave(0), *ALTA)) < 40, "the trough's miles, west below zero")
check(s.trough(5600 - 8 * (LAT - 40), *ALTA) is None and s.trough(5600 + 10 * np.cos(LON / 4), *ALTA) is None, "a flat flow, or ripples, have none")
hole = lambda la, lo, deep: wave(60) * 0 + 5600 - deep * np.exp(-((LAT - la) ** 2 + ((LON - lo) * .77) ** 2) / 8)          # noqa: E731
p = s.low(hole(37, -116, 80), *ALTA)
check(p[2:4] == [37, -116] and abs(p[0] - np.hypot(3.577 * s.MILES, 4.362 * s.MILES * np.cos(np.radians(38.8)))) < 5 and s.compass(p[1]) == "SW", "a closed low: how far, which way, where")
check(s.low(hole(37, -116, 8), *ALTA) is None and s.low(hole(37, -135, 80), *ALTA) is None, "not a dent, and not one 1,200 miles off")
blow = lambda at, kt: (kt / s.KT) * np.exp(-((LAT - at) / 3) ** 2)          # noqa: E731
j = s.jet(blow(36, 120), 0 * LAT, *ALTA)
two = lambda a, b: s.jet(blow(36, a) + blow(50, b), 0 * LAT, *ALTA)          # noqa: E731
check(two(100, 110)[1] < 0 and two(80, 110)[1] > 0, "of two jets about as strong, the nearer; else the stronger")
check(two(66, 75)[0] == 75, "a jet under 70 knots gives way to one over it")
check(j == [120, round(-4.577 * s.MILES)] and s.jet(blow(47, 90), 0 * LAT, *ALTA)[1] > 0, "the jet's strength and its side")


def world(t7=-8., r7=95, r5=80, wet=0., kt=20., west=10, hole_at=None, deep=80):
    """{hour: fields} of a run that is the same all week but for its water; 600 mb is 5 C colder and blows from the north."""
    x = {}
    for h in s.HOURS:
        z = wave(west) if hole_at is None else hole(*hole_at, deep)
        x[h] = {"z5": z, "u2": blow(36, 120), "v2": 0 * LAT, "u7": 0 * LAT + kt / s.KT, "v7": 0 * LAT, "t7": 0 * LAT + 273.15 + t7, "r7": 0 * LAT + r7, "r5": 0 * LAT + r5,
                "u6": 0 * LAT, "v6": 0 * LAT - kt / s.KT, "t6": 0 * LAT + 268.15 + t7, "p": 0 * LAT + wet * 25.4 * h / 12}
    return x


r = s.reduce(world(wet=.2))
check(all(len(v) == len(s.HOURS) and all(abs(q["in"] - .2) < .011 for q in v) for v in r.values()), "water by the 12 hours, not since the run began")
check((r["CLN"][0]["dir"], r["CLN"][0]["kt"], r["CLN"][0]["c"]) == (270, 20, -8.0) and (r["I70"][0]["dir"], r["I70"][0]["c"]) == (0, -13.0), "700 mb at Alta and Jackson, 600 mb at the divide")
check([s.reduce(world(r7=a, r5=b))["CLN"][0]["moist"] for a, b in ((86, 71), (86, 69), (84, 90))] == ["deep", "low", "dry"], "deep, low or dry")

# --- where two runs part ---
a, b = (s.reduce(world(west=w, wet=.2, t7=t))["CLN"][3] for w, t in ((10, -4.), (15, -9.)))
check(s.apart(a, b, 200) == f"trough {s.ten(a['trough'] - b['trough'])} farther east, 5 C warmer" and "west" in s.apart(b, a, 200) and "colder" in s.apart(b, a, 200), "how the first differs from the second")
check(s.apart(a, a, 200) == "" and s.apart(a, a | {"c": a["c"] - 3.9}, 200) == "" and s.apart(a, a | {"trough": a["trough"] - 900}, 200) == "", "nothing small, and not another trough")
p, q = (s.reduce(world(hole_at=h))["CLN"][3] for h in ((37, -116), (37, -111)))
check(s.apart(a, a | {"in": .1}, 200) == "much wetter" and s.apart(a | {"in": .1}, a, 200) == "much drier" and s.apart(a | {"in": .19}, a | {"in": .05}, 200) == "", "twice the water, once there is some")
check(re.fullmatch(r"low 2\d0 mi farther W", s.apart(p, q, 200)) and s.apart(p, a | {"trough": None, "c": p["c"], "in": p["in"]}, 200) == "a closed low", "the low's place, or that only one has it")
rows = {RUN + 12 * k * H: a | {"in": .2 if k == 4 else 0.} for k in range(1, 9)}
other = {t: x | {"c": x["c"] - 6} for t, x in rows.items()}
check([t for t in rows if s.when(t, 0) in s.differ(rows, other, 200, NOW)] == [RUN + 36 * H, RUN + 48 * H], "only from 12 hours before the snow to its end")

# --- the job and the page ---
with tempfile.TemporaryDirectory() as d:
    d, asked = pathlib.Path(d), []

    def reader(m, run_):
        asked.append((m, run_))
        if m == "gfs" and run_ == RUN:
            return None          # not up yet
        return world(wet=.2, t7=-8 if m == "ecmwf" else -13, west=10 if run_ == RUN else 14)
    s.run(d, NOW - 24 * H, reader)
    s.run(d, NOW, reader)
    text, n = (d / "latest/setup.md").read_text(), len(asked)
    check((d / "runs/setup_ecmwf/2027011012.json").exists() and (d / "runs/setup_gfs/2027011000.json").exists() and not list(d.glob("runs/*/*.tmp")), "the newest run that is up is kept, by model")
    check("European 12z 1/10; American 00z 1/10." in text and "MISSING" not in text and "OLD" not in text, "the page says which runs")
    check("5 C warmer" in text and "**What moved in the European** since 12z 1/9:" in text and "farther east" in text.split("What moved in the European")[1], "where the two part, and what moved in a day")
    check(text.count("\n## ") == 3 and "Wind and cold at 600 mb" in text.split("## The I-70")[1] and "| Sun 1/10 5 pm |" in text and "| Sun 1/10 5 am |" not in text, "three places, from now on, in Mountain time")
    check("—" not in text and "–" not in text, "no long dashes")
    s.run(d, NOW + H, lambda m, r_: asked.append((m, r_)))
    check([q for q in asked[n:]] == [("gfs", RUN)], "a stored run isn't read again; one not up is asked for")
    s.run(d, NOW + 12 * H, lambda m, r_: world(wet=.2) if m == "ecmwf" else None)
    late = (d / "latest/setup.md").read_text()
    check(late.count("| Sun 1/17 5 pm, European only |") == 3 and "| Sun 1/17 5 am, European only |" in late and "| Sat 1/16 5 pm |" in late, "times only one model reaches are shown, and say so")
    s.run(d, NOW + 47 * H, lambda *_: None)
    check("**OLD**" in (d / "latest/setup.md").read_text(), "an old run is called old")

    def broken(m, _):
        asked.append(m)
        raise OSError("down")
    asked.clear()
    s.run(d, NOW + 9 * 24 * H, broken)
    check(asked == ["ecmwf", "gfs"], "one try each when an archive is down, then the page")
    check("MISSING" in (d / "latest/setup.md").read_text() and not list(d.glob("runs/*/*.json")), "nothing to read: said, and old runs are dropped after a week")
with tempfile.TemporaryDirectory() as d:
    d, asked, seen = pathlib.Path(d), [], []

    def reader(m, run_):
        asked.append((m, run_))
        seen.append((d / "latest/setup.md").exists())
        return world()
    s.run(d, NOW, reader)
    check(asked == [("ecmwf", RUN), ("ecmwf", RUN - 24 * H), ("gfs", RUN), ("gfs", RUN - 24 * H)] and "**What moved in the European** since" in (d / "latest/setup.md").read_text(), "on the first day the run a day older is read too, and what moved is there")
    check(all(seen), "a page is there before the first read")
    s.run(d, NOW + H, reader)
    check(len(asked) == 4, "and nothing is read twice")

# --- where it runs ---
flow = (pathlib.Path(__file__).resolve().parent.parent / ".github/workflows/flow.yml").read_text()
step = flow[flow.index("- name: The weather setup"):flow.index("- name: Which way the low goes")]
check("continue-on-error: true" in step and "timeout-minutes" in step and "pygrib" in step and "setup_table.py run archive" in step and step.count("- name") == 1, "a step of the flow workflow, time-limited, never fatal")
print("setup_table: all passed")
