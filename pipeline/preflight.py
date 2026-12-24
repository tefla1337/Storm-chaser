#!/usr/bin/env python3
"""Can everything that reads today's live files still read them? Run by the scan right before it pushes (pipeline/SCAN.md, Write step 7).

Usage: python3 pipeline/preflight.py [--main DIR] [--base DIR] [--now 2026-12-23T18:00Z]
--base: main without this change; only what DIR doesn't have already is named (.github/workflows/live.yml, on a pull request that edits live/).
Repo files only: no network, writes nothing, a few seconds. One line per problem: the file, the line, what is wrong and how to write
it; a crash of this script itself is one such line too, and says that the words were not checked. Exits 1 if there is any, else 0. A problem means: fix that line. It is never a
reason to hold an update back: words that look personal come out first (reworded once, else the line left out), and the rest is pushed.

brief_check.py asks whether a step was skipped; this asks whether what was written can be read. It holds every check on live content
that used to sit in the tests (rule: pipeline/README.md, "Tests and live content"), so an odd line shows up here, for the run that
wrote it, and not as a red X on somebody's code:
- the newest brief, until live/states.md is the newer of the two: every "On the radar" bullet becomes a row in the app, with no word lost;
- live/states.md, where there is one: its three states, then Notes; headings and parts as app_data.py's own reader takes them; "Ahead" bullets
  as in the brief;
- live/forecasts.csv, decisions.csv, timing.csv, reported.csv, reported_check.csv, experts.csv: columns, dates, numbers, labels, and
  each reader's own refusals; no forecast row of today with a label the scorer won't grade; no value with a space around it, no log that lost its rows;
- live/updates/: every kept update opens;
- nothing that looks like a booking, lodging, flight, payment, confirmation number, phone, email or street address in the words the page shows from
  this update (current(): the state and overview sections, the brief, the kept update, today's expert summaries); named by file, line and kind only, never quoted. It knows common wording, not every detail, and can't see who is coming;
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
                                               "The words were NOT checked for personal details either: read them yourself first. Then name it in Data gaps and push all the same.")
import app_data as ad  # noqa: E402
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402
import log_answer  # noqa: E402
import nws_rows  # noqa: E402
import rules_check  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402

COLUMNS = {
    "forecasts": sf.FIELDS + sf.SNOW_FIELDS + list(sf.PW) + sf.VERSION_FIELDS,
    "decisions": log_answer.COLS,
    "timing": "issued,site,ski_day,to_report,before_chair,lift_hours,after_close,basis,method,writer".split(","),
    "reported": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close".split(","),
    "stakes": "morning,resort,read_at,low,high,since,writer,note".split(","),
    "reported_check": "checked,morning,resort,row_24h,page,page_24h,result,writer,note".split(","),
    "experts": ("issued_utc,read_utc,scan,source,author,region,url,ref,summary,quote,site,stake,window_from,window_to,window_stated,"
                "snow_lo,snow_hi,snow_ml,water_lo,water_hi,snow_level_ft,timing,confidence,note").split(",")}
RADAR = "write it `- **Tue 12/29 · Colorado (Tier 3): GO.** what's needed`: date, ` · `, place and call, all inside one bold"
FREE = ("summary", "quote", "note", "confidence")          # columns of plain words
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
    if not rows and not bad and name not in ("timing", "stakes"):          # no row of either had been logged by Dec 23 2026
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
    """live/states.md or live/overview.md has a section dated after the newest brief: the brief has stopped (Jan 3 2027), so its old lines are nobody's to fix."""
    day = max((p.stem for p in main.glob("live/briefs/????-??-??.md")), default="")
    return any(d > day for d, _ in ad.dated(main))


def radar(main):
    if brief_done(main):
        return []
    path = max(main.glob("live/briefs/????-??-??.md"), default=None)
    if not path:
        return ["live/briefs: no brief to read"]
    at = f"live/briefs/{path.name}, \"On the radar\""
    text = ad.sections(path.read_text(encoding="utf-8")).get("On the radar", "")
    if path.stem == "2026-12-23":          # one bullet from before this check; that brief is not edited
        text = re.sub(r"^- \*\*Chrome check:\*\*.*\n?", "", text, flags=re.M)
    if text.strip() == "- Nothing ahead.":          # as the brief's assembly writes it on a quiet day (SCAN-NOTES.md, "Side-by-side week")
        return []
    return bullets(at, text) if text else [f"{at}: the section is missing or empty; {RADAR}"]


STATES = ["Colorado", "Utah", "Wyoming", "Notes"]
STATE = "write `## Colorado (YYYY-MM-DD)` at 10 am, `## Colorado (YYYY-MM-DD, afternoon)` at 5:15 pm"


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
        if re.search(r"\n\s*\n\s*\S", b):
            out.append(f"{at}: a paragraph after the bullet \"{said}...\", so the app can't make rows; put it in a bullet or another section")
        elif not rows:
            out.append(f"{at}: the bullet \"{said}...\" is no row in the app; {RADAR}. A note that is no date to watch (a tool that failed) goes in the footer's Data gaps")
        else:
            lost = words(re.sub(r"\*\*(Question|Still open)[^*]*\*\*", "", b)) - words(" ".join(v for r in rows for v in r.values()))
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
        out.append(f"live/forecasts.csv line {n}: the scorer would never grade this row, because its writer ends /{r['writer'].rpartition('/')[2]} and " + (
            "the early check gives no snow numbers; take the row out before you push" if five else
            f"STANDING_START in pipeline/score_forecasts.py {start}. Before you push, end it "
            f"{'/scan' if sf.run_of(r) == 'am' else '/afternoon'} and say in Data gaps that the new labels aren't switched on; if it is on main already, leave it and log the row again that way"))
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
        if d["scan"] not in ("morning", "afternoon"): bad(f"scan {d['scan']!r} is not morning or afternoon")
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


# ------------------------------------------------------------------ nothing personal on a public page
# A check that cries wolf gets ignored, so a pattern asks for the shape of a plan (a verb and a bed, a code after "Conf #"), never for one word that also
# describes snow, roads or crowds. ROOM: not "room to roam", "room for upside" or "in the range", "a bed surface", "beds of snow"
ROOM = r"(?:rooms?(?! to\b)(?! (?:for|in|on|at) (?!(?:the |a )?(?:(?-i:[A-Z])|\d|weekend|nights?)))|beds?(?! surface| of\b)|hotels?|motels?|hostels?|condos?|cabins?(?! (?:seat|air|fever))|inns?|lodging|airbnb|vrbo)(?!-)"
MY = r"(?:your|his|her|our|my)"
HOLD = r"(?:(?:re)?book(?:ed|ing)?|cancel(?:l?ed|l?ing)?|keep(?:ing)?|kept|hold(?:s|ing)?|held|reserv(?:ed?|ing))"
# a named place to stay, for a sentence that already has a person, a booking verb or dates in it: "lodge" alone is a stake, a lift or Interlodge here
STAY = (rf"(?:{ROOM}|bunks?\b|(?:lodges?|inn|chalet|town(?:house|home)|guest ?house)\b(?!(?:['’]s)? (?:stake|side|lift|chair|run|trees|cam|gauge|pit|parking|report)))")
NAME = r"(?:[\w'’&-]+,? )"
WHO = r"\b(?:you|he|she|we|they|I)(?:['’](?:ve|d|re|ll|m|s))?(?: (?:have|had|has|are|is|am|was|were|will|just|already|also|be)){0,2}"
WHEN = r"(?:(?:the )?\d{1,2}(?:st|nd|rd|th)\b|(?:(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|Nov(?:ember)?|Dec(?:ember)?|New Year|Christmas|tonight|tomorrow)\b|(?:the |this |next )?weekend\b)"
NIGHTS = r"(?:one|two|three|four|five|six|seven|\d{1,2}) nights?\b(?! of\b)"
SNOW = r"(?:\d|another\b|(?:an? )?(?:second|third|foot|feet|round|day)\b)"          # what a storm "books", or skiers do
BOOK = r"(?:(?:re)?book(?:ed)?|reserved?)"
PLAN = "|".join((
    rf"(?:{WHO}|(?:^|[.;:!?*\"“(–—-]|\b(?:and|then|to|please)) ?) ?{BOOK} (?!{SNOW}){NAME}{{0,5}}{STAY}", rf"\b{BOOK} {NAME}{{0,4}}{STAY} (?:for|from|on) {WHEN}",     # booked the <name> lodge
    rf"{WHO} (?:re)?booked (?!{SNOW}){NAME}{{1,5}}(?:for|from) {WHEN}",
    rf"\b{BOOK} (?:(?:us|you|me|the|our|just) )?{NIGHTS}", rf"{WHO} (?:staying|sleeping|booked)(?: for)? {NIGHTS}", rf"\b{NIGHTS} (?:at|in) (?:the |an? )?{NAME}{{0,3}}{STAY}",
    r"\bnights? [^.]{0,30}\b(?:is|are) (?:all )?(?:booked|reserved|paid for|locked in)\b", rf"{WHO} booked (?:in|into|at) (?:the )?(?-i:[A-Z])",
    rf"\b(?:got|get|grab(?:bed)?|snag(?:ged)?|found (?:us|me)|rent(?:ed)?|need)(?: (?:us|you|me|him|her))? (?:a|the|two) (?:[\w-]+ ){{0,2}}(?:{ROOM}|bunk\b)",
    rf"{WHO} (?:have|has|got|found) a (?:[\w-]+ )?place to stay\b", r"\bstaying with (?:friends?|family)\b",
    rf"(?<!if )(?<!when ){WHO} staying (?:at|in) (?:the )?{NAME}{{0,3}}{STAY}", rf"\bcheck(?:ing)? in(?: ?to| at) (?:the )?{NAME}{{0,3}}{STAY}",
    rf"\b{STAY} (?:(?:at|in) {NAME}{{1,3}})?(?:(?:is|was) )?(?:all )?(?:paid for|locked in)\b", rf"\b{STAY} (?:(?:is|was) )?(?:booked|reserved) (?:for|from) (?:us\b|you\b|{NIGHTS}|{WHEN})",
    # the parking lots take reservations too
    r"(?<!parking )(?<!ikon )(?<!lift )\b(?:reservations?|bookings?) (?:[\w'’]+ ){0,4}cancel(?:l?ed)?\b", rf"\b(?:{STAY}|stay) (?:can|could|must) (?:still )?be cancel", rf"\bcancel (?:the|that|{MY}) (?:stay|reservation|booking)\b",
    rf"\b(?:you|he|she|we|they|I) can (?:still )?cancel (?:it |free )?(?:until|through|by) {WHEN}"))
PERSONAL = [(kind, re.compile(x)) for kind, x in (          # (?i:...) where capitals say nothing
    ("an email address", r"(?<![\w.+-])[\w.+-]{1,64}@[\w-]{1,63}\.[A-Za-z]{2,}"),          # bounded, so a very long line stays fast
    # ten digits in a row: not a decimal, a labelled id (looks()) or a model run's 2026122406
    ("a phone number", r"(?<![\w.-])(?:\+?1[ .-]?)?(?:\(\d{3}\) ?\d{3}[ .-]|\d{3}([.-])\d{3}\1)\d{4}(?![\w-])|\+\d{10,14}\b|\+1 \d{3} \d{3} \d{4}\b|(?i:\b(?:call|text|phone|cell|tel)\b[^.\d]{0,20})\d{3} \d{3} \d{4}\b"
                       r"|(?<![\w./#=+-])(?!20[2-9]\d(?:0[1-9]|1[0-2])[0-3]\d)[2-9]\d\d[2-9]\d{6}(?![\w-]|\.\d)"),
    ("a street address", r"(?<![\w./–-])(?<![A-Z]{2} )(?<!Hwy )(?<!Highway )(?<!Route )(?!20\d\d )\d{3,5} (?!(?:[A-Z][a-z]+ ){0,2}(?:Pass|Canyon|Face|County) )(?:[NSEW]\.? )?(?:[A-Z][a-z]+ ){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Court|Ct|Boulevard|Blvd|Circle|Way)\b"
                         r"|\b(?:Apt|Apartment)\.? ?#?\d+[A-Z]?\b|\b(?:Suite|Room) #?\d{3,4}\b(?! ?(?:%|percent))|\bP\.?O\.? Box \d|(?i:\b(?:door|gate|entry) code\b|\block ?box\b)"),
    ("a confirmation number", r"(?i:\b(?:conf(?:irmation)?|reservation|booking|itinerary|e-?ticket)\.? ?(?:number|no\.|code|#)(?: is|:)? ?#?)[A-Z0-9]{4,}\b|(?i:\brecord locator\b)"
                              r"|(?i:\b(?:confirmation|reservation|booking|itinerary|PNR)(?: is|:)? )(?=[A-Z]*\d)[A-Z0-9]{5,}\b"),
    ("a payment", r"(?<![\d.])[3-6]\d{3}([ -]?)\d{4}\1\d{4}\1\d{4}(?!\d)|(?i:\b(?:venmo|zelle|paypal|card ending|cancels? free|free[ -]cancel(?:lation)?|cancellation (?:deadline|policy|fee))\b"
                  rf"|\brefundable (?:until|deposit|fare|rate|ticket|{ROOM})\b|\bdeposit (?:paid|due)\b|\$\d[\d,.]* ?(?:a |per |/ ?)n(?:igh)?t\b|\b(?:paid|owes?|fare|deposit|refund) (?:(?:is|was|of|about) )?\$\d)"),
    ("a flight", rf"(?i:\b{MY} (?:[\w-]+ ){{0,2}}flights?\b(?![ -]levels?)|\b(?:airfare|boarding pass|layover|fly home)\b|\b(?:you|he|she|we|they|I)(?:['’](?:re|ll|s|m)| are| is| will)? fly(?:ing)? (?:out|home|back|in|into|to|(?-i:[A-Z]))"
                 rf"|(?:^|[.;:!?*] ?)flying (?:out|home|back) (?:on )?{WHEN}|\b(?:on|flight) (?-i:UA|DL|WN|AA|F9|B6) ?\d{{2,4}}\b)"),
    ("lodging", rf"(?i:\b(?:airbnb|vrbo)\b|\b{MY} {ROOM}\b|\bcheck-(?:in|out)(?: time)?(?: is|:) ?(?:at )?\d|\bstaying (?:at|in) (?:(?:a|the|{MY}) )?{ROOM}\b)"),
    ("a booking", rf"(?i:\b(?:{HOLD} (?:a|the|any|that|{MY})|(?:re)?book(?:ed|ing)?|cancel|reserved?) (?:[\w-]+,? ){{0,2}}{ROOM}\b|\b(?:re)?book(?:ed|ing)? (?:(?:a|the|{MY}) )?(?:trip|travel|flights?)\b"
                  rf"|\b{ROOM} (?:is|was)(?: \w+)? (?:held|booked|reserved)\b|\b(?:trip|travel|flight) (?:is|was)(?: \w+)? booked\b|\b(?:you|he|she|we|they|I)(?:['’]ve got| ha(?:ve|s)) (?:a|the) {ROOM}\b"
                  rf"|\bdog-friendly\b|\b(?:{MY}|hotel|room|dinner) reservations?\b(?! (?:window|system|page))|{PLAN})"),
)]
OUT = 'it comes out before the push (the page is public; SCAN.md, "Nothing personal"): reword the line once; if it still stops, leave that line out and push the rest'


SHOWN = {"experts": ("read_utc", ("author", "url", "summary")), "decisions": ("issued", ("conf",))}      # the day's column, and the free words app_data.py passes on; its other csv columns are numbers, dates or checked codes


UNREAD = "the look for personal details stopped, so this update's words were NOT checked for them"
ASK = "the page is public, so read every word of the update yourself for a booking, lodging, flight, payment, phone, email or address before you push, and say in Data gaps that you did"


def current(main, now):
    """[(file, line number, text)] of the words the page shows from this update: the sections of live/states.md and live/overview.md, the brief and the kept updates dated on the
    update's day (it ends at 3 am MT, as in labels()), and the plain words the page prints from that day's rows of two logs (SHOWN). Older words are public already and nobody rewrites them, so they can't turn every later run red. A section with no
    readable date counts. An early check edits last evening's sections, and is read in the copy save_update.py has just kept. The logs' notes and quotes never reach the page."""
    day, out = (now.astimezone(ad.MT) - dt.timedelta(hours=3)).date().isoformat(), []
    for name in ("states.md", "overview.md"):
        on, p = True, main / "live" / name
        for n, x in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines() if p.exists() else (), 1):
            if x.startswith("## "):
                m = re.search(r"\((\d{4}-\d\d-\d\d)", x)
                on = not m or m[1] >= day
            out += [(f"live/{name}", n, x)] if on else []
    for p in sorted([*main.glob("live/briefs/????-??-??.md"), *main.glob("live/updates/*.json")]):
        if p.name[:10] >= day:
            out += [(p.relative_to(main).as_posix(), n, x) for n, x in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1)]
    for name, (when, cols) in SHOWN.items():
        p, want = main / "live" / f"{name}.csv", COLUMNS[name]
        for n, x in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines() if p.exists() else (), 1):
            r = next(csv.reader([x]), [])
            if x.startswith("#") or r == want:
                continue
            on = re.match(r"\d{4}-\d\d-\d\d(?:T\d\d:\d\dZ$|$)", r[want.index(when)]) if len(r) > want.index(when) else None
            try:
                on = on and ((ad.when(on[0]).astimezone(ad.MT) - dt.timedelta(hours=3)).date().isoformat() if "T" in on[0] else on[0])
            except ValueError:
                on = None
            if not on or on >= day:         # a row cut wrong, or with no readable date, is read whole
                out.append((f"live/{name}.csv", n, " ".join(r[want.index(c)] for c in cols) if on and len(r) == len(want) else x))
    return out


def looks(text):
    """The kinds of personal detail a line looks like. A link counts only by a booking site's name: its path is digits and words of no meaning here."""
    text = text.replace("\\n", " ").replace('\\"', '"')          # a kept update is JSON
    text = re.sub(r"https?://[^\s)\"\\]+", lambda m: " airbnb " if re.search(r"airbnb|vrbo|booking\.com|expedia|hotels?\.com", m[0]) else " ", text)
    text = re.sub(r"(?i)\b(?:run|id|job)s?:? \d{10,}|\b(?:[CUW]Y?DOT|CAIC|UAC|NWS|hotline)\b[^.\n\d]{0,20}[(\d][\d() .-]{9,}\d", " ", text)      # a run's id; an agency's public line
    return [kind for kind, x in PERSONAL if x.search(text)]


def personal(main, now):
    """[(file, problem)]: its line number and kind, never its words, since a public Actions log prints this."""
    copy = "fix the word files, run save_update.py again (a copy already on main: cut the words out of it too), and "
    return [(f, f"{f} line {n}: looks like {' and '.join(k)}; {copy if '/updates/' in f else ''}{OUT}") for f, n, x in current(main, now) if (k := looks(x))]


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
    for pm in (False, True):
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
    for name, f in (("the radar bullets", radar), ("live/states.md", lambda m: states(m, now)), ("live/forecasts.csv", forecasts), ("live/forecasts.csv", lambda m: labels(m, now)), ("live/decisions.csv", decisions), ("live/timing.csv", timing),
                    ("live/reported.csv", reported), ("live/experts.csv", experts), ("live/updates/", kept), ("the picture", picture), ("the app's data", lambda m: app(m, now)),
                    ("playbook/chase-rules.md", live_trip), ("the scorer", scorer), ("the monthly rules check", rules)):
        try:
            out += f(main)
        except (Exception, SystemExit) as e:  # noqa: BLE001
            out.append(f"{name}: can't be read or made ({type(e).__name__}: {e}); look at the lines written today")
    out = [x.replace(f"{main}/", "") for x in out]
    try:
        own = personal(main, now)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        return [f"{UNREAD} ({type(e).__name__}): {ASK}", *out]
    held = tuple({f for f, _ in own})           # another problem in such a file may quote the very words
    return [x for _, x in own] + [x for x in out if not (held and x.startswith(held))] + [
        f"{f}: something else to fix, named here once the line above is out" for f in sorted(held) if any(x.startswith(f) for x in out)]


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
            new += [x] if old[same(x)] < 0 or x.startswith(UNREAD) else []         # not checked is never "on main already"
        for x in new:
            print("FIX:", cut(x))
        print(f"{len(new)} new with this change, {len(out) - len(new)} on main already")
        return 1 if new else 0
    for x in out:
        print("FIX:", cut(x))
    print(f"{len(out)} to fix. Fix each line above and run this again. "
          + ("What looks personal comes out before the push: reword that line once; if it still stops, leave it out and push the rest. Any other line" if any(OUT in x for x in out) else "The words were NOT checked for personal details: read them yourself first. Any other line" if any(x.startswith(UNREAD) for x in out) else "One")
          + " you can't fix: name it in Data gaps and push all the same; this never holds an update back."
          if out else "preflight: every live file reads, and the picture and the app build from them")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
