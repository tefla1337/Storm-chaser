#!/usr/bin/env python3
"""Tests for keep_scores.py and the steps that run it (run: python3 pipeline/test_keep_scores.py)."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile

import keep_scores as ks

HERE = pathlib.Path(__file__).resolve().parent
FLOWS = HERE.parent / ".github" / "workflows"
NOW = dt.datetime(2026, 12, 24, 1, 20, tzinfo=dt.timezone.utc)
DAY = dt.timedelta(days=1)
START = {"scores/ledger.csv": "key,nbm\na,1\nb,2\n", "scores/snow_day_ledger.csv": "key\na\n", "scores/nbm_frozen.json": '{"a": 1, "b": 2}',
         "scores/utah-rrfs-look1.md": "look\n", "scores/scored.csv": "key\na\nb\n", "latest/scorecard.md": "good\n", "latest/obs.md": "old\n",
         "aspen/log.csv": "t\n1\n", "aspen/raw/x.html.gz": "raw", "daily/2026-12-23.json": "{}"}


def put(root, files):
    for name, text in files.items():
        p = pathlib.Path(root) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


def git(where, *args):
    return subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True, text=True).stdout


def steps(name):
    """{step name: its shell} of a workflow, comments and `with:` left out."""
    out = {}
    for part in re.split(r"\n      - name: ", (FLOWS / name).read_text())[1:]:
        m = re.search(r"\n        run: (?:\|\n((?:          .*\n|\n)+)|(.*)\n?)", part + "\n")
        if m:
            out[part.split("\n")[0]] = re.sub(r"^          ", "", m[1], flags=re.M) if m[1] else m[2]
    return out


def quiet(*args, now=NOW):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        return ks.main([str(a) for a in args], now), out.getvalue()


# every file the two scorers say they keep in scores/ is either copied and guarded, or known to rebuild; never both
named = set()
for script in ("score_forecasts.py", "utah_rrfs_score.py"):
    named |= set(re.findall(r"scores/[\w-]+\.(?:csv|json|md)", (HERE / script).read_text()))
named |= {"scores/nbm_standing.json", "scores/scored_standing.csv", "scores/snow_day_ledger.csv", "scores/nbm_snow_day_frozen.json",
          "scores/scored_snow_day.csv", "scores/utah-rrfs-look1.md", "scores/utah-rrfs-look2.md"}
assert len(named) > 20
for n in named:
    assert len(ks.matching([n], ks.LEDGERS)) + len(ks.matching([n], ks.REBUILT)) == 1, n

# what counts as losing something
assert ks.lost("x.csv", b"h\n1\n2\n", b"h\n1\n2\n3\n") == "" == ks.lost("x.csv", b"h\n1\n", b"h,new\n1\n")      # rows or a column added
for new in (None, b"", b"h\n", b"h\n1\n", b"h\n2\n1\n", b"h\n1\n9\n3\n"):
    assert ks.lost("x.csv", b"h\n1\n2\n", new), new
# a column added at the end or in the middle, with every old row rewritten, is no loss; a dropped column, or a changed value beside a new column, is
LOOKS = b"date,kind,note\n2027-01-31,first,\"a, b\"\n2027-03-31,second\n"
for new in (b"date,kind,note,extra\n2027-01-31,first,\"a, b\",\n2027-03-31,second,,\n2027-04-30,last,c,1\n", b"date,extra,kind,note\r\n2027-01-31,,first,\"a, b\"\r\n2027-03-31,,second,\r\n"):
    assert ks.lost("scores/utah-rrfs-looks.csv", LOOKS, new) == "", new
for new in (b"date,kind\n2027-01-31,first\n2027-03-31,second\n", b"date,kind,note,extra\n2027-01-31,FIRST,\"a, b\",\n2027-03-31,second,,\n", b"date,kind,note,extra\n2027-01-31,first,\"a, b\",\n",
            b"date,kind,note,extra\n2027-03-31,second,,\n2027-01-31,first,\"a, b\",\n"):
    assert ks.lost("scores/utah-rrfs-looks.csv", LOOKS, new), new
assert ks.lost("x.csv", b"h\r\n1,5\r\n", b"h,new\r\n1,5\r\n2,6\r\n") == ""      # score_forecasts.py's upgrade_header: the header alone changes
assert ks.lost("x.csv", b"h,v\n1,5\n", b"h,v2\n1,5\n") == "lost the column(s) v"          # the last column renamed by adding to its name
assert ks.lost("x.csv", b"h,v\r\n1,5\r\n", b"h,v\n1,5\r\n2,6\n") == ""                   # the same header with another line end
assert ks.lost("x.json", b'{"a": 1}', b'{"a": 2, "b": 1}') == "" == ks.lost("x.json", b"{oops", b"{}")
for new in (None, b"", b'{"a": ', b"{}", b'{"b": 1}'):
    assert ks.lost("x.json", b'{"a": 1}', new), new
assert ks.lost("look.md", b"a", b"a") == "" and ks.lost("look.md", b"a", b"b")

with tempfile.TemporaryDirectory() as t:
    t = pathlib.Path(t)
    # guard: a normal run passes untouched; a first run (no commit yet) has nothing to compare
    obs = t / "obs"
    put(obs, START)
    try:
        ks.guard(obs)
        raise SystemExit("a folder that is no checkout must stop the job")
    except subprocess.CalledProcessError:
        pass
    git(obs, "init", "-q")
    assert ks.guard(obs) == []
    git(obs, "add", "-A"), git(obs, "commit", "-q", "-m", "x")
    after = {"scores/ledger.csv": START["scores/ledger.csv"] + "c,3\n", "scores/scored.csv": "key\n", "latest/scorecard.md": "new\n", "latest/obs.md": "new\n"}
    put(obs, after)
    os.environ.pop("GITHUB_OUTPUT", None)
    assert quiet("guard", obs)[0] == 0 and all((obs / n).read_text() == x for n, x in after.items())
    # an emptied ledger: named, scores/ and its page go back, the SNOTEL page stays new, the step's output says so
    put(obs, {"scores/ledger.csv": "key,nbm\n", "scores/new_ledger.csv": "k\n1\n"})
    os.environ["GITHUB_OUTPUT"] = str(t / "out")
    code, said = quiet("guard", obs)
    assert code == 0 and "::error::scores/ledger.csv lost or changed rows (2 rows before, 0 now)" in said and ks.CLEAR in said and (t / "out").read_text() == "shrunk=true\n"
    assert all((obs / n).read_text() == START[n] for n in START if n != "latest/obs.md") and (obs / "latest/obs.md").read_text() == "new\n"
    assert not (obs / "scores/new_ledger.csv").exists()
    shutil.rmtree(obs / "scores")
    assert len(ks.guard(obs)) == 4 and (obs / "scores/ledger.csv").exists()        # the whole folder gone
    os.environ.pop("GITHUB_OUTPUT")
    # a column added for good passes, and passes again once it is the published file
    wider = {"scores/ledger.csv": "key,extra,nbm\na,,1\nb,,2\n"}
    put(obs, wider)
    assert ks.guard(obs) == []
    git(obs, "commit", "-q", "-am", "x")
    assert ks.guard(obs) == []
    # a meant removal is put back every run, until the published file is changed as CLEAR says
    meant = {"scores/ledger.csv": "key,extra,nbm\na,,1\n"}
    for _ in range(2):
        put(obs, meant)
        assert ks.guard(obs) and (obs / "scores/ledger.csv").read_text() == wider["scores/ledger.csv"]
    put(obs, meant)
    git(obs, "commit", "-q", "-am", "x")
    put(obs, {"scores/ledger.csv": meant["scores/ledger.csv"] + "c,,3\n"})
    assert ks.guard(obs) == []
    put(obs, START)
    git(obs, "commit", "-q", "-am", "x")

    # copy: KEPT files only, at most once a day, nothing when nothing changed, nothing ever deleted
    keep = t / "keep"
    keep.mkdir()
    assert ks.due(keep, NOW) and quiet("copy", obs, keep)[0] == 0
    have = sorted(p.relative_to(keep).as_posix() for p in keep.rglob("*") if p.is_file())
    assert have == ["obs/aspen/log.csv", "obs/copied.txt", "obs/scores/ledger.csv", "obs/scores/nbm_frozen.json", "obs/scores/snow_day_ledger.csv",
                    "obs/scores/utah-rrfs-look1.md"]
    assert not ks.due(keep, NOW) and quiet("due", keep)[0] == 1 and quiet("due", keep, now=NOW + DAY)[0] == 0
    assert ks.copy(obs, keep, NOW + DAY) == [] and (keep / ks.STAMP).read_text() == "2026-12-24T01:20Z\n"
    put(obs, {"scores/ledger.csv": START["scores/ledger.csv"] + "c,3\n"})
    (obs / "aspen/log.csv").unlink()
    assert ks.copy(obs, keep, NOW + DAY) == ["scores/ledger.csv"] and (keep / "obs/aspen/log.csv").exists()
    assert (keep / ks.STAMP).read_text() == "2026-12-25T01:20Z\n"
    assert quiet("copy", t / "nothing", keep)[0] == 1

    # the workflows' own steps, against a scratch remote
    remote, work = t / "remote.git", t / "work"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    url = '"https://x-access-token:${{ github.token }}@github.com/${{ github.repository }}.git"'
    (work / "main").mkdir(parents=True)
    os.symlink(HERE, work / "main/pipeline")

    def sh(script):
        assert url in script or "https://" not in script
        env = {**os.environ, "GITHUB_OUTPUT": str(work / "out"), "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "uploadpack.allowFilter", "GIT_CONFIG_VALUE_0": "true"}
        return subprocess.run(["bash", "-e", "-c", script.replace(url, f"file://{remote}").replace("${{ steps.name.outputs.branch }}", "runs-2026-27")], cwd=work, env=env, capture_output=True, text=True)

    def shown(ref, name):
        return subprocess.run(["git", "-C", str(remote), "show", f"{ref}:{name}"], capture_output=True, text=True).stdout

    obs_yml, keep_yml = steps("obs.yml"), steps("keep_runs.yml")
    check, publish, red = (next(v for k, v in obs_yml.items() if k.startswith(a)) for a in ("Check no score", "Publish", "End red"))
    assert [k.split(" ")[0] for k in obs_yml][-3:] == ["Check", "Publish", "End"] and "Score logged forecasts (no Claude usage)" in obs_yml
    assert re.search(r"End red.*\n        if: steps\.guard\.outputs\.shrunk == 'true'\n", (FLOWS / "obs.yml").read_text())
    assert re.search(r"Check no score.*\n        id: guard\n", (FLOWS / "obs.yml").read_text())
    put(work / "archive", START)
    git(work / "archive", "init", "-q", "-b", "obs")
    assert sh(check).returncode == 0 and sh(publish).returncode == 0
    put(work / "archive", {"scores/ledger.csv": "", "latest/obs.md": "newest\n"})
    done = sh(check)
    assert done.returncode == 0 and "::error::" in done.stdout and "shrunk=true" in (work / "out").read_text()
    assert sh(publish).returncode == 0 and shown("obs", "scores/ledger.csv") == START["scores/ledger.csv"] and shown("obs", "latest/obs.md") == "newest\n"
    assert sh(red).returncode == 1

    copy_step, publish = keep_yml["Copy the score ledgers from obs (once a day)"], keep_yml["Publish"]
    git(work, "init", "-q", "-b", "runs-2026-27", "keep")
    put(work / "keep", {"runs/a/1.json": "{}"})
    git(work / "keep", "add", "-A"), git(work / "keep", "commit", "-q", "-m", "start")
    git(work / "keep", "push", "-q", f"file://{remote}", "runs-2026-27")
    shutil.rmtree(work / "keep")
    subprocess.run(["bash", str(HERE / "checkout_branch.sh"), f"file://{remote}", "runs-2026-27", str(work / "keep")], check=True)
    done = sh(copy_step)
    assert done.returncode == 0 and "copied" in done.stdout and "::warning::" not in done.stdout, done
    assert (work / "obs/scores/scored.csv").exists() and not (work / "keep/obs/scores/scored.csv").exists()
    done = sh(publish)
    assert done.returncode == 0, done.stderr
    assert shown("runs-2026-27", "obs/scores/ledger.csv") == START["scores/ledger.csv"]
    assert "today's copy is made" in sh(copy_step).stdout
    # obs unreadable on a later day: a warning, and the rest of the job still publishes
    shutil.rmtree(work / "obs")
    put(work / "keep", {ks.STAMP: "2026-12-01T01:20Z\n", "runs/a/2.json": "{}"})
    git(remote, "update-ref", "-d", "refs/heads/obs")
    done = sh(copy_step)
    assert done.returncode == 0 and "::warning::score ledgers not copied" in done.stdout
    assert sh(publish).returncode == 0 and shown("runs-2026-27", "runs/a/2.json") == "{}" and shown("runs-2026-27", "obs/scores/ledger.csv")
print("keep_scores: all tests passed")
