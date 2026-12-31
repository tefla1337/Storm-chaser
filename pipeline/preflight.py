#!/usr/bin/env python3
"""Can everything that reads today's live files still read them? Run by the scan right before it pushes (pipeline/SCAN.md, Write step 7).

Usage: python3 pipeline/preflight.py [--main DIR] [--base DIR] [--now 2026-12-23T18:00Z]
--base: main without this change; only what DIR doesn't have already is named (.github/workflows/live.yml, on a pull request that edits live/).
Repo files only: no network, writes nothing, a few seconds. One line per problem: the file, the line, what is wrong and how to write
it; a crash of this script itself is one such line too. Exits 1 if there is any, else 0. A problem means: fix that line. It is never a
reason to hold an update back.

brief_check.py asks whether a step was skipped; this asks whether what was written can be read. It holds every check on live content
that used to sit in the tests (rule: pipeline/README.md, "Tests and live content"), so an odd line shows up here, for the run that
wrote it, and not as a red X on somebody's code:
- the newest brief, until live/states.md is the newer of the two: every "On the radar" bullet becomes a row in the app, with no word lost;
- live/states.md, where there is one: its three states, then Notes; headings and parts as app_data.py's own reader takes them; "Ahead" bullets
  as in the brief;
- live/forecasts.csv, decisions.csv, timing.csv, reported.csv, reported_check.csv, setup_reads.csv, lookbacks.csv, considering.csv, before_posts.csv, experts.csv: columns, dates, numbers, labels, and
  each reader's own refusals; no forecast row of today with a label the scorer won't grade; no value with a space around it, no log that lost its rows;
  no base of today that rose far more than its new snow (base_jumps);
- live/updates/: every kept update opens;
- the picture draws and the app's data builds from our files (a missing model source is not our line, so it is not named);
- the scorer and the monthly rules check run through; the inches SCAN.md's live-trip test points at are in playbook/chase-rules.md.
.github/workflows/freshness.yml runs it once a day on main, so a run that skipped it is seen.
"""
import argparse
import collections
import contextlib
import csv
import datetime as dt
import io
import json
import pathlib
import re
import sys
import tempfile
import xml.dom.minidom
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def cut(x):
    """A problem as one line; a long one keeps its start (the file and line) and its end (how to write it)."""
    x = " ".join(x.split())
    return x if len(x) <= 600 else f"{x[:380]} ... {x[-200:]}"


if __name__ == "__main__":          # set before our own modules load, so one that can't be imported is a line too, not a traceback
    sys.excepthook = lambda kind, e, tb: print("FIX:", cut(f"preflight itself stopped ({kind.__name__}: {e}), so no live file was checked."),
                                               "Name it in Data gaps and push all the same.")
import app_data as ad  # noqa: E402
import band_score as bs  # noqa: E402
import brief_pointer  # noqa: E402
import brief_visual as bv  # noqa: E402
import log_answer  # noqa: E402
import considering as considering_py  # noqa: E402
import before_posts as before_posts_py  # noqa: E402
import lookbacks as lookbacks_py  # noqa: E402
import nws_rows  # noqa: E402
import rules_check  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402

COLUMNS = {
    "forecasts": sf.FIELDS + sf.SNOW_FIELDS + list(sf.PW) + sf.VERSION_FIELDS,
    "decisions": log_answer.COLS,
    "timing": "issued,site,ski_day,to_report,before_chair,lift_hours,after_close,basis,method,writer".split(","),
    "reported": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close".split(","),
    "setup_reads": "issued,time,site,snow_from,snow_to,number,lean,sure,why,writer".split(","),
    "lookbacks": lookbacks_py.COLUMNS.split(","),
    "considering": considering_py.COLUMNS.split(","),
    "before_posts": before_posts_py.COLUMNS.split(","),
    "stakes": "morning,resort,read_at,low,high,since,writer,note".split(","),
    "reported_check": "checked,morning,resort,row_24h,page,page_24h,result,writer,note".split(","),
    "experts": ("issued_utc,read_utc,scan,source,author,region,url,ref,summary,quote,site,stake,window_from,window_to,window_stated,"
                "snow_lo,snow_hi,snow_ml,water_lo,water_hi,snow_level_ft,timing,confidence,note").split(",")}
RADAR = "write it `- **Tue 12/29 · Colorado (Tier 3): GO.** what's needed`: date, ` · `, place and call, all inside one bold"
FREE = ("summary", "quote", "note", "confidence", "why")          # columns of plain words
STAKES = {x["slug"]: x.get("since_close", "") for xs in ad.REPORTS.values() for x in xs}


def table(main, name):
    """(rows as [(line number, {column: stripped text})], problems) of live/<name>.csv: its columns, every row's field count, and values with
    a space around them, which the app reads as another word. Columns added later left older rows short, so a row may be short only above
    the first full one. A wrong header, a bad byte or an open quote is named and the other lines are still read, so it hides nothing below it."""
    path, want = main / "live" / f"{name}.csv", COLUMNS[name]
    at = f"live/{name}.csv"
    every = list(enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1))
    lines = [(n, x) for n, x in every if x.strip() and not x.startswith("#")]
    rows, full = [], name == "experts"
    bad = [f"{at} line {n}: a character that is not UTF-8 text, shown here as \\ufffd: {x[:60]!a}; type it again" for n, x in every if "\ufffd" in x]
    if not lines or lines[0][1].split(",") != want:
        bad.append(f"{at} line {lines[0][0] if lines else 1}: the header must be exactly {','.join(want)}")
    for n, x in lines[1:]:
        try:
            r = next(csv.reader([x], strict=True))
        except csv.Error as e:
            bad.append(f"{at} line {n}: a quote that is not closed on its line, or closed too early ({e}); write the row on one line with Python's csv module")
            continue
        if len(r) > len(want) or (full and len(r) < len(want)):
            bad.append(f"{at} line {n}: {len(r)} fields, want {len(want)}: a comma inside a field, or an empty one left out (write rows with Python's csv module)")
            continue
        full = full or len(r) == len(want)
        bad += [f"{at} line {n}: {k} {v!r} has a space before or after it; take it out" for k, v in zip(want, r) if v != v.strip() and k not in FREE]
        rows.append((n, dict.fromkeys(want, "") | {k: v.strip() for k, v in zip(want, r)}))
    if not rows and not bad and name not in ("timing", "stakes", "setup_reads", "lookbacks", "considering", "before_posts"):          # no row of either had been logged by Dec 23 2026
        bad.append(f"{at}: no rows left under the header; it only ever grows, so restore it (git log -- {at})")
    return rows, bad


def is_day(s):
    try:
        return dt.date.fromisoformat(s).isoformat() == s
    except ValueError:
        return False


def not_number(r, keys):
    """"snow_ml '9 in'" for each filled field that is no number."""
    return [f"{k} {r[k]!r}" for k in keys if r[k] and sf.num(r[k]) is None]


# ------------------------------------------------------------------ the brief and the states
def headings(main):
    """The section headings of live/states.md, in order; [] without the file."""
    p = main / "live" / "states.md"
    return [h for h in ad.sections(p.read_text(encoding="utf-8")) if h] if p.exists() else []


def brief_done(main):
    """live/states.md or live/overview.md has a section dated after the newest brief: the brief has stopped (after Dec 24 2026), so its old lines are nobody's to fix."""
    day = max((p.stem for p in rules_check.brief_files(main)), default="")
    return any(d > day for d, _ in ad.dated(main))


def radar(main):
    if brief_done(main):
        return []
    path = max(rules_check.brief_files(main), default=None)
    if not path:
        return ["live/briefs: no brief to read"]
    at = f"live/briefs/{path.name}, \"On the radar\""
    text = ad.sections(path.read_text(encoding="utf-8")).get("On the radar", "")
    if path.stem == "2026-12-23":          # one bullet from before this check; that brief is not edited
        text = re.sub(r"^- \*\*Chrome check:\*\*.*\n?", "", text, flags=re.M)
    if text.strip() == "- Nothing ahead.":          # as the last briefs had it on a quiet day
        return []
    return bullets(at, text) if text else [f"{at}: the section is missing or empty; {RADAR}"]


STATES = ["Colorado", "Utah", "Wyoming", "Notes"]
STATE = "write `## Colorado (YYYY-MM-DD)` in the overnight update, `## Colorado (YYYY-MM-DD, morning)` in the morning one, `## Colorado (YYYY-MM-DD, afternoon)` in the afternoon one"


def read_states(main, now):
    """({state: its "Ahead" bullets}, [what can't be placed]) by app_data.states(), the app's own reader."""
    today = now.astimezone(ad.MT).date()
    got = ad.states(main, today, ad.written_day(main, today))
    return {r["name"]: got.get(k, {}).get("ahead", "") for k, r in ad.REGIONS.items()}, got.get("odd", [])


def states(main, now):
    at, heads = "live/states.md", [h.split(" (")[0] for h in headings(main)]
    if not (main / "live" / "states.md").exists():
        return []
    ahead, odd = read_states(main, now)
    out = [f"{at}: the app can't place {x!r}, or its date isn't the newest; {STATE}, and only the parts app_data.py knows" for x in odd]
    if heads != STATES and not odd:
        out.append(f"{at}: its sections are {', '.join(heads) or 'missing'}; want {', '.join(STATES)}, each once and in that order")
    return out + [x for k in STATES[:3] if ahead.get(k, "").strip() for x in bullets(f"{at}, {k}, \"Ahead\"", ahead[k])]


def bullets(at, text):
    """What the app can't make rows of, or would lose, in a list of dates to watch."""
    out, words = [], lambda t: set(re.findall(r"[\w'’~–/°]+", t))
    first, *bullets = re.split(r"^- ", text, flags=re.M)
    if first.strip():
        out.append(f"{at}: words before the first bullet ({first.strip()[:60]!r}), so the app can't make rows; {RADAR}")
    for b in bullets:
        said = " ".join(b.split())[:70]
        rows = ad.radar("- " + b)
        if re.search(r"\n[ \t]*\n\S", b):
            out.append(f"{at}: a paragraph after the bullet \"{said}...\", so the app can't make rows; indent it two spaces if it is the bullet's own, or put it in a bullet or another section")
        elif not rows:
            out.append(f"{at}: the bullet \"{said}...\" is no row in the app; {RADAR}. A note that is no date to watch (a tool that failed) goes in the footer's Data gaps")
        else:
            lost = words(" ".join(ad.side_parts(ad.QUESTION.sub("", b))[::2])) - words(" ".join(x for r in rows for v in r.values() for x in ([v] if isinstance(v, str) else v)))
            if lost:
                out.append(f"{at}: the app would lose {', '.join(sorted(lost))} from \"{said}...\"; {RADAR}")
    if not out and not ad.radar(text):
        out.append(f"{at}: the app can't make rows of it; {RADAR}")
    return out


# ------------------------------------------------------------------ the logs
def forecasts(main):
    rows, out = table(main, "forecasts")
    for n, r in rows:
        ours = not (sf.is_compare(r) or sf.is_shadow(r) or sf.is_day(r) or sf.is_start(r))
        why = [f"{k} {r[k]!r} is not YYYY-MM-DD" for k in ("issued", "start", "end") if not is_day(r[k])]
        why += [f"{k} {r[k]!r} is not YYYY-MM-DD" for k in ("snow_from", "snow_to") if r[k] and not is_day(r[k])]
        why += [f"{x} is not a number" for x in not_number(r, ("water_ml", "water_lo", "water_hi", "snow_ml", "snow_lo", "snow_hi", *sf.PW))]
        why += [f"no {k} on one of our rows" for k in ("water_ml", "water_lo", "water_hi") if ours and not r[k]]
        why += [f"{k} {sf.label_text(r, k)}" for k in sf.VERSION_FIELDS if sf.label_text(r, k).endswith("(malformed)")]
        if r["site"] not in ad.SITES:
            why.append(f"unknown site {r['site']!r}")
        if sf.source_of(r) not in sf.KNOWN_SOURCES:
            why.append(f"unknown source {r['source']!r}")
        if r["snow_from"] > r["snow_to"]:
            why.append("snow_from is after snow_to, or one is blank")
        if why:
            out.append(f"live/forecasts.csv line {n}: {'; '.join(why)} (is a comma missing or extra?)")
    return out + rebuilt(main, rows)


def labels(main, now):
    """Snow rows whose label the scorer leaves out (its own split_slips()). Only rows of the current update's day, which ends at 3 am MT as in brief_check.py:
    the log only grows, so an older one would turn every later run red over a row nobody may edit. The scorecard goes on listing those."""
    day, out = (now.astimezone(sf.MT) - dt.timedelta(hours=3)).date().isoformat(), []
    start = f"is {sf.STANDING_START}" if sf.STANDING_START else "is not set"
    for n, r in table(main, "forecasts")[0]:
        if r["issued"] < day or not sf.split_slips([r])[1]:
            continue
        five = sf.run_of(r) == sf.FIVE_RUN
        if sf.late_row(r):
            out.append(f"live/forecasts.csv line {n}: a short update after 9 pm logged a number for tomorrow's report, which is never graded; take the row out before you push")
            continue
        out.append(f"live/forecasts.csv line {n}: the scorer would never grade this row, because its writer ends /{r['writer'].rpartition('/')[2]} and " + (
            "the early check gives no snow numbers; take the row out before you push" if five else
            f"STANDING_START in pipeline/score_forecasts.py {start}. Before you push, end it "
            f"{dict(am='/scan', mid='/morning', pm='/afternoon')[sf.slot(r)]} and say in Data gaps that the new labels aren't switched on; if it is on main already, leave it and log the row again that way"))
    return out


def rebuilt(main, rows):
    """Each rebuilt Dec 18-21 nws row names a fetch made by its brief's recorded instant, adds up, and stands beside an uncounted original."""
    xs = [(n, r) for n, r in rows if r["source"] == "nws" and is_day(r["issued"])]
    key = lambda r: (r["issued"], r["site"], r["snow_from"], r["snow_to"])  # noqa: E731
    old = {key(r) for _, r in xs if sf.rebuilt_day(dt.date.fromisoformat(r["issued"])) and not r["note"].startswith(sf.GRID_STEPS)}
    new, out = [(n, r) for n, r in xs if sf.is_rebuilt(r)], []
    if len({key(r) for _, r in new}) != len(new) or {key(r) for _, r in new} != old:
        out.append("live/forecasts.csv: the Dec 18-21 nws rows and their rebuilt copies no longer pair up one to one; restore the rows as they were")
    with mock.patch.object(nws_rows, "LOG", main / "live" / "forecasts.csv"):
        for n, r in new:
            try:
                asof = nws_rows.issue_instant(dt.date.fromisoformat(r["issued"]))
                steps = re.search(r"; steps ([\d. ]+);", r["note"])[1].split()
                a, b = (dt.date.fromisoformat(r[k]) for k in ("snow_from", "snow_to"))
                assert f"as of the brief's issue {asof:%Y-%m-%dT%H:%M:%SZ} " in r["note"]
                assert nws_rows.fetched_by(re.search(r"; fetch (\d{12})Z; ", r["note"])[1], asof)
                assert len(steps) == len(nws_rows.needed(a, b)) and f"{sum(map(float, steps)):.1f}" == r["snow_ml"]
            except (AssertionError, TypeError, ValueError):
                out.append(f"live/forecasts.csv line {n}: this rebuilt nws row no longer matches its own note; restore it as it was")
    return out


def decisions(main):
    rows, out = table(main, "decisions")
    for n, r in rows:
        try:
            if r["kind"] not in ("call", "did"):
                raise ValueError(f"kind {r['kind']!r} is not call or did")
            sf.dlog_row(r, 0)
        except ValueError as e:
            out.append(f"live/decisions.csv line {n}: {e}; the scorecard would leave this row out")
    return out


def timing(main):
    rows, out = table(main, "timing")
    out += [f"live/timing.csv line {n}: issued {r['issued']!r} is not YYYY-MM-DD" for n, r in rows if not is_day(r["issued"])]
    issued = max((r["issued"] for _, r in rows if is_day(r["issued"])), default=None)
    refused, err = [], io.StringIO()
    with contextlib.redirect_stderr(err):
        bv.days([r for _, r in rows], issued, True, refused)
    for site, day in refused:
        n = max(n for n, r in rows if (r["issued"], r["site"], r["ski_day"]) == (issued, site, day))
        out.append(f"live/timing.csv line {n}: refused, so nothing is drawn for {site or '?'} {day or '?'}: needs a known site, a ski day after the "
                   "issue day, three amounts (to_report no larger than before_chair, or blank) and a basis without commas")
    return out


def setup_reads(main):
    """live/setup_reads.csv: the guesses from the weather setup, graded in April, when a broken row can no longer be mended (SCAN.md, "The setup")."""
    rows, out = table(main, "setup_reads")
    for n, r in rows:
        why = [f"{k} {r[k]!r} is not YYYY-MM-DD" for k in ("issued", "snow_from", "snow_to") if not is_day(r[k])]
        why += [f"{k} {r[k]!r} is not one of {', '.join(v)}" for k, v in (("site", ("CLN", "JHRV", "STORM", "CABTP", "SCEC2", "CO070", "SMASS")), ("lean", ("over", "under", "right")), ("sure", ("1", "2", "3"))) if r[k] not in v]
        why += [f"number {r['number']!r} is not a number of inches"] * (sf.num(r["number"]) is None)
        if not why:
            issued, first, last = (dt.date.fromisoformat(r[k]) for k in ("issued", "snow_from", "snow_to"))
            days = (first - issued).days
            if last - first != dt.timedelta(1) or not 4 <= days <= (5 if r["site"] == "JHRV" else 6):
                why.append(f"two mornings in a row, the first 4 to {5 if r['site'] == 'JHRV' else 6} days after issued; this is {days} days and {(last - first).days + 1} mornings")
        if why:
            out.append(f"live/setup_reads.csv line {n}: {'; '.join(why)}")
    return out


LOOK = {"row": ("before", "after"), "kind": ("setup", "trip", "move"), "where": ("Alta", "Jackson", "Colorado")}
AFTER = {"went": ("that way", "other way", "neither"), "shown": ("yes", "no", "can't tell"), "held": ("yes", "partly", "no"), "miss": ("none", "cold", "track", "timing", "wind", "amount", "split", "other")}
MOVE = {"where": ("Alta", "Jackson", "Steamboat", "Winter Park", "Copper", "A-Basin", "Snowmass")}
MOVE_AFTER = {"went": ("right reason", "right by luck", "missed"), "miss": (*AFTER["miss"], "ratio", "stake")}
TRIP_ONLY = {"decide_by": "before", "good_days": "after", "turns_if": "before", "known": "before"}


def trip_row(r, before):
    """What a trip's row must hold beyond a storm's (live/lookbacks.csv, "TRIP ROWS")."""
    days, why = (dt.date.fromisoformat(r["snow_to"]) - dt.date.fromisoformat(r["snow_from"])).days + 1, []
    if not 1 <= days <= 4:
        why.append(f"{days} ski days; one to four")
    if before:
        if not is_day(r["decide_by"][:10]) or not re.fullmatch(r"\d\d:\d\d", r["decide_by"][11:]):
            why.append(f"decide_by {r['decide_by']!r} is not YYYY-MM-DD HH:MM, and nothing else")
        elif r["when"] > r["decide_by"]:
            why.append("written after decide_by: an opinion he could not have used isn't graded")
        if r["when"][:10] >= r["snow_from"]:
            why.append("a trip's before row is written before its first ski day")
        if bool(r["turns_if"]) != bool(r["known"]):
            why.append("turns_if and known go together: a test and when it can be read, or neither")
        elif r["turns_if"]:
            if not re.search(r"\d", r["turns_if"]):
                why.append(f"turns_if {r['turns_if']!r} has no number (SECOND-OPINION.md)")
            if not is_day(r["known"][:10]) or not re.fullmatch(r"\d\d:\d\d", r["known"][11:]):
                why.append(f"known {r['known']!r} is not YYYY-MM-DD HH:MM, and nothing else")
            elif not r["when"] < r["known"] < r["decide_by"]:
                why.append("known is not after the opinion and before decide_by: a test that can't be read in time isn't one")
        return why
    if r["when"][:10] <= r["snow_to"]:
        why.append("a trip's after row waits for the morning after the last ski day")
    good = re.fullmatch(r"(\d) of (\d)", r["good_days"])
    if r["good_days"] and (r["where"] == "Colorado" or not good or int(good[2]) != days or int(good[1]) > days):
        why.append(f"good_days {r['good_days']!r} is not \"n of {days}\", or is for Colorado, where nothing is counted")
    return why


def move_row(r, before):
    """What a move's row must hold (live/lookbacks.csv, "MOVE ROWS")."""
    why = []
    if before:
        if not re.fullmatch(r"\d+(\.\d+)? to \d+(\.\d+)?", r["way"]):
            why.append(f"way {r['way']!r} is not the number then and now, as \"22 to 16\"")
        if (r["hangs_on"] == "not known") != (r["chance"] == ""):
            why.append("chance is empty when the reason is \"not known\", and only then")
        if r["when"][:10] >= r["snow_to"]:
            why.append("a move's before row is written before the last report morning")
    else:
        if r["when"][:10] < r["snow_to"]:
            why.append("an after row waits for the last report")
        if (r["went"] == "right reason") != (r["miss"] == "none"):
            why.append("miss none goes with right reason, and only with it")
    return why


def considering(main):
    """live/considering.csv: whether he is considering a longer trip (considering.py)."""
    if not (main / "live/considering.csv").exists():
        return []
    rows, out = table(main, "considering")
    return out + [f"live/considering.csv line {rows[n][0]}: {why}" for n, why in considering_py.problems([r for _, r in rows])]


def before_posts(main):
    """live/before_posts.csv, written by code only (before_posts.py): its columns, and no moved number without the lock it is held against."""
    if not (main / "live/before_posts.csv").exists():
        return []
    rows, out = table(main, "before_posts")
    lock = {(r["day"], before_posts_py.run_of(r["writer"]), *before_posts_py.key(r)) for _, r in rows if r["step"] == "lock"}
    for n, r in rows:
        if r["step"] not in ("lock", "reason", *before_posts_py.CHANGED, "closed") or not is_day(r["day"]) or not_number(r, ("inches",)):
            out.append(f"live/before_posts.csv line {n}: step {r['step']!r}, day {r['day']!r}, inches {r['inches']!r}: only before_posts.py writes this file")
        elif r["step"] == "moved" and (r["day"], before_posts_py.run_of(r["writer"]), *before_posts_py.key(r)) not in lock:
            out.append(f"live/before_posts.csv line {n}: a moved number with no lock of the same morning")
    return out


def lookbacks(main):
    """live/lookbacks.csv: what each storm hung on, written before it and never after, and how it came out (its header; lookbacks.py)."""
    rows, out = table(main, "lookbacks")
    for n, r in rows:
        before, trip, move = r["row"] == "before", r["kind"] == "trip", r["kind"] == "move"
        one_of = LOOK | ({"way": lookbacks_py.ANSWERS} if before and trip else {} if before else AFTER | ({"went": ("yes", "passed", "elsewhere", "not said")} if trip else MOVE_AFTER if move else {})) | (MOVE if move else {})
        why = [f"{k} {r[k]!r} is not one of {'; '.join(v)}" for k, v in one_of.items() if r[k] not in v]
        why += [f"{k} {r[k]!r} is not YYYY-MM-DD" for k in ("snow_from", "snow_to") if not is_day(r[k])]
        why += [f"{k} is empty" for k in (("hangs_on", "way") if before else ("lesson",)) if not r[k]]
        why += [f"{k} belongs to the other kind of row" for k in (AFTER.keys() | {"lesson"} if before else ("hangs_on", "way", "chance")) if r[k]]
        why += [f"{k} belongs to a trip's {w} row" for k, w in TRIP_ONLY.items() if r[k] and not (trip and r["row"] == w)]
        lo, hi = (5, 95) if trip else (10, 90)
        if before and trip and r["where"] == "Colorado":
            why += ["chance is left empty in Colorado, where no good ski day is counted"] * bool(r["chance"])
        elif before and not (move and not r["chance"]) and not (r["chance"].isdigit() and lo <= int(r["chance"]) <= hi):
            why.append(f"chance {r['chance']!r} is not {lo} to {hi}")
        elif before and r["way"] == "no lean" and r["chance"] != "50":
            why.append("no lean goes with chance 50")
        if not is_day(r["when"][:10]) or not re.fullmatch(r"\d\d:\d\d", r["when"][11:]):
            why.append(f"when {r['when']!r} is not YYYY-MM-DD HH:MM")
        elif not why and trip:
            why += trip_row(r, before)
        elif not why and move:
            why += move_row(r, before)
        elif not why and before and (dt.date.fromisoformat(r["snow_from"]) - dt.date.fromisoformat(r["when"][:10])).days < 2:
            why.append("a before row is written two days or more before the first report morning")
        elif not why and not before and r["when"][:10] < r["snow_to"]:
            why.append("an after row waits for the last report")
        if why:
            out.append(f"live/lookbacks.csv line {n}: {'; '.join(why)}")
        if n != rows[0][0] and r["when"] < last:
            out.append(f"live/lookbacks.csv line {n}: when {r['when']!r} is before the row above it; rows go in as they are written")
        last = r["when"]
    if rows and not out:
        have = [r for _, r in rows]
        settled = [s[1] for s in lookbacks_py.storms(have) if s[1]]
        out += [f"live/lookbacks.csv line {n}: this after row answers no open storm: its place and mornings must be those of the last before row, and one storm gets one" for n, r in rows if r["row"] == "after" and not any(r is s for s in settled)]
    return out


def reported(main):
    rows, out = table(main, "reported")
    before = {}
    for n, r in rows:
        why, since = [], r["snow_since_close"]
        if not is_day(r["morning"]):
            why.append(f"morning {r['morning']!r} is not YYYY-MM-DD")
        if r["resort"] not in STAKES:
            why.append(f"unknown resort {r['resort']!r}")
        why += [f"{x} is not a number of inches (blank if not read)" for x in not_number(r, ("snow_24h", "base", "pct_open", "swe_24h", "snow_since_close"))]
        if since and not why:
            if not STAKES[r["resort"]].startswith("Read, logged"):
                why.append(f"snow_since_close is logged only for stakes obs.json lists as read, not {r['resort']}")
            if sf.num(r["snow_24h"]) is None or sf.num(since) > sf.num(r["snow_24h"]):
                why.append(f"snow_since_close {since} is more than the 24 h it is part of ({r['snow_24h'] or 'blank'})")
        k = (r["morning"], r["resort"])
        if "to fill snow_since_close" in r["note"]:
            same = lambda y: {c: v for c, v in y.items() if c not in ("captured", "note", "snow_since_close")}  # noqa: E731
            if k not in before or same(r) != same(before[k]) or not since:
                why.append("a row added to fill snow_since_close must repeat every other value of the row it replaces")
        before[k] = r
        if why:
            out.append(f"live/reported.csv line {n}: {'; '.join(why)}")
    if rows and not any(r["snow_since_close"] for _, r in rows):
        out.append("live/reported.csv: no row has snow_since_close any more; restore the values that were logged")
    checks, bad = table(main, "reported_check")
    return out + bad + [f"live/reported_check.csv line {n}: result {r['result']!r} is not one of {', '.join(sf.DLOG_CHECK)}"
                        for n, r in checks if r["result"].lower() not in sf.DLOG_CHECK] + stakes(main)


BASE_JUMP = 6          # inches a base may rise in a day beyond the new snow. In the 172 day-to-day pairs of Dec 12-26 2026 the most was 3, but for two wrong readings at 14


def base_jumps(main, now, since=None):
    """Bases that rose far more than the new snow of that morning can explain. Only rows of the current update's day, as in labels(); since: an earlier first morning."""
    since, last, out = since or (now.astimezone(sf.MT) - dt.timedelta(hours=3)).date().isoformat(), {}, []
    for n, r in table(main, "reported")[0]:
        if is_day(r["morning"]):
            last[r["resort"], r["morning"]] = n, r          # the last row wins, so an appended correction clears it
    for (resort, day), (n, r) in last.items():
        old = last.get((resort, (dt.date.fromisoformat(day) - dt.timedelta(1)).isoformat()), (0, {"base": ""}))[1]["base"]
        a, b, new = sf.num(old), sf.num(r["base"]), sf.num(r["snow_24h"])
        if day >= since and None not in (a, b, new) and b - a - new > BASE_JUMP and "base confirmed" not in r["note"].lower():
            out.append(f"live/reported.csv line {n}: {resort}'s base went from {a:g} to {b:g} on {new:g}\" of new snow; read the report again and append a corrected row "
                       "for that morning, base blank if you can't tell. If the resort does say so, append the same row with \"base confirmed\" in its note")
    return out


def stakes(main):
    """live/stakes.csv: readings off a webcam (SCAN-EARLY.md, "The stake"), kept apart from the reports."""
    rows, out = table(main, "stakes")
    for n, r in rows:
        lo, hi = sf.num(r["low"]), sf.num(r["high"])
        why = [f"{x} is not a number of inches" for x in not_number(r, ("low", "high"))]
        if not is_day(r["morning"]) or r["resort"] not in STAKES:
            why.append(f"morning {r['morning']!r} or resort {r['resort']!r} is not one reported.csv would have")
        if not why and ((lo is None) != (hi is None) or (lo is None and not r["note"]) or (lo is not None and lo > hi)):
            why.append("give low and high, low first; both blank only with a note saying why it couldn't be read")
        if not why and lo is not None and (lo % 1 or hi % 1):
            why.append("low and high are whole inches: it is read by eye")
        if why:
            out.append(f"live/stakes.csv line {n}: {'; '.join(why)}")
    return out


SOURCES = {"nws", "wpc", "cpc", "steenburgh", "linden", "horner", "opensnow"}
REGIONS = {"utah", "jackson", "colorado", "national"}
SITES = {"CLN", "JHRV", "GTFM", "STORM", "CABTP", "SCEC2", "CO070", "SMASS"}
UTC = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\dZ$")
LOCAL = re.compile(r"^\d{4}-\d\d-\d\d(T\d\d:\d\d)?$")
NUM = re.compile(r"^\d+(\.\d+)?$")
LEVEL = re.compile(r"^\d+(-\d+)?$")
NUMBERS = ("snow_lo", "snow_hi", "snow_ml", "water_lo", "water_hi")
GOV = ("nws", "wpc", "cpc")  # public-domain products saved whole on the experts branch
# an experts-branch path as fetch_experts.py names it; a corrected or amended product ends _CCA, _AAA, ...
ARCHIVE = re.compile(r"^nws/([A-Z0-9]{6})/(\d{4})-(\d\d)/\1_\2\3\d{6}Z(_[A-Z]{3})?\.txt$")


def post_key(d):
    """The one identity of a post (SCAN.md "One post, one key"): source + ref where ref is an archive path
    (NWS/WPC/CPC) or a post id (OpenSnow), else source + the post's permalink. Never issued_utc, never a blank ref."""
    return (d["source"], d["ref"] if d["source"] in GOV + ("opensnow",) else d["url"])


def experts(main):
    """Every break of the expert log's rules (pipeline/SCAN.md "Expert log")."""
    rows, out = table(main, "experts")
    quotes = {}
    for n, d in rows:
        bad = lambda why: out.append(f"live/experts.csv line {n}: {why}")  # noqa: E731, B023
        if d["source"] not in SOURCES: bad(f"source {d['source']!r} is not one of {', '.join(sorted(SOURCES))}")
        if d["region"] not in REGIONS: bad(f"region {d['region']!r} is not one of {', '.join(sorted(REGIONS))}")
        if d["scan"] not in sf.SLOTS.values(): bad(f"scan {d['scan']!r} is not overnight, morning or afternoon")
        if not UTC.match(d["read_utc"]): bad("read_utc not YYYY-MM-DDTHH:MMZ")
        if d["issued_utc"] and not UTC.match(d["issued_utc"]): bad("issued_utc not YYYY-MM-DDTHH:MMZ")
        if not d["url"]: bad("no url")
        if not d["summary"] or len(d["summary"]) > 300: bad(f"summary missing or over 300 characters ({len(d['summary'])})")
        if len(d["quote"].split()) > 25: bad("quote over 25 words")
        if d["site"] and d["site"] not in SITES: bad(f"site {d['site']!r} is not one of our codes")
        for k in ("window_from", "window_to"):
            if d[k] and not LOCAL.match(d[k]): bad(f"{k} not a local ISO date or date-time")
        for k in NUMBERS:
            if d[k] and not NUM.match(d[k]): bad(f"{k} {d[k]!r} is not a number of inches")
        if d["snow_level_ft"] and not LEVEL.match(d["snow_level_ft"]): bad("snow_level_ft not N or lo-hi")
        if d["source"] in GOV and not ARCHIVE.match(d["ref"]):
            bad("ref is not an experts-branch path (copy it whole from nws/index.csv)")
        if d["source"] == "opensnow" and not d["ref"]: bad("opensnow row without its post id in ref")
        if d["quote"]:
            post = post_key(d)
            if post in quotes and d["source"] not in GOV:
                bad(f"second quote from one post (first on line {quotes[post]})")
            quotes.setdefault(post, n)
    return out


def kept(main):
    """Every kept update, not only the few the app offers."""
    bad = []
    some = su.load(main, 9999, bad)
    return ([f"live/updates/{x}: can't be read; restore it, or if it is new delete it and run save_update.py again" for x in bad]
            or ([] if some else ["live/updates: no kept update left; restore them"]))


# ------------------------------------------------------------------ what is built from them
class NoBranches:
    """The app's model branches, absent: they are not ours to fix here, and reading them needs a fetch."""
    def newest(self, *a, **k):
        raise OSError("not read here")

    ls = read = newest


def picture(main):
    log = bs.read_forecasts(main)
    issued = max((r["issued"] for r in bs.system_ranged(log)), default=None)
    out = []
    for pm in (False, True):          # the day's first update alone, then with the later ones
        cs = bv.calls(log, issued, pm) if issued else []
        with contextlib.redirect_stderr(io.StringIO()):
            ds = bv.days(bv.read_timing(main), issued, pm)
        for theme in bv.THEMES if cs else ():
            svg = bv.draw(cs, dt.date.fromisoformat(issued), theme, pm, ds)
            xml.dom.minidom.parseString(svg)
            if "None" in svg or "nan" in svg:
                out.append(f"the picture for {issued} shows an empty number: complete snow_lo, snow_ml and snow_hi in that day's live/forecasts.csv rows")
                break
    return out


OWN = {"brief": "the newest live/briefs/ file", "overview": "live/overview.md", "calls": "live/forecasts.csv or live/timing.csv", "decisions": "live/decisions.csv",
       "experts": "live/experts.csv", "fell": "live/reported.csv", "asks": "live/decisions.csv or live/reported.csv",
       "words": "live/overview.md or live/states.md", "graded": "live/forecasts.csv or live/reported.csv", "updates": "live/updates/"}


def app(main, now):
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stderr(io.StringIO()):
        data = ad.build(main, NoBranches(), now, pathlib.Path(t), online=False)
    json.dumps(data)
    in_states = {f"the section \u201c{h[:60]}\u201d of the write-up" for h in (read_states(main, now)[1] if headings(main) else ())}     # states() names these
    out = [f"{OWN[p['what']]}: the app can't read it ({p['why']})" for p in data["problems"] if p["what"] in OWN]
    out += [f"live/overview.md: {p['what']} has a heading the app doesn't know; write `## Overall (YYYY-MM-DD)` (names: {', '.join(ad.WORDS)})"
            for p in data["problems"] if p["why"] == "heading not understood" and p["what"] not in in_states]
    b = None if brief_done(main) else data["brief"]
    if b and not b["lead"]:
        out.append(f"live/briefs/{b['day']}.md: no opening the app can show; start the brief's first paragraph in bold")
    if b and not b["picture"]:
        out.append(f"live/briefs/{b['day']}.md: nothing under `## The big picture`")
    return out


def live_trip(main):
    """The line of inches that SCAN.md's live-trip test sends the run to."""
    name = re.search(r'`chase-rules\.md`, "([^"]+)"', (HERE / "SCAN.md").read_text(encoding="utf-8"))[1]
    if re.search(rf'\*\*{re.escape(name)}:\*\* \d+–\d+"', (main / "playbook" / "chase-rules.md").read_text(encoding="utf-8")):
        return []
    return [f"playbook/chase-rules.md: no line `**{name}:** 20–40\"`, which SCAN.md's live-trip test reads; put it back, or change both"]


def scorer(main):
    with tempfile.TemporaryDirectory() as t, mock.patch.object(sys, "argv", ["score_forecasts.py", str(main), t]), \
            contextlib.redirect_stdout(io.StringIO()) as said:
        sf.main()
    return [f"the scorer: {x.strip()}" for x in said.getvalue().splitlines() if "scoring failed" in x]


def rules(main):
    with tempfile.TemporaryDirectory() as t:
        err = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
            code = rules_check.cli(["--main", str(main), "--out", t, "--offline"])
        if code:
            return [f"the monthly rules check stops on DECISIONS.md, TODO.md, cases/, playbook/ or live/: {err.getvalue().strip()}"]
        r = json.loads((pathlib.Path(t) / "candidates.json").read_text(encoding="utf-8"))
    return [] if r["moved_the_call"]["months"] else ["live/briefs: no brief has a readable \"Moved the call:\" line in its footer"]


def problems(main, now=None):
    """Every problem, in the order of the files, named by its path in the repo. A check that stops is a problem of its own, never a pass."""
    main, now, out = pathlib.Path(main).resolve(), now or dt.datetime.now(dt.timezone.utc), []
    for name, f in (("the radar bullets", radar), ("live/briefs/", brief_pointer.problems), ("live/states.md", lambda m: states(m, now)), ("live/forecasts.csv", forecasts), ("live/forecasts.csv", lambda m: labels(m, now)), ("live/decisions.csv", decisions), ("live/timing.csv", timing), ("live/setup_reads.csv", setup_reads), ("live/lookbacks.csv", lookbacks), ("live/considering.csv", considering), ("live/before_posts.csv", before_posts),
                    ("live/reported.csv", reported), ("live/reported.csv", lambda m: base_jumps(m, now)), ("live/experts.csv", experts), ("live/updates/", kept), ("the picture", picture), ("the app's data", lambda m: app(m, now)),
                    ("playbook/chase-rules.md", live_trip), ("the scorer", scorer), ("the monthly rules check", rules)):
        try:
            out += f(main)
        except (Exception, SystemExit) as e:  # noqa: BLE001
            out.append(f"{name}: can't be read or made ({type(e).__name__}: {e}); look at the lines written today")
    return [x.replace(f"{main}/", "") for x in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--main", default=str(HERE.parent))
    ap.add_argument("--base", help="main without this change: name only what it doesn't have already")
    ap.add_argument("--now", help="UTC, for a rerun of a past hour")
    a = ap.parse_args(argv)
    now = ad.when(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    out = problems(a.main, now)
    if a.base:
        same = lambda x: re.sub(r"(?s) (line|position) \d+(-\d+)?|(?<=UnicodeDecodeError)\(.*", "", x)  # noqa: E731
        old, new = collections.Counter(same(x) for x in problems(a.base, now)), []
        for x in out:                       # a line, or a bad byte, that only moved down is still the old one
            old[same(x)] -= 1
            new += [x] if old[same(x)] < 0 else []
        for x in new:
            print("FIX:", cut(x))
        print(f"{len(new)} new with this change, {len(out) - len(new)} on main already")
        return 1 if new else 0
    for x in out:
        print("FIX:", cut(x))
    print(f"{len(out)} to fix. Fix each line above and run this again. One you can't fix: name it in Data gaps and push all the same; this never holds an update back."
          if out else "preflight: every live file reads, and the picture and the app build from them")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
