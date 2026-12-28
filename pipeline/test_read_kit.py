#!/usr/bin/env python3
"""python3 pipeline/test_read_kit.py: the reading kit (read_kit.py) on a made-up repo with its own remote. The scripts it calls are stand-ins that print their name; no network."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read_kit as rk  # noqa: E402

NOON = dt.datetime(2026, 12, 23, 20, 10, tzinfo=dt.timezone.utc)      # Wed Dec 23, 1:10 pm MT
SCAN = (HERE / "SCAN.md").read_text(encoding="utf-8")
SHORT = ("HRRR", "three_way", "center_read", "rest_of_storm")          # words only the short range's files may hold; the stand-ins and pages below carry them
STUBS = ("read_parts", "read_kit", "hold_out", "app_radar", "owed", "three_way", "center_read", "rest_of_storm", "fam_total", "early_check")
RUN = "2026122312"
PAGES = {
    "flow": {"manifest.json": json.dumps({"flow_status": {m: {"run": RUN} for m in rk.MODELS.values()}}), "latest/hours.md": "hours page HRRR",
             **{f"latest/{x}.md": f"{x} page" for x in ("trend", "summary", "nbm", "nws", "cold_calm", "similar")}},
    "plumes": {"manifest.json": json.dumps({"products": {p: {"latest_by_site": {"CLN": RUN, "JHRV": RUN}} for p in ("ens", "rrfs")}}), "latest/alta.md": "alta page", "latest/lake-effect.md": "lake page",
               **{f"{p}/{RUN}/{c}.png": "picture" for p in ("ens", "rrfs") for c in ("CLN", "JHRV")}},
    "obs": {"latest/obs.md": "obs page", "latest/scorecard.md": "# Forecast scorecard\nsnow table\n\n### More\nlower down\n\n## Water at SNOTEL (diagnostic)\nwater table\n\n### Yet more\nlowest"},
    "site": {"data/compare.json": '{"run":"2026-12-23T12:00Z"}', "data/radar.json": "{}", "data/app.json": json.dumps({"sites": {"CLN": {"days": [{"d": "2026-12-24", "tag": "good"}]}}})},
    "experts": {"nws/index.csv": "issued\n"},
    "climo": {"latest/climo.md": "climo page"},
}
WATCH = "call,2026-12-23,10:20,Utah,CLN,,2026-12-31,2027-01-03,2027-01-03,WATCH,low,1,m19,opus-5.5/scan,,,,trip\n"


def git(*a, cwd, **env):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false", *a], cwd=cwd, check=True, capture_output=True, text=True, env={**os.environ, **env}).stdout


def put(root, files):
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8", newline="\n")


def branch(far, name, files, **env):
    git("checkout", "-q", "--orphan", name, cwd=far)
    git("rm", "-rfq", "--ignore-unmatch", ".", cwd=far)
    put(far, files)
    git("add", "-A", cwd=far)
    git("commit", "-qm", name, cwd=far, **env)
    git("checkout", "-q", "main", cwd=far)


@contextlib.contextmanager
def repo(watch=True, words="2026-12-23", inputs="", old=()):
    """(the clone, its remote): the repo's own steps, made-up words and rows, every branch. old: branches whose newest commit is from last year."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        far, near = pathlib.Path(t) / "far", pathlib.Path(t) / "near"
        far.mkdir()
        git("init", "-q", "-b", "main", cwd=far)
        shutil.copytree(HERE / "fixtures" / "day" / "live", far / "live")
        stub = 'import pathlib, sys\nsys.stdout.reconfigure(encoding="utf-8")\nprint("ran", pathlib.Path(__file__).stem, *sys.argv[1:], "\\u2013")\n'
        put(far, {f"pipeline/{x}.py": stub for x in STUBS})
        for x in ("SCAN.md", "RARITY.md", "experts.json"):
            shutil.copy(HERE / x, far / "pipeline" / x)
        shutil.copy(HERE.parent / "ROADMAP.md", far)
        put(far, {f"playbook/{x}.md": f"card {x}" for x in ("decide", "patterns", "method", "chase-rules", "model-trust", "sites/alta-snowbird", "sites/colorado-local", "sites/jackson")})
        put(far, {"DECISIONS.md": "d", "TODO.md": "# To-do\n\n## Dated\n- first\n" + "- [ ] a job\n" * 130 + "- last dated\n\n## Other\n- no",
                  "live/season-2026-27.md": "season note", "live/states.md": f"# States\n{inputs}\n\n## Utah ({words})\nour words\n", "live/overview.md": f"## Overall ({words})\nwords\n"})
        if watch:
            with (far / "live/decisions.csv").open("a", encoding="utf-8", newline="\n") as f:
                f.write(WATCH)
        with (far / "live/reported.csv").open("a", encoding="utf-8", newline="\n") as f:
            f.write("2026-12-23,alta,12,reported,60,80,5:00am,2026-12-23,x,report,,\n")
        git("add", "-A", cwd=far)
        git("commit", "-qm", "main", cwd=far)
        last = {"GIT_COMMITTER_DATE": "2025-01-01T00:00:00Z"}
        for name, files in PAGES.items():
            branch(far, name, files, **(last if name in old else {}))
        git("clone", "-q", "--single-branch", far.as_uri(), str(near), cwd=t)
        home, pattern = rk.home, rk.pattern
        rk.home, rk.pattern = (lambda u, s: pathlib.Path(t) / "kit" / f"{u}-{s}"), (lambda root, pil, now: f"{pil} text")
        try:
            yield near, far
        finally:
            rk.home, rk.pattern = home, pattern


def go(stage, update, root, now=NOON, small=False):
    """(the screen, {file name: text})"""
    folder = rk.home(update, stage)
    screen = "\n".join(getattr(rk, stage)(update, now, rk.Kit(root), folder, small))
    return screen, {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.txt")}


def heads(files, short=None):
    """The names of the pieces in a stage's files; short: in the short range's only (True) or in the others only (False)."""
    return "\n".join(re.findall(r"(?m)^={15} (.*) ={15}$", "\n".join(v for k, v in files.items() if short in (None, k.startswith("short-range")))))


# ------------------------------------------------------------------ the files
def check_files(files, cap, size):
    for stem in ("", "short-range-"):
        mine = sorted((k for k in files if re.fullmatch(rf"{stem}\d+\.txt", k)), key=lambda k: int(re.findall(r"\d+", k)[0]))
        for n, k in enumerate(mine, 1):
            name = f"{'short range ' if stem else ''}file {n} of {len(mine)}"
            rows = files[k].split("\n")
            assert rows[0].startswith(name) and rows[-2:] == [f"END of {name}", ""], (k, rows[0], rows[-2:])
            assert sum(map(size, rows)) <= cap, (k, sum(map(size, rows)))


def test_files_are_whole_and_no_line_is_split():
    rnd = random.Random(3)
    line = lambda: "".join(rnd.choice("abcdef é–12.| ") for _ in range(rnd.choice((0, 5, 90, 90, 90, 900))))  # noqa: E731
    pieces = [(f"piece {i}", "\n".join(line() for _ in range(rnd.choice((1, 40, 700))))) for i in range(12)]
    for small in (False, True):
        with tempfile.TemporaryDirectory() as t:
            out = rk.write(pathlib.Path(t), pieces, small)
            files = {p.name: p.read_text(encoding="utf-8") for p, _ in out}
            assert len(files) > 3 and [b for _, b in out] == [p.stat().st_size for p, _ in out]
            check_files(files, rk.SMALL if small else rk.CAP + 60, (lambda x: len(x.encode()) + 1) if small else rk.weight)
            rows = [r for p, _ in out for r in files[p.name].split("\n")[1:-3] if not re.fullmatch(r"={15} .*, continued ={15}", r)]
            want = [r for n, text in pieces for r in ("", f"=============== {n} ===============", *text.split("\n"))]
            assert [r for r in rows if r] == [r for r in want if r], "a line was lost, repeated or cut"


def test_the_cap_fits_the_read_tool():
    """25,000 tokens a read. Measured Dec 27 2026: it cut a page of tables at weight 17,900 and one of words at 18,700."""
    assert rk.CAP <= 16000 and rk.SMALL <= 28 * 1024
    assert rk.weight("| 0.02 | 0.31 |") > 2 * rk.weight("words are light")


# ------------------------------------------------------------------ SCAN.md's own list
def part(head):
    return re.split(r"(?m)^#{2,3} ", SCAN.split(f"\n{head}\n", 1)[1])[0]


def asked():
    """What SCAN.md tells an update to read from files, branches and scripts: {name as SCAN.md writes it: its last part}."""
    always = "\n".join(x for x in part("### Always").split("\n") if not x.startswith("- *Morning:*"))
    by_hand = part("## Few messages, each a full one").split("**The kit fails:**")[1]
    table = "\n".join(x for h in ("## The afternoon update", "## The morning update") for x in part(h).split("\n"))
    named = set(re.findall(r"`([^` ]*\.(?:md|json|csv))`", always + by_hand + table)) | {p for p in re.findall(r"git show origin/[\w-]+:([^`\s]+)", SCAN) if "<" not in p}
    named |= {f"read_parts.py {c}" for c in re.findall(r"`(?:…|read_parts\.py) ([a-z]+)", always + table)} | set(re.findall(r"\bPMD\w+", always))
    named |= set(re.findall(r"`(?:python3 pipeline/)?(\w+\.py)[ `]", always + table))
    not_reading = {"pipeline/experts.json", "latest/<CODE>.md", "live/*.csv",        # a setting; "only if needed"; the columns, checked apart
                   "brief_check.py", "issue_record.py", "read_parts.py", "nws_rows.py"}      # checks, and rows written
    return {n for n in named - not_reading if "storm-chaser.md" not in n}      # the project memory: the run's own tool


def test_everything_scan_names_is_in_the_kit():
    names = asked()
    assert len(names) > 35 and {"method.md", "latest/similar.md", "PMDMRD", "read_parts.py windows", "data/radar.json", "ROADMAP.md", "TODO.md", "three_way.py"} <= names, sorted(names)
    with repo(watch=True) as (near, _):
        got = "\n".join(heads(go(stage, "afternoon", near)[1]) for stage in ("start", "runs"))
        lost = [n for n in names if n.rsplit("/", 1)[-1] not in got]
        assert not lost, f"SCAN.md tells the updates to read {sorted(lost)}: add it to read_kit.py"
        for b in re.findall(r"(?m)^  - `([\w-]+)`", part("### Always")):
            assert f"`{b}`" in got, f"nothing of branch `{b}` is in the kit"
        for p in near.glob("playbook/sites/*.md"):
            assert p.name in got


def test_start_reads_whole():
    with repo() as (near, _):
        for update in rk.UPDATES:
            screen, files = go("start", update, near)
            text = "\n".join(files[k] for k in sorted(files))
            check_files(files, rk.CAP + 60, rk.weight)
            assert f"READ EVERY FILE BELOW, WHOLE, WITH THE READ TOOL, ALL IN ONE MESSAGE ({len(files)} files)" in screen and all(k in screen for k in files)
            assert "2026-12-23" in screen and "13:10 MT" in screen and "MISSING" not in screen, screen
            for x in ("- first", "- last dated", "card method", "card sites/jackson", "season note", "our words", "## 3. Playbook rules", "ran read_parts decisions –", "--- live/timing.csv"):
                assert x in text, (update, x)
            assert "- no" not in text.split("\n") and "## 4." not in heads(files) and text.count("- [ ] a job") == 130
            lines = [x for k in sorted(files) for x in files[k].split("\n")]
            scan = lines[lines.index("=============== pipeline/SCAN.md, whole ===============") + 1:]
            assert [x for x in SCAN.split("\n") if x][-1] in scan and set(filter(None, SCAN.split("\n"))) <= set(lines), "SCAN.md is there to its last line"
            order = [screen.find(x) for x in ("### Wait for the runs", "READ EVERY FILE")]
            assert {"overnight": 0 < order[0] < order[1], "afternoon": 0 < order[1] < order[0], "morning": order[0] == -1 and "### Dispatch first" in screen}[update], update
        assert rk.columns(near, "timing").count("\n") <= 3 and "#" not in rk.columns(near, "timing").split("\n", 1)[1][:1], "a comment is not a row"


def test_a_missed_update_is_said():
    with repo(words="2026-12-22, afternoon") as (near, _):
        assert "NO MAIN UPDATE HAS WRITTEN TODAY" in go("start", "morning", near)[0] and "NO MAIN UPDATE" not in go("start", "overnight", near)[0]
        assert "discussions), AFD" not in heads(go("runs", "morning", near)[1]), "all four offices, as overnight"
    with repo(words="2026-12-23, 12:16 pm") as (near, _):
        assert rk.missed(near, NOON.date()), "a short update's words are not a main one's"


# ------------------------------------------------------------------ the runs
def test_the_short_range_is_apart():
    with repo() as (near, _):
        for update in rk.UPDATES:
            screen, files = go("runs", update, near)
            check_files(files, rk.CAP + 80, rk.weight)
            main = "\n".join(v for k, v in files.items() if not k.startswith("short-range"))
            for w in SHORT:
                assert w not in main and (w not in screen or w == "rest_of_storm"), (update, w)
            assert "hours.md" in heads(files, True) and "hours.md" not in heads(files, False) and "three_way" in heads(files, True)
            first = files["short-range-1.txt"].split("\n")[0]
            assert "only once the provisional call is written down" in first
            assert screen.index("NOT YET: the short range") < screen.index("short-range-1.txt") and "short-range-RRFS" not in screen
            assert "short-range-RRFS-CLN" in files["short-range-1.txt"] and (rk.home(update, "runs") / f"short-range-RRFS-CLN-{RUN}.png").exists()


def test_a_short_range_failure_tells_nothing_early():
    with repo() as (near, _):
        put(near, {"pipeline/three_way.py": "import sys\nprint('HRRR says 9 inches')\nsys.exit(1)\n"})
        screen, files = go("runs", "afternoon", near)
        kit = rk.Kit(near)
        kit.step("hours", lambda: 1 / 0 if SHORT else "", short=True)
        assert kit.bad == ["hours: FAILED"] and "division" in kit.pieces[0][1], "its own words stay in its own file"
        assert "three_way.py --write" in screen.split("MISSING, STALE OR BROKEN")[1] and "9 inches" not in screen and "9 inches" in files["short-range-1.txt"]


def test_what_is_broken_is_named_and_the_rest_comes():
    with repo(old=("obs",)) as (near, far):
        git("branch", "-D", "climo", cwd=far)
        put(near, {"pipeline/owed.py": "import sys\nprint('half of it')\nsys.exit(3)\n", "pipeline/app_radar.py": "import time\nprint('begun', flush=True)\ntime.sleep(60)\n"})
        limit, whole = rk.Kit.left, time.monotonic()
        rk.Kit.left = lambda self, n: 1 if n == 90 else limit(self, n)
        try:
            screen, files = go("runs", "afternoon", near)
        finally:
            rk.Kit.left = limit
        assert time.monotonic() - whole < 40
        bad, text = screen.split("MISSING, STALE OR BROKEN")[1].split("Not due")[0], "\n".join(files.values())
        for x in ("branch `climo`: COULD NOT BE FETCHED", "branch `obs`: STALE", "owed.py (the resorts to log a row for): it ended with exit 3", "app_radar.py): NOT READ, it took too long", "`climo` latest/climo.md: FAILED"):
            assert x in bad, (x, bad)
        assert "!! owed.py" in text and "half of it" in text and "!! the 15-day chart" in text and "begun" in text and "!! `climo` latest/climo.md" in text
        for x in ("trend page", "obs page", "PMDMRD text", "ran fam_total CLN", "hours page"):
            assert x in text, x


def test_start_outlives_a_missing_file():
    with repo() as (near, _):
        (near / "playbook/patterns.md").unlink()
        (near / "live/states.md").unlink()
        screen, files = go("start", "afternoon", near)
        text = "\n".join(files.values())
        assert "playbook/patterns.md: FAILED" in screen and "live/states.md: FAILED" in screen and "!! playbook/patterns.md" in text and "card method" in text and "- last dated" in text


def test_only_what_is_due():
    line = "Inputs as issued: IFS 12/23 12z; AIFS 12/23 12z; GEFS 12/23 12z; AIGEFS 12/23 12z; WN2 12/23 12z; Utah ensemble 12/23 12z."
    with repo(watch=False, inputs=line) as (near, _):
        screen, files = go("runs", "morning", near)
        names, undue = heads(files), screen.split("Not due by SCAN.md")[1]
        for x in ("climo.md", "cold_calm.md", "similar.md", "trend.md", "latest/alta.md", "app_radar.py"):
            assert x not in names and x in undue, x
        assert "nbm.md" in names and "nws.md" in names and "fam_total.py CLN" in names
        assert "trend.md" in heads(go("runs", "afternoon", near)[1]), "after noon it is read whatever its run"
        assert "RARITY" in go("start", "morning", near)[0].split("Not due")[1]
    with repo(inputs=line.replace("GEFS 12/23 12z", "GEFS 12/23 06z", 1)) as (near, _):
        names = heads(go("runs", "morning", near)[1])
        assert all(x in names for x in ("trend.md", "climo.md", "cold_calm.md", "similar.md", "RRFS")) and "latest/alta.md" not in names


def test_newer():
    line = "Inputs as issued: IFS 12/31 12z; GEFS 1/1 00z."
    assert not rk.newer(line, {"IFS": "2026123112"}) and rk.newer(line, {"IFS": "2027010100"}) and rk.newer(line, {"GEFS": "2027010106"}) and not rk.newer(line, {"GEFS": "2026123118"})
    assert rk.newer(line, {"AIFS": "2026123112"}) and rk.newer("", {"IFS": "2026123112"}) and rk.newer(line.replace("IFS", "AIFS"), {"IFS": "2026123112"})


def test_rows_and_reports():
    """No rows after 9 pm; what is left of a storm waits for the morning's reports."""
    with repo() as (near, _):
        go("start", "afternoon", near)
        names = heads(go("runs", "afternoon", near)[1])
        assert "three_way.py --write" in names and "owed.py" in names and "rest_of_storm.py" in names
        late = dt.datetime(2026, 12, 24, 4, 30, tzinfo=dt.timezone.utc)      # 9:30 pm
        go("start", "afternoon", near, late)
        screen, files = go("runs", "afternoon", near, late)
        assert "--write" not in heads(files) and "owed.py" not in heads(files) and "owed.py (started after 9 pm" in screen
        screen, files = go("runs", "overnight", near)
        assert "rest_of_storm" not in heads(files) and "rest_of_storm.py (this morning's reports" in screen
        rows = (near / "live/reported.csv").read_text(encoding="utf-8")
        put(near, {"live/reported.csv": rows.replace("\n2026-12-23,", "\n2026-12-22,")})
        screen, files = go("runs", "morning", near)
        assert "rest_of_storm" not in heads(files) and "rest_of_storm.py: NOT RUN" in screen


def test_pulls():
    with repo() as (near, far):
        put(far, {"playbook/method.md": "card one"})
        git("commit", "-qam", "one", cwd=far)
        assert "card one" in "\n".join(go("start", "afternoon", near)[1].values()), "start pulls"
        go("start", "morning", near)
        put(far, {"playbook/method.md": "card two"})
        git("commit", "-qam", "two", cwd=far)
        put(near, {"playbook/decide.md": "a row not yet saved"})
        assert "card two" not in "\n".join(go("runs", "morning", near)[1].values()) and rk.read(near, "playbook/method.md") == "card one", "the morning's rows are written by now: no pull"
        text = "\n".join(go("runs", "afternoon", near)[1].values())
        assert "+card two" in text and "-card one" in text, "what the pull changed is shown"
        put(far, {"playbook/decide.md": "clash"})
        git("commit", "-qam", "three", cwd=far)
        assert "git pull: FAILED" in go("start", "overnight", near)[0]


# ------------------------------------------------------------------ what the updates are told
def test_scan_and_the_notes_open_with_it():
    import brief_pointer
    first = SCAN.split("\n")[2]
    cmd = r"python3 pipeline/read_kit\.py (start|runs) (\w+)"
    assert re.search(cmd, first) and "before you read anything" in first and "all in one message" in first
    note = brief_pointer.TEXT
    assert re.search(cmd, note).groups() == ("start", "afternoon") and "start morning" in note and note.index("read_kit.py") < note.index("pipeline/SCAN.md"), "the command is the first thing it says to do"
    for stage, update in re.findall(cmd, SCAN + note):
        assert stage in ("start", "runs") and update in rk.UPDATES, (stage, update)
    for head in ("### Late, missed, twice or refused", "### Wait for the runs", "### Dispatch first"):
        assert f"\n{head}\n" in SCAN and head in (HERE / "read_kit.py").read_text(encoding="utf-8"), "the kit prints this section"
    assert "read_kit.py runs" in part("### Wait for the runs")


def test_command_line():
    for args in (["runs"], ["start", "evening"], ["begin", "morning"]):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                rk.main(args)
            except SystemExit as e:
                assert e.code == 2
            else:
                raise AssertionError(args)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
