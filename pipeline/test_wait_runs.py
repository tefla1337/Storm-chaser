"""python3 pipeline/test_wait_runs.py: which run wait_runs.py waits for, when it stops, and what it says. No network, no real waiting."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wait_runs as wr  # noqa: E402

RUN, OLD = "2026122600", "the newest there is 18z 12/25"


def mt(*t):
    return dt.datetime(*t, tzinfo=wr.MT)


def go(looks, start=(2026, 12, 26, 4, 5), until="5:30", *more, slow=0):
    """main() with a made-up clock. looks: per part its answers in turn, the last one repeated; an exception is raised.
    slow: seconds each part's look takes. (exit code, words, minutes waited)"""
    t = [mt(*start).astimezone(wr.UTC)]
    left = {part: list(answers) for part, answers in zip(wr.PARTS, looks)}

    def find(part):
        def f(url, run):
            t[0] += dt.timedelta(seconds=slow)
            x = left[part].pop(0) if len(left[part]) > 1 else left[part][0]
            if isinstance(x, Exception):
                raise x
            return x
        return f

    def sleep(s):
        assert s > 0
        t[0] += dt.timedelta(seconds=s)
    real, wr.PARTS = wr.PARTS, {part: find(part) for part in wr.PARTS}
    git, wr.git = wr.git, lambda *a: "somewhere\n"
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            code = wr.main(["--until", until, *more], clock_now=lambda: t[0], sleep=sleep)
    finally:
        wr.PARTS, wr.git = real, git
    return code, said.getvalue(), (t[0] - mt(*start)).total_seconds() / 60


def test_the_run_waited_for_in_winter_and_summer_time():
    for t, run in (((2026, 12, 26, 4, 5), "2026122600"), ((2026, 12, 26, 16, 5), "2026122612"), ((2026, 12, 31, 17, 30), "2026123112"),
                   ((2027, 4, 1, 4, 5), "2027040100"), ((2027, 4, 1, 16, 5), "2027040112"), ((2027, 4, 1, 18, 5), "2027040112"),
                   ((2026, 12, 26, 1, 59), "2026122512"), ((2026, 12, 26, 2, 0), "2026122600"), ((2027, 4, 1, 2, 59), "2027033112"), ((2027, 4, 1, 3, 0), "2027040100")):
        assert wr.target(mt(*t)) == run, (t, wr.target(mt(*t)))
    assert wr.run_name("2026122612") == "12z 12/26" and wr.run_name("2027010400") == "00z 1/4"


def test_a_name_has_its_own_run_in_winter_and_summer_time():
    for name, t, run in (("noon", (2026, 12, 27, 11, 50), "2026122712"), ("noon", (2027, 4, 1, 11, 50), "2027040112"), ("euro", (2026, 12, 27, 13, 5), "2026122712"), ("utah", (2026, 12, 27, 16, 5), "2026122712"),
                         ("evening", (2026, 12, 27, 18, 0), "2026122718"), ("evening", (2027, 4, 1, 18, 0), "2027040118"), ("evening", (2026, 12, 27, 13, 0), "2026122618"),
                         ("night", (2026, 12, 27, 23, 10), "2026122800"), ("night", (2027, 4, 1, 23, 10), "2027040200"), ("overnight", (2026, 12, 27, 4, 5), "2026122700")):
        assert wr.target(mt(*t), wr.NAMES[name][0]) == run, (name, t)
    assert wr.NAMES["overnight"][1] is wr.PARTS                         # without --for: the same two parts
    header = wr.__doc__.split("  NAME ")[1]
    for name, (hour, parts) in wr.NAMES.items():
        assert f"\n  {name} " in header and f"{hour:02d}z" in header.split(f"\n  {name} ")[1].split("\n")[0] and 3 * len(parts) <= wr.GITS


def test_an_update_waits_only_for_what_it_named():
    real, git = dict(wr.NAMES), wr.git
    asked = []
    find = lambda name: lambda url, run: asked.append((name, run)) or ""  # noqa: E731
    wr.NAMES.update({n: (h, {p: find(p) for p in parts}) for n, (h, parts) in real.items()})
    wr.git = lambda *a: "somewhere\n"
    try:
        for name, parts in (("noon", ["the European single run", "the American ensemble"]), ("euro", ["the European ensemble"]), ("utah", ["Utah's charts"]), ("night", ["the European single run"])):
            asked.clear()
            with contextlib.redirect_stdout(io.StringIO()) as said:
                assert wr.main(["--for", name, "--until", "23:50"], clock_now=lambda: mt(2026, 12, 27, 23, 0).astimezone(wr.UTC)) == 0  # noqa: B023
            assert [p for p, _ in asked] == parts and ("Both are in" in said.getvalue()) == (len(parts) == 2), name
        wr.NAMES["euro"] = (12, {"the European ensemble": lambda url, run: "none there"})
        with contextlib.redirect_stdout(io.StringIO()) as said:
            assert wr.main(["--for", "euro", "--until", "13:35"], clock_now=lambda: mt(2026, 12, 27, 13, 40).astimezone(wr.UTC)) == 4
        assert said.getvalue().splitlines()[-1] == "At 1:40 pm MT the 12z 12/27 run was not in yet for the European ensemble (none there), so this update goes on with what was there."
    finally:
        wr.NAMES.update(real)
        wr.git = git


def test_both_in_goes_at_once_or_as_soon_as_they_land():
    code, said, waited = go([[""], [""]])
    assert (code, waited) == (0, 0) and "Both are in" in said and "00z 12/26" in said
    assert go([[OLD, ""], ["no site yet", "no site yet", ""]])[::2] == (0, 2)


def test_not_yet_ends_the_call_inside_ten_minutes():
    code, said, waited = go([[OLD], [""]])                             # one in, the other not
    assert (code, waited) == (3, 8) and "the European ensemble: not in yet" in said and "Utah's charts: in" in said and "again" in said
    assert go([[""], ["no site yet"]])[::2] == (3, 8)
    assert go([[""], ["no site yet"]], (2026, 12, 26, 4, 5), "5:30", "--minutes", "2")[::2] == (3, 2)
    worst = wr.GITS * wr.GIT_S
    code, _, waited = go([[OLD], ["no site yet"]], slow=worst / 2)       # every look as slow as its limits let it be
    assert code == 3 and waited * 60 <= 8 * 60 + worst < 600, waited


def test_the_cutoff_goes_on_with_what_is_there():
    code, said, waited = go([[""], ["missing: Copper"]], (2026, 12, 26, 5, 25))
    assert (code, waited) == (4, 5)
    assert said.splitlines()[-1] == "At 5:30 am MT the 00z 12/26 run was not in yet for Utah's charts (missing: Copper), so this update goes on with what was there."
    code, said, waited = go([[""], ["no site yet"]], (2027, 4, 1, 17, 28), "17:30")       # daylight time
    assert (code, waited) == (4, 2) and "At 5:30 pm MT the 12z 4/1 run" in said


def test_past_the_cutoff_one_look_and_no_wait():
    assert go([[OLD, ""], ["", ""]], (2026, 12, 26, 6, 0))[::2] == (4, 0)
    assert go([[""], [""]], (2026, 12, 26, 6, 0))[::2] == (0, 0)


def test_a_named_update_s_cutoff_is_its_run_s_own_day_s():
    """Late or past midnight: one look, then on; not a wait for the same clock time tomorrow."""
    real, git, slept = dict(wr.NAMES), wr.git, []
    wr.NAMES.update({n: (h, {p: lambda url, run: "none there" for p in parts}) for n, (h, parts) in real.items()})
    wr.git = lambda *a: "somewhere\n"
    cutoffs = {n: re.search(rf"\n  {n} .*?(\d\d:\d\d)\n", wr.__doc__).group(1) for n in real}      # the header's own
    try:
        def call(name, *t):
            at = [mt(*t).astimezone(wr.UTC)]
            slept.clear()
            with contextlib.redirect_stdout(io.StringIO()) as said:
                code = wr.main(["--for", name, "--until", cutoffs[name]], clock_now=lambda: at[0], sleep=lambda s: (slept.append(s), at.__setitem__(0, at[0] + dt.timedelta(seconds=s))))
            return code, bool(slept), said.getvalue()
        code, waited, said = call("night", 2026, 12, 28, 0, 1)
        assert (code, waited) == (4, False) and "until 11:50 pm MT" in said and "the 00z 12/28 run was not in yet" in said
        assert call("night", 2026, 12, 27, 23, 40)[:2] == (3, True) and call("night", 2026, 12, 27, 23, 48)[:2] == (4, True)
        assert cutoffs == {"overnight": "05:15", "noon": "12:25", "euro": "13:35", "utah": "16:40", "evening": "18:25", "night": "23:50"}
        for day in ((2026, 12, 27), (2027, 3, 13), (2027, 4, 1)):                  # March 13: the clocks change that night
            for name, until in cutoffs.items():
                h, m = map(int, until.split(":"))
                own = mt(*day, h, m)
                assert call(name, *day, h, m - 1 if m else 0)[1], name            # before it: it waits
                for late in (2, 60, 400) if name != "overnight" else (2, 60, 200):
                    t = (own.astimezone(wr.UTC) + dt.timedelta(minutes=late)).astimezone(wr.MT)
                    assert call(name, t.year, t.month, t.day, t.hour, t.minute)[:2] == (4, False), (name, t)
    finally:
        wr.NAMES.update(real)
        wr.git = git


def test_a_failed_look_is_said_tried_again_and_never_counts_as_in():
    down = subprocess.CalledProcessError(128, "git", stderr="warning: x\nfatal: no network\n")
    code, said, waited = go([[down, ""], [subprocess.TimeoutExpired("git", 12), KeyError("latest_runs"), ""]])
    assert (code, waited) == (0, 2) and "couldn't look (fatal: no network)" in said and "couldn't look (TimeoutExpired)" in said
    assert go([[down], [""]])[0] == 3
    code, said, _ = go([[down], [down]], (2026, 12, 26, 5, 28))
    assert code == 4 and "run couldn't be looked for in the European ensemble or Utah's charts" in said.splitlines()[-1]
    code, said, _ = go([["", down], ["no site yet", down]], (2026, 12, 26, 5, 28))     # what was seen before the network went stays seen
    assert code == 4 and "not in yet for Utah's charts (no site yet), so" in said.splitlines()[-1] and "European" not in said.splitlines()[-1]


def test_what_the_branches_hold_and_the_callers_clone_left_alone():
    def git(where, *args):
        return subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "-c", "maintenance.auto=false", *args], check=True, capture_output=True, text=True).stdout   # since 2.47 git tidies up in the background after a fetch, which can change .git during the check

    def save(files, branch):
        git(origin, "checkout", "-q", "--orphan", branch)
        for name, text in files.items():
            (origin / name).parent.mkdir(parents=True, exist_ok=True)
            (origin / name).write_text(text)
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", branch)
        git(origin, "rm", "-rq", "--cached", ".")
    was = os.environ.get("GIT_ALLOW_PROTOCOL")
    os.environ["GIT_ALLOW_PROTOCOL"] = "file"                          # git fetches a left-out file from a local folder only if told; and nothing goes online
    with tempfile.TemporaryDirectory() as d:
        origin, clone = pathlib.Path(d, "origin"), pathlib.Path(d, "clone")
        origin.mkdir()
        git(origin, "init", "-q")
        git(origin, "config", "uploadpack.allowFilter", "true")
        git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        save({"manifest.json": json.dumps({"latest_runs": {wr.MODEL: "2026122606", "ncep_gefs05": "2026122612"}})}, "flow")
        shown = {"track": ["2026-12-26T12:00Z", "2026-12-26T00:00Z"], "total": ["2026-12-26T00:00Z"], "short": {"track": ["2026-12-26T18:00Z"], "total": ["2026-12-26T06:00Z"]}}
        save({"data/runs.json": json.dumps(shown)}, "site")
        save({f"utah/{n}-fam/{r}.json": "{}" for n in wr.uf.SITES.values() for r in (RUN, "2026122612") if (n, r) != ("jhrv", "2026122612")}, "runs-2026-27")
        url = origin.as_uri()
        git(d, "clone", "-q", "--depth", "1", "-b", "flow", url, str(clone))
        git(clone, "fetch", "-q", "--depth", "1", "origin", "flow")
        (clone / "pipeline").mkdir()
        shutil.copy(HERE / "plumes.json", clone / "pipeline")
        wr.HERE = clone / "pipeline"                                    # the script as if run from that clone
        ran, real = [], wr.git
        wr.git = lambda *a: ran.append(a) or real(*a)
        before = {p: p.read_bytes() for p in (clone / ".git").rglob("*") if p.is_file()}
        assert wr.git(clone, "remote", "get-url", "origin").strip() == url
        assert wr.european(url, RUN) == "" and wr.european(url, "2026122606") == ""     # a newer 06z counts as in
        assert wr.european(url, "2026122612") == "the newest there is 06z 12/26"
        assert wr.utah(url, RUN) == ""
        assert wr.utah(url, "2026122612") == "missing: Jackson Hole"
        assert wr.utah(url, "2026122700") == "no site yet"
        assert wr.american(url, "2026122612") == "" and wr.american(url, "2026122618") == "the newest there is 12z 12/26"
        assert wr.single(url, "2026122612") == "" and wr.single(url, "2026122700") == "the newest there is 12z 12/26"
        assert wr.evening(url, "2026122606") == "" and wr.evening(url, "2026122618") == "the newest there is 06z 12/26"         # one map of two is not in
        assert wr.in_trend(url, "2026122612") == "the newest there is 06z 12/26" and wr.in_trend(url, "2026122606") == ""        # Open-Meteo's copy, and no early read
        save({"manifest.json": json.dumps({"run": "2026122612", "hours": 240})}, "early")
        assert wr.in_trend(url, "2026122612") == "the newest there is 06z 12/26"         # read, but trend.md hasn't got it: not in
        for own, copy, want in (("2026122612", "2026122606", ""), (None, "2026122606", "the newest there is 06z 12/26"), (None, "2026122612", ""), ("2026122612", None, "")):
            git(origin, "update-ref", "-d", "refs/heads/flow")
            save({"manifest.json": json.dumps({"early": own, "latest_runs": {wr.MODEL: copy, "ncep_gefs05": "2026122612"}})}, "flow")
            assert wr.in_trend(url, "2026122612") == want, (own, copy)
        git(origin, "update-ref", "-d", "refs/heads/flow")
        save({"manifest.json": json.dumps({"latest_runs": {wr.MODEL: "2026122606"}})}, "flow")
        ran.clear()
        assert wr.look(url, RUN, {}) == "the European ensemble: in; Utah's charts: in" and len(ran) == wr.GITS
        state = {}
        assert "couldn't look" in wr.look(url, "2027120100", state) and "Utah's charts" not in state    # a season with no branch yet
        assert before == {p: p.read_bytes() for p in (clone / ".git").rglob("*") if p.is_file()}
        wr.HERE, wr.git = HERE, real
    os.environ.pop("GIT_ALLOW_PROTOCOL") if was is None else os.environ.update(GIT_ALLOW_PROTOCOL=was)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
