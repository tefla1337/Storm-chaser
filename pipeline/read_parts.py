#!/usr/bin/env python3
"""Prints only what a scheduled update needs from its big inputs (pipeline/SCAN.md names the command at each step). Dec 26 2026.

  python3 pipeline/read_parts.py decisions [--find WORD ...]    DECISIONS.md
  python3 pipeline/read_parts.py plumes                         `plumes` manifest.json
  python3 pipeline/read_parts.py discussions [AFDSLC ...] [--refs]   the four offices' NWS discussions
  python3 pipeline/read_parts.py log live/<file>.md             an open call's log
  python3 pipeline/read_parts.py windows CLN [Snowbird ...]     `research-data` rarity/resort_windows.md
  python3 pipeline/read_parts.py lifts                          the app's storm.json, for "Late lifts at Snowbird"

Rules, for every command: text from a file is printed as it stands, never shortened or reworded; the last lines say what was LEFT OUT. A file whose shape
isn't the one described here prints one READ WHOLE line and nothing of the file, and the command exits 1: open that file itself. Writes nothing in the repo; it
fetches the generated branches it reads (never FETCH_HEAD, which other steps read from).
Git Bash on Windows: needs only Python and git; prints UTF-8.

decisions   The two newest dates whole. Then lines under older dates that were added or changed since the last written update read the file: compared with the file as it
            stood UPDATE_TAKES before that update's commit (MAIN_UPDATE: not a short update's, not an early check's), since a line can land while an update is being written.
            Then every older line with no home an update reads: no "→" at all; or none of the files after it is one an update reads (READS) and still holds the section the line
            names, while the line speaks of briefs, updates, trips, chases, ski plans or a call (ABOUT). Lines struck through whole are left out.
            A line that says it "replaces" or "supersedes" something (REPLACES) is printed whatever its home: the file marks that a line replaces another, not always which one, so
            all of them are shown and an old line never stands without the one that replaced it. A replacement that doesn't say so can't be told; --find does.
            --find: every line, of any date, that has all the words (any case; a quoted phrase is one word).
plumes      Newest complete run, each site's newest run, and any site behind the product's newest run or missing (absent, or null: no run saved yet).
discussions Each office's newest issuance whole, and one further back at a time (of the three newest) until one has a discussion section. From IEM; IEM down: the NWS raw-text server and the
            `experts` branch. All offices are asked at once, with a time limit on each step (LIMITS), so the whole takes under 2 minutes with everything hanging. An office that fails is
            named first and last with what to do, the others are printed, exit 1. `ref`: the product's path in that branch's nws/index.csv, found by its text, for live/experts.csv. --refs prints the refs alone.
log         All above the first "## Update", every later part that isn't an update (corrections, the ski day, verification), and the last two updates.
            First of all, the call by the headings (GO, WATCH, SKIP in the title, an update's or a correction's heading), and whether it changed after the log was opened. An update is
            also kept when no heading from its own on names the call and its own doesn't say "unchanged": it could hold the current call.
windows     The page's notes and gap list, then the resort's part. A site code stands for the resort we score there (RESORTS); another resort by its name. One with no part there is named first,
            the others are printed, exit 1.
lifts       The one command that works something out: whether HRRR's wind on top of Snowbird is over the line on each morning it reaches, from the app's own feed (app_wind.py). The hours,
            the factor and the line are those the look back was made with (research/lift_holds.py; a test holds the three files together).
"""
import argparse
import csv
import datetime as dt
import gzip
import io
import json
import pathlib
import re
import subprocess
import sys
import threading
import time
import urllib.request
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_experts as fe  # noqa: E402

ROOT = HERE.parent
MAIN_UPDATE = "^Update 20[0-9-]+ (overnight|morning|afternoon)$"     # the whole subject (SCAN.md Write step 7)
UPDATE_TAKES = 2 * 3600     # seconds; an update's own wait and writing take under 2 h
READS = re.compile(r"pipeline/(SCAN|SCAN-EARLY|RARITY)\.md|playbook/(decide|method|patterns|model-trust|chase-rules)\.md|playbook/sites/.+\.md|live/season-.+\.md|ROADMAP\.md")
ABOUT = re.compile(r"\b((?i:briefs?|updates?|trips?|chases?|ski plans?)|GO|WATCH|SKIP)\b")
REPLACES = re.compile(r"\b(replaces|supersedes)\b", re.I)
OFFICES = ("AFDSLC", "AFDRIW", "AFDBOU", "AFDGJT")
RESORTS = {"CLN": "Alta", "JHRV": "Jackson Hole", "GTFM": "Grand Targhee", "STORM": "Steamboat", "CABTP": "Winter Park", "SCEC2": "Arapahoe Basin",
           "CO070": "Copper Mountain", "SMASS": "Aspen Snowmass"}
LIMITS = {"git": 40, "web": 25}   # seconds: one branch fetch; one round of web reads, all asked at once. Discussions: 40 + 25 (IEM) + 25 (NWS)
CALL = re.compile(r"\b(GO|WATCH|SKIP)\b")
NOT_ONE = re.compile(r"\bno (GO|WATCH|SKIP)\b")
CHANGE = re.compile(r"## Correction\b", re.I)
ENTRY = re.compile(r"## ((Morning |Afternoon |Overnight |Evening |Short )?update|Morning of)\b", re.I)
WIND = "https://tefla1337.github.io/Storm-chaser/data/storm.json"
MORNING, GUST, LINE = range(9, 14), 1.72, 35     # the hours of 9 am to 1 pm; a gust is this many times the hour's average; mph, where lifts may be held (ski_day.py)
OLD_RUN = 14    # hours; past it the feed has stopped
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class Whole(Exception):
    """(file, why): its shape is not the one this reads."""


def size(text):
    return f"{len(text.encode()) / 1000:.1f} KB"


# ------------------------------------------------------------------ git
def git(*args, root=None):
    r = subprocess.run(["git", "-C", str(root or ROOT), *args], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def branch_file(branch, path, fetch=True):
    ref = f"refs/remotes/origin/{branch}"
    name = f"`{branch}` {path}"
    if fetch:
        try:        # no pipes: on Windows a killed git's helper would hold them open
            ok = subprocess.run(["git", "-C", str(ROOT), "fetch", "-q", "--depth", "1", "--no-write-fetch-head", "origin", f"+{branch}:{ref}"], timeout=LIMITS["git"],
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
        except subprocess.TimeoutExpired:
            ok = False
        if not ok:
            raise Whole(name, "the branch could not be fetched")
    text = git("show", f"{ref}:{path}")
    if text is None:
        raise Whole(name, "the file is not on the branch")
    return text


# ------------------------------------------------------------------ decisions
def entries(text, name="DECISIONS.md"):
    """[(date, line)], each line whole with its wrapped rows. The notes above the first date are not a line."""
    out, day, open_ = [], None, False
    for n, row in enumerate(text.splitlines(), 1):
        if row.startswith("## "):
            if not re.fullmatch(r"## \d{4}-\d\d-\d\d", row.rstrip()) or day and row[3:].rstrip() >= day:
                raise Whole(name, f"line {n} is not a date older than the one above it")
            day, open_ = row[3:].rstrip(), False
        elif day is None or not row.strip():
            open_ = False
        elif row.startswith("- "):
            out.append((day, row))
            open_ = True
        elif row.startswith("  ") and open_:
            out[-1] = (day, out[-1][1] + "\n" + row)
        else:
            raise Whole(name, f'line {n} is neither a "- " line nor the rest of one')
    if len({d for d, _ in out}) < 2:
        raise Whole(name, "fewer than two dates with lines")
    return out


def squash(s):
    return " ".join(s.split()).lower()


def homed(line, root):
    """Does the line name a home that an update reads, and is the section it names still there?"""
    tail = " ".join(line.split("→", 1)[1].split())
    names = list(re.finditer(r"[\w./-]+\.md\b|\bROADMAP\b(?!\.md)", tail))
    for m, nxt in zip(names, [*names[1:], None]):
        after = tail[m.end():nxt.start() if nxt else None]
        name = m[0] if m[0].endswith(".md") else m[0] + ".md"
        path = next((p for p in (name, f"pipeline/{name}", f"playbook/{name}") if READS.fullmatch(p) and (root / p).is_file()), None)
        if not path:
            continue
        section = re.match(r"`? §(\d)", after)
        if path == "ROADMAP.md" and section and section[1] not in "123":     # SCAN.md: an update reads §1-3
            continue
        quoted = [squash(q).rstrip(".,") for q in re.findall(r'"([^"]+)"', after)]
        if not quoted or any(q in squash((root / path).read_text(encoding="utf-8")) for q in quoted):
            return True
    return False


def struck(line):
    """Struck through whole: nothing is left but the words that say why, and the home."""
    return "~~" in line and not re.sub(r"~~.*?~~|\(superseded[^)]*\)|→.*\Z", "", line, flags=re.S).strip(" -.\n")


def homeless(line, root):
    return "→" not in line or not homed(line, root) and bool(ABOUT.search(line.split("→", 1)[0]))


def dated(rows):
    out, day = [], None
    for d, line in rows:
        if d != day:
            out += ["", f"## {d}"]
            day = d
        out.append(line)
    return out


def decisions(text, before, root):
    """before: the file as the last update read it."""
    rows, had = entries(text), {line for _, line in entries(before)}
    days = sorted({d for d, _ in rows})[-2:]
    old = [r for r in rows if r[0] not in days]
    new = [r for r in old if r[1] not in had]
    rest = [r for r in old if r not in new and not struck(r[1])]
    lone = [r for r in rest if homeless(r[1], root) or REPLACES.search(r[1])]
    left = [r for r in rest if r not in lone]
    gone = len(old) - len(new) - len(rest)
    kept = sum(1 for r in left if homed(r[1], root))
    out = ["DECISIONS.md: the two newest dates, whole."] + dated([r for r in rows if r[0] in days])
    out += ["", "Older lines added or changed since the last update read this file:" + ("" if new else " none.")] + dated(new)
    out += ["", "Older lines with no home an update reads, and those that say they replace an older one (the newer line wins):" + ("" if lone else " none.")] + dated(lone)
    out += ["", f"LEFT OUT: {len(left) + gone} older lines ({size(chr(10).join(r[1] for r in old if r not in new and r not in lone))}): {kept} whose home is a file an update reads, {len(left) - kept} on code, "
            f"research, maps or reviews, {gone} struck through; and the notes at the top. Search them all, before proposing anything and before adding a line as missing: "
            "python3 pipeline/read_parts.py decisions --find <words>"]
    return out


def find(text, words):
    rows = entries(text)
    want = [squash(w) for w in words]
    hits = [r for r in rows if all(w in squash(r[1]) for w in want)]
    some = sum(1 for r in rows if any(w in squash(r[1]) for w in want))
    return dated(hits) + ["", f"{len(hits)} of {len(rows)} lines have all of: {', '.join(words)}. LEFT OUT: the rest" + (f", {some - len(hits)} of them with some of the words." if len(want) > 1 else ".")
                          + (" Nothing found is not proof: try other words for it." if not hits else "")]


def file_before(path, root=None):
    """`path` as it stood when the last written update read it. A shallow clone gets the days it needs.
    --first-parent: main as it stood, not a pull request's own commit from before then that was merged after."""
    for back in (None, 4, 30):
        if back:
            if (git("rev-parse", "--is-shallow-repository", root=root) or "").strip() != "true":
                break
            since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=back)
            git("fetch", "-q", "--no-write-fetch-head", f"--shallow-since={since:%Y-%m-%d}", "origin", "main", root=root)
        up = (git("log", "-1", "-E", f"--grep={MAIN_UPDATE}", "--format=%H %ct", "HEAD", "--", "live/updates", root=root) or "").split()
        old = up and (git("rev-list", "-1", "--first-parent", f"--before={int(up[1]) - UPDATE_TAKES}", up[0], root=root) or "").strip()
        text = old and git("show", f"{old}:{path}", root=root)
        if text:
            return text
    raise Whole(path, "the last update's commit could not be found, so new lines under older dates can't be told")


# ------------------------------------------------------------------ plumes
def run_name(r):
    return f"{r[8:]}z {r[4:6]}/{r[6:8]}"


def plumes(text, sites, now):
    """sites: {product: [codes expected]}, plumes.json."""
    name = "`plumes` manifest.json"
    try:
        man = json.loads(text)
        products, out = man["products"], [f"Plumes manifest, last checked {man['last_check']}."]
        for product, codes in sites.items():
            p = products[product]
            by, full = p["latest_by_site"], p["latest_complete_run"]
            none = sorted({c for c in by if by[c] is None} | {c for c in codes if c not in by})      # null: no run saved
            ran = {c: by[c] for c in sorted(by) if by[c] is not None}
            for r in [*ran.values(), *([full] if full else [])]:
                dt.datetime.strptime(r, "%Y%m%d%H")
            if by and not ran:
                out.append(f"{product}: NO RUN AT ANY SITE ({', '.join(none)}).")
                continue
            top = max(ran.values())
            age = (now - dt.datetime.strptime(top + "+0000", "%Y%m%d%H%z")).total_seconds() / 3600
            out.append(f"{product}: newest complete run {full or 'none'}" + (f" ({run_name(full)})" if full else "") + f"; newest at any site {top}, {age:.0f} h old.")
            out.append("  by site: " + ", ".join(f"{c} {run}" for c, run in ran.items()))
            bad = [f"{c} is behind, at {run}" for c, run in ran.items() if run != top] + [f"{c} is missing" for c in none]
            out.append("  behind or missing: " + ("; ".join(bad) or "none"))
        rest = [p for p in products if p not in sites]
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise Whole(name, f"not the shape fetch_plumes.py writes ({type(e).__name__}: {e})") from e
    return out + [f"LEFT OUT: every saved run's files and fetch times" + (f"; products {', '.join(rest)}" if rest else "") + "."]


# ------------------------------------------------------------------ discussions
def has_section(text, pil):
    return fe.classify(text, pil)[1] == "y"


def pick(texts, pil):
    """The newest, and older ones until one has a discussion section. texts: newest first."""
    out = []
    for t in texts:
        out.append(t)
        if has_section(t, pil):
            break
    return out


def decode(raw):
    """NWS bytes as text: UTF-8 where it isn't plain ASCII (Dec 26 2026: 20 of the last 300 saved, no other kind)."""
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw.decode("cp1252", "replace")


def headed(texts, pil, now, why):
    """[(issued, text)] newest first; IEM gives them that way, and two of one minute (a correction) keep its order."""
    out = []
    for t in texts:
        rows = t.split("\n")
        head = fe.parse_header(t, (now - dt.timedelta(days=20)).date(), (now + dt.timedelta(days=1)).date())
        if not head or len(rows) < 2 or rows[1].strip() != pil:
            raise Whole(f"{pil} from {why}", "a product has no header this can read")
        out.append((head[0], t))
    return sorted(out, key=lambda x: x[0], reverse=True)


def web(urls):
    """{url: bytes} of those that answered, asked all at once; whatever hasn't after LIMITS["web"] seconds counts as failed."""
    got = {}

    def one(url):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": fe.UA, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=LIMITS["web"]) as r:
                body = r.read()
                got[url] = gzip.decompress(body) if r.headers.get("Content-Encoding") == "gzip" else body
        except Exception:  # noqa: BLE001  any failure is the same to the caller: no text
            pass

    jobs = [threading.Thread(target=one, args=(u,), daemon=True) for u in urls]
    for j in jobs:
        j.start()
    end = time.monotonic() + LIMITS["web"]
    for j in jobs:
        j.join(max(0, end - time.monotonic()))
    return dict(got)


def iem(pil, cfg):
    return f"{cfg['url']}?pil={pil}&limit=3&fmt=text"


def newest(pil, raw, nws, saved, now):
    """([texts, newest first], where from). raw: IEM's answer; nws: the NWS server's, asked when IEM gave none; saved: the three newest on the `experts` branch."""
    got = headed(fe.split_products(decode(raw)), pil, now, "IEM") if raw else []
    if got:
        return [t for _, t in got], "IEM"
    live = headed(fe.split_products(decode(nws)), pil, now, "the NWS server") if nws else []
    old = headed(saved(), pil, now, "the `experts` branch")
    if not live and not old:
        raise Whole(pil, "IEM, the NWS server and the `experts` branch gave nothing")
    texts = [t for _, t in live] + [t for i, t in old if not live or i < live[0][0]]
    return texts, "IEM IS DOWN: " + ("the NWS server" if live else "THE NEWEST SAVED COPY, which may not be the newest issued") + ("" if not old or live and has_section(live[0][1], pil) else ", from the `experts` branch")


def discussions(pils, cfg, now, get, index, show, refs_only=False):
    """(lines, exit code). get(urls): web(). index: the branch's nws/index.csv, None if it could not be read; show(path): a file there."""
    rows = list(csv.DictReader(io.StringIO(index or "")))
    branch = bool(rows) and {"issued_utc", "pil", "path"} <= rows[0].keys()
    if not branch:
        rows = []
    first = get([iem(p, cfg) for p in pils])
    short = [p for p in pils if not fe.split_products(decode(first.get(iem(p, cfg)) or b""))]
    second = get([cfg["fallback"][p] for p in short]) if short else {}
    out, left, failed = [], [], []
    for pil in pils:
        mine = sorted((r for r in rows if r["pil"] == pil), key=lambda r: r["issued_utc"], reverse=True)
        try:
            texts, source = newest(pil, first.get(iem(pil, cfg)), second.get(cfg["fallback"][pil]), lambda: [show(r["path"]) for r in mine[:3]], now)
            shown = pick(texts, pil)
            part = []
            for i, t in enumerate(shown):
                issued = headed([t], pil, now, source)[0][0]
                ref = next((r["path"] for r in mine if r["issued_utc"] == fe.stamp(issued) and show(r["path"]).split() == t.split()), None)
                part += [f"===== {pil} {fe.stamp(issued)}, from {source}" + (", one further back: the one above has no discussion section" if i else "") + " =====",
                         f"ref: {ref}" if ref else "ref: not known, the `experts` branch could not be read" if not branch
                         else "ref: not on the `experts` branch yet. Dispatch `experts` once; 3 minutes later: python3 pipeline/read_parts.py discussions " + pil + " --refs"]
                if not refs_only:
                    part += [t.rstrip("\n"), ""]
            if not has_section(shown[-1], pil):
                raise Whole(pil, f"none of its newest {len(shown)} issuances has a discussion section")
        except Whole as e:
            failed.append((pil, f"{e.args[0]}: {e.args[1]}"))
            continue
        out += part
        left.append(f"{pil} {len(texts) - len(shown)}")
    if left:
        out.append("LEFT OUT: " + ("the texts; " if refs_only else "") + f"older issuances of the last three ({', '.join(left)}). All are on the `experts` branch.")
    if not branch:
        out.append("NO REFS: the `experts` branch could not be read, or nws/index.csv there changed its columns."
                   + (" The texts above are good; for the refs run this once more with --refs." if left else ""))
    if failed:
        names = " ".join(p for p, _ in failed)
        out.insert(0, f"FAILED: {names}. The other {len(pils) - len(failed)} of {len(pils)} are below; what to do is in the last lines.")
        out += [f"FAILED: {why}." for _, why in failed]
        out += [f"What to do: once more, python3 pipeline/read_parts.py discussions {names}. Still failing: read it by hand at " + " , ".join(iem(p, cfg).replace("limit=3", "limit=8") for p, _ in failed)
                + " , else its newest file on the `experts` branch (nws/<office>/), else go on without it. Say which in Data gaps."]
    return out, 1 if failed or not branch else 0


# ------------------------------------------------------------------ log
def month_day(heading, name):
    m = re.search(rf"\b({'|'.join(MONTHS)})[a-z]* (\d{{1,2}})\b", heading) or re.search(r"\b20\d\d-(\d\d)-(\d\d)\b", heading)
    if not m:
        raise Whole(name, f'the update "{heading}" has no date')
    month = MONTHS.index(m[1]) + 1 if m[1] in MONTHS else int(m[1])
    return (month + (12 if month < 7 else 0), int(m[2]))              # a season's order: Dec before Jan


def heading(part):
    return part.split("\n", 1)[0].strip()


def calls(head):
    """The calls a heading names. In one that says "unchanged", "no GO" names none, unless it is all there is: "(WATCH unchanged; no GO)" is WATCH.
    It can't hide a change: the word dropped still counts where the call before was that word, since then the rest differs from it."""
    words = set(CALL.findall(head))
    return "unchanged" in head.lower() and set(CALL.findall(NOT_ONE.sub("", head))) or words


def the_call(parts, named, gone):
    """The first lines of a log's print: the call as the headings give it, and whether it changed after the log was opened. Headings are quoted, never read into a call of our own."""
    title = re.search(r"(?m)^# .*", parts[0])[0].strip()
    said, steps, before = set(CALL.findall(title)), [], 0
    for i in named:
        words, same = calls(heading(parts[i])), "unchanged" in heading(parts[i]).lower()
        if said and words != said and not (same and words < said):       # "WATCH to SKIP", then "SKIP unchanged": one change
            maybe = [j for j in range(before + 1, i + 1) if (ENTRY.match(parts[j]) or j == i) and "unchanged" not in heading(parts[j]).lower()]
            steps += [f"  by: {heading(parts[i])}"]
            if maybe and (maybe != [i] or i in gone):
                steps += ["      the change itself is in one of:", *(f"      {heading(parts[j])}" + (" (left out below: open the file for it)" if j in gone else "") for j in maybe)]
        said, before = words, i
    if steps:
        out = ['THE CALL CHANGED after this log was opened. The title and "System call" are the first call, not the current one.', f"  opened as: {title}", *steps]
    elif named and not CALL.search(title):
        out = ['The call, by the headings (the title names none, so check "System call" against it):']
    elif named:
        out = ["The call has not changed since this log was opened, by the headings:"]
    else:
        return [f'No update\'s heading names the call. The title: {title}', '  Every update whose heading doesn\'t say "unchanged" is printed: the newest of them holds the current call.']
    out.append(f"  newest heading that names it: {heading(parts[named[-1]])}")
    after = [heading(p) for p in parts[named[-1] + 1:] if ENTRY.match(p) and "unchanged" not in heading(p).lower()]
    return out + ([f"  AFTER THAT, naming no call, so read each below: {'; '.join(after)}"] if after else [])


def log(text, name):
    parts = re.split(r"(?m)^(?=## )", text)
    if len(parts) < 2 or not re.search(r"(?m)^# ", parts[0]):
        raise Whole(name, 'no "# " title with "## " parts under it')
    ups = [i for i, p in enumerate(parts) if ENTRY.match(p)]
    heads = [heading(parts[i]) for i in ups]
    days = [month_day(h, name) for h in heads]
    if days != sorted(days):
        raise Whole(name, "its updates are not in order of date")
    named = [i for i, p in enumerate(parts) if i in ups and CALL.search(heading(p)) or CHANGE.match(p) and CALL.search(heading(p))]
    sure = named[-1] if named else 0                            # from here on no heading names the call
    gone = [i for i in ups[:-2] if i <= sure and named or "unchanged" in heading(parts[i]).lower()]
    out = the_call(parts, named, gone) + [""] + [p.rstrip("\n") + "\n" for i, p in enumerate(parts) if i not in gone]
    if not gone:
        return out + [f"LEFT OUT: nothing ({len(ups)} updates; the whole file is above)."]
    names = []
    for i in gone:
        head = [h for h in parts[i].split("\n") if h.startswith("#")]
        names.append(f"  {head[0]} ({size(parts[i])})" + "".join(f"\n      {h}" for h in head[1:]))
    return out + [f"LEFT OUT: {len(gone)} earlier updates. Open {name} whole to verify it, to change its call, or for one of these:", *names]


# ------------------------------------------------------------------ windows
def windows(text, asked):
    """(lines, exit code)"""
    name = "`research-data` rarity/resort_windows.md"
    top, *parts = re.split(r"(?m)^(?=## )", text)
    if "Run date:" not in top:
        raise Whole(name, "no run date above the first resort")
    have = {p.split("\n", 1)[0][3:].strip(): p for p in parts}
    for resort, p in have.items():
        for w in (3, 5, 7):
            part = re.search(rf"(?ms)^### {w}-day windows\n(.*?)(?=^### |\Z)", p)
            if not part or f"#### {w}-day, all complete seasons" not in part[1] or not re.search(r"Rare \(p90\)", part[1]):
                raise Whole(name, f"{resort} has no {w}-day table for all complete seasons")
    out = [top.rstrip("\n"), ""]
    known = {k.lower(): k for k in have}
    names, lost = [], []
    for a in asked:
        resort = known.get(RESORTS.get(a.upper(), a).lower())
        if not resort:
            lost.append(a)
            continue
        names.append(resort)
        out += [have[resort].rstrip("\n"), ""]
    if lost:
        codes = ", ".join(f"{c} ({r})" for c, r in RESORTS.items() if r in have)
        out.insert(0, f"NO WINDOWS FOR {', '.join(lost)}: that page has no part under that code or name, so how rare the storm is there can't be said from it. Codes that work: {codes}. "
                   f"By name: {', '.join(r for r in have if r not in RESORTS.values())}.\n")
    return out + [f"LEFT OUT: {', '.join(r for r in have if r not in names)}."], 1 if lost else 0


# ------------------------------------------------------------------ lifts
def lifts(raw, now):
    """(lines, exit code). A morning counts only with all its hours, as in the look back."""
    if not raw:
        return ["NO WIND: the app's storm.json didn't answer. Go by the section's line for a wind that couldn't be read."], 1
    try:
        feed = json.loads(raw)
        run = dt.datetime.fromisoformat(feed["run"].replace("Z", "+00:00"))
        days = {}
        for h in feed["maps"]["snowbird"]["hours"]:
            t = dt.datetime.fromisoformat(h["t"].replace("Z", "+00:00")).astimezone(ZoneInfo("America/Denver"))
            if t.hour in MORNING:
                days.setdefault(t.date(), {})[t.hour] = float(h["mph"])
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise Whole("the app's storm.json", f"no hourly wind for Snowbird in it ({type(e).__name__})") from None
    name = f"HRRR {run:%Hz} {run.month}/{run.day}"
    if now - run > dt.timedelta(hours=OLD_RUN):
        return [f"NO WIND: the app's newest run is {name}, over {OLD_RUN} hours old. Go by the section's line for a wind that couldn't be read."], 1
    today = now.astimezone(ZoneInfo("America/Denver")).date()
    whole = {d: max(h.values()) for d, h in sorted(days.items()) if len(h) == len(MORNING) and d >= today}
    out = [f"{d:%a} {d.month}/{d.day}, 9 am to 1 pm on top of Snowbird: {'OVER' if mph * GUST >= LINE else 'UNDER'} the line (strongest hour {mph:.0f} mph, gusts near {mph * GUST:.0f}; the line is {LINE})."
           for d, mph in whole.items()]
    return [f"{name}, from the app's storm.json.", *(out or ["No whole morning in it."]), "Later mornings: too far ahead for this wind."], 0


# ------------------------------------------------------------------ main
def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], allow_abbrev=False)
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("decisions")
    p.add_argument("--find", nargs="+", metavar="WORD")
    sub.add_parser("plumes")
    p = sub.add_parser("discussions")
    p.add_argument("pils", nargs="*", metavar="AFDxxx")
    p.add_argument("--refs", action="store_true")
    sub.add_parser("log").add_argument("file")
    sub.add_parser("windows").add_argument("resorts", nargs="+")
    sub.add_parser("lifts")
    a = ap.parse_args(argv)
    now = now or dt.datetime.now(dt.timezone.utc)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    code = 0
    try:
        if a.what == "decisions":
            text = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
            out = find(text, a.find) if a.find else decisions(text, file_before("DECISIONS.md"), ROOT)
        elif a.what == "plumes":
            cfg = json.loads((HERE / "plumes.json").read_text(encoding="utf-8"))
            out = plumes(branch_file("plumes", "manifest.json"), {"ens": [s["code"] for s in cfg["ensemble_sites"]], "rrfs": cfg["rrfs_sites"]}, now)
        elif a.what == "discussions":
            cfg = json.loads((HERE / "experts.json").read_text(encoding="utf-8"))["nws"]
            pils = [x.upper() for x in a.pils] or OFFICES
            if any(x not in cfg["fallback"] or not x.startswith("AFD") for x in pils):
                raise SystemExit(f"STOP: only discussions the archive keeps: {', '.join(x for x in cfg['pils'] if x.startswith('AFD'))}.")
            try:
                index = branch_file("experts", "nws/index.csv")
            except Whole:
                index = None
            out, code = discussions(pils, cfg, now, web, index,
                                    lambda path: branch_file("experts", path, fetch=False), a.refs)
        elif a.what == "log":
            path = pathlib.Path(a.file)
            path = path if path.is_file() else ROOT / a.file
            if not path.is_file():
                raise SystemExit(f"STOP: no file {a.file}.")
            out = log(path.read_text(encoding="utf-8"), a.file)
        elif a.what == "lifts":
            out, code = lifts(web([WIND]).get(WIND), now)
        else:
            out, code = windows(branch_file("research-data", "rarity/resort_windows.md"), a.resorts)
    except Whole as e:
        print(f"READ WHOLE: {e.args[0]}: {e.args[1]}. Nothing of it is printed here; open it itself.")
        return 1
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
