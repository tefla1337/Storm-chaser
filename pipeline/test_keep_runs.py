#!/usr/bin/env python3
"""Tests for keep_runs.py (run: python3 pipeline/test_keep_runs.py)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from keep_runs import keep, keep_snow15, keep_text


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write(text)


with tempfile.TemporaryDirectory() as t:
    flow, arch = os.path.join(t, "flow"), os.path.join(t, "arch")
    w(f"{flow}/runs/a/2026121500.json", '{"run": 1}')
    w(f"{flow}/runs/a/2026121506.json", '{"run": 2}')
    w(f"{flow}/runs/nbm/202612150600.json", '{"n": 1}')
    w(f"{flow}/latest/summary.md", "not a run")
    assert keep(flow, arch) == {"seen": 3, "added": 3, "replaced": 0, "unreadable": 0}
    assert not os.path.exists(f"{arch}/latest")                      # only runs/ is kept
    assert keep(flow, arch)["added"] == 0                            # second pass adds nothing
    os.remove(f"{flow}/runs/a/2026121500.json")                      # flow prunes after 7 days
    keep(flow, arch)
    assert json.load(open(f"{arch}/runs/a/2026121500.json")) == {"run": 1}   # the archive never deletes
    w(f"{flow}/runs/a/2026121506.json", '{"run": 2, "own_until": "x"}')       # flow rewrote a run
    assert keep(flow, arch)["replaced"] == 1
    w(f"{flow}/runs/a/2026121506.json", '{"run": 2, "own_')                    # truncated file
    r = keep(flow, arch)
    assert r["unreadable"] == 1 and r["replaced"] == 0
    assert json.load(open(f"{arch}/runs/a/2026121506.json"))["own_until"] == "x"  # good copy survives
    assert keep(os.path.join(t, "empty"), arch)["seen"] == 0         # caller exits 1 on this
print("keep_runs: all tests pass")


def text_run(run, extra=0.0, short=False):
    times = ["2026-12-15T06:00Z", "2026-12-15T12:00Z"]
    rows = {k: [0.0, 1.0 + extra] for k in ("Min", "P10", "P25", "P50", "P75", "P90", "Max")}
    if short:
        rows["P50"] = [0.0]
    tabs = {t: {"times": times, "rows": rows} for t in ("water_total", "snow_total", "water_6h", "snow_6h", "slr", "wetbulb_ft")}
    return json.dumps({"run": run, "point": "p", "tables": tabs})


# Utah Snow Ensemble text runs (Dec 17 2026): plumes text/alta/ -> utah/alta/, append-only, first copy kept.
with tempfile.TemporaryDirectory() as t:
    pl, arch = os.path.join(t, "plumes"), os.path.join(t, "arch")
    w(f"{pl}/text/alta/2026121500.json", text_run("2026121500"))
    w(f"{pl}/text/alta/2026121512.json", text_run("2026121512"))
    w(f"{pl}/text/lake/2026121500.txt", "lake text")
    assert keep_text(pl, arch) == {"seen": 2, "added": 2, "same": 0, "differs": 0, "unreadable": 0}
    assert not os.path.exists(f"{arch}/utah/lake") and not os.path.exists(f"{arch}/text")   # Alta's runs only
    assert keep_text(pl, arch)["added"] == 0 and keep_text(pl, arch)["same"] == 2          # idempotent
    os.remove(f"{pl}/text/alta/2026121500.json")                                           # plumes prunes at 7 days
    keep_text(pl, arch)
    assert json.load(open(f"{arch}/utah/alta/2026121500.json"))["run"] == "2026121500"     # the archive never deletes
    w(f"{pl}/text/alta/2026121512.json", text_run("2026121512", extra=2.0))               # the page rewrote a run
    r = keep_text(pl, arch)
    assert r["differs"] == 1 and r["added"] == 0
    assert json.load(open(f"{arch}/utah/alta/2026121512.json"))["tables"]["snow_total"]["rows"]["P50"][1] == 1.0  # first copy kept
    w(f"{pl}/text/alta/2026121600.json", text_run("2026121600")[:-5])                     # truncated
    w(f"{pl}/text/alta/2026121612.json", text_run("2026121600"))                          # run is not the file name
    w(f"{pl}/text/alta/2026121700.json", text_run("2026121700", short=True))              # a row shorter than its times
    r = keep_text(pl, arch)
    assert r["unreadable"] == 3 and r["added"] == 0
    assert not os.path.exists(f"{arch}/utah/alta/2026121600.json")
    assert keep_text(os.path.join(t, "none"), arch)["seen"] == 0                           # no plumes checkout: nothing, no error
print("keep_runs: Utah text tests pass")


# The ensemble runs behind the app's 15-day snow (Dec 24 2026): radar.json -> snow15/<model>/<run>.json, first copy kept.
with tempfile.TemporaryDirectory() as t:
    r = {"raised": {"CLN": {"European AI": 2.76, "European deterministic": 2.15}}, "single": {"run": "2026-12-24T12:00Z", "sum": {"CLN": [0, 3]}},
         "water": {"European AI": {"2026-12-24T12:00Z": {"CLN": [0, 21]}, "2026-12-24T00:00Z": {"CLN": [0, 2]}}},
         "runs": {"European AI": {"2026-12-24T12:00Z": {"CLN": [[0, 12], [0, 40]]}, "2026-12-24T00:00Z": {"CLN": [[0, 1], [0, 2]]}}}}
    w(f"{t}/radar.json", json.dumps(r))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 3 and keep_snow15(f"{t}/radar.json", f"{t}/arch") == 0
    kept = lambda p: json.load(open(f"{t}/arch/snow15/{p}.json"))
    assert kept("european-ai/2026122412") == {"run": "2026-12-24T12:00Z", "model": "European AI", "raised": {"CLN": 2.76}, "every_h": 6, "sum": {"CLN": [[0, 12], [0, 40]]}, "water": {"CLN": [0, 21]}}        # a run from before the temperature was saved has none
    assert kept("european-deterministic/2026122412")["sum"] == {"CLN": [[0, 30]]}
    r["runs"]["European AI"]["2026-12-23T12:00Z"] = r["water"]["European AI"]["2026-12-23T12:00Z"] = {"CLN": [[0, 1]]}
    w(f"{t}/radar.json", json.dumps(r | {"single": None, "trim": {"CLN": .9, "JHRV": 1}, "bend": {"CLN": [[-20, -7], [1, 2]]}}))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 1 and kept("european-ai/2026122312")["trim"] == {"CLN": .9} and kept("european-ai/2026122312")["bend"] == {"CLN": [[-20, -7], [1, 2]]}
    heat = {"European AI": {"2026-12-23T00:00Z": {"CLN": [-83], "JHRV": [-120]}}}
    r["runs"]["European AI"]["2026-12-23T00:00Z"] = r["water"]["European AI"]["2026-12-23T00:00Z"] = {"CLN": [[0, 1]]}
    w(f"{t}/radar.json", json.dumps(r | {"crest": heat}))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 1 and kept("european-ai/2026122300")["crest"] == heat["European AI"]["2026-12-23T00:00Z"] and "crest" not in kept("european-ai/2026122312")
    r["runs"]["European AI"]["2026-12-24T12:00Z"]["CLN"][0][1] = 99
    w(f"{t}/radar.json", json.dumps(r | {"single": None}))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 0 and kept("european-ai/2026122412")["sum"]["CLN"][0] == [0, 12]
    # our own early read is never kept: Open-Meteo's copy of that run comes later, and the first copy would have stayed for good
    mine = r | {"raised": {"CLN": {"European": 3.05}}, "single": None, "runs": {"European": {"2026-12-24T12:00Z": {"CLN": [[0, 5]]}, "2026-12-24T00:00Z": {"CLN": [[0, 6]]}}}, "water": {}}
    w(f"{t}/radar.json", json.dumps(mine | {"early": "2026-12-24T12:00Z"}))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 1 and os.listdir(f"{t}/arch/snow15/european") == ["2026122400.json"]
    mine["runs"]["European"]["2026-12-24T12:00Z"] = {"CLN": [[0, 7]]}
    w(f"{t}/radar.json", json.dumps(mine | {"early": None}))
    assert keep_snow15(f"{t}/radar.json", f"{t}/arch") == 1 and kept("european/2026122412")["sum"] == {"CLN": [[0, 7]]}
    del r["raised"]["CLN"]["European AI"]                            # a factor that isn't there: an error, and nothing half written
    r["runs"]["European AI"]["2026-12-25T00:00Z"] = r["water"]["European AI"]["2026-12-25T00:00Z"] = {"CLN": [[0, 1]]}
    w(f"{t}/radar.json", json.dumps(r))
    before = sorted(os.listdir(f"{t}/arch/snow15/european-ai"))
    try:
        keep_snow15(f"{t}/radar.json", f"{t}/arch")
        raise AssertionError("no error")
    except KeyError:
        assert sorted(os.listdir(f"{t}/arch/snow15/european-ai")) == before
print("snow15: all tests pass")
