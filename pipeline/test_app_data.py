"""Tests for app_data.py and the page's scripts: python3 pipeline/test_app_data.py   (no network)"""
import contextlib
import datetime as dt
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_data as ad  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = ROOT / "pipeline" / "fixtures" / "day"     # live/ as saved on Dec 23 2026 (test_preflight.py says what it holds)
NOW = dt.datetime(2026, 12, 22, 15, tzinfo=dt.timezone.utc)
BRIEF = """# Dec 22

**Lead line one.
Still the lead.** Not bold.

## The big picture
Trough.

## Colorado: Tue
Morning words.

## Jackson
Cold.

---
_footer_

## Afternoon update (5:17 pm)
**Winter Park holds.**
- **Colorado, Tue:**
  - Winter Park 9"
    more
  - Copper 6"
- **Utah (verification only):** Alta held.
- **Jackson, Fri:** up.
"""


class NoGit:
    def newest(self, *a, **k):
        raise OSError("no branch")

    ls = read = newest


def temp_main(**files):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live" / "briefs").mkdir(parents=True)
    for name, text in files.items():
        (d / "live" / (name + ".csv")).write_text(text, encoding="utf-8")
    return d


def test_brief_is_split_at_its_own_headings():
    d = temp_main()
    (d / "live/briefs/2026-12-21.md").write_text("old", encoding="utf-8")
    (d / "live/briefs/2026-12-22.md").write_text(BRIEF, encoding="utf-8")
    b = ad.brief(d)
    assert (b["day"], b["issued"]) == ("2026-12-22", None)
    assert (b["lead"], b["pmLead"], b["picture"]) == ("**Lead line one. Still the lead.** Not bold.", "**Winter Park holds.**", "Trough.")
    co = b["regions"]["colorado"]
    assert co["am"] == "Morning words." and "footer" not in b["regions"]["wyoming"]["am"]
    assert co["pm"] == '**Colorado, Tue:**\n- Winter Park 9"\n  more\n- Copper 6"'
    assert b["regions"]["utah"] == {"am": "", "pm": "**Utah (verification only):** Alta held."}


def test_newest_decision_per_window_and_none_past():
    head = "issued,time,writer,region,kind,tier,call,site,alt_sites,ski_from,ski_to,best_day,conf\n"
    d = temp_main(decisions="# note\n" + head
                  + "2026-12-20,am,x,Colorado,call,3,WATCH,CABTP,,2026-12-22,2026-12-22,,low\n"
                  + "2026-12-21,am,x,Colorado,call,3,GO,CABTP,SMASS STORM,2026-12-22,2026-12-22,2026-12-22,medium\n"
                  + "2026-12-19,am,x,Jackson,call,2,GO,JHRV,,2026-12-20,2026-12-21,,low\n"
                  + "2026-12-21,am,x,Jackson,skied,2,GO,JHRV,,2026-12-25,2026-12-26,,low\n")
    got = ad.decisions(d, NOW.date())
    # a day belongs to its newest row, whatever the tier; an older row keeps the days nothing newer covers
    d = temp_main(decisions=head
                  + "2026-12-21,17:32,x,Jackson,call,2,WATCH,JHRV,,2026-12-25,2026-12-26,,low\n"
                  + "2026-12-21,17:32,x,Jackson,call,1,WATCH,JHRV,,2026-12-26,2026-12-30,,low\n"
                  + "2026-12-22,10:55,x,Jackson,call,2,SKIP,JHRV,,2026-12-25,2026-12-27,,medium\n")
    assert [(x["call"], x["tier"], x["to"]) for x in ad.decisions(d, NOW.date())["wyoming"]] == [("SKIP", "2", "2026-12-27"), ("WATCH", "1", "2026-12-30")]
    row = lambda tier, call, a, b, best="": f"2026-12-21,17:32,x,Jackson,call,{tier},{call},JHRV,,{a},{b},{best},low\n"
    seen = lambda *r, day=NOW.date(): [(x["call"], x["from"][8:], x["to"][8:], x["best"][8:])
                                       for x in ad.decisions(temp_main(decisions=head + "".join(r)), day).get("wyoming", [])]
    # the window moves a day and its dropped day gets a SKIP (SCAN.md Write step 3): both stand
    assert seen(row(2, "WATCH", "2026-12-25", "2026-12-26"), row(2, "GO", "2026-12-26", "2026-12-27", "2026-12-26"),
                row(2, "SKIP", "2026-12-25", "2026-12-25")) == [("SKIP", "25", "25", ""), ("GO", "26", "27", "26")]
    # a new tier on the same days is a change of call, not a second call
    assert seen(row(2, "WATCH", "2026-12-25", "2026-12-27"), row(1, "GO", "2026-12-25", "2026-12-27")) == [("GO", "25", "27", "")]
    # a newer row inside an older window splits it; a replaced call doesn't come back once the newer one is over
    split = row(2, "WATCH", "2026-12-25", "2026-12-27", "2026-12-26"), row(2, "SKIP", "2026-12-26", "2026-12-26")
    assert seen(*split) == [("WATCH", "25", "25", ""), ("SKIP", "26", "26", ""), ("WATCH", "27", "27", "")]
    assert seen(row(2, "WATCH", "2026-12-23", "2026-12-24"), row(2, "SKIP", "2026-12-23", "2026-12-24"), day=dt.date(2026, 12, 25)) == []
    assert list(got) == ["colorado"] and len(got["colorado"]) == 1
    assert got["colorado"][0]["call"] == "GO" and got["colorado"][0]["alt"] == ["SMASS", "STORM"]


def test_the_newest_decision_is_by_its_stamp():
    head = "issued,time,region,kind,tier,call,site,alt_sites,ski_from,ski_to,best_day,conf\n"
    row = lambda issued, time, site: f"{issued},{time},Colorado,call,3,GO,{site},,2026-12-23,2026-12-23,,low\n"  # noqa: E731
    site = lambda *r: ad.decisions(temp_main(decisions=head + "".join(r)), NOW.date())["colorado"][0]["site"]  # noqa: E731
    new, old = row("2026-12-21", "17:32", "NEW"), row("2026-12-21", "9:05", "OLD")
    assert site(old, new) == site(new, old) == "NEW" and site(new, row("2026-12-20", "23:00", "OLD")) == "NEW"
    assert site(row("2026-12-21", "17:32", "UP"), row("2026-12-21", "17:32", "LOW")) == "LOW", "a tie goes to the lower line"
    for blank in ("", "am"):      # the start of its day: under a timed row of that day, over the day before
        assert site(new, row("2026-12-21", blank, "BLANK")) == "NEW" and site(row("2026-12-20", "23:00", "OLD"), row("2026-12-21", blank, "BLANK")) == "BLANK"
    assert site(new, row("Dec 21", "18:00", "BAD")) == "NEW", "a date that can't be read takes nothing over, and stops nothing"


def test_a_storm_under_way_keeps_its_call():
    cols = "issued,site,start,end,snow_from,snow_to,snow_lo,snow_ml,snow_hi,source,writer"
    line = lambda issued, site, a, b, ml: f"{issued},{site},{a},{b},{a},{b},{ml / 2},{ml},{ml * 2},system,m/scan\n"
    d = temp_main(forecasts=cols + "\n"
                  + line("2026-12-20", "CLN", "2026-12-22", "2026-12-23", 14)
                  + line("2026-12-21", "CLN", "2026-12-22", "2026-12-23", 16)          # under way, not in today's brief: stays
                  + line("2026-12-21", "STORM", "2026-12-23", "2026-12-24", 6)         # replaced by a newer window that overlaps
                  + line("2026-12-22", "STORM", "2026-12-24", "2026-12-25", 5)
                  + line("2026-12-21", "SMASS", "2026-12-26", "2026-12-27", 4)         # not started and not in today's brief: gone
                  + line("2026-12-19", "CABTP", "2026-12-20", "2026-12-21", 9))        # all reported
    issued, got, _ = ad.our_calls(d, NOW.date())
    assert issued == "2026-12-22" and {k: [(c["issued"], c["ml"]) for c in v] for k, v in got.items()} == {
        "CLN": [("2026-12-21", 16)], "STORM": [("2026-12-22", 5)]}
    assert got["CLN"][0]["change"]["by"] == 2


def test_a_storm_the_afternoon_moved_shows_its_new_mornings():
    cols = "issued,site,start,end,snow_from,snow_to,snow_lo,snow_ml,snow_hi,source,writer\n"
    line = lambda a, b, ml, who: f"2026-12-22,JHRV,{a},{b},{a},{b},{ml / 2},{ml},{ml * 2},system,m/{who}\n"
    d = temp_main(forecasts=cols + line("2026-12-25", "2026-12-27", 10, "scan") + line("2026-12-26", "2026-12-27", 7, "afternoon"))
    got = ad.our_calls(d, NOW.date())[1]["JHRV"]
    assert [(c["first"], c["last"], c["ml"]) for c in got] == [("2026-12-26", "2026-12-27", 7)]


def test_the_last_look_of_the_newest_day_says_where_the_number_starts():
    cols = "issued,site,start,end,snow_from,snow_to,snow_lo,snow_ml,snow_hi,source,note,writer\n"
    line = lambda day, said, who: f"{day},CLN,2026-12-25,2026-12-26,2026-12-25,2026-12-26,5,10,20,system,{said},m/{who}\n"  # noqa: E731
    d = temp_main(forecasts=cols + line("2026-12-21", "start=utah", "afternoon") + line("2026-12-22", "start=chart", "scan"))      # the older day's look is the later one on the clock
    assert [c["start"] for c in ad.our_calls(d, NOW.date())[1]["CLN"]] == ["chart"]


def test_three_updates_in_one_day():
    """The morning's row over the overnight one, the afternoon's over the morning's, a chat's with no time where it stands in the file; before the grading start and from it."""
    cols = "issued,site,start,end,snow_from,snow_to,snow_lo,snow_ml,snow_hi,source,writer\n"
    line = lambda a, b, ml, who: f"2026-12-22,JHRV,{a},{b},{a},{b},{ml / 2},{ml},{ml * 2},system,m/{who}\n"
    shown = lambda *rows: [(c["first"][-2:], c["last"][-2:], c["ml"], [t.get("mid") and "mid" or t["pm"] and "pm" or "am" for t in c["trend"]])  # noqa: E731
                           for c in ad.our_calls(temp_main(forecasts=cols + "".join(rows)), NOW.date())[1]["JHRV"]]
    same = "2026-12-25", "2026-12-27"
    for runs in (("scan", "morning", "afternoon"), ("am@05:05", "mid@10:05", "pm@17:30")):
        am, mid, pm = (line(*same, ml, w) for ml, w in zip((10, 6, 8), runs))
        assert shown(am, mid) == [("25", "27", 6, ["am", "mid"])], runs
        assert shown(am, mid, pm) == [("25", "27", 8, ["am", "mid", "pm"])], runs
        moved = line("2026-12-26", "2026-12-28", 7, runs[1])
        assert [x[:3] for x in shown(am, moved)] == [("26", "28", 7)], runs
        assert [x[:3] for x in shown(am, moved, pm)] == [("25", "27", 8)], runs
    assert [x[:3] for x in shown(moved, am)] == [("26", "28", 7)] and [x[:3] for x in shown(am, pm, moved)] == [("25", "27", 8)]      # with times, whatever the file order
    chat = line(*same, 5, "chat")
    am, mid, pm = (line(*same, ml, w) for ml, w in ((10, "scan"), (6, "morning"), (8, "afternoon")))
    assert [x[2] for x in shown(am, mid, chat)] == [5] and [x[2] for x in shown(am, chat, mid)] == [6] and [x[2] for x in shown(am, mid, chat, pm)] == [8]


def test_experts_keep_the_newest_post_of_48_hours():
    head = "read_utc,issued_utc,author,region,url,summary\n"
    d = temp_main(experts=head
                  + "2026-12-19T00:00Z,2026-12-19T00:00Z,Old,utah,https://a,too old\n"
                  + "2026-12-21T17:00Z,2026-12-21T12:00Z,Evan,utah,https://b,first\n"
                  + "2026-12-22T14:00Z,2026-12-22T12:00Z,Evan,utah,https://c,second\n"
                  + "2026-12-22T14:00Z,2026-12-22T12:00Z,Evan,utah,https://c,same post\n"
                  + "2026-12-22T16:00Z,,Evan,utah,https://d,after now\n"
                  + "2026-12-22T14:00Z,,WPC,national,https://e,big\n")
    got = ad.experts(d, NOW)
    assert [(x["who"], x["says"]) for x in got["utah"]] == [("Evan", ["second", "same post"])]
    assert got["big"][0]["exact"] is False and got["big"][0]["posted"] == "2026-12-22T14:00Z"


def test_a_forecasters_inches_are_said_when_the_summary_leaves_them_out():
    row = lambda said, lo, hi, stake="Tetons": f"2026-12-22T14:00Z,2026-12-22T12:00Z,NWS,jackson,https://c,{said},{stake},tonight,{lo},{hi}\n"  # noqa: E731
    d = temp_main(experts="read_utc,issued_utc,author,region,url,summary,stake,window_stated,snow_lo,snow_hi\n"
                  + row("Another round.", 4, 8) + row("Same round.", 1, 3, "surrounding mountains") + row("Same round.", "", 2, "valleys"))
    assert ad.experts(d, NOW)["wyoming"][0]["says"] == ["Another round.", 'Tetons: 4–8", tonight', "Same round.", 'Surrounding mountains: 1–3", tonight', 'Valleys: up to 2", tonight']
    assert ad.amount({"summary": "Snow.", "snow_lo": "6", "snow_hi": "", "stake": "x"}) == 'X: 6" or more'
    said = lambda text, lo, hi: ad.amount({"summary": text, "snow_lo": lo, "snow_hi": hi, "stake": "x"}) is None  # noqa: E731
    assert said("Dec 2-6: 4-8 in", "4", "8") and said("4 to 8 inches", "4", "8") and said("Valleys under 2.", "", "2") and said("Dry.", "", "")
    assert not said("14-8 mph, water 1-2 in", "4", "8") and not said("Until Jan 2.", "", "2") and not said("1-2 in", "", "2")


class Git(NoGit):
    """The files given, {path: text}, on any branch."""
    def __init__(self, files):
        self.files = files

    def newest(self, branch, folder, n=1, pat=""):
        return sorted(p for p in self.files if p.startswith(folder + "/"))[-n:]

    def read(self, branch, path):
        return self.files[path]


def test_the_first_short_range_hour_counts_from_nothing():
    head = "part,member,var,status,site,run_utc,lead_h,value_in\n"
    def bars(at0):
        git = Git({"rrfs/20261222.csv": head + "".join(f"B,mean,snow_utah,verified,CLN,2026122206,{h},{at0 + .5 * h}\n" for h in range(61))})
        return [x["in"] for x in ad.models(git, "runs", NOW, [], ROOT / "nowhere")[0]["CLN"]["hourly"]]
    assert bars(.23)[:3] == [.73, .5, .5] and len(bars(.23)) == 60
    assert bars(.03)[0] == .5, "line noise at hour 0 is no snow"


def fam(gefs, ecmwf, over=()):
    t = [ad.iso(dt.datetime(2026, 12, 22, 0, tzinfo=ad.UTC) + dt.timedelta(hours=12 * k)) for k in range(len(gefs))]
    flags = ["overlap" if k in over else "" for k in range(len(gefs))]
    return ad.fam_cum({"times": t, "gefs": gefs, "ecmwf": ecmwf, "flags": {"gefs": flags, "ecmwf": flags}, "in_per_px": .1, "y_range": [0, 20]}, None)


def test_utah_mornings_leave_out_what_the_scorer_would_refuse():
    # 12Z steps are 1, 3, 5, 7. A missing end, and a fall below an earlier step, each cost the mornings that touch them,
    cum = fam([0, 1, 2, 4.04, 5, None, 7.5, 8], [0, 1, 1, 3, 3, 2, 5.5, 6])
    assert ad.fam_mornings(cum) == {"2026-12-23": {"gefs": 3.0, "ecmwf": 2}}
    assert set(cum["ecmwf"]) == {"2026-12-22", "2026-12-23", "2026-12-25"}
    # unless the middle of the steps on both sides is good to an inch: Copper's European line, Dec 27 2026
    cum = fam([0, 1, 2, 4, 5, 6, 7, 8], [0, 1, 1, 3, 3, 2.5, 3.6, 5])
    assert cum["ecmwf"]["2026-12-24"] == [3.3, True] and ad.fam_mornings(cum)["2026-12-24"] == {"gefs": 2, "ecmwf": .3, "about": True}
    # and nothing has fallen when the run begins, which pins a line hidden at first: Alta's European line, Dec 22 2026
    cum = fam([0, 1, 2, 4], [None, None, 1.6, 5])
    assert cum["ecmwf"]["2026-12-22"] == [.8, True] and ad.fam_mornings(cum)["2026-12-23"] == {"gefs": 3, "ecmwf": 4.2, "about": True}


def test_overlapping_lines_are_one_number_marked_as_such():
    got = ad.fam_mornings(fam([0, 1, 2, 4, 5, 6], [0, 1, 2, 4, 4.5, 5], over=(1, 2, 3)))
    assert got == {"2026-12-23": {"gefs": 3, "ecmwf": 3, "about": True, "one": True}, "2026-12-24": {"gefs": 2, "ecmwf": 1, "about": True}}


def test_lines_read_as_two_numbers_are_two_marks():
    # The European's overlap value at 12Z Dec 24 is over a later step of its own, so it is refused and the middle of its steps stands in
    got = ad.fam_mornings({"gefs": {"2026-12-23": [1, True], "2026-12-24": [3.8, True]}, "ecmwf": {"2026-12-23": [1, True], "2026-12-24": [1.7, True]}})
    assert got["2026-12-24"] == {"gefs": 2.8, "ecmwf": .7, "about": True}


def test_short_range_covers_the_next_report_only():
    at = lambda *a: dt.datetime(2026, 12, *a, tzinfo=ad.UTC)
    assert ad.next_report(at(23, 11, 59)) == at(23, 12) and ad.next_report(at(23, 12)) == at(24, 12) == ad.next_report(at(24, 3))
    new, old = {h: h * 0.1 for h in range(61)}, {h: h * 0.2 for h in range(61)}
    runs = {at(23, 18): new, at(23, 12): old, at(23, 6): {h: 9.0 * h for h in range(61)}}
    # water a tenth of the snow on average; members at 0.5, 0.75, 1, 1.25 and 1.5 times that
    wet = {at(23, 18): {f"m{i}": {h: h * 0.01 * k for h in (18, 42, 60)} for i, k in enumerate((0.5, 0.75, 1, 1.25, 1.5))}}
    # Dec 24's report: 12Z to 18Z from the 12Z run (1.2", the same at both ends), then 18 hours of the new one
    assert ad.short_morning(runs, wet, at(24, 12)) == (3.0, [2.1, 3.9]) and ad.short_morning(runs, wet, at(25, 12)) == (2.4, [1.2, 3.6])
    # with no older run its first hours are unknown; past the run's end there is nothing
    assert ad.short_morning({at(23, 18): new}, wet, at(24, 12)) is None and ad.short_morning(runs, wet, at(26, 12)) is None and ad.short_morning({}, {}, at(24, 12)) is None
    # one hidden hour at an end is the middle of its neighbors; two are not guessed
    assert ad.short_morning({at(23, 12): {h: v for h, v in new.items() if h != 24}}, {}, at(24, 12)) == (2.4, None)
    assert ad.short_morning({at(23, 12): {h: v for h, v in new.items() if h not in (24, 25)}}, {}, at(24, 12)) is None
    # a member missing an hour, too few members, no water, or next to no snow: no range rather than a narrow one
    w = wet[at(23, 18)]
    for bad in ({**w, "m0": {42: 0.2}}, dict(list(w.items())[:4]), {m: {h: 0 for h in x} for m, x in w.items()}):
        assert ad.short_morning(runs, {at(23, 18): bad}, at(25, 12)) == (2.4, None)
    assert ad.short_morning({at(23, 18): {h: v / 100 for h, v in new.items()}}, wet, at(25, 12)) == (0.02, None)


def test_radar_bullets_become_rows_or_stay_as_they_are():
    got = ad.radar("""- **Tue 12/22 · Colorado (Tier 3): GO, under way.** Winter Park, ~6". Verify Thursday.
- **Sat 12/26 · Steamboat (Tier 3): possible soft refresh**, ~5" summit.
- **Dec 24–26 · Jackson, Tier 2 (or Tier 1) heads-up:** a storm. **Question:** is it free?
- **~Dec 31 · Colorado (and maybe Jackson):** the next storm""")
    assert [(r["when"], r["where"], r["tier"], r["call"], r["status"]) for r in got] == [
        ("Tue 12/22", "Colorado", "Tier 3", "GO", "under way"), ("Sat 12/26", "Steamboat", "Tier 3", "", "possible soft refresh"),
        ("Dec 24–26", "Jackson", "Tier 2 (or Tier 1) heads-up", "", ""), ("~Dec 31", "Colorado (and maybe Jackson)", "", "", "")], got
    assert got[1]["text"] == '~5" summit.' and (got[2]["text"], got[2]["ask"]) == ("a storm.", "is it free?")
    later = ad.radar("- **Dec 25–27 · Jackson, Tier 2 heads-up (rising): still WATCH, low.** Cold.")[0]
    assert (later["where"], later["tier"], later["call"], later["status"]) == ("Jackson", "Tier 2 heads-up (rising)", "WATCH", "low")
    full_stop = ad.radar("- **Sat 12/26 · Steamboat (Tier 3).** ~5\" on the summit.")[0]
    assert (full_stop["where"], full_stop["tier"], full_stop["text"]) == ("Steamboat", "Tier 3", '~5" on the summit.')
    assert ad.radar("Before.\n- **a · b:** c") is None and ad.radar("- **a · b:** c\n\nAfter.") is None
    assert ad.radar("- plain words\n") is None and ad.radar("") is None
    mixed = ad.radar("- **Sat · Alta:** snow.\n- **Chrome check:** it\n  didn't answer · twice.\n")         # a note among them keeps the rows
    assert mixed[0]["when"] == "Sat" and mixed[1] == {"plain": "**Chrome check:** it didn't answer · twice."}, mixed
    saved = sorted((DAY / "live" / "briefs").glob("2026-12-??.md"))
    assert len(saved) == 5
    for p in saved:         # no word of a real bullet goes missing, the odd one of Dec 23 included
        text = ad.sections(p.read_text(encoding="utf-8")).get("On the radar", "")
        rows = ad.radar(text)
        words = lambda t: set(re.findall(r"[\w'’~–/°]+", t))
        text = " ".join(ad.side_parts(ad.QUESTION.sub("", text))[::2])      # the labels only; what they say is kept
        assert rows and words(text) <= words(" ".join(v for r in rows for v in r.values())), p


CASES = ('- **Dec 31 – Jan 3 · Alta (Tier 1 heads-up).** ~10" at Alta. {} Decide Sunday 12/27. **Question:** is it free?')
FOR, AGAINST, SHOES = "**The case for:** Deep & cold.", '**The case against:** Dense; 6" at Steamboat is lighter.', "**In your shoes:** wait."


def test_the_two_cases_become_fields():
    want = {"text": '~10" at Alta.', "decide": "Decide Sunday 12/27.", "for": "Deep & cold.", "against": 'Dense; 6" at Steamboat is lighter.', "shoes": "wait.", "ask": "is it free?"}
    got = lambda *x: {k: v for k, v in ad.radar(CASES.format(" ".join(x)))[0].items() if k in (*want, "plain")}  # noqa: E731
    assert got(FOR, AGAINST, SHOES) == want == got(AGAINST, FOR, SHOES) == got(SHOES, AGAINST, FOR), got(FOR, AGAINST, SHOES)
    assert got(FOR.replace("The case for:**", "Case for**:"), AGAINST.replace("The case", "The Case"), SHOES) == want
    # the older bullets: no label at all, "In your shoes" alone or with its words in the bold, and nothing after a label
    assert got() == {"text": '~10" at Alta. Decide Sunday 12/27.', "ask": want["ask"]}
    assert got(SHOES) == got("**In your shoes: wait.**") == {k: want[k] for k in ("text", "shoes", "decide", "ask")}
    assert "for" not in got("**The case for:**", AGAINST, SHOES) and "against" not in got(FOR, "**The case against:** ")
    again = ad.radar(CASES.format(" ".join((FOR, AGAINST, SHOES))))[0]
    assert ad.sides(dict(again)) == again, "a second time changes nothing"
    assert ad.sides({"plain": "x"}) == {"plain": "x"}


TRIP = """- **Dec 31 – Jan 3 · Alta (Tier 1): WATCH.** ~10" at Alta. Decide Sunday 12/27 for all four days, or Monday 12/28.

  I'd keep it, short. Deep
  & cold.

  Home gets 6". Decide on the tram Sunday.

  Alta needs a [parking reservation](https://reserve.altaparking.com).
"""


def test_an_open_trips_paragraphs_become_take():
    take = ["I'd keep it, short. Deep & cold.", 'Home gets 6". Decide on the tram Sunday.', "Alta needs a [parking reservation](https://reserve.altaparking.com)."]
    decide = "Decide Sunday 12/27 for all four days, or Monday 12/28."
    want = {"when": "Dec 31 – Jan 3", "where": "Alta", "tier": "Tier 1", "call": "WATCH", "status": "", "text": '~10" at Alta.', "ask": "", "take": take, "decide": decide}
    other = "- **Sat · Steamboat (Tier 3).** Snow.\n"
    assert ad.radar(TRIP) == [want] and ad.radar(other + TRIP + other)[1] == want and len(ad.radar(TRIP + "\n" + other)) == 2
    assert ad.sides(dict(want)) == want, "a second time changes nothing"
    for t in (TRIP.replace("12/28.", "12/28. **Question:** is it free?"), TRIP + "\n  **Question: is it free?**\n"):         # on its line or last
        assert ad.radar(t) == [want | {"ask": "is it free?"}], ad.radar(t)
    assert ad.radar(TRIP.replace(" " + decide, "") + f"\n  {decide}\n") == [want], "the day we decide, a paragraph of its own at the end"
    assert "decide" not in ad.radar(TRIP.replace(" " + decide, ""))[0], "one inside the talk stays there"
    second = ["**Second opinion: good, not a trip.** I wouldn't spend this trip on it.", "It has to turn cold."]
    assert ad.radar(TRIP.rstrip("\n") + "".join(f"\n\n  {x}" for x in second) + "\n") == [want | {"take": take + second}], "a second opinion comes last, its answer in bold"
    assert ad.radar(TRIP + "\nNot the bullet's.\n") is None
    old = ad.radar(TRIP.replace("I'd keep", "**In your shoes:** I'd keep"))[0]
    assert "take" not in old and old["shoes"].startswith("I'd keep it") and "parking" in old["decide"], "a labeled one is read as before, no word lost"


def test_a_saved_update_keeps_the_paragraphs():
    for end in ("", ", morning", ", afternoon"):
        d, now = temp_main(), dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc)
        for name in ("forecasts", "decisions", "timing", "reported", "experts"):
            shutil.copy(DAY / "live" / f"{name}.csv", d / "live")
        (d / "live/briefs/2026-12-24.md").write_text(BRIEF, encoding="utf-8")
        (d / "live/states.md").write_text("".join(f"## {n} (2027-01-03{end})\n### Ahead\n{TRIP}\n### Why\nA storm.\n" for n in ("Colorado", "Utah", "Wyoming")), encoding="utf-8")
        u = json.loads(json.dumps(ad.su.snapshot(d, now, None)))
        assert [len(r["take"]) for r in u["brief"]["rows"]] == [3, 3, 3], u["brief"]
        for p in (d / "live/updates").glob("*.json"):
            p.unlink()
        (d / "live/updates").mkdir(exist_ok=True)
        (d / "live/updates/2027-01-03-2000.json").write_text(json.dumps(u), encoding="utf-8")
        page = ad.build(d, NoGit(), now, d, online=False)
        assert page["updates"]["at"] == u["at"] and page["brief"]["rows"] == u["brief"]["rows"], "the same words, read again"


def test_a_case_keeps_its_points_whole():
    """Bold leads, a "Decide" inside a case, a question before the cases and nested bullets: no word lost, no case hidden."""
    head, one = '- **Dec 31 – Jan 3 · Alta (Tier 1): WATCH.** ~10" at Alta. ', lambda x: ad.radar(x)[0]  # noqa: E731
    for_ = "**The snow.** Cold. **In your shoes too.** Fine. **Still open terrain.** Most of it. Decide on the tram each morning. **The days.** Two."
    against = "**Case against Alta.** Warm. **The other storm.** Decide Sunday and it is gone. **If it were new today.** No."
    want = {"text": '~10" at Alta.', "for": for_, "against": against, "shoes": "I'd wait.", "decide": "Decide Sunday 12/27. Verify Jan 4.", "ask": "is it free?"}
    cases, shoes, last, ask = f"**The case for:** {for_} **The case against:** {against} ", "**In your shoes:** I'd wait. ", "Decide Sunday 12/27. Verify Jan 4. ", "**Question:** is it free? "
    for words in (cases + shoes + last + ask, ask + cases + shoes + last, cases + ask + shoes + last):
        got = one(head + words)
        assert {k: got.get(k) for k in want} == want, (words, got)
    early = one(head + "Decide Sunday 12/27. Mild. " + cases + shoes)
    assert (early["text"], early["decide"], early["for"]) == ('~10" at Alta. Mild.', "Decide Sunday 12/27.", for_), early
    assert one(head + shoes + cases + last)["decide"] == last.strip() and "decide" not in one(head + cases), "closing a case it is the day we decide only with nothing bold after it"
    nested = head + "\n  - **The case for:**\n    - " + for_.replace(" **", "\n    - **") + "\n  - **The case against:** " + against + "\n  - **In your shoes:** I'd wait.\n  - " + last
    got = one(nested)
    assert {k: got[k] for k in want if k != "ask"} == {k: v for k, v in want.items() if k != "ask"}, got
    assert one(head + "**Question: is it free?**")["ask"] == "is it free?"


def test_an_update_saved_before_the_cases_is_still_this_one():
    """A row saved with its labels inside the text is the row the page reads from the same words now: the update keeps its time."""
    d, now = temp_main(), dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc)
    for name in ("forecasts", "decisions", "timing", "reported", "experts"):
        shutil.copy(DAY / "live" / f"{name}.csv", d / "live")
    part = "### Why\nA storm.\n"
    (d / "live/briefs/2026-12-24.md").write_text(BRIEF, encoding="utf-8")
    (d / "live/states.md").write_text("".join(f"## {n} (2027-01-03, afternoon)\n{part}" for n in ("Colorado", "Wyoming")) + "## Utah (2027-01-03, afternoon)\n### Ahead\n"
                                      + CASES.format(SHOES) + "\n", encoding="utf-8")
    u = ad.su.snapshot(d, now, None)
    row = u["brief"]["rows"][0]
    row["text"] = f'~10" at Alta. {SHOES} Decide Sunday 12/27.'
    del row["shoes"]
    (d / "live/updates").mkdir(exist_ok=True)
    for p in (d / "live/updates").glob("*.json"):
        p.unlink()
    (d / "live/updates/2027-01-03-1755.json").write_text(json.dumps(u), encoding="utf-8")
    page = ad.build(d, NoGit(), now, d, online=False)
    assert page["updates"]["at"] == u["at"] and page["brief"]["rows"][0]["shoes"] == "wait.", page["updates"]


def test_the_page_tells_a_trip_in_paragraphs_and_still_shows_an_old_one():
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    code = "const " + re.search(r"\besc = \(s\) =>.*", js)[0] + "\n" + pick("  const inline =", "  function markdown(") + pick("  const sentence =", "  /* ---- shared") + """
      const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);""" + pick("  function radar(b)", "  function outlook") + "console.log(radar({ rows: JSON.parse(process.argv[1]) }));"
    draw = lambda t: subprocess.run(["node", "-e", code, json.dumps(ad.radar(t))], capture_output=True, text=True, check=True).stdout  # noqa: E731
    show = lambda *x: draw(CASES.format(" ".join(x)))  # noqa: E731
    new = draw(TRIP)
    assert ("<div class=\"lead\"><p>I&#39;d keep it, short. Deep &#38; cold.</p><p>Home gets 6&#34;. Decide on the tram Sunday.</p><p>Alta needs a "
            '<a href="https://reserve.altaparking.com">parking reservation</a>.</p><p>Decide Sunday 12/27 for all four days, or Monday 12/28.</p></div>') in new, new
    assert "<h4>" not in new and "side" not in new and "undefined" not in new and new.count("Decide Sunday") == 1, new
    page = show(AGAINST + " **The days.** Two **good** ones.", FOR, SHOES + " <b>no</b>.")
    at = [page.index(x) for x in ("<h4>The case for</h4><p>Deep &#38; cold.</p></div>", "<h4>The case against</h4><p>Dense",
                                  "lighter.</p><p><strong>The days.</strong> Two <strong>good</strong> ones.</p></div>", "<h4>In your shoes</h4><p>Wait. &#60;b&#62;no",
                                  '<div class="side"><p>Decide Sunday 12/27.</p></div>')]
    assert at == sorted(at) and "<details" not in page, page
    old = show(SHOES)
    assert old.count("<h4>") == 1 and "Decide Sunday" in old and "undefined" not in old + show(), old


def test_overview_drops_off_when_it_is_old():
    d = temp_main()
    (d / "live" / "overview.md").write_text("intro\n\n## Overall (2026-12-22)\nFine.\n\n## AI and regular European (2026-12-21, run 2026-12-21T12:00Z)\nClose.\n")
    day = dt.date(2026, 12, 22)
    assert ad.overview(d, day, "2026-12-22") == {"overall": "Fine.", "pm": False, "ai": "Close.", "aiDay": "2026-12-21", "aiRun": "2026-12-21T12:00Z"}
    assert ad.overview(d, dt.date(2026, 12, 24), "2026-12-24") == {"overall": None, "ai": None}
    (d / "live" / "overview.md").write_text("## AI and regular European (2026-12-22, afternoon, run 2026-12-22T12:00Z)\nApart.\n")         # as the first afternoon update wrote it
    assert ad.overview(d, day, "2026-12-22") == {"overall": None, "ai": "Apart.", "aiDay": "2026-12-22", "aiRun": "2026-12-22T12:00Z"}
    # the read above the 15-day snow chart stays two days, like the AI one, and names its run
    (d / "live" / "overview.md").write_text("## Next 15 days (2026-12-20, run 2026-12-20T12:00Z)\n**My read.** Snow.\n")
    assert ad.overview(d, day, "2026-12-22") == {"overall": None, "ai": None, "plume": "**My read.** Snow.", "plumeDay": "2026-12-20", "plumeRun": "2026-12-20T12:00Z"}
    assert ad.overview(d, dt.date(2026, 12, 23), "2026-12-23") == {"overall": None, "ai": None}
    assert ad.overview(ROOT / "nowhere", day, "2026-12-22") == {"overall": None, "ai": None}


DAYS = """<!-- days: 2026-12-26 to 2026-12-27 -->
It snowed.

<!-- days: 2026-12-28 to 2026-12-29 -->
The Rockies go quiet.
Still quiet.

Colorado stays dry all week.

<!-- days: 2027-01-02 to 2027-01-03; hangs on -->
It hangs on the trough."""


def test_the_days_each_paragraph_covers():
    d, day = temp_main(), dt.date(2026, 12, 28)
    def read(text):  # noqa: E306
        (d / "live" / "overview.md").write_text(f"intro\n\n## Overall (2026-12-28, morning)\n{text}\n\n## Utah (2026-12-28, morning)\nSnow. <!-- note -->\n", encoding="utf-8")
        return ad.overview(d, day, "2026-12-28")
    got, plain = read(DAYS), "It snowed.\n\nThe Rockies go quiet.\nStill quiet.\n\nColorado stays dry all week.\n\nIt hangs on the trough."
    assert got["overall"] == plain and got["utah"] == "Snow." and ad.story(DAYS)[2] == []
    assert got["story"] == [{"from": "2026-12-26", "to": "2026-12-27", "hangs": False, "text": "It snowed."},
                            {"from": "2026-12-28", "to": "2026-12-29", "hangs": False, "text": "The Rockies go quiet.\nStill quiet."},
                            {"from": None, "to": None, "hangs": False, "text": "Colorado stays dry all week."},
                            {"from": "2027-01-02", "to": "2027-01-03", "hangs": True, "text": "It hangs on the trough."}]
    # a line apart from its paragraph, or right under the one before
    assert read(DAYS.replace("-->\n", "-->\n\n").replace("\n\n<!--", "\n<!--")) == got
    # none at all: as before, to the byte
    assert ad.story("A.\n\n\nB -> C.  \nDays: a few.") == ("A.\n\n\nB -> C.  \nDays: a few.", [], []) and read(plain) == {k: v for k, v in got.items() if k != "story"}
    # one that can't be read never shows, and takes no other paragraph with it
    line = "<!-- days: 2026-12-28 to 2026-12-29 -->"
    for bad in ("<!-- days: 2026-12-32 to 2026-12-33 -->", "<!-- days: 2026-12-29 to 2026-12-28 -->", "<!-- days: Monday to Tuesday -->", "<!-- 2026-12-28 to 2026-12-29 -->", "<!-- days: 2026-12-28 to 2026-12-29",
                "<!- days: 2026-12-28 to 2026-12-29 ->", "days: 2026-12-28 to 2026-12-29 -->", "<-- days: 2026-12-28 to 2026-12-29 -->", "days: 2026-12-28 to 2026-12-29", "<!-- days: 2026-12-28 to 2026-12-29; maybe -->"):
        x = read(DAYS.replace(line, bad))
        assert x["overall"] == plain and x["story"][1] == {"from": None, "to": None, "hangs": False, "text": "The Rockies go quiet.\nStill quiet."}, (bad, x)
        assert x["story"][::3] == got["story"][::3] and len(ad.story(DAYS.replace(line, bad))[2]) == 1, bad
    # the maps and charts a line names; one the app doesn't have is told of, and the rest still count
    x = read(DAYS.replace(line, line.replace(" -->", "; show: pattern, days -->")).replace("; hangs on", "; hangs on; show: lows,runs"))
    assert x["story"][1]["show"] == ["pattern", "days"] and x["story"][3]["show"] == ["lows", "runs"] and x["story"][3]["hangs"] and "show" not in x["story"][0] and x["overall"] == plain
    bad = DAYS.replace(line, line.replace(" -->", "; show: lows, plume -->"))
    assert read(bad)["story"][1]["show"] == ["lows"] and len(ad.story(bad)[2]) == 1 and "'plume'" in ad.story(bad)[2][0]
    for bad in ("<!-- days: 2026-12-28 to 2026-12-29; show: lows, runs", "days: 2026-12-28 to 2026-12-29; show lows, runs -->", "<!-- days: 2026-12-28 to 2026-12-29; show: -->",
                "<!-- days: 2026-12-28 to 2026-12-29; show: plume", "days: 2026-12-28 to 2026-12-29; show: lows and runs", "days: 2026-12-28 to 2026-12-29; show: plume -->", "days: 2026-12-28 to 2026-12-29; show:", "<!-- days: 2026-12-28 to 2026-12-29; show: 15-day"):
        assert read(DAYS.replace(line, bad))["overall"] == plain, bad
    # the paragraph's own words stay, whether or not they begin like a name
    for more, left in (("size matters here.", "size matters here."), ("snow falls Friday.", "snow falls Friday."), ("snow falls Friday", "snow falls Friday"), ("lows, runs It snowed.", "It snowed."), ("runs It snowed.", "It snowed."),
                       ("Snow falls Friday.", "Snow falls Friday.")):
        t, p, wrong = ad.story(f"A. <!-- days: 2026-12-28 to 2026-12-29; show: {more}")
        assert t.split() == ["A.", *left.split()] and len(wrong) == 1, (more, t)
    # one inside a paragraph, left open or short of a bracket: the mark goes, every word stays, and it is named
    d1 = "2026-12-28 to 2026-12-29"
    for bad, words in ((f"A para <!-- days: {d1}\nB.", "A para B."), (f"A. <-- days: {d1} --> B.", "A. B."), (f"A. <!-- days: {d1} B.", "A. B."), (f"<!-- days: {d1} It snowed.", "It snowed."), (f"A. !-- days: {d1} --> B.", "A. B."),
                       (f"A. days: {d1}; hangs on\nB.", "A. B."), ("A <!-- days: 2026-12-28\nto 2026-12-29 -->\nB.", "A B."), ("It snowed at Alta. -->", "It snowed at Alta."), ("A. <!-- It snowed.", "A. It snowed."), ("A. <! B.", "A. B."),
                       ("A <!-- days: Monday to Tuesday\nB.", "A B."), (f"It snowed.<!-- days: {d1} -- >\nB.", "It snowed. B."), (f"A. <!— days: {d1} —>\nB.", "A. B."), ("A. —> B.", "A. B.")):
        x = read(bad)
        assert " ".join(x["overall"].split()) == words and ad.story(bad)[2] and not ad.MARK.search(x["overall"]), (bad, x)
    # words that only look like one
    for fine in ("Days: 3 in a row at Alta.", "Powder days: 2 of 3.", "14\" -> 12\" at Alta - for now -- and < 6\" at Vail."):
        assert ad.story(fine) == (fine, [], [])
    assert read("<!-- days: soon -->\nIt snowed.") == {"overall": "It snowed.", "pm": False, "mid": True, "ai": None, "utah": "Snow."}
    assert len(ad.story(line + "\n" + DAYS)[2]) == len(ad.story(DAYS + "\n\n" + line)[2]) == 1, "a line with no paragraph is named"
    read(DAYS)
    page = ad.build(d, NoGit(), dt.datetime(2026, 12, 28, 20, tzinfo=dt.timezone.utc), d, online=False)
    assert page["overview"]["story"] == got["story"] and "<!-" not in json.dumps(page)


def test_overview_sections_and_a_heading_it_does_not_know():
    d = temp_main()
    f = d / "live" / "overview.md"
    f.write_text("intro\n\n## Headline (2026-12-23, evening)\nStormy.\n\n## Long range (2026-12-23)\nA trough.\n\n## Utah (2026-12-23, afternoon)\nEdge.\n\n"
                 "## Colorado (2026-12-22)\nOld.\n\n## Wyoming (2026-12-23)\n\n## Outlok (2026-12-23)\nTypo.\n\n## AI and regular European (2026-12-32)\nNo such day.\n")
    got = ad.overview(d, dt.date(2026, 12, 23), "2026-12-23")
    assert got == {"overall": None, "ai": None, "headline": "Stormy.", "long": "A trough.", "utah": "Edge.", "odd": ["Outlok (2026-12-23)", "AI and regular European (2026-12-32)"]}
    page = ad.build(d, NoGit(), dt.datetime(2026, 12, 23, 20, tzinfo=dt.timezone.utc), d, online=False)
    assert "odd" not in page["overview"] and any("Outlok" in x["what"] for x in page["problems"])


def test_the_newest_update_reaches_the_page():
    d = temp_main()
    (d / "live" / "overview.md").write_text("intro\n\n## Overall (2027-01-03, afternoon)\nFine.\n")
    assert ad.overview(d, dt.date(2027, 1, 3), "2027-01-03") == {"overall": "Fine.", "pm": True, "ai": None}
    # the morning's sections, in both files; and over a day's overnight ones, the newest counts
    (d / "live" / "overview.md").write_text("intro\n\n## Overall (2027-01-03, morning)\nFine.\n\n## Utah (2027-01-03, morning)\nSnow.\n\n## AI and regular European (2027-01-03, morning, run 2027-01-03T00:00Z)\nClose.\n")
    assert ad.overview(d, dt.date(2027, 1, 3), "2027-01-03") == {"overall": "Fine.", "pm": False, "mid": True, "utah": "Snow.", "ai": "Close.", "aiDay": "2027-01-03", "aiRun": "2027-01-03T00:00Z"}
    (d / "live" / "states.md").write_text("## Utah (2027-01-03, morning)\n### Ahead\n- **Thu 1/7 · Alta:** new.\n\n## Wyoming (2027-01-03)\n### Ahead\nQuiet.\n")
    got = ad.states(d, dt.date(2027, 1, 3), "2027-01-03")
    assert (got["utah"]["mid"], got["utah"]["ahead"], "pm" in got["utah"], "mid" in got["wyoming"], got.get("odd")) == (True, "- **Thu 1/7 · Alta:** new.", False, False, None), got
    assert max(ad.dated(d)) == ("2027-01-03", "mid")
    (d / "live" / "states.md").unlink()
    (d / "live" / "overview.md").write_text("intro\n\n## Overall (2027-01-03, afternoon)\nFine.\n")
    keep = ad.sf.STANDING_START
    try:
        for start, want in ((None, None), (dt.date(2027, 1, 3), {"start": "2027-01-03", "last": ("2027-01-03", "pm")})):
            ad.sf.STANDING_START = start
            assert ad.build(d, NoGit(), dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc), d, online=False)["twice"] == want
    finally:
        ad.sf.STANDING_START = keep


def briefs_until(day):
    """The two tests below were written for briefs that stop on Jan 2 2027."""
    return mock.patch.dict(ad.brief_files.__globals__, NO_BRIEF_FROM=day)


@briefs_until("2027-01-03")
def test_words_after_the_last_brief_take_nothing_from_it():
    """The briefs stop (Jan 3 2027): their last text, link and question day must not stand on the page as today's, nor in a saved update."""
    d, read = temp_main(), lambda: ad.build(d, NoGit(), dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc), d, online=False)
    for name in ("forecasts", "decisions", "timing", "reported", "experts"):
        shutil.copy(DAY / "live" / f"{name}.csv", d / "live")
    (d / "live/briefs/2027-01-02.md").write_text(BRIEF + "\n## On the radar\n- **Fri 1/8 · Alta:** old. **Question:** free?\n", encoding="utf-8")
    over, states = d / "live" / "overview.md", d / "live" / "states.md"
    over.write_text("## Overall (2027-01-02, afternoon)\nFine.\n", encoding="utf-8")
    page = read()                                                               # the last brief's own day, and the night after it: as ever
    assert page["brief"]["day"] == "2027-01-02" and page["brief"]["url"] and page["brief"]["picture"] == "Trough." and page["twice"] is None
    over.write_text("## Long range (2027-01-03)\nWet.\n", encoding="utf-8")       # the next update left Overall out
    states.write_text("## Utah (2027-01-03)\n### Ahead\n- **Fri 1/8 · Alta:** new. **Question:** still free?\n", encoding="utf-8")
    page = read()
    b = page["brief"]
    assert (b["day"], b["url"], b["issued"], b["regions"]) == ("2027-01-03", None, None, {}) and not any(b[k] for k in ("lead", "pmLead", "picture", "radar", "fell"))
    assert [x["ask"] for x in b["rows"]] == ["still free?"] and "Trough" not in json.dumps(page) and page["overview"]["overall"] is None
    assert page["twice"] == {"start": "2027-01-03", "last": ("2027-01-03", "am")}, "on with the 7 pm grading off too; an update without Overall still came in"
    states.write_text("", encoding="utf-8")
    assert read()["brief"]["rows"] == []
    kept = ad.su.snapshot(d, dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc), None)
    assert (kept["written"], kept["brief"]["day"], kept["brief"]["url"], kept["brief"]["lead"]) == ("2027-01-03", "2027-01-03", None, "")
    page = read()
    (d / "live/briefs/2027-01-03.md").write_text(BRIEF, encoding="utf-8")       # a file of a later day is a standing note, whatever is in it
    assert read() == page


@briefs_until("2027-01-03")
def test_an_update_that_dated_only_the_states_ends_the_brief_too():
    d, now = temp_main(), dt.datetime(2027, 1, 4, 3, tzinfo=dt.timezone.utc)
    (d / "live/briefs/2027-01-02.md").write_text(BRIEF, encoding="utf-8")
    (d / "live/overview.md").write_text("## Overall (2027-01-02, afternoon)\nLast week's.\n", encoding="utf-8")
    states = d / "live/states.md"
    states.write_text("## Utah (2027-01-03, afternoon)\n### Why\nNew.\n\n## Notes (2027-01-04)\nA day too far.\n", encoding="utf-8")
    page = ad.build(d, NoGit(), now, d, online=False)
    assert (page["written"], page["brief"]["day"], page["brief"]["url"], page["overview"]["overall"]) == ("2027-01-03", "2027-01-03", None, None)
    assert page["states"]["utah"]["why"] == "New." and "Trough" not in json.dumps(page) and "Last week" not in json.dumps(page)
    assert page["twice"] == {"start": "2027-01-03", "last": ("2027-01-03", "pm")}, "a date still to come is no update"
    states.write_text("## Utah (2027-01-02, afternoon)\n### Why\nSame day.\n", encoding="utf-8")
    assert ad.build(d, NoGit(), now, d, online=False)["brief"]["url"], "the brief's own day: it stands"


def test_the_page_names_no_brief_where_there_is_none():
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    code = pick("  const thatBrief =", "  const oldNote =") + pick("  const askKey =", "    /* \"Did you ski\"").rstrip().rstrip(",") + ";" + pick("  function radar(b)", "  function outlook") + """
      const esc = (x) => x, md = (x) => x, markdown = (x) => x || "";
      let D;
      const at = (brief) => { D = { brief }; return [thatBrief(), paper(), askKey({ when: "Fri 1/8" }), radar({ rows: [], radar: "" })]; };
      console.log(JSON.stringify([at({ day: "2027-01-02", url: "u" }), at({ day: "2027-01-03", url: null })]));"""
    had, none = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert had[:3] == ['<p><a href="u">Read the 2027-01-02 brief</a></p>', "brief", "asked-2027-01-02-Fri 1/8"], had
    assert none == ["<p>This update has no words here.</p>", "update", "asked-2027-01-03-Fri 1/8", "<br><p>This update has no words here.</p>"], none


def test_short_range_hours_past_the_first_day():
    """app.js hours(), run by node: the short-range chart is drawn fainter from 24 h after the run began, whatever the next report; each total under it names its hours and says if it reaches past that."""
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    code = pick("  const day =", "  const inch =") + pick("  function underHours(", "  function fell(d)") + pick("  function axis(", "  function models(") + """
      const [h, run, d] = JSON.parse(process.argv[1]), D = { short: { d } }, chart = { clientWidth: 358 }, words = {}, esc = (x) => x, $ = (id) => (id === "#hours" ? chart : words);
      hours(h, run);
      console.log(JSON.stringify([chart.innerHTML, words.innerHTML]));"""

    def under(run, report, inches=0.1, hours=range(1, 61)):
        t0 = dt.datetime.fromisoformat(run + ":00+00:00")
        h = [{"t": (t0 + dt.timedelta(hours=k)).strftime("%Y-%m-%dT%H:%MZ"), "in": inches(k) if callable(inches) else inches} for k in hours]
        svg, html = json.loads(subprocess.run(["node", "-e", code, json.dumps([h, run + "Z", report])], capture_output=True, text=True, check=True).stdout)
        bars = re.findall(r'fill="var\(--indigo\)"( class="late")?/>', svg)
        assert [bool(x) for x in bars] == [k > 24 for k in hours] and svg.count('class="day"') == (max(hours) > 24)
        return [x.split("<br>") for x in re.findall(r'<p class="small">(.*?)</p>', html)]

    why = lambda t: [f"Fainter after {t}, a day after the run began: we trust this model less that far out."]
    # Loaded in the afternoon, the 12z run: the first day ends at the report.
    assert under("2026-12-24T12:00", "2026-12-25") == [why("Fri 5 AM"), [
        'Thu 5 AM to Fri 5 AM, up to the report: 2.4"', 'Thu 9 AM to 4 PM, lifts running: 0.7"', 'Thu 4 PM to Fri 9 AM, before lifts: 1.7" (partly fainter)',
        'Fri 9 AM to 4 PM, lifts running: 0.7" (fainter)', 'Fri 4 PM to Sat 9 AM, before lifts: 1.7" (fainter)', 'Sat 9 AM to 4 PM, lifts running: 0.7" (fainter)']]
    # Late in the evening, the 00z run: solid for 24 hours, not the 12 to the report, whose total says where it starts.
    said = under("2026-12-25T00:00", "2026-12-25")
    assert said[0] == why("Fri 5 PM") and said[1][:4] == [
        'Thu 5 PM to Fri 5 AM, up to the report: 1.2"', 'Thu 5 PM to Fri 9 AM, before lifts: 1.6"', 'Fri 9 AM to 4 PM, lifts running: 0.7"', 'Fri 4 PM to Sat 9 AM, before lifts: 1.7" (partly fainter)'], said
    # At 4:30 am, the 06z run: that day's lifts are inside the first day.
    said = under("2026-12-24T06:00", "2026-12-24")
    assert said[0] == why("Thu 11 PM") and said[1][:3] == ['Wed 11 PM to Thu 5 AM, up to the report: 0.6"', 'Wed 11 PM to Thu 9 AM, before lifts: 1.0"', 'Thu 9 AM to 4 PM, lifts running: 0.7"'], said
    # The oldest run the page takes, 36 hours: everything still to come is fainter, the next report's total too.
    said = under("2026-12-24T00:00", "2026-12-26")
    assert said[0] == why("Thu 5 PM") and 'Fri 5 AM to Sat 5 AM, up to the report: 2.4" (fainter)' in said[1], said
    # A run that stops at 24 hours has nothing fainter; next to no snow; an hour missing in a total's middle or at its end takes that total out.
    assert under("2026-12-24T12:00", "2026-12-25", hours=range(1, 25)) == [['Thu 5 AM to Fri 5 AM, up to the report: 2.4"', 'Thu 9 AM to 4 PM, lifts running: 0.7"']]
    assert under("2026-12-24T12:00", "2026-12-25", 0.005)[1:] == [['Thu 5 AM to Fri 5 AM, up to the report: 0.1"'], ['Under 0.3" in any full night or ski day this run covers.']]
    # Dry until the part-night the run ends in, which holds 3.9": the words speak of full ones only.
    assert under("2026-12-24T00:00", "2026-12-25", lambda k: 0.3 if k >= 48 else 0)[1:] == [['Thu 5 AM to Fri 5 AM, up to the report: 0.0" (partly fainter)'], ['Under 0.3" in any full night or ski day this run covers.']]
    for gone in (15, 24):
        said = under("2026-12-24T12:00", "2026-12-25", hours=[k for k in range(1, 61) if k != gone])
        assert said[1][0] == 'Thu 9 AM to 4 PM, lifts running: 0.7"' and said[1][1].startswith("Fri 9 AM"), said


def test_the_title_when_none_was_written():
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    code = pick("  const sentence =", "  /* ---- shared") + pick("  const opening =", "  /* What it is like out there") + "process.stdout.write(JSON.stringify(JSON.parse(process.argv[1]).map(opening)))"
    long = "Colorado is having its powder day right now: Snowmass and Copper reported 7\" this morning, and Winter Park, which got less, has 6\". More."
    texts = [long, "Dry through Monday. Then snow.", "A storm aims at Mt. Baker with 1.5 inches of water. Next.", "**Cold** and [clear](https://x.y/z.html) on Friday.\n\nMore.", "", None]
    out = json.loads(subprocess.run(["node", "-e", code, json.dumps(texts)], capture_output=True, text=True, check=True).stdout)
    assert out == ["Colorado is having its powder day right now", "Dry through Monday", "A storm aims at Mount Baker with 1.5 inches of water", "Cold and clear on Friday",
                   "Across the West", "Across the West"], out


def test_a_short_updates_number_after_9_pm_is_never_the_one_we_are_judged_by():
    """graded(): the scorer refuses it (score_forecasts.late_row), so the page's "how our last calls did" does too."""
    head = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,pw_ml,pw_lo,pw_hi,method,writer\n"
    line = "2026-12-28,CLN,2026-12-28,2026-12-28,,,,{},low,system,,1,20,2026-12-29,2026-12-29,,,,m18,opus-5.5/{}\n"
    reported = "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n2026-12-29,alta,9,reported,,,9:00am,2026-12-29,x,report,,\n"
    ours = lambda clock: ad.graded(temp_main(reported=reported, forecasts=head + line.format(5, "afternoon") + line.format(12, f"short@{clock}")), dt.date(2026, 12, 30))["CLN"][0]["ml"]  # noqa: E731
    assert (ours("18:20"), ours("23:31")) == (12, 5)


def test_what_a_short_update_saw_is_on_the_page():
    """app.js looked(), and a card's trend naming the short update's clock."""
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    code = js[js.index("  const mtDay ="):js.index("  const plus")] + js[js.index("  function looked()"):js.index("  /* What is different from the update before")] + """
      const wd = (s) => "Mon", esc = (s) => s, inline = (s) => s, D = { overview: {} }, today = mtDay(new Date().toISOString());
      let OLD = null;
      const out = [looked()];
      D.overview.look = { day: today, at: "4:41 pm", text: "Nothing moved." };
      out.push(looked());
      D.overview.look = { ...D.overview.look, day: "2020-01-06" };
      out.push(looked());
      OLD = {};
      console.log(JSON.stringify([...out, looked()]));
    """
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got == ["", '<p class="sub"><b>Looked again at 4:41 pm.</b> Nothing moved.</p>', '<p class="sub"><b>Looked again Mon at 4:41 pm.</b> Nothing moved.</p>', ""], got
    assert "${looked()}${picker()}" in js and "t.at ? ` ${t.at}`" in js


def test_the_old_words_note():
    """app.js oldWords(), run by node with a set clock: the one-brief rule while there is no start day, then the three updates' rule, at the hours the
    missed-run alert uses."""
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]
    cases = [("2027-01-03T13:59Z", None), ("2027-01-03T16:40Z", None),                                                     # the start day, 6:59 and 9:40 am MST
             ("2027-01-03T16:40Z", ["2027-01-03", "am"]), ("2027-01-03T20:00Z", ["2027-01-03", "am"]), ("2027-01-03T20:00Z", ["2027-01-03", "mid"]),
             ("2027-01-03T22:59Z", ["2027-01-03", "mid"]), ("2027-01-03T23:00Z", ["2027-01-03", "mid"]),                       # 3:59 and 4 pm
             ("2027-01-04T13:59Z", ["2027-01-03", "pm"]), ("2027-01-04T15:00Z", ["2027-01-03", "pm"]), ("2027-01-04T15:00Z", ["2027-01-04", "am"]),
             ("2027-07-01T21:59Z", ["2027-07-01", "mid"]), ("2027-07-01T22:00Z", ["2027-07-01", "mid"]),                    # 4 pm MDT
             ("2026-12-28T02:59Z", ["2026-12-27", "mid"]), ("2026-12-28T03:00Z", ["2026-12-27", "mid"])]                    # the day before the afternoon one moved: 8 pm
    code = (pick("  const mtDay =", "  const plus") + pick("  const plus =", "  const inch") + pick("  function oldWords()", "  function askCount") + """
      const day = (s) => new Date(s + "T12:00:00"), wd = (s) => s, md = () => "", dayName = (s) => s, Real = Date;
      let D, SET = null, OLD = null;
      const at = (now, brief, last, saved = null) => {
        SET = saved;
        D = { brief: { day: brief }, twice: last === undefined ? null : { start: now < "2027" ? "2026-12-27" : "2027-01-03", last }, made: now };
        globalThis.Date = class extends Real { constructor(...a) { super(...(a.length ? a : [now])); } static now() { return Real.parse(now); } };
        return oldWords().replace(/<[^>]+>/g, "");
      };
      console.log(JSON.stringify([[at("2026-12-23T19:30Z", "2026-12-22"), at("2026-12-23T20:30Z", "2026-12-22"),   // off: 12:30 and 1:30 pm
        at("2027-01-05T15:00Z", "2027-01-02", ["2027-01-03", "am"])],                                                 // two updates missed
        [["2026-12-24T22:00Z", "2026-12-23"], ["2027-01-05T15:00Z", "2027-01-02", ["2027-01-03", "am"]], ["2027-01-05T15:00Z", "2027-01-02", null],
          ["2026-12-23T22:00Z", "2026-12-23"]].map(([now, brief, last]) => at(now, brief, last, "a saved copy")),       // no signal
        """ + json.dumps(cases) + """.map(([now, last]) => at(now, "2027-01-02", last))]));
    """)
    (off, on, stale), saved, got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert off == "" and on.startswith("These words are old."), (off, on)
    assert stale.endswith("the overnight update on 2027-01-03, about 51 hours ago."), stale
    assert saved == ["These words are from 2026-12-23.", "These words are from 2027-01-03.", "These words are from 2027-01-02.", ""], saved
    assert "still updating" not in "".join([stale] + saved + got)
    words = "The {} update hasn't come in. Our words, snow numbers and calls below are from {}."
    assert got == ["", words.format("overnight", "2027-01-02 "), "", words.format("morning", "the overnight update on 2027-01-03, about 8 hours ago"), "",
                   "", words.format("afternoon", "the morning update on 2027-01-03, about 6 hours ago"),
                   "", words.format("overnight", "the afternoon update on 2027-01-03, about 18 hours ago"), "",
                   "", words.format("afternoon", "the morning update on 2027-07-01, about 6 hours ago"),
                   "", words.format("afternoon", "the morning update on 2026-12-27, about 10 hours ago")], got
    import check_freshness as cf
    keep = cf.NO_BRIEF_FROM
    try:
        for (when, last), note in zip(cases, got):
            cf.NO_BRIEF_FROM = "2026-12-27" if when < "2027" else "2027-01-03"
            text = f"## Overall ({last[0]}{dict(mid=', morning', pm=', afternoon').get(last[1], '')})\n" if last else "intro\n"
            assert bool(cf.check_updates(text, dt.datetime.fromisoformat(when.replace("Z", "+00:00")))[1]) == bool(note), (when, last)
    finally:
        cf.NO_BRIEF_FROM = keep


def test_a_past_call_names_its_update():
    if not shutil.which("node"):
        return
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    a = js.index("  function trend(k)")
    code = "const wd = (s) => s, plus = (s) => s, esc = (s) => s, g = (n) => n, D = {};" + js[a:js.index("\n  }\n", a) + 5] + """
      console.log(trend({ ml: 8, change: { by: 1, since: "Mon" }, trend: [{ day: "Tue", pm: false, ml: 5 }, { day: "Tue", pm: false, mid: true, ml: 6 }, { day: "Tue", pm: true, ml: 7 }] }));"""
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout
    assert 'Tue 5", Tue morning 6", Tue pm 7"' in out, out


def test_old_model_runs_are_named_not_shown():
    d = pathlib.Path(tempfile.mkdtemp())
    for k in ad.REGIONS:
        (d / f"snow-{k}.json").write_text(json.dumps({"run": "2026-12-20T00:00Z", "frames": [{"morning": "2026-12-23"}], "sites": {"CLN": [3.0]}}))
    for name in ("flow", "track", "total", "compare"):
        (d / f"{name}.json").write_text(json.dumps({"run": "2026-12-20T00:00Z"}))
    data = ad.build(DAY, NoGit(), NOW, d, online=False)
    why = {p["what"]: p["why"] for p in data["problems"]}
    assert "2026-12-20" in why["NBM by resort"] and "a flow map from the last 36 hours" in why and "a storm track map from the last 36 hours" in why and data["sites"]["CLN"]["mornings"] == []


def test_new_snow_by_day_is_the_report_then_ours_then_nbm():
    box = lambda at, x: {"at": f"{at}Z", "steps": 4, "in": x, "share": 0}
    call = {"first": "2026-12-28", "last": "2026-12-29", "ml": 9, "split": [box("2026-12-27T12:00", 6.5), box("2026-12-28T12:00", 2.5)]}
    nbm = [{"d": f"2026-12-{d}", "nbm": x} for d, x in ((26, 1.0), (27, 2.0), (28, 4.0), (29, 4.0), (30, 0.4))] + [{"d": "2026-12-31", "nws": 3}]
    air = {f"2026-12-{d}T{h}:00Z": (t, 1) for d, h, t in ((25, 18, -9), (26, 12, -9), (28, 12, -5), (30, 18, -2))}
    got = ad.new_snow([{"d": "2026-12-25", "in": None}, {"d": "2026-12-26", "in": 12.0, "water": 0.9}], [call], nbm, air)
    assert {d: (x["in"], x["from"], x["before"], x["heavy"]) for d, x in got.items()} == {
        "2026-12-26": (12, "report", None, False), "2026-12-27": (2, "nbm", 12, False),          # 13:1; the day after skis that same snow
        "2026-12-28": (7, "ours", 2, True), "2026-12-29": (2, "ours", 7, True), "2026-12-30": (.4, "nbm", 2, True)}
    assert not any("guess" in x for x in got.values())
    there = ad.new_snow([{"d": "2026-12-26", "in": 12.0, "water": 1.4}], [call], nbm, air, True)
    assert [d for d, x in there.items() if x.get("guess")] == ["2026-12-28", "2026-12-29"] and there["2026-12-26"]["heavy"] and round(there["2026-12-26"]["ratio"], 1) == 8.6      # the report's own water; no word but heavy for the thaw on the 30th
    assert "ratio" not in there["2026-12-30"]


def test_tomorrows_nws_number_survives_the_evening():
    """At 8 pm the newest grid has lost tomorrow's first two steps: they come from the grid before, and the morning says so."""
    row = {"t_lo_f": 10, "t_hi_f": 20, "wind_mph": 5, "wind_dir": "W", "gust_mph": 9, "sky": [10, 10], "wx": "", "pop": 0}
    site = lambda issued, t0, xs: {"sites": {"STORM": {"wfo": "GJT", "update": issued, "fetched": issued, "rows": [
        row | {"t": (dt.datetime.fromisoformat(t0) + dt.timedelta(hours=6 * i)).strftime("%Y-%m-%dT%H:%MZ"), "snow_in": x} for i, x in enumerate(xs)]}}}
    git = Git({"runs/nws/202612221117.json": json.dumps(site("2026-12-22T11:00+00:00", "2026-12-22T06:00", [0, 1.0, 2.0, 1.0, 1.0, 0, 0, 0, 0])),
               "runs/nws/202612230217.json": json.dumps(site("2026-12-23T02:00+00:00", "2026-12-23T00:00", [0.2, 3.0, 0.5, 0, 0, 0]))})
    at = dt.datetime(2026, 12, 23, 3, tzinfo=ad.UTC)
    got = {m["d"]: m for m in ad.models(git, "runs", at, [], ROOT / "nowhere")[0]["STORM"]["mornings"]}
    assert (got["2026-12-23"]["nws"], got["2026-12-23"]["nwsParts"]) == (7.0, True), got      # 1 + 2 + 1 + 3: the step under way isn't the 0.2 left of it
    assert got["2026-12-24"] == {"d": "2026-12-24", "nws": .5}


def test_a_stalled_nws_read_gives_no_day_a_tag():
    row = {"t_lo_f": 10, "t_hi_f": 20, "wind_mph": 5, "wind_dir": "W", "gust_mph": 9, "snow_in": 0.0, "sky": [10, 10], "wx": "", "pop": 0}
    site = lambda read: {"wfo": "BOU", "update": "2026-12-22T00:00:00+00:00", "fetched": read, "rows": [row | {"t": f"2026-12-22T{h}:00Z"} for h in (12, 18)]}

    class Nws(NoGit):
        def newest(self, branch, folder, *a):
            if folder != "runs/nws":
                raise OSError("no branch")
            return ["runs/nws/202612221400.json"]

        def read(self, *a):
            return json.dumps({"sites": {"CABTP": site("2026-12-22T14:00+00:00"), "STORM": site("2026-12-21T20:00+00:00")}})
    data = ad.build(DAY, Nws(), NOW, pathlib.Path(tempfile.mkdtemp()), online=False)
    assert [(x["tag"], x["new"]) for x in data["sites"]["CABTP"]["days"]] == [("great", {"in": 6.0, "from": "report"})] and data["sites"]["STORM"]["days"] == []
    assert "not read for over 18 h: Steamboat" in next(p["why"] for p in data["problems"] if p["what"] == "NWS grid")


def test_missing_models_are_named_and_a_saved_day_reads():
    data = ad.build(DAY, NoGit(), dt.datetime(2026, 12, 23, 18, tzinfo=ad.UTC), pathlib.Path(tempfile.mkdtemp()), online=False)
    named = [p["what"] for p in data["problems"]]
    assert not set(named) & set(ad.OURS), named
    assert {"rarity", "NBM by resort", "NWS grid", "Ensembles", "snow map, Utah", "flow map", "storm track map", "total snow map", "European AI ensemble"} <= set(named)
    assert data["brief"]["lead"] and data["brief"]["picture"] and all(s["fell"]["stake"] and s["mornings"] == [] for s in data["sites"].values())
    json.dumps(data)


def test_no_page_without_our_own_files():
    out = pathlib.Path(tempfile.mkdtemp())
    (out / "app.json").write_text("last good")
    real, ad.Git = ad.Git, NoGit
    try:
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert ad.main(["--out", str(out), "--main", str(temp_main())]) == 1
    finally:
        ad.Git = real
    assert "::error::brief" in err.getvalue() and (out / "app.json").read_text() == "last good"


def test_page_scripts_parse_and_generated_data_stays_out_of_main():
    if shutil.which("node"):
        for f in ("app.js", "bands.js", "maps.js"):
            subprocess.run(["node", "--check", str(ROOT / "app" / f)], check=True)
    if (ROOT / ".git").exists():
        assert not subprocess.run(["git", "-C", str(ROOT), "ls-files", "app/data"], capture_output=True, text=True).stdout


def in_node(parts, script):
    """app.js pieces, each from one text up to the next, run by node with its small shared helpers; what the script logs as JSON."""
    js = (ROOT / "app" / "app.js").read_text(encoding="utf-8")
    code = "".join(js[js.index(a):js.index(b, js.index(a))] for a, b in [("  const day = (s)", "  const store ="), *parts])
    pre = 'const esc = (x) => String(x ?? ""), code = (c) => c, cap = (s) => s, markdown = (x) => x; let D, SET = null, OLD = null;\n'
    return json.loads(subprocess.run(["node", "-e", pre + code + script], capture_output=True, text=True, check=True).stdout)


def test_the_inches_beside_a_call_are_for_its_best_day():
    """The Dec 26 2026 update: a call over two storms, its best day in the second."""
    if not shutil.which("node"):
        return
    got = in_node([("  const range = (a, b)", "  const code ="), ("  function callText(", "  const ramp =")], """
      const asOf = () => "2026-12-26", k = (first, last, ml) => ({ first, last, ml, lo: 1, hi: 40, dates: first, issued: "x" });
      D = { issued: "x", regions: { utah: { sites: ["CLN"] } }, sites: { CLN: { calls: [k("2026-12-31", "2027-01-01", 9), k("2027-01-02", "2027-01-03", 16)] } } };
      const c = (best) => callText("utah", { site: "CLN", from: "2026-12-31", to: "2027-01-03", best, conf: "low" })[1].match(/likely (\\d+)/)[1];
      console.log(JSON.stringify([c("2027-01-03"), c("2026-12-31"), c("")]));""")
    assert got == ["16", "9", "9"], got


def test_no_arrow_between_different_mornings():
    """The Dec 26 2026 update: 10" for three mornings, then 3" for the last one, with 2" and 12" reported between."""
    if not shutil.which("node"):
        return
    got = in_node([("  function changed()", "  /* Storms where newer")], """
      const k = (a, b, ml) => ({ first: `2026-12-${a}`, last: `2026-12-${b}`, dates: a === b ? `Dec ${a} morning report` : `Dec ${a}-${b} morning reports`, ml, band: [1, 2] });
      const say = (now, was, ...snow) => {
        D = { overview: {}, sites: { JHRV: { fell: { days: snow.map(([d, x]) => ({ d: `2026-12-${d}`, in: x })) } } }, updates: { changed: { since: "2026-12-26T01:00Z", calls: [], numbers: [{ site: "JHRV", now: [now], was: [was] }] } } };
        const h = changed();
        return [h.includes("<svg"), h.match(/<li>(.*)<[/]li>/)[1].replace(/<[^>]+>/g, "").trim()];
      };
      console.log(JSON.stringify([say(k(27, 27, 3), k(25, 27, 10), [24, 1], [25, 2], [26, 12]), say(k(27, 27, 3), k(25, 27, 10), [25, 2], [26, null]),
        say(k(27, 28, 3), k(25, 27, 10), [25, 2], [26, 12]), say(k(25, 27, 8), k(25, 27, 10)),
        say({ ...k(27, 27, 3), rest: true }, { ...k(26, 27, 9), rest: true }, [26, 6]), say({ ...k(26, 27, 8), rest: true }, { ...k(26, 27, 9), rest: true }),
        say({ ...k(26, 27, 9), rest: true }, k(25, 27, 10), [25, 2])]));""")
    assert got == [[False, 'JHRV, Dec 27: 3" more after 14" reported, was 10" for Dec 25-27'], [False, 'JHRV, Dec 27: 3" was 10" for Dec 25-27'],
                   [False, 'JHRV, Dec 27-28: 3" was 10" for Dec 25-27'], [True, 'JHRV, Dec 25-27: 8" was 10"'],
                   [False, 'JHRV, Dec 27: 3" still to come after 6" reported, was 9" still to come for Dec 26-27'], [True, 'JHRV, Dec 26-27: 8" still to come was 9"'],
                   [False, 'JHRV, storm under way: 9" still to come for Dec 26-27 our storm total was 10" for Dec 25-27']], got


def test_the_short_range_table_names_the_models_it_has():
    if not shutil.which("node"):
        return
    got = in_node([("  function shortRange(", "  /* What each stake reported")], """
      const amount = (v) => `${Math.round(v)}"`, say = (short, center) => {
        D = { sites: { STORM: { name: "Steamboat", short: short[0] }, SMASS: { name: "Snowmass", short: short[1] } }, runs: { rrfs: { STORM: "2026-12-23T12:00Z", SMASS: "2026-12-23T12:00Z" } },
              short: { d: "2026-12-24", hrrr: "2026-12-23T18:00Z", center } };
        const h = shortRange(["STORM", "SMASS"]);
        return [[...h.matchAll(/<th class="n">(.*?)</g)].map((m) => m[1]).join(), h.match(/<p class="sub">(.*?)<[/]p>/)[1], (h.match(/[A-Z][a-z]+ has proven better/) || [""])[0], (h.match(/CAIC WRF 2 km [0-9].*?[.]/) || [""])[0], h.includes("Aspen Highlands")];
      };
      console.log(JSON.stringify([say([{ hrrr: 3, rrfs: 4, center: 2 }, { hrrr: 1, rrfs: 2, center: 0 }], { STORM: "2026-12-23T12:00Z", SMASS: "2026-12-23T06:00Z" }), say([{ hrrr: 3, rrfs: 4 }, { hrrr: 1, rrfs: 2 }], {}),
        say([{ hrrr: 0, rrfs: 0, center: 0 }, { hrrr: 0, rrfs: 0, center: 0.1 }], { STORM: "2026-12-23T12:00Z", SMASS: "2026-12-23T12:00Z" }), say([{ hrrr: 0, rrfs: 0, center: 1 }, { hrrr: 0, rrfs: 0 }], { STORM: "2026-12-23T12:00Z" })]));""")
    new = "New snow for Thu Dec 24's morning report, from {} short-range models. Not our forecast."
    assert got == [["HRRR,Utah RRFS,CAIC WRF 2 km", new.format("three"), "None has proven better", "CAIC WRF 2 km 12z 12/23, 06z 12/23 (Snowmass).", True],
                   ["HRRR,Utah RRFS", new.format("two"), "Neither has proven better", "", False],
                   ["", "No new snow for Thu Dec 24's morning report in any of the three short-range models.", "", "CAIC WRF 2 km 12z 12/23.", False],
                   ["HRRR,Utah RRFS,CAIC WRF 2 km", new.format("three"), "None has proven better", "CAIC WRF 2 km 12z 12/23.", False]], got


def test_a_page_brought_back_with_no_signal_says_how_old_it_is():
    if not shutil.which("node"):
        return
    got = in_node([("  function ageNote()", "  (async () =>"), ("      const newer = async", "      document.addEventListener(\"visib")], """
      const el = { hidden: true, innerHTML: "" }, WORDS = "w", document = { hidden: false }, Now = Date.now;
      let loads = 0, waits = false, offer = null;
      const location = { search: "", reload: () => loads++ }, $ = (s) => (s === "#stale" ? el : offer);
      AbortSignal.timeout = () => ((waits = true), new AbortController().signal);
      D = { made: new Date(Now() - 6e5).toISOString(), brief: {} };
      const back = async (hours, answer) => {
        Date.now = () => Now() + hours * 36e5;
        globalThis.fetch = () => (answer ? Promise.resolve({ json: () => answer }) : Promise.reject(Error("no signal")));
        await newer();
        return [el.hidden, el.innerHTML.slice(0, 40), loads];
      };
      (async () => {
        ageNote();
        const out = [el.hidden, await back(3), await back(19), await back(30, { made: D.made })];
        offer = {};
        out.push(await back(35), await back(35, { made: "x" }), waits);
        console.log(JSON.stringify(out));
      })();""")
    assert got == [True, [True, "", 0], [False, "This page was last updated 19 h ago. Che", 0], [False, "This page was last updated 30 h ago. Che", 0],
                   [False, "This page was last updated 30 h ago. Che", 0], [False, "This page was last updated 30 h ago. Che", 1], True], got


def test_the_two_ensembles_chart_is_in_mountain_time():
    """compare.json's times are UTC: a 00z run's days are 5 pm the day before."""
    if not shutil.which("node"):
        return
    got = in_node([("  async function versus()", "  const says =")], """
      const el = { clientWidth: 1200 }, $ = (s) => (s === "#versus" ? el : {});
      D = { overview: {}, sites: {} };
      const getJSON = async () => ({ run: "2026-12-26T00:00Z", days: ["2027-01-01T00:00Z", "2027-01-01T12:00Z"].map((t) => ({ t, west: [1, 2], match: 9 })) });
      versus().then(() => console.log(JSON.stringify([[...el.innerHTML.matchAll(/y="232"[^>]*>([^<]+)/g)].map((x) => x[1]), [...el.innerHTML.matchAll(/<b>([^<]+)/g)].map((x) => x[1].replace(/\\s/g, " "))])));""")
    assert got == [["Dec 31", "Jan 1"], ["Thu Dec 31, 5 PM", "Fri Jan 1, 5 AM"]], got


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
