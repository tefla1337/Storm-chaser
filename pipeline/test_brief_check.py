"""Tests for brief_check.py: python3 pipeline/test_brief_check.py (no network; exits 1 on a failure).
One complete day passes; each test breaks one thing and expects exactly that line. The real Dec 21 files come last."""
import contextlib
import datetime as dt
import io
import pathlib
import re
import sys
import tempfile
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lookbacks as lb  # noqa: E402
import brief_check as bc  # noqa: E402

DAY = HERE / "fixtures" / "day"     # live/ as saved on Dec 23 2026 (test_preflight.py)
LINK = "https://github.com/tefla1337/Storm-chaser/blob/main/live/briefs/2026-12-28.md"
PIC = '<picture><source srcset="2026-12-28{0}.dark.svg"><img src="2026-12-28{0}.light.svg" alt="x"></picture>'
BRIEF = f"""# Daily brief — Mon 12/28
{LINK}

**GO for Tuesday at Winter Park.**

## Our snow forecast
{PIC.format("")}

## The big picture
A front.

## What fell (resort-reported)
On the avalanche center's 5 am sheet the summit had extreme wind.

## Colorado
- **Winter Park: 5–15", most likely 9", likely 7–12".** Odds (est., Tue + Wed combined): 6"+ 80%, 12"+ 25%, 18"+ 5%. Tuesday
  is the pick.
- Winter Park, Tuesday morning's report alone: 4–12", most likely 7", likely 5–9". Odds (est.): 6"+ 65%, 12"+ 10%, 18"+ 5%.
  Winter Park: about 4.5" of it after the lifts close.
- Avalanche (CAIC, Vail and Summit): considerable, wind slab.
- Road check (CDOT, I-70 and US-40): at this evening's look.

**Days:** best Tue; avoid Thu (gusts 55 mph); Fri to Mon cloudy.

## Utah (Alta/Snowbird)
- **Tue + Wed reports: 0–3", most likely 1", band and odds n/a.**

**Days:** best Wed (sun); Sat cloudy.

## Jackson (JHMR · Targhee)
Quiet.

**Days:** best Wed (sun); Sat cloudy.

## On the radar
- **Tue 12/29 · Colorado (Tier 3): GO.** See Colorado.
- **Jan 2–3 · Jackson, Tier 2: WATCH (low).** See Jackson.
- **Wed 12/30 · Utah:** quiet.

---
Afternoon look: light · Short-range check: Winter Park · Data gaps: none · Read today: all.
Moved the call: nothing new.
Inputs as issued: 17:28Z
"""
UPDATE = f"""
## Afternoon update
{LINK}

**Still a GO; Winter Park up an inch.**

{PIC.format("-pm")}

- **Colorado:** Tuesday stays a GO.
  - Winter Park: 5–16", most likely 10", likely 7–13". Odds (est.): 6"+ 85%, 12"+ 30%, 18"+ 5%.
  - Winter Park: 7" on Tuesday's report, about 4.5" of it after the lifts close.
  - Roads (CDOT, 5:20 pm): open, snow-packed.
- **Jackson:** still a WATCH.
- **Utah:** no change.
"""
FHEAD = "issued,site,start,end,snow_ml,source,note,snow_lo,snow_hi,snow_from,snow_to,method,writer\n"
M = bc.current_method()
ROWS = """2026-12-28,CABTP,2026-12-29,2026-12-30,9,system,,5,15,2026-12-29,2026-12-30,m/scan
2026-12-28,CABTP,2026-12-29,2026-12-29,7,system-day,,4,12,2026-12-29,2026-12-29,m/scan
2026-12-28,CLN,2026-12-29,2026-12-30,1,system,,0,3,2026-12-29,2026-12-30,m/scan
2026-12-28,CABTP,2026-12-29,2026-12-30,8,nws,grid-steps x,,,2026-12-29,2026-12-30,m/scan
2026-12-28,CLN,2026-12-29,2026-12-30,1,nws,grid-steps x,,,2026-12-29,2026-12-30,m/scan
""".replace(",m/", f",{M},m/")
PMROW = f"2026-12-28,CABTP,2026-12-29,2026-12-30,10,system,,5,16,2026-12-29,2026-12-30,{M},m/afternoon\n"
DHEAD = "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n"
CALLS = f"""call,2026-12-28,10:30,Colorado,CABTP,,2026-12-29,2026-12-29,2026-12-29,GO,medium,3,{M},m/scan,,,,
call,2026-12-27,10:30,Jackson,JHRV,,2027-01-02,2027-01-03,,WATCH,low,2,{M},m/scan,,,,
"""
RAN = f"{bc.tw.RAN}2026-12-28 10:12 MT: logged 0 rows.\n"


def owed_file(made="2026-12-28T17:10", storms=(), unsure=(), unread=()):
    """live/owed.json as owed.py writes it; made in UTC (17:10 = 10:10 am MT)."""
    day = lambda n: dt.date.fromisoformat(f"2026-12-{n}")  # noqa: E731
    both = lambda xs, **k: [{"site": s, "source": src, "first": day(a), "last": day(b), "total": t, "days": {day(a): t[0] / 2, day(b): t[0] / 2}, **k} for s, src, a, b, t in xs]  # noqa: E731
    return bc.ow.dump({"made": dt.datetime.fromisoformat(made + "+00:00"), "from": day(29), "to": dt.date(2027, 1, 4),
                       "storms": both(storms), "unsure": both(unsure, why="run is 13 h old"), "spells": [],
                       "unread": [{"site": s, "source": src, "why": "run is 13 h old", "mornings": [day(n)]} for s, src, n in unread]})


THEAD = "issued,site,ski_day,to_report,before_chair,lift_hours,after_close,basis,method,writer\n"
FILES = {
    "live/owed.json": owed_file(storms=[("CABTP", "NBM", 29, 30, (9.0, 9.0))]),
    "live/timing.csv": f"# c\n{THEAD}2026-12-28,CABTP,2026-12-29,4.5,5,2,1,RRFS 12z,{M},m/scan\n",
    "live/briefs/2026-12-28.md": BRIEF, "live/briefs/2026-12-27.md": "x\n\n## Afternoon update\nok\n",
    "live/forecasts.csv": f"# c\n{RAN}" + FHEAD + ROWS, "live/decisions.csv": "# c\n" + DHEAD + CALLS,
    "live/radar.md": "2026-12-28 | UT | WY | CO | GO\n", "live/briefs/2026-12-28.inputs.json": "{}",
    "live/colorado-2026-12-29.md": "---\nregion: colorado\nverified: no   # yes after\n---\n",
    "live/jackson-2027-01-02.md": "---\nregion: jackson\nverified: no\n---\n",
    "live/utah-2026-12-12.md": "---\nregion: utah\nverified: yes\n---\n", "live/_template.md": "verified: no\n",
    "TODO.md": "- [ ] **Thu Dec 31:** verify `live/colorado-2026-12-29.md` (Tue, Wed)\n"
               "- [ ] **Mon Jan 4 2027:** verify `live/jackson-2027-01-02` (Sun)\n"}
FILES.update({f"live/briefs/2026-12-28{s}.{t}.svg": "" for s in ("", "-pm") for t in ("light", "dark")})
B, F, D = "live/briefs/2026-12-28.md", "live/forecasts.csv", "live/decisions.csv"


def mt(day, clock):
    return dt.datetime.fromisoformat(f"{day}T{clock}").replace(tzinfo=bc.sf.MT)


NOW = mt("2026-12-28", "18:00")   # never the real clock: these rows are "today" on the real Dec 28


def run(files=FILES, *edits, pm=False, day="2026-12-28", now=NOW):
    """The lines brief_check prints on FILES after edits [(file, old, new)]; new None deletes the file."""
    files = dict(files)
    for name, old, new in edits:
        assert old is None or old in files[name], (name, old)
        if new is None:
            del files[name]
        else:
            files[name] = files[name].replace(old, new)
    with tempfile.TemporaryDirectory() as t:
        for name, text in files.items():
            p = pathlib.Path(t) / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), mock.patch.object(bc, "NO_BRIEF_FROM", "2026-12-29"):       # these days still have a brief
            code = bc.main(["--issued", day, "--main", t] + (["--afternoon"] if pm else []), now=now)
        out = buf.getvalue().strip().split("\n")
        assert code == (0 if out[0].endswith("all checks passed") else 1), out
        return [] if code == 0 else out


def one(says, *edits, **k):
    out = run(k.pop("files", FILES), *edits, **k)
    assert len(out) == 1 and says in out[0], out


O = "live/owed.json"
PM = {**FILES, B: BRIEF + UPDATE, F: FILES[F].replace("10:12", "17:24") + PMROW, O: owed_file("2026-12-29T00:25")}


def test_complete_day_passes():
    assert run() == []
    assert run(PM, pm=True) == []
    assert run(PM) == []                                    # the morning check ignores the afternoon's row


def test_layout():
    one('no "## The big picture" section', (B, "## The big picture", "The picture"))
    one('Utah: no "Days:" line', (B, "**Days:** best Wed (sun); Sat cloudy.\n\n## Jackson", "Fine.\n\n## Jackson"))
    one('no "Moved the call"', (B, "Moved the call:", "Moved:"))
    one("no GitHub link", (B, LINK, "link"))
    one("picture line", (B, PIC.format(""), "none"))
    one("picture line", ("live/briefs/2026-12-28.dark.svg", None, None))
    out = run(FILES, pm=True)
    assert any('no "## Afternoon update"' in x for x in out)


def test_amounts():
    one("Winter Park Tue + Wed combined: not in the text", (B, '12"+ 25%', '12"+ 30%'))
    one("Winter Park Tue (single morning): not in the text", (B, "likely 5–9", "likely 5–10"))
    one("Alta Tue + Wed combined: not in the text", (B, "band and odds n/a", "likely 1–2"))
    one('BY HAND: "2–6", most likely 4"" matches no row', (B, "Quiet.", 'Quiet: 2–6", most likely 4".'))
    # the right numbers beside another resort's name are not a pass
    one("BY HAND: Winter Park Tue + Wed", (B, "- **Winter Park: 5", "- **Copper: 5"))
    # two resorts with the same numbers need two lines
    twin = ROWS.split("\n")[0].replace("CABTP", "CO070") + "\n" + ROWS.split("\n")[3].replace("CABTP", "CO070") + "\n"
    one("BY HAND: Copper Tue + Wed", (F, "2026-12-28,CLN,2026-12-29,2026-12-30,1,system", twin + "2026-12-28,CLN,2026-12-29,2026-12-30,1,system"))
    one("Winter Park Tue + Wed combined: not in the text", (B, "likely 7–13", "likely 7–14"), files=PM, pm=True)


def test_decisions():
    one("radar says WATCH for Colorado", (B, "(Tier 3): GO.**", "(Tier 3): WATCH.**"))
    one("holds only some", (B, "Jan 2–3 ·", "Jan 2–4 ·"))
    one("no live/decisions.csv row", (B, "Jan 2–3 ·", "Jan 5–6 ·"))
    one("BY HAND: radar", (B, "· Utah:** quiet.", "· Utah:** a SKIP."))
    one("BY HAND: radar", (B, "Jan 2–3 · Jackson", "Next weekend · Jackson"))
    out = run(FILES, (D, "10:30,Colorado,CABTP,,2026-12-29,2026-12-29,2026-12-29,GO", "17:40,Colorado,CABTP,,2026-12-29,2026-12-29,2026-12-29,GO"),
              (D, f"medium,3,{M},m/scan", f"medium,3,{M},m/afternoon"))
    assert out == ["MISS: radar says GO for Colorado 2026-12-29..2026-12-29, no live/decisions.csv row says so"], out
    one("update says SKIP for Jackson", (B, "still a WATCH", "now a SKIP"), files=PM, pm=True)
    one("BY HAND", (B, "**Still a GO;", "**Still a GO, Jackson a SKIP;"), files=PM, pm=True)


def test_single_morning():
    row = ROWS.split("\n")[1] + "\n"
    out = run(FILES, (F, row, ""))
    assert out[0].startswith("CHECK BY HAND") and "no system-day row for the 2026-12-29 report" in out[1] and len(out) == 2, out
    one("Copper: no system-day row", (D, "CABTP,,", "CABTP,CO070,"))
    assert run(FILES, (D, "2026-12-29,GO,medium,3", "2026-12-29,GO,medium,2")) == []         # Tier 3 only
    big = [(F, "7,system-day,,4,12", "11,system-day,,8,16"),
           (B, '4–12", most likely 7", likely 5–9". Odds (est.): 6"+ 65%, 12"+ 10%, 18"+ 5%.', bc.bs.inch(8) + '–16", most likely 11", '
            + bc.bs.brief_text(8, 11, 16))]
    one("is more than the total", *big)
    alone = (F, "2026-12-28,CABTP,2026-12-29,2026-12-30,9,system,,5,15,2026-12-29,2026-12-30", "2026-12-28,CABTP,2026-12-29,2026-12-29,9,system,,5,15,2026-12-29,2026-12-29")
    out = run(FILES, alone)
    assert any("repeats the one-morning system row" in x for x in out), out
    assert not any("system-day" in x for x in run(FILES, alone, (F, row, ""))), "one morning already: no second row wanted"
    assert any("1 to 3 days" in x for x in run(FILES, (F, "2026-12-29,2026-12-29,7,system-day,,4,12,2026-12-29,2026-12-29",
                                                     "2027-01-02,2027-01-02,7,system-day,,4,12,2027-01-02,2027-01-02")))


def test_snow_after_the_lifts_close():
    line, tail = "  Winter Park: about 4.5\" of it after the lifts close.\n", "of it after the lifts close.\n- Aval"
    says = "MISS: Winter Park: no line with its snow after the lifts close for the 2026-12-29 report"
    one(says, (B, line, ""))
    one(says, (B, "  Winter Park: about", "- Copper: about"))                 # another resort's line
    one(says, (B, tail, "of it by first chair.\n- Aval"))
    one(says, (B, tail, "of it after the lifts closed.\n- Aval"))                # the reported half isn't the forecast
    one(says, (B, "- Winter Park: 7\" on Tuesday's report, about 4.5\" of it after the lifts close.\n", ""), files=PM, pm=True)
    for ok in ('4.5" after the lifts close', "about 4.5\" of it after lifts close", "about 4.5\" of it after\n  the lifts close",
               "all of it after the lifts close", "all or nearly all of it after the lifts close", "after the lifts close: timing not read",
               "most of it falls After the lifts close"):
        assert run(FILES, (B, 'about 4.5" of it after the lifts close', ok)) == [], ok
    # in the opening too, the part is not a call of ours to check against the day's rows
    o = "Winter Park: about 7\" on Tuesday's report, 4.5\" after {}lifts close."
    for the in ("the ", ""):
        assert opening("**" + o.format(the) + "**", [("CABTP", "7,4,12")]) == []
    # a WATCH needs it too; a Tier 2 call and a day beyond 60 h do not
    assert says in " ".join(run(FILES, (D, "2026-12-29,GO", "2026-12-29,WATCH"), (B, line, "")))
    assert says not in " ".join(run(FILES, (D, "medium,3", "medium,2"), (B, line, "")))
    for day, asked in (("2026-12-30", True), ("2026-12-31", False)):
        own = next(x for x in FILES[F].splitlines() if ",system-day," in x).replace("2026-12-29", day)
        got = " ".join(run({**FILES, F: FILES[F] + own + "\n"}, (D, "2026-12-29,2026-12-29,2026-12-29,GO", f"2026-12-29,{day},{day},GO"), (B, line, "")))
        assert ("after the lifts close" in got) is asked, got


def test_refused_timing_row():
    t, good = "live/timing.csv", FILES["live/timing.csv"]
    bad = f"2026-12-28,CABTP,2026-12-29,6,5,2,1,RRFS 18z,{M},m/afternoon\n"          # more by 5 am than by 9 am
    assert run({**PM, t: good}, pm=True) == []
    one("the CABTP row for 2026-12-29 is refused", files={**PM, t: good + bad}, pm=True)
    assert run({**PM, t: good + bad}) == []                                          # the evening's row, not the morning's
    assert run({**PM, t: good + bad + bad.replace(",6,5,", ",5,6,")}, pm=True) == []   # put right by a new row
    assert run(FILES, (t, None, None)) == []


def test_nws():
    row = ROWS.split("\n")[4] + "\n"
    one("MISS: Alta 2026-12-29..2026-12-30: no grid `nws` row", (F, row, ""))
    one("MISS: Alta", (F, "1,nws,grid-steps x", "1,nws,summed text"))
    one("BY HAND: Alta", (F, row, ""), (B, "Data gaps: none", "Data gaps: NWS grid stale at Alta"))
    assert run(FILES, (F, row, ""), (B, "Data gaps: none", "Data gaps: no nws row, CLN 2026-12-29..2026-12-30: grid is STALE")) == []


def test_three_way_left_its_line():
    """Any update of the day: three_way.py ran, or there is a MISS. The quiet day's line is test_three_way.py's."""
    want = "MISS: live/forecasts.csv has no line from three_way.py for this update"
    one(want, (F, RAN, ""))
    one(want, (F, "28 10:12", "27 10:12"))                                              # yesterday's
    one(want, (F, "17:24", "10:12"), files=PM, pm=True)                                 # the morning's, in the afternoon
    one(want, (F, "17:24", "13:14"), files=PM, pm=True)
    assert run(PM, (F, "17:24", "13:15"), pm=True) == []
    none = (F, "logged 0 rows.", f"{bc.tw.NO_DATA}, the season archive could not be fetched.")
    one("BY HAND: three_way.py ran, but no run data was read, the season", none)        # it ran and read nothing: never a pass
    one("BY HAND: three_way.py ran, but no run data was read, the season", none, files=PM, pm=True)
    one(want, none, (F, "28 10:12", "27 10:12"))
    assert run(PM, (F, "17:24", "10:12"), pm=True, now=mt("2026-12-28", "21:10")) == []  # started after 9 pm: it runs without --write
    assert run({**FILES, B: BRIEF + UPDATE}, (F, "10:12", "17:24")) == []               # the evening's took the morning's place
    keep, bc.THREE_FROM = bc.THREE_FROM, "2026-12-29"
    try:
        assert run(FILES, (F, RAN, "")) == []                                           # an update from before the step
    finally:
        bc.THREE_FROM = keep


def test_rest_of_a_falling_storm():
    row = lambda issued, a, n: f"{issued},JHRV,2026-12-{a - 1},2026-12-29,{n},system,,1,9,2026-12-{a},2026-12-30,{M},m/scan\n"  # noqa: E731
    fell = {**FILES, F: FILES[F] + row("2026-12-26", 28, 9)}
    want = "Jackson: its storm is falling and no row of today's says what is left, report mornings 2026-12-29 to 2026-12-30"
    told = lambda files, **k: [x for x in run(files, **k) if "is falling" in x]  # noqa: E731
    with mock.patch.object(bc, "REST_FROM", "2026-12-28"), mock.patch.object(bc, "MORNING_FROM", "2026-12-29"):
        assert len(told(fell)) == 1 and want in told(fell)[0]
        assert told({**fell, F: fell[F] + row("2026-12-28", 29, 4)}) == [], "today's row for the mornings left"
        assert len(told(fell, pm=True)) == 1 and told(fell, pm=True, now=mt("2026-12-28", "21:10")) == [], "started after 9 pm: it writes no rows"
        assert told({**FILES, F: FILES[F] + row("2026-12-26", 29, 9)}) == [], "a storm not begun"
    with mock.patch.object(bc, "REST_FROM", "2026-12-29"):
        assert told(fell) == [], "an update from before the step"


def test_what_is_left_of_a_storm_is_asked_of_the_updates_with_reports():
    """The overnight one logs other storms and leaves a falling one on yesterday afternoon's row; the morning one owes the new row."""
    row = lambda issued, a, ml, run, b=30: f"2026-12-{issued},JHRV,2026-12-{a - 1},2026-12-{b - 1},{ml},system,,1,20,2026-12-{a},2026-12-{b},{M},m/{run}\n"  # noqa: E731
    was = row(25, 27, 14, "am@04:50") + row(27, 28, 6, "mid@09:50") + row(27, 28, 8, "pm@17:20")
    want = "Jackson: its storm is falling and no row of today's says what is left, report mornings 2026-12-29 to 2026-12-30"
    with mock.patch.object(bc, "REST_FROM", "2026-12-28"):
        assert nobrief({**Q, F: Q[F] + was}) == []
        lone(want, files={**QMID, F: QMID[F] + was}, mid=True)
        assert nobrief({**QMID, F: QMID[F] + was + row(28, 29, 5, "mid@10:44")}, mid=True) == []
        lone(want, files={**QPM, F: QPM[F] + was}, pm=True)
        with mock.patch.object(bc, "MORNING_FROM", "2026-12-29"):
            lone(want, files={**Q, F: Q[F] + was})                                      # a day whose first update reads the reports
        # from the grading start: a morning that storm gained yesterday, on its own row, waits for the morning update too; another storm doesn't
        grew = row(25, 27, 14, "am@04:50", 29) + row(27, 28, 8, "pm@17:20") + row(27, 30, 3, "pm@17:20")
        dropped = lambda q, *rows, **k: [x for x in nobrief({**q, F: q[F] + "".join(rows)}, **k) if "is still ahead and no row of today covers it" in x]  # noqa: E731
        with mock.patch.object(bc.sf, "STANDING_START", dt.date(2026, 12, 25)):
            assert dropped(Q, grew) == [] and len(dropped(QMID, grew, mid=True)) == 1
            assert len(dropped(Q, grew, row(27, 30, 3, "pm@17:20").replace("JHRV", "STORM"))) == 1
            assert dropped(QMID, grew, row(28, 29, 5, "mid@10:44"), mid=True) == []
            # it grew today: the added morning's row goes above the longer one (SCAN.md, "The rest of a falling storm")
            own, longer = row(28, 30, 3, "mid@10:44"), row(28, 29, 8, "mid@10:44")
            says = lambda *rows: nobrief({**QMID, F: QMID[F] + row(25, 27, 14, "am@04:50", 29) + "".join(rows)}, mid=True)  # noqa: E731
            assert says(own, longer) == [] and len(says(longer, own)) == 1


def test_owed_number():
    due = dict(storms=[("SMASS", "NWS", 30, 31, (3.4, 3.4)), ("CABTP", "NBM", 29, 30, (9.0, 9.0))])
    want = 'MISS: Snowmass: owed a number, no row of ours holds NWS 3.4" Wed 12/30 to Thu 12/31'
    one(want, files={**FILES, O: owed_file(**due)})
    one(want, files={**PM, O: owed_file("2026-12-29T00:25", **due)}, pm=True)
    late = ROWS.split("\n")[2].replace("CLN,2026-12-29", "SMASS,2026-12-30").replace("2026-12-29,2026-12-30,m", "2026-12-30,2026-12-31,m").replace("2026-12-29", "2026-12-30")
    assert not [x for x in run({**PM, F: PM[F] + late.replace("/scan", "/afternoon") + "\n", O: owed_file("2026-12-29T00:25", **due)}, pm=True) if "owed" in x]
    one(want, files={**FILES, F: FILES[F] + late.replace("/scan", "/afternoon") + "\n", O: owed_file(**due)})     # the morning's check leaves out an evening row
    one("CHECK BY HAND: 3\"+ can't be ruled out: Copper, can't tell: American Wed 12/30 to Thu 12/31 (run is 13 h old)",
        files={**FILES, O: owed_file(unsure=[("CO070", "American", 30, 31, (3.4, 3.4)), ("CABTP", "NBM", 29, 30, (3.4, 3.4))])})      # Winter Park's row holds it
    assert run({**FILES, O: owed_file(unread=[("CO070", "American", 31)])}) == []       # a gap that can't hide 3"
    # a morning update that ran late made its file after 1:15 pm: checked, until the evening's update is in the brief
    one(want, files={**FILES, O: owed_file("2026-12-28T23:05", **due)})
    assert run({**FILES, B: BRIEF + UPDATE, O: owed_file("2026-12-28T23:05", **due)}) == []
    assert run({**PM, O: owed_file("2026-12-28T20:15")}, pm=True) == []                 # 1:15 pm is the afternoon's, 1:14 isn't
    one("MISS: live/owed.json is not from this update", files={**PM, O: owed_file("2026-12-28T20:14")}, pm=True)
    not_run = "MISS: live/owed.json is not from this update"
    one(not_run, (O, None, None))
    one(not_run, files={**FILES, O: owed_file("2026-12-27T17:10")})
    one(not_run, files={**PM, O: FILES[O]}, pm=True)                                  # the morning's file in the afternoon
    assert run({**PM, O: FILES[O]}, pm=True, now=mt("2026-12-28", "21:10")) == []     # started after 9 pm: it writes no rows
    one("the owed check failed", files={**FILES, O: "{"})


def test_a_window_never_shrinks():
    cln = ROWS.split("\n")[2]
    was = lambda a, b, issued="2026-12-27": FILES[F] + cln.replace("2026-12-28,", issued + ",", 1).replace("2026-12-29,2026-12-30,m", f"{a},{b},m") + "\n"  # noqa: E731
    old = lambda *a: [x for x in run({**FILES, F: "# c\n" + FHEAD + was(*a)[len(FILES[F]):] + ROWS}) if "wider row" in x or "older number" in x]  # noqa: E731
    assert old("2026-12-29", "2026-12-31") == ["MISS: Alta 2026-12-29..2026-12-30: an earlier window of ours held more mornings, still ahead; "
                                               "log it for 2026-12-29..2026-12-31, or the older number is graded"]
    assert old("2026-12-30", "2026-12-31")                                              # it moved: a morning in common
    assert old("2026-12-29", "2026-12-29") == [] == old("2026-12-31", "2026-12-31")     # it grew; another storm
    assert old("2026-12-28", "2026-12-31") == []                                        # already falling


def test_from_the_standing_start_a_left_morning_needs_its_own_row():
    """The storm was Dec 29 to 30 and is now Dec 30 to 31. Winter Park and the rest of the day are as in FILES."""
    cln = ROWS.split("\n")[2]
    row = lambda a, b, ml="1", issued="2026-12-28": cln.replace("2026-12-28,", issued + ",", 1).replace("30,1,", f"30,{ml},").replace("2026-12-29,2026-12-30,m", f"{a},{b},m") + "\n"  # noqa: E731
    was, now, zero = row("2026-12-29", "2026-12-30", "4", "2026-12-27"), row("2026-12-30", "2026-12-31"), row("2026-12-29", "2026-12-29", "0")

    def says(*rows, start=dt.date(2026, 12, 28)):
        keep, bc.sf.STANDING_START = bc.sf.STANDING_START, start
        try:
            return [x for x in run({**FILES, F: "# c\n" + FHEAD + ROWS.replace(cln + "\n", "") + "".join(rows)}) if "an earlier window of ours" in x]
        finally:
            bc.sf.STANDING_START = keep
    assert says(was, now, zero) == [] == says(was, zero, now)
    out = says(was, now)                                                                # neither kept nor given a row
    assert len(out) == 1 and "Alta 2026-12-30..2026-12-31: an earlier window of ours also held 2026-12-29, still ahead" in out[0], out
    assert says(zero.replace("2026-12-28,", "2026-12-26,", 1), was, now) == out         # a 0" row older than the window doesn't count
    assert says(was, now, zero.replace("CLN", "SMASS")) == out                          # nor does another resort's
    assert says(was, row("2026-12-29", "2026-12-31")) == []                             # kept
    assert len(says(was, now, row("2026-12-29", "2026-12-30", "0"))) == 1               # the whole old window at 0" would hide the new number
    for start in (None, dt.date(2026, 12, 29)):                                         # before the start a 0" row doesn't settle it
        out = says(was, now, zero, start=start)
        assert out and all("held more mornings" in x for x in out), out


def test_a_storm_dropped_whole_is_named():
    """Steamboat's Jan 1 to 2 storm, last logged at 4". The brief's day and the update with no brief ask the same."""
    start = dt.date(2026, 12, 28)
    row = lambda issued, ml, run="am@10:14", site="STORM", a="2027-01-01", b="2027-01-02": f"{issued},{site},{a},{b},{ml},system,,{ml / 2},{ml * 2},{a},{b},{M},m/{run}\n"  # noqa: E731
    had = '### Ahead\n- **Fri 1/1 – Sat 1/2 · Steamboat (Tier 3).** Colder.\n'

    def says(files, *rows, pm=False, start=start, am='', now='', at="17:40", kept=()):
        """am, now: what the morning and the afternoon words have under Colorado's "Ahead" for it. kept: updates saved since."""
        import save_update as su
        words = lambda t, x: t.replace("### Ahead\n", x or "### Ahead\n", 1)  # noqa: E731
        keep, bc.sf.STANDING_START = bc.sf.STANDING_START, start
        load = su.load
        u = dict.fromkeys(su.PARTS, {}) | {"written": "2026-12-28", "at": "2026-12-28T17:18Z", "states": {"colorado": {"ahead": (am or "").replace("### Ahead\n", "")}}}
        su.load = lambda main, n, bad=None: [*({**u, **x} for x in kept), *([u] if am is not None else [])]
        try:
            ran = nobrief if S in files else run
            out = ran({**files, F: files[F] + "".join(rows), **({S: words(files[S], now)} if S in files else {})}, pm=pm, now=mt("2026-12-28", at if pm else "10:40"))
            return [x for x in out if "Steamboat" in x and "is graded" in x]
        finally:
            bc.sf.STANDING_START, su.load = keep, load

    old, today, noon = row("2026-12-27", 4, "scan"), row("2026-12-28", 4), row("2026-12-28", 4, "pm@17:31")
    for files, pm in ((FILES, False), (Q, False), (PM, True), (QPM, True)):       # from the day before, with nothing today: never logged by the day's first update
        out = says(files, old, pm=pm)
        assert out == ['MISS: Steamboat 2027-01-01..2027-01-02: our 4" of 2026-12-27 is still ahead and no row of today covers it: log what you expect now, '
                       '0" if the storm is gone, or the old 4" is graded'], (pm, out)
        assert says(files, old, today, pm=pm) == []                                     # logged again
        assert says(files, old, row("2026-12-28", 0), pm=pm) == []                      # dropped with its 0" row
        assert says(files, row("2026-12-27", 0, "scan"), pm=pm) == []                   # dropped the day before: 0" stands
        assert says(files, old, today.replace("STORM", "SMASS"), pm=pm) == out          # another resort's row
        assert says(files, old, today.replace("2027-01-0", "2027-01-1"), pm=pm) == out  # moved clear of its old mornings
        assert says(files, row("2026-12-27", 4, "scan", a="2026-12-28", b="2026-12-30"), pm=pm) == []     # already falling: its number is fixed
        for off in (None, dt.date(2026, 12, 29)):
            assert says(files, old, pm=pm, start=off) == [], "silent before the start"
    assert says(Q, old, noon) == says(Q, old) != []                                     # the morning check doesn't count the evening's row
    assert says(QPM, old, pm=True, at="21:10") == []                                    # started after 9 pm: it writes no rows
    # the afternoon, after a morning row: only what moved is logged, so silence is normal
    for files in (PM, QPM):
        assert says(files, today, pm=True) == []                                        # the morning's words never listed it
    for same in (had, had.replace("Fri 1/1 – Sat 1/2", "Sat 1/2"), had.replace("Steamboat", "Colorado")):
        assert says(QPM, today, pm=True, am=had, now=same) == [], same
    gone = says(QPM, today, pm=True, am=had)
    assert len(gone) == 1 and gone[0].startswith('CHECK BY HAND: Steamboat 2027-01-01..2027-01-02: it was under "Ahead" earlier today'), gone
    assert says(QPM, today, pm=True, am=had, at="16:55", kept=[{"at": "2026-12-28T23:50Z", "overview": {"pm": True}, "states": {"colorado": {"ahead": ""}}}]) == gone     # this update, saved 4:50 pm, isn't the morning's
    assert says(QPM, today, pm=True, am=had, now=had.replace("Fri 1/1 – Sat 1/2", "Tue 1/5")) == gone     # another storm's dates
    assert says(QPM, today, pm=True, am=had, now=had.replace("Steamboat", "Copper")) == gone               # another resort's bullet
    assert says(QPM, today, row("2026-12-28", 0, "pm@17:31"), pm=True, am=had) == [] == says(QPM, today, noon, pm=True, am=had)
    near = had.replace("Fri 1/1 – Sat 1/2", "Tue 12/29")
    tomorrow = row("2026-12-28", 4, a="2026-12-29", b="2026-12-29")
    assert len(says(QPM, tomorrow, pm=True, am=near)) == 1
    assert says(QPM, tomorrow, pm=True, am=near, now="- Steamboat: 4\" on Tuesday's report, timing not read.\n### Ahead\n") == []       # it is under "Next ski day"
    lost = says(QPM, today, pm=True, am=None)
    assert len(lost) == 1 and "CHECK BY HAND" in lost[0] and "no saved words of an earlier update today" in lost[0], lost


def test_open_calls():
    one("no verify line for live/colorado-2026-12-29.md", ("TODO.md", "colorado-2026-12-29", "colorado-2026-12-22"))
    one("was due for verification 2026-12-26", ("TODO.md", "Thu Dec 31", "Sat Dec 26"))
    one("BY HAND: TODO.md", ("TODO.md", "Thu Dec 31", "After the storm"))
    one("GO for Colorado has no open live/ file", ("live/colorado-2026-12-29.md", None, None))


def test_go_lines():
    # the avalanche center's snow sheet (BRIEF has it, with "extreme" beside it) is not an avalanche line
    one("GO in Colorado: no avalanche line", (B, "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", ""))
    one("BY HAND: GO in Colorado: is its avalanche line from CAIC", (B, "(CAIC, Vail", "(Vail"))
    one("MISS: GO in Colorado: no road line", (B, "- Road check (CDOT, I-70 and US-40): at this evening's look.\n", ""))
    one("no road line", (B, "  - Roads (CDOT, 5:20 pm): open, snow-packed.\n", ""), files=PM, pm=True)
    quiet = [(D, "2026-12-29,GO", "2026-12-29,WATCH"), (B, "3): GO.", "3): WATCH."),
             (B, "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", "")]
    assert run(FILES, *quiet) == []
    # the evening of the day itself: skied, so nothing to ask; the same GO running on to tomorrow still counts
    over = [(D, "CABTP,,2026-12-29,2026-12-29,2026-12-29", "CABTP,,2026-12-28,2026-12-28,2026-12-28"), (B, "**Still a GO; ", "**"),
            (B, "Tuesday stays a GO.", "nothing new."), (B, "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", ""),
            (B, "  - Roads (CDOT, 5:20 pm): open, snow-packed.\n", "")]
    asked = lambda out: [x for x in out if "avalanche" in x or "road" in x]
    assert asked(run(PM, *over, pm=True)) == []
    assert len(asked(run(PM, *over, (D, "2026-12-28,2026-12-28,2026-12-28", "2026-12-28,2026-12-29,2026-12-28"), pm=True))) == 2
    assert asked(run(FILES, *over[:1], over[3]))                                 # the morning still asks for today's


def test_road_line_is_the_regions_own():
    co, jh = "- Road check (CDOT, I-70 and US-40): at this evening's look.\n", "Quiet.\n"
    avy = "Avalanche (BTAC, Tetons at Jackson Hole): moderate (2 of 5), top problem wind slab.\n"
    two = [(D, ",,2027-01-02,2027-01-03,,WATCH", ",,2027-01-02,2027-01-03,2027-01-02,GO"), (B, "Tier 2: WATCH (low)", "Tier 2: GO (low)")]
    asked = lambda *edits, only=(): [x for x in run(FILES, *(only or two), *edits) if "road line" in x]  # noqa: E731
    # one state's line doesn't stand in for the other's, whichever has it
    miss = "MISS: GO in {}: no road line".format
    assert asked() == [miss("Jackson")]
    assert asked((B, co, ""), (B, jh, "Roads (WYDOT, 10:20 am): Teton Pass open.\n")) == [miss("Colorado")]
    assert asked((B, co, "")) == [miss("Colorado"), miss("Jackson")]
    # right wordings, each in its own section
    for ok in ("Roads: open, checked 10:20 am.", "**Roads (WYDOT, 10:20 am):** Teton Pass open.", "- Road check at this evening's look.", "Route status unavailable (wyoroad.info).",
               "**Avalanche and roads:**\n" + avy + "Roads (10:20 am, wyoroad.info): I-80 closed Laramie to Rawlins;\nTeton Pass open.",
               "**Roads, 10:20 am:**\n- Teton Pass: open\n- I-80 in Wyoming: open", "Roads: I-80 open from Evanston to Rock Springs."):
        assert asked((B, jh, ok + "\n")) == [], ok
    # one line for both, wherever it stands
    for ok in ("- Roads (CDOT and WYDOT, 10:20 am): I-70 open, Teton Pass open.\n", "- Roads, 10:20 am: I-70 open. Teton Pass closed until 6 pm.\n",
               "- Roads, 10:20 am:\n  - I-70: open\n  - Teton Pass: open\n"):
        assert asked((B, co, ""), (B, "A front.", "A front.\n\n" + ok)) == [] == asked((B, co, ok)), ok
    assert asked((B, co, ""), (B, "A front.", "A front.\n\nRoads to Winter Park and Jackson: open.")) == []
    # under its call on the radar
    assert asked((B, "Tier 2: GO (low).**", "Tier 2: GO (low).** Road check at this evening's look.")) == []
    # not clear whose, or roads in passing: for a person, never a MISS
    hand = "BY HAND: GO in Jackson: no road line that is clearly its own"
    for maybe in ("Roads (CDOT, 10:20 am): open.", "Tonight's roads look bad.", "The roads look bad\ntonight: snow until 9."):
        out = asked((B, jh, maybe + "\n"))
        assert len(out) == 1 and hand in out[0], (maybe, out)
    out = asked((B, "A front.", "A front.\n\nRoads: open at 10:20 am."))
    assert len(out) == 1 and hand in out[0], out
    # the brief's own heading over an avalanche line is not a road line
    assert asked((B, jh, "**Avalanche and roads:**\n" + avy)) == [miss("Jackson")]
    # a forecast or a lift line with a road's place in it is no road line: MISS, as before there was a check per region. From "NBM" on, after lines in the Dec 13-20 briefs
    one_go = [(D, "WATCH,low", "WATCH,low")]
    for x in ("Berthoud: gusts 60 mph, upper chairs likely closed early Tue.", "Snow reaches Vail Pass Monday night; lifts open at 9.", "Teton Pass: open, read 10:20 am.",
              "NBM has 55–58 mph gusts at Berthoud and the Eisenhower Tunnel.",
              "NWS Boulder flags strong frontogenesis and a low chance of squalls on I-70. The bowls open late.",
              "**The Utah ensemble barely moved (00z):** Berthoud ~9\" (10 / 8), Eisenhower ~7.5\", Vail Pass ~6\" (both). Alta is 81% open."):
        assert asked((B, co, f"- {x}\n"), only=one_go) == [miss("Colorado")], x
        assert asked((B, co, f"- {x}\n")) == [miss("Colorado"), miss("Jackson")], x
        one(miss("Colorado"), (B, "  - Roads (CDOT, 5:20 pm): open, snow-packed.\n", f"  - {x}\n"), files=PM, pm=True)
    # and the evening's real one (Dec 21) is
    real = "  - **Roads (Tier 3, the evening before): route status unavailable.** The CDOT page could not be read from this run, so check COtrip before you leave.\n"
    assert run(PM, (B, "  - Roads (CDOT, 5:20 pm): open, snow-packed.\n", real), pm=True) == []
    # Cottonwood Pass is Colorado's; the canyons are Utah's
    whose = lambda x: bc.Check.road_lines(None, x, False)[0]  # noqa: E731
    assert whose("## Colorado\nRoads (CDOT): I-70 open; Cottonwood Pass closed.") == {"Colorado"}
    assert whose("Roads: Big Cottonwood closed.") == whose("Roads: Little Cottonwood Canyon open.") == {"Utah"}
    # one GO: a line that names nobody is that one's, another state's is not
    only = [(D, "WATCH,low", "WATCH,low")]
    assert asked((B, co, ""), (B, "A front.", "A front.\n\nRoads: open at 10:20 am."), only=only) == []
    assert asked((B, co, ""), (B, jh, "Roads (WYDOT): Teton Pass open.\n"), only=only) == [miss("Colorado")]
    # the evening's update, by bullet
    pm = lambda *edits: [x for x in run(PM, *two, (B, "still a WATCH", "still a GO"), *edits, pm=True) if "road line" in x]  # noqa: E731
    assert pm() == [miss("Jackson")]
    for name in ("Jackson", "Wyoming"):
        assert pm((B, "- **Jackson:** still a GO.", f"- **{name}:** **Ahead:**\n  - Still a GO.\n\n  **Avalanche and roads:**\n  - Roads, 5:20 pm: open.")) == [], name


def test_avalanche_line_at_a_close_watch():
    """A Tier 2 WATCH 0 to 3 days out is at COMMIT however that is read; a SKIP is the open question, so nothing is asked."""
    near = (D, "JHRV,,2027-01-02,2027-01-03,,WATCH", "JHRV,,2026-12-31,2027-01-03,,WATCH")
    one("MISS: WATCH 3 days out or less in Jackson: no avalanche line", near)     # Colorado's line is there; it doesn't stand in
    line = (B, "Quiet.\n", "Avalanche (BTAC, Tetons at Jackson Hole): moderate (2 of 5), top problem wind slab.\n")
    assert run(FILES, near, line) == [] and run(PM, near, pm=True) == []         # no road line asked, and only the morning's step
    one("MISS: WATCH 3 days out or less in Jackson: no avalanche line", near, (D, "2026-12-29,GO", "2026-12-29,WATCH"), (B, "3): GO.", "3): WATCH."),
        (B, "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", ""))
    assert run(FILES, (D, "JHRV,,2027-01-02,", "JHRV,,2027-01-01,")) == []       # 4 days out: WATCH, not COMMIT
    for was, now in ((",,WATCH,low,2,", ",,SKIP,medium,2,"), (",,WATCH,low,2,", ",,WATCH,low,3,")):
        assert not any("avalanche" in x for x in run(FILES, near, (D, was, now))), now


def test_avalanche_line_is_the_regions_own():
    near = (D, "JHRV,,2027-01-02,2027-01-03,,WATCH", "JHRV,,2026-12-31,2027-01-03,,WATCH")
    co, jh = "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", "Avalanche (BTAC, Tetons): {}\n"
    asked = lambda *edits: [x for x in run(FILES, near, *edits) if "avalanche" in x]
    gone = (B, co, co.replace("considerable, wind slab", "unavailable (map only)"))
    out = asked(gone)                                                            # Colorado's says unavailable, Jackson has none: two different lines
    assert len(out) == 2 and "BY HAND: GO in Colorado: its avalanche line says unavailable" in out[0] and "MISS: WATCH 3 days out or less in Jackson: no" in out[1], out
    assert ["Colorado" in x for x in asked(gone, (B, "Quiet.\n", jh.format("moderate, wind slab.")))] == [True]
    out = asked((B, "Quiet.\n", jh.format("unavailable (no rating).")))
    assert len(out) == 1 and "Jackson: its avalanche line says unavailable" in out[0], out
    out = asked((B, "Quiet.\n", "Avalanche danger: moderate, wind slab.\n"))     # in Jackson's section, no center named: only a person can tell
    assert len(out) == 1 and "BY HAND: WATCH 3 days out or less in Jackson: is its avalanche line from Bridger-Teton" in out[0], out
    assert "MISS" in asked((B, "(CAIC, Vail and Summit): cons", "danger: cons"), (B, "GO.** See Colorado.", "GO.**"))[1]   # that, in Colorado's: no help to Jackson
    for both, left in (("Avalanche: CAIC unavailable; BTAC moderate.", "Colorado: its avalanche line says unavailable"),
                       ("Avalanche: CAIC moderate; BTAC unavailable.", "Jackson: its avalanche line says unavailable"),
                       ("Avalanche: CAIC (Colorado Avalanche Information Center) unavailable; BTAC moderate.", "Colorado: its avalanche line says unavailable")):
        out = asked((B, co, f"- {both}\n"))
        assert len(out) == 1 and "BY HAND" in out[0] and left in out[0], out
    # a rating before its center, or shared by two: whose is whose is for a person, at both
    for both in ("Avalanche: unavailable (CAIC), moderate (BTAC).", "Avalanche: moderate (BTAC), unavailable (CAIC).", "Avalanche: CAIC, unavailable (UAC), moderate (BTAC).",
                 "Avalanche: CAIC and BTAC moderate."):
        out = asked((B, co, f"- {both}\n"))
        assert len(out) == 2 and all("BY HAND" in x and "is its avalanche line from" in x for x in out), (both, out)


def test_colorado_line_per_resort():
    pages = lambda inches: {**FILES, F: FILES[F] + "".join(
        f"2026-12-28,{s},2026-12-29,2027-01-02,{inches},opensnow-model,,,,2026-12-29,2027-01-02,{M},m/scan\n" for s in ("STORM", "SMASS"))}
    assert [x.split(":")[1] for x in run(pages(4))] == [" Steamboat", " A-Basin", " Copper", " Snowmass"]
    assert run(pages(0.5)) == [] and not any("line of its own" in x for x in run({**pages(4), B: PM[B]}, pm=True))
    said = lambda *lines: [x.split(":")[1][1:] for x in run(pages(4), (B, "- Avalanche (CAIC", "\n".join(lines) + "\n- Avalanche (CAIC"))]
    assert said('- **Steamboat summit:** 2–4"', "- A-Basin, Copper: –", "- Snowmass — nothing") == []
    assert said('| Steamboat | 3" |', '- Arapahoe Basin: about 1"', "Copper and Snowmass: a dusting.") == []
    # the Dec 22 way: named only in a line about reports or bases, or with no amount
    assert said('**Today:** Snowmass and Copper reported 7".', '**Season:** A-Basin 22" base.', "- Steamboat: see Friday.") == ["Steamboat", "A-Basin", "Copper", "Snowmass"]
    every = ["Steamboat", "A-Basin", "Copper", "Snowmass"]
    for ok in ("{}: 0", "{}: 1-2 inches", "{}: 1–2 in.", "{}: quiet", "{} stay quiet until Friday.", "Tue 12/22 {}: 3\"", "**Sat 12/26 – Sun 12/27:** {}, 2–4\"", "Dec 22: {}: –",
               "{}: 7\" fell overnight; 2–4\" more today.", "{}: – (7\" fell today)", "{}: 2–4\" Saturday on top of the 7\" that fell today.",
               "{}: 3\" on top of the 7\" that fell today.", "{}: 7\" fell today and 3\" Friday night.", "{} reported 7\", and 2–4\" is due.", "{}: 2–4\" on a 22\" base",
               "{}: 0.", "{}: 0", "| {} | 7\" reported | 2–4\" |", "{}: about an inch Friday night.", "{}: a couple of inches", "{}: dry until Friday night.", "{}: 1–3\" at the base"):
        assert said(ok.format("Steamboat, A-Basin, Copper and Snowmass")) == [], ok
    for no in ("{} reported 7\" this morning.", "{}: 7\" this morning.", "{}: 5\" since the lifts closed", "Tue 12/22 {}: 7\" fell.", "{}: nothing fell.", "{} — 7\" reported",
               "{}: 0 °F", "{}: 0–10 °F", "{}: 0.5 miles", "{}: 3 in the morning",
               "{}: 22\" base", "{}: 22\" on the ground", "{}: base 22\", 57% open", "{}: a settled base of 22\"", "{}: 7\" fell on a 22\" base", "{}: an inch fell", "{}: dry snow", "{}: 0 to 10 °F"):
        assert said(no.format("Steamboat, A-Basin, Copper and Snowmass")) == every, no
    # an amount beside a report, with nothing to say it is still to come: neither a pass nor a miss
    for maybe in ("{}: 2\" (0\" since close)", "{} reported 4\" up top and 4\" lower down", "{}: 7\" (reported)", "{}: 26\" base, 2\" new"):
        out = [x for x in run(pages(4), (B, "- Avalanche (CAIC", "- " + maybe.format("Steamboat, A-Basin, Copper and Snowmass") + "\n- Avalanche (CAIC"))]
        assert len(out) == 4 and all("BY HAND" in x and "is it the forecast?" in x for x in out), (maybe, out)


def test_did_you_ski_is_not_a_call():
    ask = "Did you ski Sun 12/27 (GO,\n  Winter Park)? Where, and worth it 1–5? Any other ski days since the last ask?"
    quiet = [(D, "2026-12-29,GO", "2026-12-29,WATCH"), (B, "(CAIC, Vail and Summit): considerable, wind slab", "is quiet"),
             (B, "- Road check (CDOT, I-70 and US-40): at this evening's look.\n", "")]
    radar = "- **Tue 12/29 · Colorado (Tier 3): GO.** See Colorado."
    for line in (f"- {ask}", f"- **{ask}**"):
        assert run(FILES, *quiet, (B, radar, radar.replace("GO", "WATCH") + "\n" + line)) == [], line
        assert run(PM, (B, "- **Utah:** no change.", "- **Utah:** no change.\n" + line), pm=True) == [], line
    # a real GO in the same bullet still counts
    out = run(FILES, *quiet, (B, radar, f"{radar} {ask}"))
    assert len(out) == 3 and "radar says GO" in out[0] and "no avalanche" in out[1] and "no road" in out[2], out


def test_files():
    one('"Blend" 1 time(s)', (B, "A front.", "A front in the Blend."))
    one("live/radar.md", ("live/radar.md", "2026-12-28", "2026-12-27"))
    one("inputs.json", ("live/briefs/2026-12-28.inputs.json", None, None))
    keep, bc.PRACTICE_END = bc.PRACTICE_END, bc.dt.date(2026, 12, 27)
    one("has no afternoon update", ("live/briefs/2026-12-27.md", "## Afternoon", "## Late"))
    bc.PRACTICE_END = bc.dt.date(2026, 12, 26)
    assert run(FILES, ("live/briefs/2026-12-27.md", "## Afternoon", "## Late")) == []                # after the last brief's day, not asked
    bc.PRACTICE_END = keep
    out = run(FILES, day="2026-12-24")                                                              # the last day that had to have a brief
    assert out[0].startswith("MISS: can't read"), out


def test_broken_input_is_never_a_pass():
    out = run(FILES, (F, "2026-12-28,CLN,", "2026-12-28,ALTA,"))
    assert any("check failed" in x for x in out), out


# The dry run of Dec 21's brief (PR 120): its opening, on its rows.
DRY = ("**GO (Tier 3) for Tuesday 12/29 in Colorado. For depth at first chair it's Snowmass: about 7\" on Tuesday morning's 5 am "
       "report, out of ~11\" for the storm. On I-70 it's Winter Park, and it's an afternoon day: only about 3\" on Tuesday's "
       "report out of ~9\", with the rest falling while the lifts run and into the evening. Christmas at Jackson stays a low "
       "WATCH, trimmed to ~11\" (5–22\") at Rendezvous Bowl, and I lean harder toward saving the trip. We decide tomorrow.**")
DRY_PM = ("**Tuesday is still a GO, but I now lean Winter Park over Snowmass. Winter Park's snow moved earlier: about 4\" on "
          "Tuesday's 5 am report (this morning I had ~3\"), out of ~9\" for the storm. Snowmass still has about 7\" on that report, "
          "out of ~11\" (down 1\"). A 3\" edge at first chair isn't worth 3½ hours each way on tonight's roads.**")
AM = [("SMASS", "7,4,11"), ("SMASS", "11,6,17"), ("CABTP", "3,1,6"), ("CABTP", "9,5,15"), ("JHRV", "11,5,22")]


def opening(text, rows=AM, afternoon=()):
    """What the opening check alone prints for this opening on these (site, "ml,lo,hi") rows."""
    c = bc.Check.__new__(bc.Check)
    c.text, c.out = "# Brief\nlink\n\n" + text + "\n\n## Next\n**99\"**", []
    c.all_rows = [{"site": s, "source": "system", **dict(zip(("snow_ml", "snow_lo", "snow_hi"), v.split(",")))}
                  for s, v in [*rows, *afternoon]]
    c.opening()
    return c.out


def test_opening_takes_the_likely_band():
    rows = [("CLN", "15,4,32")]
    say = '**Alta: 4–32", most likely 15", likely {}". Odds (est.): 12"+ 60%.**'
    assert opening(say.format("7–22"), rows) == []
    assert opening(say.format("7–25"), rows) == ['MISS: the opening says 7–25" for Alta, no row logged today has it']
    assert len(opening('**Alta: 7–22" by Tuesday.**', rows)) == 1      # the band alone, not called likely


def test_opening():
    assert opening(DRY) == [] and opening(DRY_PM, afternoon=[("CABTP", "4,2,7")]) == []
    assert opening(DRY.replace('about 7"', 'about 9"')) == ['MISS: the opening says 9" for Snowmass, no row logged today has it']
    assert opening(DRY.replace('~11" for', '~14" for')) == ['MISS: the opening says 14" for Snowmass, no row logged today has it']
    assert opening(DRY.replace("5–22", "5–24")) == ['MISS: the opening says 5–24" for Jackson, no row logged today has it']
    assert opening(DRY_PM)[0].startswith('MISS: the opening says 4" for Winter Park')              # no afternoon row behind it
    # it can't tell: someone else's number, a range's end, no resort beside it, a resort with no row. One line for all.
    for text in ('**The NWS grid has 14" at Snowmass.**', '**Snowmass 17" on the high side.**', '**About 14" is coming.**',
                 '**Copper about 14".**'):
        out = opening(text)
        assert len(out) == 1 and out[0].startswith("CHECK BY HAND: the opening's"), (text, out)
    assert opening('**Snowmass is the same: about 14".**')[0].startswith("MISS")                    # "same" is not Sam
    assert opening('**Snowmass is up 2", 6"+ is likely, and 7" at Snowmass is a 4" edge.**') == []  # changes and thresholds
    for text in ('Snowmass 7", about 5.5" of it after the lifts close.', 'Snowmass 7", ~5.5" of it falls after the lifts close.'):
        assert opening(f"**{text}**") == [], text                                                  # after_close() checks that part
    one('MISS: the opening says 20" for Winter Park', (B, "Tuesday at Winter Park.", 'Tuesday at Winter Park (~20").'))


def test_opening_skips_what_is_not_a_snow_call():
    for text in ('still short of your 1.5" water line', '0.8" of water', 'water: 0.8"', '1–2"/hour', '2" an hour', 'up from 10"',
                 'trimmed to 11" from 12"', '~13" → ~11"'):
        assert opening(f"**Snowmass, {text}.**") == [], (text, opening(f"**Snowmass, {text}.**"))


def test_opening_unclear_is_by_hand():
    rows = AM + [("CLN", "15,9,24"), ("STORM", "5,3,8")]
    for text in ('Steamboat (~5") or Highlands (~2").', 'Alta is ~15", Snowbird ~14".', 'Alta held at ~15" (American ~27", ~11").',     # Dec 15, 16
                 'Alta held at ~15" (the European family ~11").', 'The 12z runs held Alta at 14–15".', 'The short-range look has 8" at Alta.', 'Alta: the latest run has 8".',
                 'HRRR shows 7" at Alta.', 'Winter Park 3", and 2–4" falls while the lifts run.', 'Alta is well under your 10" line.',
                 'Alta stays under 20".', 'Alta (~15") beats Monarch at 4".', 'Snowmass ~11", with 3" at Highlands.',
                 'Alta (~15"), then 11" expected at Snowmass.', 'Winter Park and Snowmass get ~9" and ~11".',
                 'Winter Park and Snowmass get 5–15" and 6–17".', 'Snowmass has 14" so far.', 'Snowmass, from 5–24".'):
        out = opening(f"**{text}**", rows)
        assert len(out) == 1 and out[0].startswith("CHECK BY HAND: the opening's"), (text, out)


def test_opening_still_misses_a_wrong_number():
    for text, said in (("Winter Park (~9\"): it only has ~2\" by the 5 am report and keeps snowing through the day, so ski Mary Jane's trees "
                        "from late morning.", '2" for Winter Park'),                               # Dec 21 morning, as sent
                       ('Snowmass on Tuesday, Dec 29: I have about 14".', '14" for Snowmass'),
                       ('Winter Park (~20") or Snowmass (~11").', '20" for Winter Park'),
                       ('Snowmass has about 14" and Winter Park ~9".', '14" for Snowmass'),
                       ('Snowmass has 14" next to 9" at Winter Park.', '14" for Snowmass'),
                       ('Winter Park gets ~20", some of it while the lifts run.', '20" for Winter Park'),
                       ('Snowmass went from 10" to 14".', '14" for Snowmass'),
                       ("Jackson's weekend went up (most likely ~11\" → ~14\" at Rendezvous Bowl, Sat–Wed reports).", '14" for Rendezvous Bowl')):
        out = opening(f"**{text}**")
        assert out == [f"MISS: the opening says {said}, no row logged today has it"], (text, out)


def test_opening_snow_amount_beside_its_water_still_misses():
    rows = AM + [("CLN", "16,10,30")]
    for text, said in (('Alta ~20" (water ~1.4"), still short of your 1.5" water line.', '20"'), ('Alta grew to ~20" (water near 1.4").', '20"'),
                       ('Alta gets 12–33" (water 0.9–1.8").', '12–33"'), ('Alta gets ~20" water-rich snow.', '20"'),
                       ('Alta gets ~20", water about 1.4".', '20"'), ('Alta gets ~20" water ~1.4".', '20"')):
        out = opening(f"**{text}**", rows)
        assert out == [f"MISS: the opening says {said} for Alta, no row logged today has it"], (text, out)
    for text in ('Alta ~16" (water ~1.4"), still short of your 1.5" water line.', 'Alta gets ~16" (~0.8" of water).'):
        assert opening(f"**{text}**", rows) == [], (text, opening(f"**{text}**", rows))


def test_opening_a_raised_number_still_misses():
    for text, n in (('Christmas at Jackson ticked back up to ~12".', 12), ('Jackson went up to ~13".', 13),      # Dec 21 afternoon's wording
                    ('Jackson nudged up to about 13".', 13), ('Jackson is back up to ~14".', 14)):
        out = opening(f"**{text}**", [("JHRV", "9,5,17")])
        assert out == [f'MISS: the opening says {n}" for Jackson, no row logged today has it'], (text, out)
        assert opening(f"**{text}**", [("JHRV", f"{n},5,20")]) == [], text
    out = opening('**Jackson gets up to 17".**', [("JHRV", "9,5,17")])                      # the top of our own range
    assert len(out) == 1 and out[0].startswith("CHECK BY HAND"), out


def test_days_4_to_7():
    one("BY HAND: Utah", (B, "**Days:** best Wed (sun); Sat cloudy.\n\n## Jackson", "**Days:** best Wed (sun).\n\n## Jackson"))
    one("no day from Fri to Mon", (B, "; Fri to Mon cloudy", ""))
    one('Colorado: no "Days:" line', (B, "best Tue; avoid Thu (gusts 55 mph); Fri to Mon cloudy.", ""))
    for said in ("\n- **Friday to Monday:** gray.", " then Jan 2 is best.", " the weekend looks gray.", " days 4–7 gray."):
        assert run(FILES, (B, "; Fri to Mon cloudy.", "." + said)) == [], said


def test_report_alone():
    one('does not say "report alone"', (B, "Tuesday morning's report alone:", "Tuesday:"))


def test_avalanche_unavailable():
    one("BY HAND: GO in Colorado: its avalanche line says unavailable", (B, "considerable, wind slab", "unavailable"))
    assert run({**PM, B: PM[B].replace("considerable, wind slab", "unavailable").replace(
        "  - Roads (CDOT", "  - Avalanche (CAIC): moderate, wind slab.\n  - Roads (CDOT")}, pm=True) == []   # read by the afternoon


def test_method():
    out = run(FILES, (F, f"2026-12-29,{M},m/scan", "2026-12-29,m1,m/scan"))
    assert out == [f"MISS: 1 of today's row(s) have method m1; SCAN.md's current version is {M}"], out
    one("method blank", (D, f"medium,3,{M},", "medium,3,,"))
    assert run(FILES, (D, f"low,2,{M},", "low,2,m1,")) == []                    # yesterday's call keeps its own
    morning = {**PM, F: FILES[F].replace(f",{M},", ",m1,") + PMROW}
    assert not any("method" in x for x in run(morning, pm=True))                # the afternoon answers for its own rows


def test_times():
    one("Colorado GO: time 10:30 is later than now (10:29 MT)", now=mt("2026-12-28", "10:29:59"))
    assert run(now=mt("2026-12-28", "10:30")) == []                             # its own minute is not later
    one("time 10:30 is later than now (10:29 MT)", files=PM, pm=True, now=mt("2026-12-28", "10:29"))
    one("is later than now (10:29 MT)", now=dt.datetime(2026, 12, 28, 17, 29, tzinfo=dt.timezone.utc))   # read in MT
    for now in (mt("2026-12-29", "00:05"), mt("2026-12-27", "09:00")):          # another day: never judged by this clock
        assert run(now=now) == [], now
    for bad in ("", "~10:45", "25:10", "10:30 am"):
        for now in (NOW, mt("2026-12-30", "08:00")):
            one(f"Colorado GO: time {bad!r} is not HH:MM", (D, "2026-12-28,10:30", f"2026-12-28,{bad}"), now=now)
    did = f"did,2026-12-28,{{}},Colorado,,,2026-12-27,2026-12-27,,,,,{M},m/scan,not,,,\n"
    one("Colorado did: time 19:00 is later", files={**FILES, D: FILES[D] + did.format("19:00")})
    assert run({**FILES, D: FILES[D] + did.format("17:59")}) == []


def test_real_dec_19_to_23_colorado_lines_and_evening_go():
    for day in ("2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23"):
        for pm in ([], ["--afternoon"]) if day < "2026-12-23" else ([],):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                bc.main(["--issued", day, "--main", str(DAY)] + pm, now=mt("2026-12-23", "08:00"))
            out = buf.getvalue()
            missing = [n for n in ("Steamboat", "Winter Park", "A-Basin", "Copper", "Snowmass") if f"MISS: {n}: no line of its own" in out]
            assert missing == (["A-Basin", "Copper", "Snowmass"] if day >= "2026-12-22" and not pm else []), out
            if day == "2026-12-22":
                assert ("GO in Colorado" in out) != bool(pm), out                # skied that day: the evening asks for neither line


def test_real_dec_22():
    """The Jackson SKIP logged at 10:55 in a brief committed at 10:23 MT."""
    for clock, found in (("10:23", True), ("10:55", False)):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            bc.main(["--issued", "2026-12-22", "--main", str(DAY)], now=mt("2026-12-22", clock))
        out = buf.getvalue()
        assert ("MISS: live/decisions.csv, Jackson SKIP: time 10:55 is later than now (10:23 MT)" in out) == found, out
        assert "check failed" not in out and "can't read" not in out, out


def test_real_dec_21():
    for pm in ([], ["--afternoon"]):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            assert bc.main(["--issued", "2026-12-21", "--main", str(DAY)] + pm, now=mt("2026-12-22", "10:23")) == 1
        out = buf.getvalue()
        assert ('the opening says 2" for Winter Park' in out) != bool(pm), out   # a real amount with no row behind it
        assert "owed" not in out, out                                         # the step began Dec 24
        assert "MISS: GO in Colorado: no avalanche line" in out and "check failed" not in out, out
        assert ("Winter Park: no system-day row" in out) == bool(pm), out     # the morning logged no GO row at all
        assert ("radar says GO for Colorado" in out) != bool(pm), out


# ------------------------------------------------------------------ an update with no brief (brief_check.py, "WITHOUT A BRIEF")
S, V, G = "live/states.md", "live/overview.md", "live/updates/"
TALK = "\n\n  I'd keep it penciled in. Cold.\n\n  Warm at home."
WORDS = f"""# State detail
## Colorado (2026-12-28)
### Next ski day (Tue 12/29)
Worth it on Tuesday, at Winter Park.
- Winter Park: 7" on Tuesday's report, about 4.5" of it after the lifts close.
### Ahead
- **Tue 12/29 · Winter Park (Tier 3): GO.** ~7" on Tuesday's report; the bar is 6", and NBM has 8".
### Avalanche and roads
- Avalanche (CAIC, Vail and Summit): considerable, wind slab.
- Roads: I-70 and US-40 open, 10:20 am (COtrip).
### Why
- **I'm at 9" for Winter Park over the two reports.** NBM has 8" and Joel 6–10".
### Skiing
Soft.
### Days
Tuesday is best; Friday to Monday are cloudy.
### Sources
- Winter Park: NBM 8".

## Utah (2026-12-28)
### Why
- **Alta only gets 1".** Dry.
### Skiing
Firm.
### Days
Wednesday is sunny, Saturday cloudy.
### Sources
NBM.

## Wyoming (2026-12-28)
### Ahead
- **Jan 2–3 · Jackson (Tier 2): WATCH.** Well under the 18–20" a trip needs so far.{TALK}
### Why
- **Still open.**
### Skiing
Firm.
### Days
Wednesday is sunny, Saturday cloudy.
### Sources
NBM.

## Notes (2026-12-28)
Short-range check: Winter Park
Data gaps: none
**Moved the call:** nothing new.
Inputs as issued: 17:28Z
"""
TOLD = "# Overview\n" + "".join(f"## {h} (2026-12-28)\nWords.\n\n" for h in bc.OVERVIEW)
later = lambda t: t.replace("(2026-12-28)", "(2026-12-28, afternoon)")  # noqa: E731
Q = {**{k: v for k, v in FILES.items() if "radar" not in k and ".svg" not in k and k != B}, S: WORDS.replace("### Next ski day (Tue 12/29)\nWorth it on Tuesday, at Winter Park.\n- Winter Park: 7\" on Tuesday's report, about 4.5\" of it after the lifts close.\n", ""),
     V: TOLD, "live/reported.csv": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n"}
Q[F] = Q[F].replace("m/scan", "m/am@10:14")
Q[D] = Q[D].replace("m/scan", "m/am@10:14")
QPM = {**Q, S: later(WORDS).replace("I'm at 9", "I'm at 10"), V: later(TOLD), F: Q[F].replace("10:12 MT", "17:24 MT") + PMROW.replace("m/afternoon", "m/pm@17:31"), O: owed_file("2026-12-29T00:25"),
       "live/timing.csv": FILES["live/timing.csv"] + f"2026-12-28,CABTP,2026-12-29,4.5,5,2,1,RRFS 18z,{M},m/pm@17:31\n"}

# the morning update of a day whose overnight one ran at 4:50 am: one number moved, no "Next ski day"
EARLY = {F: Q[F].replace("m/am@10:14", "m/am@04:50"), D: Q[D].replace("m/am@10:14", "m/am@04:50").replace(",10:30,", ",04:50,")}
PAGE = "2026-12-28,CABTP,2026-12-29,2027-01-02,0,opensnow-model,,,,2026-12-29,2027-01-02,,\n"        # what it read: a resort page, a post
POSTS = "# a comment, with a comma\nissued_utc,read_utc,scan,source,quote\n,2026-12-28T17:20Z,morning,opensnow,\n"
QMID = {**Q, "live/experts.csv": POSTS, **{x: Q[x].replace("(2026-12-28)", "(2026-12-28, morning)").replace("I'm at 9", "I'm at 10") for x in (S, V)}, D: EARLY[D],
        F: EARLY[F].replace("10:12 MT", "10:31 MT") + PMROW.replace("m/afternoon", "m/mid@10:44") + PAGE}


@mock.patch.object(bc.sys.modules["rules_check"], "NO_BRIEF_FROM", "2026-12-28")       # the Dec 27 brief in FILES is the last one
def nobrief(files=Q, *edits, pm=False, mid=False, saved=True, late=(), start="2026-12-28", now=None, day="2026-12-28", at=None, first=True, extra=()):
    """run() with the switch on: save_update.py runs after `edits`, unless saved is False; `late` are edits made after it. at: it ran the next day at this time.
    extra: {name: content} of more saved updates. mid: the morning update; first: the day's first update saved its words before a later one's."""
    import save_update as su
    clock, was = "17:40" if pm else "10:50" if mid else "10:40", bc.NO_BRIEF_FROM
    def edit(t, them):  # noqa: E306
        for name, old, new in them:
            p = pathlib.Path(t) / name
            text = p.read_text(encoding="utf-8")
            assert old is None or old in text, (name, old)
            p.unlink() if new is None else p.write_text(text.replace(old, new), encoding="utf-8")
    with tempfile.TemporaryDirectory() as t:
        for name, text in files.items():
            p = pathlib.Path(t) / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
        old = {"written": "2026-12-27", "overview": {"pm": True}, "at": "2026-12-28T00:30Z"}
        (pathlib.Path(t) / G).mkdir()
        (pathlib.Path(t) / G / "2026-12-27-1730.json").write_text(su.json.dumps(dict.fromkeys(su.PARTS, {}) | old))
        for name, u in dict(extra).items():
            (pathlib.Path(t) / G / name).write_text(su.json.dumps(u))
        edit(t, edits)
        def save(d, c):
            (pathlib.Path(t) / G / f"{d}-{c.replace(':', '')}.json").write_text(su.json.dumps(su.snapshot(pathlib.Path(t), mt(d, c), None)))
        if first and (pm or mid):         # the first update's words had its own headings
            ends = [(x, f", {'afternoon' if pm else 'morning'})", ")") for x in (S, V) if (pathlib.Path(t) / x).exists()]
            now_, said = {x: (pathlib.Path(t) / x).read_text(encoding="utf-8") for x, *_ in ends}, None
            for x, a, b in ends:
                (pathlib.Path(t) / x).write_text(now_[x].replace(a, b), encoding="utf-8")
            save("2026-12-28", "05:02" if mid else "10:18")
            for x, said in now_.items():
                (pathlib.Path(t) / x).write_text(said, encoding="utf-8")
        if saved:
            save(*(("2026-12-29", at) if at else ("2026-12-28", "17:38" if pm else "10:48" if mid else "10:18")))
        edit(t, late)
        buf, bc.NO_BRIEF_FROM = io.StringIO(), start
        try:
            with contextlib.redirect_stdout(buf):
                code = bc.main(["--issued", day, "--main", t] + ["--afternoon"] * pm + ["--morning"] * mid, now=now or mt("2026-12-28", clock))
        finally:
            bc.NO_BRIEF_FROM = was
    out = buf.getvalue().strip().split("\n")
    assert code == (0 if out[-1].endswith("all checks passed") else 1), out
    return [] if code == 0 else [x for x in out if not x.startswith("(checked as the ")]


def lone(says, *edits, **k):
    out = nobrief(k.pop("files", Q), *edits, **k)
    assert len(out) == 1 and says in out[0], out


def test_no_brief_a_complete_update_passes():
    assert nobrief() == []
    assert nobrief(QPM, pm=True) == []
    old = lambda q: {k: v.replace("m/am@10:14", "m/scan").replace("m/pm@17:31", "m/afternoon") for k, v in q.items()}  # noqa: E731
    assert nobrief(old(Q)) == [] and nobrief(old(QPM), pm=True) == []                     # the labels before STANDING_START


def test_the_morning_update():
    """A later update of the day, as the afternoon's is, but about today onward."""
    old = lambda q: {k: v.replace("m/am@04:50", "m/scan").replace("m/mid@10:44", "m/morning") for k, v in q.items()}  # noqa: E731
    for q in (QMID, old(QMID)):
        assert nobrief(q, mid=True) == []                                                                          # no "Next ski day" is asked for
    out = nobrief(Q, mid=True, first=False)                                                                        # it wrote nothing
    assert any("each heading ends (2026-12-28, morning)" in x for x in out) and not any("Next ski day" in x for x in out), out
    # its own rows are held to its rules, the overnight one's are not
    lone("have method m0", (F, f",{M},m/mid@10:44", ",m0,m/mid@10:44"), files=QMID, mid=True)
    assert nobrief(QMID, (F, f",{M},m/am@04:50", ",m0,m/am@04:50"), mid=True) == []
    lone('Colorado, "Why" says 9" for Winter Park', (S, "I'm at 10", "I'm at 9"), files=QMID, mid=True)             # the overnight row, replaced since
    # what the first update does once a day isn't asked again: nws rows, yesterday's afternoon file. The resort pages are this one's to read
    assert nobrief(QMID, (F, "grid-steps x", "hand"), (G + "2026-12-27-1730.json", "true", "false"), mid=True) == []
    page = "2026-12-28,CO070,2026-12-29,2027-01-02,2,opensnow-model,,,,2026-12-29,2027-01-02,,\n"
    assert nobrief({**QMID, F: QMID[F] + page}, mid=True) != [] == nobrief({**Q, F: Q[F] + page})
    # what every update does is asked of this one: files from before 9 am are the overnight one's
    lone("no line from three_way.py for this update", (F, "10:31 MT", "04:41 MT"), files=QMID, mid=True)
    lone("live/owed.json is not from this update", files={**QMID, O: owed_file("2026-12-28T11:40")}, mid=True)
    lone("live/updates/ has no file from this update", files=QMID, mid=True, saved=False)                          # only the overnight one
    # the overnight check leaves its rows out
    assert nobrief({**Q, **EARLY, F: EARLY[F] + PMROW.replace("m/afternoon", "m/mid@10:44")}) == []
    # a storm the overnight words had under "Ahead" and these don't: by hand; still there, nothing
    keep, bc.sf.STANDING_START = bc.sf.STANDING_START, dt.date(2026, 12, 28)
    try:
        had, storm = '- **Fri 1/1 – Sat 1/2 · Steamboat (Tier 3).** Colder.\n', f"2026-12-28,STORM,2027-01-01,2027-01-02,4,system,,2,8,2027-01-01,2027-01-02,{M},m/am@04:50\n"
        q = {**QMID, F: QMID[F] + storm, S: QMID[S].replace("### Ahead\n", "### Ahead\n" + had, 1)}
        gone = lambda *late: [x for x in nobrief(q, mid=True, late=late) if 'it was under "Ahead" earlier today' in x]  # noqa: E731
        assert gone() == [] and len(gone((S, had, ""))) == 1
    finally:
        bc.sf.STANDING_START = keep
    # today still counts: a GO for today keeps its road line, which the afternoon's no longer needs
    today = [(D, "2026-12-29,2026-12-29,2026-12-29,GO", "2026-12-28,2026-12-28,2026-12-28,GO"), (S, "Tue 12/29 · Winter Park (Tier 3): GO", "Mon 12/28 · Winter Park (Tier 3)"),
             (S, "- Roads: I-70 and US-40 open, 10:20 am (COtrip).\n", "")]
    road = lambda q, **k: [x for x in nobrief(q, *today, **k) if "no road line" in x]  # noqa: E731
    assert len(road(QMID, mid=True)) == 1
    assert road(QPM, pm=True) == []


def test_a_missed_overnight_update():
    """The morning one does the first update's whole list under its own headings and labels; nothing it is asked for needs the missed one."""
    alone = {**QMID, F: Q[F].replace("m/am@10:14", "m/mid@10:44").replace("10:12 MT", "10:31 MT") + PAGE, D: Q[D].replace("m/am@10:14", "m/mid@10:44"),
             "live/timing.csv": FILES["live/timing.csv"].replace("m/scan", "m/mid@10:44"), S: QMID[S].replace("I'm at 10", "I'm at 9")}
    assert nobrief(alone, mid=True, first=False) == []
    assert nobrief({k: v.replace("m/mid@10:44", "m/morning") for k, v in alone.items()}, mid=True, first=False) == []
    out = nobrief(alone, saved=False)                                                                              # the overnight check, asked then, names it
    assert len(out) == 2 and "no file from the overnight update of 2026-12-28" in out[0] and "(2026-12-28 morning)" in out[1], out
    keep, bc.sf.STANDING_START = bc.sf.STANDING_START, dt.date(2026, 12, 28)
    try:                                                                                                           # and a storm it left out whole is still named
        out = nobrief(alone, (F, "issued,site,start,end,snow_ml,source,note,snow_lo,snow_hi,snow_from,snow_to,method,writer\n",
                      FHEAD + f"2026-12-27,STORM,2027-01-01,2027-01-02,4,system,,2,8,2027-01-01,2027-01-02,{M},m/scan\n"), mid=True, first=False)
    finally:
        bc.sf.STANDING_START = keep
    assert [x for x in out if "Steamboat" in x and "no row of today covers it" in x], out


def test_the_overnight_update_logs_no_call_for_today():
    """Colorado's graded call is the last before 5 am, so a call of the 4:05 am update for a window that holds today would take last evening's place."""
    call = lambda clock, a, b, run: f"call,2026-12-28,{clock},Colorado,CABTP,,{a},{b},,SKIP,medium,3,{M},m/{run},,,,\n"  # noqa: E731
    says = lambda *a, **k: [x for x in nobrief({**Q, **EARLY, D: EARLY[D] + call(*a)}, **k) if "days that hold today" in x]  # noqa: E731
    for run in ("scan", "am@04:50"):
        for a, b in (("2026-12-28", "2026-12-28"), ("2026-12-27", "2026-12-29"), ("2026-12-28", "")):
            out = says("04:50", a, b, run)
            assert len(out) == 1 and out[0].startswith("MISS: live/decisions.csv, Colorado SKIP"), out
        assert says("04:50", "2026-12-29", "2026-12-30", run) == [] == says("09:00", "2026-12-28", "2026-12-28", run)
    assert says("8:59", "2026-12-28", "2026-12-28", "scan") != []
    assert says("04:50", "2026-12-28", "2026-12-28", "5am") == [] == says("04:50", "2026-12-28", "2026-12-28", "chat")         # those may change it
    assert [x for x in nobrief({**QMID, D: QMID[D] + call("04:50", "2026-12-28", "2026-12-28", "scan")}, mid=True) if "days that hold today" in x]        # still there at the next one


def test_no_brief_before_the_switch_is_a_miss():
    lone("can't read the files: FileNotFoundError('live/briefs/2026-12-28.md')", start="2026-12-29")
    assert bc.NO_BRIEF_FROM == bc.sys.modules["rules_check"].NO_BRIEF_FROM == "2026-12-25" and str(bc.PRACTICE_END) == "2026-12-24"
    # from the switch on the file of that name is a standing note: the update is read from the states as ever, and words written in the note are a miss
    assert nobrief({**Q, B: bc.bp.TEXT}) == [] and nobrief({**QPM, B: bc.bp.TEXT}, pm=True) == []
    lone("2026-12-28.md: words were written in the standing note", files={**QPM, B: bc.bp.TEXT + "\n## Afternoon update\nGO.\n"}, pm=True)


def test_no_brief_sections():
    y = ("(2026-12-28)", "(2026-12-27, afternoon)")
    out = nobrief(Q, (V, *y))
    assert out[0].startswith("MISS: live/overview.md: no words of this update under What changed, Headline, Overall, Long range, Colorado, Utah, Wyoming"), out
    lone("live/overview.md: no words of this update under Utah", (V, "## Utah (2026-12-28)", "## Utah (2026-12-27)"))
    assert any("live/states.md: no words of this update under Colorado, Utah, Wyoming, Notes" in x for x in nobrief(Q, (S, *y)))
    out = nobrief(Q, pm=True)                                                # the afternoon update wrote nothing
    assert any("each heading ends (2026-12-28, afternoon)" in x for x in out) and any('no state has a "### Next ski day"' in x for x in out), out
    lone('Utah: nothing under "### Days"', (S, "### Days\nWednesday is sunny, Saturday cloudy.\n### Sources\nNBM.\n\n## Wyoming", "### Days\n### Sources\nNBM.\n\n## Wyoming"))
    out = nobrief(Q, (S, "### Why\n- **I'm at", "### Reasons\n- **I'm at"))
    assert len(out) == 2 and 'MISS: Colorado: nothing under "### Why"' in out and 'BY HAND: Colorado: "### Reasons" is no heading' in "".join(out), out
    lone('BY HAND: Colorado: its "Days" line names no day', (S, "; Friday to Monday are cloudy", ""))
    for n in bc.NOTES:
        assert f'MISS: Notes: no line starting "{n}"' in nobrief(Q, (S, n, "Gone:")), n
    assert "MISS: no live/states.md" not in nobrief(Q, (S, None, None)) and nobrief(Q, (S, None, None))


def test_no_brief_amounts():
    lone('"Ahead", Tue 12/29 · Winter Park (Tier 3): GO says 3" for Winter Park', (S, '~7" on Tuesday\'s report;', '~3" on Tuesday\'s report. But'))            # the bullet's place, not in its sentence
    lone('Colorado, "Why" says 11" for Winter Park', (S, "I'm at 9", "I'm at 11"))
    lone('overview, "Overall" says 4" for Alta', (V, "## Overall (2026-12-28)\nWords.", '## Overall (2026-12-28)\nAlta gets 4" on Wednesday.'))
    lone('Colorado, "Why" says 9" for Winter Park', (S, "I'm at 10", "I'm at 9"), files=QPM, pm=True)                   # the morning's row, replaced since
    assert nobrief(Q, (S, "NBM has 8\" and Joel", "NBM has 13\" and Joel")) == []                                         # a source's number behind the point
    lone("BY HAND: \"Ahead\", Tue 12/29 · Winter Park (Tier 3): GO's 12\" (Winter Park)", (S, 'NBM has 8".', 'it may be a settled 12" by Yule, on NBM\'s 8".'))
    lone('BY HAND: "2–6", most likely 4""', (S, "Firm.\n### Days\nWednesday is sunny, Saturday cloudy.\n### Sources\nNBM.\n\n## Wyoming",
                                              '2–6", most likely 4".\n### Days\nWednesday is sunny, Saturday cloudy.\n### Sources\nNBM.\n\n## Wyoming'))
    lone("incomplete range", (F, ",9,system,,5,15,", ",9,system,,,15,"), files={**Q, S: Q[S].replace("I'm at 9\" for", "Two storms for")})


def test_no_brief_yesterdays_number_still_stands():
    older = Q[F].replace("2026-12-28,CLN,2026-12-29,2026-12-30,1,system", "2026-12-27,CLN,2026-12-29,2026-12-30,1,system")
    assert nobrief({**Q, F: older}) == []
    both = older + f"2026-12-28,CLN,2026-12-29,2026-12-30,3,system,,2,6,2026-12-29,2026-12-30,{M},m/am@10:14\n"
    lone('Utah, "Why" says 1" for Alta', files={**Q, F: both})


def test_no_brief_a_falling_storms_call_stands_beside_the_row_for_what_is_left():
    head, row = Q[F][:Q[F].index("\n2026-") + 1], lambda issued, a, ml, run="mid@10:14": f"{issued},JHRV,{a},2026-12-29,{ml},system,,1,20,{a},2026-12-30,{M},m/{run}\n"  # noqa: E731
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "live").mkdir()
        me = bc.Updates.__new__(bc.Updates)
        me.main, me.day, me.issued, me.slot = pathlib.Path(t), "2026-12-28", dt.date(2026, 12, 28), "mid"

        def got(*rows):
            (pathlib.Path(t) / F).write_text(head + "".join(rows), encoding="utf-8")
            return sorted(r["snow_ml"] for r in me.standing_rows())
        call, left = row("2026-12-26", "2026-12-28", 14), row("2026-12-28", "2026-12-29", 3)
        assert got(call, left) == ["14", "3"], "the call made before the storm, and what is left"
        assert got(row("2026-12-25", "2026-12-28", 9), call, left) == ["14", "3"], "not the call's older versions"
        rows = lambda *v: got(*(row(f"2026-12-{i}", f"2026-12-{a}", ml) for i, a, ml in v))  # noqa: E731
        me.day, me.issued = "2026-12-27", dt.date(2026, 12, 27)
        assert rows((25, 26, 14), (26, 27, 9), (27, 28, 3)) == ["14", "3"], "nor yesterday's row for what was left then"
        me.day, me.issued = "2026-12-29", dt.date(2026, 12, 29)
        assert rows((25, 26, 14), (26, 27, 9), (27, 28, 3), (28, 29, 2), (29, 30, 1)) == ["1", "14"]
        me.day, me.issued = "2026-12-27", dt.date(2026, 12, 27)
        first = row("2026-12-27", "2026-12-28", 3).replace(f"2026-12-30,{M}", f"2026-12-28,{M}")
        assert rows((25, 26, 14), (27, 29, 7)) == ["7"], "a row that leaves out the next morning takes the storm's card in the app"
        assert got(row("2026-12-25", "2026-12-26", 14), first, row("2026-12-27", "2026-12-29", 7)) == ["14", "3", "7"], "what is left, in two rows"
        me.day, me.issued = "2026-12-29", dt.date(2026, 12, 29)
        assert got(row("2026-12-25", "2026-12-26", 14), first, row("2026-12-27", "2026-12-29", 7), row("2026-12-29", "2026-12-30", 2)) == ["14", "2"]
        me.day, me.issued = "2026-12-28", dt.date(2026, 12, 28)
        assert got(call, row("2026-12-28", "2026-12-28", 5)) == ["5"] and got(row("2026-12-27", "2026-12-29", 14), left) == ["3"], "a storm still ahead has one number"


def test_no_brief_calls():
    lone('"Ahead" says WATCH for Colorado', (S, "(Tier 3): GO.**", "(Tier 3): WATCH.**"))
    lone('"Ahead" says SKIP for Jackson', (S, "(Tier 2): WATCH.**", "(Tier 2): SKIP.**"))
    lone("the update says SKIP for Jackson", (S, "**Still open.**", "**Still a SKIP.**"))
    lone("the update says WATCH for Colorado", (S, "Worth it on Tuesday", "A WATCH on Tuesday"), files=QPM, pm=True)


def test_no_brief_go_lines():
    avy, road = "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.\n", "- Roads: I-70 and US-40 open, 10:20 am (COtrip).\n"
    for q, pm in ((Q, False), (QPM, True)):
        lone("GO in Colorado: no road line", (S, road, ""), files=q, pm=pm)
        lone("GO in Colorado: no avalanche line", (S, avy, ""), files=q, pm=pm)
        lone("GO in Colorado: no road line", (S, road, ""), (S, "### Sources\n- Winter", "### Sources\n- Roads: I-70 open.\n- Winter"), files=q, pm=pm)       # its one home
        close = [(D, "2027-01-02,2027-01-03,,WATCH", "2026-12-31,2027-01-01,,WATCH"), (S, "Jan 2–3 ·", "Dec 31 – Jan 1 ·")]
        lone("WATCH 3 days out or less in Jackson: no avalanche line", *close, files=q, pm=pm)


def test_what_would_make_it_a_go_is_no_go():
    """A bullet of "Ahead" is a GO by its bold head alone: "It flips to GO if ..." in its words asks for no avalanche or road line, and is no second call."""
    flip, head = "It flips to GO if the colder air comes a day early at Alta, or in Colorado.", "**Jan 2–3 · Jackson (Tier 2): WATCH.**"
    for files, pm in ((Q, False), (QPM, True)):
        ask = lambda *edits: nobrief(files, *edits, pm=pm)  # noqa: E731
        for old, new in ((TALK, f"{TALK} {flip}"), ("in. Cold.", f"in. {flip} Cold."), (head, f"{head} {flip}"), (TALK, f"{TALK}\n\n  GO if the colder air comes early.")):
            assert ask((S, old, new)) == [], new
        out = ask((S, head, head.replace("WATCH", "GO")))      # a GO in the head, before its row is there
        assert sum("GO in Jackson: no" in x for x in out) == 2 and any("says GO for Jackson" in x for x in out), out
        out = ask((S, head, f"{head} This one is a GO."))                                                        # said outright in the words: a second call, by hand, and no line asked for
        assert len(out) == 1 and "CHECK BY HAND" in out[0] and "needs one call" in out[0], out
        out = ask((S, "I'd keep it penciled in.", "I'd go: this one is a GO."))                                  # or where the paragraphs say where we stand
        assert len(out) == 1 and "CHECK BY HAND" in out[0] and "needs one call" in out[0], out
        assert ask((S, "Warm at home.", "Warm at home, and Steamboat is a GO.")) == [], "another storm's call, further down"


def test_no_brief_after_the_lifts_close():
    line = "- Winter Park: 7\" on Tuesday's report, about 4.5\" of it after the lifts close.\n"
    lone('Winter Park: "Next ski day" has no line', (S, line, ""), files=QPM, pm=True)
    assert nobrief(QPM, (S, "about 4.5\" of it after the lifts close", "after the lifts close: timing not read"), pm=True) == []
    none = f"# c\n{THEAD}"
    lone("no live/timing.csv row for 2026-12-29", files={**Q, "live/timing.csv": none})
    assert nobrief({**Q, "live/timing.csv": none}, (S, "Data gaps: none", "Data gaps: Winter Park: timing not read")) == []


def test_no_brief_an_excuse_is_the_resorts_own():
    gap = lambda x: dict(files={**Q, "live/timing.csv": f"# c\n{THEAD}", S: Q[S].replace("Data gaps: none", f"Data gaps: {x}")})  # noqa: E731
    lone("MISS: Winter Park: no live/timing.csv row", **gap("Winter Park's mountain report under maintenance; Steamboat: timing not read"))
    lone("BY HAND: Winter Park: is ", **gap("Winter Park's page down, Steamboat: timing not read"))
    for x in ("Winter Park webcam down, Utah timing not read", "Winter Park webcam down and Utah timing not read"):
        lone("BY HAND: Winter Park: is ", **gap(x))
    for x in ("Seth unread; Winter Park and Steamboat: timing not read", "Winter Park, Copper and Steamboat timing not read, Seth unread"):
        assert nobrief(**gap(x)) == [], x


def test_no_brief_whose_amount():
    say = lambda x: (S, "- **I'm at 9\" for Winter Park over the two reports.**", f"- **{x}**")  # noqa: E731
    for x in ("I'm at 11\" for Winter Park as the models expected.", "The models have me at 11\" for Winter Park.", "I'm at 11\" for Winter Park now that NBM agrees.",
              "Winter Park's 11\" run keeps building.", "Alta is at 180\" for the season.", "Winter Park has 24\" on the ground.", "Alta is still 11\" behind last year.",
              "Alta could see up to 16\" if the colder air arrives early.", "I lowered Alta's 13\" to about 1\".", "The summit stake sits at 37\" at Alta."):
        lone('BY HAND: Colorado, "Why"\'s ', say(x))
    for x in ("NBM has Winter Park at 11\".", "Alta's snow depth is 63\".", "Alta now has a 63\" base."):
        assert nobrief(Q, say(x)) == [], x
    # what a resort reports is no forecast of ours; what lands on a report is
    for x in ("Winter Park reports 11\" this morning.", "Winter Park reported 11\".", "At Winter Park the stake reports 11\"."):
        assert nobrief(Q, say(x)) == [], x
    lone('Colorado, "Why"', say("Winter Park has 11\" on Tuesday's and Wednesday's reports."))
    lone('Colorado, "Why"', say("Winter Park, on Tuesday's and Wednesday's reports 11\"."))
    for x in ("I'm at 11\" for Winter Park.", "Winter Park gets 11\" on Tuesday."):
        lone('MISS: Colorado, "Why" says 11" for Winter Park', say(x))


def test_no_brief_a_sentence_that_makes_no_call():
    for x in ("No GO this weekend.", "I decide Friday whether it becomes a GO."):
        lone("read as making no call", (S, "**Still open.**", f"**{x}**"))
    lone("read as making no call", (S, "**Jan 2–3 · Jackson (Tier 2): WATCH.**", "**Jan 2–3 · Jackson (Tier 2): WATCH.** Not a GO yet."))      # and no road line asked for it
    lone("the update says GO for Jackson", (S, "**Still open.**", "**No change: still a GO.**"))
    lone("the update says GO for Jackson", (S, "**Still open.**", "**Still not Alta**\n- **A GO.**"))                          # another line's "not"


def test_no_brief_a_go_nobody_logged():
    at = "Firm.\n### Days\nWednesday is sunny, Saturday cloudy.\n### Sources\nNBM.\n\n## Wyoming"
    for go in ("Alta is a GO.", "No change — still a GO.", "Don't wait — Alta is a GO.", "No GO here."):
        for x in ("Firm.", "cloudy.", "NBM."):
            lone(f'BY HAND: Utah: "{go}" says GO', (S, at, at.replace(x, f"{x} {go}")))
    lone('BY HAND: Utah: "- Alta is a GO.', (S, at, "- **Alta is a GO.** " + at))
    lone('Dry, and a GO." says GO', (S, "** Dry.", "** Dry, and a GO."))
    lone('BY HAND: Notes: "Moved the call: Alta is a GO." says GO', (S, "nothing new.", "Alta is a GO."))
    # a GO logged in Colorado and a WATCH in Jackson are no answer for Utah
    lone('overview, "Overall": "Alta and Jackson are a GO." says GO', (V, "## Overall (2026-12-28)\nWords.", "## Overall (2026-12-28)\nWinter Park is a GO. Alta and Jackson are a GO."))
    lone('BY HAND: Wyoming: "### Ahed" is no heading', (S, "## Wyoming (2026-12-28)\n### Ahead", "## Wyoming (2026-12-28)\n### Ahed"))
    assert nobrief(Q, (S, "Soft.", "Soft, and a GO.")) == []                                                      # logged


def test_no_brief_a_later_updates_words():
    lone("already holds a later update's words (2026-12-28 afternoon)", late=[(x, "(2026-12-28)", "(2026-12-28, afternoon)") for x in (S, V)])
    lone("already holds a later update's words (2026-12-29 overnight)", files=QPM, late=[(S, "(2026-12-28, afternoon)", "(2026-12-29)")], pm=True)
    out = nobrief({**Q, S: later(Q[S]), V: later(TOLD)}, saved=False)                                              # skipped, or never saved
    assert len(out) == 2 and out[0].startswith("MISS: live/updates/ has no file from the overnight update of 2026-12-28"), out
    out = nobrief(QPM, late=[(S, "(2026-12-28, afternoon)", "(2026-12-29)")], pm=True, saved=False)                # only the morning one is saved
    assert len(out) == 2 and out[0].startswith("MISS: live/updates/ has no file from the afternoon update"), out


def test_no_brief_saved_past_midnight():
    late = dict(pm=True, at="00:20", now=mt("2026-12-29", "00:25"))
    assert nobrief(QPM, **late) == []
    lone("older than the files (states changed since)", files=QPM, late=[(S, "Soft.", "Softer.")], **late)
    for gone, says in ((O, "live/owed.json is not from this update"), ("live/briefs/2026-12-28.inputs.json", "no .inputs.json")):       # on time, checked late
        lone(says, (gone, None, None), files=QPM, **late)
    lone("no line from three_way.py for this update", files={**QPM, F: QPM[F].replace("17:24 MT", "10:12 MT")}, **late)
    lone("no file from this update", files=QPM, **{**late, "at": "05:20"})                                          # an early check's


def test_no_brief_colorado_resorts():
    """Asked of the update that opens the resort pages: the morning one."""
    row = "2026-12-28,{0},2026-12-29,2027-01-02,{1},opensnow-model,,,,2026-12-29,2027-01-02,,\n"
    four = "".join(row.format(s, n) for s, n in (("STORM", 0), ("SCEC2", 0), ("CO070", 2)))
    lone("Snowmass: no opensnow-model row today", files={**QMID, F: QMID[F] + four}, mid=True)
    gap = lambda x: dict(files={**QMID, F: QMID[F] + four, S: QMID[S].replace("Data gaps: none", f"Data gaps: {x}")}, mid=True)  # noqa: E731
    assert nobrief(**gap("Snowmass: OpenSnow page not read; Seth's posts unread")) == []
    lone("MISS: Snowmass: no opensnow-model row", **gap("Snowmass's mountain report read on the retry; Copper: OpenSnow page not read"))      # another gap, another resort
    for x in ("Snowmass page didn't load", "Copper OpenSnow page not read, Snowmass read", "Copper OpenSnow page not read and Snowmass read",
              "Snowmass road report not read, OpenSnow pages fine elsewhere"):
        lone("BY HAND: Snowmass: no opensnow-model row", **gap(x))
    for x in ("Copper, A-Basin and Snowmass pages not read", "Copper, A-Basin, and Snowmass: OpenSnow pages not read, Seth unread"):
        assert nobrief({**QMID, F: QMID[F] + row.format("STORM", 2)}, (S, "Data gaps: none", f"Data gaps: {x}"), mid=True) == [], x           # all three
    assert nobrief({**QMID, F: QMID[F] + row.format("CO070", 0)}, mid=True) == []

    # never of the overnight one, nor of the afternoon's; before the day had a morning update of its own, the first one read them
    assert nobrief({**Q, F: Q[F] + four}) == [] == nobrief({**QPM, F: QPM[F] + four}, pm=True)
    with mock.patch.object(bc, "MORNING_FROM", "2026-12-29"):
        lone("MISS: Snowmass: no opensnow-model row", files={**Q, F: Q[F] + four})
        assert nobrief({**QMID, F: QMID[F] + four}, mid=True) == []


def test_a_morning_that_read_no_page_or_no_post():
    """By hand, since a quiet morning can honestly have neither; Data gaps answers it. Never asked of the other two updates."""
    no_page, no_post = (F, PAGE, ""), ("live/experts.csv", ",2026-12-28T17:20Z,morning,opensnow,\n", "")
    says = lambda *e, gaps="none": nobrief(QMID, *e, (S, "Data gaps: none", f"Data gaps: {gaps}"), mid=True)  # noqa: E731
    lone("BY HAND: no opensnow-model row today", no_page, files=QMID, mid=True)
    lone("BY HAND: no row of this update in live/experts.csv", no_post, files=QMID, mid=True)
    lone("BY HAND: no row of this update in live/experts.csv", ("live/experts.csv", None, None), files=QMID, mid=True)
    for old in ("2026-12-28T17:20Z,overnight", "2026-12-28T06:20Z,morning", "2026-12-27T17:20Z,morning"):                     # the overnight's; 11:20 pm the day before; yesterday's
        lone("live/experts.csv", ("live/experts.csv", "2026-12-28T17:20Z,morning", old), files=QMID, mid=True)
    for x in ("Colorado: OpenSnow pages not read, dry", "OpenSnow's pages weren't read", "Seth unread; OpenSnow pages not read (no browser)"):
        assert says(no_page, gaps=x) == [], x
    for x in ("no new posts", "Seth's page not read; posts not read", "No new post since the overnight update"):
        assert says(no_post, gaps=x) == [], x
    assert says(no_page, no_post, gaps="OpenSnow pages not read; no new posts") == []
    for e, x in ((no_page, "Copper: OpenSnow page not read"), (no_page, "OpenSnow pages read late"), (no_post, "Seth's posts not read"), (no_post, "OpenSnow pages not read")):
        assert len(says(e, gaps=x)) == 1, x
    assert nobrief(Q) == [] == nobrief(QPM, pm=True)                                                               # neither row in either


def test_overnight_a_rating_that_is_not_out_yet():
    """Utah's and Bridger-Teton's ratings come out about 7 am: the overnight words say so, and the morning ones give them."""
    near = [(D, "2027-01-02,2027-01-03,,WATCH", "2026-12-31,2027-01-01,,WATCH")]
    words = lambda q, line: {**q, S: q[S].replace("Jan 2–3 ·", "Dec 31 – Jan 1 ·").replace(TALK, f"{TALK}\n### Avalanche and roads\n- {line}")}  # noqa: E731
    says = "WATCH 3 days out or less in Jackson: no avalanche line"
    for line in ("Avalanche (Bridger-Teton): today's rating comes with the morning update.", "Today's rating comes with the morning update.", "Avalanche: Monday's rating isn't out yet."):
        assert nobrief(words(Q, line), *near) == [], line
        for q, k in ((QMID, dict(mid=True)), (QPM, dict(pm=True))):
            lone(says, *near, files=words(q, line), **k)
        with mock.patch.object(bc, "MORNING_FROM", "2026-12-29"):
            lone(says, *near, files=words(Q, line))
    lone(says, *near, files=words(Q, "Teton Pass opens with the morning update."))
    # Colorado's is out the evening before
    lone("GO in Colorado: no avalanche line", (S, "- Avalanche (CAIC, Vail and Summit): considerable, wind slab.", "- Avalanche: today's rating comes with the morning update."))


def test_in_the_afternoon_colorados_rating_for_tomorrow_is_not_out_yet():
    rated = "- Avalanche (CAIC, Vail and Summit): considerable, wind slab."
    line = "- Avalanche: Colorado's rating for tomorrow comes at 4:30."
    assert nobrief(QPM, (S, rated, line), pm=True) == []
    lone("GO in Colorado: no avalanche line", (S, rated, line), files=Q)                              # the overnight one has today's
    says = "GO in Colorado: no avalanche line"
    assert [x for x in short((S, rated, line)) if says in x], "after 4:30 the short update puts it in, moved or not"
    assert not [x for x in short() if says in x]


@mock.patch.object(bc.sys.modules["rules_check"], "NO_BRIEF_FROM", "2026-12-28")
@mock.patch.object(bc, "NO_BRIEF_FROM", "2026-12-28")
def short(*before, edits=(), said="The 18z runs are in; nothing moved.", late=(), at="18:26", checked="18:28", save=True):
    """brief_check.py --short after an afternoon update (QPM, with the edits `before`) and a short one's edits; late: edits after its save."""
    import save_update as su
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)

        def put(them):
            for name, old, new in them:
                text = (t / name).read_text(encoding="utf-8")
                assert old in text, (name, old)
                (t / name).write_text(text.replace(old, new) if old else text + new, encoding="utf-8")
        for name, text in QPM.items():
            (t / name).parent.mkdir(parents=True, exist_ok=True)
            (t / name).write_text(text, encoding="utf-8")
        put(before)
        su.save(t, mt("2026-12-28", "17:38"), None)
        put(edits)
        if save:
            su.looked(t, mt("2026-12-28", at), said)
            with mock.patch.object(su.subprocess, "run", return_value=mock.Mock(stdout="")):
                su.save(t, mt("2026-12-28", at), None, True)
        put(late)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = bc.main(["--issued", "2026-12-28", "--main", str(t), "--short"], now=mt("2026-12-28", checked))
    out = buf.getvalue().strip().split("\n")
    assert code == (0 if out == ["2026-12-28 short update: all checks passed"] else 1), out
    return out if code else []


def test_a_short_update():
    row = PMROW.replace("m/afternoon", "m/short@18:22")
    at11 = (S, "I'm at 10", "I'm at 11")
    assert short() == [], "it moved nothing"
    alone = lambda says, *a, **k: [x for x in short(*a, **k) if not x.startswith("(checked as")] == [y for y in short(*a, **k) if says in y] != []  # noqa: E731
    assert alone("live/updates/ has no file from this update", save=False) or "has no" in short(save=False)[0]
    assert alone("its sentence is 201 characters", said="x" * 201) and short(said="x" * 200) == []
    assert alone("the saved update is older than the files (states changed since)", late=[at11])
    assert "has no \"## Latest look\" of this update" in short(late=[(V, "6:26 pm", "4:41 pm")])[0]
    # a number moved: the row and the words that name it
    ten = row.strip()
    assert short(edits=[(F, "", ten + "\n")]) == [], "a row with the same numbers"
    out = short(edits=[at11])
    assert [x for x in out if "says 11\" for Winter Park, no row logged today has it" in x], out                  # words with no row behind them
    assert "method m1" in short(edits=[(F, "", ten.replace(f",{M},", ",m1,") + "\n")])[0]
    # a call for tomorrow after 9 pm, and one for the day after
    new = lambda day, clock: (D, "", f"call,2026-12-28,{clock},Colorado,CABTP,,{day},{day},{day},SKIP,medium,3,{M},m/short@{clock},,,,\n")  # noqa: E731
    night = dict(at="23:33", checked="23:35")
    assert [x for x in short(edits=[new("2026-12-29", "23:31")], **night) if "a call for tomorrow after 9 pm" in x]
    assert not [x for x in short(edits=[new("2026-12-30", "23:31")], **night) if "after 9 pm" in x]
    assert not [x for x in short(edits=[new("2026-12-29", "18:22")]) if "after 9 pm" in x]


def test_overnight_keeps_last_evenings_words_about_today():
    """A GO for today: "Next ski day", "Early check", today's bullet and Overall's first paragraph stay word for word, over rows and calls that have moved on since."""
    nxt = 'Worth it today, at Winter Park. I\'m at 14" for Winter Park over the two reports.\n- Winter Park: 6" on Monday\'s report. Still a GO.'
    bullet, check = '- **Mon 12/28 · Winter Park (Tier 3): GO.** I\'m at 14" for Winter Park.', "**Stay home:** the storm never came, so this is no GO any more. Last evening: 9–20\", most likely 14\"."
    first = '**Monday 3:50 am:** stay home. Winter Park gets 14" by Wednesday, and Monday is a GO.'
    states = {"colorado": {"next": nxt, "nextDay": "Mon 12/28", "ahead": bullet + "\n- **Fri 1/1 · Steamboat (Tier 3).** Colder.", "pm": True}, "utah": {"why": "Dry.", "pm": True}, "notes": "x"}
    import json
    import save_update
    saved = [(G + "2026-12-27-1730.json", '"overview": {"pm": true}', '"overview": ' + json.dumps({"pm": True, "overall": f"\n{first}\n\nThe rest."})), (G + "2026-12-27-1730.json", '"states": {}', '"states": ' + json.dumps(states))]
    head = "### Next ski day (Mon 12/28)\n"
    words = {S: Q[S].replace("## Colorado (2026-12-28)\n", f"## Colorado (2026-12-28)\n### Early check (Mon 12/28, 3:50 am)\nKept.\n{head}{nxt}\n").replace("### Ahead\n", f"### Ahead\n{bullet}\n", 1),
             V: Q[V].replace("## Overall (2026-12-28)\nWords.", f"## Overall (2026-12-28)\n{first}\n\nThe rest is quiet.")}
    rows = Q[F].replace(FHEAD, FHEAD + f"2026-12-27,CABTP,2026-12-29,2026-12-30,14,system,,9,20,2026-12-29,2026-12-30,{M},m/afternoon\n2026-12-27,CABTP,2026-12-28,2026-12-28,6,system-day,,3,9,2026-12-28,2026-12-28,{M},m/afternoon\n")
    go = f"call,2026-12-27,17:30,Colorado,CABTP,,2026-12-28,2026-12-28,2026-12-28,GO,medium,3,{M},m/afternoon,,,,\n"
    off = go + f"call,2026-12-28,03:55,Colorado,CABTP,,2026-12-28,2026-12-28,,SKIP,medium,3,{M},m/5am,,,,cancelled\n"
    for calls in (go, off):                                                                                           # kept, or called off by the early check
        assert nobrief({**Q, **words, F: rows, D: Q[D] + calls}, *saved) == [], calls
    q = {**Q, **words, F: rows, D: Q[D] + off}
    # the early check's own part, from its own saved file: it holds the evening's words, so yesterday's date. No GO is left ahead in Utah
    early = {**dict.fromkeys(save_update.PARTS, {}), "written": "2026-12-27", "at": "2026-12-28T11:00Z", "overview": {"pm": True}, "states": {"utah": {"check": check, "pm": True}}}
    alta = {**q, S: q[S].replace("## Utah (2026-12-28)\n", f"## Utah (2026-12-28)\n### Early check (Mon 12/28, 3:50 am)\n{check}\n"), D: q[D] + "".join(x.replace("Colorado,CABTP", "Utah,CLN") + "\n" for x in off.split("\n") if x)}
    assert nobrief(alta, *saved, extra={"2026-12-28-0400.json": early}) == []
    out = nobrief(alta, *saved)
    assert len(out) == 2 and "matches no row logged today" in out[0] + out[1] and "says GO, and live/decisions.csv has none ahead" in out[0] + out[1], out
    # a changed word is a new one, and so is any of it with no GO today: read against today's rows and calls
    out = nobrief({**q, S: q[S].replace("- Winter Park: 6", "- Winter Park: 7")}, *saved)
    assert any('Colorado, "Next ski day" says 14" for Winter Park' in x for x in out), out
    out = nobrief({**q, D: Q[D]}, *saved)
    assert any('says 14" for Winter Park' in x for x in out) and any('"Ahead" says GO for Colorado 2026-12-28..2026-12-28, no live/decisions.csv row' in x for x in out), out
    # what is written for the days after is checked as ever, a kept bullet that also covers them too
    longer = bullet.replace("Mon 12/28 ·", "Mon 12/28 – Wed 12/30 ·").replace(": GO.", ".")
    lone('says 14" for Winter Park', (S, bullet, longer), saved[0], (saved[1][0], saved[1][1], saved[1][2].replace(json.dumps(bullet)[1:-1], json.dumps(longer)[1:-1])), files=q)
    lone('Colorado, "Why" says 11" for Winter Park', (S, "I'm at 9\" for", "I'm at 11\" for"), *saved, files=q)
    # the kept avalanche and road lines still answer for a GO today
    lone("GO in Colorado: no road line", (S, "- Roads: I-70 and US-40 open, 10:20 am (COtrip).\n", ""), *saved, files=q)

def test_no_brief_saved_update_and_files():
    lone("live/updates/ has no file from this update", saved=False)
    lone("live/updates/ has no file from this update", files=QPM, pm=True, saved=False)                 # only the morning one
    lone("the saved update is older than the files (states changed since)", late=[(S, "Soft.", "Softer.")])
    lone("calls changed since", late=[(F, ",1,system,,0,3,", ",1,system,,0,4,")])
    assert nobrief(late=[(S, "Soft.", "Softer.")], now=mt("2026-12-30", "09:00")) == []                      # a rerun for a past day
    lone("yesterday's afternoon update (2026-12-27) is not in live/updates/", (G + "2026-12-27-1730.json", "true", "false"))
    lone("no .inputs.json", ("live/briefs/2026-12-28.inputs.json", None, None))
    lone('"Blend" 1 time(s)', (S, "Soft.", "The Blend is soft."))
    lone("TODO.md has no verify line for live/colorado-2026-12-29.md", ("TODO.md", "verify `live/colorado", "check `live/colorado"))      # the checks both editions share
    lone("live/owed.json is not from this update", (O, None, None))
    lone("Copper: owed a number", files={**Q, O: owed_file(storms=[("CO070", "NBM", 29, 30, (4.0, 4.0))])})
    lone("Winter Park: no system-day row", (F, "2026-12-28,CABTP,2026-12-29,2026-12-29,7,system-day", "2026-12-27,CABTP,2026-12-29,2026-12-29,7,system-day"))
    lone("have method m0", (F, f",{M},m/am@10:14", ",m0,m/am@10:14"))


def test_no_brief_a_late_update_owes_no_rows():
    late = {**QPM, F: Q[F], O: Q[O], "live/timing.csv": FILES["live/timing.csv"], S: QPM[S].replace("I'm at 10", "I'm at 9").replace("Inputs as issued: 17:28Z\n", "")}
    assert nobrief({k: v for k, v in late.items() if "inputs" not in k}, pm=True, now=mt("2026-12-28", "21:30")) == []


# the real New Year's bullet of the Dec 25 2026 afternoon update, cut to what matters
NEW_YEAR = ("- **Dec 31 – Jan 3 · Alta, or Jackson (Tier 1 heads-up).** Mild and dense on arrival, colder by the end. **In your shoes:** keep it penciled in, don't commit yet. "
            "A dog-friendly bed for Dec 31 – Jan 3 that cancels free until at least Sunday 12/27 is still worth holding, since it's New Year's. "
            "I'm treating it as the Tier 1 trip unless you say otherwise. Decide Sunday 12/27.\n")


def near(bullet, day="2026-12-25", pm=False, log="", cases=False, rows="", looks=None):
    """What the call checks alone say of one "Ahead" bullet on a day, with these decisions.csv rows."""
    stamp = f"({day}, afternoon)" if pm else f"({day})"
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "live"
        p.mkdir()
        for name, text in {"states.md": f"## Utah {stamp}\n### Ahead\n{bullet}", "overview.md": "", "forecasts.csv": FHEAD + rows, "decisions.csv": DHEAD + log}.items():
            (p / name).write_text(text, encoding="utf-8")
        if looks is not None:
            (p / "lookbacks.csv").write_text(",".join(lb.COLUMNS.split(",")) + "\n" + looks, encoding="utf-8")
        c = bc.Updates(t, day, "pm" if pm else "am", now=mt(day, "18:00"))
        c.radar_calls()
        c.near_windows()
        c.open_trips() if cases else None
        c.left_open()
        return c.out


def call_row(region="Utah", site="CLN", call="WATCH", a="2026-12-31", b="2027-01-03", tier=1):
    return f"call,2026-12-25,10:30,{region},{site},,{a},{b},,{call},low,{tier},{M},m/scan,,,,\n"


def test_a_number_that_moved_says_why():
    rows = "".join(f"{d},CABTP,2027-01-11,2027-01-12,{ml},system,,{ml - 2},{ml + 3},2027-01-12,2027-01-13,{M},m/{x}\n" for d, ml, x in (("2027-01-10", 10, "scan"), ("2027-01-11", 7, "morning@09:50"), ("2027-01-11", 2, "afternoon")))

    def owed(looks):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "live"
            p.mkdir()
            for name, text in {"states.md": "", "overview.md": "", "forecasts.csv": FHEAD + rows, "decisions.csv": DHEAD, "reported.csv": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window\n", "lookbacks.csv": lb.COLUMNS + "\n" + looks}.items():
                (p / name).write_text(text, encoding="utf-8")
            c = bc.Updates(t, "2027-01-11", "mid", now=mt("2027-01-11", "10:00"))
            c.reasons()
            return c.out
    assert len(owed("")) == 1 and owed("")[0].startswith("MISS: Winter Park, reports 2027-01-12 to 2027-01-13: 10 to 7") and "no reason is saved" in owed("")[0]
    assert owed("before,move,2027-01-11 09:50,Winter Park,2027-01-12,2027-01-13,not known,10 to 7,,,,,,,m/morning\n") == []

def test_near_trip_window_needs_a_call():
    for pm in (False, True):
        out = near(NEW_YEAR, pm=pm)
        assert len(out) == 1 and out[0].startswith('MISS: "Ahead" "Dec 31 – Jan 3 · Alta, or Jackson (Tier 1 heads-up)": first ski day 2026-12-31, 6 day(s) away'), out
        assert "no GO, WATCH or SKIP after the colon (live/decisions.csv has no row for it either)" in out[0]
        assert near(NEW_YEAR, "2026-12-24", pm) == []                                                  # 7 days out: a heads-up needs none
    assert near(NEW_YEAR, "2026-12-31", True)[0].startswith("MISS") and near(NEW_YEAR, "2027-01-02")[0].startswith("MISS")    # under way, over the year's end
    assert near(NEW_YEAR, "2027-01-03")[0].startswith("MISS") and near(NEW_YEAR, "2027-01-03", True) == []                      # over by its last evening
    assert near(NEW_YEAR.replace("Dec 31 – Jan 3 ·", "Jan 3–5 ·"), "2026-12-28")[0].startswith("MISS") and near(NEW_YEAR.replace("Dec 31 – Jan 3 ·", "Jan 3–5 ·"), "2026-12-27") == []
    assert "live/decisions.csv has WATCH for Utah" in near(NEW_YEAR, log=call_row())[0]                # logged, and not said


def test_near_trip_window_whose_words():
    head = "- **Dec 31 – Jan 3 · Alta (Tier 2 (or Tier 1)).** "
    for tier in ("Tier 2 (or Tier 1)", "Tier 1 or 2 heads-up", "Tier 2", "Tier 3 or 2", "Tier 1/2", "Tiers 1–2", "Tier-1"):
        assert near(NEW_YEAR.replace("Tier 1 heads-up", tier))[0].startswith("MISS"), tier
    assert near(NEW_YEAR.replace("Tier 1 heads-up", "Tier 3")) == []
    for x in ("Decide around Thursday.", "Hold a bed that cancels free.", "No number yet, and I decide by 12/27.", "Worth holding the dates."):
        assert near(head + x)[0].startswith("MISS"), x
    for x in ("A heads-up only.", "No need to hold a bed yet.", "If the runs hold a bed is worth booking.", "Too early to decide by Sunday.", "Decide Sunday. You ruled it out.",
              "Decide by the 27th.", "Decide by the weekend.", "Decision Sunday 12/27.", "Make the call Sunday.", "Keep the dates free.",
              "Cancel the bed you were holding.", "Release the dates you hold.", "You are holding a bed: cancel it now.", "The dates you were holding are free again."):
        out = near(head + x)
        assert len(out) == 1 and out[0].startswith("CHECK BY HAND"), (x, out)
    for x in ("Quiet so far.", "I'm holding 10\" over the four mornings.", "The deep snow comes last.", "The models decide little.", "Keep the soft snow in mind."):
        assert near(head + x) == [], x
    assert "no one date or range" in near(head.replace("Dec 31 – Jan 3", "New Year's") + "Decide Sunday.")[0]


def test_a_colorado_storm_on_the_trips_mornings_is_named():
    row = lambda site="STORM", ml=6, a="2027-01-11", b="2027-01-12", issued="2026-12-27", source="system": (  # noqa: E731
        f"{issued},{site},2027-01-10,2027-01-11,{ml},{source},,1,20,{a},{b},{M},m/scan\n")
    bullet = "- **Jan 9–11 · {} (Tier 2): {}.** Snow.\n\n  I'd wait. Deep.\n\n  Warm{}.\n"
    ask = lambda rows, more="", day="2026-12-27", where="Alta", call="WATCH", **k: [  # noqa: E731
        x for x in near(bullet.format(where, call, more), day, cases=True, rows=rows, **k) if "name Colorado" in x]
    out = ask(row())
    assert len(out) == 1 and out[0].startswith('MISS: "Ahead" "Jan 9–11 · Alta (Tier 2): WATCH": its paragraphs never name Colorado, where we have 6" at Steamboat'), out
    assert len(ask(row(), where="Jackson")) == len(ask(row(), where="Alta, or Jackson")) == len(ask(row("SMASS", 10))) == len(ask(row() + row("CABTP", 9))) == 1
    assert len(ask(row(), " and I-70 is icy")) == 1, "the road there is not the snow at home"
    for more in (", and Colorado gets a foot too", "; Steamboat has a storm of its own"):
        assert ask(row(), more) == [], more
    # under the bar, Snowmass under its own, other mornings, another place, someone else's number, not a trip there, closed, before the rule
    assert ask(row(ml=5.5)) == ask(row("SMASS", 9)) == ask(row(a="2027-01-12")) == ask(row("JHRV", 20)) == ask(row(source="nbm-alone")) == ask("") == []
    assert ask(row(), where="Snowmass") == ask(row(), call="SKIP") == ask(row(issued="2026-12-26"), day="2026-12-26") == []
    assert ask(row() + row(ml=3, issued="2026-12-28"), day="2026-12-28") == [], "our newest number counts, not an older one"
    halves = row(ml=4, a="2027-01-09", b="2027-01-10") + row(ml=4)
    out = ask(halves)
    assert len(out) == 1 and '8" at Steamboat on the 2027-01-09..2027-01-12 reports' in out[0], f"a storm split over two rows counts by their sum: {out}"
    assert ask(row(ml=4) + row("CABTP", 4, "2027-01-09", "2027-01-10")) == ask(row(ml=4) + row(ml=4, a="2027-01-13", b="2027-01-14")) == [], "two resorts, or a row after the trip"
    assert ask(row(ml=4) + row(ml=3, a="2027-01-11", b="2027-01-11", source="system-day")) == [], "one morning, two rows of ours: counted once"
    assert [len(ask(row(), where=x)) for x in ("Snowbird", "Brighton", "Solitude")] == [1, 1, 1], "Utah too"
    gone = row(a="2027-01-08", b="2027-01-09")
    assert len(ask(gone, day="2027-01-09")) == 1 and ask(gone, day="2027-01-09", pm=True) == [], "that morning is over by 5:15 pm"


def test_an_open_trip_is_told_in_paragraphs():
    talk = "\n\n  I'd wait. Deep, and Steamboat is a GO that holds two nights.\n\n  Warm at home."
    head = "- **Jan 9–11 · Alta (Tier 2){}.** ~5\" at Alta. {}Decide Monday.{}\n"
    said = lambda call, more="", under="", day="2026-12-27", **k: near(head.format(call, more, under), day, cases=True, **k)  # noqa: E731
    ask = lambda *x, **k: [y for y in said(*x, **k) if "open Tier 1-2 window" in y or "in its paragraphs" in y or "weighed, not printed" in y]  # noqa: E731
    old = "**The case for:** Deep. **The case against:** Warm at home. **In your shoes:** wait. "
    for call in ("", ": WATCH", ": GO"):
        for more in ("", old):
            out = ask(call, more)
            assert len(out) == 1 and out[0].startswith('MISS: "Ahead" "Jan 9–11 · Alta (Tier 2)') and "with no paragraphs under its bullet" in out[0], out
        assert ask(call, "", talk) == ask(call, "", talk, pm=True) == ask(call, "**Question:** free? ", talk) == ask(call, "", talk + "\n\n  **Question:** free?") == []
        assert "with 1 paragraph under" in ask(call, "", "\n\n  One lump.")[0] and "with 6 paragraphs" in ask(call, "", "\n\n  More." * 6)[0]
    # the day it changed: the old shape and the new one both pass, and paragraphs are held to their rules
    for day in ("2026-12-25", "2026-12-26"):
        assert ask(": WATCH", old, day=day, pm=True) == ask(": WATCH", "", talk, day=day, pm=True) == ask(": WATCH", day=day) == []
        assert "in its paragraphs" in ask(": WATCH", "", talk.replace("Warm", "**Warm**"), day=day)[0]
    for x in ("The case against: warm.", "**The case against:** Warm.", "**In your shoes: I'd wait.** Warm.", "It is **warm**.", "My take: warm.", "Parking: book it.", "- Warm.", "Here is my take right now: warm."):
        out = ask(": WATCH", "", talk.replace("Warm at home.", x))
        assert len(out) == 1 and out[0].startswith("MISS") and "in its paragraphs" in out[0], (x, out)
    for x in ("It opens at 8:30 am, and I'd go.", "Alta needs a [parking reservation](https://reserve.altaparking.com), so look at 3 pm; you get it back.", "What I'd be going for is Sunday: colder snow."):
        assert ask(": WATCH", "", talk.replace("Warm at home.", x)) == [], x
    assert ask(": SKIP") == ask("", "Ruled out. ") == ask("", day="2027-01-12") == [], "a SKIP, one he ruled out, one that is over"
    assert ask("", day="2027-01-11") and ask("", day="2027-01-11", pm=True) == []
    assert near(head.replace("Tier 2", "Tier 3").format("", "", ""), "2026-12-27", cases=True) == []
    # its own call, in the bold, is what closes it: another window's call in the words changes nothing, a SKIP said only there is by hand
    assert ask(": SKIP", "New Year's stays a WATCH. ") == []
    assert ask(": WATCH", "Christmas was a SKIP. ")[0].startswith("MISS") and ask("", "SKIP for now. ")[0].startswith("CHECK BY HAND")
    two = lambda said: [x[:4] for x in near(NEW_YEAR.replace("**In your", said + "**In your"), "2026-12-27", cases=True) if "open Tier 1-2 window" in x]  # noqa: E731
    assert two("I've ruled out Jackson. ") == two("You ruled Jackson out. ") == two("Ruled out Utah. ") == ["MISS"]
    assert two("Ruled out Alta and Jackson. ") == [] and ask("", "Snow is late, you've ruled it out. ") == ask("", "You ruled out Alta. ") == []
    for x in ("Not ruled out. ", "You ruled out Friday. ", "If you ruled it out, say so. "):
        assert [y[:5] for y in ask("", x)] == ["CHECK"], x
    # another storm's GO in the paragraphs is no call here; a bed to hold in them still asks for one
    no_call = lambda out: [x for x in out if "no GO, WATCH or SKIP" in x]  # noqa: E731
    assert no_call(near(NEW_YEAR.rstrip().replace("**In your shoes:** ", "") + talk, "2026-12-26"))[0].startswith("MISS")
    bed = "- **Jan 9–11 · Alta (Tier 2){}.** ~5\" at Alta." + talk + " A bed that cancels free is worth holding now.\n"
    assert no_call(near(bed.format(""), "2027-01-04"))[0].startswith("MISS") and no_call(near(bed.format(": WATCH"), "2027-01-04")) == [] == no_call(near(bed.format(""), "2027-01-02"))
    log = call_row(a="2027-01-09", b="2027-01-11")
    assert said(": WATCH", "", talk, log=log) == []
    other = said(": WATCH", "", talk.replace("GO", "SKIP"))                                             # the calls check reads this trip's call alone
    assert len(other) == 1 and other[0].startswith("MISS") and "no live/decisions.csv row says so" in other[0], other
    # in the whole check, every update: another storm's inches in the paragraphs are asked about, never a MISS; the same words on the bullet's line are
    for files, k in ((Q, {}), (QMID, dict(mid=True)), (QPM, dict(pm=True))):
        lone("with no paragraphs under its bullet", (S, TALK, ""), files=files, **k)
        lone('CHECK BY HAND: "Ahead", Jan 2–3 · Jackson (Tier 2): WATCH\'s 3" (Winter Park)', (S, "Warm at home.", 'Warm. Winter Park gets 3".'), files=files, **k)
        lone('MISS: "Ahead", Jan 2–3 · Jackson (Tier 2): WATCH says 3" for Winter Park', (S, TALK, ' Winter Park gets 3".' + TALK), files=files, **k)
        # our storm at home on its mornings, logged overnight or before: asked at each, paragraphs left standing or not
        home = f"2026-12-27,STORM,2027-01-01,2027-01-02,7,system,,3,12,2027-01-02,2027-01-03,{M},m/pm@17:20\n"
        asked = [x for x in nobrief({**files, F: files[F] + home}, (S, "Warm at home.", "Warm."), **k) if "never name Colorado" in x]
        assert len(asked) == 1 and '7" at Steamboat' in asked[0], (k, asked)


def test_a_second_opinion_under_an_open_trip():
    head = '- **Jan 9–11 · Alta (Tier 2): WATCH.** ~5" at Alta. Decide Wednesday 1/6.\n\n  I\'d wait.\n\n  Warm at home.'
    said = "\n\n  **Second opinion: big, not good.** Cover the inches and little is left.\n\n  It has to turn cold by Saturday."
    row = 'before,trip,2027-01-03 14:10,Alta,2027-01-09,2027-01-11,the cold comes in on time,"Big, not good",30,,,,,,m/pm,2027-01-06 20:00,\n'
    ask = lambda bullet, looks=row, day="2027-01-04", **k: [x for x in near(bullet + "\n", day, cases=True, looks=looks, **k) if "second opinion" in x or "paragraph" in x]  # noqa: E731
    assert ask(head + said) == ask(head + said, pm=True) == ask(head + said, day="2027-01-10") == [], "not counted among the trip's own two to five, nor its bold a label"
    assert ask(head) == [], "logged, and taken out since: he settled it"
    five = "\n\n  More." * 3
    assert ask(head + five + said) == [] and "with 6 paragraphs" in ask(head + five + "\n\n  More." + said)[0]
    assert ask(head.replace("I'd wait.\n\n  ", "") + said)[0].count("with 1 paragraph under") == 1, "it doesn't stand in for the trip's own words"
    for old, new, words in (("big, not good", "skip it", 'answers "skip it"'), ("big, not good", "yes, it’s good", "is not the last `trip` row"), ("little is left.", "**little** is left.", "a label, bold"), ("little is left.", "it's a SKIP.", "GO, WATCH or SKIP"),
                            ("little is left.", "little is left. " + "More. " * 200, "words; two or three"), ("It has to turn", "One.\n\n  Two.\n\n  Three.\n\n  It has to turn", "5 paragraphs")):
        out = ask(head + said.replace(old, new))
        assert len(out) == 1 and out[0].startswith("MISS") and words in out[0], (new[:30], out)
    assert "is 1 paragraphs" in ask(head + said.split("\n\n  It has")[0])[0], "one paragraph is too few"
    for looks in ("", row.replace("Alta", "Jackson"), row.replace("2027-01-09,2027-01-11", "2027-01-16,2027-01-18")):
        assert "is not the last `trip` row" in ask(head + said, looks)[0]
    assert ask(head + said.replace("big, not good", "yes, it's good"), row + row.replace("03 14:10", "04 04:30").replace("Big, not good", "Yes, it's good")) == [], "a second look's answer is the one that counts"
    # the test it named: asked by hand once it can be read, until its sentence is there or he has had to decide
    test = row.replace("20:00,\n", "20:00,,the European average at 15 inches or more,2027-01-05 13:20\n")
    asked = lambda said, day: [x for x in ask(head + said, test, day) if "its test could be read" in x]  # noqa: E731  (near()'s clock: 18:00)
    assert asked(said, "2027-01-04") == asked(said, "2027-01-07") == [] and len(asked(said, "2027-01-05")) == len(asked(said, "2027-01-06")) == 1
    assert asked(said.replace("by Saturday.", "by Saturday. The European came in at 13, short of the 15 that would turn me, so this stands."), "2027-01-06") == []
    # none, and none logged: asked by hand from three days before he decides, or five before the first ski day when no day is said
    due = lambda *x, **k: [y[:13] for y in ask(*x, **k)]  # noqa: E731
    assert due(head, "", "2027-01-02") == [] and due(head, "", "2027-01-03") == due(head, "", "2027-01-08") == ["CHECK BY HAND"]
    plain = head.replace(" Decide Wednesday 1/6.", "")
    assert due(plain, "", "2027-01-03") == [] and due(plain, "", "2027-01-04") == ["CHECK BY HAND"] and due(plain, "", "2027-01-09") == []
    assert due(plain.replace("WATCH", "SKIP"), "", "2027-01-04") == ["CHECK BY HAND"] and due(plain.replace("Tier 2", "Tier 3"), "", "2027-01-04") == [] == due(head.replace("Jan 9–11", "Dec 30–31").replace("1/6", "12/28"), "", "2026-12-28")


def test_a_second_opinion_on_a_trip_called_off():
    skip = '- **Jan 9–11 · Alta (Tier 2): SKIP.** ~5" at Alta. The trip is saved.'
    said = "\n\n  **Second opinion: big, not good.** Cover the inches and little is left.\n\n  It has to turn cold by Saturday."
    row = 'before,trip,2027-01-04 14:10,Alta,2027-01-09,2027-01-11,the cold comes in on time,"Big, not good",30,,,,,,m/pm,2027-01-06 20:00,\n'
    was, off = (call_row(a="2027-01-09", b="2027-01-11", tier=2, call=c).replace("2026-12-25", d) for c, d in (("WATCH", "2027-01-03"), ("SKIP", "2027-01-04")))
    ask = lambda bullet, looks=row, day="2027-01-04", log=was + off: [x for x in near(bullet + "\n", day, cases=True, looks=looks, log=log) if "second opinion" in x]  # noqa: E731
    assert ask(skip + said) == ask(skip + said, day="2027-01-06") == [], "it stays while he still has to decide"
    assert [x[:4] for x in ask(skip + said, day="2027-01-07")] == ["MISS"] and "past the day to decide" in ask(skip + said, day="2027-01-07")[0]
    assert "is not the last `trip` row" in ask(skip + said, "")[0] and "a label, bold" in ask(skip + said.replace("little", "**little**"))[0]
    assert ask(skip) == [], "written, and taken out since"
    assert [x[:13] for x in ask(skip, "")] == ["CHECK BY HAND"] and "is he still considering it" in ask(skip, "")[0]
    assert ask(skip, "", day="2027-01-03") == ask(skip.replace("The trip is saved.", "You've ruled it out."), "") == ask(skip.replace("Tier 2", "Tier 3"), "") == [], "six days ahead, one he ruled out, a day trip"
    late = row.replace("2027-01-06 20:00", "2027-01-09 06:00")
    import considering as cs
    keep, cs.table = cs.table, lambda path: [dict(zip(cs.COLUMNS.split(","), ("2027-01-03 12:20", "2027-01-09", "2027-01-11", "no", "")))]
    assert ask(skip, "") == ask(skip.replace("SKIP", "WATCH"), "", log=was) == [], "he said he isn't considering it"
    cs.table = keep
    assert ask(skip + said, late, day="2027-01-09") == [] and [x[:4] for x in ask(skip + said, late, day="2027-01-10")] == ["MISS"], "he decides on the first ski day itself"


def test_the_model_trip_passes_its_own_check():
    """SCAN.md's sample trip, under a bullet with a bed and parking: no label, nothing in bold, two to five paragraphs."""
    scan = (bc.HERE / "SCAN.md").read_text(encoding="utf-8")
    model = re.findall(r"(?m)^> (.+)", scan[scan.index("\n**A trip**"):scan.index("### Write step 1:")])
    park = re.search(r'For Jan 15–18: "(Alta needs .+?)" A second', scan)[1]
    bullet = "- **Thu 12/31 – Sun 1/3 · Alta (Tier 1): WATCH.** Snow. Decide Monday 12/28." + "".join(f"\n\n  {x}" for x in [*model, park]) + "\n"
    assert len(model) == 4 and near(bullet, "2026-12-27", cases=True, log=call_row()) == [], near(bullet, "2026-12-27", cases=True, log=call_row())


def test_the_long_range_and_model_sections_are_told_without_labels():
    """SCAN.md asks for the voice in each, and hands the writer no bold opener to copy."""
    scan = (bc.HERE / "SCAN.md").read_text(encoding="utf-8")
    for a, b in (("**Long range, its shape.**", "**Past day 15,**"), ("**AI and regular European:**", "**Next 15 days**"), ("**Next 15 days**", "**Past day 8**")):
        part = scan[scan.index("\n" + a) + 1 + len(a):scan.index("\n" + b)]
        assert "[the voice](#the-voice)" in part and "**" not in part, a


def test_the_hold_out_sentence_is_not_printed():
    import hold_out as ho
    says = [ho.sentence(bc.dt.date(2027, 1, 2), left) for left in (1, 2, 3)] + ['With two trips left, past winters say to wait for a forecast of about 23" in three mornings.']
    for files, k in ((Q, {}), (QMID, dict(mid=True)), (QPM, dict(pm=True))):
        for say in says:
            out = [x for x in nobrief(files, (S, "Warm at home.", "Warm at home. " + say), **k) if x.startswith("MISS")]
            assert len(out) == 1 and "weighed, not printed" in out[0], (say, out)
    assert nobrief(Q, (S, "Warm at home.", "It looks colder and calmer, which skied a little better in past winters, though that could be luck. I'm holding out for colder air.")) == []


def test_a_state_left_out_of_a_two_state_trip():
    alta = NEW_YEAR.replace("Alta, or Jackson (Tier 1 heads-up).", "Alta (Tier 1): GO.")
    was = call_row() + call_row("Jackson", "JHRV")
    go = was + call_row(call="GO")
    out = near(alta, log=go)
    assert len(out) == 1 and out[0].startswith("CHECK BY HAND") and "still has WATCH for Jackson 2026-12-31..2027-01-03" in out[0], out
    assert near(alta, log=go + call_row("Jackson", "JHRV", "SKIP")) == []                               # closed
    assert len(near(alta, log=go + call_row("Jackson", "JHRV", "SKIP", b="2027-01-02"))) == 1           # one day left over
    assert near(alta + "- **Jan 1–3 · Jackson (Tier 1): WATCH.** Its own trip.\n", log=go) == []         # listed in its own right
    assert near(alta, log=call_row(call="GO") + call_row("Jackson", "JHRV", a="2027-01-05", b="2027-01-06")) == []      # another window
    assert near(alta, log=call_row(call="GO") + call_row("Colorado", "STORM", tier=3)) == []            # a day trip
    assert sum("still has WATCH for Jackson" in x for x in near(alta.replace("GO", "SKIP"), log=was)) == 1


def test_near_trip_window_with_a_call():
    said, one_state = NEW_YEAR.replace("heads-up).", "heads-up): WATCH."), NEW_YEAR.replace("Alta, or Jackson (Tier 1 heads-up).", "Alta (Tier 1): WATCH.")
    both = call_row() + call_row("Jackson", "JHRV")
    assert near(one_state, log=call_row()) == near(said, log=both) == []
    assert "says WATCH for Utah 2026-12-31..2027-01-03, no live/decisions.csv row says so" in near(one_state)[0]
    assert near(said)[0].startswith('MISS: "Ahead" says WATCH for Utah and Jackson') and len(near(said)) == 1
    out = near(said, log=call_row())
    assert len(out) == 1 and out[0].startswith("CHECK BY HAND") and "has no WATCH row for Jackson" in out[0], out
    out = near(said, log=call_row() + call_row("Jackson", "JHRV", b="2027-01-02"))
    assert len(out) == 1 and "for Jackson 2026-12-31..2027-01-03, live/decisions.csv holds only some" in out[0], out
    # and in the whole check, both updates
    lone('MISS: "Ahead" "Jan 2–3 · Jackson (Tier 2)": first ski day 2027-01-02, 5 day(s) away', (S, "(Tier 2): WATCH.** Well", "(Tier 2).** Decide Thursday. Well"))
    lone('MISS: "Ahead" "Jan 2–3 · Jackson (Tier 2)"', (S, "(Tier 2): WATCH.** Well", "(Tier 2).** Decide Thursday. Well"), files=QPM, pm=True)


def test_a_weekday_that_is_not_its_dates():
    slips = lambda t: bc.weekday_slips(t, dt.date(2026, 12, 26))  # noqa: E731
    assert slips("Best on Monday, January 3. And **Sat 1/3**, Sat, January 3rd") == ['"Monday, January 3" is a Sunday', '"Sat 1/3" is a Sunday', '"Sat, January 3rd" is a Sunday']
    for fine in ("Tue-Wed 12/22-23", "Tue + Wed 12/22", "Saturday and Sunday, January 2 and 3", "Thu 12/31 – Sun 1/3", "Sun night 12/21", "It snows Friday. Dec 30 is dry",
                 "best on Friday\n\nDec 30 is dry", "Sat Dec 19, 2020", "Sun 2/3 of members", 'Wed 1/2" of water', "by Sat, 3/4 of the runs", "Sun 2/3 chance"):
        assert slips(fine) == [], fine
    lone('MISS: the words say "Monday, December 30" is a Wednesday', (S, "Wednesday is sunny, Saturday cloudy", "Monday, December 30 is sunny, Saturday cloudy"))
    lone('MISS: the words say "Saturday, January 3" is a Sunday', (V, "# Overview\n", "# Overview\n## AI and regular European (2026-12-28, run 2026-12-28T00:00Z)\nTo Saturday, January 3.\n"))


def test_deepest_base_of_the_winter():
    base = lambda *b: ("live/reported.csv", "since_close\n", "since_close\n" + "".join(f"2026-12-{27 + n},alta,0,reported,{x},,,,,,,\n" for n, x in enumerate(b)))  # noqa: E731
    said = (S, "Firm.", "Season: Alta's deepest base of the winter so far.")
    lone('MISS: "deepest base of the winter" for Alta: live/reported.csv has 61" on 2026-12-28 and 66" on 2026-12-27', said, base(66, 61))
    assert nobrief(Q, said, base(61, 66)) == [] == nobrief(Q, (S, "Firm.", "Alta has the deepest base around."), base(66, 61))
    lone("CHECK BY HAND", (S, "Firm.", "No longer Alta's deepest base of the winter."), base(66, 61))
    lone("CHECK BY HAND", (S, "Firm.", "Alta's 66\" is still its deepest base of the winter."), base(66, 61))
    lone("no resort named", (S, "Firm.", "The deepest base of the winter."), base(66, 61))


def test_our_amounts_beside_the_models():
    def told(text):
        return V, "# Overview\n", f"# Overview\n## Next 15 days (2026-12-28, run 2026-12-28T00:00Z)\nThe European has 14\" at Winter Park. {text}\n"
    assert nobrief(Q, told('Go by our 9" at Winter Park, not the chart\'s 14". One reason our number stays below the European\'s 14".')) == []
    assert nobrief(Q, told('It is under our 12" bar for a trip, and past our 30" mark.')) == []
    lone("none of our newest rows has it", told('Go by our 9" and 26" at Winter Park.'))
    lone("none of our newest rows has it", told('Our 40" at Winter Park stands.'))
    lone("none of our newest rows has it", told('One reason our first half stays at 14".'))
    lone("CHECK BY HAND", told('Down from our earlier 14" at Winter Park.'))


def test_the_days_each_paragraph_covers():
    head = "## Overall (2026-12-28)\nWords."
    def told(*lines):  # noqa: E306
        return V, head, "## Overall (2026-12-28)\n" + "\n\n".join(f"<!-- days: {x} -->\nWords." for x in lines)
    fine = "2026-12-26 to 2026-12-27", "2026-12-28 to 2026-12-29", "2026-12-30 to 2027-01-01", "2027-01-02 to 2027-01-12", "2027-01-02 to 2027-01-03; hangs on"
    assert nobrief(Q, told(*fine)) == [] == nobrief(Q, told(*fine[:2], *fine[4:], *fine[2:4]))
    lone("can't be read", told("2026-12-28 to 2026-12-32"))
    lone("can't be read", told("2026-12-29 to 2026-12-28"))
    lone("can't be read", told("Monday to Tuesday"))
    lone("can't be read", (V, head, "## Overall (2026-12-28)\nWords <!-- days: 2026-12-28 to 2026-12-29\nand more."))
    lone("What changed: ", (V, "## What changed (2026-12-28)\nWords.", "## What changed (2026-12-28)\nWords <!-- days: 2026-12-28 to 2026-12-29\nand more."))
    lone("follows one that ends 2026-12-29", told(fine[1], "2026-12-29 to 2027-01-01"))
    lone("follows one that ends 2026-12-29", told(fine[1], "2026-12-31 to 2027-01-01"))
    lone("follows one that ends 2027-01-01", told(fine[2], fine[1]))
    lone("more than 15 days", told("2026-12-28 to 2027-01-13"))
    shows = "2026-12-28 to 2026-12-29; show: snow, days, amounts, timing"
    assert nobrief(Q, told(shows)) == []
    lone("one map and at most three charts", told(shows + ", size"))
    lone("one map and at most three charts", told("2026-12-28 to 2026-12-29; show: snow, models, runs"))
    lone("which is no map or chart the app has", told("2026-12-28 to 2026-12-29; show: snow, violin"))
    lone('more than one card "hangs on"', told(fine[2], fine[4], fine[4]))
    lone("more than 15 days", told("2025-12-28 to 2026-12-28"))
    assert nobrief(Q, told("2026-12-28 to 2027-01-12")) == []
    # none at all, and forecasters with no name: asked about once the rule is on, at a main update
    who = V, "## What changed (2026-12-28)\nWords.", "## What changed (2026-12-28)\nBoth Utah forecasters lean south."
    assert nobrief(Q, who) == []
    link = V, "lean south.", "lean south ([the post](https://opensnow.com/x))."
    office = V, "Both Utah forecasters lean south.", "Salt Lake's forecasters came up."
    with mock.patch.object(bc, "DAYS_FROM", "2026-12-28"):
        lone("CHECK BY HAND: Overall has no days line")
        lone("CHECK BY HAND: What changed says \"forecasters\"", told(*fine), who)
        assert nobrief(Q, told(*fine), who, link) == [] == nobrief(Q, told(*fine), who, office)
        assert not [x for x in short(edits=[(S, "I'm at 10", "I'm at 11")]) if "days line" in x], "a short update keeps the words it found"
    assert any("can't be read" in x for x in short(edits=[(V, "## Overall (2026-12-28, afternoon)\n", "## Overall (2026-12-28, afternoon)\n<!-- days: x -->\nNew. ")]))


def test_the_headline_opens_with_a_short_title():
    old = re.search(r"(?m)^## Headline \(2026-12-28\)\n.+", Q[V])[0]
    head = lambda x: (V, old, "## Headline (2026-12-28)\n" + x)  # noqa: E731
    long = "California takes the brunt again from midweek while the Rockies get a quiet Tuesday."
    assert nobrief(Q, head(long)) == [], "not before the rule"
    with mock.patch.object(bc, "TITLE_FROM", "2026-12-28"):
        lone("its first sentence is 83 characters", head(long))
        lone("its first sentence is 3 characters", head("Jan. 2 is the storm to watch at Alta. More after it."))
        assert nobrief(Q, head(f"Dense snow Wednesday, a colder storm Saturday. {long}")) == []
    titles = re.findall(r"(?m)^\| (?:Two storms|A quiet week|A big one|Snowing now)[^|]*\| ([^|]+)\. \|", (bc.HERE / "SCAN.md").read_text(encoding="utf-8"))
    assert len(titles) == 4 and all(25 <= len(x) <= 45 for x in titles), [(len(x), x) for x in titles]


def test_the_model_overall_follows_its_own_days_rule():
    """SCAN.md's sample Overall: each paragraph its days, as the rule under "Overall, its shape" has them."""
    scan = (bc.HERE / "SCAN.md").read_text(encoding="utf-8")
    model = re.sub(r"(?m)^> ?", "", scan[scan.index("> <!-- days: ", scan.index("\n**Overall** (")):scan.index("\n**What changed**")])
    model = re.sub(r"(?m)^(?!<!--).+", "Words.", model)         # its own amounts are December 26's
    out = nobrief(Q, (V, "## Overall (2026-12-28)\nWords.", "## Overall (2026-12-28)\n" + model))
    assert model.count("<!-- days: ") == 4 == model.count("; show: ") and out == [], out


def test_a_lows_track_names_no_mountain():
    say = lambda x: (S, "Warm at home.", f"Warm at home. {x}")  # noqa: E731
    for x in ("Over Nebraska and it wraps snow back into Steamboat and Winter Park, across Texas and they get much less.",      # as printed, Dec 27 and 28 2026
              "My read is that the northern half of that track wraps snow back into Winter Park and Steamboat.",
              "Most American ones take it across the Texas Panhandle, which leaves I-70 with little.",
              "The catch is the low's track: too far south and I-70 gets little.", "A low over Nebraska means a big day at Winter Park.",
              "If the low takes the northern route, Steamboat gets more.", "If the low passes north, Vail gets hammered."):
        lone("names no mountain", say(x))
    scan = (bc.HERE / "SCAN.md").read_text(encoding="utf-8")
    sample = re.search(r'\(how it talks, never its facts\): "(.+?)"\n', scan)[1]
    for x in (sample, "The models are split on where that low goes next, over Nebraska or across Texas.", "The low's track doesn't tell me whether Winter Park gets more than Copper.",
              "A trough that tracks north in one piece would hand Jackson more of the colder wave.", "Steamboat gets more than I-70 on Tuesday."):
        assert nobrief(Q, say(x)) == [], (x, nobrief(Q, say(x)))


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
