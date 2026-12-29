#!/usr/bin/env python3
"""What a main update reads from this repo, its branches and its scripts, made ready by one command and written to a few text files (pipeline/SCAN.md, "Few messages, each a full one"). Dec 27 2026.

  python3 pipeline/read_kit.py start afternoon|morning|overnight     first thing: pulls, then writes what the update reads before it looks at a run
  python3 pipeline/read_kit.py runs afternoon|morning|overnight      once the runs are in: fetches the generated branches, writes their pages and the number scripts' output
  --small   files of 28 KB, for a shell's `cat`, when the Read tool can't open them

Why: the updates were told to send several reads in one message and went on sending one each (70 messages on Dec 27 2026), and they skipped or cut files on the list.

WHAT IT WRITES. Outside the repo, in <temp folder>/storm-chaser-kit/<update>-<stage>/, emptied first: 1.txt, 2.txt, ... Each opens with "file 2 of 6" and closes with "END of file 2 of 6",
so a cut read shows, and is small enough for the Read tool to give it whole (CAP). A source is copied word for word and a line is never split; one that runs past a file's end goes on in the
next. It works nothing out itself: every page and number is the branch's own, or the output of the script SCAN.md names, run as SCAN.md runs it.
In the repo it writes only what those scripts write: rows by `three_way.py --write` and live/owed.json by `owed.py` (neither in an afternoon update started after 9 pm).
SHORT RANGE. Every piece that prints a number from HRRR, the RRFS or the CAIC WRF (SCAN.md, "Short-range guidance trial"): the hours, `three_way.py`, `center_read.py`, `rest_of_storm.py` (the three-way average),
the lifts (HRRR's wind) and the RRFS plumes, with the app's own word for tomorrow and the rows of ours that changed since `start` (OUR_ROWS), goes in files of its own, short-range-1.txt, ..., the plumes beside them as pictures. They are opened at every update (GATE): with
a candidate for the trial once the provisional call is written down, with none together with the rest.
WHAT FAILED OR IS STALE is named on the screen, and in the file where it would have stood; the rest goes on. Every step that uses the network has a time limit, and all together TOTAL seconds. Steps that
fetch run one after another, because git locks them out of each other; only fam_total.py, which clones to folders of its own, runs four at a time.
WHAT IS DUE, by SCAN.md's own conditions: `watch` = a region has a GO or WATCH ahead (app_data.decisions()); `open` = that, or a Tier 1 or 2 bullet under its Ahead that isn't a SKIP or ruled out.
The two pages of "The setup" come every time: whether it covers a storm can hang on today's draft, which no row has yet.
A LOOK BACK (live/lookbacks.csv; a storm, or a trip that had a second opinion) is in `start`, because its first half is settled before any resort report is opened: what lookbacks.py prints and, for a storm due, the setup's two pages made again
from the runs we had when its last `before` row was written (the season archive, runs-<season>; the pages' own scripts). Report rows from that storm's last morning on, if any are logged already, are left out of `start` and come with `runs`.
No section of our words dated today (the overnight update was missed): a morning or afternoon gets the overnight's whole list.
Needs only Python, git and what the scripts themselves need. Git Bash on Windows too: UTF-8 everywhere, no shell.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import difflib
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import read_parts as rp  # noqa: E402

ROOT = HERE.parent
MT = ZoneInfo("America/Denver")
UPDATES = ("overnight", "morning", "afternoon")
CAP = 15500        # weight() a file: the Read tool gave pages of 17,900 and 18,700 before it cut (Dec 27 2026; its limit is 25,000 tokens)
SMALL = 28000      # bytes a file, with --small
TOTAL = 500        # seconds for a whole stage: the Bash tool stops a command at 600
PAGES = ("flow", "plumes", "obs", "site", "experts")
STALE_H = {"climo": 8 * 24}      # else 18 h (SCAN.md, "Stale or missing branches")
CSVS = ("forecasts", "experts", "decisions", "reported", "reported_check", "timing", "setup_reads", "lookbacks")
MODELS = {"IFS": "ecmwf_ifs025_ensemble", "AIFS": "ecmwf_aifs025_ensemble", "GEFS": "ncep_gefs05", "AIGEFS": "ncep_aigefs025", "WN2": "google_weathernext2_ensemble"}   # as issue_record.py names them
PATTERN = ("QPFHSD", "PMDEPD", "PMDMRD")
LOOK = "look backs, open and due (lookbacks.py)"
OUR_ROWS = ("the columns you will write, and each file's last 3 rows", "live/decisions.csv, every row")       # their rows quote HRRR, the RRFS, the CAIC WRF or the three-way average
EAST = "**Colorado's east wind**"
RULED = ("setup_reads", "lookbacks")      # their rules are their header (SCAN.md, "The setup")
HAD_H = 7          # hours from a run's start until a main update can have used it: the afternoon writes about 9 hours after its 12z runs, the overnight 12 after its 00z
HELD = "rows of live/reported.csv and live/reported_check.csv that `start` held back for the look back"
GATE = "with a candidate for the short-range trial, once the provisional call is written down; with none, together with the rest"


# ------------------------------------------------------------------ running things
def stop(p):
    """End a command and what it started, gently first, so git takes its lock files with it."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(p.pid, sig)
                p.wait(5)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                pass
    p.wait()


def run(cmd, limit, root=None):
    """(exit code, output and errors as one text); code None: stopped at the limit, or it could not start. Output goes to a file, not a pipe: a stopped git's helper would hold a pipe open."""
    if limit <= 0:
        return None, "not run: this command's time was up"
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8", "GIT_TERMINAL_PROMPT": "0"}
    with tempfile.TemporaryFile() as out:
        try:
            p = subprocess.Popen([str(c) for c in cmd], cwd=root or ROOT, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
            try:
                code = p.wait(limit)
            except subprocess.TimeoutExpired:
                stop(p)
                code = None
        except OSError as e:
            return None, f"could not start: {e}"
        out.seek(0)
        text = out.read().decode("utf-8", "replace").replace("\r\n", "\n")
    return code, text + ("" if code is not None else f"\nstopped after {limit:.0f} seconds")


class Kit:
    """The pieces of one stage, in order."""

    def __init__(self, root=ROOT, total=TOTAL):
        self.root, self.end = pathlib.Path(root), time.monotonic() + total
        self.pieces, self.bad, self.undue = [], [], []       # (name, text, short range?); what to name in Data gaps; what isn't due

    def left(self, limit):
        return min(limit, self.end - time.monotonic())

    def add(self, name, text, short=False):
        self.pieces.append((name, text.strip("\n"), short))

    def fail(self, name, why, text="", short=False):
        """why goes on the screen, so nothing a short-range page says may be in it."""
        self.bad.append(f"{name}: {why}")
        self.add(name, f"!! {name}: {why}\n{text}", short)

    def step(self, name, make, short=False):
        """make(): the text. Whatever goes wrong in it is this piece's alone."""
        try:
            self.add(name, make(), short)
        except Exception as e:  # noqa: BLE001  one source must never cost the others
            self.fail(name, "FAILED" + ("" if short else f" ({type(e).__name__}: {str(e)[:200]})"), str(e), short)

    def ask(self, what, make, instead, so):
        """make(): something the kit itself goes by. It fails: `instead`, and what follows from that is named."""
        try:
            return make()
        except Exception as e:  # noqa: BLE001
            self.bad.append(f"{what}: FAILED ({type(e).__name__}: {str(e)[:200]}); {so}")
            return instead

    def script(self, name, *args, limit=90, short=False, whole=None):
        """The output of one of our scripts. whole(): the file itself, for when the script can't read its shape."""
        code, text = run([sys.executable, self.root / "pipeline" / args[0], *args[1:]], self.left(limit), self.root)
        self.output(name, code, text, short, whole)

    def output(self, name, code, text, short=False, whole=None):
        if code == 0:
            return self.add(name, text, short)
        if whole and "READ WHOLE" in text:
            try:
                text += "\n" + whole()
            except Exception as e:  # noqa: BLE001
                text += f"\nand the file itself could not be read: {e}"
        why = "NOT READ, it took too long or could not start" if code is None else f"it ended with exit {code}: do what its own lines say"
        self.fail(name, why, text, short)

    def page(self, branch, path, cut=None, short=False):
        def make():
            text = show(self.root, branch, path).decode("utf-8", "replace")
            return cut(text) if cut else text
        self.step(f"`{branch}` {path}", make, short)

    def not_due(self, name, why):
        self.undue.append(f"{name} ({why})")


def show(root, branch, path):
    r = subprocess.run(["git", "-C", str(root), "show", f"refs/remotes/origin/{branch}:{path}"], capture_output=True)
    if r.returncode:
        raise ValueError(f"not on the branch `{branch}` as it was fetched")
    return r.stdout


# ------------------------------------------------------------------ files
def weight(line):
    """A line's size as the Read tool counts it, near enough: tables of numbers weigh twice what words do."""
    letters = sum(map(str.isalpha, line))
    return letters / 4 + sum(1 for c in line if not c.isalpha() and not c.isspace()) + 2


def split(pieces, cap, size):
    """[[line, ...], ...]: the pieces in order, each under its name, in files of at most `cap`. No line is split."""
    files, here, room = [], [], cap
    for name, text in pieces:
        head = f"=============== {name} ==============="
        rows = text.split("\n")
        if here and size(head) + sum(map(size, rows[:3])) > room:
            files, here, room = [*files, here], [], cap
        here, room = [*here, "", head], room - size(head) - 2
        for row in rows:
            if size(row) > room and here[-1] != head:
                files, here = [*files, here], [f"=============== {name}, continued ==============="]
                room = cap - size(here[0])
            here.append(row)
            room -= size(row)
    return [*files, here] if here else files


def write(folder, pieces, small, stem="", note=""):
    """[(path, bytes)]"""
    parts = split(pieces, SMALL - 300 if small else CAP, (lambda x: len(x.encode()) + 1) if small else weight)
    out = []
    for n, rows in enumerate(parts, 1):
        name = f"{stem or ''}file {n} of {len(parts)}"
        p = folder / f"{stem.strip().replace(' ', '-') + '-' if stem else ''}{n}.txt"
        p.write_text("\n".join([name + note, *rows, "", f"END of {name}"]) + "\n", encoding="utf-8", newline="\n")
        out.append((p, p.stat().st_size))
    return out


def home(update, stage):
    return pathlib.Path(tempfile.gettempdir()) / "storm-chaser-kit" / f"{update}-{stage}"


def fresh(folder):
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True, exist_ok=True)
    return folder


# ------------------------------------------------------------------ what our own files say
def read(root, path):
    return (root / path).read_text(encoding="utf-8")


def between(text, first, last):
    """From the line that starts with `first` up to the next that starts with `last`."""
    m = re.search(rf"(?ms)^{re.escape(first)}.*?(?=^{re.escape(last)}|\Z)", text)
    if not m:
        raise ValueError(f'no line starts with "{first}"')
    return m[0]


def dates(root):
    """[(file, the dates its headings carry, each once)]"""
    return [(f, list(dict.fromkeys(re.findall(r"(?m)^## [^\n(]+\((\d{4}-\d\d-\d\d[^)\n]*)\)", read(root, f))))) for f in ("live/states.md", "live/overview.md")]


def missed(root, today):
    """No main update has written today: no section of either file has today's date, but for a short update's, which carries a clock time."""
    return not any(d.startswith(f"{today}") and not re.search(r"\d:\d\d [ap]m", d) for _, ds in dates(root) for d in ds)


def open_logs(root):
    """The live/ logs still to be verified, as brief_check.py finds them."""
    return [p for p in sorted((root / "live").glob("*.md")) if not p.name.startswith("_") and re.search(r"(?m)^verified: *no\b", p.read_text(encoding="utf-8"))]


def told_dates(head, today):
    """(first, last) of a bullet's bold head, "Thu 12/31 – Sun 1/3 · Alta"; no date that can be read: open now."""
    days = []
    for m, d in re.findall(r"\b(\d{1,2})/(\d{1,2})\b", head):
        try:
            days.append(min((dt.date(today.year + n, int(m), int(d)) for n in (-1, 0, 1)), key=lambda x: abs(x - today)))
        except ValueError:
            pass
    return (f"{min(days)}", f"{max(days)}") if days else (f"{today}", f"{today}")


def ahead(root, today):
    """({region: its GO and WATCH calls ahead}, {region with an open Tier 1 or 2 window: [(first, last ski day), ...]}); header, WHAT IS DUE."""
    import app_data as ad
    calls = {k: [c for c in v if c["call"] in ("GO", "WATCH")] for k, v in ad.decisions(root, today).items()}
    calls = {k: v for k, v in calls.items() if v}
    states = re.split(r"(?m)^(?=## )", read(root, "live/states.md"))
    open_ = {k: [(c["from"], c["to"]) for c in v] for k, v in calls.items()}
    for part in states:
        for k in ("colorado", "utah", "wyoming"):
            for bullet in re.findall(r"(?m)^- \*\*[^\n]*", part) if part.lower().startswith(f"## {k} ") else []:
                if re.search(r"\(Tier [12]\b", bullet) and not re.search(r"\bSKIP\b|ruled out", bullet, re.I):
                    open_.setdefault(k, []).append(told_dates(bullet[4:].split("**")[0], today))
    return calls, open_


def windows(root, today):
    """[(site, first, last, the storm's own first report morning)] of our standing numbers' report mornings still to come."""
    import app_data as ad
    out, day1 = [], f"{today + dt.timedelta(1)}"
    for site, cards in ad.our_calls(root, today)[1].items():
        for c in cards:
            w = c.get("rest") or c
            if w["last"] >= day1:
                out.append((site, max(w["first"], day1), w["last"], c["first"]))
    return list(dict.fromkeys(out))


def newer(line, runs):
    """Is any of runs ({name in the line: YYYYMMDDHH}) newer than the "Inputs as issued:" line has it? A run the line doesn't name counts as newer."""
    season = lambda m, d, h: (int(m) + (12 if int(m) < 7 else 0), int(d), int(h))  # noqa: E731
    for name, r in runs.items():
        had = re.search(rf"\b{name} (\d+)/(\d+) (\d+)z", line)
        if r and (not had or season(r[4:6], r[6:8], r[8:10]) > season(*had.groups())):
            return True
    return False


def look_backs(root, today):
    """The last `before` row of each storm due a look back."""
    import lookbacks as lb
    return lb.due(lb.read(root / "live/lookbacks.csv"), f"{today}")


def held_reports(root, due):
    """{file: its report rows from the first morning on of a storm due a look back}: what fell, not to be seen before its first half is settled."""
    first, out = min((b["snow_from"] for b in due), default=None), {}
    for f, col in (("reported", 0), ("reported_check", 1)) if first else ():
        out[f] = [x for x in read(root, f"live/{f}.csv").splitlines() if re.match(r"\d{4}-", x) and (x.split(",") + [""])[col] >= first]
    return {f: rows for f, rows in out.items() if rows}


# ------------------------------------------------------------------ stage 1
def our_side(kit, update, today):
    """What an update reads of the repo itself, in SCAN.md's order."""
    root = kit.root
    kit.step("pipeline/SCAN.md, whole", lambda: read(root, "pipeline/SCAN.md"))
    for p in ("decide", "patterns", "method", "chase-rules", "model-trust"):
        kit.step(f"playbook/{p}.md", lambda p=p: read(root, f"playbook/{p}.md"))
    sites = sorted((root / "playbook" / "sites").glob("*.md"))
    for p in sites:
        kit.step(f"playbook/sites/{p.name}", lambda p=p: p.read_text(encoding="utf-8"))
    if not sites:
        kit.fail("playbook/sites/", "no file there")
    kit.step("ROADMAP.md, sections 1 to 3", lambda: between(read(root, "ROADMAP.md"), "## 1.", "## 4."))
    kit.script("DECISIONS.md (read_parts.py decisions)", "read_parts.py", "decisions", whole=lambda: read(root, "DECISIONS.md"))
    kit.step("live/states.md", lambda: read(root, "live/states.md"))
    kit.step("live/overview.md", lambda: read(root, "live/overview.md"))
    try:
        logs = open_logs(root)
    except (OSError, ValueError) as e:
        logs = kit.fail("the open calls' logs", f"FAILED ({e})") or []
    for p in logs:
        kit.script(f"live/{p.name} (read_parts.py log)", "read_parts.py", "log", f"live/{p.name}", whole=lambda p=p: p.read_text(encoding="utf-8"))
    kit.step("the season note, live/season-*.md", lambda: max((root / "live").glob("season-*.md")).read_text(encoding="utf-8"))
    kit.step('TODO.md, "Dated"', lambda: between(read(root, "TODO.md"), "## Dated", "## "))
    due = kit.ask("which look backs are due", lambda: look_backs(root, today), [], "run python3 pipeline/lookbacks.py by hand before you open any report")
    held = kit.ask("the report rows to hold back for a look back", lambda: held_reports(root, due), {}, "today's reports may be in these files")
    kit.script(LOOK, "lookbacks.py", f"{today}")
    kit.script("longer trips ahead, and whether he is considering them (considering.py)", "considering.py")
    kit.step(OUR_ROWS[0], lambda: "\n".join(columns(root, f, held.get(f, ())) for f in CSVS))
    if update == "afternoon":
        kit.step(OUR_ROWS[1], lambda: "\n".join(x for x in read(root, "live/decisions.csv").splitlines() if not x.startswith("#")))
    kit.step("live/reported.csv, the newest morning's rows", lambda: newest_reports(root, held.get("reported", ())))
    try:
        watch = ahead(root, today)[0]
    except Exception as e:  # noqa: BLE001
        watch = kit.fail("which calls are open", f"FAILED ({type(e).__name__}: {e}); read as if a WATCH were open") or {"?": 1}
    if watch:
        kit.step("pipeline/RARITY.md, section 6", lambda: between(read(root, "pipeline/RARITY.md"), "## 6.", "## 7."))
    else:
        kit.not_due("pipeline/RARITY.md section 6", "no GO or WATCH ahead")


def columns(root, f, held=()):
    text = [x for x in read(root, f"live/{f}.csv").splitlines() if x not in held]
    rows, rules = [x for x in text if not x.startswith("#")], [x for x in text if x.startswith("#")] if f in RULED else []
    return "\n".join([f"--- live/{f}.csv", *rules, rows[0], *rows[1:][-3:]])


def newest_reports(root, held=()):
    rows = [x for x in read(root, "live/reported.csv").splitlines() if not x.startswith("#") and x not in held]
    day = max(x.split(",", 1)[0] for x in rows[1:])
    return "\n".join([rows[0], *(x for x in rows[1:] if x.startswith(day + ","))])


def pull(kit):
    code, text = run(["git", "pull", "-q", "--ff-only"], kit.left(90), kit.root)
    sha = (rp.git("rev-parse", "--short", "HEAD", root=kit.root) or "?").strip()
    if code:
        kit.bad.append(f"git pull: FAILED, so this is main as it was at {sha}. Mend it before you write anything (it names files with unsaved changes: commit them, then `git pull --rebase`), then run this again. git says: {' '.join(text.split())[:300]}")
    elif code is None:
        kit.bad.append(f"git pull: NOT DONE ({text.strip()[-80:]}), so this is main as it was at {sha}")
    return sha


def start(update, now, kit, folder, small=False):
    sha, today = pull(kit), now.astimezone(MT).date()
    our_side(kit, update, today)
    try:
        due = look_backs(kit.root, today)
        held = held_reports(kit.root, due)
    except Exception:  # noqa: BLE001  our_side has named it
        due, held = [], {}
    if update == "overnight":
        due = []      # the look back is the morning's
    for at in sorted({b["when"] for b in due}):
        kit.script(f"for the look back: the setup's two pages from the runs we had at {at} (setup_table.py, setup_lows.py)", "read_kit.py", "_had", at, limit=120)
    fresh(folder)
    files = write(folder, [(n, t) for n, t, _ in kit.pieces], small)
    (folder / "state.json").write_text(json.dumps({"at": now.isoformat(), "head": rp.git("rev-parse", "HEAD", root=kit.root), "held": held, "pieces": {n: t for n, t, _ in kit.pieces}}), encoding="utf-8")
    out = [f"{update} update, main at {sha}. The clock: {now.astimezone(MT):%a %b %d %Y, %H:%M} MT."]
    try:
        out += [f"{f} has sections dated: {'; '.join(ds)}" for f, ds in dates(kit.root)]
        out.append('Check that against SCAN.md, "Late, missed, twice or refused", before anything else' + (". NO MAIN UPDATE HAS WRITTEN TODAY: the overnight update was missed." if missed(kit.root, today) and update != "overnight" else "."))
    except (OSError, ValueError) as e:
        out.append(f"the dates in our words could not be read: {e}")
    if update == "overnight":
        out += ["", *early(kit), *section(kit, "### Late, missed, twice or refused"), *section(kit, "### Wait for the runs"),
                "Do that wait now, then `python3 pipeline/read_kit.py runs overnight`, then read these files and that command's, all in one message."]
    look = [*(f"LOOK BACK DUE: {b['where']}, {'a trip, ski days' if b['kind'] == 'trip' else 'reports'} {b['snow_from']} to {b['snow_to']}." for b in due),
            "Settle its first half (shown, held: live/lookbacks.csv, its header) from the files above NOW, BEFORE YOU OPEN ANY RESORT REPORT."
            + (f" Its reports logged so far were left out of these files; don't open live/reported.csv, `runs {update}` prints them." if held else ""), ""] if due else []
    out += ["", *listing(kit, files, part="DECISIONS.md, the open logs, ROADMAP.md, TODO.md and every live/*.csv")]
    if update == "afternoon":
        out += ["", *look, *section(kit, "### Wait for the runs")]
    if update == "morning":
        out += ["", *section(kit, "### Dispatch first"), *look, "Then the browser pages and their rows in live/reported.csv, and after those: `python3 pipeline/read_kit.py runs morning`."]
    return out


def section(kit, head):
    try:
        return [between(read(kit.root, "pipeline/SCAN.md"), head, "##").rstrip(), ""]
    except (OSError, ValueError):
        return [f'Now SCAN.md, "{head.strip("# ")}".', ""]


def early(kit):
    code, text = run([sys.executable, kit.root / "pipeline" / "early_check.py"], kit.left(60), kit.root)
    return [f"early_check.py (a GO for today?): {' '.join(text.split())[:300]}", ""]


def listing(kit, files, short=(), part=""):
    out = [f"READ EVERY FILE BELOW, WHOLE, WITH THE READ TOOL, ALL IN ONE MESSAGE ({len(files)} files). Its last line must be \"END of file ...\"; if it isn't, read on from where it stopped."]
    out += [f"  {p}   {b / 1000:.0f} KB" for p, b in files]
    out += [f"Only part of these is in the files, by SCAN.md; open the source when a step needs more of it: {part}."]
    if short:
        out += [f"HELD BACK: the short range. Open these at every update: {GATE} (SCAN.md, \"Short-range guidance trial\")."]
        out += [f"  {p}   {b / 1000:.0f} KB" for p, b in short]
    if kit.bad:
        out += ["MISSING, STALE OR BROKEN (for Data gaps, unless its own lines mend it):", *(f"  {x}" for x in kit.bad)]
    if kit.undue:
        out += ["Not due by SCAN.md, so not in the files:", *(f"  {x}" for x in kit.undue)]
    out += ["The Read tool can't open them: the same command with --small, then `cat` each file in a call of its own, all in one message."]
    return out


# ------------------------------------------------------------------ stage 2
def changed(kit, update, today, state):
    """(what has changed since `start` in the files already read, as lines taken out (-) and put in (+); the same for OUR_ROWS, for the short range's files).
    Only after a pull that brought something: until then any change is the run's own."""
    head = rp.git("rev-parse", "HEAD", root=kit.root)
    if head and head == state.get("head"):
        return "", ""
    again = Kit(kit.root, max(0, kit.left(90)))
    our_side(again, update, today)
    out, held = [], []
    for name, text, _ in again.pieces:
        had = state["pieces"].get(name)
        if had == text:
            continue
        to = out
        if name in OUR_ROWS:
            out += [f"--- CHANGED: {name}: rows were added or changed. They can quote the short range, so they are in its files, under this same heading", ""]
            to = held
        if had is None:
            to += [f"--- NEW: {name}", text, ""]
        else:
            to += [f"--- CHANGED: {name}", *[x for x in difflib.unified_diff(had.split("\n"), text.split("\n"), lineterm="", n=1) if not x.startswith(("---", "+++"))], ""]
    return "\n".join(out), "\n".join(held)


def fetch(kit, branches):
    """One after another, each with its own limit, so a slow or missing one costs only itself."""
    for b in branches:
        code, text = run(["git", "fetch", "-q", "--depth", "1", "--no-write-fetch-head", "origin", f"+{b}:refs/remotes/origin/{b}"], kit.left(60), kit.root)
        at = (rp.git("log", "-1", "--format=%ct", f"refs/remotes/origin/{b}", root=kit.root) or "").strip()
        if code != 0:
            kit.bad.append(f"branch `{b}`: COULD NOT BE FETCHED" + (f"; its pages here are an older copy, from {dt.datetime.fromtimestamp(int(at), MT):%a %b %d %H:%M} MT" if at else ", so every page of it is missing"))
        elif at and time.time() - int(at) > STALE_H.get(b, 18) * 3600:
            kit.bad.append(f"branch `{b}`: STALE, newest {(time.time() - int(at)) / 3600:.0f} h old. SCAN.md, \"Stale or missing branches\"")


def top_of(card):
    """The scorecard's snow table and its water table."""
    return card.split("\n### ", 1)[0].rstrip() + "\n\n" + between(card, "## Water at SNOTEL", "#").rstrip()


def setup(kit, path):
    """A page of the weather setup. It says itself which model's run is OLD or MISSING: named on the screen too."""
    def make():
        text = show(kit.root, "flow", path).decode("utf-8", "replace")
        gone = [x for x in re.split(r"; |\. |\n", text.replace("Runs: ", "")) if re.search(r"\*\*OLD\*\*|\bMISSING\b", x)]
        if gone:
            kit.bad.append(f"`flow` {path}: {'; '.join(gone).replace('**', '').rstrip('.')}")
        return text
    kit.step(f"`flow` {path}", make)


def discussions(kit, update, everything):
    """Overnight all four, whole. Else those with a ref not in the expert log yet; after noon Salt Lake's in any case."""
    name = "NWS discussions (read_parts.py discussions)"
    if everything:
        return kit.script(name, "read_parts.py", "discussions", limit=150)
    code, text = run([sys.executable, kit.root / "pipeline" / "read_parts.py", "discussions", "--refs"], kit.left(120), kit.root)
    try:
        log = read(kit.root, "live/experts.csv")
    except OSError:
        log = ""
    shown = re.findall(r"(?m)^===== (AFD\w{3}) .*\nref: (.*)$", text)
    seen = [p for p in rp.OFFICES if any(q == p for q, _ in shown) and all(f",{r}," in log for q, r in shown if q == p)]
    want = [p for p in rp.OFFICES if p not in seen or update == "afternoon" and p == "AFDSLC"]
    if len(want) < len(rp.OFFICES):
        kit.not_due(f"NWS discussions of {', '.join(p for p in rp.OFFICES if p not in want)}", "nothing newer than the ones in live/experts.csv")
    if want:
        kit.script(f"{name}, {', '.join(want)}", "read_parts.py", "discussions", *want, limit=150)


def pattern(root, pil, now):
    """WPC's or CPC's newest, from IEM; IEM down: the NWS raw-text server, then the `experts` branch, for those it saves (experts.json `pils`)."""
    cfg = json.loads(read(root, "pipeline/experts.json"))["nws"]
    rows = [r.split(",") for r in show(root, "experts", "nws/index.csv").decode("utf-8").splitlines()[1:] if f",{pil}," in r]
    rows = sorted(rows, key=lambda r: r[0], reverse=True)
    saved = lambda: [show(root, "experts", r[6]).decode("utf-8", "replace") for r in rows[:3]]  # noqa: E731
    first = rp.web([rp.iem(pil, cfg)]).get(rp.iem(pil, cfg))
    texts, source = rp.newest(pil, first, None if first else rp.web([cfg["fallback"][pil]]).get(cfg["fallback"][pil]), saved, now)
    issued = rp.fe.stamp(rp.headed(texts[:1], pil, now, source)[0][0])
    ref = next((r[6] for r in rows if r[0] == issued), None)
    none = "not on the `experts` branch yet: SCAN.md, Expert log" if pil in cfg["pils"] else "none, it isn't saved: no row in the expert log"
    return f"===== {pil} {issued}, from {source} =====\nref: {ref or none}\n{texts[0]}"


def pictures(kit, folder, product, codes, stem):
    """The newest saved plume of each site, copied out of the branch as a file."""
    out, by = [], json.loads(show(kit.root, "plumes", "manifest.json"))["products"][product]["latest_by_site"]
    for c in codes or sorted(by):
        if by.get(c):
            p = folder / f"{stem}-{c}-{by[c]}.png"
            p.write_bytes(show(kit.root, "plumes", f"{product}/{by[c]}/{c}.png"))
            out.append(p)
    return out


def runs(update, now, kit, folder, small=False, began=None):
    root, today = kit.root, now.astimezone(MT).date()
    fresh(folder)
    try:
        state = json.loads((home(update, "start") / "state.json").read_text(encoding="utf-8"))
        at = dt.datetime.fromisoformat(state["at"])
        state = state if now - at < dt.timedelta(hours=8) and isinstance(state["pieces"], dict) else None
    except (OSError, ValueError, KeyError, TypeError):
        state = None
    began = (at if state else now).astimezone(MT)
    late = update == "afternoon" and not 4 <= began.hour < 21       # SCAN.md, "Late, missed, twice or refused": no rows
    # git refuses a pull over unsaved changes, and the morning has rows by now, as has a second `runs` (three_way.py, owed.py)
    unsaved = update == "morning" or run(["git", "diff", "--quiet", "HEAD"], kit.left(30), root)[0] == 1
    if not unsaved:
        pull(kit)
    if state:
        name, held = "CHANGED SINCE YOU READ IT (a pull; your own unsaved rows show too)", []

        def since():
            text, rows = changed(kit, update, today, state)
            held.append(rows)
            return text or "nothing"
        kit.step(name, since)
        if any(held):
            kit.add(name, held[0], short=True)
    held = state.get("held") if state else kit.ask("the report rows held back for a look back", lambda: held_reports(root, look_backs(root, today)), {}, "open live/reported.csv")
    if held:
        kit.add(HELD, "\n".join(x for f, rows in held.items() for x in (f"--- live/{f}.csv", *rows)))
    everything = update == "overnight" or kit.ask("whether the overnight update was missed", lambda: missed(root, today), True, "read as if it was")
    try:
        calls, open_ = ahead(root, today)
    except Exception as e:  # noqa: BLE001
        calls, open_ = {k: [{"site": s, "from": f"{today}", "to": f"{today}", "tier": "1"}] for k, s in (("utah", "CLN"), ("wyoming", "JHRV"))}, {"utah": [(f"{today}", f"{today}")]}
        kit.bad.append(f"which calls are open: FAILED ({type(e).__name__}: {e}); read as if Utah and Jackson were at WATCH")
    try:
        mine = windows(root, today)
    except Exception as e:  # noqa: BLE001
        mine = []
        kit.bad.append(f"our standing numbers' mornings: FAILED ({type(e).__name__}: {e}); run nws_rows.py --total, fam_total.py and hold_out.py by hand")
    fetch(kit, [*PAGES, *(["climo"] if calls else [])])

    # what the morning reads again only if its run is newer than the overnight's
    line = kit.ask("the `Inputs as issued:` line", lambda: (re.search(r"(?m)^Inputs as issued:.*", read(root, "live/states.md")) or [""])[0], "", "every run counts as new")
    grid = plume = chart = True
    if not everything and update == "morning":
        try:
            flow = json.loads(show(root, "flow", "manifest.json"))["flow_status"]
            grid = newer(line, {n: flow.get(m, {}).get("run") for n, m in MODELS.items()})
            plume = newer(line, {"Utah ensemble": json.loads(show(root, "plumes", "manifest.json"))["products"]["ens"]["latest_by_site"].get("CLN")})
            chart = newer(line, {"IFS": re.sub(r"\D", "", json.loads(show(root, "site", "data/compare.json"))["run"])[:10]})
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            kit.bad.append(f"which runs are new since the overnight update: can't be told ({type(e).__name__}), so all are here")
    same = "its run is the one in the `Inputs as issued:` line"

    kit.script("plumes manifest (read_parts.py plumes)", "read_parts.py", "plumes", whole=lambda: show(root, "plumes", "manifest.json").decode())
    kit.page("flow", "manifest.json")
    if grid:
        kit.page("flow", "latest/trend.md")
        kit.page("flow", "latest/summary.md")
    else:
        kit.not_due("`flow` latest/trend.md and latest/summary.md", same)
        kit.page("flow", "latest/trend.md", lambda text: between(text, EAST, "\n"))      # SCAN.md, "Always": read before any fam_total.py number at Winter Park
    kit.page("flow", "latest/nbm.md")
    kit.page("flow", "latest/nws.md")
    alta = [c for c in calls.get("utah", []) if c["site"] in ("CLN", "")]
    if alta:
        kit.page("flow", "latest/cold_calm.md")
    else:
        kit.not_due("`flow` latest/cold_calm.md", "no Alta storm at GO or WATCH")
    if "utah" in open_:
        kit.page("flow", "latest/similar.md")
    else:
        kit.not_due("`flow` latest/similar.md", "no open Alta window")
    for p in ("setup", "setup_lows"):
        setup(kit, f"latest/{p}.md")
    if plume:
        kit.page("plumes", "latest/alta.md")
    else:
        kit.not_due("`plumes` latest/alta.md and the pictures", same)
    kit.page("obs", "latest/obs.md")
    kit.page("obs", "latest/scorecard.md", top_of)
    if calls:
        if "utah" in calls:
            kit.page("plumes", "latest/lake-effect.md")
        kit.page("climo", "latest/climo.md")
        codes = sorted({c["site"] for v in calls.values() for c in v if c["site"]})
        kit.script(f"`research-data` rarity/resort_windows.md (as read_parts.py windows {' '.join(codes)})", "read_kit.py", "_windows", *codes)
        trips = sorted({w[3] for k, v in calls.items() if k in ("utah", "wyoming") for c in v if c["tier"] in ("1", "2") for w in mine if w[0] == c["site"] and w[3] <= c["to"] and w[2] >= c["from"]})
        for day in trips:
            kit.script(f"hold_out.py {day} (weigh it, never print it: SCAN.md, Rarity)", "hold_out.py", day)
    else:
        kit.not_due("`plumes` latest/lake-effect.md, `climo` latest/climo.md, `research-data` rarity/resort_windows.md", "no GO or WATCH ahead")
    kit.page("site", "data/compare.json")
    kit.script("what the story cards' charts show, `site` data/lows.json and radar.json (story_charts.py)", "story_charts.py")
    if chart:
        def radar():
            p = folder / "radar.json"
            p.write_bytes(show(root, "site", "data/radar.json"))
            return str(p)
        try:
            kit.script("the 15-day chart, `site` data/radar.json (app_radar.py)", "app_radar.py", radar())
        except ValueError as e:
            kit.fail("the 15-day chart, `site` data/radar.json (app_radar.py)", f"FAILED ({e})")
    else:
        kit.not_due("the 15-day chart (app_radar.py)", same)
    for pil in PATTERN:
        kit.step(f"{pil}, pattern discussion", lambda pil=pil: pattern(root, pil, now))
    discussions(kit, update, everything)
    if mine:
        spans = list(dict.fromkeys(w[:3] for w in mine))
        flat = [",".join(w) for w in spans]
        kit.script("NWS totals for our standing numbers' mornings (nws_rows.py --total)", "read_kit.py", "_totals", *flat, limit=60)
        with cf.ThreadPoolExecutor(4) as pool:
            got = list(pool.map(lambda w: run([sys.executable, root / "pipeline" / "fam_total.py", *w], kit.left(60), root), spans))
        for w, (code, text) in zip(spans, got):
            kit.output(f"fam_total.py {' '.join(w)}", code, text)
    else:
        kit.not_due("nws_rows.py --total and fam_total.py", "no number of ours has a report morning ahead")
    if late:
        kit.not_due("owed.py", "started after 9 pm: no rows")
    else:
        kit.script("owed.py (the resorts to log a row for)", "owed.py", limit=120)

    # the short range: whatever prints HRRR, the RRFS or the CAIC WRF; nothing on the screen may quote it
    kit.page("flow", "latest/hours.md", short=True)
    kit.script("three_way.py" + ("" if late else " --write (its rows are logged)"), "three_way.py", *([] if late else ["--write"]), short=True)
    kit.script("center_read.py (the CAIC WRF)", "center_read.py", short=True)
    if update == "overnight":
        kit.not_due("rest_of_storm.py", "this morning's reports aren't in: the morning update runs it")
    elif not kit.ask("the newest rows of live/reported.csv", lambda: newest_reports(root).split("\n")[-1].startswith(f"{today},"), False, "so today's reports can't be told"):
        kit.bad.append("rest_of_storm.py: NOT RUN, live/reported.csv has no row for today yet. Run it by hand once the reports are logged, before the rows")
    else:
        kit.script("rest_of_storm.py", "rest_of_storm.py", short=True)
    soon = f"{today + dt.timedelta(1)}"
    if any(a <= soon and b >= f"{today}" for a, b in open_.get("utah", [])):
        kit.script("Snowbird's wind (read_parts.py lifts)", "read_parts.py", "lifts", short=True)
    else:
        kit.not_due("read_parts.py lifts", "no Alta or Snowbird ski day of an open window today or tomorrow")
    if update == "afternoon":
        kit.step(f"the app's own word for {soon} (`site` data/app.json, days)", lambda: "\n".join(
            f"{c}: {json.dumps(d, ensure_ascii=False)}" for c, s in json.loads(show(root, "site", "data/app.json"))["sites"].items() for d in s.get("days") or [] if d["d"] == soon), short=True)

    pics, more = [], []
    try:
        pics = pictures(kit, folder, "ens", ("CLN", "JHRV"), "plume") if plume and (everything or update == "morning") else []
        more = pictures(kit, folder, "rrfs", None, "short-range-RRFS")
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        kit.bad.append(f"plume pictures: FAILED ({type(e).__name__}: {e})")
    kit.add("RRFS plumes, the newest of each site (SCAN.md's cap: 1 per listed site, 2 at most)", "\n".join(map(str, more)) or "none saved", short=True)
    files = write(folder, [(n, t) for n, t, s in kit.pieces if not s], small)
    short = write(folder, [(n, t) for n, t, s in kit.pieces if s], small, "short range ", f". SHORT RANGE: open it at every update: {GATE}")
    out = [f"{update} update, main at {(rp.git('rev-parse', '--short', 'HEAD', root=root) or '?').strip()}. The clock: {now.astimezone(MT):%H:%M} MT.", "", *listing(kit, files, short, "the scorecard, resort_windows.md, the discussions not named, the app's data")]
    if pics:
        out += ["Pictures, last of all (SCAN.md, \"Plume images, last\"): " + " , ".join(map(str, pics))]
    if unsaved:
        out += ["No pull was made: rows are, or may be, written by now. Nothing to mend: the fetch and rebase at the push bring main in."]
    return out


# ------------------------------------------------------------------ steps with a fetch of their own, run as commands so they can be stopped
def totals(asked):
    """nws_rows.py --total for each "SITE,FIRST,LAST", word for word, on one fetch of the grids."""
    import nws_rows as nr
    snaps = nr.js.snaps_from_origin(dt.datetime.now(dt.timezone.utc).date(), "nws")
    nr.js.snaps_from_origin = lambda *a, **k: snaps
    for w in asked:
        nr.main(["--total", *w.split(",")])
        sys.stdout.flush()
    return 0


def resort_windows(codes):
    """read_parts.py windows, from a clone with that one file: the whole branch takes 50 seconds to fetch."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        url = (rp.git("remote", "get-url", "origin") or "").strip()
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "-b", "research-data", url, tmp], check=True)
        text = subprocess.run(["git", "-C", tmp, "show", "HEAD:rarity/resort_windows.md"], check=True, capture_output=True).stdout.decode("utf-8")
    out, code = rp.windows(text, codes)
    print("\n".join(out))
    return code


def had(at):
    """The setup's two pages as they stood at `at` (MT, YYYY-MM-DD HH:MM), made by their own scripts from the season archive's runs."""
    import nws_rows as nr
    import setup_lows as sl
    import setup_table as st
    now = dt.datetime.strptime(at, "%Y-%m-%d %H:%M").replace(tzinfo=MT).astimezone(dt.timezone.utc)
    branch = nr.season_branch(now.astimezone(MT).date()).replace("storms-", "runs-", 1)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        git = lambda *a: subprocess.run(["git", "-C", tmp, *a], check=True, capture_output=True)  # noqa: E731
        url = (rp.git("remote", "get-url", "origin") or "").strip()
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "-b", branch, url, tmp], check=True)
        git("sparse-checkout", "set", "--no-cone", "/runs/setup_*/", "/runs/lows_*/")
        git("checkout", "-q")

        def runs_of(folder):
            """{run: what it said}: those we had, of the day up to the newest one, none over two days old."""
            have = {r: f for r, f in st.load(pathlib.Path(tmp) / "runs" / folder).items() if dt.timedelta(hours=HAD_H) <= now - r <= dt.timedelta(days=2)}
            return {r: json.loads(f.read_text(encoding="utf-8")) for r, f in sorted(have.items()) if max(have) - r <= dt.timedelta(days=1)}
        table = {m: x for m in st.MODELS if (x := runs_of(f"setup_{m}"))}
        lows = {m: x for m in sl.SOURCES if (x := runs_of(f"lows_{m}"))}
    if not table and not lows:
        print(f"no run of the setup from before {at} MT is on {branch}: shown is \"can't tell\"")
        return 1
    got = {m: (max(x), x[max(x)]["places"]) for m, x in table.items()}
    old = {m: (q, x[q]["places"]) for m, x in table.items() if (q := max(x) - dt.timedelta(days=1)) in x}
    print(st.page(got, old, now))
    print(sl.page(lows, now))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["_totals"]:
        return totals(argv[1:])
    if argv[:1] == ["_windows"]:
        return resort_windows(argv[1:])
    if argv[:1] == ["_had"]:
        return had(argv[1])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    ap.add_argument("stage", choices=("start", "runs"))
    ap.add_argument("update", choices=UPDATES)
    ap.add_argument("--small", action="store_true")
    a = ap.parse_args(argv)
    began, now = time.monotonic(), dt.datetime.now(dt.timezone.utc)
    print("\n".join({"start": start, "runs": runs}[a.stage](a.update, now, Kit(), home(a.update, a.stage), a.small)))
    print(f"({time.monotonic() - began:.0f} seconds)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
