#!/usr/bin/env python3
"""Regression checks for the storm archive (Dec 14 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_archive_storms.py   (exits 1 on the first failure)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import archive_storms as a  # noqa: E402

CFG = json.loads((HERE / "plumes.json").read_text())


def check(cond, what):
    if not cond:
        print(f"FAIL: {what}")
        sys.exit(1)
    print(f"ok    {what}")


def write(path, text="x"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def go(*args):
    sys.argv = ["archive_storms.py", *map(str, args)]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = a.main()
    return rc, buf.getvalue()


LIVE = """---
id: utah-2026-12-20
region: utah
sites: [alta, snowbird]
storm_window: 2026-12-20 to 2026-12-21
logged: 2026-12-15 10:30 MT     # when the call was made
verified: no
---
"""
check(a.season_branch(dt.date(2026, 12, 14)) == "storms-2026-27" and a.season_branch(dt.date(2027, 4, 2)) == "storms-2026-27"
      and a.season_branch(dt.date(2027, 10, 1)) == "storms-2027-28", "one archive branch per season (July to June)")

with tempfile.TemporaryDirectory() as tmp:
    t = pathlib.Path(tmp)
    write(t / "main/pipeline/plumes.json", json.dumps(CFG))
    write(t / "main/live/utah-2026-12-20.md", LIVE)
    write(t / "main/live/_template.md", LIVE.replace("utah-2026-12-20", "REGION-YYYY-MM-DD"))
    write(t / "main/live/season-2026-27.md", "# season note\n")
    for rc in ("2026121400", "2026121500", "2026121512", "2026121600", "2026121712", "2026121800", "2026122012",
               "2026122100", "2026122200", "2026122212"):
        for code in ("CLN", "JHRV"):
            write(t / f"plumes/ens/{rc}/{code}.png")
        write(t / f"plumes/text/alta/{rc}.json")
        write(t / f"flow/runs/ncep_gefs05/{rc}.json")
    for rc in ("2026121706", "2026121718", "2026121800", "2026121806", "2026121906"):
        write(t / f"plumes/rrfs/{rc}/CLN.png")
    write(t / "flow/runs/nbm/202612151715.json")
    write(t / "flow/runs/ncep_gefs05/2026121806.json")

    c = a.calls(t / "main", CFG)
    check(len(c) == 1 and c[0]["codes"] == ["CLN"] and c[0]["logged"] == dt.date(2026, 12, 15),
          "one logged storm: the template and the season note are not storms; alta and snowbird both map to CLN")
    w = set(a.wanted(c[0], t / "plumes", t / "flow", CFG))
    ens = sorted(x.split("/")[1] for x in w if x.startswith("ens/"))
    check(ens == ["2026121500", "2026121600", "2026121712", "2026121800", "2026122012", "2026122100", "2026122200"],
          "ens: every 00z from the day the call was logged (not the day before), 12z only within 72 h of the window, "
          "nothing after the window's last day")
    check(all("JHRV" not in x for x in w), "only the call's sites")
    check(sorted(x.split("/")[1] for x in w if x.startswith("rrfs/")) == ["2026121806", "2026121906"],
          "rrfs: 06z and 18z only, from 60 h before the window (18z Dec 17 is 61 h before)")
    check("flow/ncep_gefs05/2026121806.json" not in w and "flow/ncep_gefs05/2026121800.json" in w
          and not any("nbm" in x for x in w), "flow: 00z and 12z model cycles, no NBM snapshots")
    check("text/alta/2026121600.json" in w and "text/alta/2026121512.json" not in w, "Alta text follows the ens rule")

    write(t / "idx.json", "{}")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "idx.json")[0] == 0, "plan: something new, exit 0")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    idx = json.loads((t / "dest/index.json").read_text())
    man = json.loads((t / "dest/storms/utah-2026-12-20.json").read_text())
    check(set(idx["files"]) == w and set(man["files"]) == w and not idx["full"], "copy: files, storm manifest and index agree")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 1, "plan against the new index: nothing to do, exit 1")
    check("copied 0 file" in go("copy", t / "main", t / "plumes", t / "flow", t / "dest")[1], "a second copy adds nothing")

    # the rolling branch prunes; the live file is later edited: nothing already kept is lost
    import shutil
    shutil.rmtree(t / "plumes/ens/2026121600")
    (t / "main/live/utah-2026-12-20.md").write_text(LIVE.replace("2026-12-20 to 2026-12-21", "2026-12-21 to 2026-12-21"))
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    man2 = json.loads((t / "dest/storms/utah-2026-12-20.json").read_text())
    check((t / "dest/ens/2026121600/CLN.png").exists() and set(man2["files"]) >= w, "pruned sources and an edited window never remove a kept file")

    # cap
    cfg = json.loads(json.dumps(CFG))
    cfg["storm_archive"]["max_mb"] = 0
    write(t / "main/pipeline/plumes.json", json.dumps(cfg))
    out = go("copy", t / "main", t / "plumes", t / "flow", t / "dest2")[1]
    check("FULL" in out and json.loads((t / "dest2/index.json").read_text())["files"] == [], "at max_mb nothing more is copied, and the index says so")

    write(t / "main/live/odd.md", "---\nid: colorado-2026-12-22\nregion: colorado\nsites: [vail]\nstorm_window: 2026-12-22 to 2026-12-22\nlogged: 2026-12-21 09:00 MT\n---\n")
    odd = [x for x in a.calls(t / "main", CFG) if x["id"] == "colorado-2026-12-22"][0]
    check(odd["codes"] == CFG["storm_archive"]["region_default"]["colorado"], "an unmapped site name falls back to the region's sites")

print("all checks passed")
