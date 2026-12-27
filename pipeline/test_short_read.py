"""python3 pipeline/test_short_read.py: what each short read prints, what it says it left out, and that a file of another shape is refused. Made-up files; no network."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import short_read as sr  # noqa: E402

NOW = dt.datetime(2026, 12, 26, 23, 0, tzinfo=dt.timezone.utc)


def refused(f, *a):
    try:
        f(*a)
    except sr.Whole as e:
        return str(e.args[1])
    raise AssertionError("a broken file was read")


# ------------------------------------------------------------------ decisions
HOME = {"pipeline/SCAN.md": 'The voice\n### Owed a number\n', "playbook/chase-rules.md": "## Storm days\n", "ROADMAP.md": "# Roadmap\n", "TODO.md": "x"}
OLD = {
    "in SCAN": '- Three inches or more gets a row in every update. → `pipeline/SCAN.md` "Owed a number"',
    "in a bare name": "- Trips are driven. → `chase-rules.md`, TODO #3",
    "in ROADMAP 1": "- One-day trips are out. → ROADMAP §1",
    "wrapped": "- A brief says when it snows,\n  in hours. → `playbook/model-trust.md`,\n  `playbook/chase-rules.md` \"Storm days\"",
    "code": "- The map gets a new color. → `app/app.js`",
    "struck": "- ~~Briefs are short.~~ (superseded Dec 17: longer) → `TODO.md`",
}
LONE = {
    "no arrow": "- The repo stays public.",
    "home the update doesn't read": "- Briefs say the odds, judged in context. → `research/PLAN.md` §8",
    "section gone": '- An update opens with the drive. → `pipeline/SCAN.md` "The drive section"',
    "file gone": "- A GO names one day. → `playbook/gone.md`",
    "ROADMAP past what is read": "- Two chases a winter. → ROADMAP §6",
    "a table of numbers": "- Small days matter as trips do. → `live/forecasts.csv`",
}


def decisions_file(old, newest="- New one. → TODO", extra=""):
    return f"# Decisions log\n\nNotes.\n- how lines get here\n\n## 2026-12-26\n{newest}\n\n## 2026-12-25\n- Yesterday's code. → `app/app.js`\n\n## 2026-12-20\n" + "\n".join(old) + f"\n{extra}\n\n## 2026-12-10\n- First. → `app/app.js`\n"


def test_decisions():
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        for name, body in HOME.items():
            (root / name).parent.mkdir(exist_ok=True)
            (root / name).write_text(body, encoding="utf-8")
        text = decisions_file([*OLD.values(), *LONE.values()])
        said = "\n".join(sr.decisions(text, text, root))
        assert "- New one." in said and "- Yesterday's code." in said, "both newest dates are whole"
        for why, line in OLD.items():
            assert line not in said, why
        for why, line in LONE.items():
            assert line in said, why
        assert "LEFT OUT: 7 older lines" in said and "4 whose home is a file an update reads, 2 on code" in said and "1 struck through" in said, said[-600:]
        assert "decisions --find <words>" in said.splitlines()[-1]
        # a line under an older date that the last update hadn't seen, and one changed since
        added = "- The late one is code. → `app/app.js`"
        said = "\n".join(sr.decisions(decisions_file([*OLD.values(), *LONE.values()], extra=added), decisions_file([OLD["code"]]), root))
        assert added in said and OLD["in SCAN"] in said and OLD["code"] not in said
        # every line is printed or counted, never both, never neither
        n = len(sr.entries(text))
        shown = sum(1 for _, x in sr.entries(text) if x in "\n".join(sr.decisions(text, text, root)))
        assert shown + 7 == n, (shown, n)


def test_decisions_broken():
    good = decisions_file(list(OLD.values()))
    assert "neither" in refused(sr.entries, good.replace("- One-day", "One-day"))
    assert "not a date" in refused(sr.entries, good.replace("## 2026-12-20", "## December 20"))
    assert "not a date" in refused(sr.entries, good.replace("## 2026-12-20", "## 2026-12-27"))
    assert "two dates" in refused(sr.entries, "# Decisions log\n\n## 2026-12-26\n- One.\n")


def test_find():
    text = decisions_file([*OLD.values(), *LONE.values()])
    said = "\n".join(sr.find(text, ["brief", "HOURS"]))
    assert OLD["wrapped"] in said and "## 2026-12-20" in said and OLD["in SCAN"] not in said and "1 of 15 lines" in said, said
    assert "2 of them with some of the words" in said, said
    assert "try other words" in "\n".join(sr.find(text, ["chairlift"])) and "try other words" not in said
    assert OLD["wrapped"] in "\n".join(sr.find(text, ["when it snows, in hours"])), "a phrase over a line break"


def commit(root, when, subject, **files):
    for name, body in files.items():
        p = root / name.replace("__", "/")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body, encoding="utf-8")
    env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
    for a in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-qm", subject]):
        subprocess.run(["git", "-C", str(root), *a], check=True, env=env, capture_output=True)


def test_since_the_last_update():
    """The file as the update read it: before its commit by the time it takes, and never as an early check left it. A depth-1 clone gets the days it needs."""
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d, "full")
        subprocess.run(["git", "init", "-qb", "main", str(root)], check=True)
        t0 = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=40)
        at = lambda h: (t0 + dt.timedelta(hours=h)).isoformat()  # noqa: E731
        commit(root, at(0), "A decision", **{"DECISIONS.md": "read"})
        commit(root, at(9), "Landed while the update was written", **{"DECISIONS.md": "written"})
        commit(root, at(10), "Update 2026-12-25 morning", **{"live/updates/a.json": "{}"})
        commit(root, at(11), "Storm maps", **{"live/updates/a.json": "{ }"})
        commit(root, at(20), "Later", **{"DECISIONS.md": "later"})
        commit(root, at(24), "Early check 2026-12-26", **{"live/updates/b.json": "{}"})
        assert sr.file_before("DECISIONS.md", root) == "read"
        shallow = pathlib.Path(d, "shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1", root.as_uri(), str(shallow)], check=True)
        assert sr.file_before("DECISIONS.md", shallow) == "read"
        bare = pathlib.Path(d, "none")
        subprocess.run(["git", "init", "-qb", "main", str(bare)], check=True)
        commit(bare, at(0), "A decision", **{"DECISIONS.md": "read"})
        assert "could not be found" in refused(sr.file_before, "DECISIONS.md", bare)


# ------------------------------------------------------------------ plumes
SITES = {"ens": ["CLN", "JHRV", "GTFM"], "rrfs": ["CLN", "JHRV"]}


def manifest(**ens):
    ens = {"latest_by_site": {"CLN": "2026122612", "JHRV": "2026122612", "GTFM": "2026122612"}, "latest_complete_run": "2026122612", "runs": {}, **ens}
    return {"last_check": "2026-12-26T23:11+00:00", "products": {"ens": ens, "rrfs": {"latest_by_site": {"CLN": "2026122618", "JHRV": "2026122618"}, "latest_complete_run": "2026122618"},
                                                                 "ens-CLN": {}}}


def test_plumes():
    said = "\n".join(sr.plumes(json.dumps(manifest()), SITES, NOW))
    assert "ens: newest complete run 2026122612 (12z 12/26)" in said and said.count("behind or missing: none") == 2 and "11 h old" in said, said
    assert "products ens-CLN" in said.splitlines()[-1]
    said = "\n".join(sr.plumes(json.dumps(manifest(latest_by_site={"CLN": "2026122612", "JHRV": "2026122600"}, latest_complete_run="2026122600")), SITES, NOW))
    assert "JHRV is behind, at 2026122600; GTFM is missing" in said and "complete run 2026122600" in said, said
    assert "newest complete run none;" in "\n".join(sr.plumes(json.dumps(manifest(latest_complete_run=None)), SITES, NOW))
    for bad in ("{", json.dumps({"products": {}, "last_check": ""}), json.dumps(manifest(latest_by_site={})), json.dumps(manifest(latest_by_site={"CLN": "yesterday"})), json.dumps(manifest(latest_by_site=None))):
        assert "not the shape" in refused(sr.plumes, bad, SITES, NOW)


# ------------------------------------------------------------------ discussions
def product(day_time, pil="AFDSLC", body=".DISCUSSION...Snow – 2–4\".\n&&"):
    return f"FXUS65 KSLC {day_time}\n{pil}\n\nArea Forecast Discussion\nNational Weather Service\n1125 AM MST Sat Dec 26 2026\n\n{body}\n"


WHOLE, SHORT = product("261825"), product("262130", body=".AVIATION...VFR.\n&&")
CFG = {"url": "https://iem", "fallback": {"AFDSLC": "https://nws", "AFDRIW": "https://nws2"}}
PATH = "nws/AFDSLC/2026-12/AFDSLC_202612261825Z.txt"
INDEX = f"issued_utc,pil,office,kind,has_long_term,bytes,path,fetched_utc\n2026-12-26T18:25Z,AFDSLC,KSLC,full,y,1,{PATH.replace('.txt', '_CCA.txt')},x\n2026-12-26T18:25Z,AFDSLC,KSLC,full,y,1,{PATH},x\n"
SAVED = {PATH: WHOLE, PATH.replace(".txt", "_CCA.txt"): product("261825", body=".DISCUSSION...Corrected.")}


def wire(*texts):
    return "".join(f"\x01\n745 \n{t}\x03\n" for t in texts).encode("utf-8")


def read(answers, *more, pils=("AFDSLC",), index=INDEX):
    return "\n".join(sr.discussions(pils, CFG, NOW, lambda u: answers.get(u.split("?")[0]), index, SAVED.__getitem__, *more))


def test_discussions():
    older = product("251200", body=".DISCUSSION...Yesterday.")
    plain = WHOLE
    said = read({"https://iem": wire(plain, older)})
    assert plain.rstrip() in said and "Yesterday" not in said and f"ref: {PATH}\n" in said and "from IEM" in said and "AFDSLC 1)" in said, said
    said = read({"https://iem": wire(SHORT, plain, older)})
    assert ".AVIATION" in said and plain.rstrip() in said and "one further back" in said and "Yesterday" not in said
    assert "ref: not on the `experts` branch yet" in said, "the newest one isn't in the index"
    refs = read({"https://iem": wire(SHORT, plain, older)}, True)
    assert ".AVIATION" not in refs and PATH in refs and "the texts" in refs.splitlines()[-1]


def test_discussions_iem_down():
    said = read({"https://nws": wire(SHORT)})
    assert "IEM IS DOWN: the NWS server" in said and ".AVIATION" in said and ".DISCUSSION" in said, "its section comes from the saved copy"
    said = read({})
    assert "THE NEWEST SAVED COPY" in said and ".DISCUSSION" in said
    assert "gave nothing" in refused(lambda: read({}, pils=("AFDRIW",)))


def test_discussions_broken():
    assert "no header" in refused(lambda: read({"https://iem": wire(product("261825", pil="AFDBOU"))}))
    assert "no discussion section" not in read({"https://iem": wire(WHOLE)})
    assert "discussion section" in refused(lambda: read({"https://iem": wire(SHORT)}))
    assert "columns" in refused(lambda: read({"https://iem": wire(WHOLE)}, index="a,b\n1,2\n"))


# ------------------------------------------------------------------ log
def update(n, more=""):
    return f"## Update Dec {n} (morning; SKIP unchanged)\nWords of {n}.\n### Short-range trial {n}\nx\n{more}\n"


LOG = "---\nsites: alta\n---\n# A storm\n\n## System call\nTen inches.\n\n" + update(21) + "## Correction (Tue Dec 22)\nIt was nine.\n\n" + update(22) + "## Ski day Tue Dec 22\nGood.\n\n" + update(23) + update(24)


def test_log():
    out = sr.log(LOG, "live/x.md")
    said, left = "\n".join(out).split("LEFT OUT: ")
    for kept in ("sites: alta", "Ten inches.", "It was nine.", "Words of 23.", "Words of 24.", "## Ski day Tue Dec 22\nGood."):
        assert kept in said, kept
    assert "Words of 21." not in said and "Words of 22." not in said
    assert left.startswith("2 earlier updates") and "## Update Dec 21" in left and "### Short-range trial 22" in left and "whole to verify it" in left, left
    assert "LEFT OUT: nothing (2 updates" in "\n".join(sr.log("# A\n\n## System call\nx\n" + update(30) + update(31), "f"))
    out = sr.log("# A\n\n## Call\nx\n" + "".join(update(n) for n in (30, 31)) + "## Afternoon update Fri Jan 1\nNew year.\n", "f")
    assert "New year." in "\n".join(out) and "1 earlier" in "\n".join(out), "January comes after December"


def test_log_broken():
    assert "order" in refused(sr.log, "# A\n\n## Call\nx\n" + update(24) + update(23), "f")
    assert "no date" in refused(sr.log, "# A\n\n## Call\nx\n## Update (morning)\ny\n", "f")
    assert "title" in refused(sr.log, "just words\n", "f")


# ------------------------------------------------------------------ windows
def resort(name):
    return f"## {name}\n\n" + "".join(f"### {w}-day windows\n**A cut changes tier.** {name}\n\n#### {w}-day, all complete seasons\n- Rare (p90) cut: {w}.0\"\n\n" for w in (3, 5, 7))


WINDOWS = "# Rarity\n\nRun date: 2026-12-21\n**Gap share above 15%**:\n- Copper Mountain, 5-day: 18.0%\n\n" + resort("Alta") + resort("Copper Mountain") + resort("Snowbird")


def test_windows():
    said = "\n".join(sr.windows(WINDOWS, ["CLN"]))
    assert "Run date" in said and "Copper Mountain, 5-day" in said and resort("Alta").strip() in said and "## Snowbird" not in said
    assert said.splitlines()[-1] == "LEFT OUT: Copper Mountain, Snowbird."
    assert "## Snowbird" in "\n".join(sr.windows(WINDOWS, ["co070", "snowbird"]))
    for broken in (WINDOWS.replace("### 5-day windows", "### Five days", 1), WINDOWS.replace("Rare (p90)", "p90", 1), WINDOWS.replace("Run date", "Ran")):
        refused(sr.windows, broken, ["CLN"])
    try:
        sr.windows(WINDOWS, ["Vail"])
    except SystemExit as e:
        assert "Vail is not" in str(e)
    else:
        raise AssertionError("an unknown resort went through")


# ------------------------------------------------------------------ cases
def region(name, n):
    return f"## {name}\n\n| Case | Type |\n|---|---|\n" + "".join(f"| {name.lower()}-{i} | AR |\n" for i in range(n)) + "\n"


CASES = "# Case index\n\nNotes.\n\n5 phase rows. Not yet indexed: 0 file(s).\n\n" + region("Colorado", 2) + region("Utah", 3)


def test_cases():
    said = "\n".join(sr.cases(CASES, ["utah"]))
    assert "Notes." in said and said.count("| utah-") == 3 and "colorado-0" not in said and "LEFT OUT: Colorado (2 rows)" in said and "closest is yours to judge" in said
    assert "LEFT OUT: nothing" in "\n".join(sr.cases(CASES, ["Colorado", "Utah"]))
    assert "add up" in refused(sr.cases, CASES.replace("| utah-1 | AR |\n", ""), ["utah"])
    assert "columns" in refused(sr.cases, CASES.replace("| utah-1 | AR |", "| utah-1 | AR | SW |"), ["utah"])
    assert "own header" in refused(sr.cases, CASES.replace("| Case |", "| Storm |"), ["utah"])


# ------------------------------------------------------------------ the command
def test_exit():
    with tempfile.TemporaryDirectory() as d:
        for body, code, words in ((LOG, 0, "LEFT OUT"), ("no title\n", 1, "READ WHOLE")):
            f = pathlib.Path(d, "a.md")
            f.write_text(body, encoding="utf-8")
            r = subprocess.run([sys.executable, str(HERE / "short_read.py"), "log", str(f)], capture_output=True, text=True, encoding="utf-8")
            assert r.returncode == code and words in r.stdout, r
        assert "no title" not in r.stdout and len(r.stdout.splitlines()) == 1


def test_steps_name_real_commands():
    """A step can't name a command that isn't there."""
    for name in ("SCAN.md", "SCAN-NOTES.md", "README.md"):
        text = (HERE / name).read_text(encoding="utf-8")
        always = text.split("\n### Always\n", 1)[-1].split("\n### ", 1)[0]       # the list that shortens the command to "…"
        for what in re.findall(r"short_read\.py ([a-z]+)", text) + re.findall(r"`… ([a-z]+)", always):
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    sr.main([what, "--help"])
                except SystemExit as e:
                    assert e.code == 0, f"{name} names {what}"


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
