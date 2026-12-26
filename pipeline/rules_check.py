#!/usr/bin/env python3
"""Monthly rules run, part 1: which rule cards the evidence now supports (Dec 17 2026).

The design, the bars and every definition live in `pipeline/REVIEW.md`, "Monthly rules run: findings to
rules" (the bars themselves: `ROADMAP.md` §3). This script applies them as written and changes nothing in the
repo; the PR that acts on its output is opened by a separate scheduled task. In short, it reads:
- rule cards (`##`/`###` blocks in playbook/**/*.md holding `**Status:**`) and their `[case:N …]` tags in the
  `**Evidence:**` field, `[contradicted: N …]` in `**Against:**` or Evidence, and `[backtest: …]` anywhere (a field
  runs from its `**Name:**` to the next `**X:**` or the card's end); cases/<region>/<id>.md and verified
  live/<id>.md logs; the "Moved the call:" line of each live/briefs/YYYY-MM-DD.md, and from NO_BRIEF_FROM
  of the Notes saved in live/updates/ (a monthly description);
- DECISIONS.md (`rules-declined: <key> @ <fingerprint>` lines) and TODO.md (`Rules check:` lines);
- obs `latest/scorecard.md` (its "Slices" table), research-data `findings/cells.csv` and the research-data
  `replay/` listing, through `gh api` at the branch's current commit, or local files given by flag.
A remote file that is not there is reported as "not there yet". It writes candidates.md (for people) and
candidates.json (same content, for the PR task) into the output folder, naming every commit it read.
Cost cap: candidates.json's top-level `action_needed` (and candidates.md's "Action needed:" line) is true when a
candidate passes or there is a tag error, a case lesson in the queue, an open live lesson or a due later check;
the monthly Claude task stops without a PR when it is false. The month's snapshot: the first run on or after the
8th also writes `YYYY-MM/candidates.{json,md}` under the output folder, once; later runs leave it alone
(the workflow keeps the folder). `first_reading` (due / done / not due) is a separate flag, not in action_needed. The task on the 10th and the alarm in `check_freshness.py` both read it, so they
see one decision; anything that arrives after it waits for next month's snapshot.

Choices the spec leaves open (also listed in the build report, PR 58 follow-up):
- A status is "by eye" when it names two ladder words or keeps words outside parentheses after its one ladder
  word ("working at Alta, prior elsewhere"); a parenthesised note ("trusted (3 seasons)") does not count.
- A card with no counted case falls back to its own level if that is prior/expert/yours, else to `[yours]`,
  `[expert: …]` or `[prior]` found in its text, else prior. prior, expert and yours rank equal (below observed).
- A passing cited cell raises the level a demote is measured against to working (so trusted with a passing
  cell and only observed cases is still a demote, to working).
- cells.csv: a cell is an NBM cell when its `nbm_patch_unchanged` field is filled (yes/no); blank = not NBM.
  A cell is counted by events (refused) when an optional `unit` column says `events` or `site_days` is not a
  whole number.
- Cited cells are pass, fail or unknown (no cells.csv, no `#cell` id, not in the file, or invalid rows: a season
  twice, two pooled rows, mixed page_commit or statistic). Unknown never changes a status; a demote needs a
  passing cell absent and a cited cell read and failing (or no cell cited). One disposition per card
  (rewrite-or-demote, else demote, else promote); a card with a tag error gets none ("held").
- Live recheck: at 20+ rows it is listed as due, never a candidate and not in action_needed: a drop needs a
  reviewed slice test (none yet) and a slice with the cell's population, statistic, direction and units.
- First reading: "done" if any PR title holds "First reading: scorecard slices" (the latest 100 PRs, any state),
  else "due" when the 6"+ slice (matched in the slice title) is at reading size.
- Later checks: P-cards match by exact id in a log's `patterns:`; others by whole name in the body. A Total
  naming more than one outcome is "mixed"; each log says whether it names the card (impact) or not (unknown).
- Live lesson items are split on `;` outside brackets and parentheses, so `[filed: a; b]` stays whole. Only
  live lessons have an age (end of storm_window); case lessons have none and are never flagged as old.
- Ladder exits: an against blocks promotion to working but does not demote. A card keeps ("held") trusted while
  it meets trusted's bar, else working while for >= 2, else observed while for >= 1, else its own level; a
  demote goes to that level (or working when a passing cell holds it).
- A card whose `[case:]` tags all sit outside Evidence is by eye. Tag errors are read from counted tags only.
- Moved the call: one count per brief per input on the list (MOVED_INPUTS; NWS includes the office names
  Riverton/RIW, Grand Junction/GJT, Boulder/BOU, Pocatello/PIH; forecasters also by surname). "Nothing moved"
  = the line starts with nothing/none/no change/held. A line naming no listed input is counted as such; its
  text stays in candidates.json (names are not extracted).
- From NO_BRIEF_FROM a day is read from its saved updates, by the day of their words (`written`): one count
  per day per input, whichever of its updates name it; "nothing moved" only when every line says so. Before it the first
  line of the brief, the morning one, was read alone, so counts from then on also hold what moved a call in the afternoon. Every
  calendar day up to yesterday is in the tally; one with no saved update, or no line in any, is named.
- An "open lesson" for the cost cap = a case lesson in the queue or an open live lesson; unresolved anchors and
  file targets do not count.
- Backticked lesson targets without `#` (`forecasters/alan-smith`, `sites/jackson`) point at a file, not a
  card: listed separately, not as unresolved anchors.

Usage:
  python3 pipeline/rules_check.py --main . --out /tmp/rules            (remote inputs read with `gh api`)
  python3 pipeline/rules_check.py --main . --out /tmp/rules --offline  (remote inputs absent unless given:)
      [--scorecard FILE] [--cells FILE] [--replay-dir DIR] [--today YYYY-MM-DD]
Exit 0 when the outputs are written (missing inputs included); 2 when a remote read fails for another
reason than "not found" (so the workflow does not publish a half-read result); 1 on bad arguments.
"""
import argparse, csv, hashlib, io, json, os, pathlib, re, subprocess, sys
from datetime import date, datetime, timedelta, timezone

REPO = "tefla1337/Storm-chaser"
LADDER = ["prior", "expert", "yours", "observed", "working", "trusted"]
RANK = {"prior": 0, "expert": 0, "yours": 0, "observed": 1, "working": 2, "trusted": 3}
ID_RE = r"[a-z]+-\d{4}-\d{2}-\d{2}"
OPEN_DAYS = 60
LIVE_RECHECK_ROWS = 20
# The first day an update makes no brief (Aybars, Dec 24 2026: DECISIONS.md). The one date this tally, brief_check.py and check_freshness.py's alert for a
# missed update go by. A file in live/briefs/ named for a day from here on is a standing note (brief_pointer.py), never a brief: brief_files() leaves it out.
NO_BRIEF_FROM = "2026-12-25"
SIZE = {"file": 300, "patterns": 15, "model-trust": 4, "decide": 60}


def brief_files(main):
    """Every brief, oldest first, as paths. The one place that says which files in live/briefs/ are briefs; every script that reads them asks here."""
    return sorted(p for p in pathlib.Path(main).glob("live/briefs/????-??-??.md") if p.stem < NO_BRIEF_FROM)


class RemoteError(Exception):
    pass


# ---------------------------------------------------------------- small helpers
def season_of(day):
    """'2025-12-24' -> '2025-26' (seasons run Jul 1 to Jun 30)."""
    y, m = int(day[:4]), int(day[5:7])
    start = y if m >= 7 else y - 1
    return f"{start}-{(start + 1) % 100:02d}"


def id_date(i):
    m = re.search(r"(\d{4}-\d{2}-\d{2})$", i)
    return m.group(1) if m else None


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def split_top(text, sep=";"):
    """Split on sep outside (), [] and backticks."""
    out, depth, tick, cur = [], 0, False, ""
    for ch in text:
        if ch == "`":
            tick = not tick
        elif not tick and ch in "([":
            depth += 1
        elif not tick and ch in ")]":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0 and not tick:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def front_matter(text):
    fm = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        for line in text[3:end].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.split("#", 1)[0].strip()
    return fm


def section(text, title_re):
    """Lines of the first `## ` section whose title matches title_re (up to the next `## `)."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = bool(re.match(title_re, line[3:].strip(), re.I))
            continue
        if inside:
            out.append(line)
    return out


def bullets(lines):
    """Join `- ` bullets with their indented continuation lines."""
    out = []
    for line in lines:
        if re.match(r"^- ", line):
            out.append(line[2:].strip())
        elif out and line.startswith(" ") and line.strip():
            out[-1] += " " + line.strip()
        elif not line.strip() or line.startswith("#"):
            if out and out[-1] is not None:
                out.append(None)
    return [b for b in out if b]


# ---------------------------------------------------------------- evidence files
class Evidence:
    """Which ids count: case files and verified live logs."""

    def __init__(self, main):
        self.main = main
        self.cases, self.live, self.unverified = {}, {}, set()
        cdir = os.path.join(main, "cases")
        for region in sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []:
            rdir = os.path.join(cdir, region)
            if not os.path.isdir(rdir):
                continue
            for f in sorted(os.listdir(rdir)):
                if f.endswith(".md") and re.fullmatch(ID_RE + r"\.md", f) and f.startswith(region + "-"):
                    self.cases[f[:-3]] = os.path.join(rdir, f)
        ldir = os.path.join(main, "live")
        for f in sorted(os.listdir(ldir)) if os.path.isdir(ldir) else []:
            if re.fullmatch(ID_RE + r"\.md", f):
                path = os.path.join(ldir, f)
                text = open(path, encoding="utf-8").read()
                fm = front_matter(text)
                if fm.get("verified", "").lower() == "yes":
                    self.live[f[:-3]] = {"path": path, "text": text, "fm": fm}
                else:
                    self.unverified.add(f[:-3])

    def counts(self, i):
        return i in self.cases or i in self.live

    def why_not(self, i):
        if i in self.unverified:
            return "live log not verified"
        return "no such case file or verified live log"


# ---------------------------------------------------------------- cards
TAG_RE = re.compile(r"\[(case|contradicted|backtest):([^\]]*)\]")


FIELD_RE = re.compile(r"\*\*([^*\n]+?):\*\*")


def fields(body):
    """[(name, text)] for each `**Name:**` field; a field runs to the next `**X:**` marker or the card's end."""
    ms = list(FIELD_RE.finditer(body))
    return [(m.group(1).strip(), body[m.end():ms[k + 1].start() if k + 1 < len(ms) else len(body)])
            for k, m in enumerate(ms)]


def counted_tags(body):
    """The tags the ladder counts: `[case:]` from the Evidence field, `[contradicted:]` from Against or Evidence,
    `[backtest:]` anywhere. Also returns how many `[case:]` tags sit outside Evidence (context, not counted)."""
    ev = "\n".join(t for n, t in fields(body) if n.lower() == "evidence")
    ag = "\n".join(t for n, t in fields(body) if n.lower() == "against")
    tags = [t for t in parse_tags(ev) if t["kind"] == "case"]
    tags += [t for t in parse_tags(ev + "\n" + ag) if t["kind"] == "contradicted"]
    tags += [t for t in parse_tags(body) if t["kind"] == "backtest"]
    outside = sum(1 for t in parse_tags(body) if t["kind"] == "case") - sum(1 for t in tags if t["kind"] == "case")
    return tags, outside


def parse_tags(body):
    tags = []
    for m in TAG_RE.finditer(body):
        kind, inner = m.group(1), " ".join(m.group(2).split())
        if kind == "backtest":
            cell = re.search(r"#([^\s;,\]]+)", inner)
            live = re.search(r";\s*live:\s*([^\]]+)$", inner)
            tags.append({"kind": kind, "text": " ".join(m.group(0).split()), "cell": cell.group(1) if cell else None,
                         "live": live.group(1).strip() if live else None})
            continue
        n = re.match(r"\s*(\d+)", inner)
        tags.append({"kind": kind, "text": " ".join(m.group(0).split()), "n": int(n.group(1)) if n else None,
                     "ids": re.findall(ID_RE, inner)})
    return tags


def status_of(body):
    m = re.search(r"\*\*Status:\*\*\s*(.*?)(?=\s{2,}\*\*|\s*\*\*[A-Z][a-z]+:\*\*|$)", body, re.M | re.S)
    raw = m.group(1).strip() if m else ""
    raw = raw.split("\n")[0].strip()
    outside = re.sub(r"\([^)]*\)?", " ", raw)
    words = re.findall(r"[a-z]+", outside.lower())
    ladder = [w for w in words if w in LADDER]
    first = ladder[0] if ladder else None
    by_eye = None
    if first is None:
        by_eye = "no ladder word in the status"
    elif len(ladder) > 1:
        by_eye = "two statuses"
    elif [w for w in words if w != first]:
        by_eye = "a qualifier outside parentheses"
    return raw, first, by_eye


def parse_cards(main):
    cards = []
    pdir = os.path.join(main, "playbook")
    for root, _, files in sorted(os.walk(pdir)):
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            path = os.path.join(root, f)
            rel = os.path.relpath(path, pdir)[:-3]
            lines = open(path, encoding="utf-8").read().splitlines()
            blocks, cur, fence, parent = [], None, False, None
            for n, line in enumerate(lines, 1):
                if line.startswith("```"):
                    fence = not fence
                m = None if fence else re.match(r"^(#{2,3}) (.+)$", line)
                if m:
                    if len(m.group(1)) == 2:
                        parent = m.group(2).strip()
                    cur = {"level": len(m.group(1)), "heading": m.group(2).strip(), "line": n, "body": [],
                           "section": parent if len(m.group(1)) == 3 else None}
                    blocks.append(cur)
                elif cur is not None:
                    cur["body"].append(line)
            for b in blocks:
                body = "\n".join(b["body"])
                if "**Status:**" not in body:
                    continue
                raw, stated, by_eye = status_of(body)
                tags, outside = counted_tags(body)
                if not by_eye and outside and not [t for t in tags if t["kind"] == "case"]:
                    by_eye = "case tags only outside **Evidence:** (not counted until they move there)"
                pm = re.match(r"^(P\d+)\b", b["heading"])
                anchor = pm.group(1) if (rel == "patterns" and pm) else b["heading"]
                ks = slug(b["heading"]) if not b["section"] else f"{slug(b['section'])}/{slug(b['heading'])}"
                cards.append({
                    "file": f"playbook/{rel}.md", "stem": rel, "heading": b["heading"], "line": b["line"],
                    "section": b["section"], "name": b["heading"] + (f" ({b['section']})" if b["section"] else ""),
                    "key": f"{rel}#{anchor if pm and rel == 'patterns' else ks}",
                    "status_text": raw, "stated": stated, "by_eye": by_eye, "body": body,
                    "body_lines": sum(1 for x in b["body"] if x.strip()), "tags": tags,
                    "uncounted_case_tags": outside})
    return cards


def own_level(card):
    if card["stated"] in ("prior", "expert", "yours"):
        return card["stated"]
    if "[yours]" in card["body"]:
        return "yours"
    if "[expert:" in card["body"]:
        return "expert"
    return "prior"


def ladder(card, ev):
    """Counts and earned level (REVIEW.md, ladder test). Also returns the card's tag errors."""
    errors, for_ids, against_ids = [], [], []
    for t in counted_tags(card["body"])[0]:
        if t["kind"] == "backtest":
            continue
        if t["n"] is None:
            errors.append(f"{t['text']}: no N")
        elif t["n"] != len(t["ids"]):
            errors.append(f"{t['text']}: N is {t['n']} but {len(t['ids'])} ids are listed")
        for i in t["ids"]:
            if not ev.counts(i):
                errors.append(f"`{i}`: {ev.why_not(i)}")
                continue
            target = for_ids if t["kind"] == "case" else against_ids
            if i not in target:
                target.append(i)
    for i in sorted(set(for_ids) & set(against_ids)):
        errors.append(f"`{i}` is both for and against")
    seasons = sorted({season_of(id_date(i)) for i in for_ids})
    nf, na = len(for_ids), len(against_ids)
    if nf >= 4 and len(seasons) >= 2 and 4 * na < nf:
        earned = "trusted"
    elif nf >= 2 and na == 0:
        earned = "working"
    elif nf >= 1:
        earned = "observed"
    else:
        earned = own_level(card)
    # The thresholds are entry conditions: an against blocks a promotion to working but does not by itself
    # demote. `held` is the highest level the card keeps: trusted while it meets trusted's bar, working while
    # for >= 2, observed while for >= 1.
    if earned == "trusted":
        held = "trusted"
    elif nf >= 2:
        held = "working"
    else:
        held = earned
    return {"for": for_ids, "against": against_ids, "seasons": seasons, "earned": earned, "held": held,
            "fingerprint": f"for{nf}-against{na}-seasons{len(seasons)}"}, errors


def lacks(target, c):
    nf, na, ns = len(c["for"]), len(c["against"]), len(c["seasons"])
    out = []
    if target == "observed":
        out.append("needs 1 counted case or verified live log")
    elif target == "working":
        if nf < 2:
            out.append(f"needs {2 - nf} more case(s)")
        if na:
            out.append(f"has {na} against (working needs none)")
    elif target == "trusted":
        if nf < 4:
            out.append(f"needs {4 - nf} more case(s)")
        if ns < 2:
            out.append(f"needs {2 - ns} more season(s)")
        if 4 * na >= nf:
            out.append(f"against {na} is not under a quarter of for {nf}")
    return "; ".join(out) or "nothing (passes)"


# ---------------------------------------------------------------- backtest cells
def truthy(v):
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def season_start(s):
    m = re.match(r"(\d{4})", s or "")
    return int(m.group(1)) if m else None


def cell_test(rows):
    """rows: dicts of one cell (seasons + pooled). Returns (passes, reason, detail). A cell whose rows are
    malformed (a season twice, two pooled rows, rows from more than one page commit or statistic) is "invalid":
    unknown evidence, neither a pass nor a failure (detail {"invalid": True})."""
    pooled = [r for r in rows if r.get("season", "").strip().lower() == "pooled"]
    per = [r for r in rows if r.get("season", "").strip().lower() != "pooled"]
    bad = []
    seen = [r.get("season", "").strip() for r in per]
    dup = sorted({s for s in seen if seen.count(s) > 1})
    if dup:
        bad.append("season(s) listed twice: " + ", ".join(dup))
    if len(pooled) > 1:
        bad.append(f"{len(pooled)} pooled rows")
    for col in ("page_commit", "statistic"):
        vals = {(r.get(col) or "").strip() for r in rows}
        if len(vals) > 1:
            bad.append(f"mixed {col}: " + ", ".join(sorted(vals)))
    if bad:
        return False, "invalid: " + "; ".join(bad) + " (unknown, not a failure)", {"invalid": True}
    if any((r.get("unit") or "").strip().lower() == "events" or not (r.get("site_days") or "").strip().isdigit()
           for r in rows):
        return False, "refused: counted by events, not site-days (ROADMAP §3 does not yet say how an event cell counts)", {"invalid": True}
    if not pooled:
        return False, "invalid: no pooled row (unknown, not a failure)", {"invalid": True}
    p = pooled[0]
    counting, neg = [], []
    for r in per:
        nbm = (r.get("nbm_patch_unchanged") or "").strip() != ""
        ok = int(r["site_days"]) >= 10 and int(r.get("blocks") or 0) >= 3
        if ok and nbm and (season_start(r["season"]) or 0) < 2022 and not truthy(r["nbm_patch_unchanged"]):
            ok = False
        if ok:
            counting.append(r["season"])
            if str(r.get("sign", "")).strip() in ("-1", "−1"):
                neg.append(r["season"])
    detail = {"pooled_site_days": int(p["site_days"]), "pooled_met": truthy(p.get("pooled_met")),
              "seasons_counting": counting, "against": neg}
    why = []
    if not truthy(p.get("pooled_met")):
        why.append("pooled cell does not meet the page's test")
    if int(p["site_days"]) < 20:
        why.append(f"pooled site-days {p['site_days']} (needs 20)")
    if len(counting) < 3:
        why.append(f"needs {3 - len(counting)} more season(s) counting")
    allowed = 0 if len(counting) < 5 else 1
    if len(counting) >= 3 and len(neg) > allowed:
        why.append(f"{len(neg)} counting season(s) point the other way (at most {allowed} with {len(counting)} counting)")
    return (not why), "; ".join(why) or "passes", detail


def fingerprint_cell(rows):
    h = hashlib.sha1()
    for r in sorted(rows, key=lambda r: r.get("season", "")):
        h.update("|".join(str(r.get(k, "")) for k in
                          ("season", "value", "site_days", "blocks", "sign", "pooled_met", "nbm_patch_unchanged")).encode())
    return h.hexdigest()[:10]


# ---------------------------------------------------------------- scorecard slices
def parse_slices(text):
    """Rows of the Slices table, or None when the scorecard has no such table."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        cols = [c.strip() for c in line.strip().strip("|").split("|")]
        if cols[:4] == ["Slice", "Rows", "Independent storms", "Status"]:
            out = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                c = [x.strip() for x in row.strip().strip("|").split("|")]
                rows = int(c[1]) if c[1].isdigit() else 0
                storms = int(c[2]) if c[2].isdigit() else 0
                out.append({"slice": c[0], "rows": rows, "storms": storms, "status": c[3]})
            return out
    return None


# ---------------------------------------------------------------- lesson queue
def case_lessons(ev, cards):
    by_anchor = {}
    for c in cards:
        by_anchor.setdefault(c["stem"].split("/")[-1], []).append(c)
    queue, unresolved, file_refs = [], [], []
    for cid, path in sorted(ev.cases.items()):
        text = open(path, encoding="utf-8").read()
        for b in bullets(section(text, r"Lessons\b")):
            m = re.match(r"^\**\s*(CONFIRMS|CONTRADICTS)\b", b)
            if not m:
                continue
            verb = m.group(1)
            for tok in re.findall(r"`([^`]+)`", b):
                if "#" in tok:
                    stem, x = tok.split("#", 1)
                    cand = by_anchor.get(stem.split("/")[-1], [])
                    hit = [c for c in cand if (stem.endswith("patterns") and re.match(rf"^{re.escape(x.strip())}\b", c["heading"]))
                           or c["heading"].strip().lower() == x.strip().lower()]
                    if not hit:
                        unresolved.append({"case": cid, "verb": verb, "anchor": tok, "why": "no card has this heading"})
                        continue
                    if any(cid in t.get("ids", []) for c in hit for t in c["tags"]):
                        continue
                    if len(hit) > 1:
                        unresolved.append({"case": cid, "verb": verb, "anchor": tok,
                                           "why": "heading names %d cards: %s" % (len(hit), "; ".join(c["name"] for c in hit))})
                        continue
                    card = hit[0]
                    queue.append({"case": cid, "verb": verb, "anchor": tok, "card": card["key"],
                                  "card_heading": card["name"]})
                elif re.fullmatch(r"(forecasters|sites)/[\w-]+|[\w-]+\.md", tok):
                    file_refs.append({"case": cid, "verb": verb, "target": tok})
    return queue, unresolved, file_refs


def live_lessons(ev, today):
    items = []
    for lid, log in sorted(ev.live.items()):
        end = re.findall(r"\d{4}-\d{2}-\d{2}", log["fm"].get("storm_window", ""))
        end = end[-1] if end else None
        for b in bullets(section(log["text"], r"Score and lessons")):
            if not re.match(r"^\**\s*Lessons\b", b):
                continue
            text = re.sub(r"^\**\s*Lessons[^:]*:\**\s*", "", b)
            for item in split_top(text):
                closed = bool(re.search(r"\[(filed|no change):", item))
                age = (today - date.fromisoformat(end)).days if end else None
                items.append({"log": lid, "item": item, "open": not closed, "storm_end": end, "age_days": age,
                              "over_60": (not closed) and age is not None and age > OPEN_DAYS})
    return items


def total_verdict(text):
    """hit / high / low when the Total line names one outcome ("inside" = hit); "mixed" when it names more than
    one (unresolved: one word cannot say whether a change helped); "unread" when it names none."""
    for b in bullets(section(text, r"Score and lessons")):
        if re.match(r"^\**\s*Total\b", b):
            words = re.findall(r"\b(hit|inside|high|low)\b", re.sub(r"^\**\s*Total[^:]*:\**", "", b), re.I)
            kinds = {"hit" if w.lower() == "inside" else w.lower() for w in words}
            return kinds.pop() if len(kinds) == 1 else ("mixed" if kinds else "unread")
    return "no Total line"


def body_of(text):
    """A log's text without its front matter."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        return text[end + 4:] if end >= 0 else text
    return text


def later_checks(main, ev, cards, today):
    path = os.path.join(main, "TODO.md")
    out = []
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        s = re.sub(r"^\s*(?:[-*]\s+)?(?:\[[ x]\]\s+)?", "", line.rstrip("\n"))
        if not s.startswith("Rules check:"):
            continue
        m = re.match(r"Rules check:\s*(.+?),\s*(\d{4}-\d{2}-\d{2}):(.*)$", s)
        if not m:
            out.append({"line": s, "due": False, "why": "could not read the card or date", "logs": []})
            continue
        name, made, rest = m.group(1).strip(), m.group(2), m.group(3)
        by = re.search(r"\bby (\d{4}-\d{2}-\d{2})", rest)
        by = by.group(1) if by else None
        pm = re.match(r"^(P\d+)\b", name)
        logs = []
        for lid, log in sorted(ev.live.items()):
            end = re.findall(r"\d{4}-\d{2}-\d{2}", log["fm"].get("storm_window", ""))
            if not end or end[-1] < made:
                continue
            # A pattern card matches by exact id in `patterns:` (P1 is not P10); any other card by its whole name
            # in the log's body. Impact: the log names the card in its body (the changed rule bore on the call);
            # otherwise the effect is unknown and the log's Total is not evidence about the change.
            body = body_of(log["text"])
            if pm:
                hit = pm.group(1) in re.findall(r"\bP\d+\b", log["fm"].get("patterns", ""))
                named = re.search(rf"(?<![\w#]){re.escape(pm.group(1))}(?!\d)", body) is not None
            else:
                named = hit = re.search(rf"(?<!\w){re.escape(name)}(?!\w)", body, re.I) is not None
            if hit:
                logs.append({"log": lid, "total": total_verdict(log["text"]),
                             "impact": "card named in the log" if named else "unknown (not named in the log)"})
        due_by_date = by is not None and by <= today.isoformat()
        due = due_by_date or len(logs) >= 3
        why = (f"date {by} passed" if due_by_date else f"{len(logs)} verified log(s) since {made}"
               + ("" if len(logs) >= 3 else f" (due at 3{', or on ' + by if by else ''})"))
        out.append({"line": s, "card": name, "made": made, "by": by, "due": due, "why": why, "logs": logs,
                    "note": "read by eye: compare the calls before and after the change against the same outcome; "
                            "a mixed or unread Total, or a log without impact, stays unresolved; only a shown "
                            "worsening adds [contradicted: …]"})
    return out


def declined(main):
    out = {}
    path = os.path.join(main, "DECISIONS.md")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.search(r"rules-declined:\s*(\S+)\s*@\s*(\S+?)[.)\s]*$", line.strip())
            if m:
                out.setdefault(m.group(1), set()).add(m.group(2))
    return out


def size_limits(main, cards):
    out = []
    pdir = os.path.join(main, "playbook")
    for root, _, files in sorted(os.walk(pdir)):
        for f in sorted(files):
            if f.endswith(".md"):
                p = os.path.join(root, f)
                n = sum(1 for _ in open(p, encoding="utf-8"))
                rel = "playbook/" + os.path.relpath(p, pdir)
                if n > SIZE["file"]:
                    out.append({"what": rel, "lines": n, "limit": SIZE["file"]})
                if rel == "playbook/decide.md" and n > SIZE["decide"]:
                    out.append({"what": rel + " (one page)", "lines": n, "limit": SIZE["decide"]})
    for c in cards:
        lim = SIZE.get(c["stem"]) if c["stem"] in ("patterns", "model-trust") else None
        if lim is not None and c["body_lines"] > lim:
            out.append({"what": f"{c['file']} \"{c['name']}\"", "lines": c["body_lines"], "limit": lim})
    return out


# ---------------------------------------------------------------- inputs that moved the call
# The fixed list (REVIEW.md, "Inputs that moved the call"): input -> case-insensitive aliases, matched as words.
# A name not in this list is not counted; the brief's line is kept in candidates.json for reading by eye.
MOVED_INPUTS = [
    ("NBM", [r"NBM", r"Blend", r"National Blend"]),
    ("Utah ensemble", [r"Utah ensemble", r"plumes?"]),
    ("RRFS", [r"RRFS"]),
    ("HRRR", [r"HRRR"]),
    ("NWS", [r"NWS", r"National Weather Service", r"Riverton", r"RIW", r"Grand Junction", r"GJT", r"Boulder",
             r"BOU", r"Pocatello", r"PIH"]),
    ("ECMWF", [r"ECMWF", r"ENS", r"IFS"]),
    ("GEFS/GFS", [r"GEFS", r"GFS"]),
    ("GEM/Canadian", [r"GEM", r"Canadian"]),
    ("Evan", [r"Evan", r"Thayer"]),
    ("Jim", [r"Jim", r"Steenburgh"]),
    ("Joel", [r"Joel", r"Gratz"]),
    ("Sam", [r"Sam", r"Collentine"]),
    ("Seth", [r"Seth", r"Linden"]),
    ("Alan", [r"Alan"]),
    ("OpenSnow", [r"OpenSnow"]),
    ("WeatherBell", [r"WeatherBell"]),
    ("SNOTEL", [r"SNOTEL"]),
    ("resort report", [r"resort reports?", r"snow reports?"]),
]
MOVED_RE = {name: re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(al) + r")(?![A-Za-z0-9])", re.I)
            for name, al in MOVED_INPUTS}
NOTHING_MOVED_RE = re.compile(r"^\W*(nothing|none|no change|held)\b", re.I)


def moved_inputs(text):
    """Listed inputs a "Moved the call" line names, in list order."""
    return [name for name, _ in MOVED_INPUTS if MOVED_RE[name].search(text)]


def moved_line(lines):
    """The words after the first "Moved the call:" that starts a line, or None."""
    for x in lines:
        x = re.sub(r"^[\s>*_-]*", "", x.rstrip("\n")).replace("**", "")
        if x.startswith("Moved the call:"):
            return x[len("Moved the call:"):].strip()
    return None


def saved_lines(main):
    """{day of the words: [each saved update's "Moved the call" line or None]}, from NO_BRIEF_FROM on."""
    udir, out = os.path.join(main, "live", "updates"), {}
    for f in sorted(os.listdir(udir)) if os.path.isdir(udir) else []:
        if not re.fullmatch(r"\d{4}-\d\d-\d\d-\d{4}\.json", f) or f[:10] < NO_BRIEF_FROM:
            continue
        try:
            u = json.load(open(os.path.join(udir, f), encoding="utf-8"))
            day, notes = u["written"], u["states"].get("notes") or ""
        except (ValueError, KeyError, TypeError, AttributeError):
            continue                                    # preflight.py names a file that doesn't open
        if day and day >= NO_BRIEF_FROM:
            out.setdefault(day, []).append(moved_line(notes.split("\n")))
    return out


def moved_the_call(main, today=None):
    """Per calendar month: days naming each listed input, days nothing moved, days without the line. One entry a day: its brief's, or
    from NO_BRIEF_FROM its saved updates' together. today: a day before it with neither is in the tally too."""
    briefs = {p.stem: p for p in brief_files(main)}
    saved, d = saved_lines(main), date.fromisoformat(NO_BRIEF_FROM)
    while today and d < today:
        saved.setdefault(d.isoformat(), [])
        d += timedelta(days=1)
    months = {}
    for name in sorted({*briefs, *saved}):
        mo = months.setdefault(name[:7], {"month": name[:7], "briefs": 0, "inputs": {}, "nothing_moved": 0,
                                          "no_line": 0, "no_listed_input": 0, "days": []})
        if name in briefs:
            mo["briefs"] += 1
            with open(briefs[name], encoding="utf-8") as fh:
                lines = [moved_line(fh)]
        else:
            mo["update_days"] = mo.get("update_days", 0) + bool(saved[name])
            lines = saved[name]
        lines = [x for x in lines if x is not None]
        day = {"date": name, "line": " | ".join(dict.fromkeys(lines)) if lines else None}
        moved = [x for x in lines if not NOTHING_MOVED_RE.match(x)]
        if name not in briefs and not saved[name]:
            mo["no_update"] = mo.get("no_update", 0) + 1
            day["state"] = "no saved update"
        elif not lines:
            mo["no_line"] += 1
            day["state"] = "no line"
        elif not moved:
            mo["nothing_moved"] += 1
            day["state"] = "nothing moved"
            day["inputs"] = []
        else:
            got = {n for x in moved for n in moved_inputs(x)}
            day["inputs"] = [n for n, _ in MOVED_INPUTS if n in got]
            for n in day["inputs"]:
                mo["inputs"][n] = mo["inputs"].get(n, 0) + 1
            day["state"] = "moved" if day["inputs"] else "no listed input named"
            if not day["inputs"]:
                mo["no_listed_input"] += 1
        mo["days"].append(day)
    for mo in months.values():
        mo["inputs"] = {n: mo["inputs"][n] for n, _ in MOVED_INPUTS if n in mo["inputs"]}
    return [months[k] for k in sorted(months)]


# ---------------------------------------------------------------- remote reads
def gh(args, raw=False):
    cmd = ["gh", "api"] + (["-H", "Accept: application/vnd.github.raw"] if raw else []) + args
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as e:
        raise RemoteError(f"gh api {args[0]}: {e}")
    if p.returncode != 0:
        if "HTTP 404" in p.stderr or '"status":"404"' in p.stdout:
            return None
        raise RemoteError(f"gh api {args[0]}: {p.stderr.strip()[:200]}")
    return p.stdout


def branch_sha(branch):
    out = gh([f"repos/{REPO}/commits/{branch}", "--jq", ".sha"])
    return out.strip() if out else None


def read_inputs(a):
    """Returns ({name: text or None}, {source: commit or path}, replay names or None)."""
    srcs, texts, replay = {}, {}, None
    if a.offline:
        for name, path in (("scorecard", a.scorecard), ("cells", a.cells)):
            texts[name] = open(path, encoding="utf-8").read() if path and os.path.exists(path) else None
            srcs[name] = f"local file {path}" if path else "not given (offline)"
        if a.replay_dir and os.path.isdir(a.replay_dir):
            replay = sorted(x for x in os.listdir(a.replay_dir) if not x.startswith("."))
        srcs["replay"] = f"local folder {a.replay_dir}" if a.replay_dir else "not given (offline)"
        texts["titles"] = open(a.pr_titles, encoding="utf-8").read().splitlines() if a.pr_titles else None
        srcs["pull requests"] = f"local file {a.pr_titles}" if a.pr_titles else "not given (offline)"
        return texts, srcs, replay
    obs = branch_sha("obs")
    rd = branch_sha("research-data")
    srcs["scorecard"] = f"obs @ {obs}" if obs else "obs branch not there"
    srcs["cells"] = srcs["replay"] = f"research-data @ {rd}" if rd else "research-data branch not there"
    texts["scorecard"] = gh([f"repos/{REPO}/contents/latest/scorecard.md?ref={obs}"], raw=True) if obs else None
    texts["cells"] = gh([f"repos/{REPO}/contents/findings/cells.csv?ref={rd}"], raw=True) if rd else None
    if rd:
        out = gh([f"repos/{REPO}/contents/replay?ref={rd}", "--jq", ".[] | .name"])
        replay = sorted(out.splitlines()) if out is not None else None
    out = gh([f"repos/{REPO}/pulls?state=all&per_page=100", "--jq", ".[].title"])
    texts["titles"] = out.splitlines() if out is not None else None
    srcs["pull requests"] = "GitHub, latest 100 (any state)"
    return texts, srcs, replay


def main_sha(main):
    try:
        return subprocess.run(["git", "-C", main, "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown (not a git checkout)"


# ---------------------------------------------------------------- the run
def run(a):
    today = date.fromisoformat(a.today) if a.today else datetime.now(timezone.utc).date()
    ev = Evidence(a.main)
    cards = parse_cards(a.main)
    texts, srcs, replay = read_inputs(a)
    srcs = {"main": f"{main_sha(a.main)}", **srcs}
    decl = declined(a.main)

    # backtest cells
    cells = None
    if texts.get("cells") is not None:
        cells = {}
        for r in csv.DictReader(io.StringIO(texts["cells"])):
            cells.setdefault(r["cell"], []).append(r)
    cell_results = {k: cell_test(v) for k, v in (cells or {}).items()}

    # slices
    slices = parse_slices(texts["scorecard"]) if texts.get("scorecard") is not None else None

    passing, tried, tag_errors, by_eye, rechecks = [], [], [], [], []
    cited = {}
    for c in cards:
        lad, errs = ladder(c, ev)
        c["_ladder"] = lad
        for e in errs:
            tag_errors.append({"card": c["key"], "heading": c["name"], "file": c["file"], "error": e})
        bts = [t for t in c["tags"] if t["kind"] == "backtest"]
        for t in bts:
            if t["cell"]:
                cited.setdefault(t["cell"], []).append(c["key"])
        if c["by_eye"]:
            by_eye.append({"card": c["key"], "heading": c["name"], "file": c["file"],
                           "status": c["status_text"], "why": c["by_eye"]})
            continue
        base = {"card": c["key"], "heading": c["name"], "file": c["file"], "stated": c["stated"],
                "earned": lad["earned"], "for": lad["for"], "against": lad["against"], "seasons": lad["seasons"],
                "fingerprint": lad["fingerprint"]}
        # Each cited cell is pass, fail (a valid cell that fails the test) or unknown (no cells.csv, no #cell id,
        # not in the file, or invalid rows). Unknown evidence never changes a status.
        cell_pass, cell_fail, cell_unknown = [], [], []
        for t in bts:
            res = cell_results.get(t["cell"]) if t["cell"] else None
            if res is None or res[2].get("invalid"):
                cell_unknown.append(t["cell"] or t["text"])
            else:
                (cell_pass if res[0] else cell_fail).append(t["cell"])
        held = RANK[lad["held"]] < RANK["working"] and cell_pass
        floor = max(RANK[lad["held"]], RANK["working"] if cell_pass else 0)
        nf, na = len(lad["for"]), len(lad["against"])
        # One disposition per card, held while its tags are in error: rewrite-or-demote, else demote, else promote.
        disp = None
        if errs:
            tried.append(dict(base, kind="held", key=f"held:{c['key']}", to=c["stated"],
                              lacks="tag error(s) listed below: no status change until the evidence is valid"))
        elif na >= nf >= 1:
            disp = dict(base, kind="rewrite-or-demote", key=f"rewrite-or-demote:{c['key']}", to=None)
        elif c["stated"] in ("working", "trusted") and floor < RANK[c["stated"]]:
            if cell_unknown and not cell_pass and not cell_fail:
                tried.append(dict(base, kind="demote", key=f"demote:{c['key']}", to=lad["held"],
                                  lacks="cited cell(s) unknown (" + ", ".join(cell_unknown) + "): no demote until a "
                                        "cell is read and fails"))
            else:
                to = "working" if cell_pass else lad["held"]
                note = ("passing cell(s) hold it at working: " + ", ".join(cell_pass) if cell_pass else
                        "cited cell(s) fail: " + "; ".join(f"{x}: {cell_results[x][1]}" for x in cell_fail)
                        if cell_fail else "")
                if cell_fail and cell_unknown:
                    note += "; also cited, unknown: " + ", ".join(cell_unknown)
                fp = lad["fingerprint"] + "".join(f"-{x}:{fingerprint_cell(cells[x])}" for x in cell_pass + cell_fail)
                disp = dict(base, kind="demote", key=f"demote:{c['key']}", to=to, note=note, fingerprint=fp)
        elif RANK[lad["earned"]] > RANK[c["stated"]]:
            disp = dict(base, kind="promote", key=f"promote:{c['key']}", to=lad["earned"])
        elif RANK[c["stated"]] < RANK["trusted"]:
            nxt = [l for l in ("observed", "working", "trusted") if RANK[l] > RANK[c["stated"]]][0]
            tried.append(dict(base, kind="promote", key=f"promote:{c['key']}", to=nxt, lacks=lacks(nxt, lad)))
        if disp:
            passing.append(disp)
        # the live recheck of a card held at working by a passing cell
        if held and c["stated"] == "working":
            for t in bts:
                if t["cell"] not in cell_pass:
                    continue
                live = t["live"]
                r = {"card": c["key"], "heading": c["name"], "cell": t["cell"], "live": live}
                if not live or live.lower() == "none":
                    r["state"] = "no live slice: stays working and says so on the card"
                elif slices is None:
                    r["state"] = "scorecard has no Slices table yet"
                else:
                    s = [x for x in slices if x["slice"].lower() == live.lower()]
                    if not s:
                        r["state"] = f"slice \"{live}\" not on the scorecard"
                    elif s[0]["rows"] >= LIVE_RECHECK_ROWS:
                        # A check, not a candidate: the slice is contrary evidence only if it measures the same
                        # population, statistic, direction and units as the cell; else the card stays working.
                        r["state"] = (f"{s[0]['rows']} rows (20+), listed only: a drop needs a reviewed slice test "
                                      f"(none yet) and a slice with the cell's population, statistic, direction and "
                                      f"units pointing the other way; until then it stays working")
                        r["due"] = True
                    else:
                        r["state"] = f"{s[0]['rows']} rows (recheck at 20)"
                rechecks.append(r)

    # uncited passing cells
    cell_rows = []
    for cell, (ok, why, det) in sorted(cell_results.items()):
        cell_rows.append({"cell": cell, "passes": ok, "why": why, "cited_by": cited.get(cell, []), **det})
        fp = fingerprint_cell(cells[cell])
        if ok and cell not in cited:
            passing.append({"kind": "new-or-changed-card", "key": f"new-card:{cell}", "cell": cell, "to": "working",
                            "fingerprint": fp, "card": None, "heading": None,
                            "note": f"passing cell no card cites; per-season rows in cells.csv ({det.get('seasons_counting')})"})
        elif not ok and cell not in cited:
            tried.append({"kind": "new-or-changed-card", "key": f"new-card:{cell}", "cell": cell, "fingerprint": fp,
                          "lacks": why, "card": None, "heading": None})
    unread_cells = [{"card": c["key"], "heading": c["name"], "tag": t["text"], "cell": t["cell"]}
                    for c in cards for t in c["tags"] if t["kind"] == "backtest"
                    and (cells is None or not t["cell"] or t["cell"] not in cell_results)]

    # declined
    skipped, kept = [], []
    for p in passing:
        fps = decl.get(p["key"], set())
        if p["fingerprint"] in fps:
            skipped.append(p)
        else:
            if fps:
                p["note"] = (p.get("note", "") + f" (declined before at {', '.join(sorted(fps))}; evidence changed)").strip()
            kept.append(p)
    recheck_due = [x for x in rechecks if x.get("due")]

    queue, unresolved, file_refs = case_lessons(ev, cards)
    lessons = live_lessons(ev, today)
    checks = later_checks(a.main, ev, cards, today)
    sizes = size_limits(a.main, cards)
    reading = first_reading(slices, texts.get("titles"))
    moved = moved_the_call(a.main, today)

    # cost cap: the monthly Claude task stops without a PR when this is false
    open_live = [x for x in lessons if x["open"]]
    due = [x for x in checks if x["due"]]
    why = [f"{n} {what}" for n, what in ((len(kept), "passing candidate(s)"), (len(tag_errors), "tag error(s)"),
                                         (len(queue), "case lesson(s) in the queue"),
                                         (len(open_live), "open live lesson(s)"), (len(due), "due later check(s)")) if n]

    result = {
        "action_needed": bool(why),
        "action_reason": "; ".join(why) if why else
        "no passing candidate, no tag error, no open lesson and no due later check",
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "today": today.isoformat(),
        "read": srcs, "spec": "pipeline/REVIEW.md, Monthly rules run: findings to rules",
        "top": {"lessons_open_over_60_days": [x for x in lessons if x["over_60"]],
                "later_checks_due": [x for x in checks if x["due"]]},
        "candidates": kept, "tag_errors": tag_errors, "by_eye": by_eye, "size_limits": sizes,
        "lesson_queue": {"case_lessons": queue, "unresolved_anchors": unresolved, "file_targets": file_refs,
                         "live_lessons_open": [x for x in lessons if x["open"]],
                         "live_lessons_closed": [x for x in lessons if not x["open"]]},
        "later_checks": checks,
        "backtest": {"cells_csv": "read" if cells is not None else "not there yet", "cells": cell_rows,
                     "cited_but_unread": unread_cells, "live_recheck": rechecks, "live_recheck_due": recheck_due},
        "slices": {"table": "not there yet" if texts.get("scorecard") is None else
                   ("absent (PR 51 not merged yet)" if slices is None else "read"),
                   "rows": slices or []},
        "first_reading": reading["state"], "first_reading_why": reading["why"],
        "replay": {"listing": "not there yet" if replay is None else "read", "count": len(replay or []),
                   "entries": replay or [], "note": "description only until research/PLAN.md §7 fixes a test"},
        "moved_the_call": {"note": "description only, never a candidate; inputs from the script's fixed list "
                                   "(MOVED_INPUTS); a name not on it is not counted", "months": moved},
        "tried_not_passing": tried, "declined_skipped": skipped,
    }
    write(a.out, result)
    # This month's snapshot: written once by the first run on/after the 8th and never rewritten. The monthly
    # task and the alarm both read YYYY-MM/; anything that arrives later waits for next month's snapshot.
    snap = os.path.join(a.out, f"{today:%Y-%m}")
    if today.day >= MONTHLY_FROM_DAY and not os.path.exists(os.path.join(snap, "candidates.json")):
        write(snap, dict(result, snapshot=f"{today:%Y-%m}"))
    return result


MONTHLY_FROM_DAY = 8  # the dispatch on the 8th; the PR task on the 10th reads that month's snapshot


def write(folder, result):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "candidates.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    with open(os.path.join(folder, "candidates.md"), "w", encoding="utf-8") as f:
        f.write(render(result))


SIX_RE = re.compile(r"(?<![\d.])6(?:\.0)?\s*(?:\"|″|in\b)\s*\+")
FIRST_READING_PR = "First reading: scorecard slices"


def first_reading(slices, titles):
    """PR 51's trigger, separate from action_needed: "done" once a PR titled `… First reading: scorecard slices`
    exists (any state), else "due" when the 6"+ slice (no other) is at reading size, else "not due". January's
    counts-only look and the Apr 30 2027 fallback are TODO.md item B's dated actions, done by hand."""
    if titles is not None and any(FIRST_READING_PR in t for t in titles):
        return {"state": "done", "why": f"a \"{FIRST_READING_PR}\" PR exists"}
    six = [x for x in (slices or []) if SIX_RE.search(x["slice"])]
    if six and six[0]["status"] == "reading size":
        return {"state": "due", "why": f"{six[0]['slice']} at reading size ({six[0]['rows']} rows, {six[0]['storms']} "
                                       f"independent storms)" + ("" if titles is not None else "; PR titles not read")}
    why = ("no Slices table" if slices is None else "no 6\"+ slice on the scorecard" if not six else
           f"{six[0]['slice']}: {six[0]['rows']} rows, {six[0]['storms']} storms, {six[0]['status']}")
    return {"state": "not due", "why": why}


def ids(xs):
    return ", ".join(xs) if xs else "none"


def render(r):
    o = ["# Rules check: candidates", "",
         f"Action needed: {'yes' if r['action_needed'] else 'no'} ({r['action_reason']}).",
         f"First reading: {r['first_reading']} ({r['first_reading_why']}; its own PR, \"[SC review] ChatGPT: "
         f"{FIRST_READING_PR}\", never in the rules PR).", "",
         f"Generated {r['generated']} (today {r['today']}) by `pipeline/rules_check.py`; rules and definitions: "
         f"`{r['spec']}`. Nothing here changes a card; the monthly PR does, on Aybars's yes.", "", "Read at:"]
    o += [f"- {k}: {v}" for k, v in r["read"].items()]
    top = r["top"]
    o += ["", "## First: old lessons and due later checks"]
    if not top["lessons_open_over_60_days"] and not top["later_checks_due"]:
        o.append("Nothing open over 60 days; no later check due.")
    for x in top["lessons_open_over_60_days"]:
        o.append(f"- OPEN {x['age_days']} days: `{x['log']}`: {x['item']}")
    for x in top["later_checks_due"]:
        o.append(f"- DUE later check: {x['line']} ({x['why']}; Totals: "
                 + (", ".join(f"{l['log']} {l['total']} [impact: {l['impact']}]" for l in x['logs']) or "none")
                 + f"). {x['note']}")
    o += ["", "## Candidates that pass"]
    if not r["candidates"]:
        o.append("None.")
    for c in r["candidates"]:
        what = f"\"{c['heading']}\" (`{c['file']}`)" if c.get("heading") else f"cell `{c.get('cell')}`"
        line = f"- **{c['kind']}** {what}"
        if c.get("stated"):
            line += f": stated {c['stated']}, earned {c['earned']}"
        if c.get("to"):
            line += f" → {c['to']}"
        if c.get("for") is not None:
            line += (f". For {len(c['for'])} ({ids(c['for'])}); against {len(c['against'])} ({ids(c['against'])}); "
                     f"seasons {len(c['seasons'])} ({ids(c['seasons'])})")
        if c.get("note"):
            line += f". {c['note']}"
        line += f". Key `{c['key']}` @ `{c['fingerprint']}`"
        o.append(line)
    o += ["", "## Tag errors (fixed in the PR; not rule changes)"]
    o += [f"- \"{x['heading']}\" (`{x['file']}`): {x['error']}" for x in r["tag_errors"]] or ["None."]
    o += ["", "## By-eye cards (status not tested)"]
    o += [f"- \"{x['heading']}\" (`{x['file']}`): status \"{x['status']}\" ({x['why']})" for x in r["by_eye"]] or ["None."]
    o += ["", "## Size limits (ROADMAP §3)"]
    o += [f"- {x['what']}: {x['lines']} lines (limit {x['limit']})" for x in r["size_limits"]] or ["All within limits."]
    q = r["lesson_queue"]
    o += ["", "## Lesson queue", "", "Case lessons a card does not cite (uncounted evidence; add the id to the card's tag):"]
    o += [f"- `{x['case']}` {x['verb']} `{x['anchor']}` → \"{x['card_heading']}\"" for x in q["case_lessons"]] or ["- None."]
    o += ["", "Unresolved anchors (fix by hand):"]
    o += [f"- `{x['case']}` {x['verb']} `{x['anchor']}`: {x['why']}" for x in q["unresolved_anchors"]] or ["- None."]
    o += ["", f"Lessons that name a file, not a card (forecaster or site notes; not counted): {len(q['file_targets'])}"
          + (" (" + "; ".join(f"{x['case']} → {x['target']}" for x in q["file_targets"]) + ")" if q["file_targets"] else ""),
          "", "Live lessons open (no `[filed: …]` or `[no change: …]`):"]
    o += [f"- `{x['log']}` (storm ended {x['storm_end']}, {x['age_days']} days): {x['item']}" for x in q["live_lessons_open"]] or ["- None."]
    o.append(f"\nLive lessons closed: {len(q['live_lessons_closed'])}.")
    o += ["", "Later checks (`TODO.md` `Rules check:` lines):"]
    o += [f"- {'DUE' if x['due'] else 'not due'}: {x['line']} ({x['why']})" for x in r["later_checks"]] or ["- None."]
    b = r["backtest"]
    o += ["", "## Backtest cells"]
    if b["cells_csv"] != "read":
        o.append("No cells.csv yet (`research-data` `findings/cells.csv`): no cell can be tested.")
    for x in b["cells"]:
        o.append(f"- `{x['cell']}`: {'PASSES' if x['passes'] else 'does not pass'} ({x['why']}); cited by "
                 f"{ids(x['cited_by'])}")
    if b["cited_but_unread"]:
        o.append("\nCells cited by cards that cannot be read (no cells.csv, no `#cell` id in the tag, or not in the file):")
        o += [f"- \"{x['heading']}\": {x['tag']}" for x in b["cited_but_unread"]]
    if b["live_recheck"]:
        o.append("\nLive recheck of backtest-held cards:")
        o += [f"- \"{x['heading']}\" (cell `{x['cell']}`, live slice {x['live'] or 'none'}): {x['state']}"
              for x in b["live_recheck"]]
    s = r["slices"]
    o += ["", "## Slices (obs `latest/scorecard.md`)"]
    if s["table"] == "not there yet":
        o.append("Scorecard not there yet.")
    elif s["table"] != "read":
        o.append("No Slices table on the scorecard (PR 51 not merged yet).")
    else:
        o += [f"- {x['slice']}: {x['rows']} rows, {x['storms']} independent storms, {x['status']}" for x in s["rows"]]
        o.append("Slices are descriptions; no slice changes a card.")
    rp = r["replay"]
    o += ["", "## Replay (`research-data` `replay/`, description only)"]
    o.append("Not there yet." if rp["listing"] != "read" else f"{rp['count']} entries: " + (", ".join(rp["entries"]) or "none") + ". Never a candidate.")
    o += ["", "## Inputs that moved the call (`live/briefs/`, description only, never a candidate)"]
    if not r["moved_the_call"]["months"]:
        o.append("No briefs yet.")
    for mo in r["moved_the_call"]["months"]:
        named = ", ".join(f"{n} {k}" for n, k in mo["inputs"].items()) or "none"
        count = f"{mo['briefs']} brief(s)" + (f", {mo['update_days']} day(s) of saved updates" if "update_days" in mo else "")
        o.append(f"- {mo['month']} ({count}): {named}. Nothing moved: {mo['nothing_moved']} day(s)"
                 + (f"; no listed input named: {mo['no_listed_input']}" if mo["no_listed_input"] else "")
                 + (f"; no \"Moved the call\" line: {mo['no_line']}" if mo["no_line"] else "")
                 + (f"; no saved update: {mo['no_update']}" if mo.get("no_update") else "") + ".")
        lost = [x["date"][5:] for x in mo["days"] if x["date"] >= NO_BRIEF_FROM and x["line"] is None]
        if lost:
            o.append(f"  **{len(lost)} day(s) can't be counted, no line to read:** {', '.join(lost)}.")
    o.append("Counts are briefs naming the input on their \"Moved the call\" line (fixed list in the script; other "
             "names are not counted).")
    if any("update_days" in mo for mo in r["moved_the_call"]["months"]):
        o.append(f"From {NO_BRIEF_FROM} a day is read from `live/updates/`: one count a day, its morning and afternoon "
                 "lines together. The briefs' counts hold the 10 am line only, so don't compare the two month by month.")
    o += ["", "## Tried, not passing"]
    for t in r["tried_not_passing"]:
        what = f"\"{t['heading']}\"" if t.get("heading") else f"cell `{t.get('cell')}`"
        extra = f" (stated {t['stated']}; for {len(t['for'])}, against {len(t['against'])}, seasons {len(t['seasons'])})" if t.get("stated") else ""
        o.append(f"- {t['kind']} {what} → {t.get('to', 'working')}{extra}: {t['lacks']}")
    if not r["tried_not_passing"]:
        o.append("None.")
    o += ["", "## Declined, skipped (`DECISIONS.md` `rules-declined:`; back when the fingerprint changes)"]
    o += [f"- `{x['key']}` @ `{x['fingerprint']}`" for x in r["declined_skipped"]] or ["None."]
    return "\n".join(o) + "\n"


def cli(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--main", required=True, help="main checkout (playbook/, cases/, live/, DECISIONS.md, TODO.md)")
    p.add_argument("--out", required=True, help="folder for candidates.md and candidates.json")
    p.add_argument("--offline", action="store_true", help="no gh reads; remote inputs only from the flags below")
    p.add_argument("--scorecard", help="local obs latest/scorecard.md (with --offline)")
    p.add_argument("--cells", help="local research-data findings/cells.csv (with --offline)")
    p.add_argument("--replay-dir", help="local research-data replay/ folder (with --offline)")
    p.add_argument("--pr-titles", help="local file of PR titles, one per line (with --offline)")
    p.add_argument("--today", help="YYYY-MM-DD (default: today, UTC)")
    a = p.parse_args(argv)
    if not os.path.isdir(os.path.join(a.main, "playbook")):
        print(f"rules_check: {a.main} has no playbook/", file=sys.stderr)
        return 1
    try:
        r = run(a)
    except RemoteError as e:
        print(f"rules_check: remote read failed: {e}", file=sys.stderr)
        return 2
    print(f"rules_check: {len(r['candidates'])} candidate(s), {len(r['tag_errors'])} tag error(s); wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(cli())
