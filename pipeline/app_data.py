#!/usr/bin/env python3
"""The web app's forecast data: one JSON file made from what the repo already holds. It makes no forecast of its own.

Usage: python3 pipeline/app_data.py --out DIR [--now 2026-12-22T15:00Z]
Run by .github/workflows/app.yml, standard library only but for app_light.py's read of HRRR. Reads this checkout's live/ and, through `git show`, the newest files
on origin/flow, runs-<season> and research-data (fetch those first). Writes DIR/app.json; run app_maps.py into the same DIR first.

Where each number comes from, so the page can never disagree with the brief:
- Our forecast: live/forecasts.csv through brief_visual.calls(); band and odds by band_score.py. The newest issue day's
  calls with a report morning still to come (Mountain Time), the day's later updates included.
- GO / WATCH: live/decisions.csv, each day's newest call for its region by its `issued` and `time` (stamp()), until the last ski day is over.
- Words: live/overview.md and live/states.md, and the newest live/briefs/<day>.md, split at its own headings. Nothing is rewritten. Once either is of a later
  day than the newest brief, the briefs have stopped: its text and link are left out (words()). Read off the dates, so no switch day is set here.
- Forecasters: live/experts.csv, our short summary, the logged inches where the summary leaves them out (amount()), and the link of each forecaster's newest post, 48 h back.
- Models by report morning, all 5 am to 5 am MST: NBM (app_maps.py's "sites", the same numbers as the snowfall map's labels), the
  NWS grid (nws_rows.pieced, each 6 h step from the newest grid issued before it began; `nwsParts` where that took more than one) and the Utah Snow Ensemble's two family means (runs-<season> utah/<site>-fam, only steps that pass
  utah_fam_read.plausible(), as the scorer reads them; where the two lines overlap only the visible one is read: `about`, `one`). A morning with a missing end is left out. NBM's low, high and gust: flow runs/nbm, 6 am to 6 am MT.
- Next 60 h by the hour: the RRFS ensemble's mean snow, from the Utah chart as saved (rrfs/<day>.csv, part B, `verified` only).
- Short range for the next morning report only (Aybars, Dec 23: no days past that): HRRR (app_days.report_snow()) beside the average and the range of
  Utah's RRFS ensemble (short_morning()). Neither is shown to be better (research/PLAN.md section 11 is the live test). In Colorado also the avalanche
  center's 2 km model (app_days.center_snow(); Aybars, Dec 27: "alongside our other short range models"), graded in section 72.
- Wind, temperature: the NWS grid's 6 h steps. 700 hPa flow: IFS ensemble (flow runs/), hidden where it is under the model's ground.
- Days with snow in the models: share of members with 1 mm+ of water per day (flow runs/), five ensembles, raw grid: timing, not amounts.
- What fell: live/reported.csv, the newest row per morning at each site's scored stake; base and open terrain from the resort headline.
- Single ski days (weather tags, the next day's snow by part of the day, avalanche danger, NWS alerts on the drives): app_days.py; flat light: app_light.py; wind on top of Copper and Winter Park: app_wind.py; the drive from Denver: app_drive.py (drive.json); snow for the next 15 days: app_radar.py (radar.json).
- "Did you ski": score_forecasts.score_decisions()'s own list of asked-about days with no answer, 7 days back, and 6"+ Colorado
  mornings with no call and no answer. A day leaves the list once live/decisions.csv holds its `did` row (log_answer.py files them).
- How unusual: the published marks on research-data rarity/resort_windows.json.
A model source that is missing or unreadable leaves its part out and is named in `problems`, which the page shows. If one of
our own files can't be read (OURS), the exit code is 1 and nothing is written: the last good page stays up rather than one without our call.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import app_days as days  # noqa: E402
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402
import day_split  # noqa: E402
import nws_rows as nr  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402
import storms  # noqa: E402
from archive_storms import season_branch  # noqa: E402
from rules_check import brief_files  # noqa: E402
from utah_fam_read import plausible  # noqa: E402

MT, UTC = ZoneInfo("America/Denver"), dt.timezone.utc
EARLIER = 4                             # how many earlier updates the page offers, the short ones that moved nothing left out: a day or more
DONE_DAYS = 4                           # a finished storm's call stays beside what fell this long
ROOT = HERE.parent
FLOW_CFG = json.loads((HERE / "flow.json").read_text(encoding="utf-8"))
SITES = {s["code"]: s for s in FLOW_CFG["sites"]}
REPORTS = json.loads((HERE / "obs.json").read_text(encoding="utf-8"))["reports"]
REGIONS = {
    "colorado": {"name": "Colorado", "heading": "Colorado", "log": "Colorado", "sites": ["CABTP", "SCEC2", "CO070", "SMASS", "STORM"]},
    "utah": {"name": "Utah", "heading": "Utah", "log": "Utah", "sites": ["CLN"]},
    "wyoming": {"name": "Wyoming", "heading": "Jackson", "log": "Jackson", "sites": ["JHRV", "GTFM"]}}
EXPERT_REGION = {"colorado": "colorado", "utah": "utah", "jackson": "wyoming"}
RARITY = {"CLN": "Alta", "JHRV": "Jackson Hole", "GTFM": "Grand Targhee", "STORM": "Steamboat", "CABTP": "Winter Park",
          "SCEC2": "Arapahoe Basin", "CO070": "Copper Mountain", "SMASS": "Aspen Snowmass"}
HEADLINE = {"CLN": "alta", "JHRV": "jacksonhole", "GTFM": "grandtarghee", "STORM": "steamboat", "CABTP": "winterpark",
            "SCEC2": "arapahoebasin", "CO070": "copper", "SMASS": "snowmass"}
FULL = {"CLN": "Alta / Snowbird", "JHRV": "Jackson Hole", "GTFM": "Grand Targhee", "STORM": "Steamboat", "CABTP": "Winter Park",
        "SCEC2": "Arapahoe Basin", "CO070": "Copper", "SMASS": "Snowmass"}
ENSEMBLES = [("ecmwf_ifs025_ensemble", "European"), ("ecmwf_aifs025_ensemble", "European AI"), ("ncep_gefs05", "American"),
             ("ncep_aigefs025", "American AI"), ("google_weathernext2_ensemble", "Google AI")]
OURS = ("brief", "calls", "decisions", "fell")


class Git:
    """Newest files of a data branch, from origin."""

    def ls(self, branch, folder):
        r = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "--name-only", f"origin/{branch}", folder.rstrip("/") + "/"],
                           capture_output=True, text=True, check=True)
        return sorted(r.stdout.split())

    def read(self, branch, path):
        return subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{branch}:{path}"], capture_output=True, check=True).stdout.decode("utf-8")

    def tip(self, branch):
        """When the newest commit we hold of a branch was made; None if we hold none."""
        r = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cI", f"origin/{branch}"], capture_output=True, text=True)
        return iso(when(r.stdout.strip())) if r.returncode == 0 else None

    def newest(self, branch, folder, n=1, pat=r"\d+\.json$"):
        return [p for p in self.ls(branch, folder) if re.search(pat, p)][-n:]


def rows(path):
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(x for x in fh if x.strip() and not x.startswith("#")))


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%MZ")


def r1(x):
    return None if x is None else round(x, 1)


# ------------------------------------------------------------------ the brief
def sections(md):
    """{heading or '': text} for a brief's morning part; the afternoon part's text under 'Afternoon update'."""
    out, name = {"": []}, ""
    for line in md.splitlines():
        m = re.match(r"## (.+)", line)
        if m:
            name = "Afternoon update" if m[1].startswith("Afternoon update") else m[1].strip()
            out.setdefault(name, [])
        elif line.strip() == "---" and name != "Afternoon update":
            name = "foot"
            out.setdefault(name, [])
        else:
            out[name].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def lead(text):
    """The opening paragraph: the one that starts in bold."""
    m = re.search(r"^\*\*.+?(?=\n\s*\n|\n[-#|]|\Z)", text, re.S | re.M)
    return re.sub(r"\s+", " ", m[0]) if m else ""


def region_part(text, heading):
    """An afternoon update's top-level bullet for one region, its sub-bullets moved up a level."""
    got, on = [], False
    for line in text.splitlines():
        if re.match(r"- ", line):
            on = bool(re.match(rf"- \*\*{heading}\b", line))
            if on:
                got.append(line[2:])
            continue
        if on and line.startswith("  "):
            got.append(line[2:])
        elif line.strip():
            on = False
    return "\n".join(got).strip()


def brief(main):
    path = max(brief_files(main), default=None)
    if not path:
        raise ValueError("no brief")
    s = sections(path.read_text(encoding="utf-8"))
    pm = s.get("Afternoon update", "")
    pick = lambda h: next((v for k, v in s.items() if k.startswith(h)), "")
    rec = path.with_name(path.stem + ".inputs.json")
    issued = json.loads(rec.read_text(encoding="utf-8")).get("issued_utc") if rec.exists() else None
    return {"day": path.stem, "issued": issued, "url": f"https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/{path.name}",
            "lead": lead(s[""]), "pmLead": lead(pm), "picture": pick("The big picture"), "radar": pick("On the radar"), "rows": radar(pick("On the radar")),
            "fell": pick("What fell"), "regions": {k: {"am": pick(r["heading"]), "pm": region_part(pm, r["heading"])} for k, r in REGIONS.items()}}


WORDS = {"Headline": "headline", "What changed": "changed", "Overall": "overall", "Long range": "long", "Colorado": "colorado", "Utah": "utah", "Wyoming": "wyoming", "AI and regular European": "ai", "Next 15 days": "plume", "Storms": "storms"}


def dated(main):
    """[(day, slot (score_forecasts.SLOTS))] of every dated section of live/overview.md and live/states.md: an update that dated only one of them still wrote words."""
    files = [p.read_text(encoding="utf-8") for p in (main / "live" / "overview.md", main / "live" / "states.md") if p.exists()]
    return [(d, sf.label_slot(x)) for t in files for d, x in re.findall(rf"^## (?!Latest look)[^(\n]+\((\d{{4}}-\d\d-\d\d){sf.LABEL}[,)]", t, re.M)]


LOOK = r"^## Latest look \((\d{4}-\d\d-\d\d), (\d{1,2}:\d\d [ap]m)\)[ \t]*\n((?:(?!## ).*(?:\n|\Z))*)"


def look(main, today):
    """What the newest short update saw, in a sentence: {"day", "at": "4:41 pm", "text"}, from "## Latest look (YYYY-MM-DD, 4:41 pm)" in live/overview.md, which save_update.py
    writes. {} once one of the day's main updates has been written after it, by the headings; those need not take it out."""
    p = main / "live" / "overview.md"
    text = p.read_text(encoding="utf-8") if p.exists() else ""
    m = re.search(LOOK, text, re.M)
    if not m or not m[3].strip() or not m[1] <= today.isoformat():
        return {}
    at = m[1], sf.short_slot(dt.datetime.strptime(m[2], "%I:%M %p").time(), m[1])
    return {"day": m[1], "at": m[2], "text": m[3].strip()} if at > (sf.update_written(text) or ("", "")) else {}


def written_day(main, today):
    """The day of the newest words: the newest brief's, or the newest section date (dated()) where that is later. None if nothing is."""
    days = [p.stem for p in brief_files(main)] + [d for d, _ in dated(main)]
    return max((d for d in days if d <= today.isoformat()), default=None)


PARTS = {"Early check": "check", "Next ski day": "next", "Ahead": "ahead", "Avalanche and roads": "roads", "Why": "why", "Skiing": "skiing", "Days": "days",
         "Sources": "sources", "Our numbers": None, "How we did": None}      # None: the page makes these itself


def states(main, today, day):
    """live/states.md, what our updates say about each state: {region: {part: text, "nextDay": "Wed 12/23", "checkAt": "Wed 12/23, 3:50 am", "pm": True (the afternoon update's; "mid": the morning's)}}, "notes" (the technical footer) and
    "odd", what it can't place. A section older than the newest words (day: written_day) isn't shown, and that is named too."""
    p, out, odd = main / "live" / "states.md", {}, []
    names = {r["name"]: k for k, r in REGIONS.items()} | {"Notes": "notes"}
    for h, text in sections(p.read_text(encoding="utf-8")).items() if p.exists() else ():
        m = re.fullmatch(rf"({'|'.join(names)}) \((\d{{4}}-\d\d-\d\d){sf.LABEL}\)", h)
        if h and not m:
            odd.append(h)
        if not h:                   # above the first section: a state's heading there was written wrong
            odd += re.findall(rf"^#+ *(?:{'|'.join(names)})\b.*", text, re.M)
        if not m or not text.strip():
            continue
        odd += [f"{m[1]}, {x.strip()}" for x in re.findall(r"^#{1,2}(?!#| ).*|^# .*", text, re.M)]          # a heading with a "#" or its space missing
        if not (day or "") <= m[2] <= today.isoformat():
            odd.append(h)
            continue
        if m[1] == "Notes":
            out["notes"] = text
            continue
        got = out.setdefault(names[m[1]], {})
        if m[3]:
            got[sf.label_slot(m[3])] = True
        before, *parts = re.split(r"^###[ \t]*", text, flags=re.M)
        if before.strip():
            odd.append(f"{m[1]}, the text above its first part")
        for part in parts:
            title, _, body = part.partition("\n")
            t = re.fullmatch(r"(.+?)(?: \(([^)]*)\))?", title.strip())
            if not t or t[1] not in PARTS:
                odd.append(f"{m[1]}, {title.strip() or 'a part with no name'}")
            elif PARTS[t[1]] and body.strip():
                got[PARTS[t[1]]] = "\n\n".join(filter(None, (got.get(PARTS[t[1]]), body.strip())))
                if t[2] and t[1] in ("Next ski day", "Early check"):
                    got["nextDay" if t[1] == "Next ski day" else "checkAt"] = t[2]
    return out | ({"odd": odd} if odd else {})


def words(main, today, b):
    """Everything written, as the page shows it and save_update.py keeps it: (overview, states, headings not understood). b: brief(main), changed in place. The states'
    "Ahead" lists are the page's "On the radar" rows, GO and WATCH first, once live/states.md has every state; until then a brief of the same day keeps its own list.
    Words of a later day than the newest brief have none: b then keeps nothing of it, its url is None and its day is theirs."""
    day = written_day(main, today)
    o, s = overview(main, today, day), states(main, today, day)
    odd = [*o.pop("odd", ()), *s.pop("odd", ())]
    late = b and b["day"] < (day or "")
    if late:
        b |= {"day": day, "issued": None, "url": None, "regions": {}} | dict.fromkeys(("lead", "pmLead", "picture", "radar", "fell"), "")
    if late or b and any("ahead" in s.get(k, {}) for k in REGIONS) and all(k in s for k in REGIONS):
        b["rows"] = sorted((x for k in REGIONS for x in ahead(s.get(k, {}).get("ahead"))), key=lambda x: ("GO", "WATCH").index(x["call"]) if x.get("call") in ("GO", "WATCH") else 2)
    return o, s, odd


def ahead(text):
    return [] if not text else radar(text) or [{"plain": re.sub(r"\s+", " ", re.sub(r"^- ", "", x)).strip()} for x in re.split(r"\n(?=- )", text)]


# the maps and charts the new app can put on a card, by the name an update writes (v2/story.js, MAPS and CHARTS)
SHOW = ("snow", "pattern", "models", "jet", "moisture", "days", "amounts", "timing", "runs", "mornings", "lows", "size", "forecasters")
# "; show:" with, in order: a list of any small words that ends its line or its comment; two or more names the app has; one of them with nothing after it, or a new sentence.
# Else the mark alone goes and the words stay: "size matters here." is the paragraph's own
NAMES = rf"(?:{'|'.join(SHOW)})\b"
SHOWN = (r"\s*;\s*show\b\s*:?\s*(?:(?-i:[a-z0-9]+(?:-[a-z0-9]+)*(?:(?:\s*,\s*|\s+and\s+)[a-z0-9]+(?:-[a-z0-9]+)*)*)(?=\s*(?:$|[-–—]+\s*>))"
         rf"|{NAMES}(?:\s*,\s*{NAMES})+|{NAMES}(?=\s*(?:,|$|[-–—]+\s*>|(?-i:[A-Z]))))?")
DATES = rf"\d{{4}}-\d\d-\d\d(?:\s+to\s+\d{{4}}-\d\d-\d\d)?(?:\s*;\s*hangs on\b)?(?:{SHOWN})?"
# a comment, whole or broken, and never the words beside it. In order: a whole one; a days line that lost a bracket or both; one with no dates to read; its end, left on the next line; a bare bracket
END = r"(?:--+|[–—]-*)\s*>"
MARK = re.compile(rf"<(?:!|--)[^<>]*?[-–—]\s*>|(?:<[\s!–—-]*|!?--+\s*)?\bdays\s*:\s*{DATES}(?:\s*[-–—]+\s*>)?|<[\s!–—-]*days\s*:[^.!?<>]*$|^\s*days\s*:[^.!?<>]*{END}|(?:\bto\s+)?{DATES}\s*{END}|<![-–—]*|<--+|{END}", re.I)
DAYS_LINE = re.compile(r"<!--\s*days:\s*(\d{4}-\d\d-\d\d)\s+to\s+(\d{4}-\d\d-\d\d)\s*(;\s*hangs on)?\s*(?:;\s*show:\s*([a-z]+(?:\s*,\s*[a-z]+)*))?\s*-->")


def story(text):
    """The days lines the updates write above Overall's paragraphs (pipeline/SCAN.md, "Overall, its shape"), taken out: (text as a reader sees it, its paragraphs, what is
    wrong with a line). A paragraph is {"from", "to" (ISO; None with no line that can be read), "hangs", "text"}, and "show" where its line names the maps and charts it wants
    (`; show: lows, runs`; a name that isn't in SHOW is told of and left out). A text with no mark comes back as it is."""
    if not any(MARK.search(x) for x in text.split("\n")):
        return text, [], []
    paras, wrong, mark, lines = [], [], None, []

    def end():
        nonlocal mark
        if lines:
            paras.append((mark or {"from": None, "to": None, "hangs": False}) | {"text": "\n".join(lines).strip()})
            mark = None
            lines.clear()
    for line in [*text.split("\n"), ""]:
        marks, rest = MARK.findall(line), MARK.sub("", line)
        if marks or not rest.strip():
            end()
        for x in marks:
            m = DAYS_LINE.fullmatch(x.strip())
            try:
                a, b = (dt.date.fromisoformat(m[i]) for i in (1, 2))
                good = a <= b
            except (TypeError, ValueError):         # no days line at all; Feb 30
                good = False
            if mark or not good:
                wrong.append(f"{x.strip()[:80]} " + ("has another days line under it, and no paragraph" if good else "can't be read"))
            names = re.split(r"\s*,\s*", m[4]) if good and m[4] else []
            wrong += [f"{x.strip()[:80]} asks for {n!r}, which is no map or chart the app has" for n in names if n not in SHOW]
            mark = {"from": m[1], "to": m[2], "hangs": bool(m[3])} | ({"show": known} if (known := [n for n in names if n in SHOW]) else {}) if good else mark
        if rest.strip():
            lines.append(rest.rstrip())
    if mark:
        wrong.append("the last days line has no paragraph under it")
    return "\n\n".join(p["text"] for p in paras), paras, wrong


def overview(main, today, day):
    """live/overview.md, by section: {"overall", "ai"} always (None where there is nothing current); "headline", "long", "colorado", "utah", "wyoming", "pm"
    (Overall is the afternoon update's), "mid" (it is the morning one's), "aiDay", "aiRun" where there is one; "plume", "plumeDay", "plumeRun", the read above the 15-day snow chart, where there is one; "odd", headings it doesn't know. Every section shows only on the day of
    the brief it restates (day: written_day()); "story", Overall by paragraph with the days each is about (story()), where a days line can be read; "look" what a later short update saw (look()), but the notes on the two European ensembles and the 15-day read for two days (the page dates them)."""
    p = main / "live" / "overview.md"
    out = {"overall": None, "ai": None} | {"look": x for x in [look(main, today)] if x}
    for h, text in sections(p.read_text(encoding="utf-8")).items() if p.exists() else ():
        m = re.fullmatch(rf"({'|'.join(WORDS)}) \((\d{{4}}-\d\d-\d\d){sf.LABEL}(?:, run (\S+))?\)", h)
        text, told, _ = story(text)
        try:
            on = m and dt.date.fromisoformat(m[2])
        except ValueError:          # Feb 30
            m = on = None
        if h and not m:
            if not re.match(LOOK, f"## {h}\n"):
                out.setdefault("odd", []).append(h)
        elif m and m[1] in ("AI and regular European", "Next 15 days"):
            if 0 <= (today - on).days <= 2 and text.strip():
                k = WORDS[m[1]]
                out |= {k: text, f"{k}Day": m[2], f"{k}Run": m[4]}
        elif m and m[2] == day and text.strip():
            by = sf.label_slot(m[3])
            out |= {WORDS[m[1]]: text} | ({"pm": by == "pm"} | ({"mid": True} if by == "mid" else {}) if m[1] == "Overall" else {})
            if m[1] == "Overall" and any(p["from"] for p in told):
                out["story"] = told
    return out


SIDES = re.compile(r"\*\*(?:the\s+)?(case for|case against|in your shoes)\s*(?:[:.]\s*\*\*|\*\*\s*:)\s*", re.I)
SIDE = {"case for": "for", "case against": "against", "in your shoes": "shoes"}
QUESTION = re.compile(r"\*\*(?:Question|Still open)[^*]*(?::\s*\*\*|\*\*\s*:)")
DECIDE = r"(?:^|(?<=[.!?)\"”*])\s+)(?=\**Decide\b%s)"             # a sentence of its own; with DAY, one that gives the day
DAY = r"[^.;]{0,40}?\b(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*|\d+/\d+|today|tonight|tomorrow)\b"


def side_parts(text):
    """[words before the first of those labels, a label, its words, a label, its words, ...]. A label with its words in the same bold ("**In your shoes: I'd go.**") counts;
    any other bold words, a point's lead among them, are words."""
    return SIDES.split(re.sub(r"\*\*((?:(?:the )?case (?:for|against)|in your shoes):)\s+([^*]+)\*\*", r"**\1** \2", text, flags=re.I))


def decided(text):
    """(text without the first sentence that gives the day we decide, [that sentence] or [])."""
    first, *when = re.split(DECIDE % DAY, text, maxsplit=1)
    if not when:
        return text, []
    said, *after = re.split(r"(?<=[.!?*])\s+(?=[^a-z\s])", when[0], maxsplit=1)
    return " ".join([first, *after]), [said]


def sides(row):
    """A row with the labels an open trip had through Dec 26 2026 (its words are paragraphs since: told()) taken out of its words into fields of their own, in whatever order they stand, before a question or
    after it: "for", "against", "shoes", each only where something is said, and "decide", the sentence with the day we decide (before the first label, or closing the last
    part). A "Decide" inside a case stays there. Changes the row and returns it; a second time changes nothing."""
    text, ask = side_parts(row.get("text", "")), side_parts(row.get("ask", ""))
    parts = [(SIDE[k.lower()], said) for p in (text, ask) for k, said in zip(p[1::2], p[2::2])]
    if not parts:
        return row
    first, when = decided(text[0])
    k, last = parts[-1]
    last, *end = re.split(DECIDE % ("" if k == "shoes" else DAY + "[^*]*$"), last, maxsplit=1)
    parts[-1] = k, last
    for k, said in parts:
        if re.search(r"\w", said):
            row[k] = " ".join(filter(None, (row.get(k), said.strip())))
    if when + end:
        row["decide"] = " ".join(x.strip() for x in when + end)
    row["text"] = first.strip(" ,")
    if ask[1:]:
        row["ask"] = ask[0].strip()
    return row


def paragraphs(words):
    """The words of one "Ahead" bullet: [its own line, the first paragraph under it, ...], each on one line."""
    words = re.sub(r"\*\*((?:Question|Still open)[^*:]*:)\s+([^*]+)\*\*", r"**\1** \2", re.sub(r"(\n[ \t]*)[-*]\s+", r"\1", words))
    return [re.sub(r"\s+", " ", x).strip() for x in re.split(r"\n\s*\n", words) if x.strip()]


def told(words):
    """The words of one "Ahead" bullet, nested bullets and all, as fields: "text", "ask" (its question) and, for an open trip told in paragraphs under its line
    (SCAN.md, "An open trip, told in paragraphs"), "take", the list of them, and "decide", the sentence with the day we decide: on its line, or a paragraph of its
    own at the end. One with the older labels, or no paragraphs, is read as before: sides()."""
    line, *under = paragraphs(words) or [""]
    if not under or side_parts(" ".join([line, *under]))[1:]:
        text, _, ask = QUESTION.sub("\0", " ".join([line, *under]), count=1).partition("\0")
        return sides({"text": text.strip(" ,"), "ask": ask.strip()})
    cut = [QUESTION.sub("\0", x, count=1).partition("\0") for x in (line, *under)]
    (line, *take), ask = [x[0].strip(" ,") for x in cut], " ".join(x[2].strip() for x in cut if x[2])
    text, when = decided(line)
    take = [x for x in take if x]
    if take and not when and re.match(DECIDE % DAY, take[-1]):
        when = [take.pop()]
    return {"text": text.strip(" ,"), "ask": ask} | ({"take": take} if take else {}) | ({"decide": when[0].strip()} if when else {})


def radar(text):
    """The brief's "On the radar" bullets, `**when · where (Tier n): status** the rest`, taken apart so the page can set them as rows.
    A bullet written another way becomes {"plain": its text}. None if no bullet can be read, or if there is text outside them: the page then shows
    the section as it stands. An open trip's paragraphs, indented under its bullet, become a field of their own (told())."""
    out = []
    first, *bullets = re.split(r"^- ", text, flags=re.M)
    if first.strip():
        return None
    for b in bullets:
        if re.search(r"\n[ \t]*\n\S", b):           # a paragraph after the list; an indented one is the bullet's own
            return None
        b = b.strip()
        m = re.match(r"\*\*([^*]+?) · ([^*]+?)\*\*(.*)", b, re.S)
        if not m:
            out.append({"plain": re.sub(r"\s+", " ", b)})
            continue
        when, head = (re.sub(r"\s+", " ", x) for x in m.groups()[:2])
        where, _, status = head.partition(":")
        where = where.rstrip(" .")
        t = re.fullmatch(r"(.+?)(?:, (Tier \d.*)| \((Tier \d[^)]*)\))", where)
        call = re.match(r"(?:still )?(GO|WATCH|SKIP)\b[ ,.]*(.*)", status.strip())
        out.append({"when": when, "where": t[1] if t else where, "tier": (t[2] or t[3]) if t else "", "call": call[1] if call else "",
                    "status": (call[2] if call else status.strip()).rstrip("."), **told(m[3])})
    return out if any("when" in r for r in out) else None


START = re.compile(r"\bstart=(chart|utah)\b")       # in a row's note: which chart our number began from, the 15-day one or Utah's (v2/UPDATES.md)


def our_calls(main, today):
    """{site: [card, ...]} of the newest issue day, windows not yet fully reported. A brief logs no new row for a storm already
    falling, so an earlier day's call also stays until its last report, if its first report is in and no newer call covers those mornings.
    Two windows of one day that share a morning: the one logged later is the call, as it is the one graded (score_forecasts.py header, "Standing
    forecast"). A row for the mornings a storm gained after its number was fixed is no second call: it is on the storm's card, as `added`.
    Nor is one for the mornings left of a storm already falling: the storm keeps its card and last number before it began, with that row as `rest` (rests())."""
    log, last, by = [r for r in bs.read_forecasts(main) if not sf.late_row(r)], {}, {}
    for r in log:   # by: the update that logged a row; for any other row (a chat's), the latest one above it of its site and day
        k = r["issued"].strip(), r["site"].strip()
        by[id(r)] = last[k] = max(last.get(k, "am"), sf.slot(r))
    timed = lambda r: sf.logged_time(r) if sf.run_of(r) != sf.SHORT or sf.in_updates(r["issued"]) else None   # noqa: E731   before the start only a short update's row has a time
    clock = lambda r: (timed(r) or dt.time(23, 59), "" if timed(r) else by[id(r)])   # noqa: E731   no time: by update
    log = sorted(log, key=clock)
    ours = [((r["issued"].strip(), r["site"].strip(), *sf.snow_window(r)[:2]), r) for r in bs.system_ranged(log)]
    newest = sorted({k: (k[0], clock(r), -k[2].toordinal(), n) for n, (k, r) in enumerate(ours)}.items(), key=lambda x: x[1], reverse=True)   # one update: the earlier window
    held = []
    for k, _ in newest:
        if not any(k[:2] == h[:2] and sf.share_morning(k[2:], h[2:]) for h in held):
            held.append(k)
    began = {k[1:]: m[1] for k, r in sorted(ours, key=lambda x: (x[0][0], clock(x[1]))) if (m := START.search(r.get("note") or ""))}      # the last look that says it
    looks = sorted({k[0] for k, _ in ours}, reverse=True)
    issued = looks[0] if looks else None
    rest, inside, tail = rests(main, today, dict(ours), [k for k, _ in newest], held, looks[:7])
    number = lambda k: {"issued": k[0], "first": k[2].isoformat(), "last": k[3].isoformat(), **{x: sf.num(dict(ours)[k][f"snow_{x}"]) for x in ("lo", "ml", "hi")}}   # noqa: E731
    out, left, lost = {}, {}, {id(r): k[0] for k, r in ours if k not in held and k not in rest or k in inside}   # a lost window still counts in an earlier day's trend
    for look, c in [(d, c) for d in looks[:7] for c in bv.calls([r for r in log if lost.get(id(r)) != d], d, afternoon=True)]:
        key = look, c["site"], c["first"], c["last"]
        end = left[key]["last"] if key in left else c["last"].isoformat()
        if key not in rest and (end < today.isoformat() or any(k["first"] <= end and c["first"].isoformat() <= (k.get("rest") or k)["last"] for k in out.get(c["site"], []))):
            continue
        if key not in rest and key not in tail and look != issued and c["first"] > today:
            continue
        b = bs.band(c["lo"], c["ml"], c["hi"]) if c["ok"] else None
        head, dates = bv.window_text(c["first"], max(c["last"], dt.date.fromisoformat(end)))      # a storm that grew: all its mornings
        ch = bv.change(c, dt.date.fromisoformat(look))
        al = c["alone"]
        card = {
            "issued": look, "first": c["first"].isoformat(), "last": c["last"].isoformat(), "head": head, "dates": dates,
            "lo": c["lo"], "ml": c["ml"], "hi": c["hi"], "band": b, "odds": bv.odds(c),
            "change": ch and {"by": ch[0], "since": ch[1]}, "trend": [{"day": d, "pm": u == "pm", "ml": v} | ({"mid": True} if u == "mid" else {"at": sf.clock(dt.time.fromisoformat(u[-5:]))} if "+" in u else {}) for d, u, v in c["trend"]],
            "alone": al and {"day": al["day"].isoformat(), "lo": al["lo"], "ml": al["ml"], "hi": al["hi"]}, "start": began.get((c["site"], c["first"], c["last"]))}
        if key in tail:
            card["part"] = number(tail[key])
        if key in rest:                      # its storm's own card comes later: that number is older
            left[rest[key]] = {x: card[x] for x in ("issued", "first", "last", "dates", "lo", "ml", "hi", "band", "odds", "alone")}
            continue
        if key in left:
            card["rest"] = left[key]
            grown = [{"first": a.isoformat(), "last": b.isoformat(), **{x: sf.num(r[f"snow_{x}"]) for x in ("lo", "ml", "hi")}}
                     for (d, site, a, b), r in dict(ours).items() if (d, site) == (left[key]["issued"], c["site"]) and (d, site, a, b) in inside and a > c["last"]]
            if grown:
                card["added"] = sorted(grown, key=lambda x: x["first"])
        out.setdefault(c["site"], []).append(card)
    for (look, site, a, b), r in reversed(ours):   # newest first
        for k in out.get(site, []) if look == issued else []:
            first, new = dt.date.fromisoformat(k["first"]), {"first": a.isoformat(), "last": b.isoformat(), **{x: sf.num(r[f"snow_{x}"]) for x in ("lo", "ml", "hi")}}
            fixed = sf.logged_time(r) and sf.logged_at(r) > sf.cutoff(first, sf.GRADED)
            if k["issued"] == look and fixed and k["first"] < new["first"] and new["last"] <= k["last"] and b >= today and new["ml"] is not None and not any(
                    sf.share_morning((x["first"], x["last"]), (new["first"], new["last"])) for x in k.get("added", [])):
                k["added"] = sorted(k.get("added", []) + [new], key=lambda x: x["first"])
    for v in out.values():
        v.sort(key=lambda k: k["first"])
    timing = bv.days(bv.read_timing(main), issued, afternoon=True) if issued else []
    return issued, out, [{"site": d["site"], "day": d["day"].isoformat(), "inches": d["inches"], "report": d["report"]} for d in timing]


def rests(main, today, rows, newest, held, looks):
    """({the row for what is left of a falling storm: that storm's call}, the other rows it stands in for, {a row for a later part of one, on its own card: that call}),
    all as our_calls()'s keys (issue day, site, first, last).
    The convention: while a storm falls, each update that has the reports (not the overnight one) logs a row from the first morning not yet reported to the storm's last. It is known by its dates: issued once
    the call's first morning has come, starting inside the call's mornings and no later than the next one. It may run past the call's last morning (the storm
    grew), and the next day's row then starts inside that. The newest one counts, until its own first morning is reported or past: what is left of it then
    isn't known, and the storm goes back to its card without one (day_split.left() says what it can). If the storm grew, that card would lose its new
    mornings, so the row stays up on a card of its own, which names the call it belongs to (`part`).
    An update may split what is left into rows side by side (the 27th alone, then the 28th to 29th). The first still ahead is the `rest`, each later one a card
    with its `part`. Any other row that starts inside the mornings of a storm already falling is no new storm, so it is never taken for a call from before one."""
    storms, reported, one = [], sf.load_reported(main), dt.timedelta(1)
    far = lambda k: k[2] > dt.date.fromisoformat(k[0]) + one   # noqa: E731   leaves out the next morning
    for k in sorted(reversed(newest), key=lambda k: (k[0], far(k), k[2] if far(k) else dt.date.min)):      # a day's row for the next morning before those after it
        look, site, a, b = k
        day = dt.date.fromisoformat(look)
        s = next((s for s in reversed(storms) if s["call"][1] == site and s["call"][2] <= day and s["call"][2] < a <= s["end"]), None)
        if s and far(k):
            if k in held:
                s["rows"] += [k] if s["rows"] and s["rows"][-1][0] == look and s["rows"][-1][3] + one == a else []
                s["end"] = max(s["end"], b)
        elif s and None not in (sf.num(rows[k][f"snow_{x}"]) for x in ("lo", "ml", "hi")) and not any(
                h[:2] == k[:2] and sf.share_morning(h[2:], k[2:]) and not a <= h[2] <= h[3] <= b for h in held):      # a later row of that day has other mornings
            s["rows"], s["end"] = [k], max(s["end"], b)
        elif k in held and day < a:
            storms.append({"call": k, "end": b, "rows": []})
    out, inside, tail = {}, set(), {}
    for s in storms:
        call, had = s["call"], s["rows"]
        if not had or call[0] not in looks:
            continue
        slug = next(x["slug"] for x in REPORTS[call[1]] if x["primary"])
        ahead = [k for k in had if k[2] > today or k[2] == today and (reported.get((slug, k[2].isoformat())) or {}).get("snow") is None]
        if not ahead and had[-1][3] > call[3]:
            tail[had[-1]] = call
            continue
        out |= {k: call for k in ahead[:1]}
        tail |= {k: call for k in ahead[1:]}
        alone = {x for x in held if x[0] == looks[0] and not (ahead and sf.share_morning(x[2:], ahead[0][2:]))}      # a newest number for other mornings keeps its card
        inside |= {x for x in newest if x[1] == call[1] and dt.date.fromisoformat(x[0]) >= call[2] and call[2] <= x[2] and x[3] <= s["end"] and x not in out and x not in tail
                   and not (x in alone and far(x))}
    return out, inside, tail


def stamp(r):
    """When a decisions.csv row was made. No readable time: the start of its issue day, so it never displaces a timed row of that day (brief_check.py
    sorts a blank the same way). No readable date: before everything."""
    try:
        day = dt.date.fromisoformat(r["issued"])
    except (ValueError, TypeError):
        return dt.datetime.min.replace(tzinfo=UTC)
    try:
        clock = dt.datetime.strptime(r["time"], "%H:%M").time()
    except (ValueError, TypeError):
        clock = dt.time()
    return dt.datetime.combine(day, clock, MT).astimezone(UTC)


def decisions(main, today, now=None):
    """Each region's calls still ahead. The log's own rule (score_forecasts.py, "Decision log"): a row holds its days until a newer
    row for the region covers them, whatever the tier. So every day belongs to its newest row, and a row shows once per unbroken
    run of days it still holds. Newest is by stamp(), the lower line winning a tie: a chat's unsaved row is appended late with its own
    earlier stamp (SCAN.md Write step 3). A short update's row from 9 pm on doesn't hold the next day (score_forecasts.py, "Short updates"). now: leave out rows stamped after it."""
    held = {}
    for r in sorted((r for r in rows(main / "live" / "decisions.csv") if now is None or stamp(r) <= now), key=stamp):
        key = next((k for k, v in REGIONS.items() if v["log"] == r["region"]), None)
        if r["kind"] == "call" and key and r["ski_from"]:
            a, b = (dt.date.fromisoformat(r[c] or r["ski_from"]) for c in ("ski_from", "ski_to"))
            for n in range((b - a).days + 1):
                if not (sf.run_of(r) == sf.SHORT and sf.too_late(sf.SHORT, dt.date.fromisoformat(r["issued"]), stamp(r).astimezone(MT).time(), a + dt.timedelta(days=n))):
                    held.setdefault(key, {})[a + dt.timedelta(days=n)] = r
    out = {}
    for key, days in held.items():
        runs = []
        for d in sorted(days):
            if runs and runs[-1][0] is days[d] and runs[-1][2] == d - dt.timedelta(days=1):
                runs[-1][2] = d
            else:
                runs.append([days[d], d, d])
        got = [{"call": r["call"], "site": r["site"], "alt": r["alt_sites"].split(), "from": a.isoformat(), "to": b.isoformat(),
                "best": r["best_day"] if a.isoformat() <= r["best_day"] <= b.isoformat() else "", "conf": r["conf"], "tier": r["tier"],
                "issued": r["issued"], "time": r["time"]} for r, a, b in runs if b >= today]
        if got:
            out[key] = got
    return out


def asks(main, now):
    """[{day, region, call, site} or {day, region, inches: [[site, amount], ...]}], newest first: the ski days the log still wants an answer for."""
    s = sf.score_decisions(main, now)
    if not s:
        return []
    held = {x["key"]: x["c"] for x in s["days"]}
    out = [{"day": d.isoformat(), "region": r, "call": held[r, d]["call"], "site": (held[r, d]["sites"] or [""])[0]} for r, d in s["asked"]["waiting"]]
    out += [{"day": m["key"][1].isoformat(), "region": m["key"][0], "inches": [list(x) for x in m["made"]]}
            for m in s["missed"] if m["state"] == "unknown" and 0 < (s["today"] - m["key"][1]).days < sf.DLOG_MISSING]
    return sorted({x["day"]: x for x in reversed(out)}.values(), key=lambda x: x["day"], reverse=True)


def amount(r):
    """A row's logged snow in words, or None when it has none or its summary gives the same numbers."""
    lo, hi, said = r.get("snow_lo"), r.get("snow_hi"), r["summary"]
    if not hi and not lo:
        return None
    a, b = re.escape(lo or ""), re.escape(hi or "")
    if re.search(rf"(?<![\d.]){a}(-|–| to ){b}(?![\d.]\d|\d)" if lo and hi else rf"(under|up to|below|less than|at most) {b}(?!\d)|(?<![\d.-]){b} in" if hi else rf"(?<![\d.-]){a}(\+| in)", said):
        return None
    inches = f'{lo}–{hi}"' if lo and hi and lo != hi else f'{hi}"' if lo and hi else f'up to {hi}"' if hi else f'{lo}" or more'
    where = r.get("stake") or r.get("site") or "snow"
    return f"{where[0].upper()}{where[1:]}: {inches}" + (f", {r['window_stated']}" if r.get("window_stated") else "")


def experts(main, now):
    got = {k: {} for k in [*REGIONS, "big"]}
    for r in rows(main / "live" / "experts.csv"):
        read = when(r["read_utc"])
        key = EXPERT_REGION.get(r["region"], "big")
        if not read or now - read > dt.timedelta(hours=48) or read > now or not r["summary"]:
            continue
        t = when(r["issued_utc"]) or read
        old = got[key].get(r["author"])
        item = {"who": r["author"], "posted": iso(t), "exact": bool(r["issued_utc"]), "url": r["url"], "says": [x for x in (r["summary"], amount(r)) if x]}
        if old and old["url"] == item["url"]:
            old["says"] += [x for x in item["says"] if x not in old["says"]]
        elif not old or old["posted"] <= item["posted"]:
            got[key][r["author"]] = item
    return {k: sorted(v.values(), key=lambda x: x["posted"], reverse=True) for k, v in got.items()}


# ------------------------------------------------------------------ models
def fam_cum(j, text):
    """{family: {day: [inches since the run began, lines overlap?]}} at 12Z, plausible steps only (or pinned to within an inch by the steps around). text: the same run's
    pooled Min-Max tables where the site has them (Alta), else None."""
    out = {}
    for fam in ("gefs", "ecmwf"):
        ok = plausible(j, text, fam)
        good = [(-1, 0.0)] + [(i, ok[x][0]) for i, x in enumerate(j["times"]) if ok[x][0] is not None]      # nothing has fallen when the run begins
        out[fam] = {}
        for i, (x, flag) in enumerate(zip(j["times"], j["flags"][fam])):
            if when(x).hour != 12:
                continue
            v, about = ok[x][0], flag == "overlap"
            if v is None:
                # A running total never falls, so a refused step lies between its accepted neighbours: the middle, where that is good to an inch
                lo, hi = [q for k, q in good if k < i][-1:], [q for k, q in good if k > i][:1]
                if lo and hi and abs(hi[0] - lo[0]) <= 2:
                    v, about = round((lo[0] + hi[0]) / 2, 2), True
            if v is not None:
                out[fam][x[:10]] = [v, about]
    return out


def fam_mornings(cum):
    """Report morning -> {gefs, ecmwf, about, one}: the 24 h inches (12Z to 12Z) per family; a missing end leaves it out.
    about: a line was overlapped at an end, so that number is good to about a line's width. one: at both ends and with one number, so only one line was read
    (where the European's value was refused its number is the middle of its own steps, not the American line's)."""
    out = {}
    for fam, v in cum.items():
        for day, (x, over) in v.items():
            was = v.get((dt.date.fromisoformat(day) - dt.timedelta(1)).isoformat())
            if was:
                d = out.setdefault(day, {})
                d[fam] = r1(max(0, x - was[0]))
                if over or was[1]:
                    d["about"] = True
                if fam == "ecmwf" and d.get("gefs") == d[fam] and over and was[1]:
                    d["one"] = True
    return out


def next_report(now):
    """The next morning report's end: the first 12Z (5 am MST, where most of our resorts' reports end) still to come."""
    end = now.astimezone(UTC).replace(hour=12, minute=0, second=0, microsecond=0)
    return end if end > now else end + dt.timedelta(days=1)


def short_morning(mean, water, end):
    """Utah's RRFS ensemble for the 24 h to `end`: (average inches, [lowest, highest member] or None), or None where the runs do not cover it.
    `mean` {run start: {lead: inches of snow since the start}}, off the chart; `water` {run start: {member: {lead: inches}}}, NOAA's own numbers.
    The newest run counts; the hours before it began come from the run before that saw both ends of them, the same in the lowest and the highest.
    Utah draws the members' snow only as lines, so a member's snow is its water times the average's snow for its water (against 45 charts' own ends
    at hour 60: median miss 0.1", nine in ten under 0.5"). No range without all the run's members, five or more, or under 0.2" on average."""
    hour = lambda run, t: int((t - run).total_seconds() // 3600)

    def at(run, t):
        v, h = mean[run], hour(run, t)
        if h in v:
            return v[h]
        return (v[h - 1] + v[h + 1]) / 2 if h - 1 in v and h + 1 in v else None         # one hour the chart hid

    if not mean:
        return None
    new, a, before, start = max(mean), end - dt.timedelta(days=1), 0, 0
    if a >= new:
        start = at(new, a) if a > new else 0
    else:
        sums = [at(r, new) - at(r, a) for r in sorted(mean) if r <= a and at(r, new) is not None and at(r, a) is not None]
        before = max(0, sums[-1]) if sums else None
    if None in (before, start, at(new, end)):
        return None
    snow = max(0, at(new, end) - start)
    ends = [(0 if a <= new else w.get(hour(new, a)), w.get(hour(new, end))) for w in water.get(new, {}).values()]
    if len(ends) < 5 or any(None in e for e in ends) or before + snow < 0.2 or sum(q - p for p, q in ends) <= 0:
        return round(before + snow, 2), None
    fell = [max(0, q - p) for p, q in ends]
    return round(before + snow, 2), [round(before + snow * len(fell) * w / sum(fell), 2) for w in (min(fell), max(fell))]


def models(git, runs, now, problems, maps):
    out, head = {c: {"mornings": {}} for c in SITES}, {}
    today = now.astimezone(MT).date()

    def part(name, f):
        try:
            f()
        except Exception as e:  # noqa: BLE001  one missing source must not take the page down
            problems.append({"what": name, "why": f"{type(e).__name__}: {e}"[:200]})

    def put(code, day, **kv):
        out[code]["mornings"].setdefault(day, {}).update(kv)

    def fresh(run, hours):
        if now - run > dt.timedelta(hours=hours):
            raise ValueError(f"newest run is {iso(run)}")
        return iso(run)

    def nbm():
        for k in REGIONS:
            j = json.loads((maps / f"snow-{k}.json").read_text())
            head["nbm"] = {"run": fresh(when(j["run"]), 36)}
            for c, v in j["sites"].items():
                for f, x in zip(j["frames"], v):
                    if f["morning"] > today.isoformat():
                        put(c, f["morning"], nbm=x)
                    elif f["morning"] == today.isoformat():
                        out[c]["this_morning"] = x          # for new_snow() until the report is in
            for c, v in j.get("steps", {}).items():         # not in a file made before Dec 24 2026
                out[c]["nbm6"] = {"from": j["from"], "in": v}

    def nbm_temps():
        j = json.loads(git.read("flow", git.newest("flow", "runs/nbm")[-1]))
        head["nbm_temps"] = fresh(when(j["run"]), 36)
        for c, s in j["sites"].items():
            for d in s["days"]:
                if d["morning"] > today.isoformat():
                    put(c, d["morning"], lo=d["t_lo_f"], hi=d["t_hi_f"], gust=d["gust_max_mph"])

    def nws():
        paths = git.newest("flow", "runs/nws", 48)   # about a day and a half: late in the evening, tomorrow's first step began 18 h ago
        snaps = [(pathlib.PurePosixPath(p).stem, json.loads(git.read("flow", p))) for p in paths]
        head["nws"], old = {}, []
        for c in SITES:
            g = next((d["sites"][c] for _, d in reversed(snaps) if (d.get("sites") or {}).get(c)), None)
            if not g:
                continue
            if g.get("fetched") and now - when(g["fetched"]) > dt.timedelta(hours=18):
                old.append(bv.NAMES[c])
                continue
            head["nws"][c] = {"office": g["wfo"], "issued": iso(when(g["update"])), "ft": g.get("elev_ft")}
            out[c]["steps"] = [{"t": r["t"], "lo": r["t_lo_f"], "hi": r["t_hi_f"], "wind": r["wind_mph"], "dir": r["wind_dir"], "gust": r["gust_mph"],
                                "snow": r["snow_in"], "sky": r["sky"], "wx": r["wx"], "pop": r["pop"]} for r in g["rows"]]
            for k in range(1, 8):
                d = today + dt.timedelta(k)
                try:
                    xs, issues = nr.pieced(snaps, c, d, now)
                except ValueError:
                    continue
                put(c, d.isoformat(), nws=r1(sum(xs)), **({"nwsParts": True} if len(set(issues)) > 1 else {}))
        if old:
            raise ValueError(f"not read for over 18 h: {', '.join(old)}")

    def utah():
        head["utah"] = {}
        for c in SITES:
            name = "alta" if c == "CLN" else c.lower()
            got = git.newest(runs, f"utah/{name}-fam", 4)
            for p in reversed(got):
                j = json.loads(git.read(runs, p))
                if j["status"] != "read":
                    continue
                run = dt.datetime.strptime(j["run"], "%Y%m%d%H").replace(tzinfo=UTC)
                if now - run > dt.timedelta(hours=48):
                    break
                try:
                    text = json.loads(git.read(runs, f"utah/alta/{j['run']}.json")) if c == "CLN" else None
                except subprocess.CalledProcessError:
                    break                   # no table to check this reading against
                head["utah"][c] = iso(run)
                out[c]["cum"] = fam_cum(j, text)
                for day, v in fam_mornings(out[c]["cum"]).items():
                    if day > today.isoformat():
                        put(c, day, **v)
                break

    def rrfs():
        head["rrfs"] = {}
        best, wet = {}, {}
        for p in git.newest(runs, "rrfs", 2, r"/\d{8}\.csv$"):
            for r in csv.DictReader(git.read(runs, p).splitlines()):
                if r["part"] == "B" and r["member"] == "mean" and r["var"] == "snow_utah" and r["status"] == "verified" and r["value_in"]:
                    best.setdefault((r["site"], r["run_utc"]), {})[int(r["lead_h"])] = float(r["value_in"])
                elif r["part"] == "A" and r["var"] == "apcp" and r["status"] == "ok" and r["value_in"]:
                    wet.setdefault((r["site"], r["run_utc"]), {}).setdefault(r["member"], {})[int(r["lead_h"])] = float(r["value_in"])
        for c in SITES:
            run = max((k[1] for k, v in best.items() if k[0] == c and len(v) >= 55), default=None)
            if not run:
                continue
            t0, v = dt.datetime.strptime(run, "%Y%m%d%H").replace(tzinfo=UTC), best[c, run]
            if now - t0 > dt.timedelta(hours=36):
                continue
            head["rrfs"][c] = iso(t0)
            mine = lambda d: {dt.datetime.strptime(k[1], "%Y%m%d%H").replace(tzinfo=UTC): x for k, x in d.items() if k[0] == c}
            got = short_morning({r: x for r, x in mine(best).items() if len(x) >= 55}, mine(wet), next_report(now))
            if got:
                out[c]["short"] = {"rrfs": got[0], "range": got[1]}
            hs = [h for h in range(1, 61) if h in v and (h - 1 in v or h == 1)]
            out[c]["hourly"] = [{"t": iso(t0 + dt.timedelta(hours=h)), "in": round(max(0, v[h] - (v.get(h - 1, 0) if h > 1 or v.get(0, 0) < .05 else 0)), 4)} for h in hs]      # more than line noise at hour 0 is the line already climbing

    def ensembles():
        head["ens"] = {}
        for mid, label in ENSEMBLES:
            j = json.loads(git.read("flow", git.newest("flow", f"runs/{mid}")[-1]))
            run = dt.datetime.strptime(j["run"], "%Y%m%d%H").replace(tzinfo=UTC)
            head["ens"][label] = fresh(run, 48)
            for c, s in j["sites"].items():
                days = {d: round(100 * v["p_wet"]) for d, v in s["days"].items() if d >= today.isoformat() and v["hours"] >= 23 and v["p_wet"] is not None}
                out[c].setdefault("wet", {})[label] = days
                if mid == "ecmwf_ifs025_ensemble":
                    ground = SITES[c]["grid_m"][mid]
                    out[c]["flow"] = [{"t": x["valid"], "dir": x["dir"], "agree": x["agree"], "kt": x["wind"], "c": x["temp"]}
                                      for x in s["steps"] if when(x["valid"]) >= now - dt.timedelta(hours=6) and x["dir"] is not None and (x.get("z700") or 0) >= ground]

    for name, f in (("NBM by resort", nbm), ("NBM temperature and gusts", nbm_temps), ("NWS grid", nws), ("Utah Snow Ensemble", utah), ("Short-range ensemble", rrfs), ("Ensembles", ensembles)):
        part(name, f)
    for c in out:
        out[c]["mornings"] = [{"d": d, **v} for d, v in sorted(out[c]["mornings"].items())]
    return out, head


# ------------------------------------------------------------------ what fell
AIR_RUNS = 6                            # European runs read back for the air while snow already on the ground was falling


def air(git, sites):
    """{site: {time (Z): (700 mb C, share of members with 1 mm+)}}, each time from the newest European ensemble run that has it. Also where 700 mb is under the model's ground: app_days.py says why."""
    out = {c: {} for c in sites}
    for p in git.newest("flow", "runs/ecmwf_ifs025_ensemble", AIR_RUNS):
        for c, s in json.loads(git.read("flow", p))["sites"].items():
            if c in out:
                out[c].update({x["valid"]: (x["temp"][1], x["wet"]) for x in s["steps"] if x["temp"][1] is not None and x["wet"] is not None})
    return out


def new_snow(reports, calls, mornings, air, colorado=False):
    """{day: app_days.tag()'s snow} at one resort: the report's inches once it is in, else our number's part for that morning, else NBM's.
    reports: fell()'s days, with the report's own water where it has any."""
    got = {m["d"]: (m["nbm"], "nbm", None) for m in mornings if m.get("nbm") is not None}
    ours = {}
    for k in calls:
        for d, v in day_split.by_morning(k).items():
            ours.setdefault(d, (v, "ours", None))
    got |= ours | {x["d"]: (x["in"], "report", x.get("water")) for x in reports if x["in"] is not None}
    out = {}
    for d, (v, src, _) in got.items():
        y = (dt.date.fromisoformat(d) - dt.timedelta(1)).isoformat()
        prior = got.get(y, (None, None, None))[0]
        top = d if v >= 3 or not prior else y                  # the snow being skied: this report's, or the one before under a dusting
        inches, _, water = got[top]
        ratio, ski = inches / water if water and inches else None, dt.date.fromisoformat(d)
        out[d] = {"in": v, "from": src, "before": prior, "heavy": days.heavy(dt.date.fromisoformat(top), air, ratio, ski)}
        if days.thaw(air, ski):
            out[d]["thaw"] = True
        else:
            out[d] |= {"ratio": ratio} if ratio else {"guess": True} if colorado and out[d]["heavy"] else {}
    return out


def fell(main, today):
    last, out, also = {}, {}, {"CLN": ("Snowbird", "snowbird")}       # the forecast made at Alta is for both; each reports its own snow
    for r in rows(main / "live" / "reported.csv"):
        last[r["resort"], r["morning"]] = r
    num = lambda x: float(x) if x not in (None, "") else None
    for c in SITES:
        stake = next(x for x in REPORTS[c] if x["primary"])
        days = [(today - dt.timedelta(k)).isoformat() for k in range(9, -1, -1)]
        got = []
        for d in days:
            if (stake["slug"], d) in last:
                r = last[stake["slug"], d]
                x = {"d": d, "in": num(r["snow_24h"])}
                since = num(r.get("snow_since_close"))      # the resort's own number, where it gives one; never larger than its 24 h
                if since is not None and x["in"] is not None and since <= x["in"]:
                    x["since"] = since
                if num(r.get("swe_24h")):
                    x["water"] = num(r["swe_24h"])
                got.append(x)
        # base at the stake itself where the report gives one, else the resort's headline; terrain open is on the headline row
        base, pct = (next((last[k, d] for k in slugs for d in reversed(days) if (k, d) in last and last[k, d][col]), None)
                     for slugs, col in (((stake["slug"], HEADLINE[c]), "base"), ((HEADLINE[c], stake["slug"]), "pct_open")))
        out[c] = {"stake": stake["stake"], "ft": stake["stake_ft"], "about": "not stated by the resort" in stake["stake_src"], "days": got,
                  "also": also.get(c) and {"name": also[c][0], "days": [{"d": d, "in": num(last[also[c][1], d]["snow_24h"])} for d in days if (also[c][1], d) in last]},
                  "base": base and num(base["base"]), "open": pct and base and pct["morning"] == base["morning"] and num(pct["pct_open"]) or None, "asOf": base and base["morning"]}
    return out


def graded(main, today):
    """{site: [{first, last, dates, lo, ml, hi, got}]}: storms that ended in the last DONE_DAYS days with every report in. The call is the one the scorer
    grades (score_forecasts.final_calls: the last for the whole storm issued before its first morning), the snow the resort's own reports (snow_obs)."""
    slugs, _, _ = sf.load_resorts(ROOT)
    reported, xs, out = sf.load_reported(main), [], {}
    for i, r in enumerate(bs.system_ranged([r for r in bs.read_forecasts(main) if not sf.late_row(r)])):
        first, last, _ = sf.snow_window(r)
        xs.append({"site": r["site"].strip(), "issued": r["issued"].strip(), "first": first, "last": last, "_i": i, **{k: sf.num(r[f"snow_{k}"]) for k in ("lo", "ml", "hi")}})
    for x in sf.final_calls(xs, "first", "last")[1]:
        if not 0 <= (today - x["last"]).days <= DONE_DAYS or x["site"] not in slugs:
            continue
        got = sf.snow_obs(slugs[x["site"]], reported, x["first"], x["last"])[0]
        if got is not None:
            out.setdefault(x["site"], []).append({"first": x["first"].isoformat(), "last": x["last"].isoformat(), "dates": bv.window_text(x["first"], x["last"])[1],
                                                  **{k: x[k] for k in ("lo", "ml", "hi")}, "got": got})
    return out


def rarity(git):
    j = json.loads(git.read("research-data", "rarity/resort_windows.json"))
    return {c: {w: v["all"]["cuts"] for w, v in j["resorts"][n].items() if (v.get("all") or {}).get("cuts")} for c, n in RARITY.items() if n in j["resorts"]}


def read_light(maps, now):
    import app_light                        # needs numpy and pygrib, which the rest of this script does without
    return app_light.light(maps, now)


def read_wind(maps, now):
    import app_wind                         # as read_light
    feed = app_wind.top(maps, now)
    try:
        app_wind.keep(maps, feed, now)
    except (OSError, KeyError, TypeError, ValueError) as e:          # a record for later: it must not cost the page its wind
        print(f"::warning::the storm maps' morning feed was not kept: {type(e).__name__}: {e}")
    return feed, app_wind.HILLS, app_wind.TOPS


def read_drive(maps, now):
    import app_drive                        # as read_light. The page reads its drive.json; only what went wrong is needed here
    return app_drive.drive(maps, now)["problems"]


def read_radar(git, maps, now):
    import app_radar                        # as read_drive

    def own():
        """early_ens.py's newest run; None when the branch isn't there."""
        try:
            run = json.loads(git.read("early", "manifest.json"))["run"]
        except subprocess.CalledProcessError:
            return None
        return json.loads(git.read("early", f"european/{run}.json"))
    return app_radar.radar(maps, now, own)


def updates(main, now, today, data, calls, m):
    """The written updates kept in live/updates/ (save_update.py): when the words on the page were saved, what changed since the update before, storms the models
    have moved a lot on since, and the earlier ones for the page's picker. A short update that moved nothing is left out: the page says what it saw (look()). None before the first is saved. Words that were never saved have no time ("at" None),
    and every kept update is then an earlier one. Words only mended since they were saved are still that update's."""
    bad = []
    got = [u for u in su.load(main, EARLIER + 4, bad, quiet=False) if when(u["at"]) <= now]
    got = [u for u, before in zip(got, [*got[1:], None]) if not (u.get("short") and before and su.still(before, u, mended=True))][:EARLIER + 1]     # one saved as if it had moved something, over words mended before it
    data["problems"] += [{"what": f"the kept update {x}", "why": "can't be read"} for x in bad]
    if not got or not data["brief"]:
        return None
    for r in (r for u in got for r in u["brief"].get("rows") or []):       # one saved before sides(): as the newest words are read
        sides(r)
    here = su.same_words(got[0], data["overview"], data["states"], data["brief"]) or su.same_but_mended(got[0], data["overview"], data["brief"])
    past = got[1:] if here else got[:EARLIER]
    for u in past:
        u["storms"] = storms.build(u["calls"], u["overview"].get("storms"), when(u["at"]).astimezone(MT).date())[0]
    return {"at": got[0]["at"] if here else None, "changed": past and {"since": past[0]["at"], **su.changes(past[0], calls, data["decisions"], today)} or None,
            "moved": su.moved(got[0], m, today) if here else [], "earlier": [{k: v for k, v in u.items() if k not in ("models", "runs")} for u in past]}


def build(main, git, now, maps, online=True):
    today, problems = now.astimezone(MT).date(), []
    runs = season_branch(today).replace("storms-", "runs-", 1)
    data = {"made": iso(now), "today": today.isoformat(), "regions": {k: {"name": v["name"], "sites": v["sites"]} for k, v in REGIONS.items()}}

    def part(key, f, empty):
        try:
            data[key] = f()
        except Exception as e:  # noqa: BLE001
            data[key] = empty
            problems.append({"what": key, "why": f"{type(e).__name__}: {e}"[:200]})
    part("brief", lambda: brief(main), None)
    part("words", lambda: words(main, today, data["brief"]), ({"overall": None, "ai": None}, {}, []))
    data["overview"], data["states"], odd = data.pop("words")
    told = data["overview"].get("storms")
    data["written"] = written_day(main, today)
    for h in odd:
        problems.append({"what": f"the section \u201c{h[:60]}\u201d of the write-up", "why": "heading not understood"})
    # The first graded day of the day's updates and the newest one written, for the page's own "no update" note (app.js oldWords); None while off. Words with
    # no brief of their own turn it on too: from then on the updates are all there is, graded by the 7 pm rule or not. "last" goes by any section, so
    # an update that left one out is not called missing over its own words
    no_brief = data["brief"] and not data["brief"]["url"]
    start = min(filter(None, (sf.STANDING_START and sf.STANDING_START.isoformat(), no_brief and data["written"])), default=None)
    data["twice"] = start and {"start": start, "last": max((u for u in dated(main) if u[0] <= today.isoformat()), default=None)}
    part("calls", lambda: our_calls(main, today), (None, {}, []))
    part("decisions", lambda: decisions(main, today), {})
    part("experts", lambda: experts(main, now), {})
    part("fell", lambda: fell(main, today), {})
    part("graded", lambda: graded(main, today), {})
    part("rarity", lambda: rarity(git), {})
    part("asks", lambda: asks(main, now), [])
    data["snow"] = {}
    for k in REGIONS:                       # the snow grids app_maps.py left in the same folder: their days and run
        try:
            j = json.loads((maps / f"snow-{k}.json").read_text())
            data["snow"][k] = {"run": j["run"], "mornings": [f["morning"] for f in j["frames"] if f["morning"] > today.isoformat()]}
        except (OSError, ValueError, KeyError) as e:
            problems.append({"what": f"snow map, {REGIONS[k]['name']}", "why": str(e)[:200]})
    for name in ("flow", "track", "total", "compare"):
        what = {"flow": "flow map", "track": "storm track map", "total": "total snow map", "compare": "European AI ensemble"}[name]
        try:
            run = when(json.loads((maps / f"{name}.json").read_text())["run"])
            if name == "track":
                data["track"] = iso(run)
            if now - run > dt.timedelta(hours=36):
                problems.append({"what": f"a {what} from the last 36 hours", "why": f"newest run is {iso(run)}"})
        except (OSError, ValueError, KeyError) as e:
            problems.append({"what": what, "why": str(e)[:200]})
    m, data["runs"] = models(git, runs, now, problems, maps)
    issued, calls, data["timing"] = data.pop("calls")
    part("storms", lambda: storms.build(calls, told, today), ([], []))
    data["storms"], lost = data["storms"]
    problems += [{"what": f"the words \u201c{x[:60]}\u201d", "why": "no storm of ours on those mornings, or a heading not understood"} for x in lost]
    part("split", lambda: day_split.add(calls, m, today, now, su.load(main, day_split.KEPT), keep=True), None)      # onto each of our calls: which day it snows
    del data["split"]
    def lefts():                             # a storm under way: what of our number the reports don't hold yet
        for c, v in calls.items():
            for k in v:
                k["left"] = day_split.left(k, (data["fell"].get(c) or {}).get("days", []))
    part("left", lefts, None)
    del data["left"]
    part("updates", lambda: updates(main, now, today, data | {"problems": problems}, calls, m), None)
    nxt = days.next_day(now)
    data["next"] = {"day": nxt.isoformat(), "snow": {}, "runs": {}}
    point = lambda c: tuple((SITES[c].get("fcst_point") or SITES[c])[k] for k in ("lat", "lon"))
    asked = {"snow by the hour (HRRR, NBM)": lambda: days.snow_by_part(git, now, nxt), "avalanche danger": lambda: days.avalanche(now),
             "HRRR snow by the next report": lambda: days.report_snow(git, now, next_report(now)),
             "the CAIC WRF": lambda: days.center_snow(git, runs, now, next_report(now)),
             "NWS weather alerts": lambda: days.alerts({k: {c: point(c) for c in v["sites"] if c != "GTFM"} for k, v in REGIONS.items()}, now),
             "direct sun (HRRR)": lambda: read_light(maps, now), "the hours on top of the mountains (HRRR)": lambda: read_wind(maps, now),
             "snow along the drive from Denver": lambda: read_drive(maps, now), "the storm radar": lambda: read_radar(git, maps, now)}
    got = dict.fromkeys(asked)
    with cf.ThreadPoolExecutor(4) as pool:
        for what, job in {w: pool.submit(f) for w, f in asked.items() if online}.items():
            try:
                got[what] = job.result()
            except Exception as e:  # noqa: BLE001
                problems.append({"what": what, "why": f"{type(e).__name__}: {e}"[:200]})
    snow, data["avalanche"], hrrr, center, alerts, light, wind, road, radar = got.values()          # None: not read, which the page says; never "no danger" or "no alerts"
    problems += [{"what": "some of the snow along the drive from Denver", "why": x} for x in road or []]
    problems += [{"what": "the newest run on the storm radar", "why": x} for x in radar or []]
    data["alerts"], data["alertsMissed"] = alerts or (None, {})
    if data["alertsMissed"]:
        problems.append({"what": "some NWS weather alerts", "why": "no answer for " + ", ".join(n for r, v in data["alertsMissed"].items() for n in ([r] if v is True else v))})
    part("the air the snow falls through", lambda: air(git, m), {})
    skies = data.pop("the air the snow falls through")
    part("new snow by day", lambda: {c: new_snow((data["fell"].get(c) or {}).get("days", []), calls.get(c, []), [{"d": today.isoformat(), "nbm": x.pop("this_morning", None)}] + x["mornings"], skies.get(c, {}), c in REGIONS["colorado"]["sites"]) for c, x in m.items()}, {})
    fresh_snow = data.pop("new snow by day")
    for c, x in m.items():
        x["days"] = days.weather(x.get("steps") or [], nxt, light and light["days"].get(c), fresh_snow.get(c), c)
    data["runs"]["light"] = light and min((x[nxt.isoformat()].get("run", light["run"]) for x in light["days"].values() if nxt.isoformat() in x), default=None)
    try:                                    # the run the 15-day chart has from our own early read, for new_runs.py
        data["runs"]["early"] = json.loads((maps / "radar.json").read_text()).get("early")
    except (OSError, ValueError):
        pass
    if wind and now - when(wind[0]["run"]) <= dt.timedelta(hours=14):
        data["runs"]["wind"] = wind[0]["run"]
        if wind[0]["gaps"]:
            problems.append({"what": "all of the hours on top of the mountains (HRRR)", "why": f"{wind[0]['gaps']} of 48 hours missing"})
        for c, hill in wind[1].items():
            m[c]["top"] = {k: hill[k] for k in ("at", "miss", "note") if k in hill} | {"ft": wind[2][hill["top"]]["ft"], "hours": [
                {k: h[k] for k in ("t", "mph", "dir")} for h in wind[0]["maps"][hill["top"]]["hours"] if h["t"] > wind[0]["run"]]}
    data["short"] = {"d": next_report(now).date().isoformat(), "hrrr": hrrr and hrrr[1], "center": center[1] if center else {}}
    for c, x in (hrrr[0] if hrrr else {}).items():
        m[c].setdefault("short", {})["hrrr"] = x
    for c, x in (center[0] if center else {}).items():
        m[c].setdefault("short", {})["center"] = x
    if snow:
        data["next"]["snow"], data["next"]["runs"] = snow
    data["routes"] = {k: {"name": v["name"], "status": v["status"], "places": list(v["points"])} for k, v in days.ROUTES.items()}
    data["issued"] = issued
    data["sites"] = {c: {"name": bv.NAMES[c], "full": FULL[c], "lat": (SITES[c].get("fcst_point") or SITES[c])["lat"],
                         "lon": (SITES[c].get("fcst_point") or SITES[c])["lon"], "calls": calls.get(c, []), "fell": data["fell"].get(c), "graded": data["graded"].get(c, []),
                         "rarity": data["rarity"].get(c, {}), "proxy": re.sub("^E ", "the east end of the ", SITES[c]["name"]) if "fcst_point" in SITES[c] else None, **m[c]} for c in SITES}
    del data["fell"], data["rarity"], data["graded"]
    data["problems"] = problems
    return data


def early(main, out):
    """This site's copy of the GO-day page (early_page.py), for a phone that can't reach GitHub's. None there, or one that can't be read: no copy, never a stale one."""
    (out / "early.json").unlink(missing_ok=True)
    try:
        page = json.loads((main / "live" / "early.json").read_text(encoding="utf-8"))
        dt.date.fromisoformat(page["day"])
    except (OSError, ValueError, KeyError, TypeError):
        return
    (out / "early.json").write_text(json.dumps(page, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--main", default=str(ROOT))
    ap.add_argument("--now", help="UTC, for a rerun of a past hour")
    a = ap.parse_args(argv)
    now = when(a.now) if a.now else dt.datetime.now(UTC)
    git = Git()
    data = build(pathlib.Path(a.main), git, now, pathlib.Path(a.out))
    for p in data["problems"]:
        print(f"::{'error' if p['what'] in OURS else 'warning'}::{p['what']}: {p['why']}", file=sys.stderr)
    if any(p["what"] in OURS for p in data["problems"]):
        return 1
    data["kept"] = git.tip(season_branch(now.astimezone(MT).date()).replace("storms-", "runs-", 1))      # new_runs.py: a chart saved since isn't on this page
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    data["maps"] = (out.parent / "maps" / "index.html").exists()           # the storm maps' own page, copied in by app.yml: no page, no link
    (out / "app.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    early(pathlib.Path(a.main), out)
    print("app.json", (out / "app.json").stat().st_size, "bytes; brief", data["brief"]["day"], "; problems", len(data["problems"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
