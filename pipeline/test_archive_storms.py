#!/usr/bin/env python3
"""Regression checks for the storm archive (Dec 14 2026). No network, no pytest needed.
Run from anywhere: python3 pipeline/test_archive_storms.py   (exits 1 on the first failure)"""
import contextlib
import datetime as dt
import hashlib
import io
import json
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import archive_storms as a  # noqa: E402

CFG = json.loads((HERE / "plumes.json").read_text())
NOW = dt.datetime(2026, 12, 23, 18, tzinfo=dt.timezone.utc)


class FakeNow(dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW


a.dt.datetime = FakeNow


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


def tree(root):
    return {f.relative_to(root).as_posix(): hashlib.sha1(f.read_bytes()).hexdigest() for f in sorted(root.rglob("*")) if f.is_file()}


def live(sid, region, sites, window, logged, extra="", verified="no"):
    return (f"---\nid: {sid}\nregion: {region}\nsites: [{sites}]\nstorm_window: {window}\n"
            f"logged: {logged} 10:30 MT     # when the call was made\nverified: {verified}\n---\n\n# Title\n{extra}")


check(a.season_branch(dt.date(2026, 12, 14)) == "storms-2026-27" and a.season_branch(dt.date(2027, 4, 2)) == "storms-2026-27"
      and a.season_branch(dt.date(2027, 10, 1)) == "storms-2027-28", "one archive branch per season (July to June)")
check(a.cited_runs("text\nruns: rrfs/2026121412 STORM SMASS; ens/2026121300 CLN\n- runs: rrfs/2026121418\nRRFS runs were late\n")
      == [("rrfs", "2026121412", ["STORM", "SMASS"]), ("ens", "2026121300", ["CLN"]), ("rrfs", "2026121418", [])],
      "a `runs:` line gives product, run and sites; prose that mentions runs is not a citation")

with tempfile.TemporaryDirectory() as tmp:  # the cycle rule
    t = pathlib.Path(tmp)
    write(t / "main/pipeline/plumes.json", json.dumps(CFG))
    write(t / "main/live/utah-2026-12-20.md", live("utah-2026-12-20", "utah", "alta, snowbird", "2026-12-20 to 2026-12-21", "2026-12-15"))
    write(t / "main/live/_template.md", live("REGION-YYYY-MM-DD", "", "", "YYYY-MM-DD to YYYY-MM-DD", "YYYY-MM-DD"))
    write(t / "main/live/season-2026-27.md", "# season note\n")
    for rc in ("2026121400", "2026121500", "2026121512", "2026121600", "2026121712", "2026121800", "2026122012",
               "2026122100", "2026122200", "2026122212"):
        for code in ("CLN", "JHRV"):
            write(t / f"plumes/ens/{rc}/{code}.png", rc + code)
        write(t / f"plumes/text/alta/{rc}.json", rc)
        write(t / f"flow/runs/ncep_gefs05/{rc}.json", json.dumps({"run": rc, "sites": {}}))
    for rc in ("2026121706", "2026121718", "2026121800", "2026121806", "2026121906"):
        write(t / f"plumes/rrfs/{rc}/CLN.png", rc)
    write(t / "flow/runs/nbm/202612151715.json")
    write(t / "flow/runs/ncep_gefs05/2026121806.json", "{}")

    c = a.calls(t / "main", CFG)
    check(len(c) == 1 and c[0]["codes"] == ["CLN"] and c[0]["logged"] == dt.date(2026, 12, 15),
          "one logged storm: the template and the season note are not storms; alta and snowbird both map to CLN")
    w = set(a.wanted(c[0], t / "plumes", t / "flow", CFG, {}, NOW)[0])
    ens = sorted(x.split("/")[1] for x in w if x.startswith("ens/"))
    check(ens == ["2026121500", "2026121600", "2026121712", "2026121800", "2026122012", "2026122100", "2026122200"],
          "cycle rule, ens: every 00z from the day the call was logged, 12z only within 72 h of the window, nothing after it")
    check(all("JHRV" not in x for x in w), "only the call's sites")
    check(sorted(x.split("/")[1] for x in w if x.startswith("rrfs/")) == ["2026121806", "2026121906"],
          "cycle rule, rrfs: 06z and 18z only, from 60 h before the window (18z Dec 17 is 61 h before)")
    check("flow/ncep_gefs05/2026121806.json" not in w and "flow/ncep_gefs05/2026121800.json" in w
          and not any("nbm" in x for x in w), "cycle rule, flow: 00z and 12z model cycles, no NBM snapshots")
    check("text/alta/2026121600.json" in w and "text/alta/2026121512.json" not in w, "Alta text follows the ens rule")

    write(t / "idx.json", "{}")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "idx.json")[0] == 0, "plan: something new, exit 0")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    idx = json.loads((t / "dest/index.json").read_text())
    man = json.loads((t / "dest/storms/utah-2026-12-20.json").read_text())
    check(set(idx["files"]) == w and set(man["files"]) == w and not idx["full"] and all("\\" not in f for f in idx["files"]),
          "copy: files, storm manifest and index agree, with forward-slash paths")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 1, "plan against the new index: nothing to do, exit 1")
    before = tree(t / "dest")
    out = go("copy", t / "main", t / "plumes", t / "flow", t / "dest")[1]
    check("copied 0 file" in out and tree(t / "dest") == before, "an unchanged pass writes nothing at all")

    # a second log that shares only files already kept still gets its own manifest (ChatGPT, PR 7)
    write(t / "main/live/utah-2026-12-21.md", live("utah-2026-12-21", "utah", "alta", "2026-12-21 to 2026-12-21", "2026-12-21"))
    rc, out = go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")
    check(rc == 0 and "utah-2026-12-21: no manifest" in out, "plan is not idle for a new storm whose files are all already kept")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    m2 = json.loads((t / "dest/storms/utah-2026-12-21.json").read_text())
    check(m2["files"] and set(m2["files"]) <= w and set(tree(t / "dest")) - set(before) == {"storms/utah-2026-12-21.json"},
          "it gets a manifest listing the shared files, and no file is copied twice")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 1, "then idle again")

    # the rolling branch prunes; the live file is later edited: nothing already kept is lost
    shutil.rmtree(t / "plumes/ens/2026121600")
    write(t / "main/live/utah-2026-12-20.md", live("utah-2026-12-20", "utah", "alta, snowbird", "2026-12-21 to 2026-12-21", "2026-12-15"))
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 0, "an edited window is a change plan sees")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    man2 = json.loads((t / "dest/storms/utah-2026-12-20.json").read_text())
    check((t / "dest/ens/2026121600/CLN.png").exists() and set(man2["files"]) >= w, "pruned sources and an edited window never remove a kept file")

    # a kept file changes upstream: the original stays, the newer content is saved beside it, once
    write(t / "flow/runs/ncep_gefs05/2026121800.json", json.dumps({"run": "2026121800", "sites": {"CLN": 1}, "patched": "later"}))
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 0, "a kept file repaired upstream is a change plan sees")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    check(json.loads((t / "dest/flow/ncep_gefs05/2026121800.json").read_text()) == {"run": "2026121800", "sites": {}}
          and "patched" in (t / "dest/flow/ncep_gefs05/2026121800.latest.json").read_text()
          and "flow/ncep_gefs05/2026121800.latest.json" in json.loads((t / "dest/storms/utah-2026-12-20.json").read_text())["files"],
          "the original is preserved and the completed version is listed beside it as .latest")
    before = tree(t / "dest")
    go("copy", t / "main", t / "plumes", t / "flow", t / "dest")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest/index.json")[0] == 1 and tree(t / "dest") == before,
          "and the next pass is idle and writes nothing")

    # cap
    cfg = json.loads(json.dumps(CFG))
    cfg["storm_archive"]["max_mb"] = 0
    write(t / "main/pipeline/plumes.json", json.dumps(cfg))
    out = go("copy", t / "main", t / "plumes", t / "flow", t / "dest2")[1]
    i2 = json.loads((t / "dest2/index.json").read_text())
    check("FULL" in out and i2["files"] == {} and i2["full"], "at max_mb nothing more is copied, and the index says so")
    check(go("plan", t / "main", t / "plumes", t / "flow", t / "dest2/index.json")[0] == 1, "a full archive goes idle, not into a clone every hour")

    write(t / "main/live/odd.md", live("colorado-2026-12-22", "colorado", "vail", "2026-12-22 to 2026-12-22", "2026-12-21"))
    odd = [x for x in a.calls(t / "main", CFG) if x["id"] == "colorado-2026-12-22"][0]
    check(odd["codes"] == CFG["storm_archive"]["region_default"]["colorado"], "an unmapped site name falls back to the region's sites")

with tempfile.TemporaryDirectory() as tmp:  # ChatGPT's case (PR 7): the runs a call was actually made on
    t = pathlib.Path(tmp)
    write(t / "main/pipeline/plumes.json", json.dumps(CFG))
    # the Colorado log's window ended Dec 12; on Dec 14 an update read the 12z RRFS for two sites
    write(t / "main/live/colorado-2026-12-12.md", live("colorado-2026-12-12", "colorado", "steamboat, winterpark, abasin, copper, snowmass",
          "2026-12-11 to 2026-12-12", "2026-12-11", "**Short-range trial** (RRFS 12z Dec 14)\nruns: rrfs/2026121412 STORM SMASS; rrfs/2026121400 STORM\n"))
    write(t / "main/live/jackson-2026-12-16.md", live("jackson-2026-12-16", "jackson", "jhmr, targhee", "2026-12-11 to 2026-12-16", "2026-12-11"))
    for c in ("STORM", "SMASS", "CABTP", "CLN"):
        write(t / f"plumes/rrfs/2026121412/{c}.png", c)
    write(t / "plumes/ens/2026121300/JHRV.png", "j")
    runs = {"ecmwf_aifs025_ensemble": "2026121406", "ecmwf_ifs025_ensemble": "2026121406", "google_weathernext2_ensemble": "2026121400",
            "ncep_aigefs025": "2026121406", "ncep_gefs05": "2026121406"}
    for m, r in runs.items():
        write(t / f"flow/runs/{m}/{r}.json", json.dumps({"run": r, "sites": {}}))
    write(t / "main/live/briefs/2026-12-14.inputs.json", json.dumps({"flow": {"runs": runs}, "plumes": {"ens_run": "2026121300", "alta_run": "2026121300"}}))
    now = dt.datetime(2026, 12, 14, 18, tzinfo=dt.timezone.utc)
    per = a.plan(t / "main", t / "plumes", t / "flow", CFG, now)
    co, w, gone, _ = per["colorado-2026-12-12"]
    check({k: v[1] for k, v in w.items() if k.startswith("rrfs/")} == {"rrfs/2026121412/STORM.png": "cited", "rrfs/2026121412/SMASS.png": "cited"},
          "a cited 12z RRFS read is kept for the two sites named, though the window ended two days earlier and 12z is off the cycle rule")
    check(gone == ["rrfs/2026121400/STORM.png"], "a cited run that is already gone is recorded as missing, not silently dropped")
    check(sum(1 for k, v in w.items() if k.startswith("flow/") and v[1] == "issued") == 5,
          "the five flow runs in the day's issue record are kept for a log still open, 06z included")
    jk = per["jackson-2026-12-16"][1]
    check(jk.get("ens/2026121300/JHRV.png", (0, ""))[1] == "issued" and sum(1 for k in jk if k.startswith("flow/")) == 5,
          "the issue-recorded Utah ensemble run and flow runs go to the Jackson log too")
    write(t / "main/live/colorado-2026-12-12.md", live("colorado-2026-12-12", "colorado", "steamboat", "2026-12-11 to 2026-12-12", "2026-12-11",
          "runs: rrfs/2026121412 STORM SMASS\n", verified="yes"))
    w2 = a.plan(t / "main", t / "plumes", t / "flow", CFG, now)["colorado-2026-12-12"][1]
    check(not any(k.startswith("flow/") for k in w2) and "rrfs/2026121412/SMASS.png" in w2,
          "once verified, a log stops collecting issue-recorded runs past its window; cited runs still count")

with tempfile.TemporaryDirectory() as tmp:  # a flow run stored with sites missing
    t = pathlib.Path(tmp)
    write(t / "main/pipeline/plumes.json", json.dumps(CFG))
    write(t / "main/live/utah-2026-12-20.md", live("utah-2026-12-20", "utah", "alta", "2026-12-20 to 2026-12-21", "2026-12-19"))
    write(t / "flow/runs/ncep_gefs05/2026122000.json", json.dumps({"run": "2026122000", "missing": ["CLN"]}))
    young = dt.datetime(2026, 12, 20, 6, tzinfo=dt.timezone.utc)
    _, w, _, waiting = a.plan(t / "main", t / "plumes", t / "flow", CFG, young)["utah-2026-12-20"]
    check(w == {} and waiting == ["flow/ncep_gefs05/2026122000.json"], "a partial flow run under a day old is left for the fetcher to complete, and listed as waiting")
    _, w, _, waiting = a.plan(t / "main", t / "plumes", t / "flow", CFG, young + dt.timedelta(hours=30))["utah-2026-12-20"]
    check(list(w) == ["flow/ncep_gefs05/2026122000.json"] and waiting == [], "after a day it is kept as it is, rather than lost to the 7-day prune")

print("all checks passed")
