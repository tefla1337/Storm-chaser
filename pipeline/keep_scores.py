#!/usr/bin/env python3
"""Keep a history of the files on `obs` that nothing else can rebuild, and stop a bad run publishing a shorter ledger.

`obs` is one force-pushed commit (.github/workflows/obs.yml), so whatever a run publishes is all there is.

  keep_scores.py guard ARCHIVE       (obs.yml, before its publish) ARCHIVE: the obs checkout after scoring
  keep_scores.py due KEEP            (keep_runs.yml) exit 0 if today's copy (UTC day) is still to be made, else 1
  keep_scores.py copy ARCHIVE KEEP   (keep_runs.yml) ARCHIVE: a checkout of obs; KEEP: the checkout of runs-<season>

KEPT, the files copied: the ledgers (a score as first recorded and each later revision), the NBM numbers frozen beside
our rows, the Utah RRFS looks, and Aspen's hourly tables (the pages hold 25 hours). Checked Dec 24 2026 by scoring again
without scores/, from every NBM run saved on runs-<season>: all 73 frozen water values came back but 120 of 140 frozen snow
values, 8 of 71 water score rows and 156 of 408 family-mean rows; when a score was first recorded and its revisions never do.
The rest of scores/ (REBUILT) came back byte for byte from KEPT and the inputs, so it is not copied.

copy: to obs/<same path> on runs-<season>, at most one commit a UTC day and none when nothing changed. Each file is
overwritten in place: that branch is never force-pushed, so its commits are the dated copies. Nothing is deleted there.
obs/copied.txt holds the time of the last copy (check_freshness.py reads it). Restoring: pipeline/README.md, "Data-branch guard".

guard: compares scores/ with what the checkout's commit holds. A ledger (.csv) must still begin with every row it had, read
by column name, so columns may be added anywhere; a .json must still hold every key, a look (.md) must be unchanged. If one does not, scores/ and
the pages made from it go back to the published ones, `shrunk=true` goes to GITHUB_OUTPUT and the exit code stays 0:
obs.yml publishes the SNOTEL data with the last good scorecard and then ends red. Replayed over the 77 force-pushes of
obs from Dec 12 to 24 2026: it would never have fired. A run that is whole again passes by itself. A deliberate removal
of rows, columns or entries would be put back on every run until the published file is changed the same way: CLEAR, printed with the error, says how.
"""
import csv
import datetime as dt
import fnmatch
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys

LEDGERS = ("scores/*_ledger.csv", "scores/ledger.csv", "scores/*_frozen.json", "scores/nbm_standing.json",
           "scores/utah-rrfs-looks.csv", "scores/utah-rrfs-look[12].md")
KEPT = LEDGERS + ("aspen/*.csv",)
REBUILT = ("scores/scored*.csv", "scores/standing_rows.csv", "scores/utah-rrfs-counts.csv")   # test_keep_scores.py: every file is in one list
PAGES = ("latest/scorecard.md", "latest/utah-rrfs.md", "latest/side-by-side.md")
STAMP = "obs/copied.txt"
CLEAR = ("If the loss is a fault, fix the scorer: the next whole run passes by itself. If the change is meant, every run stays red until the published file has it: with no "
         "obs run in progress, check out the `obs` branch, make the same change by hand in each file named above, commit it on top and push without force. "
         "The next run compares with that commit. The older rows stay in obs/ on runs-<season>.")


def matching(paths, patterns):
    return sorted(p for p in paths if any(fnmatch.fnmatchcase(p, pat) for pat in patterns))


def git(archive, *args):
    return subprocess.run(["git", "-C", str(archive), *args], capture_output=True, check=True).stdout


def lost(name, old, new):
    """Why `new` (bytes, None if the file is gone) does not hold all that `old` held, or ""."""
    if new is None:
        return "is gone"
    if name.endswith(".json"):
        try:
            was = json.loads(old)
        except ValueError:
            return ""   # already broken when it was published: nothing to compare with
        try:
            now = json.loads(new)
        except ValueError:
            return "can't be read"
        gone = len(set(was) - set(now))
        return f"lost {gone} of {len(was)} entries" if gone else ""
    if name.endswith(".md"):
        return "" if new == old else "changed"
    (head, _, rows), (head2, _, now) = old.partition(b"\n"), new.partition(b"\n")
    h, h2 = head.rstrip(b"\r"), head2.rstrip(b"\r")
    if (h2 == h or h2.startswith(h + b",")) and now.startswith(rows):   # the comma: `v` made `v2` is a lost column, not a longer header
        return ""   # rows only added at the end
    was, has = (csv.DictReader(io.StringIO(b.decode("utf-8", "replace"), newline="")) for b in (old, new))
    gone = [c for c in was.fieldnames or [] if c not in (has.fieldnames or [])]
    if gone:
        return f"lost the column(s) {', '.join(gone)}"
    a, b = list(was), list(has)   # a row written before a column was added has no value there, or an empty one
    if len(b) < len(a) or any((y.get(c) or "") != (v or "") for x, y in zip(a, b) for c, v in x.items()):
        return f"lost or changed rows ({len(a)} rows before, {len(b)} now)"
    return ""


def guard(archive):
    """Returns [(file, why)] for every ledger that lost something; puts scores/ and its pages back if there is one."""
    archive = pathlib.Path(archive)
    git(archive, "rev-parse", "--git-dir")   # not a checkout: fail, so nothing is published unchecked
    if subprocess.run(["git", "-C", str(archive), "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode:
        return []   # the branch's first run
    held = git(archive, "ls-tree", "-r", "--name-only", "HEAD").decode().splitlines()
    bad = []
    for name in matching(held, LEDGERS):
        p = archive / name
        why = lost(name, git(archive, "show", f"HEAD:{name}"), p.read_bytes() if p.exists() else None)
        if why:
            bad.append((name, why))
    if bad:
        shutil.rmtree(archive / "scores", ignore_errors=True)
        git(archive, "checkout", "HEAD", "--", "scores", *(p for p in PAGES if p in held))
    return bad


def due(keep, now):
    p = pathlib.Path(keep) / STAMP
    return not (p.exists() and p.read_text().startswith(f"{now:%Y-%m-%d}"))


def copy(archive, keep, now):
    """Returns the files copied (new or changed), or None when there is nothing to copy from (an unreadable checkout)."""
    archive, dest = pathlib.Path(archive), pathlib.Path(keep) / "obs"
    names = matching((p.relative_to(archive).as_posix() for d in ("scores", "aspen") for p in (archive / d).glob("*")), KEPT)
    if not matching(names, LEDGERS):
        return None
    done = []
    for name in names:
        raw, to = (archive / name).read_bytes(), dest / name
        if to.exists() and to.read_bytes() == raw:
            continue
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(raw)
        done.append(name)
    if done:
        (pathlib.Path(keep) / STAMP).write_text(f"{now:%Y-%m-%dT%H:%MZ}\n")
    return done


def main(argv, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    if argv[:1] == ["guard"] and len(argv) == 2:
        bad = guard(argv[1])
        for name, why in bad:
            print(f"::error::{name} {why}; this run's scores are not published, the last good ones stay")
        if bad:
            print(CLEAR)
        if bad and os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write("shrunk=true\n")
        print(f"guard: {len(bad)} ledger(s) lost something")
        return 0
    if argv[:1] == ["due"] and len(argv) == 2:
        return 0 if due(argv[1], now) else 1
    if argv[:1] == ["copy"] and len(argv) == 3:
        done = copy(*argv[1:], now)
        print("no ledger in the obs checkout; nothing copied" if done is None else f"copied {len(done)}: {', '.join(done)}")
        return 1 if done is None else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
