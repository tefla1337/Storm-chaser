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
SHORT = ("hours page", "short-range-RRFS", "ran three_way", "ran center_read", "ran rest_of_storm", "ran read_parts lifts")      # what only the short range's files may hold: all that prints HRRR, RRFS or CAIC WRF numbers
STUBS = ("read_parts", "read_kit", "hold_out", "app_radar", "owed", "three_way", "center_read", "rest_of_storm", "fam_total", "early_check")
RUN = "2026122312"
PAGES = {
    "flow": {"manifest.json": json.dumps({"flow_status": {m: {"run": RUN} for m in rk.MODELS.values()}}), "latest/hours.md": "hours page HRRR", "latest/trend.md": "trend page\n\n**Colorado's east wind** (average): **EAST for the report of Fri 12/25**\n\n## CLN",
             **{f"latest/{x}.md": f"{x} page" for x in ("summary", "nbm", "nws", "cold_calm", "similar", "setup", "setup_lows")}},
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
        for x in ("SCAN.md", "RARITY.md", "experts.json", "lookbacks.py", "considering.py"):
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


# What SCAN.md names that is no reading of the kit's. A new name in SCAN.md goes in the kit or here.
NOT_IN_THE_KIT = {
    # written, or checked after writing
    "brief_check.py", "brief_pointer.py", "issue_record.py", "day_split.py", "save_update.py", "preflight.py", "before_posts.py", "opensnow_row.py", "score_forecasts.py", "live/owed.json", ".inputs.json", ".md", "live/_template.md",
    "live/<region>-<date>.md", "live/briefs/<date>.inputs.json", "live/briefs/YYYY-MM-DD.md", "live/radar.md", "live/*.csv", "IMPROVE.md",
    # run or read by hand, at the step that says so: the wait, the live trip's lines, the brief of the agent that writes the second opinion, one picture, a case, a page only sometimes needed
    "SECOND-OPINION.md", "wait_runs.py", "avalanche.py", "plume_montage.py", "cases/INDEX.md", "latest/<CODE>.md", "rrfs/<YYYYMMDD>.csv", "data/drive.json", "nws/index.csv",
    # settings, other runs' files, and where a rule comes from
    "pipeline/experts.json", "pipeline/obs.json", "obs.json", "PROJECT_INSTRUCTIONS.md", "SCAN-EARLY.md", "SCAN-SHORT.md", "SCAN-NOTES.md", "pipeline/SCAN-EARLY.md", "pipeline/SCAN-NOTES.md", "pipeline/SCAN-SHORT.md", "research/PLAN.md",
    "research/backtest.md", "band_score.py", "read_kit.py", "read_parts.py", "early_check.py",
    "read_parts.py morning", "read_parts.py afternoon"}      # the last two: headings, `…, morning`; early_check.py: `start overnight` prints it (test_start_reads_whole)


def asked():
    """What all of SCAN.md tells an update to read from files, branches and scripts, as SCAN.md writes it."""
    named = set(re.findall(r"`([^` ]*\.(?:md|json|csv))`", SCAN)) | {p for p in re.findall(r"git show origin/[\w-]+:([^`\s]+)", SCAN) if "<" not in p}
    named |= {f"read_parts.py {c}" for c in re.findall(r"`(?:…|(?:python3 pipeline/)?read_parts\.py) ([a-z]+)", SCAN)} | set(re.findall(r"\b(?:PMD|QPFH)\w+", SCAN))
    named |= set(re.findall(r"`(?:python3 pipeline/)?(\w+\.py)[ `]", SCAN))
    return {n for n in named - NOT_IN_THE_KIT if "storm-chaser.md" not in n}      # the project memory: the run's own tool


def test_everything_scan_names_is_in_the_kit():
    names = asked()
    assert len(names) > 35 and {"lookbacks.py", "live/lookbacks.csv", "live/setup_reads.csv", "latest/setup.md", "latest/setup_lows.md", "method.md", "latest/similar.md", "PMDMRD", "QPFHSD", "read_parts.py windows", "data/radar.json", "ROADMAP.md", "TODO.md", "three_way.py", "hold_out.py", "nws_rows.py", "center_read.py", "read_parts.py lifts"} <= names, sorted(names)
    with repo(watch=True) as (near, _):
        got = "\n".join(heads(files) + "\n" + "\n".join(re.findall(r"(?m)^--- live/\w+\.csv$", "\n".join(files.values()))) for files in (go(stage, "afternoon", near)[1] for stage in ("start", "runs")))
        got += heads(go("runs", "afternoon", near, NOON + dt.timedelta(8))[1])      # Dec 31: the window's first day, so the lifts too
        lost = [n for n in names if n.rsplit("/", 1)[-1].replace("*", "") not in got.replace("season-*.md", "season-.md")]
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
        assert rk.columns(near, "timing").count("\n") <= 4 and "#" not in rk.columns(near, "timing").split("\n", 1)[1][:1], "a comment is not a row"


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
                assert w not in main and w not in screen, (update, w)
            assert "hours.md" in heads(files, True) and "hours.md" not in heads(files, False)
            held = "\n".join(v for k, v in files.items() if k.startswith("short-range"))
            assert "ran three_way --write" in held and "ran center_read" in held and ("ran rest_of_storm" in held) == (update != "overnight"), "there, but held back"
            first = files["short-range-1.txt"].split("\n")[0]
            for text in (first, screen):
                assert "at every update" in text and "with a candidate for the short-range trial, once the provisional call is written down; with none, together with the rest" in text, "a quiet day opens it too"
            assert screen.index("HELD BACK: the short range") < screen.index("short-range-1.txt")
            assert "short-range-RRFS-CLN" in files["short-range-1.txt"] and (rk.home(update, "runs") / f"short-range-RRFS-CLN-{RUN}.png").exists()
        files = go("runs", "afternoon", near, NOON + dt.timedelta(8))[1]      # Dec 31: the lifts are due too
        assert "read_parts.py lifts" in heads(files, True) and "read_parts.py lifts" not in heads(files, False), "HRRR's wind"


def test_our_rows_since_the_start_are_held_back():
    """A second `runs`: the pull moved main, and the first one's three_way.py and a short update have logged rows with short-range numbers."""
    with repo() as (near, far):
        go("start", "afternoon", near)
        put(far, {"playbook/method.md": "card two"})
        git("commit", "-qam", "two", cwd=far)
        text = go("runs", "afternoon", near)[1]
        assert "rows were added" not in "\n".join(text.values()), "no row yet"
        for name, row in (("forecasts", "2026-12-23,CLN,2026-12-23,2026-12-23,,,,7.7,,three-way,HRRR 9.1 RRFS 6.3,,,2026-12-24,2026-12-24,,,,,\n"),
                          ("decisions", WATCH.replace("trip", "HRRR 9.1 at Alta"))):
            with (near / f"live/{name}.csv").open("a", encoding="utf-8", newline="\n") as f:
                f.write(row)
        files = go("runs", "afternoon", near)[1]
        main = "\n".join(v for k, v in files.items() if not k.startswith("short-range"))
        held = body({k: v for k, v in files.items() if k.startswith("short-range")}, "CHANGED SINCE")
        assert "HRRR 9.1" not in main and "three-way" not in main, "not before the provisional call"
        assert "+card two" in main and main.count("rows were added or changed") == 2, "said there"
        assert "three-way,HRRR 9.1 RRFS 6.3" in held and "HRRR 9.1 at Alta" in held, "and nothing is lost"


def test_a_short_range_failure_tells_nothing_early():
    with repo() as (near, _):
        kit = rk.Kit(near)
        kit.step("hours", lambda: {}["HRRR says 9 inches"], short=True)
        assert kit.bad == ["hours: FAILED"] and "9 inches" in kit.pieces[0][1], "its own words stay in its own file"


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
        for x in ("trend page", "obs page", "PMDMRD text", "QPFHSD text", "ran fam_total CLN", "hours page"):
            assert x in text, x


def test_the_snow_discussion_from_either_server():
    """WPC's heavy snow discussion isn't on the `experts` branch: IEM, then the NWS server, then a failure that says so; it asks for no row in the expert log."""
    now = dt.datetime(2026, 12, 28, 19, tzinfo=dt.timezone.utc)
    cfg = json.loads((HERE / "experts.json").read_text(encoding="utf-8"))["nws"]
    body = b"FOUS11 KWBC 280839\nQPFHSD\n\nProbabilistic Heavy Snow and Icing Discussion\n339 AM EST Mon Dec 28 2026\n\n...Western U.S...\n"
    web, show = rk.rp.web, rk.show
    rk.show = lambda root, branch, path: b"issued_utc,pil,kind,has_long_term,bytes,fetched_utc,path\n"
    try:
        for url, said in ((rk.rp.iem("QPFHSD", cfg), "from IEM"), (cfg["fallback"]["QPFHSD"], "IEM IS DOWN: the NWS server =====")):
            rk.rp.web = lambda urls, url=url: {url: b"054 \n" + body} if url in urls else {}
            text = rk.pattern(HERE.parent, "QPFHSD", now)
            assert said in text and "Western U.S" in text and "ref: none" in text, text
        rk.rp.web = lambda urls: {}
        try:
            rk.pattern(HERE.parent, "QPFHSD", now)
            raise AssertionError("nothing answered, and no failure")
        except rk.rp.Whole:
            pass
    finally:
        rk.rp.web, rk.show = web, show


def test_start_outlives_a_missing_file():
    with repo() as (near, _):
        (near / "playbook/patterns.md").unlink()
        (near / "live/states.md").unlink()
        screen, files = go("start", "afternoon", near)
        text = "\n".join(files.values())
        assert "playbook/patterns.md: FAILED" in screen and "live/states.md: FAILED" in screen and "!! playbook/patterns.md" in text and "card method" in text and "- last dated" in text


def test_one_missing_or_empty_input_stops_nothing():
    """Each file of ours the kit reads, gone and then empty: both stages write their files, with the pages after it still there."""
    own = ["live/states.md", "live/overview.md", "live/reported.csv", "live/forecasts.csv", "live/decisions.csv", "live/experts.csv", "live/setup_reads.csv", "live/lookbacks.csv", "live/season-2026-27.md", "pipeline/obs.json", "pipeline/experts.json", "TODO.md"]
    with repo() as (near, _):
        real, kept = (rk.run, rk.pull, rk.fetch, rk.show), {}
        go("runs", "morning", near)      # the branches are here now
        rk.run, rk.pull, rk.fetch = (lambda cmd, limit, root=None: (0, "ran")), (lambda kit: "x"), (lambda kit, branches: None)      # what the scripts do with it is theirs
        rk.show = lambda root, b, path: kept.get((b, path)) or kept.setdefault((b, path), real[3](root, b, path))
        try:
            for name in own:
                text = (near / name).read_text(encoding="utf-8") if (near / name).exists() else None
                for now_ in (None, "", (text or "").split("\n", 1)[0] + "\n"):
                    if now_ is None:
                        (near / name).unlink(missing_ok=True)
                    else:
                        put(near, {name: now_})
                    for update in ("morning", "afternoon"):
                        got = heads(go("start", update, near)[1])
                        assert "playbook/method.md" in got and "newest morning" in got, (name, now_, update)
                        got = heads(go("runs", update, near)[1])
                        assert "trend.md" in got and "scorecard" in got and "three_way" in got and "hours.md" in got, (name, now_, update)
                if text is None:
                    (near / name).unlink()
                else:
                    put(near, {name: text})
        finally:
            rk.run, rk.pull, rk.fetch, rk.show = real
        (near / "live/states.md").unlink()
        screen = go("runs", "morning", near)[0]
        assert "whether the overnight update was missed: FAILED" in screen and "`Inputs as issued:` line: FAILED" in screen


def body(files, name):
    """The text of the pieces whose name holds `name`."""
    text = "\n".join(files[k] for k in sorted(files))
    return "\n".join(re.findall(rf"(?ms)^={{15}} [^\n]*{re.escape(name)}[^\n]* ={{15}}\n(.*?)(?=^={{15}} |\nEND of |\Z)", text))


def test_each_step_gets_its_dates():
    """The numbers our rows call for: the storm's own first report morning for hold_out.py, only mornings still to come for the totals."""
    with repo() as (near, _):
        files = go("runs", "afternoon", near)[1]
        assert "ran hold_out 2026-12-31 " in body(files, "hold_out.py"), body(files, "hold_out.py")
        assert "ran read_kit _totals " in body(files, "nws_rows.py --total") and "CLN,2026-12-31,2027-01-01" in body(files, "nws_rows.py --total")
        assert "ran fam_total CLN 2026-12-31 2027-01-01 " in body(files, "fam_total.py CLN")
        files = go("runs", "afternoon", near, NOON + dt.timedelta(8))[1]      # Dec 31: the storm's first report is in
        assert "ran hold_out 2026-12-31 " in body(files, "hold_out.py") and "2027-01-01" not in body(files, "hold_out.py"), "not tomorrow's date"
        assert "ran fam_total CLN 2027-01-01 2027-01-01 " in body(files, "fam_total.py CLN") and "CLN,2027-01-01,2027-01-01" in body(files, "nws_rows.py --total")
        with (near / "live/forecasts.csv").open("a", encoding="utf-8", newline="\n") as f:      # a number for the rest of that storm: its mornings, but still the storm's own first one for hold_out.py
            f.write("2026-12-31,CLN,2026-12-31,2026-12-31,0.5,0.2,1,6,low,system,rest of the storm,3,10,2027-01-01,2027-01-01,,,,m19,opus-5.5/afternoon\n")
        assert ("CLN", "2027-01-01", "2027-01-01", "2026-12-31") in rk.windows(near, dt.date(2026, 12, 31))
        assert "ran hold_out 2026-12-31 " in body(go("runs", "afternoon", near, NOON + dt.timedelta(8))[1], "hold_out.py")
    with repo(watch=False) as (near, _):
        assert "hold_out" not in heads(go("runs", "afternoon", near)[1])


def test_lifts_for_any_open_alta_window():
    """A GO or WATCH, or a heads-up in the words alone, with a ski day today or tomorrow; no other day."""
    def due(near, days=0):
        screen, files = go("runs", "afternoon", near, NOON + dt.timedelta(days))
        ran = "ran read_parts lifts" in "\n".join(files.values())
        assert ran != ("read_parts.py lifts (no Alta" in screen), "run, or said not to be due"
        return ran
    with repo() as (near, _):      # WATCH, Dec 31 to Jan 3
        assert [due(near, n) for n in (0, 6, 7, 11, 12)] == [False, False, True, True, False]
    with repo(watch=False) as (near, _):
        assert not due(near), "no window"
        for bullet, want in (("Thu 12/24 – Sat 12/26 · Alta (Tier 2).** a heads-up", True), ("Fri 12/25 · Alta (Tier 2).** a heads-up", False), ("Thu 12/24 · Alta (Tier 2): SKIP.** no", False), ("Tomorrow · Alta (Tier 2).** no date to read", True)):
            put(near, {"live/states.md": f"# States\n\n## Utah (2026-12-23)\n### Ahead\n- **{bullet}\n"})
            assert due(near) == want, bullet
    day = dt.date(2026, 12, 30)
    assert rk.told_dates("Thu 12/31 – Sun 1/3 · Alta", day) == ("2026-12-31", "2027-01-03") and rk.told_dates("Sat 13/45", day) == ("2026-12-30", "2026-12-30")


def test_the_run_before_and_the_folder():
    """A `start` over 8 hours old is another update's; each stage empties its folder first."""
    with repo() as (near, _):
        go("start", "afternoon", near, NOON - dt.timedelta(hours=9))      # 4:10 am
        put(near, {"live/overview.md": "x"})
        git("commit", "-qam", "mine", cwd=near)
        for stage in ("start", "runs"):
            put(rk.home("afternoon", stage), {"99.txt": "old", "old.png": "old"})
        assert "CHANGED SINCE" not in heads(go("runs", "afternoon", near)[1])
        assert not (rk.home("afternoon", "runs") / "99.txt").exists() and not (rk.home("afternoon", "runs") / "old.png").exists()
        go("start", "afternoon", near)
        assert not (rk.home("afternoon", "start") / "99.txt").exists()
        assert "CHANGED SINCE" in heads(go("runs", "afternoon", near)[1])
        go("start", "afternoon", near, NOON - dt.timedelta(hours=15.7))      # 9:28 pm the evening before
        assert "ran three_way --write" in "\n".join(go("runs", "afternoon", near)[1].values()), "its clock isn't this update's"


def test_only_what_is_due():
    line = "Inputs as issued: IFS 12/23 12z; AIFS 12/23 12z; GEFS 12/23 12z; AIGEFS 12/23 12z; WN2 12/23 12z; Utah ensemble 12/23 12z."
    with repo(watch=False, inputs=line) as (near, _):
        screen, files = go("runs", "morning", near)
        names, undue = heads(files), screen.split("Not due by SCAN.md")[1]
        for x in ("climo.md", "cold_calm.md", "similar.md", "summary.md", "latest/alta.md", "app_radar.py"):
            assert x not in names and x in undue, x
        assert "latest/trend.md and" in undue and body(files, "latest/trend.md").strip() == "**Colorado's east wind** (average): **EAST for the report of Fri 12/25**", "the page isn't due; its line for Winter Park's number always is"
        assert "nbm.md" in names and "nws.md" in names and "fam_total.py CLN" in names
        assert "trend.md" in heads(go("runs", "afternoon", near)[1]), "after noon it is read whatever its run"
        assert "RARITY" in go("start", "morning", near)[0].split("Not due")[1]
    with repo(inputs=line.replace("GEFS 12/23 12z", "GEFS 12/23 06z", 1)) as (near, _):
        names = heads(go("runs", "morning", near)[1])
        assert all(x in names for x in ("trend.md", "climo.md", "cold_calm.md", "similar.md", "RRFS")) and "latest/alta.md" not in names


def test_the_setup_is_always_there():
    """Its two pages at every update, a storm of ours or none, in the files read at once; its log's rules and last three rows (one a place) before the runs."""
    line = "Inputs as issued: IFS 12/23 12z; AIFS 12/23 12z; GEFS 12/23 12z; AIGEFS 12/23 12z; WN2 12/23 12z; Utah ensemble 12/23 12z."
    with repo(watch=False, inputs=line) as (near, far):
        with (near / "live/setup_reads.csv").open("a", encoding="utf-8", newline="\n") as f:
            f.write("".join(f"2026-12-2{n},13:30,CLN,2026-12-27,2026-12-28,8,over,1,guess {n},opus-5.6/afternoon\n" for n in range(4)))
        git("commit", "-qam", "guesses", cwd=near)
        for update in rk.UPDATES:
            text = body(go("start", update, near)[1], "the columns you will write")
            assert "issued,time,site,snow_from" in text and "# lean: over, under or right" in text, update
            assert re.findall(r"guess \d", text) == ["guess 1", "guess 2", "guess 3"], (update, text)
            files = go("runs", update, near)[1]
            plain = {k: v for k, v in files.items() if not k.startswith("short-range")}
            assert body(plain, "latest/setup.md").strip() == "setup page" and body(plain, "latest/setup_lows.md").strip() == "setup_lows page", update

        # the branch has one page, and that one says a run is old; the other isn't there yet
        page = "# The weather setup (generated)\n\nRuns: European 00z 12/21 **OLD**; the other model is MISSING. One run of each: a story.\n\nrest of it"
        git("checkout", "-q", "flow", cwd=far)
        put(far, {"latest/setup.md": page})
        git("rm", "-q", "latest/setup_lows.md", cwd=far)
        git("commit", "-qam", "later", cwd=far)
        screen, files = go("runs", "overnight", near)
        bad, text = screen.split("MISSING, STALE OR BROKEN")[1].split("Not due")[0], "\n".join(files.values())
        assert "`flow` latest/setup.md: European 00z 12/21 OLD; the other model is MISSING\n" in bad and "`flow` latest/setup_lows.md: FAILED" in bad, bad
        assert "rest of it" in text and "!! `flow` latest/setup_lows.md" in text and "alta page" in text and "nbm page" in text


BEFORE = "before,setup,2026-12-18 13:50,Alta,2026-12-21,{},how cold it ends,colder,60,,,,,,opus-5.6/afternoon\n"


def test_a_look_back_comes_before_any_report():
    """What lookbacks.py prints is in every `start`. A storm due: said on the screen before the browser pages, with the runs we had; no report from its first morning on is in any file until `runs`."""
    with repo() as (near, far):
        def log(rows):
            put(near, {"live/lookbacks.csv": (HERE / "fixtures/day/live/lookbacks.csv").read_text(encoding="utf-8") + rows})
        checks = rk.read(near, "live/reported_check.csv").rstrip("\n") + "\n"
        put(near, {"live/reported_check.csv": checks + "".join(f"2026-12-23,{d},alta,9,a page,9,match,x,\n" for d in ("2026-12-20", "2026-12-21"))})
        for update in rk.UPDATES:
            log("")
            screen, files = go("start", update, near)
            text = body(files, "look backs, open and due")
            assert "No look back is due." in text and "Columns: row,kind,when" in text and "LOOK BACK" not in screen and "_had" not in "\n".join(files.values()), update
            assert "# One storm changes nothing" in body(files, "the columns you will write"), "its rules are its header"
            assert "2026-12-23,alta,12" in body(files, "newest morning")
            log(BEFORE.format("2026-12-24"))
            screen, files = go("start", update, near)
            assert "OPEN setup, Alta, reports 2026-12-21 to 2026-12-24" in body(files, "look backs, open and due") and "LOOK BACK" not in screen, "tomorrow's report is still to come"

            log(BEFORE.format("2026-12-23"))
            screen, files = go("start", update, near)
            text = "\n".join(files.values())
            assert "DUE setup, Alta, reports 2026-12-21 to 2026-12-23" in body(files, "look backs, open and due"), update
            assert "2026-12-23,alta,12" not in text and "2026-12-23,alta,12" not in screen, (update, "today's report, before the first half is settled")
            for day in ("2026-12-21", "2026-12-22"):
                assert f"\n{day},alta," not in text and f"2026-12-23,{day},alta" not in text, (update, day, "one of the storm's own mornings, its first included")
            assert "2026-12-20,alta,0" in body(files, "newest morning") and "2026-12-23,2026-12-20,alta" in text, "the morning before the storm is shown"
            assert "Its reports logged so far were left out" in screen or update == "overnight"
            assert ("LOOK BACK DUE: Alta" in screen) == ("ran read_kit _had 2026-12-18 13:50" in text) == (update != "overnight"), "the morning's work, or that of the one doing the morning's"
            if update == "morning":
                assert screen.index("### Dispatch first") < screen.index("BEFORE YOU OPEN ANY RESORT REPORT") < screen.index("Then the browser pages")
            files = go("runs", update, near)[1]
            text = body(files, "held back for the look back")
            assert all(x in text for x in ("2026-12-21,alta,0", "2026-12-22,alta,7", "2026-12-23,alta,12", "2026-12-23,2026-12-21,alta")), "and nothing is lost"
        log(BEFORE.format("2026-12-23") + "after,setup,2026-12-23 10:00,Alta,2026-12-21,2026-12-23,,,,that way,yes,yes,none,fine,opus-5.6/morning\n")
        screen, files = go("start", "afternoon", near)
        assert "LOOK BACK" not in screen and "2026-12-23,alta,12" in "\n".join(files.values()), "settled"
        # a trip that had a second opinion: due the morning after its last ski day, its first half settled the same way; short rows from before its columns stay readable
        trip = "before,trip,2026-12-18 14:10,Alta,2026-12-21,{},the cold arrives on time,\"Big, not good\",30,,,,,,opus-5.6/afternoon,2026-12-19 18:00,\n"
        log(trip.format("2026-12-23"))
        screen, files = go("start", "morning", near)
        assert "OPEN trip, Alta, ski days 2026-12-21 to 2026-12-23" in body(files, "look backs, open and due") and "LOOK BACK" not in screen
        for more, n in (("", 1), (BEFORE.format("2026-12-23").replace("before,setup,", "before,setup,", 1), 2)):
            log(more + trip.format("2026-12-22"))
            screen, files = go("start", "morning", near)
            text = "\n".join(files.values())
            assert screen.count("LOOK BACK DUE: Alta") == n and "LOOK BACK DUE: Alta, a trip, ski days 2026-12-21 to 2026-12-22." in screen and "BEFORE YOU OPEN ANY RESORT REPORT" in screen
            assert "2026-12-23,alta,12" not in text and "ran read_kit _had 2026-12-18 14:10" in text
        log(trip.format("2026-12-22") + "after,trip,2026-12-23 10:00,Alta,2026-12-21,2026-12-22,,,,passed,yes,yes,none,fine,opus-5.6/morning,,1 of 2\n")
        screen, files = go("start", "morning", near)
        assert "LOOK BACK" not in screen, screen
        assert "2026-12-23,alta,12" in "\n".join(files.values()), "settled that first morning, so nothing stays held back"
        put(near, {"live/lookbacks.csv": "row\nx\n"})
        screen, files = go("start", "morning", near)
        assert "which look backs are due: FAILED" in screen and "before you open any report" in screen and "card method" in "\n".join(files.values())


def test_the_runs_we_had():
    """The setup's pages as they stood when the row was written: no run from after it, none too fresh to have been in, none days old."""
    import setup_table as st
    row = {"trough": None, "low": None, "jet": [90, 0], "dir": 270, "kt": 20, "c": -9.0, "moist": "dry", "in": 0.0}
    one = lambda model, run: json.dumps({"run": run, "model": model, "places": {c: [{"h": h, **row} for h in (12, 24)] for c in st.PLACES}})  # noqa: E731
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        far = pathlib.Path(t) / "far"
        far.mkdir()
        git("init", "-q", "-b", "runs-2026-27", cwd=far)
        put(far, {f"runs/setup_{m}/{x}.json": one(m, x) for m, runs in (("ecmwf", ("2026121512", "2026121812", "2026121900")), ("gfs", ("2026121712", "2026121800", "2026121812"))) for x in runs})
        git("add", "-A", cwd=far)
        git("commit", "-qm", "runs", cwd=far)
        real, rk.rp.git = rk.rp.git, lambda *a, **k: far.as_uri()
        try:
            def page(at):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    code = rk.main(["_had", at])
                return code, out.getvalue()
            code, text = page("2026-12-18 13:50")      # 20:50z
            assert code == 0 and "Runs: European 12z 12/18; American 12z 12/18." in text, text
            assert "since 12z 12/17" in text and "12z 12/15" not in text and "12/19" not in text.split("## ")[0], text
            assert "Runs: American 00z 12/18" in page("2026-12-18 11:00")[1], "a 12z run isn't in at 18z"
            code, text = page("2026-12-01 13:50")
            assert code == 1 and "can't tell" in text
        finally:
            rk.rp.git = real


def test_newer():
    line = "Inputs as issued: IFS 12/31 12z; GEFS 1/1 00z."
    assert not rk.newer(line, {"IFS": "2026123112"}) and rk.newer(line, {"IFS": "2027010100"}) and rk.newer(line, {"GEFS": "2027010106"}) and not rk.newer(line, {"GEFS": "2026123118"})
    assert rk.newer(line, {"AIFS": "2026123112"}) and rk.newer("", {"IFS": "2026123112"}) and rk.newer(line.replace("IFS", "AIFS"), {"IFS": "2026123112"})


def test_rows_and_reports():
    """No rows after 9 pm; what is left of a storm waits for the morning's reports."""
    with repo() as (near, _):
        go("start", "afternoon", near)
        names = heads(go("runs", "afternoon", near)[1])
        assert "three_way.py --write" in names and "owed.py" in names and "center_read.py" in names and "rest_of_storm.py" in names
        late = dt.datetime(2026, 12, 24, 4, 30, tzinfo=dt.timezone.utc)      # 9:30 pm
        go("start", "afternoon", near, late)
        screen, files = go("runs", "afternoon", near, late)
        assert "--write" not in heads(files) and "ran three_way –" in body(files, "three_way.py") and "owed.py" not in heads(files) and "owed.py (started after 9 pm" in screen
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
        with (near / "live/reported.csv").open("a", encoding="utf-8", newline="\n") as f:
            f.write("2026-12-23,snowbird,11,reported,60,80,5:00am,2026-12-23,x,report,,\n")
        screen, files = go("runs", "morning", near)
        assert "card two" not in "\n".join(files.values()) and rk.read(near, "playbook/method.md") == "card one" and "No pull was made" in screen, "the morning's rows are written by now: no pull"
        assert body(files, "CHANGED SINCE").strip() == "nothing", "its own rows are no pull's"
        git("checkout", "-q", ".", cwd=near)
        text = body(go("runs", "afternoon", near)[1], "CHANGED SINCE")
        assert "+card two" in text and "-card one" in text, "what the pull changed is shown"

        # a second `runs`: the first one's rows are not saved yet, and main has changed the same file
        rows = rk.read(near, "live/forecasts.csv")
        put(near, {"live/forecasts.csv": rows + "# ours\n"})
        put(far, {"live/forecasts.csv": rows + "# theirs\n"})
        git("commit", "-qam", "rows", cwd=far)
        screen, _ = go("runs", "afternoon", near)
        assert "git pull" not in screen and "No pull was made" in screen and rk.read(near, "live/forecasts.csv").endswith("# ours\n")
        screen = go("start", "overnight", near)[0]
        assert "git pull: FAILED" in screen and "commit them, then `git pull --rebase`" in screen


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
