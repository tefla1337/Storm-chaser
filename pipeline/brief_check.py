"""Check that a brief and its rows are complete before the commit (Aybars, Dec 21 2026; pipeline/SCAN.md Write step 7).

Usage: python3 pipeline/brief_check.py --issued YYYY-MM-DD [--morning | --afternoon | --short] [--main MAIN]
Reads the repo's files only: no network, writes nothing. Prints one line per problem and exits 1, or says all passed and
exits 0. "MISS" = a step was skipped or doesn't match. "CHECK BY HAND" = the files can't settle it, so a person or the scan
must look; it is never counted as a pass. It says nothing about whether a forecast is right, and never blocks a brief.

With no flag, the day's first update, the overnight one (rows a later update of that day logged are ignored): sections, a "Days" line per region with a word on days
4-7, footer lines and the picture; the bold opening's amounts against the day's rows (MISS only when
clearly our call for a named resort); each amount's band and odds as
band_score.py makes them ("report alone" beside a single morning's), and no ranged amount without a row; the current method label; a decisions.csv
call behind each GO, WATCH or SKIP in "On the radar"; no decisions.csv row of today timed later than now (MT); a system-day row where Write step 4 asks for one,
and inside 60 h a line naming the resort with "after the lifts close" (that it is there, not its number); no refused live/timing.csv row; `nws` rows;
a number of ours for every resort live/owed.json says is owed one (owed.py; every update), and for what is left of every storm already falling (rest_of_storm.py; the morning and afternoon updates: the overnight one has no reports yet and keeps yesterday's number); the line three_way.py leaves in live/forecasts.csv (every update); a window that dropped a morning still ahead, or a storm dropped whole; TODO's verify line and a live/ file for open calls; the radar.md
line; inputs.json; at a GO, an avalanche and a road line for each region (--afternoon: only for a GO with a day after today); an avalanche line for a Tier 1-2 WATCH 0 to 3 days out; a Colorado line per resort on a day its pages showed snow;
"Blend" where NBM is meant; yesterday's afternoon update (through PRACTICE_END, the last brief's day); no `call` row of the overnight update for a day that
has begun (graded_early). From MORNING_FROM the overnight update has no browser and is written before the resorts' reports, the posts and Utah's and Bridger-Teton's
avalanche ratings, so what needs those is asked of the morning one instead: the OpenSnow page or number per Colorado resort (colorado_lines), any OpenSnow row and any post logged (morning_reads: by hand), and those two centers' rating
(not_out_yet: the words that say it is still to come are enough). On a day with a GO it keeps last evening's words about today: those were checked then, and
are left out of the checks on amounts and calls (kept). --morning and --afternoon check the day's later updates: what they log is only what moved, so only the rows they made are held to
this update's rules, and what the first one does once a day isn't asked again. The morning one is about today onward, as the first is; the afternoon's day is over.

WITHOUT A BRIEF. From NO_BRIEF_FROM (rules_check.py: Dec 25 2026, one date for both scripts) a day is read from live/states.md,
live/overview.md and the newest file in live/updates/ instead (class Updates), at every update. By date alone: before it a
missing brief is a MISS as ever; from it on the file of that name is a standing note (brief_pointer.py), and only words written in it are a MISS. The last line printed names the edition. The app
draws band, odds, picture and resort lines from the rows, so those checks ask for the rows; every check on rows, calls, files and roads stays.
Run it after save_update.py: it also asks whether this update was saved, as the files now stand; after a fix run both again.
From TAKE_FROM an open Tier 1-2 window of "Ahead" is told in paragraphs under its bullet (open_trips). On any day, one that has paragraphs has them plain (LABEL) and
without hold_out.py's sentence (HOLD_OUT); an amount in them is only ever by hand.
From HOME_FROM one in Utah or Jackson names Colorado in them when our own number there, on mornings it shares, is a real storm (home_storm).
At every update: a weekday that disagrees with its date (weekdays), and "deepest base of the winter" against live/reported.csv (deepest). Without a brief,
an "our N"" in the overview's European and 15-day sections must be a row of ours (ours), and a sentence that has a low's track say which mountain gets
more or less is asked about (tracks; SCAN.md, "The setup").
The days lines above Overall's paragraphs can be read, follow each other day by day and stay within 15 days (story_days); from DAYS_FROM an Overall with none, and
"forecasters" with no link in What changed, are asked about. A card names one map and at most three charts, one card at most "hangs on", and from TITLE_FROM
the Headline's first sentence is short enough to be Home's title (title).
A Tier 1-2 window of "Ahead" with a bed or dates to hold or a decide-by day, 6 days away or less, needs a call (near_windows);
a state left out of a two-state trip needs its own row (left_open).
--short (class Short): a short update (SCAN-SHORT.md), after `save_update.py --short`. The words keep the last main update's headings, so they are read under those. Where it
moved nothing: only its sentence, its saved file and any row of its own. Else also the checks above on numbers, calls and words, for its own rows.
In doubt whose amount or whose call words are, it says CHECK BY HAND. Once a later update has written the files, it says so and checks only that this one was saved.
"""
import argparse
import csv
import datetime as dt
import pathlib
import re
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as bs  # noqa: E402
import before_posts as bfp  # noqa: E402
import brief_pointer as bp  # noqa: E402
import owed as ow  # noqa: E402
import rest_of_storm as rs  # noqa: E402
import score_forecasts as sf  # noqa: E402
import three_way as tw  # noqa: E402
from brief_visual import NAMES, days, read_timing  # noqa: E402
from rules_check import NO_BRIEF_FROM  # noqa: E402

OWED_FROM = "2026-12-24"        # the day of the decision (owed.py); older updates had no such step
REST_FROM = "2026-12-27"        # updates from here log what is left of a storm already falling (rest_of_storm.py)
THREE_FROM = "2026-12-25"       # the first day after three_way.py began to leave its line (three_way.py, "THE LINE")
MORNING_FROM = "2026-12-27"     # the first day with an overnight and a morning update (SCAN.md, "The morning update"); before it the day's first did both
TAKE_FROM = "2026-12-27"        # the first day whose open trips must be told in paragraphs (SCAN.md, "An open trip, told in paragraphs")
HOME_FROM = "2026-12-27"        # the first day whose paragraphs must name a storm in Colorado on the trip's mornings (the same place)
SECOND_FROM = "2026-12-29"      # the first day an update may owe an open trip its second opinion (SCAN.md, "The second opinion")
DAYS_FROM = "2026-12-29"        # the first day whose Overall says which days each paragraph covers, and whose What changed links its forecasters (SCAN.md, "The web app's overview")
TITLE_FROM, TITLE_MAX = "2026-12-29", 60     # the first day the Headline opens with a short title, and its longest, in characters
MAPS = ("snow", "pattern", "models", "jet", "moisture")     # of app_data.SHOW, the ones that are maps
HOME_BAR = {"SMASS": 10}        # inches, most likely; 6 at every other Colorado resort
PRACTICE_END = dt.date.fromisoformat(NO_BRIEF_FROM) - dt.timedelta(1)     # the last brief's day
SECTIONS = ("The big picture", "What fell", "Colorado", "Utah", "Jackson", "On the radar")
REGIONS = ("Colorado", "Utah", "Jackson")
FOOTER = ("Afternoon look:", "Short-range check:", "Data gaps", "Read today:", "Moved the call:", "Inputs as issued:")
CALL = re.compile(r"\b(GO|WATCH|SKIP)\b")
FLIP = re.compile(r"\b(?i:flips?)\b|\b(?:GO|WATCH|SKIP) (?:if|once|unless)\b")      # a sentence that says what would change the call
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MON = "(" + "|".join(MONTHS) + r")[a-z]*\.? "
DATES = re.compile(rf"(?:{MON}(\d+)|(\d+)/(\d+))(?:\s*[–-]\s*(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) )?(?:(?:{MON})?(\d+)(?![\d/])|(\d+)/(\d+)))?")
RATING = r"\b(?:low|moderate|considerable|high|extreme|no rating|unavailable)\b"
ASK = re.compile(r"\bDid you ski\b[^?]*\?", re.I)   # SCAN.md Write step 3's check-in names a past call; it makes none
NUM = r"\d+(?:\.\d+)?"
AMOUNT = re.compile(rf'({NUM})(?:\s*[–-]\s*({NUM}))?"(?!\+)')
CHANGE = (r"\b(?:up|down|by|another|add(?:s|ed)?)\s+(?:about\s+|~)?$", r"\s*(?:(?:\w+\s+)?(?:edge|more|less|deeper|higher|lower)\b|(?:of it )?(?:falls )?after (?:the )?lifts close)")
# The opening check: amounts that plainly aren't a snow call, skipped (before, after): water, a rate, the number it moved from.
# '20" (water ~1.4")' and '20" water-rich snow' are snow: the amount is water only when "water" itself follows it
NOT_SNOW = (r"\bwater(?:\s+(?:of|is|at|near|about))?[:\s(~]*$",
            r"\s*(?:of\s+)?(?:liquid|water|SWE)\b(?!-|[\s:~]*(?:(?:of|is|at|near|about)\s+)?~?\d)|\s*(?:/|per\s|an?\s)\s*(?:hour|hr|h)\b")
MOVED_FROM = (r"\bfrom\s+(?:about\s+)?~?$", r"\s*(?:→|->)")
# What an open trip's paragraphs leave out: bold, a list, a heading or a label with a colon ("In your shoes:"); and hold_out.py's sentence, as it prints it or reworded
LABEL = re.compile(r"\*\*|__|^(?:[#>]|(?:\w+ ){0,3}\w+:(?:\s|$))|\b(?:the case (?:for|against)|in your shoes|my take)(?: right now)?:", re.I)
SECOND = re.compile(r"\*\*Second opinion:\s*([^*]+?)\s*\.?\*\*\s*(.*)", re.S | re.I)      # its first paragraph, under a trip's own
SECOND_WORDS = 200               # 180 asked for (SECOND-OPINION.md), a little slack
HOLD_OUT = re.compile(r"\bpast winters\b[^.]*\b(?:hold(?:ing)? out|wait) for\b|\bholding out\b[^.]*\bgoing at\b", re.I)
# and what makes one unclear, so never a MISS: words in its sentence for someone else's number, or not this forecast
OTHERS = re.compile(r"\b(?:NWS|NBM|Blend|grids?|ensembles?|models?|OpenSnow|Joel|Sam|Evan|Alan|Seth|Jim|yesterday|reported|got|fell|fallen|bar|"
                    r"mark|base|short-range|HRRR|RRFS|NAM|GFS|ECMWF|Euro|European|American|Canadian|famil(?:y|ies)|(?<!lifts )runs?|\d+z|"
                    r"so far|already|last night)\b", re.I)
# ... a threshold or an earlier number just before it (not "up to": that is how a raised call is written), or a part of the storm just after it
UNCLEAR = (r"\b(?:your|from|was|were|had|than|over|under|least|against|versus|vs\.?)\s+(?:about\s+)?~?$",
           r"\s+(?:more\s+)?(?:(?:will|should|could|may)\s+)?(?:falls?|falling|comes?|coming|arrives?|lands?|left|while|during|overnight|tonight)\b")
# ... or a capitalized word beside it that isn't one of these: another place, a model, a person
PLAIN = re.compile(r"(?:Mon|Tues?|Wed(?:nes)?|Thu(?:rs)?|Fri|Sat(?:ur)?|Sun)(?:day)?|" + "|".join(MONTHS) + r"|January|December|Christmas|New|Year|Eve|Day|I|GO|WATCH|SKIP|"
                   r"The|It|About|Most|MT|Hole|Springs")
# The near-trip-window check (Updates.near_windows): a Tier 1 or 2 label, however it is put ("Tier 2 (or Tier 1)", "Tier 1 or 2 heads-up"); a bed or dates to
# hold; a decide-by day; and what, in front of either in its clause or inside it, leaves it in doubt
TRIP = re.compile(r"\bTiers?[\s-]*(?:3\s*(?:or|/|–|-)\s*)?[12]\b", re.I)
NEAR_DAYS = 6
BED = r"\b(?:beds?|rooms?|lodging|cabin|nights|dates)\b"
HOLD = re.compile(rf'\b(?:hold|holding|book|booking|reserve|reserving)\b[^.;"]{{0,60}}?{BED}|{BED}[^.;"]{{0,120}}?\b(?:hold|holding|book|booking|reserve|reserving)\b', re.I)
A_DAY = r"[^.;]{0,40}?\b(?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*|(?:" + "|".join(MONTHS) + r")[a-z]*|\d+/\d+|today|tonight|tomorrow)\b"
DECIDE = re.compile(r"\bdecide\b" + A_DAY, re.I)
# ... the same said more loosely, so only ever by hand; and a bed or dates to let go of, anywhere in the sentence
SOFT = re.compile(r"\bdecide (?:by|before)\b|\b(?:decision|make the call)\b" + A_DAY + r"|\bkeep\b[^.;]{0,30}\b(?:dates|nights|days|weekend|calendar)\b[^.;]{0,20}\b(?:free|open|clear)\b", re.I)
LET_GO = re.compile(r"\b(?:cancel|release)\s+(?:the|your|that|any|both|it)\b|\bwere holding\b", re.I)
DOUBT = re.compile(r"\b(?:no|not|never|nothing|without|if|unless|once|too early)\b|n['’]t\b", re.I)
# A weekday, or a list or range of them ("Tue-Wed 12/22-23"), and the date it stands in front of; a year after it is that year's
WEEKDAY = r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)(?:[a-z]*day|s|rs|nes)?\b"
WEEKDATE = re.compile(rf"\b((?:{WEEKDAY}(?:\s*[-–+/&,]\s*|\s+(?:and|to|or|through)\s+))*{WEEKDAY})(?:\s+(?:morning|afternoon|evening))?,?\s+"
                      rf"(?:{MON}(\d{{1,2}})(?:st|nd|rd|th)?|(\d{{1,2}})/(\d{{1,2}})(?![\d\"]|\s+(?:of|chance|members)\b))\b(?:(?:,?\s+|/)(20\d\d)\b)?")
DEEPEST = re.compile(r"\bdeepest (?:base|snowpack)\s+(?:(?:yet|so far)\s+)?(?:(?:of the|of this|this|all) (?:winter|season|year)\b|so far\b)", re.I)
CENTER = {"Colorado": "CAIC|Colorado Avalanche", "Utah": "UAC|Utah Avalanche", "Jackson": "Bridger-Teton|BTAC"}
CENTERS = re.compile("|".join(CENTER.values()))
# The road-line check: what makes a line one, and whose roads it names (I-80 is Utah's and Wyoming's, so nobody's). A place alone never makes a road line:
# forecasts name Berthoud and Vail Pass, and lifts are open or closed too
ROAD = re.compile(r"\broad (?:check|status)|\broute status|\broads?\b[^:.\n]{0,40}:|CDOT|COtrip|UDOT|WYDOT|wyoroad", re.I)
ROUTES = {"Colorado": r"CDOT|COtrip|\b(?:I[- ]?70|US[- ]?(?:40|6|285)|CO[- ]?9|Berthoud|Loveland Pass|Vail Pass|Rabbit Ears|Glenwood Canyon|Eisenhower)\b",
          "Utah": r"UDOT|\bSR[- ]?210\b|Cottonwood(?! Pass)|Parleys", "Jackson": r"WYDOT|wyoroad|\bTeton Pass\b|\bWY[- ]?22\b|Hoback|Togwotee"}
# The Colorado lines check: a date in front of the resort; words and places that make a clause one about snow already on the ground
LEAD_DATE = re.compile(r"^(?:(?:(?:Mon|Tues?|Wed(?:nes)?|Thu(?:rs)?|Fri|Sat(?:ur)?|Sun)(?:day)?\b|\d+/\d+\b|(?:" + "|".join(MONTHS) + r")[a-z]*\.? \d+\b)[\s,:+–—()|-]*)+")
FELL = re.compile(r"\b(?:reported|fell|fallen|got|picked up|measured|came in|since (?:the )?(?:lifts )?clos)|\"\s+(?:this morning|so far|already)\b", re.I)
# ... where a line that has such a clause is cut, what is a base depth, and an amount in words
PIECE = re.compile(r"(?<=[.;,])\s+|\s*[()|]\s*|\s+(?:and|plus|but|then|after|with)\s+|(?<=on top of)\s+", re.I)
BASE = re.compile(rf'(?:{NUM}\s*[–-]\s*)?{NUM}"\s+(?!(?:at|near|by|on|around)\s+the\s+base\b)(?:[\w-]+\s+){{0,2}}(?:base|snowpack|depth|deep|on the ground)(?![\w-])'
                  rf'|\b(?:base|snowpack|depth)(?:\s+(?:depth|of|is|at|now|near|about))*[:\s~]*{NUM}"', re.I)
INCHES = r"\b(?:an?|half|one|two|three|four|five|six|few|couple(?: of)?|several)(?: (?:an|more))? inch(?:es)?\b"


def norm(s):
    s = re.sub(r"\(est\.,[^)]*\)", "(est.)", s.replace("*", ""))   # "Odds (est., Tue + Wed combined)" is the same odds
    return re.sub(r"\s+", " ", s)


def sections(text):
    """{heading: body} of the ## sections."""
    parts = re.split(r"(?m)^## +(.+)$", text)
    return dict(zip([h.strip() for h in parts[1::2]], parts[2::2]))


def body(secs, name):
    return next((b for h, b in secs.items() if h.startswith(name)), None)


def current_method():
    """The method version SCAN.md calls current (its "Method version")."""
    return re.search(r"`method`: current `(m\d+)`", (HERE / "SCAN.md").read_text(encoding="utf-8")).group(1)


def opening(text):
    """The bold sentences that open a brief or an update: the first paragraph holding any."""
    p = next((x for x in re.split(r"\n\s*\n", text.split("\n## ")[0]) if "**" in x), "")
    return " ".join(re.findall(r"\*\*(.+?)\*\*", p, re.S))


def days_text(text):
    """A region's "Days" line with the bullets under it, "" when there is none."""
    m = re.search(r"(?m)^[-* ]*Days\b[^:\n]*:", text or "")
    return re.split(r"\n\s*\n", text[m.start():])[0] if m else ""


def blocks(text):
    """Paragraphs and top-level bullets, each with its nested lines and indented paragraphs, without the "Did you ski" question."""
    return [ASK.sub("", b) for b in re.split(r"\n\s*\n(?=\S)|\n(?=- )", text) if b.strip()]


def regions_in(text):
    names = {r: [r] for r in REGIONS}
    for site, name in NAMES.items():
        names[sf.SLICE_REGION[site]].append(name)
    names["Utah"] += ["Snowbird", "Brighton", "Solitude"]       # no rows of their own
    return [r for r in REGIONS if any(re.search(rf"\b{re.escape(n)}\b", text) for n in names[r])]


def days_of(text, issued):
    """The days named by the one date or date range in text, or None when there isn't exactly one."""
    found = list(DATES.finditer(re.sub(r"\bTiers?[\s-]*\d\s*/\s*\d\b", "", text)))      # "Tier 1/2" is no date
    if len(found) != 1:
        return None
    m1, d1, mm1, dd1, m2, d2, mm2, dd2 = found[0].groups()
    a = (MONTHS.index(m1) + 1, int(d1)) if m1 else (int(mm1), int(dd1))
    b = (int(mm2), int(dd2)) if mm2 else (MONTHS.index(m2) + 1 if m2 else a[0], int(d2)) if d2 else a
    try:
        a, b = (dt.date(issued.year + (m < issued.month - 6) - (m > issued.month + 6), m, x) for m, x in (a, b))     # in January "Dec 31" is last month's
    except ValueError:
        return None
    return [a + dt.timedelta(n) for n in range((b - a).days + 1)] or None


def weekday_slips(text, issued):
    """['"Monday, January 3" is a Sunday'] for each weekday that isn't its date's. After a list or range of weekdays the date may be any one's; "Sun night 12/21"
    is left alone, since a night has two dates."""
    out = []
    for m in (m for b in blocks(text) for m in WEEKDATE.finditer(norm(b))):
        _, mon, d1, mm, d2, year = m.groups()
        month = MONTHS.index(mon) + 1 if mon else int(mm)
        try:
            day = dt.date(int(year or issued.year + (month < issued.month - 6) - (month > issued.month + 6)), month, int(d1 or d2))
        except ValueError:
            continue
        if f"{day:%a}" not in re.findall(r"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)", m[1]):
            out.append(f'"{m[0]}" is a {day:%A}')
    return list(dict.fromkeys(out))


def span(a, b):
    """The days from a to b, both in."""
    return {a + dt.timedelta(n) for n in range((b - a).days + 1)}


class Check:
    listed = "radar"        # what a message calls the list of calls and dates

    def __init__(self, main, issued, slot, now=None):
        self.slot, self.later, self.pm = slot, slot != "am", slot.startswith("pm")      # later: not the day's first update; pm: the evening's, so today is over
        self.early = slot == "am" and issued >= MORNING_FROM           # the overnight update of a day that has a morning one
        self.now = (now or dt.datetime.now(sf.MT)).astimezone(sf.MT)   # now: a test's clock
        self.main, self.issued, self.out = pathlib.Path(main), dt.date.fromisoformat(issued), []
        self.day, self.kept = issued, []
        rows = [r for r in bs.read_forecasts(main) if (r.get("issued") or "").strip() == issued and self.by_now(r)]
        self.rows = list({sf.call_key(r): r for r in rows if sf.source_of(r) in ("system", sf.DAY_SOURCE)}.values())
        self.all_rows = rows
        with (self.main / "live" / "decisions.csv").open(encoding="utf-8") as fh:
            log = list(csv.DictReader(x for x in fh if x.strip() and not x.startswith("#")))
        self.logged_today = [c for c in log if c["issued"] == issued]
        log = [c for c in log if c["kind"] == "call" and c["issued"] <= issued
               and self.by_now(c)]
        self.log = sorted(log, key=lambda c: (c["issued"], c["time"].zfill(5) if re.fullmatch(r"\d\d?:\d\d", c["time"] or "") else ""))   # stable: the later line wins a tie
        self.read_words()

    def by_now(self, r):
        """Not logged by a later update of the checked day than this one."""
        return r["issued"].strip() != self.day or sf.slot(r) <= self.slot

    def mine(self, r):
        """Logged by this update, among rows of the checked day. The first one answers for every row there is by then, a chat's too."""
        return not self.later or sf.slot(r) == self.slot

    def read_words(self):
        text = self.brief(self.issued)
        if text is None:
            raise FileNotFoundError(f"live/briefs/{self.day}.md")
        self.morning, _, self.update = text.partition("\n## Afternoon update")
        self.text = self.dated = self.update if self.pm else self.morning
        self.secs = sections(self.morning.split("\n---")[0])
        self.gaps = next((x for x in self.morning.split("·") if "Data gaps" in x), "")
        self.radar = body(self.secs, "On the radar") or ""
        self.near = not self.pm                              # does this look owe a close WATCH its avalanche line?
        self.rated = self.morning.split("\n---")[0] + (self.update if self.pm else "")     # where avalanche lines count, and road lines
        self.roads = self.update if self.pm else self.rated

    def brief(self, day):
        p = self.main / "live" / "briefs" / f"{day}.md"
        return p.read_text(encoding="utf-8") if p.exists() else None

    def miss(self, s):
        self.out.append("MISS: " + s)

    def hand(self, s):
        self.out.append("CHECK BY HAND: " + s)

    def standing(self, region, day):
        """The region's newest call row covering a ski day, or None."""
        return next((c for c in reversed(self.log) if c["region"] == region
                     and c["ski_from"] <= day.isoformat() <= c["ski_to"]), None)

    def ahead(self, region, first=0):
        """The region's standing calls from today (or `first` days later) on, one per row."""
        out = []
        for n in range(first, 15):
            c = self.standing(region, self.issued + dt.timedelta(n))
            if c and c not in out:
                out.append(c)
        return out

    # ------------------------------------------------------------ the checks
    def layout(self):
        if self.pm:
            if not self.update:
                self.miss('no "## Afternoon update" section')
        else:
            for name in SECTIONS:
                if body(self.secs, name) is None:
                    self.miss(f'no "## {name}" section')
            for name in REGIONS:
                days = days_text(body(self.secs, name))
                if not re.search(r"\w", days.partition(":")[2]):
                    self.miss(f'{name}: no "Days:" line (best and avoid days)')
                    continue
                self.days_ahead(name, days)
            for name in FOOTER:
                if name not in self.morning:
                    self.miss(f'footer: no "{name.rstrip(":")}"')
        if f"/live/briefs/{self.day}.md" not in self.text:
            self.miss("no GitHub link to the brief")
        stem = self.day + ("-pm" if self.pm else "")
        if bs.system_ranged(self.rows) and not (f'srcset="{stem}.dark.svg"' in self.text and all(
                (self.main / "live" / "briefs" / f"{stem}.{t}.svg").exists() for t in ("light", "dark"))):
            self.miss("the picture line or its two .svg files are missing (brief_visual.py)")

    def days_ahead(self, name, days):
        late = [self.issued + dt.timedelta(n) for n in range(4, 8)]
        words = [x for d in late[:3] for x in (d.strftime("%A"), d.strftime("%a"))]     # day 7 has today's name
        words += [f"{d.month}/{d.day}" for d in late] + [f"{MONTHS[d.month - 1]} {d.day}" for d in late] + ["next week", "[Dd]ays 4"]
        words += ["weekend"] if any(d.weekday() > 4 for d in late) else []
        if not re.search(rf"\b(?:{'|'.join(words)})\b", days):
            self.hand(f'{name}: its "Days" line names no day from {late[0]:%a} to {late[-1]:%a} (days 4-7)')

    def opening(self):
        """The bold opening's amounts, each against the rows of the resort it stands beside."""
        self.against_rows("the opening", opening(self.text), self.all_rows)

    def against_rows(self, where, text, logged, home=(), sourced=False, soft=False):
        """soft: never a MISS (an open trip's paragraphs name other storms' amounts). home: the one resort a bullet is about, for a sentence that names none. sourced (no brief): an amount its own clause gives to a source first
        ("NBM has 8"") is not ours and not asked about; a MISS needs words that plainly give our forecast; the rest is by hand."""
        by, sites = {}, {n: s for s, n in NAMES.items()} | {"Rendezvous Bowl": "JHRV", "Mary Jane": "CABTP"}
        for r in bs.system_ranged(logged, ("system", sf.DAY_SOURCE)):
            by.setdefault(r["site"].strip(), []).append([sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi")])
        name, unsure = re.compile(r"\b(?:" + "|".join(sites) + r")\b"), []
        near = lambda a, b: b is not None and abs(a - b) <= 0.5
        for s in re.split(r"(?<=[.!?])\s+", text):
            for m in AMOUNT.finditer(s):
                a, b = (float(x) if x else None for x in m.groups())
                before, after = s[:m.start()], s[m.end():]
                if re.search(CHANGE[0], before, re.I) or (b is None and re.match(CHANGE[1], after, re.I)):
                    continue
                if re.search(NOT_SNOW[0], before, re.I) or re.match(NOT_SNOW[1], after, re.I) or (
                        b is None and (re.search(MOVED_FROM[0], before, re.I) or re.match(MOVED_FROM[1], after))):
                    continue
                at = re.match(rf"\s+(?:at|for|in)\s+(?:the\s+)?({name.pattern})", after)
                named = [at.group(1)] if at else name.findall(before)[-1:] or list(home)
                rows = by.get(sites[named[0]], []) if named else sum(by.values(), [])
                if any(near(a, lo) and near(b, hi) for lo, _, hi in rows) if b is not None else any(near(a, ml) for _, ml, _ in rows):
                    continue
                if b is not None and re.search(r"\blikely\s+(?:band\s+)?$", before) and any(
                        None not in r and 0 < r[0] < r[1] < r[2] and all(map(near, (a, b), bs.band(*r)[:2])) for r in rows):
                    continue                       # the likely band of one of its rows
                # is it clearly this resort's, and ours? look from its name to the end of the amount's own clause
                clause = re.split(rf'[,;:.()—]|\b(?:and|or|but)\b|{AMOUNT.pattern}', after)[0].replace(at.group(1) if at else "\0", "")
                beside = clause if at or not named else before[before.rfind(named[0]) + len(named[0]) if named[0] in before else 0:] + " " + clause
                group = set(name.findall(AMOUNT.split(before)[-1])) - set(named)      # "Winter Park and Snowmass ~9" and ~11""
                unclear = (OTHERS.search(s) or re.search(UNCLEAR[0], before, re.I) or re.match(UNCLEAR[1], after, re.I)
                           or not all(PLAIN.fullmatch(w) for w in re.findall(r"\b[A-Z][\w-]*", beside))
                           or (b is None and any(near(a, x) for r in rows for x in r))
                           or any(near(a, x) for n in group for r in by.get(sites[n], []) for x in r))
                if sourced:
                    lead = re.split(r"[,;:()—]|\.\s|\b(?:and|but)\b", before)[-1]
                    if re.search(DEPTH[0], before, re.I) or re.match(DEPTH[1], after) or (THEIRS.search(lead) and not BOTH.search(lead) and not re.search(rf"(?:{name.pattern})['’]s\W+$", lead)):
                        continue
                    unclear = unclear or MAYBE.search(s) or not SAID.search(lead + m.group(0) + clause)
                if named and rows and not unclear and not soft:
                    self.miss(f'{where} says {m.group(0)} for {named[0]}, no row logged today has it')
                else:
                    unsure.append(m.group(0) + (f" ({named[0]})" if named else ""))
        if unsure:
            self.hand(f"{where}'s {', '.join(unsure)}: not a most likely or range in today's rows; ours, or someone else's number?")

    def method(self):
        now, old = current_method(), Counter()
        for r in [r for r in self.all_rows if sf.source_of(r) in ("system", "blind", sf.DAY_SOURCE)] + [
                c for c in self.log if c["issued"] == self.day]:
            if self.mine(r) and (r.get("method") or "").strip() != now:
                old[(r.get("method") or "").strip() or "blank"] += 1
        for label, n in sorted(old.items()):
            self.miss(f"{n} of today's row(s) have method {label}; SCAN.md's current version is {now}")

    def amounts(self):
        rows = [r for r in bs.system_ranged(self.rows, ("system", sf.DAY_SOURCE)) if self.mine(r)]
        known, need = set(), Counter()
        for r in bs.system_ranged(self.rows, ("system", sf.DAY_SOURCE)):
            known.add(tuple(sf.num(r[k]) for k in ("snow_lo", "snow_hi", "snow_ml")))
        for r in rows:
            site, (lo, hi, ml) = r["site"].strip(), (sf.num(r[k]) for k in ("snow_lo", "snow_hi", "snow_ml"))
            region, name = sf.SLICE_REGION[site], NAMES[site]
            first, last, _ = sf.snow_window(r)
            what = f"{name} {bs.window_label(first, last)}" + (" (single morning)" if sf.is_day(r) else "")
            if None in (lo, hi, ml):
                self.miss(f"{what}: the row has an incomplete range")
                continue
            want = f'{bs.inch(lo)}–{bs.inch(hi)}", most likely {bs.inch(ml)}", ' + bs.brief_text(lo, ml, hi)
            if bs.na_reason(lo, ml, hi):
                want = want.split(" (")[0]
            need[(site, want)] += 1
            alone = region != "Colorado" and len({x["site"] for x in rows if sf.SLICE_REGION[x["site"].strip()] == region}) == 1
            src = self.update if self.pm else body(self.secs, region) or ""
            here = [x for b in (blocks(src) if self.pm else src.split("\n")) for x in b.split("\n")
                    if name in x or (alone and (not self.pm or region in b))]
            if sum(norm(x).count(want) for x in here) >= need[(site, want)]:
                if sf.is_day(r) and not any(want in norm(x) and re.search(r"\balone\b", x) for x in here):
                    self.miss(f'{what}: its line does not say "report alone", so it reads as a storm total')
                continue
            if want in norm(self.text):
                self.hand(f"{what}: its band and odds are in the text, but not clearly beside {name}")
            else:
                self.miss(f"{what}: not in the text as band_score.py prints it ({want})")
        self.unlogged(self.update if self.pm else "\n".join(body(self.secs, r) or "" for r in REGIONS), known)

    def unlogged(self, where, known):
        n = r"(\d+(?:\.\d+)?)"
        for m in sorted(set(re.findall(rf'{n}–{n}", most likely {n}"', norm(where)))):
            if tuple(map(float, m)) not in known:
                self.hand(f'"{m[0]}–{m[1]}", most likely {m[2]}"" matches no row logged today')

    def decisions(self):
        if self.pm:
            return self.calls_named([(b, regions_in(b.split("\n")[0]) or regions_in(b)) for b in blocks(self.update)])
        self.radar_calls()

    def trip(self, b):
        """(a bullet of "Ahead" without the words that weigh a trip, which may name another storm's call, its paragraphs or the two cases of an older one; the fields
        the app reads from it (app_data.told))."""
        import app_data as ad
        said = ad.told(b)
        return " ".join(filter(None, (said.get(k) for k in ("text", "shoes", "decide", "ask")))), said

    def verdict(self, b):
        """trip(b)'s words, with the first sentence of its paragraphs: where we stand on this trip, so a call word there is its own."""
        rest, said = self.trip(b)
        return " ".join([rest, *re.split(r"(?<=[.!?])\s+", said["take"][0])[:1]]) if "take" in said else rest

    def radar_calls(self):
        for b in blocks(self.radar):
            words = set(CALL.findall(self.verdict(b)))          # the rest of its paragraphs may name another storm's call
            if not words:
                continue
            head = re.search(r"\*\*(.+?)\*\*", b, re.S)
            head = head.group(1) if head else ""
            if len(set(CALL.findall(head))) == 1:               # "It flips to GO if ..." beside the bullet's one call is what would change it, not a second call
                words = set(CALL.findall(head + " " + " ".join(x for x in re.split(r"(?<=[.!?*])\s+", self.verdict(b)) if not FLIP.search(x))))
            label, said, reg, days = norm(b)[:60].strip(), set(CALL.findall(head)), regions_in(head), days_of(head, self.issued)
            if len(said) == 1 and len(reg) > 1 and days and words == said and re.search(TRIP, head):
                self.two_states(label, said.pop(), reg, days)
                continue
            if len(said) != 1 or len(reg) != 1 or not days or words != said:
                self.hand(f'{self.listed} "{label}...": match its call to live/decisions.csv (needs one call, region and date in bold)')
                continue
            word, hit = said.pop(), []
            for x in days:
                c = self.standing(reg[0], x)
                hit.append(bool(c) and c["call"] == word)
            if not any(hit):
                self.miss(f"{self.listed} says {word} for {reg[0]} {days[0]}..{days[-1]}, no live/decisions.csv row says so")
            elif not all(hit):
                self.hand(f"{self.listed} says {word} for {reg[0]} {days[0]}..{days[-1]}, live/decisions.csv holds only some of those days")

    def two_states(self, label, word, reg, days):
        """One call for a trip window naming two states: a row for each (SCAN.md Write step 3)."""
        held = {r: [bool(c) and c["call"] == word for c in (self.standing(r, x) for x in days)] for r in reg}
        none = [r for r in reg if not any(held[r])]
        if len(none) == len(reg):
            self.miss(f"{self.listed} says {word} for {' and '.join(reg)} {days[0]}..{days[-1]}, no live/decisions.csv row says so for either")
        elif none:
            self.hand(f'{self.listed} "{label}...": live/decisions.csv has no {word} row for {" and ".join(none)}; each state it names needs one')
        for r in reg:
            if any(held[r]) and not all(held[r]):
                self.hand(f"{self.listed} says {word} for {r} {days[0]}..{days[-1]}, live/decisions.csv holds only some of those days")

    def times(self):
        """Each decisions.csv row issued on the checked date: a readable time, and not one still to come if that is today."""
        for c in self.logged_today:
            what, said = f"live/decisions.csv, {c['region']} {c['call'] or c['kind']}", (c["time"] or "").strip()
            try:
                at = dt.datetime.strptime(said, "%H:%M").time()   # as the scorer reads it
            except ValueError:
                self.miss(f"{what}: time {said!r} is not HH:MM")
                continue
            if self.issued == self.now.date() and at > self.now.time():
                self.miss(f"{what}: time {said} is later than now ({self.now:%H:%M} MT)")

    def graded_early(self):
        """Colorado's graded call is the last one before 5 am of the ski day, whoever made it (score_forecasts.py, "Decision log"): the evening's, and the early
        check's or a chat's change of it. The overnight update is about tomorrow on, so it logs none for a window that holds today."""
        for c in self.logged_today:
            if c["kind"] == "call" and sf.run_of(c) in ("scan", "am") and (c["time"] or "").strip().zfill(5) < "09:00" and c["ski_from"] <= self.day <= (c["ski_to"] or c["ski_from"]):
                self.miss(f"live/decisions.csv, {c['region']} {c['call']} {c['ski_from']}..{c['ski_to']}: the overnight update logged a call at {c['time']} for days that hold today, "
                          "which may be graded in place of last evening's; not pushed yet: start it tomorrow, or take it out")

    def calls_named(self, found):
        """found: [(a block of words, the regions it is about)]."""
        unclear, covered = [], set()
        for b, reg in found:
            words = set(CALL.findall(b))
            if not words:
                continue
            log = {c["call"] for c in self.ahead(reg[0])} if len(reg) == 1 else set()
            if len(reg) != 1 or len(words) != 1 or (len(log) > 1 and words <= log):
                unclear.append((norm(b)[:60].strip(), words))
            elif words == log:
                covered |= words
            else:
                self.miss(f"the update says {words.pop()} for {reg[0]}, live/decisions.csv has "
                          f"{' and '.join(sorted(log)) or 'no call ahead'}")
        for label, words in unclear:
            if words - covered:
                self.hand(f'"{label}...": match {", ".join(sorted(words))} to live/decisions.csv')

    def after_close(self, site, day):
        """A bullet or paragraph that names the resort and its snow after the lifts close. Its number is not checked."""
        text = self.update if self.pm else body(self.secs, "Colorado") or ""
        lines = (" ".join(x.split()) for x in re.split(r"\n\s*\n|\n(?=\s*[-*+] )", text))
        if not any(NAMES.get(site, site) in x and re.search(r"after (?:the )?lifts close\b", x, re.I) for x in lines):
            self.miss(f'{NAMES.get(site, site)}: no line with its snow after the lifts close for the {day} report, or "timing not read"')

    def timing(self):
        refused = []
        days(read_timing(self.main), self.day, self.later, refused)
        for site, day in refused:
            self.miss(f"live/timing.csv: the {site or '?'} row for {day or '?'} is refused, so nothing is drawn for it (brief_visual.py says why): add a corrected one (site or day mistyped: same amounts and basis)")

    def single_morning(self):
        for c in self.ahead("Colorado"):
            if c["tier"] != "3" or c["call"] == "SKIP" or not c["best_day"]:
                continue
            day = dt.date.fromisoformat(c["best_day"])
            if not 1 <= (day - self.issued).days <= sf.DAY_MAX_LEAD or self.standing("Colorado", day) is not c:
                continue
            for site in [c["site"], *(c["alt_sites"] or "").split()]:
                one, total = [], []
                for r in self.rows:
                    first, last, _ = sf.snow_window(r)
                    if r["site"].strip() == site and first <= day <= last:
                        (one if first == last else total).append(r)
                own = [r for r in one if sf.is_day(r)]
                if not one:
                    self.miss(f"{NAMES.get(site, site)}: no system-day row for the {day} report ({c['call']}, best day)")
                elif own and len(own) < len(one):
                    self.miss(f"{NAMES.get(site, site)}: a system-day row repeats the one-morning system row for {day}")
                if one and (day - self.issued).days <= 2:   # a ski day inside 60 h: no timing row is made further out
                    self.after_close(site, day)
        for r in filter(sf.is_day, self.rows):
            if sf.day_problem(r):
                self.miss(f"system-day row {r['site']} {r['snow_from']}: {sf.day_problem(r)}")
                continue
            day = sf.d(r["snow_from"])
            for x in self.rows:
                first, last, _ = sf.snow_window(x)
                if not sf.is_day(x) and x["site"] == r["site"] and first <= day <= last and first < last \
                        and (sf.num(x["snow_ml"]) or 0) < sf.num(r["snow_ml"]):
                    self.miss(f"{NAMES.get(r['site'], r['site'])}: {day} alone ({r['snow_ml']}\") is more than the total holding "
                              f"it ({x['snow_ml']}\")")

    def nws(self):
        if self.later:
            return
        key = lambda r: (r["site"], r["snow_from"], r["snow_to"])
        have = {key(r) for r in self.all_rows if sf.source_of(r) == "nws" and (r["note"] or "").startswith(sf.GRID_STEPS)}
        for site, a, b in sorted({key(r) for r in self.rows if sf.source_of(r) == "system" and r["snow_from"]} - have):
            if f"no nws row, {site} {a}..{b}" in self.gaps:
                continue
            say = self.hand if re.search(r"\bnws\b", self.gaps, re.I) and (site in self.gaps or NAMES[site] in self.gaps) else self.miss
            say(f'{NAMES[site]} {a}..{b}: no grid `nws` row, and Data gaps has no "no nws row, {site} {a}..{b}: reason"')

    def this_update(self, made):
        """Was a file or line a script leaves, made at `made` (MT) or None, left by this update? None: nothing to ask of it."""
        today = made is not None and made.date() == self.issued
        if today and made.time() >= sf.UPDATE_HOURS["pm"][0] and not self.later and self.update:
            return None                                                                 # the evening's took the morning's place; no update yet: a late morning one
        if not today or self.later and made.time() < sf.UPDATE_HOURS[self.slot][0]:     # an earlier update's; the first one's may be from any hour of the day
            return None if self.pm and self.now.date() == self.issued and self.now.hour >= 21 else False     # started too late: it writes no rows
        return True

    def three_way(self):
        """Every update runs three_way.py --write (SCAN.md, "Tomorrow morning's start"); its line is there on a quiet day too."""
        if self.day < THREE_FROM:
            return
        made, did = tw.last_ran(self.main / "live" / "forecasts.csv")
        ours = self.this_update(made)
        if ours and did.startswith(tw.NO_DATA):     # by hand, not a MISS: the step was run, and a rerun can't mend an archive that is down
            self.hand(f"three_way.py ran, but {did.rstrip('.')}: run it again; if it still reads none, start from NBM and name it in Data gaps")
        if ours is False:
            self.miss("live/forecasts.csv has no line from three_way.py for this update: run python3 pipeline/three_way.py --write, and start tomorrow's number from its page")

    def owed(self):
        """Every resort owed a number has one (owed.py's header). The rows are read now: the file was made before they were written."""
        if self.day < OWED_FROM:
            return
        path = self.main / "live" / "owed.json"
        found = ow.load(path) if path.exists() else None
        ours = self.this_update(found["made"].astimezone(sf.MT) if found else None)
        if not ours:
            if ours is False:
                self.miss("live/owed.json is not from this update: run python3 pipeline/owed.py and log a row for each resort it names")
            return
        due, _, unknown = ow.owed(found, [r for r in bs.read_forecasts(self.main) if self.by_now(r)])
        for site, storms in due.items():
            self.miss(f"{NAMES[site]}: owed a number, no row of ours holds {'; '.join(map(ow.text, storms))}")
        if unknown:
            self.hand('3"+ can\'t be ruled out: ' + "; ".join(unknown))

    def falling(self):
        """Our storms already falling with mornings left (rest_of_storm.falling())."""
        today, log = self.issued, [r for r in bs.read_forecasts(self.main) if r["issued"].strip() <= self.day]
        return rs.falling(rs.ad.our_calls(self.main, today)[1], {c: [] for c in NAMES}, bs.system_ranged(log), today)

    def rest(self):
        """A storm already falling has a row of today's for the mornings left (rest_of_storm.py's header); without one the app shows its old total once today's
        report is in. Not asked overnight: until that report the app keeps yesterday's row up."""
        if self.day < REST_FROM or self.early or self.late():
            return
        for s in self.falling():
            if not any(r["issued"] == self.day for r in s["rest"]):
                self.miss(f"{NAMES[s['site']]}: its storm is falling and no row of today's says what is left, report mornings {s['first']} to {s['last']}: run python3 pipeline/rest_of_storm.py and log it")

    def windows(self):
        """A window of ours keeps its mornings while they are all ahead (SCAN.md Write step 4, "Window"): dropped ones would leave the older, wider row graded.
        From sf.STANDING_START one it left may have a later row of its own instead (0" is a forecast: SCAN-NOTES.md, "The grading start")."""
        if self.day < OWED_FROM:
            return
        rows = [(r, sf.snow_window(r)[:2]) for r in bs.read_forecasts(self.main) if sf.source_of(r) == "system" and sf.num(r.get("snow_ml")) is not None
                and r["issued"].strip() <= self.day and self.by_now(r)]
        seen = []
        for k, (r, w) in reversed(list(enumerate(rows))):
            if r["issued"].strip() != self.day or any(s == r["site"] and sf.share_morning(w, x) for s, x in seen):
                continue
            seen.append((r["site"], w))
            old = [(n, x) for n, (q, x) in enumerate(rows[:k]) if q["site"] == r["site"] and x[0] > self.issued and sf.share_morning(w, x)]
            if sf.in_updates(self.day):
                left = {m for n, x in old for m in span(*x) - span(*w) if not any(q["site"] == r["site"] and m in span(*y) for q, y in rows[n + 1:])}
                if left:
                    self.miss(f"{NAMES[r['site']]} {w[0]}..{w[1]}: an earlier window of ours also held {', '.join(map(str, sorted(left)))}, still ahead, with no newer row: "
                              'log one for each (0" if nothing), or the older number is graded or the morning gets no grade')
                continue
            old = [x for _, x in old]
            whole = min([w[0]] + [x[0] for x in old]), max([w[1]] + [x[1] for x in old])
            if whole != w:
                self.miss(f"{NAMES[r['site']]} {w[0]}..{w[1]}: an earlier window of ours held more mornings, still ahead; log it for {whole[0]}..{whole[1]}, or the older number is graded")

    def late(self):
        """An afternoon update started after 9 pm: words and calls, no rows (SCAN.md, "Late, missed, twice or refused")."""
        return self.pm and self.now.date() == self.issued and self.now.hour >= 21

    def dropped(self):
        """From sf.STANDING_START: a storm of ours still ahead that this update left out whole. Its old number is graded unless a newer row starts on the same
        morning, 0" included (score_forecasts.py, "Standing forecast"); a storm with some row now is windows()'s. The day's first update logs every number, so one
        from an earlier day with no row since is a MISS. Later that day only what moved is logged, so no row usually means unchanged: by hand, and only when
        "Ahead" held the storm in the saved words of the day's update before and neither it nor "Next ski day" does now. One those words never listed isn't seen.
        Overnight, a row for mornings a falling storm gained stays as it is, like the rest of that storm (rest())."""
        if not sf.in_updates(self.day) or self.late():
            return
        kept = [(s["site"], s["first"], s["last"]) for s in self.falling()] if self.early else []
        import app_data as ad
        import save_update as su
        rows = [r for r in sf.split_slips(bs.read_forecasts(self.main))[0] if r["issued"].strip() <= self.day and self.by_now(r)]
        ours = [(r, sf.snow_window(r)[:2]) for r in rows if sf.source_of(r) == "system" and sf.has_snow(r)]
        was = next((u["states"] for u in su.load(self.main, 20) if u["written"] == self.day and su.slot(u) < self.slot), None)
        said = ad.states(self.main, self.issued, self.day) if self.later else {}
        for i in sf.standing(rows):
            r, w = rows[i], sf.snow_window(rows[i])[:2]
            today = r["issued"].strip() == self.day
            if w[0] <= self.issued or not sf.num(r["snow_ml"]) or today and self.mine(r) or any(
                    x["site"] == r["site"] and x["issued"].strip() == self.day and (not today or sf.slot(x) > sf.slot(r)) and sf.share_morning(w, y) for x, y in ours):
                continue
            if any(r["site"] == c and a <= w[0] and w[1] <= b for c, a, b in kept):
                continue
            storm, old = f"{NAMES[r['site']]} {w[0]}..{w[1]}", f'{sf.num(r["snow_ml"]):g}"'
            if not today:
                self.miss(f'{storm}: our {old} of {r["issued"]} is still ahead and no row of today covers it: log what you expect now, 0" if the storm is gone, or the old {old} is graded')
            elif (was is None or self.listed_ahead(was, r["site"], w)) and not self.listed_ahead(said, r["site"], w):
                gone = "no saved words of an earlier update today to compare" if was is None else 'it was under "Ahead" earlier today'
                self.hand(f'{storm}: {gone}, and "Ahead" doesn\'t list it now. If the storm is gone, log it at 0", or today\'s earlier {old} is graded; if it still stands, put it back in the words')

    def listed_ahead(self, states, site, w):
        """Do these words (app_data.states) list a storm: a bullet of "Ahead" with one of its days and its resort, or its state with no resort named; or, for tomorrow's report, "Next ski day"?"""
        import app_data as ad
        name = rf"\b{re.escape(NAMES[site])}\b"
        for k, region in ad.REGIONS.items():
            words = states.get(k, {})
            if w[0] <= self.issued + dt.timedelta(1) <= w[1] and re.search(name, words.get("next", "")):
                return True
            for b in blocks(words.get("ahead", "")):
                head = (re.search(r"\*\*(.+?)\*\*", b, re.S) or [b, b])[1]
                if span(*w) & set(days_of(head, self.issued) or ()) and (
                        re.search(name, head) or site in region["sites"] and not any(re.search(rf"\b{re.escape(n)}\b", head) for n in NAMES.values())):
                    return True
        return False

    def open_calls(self):
        todo = (self.main / "TODO.md").read_text(encoding="utf-8")
        live = set()
        for p in sorted((self.main / "live").glob("*.md")):
            t = p.read_text(encoding="utf-8")
            if p.name.startswith("_") or not re.search(r"(?m)^verified: *no\b", t):
                continue
            m = re.search(r"(?m)^region: *(\w+)", t)
            live.add(m.group(1).capitalize() if m else "")
            line = re.search(rf"\*\*([^*]+):\*\* verify `live/{re.escape(p.stem)}(?:\.md)?`", todo)
            due = days_of(line.group(1), self.issued) if line else None
            if not line:
                self.miss(f"TODO.md has no verify line for live/{p.name}")
            elif not due:
                self.hand(f"TODO.md's verify line for live/{p.name} has no date I can read")
            elif due[0] < self.issued:
                self.miss(f"live/{p.name} was due for verification {due[0]}")
        for region in REGIONS:
            for c in self.ahead(region):
                if c["call"] != "SKIP" and region not in live:
                    self.miss(f"{c['call']} for {region} has no open live/ file")

    def go_lines(self):
        gos = {r for r in REGIONS if any(c["call"] == "GO" for c in self.ahead(r, int(self.pm)))}   # an evening's today is over
        near = set()   # COMMIT or EXECUTE by lead time and not a SKIP. A SKIP 0-3 days out: open question, IMPROVE.md (6)
        if self.near:
            near = {r for r in REGIONS for c in self.ahead(r, int(self.pm)) if c["call"] == "WATCH" and c["tier"] in ("1", "2")
                    and (dt.date.fromisoformat(c["ski_from"]) - self.issued).days <= 3} - gos
            for b in blocks(self.radar):
                head = re.search(r"\*\*(.+?)\*\*", b, re.S)      # its own call, in the bold: the words may say what would make it a GO
                gos |= set(regions_in(head[1]) or regions_in(b.split("\n")[0])) if head and re.search(r"\bGO\b", head[1]) else set()
        rated = self.avalanche_lines(self.rated)
        for region in sorted(gos | near):
            what, center = f"{'GO' if region in gos else 'WATCH 3 days out or less'} in {region}", CENTER[region].split("|")[0]
            own = [x for named, x in rated if named == region]
            if own and all(re.search(r"\bunavailable\b", x, re.I) for x in own):
                self.hand(f"{what}: its avalanche line says unavailable; read it now, or tell him where to look")
            elif not own and any(isinstance(named, set) and region in named for named, _ in rated):
                self.hand(f"{what}: is its avalanche line from {center}?")
            elif not own and not self.not_out_yet(region):
                self.miss(f"{what}: no avalanche line (danger and top problem, {center})")
            if region not in gos:
                continue
            sure, maybe = self.road_lines(self.roads, len(gos) == 1)
            if region not in sure:
                (self.hand if region in maybe else self.miss)(f"{what}: no road line" + (" that is clearly its own" if region in maybe else ""))

    def not_out_yet(self, region):
        """Overnight, Utah's and Bridger-Teton's ratings for today (about 7 am) aren't out; the words say so and the morning update gives them. In the afternoon Colorado's
        for tomorrow (4:30 pm) isn't, and the short update after it gives that one."""
        say = "4:30|out yet" if self.slot == "pm" and region == "Colorado" else "morning update|out yet" if self.early and region != "Colorado" else ""
        return bool(say and re.search(rf"\b(?:avalanche|rating)\b.*\b(?:{say})\b", body(sections(self.rated), region) or "", re.I))

    def road_lines(self, text, alone):
        """(regions with a road line of their own, regions that may have one). A line's home is the state section it sits in, else the region its top
        bullet opens with. It is for its home and for the roads and agencies it names; with no one home, for the places its sentence names too. Only
        maybe: its home when it names just another region's roads, a place named later in it, and any region when it names nobody (alone: there is one
        GO, so it is that one's). The word "road" in passing is maybe too; a line with neither that nor an agency is no road line."""
        named = lambda x: set(regions_in(x)) | ({"Jackson"} if re.search(r"\bWyoming\b", x) else set())  # noqa: E731
        bullet, road = re.compile(r"\s*[-*+] "), re.compile(r"\broads?\b", re.I)
        lines, home, sure, maybe = text.split("\n") + [""], set(), set(), set()
        in_state, before = False, ""
        for n, x in enumerate(lines):
            last, before = before, x
            if x.startswith("## "):
                home = {r for r in REGIONS if x[3:].startswith(r)}
                in_state = bool(home)
            if not x.strip() or x.startswith("#") or re.fullmatch(r"\W*avalanche and roads\W*", x, re.I):     # the assembled brief's heading is no line
                continue
            deep = len(x) - len(x.lstrip())
            if not deep and not in_state:
                home = named((re.match(r"\s*[-*+] \*\*.+?\*\*", x) or [x])[0]) if bullet.match(x) else set()
            if last.strip() and not last.startswith("#") and not bullet.match(x) and not road.search(x):
                continue                                                                 # a wrapped line: read with the one it belongs to
            own, whole = [x], [x]                                                        # with its wrapped lines; and with the bullets under it
            for y in lines[n + 1:]:
                under = len(y) - len(y.lstrip()) > deep or not bullet.match(x) and x.rstrip("* ").endswith(":")
                if not y.strip() or y.startswith("#") or bullet.match(y) and not under:
                    break
                own += [y] if len(own) == len(whole) and not bullet.match(y) else []
                whole.append(y)
            hit = any(map(ROAD.search, own))                                             # line by line: joined, a later colon would make "roads" one
            own, whole = " ".join(own), " ".join(whole)
            if not (hit or road.search(own)):
                continue
            routes = {r for r in REGIONS if re.search(ROUTES[r], whole, re.I)}
            sentence = next((y for y in re.split(r"(?<=[.!?])\s+", own) if ROAD.search(y)), "")
            mine = routes | (set(regions_in(sentence)) if len(home) != 1 else home if not routes else set())
            might = mine | home | named(whole) or set(REGIONS)
            maybe |= might
            sure |= (mine or (might if alone else set())) if hit else set()
        return sure, maybe

    def avalanche_lines(self, text):
        """[(whose, words)] of the avalanche lines. whose: the region whose center the line names (a line naming two is cut at each name), or,
        with no center named, the set of regions it could be for: those it names and the one whose section it sits in, else any. A line naming two
        is cut only when each center comes before a rating of its own; else ("moderate (CAIC), low (UAC)") it is by hand for all it names."""
        out, section = [], None
        for x in text.split("\n"):
            if x.startswith("## "):
                section = next((r for r in REGIONS if x[3:].startswith(r)), None)
            x = norm(x)
            if not re.search(rf"avalanche\b(?![ -]cent)[^.]*{RATING}", x, re.I):
                continue
            named = [(m.start(), next(r for r in REGIONS if re.search(CENTER[r], m[0]))) for m in CENTERS.finditer(x)]
            if len({r for _, r in named}) < 2:
                out.append((named[0][1] if named else set(regions_in(x)) | ({section} if section else set()) or set(REGIONS), x))
                continue
            named = [n for k, n in enumerate(named) if not k or n[1] != named[k - 1][1]]      # "CAIC (Colorado Avalanche ...)" is one name
            cuts = [(r, x[i:j]) for (i, r), (j, _) in zip(named, named[1:] + [(len(x), None)])]
            if re.search(RATING, x[:named[0][0]], re.I) or not all(re.search(RATING, c, re.I) for _, c in cuts):
                cuts = [({r for r, _ in cuts}, x)]
            out += cuts
        return out

    def colorado_lines(self):
        """One line per Colorado resort when its pages, read today, showed snow (SCAN.md, "Colorado by resort"): a line that starts with the
        resort (a date may come first), alone or in a list, then an amount, a dash or a word for none. What fell (FELL) and a base depth don't
        count; in a line that has either, a lone amount with no range and no day ahead is by hand. 1"+ at any of them counts as snow. Whose number
        it is isn't checked."""
        if self.pm or not any(sf.source_of(r) == "opensnow-model" and sf.SLICE_REGION.get(r["site"].strip()) == "Colorado"
                              and (sf.num(r["snow_ml"]) or 0) >= 1 for r in self.all_rows):
            return
        ahead = [self.issued + dt.timedelta(n) for n in range(1, 6)]
        ahead = "|".join([f"{d:%a}(?:[a-z]*day)?" for d in ahead] + [f"{d.month}/{d.day}" for d in ahead] + [f"{MONTHS[d.month - 1]}[a-z]* {d.day}" for d in ahead])
        clear = re.compile(rf'{NUM}\s*[–-]\s*{NUM}|\b(?:{ahead}|tonight|tomorrow|weekend|more|another|on top of)\b', re.I)
        amount = re.compile(rf"{NUM}(?:\"|\s*(?:inch(?:es)?\b|in(?=[.,;)|]|\s*$)))|{INCHES}", re.I)
        none = re.compile(r"\b(?:none|nothing|no (?:new )?snow|trace|dusting|quiet|dry(?=[.;,]|$|\s+(?:until|till|through|to|for|all|from|on|by|then|and|again|this)\b))(?!\w)", re.I)
        said, unsure = set(), set()
        for x in (body(self.secs, "Colorado") or "").split("\n"):
            x = re.sub(r"^[\s\-+|]+", "", x.replace("*", "").replace("Arapahoe Basin", "A-Basin"))
            lead, rest = re.match(r'([^:|"\d–—]*)(.*)', LEAD_DATE.sub("", x)).groups()
            verb = FELL.search(lead)                                            # 'Copper reported 7", and 2–4" Saturday'
            past = verb or FELL.search(rest) or BASE.search(rest)
            pieces = PIECE.split((verb.group(0) if verb else "") + BASE.sub("", rest)) if past else [rest]
            pieces = [c for c in pieces if not FELL.search(c)]
            got = [c for c in pieces if amount.search(c)]
            here = {s for s, n in NAMES.items() if re.search(rf"\b{re.escape(n)}\b", lead)}
            if (any(not past or clear.search(c) for c in got) or any(map(none.search, pieces if verb else [lead + " " + rest] if not past else [lead] + pieces))
                    or not verb and re.search(r"^[:|\s]*(?:[–—-]+\s*(?=[|.,;(]|$)|0(?!\d|\.\d|\s*(?:[–\"-]|to\b|°|%|mph|deg)))", rest)):
                said |= here
            elif got:
                unsure |= here
        for site, name in NAMES.items():
            if sf.SLICE_REGION[site] != "Colorado" or site in said:
                continue
            if site in unsure:
                self.hand(f"{name}: its line in the Colorado section has an amount beside what fell or a base depth; is it the forecast?")
            else:
                self.miss(f"{name}: no line of its own in the Colorado section (its amount, or a dash)")

    def weekdays(self):
        for x in weekday_slips(self.dated, self.issued):
            self.miss(f"the words say {x}")

    def deepest(self):
        """"Deepest base of the winter" is false when live/reported.csv has a deeper one on an earlier morning (it starts Dec 12 2026, so it can't prove one true)."""
        import app_data as ad
        slugs = {n: [x["slug"] for x in ad.REPORTS[s] if x["slug"] not in ("snowbird", "aspenhighlands")] for s, n in NAMES.items()} | {
            "Snowbird": ["snowbird"], "Highlands": ["aspenhighlands"]}
        said = [(s, m) for s in dict.fromkeys(re.split(r"(?<=[.!?;])\s+", norm(self.text))) for m in [DEEPEST.search(s)] if m]
        if not said:
            return
        with (self.main / "live" / "reported.csv").open(encoding="utf-8") as fh:
            rows = {(r["resort"], r["morning"]): sf.num(r["base"]) for r in csv.DictReader(x for x in fh if x.strip() and not x.startswith("#"))}
        for s, m in said:
            name = (re.findall(rf"\b(?:{'|'.join(slugs)})\b", s[:m.start()]) or [None])[-1]
            seen = [sorted((day, b) for (slug, day), b in rows.items() if slug == x and b is not None and day <= self.day) for x in slugs.get(name, ())]
            deeper = [(max(b for _, b in x), x) for x in seen if x and x[-1][1] < max(b for _, b in x)]
            if not any(seen) or DOUBT.search(s) or re.search(r"\b(?:was|were|below|under|down|short of|close to)\b", s, re.I) \
                    or any(f'{top:g}"' in s for top, _ in deeper):
                self.hand(f'"{m[0]}" ({name or "no resort named before it"}): is it, in live/reported.csv?')
            elif len(deeper) == len(list(filter(None, seen))):
                top, x = deeper[0]
                self.miss(f'"{m[0]}" for {name}: live/reported.csv has {x[-1][1]:g}" on {x[-1][0]} and {top:g}" on {max(d for d, b in x if b == top)}')

    def ours(self):
        """Without a brief only (Updates.ours)."""

    def tracks(self):
        """Without a brief only (Updates.tracks)."""

    def morning_reads(self):
        """Without a brief only (Updates.morning_reads)."""

    def files(self):
        n = len(re.findall(r"\bBlend\b", self.text))
        if n:
            self.miss(f'"Blend" {n} time(s): the brief says NBM')
        if self.pm:
            return
        if not re.search(rf"(?m)^{self.day} \| ", (self.main / "live" / "radar.md").read_text(encoding="utf-8")):
            self.miss("no line for today in live/radar.md")
        if not (self.main / "live" / "briefs" / f"{self.day}.inputs.json").exists():
            self.miss("no .inputs.json (issue_record.py)")
        y = self.issued - dt.timedelta(1)
        if y <= PRACTICE_END and "\n## Afternoon update" not in (self.brief(y) or ""):
            self.miss(f"yesterday's brief ({y}) has no afternoon update")

    def reasons(self):
        """SCAN.md, "Why a number of ours moved": a number that moved far enough has its `move` row (lookbacks.py, moves())."""
        import considering as cs
        import lookbacks as lb
        log = self.main / "live" / "lookbacks.csv"
        if self.day < lb.MOVES_FROM or not log.exists():
            return
        rows = [r for r in bs.read_forecasts(self.main) if (r["issued"].strip(), sf.slot(r)) <= (self.day, self.slot)]
        for x in lb.moves(rows, [c for c in cs.table(self.main / "live/decisions.csv") if c["issued"] <= self.day], lb.reports(self.main), [r for r in lb.read(log) if r["when"][:10] <= self.day], self.day):
            self.miss(f'{x}. It moved and no reason is saved: a `move` row in live/lookbacks.csv (its header, "MOVE ROWS"; "not known" is an answer)')

    def run(self):
        for f in (self.layout, self.opening, self.method, self.amounts, self.decisions, self.times, self.graded_early, self.single_morning, self.timing, self.reasons, self.nws, self.three_way, self.owed, self.rest, self.windows, self.dropped, self.open_calls, self.go_lines, self.colorado_lines, self.morning_reads,
                  self.weekdays, self.deepest, self.ours, self.tracks, self.files):
            try:
                f()
            except Exception as e:  # noqa: BLE001  a check that breaks is not a pass
                self.hand(f"the {f.__name__} check failed: {e!r}")
        return self.out


STATES = {"Colorado": "Colorado", "Utah": "Utah", "Wyoming": "Jackson"}      # a state's heading in both files: its name in decisions.csv
AFTER = r"after (?:the )?lifts close\b|timing not read"
OVERVIEW = ("What changed", "Headline", "Overall", "Long range", *STATES)    # the AI and 15-day sections may be left out, and carry no label
MODEL_PARTS = ("AI and regular European", "Next 15 days")                    # headed "(day, run ...)"; mostly the models' amounts, so only "our N"" is read
OUR = re.compile(rf'\b[Oo]ur\b([^.;:"()]{{0,50}}?)((?:(?:\s*,|\s+and|\s+then|\s+plus)*\s+(?:about\s+|~\s*)?{AMOUNT.pattern})+)(?!\s+(?:[\w-]+\s+){{0,2}}(?:bar|mark|line|threshold|base|stake)\b)')     # "our 12" bar for a trip" is no forecast
PARTS = ("Why", "Skiing", "Days", "Sources")                                 # in every state, at every update
# A low's track, a mountain and more or less snow in one sentence (SCAN.md, "The setup": a track names no mountain). A trough's path, and a sentence that says the track doesn't tell, are left alone.
TRACK = re.compile(r"\b(?:Nebraska|Kansas|Oklahoma|Texas|New Mexico|Panhandle|lows?(?:['’]s)? (?:\w+ ){0,2}(?:tracks?|goes|leaves|passes)|(?:north|south)(?:ern)? (?:half of (?:that|the) )?(?:track|route|path))\b", re.I)
MOUNTAIN = re.compile(rf"\b(?:{'|'.join(NAMES.values())}|Snowbird|Highlands|Vail|Breck(?:enridge)?|Keystone|Loveland|Summit County|I-70|(?:north|south|central)(?:ern)? mountains)\b")
SHARE = re.compile(r"\b(?:more|less|little|nothing|the most|the least|best|snowier|drier|wetter|wrap\w*|favou?r\w*|miss(?:es)?|big(?:ger)?|good|better|worse|hammered)\b", re.I)
NO_PICK = re.compile(r"n['’]t (?:pick|say|tell|show)\b|\bno mountain\b", re.I)
BAR = re.compile(rf'{NUM}\s*[–-]\s*{NUM}"\s+(?:that\s+)?(?:a|the|this)\s+(?:[\w-]+\s+){{0,2}}trip\s+(?:needs|takes|wants)\b')     # what a trip needs, no forecast
# Whose amount is it, in words nobody checks by eye first? THEIRS: a source or an old report, before the amount in its own clause. BOTH: we are in that clause
# too. SAID: how our own forecast is put. MAYBE: a condition or a depth. DEPTH: a base, before or after its amount. In doubt it is asked about, by hand.
THEIRS = re.compile(rf"\b(?:NWS|NBM|grids?|ensembles?|models?|OpenSnow|Joel|Sam|Evan|Alan|Seth|Jim|HRRR|RRFS|NAM|GFS|ECMWF|Euro|European|American|Canadian|famil(?:y|ies)|\d+z|"
                    rf"got|fell|fallen|reported|bar (?:is|stays)|(?:{'|'.join(NAMES.values())}|Snowbird|Highlands|Bowl|summit|stake|resort) reports)\b", re.I)
BOTH = re.compile(r"\b(?:I|me|my|we|our|ours|with|as|since|after|now|agrees?|backs?|supports?)\b", re.I)
SAID = re.compile(r"\bI['’]m (?:still )?(?:at|holding)\b|\bgets?\b|\breports?\b|~", re.I)
MAYBE = re.compile(r"\b(?:if|unless|could|might|may|would|up to|season|depth|base|snowpack|stake|ground|behind)\b", re.I)
DEPTH = (r"(?<!at the )\b(?:base|snowpack|depth)\s+(?:(?:depth|of|is|at|near|about)\s+)*~?$", r"\s+(?:base|snowpack)\b")
# a call word in a sentence that makes no call ("No GO this weekend", "whether it becomes a GO")
NO_CALL = re.compile(r"\b(?i:no|not|never|\w+n['’]t|whether|if|until|unless|could|would|might|may|becomes?)\b[^.,;:!?*()\n]*\b(?:GO|WATCH|SKIP)\b")
NOT_READ = r"\b(?:no|not|unread|missing|skipped|down|failed)\b|n['’]t\b"
PLACE = rf"\b(?:{'|'.join([*NAMES.values(), *STATES])})\b"
PLACES = re.compile(rf"{PLACE}(?:(?:[\s,&/:]|\band\b)+{PLACE})*")
LOOK_MAX = 200                                                               # characters: a short update's sentence is also its line on the phone
NOTES = ("Short-range check:", "Data gaps:", "Moved the call:", "Inputs as issued:")


class Updates(Check):
    """An update with no brief (top of this file): the same checks on live/states.md, live/overview.md and the saved update."""

    listed = '"Ahead"'

    def read_words(self):
        self.stamp = self.stamped()
        import app_data as ad
        self.states, told = self.current("states.md"), self.current("overview.md")          # an older section is no word of this update
        self.over = {h: ad.story(b)[0] for h, b in told.items()}
        self.told = ad.story(told.get("Overall", ""))[1:]
        self.marks = [(h.split(" (")[0], x) for h, b in sections(self.file("overview.md")).items() if f"({self.day}" in h and not h.startswith("Overall") for x in ad.story(b)[2]]
        self.kept = self.last_evenings()
        self.models = {h.split(" (")[0]: b for h, b in sections(self.file("overview.md")).items() if h.startswith(tuple(f"{n} ({self.day}" for n in MODEL_PARTS))}
        self.notes = self.states.get("Notes", "")
        self.gaps = next((x for x in self.notes.split("\n") if norm(x).lstrip("- ").startswith("Data gaps:")), "")
        self.update = ""
        self.text = "\n".join([*self.states.values(), *self.over.values()])
        self.dated = "\n\n".join([self.text, *self.models.values()])
        part = lambda name: "\n".join(f"## {r}\n{self.part(s, name)}" for s, r in STATES.items())  # noqa: E731
        self.ahead_words = self.fresh("\n\n".join(self.part(s, "Ahead") for s in STATES))
        self.radar = self.settled(self.ahead_words)
        self.near, self.rated, self.roads = True, part("Avalanche and roads"), part("Avalanche and roads")

    def stamped(self):
        """What this update's headings end in."""
        return f"({self.day}{', ' + sf.SLOTS[self.slot] if self.later else ''})"

    def last_evenings(self):
        """What the overnight update keeps word for word on a day with a GO or an early check (SCAN.md, "The overnight update"), as the files saved with last evening's
        words have it (the afternoon update's, a short one's after it, the early check's): each state's "Next ski day", "Early check" and "Ahead" bullet for today alone, and the first paragraph of "Overall". Rows and calls logged since
        may have replaced the ones it was checked against. A word changed: it is a new one, and checked."""
        today = [self.standing(r, self.issued) for r in REGIONS]
        if not self.early or not any(c and (c["call"] == "GO" or sf.run_of(c) == sf.FIVE_RUN) for c in today):
            return []
        import save_update as su
        was = [u for u in su.load(self.main, 20) if u["written"] == f"{self.issued - dt.timedelta(1)}" and su.slot(u).startswith("pm")]
        states = [x for u in was for x in u["states"].values() if isinstance(x, dict)]
        bullets = [b for x in states for b in re.split(r"\n(?=- )", x.get("ahead", "")) for head in [re.search(r"\*\*(.+?)\*\*", b, re.S)]
                   if head and days_of(head[1], self.issued) == [self.issued]]
        first = [(u["overview"].get("overall") or "").strip().split("\n\n")[0] for u in was]
        return sorted({x.strip() for x in [*(x.get(k, "") for x in states for k in ("next", "check")), *bullets, *first]} - {""}, key=len, reverse=True)

    def fresh(self, text):
        """text without last evening's words about today (kept)."""
        for x in self.kept:
            text = text.replace(x, "")
        return text

    def file(self, name):
        p = self.main / "live" / name
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def current(self, name):
        """{heading without its date: text} of the sections this update dated."""
        return {h[:-len(self.stamp)].strip(): b for h, b in sections(self.file(name)).items() if h.endswith(self.stamp)}

    def part(self, state, name):
        m = re.search(rf"(?ms)^### {name}\b[^\n]*\n(.*?)(?=^### |\Z)", self.states.get(state, ""))
        return m[1].strip() if m else ""

    def settled(self, text):
        """text without the call words of a sentence that makes no call; each is asked about, by hand."""
        def out(m):
            self.hand(f'"...{norm(text[max(0, m.start() - 30):m.end() + 20]).strip()}...": read as making no call; does live/decisions.csv agree?')
            return CALL.sub("(call)", m[0])
        return NO_CALL.sub(out, text)

    def run(self):
        have = [(d, sf.label_slot(x)) for d, x in re.findall(rf"(?m)^## .*\((\d{{4}}-\d\d-\d\d){sf.LABEL}\)\s*$", self.file("states.md"))]
        newest = max(have, default=("", ""))
        if not self.states and newest > (self.day, self.slot):
            which = f"{newest[0]} {sf.SLOTS[newest[1]]}"
            import save_update as su
            gone = [] if any(map(self.is_this, su.load(self.main, 9999))) else [
                f"MISS: live/updates/ has no file from the {sf.SLOTS[self.slot]} update of {self.day}: it was skipped or never saved, and saving now would keep the later words"]
            return gone + [f"CHECK BY HAND: live/states.md already holds a later update's words ({which}), so this update was not checked; check that one (if these are "
                    f"this update's words, their headings must end {self.stamp})"]
        return super().run()

    def excuses(self):
        """Data gaps cut at commas too, but not inside a list of resorts, and only the pieces about one place or one list: what a gap can excuse without doubt."""
        cut = re.split(r"[,;]|\.\s+(?=[A-Z])", PLACES.sub(lambda m: m[0].replace(",", " and"), self.gaps))
        return [x for x in cut if len(PLACES.findall(x)) == 1]

    def doubtful(self, name, words):
        """The first item of Data gaps, cut at semicolons only, with this resort and these words: to ask about, by hand."""
        return next((x for x in re.split(r";\s*|\.\s+(?=[A-Z])", self.gaps) if name in x and re.search(words, x, re.I)), None)

    def standing_rows(self):
        """Our newest number for each storm still ahead: a row of an earlier update goes once a newer one of the same kind shares a morning with it. A falling
        storm's call stays beside the row for what is left of it (score_forecasts.py, "What is left of a storm"), as on the app's card: the words give both.
        An older row for what was left goes like any other."""
        out, when = [], lambda r: (r["issued"].strip(), sf.slot(r))  # noqa: E731
        rows = [r for r in bs.system_ranged(bs.read_forecasts(self.main), ("system", sf.DAY_SOURCE)) if when(r) <= (self.day, self.slot)]

        def left(x, y):
            """Is x for some of what was left of y's storm, logged while it fell? (app_data.rests())"""
            a, b = sf.snow_window(y)[:2]
            return x["site"] == y["site"] and sf.is_day(x) == sf.is_day(y) and sf.d(y["issued"]) < a <= sf.d(x["issued"]) and a < sf.snow_window(x)[0] <= b

        def quoted(r, x):
            """Is r the call the app still gives beside x? Only if x's day has a row for the next morning on."""
            return left(x, r) and any(z["issued"] == x["issued"] and left(z, r) and sf.snow_window(z)[0] <= sf.d(z["issued"]) + dt.timedelta(1) for z in rows)
        for r in reversed(rows):
            w = sf.snow_window(r)[:2]
            call = not any(left(r, y) for y in rows)
            if w[1] >= self.issued and not any(
                    x["site"] == r["site"] and sf.is_day(x) == sf.is_day(r) and sf.share_morning(w, sf.snow_window(x)[:2])
                    and (when(x) > when(r) or sf.call_key(x) == sf.call_key(r)) and not (call and quoted(r, x)) for x in out):
                out.append(r)
        return out

    def loud(self):
        """[(where, region or None, words)] a reader takes as our forecast: not Sources, and of Why only the bold point each bullet opens with."""
        out = [(f'overview, "{h}"', STATES.get(h), self.over[h]) for h in OVERVIEW if h in self.over]
        for s, r in STATES.items():
            why = "\n\n".join(re.findall(r"(?ms)^- \*\*(.+?)\*\*", self.part(s, "Why")))
            out += [(f'{s}, "{n}"', r, t) for n, t in (("Next ski day", self.part(s, "Next ski day")), ("Why", why)) if t]
        return [(where, r, self.fresh(t)) for where, r, t in out]

    # ------------------------------------------------------------ the checks that differ
    def layout(self):
        import app_data as ad
        for name, have, want in (("live/states.md", self.states, [*STATES, "Notes"]), ("live/overview.md", self.over, OVERVIEW)):
            gone = [h for h in want if not have.get(h, "").strip()]
            if gone:
                self.miss(f"{name}: no words of this update under {', '.join(gone)}; each heading ends {self.stamp}")
        for s in filter(self.states.get, STATES):
            for n in PARTS:
                if not re.search(r"\w", self.part(s, n)):
                    self.miss(f'{s}: nothing under "### {n}"')
            if self.part(s, "Days"):
                self.days_ahead(s, self.part(s, "Days"))
            for n in re.findall(r"(?m)^### +(.+?)\s*$", self.states[s]):
                if re.sub(r"\s*\(.*", "", n) not in ad.PARTS:
                    self.hand(f'{s}: "### {n}" is no heading the app or this check knows, so its words were not read')
        if self.pm and not any(self.part(s, "Next ski day") for s in STATES):
            self.miss('no state has a "### Next ski day"')
        for n in NOTES:
            if self.notes and not re.search(rf"(?m)^[\s>*_-]*{n}", self.notes) and not (n == NOTES[-1] and self.late()):
                self.miss(f'Notes: no line starting "{n}"')
        self.story_days()
        self.title()
        self.who_said()

    def story_days(self):
        """The line above each of Overall's paragraphs that says which days it covers, as the app reads it (app_data.story())."""
        paras, wrong = self.told
        for x in wrong:
            self.miss(f'Overall: "{x}"; write `<!-- days: YYYY-MM-DD to YYYY-MM-DD; show: a map, then its charts -->` right above its card (the names: SCAN.md, "Overall, its shape")')
        for h, x in self.marks:
            self.miss(f'{h}: "{x}"; only Overall has days lines, so take the mark out')
        before, dated = None, [p for p in paras if p["from"]]
        for p in dated:
            maps = [x for x in p.get("show", []) if x in MAPS]
            if len(maps) > 1 or len(p.get("show", [])) - len(maps) > 3:
                self.miss(f"Overall: the card of {p['from']} shows {', '.join(p['show'])}; one map and at most three charts")
        if sum(p["hangs"] for p in dated) > 1:
            self.miss('Overall: more than one card "hangs on"; keep the one the most hangs on')
        for p in dated:
            a, b = (dt.date.fromisoformat(p[k]) for k in ("from", "to"))
            if max(abs(a - self.issued), abs(b - self.issued)) > dt.timedelta(15):
                self.miss(f"Overall: the days line {a} to {b} is more than 15 days from this update")
            if p["hangs"]:
                continue
            if before and a != before + dt.timedelta(1):
                self.miss(f'Overall: the days line {a} to {b} follows one that ends {before}; each starts the day after the last, but one with "; hangs on"')
            before = b
        if self.day >= DAYS_FROM and self.over.get("Overall", "").strip() and not dated and not wrong and not isinstance(self, Short):
            self.hand("Overall has no days line above any paragraph, so the app can't play it on the map (SCAN.md, \"Overall, its shape\")")

    def title(self):
        """The Headline's first sentence is Home's title, set very large ("Our current headline is three lines", Aybars, Dec 28 2026)."""
        first = re.split(r"(?<=[.!?])\s", self.over.get("Headline", "").strip())[0]
        if self.day >= TITLE_FROM and first and not 12 <= len(first.rstrip(".")) <= TITLE_MAX:
            self.miss(f'Headline: its first sentence is {len(first.rstrip("."))} characters; at most {TITLE_MAX}, 25 to 45 is right (SCAN.md, "Headline, its shape")')

    def who_said(self):
        """Whose view moved: "both Utah forecasters" told him nothing (Aybars, Dec 28 2026). An office's ("Salt Lake's forecasters") says who."""
        text = self.over.get("What changed", "")
        if self.day >= DAYS_FROM and re.search(r"(?<!['’]s )\bforecasters\b", text) and "](http" not in text:
            self.hand('What changed says "forecasters" and links no post: who are they?')

    def opening(self):
        """Our amounts in the words, each against our newest rows; the app draws the rest from the rows themselves."""
        rows, plain = self.standing_rows(), lambda t: BAR.sub("", re.sub(r"\s+", " ", t.replace("*", "")))  # noqa: E731
        for where, _, text in self.loud():
            for b in blocks(text):
                self.against_rows(where, plain(b), rows, sourced=True)
        for b in blocks(self.ahead_words):
            head = re.search(r"\*\*(.+?)\*\*", b, re.S)
            named = {n for n in NAMES.values() if head and re.search(rf"\b{re.escape(n)}\b", head[1])}
            rest, said = self.trip(b)
            for t, soft in (rest, False), *((x, True) for x in (said.get("for"), said.get("against"), *said.get("take", ())) if x):
                self.against_rows(f'"Ahead", {norm(head[1] if head else b)[:40].strip(" .")}', plain(t), rows, named if len(named) == 1 else (), True, soft)

    def ours(self):
        """Each "our N"" of the sections about the models: a most likely or range of our newest rows, or several windows of one resort added up."""
        rows = sorted(self.standing_rows(), key=lambda r: sf.snow_window(r)[0])
        near, name = lambda a, b: abs(a - b) <= 0.5, re.compile(rf"\b(?:{'|'.join(NAMES.values())})\b")  # noqa: E731
        for h, text in self.models.items():
            for s in re.split(r"(?<=[.!?])\s+", norm(text)):
                for m in OUR.finditer(s):
                    if THEIRS.search(m[1]):
                        continue
                    at = re.match(rf"\s+(?:at|for|in)\s+({name.pattern})", s[m.end():])
                    who = at[1] if at else (name.findall(s[:m.start(2)]) or [None])[-1]
                    for a, b in ((float(x[1]), x[2] and float(x[2])) for x in AMOUNT.finditer(m[2])):
                        hit = False
                        for site in {r["site"].strip() for r in rows if who in (None, NAMES[r["site"].strip()])}:
                            got = [(r, [sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi")]) for r in rows if r["site"].strip() == site]
                            mls = [x[1] for r, x in got if not sf.is_day(r)]
                            sums = [sum(mls[i:j]) for i in range(len(mls)) for j in range(i + 2, len(mls) + 1)]
                            ends = [x for r, x in got if not sf.is_day(r) and None not in x]
                            both = [[sum(x[k] for x in ends[i:j]) for k in (0, 1, 2)] for i in range(len(ends)) for j in range(i + 2, len(ends) + 1)]
                            hit |= any(near(a, x[0]) and near(b, x[2]) for x in [*(x for _, x in got), *both]) if b else any(near(a, x) for x in [*(x[1] for _, x in got), *sums])
                        if hit:
                            continue
                        what = f'overview, "{h}": "{m[0].strip()}"' + (f" ({who})" if who else "")
                        if DOUBT.search(m[1]) or re.search(r"\b(?:yesterday|morning|earlier|was|were|had|from|bar)\b", m[1], re.I):
                            self.hand(f"{what}: not in our newest rows; an earlier number of ours, or no amount of ours?")
                        else:
                            self.miss(f"{what}: none of our newest rows has it")

    def tracks(self):
        """A low's track that is said to give a mountain more or less snow: never settled here, asked about by hand."""
        for s in dict.fromkeys(re.split(r"(?<=[.!?])\s+", norm(self.fresh(self.dated)))):
            if TRACK.search(s) and MOUNTAIN.search(s) and SHARE.search(s) and not NO_PICK.search(s):
                self.hand(f'"{s[:160]}": a low\'s track names no mountain (SCAN.md, "The setup"); take it out, and say only where the low may go')

    def amounts(self):
        for r in self.rows:
            if any((r.get(k) or "").strip() for k in ("snow_lo", "snow_ml", "snow_hi")) and None in (sf.num(r[k]) for k in ("snow_lo", "snow_ml", "snow_hi")):
                self.miss(f"{NAMES[r['site'].strip()]} {r['snow_from']}..{r['snow_to']}: the row has an incomplete range")
        self.unlogged(self.fresh(self.text), {tuple(sf.num(r[k]) for k in ("snow_lo", "snow_hi", "snow_ml")) for r in self.standing_rows()})

    def ruled_out(self, head, words):
        """Has he ruled out this whole window? "yes" only when a clause plainly says that and no more, or names every place in the bold; "no" when it leaves one of them
        standing, or nothing says it; else "ask"."""
        got, all_ = "no", set(re.findall(PLACE, head))
        for c in re.split(r"(?<=[.!?;:,])\s+|\s*[—–]\s*", norm(words)):
            m = re.search(rf"^(.*?)\brul(?:ed?|ing)\s+(.*?)\s*\bout\b\s*((?:both\s+)?{PLACES.pattern}|it\b|the (?:whole )?(?:trip|window)\b)?(.*)$", c, re.I)
            if not m:
                continue
            named = set(re.findall(PLACE, m[2] + " " + (m[3] or "")))
            if named and not all_ <= named:
                continue
            if (re.fullmatch(r"(?:(?:you|he|we|I)(?:['’](?:ve|s)| have| has)? (?:already )?)?", m[1], re.I) and (named or re.fullmatch(r"(?:it|this|that|the (?:whole )?(?:trip|window))?", m[2], re.I))
                    and not re.search(r"\w", m[4])):
                return "yes"
            got = "ask"
        return got

    def open_trips(self):
        """SCAN.md, "An open trip, told in paragraphs": every Tier 1-2 window still open. Its own call, in the bold, is SKIP, or it is ruled out or over: not asked."""
        import app_data as ad
        where = '(SCAN.md, "An open trip, told in paragraphs")'
        for b in blocks(self.radar):
            head = re.search(r"\*\*(.+?)\*\*", b, re.S)
            head = norm(head[1]).strip(" .") if head else ""
            rest, days = self.trip(b)[0], days_of(head, self.issued)
            out = self.ruled_out(head, rest)
            if not TRIP.search(head) or set(CALL.findall(head)) == {"SKIP"} or out == "yes" or days and days[-1] < self.issued + dt.timedelta(self.pm):
                self.closed_opinion(b, head, rest, days, skip=bool(TRIP.search(head)) and set(CALL.findall(head)) == {"SKIP"} and out != "yes")
                continue
            under = [x for x in (ad.QUESTION.split(x)[0].strip() for x in ad.paragraphs(b)[1:]) if x]
            under, second = next(((under[:n], under[n:]) for n, x in enumerate(under) if SECOND.match(x)), (under, []))
            self.second_opinion(head, rest, second, days)
            if not 2 <= len(under) <= 5 and (under or self.day >= TAKE_FROM):
                what = f'{self.listed} "{head}": an open Tier 1-2 window with {len(under) or "no"} paragraph{"s" * (len(under) != 1)} under its bullet, not two to five, each indented two spaces after an empty line {where}'
                if out == "ask" or not CALL.search(head) and set(CALL.findall(rest)) == {"SKIP"}:
                    self.hand(what + "; or is the whole window a SKIP, or ruled out?")
                else:
                    self.miss(what)
            for n, x in enumerate(under):
                if LABEL.search(x) or not n and re.search(r"\n[ \t]*\n(?s:.*\n)?[ \t]+[-*+] ", b):
                    self.miss(f'{self.listed} "{head}": a label, a list or bold in its paragraphs ("{norm(x)[:40].strip()}..."); write plain sentences {where}')
                if HOLD_OUT.search(x):
                    self.miss(f'{self.listed} "{head}": what past winters say to hold out for is weighed, not printed (SCAN.md, "Rarity")')
            if under and self.day >= HOME_FROM and days and {"Utah", "Jackson"} & set(regions_in(head)):
                self.home_storm(head, " ".join(under), days)

    def opinion_rows(self, head, days):
        """The `trip` rows logged for those days, oldest first."""
        import lookbacks as lb
        log, spot = self.main / "live" / "lookbacks.csv", [{"Utah": "Alta"}.get(r, r) for r in regions_in(head)]
        return [r for r in (lb.read(log) if log.exists() else []) if (r["row"], r["kind"]) == ("before", "trip") and r["where"] in spot and r["when"][:10] <= self.day
                and days and r["snow_from"] <= f"{days[-1]}" and r["snow_to"] >= f"{days[0]}"]

    def said_no(self, days):
        """Has he said he isn't considering a trip on those days (considering.py)?"""
        import considering as cs
        return cs.answer(cs.table(self.main / "live/considering.csv"), (f"{days[0]}", f"{days[-1]}"))[0] == "no"

    def closed_opinion(self, b, head, rest, days, skip):
        """The same section, for a window that isn't open: under a SKIP it stays through the day to decide; under one ruled out or over it goes. By hand: a near one with none."""
        import app_data as ad
        rows, ahead = self.opinion_rows(head, days), bool(days) and days[0] > self.issued
        under = [x for x in (ad.QUESTION.split(x)[0].strip() for x in ad.paragraphs(b)[1:]) if x]
        said = next((under[n:] for n, x in enumerate(under) if SECOND.match(x)), [])
        if said and skip and (rows[-1]["decide_by"][:10] >= self.day if rows else ahead):
            self.second_opinion(head, rest, said, days)
        elif SECOND.search(b):
            self.miss(f'{self.listed} "{head}": a second opinion under a window that is ruled out or over, or a SKIP past the day to decide; take it out (SCAN.md, "The second opinion")')
        elif skip and ahead and not rows and self.day >= SECOND_FROM and days[0] - self.issued <= dt.timedelta(5) and not self.said_no(days):
            self.hand(f'{self.listed} "{head}": a SKIP with no second opinion logged; is he still considering it? (SCAN.md, "The second opinion")')

    def second_opinion(self, head, rest, said, days):
        """SCAN.md, "The second opinion": under an open trip's own paragraphs, one of its five answers, short and plain, with its `trip` row; and by hand, one that looks due."""
        import lookbacks as lb
        where, rows = '(SCAN.md, "The second opinion")', self.opinion_rows(head, days)
        if said:
            answer, first = SECOND.match(said[0].replace("\u2019", "'")).groups()
            known = {a.lower(): a for a in lb.ANSWERS}
            if answer.lower() not in known:
                self.miss(f'{self.listed} "{head}": its second opinion answers "{answer}", not one of {"; ".join(lb.ANSWERS)} {where}')
            elif not rows or rows[-1]["way"] != known[answer.lower()]:
                self.miss(f'{self.listed} "{head}": its second opinion, "{answer}", is not the last `trip` row for those days in live/lookbacks.csv {where}')
            text = [x for x in (first, *said[1:]) if x]
            if not 2 <= len(text) <= 3 or len(" ".join(text).split()) > SECOND_WORDS:
                self.miss(f'{self.listed} "{head}": its second opinion is {len(text)} paragraphs, {len(" ".join(text).split())} words; two or three, 180 words {where}')
            if any(LABEL.search(x) or CALL.search(x) for x in text):
                self.miss(f'{self.listed} "{head}": a label, bold or a GO, WATCH or SKIP in its second opinion {where}')
            now = f"{self.now:%Y-%m-%d %H:%M}"
            if lb.tests(rows, now, short=isinstance(self, Short)) and rows[-1]["known"] <= now and "so this stands" not in " ".join(text):
                self.hand(f'{self.listed} "{head}": its test could be read from {rows[-1]["known"]} ({rows[-1]["turns_if"]}). In, and on that side: a second look. In, and not: its one sentence. Not in: leave it {where}')
        elif not rows and self.day >= SECOND_FROM and days and days[0] > self.issued and not self.said_no(days):
            when = [d for d in (days_of(x, self.issued) for x in re.findall(r"\b[Dd]ecide\b[^.;]*", rest)) if d]
            if min(d[0] for d in when) - self.issued <= dt.timedelta(3) if when else days[0] - self.issued <= dt.timedelta(5):
                self.hand(f'{self.listed} "{head}": no second opinion, and none logged; is it due, or has he settled the trip? {where}')

    def home_storm(self, head, said, days):
        """SCAN.md, "An open trip, told in paragraphs": a real storm in Colorado on the trip's mornings still ahead is named in them."""
        home = {s: n for s, n in NAMES.items() if sf.SLICE_REGION[s] == "Colorado"}
        if re.search(rf"\b(?:Colorado|{'|'.join(home.values())})\b", said):
            return
        ahead = (max(days[0], self.issued + dt.timedelta(self.pm)), days[-1])
        rows, got = [(sf.num(r["snow_ml"]) or 0, r["site"].strip(), sf.snow_window(r)[:2]) for r in self.standing_rows()], {s: [] for s in home}
        for ml, site, w in sorted(rows, reverse=True):              # a storm split over several rows counts by their sum, each morning once
            if site in home and sf.share_morning(w, ahead) and not any(sf.share_morning(w, x) for _, x in got[site]):
                got[site].append((ml, w))
        for site, x in got.items():
            ml = sum(m for m, _ in x)
            if ml >= HOME_BAR.get(site, 6):
                return self.miss(f'{self.listed} "{head}": its paragraphs never name Colorado, where we have {bs.inch(ml)}" at {home[site]} on the {min(w[0] for _, w in x)}..{max(w[1] for _, w in x)} reports, some of them this trip\'s mornings '
                                 '(SCAN.md, "An open trip, told in paragraphs")')

    def near_windows(self):
        """SCAN.md Write step 3, "A near trip window needs a call". A MISS only when the words plainly say hold or decide by; a bare "heads-up", a doubtful
        phrase or "ruled out" is by hand. A window under way counts until its last ski day is over; a call word outside the bold is radar_calls()'s."""
        for b in blocks(self.radar):
            head = re.search(r"\*\*(.+?)\*\*", b, re.S)
            head, own, (b, said) = norm(head[1]) if head else "", self.verdict(b), self.trip(b)
            if not TRIP.search(head) or CALL.search(own):       # the rest of its paragraphs may name another storm's call
                continue
            b = " ".join([b, *said.get("take", ())])
            sure, maybe = [], ["heads-up"] if re.search(r"\bheads[- ]up\b", b, re.I) else []
            for s in re.split(r"(?<=[.!?])\s+", norm(b)):
                for m in filter(None, (HOLD.search(s), DECIDE.search(s))):
                    (maybe if LET_GO.search(s) or DOUBT.search(re.split(r"[,;:—]", s[:m.start()])[-1] + m[0]) else sure).append(m[0])
                maybe += [m[0] for m in [SOFT.search(s)] if m]
            if not sure and not maybe:
                continue
            label, days = f'{self.listed} "{head.strip(" .")}"', days_of(head, self.issued)
            if not days:
                self.hand(f"{label}: no one date or range I can read, so is its first ski day {NEAR_DAYS} days away or less? Then it needs GO, WATCH or SKIP")
                continue
            away = (days[0] - self.issued).days
            if away > NEAR_DAYS or days[-1] < self.issued + dt.timedelta(self.pm):
                continue
            reg = regions_in(head)
            rows = [f"{c['call']} for {r}" for r in reg for c in [next(filter(None, (self.standing(r, x) for x in days)), None)] if c]
            when = f"first ski day {days[0]}, {away} day(s) away" if away >= 0 else f"under way since {days[0]}"
            need = (f"no GO, WATCH or SKIP after the colon (live/decisions.csv has {', '.join(rows) or 'no row for it either'}). "
                    "State one, with its call row, its live/ log at WATCH or higher and its verify line (SCAN.md Write step 3)")
            if re.search(r"\bruled (?:it |this |that )?out\b", b, re.I):
                self.hand(f'{label}: {when}, {need}; or has he ruled it out?')
            elif sure:
                self.miss(f'{label}: {when}, says "{sure[0]}", and has {need}')
            else:
                self.hand(f'{label}: {when}, {need}, if we ask him to hold a bed or dates, or give a decide-by date (read: "{maybe[-1]}")')

    def left_open(self):
        """SCAN.md Write step 3, "Two states": "Ahead" lists a trip window, and another state's Tier 1-2 GO or WATCH row still holds the same days with no
        bullet there for it. A bullet whose dates can't be read counts as listing its state."""
        heads = [norm(m[1]) for m in (re.search(r"\*\*(.+?)\*\*", b, re.S) for b in blocks(self.radar)) if m]
        listed = [(h, regions_in(h), days_of(h, self.issued)) for h in heads]
        for h, reg, ds in listed:
            ds = [x for x in ds or [] if x >= self.issued + dt.timedelta(self.pm)]
            for r in REGIONS if ds and reg and TRIP.search(h) else ():
                c = next((c for c in (self.standing(r, x) for x in ds) if c and c["tier"] in ("1", "2") and c["call"] != "SKIP"), None)
                if c and not any(r in reg2 and (not d2 or set(d2) & set(ds)) for _, reg2, d2 in listed):
                    self.hand(f'{self.listed} "{h.strip(" .")}": live/decisions.csv still has {c["call"]} for {r} {c["ski_from"]}..{c["ski_to"]}, and no bullet lists it. '
                              "Dropped? Then it needs its own row, SKIP at the same tier (SCAN.md Write step 3)")

    def decisions(self):
        self.radar_calls()
        self.near_windows()
        self.open_trips()
        self.left_open()
        found = []
        for where, r, t in self.loud():
            for b in blocks(self.settled(t)):
                reg = [r] if r else regions_in(b)
                if (len(reg) != 1 or len(set(CALL.findall(b))) != 1) and self.ask_go(where, b, r):       # calls_named could take it for another region's
                    b = re.sub(r"\bGO\b", "(call)", b)
                found.append((b, reg))
        self.calls_named(found)
        for s, r in STATES.items():                          # and wherever else a GO is said
            for p in re.split(r"(?m)^(?=### )", self.fresh(self.states.get(s, ""))):
                if re.match(r"### (?:Ahead|Next ski day)\b", p):
                    p = p.split("\n")[0]
                self.ask_go(s, re.sub(r"(?ms)^- \*\*.+?\*\*", "", p) if p.startswith("### Why") else p, r)
        for h, t in [("Notes", self.notes), *((f'overview, "{h}"', t) for h, t in self.over.items() if h not in OVERVIEW)]:
            self.ask_go(h, t)

    def ask_go(self, where, text, region=None):
        """Each sentence that says GO, "No GO" too, where no region it can mean has one logged ahead: asked about, by hand. Were there any?"""
        said = [norm(s).strip() for s in re.split(r"(?<=[.!?])\s+|\n(?=\s*(?:[-*+#]|\n))", ASK.sub("", text)) if re.search(r"\bGO\b", s)
                and not any(c["call"] == "GO" for r in ([region] if region else regions_in(s) or REGIONS) for c in self.ahead(r))]
        for s in said:
            self.hand(f'{where}: "{s}" says GO, and live/decisions.csv has none ahead')
        return bool(said)

    def after_close(self, site, day):
        """The app draws it from the timing row; the words carry it under Next ski day alone, so only the evening before."""
        name, next_day = NAMES.get(site, site), self.pm and day == self.issued + dt.timedelta(1)
        words = "\n\n".join([self.part(s, "Next ski day") for s in STATES] if next_day else [self.states.get("Colorado", ""), *self.excuses()])
        lines = [" ".join(x.split()) for x in re.split(r"\n\s*\n|\n(?=\s*[-*+] )", words)]
        lines = [x for x in lines if name in x and re.search(AFTER, x, re.I)]
        both = "|".join(NAMES.values())                       # the resort's name, then the words, and no other resort between them but in a list
        if any(re.search(rf"\b{name}\b(?:(?:{both}|and|[\s,&/])*:?\s*|(?:(?!\b(?:{both})\b).)*?)(?i:{AFTER})", x) for x in lines):
            return
        doubt = lines[0] if lines else None if next_day else self.doubtful(name, AFTER)
        if doubt:
            return self.hand(f'{name}: is "{norm(doubt)[:60].strip()}..." its snow after the lifts close, or "timing not read"? Its line names more than this resort')
        if next_day:
            self.miss(f'{name}: "Next ski day" has no line with its snow after the lifts close, or "timing not read"')
        elif not any(d["site"] == site and d["day"] == day for d in days(read_timing(self.main), self.day, self.later)):
            self.miss(f'{name}: no live/timing.csv row for {day}, and Data gaps has no "{name}: timing not read"')

    def said_not_read(self, words):
        """Does an item of Data gaps, cut as in excuses(), say these weren't read, for Colorado or for no one place? One resort's page or one person's post is no answer for all."""
        cut = re.split(r"[,;]|\.\s+(?=[A-Z])", PLACES.sub(lambda m: m[0].replace(",", " and"), self.gaps))
        one = re.compile(rf"\b(?:{'|'.join(NAMES.values())}|Seth|Jim|Evan|Alan|Joel|Sam)\b")
        return any(re.search(words, x) and re.search(NOT_READ, x, re.I) and not one.search(x) for x in cut)

    def morning_reads(self):
        """The morning update is the one that opens OpenSnow's pages and the posts. Neither left a row: skipped, or an honest quiet morning (dry Colorado: SCAN.md,
        "Colorado by resort"; no post newer than the overnight read)? The files can't tell, so by hand, and Data gaps answers it. Rows of only some resorts: colorado_lines()."""
        if self.slot != "mid":
            return
        for x in bfp.problems(self.main, self.day):
            (self.hand if "can't be made up" in x else self.miss)(x)
        if not any(sf.source_of(r) == "opensnow-model" for r in self.all_rows) and not self.said_not_read(r"OpenSnow['’]?s? pages?\b|Colorado pages\b"):
            self.hand('no opensnow-model row today: add them, or write "Colorado: OpenSnow pages not read" and why (dry, or it failed) in Data gaps')
        log = self.main / "live" / "experts.csv"
        rows = csv.DictReader(x for x in log.read_text(encoding="utf-8").split("\n") if x.strip() and not x.startswith("#")) if log.exists() else []
        if not any(r["scan"] == sf.SLOTS["mid"] and re.match(r"\d{4}-\d\d-\d\dT\d\d:\d\dZ$", r["read_utc"] or "") and dt.datetime.strptime(
                r["read_utc"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).astimezone(sf.MT).date() == self.issued for r in rows) and not self.said_not_read(r"\b[Pp]osts?\b"):
            self.hand('no row of this update in live/experts.csv: log the posts it read, or write "no new posts" or "posts not read" in Data gaps')

    def colorado_lines(self):
        """The app lists each resort from its rows: on a day the resort pages showed snow, one with neither our number nor OpenSnow's shows a dash. Asked of the
        update that reads the pages: the morning one, or before MORNING_FROM the day's first."""
        got = [r for r in self.all_rows if sf.source_of(r) == "opensnow-model" and sf.SLICE_REGION.get(r["site"].strip()) == "Colorado"]
        if self.slot != ("mid" if self.day >= MORNING_FROM else "am") or not any((sf.num(r["snow_ml"]) or 0) >= 1 for r in got):
            return
        have = {r["site"].strip() for r in got + self.standing_rows()}
        for site, name in NAMES.items():
            if sf.SLICE_REGION[site] != "Colorado" or site in have:
                continue
            if not any(name in x and re.search(rf"OpenSnow|{PLACE} pages? not read", x) and re.search(NOT_READ, x, re.I) for x in self.excuses()):
                (self.hand if self.doubtful(name, NOT_READ) else self.miss)(f"{name}: no opensnow-model row today and no number of ours, so the app shows a dash; add the row, or write "
                                                   f'"{name}: OpenSnow page not read" in Data gaps')

    def files(self):
        n = len(re.findall(r"\bBlend\b", self.text))
        if n:
            self.miss(f'"Blend" {n} time(s): the words say NBM')
        if not self.late() and not (self.main / "live" / "briefs" / f"{self.day}.inputs.json").exists():
            self.miss("no .inputs.json (issue_record.py)")
        note = self.main / "live" / "briefs" / f"{self.day}.md"
        if bp.written_in(note):
            self.miss(bp.changed(note))
        import save_update as su
        y = self.issued - dt.timedelta(1)
        if not self.later and not any(u["written"] == f"{y}" and u["overview"].get("pm") for u in su.load(self.main, 20)):
            self.miss(f"yesterday's afternoon update ({y}) is not in live/updates/")
        self.saved()

    def is_this(self, u):
        """Is a saved update this one? Up to 3 am is still the evening; an early check's file, later, has its words too and is not it."""
        import app_data as ad
        import save_update as su
        at = ad.when(u["at"]).astimezone(sf.MT) - dt.timedelta(hours=3)
        return u["written"] == self.day and at.date() == self.issued and su.slot(u) == self.slot

    def saved(self):
        """The newest saved update is this one, and holds what the files hold now: an edit after save_update.py would leave the app's list of updates behind."""
        import app_data as ad
        import save_update as su
        fix = "run python3 pipeline/save_update.py" + " --short with its sentence" * isinstance(self, Short)
        new = next(iter(su.load(self.main, 1)), None)
        if not new or not self.is_this(new):
            return self.miss(f"live/updates/ has no file from this update: {fix}")
        if (self.now - dt.timedelta(hours=3)).date() == self.issued:              # later rows and words would make an old update look wrong
            now = su.json.loads(su.json.dumps(su.snapshot(self.main, ad.when(new["at"]), None)))
            old = [k for k in ("overview", "states", "issued", "calls", "timing", "decisions") if now[k] != new[k]]
            if old:
                self.miss(f"the saved update is older than the files ({', '.join(old)} changed since): {fix} again")


class Short(Updates):
    """A short update (SCAN-SHORT.md): it dates no section but its own, and may leave everything as it was."""

    def __init__(self, main, issued, now=None):
        import app_data as ad
        import save_update as su
        now, saved = (now or dt.datetime.now(sf.MT)).astimezone(sf.MT), su.load(pathlib.Path(main), 2)
        self.new = next((u for u in saved[:1] if u.get("short") and f"{ad.when(u['at']).astimezone(sf.MT):%Y-%m-%d}" == issued), None)
        old = next(iter(saved[bool(self.new):]), None)
        self.since = su.slot(old) if old and old["written"] == issued else ""
        super().__init__(main, issued, su.slot(self.new) if self.new else sf.short_slot(now.time(), issued), now)

    def mine(self, r):
        return sf.run_of(r) == sf.SHORT and self.since < sf.slot(r) <= self.slot

    def stamped(self):
        """The last main update's."""
        day, slot = max(((d, sf.label_slot(x)) for d, x in re.findall(rf"(?m)^## .*\((\d{{4}}-\d\d-\d\d){sf.LABEL}\)\s*$", self.file("states.md"))), default=("", "am"))
        return f"({day}{', ' + sf.SLOTS[slot] if slot != 'am' else ''})"

    def is_this(self, u):
        return bool(self.new) and u["at"] == self.new["at"]

    def look(self):
        """Its one sentence: on the page, and short enough for the phone."""
        import app_data as ad
        got = ad.look(self.main, self.issued)
        if not got or f'{dt.datetime.strptime(got["at"], "%I:%M %p"):%H:%M}' != (self.new or {}).get("short"):
            self.miss('live/overview.md has no "## Latest look" of this update: run python3 pipeline/save_update.py --short with its sentence')
        elif len(got["text"]) > LOOK_MAX:
            self.miss(f"its sentence is {len(got['text'])} characters; at most {LOOK_MAX}, for the phone")

    def too_late(self):
        """From 9 pm on: no number and no call for tomorrow (score_forecasts.py, "Short updates")."""
        for r in [r for r in self.all_rows if self.mine(r) and sf.late_row(r)]:
            self.miss(f"live/forecasts.csv, {r['site']} {r['snow_from']}..{r['snow_to']}: logged after 9 pm for tomorrow's report; take it out before you push")
        for c in [c for c in self.logged_today if c["kind"] == "call" and self.mine(c)]:
            if sf.slot(c)[-5:] >= f"{sf.NIGHT:%H:%M}" and c["ski_from"] <= f"{self.issued + dt.timedelta(1)}":
                self.miss(f"live/decisions.csv, {c['region']} {c['call']} {c['ski_from']}: a call for tomorrow after 9 pm; it is never graded. Start it the day after, or take it out")

    def run(self):
        steps = [self.look, self.saved, self.too_late, self.method, self.times]
        if self.new and not self.new.get("quiet"):
            steps += [self.opening, self.amounts, self.decisions, self.single_morning, self.timing, self.reasons, self.windows, self.open_calls, self.go_lines, self.weekdays, self.ours, self.tracks, self.story_days, self.who_said]
        elif self.slot >= "pm+16":                    # Colorado's rating for tomorrow is out: a GO that still says it isn't
            steps.append(self.go_lines)
        for f in steps:
            try:
                f()
            except Exception as e:  # noqa: BLE001  a check that breaks is not a pass
                self.hand(f"the {f.__name__} check failed: {e!r}")
        return self.out


def main(argv=None, now=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--issued", required=True, metavar="YYYY-MM-DD")
    later = ap.add_mutually_exclusive_group()
    later.add_argument("--morning", action="store_true")
    later.add_argument("--afternoon", action="store_true")
    later.add_argument("--short", action="store_true")
    ap.add_argument("--main", default=str(HERE.parent))
    a = ap.parse_args(argv)
    no_brief, slot = False, "pm" if a.afternoon else "mid" if a.morning else "am"
    try:
        no_brief = a.issued >= NO_BRIEF_FROM
        out = Short(a.main, a.issued, now).run() if a.short else (Updates if no_brief else Check)(a.main, a.issued, slot, now).run()
    except Exception as e:  # noqa: BLE001
        out = [f"MISS: can't read the files: {e!r}"]
    look = "short update" if a.short else sf.SLOTS[slot] + " update, no brief" if no_brief else "afternoon update" if a.afternoon else "morning brief"
    if out and no_brief:
        out.append(f"(checked as the {look})")
    print("\n".join(out) if out else f"{a.issued} {look}: all checks passed")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
