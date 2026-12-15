#!/usr/bin/env python3
"""Tests for keep_runs.py (run: python3 pipeline/test_keep_runs.py)."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from keep_runs import keep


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
