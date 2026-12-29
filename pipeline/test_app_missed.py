"""Tests for app_missed.py: python3 pipeline/test_app_missed.py   (no network)"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_missed as m  # noqa: E402

FINE = {k: "success" for k in m.PARTS}


def build(site, **said):
    """One build's step -> (what it said, again)."""
    out = site / "out"
    out.write_text("")
    r = subprocess.run([sys.executable, str(HERE / "app_missed.py"), str(site), *(f"{k}={v}" for k, v in {**FINE, **said}.items())],
                       capture_output=True, text=True, check=True, env={**os.environ, "GITHUB_OUTPUT": str(out)})
    return r.stdout, out.read_text().strip()


def test_a_miss_is_a_warning_and_the_same_miss_again_is_red():
    site = pathlib.Path(tempfile.mkdtemp())
    (site / "data").mkdir()
    assert build(site) == ("", "again=false")
    said, again = build(site, far="failure")
    assert again == "again=false" and said.startswith("::warning::the word past") and "::error::" not in said
    said, again = build(site, far="failure", maps="failure")            # far for the second time, the maps for the first
    assert again == "again=true" and said.count("::error::") == 1 and said.count("::warning::") == 1 and "::error::the word past" in said
    assert build(site, maps="failure")[1] == "again=true"
    assert build(site) == ("", "again=false") and json.loads((site / "data" / "missed.json").read_text()) == {}
    assert build(site, maps="failure")[1] == "again=false"              # it worked in between: a first miss again


def test_since_when_stays_and_a_step_that_did_not_run_changes_nothing():
    assert m.look({"maps": "a"}, {**FINE, "maps": "failure"}, "b") == ({"maps": "a"}, ["maps"])
    assert m.look({"maps": "a"}, {**FINE, "maps": "skipped"}, "b") == ({"maps": "a"}, [])
    assert m.look({"gone": "a"}, FINE, "b") == ({}, [])


def test_a_record_that_cannot_be_read_starts_over():
    site = pathlib.Path(tempfile.mkdtemp())
    (site / "data").mkdir()
    for bad in ("{", "[1]"):
        (site / "data" / "missed.json").write_text(bad)
        assert build(site, lows="failure")[1] == "again=false"


def test_app_yml_asks_about_every_part_before_it_publishes():
    yml = (HERE.parent / ".github" / "workflows" / "app.yml").read_text(encoding="utf-8")
    step = yml.index("app_missed.py site")
    assert dict(re.findall(r'(\w+)=\$\{\{ steps\.(\w+)\.outcome \}\}', yml[step:yml.index("\n\n", step)])) == {k: k for k in m.PARTS}
    assert step < yml.index("- name: Publish the site branch")
    for k in m.PARTS:
        assert f"        id: {k}\n" in yml


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
