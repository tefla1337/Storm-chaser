#!/usr/bin/env python3
"""Tests for summit_wind.py (run: python3 pipeline/test_summit_wind.py; needs netCDF4). Feeds as printed Dec 23 2026, trimmed, in
pipeline/fixtures/summit/. No network."""
import csv
import datetime as dt
import gzip
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.error

sys.path.insert(0, os.path.dirname(__file__))
import netCDF4
import numpy as np
import summit_wind as S

UTC, H = dt.timezone.utc, dt.timedelta(hours=1)
FIX = pathlib.Path(__file__).parent / "fixtures" / "summit"
tmp = pathlib.Path(tempfile.mkdtemp())


def rows(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


# ---- wind: one NOAA file
T = dt.datetime(2026, 12, 20, 18, tzinfo=UTC)
FILL = np.float32(3.4028235e38)


def make_nc(path, obs):
    """obs: [(id, lat, lon, seconds after T, speed, gust, dir, kelvin, letters)], laid out as NOAA's file."""
    with netCDF4.Dataset(path, "w", format="NETCDF3_CLASSIC") as d:
        d.createDimension("recNum", None)
        d.createDimension("maxStaIdLen", 11)
        ids = np.array([list(o[0].encode().ljust(11, b"\0")) for o in obs], "u1").view("S1")
        d.createVariable("stationId", "S1", ("recNum", "maxStaIdLen"))[:] = ids
        for k, (name, typ) in enumerate((("latitude", "f4"), ("longitude", "f4"), ("observationTime", "f8"), ("windSpeed", "f4"),
                                         ("windGust", "f4"), ("windDir", "f4"), ("temperature", "f4")), 1):
            v = d.createVariable(name, typ, ("recNum",), fill_value=3.4028235e38)
            v.missing_value = np.array(-9999.0, typ)
            v[:] = [T.timestamp() + o[k] if name == "observationTime" else o[k] for o in obs]
        for k, name in enumerate(("windSpeedDD", "windDirDD")):
            d.createVariable(name, "S1", ("recNum",))[:] = np.array([o[8][k] for o in obs], "S1")


AMB, STORM, JHR = ((s, *S.STATIONS[s][3:5]) for s in ("AMB", "STORM", "JHR"))
nc = tmp / "h.nc"
make_nc(nc, [(*AMB, 0, 15.557, 22.039, 199.2, 272.372, "VV"),       # the real reading of Dec 20 2026 18z
             (*STORM, 300, 0.0, FILL, 0.0, -9999.0, "QV"),          # calm, no gust, no temperature
             (*JHR, 0, FILL, FILL, FILL, 270.0, "ZZ"),              # wind missing
             ("AMB", 47.0, -122.0, 60, 9, 9, 9, 280.0, "VV"),       # the same id somewhere else
             ("KXYZ", 40.0, -111.0, 0, 9, 9, 9, 280.0, "VV")])
got = S.parse_nc(nc)
assert [list(r.values()) for r in got] == [
    ["2026-12-20T18:00:00Z", "AMB", "34.8", "49.3", "199.2", "30.6", "VV"],
    ["2026-12-20T18:05:00Z", "STORM", "0.0", "", "0.0", "", "QV"],  # a real 0 stays 0; missing is empty, never 0
    ["2026-12-20T18:00:00Z", "JHR", "", "", "", "26.3", "ZZ"]], got


# ---- wind: one download
class Answer(io.BytesIO):
    def __init__(self, body, modified):
        super().__init__(body)
        self.headers = {"Last-Modified": f"{modified:%a, %d %b %Y %H:%M:%S GMT}"}


def served(body=None, age_h=46, code=None):
    def urlopen(req, timeout):
        assert req.full_url.endswith("/archive/2026/12/20/LDAD/mesonet/netCDF/20261220_1800.gz")
        if code:
            raise urllib.error.HTTPError(req.full_url, code, "", {}, None)
        return Answer(body, dt.datetime.now(UTC) - age_h * H)
    S.urllib.request.urlopen = urlopen
    return S.read_hour(T)


real_open, body = S.urllib.request.urlopen, gzip.compress(nc.read_bytes())
assert served(body) == ("ok", got, "")
assert served(body, age_h=1)[0] == "missing"                        # still being rewritten: not taken
assert served(code=404)[0] == "missing" and served(code=503)[0] == "failed"
assert served(body[:len(body) // 2])[0] == "failed"                 # a cut-off download is not an hour
S.urllib.request.urlopen = real_open

# ---- wind: merge, missed hours, cap
root, now = tmp / "a", T + 50 * H
S.apply_wind(root, {T: ("ok", got, ""), T - H: ("missing", [], ""), T - 2 * H: ("failed", [], "")}, now)
month, hours = root / "wind" / "2026-12.csv", root / "wind" / "hours.csv"
assert len(rows(month)) == 3 and [(r["status"], r["rows"]) for r in rows(hours)] == [("failed", "0"), ("missing", "0"), ("ok", "3")]
before = month.read_bytes(), hours.read_bytes()
S.apply_wind(root, {T: ("ok", got, "")}, now + 5 * H)
assert (month.read_bytes(), hours.read_bytes()) == before           # the same hour again changes nothing
S.apply_wind(root, {T: ("failed", [], ""), T - H: ("ok", [dict(got[0], time_utc="2026-12-20T17:00:00Z")], "")}, now + H)
assert [r["status"] for r in rows(hours)] == ["failed", "ok", "ok"]  # a held hour is never downgraded; a missed one is filled
assert [r["time_utc"][11:16] for r in rows(month)] == ["17:00", "18:00", "18:00", "18:05"]

S.START = T - 100 * H
held = rows(hours)
assert S.wanted(held, now, 3) == [T - 2 * H, T - 3 * H, T - 4 * H]  # newest first, skips held, asks again for the failed one, capped
assert S.wanted(held, now, 500)[-1] == S.START
assert S.wanted([], now - 200 * H, 30) == []                        # nothing before START unless asked for
late = T + 50 * H + dt.timedelta(days=S.RETRY_DAYS - 3)
assert T - 2 * H in S.wanted(held, late, 999) and T - 2 * H not in S.wanted(held, late + 48 * H, 999)   # in the end it gives up
a, b = S.hour_arg("2026-12-01"), S.hour_arg("2026-12-02T00")
assert S.wanted([], now, 999, a, b, 6) == [b - k * 6 * H for k in range(5)]
assert S.wanted(held, late + 48 * H, 999, T - 2 * H, T) == [T - 2 * H]    # asked for by hand: tried again whatever its age
assert S.wanted([], now, 999, T, T + 90 * H) == [T]                 # never an hour the archive cannot have yet

# due: about once a day; a fill of old hours does not count; nothing left to read is not due
at = now + H
assert not S.wind_due(root, at + (S.MIN_AGE_H - 1) * H) and S.wind_due(root, at + S.MIN_AGE_H * H)
S.apply_wind(tmp / "b", {T - 240 * H: ("ok", got, "")}, now)
assert S.wind_due(tmp / "b", now)
S.START = now
assert not S.wind_due(tmp / "none", now)


class Pool:
    def map(self, f, batch):
        asked.extend(batch)
        return [("failed" if t < T else "ok", [], "") for t in batch]


asked = []
out = S.read_hours([T + 2 * H, T + H, T, T - H, T - 2 * H, T - 3 * H, T - 4 * H], Pool())
assert len(out) == len(asked) == 6                                  # a whole handful failed: stop, keep what was read

# ---- lifts
FILES = {"Winter Park": "winterpark.json", "Steamboat": "steamboat.json", "A-Basin": "abasin.json", "Jackson": "jackson.json",
         "Copper": "copper.json", "Snowbird": "copper.json", "Alta": "alta.html"}
URLS = {S.SOURCES[r][0]: (FIX / f).read_text() for r, f in FILES.items()}


def looks(**changed):
    return {r: S.look(r, lambda url: changed.get(r, URLS[url])) for r in S.SOURCES}


t1 = dt.datetime(2026, 12, 23, 21, 0, tzinfo=UTC)
L = tmp / "l"
S.apply_lifts(L, looks(), t1)
sens, stat, log = L / "lifts/sensors-2026-12.csv", L / "lifts/status-2026-12.csv", L / "lifts/log.csv"
assert [r["status"] for r in rows(log)] == ["ok"] * 7, rows(log)
s = {(r["resort"], r["sensor"]): (r["mph"], r["gust_mph"], r["dir"], r["temp_f"]) for r in rows(sens)}
assert len(s) == 16 and s["Winter Park", "Eagle Wind"] == ("28", "42", "N", "-11") and s["Steamboat", "Storm Peak"] == ("28", "39", "W", "-8")
assert s["Winter Park", "Mary Jane"] == ("", "", "", "0") and s["Steamboat", "Mid-Mountain"][1] == ""       # "--" is empty; 0 is 0
assert s["Jackson", "Tram Summit (Current)"] == ("0", "", "", "-8") and s["Jackson", "Base (Current)"][0] == ""
st = {(r["resort"], r["lift"]): r["status"] for r in rows(stat)}
assert st["Jackson", "Teton Quad"] == "OPEN" and st["Alta", "Collins"] == "open" and st["Copper", "Mountain Chief"] == "closed"
n = len(rows(stat))

S.apply_lifts(L, looks(), t1)                                       # the same look twice (a retried push) adds nothing
assert len(rows(log)) == 7 and len(rows(sens)) == 16
S.apply_lifts(L, looks(), t1 + H)                                   # nothing changed: no status row, but the look is logged
assert len(rows(stat)) == n and len(rows(log)) == 14 and len(rows(sens)) == 32

# one lift changes, one feed breaks, one lift leaves its feed; the month turns
alta = URLS[S.SOURCES["Alta"][0]].replace('"name": "Collins", "open": true', '"name": "Collins", "open": false')
assert alta != URLS[S.SOURCES["Alta"][0]]
fewer = json.dumps(json.loads(URLS[S.SOURCES["Copper"][0]])[1:])
jan = dt.datetime(2027, 1, 1, tzinfo=UTC)
S.apply_lifts(L, looks(Alta=alta, Copper=fewer, Jackson="<html>down</html>"), jan)
new = [tuple(r[k] for k in ("resort", "lift", "status")) for r in rows(L / "lifts/status-2027-01.csv")]
assert new == [("Copper", "Easy Rider", S.GONE), ("Alta", "Collins", "closed")], new
assert {r["resort"]: r["status"] for r in rows(log)[-7:]} == dict.fromkeys(S.SOURCES, "ok") | {"Jackson": "failed"}
S.apply_lifts(L, looks(Alta=alta, Copper=fewer), jan + H)           # back again, unchanged: still nothing new
assert len(rows(L / "lifts/status-2027-01.csv")) == 2

# a feed that answers with something else fails; it is never saved as empty
for resort, text in (("Winter Park", URLS[S.SOURCES["Steamboat"][0]]), ("Copper", "[]"), ("Alta", "<html></html>"),
                     ("Alta", alta.replace("false", '"no"')), ("Jackson", URLS[S.SOURCES["Jackson"][0]].replace("MPH", "KPH")),
                     ("Snowbird", '{"error": "x"}')):
    assert "feed changed" in (S.look(resort, lambda url: text)["error"] or ""), (resort, text[:60])
# an odd or missing sensor is stored empty; the lift status beside it, which nobody else keeps, is still saved
for a, b in (('"WindStrengthMph": 28', '"WindStrengthMph": "calm"'), ('"Name": "Storm Peak"', '"Name": "--"')):
    text = URLS[S.SOURCES["Steamboat"][0]]
    assert a in text
    odd, good = S.look("Steamboat", lambda url: text.replace(a, b)), S.look("Steamboat", lambda url: text)
    assert odd["error"] is None and odd["lifts"] == good["lifts"] and odd["sensors"] != good["sensors"]


def down(url):
    raise S.FetchError("HTTP 500")


assert S.look("Alta", down)["error"] == "fetch: HTTP 500"
twins = json.dumps([{"id": i, "name": "Gem", "status": "open", "updated": 1} for i in "ab"])
assert set(S.look("Copper", lambda url: twins)["lifts"]) == {"Gem [a]", "Gem [b]"}

assert S.lifts_due(tmp / "none", t1, 50)
assert not S.lifts_due(L, jan + H + 49 * dt.timedelta(minutes=1), 50) and S.lifts_due(L, jan + H + 50 * dt.timedelta(minutes=1), 50)

# the command: a failed feed is logged and warned about, and the others are saved
S.fetch, S.time.sleep = (lambda url, timeout=40: "gone" if "alta.com" in url else URLS[url]), lambda s: None
assert S.main(["lifts", "--out", str(tmp / "cmd")]) == 0          # a warning, not a red run every hour
assert [r["resort"] for r in rows(tmp / "cmd/lifts/log.csv") if r["status"] == "failed"] == ["Alta"] and rows(next((tmp / "cmd/lifts").glob("sens*")))

# ---- publish: the branch starts from nothing, then two checkouts of it push over each other and both keep their rows
def git(*a):
    subprocess.run(["git", *map(str, a)], check=True, capture_output=True)


origin = tmp / "origin.git"
git("init", "-q", "--bare", origin)
one, two = tmp / "one", tmp / "two"
for d in (one, two):
    git("init", "-q", "-b", S.BRANCH, d)
    git("-C", d, "remote", "add", "origin", origin)
    git("-C", d, "config", "user.name", "t")
    git("-C", d, "config", "user.email", "t@t")
    git("-C", d, "config", "commit.gpgsign", "false")
S.publish(one, lambda r: S.apply_lifts(r, looks(), t1), "lifts")
racing = []


def wind(r):
    if not racing:                                                  # the lift job pushes while the wind job is at work
        racing.append(1)
        S.publish(one, lambda q: S.apply_lifts(q, looks(), t1 + H), "lifts again")
    S.apply_wind(r, {T: ("ok", got, "")}, now)


S.publish(two, wind, "wind")
git("clone", "-q", "--branch", S.BRANCH, origin, tmp / "check")
assert len(rows(tmp / "check/lifts/log.csv")) == 14 and len(rows(tmp / "check/wind/2026-12.csv")) == 3
assert "storm maps" in (tmp / "check/README.md").read_text() and (tmp / "check/README.md").read_text().count("\n| ") == len(S.STATIONS) + 1
count = subprocess.run(["git", "-C", tmp / "check", "rev-list", "--count", "HEAD"], capture_output=True, text=True).stdout.strip()
assert count == "3"                                                 # nothing was forced away

# the workflow follows the flow job by its exact name, and never forces a push
wf = pathlib.Path(__file__).parents[1] / ".github" / "workflows"
name = re.search(r"^name: (.+)$", (wf / "flow.yml").read_text(), re.M)[1]
assert f'workflows: ["{name}"]' in (wf / "summit_wind.yml").read_text() and "--force" not in (wf / "summit_wind.yml").read_text()
print("summit_wind: all tests pass")
