"""python3 pipeline/test_read_parts.py: what each short read prints, what it says it left out, and that a file of another shape is refused. Made-up files; no network."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import socket
import tempfile
import threading
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read_parts as rp  # noqa: E402

NOW = dt.datetime(2026, 12, 26, 23, 0, tzinfo=dt.timezone.utc)


def refused(f, *a):
    try:
        f(*a)
    except rp.Whole as e:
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
        said = "\n".join(rp.decisions(text, text, root))
        assert "- New one." in said and "- Yesterday's code." in said, "both newest dates are whole"
        for why, line in OLD.items():
            assert line not in said, why
        for why, line in LONE.items():
            assert line in said, why
        assert "LEFT OUT: 7 older lines" in said and "4 whose home is a file an update reads, 2 on code" in said and "1 struck through" in said, said[-600:]
        assert "decisions --find <words>" in said.splitlines()[-1]
        # a line under an older date that the last update hadn't seen, and one changed since
        added = "- The late one is code. → `app/app.js`"
        said = "\n".join(rp.decisions(decisions_file([*OLD.values(), *LONE.values()], extra=added), decisions_file([OLD["code"]]), root))
        assert added in said and OLD["in SCAN"] in said and OLD["code"] not in said
        # every line is printed or counted, never both, never neither
        n = len(rp.entries(text))
        shown = sum(1 for _, x in rp.entries(text) if x in "\n".join(rp.decisions(text, text, root)))
        assert shown + 7 == n, (shown, n)


def test_a_replaced_line_comes_with_its_replacement():
    """The Dec 24 pair: the old line has no home and is printed; the one that replaced it has a home an update reads, and must be printed too, above it."""
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        (root / "pipeline").mkdir()
        (root / "pipeline/SCAN.md").write_text("x", encoding="utf-8")
        old = "- Stopping the brief itself is still asked, on Jan 2. → `pipeline/rules_check.py`"
        for word in ('Replaces "asked on Jan 2" in the lines below.', "(supersedes Jan 2)"):
            new = f"- The separate daily brief stops now. {word} → `pipeline/SCAN.md`"
            text = decisions_file([new, "- Plain. → `pipeline/SCAN.md`", old])
            said = "\n".join(rp.decisions(text, text, root))
            assert old in said and new in said and said.index(new) < said.index(old) and "- Plain." not in said, said
            assert "LEFT OUT: 2 older lines" in said


def test_decisions_broken():
    good = decisions_file(list(OLD.values()))
    assert "neither" in refused(rp.entries, good.replace("- One-day", "One-day"))
    assert "not a date" in refused(rp.entries, good.replace("## 2026-12-20", "## December 20"))
    assert "not a date" in refused(rp.entries, good.replace("## 2026-12-20", "## 2026-12-27"))
    assert "two dates" in refused(rp.entries, "# Decisions log\n\n## 2026-12-26\n- One.\n")


def test_find():
    text = decisions_file([*OLD.values(), *LONE.values()])
    said = "\n".join(rp.find(text, ["brief", "HOURS"]))
    assert OLD["wrapped"] in said and "## 2026-12-20" in said and OLD["in SCAN"] not in said and "1 of 15 lines" in said, said
    assert "2 of them with some of the words" in said, said
    assert "try other words" in "\n".join(rp.find(text, ["chairlift"])) and "try other words" not in said
    assert OLD["wrapped"] in "\n".join(rp.find(text, ["when it snows, in hours"])), "a phrase over a line break"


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
        commit(root, at(25), "Update 2026-12-26 short, 12:20", **{"live/updates/c.json": "{}"})
        assert rp.file_before("DECISIONS.md", root) == "read"
        shallow = pathlib.Path(d, "shallow")
        subprocess.run(["git", "clone", "-q", "--depth", "1", root.as_uri(), str(shallow)], check=True)
        assert rp.file_before("DECISIONS.md", shallow) == "read"
        # a pull request's commit from before the update read the file, merged after it did: not read yet
        side = pathlib.Path(d, "side")
        subprocess.run(["git", "init", "-qb", "main", str(side)], check=True)
        commit(side, at(0), "A decision", **{"DECISIONS.md": "read"})
        subprocess.run(["git", "-C", str(side), "checkout", "-qb", "pr"], check=True)
        commit(side, at(5), "On the branch", **{"DECISIONS.md": "read, and the branch's line"})
        subprocess.run(["git", "-C", str(side), "checkout", "-q", "main"], check=True)
        commit(side, at(1), "Else", other="x")
        env = {**os.environ, "GIT_AUTHOR_DATE": at(9.5), "GIT_COMMITTER_DATE": at(9.5)}
        subprocess.run(["git", "-C", str(side), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "merge", "-q", "--no-ff", "-m", "Merge", "pr"],
                       check=True, env=env, capture_output=True)
        commit(side, at(10), "Update 2026-12-25 morning", **{"live/updates/a.json": "{}"})
        assert rp.file_before("DECISIONS.md", side) == "read"
        bare = pathlib.Path(d, "none")
        subprocess.run(["git", "init", "-qb", "main", str(bare)], check=True)
        commit(bare, at(0), "A decision", **{"DECISIONS.md": "read"})
        assert "could not be found" in refused(rp.file_before, "DECISIONS.md", bare)


# ------------------------------------------------------------------ plumes
SITES = {"ens": ["CLN", "JHRV", "GTFM"], "rrfs": ["CLN", "JHRV"]}


def manifest(**ens):
    ens = {"latest_by_site": {"CLN": "2026122612", "JHRV": "2026122612", "GTFM": "2026122612"}, "latest_complete_run": "2026122612", "runs": {}, **ens}
    return {"last_check": "2026-12-26T23:11+00:00", "products": {"ens": ens, "rrfs": {"latest_by_site": {"CLN": "2026122618", "JHRV": "2026122618"}, "latest_complete_run": "2026122618"},
                                                                 "ens-CLN": {}}}


def test_plumes():
    said = "\n".join(rp.plumes(json.dumps(manifest()), SITES, NOW))
    assert "ens: newest complete run 2026122612 (12z 12/26)" in said and said.count("behind or missing: none") == 2 and "11 h old" in said, said
    assert "products ens-CLN" in said.splitlines()[-1]
    said = "\n".join(rp.plumes(json.dumps(manifest(latest_by_site={"CLN": "2026122612", "JHRV": "2026122600"}, latest_complete_run="2026122600")), SITES, NOW))
    assert "JHRV is behind, at 2026122600; GTFM is missing" in said and "complete run 2026122600" in said, said
    assert "newest complete run none;" in "\n".join(rp.plumes(json.dumps(manifest(latest_complete_run=None)), SITES, NOW))
    # fetch_plumes.py writes null for a site with no run saved
    said = "\n".join(rp.plumes(json.dumps(manifest(latest_by_site={"CLN": "2026122612", "JHRV": None, "GTFM": "2026122612"})), SITES, NOW))
    assert "behind or missing: JHRV is missing\n" in said and "JHRV None" not in said and "newest at any site 2026122612" in said, said
    said = "\n".join(rp.plumes(json.dumps(manifest(latest_by_site={"CLN": None, "JHRV": None}, latest_complete_run=None)), SITES, NOW))
    assert "ens: NO RUN AT ANY SITE (CLN, GTFM, JHRV)" in said and "rrfs: newest complete run 2026122618" in said, said
    for bad in ("{", json.dumps({"products": {}, "last_check": ""}), json.dumps(manifest(latest_by_site={})), json.dumps(manifest(latest_by_site={"CLN": "yesterday"})), json.dumps(manifest(latest_by_site=None))):
        assert "not the shape" in refused(rp.plumes, bad, SITES, NOW)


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


def ask(answers, *more, pils=("AFDSLC",), index=INDEX):
    """answers: by office where it matters ("https://iem AFDSLC"), else by server."""
    def get(urls):
        found = {u: answers.get(re.sub(r"\?pil=(\w+).*", r" \1", u), answers.get(u.split("?")[0])) for u in urls}
        return {u: x for u, x in found.items() if x}
    out, code = rp.discussions(pils, CFG, NOW, get, index, SAVED.__getitem__, *more)
    return "\n".join(out), code


def read(*a, **k):
    said, code = ask(*a, **k)
    assert code == 0, said
    return said


def fails(*a, **k):
    said, code = ask(*a, **k)
    assert code == 1 and "FAILED: AFD" in said and "What to do: once more, python3 pipeline/read_parts.py discussions AFD" in said, said
    return said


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
    assert "gave nothing" in fails({}, pils=("AFDRIW",))


def test_discussions_broken():
    assert "no header" in fails({"https://iem": wire(product("261825", pil="AFDBOU"))})
    assert "no discussion section" not in read({"https://iem": wire(WHOLE)})
    assert "discussion section" in fails({"https://iem": wire(SHORT)})
    for index in ("a,b\n1,2\n", None):                       # the `experts` branch unreadable: the texts still print
        said, code = ask({"https://iem": wire(WHOLE)}, index=index)
        assert code == 1 and WHOLE.rstrip() in said and "NO REFS" in said and "ref: not known" in said, said


def test_all_offices_failing():
    """With the branch unreadable too, nothing was printed, so nothing is called good."""
    said, code = ask({}, pils=("AFDSLC", "AFDRIW"), index=None)
    assert code == 1 and said.startswith("FAILED: AFDSLC AFDRIW.") and "NO REFS" in said and "texts above" not in said, said
    said, code = ask({"https://iem AFDSLC": wire(WHOLE)}, pils=("AFDSLC", "AFDRIW"), index=None)
    assert code == 1 and "The texts above are good" in said, said


def test_one_office_failing():
    """The others are printed; the failed one is named first and last, with what to do."""
    riw = product("261900", pil="AFDRIW")
    for bad in ({}, {"https://iem AFDSLC": wire(SHORT)}, {"https://iem AFDSLC": wire(product("261825", pil="AFDBOU"))}):
        said = fails({"https://iem AFDRIW": wire(riw), **bad}, pils=("AFDSLC", "AFDRIW"), index=INDEX.replace("AFDSLC,", "AFDXXX,"))
        rows = said.splitlines()
        assert rows[0].startswith("FAILED: AFDSLC. The other 1 of 2") and riw.rstrip() in said and "discussions AFDSLC. Still" in rows[-1] and "pil=AFDSLC" in rows[-1], said
        assert "pil=AFDRIW" not in said and ".AVIATION" not in said


def test_nothing_waits_past_the_limit():
    """Servers that take the call and never answer, or drip: every one is given up on together. And the steps' limits fit in a two-minute shell call."""
    assert rp.LIMITS["git"] + 2 * rp.LIMITS["web"] <= 100
    s = socket.create_server(("127.0.0.1", 0))
    held, was = [], dict(rp.LIMITS)

    def serve():
        for n in range(4):
            c, _ = s.accept()
            held.append(c)
            c.recv(1000)
            if n % 2:
                try:
                    c.sendall(b"HTTP/1.0 200 OK\r\nContent-Length: 1000\r\n\r\n")
                    for _ in range(40):
                        c.sendall(b"x")
                        time.sleep(0.1)
                except OSError:
                    pass
    threading.Thread(target=serve, daemon=True).start()
    proxy = {k: os.environ.pop(k) for k in list(os.environ) if k.lower() in ("http_proxy", "all_proxy")}
    try:
        rp.LIMITS["web"] = 1
        t = time.monotonic()
        assert rp.web([f"http://127.0.0.1:{s.getsockname()[1]}/{n}" for n in range(4)]) == {}
        assert time.monotonic() - t < 2.5
    finally:
        rp.LIMITS.update(was)
        os.environ.update(proxy)
        s.close()


# ------------------------------------------------------------------ log
def update(n, more=""):
    return f"## Update Dec {n} (morning; SKIP unchanged)\nWords of {n}.\n### Short-range trial {n}\nx\n{more}\n"


LOG = "---\nsites: alta\n---\n# A storm\n\n## System call\nTen inches.\n\n" + update(21) + "## Correction (Tue Dec 22)\nIt was nine.\n\n" + update(22) + "## Ski day Tue Dec 22\nGood.\n\n" + update(23) + update(24)


def test_log():
    out = rp.log(LOG, "live/x.md")
    said, left = "\n".join(out).split("LEFT OUT: ")
    for kept in ("sites: alta", "Ten inches.", "It was nine.", "Words of 23.", "Words of 24.", "## Ski day Tue Dec 22\nGood."):
        assert kept in said, kept
    assert "Words of 21." not in said and "Words of 22." not in said
    assert left.startswith("2 earlier updates") and "## Update Dec 21" in left and "### Short-range trial 22" in left and "whole to verify it" in left, left
    assert "LEFT OUT: nothing (2 updates" in "\n".join(rp.log("# A\n\n## System call\nx\n" + update(30) + update(31), "f"))
    out = rp.log("# A\n\n## Call\nx\n" + "".join(update(n) for n in (30, 31)) + "## Afternoon update Fri Jan 1\nNew year.\n", "f")
    assert "New year." in "\n".join(out) and "1 earlier" in "\n".join(out), "January comes after December"


def test_log_says_when_the_call_changed():
    """The Jackson Christmas log: WATCH in the title, SKIP since an update that is left out."""
    title, first = "# A storm (Tier 2 WATCH, low)\n\n", "## System call\nx\n\n"
    up = lambda n, words: f"## Update Dec {n} ({words})\nWords of {n}.\n\n"  # noqa: E731
    said = "\n".join(rp.log(title + first + up(21, "morning") + up(22, "morning): decision day") + up(23, "SKIP unchanged") + up(24, "SKIP unchanged") + up(25, "call unchanged"), "f"))
    rows = said.splitlines()
    assert rows[0].startswith("THE CALL CHANGED") and "WATCH, low" in rows[1] and "Dec 23 (SKIP unchanged)" in rows[2], said
    assert "Dec 21" in rows[4] and "Dec 22" in rows[5] and "left out below" in rows[5] and "newest heading that names it: ## Update Dec 24" in rows[6], said
    assert "Words of 22." not in said and rows[7] == "", said
    # named where it happened, once
    said = "\n".join(rp.log(title + first + up(21, "WATCH to SKIP") + "".join(up(n, "SKIP unchanged") for n in (22, 23, 24)), "f"))
    assert said.startswith("THE CALL CHANGED") and said.count("  by: ") == 1 and "by: ## Update Dec 21 (WATCH to SKIP)" in said, said
    # back to where it began is still two changes
    said = "\n".join(rp.log(title + first + up(21, "now SKIP") + up(22, "WATCH again") + up(23, "WATCH unchanged"), "f"))
    assert said.count("  by: ") == 2, said
    # and so can a short update (SCAN-SHORT.md)
    assert "by: ## Short update Dec 22 (16:40; WATCH to SKIP)" in "\n".join(rp.log(title + first + up(21, "WATCH unchanged") + "## Short update Dec 22 (16:40; WATCH to SKIP)\nx\n", "f"))
    # a correction can change it too
    assert "by: ## Correction (Dec 22): SKIP" in "\n".join(rp.log(title + first + up(21, "WATCH unchanged") + "## Correction (Dec 22): SKIP\nx\n", "f"))
    said = "\n".join(rp.log(title + first + "".join(up(n, "WATCH low unchanged") for n in (21, 22, 23)), "f"))
    assert said.startswith("The call has not changed") and "Words of 21." not in said, said


def test_log_no_go_is_no_change():
    up = lambda n, words: f"## Update Dec {n} ({words})\nWords of {n}.\n\n"  # noqa: E731
    says = lambda title, *words: "\n".join(rp.log(f"# A storm ({title})\n\n## System call\nx\n\n" + "".join(up(21 + i, w) for i, w in enumerate(words)), "f"))  # noqa: E731
    assert says("WATCH", "WATCH unchanged; no GO", "WATCH unchanged").startswith("The call has not changed")
    # and a real change still shows
    for title, *words in (("GO", "WATCH unchanged; no GO"), ("WATCH", "WATCH to SKIP; no GO"), ("GO", "WATCH; no GO"), ("WATCH", "no GO"),
                          ("WATCH", "WATCH unchanged; no GO", "GO"), ("WATCH", "WATCH to GO, dates unchanged"), ("SKIP", "WATCH unchanged; no GO")):
        assert says(title, *words).startswith("THE CALL CHANGED"), (title, words)


def test_log_never_hides_the_current_call():
    """An update that may hold the call, with no heading from its own on naming one, is printed however old."""
    title, first = "# A storm (WATCH)\n\n", "## System call\nx\n\n"
    up = lambda n, words: f"## Update Dec {n} ({words})\nWords of {n}.\n\n"  # noqa: E731
    said = "\n".join(rp.log(title + first + up(21, "call unchanged") + up(22, "decision day") + up(23, "call unchanged") + up(24, "call unchanged") + up(25, "call unchanged"), "f"))
    assert "Words of 22." in said and "Words of 21." not in said and "Words of 23." not in said and said.startswith("No update's heading names the call"), said
    said = "\n".join(rp.log(title + first + up(20, "WATCH unchanged") + up(21, "noon") + "".join(up(n, "call unchanged") for n in (22, 23, 24)), "f"))
    assert "Words of 21." in said and "Words of 20." not in said and "AFTER THAT, naming no call, so read each below: ## Update Dec 21 (noon)" in said, said


def test_log_broken():
    assert "order" in refused(rp.log, "# A\n\n## Call\nx\n" + update(24) + update(23), "f")
    assert "no date" in refused(rp.log, "# A\n\n## Call\nx\n## Update (morning)\ny\n", "f")
    assert "title" in refused(rp.log, "just words\n", "f")


# ------------------------------------------------------------------ windows
def resort(name):
    return f"## {name}\n\n" + "".join(f"### {w}-day windows\n**A cut changes tier.** {name}\n\n#### {w}-day, all complete seasons\n- Rare (p90) cut: {w}.0\"\n\n" for w in (3, 5, 7))


WINDOWS = "# Rarity\n\nRun date: 2026-12-21\n**Gap share above 15%**:\n- Copper Mountain, 5-day: 18.0%\n\n" + resort("Alta") + resort("Copper Mountain") + resort("Snowbird")


def test_windows():
    out, code = rp.windows(WINDOWS, ["CLN"])
    said = "\n".join(out)
    assert code == 0 and "NO WINDOWS" not in said
    assert "Run date" in said and "Copper Mountain, 5-day" in said and resort("Alta").strip() in said and "## Snowbird" not in said
    assert said.splitlines()[-1] == "LEFT OUT: Copper Mountain, Snowbird."
    assert "## Snowbird" in "\n".join(rp.windows(WINDOWS, ["co070", "snowbird"])[0])
    for broken in (WINDOWS.replace("### 5-day windows", "### Five days", 1), WINDOWS.replace("Rare (p90)", "p90", 1), WINDOWS.replace("Run date", "Ran")):
        refused(rp.windows, broken, ["CLN"])
    out, code = rp.windows(WINDOWS, ["KSBS", "CLN"])                # a plume site, not a resort's code there
    said = "\n".join(out)
    assert code == 1 and said.startswith("NO WINDOWS FOR KSBS:") and "CLN (Alta)" in out[0] and "By name: Snowbird." in out[0] and "### 5-day windows" in said, said


# ------------------------------------------------------------------ lifts
def feed(mph, run="2026-12-26T18:00Z", start="2026-12-26T19:00", hours=48):
    t = dt.datetime.fromisoformat(start)
    return json.dumps({"run": run, "maps": {"snowbird": {"hours": [{"t": f"{t + dt.timedelta(hours=i):%Y-%m-%dT%H:%MZ}", "mph": mph(t + dt.timedelta(hours=i))} for i in range(hours)]}}}).encode()


def test_lifts():
    """Sunday 9 am to 1 pm Mountain is 16z to 20z on the 27th; 20 mph is under the line and 21 over it, and an hour outside the morning doesn't count."""
    out, code = rp.lifts(feed(lambda t: 21 if (t.day, t.hour) == (27, 20) else 60 if (t.day, t.hour) in ((27, 15), (27, 21)) else 20), NOW)
    assert code == 0 and out[0].startswith("HRRR 18z 12/26") and out[1].startswith("Sun 12/27") and "OVER" in out[1] and "21 mph" in out[1], out
    assert len(out) == 3, f"Saturday's morning is past and Monday's isn't whole: {out}"
    out, _ = rp.lifts(feed(lambda t: 20), NOW)
    assert "UNDER" in out[1], out
    out, _ = rp.lifts(feed(lambda t: 40, hours=25), NOW)
    assert "No whole morning" in out[1], "four of the five hours are not a morning"


def test_lifts_without_wind():
    assert rp.lifts(None, NOW)[1] == 1 and "NO WIND" in rp.lifts(None, NOW)[0][0]
    out, code = rp.lifts(feed(lambda t: 40, run="2026-12-26T06:00Z"), NOW)
    assert code == 1 and "over 14 hours old" in out[0] and len(out) == 1, out
    for bad in (b"<html>", b"{}", b"[]", b'{"run": "2026-12-26T18:00Z", "maps": {}}', b'{"run": "2026-12-26T18:00Z", "maps": {"snowbird": {"hours": [{"t": "2026-12-27T17:00Z", "mph": null}]}}}'):
        assert "no hourly wind" in refused(rp.lifts, bad, NOW), bad


def test_lifts_go_by_the_look_back():
    """The line in the updates is the one the look back was graded with, and the page's."""
    back = (HERE.parent / "research" / "lift_holds.py").read_text(encoding="utf-8")
    page = (HERE / "ski_day.py").read_text(encoding="utf-8")
    assert f"HOURS, FACTOR, GUST, LINE, SNOW = range({rp.MORNING.start}, {rp.MORNING.stop}), 1.06, {rp.GUST}, {rp.LINE}, 6\n" in back
    assert f"GUST, POSSIBLE, LIKELY, UPPER, SLIDES = {rp.GUST}, {rp.LINE}," in page
    assert '"at": (40.5274, -111.6798), "by": 1.06,' in (HERE / "app_wind.py").read_text(encoding="utf-8")


# ------------------------------------------------------------------ the command
def test_exit():
    with tempfile.TemporaryDirectory() as d:
        for body, code, words in ((LOG, 0, "LEFT OUT"), ("no title\n", 1, "READ WHOLE")):
            f = pathlib.Path(d, "a.md")
            f.write_text(body, encoding="utf-8")
            r = subprocess.run([sys.executable, str(HERE / "read_parts.py"), "log", str(f)], capture_output=True, text=True, encoding="utf-8")
            assert r.returncode == code and words in r.stdout, r
        assert "no title" not in r.stdout and len(r.stdout.splitlines()) == 1


def test_prints_utf8():
    """Git Bash on Windows gives Python a cp1252 pipe, which has no arrow."""
    with tempfile.TemporaryDirectory() as d:
        f = pathlib.Path(d, "a.md")
        f.write_bytes(LOG.replace("Ten inches.", "WATCH → SKIP ≥ 10").replace("\n", "\r\n").encode("utf-8"))
        r = subprocess.run([sys.executable, str(HERE / "read_parts.py"), "log", str(f)], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"})
        assert r.returncode == 0 and "WATCH → SKIP ≥ 10" in r.stdout.decode("utf-8"), r


def test_steps_name_real_commands():
    """A step can't name a command that isn't there."""
    for name in ("SCAN.md", "SCAN-NOTES.md", "README.md"):
        text = (HERE / name).read_text(encoding="utf-8")
        always = text.split("\n### Always\n", 1)[-1].split("\n### ", 1)[0]       # the list that shortens the command to "…"
        for what in re.findall(r"read_parts\.py ([a-z]+)", text) + re.findall(r"`… ([a-z]+)", always):
            with contextlib.redirect_stdout(io.StringIO()):
                try:
                    rp.main([what, "--help"])
                except SystemExit as e:
                    assert e.code == 0, f"{name} names {what}"


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
