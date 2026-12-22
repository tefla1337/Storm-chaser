#!/usr/bin/env python3
"""Tests for fetch_obs.py's time limits and partial failures, against a local server (run: python3 pipeline/test_fetch_obs.py)."""
import contextlib, io, json, pathlib, re, subprocess, sys, tempfile, threading, time
import datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_obs as fo

T = "766:UT:SNTL"
CFG = {"sites": [{"code": "CLN", "for": "Alta", "stations": [{"triplet": T, "name": "Snowbird", "elev_ft": 9170}]}]}
NOW = dt.datetime.now(dt.timezone(dt.timedelta(hours=-8)))   # one clock for every answer
mode, hits = {}, []      # request name -> "ok" | "body" (trickles) | "head" (headers trickle) | "502" | "404" | "empty"
                         # | "null" (every value null) | "no PREC" / "no SNWD" (the answer lacks that element)


def answer(name, m="ok"):
    if name == "stations":
        return [{"stationTriplet": T, "dataTimeZone": -8.0}]
    if name == "HOURLY":
        stamps = [(NOW - dt.timedelta(hours=h)).strftime("%Y-%m-%d %H:00") for h in range(190, 0, -1)]
    else:
        stamps = [str(NOW.date() - dt.timedelta(days=n)) for n in range(16, -1, -1)]
    return [{"stationTriplet": T, "data": [{"stationElement": {"elementCode": el},
             "values": [{"date": s, "value": None if m == "null" else 20 + i / 10} for i, s in enumerate(stamps)]}
             for el in fo.ELEMENTS if m != f"no {el}"]}]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urlparse(self.path)
        name = "stations" if u.path.endswith("stations") else parse_qs(u.query)["duration"][0]
        hits.append(name)
        m = mode.get(name, "ok")
        with contextlib.suppress(OSError):
            if m.isdigit():
                self.send_error(int(m))
            elif m in ("body", "head"):      # a byte every 50 ms: no single wait is ever long
                self.wfile.write(b"HTTP/1.0 200 OK\r\n" + (b"\r\n[" if m == "body" else b"X-Slow: "))
                while True:
                    self.wfile.write(b" ")
                    time.sleep(0.05)
            else:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps([] if m == "empty" else answer(name, m)).encode())


srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
API = f"http://127.0.0.1:{srv.server_port}"
fo.API, fo.REQUEST_S, fo.RETRY_WAIT_S = API, 0.5, 0.1


def get(name, budget=30):
    out, t = io.StringIO(), time.monotonic()
    with contextlib.redirect_stdout(out):
        got = fo.get_json("data", {"duration": name}, f"{name} data", time.monotonic() + budget)
    return got, out.getvalue(), time.monotonic() - t


# a trickling body, or trickling headers, is given up on, logged by name and retried
for m in ("body", "head"):
    mode["HOURLY"] = m
    hits.clear()
    got, log, took = get("HOURLY")
    assert got is None and hits == ["HOURLY"] * 3 and 1.5 < took < 5, (m, hits, took)
    assert log.count("HOURLY data: try") == 3 and "no complete answer" in log, log
# the budget ends the tries, however many are left
got, log, took = get("HOURLY", budget=0.7)
assert got is None and took < 1.5 and "no time left" in log, (took, log)
# a refusal (4xx) is not retried; a good answer comes back whole
mode["HOURLY"] = "404"
hits.clear()
assert get("HOURLY")[0] is None and hits == ["HOURLY"]
mode["HOURLY"] = "ok"
assert get("HOURLY")[0] == answer("HOURLY")

# the real limits leave the rest of the obs job at least 3 minutes
job = int(re.search(r"timeout-minutes: (\d+)", (HERE.parent / ".github/workflows/obs.yml").read_text()).group(1)) * 60
src = (HERE / "fetch_obs.py").read_text()
assert job - int(re.search(r"^BUDGET_S = (\d+)", src, re.M).group(1)) >= 180

# whole runs, each in its own process: it must exit by itself although hung threads remain
RUN = ("import sys; sys.path.insert(0, sys.argv.pop(1)); import fetch_obs as fo; "
       "fo.API, fo.REQUEST_S, fo.RETRY_WAIT_S, fo.BUDGET_S = sys.argv.pop(1), 1, 0.1, 6; fo.main()")
with tempfile.TemporaryDirectory() as tmp:
    root = pathlib.Path(tmp) / "archive"
    (pathlib.Path(tmp) / "cfg.json").write_text(json.dumps(CFG))

    def run(**m):
        mode.clear()
        mode.update(m)
        t = time.monotonic()
        p = subprocess.run([sys.executable, "-c", RUN, str(HERE), API, f"{tmp}/cfg.json", str(root)],
                           capture_output=True, text=True, timeout=60)
        assert p.returncode == 0, p.stderr
        assert time.monotonic() - t < 15, "the run outlived its budget"
        return p.stdout, {str(f.relative_to(root)): f.read_text() for f in sorted(root.rglob("*.*"))}

    log, good = run()
    assert "done: 1 stations" in log and len(good) == 2
    snap = json.loads(next(v for k, v in good.items() if k.startswith("daily")))["stations"][T]
    assert snap["as_of"] and len(snap["daily_water"]) == 16 and snap["water_24h"] > 0

    # DAILY or HOURLY lost, or answered (200) without a usable reading, while the others answer:
    # the good page and snapshot stay, byte for byte
    for name, missing in (("DAILY", "no PREC"), ("HOURLY", "no SNWD")):
        for m in ("body", "502", "empty", "null", missing):
            log, after = run(**{name: m})
            assert after == good, (name, m)
            assert f"no {name} data from AWDB; leaving the archive as it is" in log, log
            assert m not in ("body", "502") or log.count(f"{name} data: try") == 3, log

    # the station list lost: same numbers as with it (every station is at the default offset, -8)
    log, after = run(stations="body")
    assert log.count("stations: try") == 3 and "done: 1 stations" in log, log
    assert json.loads(next(v for k, v in after.items() if k.startswith("daily")))["stations"][T] == snap
print("fetch_obs: all tests passed")
