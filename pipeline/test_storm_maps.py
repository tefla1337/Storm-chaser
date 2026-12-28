"""storm_maps.sh: a fresh fetch, nothing to do, a fetch that hangs or fails with and without an earlier copy, and which sites are held back. No network."""
import os
import subprocess
import tempfile
import time
from pathlib import Path

SH = Path(__file__).with_name("storm_maps.sh")
ME = ["-c", "user.name=t", "-c", "user.email=t@example.com"]


def git(d, *a, **env):
    return subprocess.run(["git", "-C", str(d), *ME, *a], check=True, capture_output=True, text=True, env={**os.environ, **env}).stdout.strip()


def run(t, *a, **env):
    out = t / "out"
    out.write_text("")
    r = subprocess.run(["bash", str(SH), *map(str, a)], capture_output=True, text=True, env={**os.environ, "GITHUB_OUTPUT": str(out), "WAIT_S": "0", **env})
    return r.returncode, out.read_text().split(), r.stdout + r.stderr


def branch(t):
    """A repo whose storm-maps branch has a page."""
    r = t / "remote"
    (r / "maps").mkdir(parents=True)
    git(r, "init", "-q", "-b", "storm-maps")
    (r / "maps" / "index.html").write_text("one")
    git(r, "add", "-A")
    git(r, "commit", "-q", "-m", "one")
    return r


def test_get():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        r, d = branch(t), t / "storm-maps"
        url = f"file://{r}"
        assert run(t, "get", url, d)[:2] == (0, ["new=true"])
        assert (d / "index.html").read_text() == "one" and (d / "version.txt").read_text().strip() == git(r, "rev-parse", "HEAD") and not (d / ".git").exists()
        assert run(t, "get", url, d)[:2] == (0, [])                                # unchanged: nothing fetched, nothing to keep again
        (d / "index.html").unlink()
        assert run(t, "get", url, d)[:2] == (0, ["new=true"]) and (d / "index.html").exists()   # half a copy isn't a copy
        (r / "maps" / "index.html").write_text("two")
        git(r, "commit", "-qam", "two")

        real = subprocess.run(["which", "git"], capture_output=True, text=True, check=True).stdout.strip()
        fake = t / "bin" / "git"                                                    # a clone that hangs: what happened on Dec 28 2026
        fake.parent.mkdir()
        fake.write_text(f'#!/bin/sh\n[ "$1" = clone ] && exec sleep 30\nexec {real} "$@"\n')
        fake.chmod(0o755)
        hung = {"PATH": f"{fake.parent}:{os.environ['PATH']}", "TRY_S": "0.3"}
        began = time.time()
        code, said, text = run(t, "get", url, d, **hung)
        assert (code, said) == (0, ["old=true"]) and text.count("failed or hung") == 3 and time.time() - began < 15, text
        assert (d / "index.html").read_text() == "one" and not (t / "storm-maps.try").exists()
        code, said, text = run(t, "get", url, t / "none", **hung)
        assert code == 1 and not said and not (t / "none").exists(), text           # nothing to fall back on: the step fails

        assert run(t, "get", f"file://{t}/gone", d)[:2] == (0, ["old=true"])        # the remote doesn't answer at all
        assert run(t, "get", url, d)[:2] == (0, ["new=true"]) and (d / "index.html").read_text() == "two"


def test_hold():
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for minutes, maps, code in ((10, False, 1), (119, False, 1), (121, False, 0), (10, True, 0)):
            s = t / f"{minutes}{maps}"
            s.mkdir()
            git(s, "init", "-q")
            git(s, "commit", "-q", "--allow-empty", "-m", "x", GIT_COMMITTER_DATE=f"@{int(time.time()) - minutes * 60} +0000")
            if maps:
                (s / "maps").mkdir()
                (s / "maps" / "index.html").write_text("x")
            assert run(t, "hold", s)[0] == code, (minutes, maps)
        s = t / "bare"                                                             # what is online has no maps either: a hold would only keep the forecast back
        s.mkdir()
        git(s, "init", "-q")
        git(s, "commit", "-q", "--allow-empty", "-m", "Forecast app 2026-12-28T20:44Z, no storm maps")
        assert run(t, "hold", s)[0] == 0
        (t / "new").mkdir()
        assert run(t, "hold", t / "new")[0] == 0                                    # never published before: nothing to keep up


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
