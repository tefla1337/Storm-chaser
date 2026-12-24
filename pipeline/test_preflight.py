#!/usr/bin/env python3
"""Tests for preflight.py, and for the rule it stands on: a code test never reads a file the daily runs rewrite.
Run: python3 pipeline/test_preflight.py   (no network, no pytest)

The sample, pipeline/fixtures/day/, is live/ and TODO.md as committed on Dec 23 2026 (6669a28), whose radar holds the "Chrome check"
bullet that turned every pull request red that day. Cut down: the last 40 expert rows, five briefs, three storm logs (front matter; of
the scored one also its score), two rule cards and the chase rules' line of inches. The other tests read it too. Never "refresh" it
from today's files: add a line that broke something as a case here instead."""
import contextlib
import datetime as dt
import io
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight as pf  # noqa: E402
import save_update as su  # noqa: E402

DAY = HERE / "fixtures" / "day"
NOW = dt.datetime(2026, 12, 23, 18, tzinfo=dt.timezone.utc)
BRIEF, F, D, T, R, X, O = ("live/briefs/2026-12-23.md", "live/forecasts.csv", "live/decisions.csv", "live/timing.csv", "live/reported.csv",
                           "live/experts.csv", "live/overview.md")
KEPT = "live/updates/2026-12-23-1034.json"
ODD = next(x for x in (DAY / BRIEF).read_text(encoding="utf-8").splitlines() if x.startswith("- **Chrome check:**"))
HELD = next(x for x in re.split(r"(?<=\.) ", (DAY / BRIEF).read_text(encoding="utf-8")) if pf.looks(x))     # the sample's one sentence that personal() would name


def sample(t):
    """A copy of the sample to change, with one kept update and without the brief's one line on a room."""
    main = pathlib.Path(t) / "main"
    shutil.copytree(DAY, main)
    (main / BRIEF).write_text((main / BRIEF).read_text(encoding="utf-8").replace(HELD, ""), encoding="utf-8")
    (main / KEPT).parent.mkdir()
    (main / KEPT).write_text(json.dumps({k: {} for k in su.PARTS} | {"at": "2026-12-23T17:34Z"}), encoding="utf-8")
    return main


def run(*edits, now=NOW):
    """problems() on the sample with the odd bullet out, after (file, old, new) edits; old None appends."""
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        for f, old, new in ((BRIEF, ODD + "\n", ""), *edits):
            s = (main / f).read_text(encoding="utf-8")
            assert old is None or old in s, (f, old)
            (main / f).write_text(s + new if old is None else s.replace(old, new, 1), encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()):
            return pf.problems(main, now)


def last(f):
    """(number, text) of a sample file's last line."""
    xs = (DAY / f).read_text(encoding="utf-8").splitlines()
    return len(xs), xs[-1]


def one(words, *edits, f=None, n=None):
    """Some problem names this file (and line) and says these words."""
    out = run(*edits)
    f = f or edits[0][0]
    want = f + (f" line {n}:" if n else "")
    assert any(want in x and words in x for x in out), (want, words, out)
    return out


def test_a_stake_reading_is_a_range_or_says_why_not():
    row = "2026-12-24,copper,03:38,{},about 4:30 am Dec 23,early/5am,{}\n"
    f = "live/stakes.csv"
    for good in (row.format("5,6", ""), row.format(",", "dark")):
        assert run((f, None, good)) == [], run((f, None, good))
    for bad in (row.format("6,5", ""), row.format("5,", ""), row.format(",", "")):
        one("low first", (f, None, bad))
    one("not a number", (f, None, row.format("5-6,7", "")))
    one("whole inches", (f, None, row.format("5.5,7", "")))
    one("resort", (f, None, row.format("5,6", "").replace("copper", "coper")))


def test_a_good_day_passes_and_an_odd_bullet_is_named():
    with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network")):
        assert run() == [], run()
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        assert pf.problems(main, NOW) == [], "written before this check, and that brief is not edited"
        new = (main / BRIEF).rename(main / BRIEF.replace("23.md", "24.md"))
        out = pf.problems(main, NOW)
    assert len(out) == 1 and new.name in out[0] and "Chrome check" in out[0] and "write it `- **" in out[0] and "Data gaps" in out[0], out


def test_any_later_day_reads_the_same():
    for now in ("2027-02-10T18:00Z", "2027-07-15T18:00Z"):
        assert run(now=pf.ad.when(now)) == [], now


def test_radar():
    at = "- **Sat 12/26 · Steamboat (Tier 3): possible soft refresh**"
    whole = (DAY / BRIEF).read_text(encoding="utf-8").replace(ODD + "\n", "").replace(HELD, "").split("## On the radar\n")[1].split("\n## ")[0].split("\n---")[0]
    assert run((BRIEF, whole, "- Nothing ahead.\n")) == [], "a quiet day, as the assembled brief writes it"
    one("Dec 24: dry", (BRIEF, at, "- **Dec 24: dry.** Ridge.\n" + at))
    one("words before the first bullet", (BRIEF, at, "A note.\n" + at), (BRIEF, "## On the radar\n", "## On the radar\nTwo things.\n"))
    one("a paragraph after the bullet", (BRIEF, at, "- **Fri 12/25 · Utah:** dry.\n\nAnd a thought.\n\n" + at))
    one("missing or empty", (BRIEF, "## On the radar", "## Radar"))
    real = pf.ad.radar
    with mock.patch.object(pf.ad, "radar", lambda t: [{**r, "text": ""} for r in real(t)]):       # a reader that drops words
        assert any("the app would lose" in x for x in run())


STATES = """## Colorado (2026-12-23)
### Next ski day (Thu 12/24)
Copper.
### Ahead
- **Sat 12/26 · Steamboat (Tier 3): WATCH.** A refresh.
### Why
A ridge.
## Utah (2026-12-23)
### Why
Dry.
## Wyoming (2026-12-23)
### Ahead
- **Fri 12/25 to Sun 12/27 · Jackson (Tier 2): SKIP.** Small.
## Notes (2026-12-23)
Every feed read.
"""


def with_states(text, *edits, now=NOW):
    """run(), with this text in live/states.md."""
    real = pf.problems

    def put(main, now):
        (main / "live" / "states.md").write_text(text, encoding="utf-8")
        return real(main, now)
    with mock.patch.object(pf, "problems", put):
        return run(*edits, now=now)


def test_states():
    assert with_states(STATES) == [], with_states(STATES)
    assert with_states(STATES.replace("(2026-12-23)", "(2026-12-23, afternoon)")) == []
    bad = lambda old, new: [x for x in with_states(STATES.replace(old, new, 1)) if x.startswith("live/states.md")]  # noqa: E731
    for old, new, words in (("- **Sat 12/26 · Steamboat (Tier 3): WATCH.**", "- **Chrome check:**", "Colorado, \"Ahead\": the bullet"),
                            ("- **Fri 12/25 to", "**Fri 12/25 to", "Wyoming, \"Ahead\": words before the first bullet"),
                            ("## Utah (2026-12-23)", "## Utah (12/23)", "can't place 'Utah (12/23)'"),
                            ("## Utah (2026-12-23)", "## Utah (2026-12-23, pm)", "can't place 'Utah (2026-12-23, pm)'"),
                            ("## Utah (2026-12-23)\n### Why\nDry.\n", "", "its sections are Colorado, Wyoming, Notes"),
                            ("## Notes (2026-12-23)\nEvery feed read.\n", "", "its sections are Colorado, Utah, Wyoming;")):
        out = bad(old, new)
        assert len(out) == 1 and words in out[0], (words, out)
    notes = "## Notes (2026-12-23)\nEvery feed read.\n"
    out = [x for x in with_states(notes + STATES.replace(notes, "")) if "in that order" in x]
    assert len(out) == 1 and "Notes, Colorado" in out[0], out
    assert not any("live/overview.md" in x for x in with_states(STATES.replace("## Utah (2026-12-23)", "## Utah (12/23)"))), "named once, in its own file"


def test_kept_updates():
    one("can't be read", (KEPT, "{", ""))
    one("can't be read", (KEPT, '"calls"', '"cals"'))
    old = KEPT.replace("12-23-1034", "12-01-1000")              # further back than the app looks
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        for n in range(8):
            shutil.copy(main / KEPT, main / KEPT.replace("1034", f"110{n}"))
        (main / old).write_text("<<<<<<< HEAD", encoding="utf-8")
        assert [x.split(":")[0] for x in pf.problems(main, NOW)] == [old]
        shutil.rmtree(main / "live" / "updates")
        assert [x.split(":")[0] for x in pf.problems(main, NOW)] == ["live/updates"]


def test_the_brief_is_checked_until_it_stops():
    lead, odd = (BRIEF, "**", ""), (BRIEF, "## On the radar\n", "## On the radar\nA note.\n")
    same, later = with_states(STATES, lead, odd), with_states(STATES.replace("2026-12-23", "2026-12-24"), lead, odd, now=NOW + dt.timedelta(days=1))
    assert len([x for x in same if x.startswith(BRIEF)]) == 2, same
    assert later == [], later
    # an update that dated only the overview: the states are named, and no brief, least of all one of today that nobody wrote
    half = with_states(STATES, lead, odd, (O, "## Overall (2026-12-23)", "## Overall (2026-12-24)"), now=NOW + dt.timedelta(days=1))
    assert any(x.startswith("live/states.md") for x in half) and not any("live/briefs/" in x for x in half), half


def test_forecasts():
    n, row = last(F)
    cells = row.split(",")
    put = lambda i, v: (F, None, ",".join(cells[:i] + [v] + cells[i + 1:]) + "\n")  # noqa: E731
    assert run(put(0, cells[0])) == [], "the row itself is good"
    for i, bad, words in ((0, "12/23/26", "issued '12/23/26'"), (1, "WINTERPARK", "unknown site"), (9, "sytem", "unknown source"), (4, "0.3in", "water_ml"),
                          (7, '9 in', "snow_ml '9 in' is not a number"), (18, "9", "method"), (19, "opus", "writer"), (13, "2027-02-30", "snow_from")):
        one(words, put(i, bad), n=n + 1)
    one("no water_ml on one of our rows", (F, None, "2026-12-23,CLN,2026-12-24,2026-12-24,,0.1,0.2,3,low,system,x,1,5,2026-12-24,2026-12-24,,,,m9,opus-5.5/scan\n"), n=n + 1)
    one("fields, want 20", (F, None, row + ",x\n"), n=n + 1)
    one("fields, want 20", (F, None, ",".join(cells[:15] + cells[18:]) + "\n"), n=n + 1)     # the three empty pw fields left out
    one("the header must be exactly", (F, ",method,writer", ",writer,method"))
    one("no longer matches its own note", (F, "; steps ", "; steps 9.9 "))
    one("no longer pair up", (F, "; rebuilt ", "; re-built "))


def test_a_label_the_scorer_refuses_is_named_the_day_it_is_written():
    n, row = last(F)
    put = lambda run: (F, None, row.rpartition("/")[0] + f"/{run}\n") if "/" in row.rpartition(",")[2] else (F, None, row.rpartition(",")[0] + f",opus-5.6/{run}\n")  # noqa: E731

    def says(run_, start=None, now=NOW):
        with mock.patch.object(pf.sf, "STANDING_START", start):
            return [x for x in run(put(run_), now=now) if "never grade" in x]
    day = dt.date(2026, 12, 23)
    assert row.startswith("2026-12-23,")
    for label, end in (("am@10:02", "end it /scan "), ("pm@17:21", "end it /afternoon "), ("am", "end it /scan ")):
        out = says(label)
        assert len(out) == 1 and f"{F} line {n + 1}:" in out[0] and end in out[0] and f"ends /{label} and STANDING_START" in out[0] and "is not set" in out[0], out
        assert "is 2026-12-24" in says(label, day + dt.timedelta(1))[0], "dated before the start"
        assert says(label, day) == [], "graded from the start on"
    for good in ("scan", "afternoon", "chat@12:00"):
        assert says(good) == [], good
    for start in (None, day):
        assert "take the row out" in says("5am@03:50", start)[0], "no amount from the early check is ever graded"
    # still this update after midnight; from the next day on it is the scorecard's to list, and no later run turns red over it
    assert says("pm@17:21", now=pf.ad.when("2026-12-24T09:30Z")) and says("pm@17:21", now=pf.ad.when("2026-12-24T04:40Z"))
    assert says("pm@17:21", now=pf.ad.when("2026-12-24T17:00Z")) == []
    with mock.patch.object(pf.sf, "split_slips", lambda rows: (rows, [])):
        assert says("am@10:02") == [], "the scorer's own rule decides"


def test_decisions():
    n, row = last(D)
    good = "call,2026-12-23,10:30,Jackson,JHRV,,2026-12-31,2027-01-02,,WATCH,low,1,m9,opus-5.5/scan,,,,\n"
    assert run((D, None, good)) == []
    for old, new, words in (("10:30", "~10:30", "bad time"), ("WATCH", "MAYBE", "unknown call"), ("JHRV", "CLN", "is in Utah"), ("call,", "cal,", "kind 'cal'"),
                            ("low,1", "low,", "tier"), ("2027-01-02,,", "2026-12-30,,", "ski_from is after"), ("opus-5.5/scan,", "opus-5.5/scan, a note,", "19 fields")):
        one(words, (D, None, good.replace(old, new, 1)), n=n + 1)
    one("header", (D, "kind,issued", "issued,kind"))


def test_timing():
    n, _ = last(T)
    good = "2026-12-23,STORM,2026-12-26,2,2.5,1,0.5,HRRR 12z,m9,opus-5.5/scan\n"
    assert run((T, None, good)) == []
    for old, new in (("STORM", "SBT"), (",2,2.5", ",3,2.5"), ("2.5,1", "2.5,1\""), ("HRRR 12z", ""), ("2026-12-26", "2026-12-23")):
        one("refused", (T, None, good.replace(old, new, 1)), n=n + 1)
    one("not YYYY-MM-DD", (T, None, good.replace("2026-12-23", "Dec 23", 1)), n=n + 1)


def test_reported():
    n, _ = last(R)
    good = "2026-12-23,copper,7,reported,28,20,05:30,2026-12-23,,report,,3\n"
    assert run((R, None, good)) == []
    for old, new, words in ((",7,", ',7in,', "snow_24h '7in'"), ("copper", "coper", "unknown resort"), ("report,,3", "report,,8", "more than the 24 h"),
                            ("copper", "winterpark", "obs.json lists as read"), ("2026-12-23,c", "12/23,c", "morning"), ("report,,3", "report", "10 fields"),
                            (",,report", ",to fill snow_since_close,report", "must repeat every other value")):
        one(words, (R, None, good.replace(old, new, 1)), n=n + 1)
    one("result 'ok'", ("live/reported_check.csv", None, "2026-12-23,2026-12-23,copper,7,x,7,ok,m/scan,\n"))


def test_experts_and_overview():
    n, row = last(X)
    one("fields, want 24", (X, None, row + ",x\n"), n=n + 1)            # the row rules themselves: test_experts_log.py
    one("scan 'noon'", (X, None, row.replace(",afternoon,", ",noon,").replace(",morning,", ",noon,") + "\n"), n=n + 1)
    one("Outlok", (O, "## Overall", "## Outlok"))
    one("start the brief's first paragraph in bold", (BRIEF, "**", ""))
    one("nothing under", (BRIEF, "## The big picture", "## The pattern"))


def test_a_log_that_lost_its_rows_is_named():
    for f in (F, D, R, X, "live/reported_check.csv"):
        text = (DAY / f).read_text(encoding="utf-8")
        head = "".join(x for x in text.splitlines(True)[:next(i for i, x in enumerate(text.splitlines()) if not x.startswith("#")) + 1])
        one("no rows left", (f, text, head))
    text = (DAY / R).read_text(encoding="utf-8")
    one("no row has snow_since_close", (R, text, re.sub(r"(?m)^(2026-\S.*),[\d.]+$", r"\1,", text)))


def test_a_padded_value_is_named():
    """The app and the old checks take values as written: region ' colorado ' files a post under "big", not Colorado."""
    n, row = last(X)
    region = row.split(",")[pf.COLUMNS["experts"].index("region")]
    assert region in pf.REGIONS
    one(f"region ' {region} ' has a space", (X, None, row.replace(f",{region},", f", {region} ,", 1) + "\n"), n=n + 1)
    one("snow_ml ' 3' has a space", (F, None, "2026-12-23,CLN,2026-12-24,2026-12-24,0.1,0.1,0.2, 3,low,system,x,1,5,2026-12-24,2026-12-24,,,,m9,opus-5.5/scan\n"))
    assert run((X, None, row.replace(row.split(",")[-1], row.split(",")[-1] + " ") + "\n")) == [], "a note may end in a space"


# Every person, number and place of stay below is made up.
PRIVATE = {
    "an email address": ["Write to pat.sample@example.com first.", "a" * 70 + " pat@mail.example.com"],
    "a phone number": ["Call 303-555-0142.", "The desk is (307) 555-0142", "Text them at 303 555 0142", "+13035550142", "Ring +1 303 555 0142", "Reach me at 3035550142."],
    "a street address": ["Park at 1420 Sample Hollow Road.", "It is 118 N. Maple St, side door", "Apt 4B", "the door code is on the fridge", "PO Box 114", "it is in the lockbox"],
    "a confirmation number": ["Confirmation: QX7T2P", "reservation number is 88213", "booking #88213", "Conf #QX7T2P", "Conf. no. 884213", "record locator in the mail"],
    "a payment": ["4000 1234 5678 9010", "A free-cancel bed for Friday", "It cancels free until Sunday", "about $140 a night", "$99/nt at the inn", "You paid $310", "the deposit is $90", "a non-refundable rate"],
    "a flight": ["Your flight lands at 9 pm", "you fly Thursday", "Fly home Sunday", "we're flying into Boise", "Flying out Sunday, back Monday.", "on UA 1234"],
    "lodging": ["an Airbnb in town", "your room is ready", "check-in is 4 pm", "staying at the condo", "https://www.airbnb.com/rooms/1"],
    "a booking": ["The trip is booked.", "Book a room by Friday", "hold a cheap, quiet room", "a dog-friendly place", "your dinner reservation", "Cancel the room by Dec 27.",
                  "Keep the Victor room.", "The bed is still held for Jan 1.", "A room is held for New Year.", "We have a room for Dec 31 to Jan 3.",
                  # the second review: a person, nights or dates tied to it
                  "We booked the Old Mill lodge for Jan 2.", "Book the Birch Lodge by Friday", "You've booked the Cedar Hollow Inn.", "Pat booked the Birch Lodge for Jan 2-4.", "He booked the Birch for Friday.",
                  "Booked two nights at the Birch.", "They reserved three nights in Driggs.", "You're staying three nights in Victor.", "Two nights at the Birch Lodge, then home.", "The nights of Jan 3 and 4 are paid for.",
                  "We're booked at the Birch.", "Got a room in Sandy for two nights.", "I found us a cheap room", "We got a condo in Frisco.", "I reserved us a bunk in Jackson.", "We have a place to stay in Victor.",
                  "Staying with friends in Sandy.", "We're staying at the Birch Lodge.", "We check in to the Cedar Inn Thursday.", "The room at the Birch is paid for.", "The Birch Lodge is reserved for Jan 3 to 5.",
                  "The reservation can be cancelled until Jan 2.", "Your stay can be cancelled through Friday.", "Cancel the reservation by Friday.", "You can cancel until Jan 1."]}
SKI = ["The lodge stake reads 12\" and Interlodge ended at 9 am.", "The Alta Lodge side skis best.", "A flight to quality: north trees.", "Flight levels near 500 mb; the NASA snow-depth flight of Apr 19.",
       "SLC flight delays are likely.", "Paid parking is $30 and a parking reservation is needed.", "Reservations to park open Tuesday.", "The storm books a second round.", "By the book: cold, then deep.",
       "Snow levels staying at 7,000 ft; we're staying with 6\".", "I'm holding a 10\" call at the bowl.", "The crust will hold a slick bed surface for weeks.", "Winds deposit snow on east faces; a deposit of 4\".",
       "Check in after the 12z runs.", "Confirmation: NBM and HRRR agree.", "Heights 500-700 1000, runs 1200 1800 0000 0600.", "US 40 Berthoud Pass Road, SR 210 Canyon Road and Dec 26 Teton Pass Road are open.",
       "Since 2026 Teton Pass Road closes less.", "B6 335/155 rows.", "A suite of models; our suite agrees.", "Snow starts to fly Friday, flying in the wind.", "[Report](https://example.com/a/303-555-0142/x@y.com)", "a free day; cancel the WATCH",
       # the review of PR 215: figures of speech, research flights, crowds, roads and public phone lines
       "The pattern is booked for another round Sunday.", "Winter is booking a return trip.", "Book it: a cold trough lands Saturday.", "Lapse rates text book now.", "Booked-out parking: no booking needed for lifts.",
       "Your room to roam is on the back side.", "We hold a little room for more, some room in the range.", "Holding the lower-density beds of snow for Sunday.", "Hurricane Hunter flights and the NWS flight sampled the trough.",
       "Flurries will be flying into Utah by noon; the jet core flies to Wyoming.", "Denver airport flights may be delayed.", "UA 700 mb winds; AA 1200 guidance; B6 0012 run.", "Lodging sells out and the motels of Victor fill.",
       "Hotel rates aside, hotels are booked solid.", "Snowbird lodging guests are under Interlodge.", "Confirmation number one: the ECMWF trended wetter.", "The crust is non-refundable, as they say.",
       "Above 10500 Loveland Pass Road turns slick; 100 North Face Road.", "WY 390 Moose Wilson Road is icy.", "Unit 3 of the closures.", "The CAIC hotline (303) 555-0100 and CDOT's recorded line 303-555-0111.",
       "Check-out time for the storm is Sunday.", "If you're staying in Colorado, ski Copper.", "39.8868123456, -105.7625123456", "run 9876543210 of 2026122406, 1798765432",
       # the second review
       "Our flight-level winds say 45 kt; your flight level is 300 mb.", "That one is in the books; we have two storms in the books and a third due Friday.", "Slide at mile post 205 on WY 22; I-70 at exit 205, open by 9 am Jan 2.",
       "The Alta Lodge side and the Snowpine lift open at 9:15 Friday.", "We got a foot at the lodge stake on Friday.", "The low booked two nights of wind.", "Snowbird got two nights to refill.", "Alta booked 14\" at the lodge from Friday to Sunday.",
       "He booked 30 days there last winter.", "You booked your best day at Copper on Friday.", "We're booked for another round Sunday.", "We reserved judgment on Friday until the 12z run.", "Reserve Sunday for the Wildcat lift.",
       "Parking reservations can be cancelled until 6 am.", "Your parking reservation can be cancelled until midnight.", "Your reservation window for parking opens Tuesday.", "We're staying in the cold air through Saturday.", "Book the powder day Friday at Winter Park.",
       "The cold is locked in for two nights.", "Get a cabin seat on the tram early.", "A hotel-friendly storm.", "Room 100 percent saturated.", "Elevation 10500 Summit County Road 8 gets upslope.", "Stay inside the lodge until Interlodge lifts."]


def test_personal_words_are_told_from_ski_words():
    for kind, xs in PRIVATE.items():
        for x in xs:
            assert kind in pf.looks(x), (kind, x, pf.looks(x))
            assert kind in pf.looks('   "why": "Dry.\\n' + x.replace('"', '\\"') + '",'), ("in a kept update", x)
    for x in SKI:
        assert not pf.looks(x), (x, pf.looks(x))
    assert [k for k, _ in pf.PERSONAL] == list(PRIVATE), "every kind has its samples"


def test_a_very_long_line_is_read_fast():
    for x in ("x", "1", "a.", "x@", "we booked the old ", "two nights at the a "):
        t = time.perf_counter()
        pf.looks(x * (100_000 // len(x)))
        assert time.perf_counter() - t < 10, x          # 0.3 s; the email pattern alone took 45 s


SECRET = "Confirmation: QX7T2P, call 303-555-0142."


def test_personal_words_hold_the_push_and_are_never_printed():
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        (main / "live/states.md").write_text(STATES.replace("A ridge.", "A ridge.\n" + SECRET), encoding="utf-8")
        (main / O).write_text((main / O).read_text(encoding="utf-8") + f"\n## Colorado (2026-12-23)\n{SECRET}\n", encoding="utf-8")
        kept = json.loads((main / KEPT).read_text(encoding="utf-8")) | {"overview": {"colorado": SECRET}}
        (main / KEPT).write_text(json.dumps(kept, indent=1), encoding="utf-8")
        # a bullet that can't be read either: the problem that would quote it is named without its words
        (main / BRIEF).write_text((main / BRIEF).read_text(encoding="utf-8").replace(ODD, f"- {SECRET}"), encoding="utf-8")
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            assert pf.main(["--main", str(main), "--now", "2026-12-23T18:00Z"]) == 1
        said = said.getvalue()
        for f in ("live/states.md", O, KEPT, BRIEF):
            n = next(i for i, x in enumerate((main / f).read_text(encoding="utf-8").splitlines(), 1) if SECRET in x)
            assert f"FIX: {f} line {n}: looks like a phone number and a confirmation number; " in said, (f, n, said)
        assert not re.search("QX7T2P|0142|555", said), said
        assert f"{BRIEF}: something else to fix" in said and "What looks personal comes out before the push: reword that line once; if it still stops, leave it out and push the rest." in said, said


def test_todays_words_in_the_logs_are_read():
    """The expert summaries the page prints under "What the forecasters say", and a call's confidence."""
    row = lambda read, said, more="": f"2026-12-23T16:00Z,{read},morning,steenburgh,Jim,utah,https://example.com/p,,{said},{more}{',' * 14}\n"  # noqa: E731
    n = last(X)[0] + 1
    for read, day in (("2026-12-23T16:30Z", 1), ("2026-12-24T07:30Z", 1), ("2026-12-23T07:30Z", 0), ("soon", 1), ("2026-13-45T16:30Z", 1)):
        out = [x for x in run((X, None, row(read, f'"{SECRET}"'))) if "looks like" in x]
        assert len(out) == day and all(x.startswith(f"{X} line {n}: looks like a phone number and a confirmation number") for x in out), (read, out)
    assert not any("looks like" in x for x in run((X, None, row("2026-12-23T16:30Z", "Dry.", f'"{SECRET}"')))), "a quote stays in the log"
    assert any("looks like" in x for x in run((X, None, row("2026-12-23T16:30Z", SECRET, ",,,")))), "a row cut wrong is read whole"
    call = "call,2026-12-23,10:00,Colorado,CO070,,2026-12-24,2026-12-24,2026-12-24,WATCH,your hotel,3,m5,x/scan,,,,a note"
    assert any(x.startswith(D) and "looks like lodging" in x for x in run((D, None, call + "\n")))


def test_a_look_that_stops_says_the_words_were_not_checked():
    said = io.StringIO()
    with tempfile.TemporaryDirectory() as t, mock.patch.object(pf, "looks", side_effect=ValueError(SECRET)), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        assert pf.main(["--main", str(sample(t)), "--now", "2026-12-23T18:00Z"]) == 1
        code, pr = against_main(lambda main: None, lambda main: None)
    for x in (said.getvalue(), pr):
        assert "words were NOT checked for them (ValueError)" in x and "0142" not in x, x
    assert "read them yourself first" in said.getvalue() and code == 1 and "1 new with this change" in pr, (code, pr)


def test_words_of_an_earlier_day_are_not_named_again():
    old, late = STATES.replace("12-23", "12-22").replace("A ridge.", SECRET), pf.ad.when("2026-12-24T07:30Z")          # half past midnight on the 24th here: still the 23rd's update
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        (main / "live/states.md").write_text(old, encoding="utf-8")
        (main / BRIEF).with_name("2026-12-22.md").write_text(SECRET, encoding="utf-8")
        (main / KEPT).with_name("2026-12-22-1717.json").write_text(json.dumps(SECRET), encoding="utf-8")
        assert pf.personal(main, NOW) == []
        (main / BRIEF).write_text(SECRET, encoding="utf-8")
        assert [f for f, _ in pf.personal(main, late)] == [BRIEF] and pf.personal(main, late + dt.timedelta(days=1)) == []
        (main / "live/states.md").write_text(old.replace(" (2026-12-22)", ""), encoding="utf-8")
        assert "live/states.md" in [f for f, _ in pf.personal(main, NOW)], "a section with no date counts"


def test_a_pull_request_answers_only_for_personal_words_it_adds():
    add = lambda x: lambda main: (main / BRIEF).write_text(x + (main / BRIEF).read_text(encoding="utf-8"), encoding="utf-8")  # noqa: E731
    code, said = against_main(add(SECRET + "\n\n"), lambda main: None)
    assert code == 1 and f"{BRIEF} line 1: looks like" in said and "QX7T2P" not in said, said
    assert against_main(add("A line.\n\n" + SECRET + "\n\n"), add(SECRET + "\n\n"))[0] == 0, "on main already, only moved"


def test_the_live_trip_inches():
    one("live-trip test", ("playbook/chase-rules.md", "Target conditions for", "Conditions for"))


def test_a_check_that_stops_is_never_a_pass():
    for name in ("sf.main", "rules_check.cli", "bv.draw", "ad.build"):
        mod, f = name.split(".")
        with mock.patch.object(getattr(pf, mod), f, side_effect=ValueError("boom")):
            assert len([x for x in run() if "boom" in x]) == 1, name
    with tempfile.TemporaryDirectory() as t:
        assert len(pf.problems(t, NOW)) >= 9


def test_command():
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        assert pf.main(["--main", str(DAY / "none"), "--now", "2026-12-23T18:00Z"]) == 1
    assert out.getvalue().startswith("FIX: ") and "never holds an update back" in out.getvalue()
    with mock.patch.object(pf, "problems", return_value=[]), contextlib.redirect_stdout(out):
        assert pf.main([]) == 0


def test_long_lines_are_cut_in_the_middle():
    out = io.StringIO()
    with mock.patch.object(pf, "problems", return_value=["live/x.csv line 3: \n" + "z" * 5000 + " write it so", "short"]), contextlib.redirect_stdout(out):
        pf.main([])
    a, b, _ = out.getvalue().splitlines()
    assert len(a) < 620 and a.startswith("FIX: live/x.csv line 3: z") and a.endswith("write it so") and b == "FIX: short", a


def test_a_crash_is_one_line_and_never_holds_an_update_back():
    """Whatever breaks before the checks start: a module that won't import, or this script's own constants."""
    for f, old, new in (("nws_rows.py", None, "def ("), ("score_forecasts.py", "SNOW_FIELDS = ", "SNOW_FIELD = ")):
        with tempfile.TemporaryDirectory() as t:
            pipe = pathlib.Path(t) / "pipeline"
            shutil.copytree(HERE, pipe, ignore=shutil.ignore_patterns("fixtures", "test_*", "__pycache__"))
            s = (pipe / f).read_text(encoding="utf-8")
            assert old is None or old in s, old
            (pipe / f).write_text(s + "\n" + new if old is None else s.replace(old, new, 1), encoding="utf-8")
            p = subprocess.run([sys.executable, str(pipe / "preflight.py"), "--main", str(DAY)], capture_output=True, text=True)
        assert p.returncode == 1 and p.stderr == "" and p.stdout.count("\n") == 1, (f, p)
        assert p.stdout.startswith("FIX: preflight itself stopped") and "push all the same" in p.stdout and "NOT checked for personal details" in p.stdout, p.stdout


def against_main(ours, theirs):
    """(exit code, what is printed) for a change against main: each a function that edits its copy of the sample."""
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        mains = sample(a), sample(b)
        for main, edit in zip(mains, (ours, theirs)):
            edit(main)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = pf.main(["--main", str(mains[0]), "--base", str(mains[1]), "--now", "2026-12-23T18:00Z"])
    return code, out.getvalue()


def test_a_file_main_cannot_read_is_not_the_pull_requests():
    more = lambda main: (main / "live/radar.md").open("a", encoding="utf-8").write("More.\n")  # noqa: E731

    def both(broken):
        return against_main(lambda main: (broken(main), more(main)), broken)
    for f in (F, D, T, R, X, "live/reported_check.csv"):
        code, said = both(lambda main: (main / f).unlink())
        assert code == 0 and " 0 on main" not in said, (f, said)
    for f in (F, D, T, R, X, O, BRIEF):                         # a bad byte, further down in the change than on main
        ours, theirs = (lambda main, top=top: (main / f).write_bytes(top + (main / f).read_bytes().replace(b"20", b"\xff0", 1)) for top in (b"# a line above\n", b""))
        code, said = against_main(ours, theirs)
        assert code == 0 and " 0 on main" not in said, (f, said)


def test_a_known_problem_does_not_hide_a_new_one_in_the_same_file():
    n, row = last(F)

    def edit(head=lambda b: b, tail=b""):
        return lambda main: (main / F).write_bytes(head((main / F).read_bytes()) + tail)
    header = lambda b: b.replace(b",method,writer", b",method,wrote", 1)  # noqa: E731
    open_quote, byte, junk = b'"' + row.encode() + b"\n", b"# \xff\n", row.replace("2026-12-23", "12/23/26", 1).encode() + b"\n"
    for name, head, tail in (("a wrong header", header, b""), ("a bad byte", bytes, byte), ("an open quote", bytes, open_quote)):
        code, said = against_main(edit(head, tail), edit(head, tail))
        assert code == 0 and " 0 on main" not in said, (name, said)
        code, said = against_main(edit(head, tail + junk), edit(head, tail))
        at = n + 1 + tail.count(b"\n")
        assert code == 1 and said.count("FIX: ") == 1 and f"{F} line {at}: issued '12/23/26'" in said, (name, said)
    one("not closed on its line", (F, None, open_quote.decode()), n=n + 1)


def test_a_pull_request_answers_only_for_its_own_lines():
    n, row = last(F)
    bad = row.replace("2026-12-23", "12/23/26", 1) + "\n"

    def compare(ours, theirs):
        def add(text):
            def f(main):
                with (main / F).open("a", encoding="utf-8") as fh:
                    fh.write(text)
            return f
        return against_main(add(ours), add(theirs))
    assert compare(bad, bad)[0] == 0, "main's own bad line"
    assert compare(row + "\n" + bad, bad)[0] == 0, "the same line, moved down"
    code, said = compare(bad + bad, bad)
    assert code == 1 and said.count("FIX: ") == 1 and f"line {n + 2}:" in said, said
    assert compare(bad, "")[0] == 1


def test_the_pull_request_check():
    """live.yml, run on a real little repo as GitHub hands it over: the merge commit, whose first parent is main."""
    wf = (HERE.parent / ".github" / "workflows" / "live.yml").read_text(encoding="utf-8")
    on = wf.split("\non:")[1].split("\npermissions:")[0]
    assert re.findall(r"^  (\w+):", on, re.M) == ["pull_request"] and re.findall(r'- "(.*)"', on) == ["live/**"], on
    assert "fetch-depth: 2" in wf
    step = "\n".join(x[10:] for x in wf.split("run: |\n")[1].splitlines())
    with tempfile.TemporaryDirectory() as t:
        main = sample(t)
        shutil.copytree(HERE, main / "pipeline", ignore=shutil.ignore_patterns("fixtures", "test_*", "__pycache__"))
        git = lambda *a: subprocess.run(["git", "-C", str(main), "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)  # noqa: E731
        go = lambda i: subprocess.run(["bash", "-e", "-c", step], cwd=main, capture_output=True, text=True, env={**os.environ, "RUNNER_TEMP": f"{t}/{i}", "GITHUB_STEP_SUMMARY": f"{t}/said"})  # noqa: E731
        git("init", "-q")
        git("add", "-A")
        git("commit", "-qm", "main")
        for i, (f, text, code) in enumerate(((X, ",".join(["x"] * 30) + "\n", 1), (O, "\nMore.\n", 0))):
            (pathlib.Path(t) / str(i)).mkdir()
            with (main / f).open("a", encoding="utf-8") as fh:
                fh.write(text)
            git("commit", "-qam", "change")
            p = go(i)
            assert p.returncode == code and ("FIX: live/experts.csv" in p.stdout) == bool(code), (p.stdout, p.stderr)


def test_every_run_has_it_last_before_the_push():
    scan, five = ((HERE / f).read_text(encoding="utf-8") for f in ("SCAN.md", "SCAN-EARLY.md"))
    finish = scan.split("### Write step 7")[1].split("\n### ")[0]
    at = [finish.find(x) for x in ("brief_check.py", "`python3 pipeline/save_update.py`", "`python3 pipeline/preflight.py`", "One commit", "Push to `main`")]
    assert -1 not in at and at == sorted(at), at
    assert "push all the same" in finish and "the script stopping" in finish and "doesn't exist" not in finish
    out = "comes out before the push: reword it once, and if it still stops, leave that line out and push the rest"          # a false stop never holds back the page
    assert out in finish and out in re.search(r"^9\. .*", five, re.M)[0]
    morning = re.search(r"^14\. .*", scan.split("## Run order")[1], re.M)[0]
    assert re.search("save, pre-push check, commit", morning), morning
    link = "(#write-step-7-check-save-then-commit)"
    afternoon = scan.split("## The 5:15 pm update")[1].split("\n## ")[0]
    assert link in morning and link in afternoon and "pre-push check](#write-step-7" in scan.split("| Push refused |")[1].split("\n")[0]
    last = re.search(r"^9\. .*", five, re.M)[0]
    assert 0 < last.find("[pre-push check](SCAN.md#write-step-7") < last.find("push; ["), last


def test_no_daily_file_can_turn_a_pull_request_red():
    wf = HERE.parent / ".github" / "workflows"
    tests, alarm = ((wf / f).read_text(encoding="utf-8") for f in ("tests.yml", "freshness.yml"))
    assert "live/" not in tests.split("jobs:")[0].split("\non:")[1], "a daily commit must not start the code tests"
    assert tests.index("rm -rf live cases playbook") < tests.index("for f in pipeline/test_*.py"), "the code tests run without the daily files"
    step = alarm.split("(evening run only)")[1].split("run: |\n")[1]
    ran = {}
    with tempfile.TemporaryDirectory() as t:
        for name, text in (("date", 'case "$1" in +%F) echo $DAY;; *) echo $HOUR;; esac'), ("python3", "echo CHECKED"), ("tee", "cat")):
            (pathlib.Path(t) / name).write_text(f"#!/bin/sh\n{text}\n", encoding="utf-8")
            (pathlib.Path(t) / name).chmod(0o755)
        for day, hour in (("2026-12-23", 21), ("2026-12-24", 21), ("2026-12-24", 9), ("2027-01-05", 5), ("2027-01-05", 21)):
            env = {**os.environ, "PATH": f"{t}:{os.environ['PATH']}", "DAY": day, "HOUR": str(hour), "GITHUB_STEP_SUMMARY": "x"}
            ran[day[5:], hour] = "CHECKED" in subprocess.run(["bash", "-c", step], env=env, capture_output=True, text=True).stdout
    assert ran == {("12-23", 21): False, ("12-24", 21): True, ("12-24", 9): False, ("01-05", 5): False, ("01-05", 21): True}, ran
    assert step.count("TZ=America/Denver") == 2, "04:40 UTC is the evening here, 16:40 UTC the morning"
    assert "pipeline/preflight.py" in alarm and "pull_request:" not in alarm and "\n  push:" not in alarm


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e)[:1500])
    sys.exit(1 if fails else 0)
