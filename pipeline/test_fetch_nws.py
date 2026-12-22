#!/usr/bin/env python3
"""Tests for fetch_nws.py (run: python3 pipeline/test_fetch_nws.py). No network.

Fixtures: pipeline/fixtures/nws/*_CLN.json, real api.weather.gov responses for Alta-Collins
(SLC 108,166) fetched 2026-12-17 02:31Z, trimmed to the fields the script reads.
"""
import copy, datetime as dt, io, json, os, pathlib, sys, tempfile, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
import fetch_nws as F

FIX = pathlib.Path(__file__).parent / "fixtures" / "nws"
POINTS = json.loads((FIX / "points_CLN.json").read_text())
GRID = json.loads((FIX / "grid_CLN.json").read_text())
FC = json.loads((FIX / "forecast_CLN.json").read_text())
CFG_ALL = json.loads((pathlib.Path(__file__).parent / "flow.json").read_text())
CFG = CFG_ALL["nws"]
SITE = next(s for s in CFG_ALL["sites"] if s["code"] == "CLN")
NOW = dt.datetime(2026, 12, 17, 2, 31, tzinfo=dt.timezone.utc)   # grid issued 18:31Z: 8 h old
F.SLEEP = lambda s: None


def close(a, b, tol=0.01):
    assert abs(a - b) <= tol, (a, b)


# 1. ISO-8601 durations, as the grid sends them
for s, h in [("PT1H", 1), ("PT3H", 3), ("PT6H", 6), ("P1D", 24), ("P1DT6H", 30), ("P2DT18H", 66),
             ("P4DT18H", 114), ("P7DT13H", 181), ("PT90M", 2), ("P1W", 168)]:
    assert F.duration_hours(s) == h, (s, F.duration_hours(s))
for bad in ("P", "PT", "3H", "PT3X", ""):
    try:
        F.duration_hours(bad)
        raise AssertionError(f"accepted {bad!r}")
    except ValueError:
        pass
t0, n = F.interval("2026-12-16T12:00:00+00:00/P2DT18H")
assert t0 == dt.datetime(2026, 12, 16, 12, tzinfo=dt.timezone.utc) and n == 66

# levels repeat over their interval; amounts are split evenly
lv = F.hourly({"uom": "wmoUnit:percent", "values": [{"validTime": "2026-12-16T12:00:00+00:00/P2DT18H", "value": 7}]})
assert len(lv) == 66 and set(lv.values()) == {7}
am = F.hourly({"uom": "wmoUnit:mm", "values": [{"validTime": "2026-12-21T12:00:00+00:00/PT6H", "value": 25.4}]},
              amount=True)
assert len(am) == 6 and all(abs(v - 1 / 6) < 1e-9 for v in am.values())

# 2. units: SI to °F, mph, in, ft; an unknown unit is an error, not a silent number
close(F.to_display("wmoUnit:degC", -15), 5.0)
close(F.to_display("wmoUnit:degC", 0), 32.0)
close(F.to_display("wmoUnit:km_h-1", 9.26), 5.754)
close(F.to_display("wmoUnit:m_s-1", 10), 22.369)
close(F.to_display("wmoUnit:mm", 81.28), 3.2)
close(F.to_display("wmoUnit:m", 2876.0928), 9436.0, 0.5)
assert F.to_display("wmoUnit:percent", 40) == 40 and F.to_display("wmoUnit:degC", None) is None
try:
    F.to_display("wmoUnit:furlong", 1)
    raise AssertionError("unknown unit accepted")
except ValueError:
    pass
assert F.compass(340) == "NNW" and F.compass(0) == "N" and F.compass(355) == "N" and F.compass(None) is None

# 3. the real grid, reduced (values checked by hand against the fixture)
d = F.reduce_site(("SLC", 108, 166), GRID["properties"], FC["properties"], CFG, NOW)
assert d["elev_ft"] == 9436 and d["update"] == "2026-12-16T18:31:23+00:00"
r0 = d["rows"][0]
assert r0["t"] == "2026-12-17T00:00Z"                  # the step under way (5 pm MST)
assert r0["sky"] == [6, 5]                             # the two 3 h sky blocks
assert (r0["t_lo_f"], r0["t_hi_f"]) == (11, 14)        # -11.67 / -10.0 degC
assert r0["qpf_in"] == 0 and r0["snow_in"] == 0
storm = next(r for r in d["rows"] if r["t"] == "2026-12-21T12:00Z")
assert storm["qpf_in"] == 0.21 and storm["snow_in"] == 3.2   # 5.33 mm, 81.28 mm in one 6 h block
assert storm["sky"] == [84, 84]                        # one PT6H sky value covers both halves
assert storm["wind_mph"] == 16                         # mean of 27.78 x3 h and 22.22 x3 h km/h
assert storm["wx"] and "snow" in storm["wx"]
assert len(d["periods"]) == CFG["periods"] and d["periods"][0]["name"] == "Tonight"

# hourly sky (as RIW, GJT and BOU issue it): each 3 h half is the mean of its hours, not its first hour
g = copy.deepcopy(GRID["properties"])
g["skyCover"]["values"] = [{"validTime": f"2026-12-17T{h:02d}:00:00+00:00/PT1H", "value": v}
                           for h, v in zip(range(6, 12), (4, 38, 53, 64, 62, 83))]   # GTFM, Dec 17 06-12Z
hs = next(r for r in F.reduce_site(("RIW", 37, 154), g, None, CFG, NOW)["rows"] if r["t"] == "2026-12-17T06:00Z")
assert hs["sky"] == [32, 70], hs["sky"]                # (4+38+53)/3, (64+62+83)/3; first hours would be 4/64

# a step whose 6 h QPF block is only half covered gives no amount, not a partial sum
g = copy.deepcopy(GRID["properties"])
for x in g["quantitativePrecipitation"]["values"]:
    if x["validTime"].startswith("2026-12-21T12:00"):
        x["validTime"] = "2026-12-21T12:00:00+00:00/PT3H"
g["quantitativePrecipitation"]["values"] = [x for x in g["quantitativePrecipitation"]["values"]
                                            if x["validTime"].split("/")[1] != "PT6H"
                                            or not x["validTime"].startswith("2026-12-21T12")]
part = next(r for r in F.reduce_site(("SLC", 108, 166), g, None, CFG, NOW)["rows"] if r["t"] == "2026-12-21T12:00Z")
assert part["qpf_in"] is None and part["snow_in"] == 3.2

# 4. missing fields: no snow level, no weather, a null value, no text forecast
g = copy.deepcopy(GRID["properties"])
del g["snowLevel"], g["weather"], g["elevation"]
g["skyCover"]["values"][4]["value"] = None
m = F.reduce_site(("SLC", 108, 166), g, None, CFG, NOW)
assert m["elev_ft"] is None and m["periods"] == [] and m["rows"]
assert all(r["snow_level_ft"] is None and r["wx"] == "" for r in m["rows"])
page = F.render(CFG, [SITE], {"CLN": m}, NOW)
assert "Snow lvl" not in page and "Weather" not in page            # empty columns dropped
assert "Text periods: not returned" in page and "cell" not in page.split("## CLN")[1].split("\n")[1]
assert "Sky %" in page and "–" in page                             # the null sky block shows as –


# 5. the STALE flag, set from the grid's issue time at our fetch time
def is_stale(now):
    dd = F.reduce_site(("SLC", 108, 166), GRID["properties"], FC["properties"], CFG, now)
    return "**STALE**" in F.render(CFG, [SITE], {"CLN": dd}, now)


assert not is_stale(NOW)                                            # 8 h old
assert not is_stale(dt.datetime(2026, 12, 17, 9, 0, tzinfo=dt.timezone.utc))   # 14.5 h
assert is_stale(dt.datetime(2026, 12, 17, 10, 0, tzinfo=dt.timezone.utc))      # 15.5 h > stale_hours
page = F.render(CFG, [SITE], {"CLN": d}, NOW)
assert "grid issued Wed 12/16 11:31 MT" in page and "fetched Wed 12/16 19:31 MT" in page
assert "SLC 108,166, cell 9,436 ft (site 9,485 ft)" in page
assert "- **Tonight**: Partly cloudy." in page                       # full text for the first periods
assert "- **Sunday Night**: " in page and "snow 3 to 5 in" in page   # later ones compact, amounts kept


# 6. run(): failed fetches keep the previous page; an older grid never replaces a newer one
def fake(grid_props, fc_props=None):
    def f(site, cfg, now, prev_cell):
        return F.reduce_site(("SLC", 108, 166), grid_props, fc_props, cfg, now)
    return f


cfg_one = dict(CFG_ALL, sites=[SITE])
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t)
    F.run(cfg_one, root, NOW, fetch=fake(GRID["properties"], FC["properties"]))
    good = (root / "latest" / "nws.md").read_text()
    man = json.loads((root / "manifest.json").read_text())["nws"]
    assert man["status"] == "ok" and man["sites"]["CLN"]["update"] == "2026-12-16T18:31:23+00:00"
    assert len(list((root / "runs" / "nws").glob("*.json"))) == 1

    later = NOW + dt.timedelta(hours=1)
    F.run(cfg_one, root, later, fetch=lambda *a: None)                  # every site fails
    assert (root / "latest" / "nws.md").read_text() == good             # page untouched
    man = json.loads((root / "manifest.json").read_text())["nws"]
    assert man["status"] == "failed" and man["fetched"] == NOW.isoformat(timespec="minutes")
    assert man["sites_missing"] == ["CLN"] and man["sites"]["CLN"]["fetched"] == NOW.isoformat(timespec="minutes")

    F.run(cfg_one, root, later, fetch=fake(GRID["properties"], FC["properties"]))   # same grid again
    assert len(list((root / "runs" / "nws").glob("*.json"))) == 1       # no duplicate run file

    old = copy.deepcopy(GRID["properties"])
    old["updateTime"] = "2026-12-16T09:00:00+00:00"                     # a cached older grid
    F.run(cfg_one, root, later + dt.timedelta(hours=1), fetch=fake(old))
    page = (root / "latest" / "nws.md").read_text()
    assert "grid issued Wed 12/16 11:31 MT" in page and "not refreshed this run** (served an older grid)" in page
    assert len(list((root / "runs" / "nws").glob("*.json"))) == 1

    new = copy.deepcopy(GRID["properties"])
    new["updateTime"] = "2026-12-17T03:10:00+00:00"
    F.run(cfg_one, root, later + dt.timedelta(hours=2), fetch=fake(new, FC["properties"]))
    assert len(list((root / "runs" / "nws").glob("*.json"))) == 2       # a new issue is saved

# two sites, one fails: the other refreshes, the failed one is carried with its own fetch time
two = [SITE, dict(SITE, code="XX", name="Other", target_m=None)]
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t)
    F.run(dict(CFG_ALL, sites=two), root, NOW, fetch=fake(GRID["properties"], FC["properties"]))
    later = NOW + dt.timedelta(hours=20)
    newer = copy.deepcopy(GRID["properties"])
    newer["updateTime"] = "2026-12-17T20:00:00+00:00"
    F.run(dict(CFG_ALL, sites=two), root, later,
          fetch=lambda s, *a: None if s["code"] == "XX" else fake(newer)(s, *a))
    page = (root / "latest" / "nws.md").read_text()
    xx = page.split("## XX")[1]
    assert "fetched Wed 12/16 19:31 MT" in xx and "not refreshed this run** (fetch failed)" in xx
    assert "**STALE**" not in xx                                    # 8 h old at its own fetch
    man = json.loads((root / "manifest.json").read_text())["nws"]
    assert man["sites_missing"] == ["XX"] and man["status"] == "ok"

    # over the time budget: no site is started; the manifest says which were missed
    hit = []
    F.run(dict(CFG_ALL, sites=two, nws=dict(CFG, budget_s=-1)), root, later + dt.timedelta(hours=1),
          fetch=lambda *a: hit.append(1))
    assert hit == [] and json.loads((root / "manifest.json").read_text())["nws"]["sites_missing"] == ["CLN", "XX"]

# one site raising (an unknown unit, a bad duration) fails only that site; its previous data is kept, marked
with tempfile.TemporaryDirectory() as t:
    root = pathlib.Path(t)
    F.run(dict(CFG_ALL, sites=two), root, NOW, fetch=fake(GRID["properties"], FC["properties"]))
    bad = copy.deepcopy(GRID["properties"])
    bad["temperature"]["uom"] = "wmoUnit:furlong"
    later = NOW + dt.timedelta(hours=2)
    F.run(dict(CFG_ALL, sites=two), root, later,
          fetch=lambda s, *a: fake(bad if s["code"] == "XX" else GRID["properties"])(s, *a))
    page = (root / "latest" / "nws.md").read_text()
    assert "not refreshed this run** (error: ValueError)" in page.split("## XX")[1]
    assert "fetched Wed 12/16 21:31 MT" in page.split("## CLN")[1].split("## XX")[0]
    man = json.loads((root / "manifest.json").read_text())["nws"]
    assert man["status"] == "ok" and man["sites_missing"] == ["XX"]


# the page's table holds the next 3 full days at both looks (SCAN.md Write, "Days line"): text periods carry no gusts
for day in (dt.date(2026, 12, 21), dt.date(2027, 3, 20)):          # standard and daylight time
    for clock in (dt.time(9), dt.time(10, 30), dt.time(17, 17)):
        at = dt.datetime.combine(day, clock, F.MT).astimezone(dt.timezone.utc)
        start = at.replace(hour=at.hour // 6 * 6, minute=0)        # the step under way
        rows = [dict(r0, t=(start + dt.timedelta(hours=6 * i)).strftime("%Y-%m-%dT%H:%MZ"), gust_mph=100 + i) for i in range(32)]
        page = F.render(CFG, [SITE], {"CLN": dict(d, rows=rows, fetched=at.isoformat())}, at)
        last = F.parse_time(rows[page.count("\n| ") - 2]["t"]) + dt.timedelta(hours=6)       # end of the last row; one header row
        assert last >= dt.datetime.combine(day + dt.timedelta(4), dt.time(0), F.MT), (day, clock, last)

# 7. fetch_site and get_json: retry on 5xx, stored cell when the point lookup fails
class Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


calls = []


def urlopen_factory(script):
    def urlopen(req, timeout=None):
        url = req.full_url
        calls.append(url)
        for key, outcomes in script.items():
            if key in url:
                o = outcomes.pop(0) if len(outcomes) > 1 else outcomes[0]
                if isinstance(o, int):
                    raise urllib.error.HTTPError(url, o, "x", {}, io.BytesIO(b""))
                assert req.headers["Accept"] == "application/geo+json" and "Storm-chaser" in req.headers["User-agent"]
                return Resp(json.dumps(o).encode())
        raise AssertionError(url)
    return urlopen


real = F.urllib.request.urlopen
F.DEADLINE = None
try:
    F.urllib.request.urlopen = urlopen_factory({"/points/": [POINTS], "/forecast": [503, 500, FC],
                                                "/gridpoints/": [GRID]})
    s = F.fetch_site(SITE, CFG, NOW, None)
    assert s["wfo"] == "SLC" and s["periods"] and sum("/forecast" in c for c in calls) == 3
    calls.clear()
    F.urllib.request.urlopen = urlopen_factory({"/points/": [404], "/gridpoints/": [GRID]})
    s = F.fetch_site(SITE, CFG, NOW, ("SLC", 108, 166))
    assert s["x"] == 108 and s["periods"] == []                          # forecast 404 → no text, grid kept
    assert F.fetch_site(SITE, CFG, NOW, None) is None                    # no lookup, no stored cell
    calls.clear()
    stale = copy.deepcopy(GRID)
    stale["properties"]["updateTime"] = "2026-12-15T00:00:00+00:00"
    F.urllib.request.urlopen = urlopen_factory({"/points/": [POINTS], "/forecast": [FC],
                                                "/gridpoints/": [stale, GRID]})
    s = F.fetch_site(SITE, CFG, NOW, None)
    assert s["update"] == "2026-12-16T18:31:23+00:00"                    # an old grid is fetched once more
    F.urllib.request.urlopen = urlopen_factory({"/points/": [500]})
    calls.clear()
    assert F.get_json("https://api.weather.gov/points/1,2", tries=3) is None and len(calls) == 3
    F.DEADLINE = 0                                                       # past the budget: one try only
    calls.clear()
    assert F.get_json("https://api.weather.gov/points/1,2", tries=3) is None and len(calls) == 1
finally:
    F.urllib.request.urlopen = real

print("fetch_nws: all tests pass")
