"""Tests for a storm under way: the row for what is left of it, on the app's card, in the boxes, in the grading, and rest_of_storm.py.
python3 pipeline/test_rest_of_storm.py   (no network). JACKSON holds the real rows and reports of Dec 25 to 27 2026, notes left out."""
import datetime as dt
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import redirect_stdout
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_data as ad  # noqa: E402
import day_split as ds  # noqa: E402
import rest_of_storm as rs  # noqa: E402
import save_update as su  # noqa: E402
import score_forecasts as sf  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = lambda n: dt.date(2026, 12, 1) + dt.timedelta(n - 1)  # noqa: E731   32 = Jan 1
COLS = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to,pw_ml,pw_lo,pw_hi,method,writer\n"
CALL = """2026-12-22,JHRV,2026-12-24,2026-12-26,0.75,0.3,1.4,12,low,system,,5,22,2026-12-25,2026-12-27,0.85,0.35,1.55,m5,opus-5.5/scan
2026-12-23,JHRV,2026-12-24,2026-12-26,0.6,0.25,1.2,10,low,system,,5,18,2026-12-25,2026-12-27,0.7,0.3,1.3,m9,opus-5.5/scan
2026-12-24,JHRV,2026-12-25,2026-12-26,0.6,0.25,1.1,10,low,system,,5,17,2026-12-25,2026-12-27,0.7,0.3,1.2,m12,opus-5.5/scan
"""
NEXT = "2026-12-26,JHRV,2026-12-30,2026-12-31,0.8,0.3,1.7,11,low,system,,4,23,2026-12-31,2027-01-01,0.85,0.3,1.75,m14,opus-5.5/scan\n"
REST = "2026-12-26,JHRV,2026-12-26,2026-12-26,0.2,0.08,0.35,3,medium,system,,1,6,2026-12-27,2026-12-27,0.22,0.08,0.4,m14,opus-5.5/scan\n"
FELL = {25: 2, 26: 12}
STEPS = {"from": "2026-12-26T12:00Z", "in": [0.0, 0.0, 0.08, 2.28, 1.5, 0.12, 0.0, 0.0] + [0.0] * 32}      # the live page's, 17z NBM
SITE = {"nbm6": STEPS, "steps": [], "mornings": []}


def row(issued, a, b, ml, lo=None, hi=None, site="JHRV", at=""):
    """A row of ours: days of December 2026, its water days as SCAN.md has them."""
    start = max(a - 1, issued + 1) if b - 1 > issued else issued
    return f"{D(issued)},{site},{D(start)},{D(b - 1)},0.5,0.2,0.9,{ml},low,system,,{lo or ml / 2},{hi or ml * 2},{D(a)},{D(b)},,,,m14,opus-5.6/{at or 'scan'}\n"


def files(rows, fell):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live").mkdir()
    (d / "live/forecasts.csv").write_text(COLS + rows, encoding="utf-8")
    (d / "live/timing.csv").write_text("issued,site,ski_day,to_report,before_chair,lift_hours,after_close,basis,method,writer\n", encoding="utf-8")
    (d / "live/reported.csv").write_text("morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n" + "".join(
        f"{D(m)},jacksonhole-rendezvous-bowl,{x},reported,,,5:00am,,,report,," + "\n" for m, x in fell.items()), encoding="utf-8")
    return d


def cards(rows, fell, today, site=SITE, updates=()):
    """Jackson's cards as the app has them at 10 am on December `today`."""
    d, now = files(rows, fell), dt.datetime(2026, 12, 1, 17, tzinfo=dt.timezone.utc) + dt.timedelta(today - 1)
    calls = ad.our_calls(d, D(today))[1]
    ds.add(calls, {"JHRV": site}, D(today), now, list(updates))
    for k in calls.get("JHRV", []):
        k["left"] = ds.left(k, ad.fell(d, D(today))["JHRV"]["days"])
    return calls.get("JHRV", [])


def short(ks):
    s = lambda x: (int(x["first"][-2:]), int(x["last"][-2:]), x["ml"])  # noqa: E731
    return [(*s(k), k.get("rest") and s(k["rest"])) for k in ks]


# ------------------------------------------------------------------ the card
def test_jackson_dec_26():
    k, later = cards(CALL + NEXT + REST, FELL, 26)
    assert (k["issued"], k["first"], k["last"], k["lo"], k["ml"], k["hi"]) == ("2026-12-24", "2026-12-25", "2026-12-27", 5, 10, 17), "the call from before it began"
    r = k["rest"]
    assert {x: r[x] for x in ("issued", "first", "last", "lo", "ml", "hi")} == {"issued": "2026-12-26", "first": "2026-12-27", "last": "2026-12-27", "lo": 1, "ml": 3, "hi": 6}
    assert r["band"] and [t for t, _ in r["odds"]] == [6] and r["dates"] == "Dec 27 morning report" and k["dates"] == "Dec 25\u201327 morning reports"
    assert k["left"] is None and "rest" not in later and later["ml"] == 11
    assert [(x["label"], x["in"]) for x in r["split"]] == [("Sat day", 0), ("Sat night", 3)]
    said = ds.lines({"JHRV": [k]})
    assert said == ['JHRV 2026-12-25 to 2026-12-27, under way, 10" called before it began. Still to come, 2026-12-27 to 2026-12-27, 3": Sat night 3"'], said


def test_jackson_with_no_row_for_what_is_left():
    k = cards(CALL + NEXT, FELL, 26)[0]
    assert "rest" not in k and (k["ml"], k["left"]["got"], k["left"]["in"]) == (10, 14, 0), "as before"


def test_a_storm_with_several_mornings_left():
    call = row(23, 25, 29, 12)
    one, two = row(25, 26, 29, 9), row(26, 27, 29, 6)
    assert short(cards(call + one, {25: 2}, 25)) == [(25, 29, 12, (26, 29, 9))]
    k = cards(call + one + two, FELL, 26)
    assert short(k) == [(25, 29, 12, (27, 29, 6))], "the newest one"
    assert [(x["label"], x["in"]) for x in k[0]["rest"]["split"] if x["in"]] == [("Sat night", 3.5), ("Sun day", 2.5)], "its own total, over its own mornings"
    assert short(cards(call + one + two + row(26, 27, 29, 8, at="afternoon"), FELL, 26)) == [(25, 29, 12, (27, 29, 8))], "the afternoon's replaces the morning's"


def test_a_storm_still_ahead_is_as_it_was():
    for rows in (CALL, CALL + row(24, 26, 27, 7, at="afternoon"), row(23, 27, 29, 5) + row(26, 27, 28, 4), row(26, 27, 29, 8) + row(26, 28, 29, 4, at="afternoon")):
        today = int(rows.splitlines()[-1][8:10])
        assert all("rest" not in k and "part" not in k for k in cards(rows, {}, today)), rows
    assert short(cards(CALL + row(26, 28, 30, 5), FELL, 26)) == [(25, 27, 10, None), (28, 30, 5, None)], "the next storm"
    # a row logged once the storm began that leaves out tomorrow is not what is left of it
    assert short(cards(row(23, 25, 29, 12) + row(26, 28, 29, 4), FELL, 26)) == [(28, 29, 4, None)]


def test_a_storm_that_grew():
    longer = CALL + row(26, 27, 28, 5)
    k = cards(longer, FELL, 26)
    assert short(k) == [(25, 27, 10, (27, 28, 5))] and k[0]["dates"] == "Dec 25\u201328 morning reports", "one card, every morning once"
    k = cards(longer + row(26, 28, 28, 2), FELL, 26)                                # the row the added morning is graded on
    assert short(k) == [(25, 27, 10, (27, 28, 5))] and [(x["first"][-2:], x["last"][-2:], x["ml"]) for x in k[0]["added"]] == [("28", "28", 2)]
    assert short(cards(CALL + REST + row(26, 28, 28, 2), FELL, 26)) == [(25, 27, 10, (27, 27, 3)), (28, 28, 2, None)], "the added morning only on its own row: its own card"
    fell = {**FELL, 27: 3}
    assert short(cards(longer + row(27, 28, 28, 2), fell, 27)) == [(25, 27, 10, (28, 28, 2))], "the day after, past the call's own mornings"
    k = cards(longer, fell, 27)                                                     # no newer row: the call's card would lose Dec 28
    assert short(k) == [(27, 28, 5, None)] and (k[0]["left"]["got"], k[0]["left"]["in"]) == (3, 2) and (k[0]["part"]["first"], k[0]["part"]["ml"]) == ("2026-12-25", 10)


def test_what_is_left_split_into_two_rows_loses_no_morning():
    call, two = row(23, 25, 29, 12), row(26, 27, 27, 3) + row(26, 28, 29, 7)
    want = [(25, 29, 12, (27, 27, 3)), (28, 29, 7, None)]
    part = lambda k: k.get("part") and (k["part"]["first"][-2:], k["part"]["ml"])  # noqa: E731
    for rows in (two, row(26, 28, 29, 7) + row(26, 27, 27, 3), row(26, 27, 29, 9, at="mid@10:15") + row(26, 27, 27, 3, at="pm@17:15") + row(26, 28, 29, 7, at="pm@17:15"),
                 row(26, 27, 27, 5, at="mid@10:15") + row(26, 28, 29, 7, at="mid@10:15") + row(26, 27, 27, 3, at="pm@17:15")):
        k = cards(call + rows, FELL, 26)
        assert short(k) == want and [part(x) for x in k] == [None, ("25", 12)], (rows, short(k))
    assert short(cards(call + two + row(27, 31, 32, 4), FELL, 27)) == want[:1] + [(28, 29, 7, None), (31, 1, 4, None)], "nor before the next update's rows are in"
    assert short(cards(call + two, {**FELL, 27: 4}, 27)) == [(25, 29, 12, (28, 29, 7))], "once the first is reported, the second is all that is left"
    k = cards(call + two + row(28, 29, 29, 2), {**FELL, 27: 4, 28: 5}, 28)
    assert short(k) == [(25, 29, 12, (29, 29, 2))], "and neither was a storm of its own"
    t = told(call + two, FELL)[1]
    assert t.count("Row owed: snow_from 2026-12-27, snow_to 2026-12-29") == t.count("Row owed") == 1 and t.count("Our last number for what is left") == 2, t


def test_yesterdays_row_is_never_what_is_still_to_come():
    rows = row(23, 25, 29, 12) + row(26, 27, 29, 6)
    assert short(cards(rows, FELL, 27)) == [(25, 29, 12, (27, 29, 6))], "Dec 27 before its report is in: still the newest word"
    k = cards(rows, {**FELL, 27: 4}, 27)
    assert short(k) == [(25, 29, 12, None)] and k[0]["left"]["got"] == 18
    assert short(cards(rows, FELL, 28)) == [(25, 29, 12, None)], "past, and its report never came"
    assert short(cards(CALL + REST, {**FELL, 27: 4}, 27)) == [(25, 27, 10, None)], "over"


def test_the_overnight_update_keeps_yesterday_afternoons_number():
    """It logs new rows for other storms, none for this one, and this morning's report isn't in: what is left stands as yesterday afternoon had it."""
    call, was = row(23, 25, 29, 12), row(26, 27, 29, 6, at="morning") + row(26, 27, 29, 8, at="afternoon")
    new = row(27, 31, 32, 4) + row(27, 29, 30, 5, site="CLN")
    for at in ("", "@"):                                                             # before the grading start, and from it, when rows have a time
        t = lambda rows: rows if not at else rows.replace("/scan", "/am@04:55").replace("/morning", "/mid@09:50").replace("/afternoon", "/pm@17:20")  # noqa: E731
        old, k = cards(t(call + was), FELL, 26), cards(t(call + was + new), FELL, 27)
        assert short(old) == [(25, 29, 12, (27, 29, 8))] and short(k) == short(old) + [(31, 1, 4, None)], short(k)
        assert k[0]["rest"]["issued"] == "2026-12-26" and sum(x["in"] for x in k[0]["rest"]["split"]) == 8 and k[0]["left"] is None
        assert [x["site"] for x in su.changes({"calls": {"JHRV": old}, "decisions": {}}, {"JHRV": k[:1]}, {}, D(27))["numbers"]] == [], "and nothing is said to have moved"
        two = row(26, 27, 27, 3, at="afternoon") + row(26, 28, 29, 7, at="afternoon")
        assert short(cards(t(call + two + new), FELL, 27)) == [(25, 29, 12, (27, 27, 3)), (28, 29, 7, None), (31, 1, 4, None)], "the same in two rows"
        grew = row(26, 27, 30, 9, at="afternoon") + row(26, 30, 30, 2, at="afternoon")
        k = cards(t(call + grew + new), FELL, 27)
        assert short(k) == [(25, 29, 12, (27, 30, 9)), (31, 1, 4, None)] and [x["ml"] for x in k[0]["added"]] == [2], "one that grew, its added part too"
        k = cards(t(call + was + new + row(27, 28, 29, 5, at="morning") + row(27, 28, 29, 4, at="afternoon")), {**FELL, 27: 3}, 27)
        assert short(k) == [(25, 29, 12, (28, 29, 4)), (31, 1, 4, None)], "then the morning's, then the afternoon's"
    assert short(cards(call + was + new + row(27, 28, 29, 5, at="morning"), {**FELL, 27: 3}, 27)) == [(25, 29, 12, (28, 29, 5)), (31, 1, 4, None)]


def test_a_split_under_way_keeps_its_shares():
    """Once the models have dropped the first hours of the mornings left, the boxes are the last update's, on the new number."""
    was = {"calls": {"JHRV": cards(CALL + REST, FELL, 26)}}
    gone = {**SITE, "nbm6": {"from": "2026-12-26T18:00Z", "in": STEPS["in"][1:]}}
    k = cards(CALL + REST + row(26, 27, 27, 4, at="afternoon"), FELL, 26, gone, [was])[0]
    assert [x["in"] for x in k["rest"]["split"]] == [0, 4]
    was["calls"]["JHRV"][0] |= {"first": "2026-12-27", "ml": 3, "split": was["calls"]["JHRV"][0].pop("rest")["split"]}        # saved before a card had one
    assert [x["in"] for x in cards(CALL + REST, FELL, 26, gone, [was])[0]["rest"]["split"]] == [0, 3]


def test_what_changed_goes_by_what_is_left():
    said = lambda was, now: [([(k["dates"], k["ml"], "rest" in k) for k in x["was"]], [(k["dates"], k["ml"], "rest" in k) for k in x["now"]])  # noqa: E731
                             for x in su.changes({"calls": {"JHRV": was}, "decisions": {}}, {"JHRV": now}, {}, D(26))["numbers"]]
    before, after = cards(CALL, {25: 2}, 25), cards(CALL + REST, FELL, 26)
    assert said(before, after) == [([("Dec 25\u201327 morning reports", 10, False)], [("Dec 27 morning report", 3, True)])]
    assert said(after, cards(CALL + REST + row(26, 27, 27, 4, at="afternoon"), FELL, 26)) == [([("Dec 27 morning report", 3, True)], [("Dec 27 morning report", 4, True)])]
    lone = {**after[0], **after[0]["rest"]}
    del lone["rest"]
    assert said(after, after) == said([lone], after) == [], "the same number, on its own card in an update saved before this"


# ------------------------------------------------------------------ the grading
def graded(rows, start=None):
    """([final call of each storm] and [rows graded by the standing forecast's rule], as (first, last, most likely)). start: sf.STANDING_START."""
    rs_ = ad.bs.read_forecasts(files(rows, {}))
    w = lambda r: (sf.snow_window(r)[0].day, sf.snow_window(r)[1].day, float(r["snow_ml"]))  # noqa: E731
    out = []
    for a, b in (("snow_from", "snow_to"), ("start", "end")):
        xs = [{"_i": i, "site": r["site"], "issued": r["issued"], "a": sf.d(r[a]), "b": sf.d(r[b])} for i, r in enumerate(rs_)]
        out.append([w(rs_[x["_i"]]) for x in sf.final_calls(xs, "a", "b")[1]])
    with mock.patch.object(sf, "STANDING_START", D(1)):
        return (*out, [w(rs_[i]) for i in sf.standing(rs_)])


def test_the_call_stays_the_graded_one():
    snow, water, stands = graded(CALL + REST)
    assert snow == water == stands == [(25, 27, 10)], "one morning left"
    call, am, pm = row(23, 25, 29, 12, at="mid@10:15"), lambda n, ml: row(n, n + 1, 29, ml, at="mid@10:15"), lambda n, ml: row(n, n + 1, 29, ml, at="pm@17:30")
    every = call + am(25, 9) + pm(25, 8) + am(26, 6) + pm(26, 7) + am(27, 4) + pm(27, 3) + am(28, 1) + pm(28, 0.5)
    assert graded(every) == ([(25, 29, 12)],) * 3, "every update of a five-morning storm"
    assert graded(CALL + REST + NEXT) == ([(25, 27, 10), (31, 1, 11)],) * 3, "and the next storm its own"


def test_a_row_that_outlasts_the_call_neither_drops_it_nor_joins_it_to_the_next():
    longer, nxt = row(26, 27, 28, 5), row(24, 29, 30, 7)
    snow, water, stands = graded(CALL + longer)
    assert snow == stands == [(25, 27, 10)] and water[0] == (25, 27, 10), "its water is a day the call's window never held, so that stands apart"
    snow, water, stands = graded(CALL + nxt + longer)
    assert snow == stands == [(25, 27, 10), (29, 30, 7)] and water[0] == (25, 27, 10), "it touches both"
    assert graded(CALL + longer + row(26, 28, 28, 2))[2] == [(25, 27, 10), (28, 28, 2)], "the morning it gained is graded on its own row"
    assert graded(CALL + longer + row(27, 28, 28, 1))[0] == [(25, 27, 10), (28, 28, 1)]
    assert graded(row(25, 26, 28, 10) + row(26, 26, 30, 18))[0] == [(26, 28, 10)], "from the call's own first morning, its report not in yet"
    assert graded(row(24, 25, 27, 10) + row(25, 25, 28, 18))[0] == [], "the same, issued before REST_FROM: as it was"
    before = row(20, 22, 24, 9) + row(22, 23, 25, 5)
    assert graded(before)[0] == [], "issued before REST_FROM: as it was"
    assert graded(row(23, 25, 27, 10) + row(24, 25, 28, 14) + longer)[0] == [(25, 28, 14)], "a call that grew while it was all ahead"


def test_a_call_too_late_for_its_cutoff_leaves_the_later_row_graded():
    late = row(24, 25, 27, 10, at="chat@20:10")
    assert graded(late + row(25, 26, 27, 6, at="mid@10:15"))[2] == [(26, 27, 6)] and graded(late + row(25, 26, 27, 6))[0] == [(25, 27, 10)]
    assert sf.shown({"calls": {"JHRV": cards(CALL + REST, FELL, 26)}}, {"site": "JHRV", "snow_from": "2026-12-27", "snow_to": "2026-12-27"})[0] == [3], "and the app shows it"


def test_the_apps_last_calls_and_the_decision_log_read_the_same_reports():
    fell = {**FELL, 27: 3}
    for rows in (CALL + REST, CALL + row(26, 27, 28, 5)):
        assert [(x["first"], x["last"], x["ml"], x["got"]) for x in ad.graded(files(rows, fell), D(27))["JHRV"]] == [("2026-12-25", "2026-12-27", 10, 17)]


# ------------------------------------------------------------------ the page
JS = (ROOT / "app/app.js").read_text(encoding="utf-8")
cut = lambda a, b: JS[JS.index(a):JS.index(b, JS.index(a))]  # noqa: E731


def page(last, today, *data):
    """(html, words) of the JavaScript expression `last`, with the page's own functions. data: what it finds in A."""
    code = ('const esc = (s) => String(s), OLD = null, amount = (x) => x, both = (s) => s.name, cap = (x) => x, markdown = (x) => x;\n' + cut("  const day = (s) =>", "  const plus =") + cut("  const plus =", "  const inch")
            + "const g = (x) => String(+(+x).toFixed(1));\n" + cut("  const toCome =", "  function callText") + cut("  function trend(k)", "  const regionOf") + cut("  function changed()", "  /* Storms where newer")
            + f'const A = JSON.parse(process.argv[1]), site = (days) => ({{ JHRV: {{ name: "Jackson", rarity: {{}}, fell: {{ stake: "Rendezvous Bowl", ft: 9580, days }} }} }});\n'
              f'let D = {{ timing: [], issued: "{D(today)}", today: "{D(today)}", overview: {{}}, sites: site([]) }};\nconsole.log({last});')
    html = subprocess.run(["node", "-e", code, json.dumps(data)], capture_output=True, text=True, check=True).stdout
    return html, " ".join(re.sub(r"<[^>]+>", " ", html).split())


def drawn(rows, fell, today=26, n=0):
    days = [{"d": str(D(m)), "in": x} for m, x in fell.items()]
    return page('((D.sites = site(A[1])), row("JHRV", A[0], 6, [toCome(A[0])]))', today, cards(rows, fell, today)[n], days)


def test_the_card_leads_with_what_is_still_to_come():
    if not shutil.which("node"):
        return
    html, text = drawn(CALL + REST, FELL)
    assert '3" more Still to come, through Sunday morning\'s report 14" reported so far. That would put the storm near 17", against the 10" we called before it started.' in text, text
    assert 'Likely 2–4" Possible 1–6"' in text and "So far" not in text and 'When that 3" falls' in text and '6"+ 10%' in text
    assert 'class="got"' not in html and 'aria-label="Still to come, range 1 to 6 inches, most likely 3' in html, "the bar is the range of what is left, and nothing else is on it"
    assert "Friday's report is missing, so the storm's total isn't known. We called 10\" before it started." in drawn(CALL + REST, {26: 12})[1]
    assert 'near 19", against the 10" we called for Dec 25–27 before it started.' in drawn(CALL + row(26, 27, 28, 5), FELL)[1]
    assert 'near 10", about what we called before it started.' in drawn(CALL + REST, {25: 2, 26: 5})[1]
    text = drawn(CALL + row(25, 25, 27, 18, at="chat@09:00") + REST, FELL)[1]
    assert 'against the 10" we called before it started' in text and "18" not in text, "never a total logged once it was falling"
    html, text = drawn(CALL, FELL)
    assert 'Storm total, Thu to Sun morning' in text and 'The 14" reported has reached our 10"' in text and 'class="got"' in html, "no row for what is left: as before"
    assert "—" not in cut("  function soFar(", "  /* One resort's line")
    text = drawn(CALL + row(26, 27, 28, 5), {**FELL, 27: 3}, 27)[1]
    assert 'The last part of a storm, Sat to Mon morning' in text and "First call" not in text and "Storm total" not in text and 'We called 10" for Dec 25–27 before the storm started.' in text, text


def test_the_card_when_a_report_is_out_or_nothing_has_fallen():
    if not shutil.which("node"):
        return
    call, left = row(23, 25, 29, 12), row(26, 27, 29, 11)
    said = lambda fell, rows=call + left, today=26: (t := drawn(rows, fell, today)[1])[t.index("report ") + 7:t.index("before it started") + 18]  # noqa: E731
    ours = 'We called 12" before it started.'
    assert said({25: 2}) == f"2\" reported so far, but Saturday's report isn't in yet, so the storm's total isn't known. {ours}"
    assert said({26: 2}) == f"2\" reported so far, but Friday's report is missing, so the storm's total isn't known. {ours}"
    assert said({25: 0}) == said({}, call + row(25, 26, 29, 11), 25).replace("Friday", "Saturday") == f"No snow is reported so far: Saturday's report isn't in yet. {ours}"
    assert said({}) == f"No snow is reported so far: Friday's report is missing and Saturday's isn't in yet, so the storm's total isn't known. {ours}"
    assert said({25: 0, 26: 0}) == f"No snow is reported so far. {ours}"
    assert said({25: 0, 26: 1}).startswith('1" reported so far. That would put the storm near 12", about what we called')


def test_what_changed_gives_no_false_rise():
    if not shutil.which("node"):
        return
    call, left = row(23, 25, 29, 12), row(26, 27, 29, 6)

    def said(was, now, today=27):
        c = {"since": "2026-12-26T17:00Z", **su.changes({"calls": {"JHRV": was}, "decisions": {}}, {"JHRV": now}, {}, D(today))}
        html, text = page("((D.updates = { changed: A[0] }), changed())", today, c)
        return "<svg" in html, text.split(" MST ")[-1].split(" AM ")[-1]
    had, none = cards(call + left, FELL, 26), cards(call + left, {**FELL, 27: 4}, 27)
    assert "rest" in had[0] and "rest" not in none[0]
    arrow, text = said(had, none)
    assert not arrow and text == 'Jackson: no new number for what is left, so our storm total stands, 12" for Dec 25–29 was 6" still to come for Dec 27–29', text
    two = cards(call + row(26, 27, 27, 3) + row(26, 28, 29, 7), FELL, 26)
    arrow, text = said(cards(call, {25: 2}, 25), two, 26)
    assert not arrow and '3" still to come for Dec 27 and 7" for Dec 28–29' in text, text
    assert said(had, cards(call + left + row(26, 27, 29, 8, at="afternoon"), FELL, 26), 26)[0], "the same mornings, a real rise"


# ------------------------------------------------------------------ rest_of_storm.py
def told(rows, fell, page=None, now="2026-12-26T18:30Z", average=2.39):
    page = page or {"made": "2026-12-26T18:24Z", "runs": {"nbm": {"run": "2026-12-26T17:00Z"}}, "sites": {"JHRV": SITE}}
    f = pathlib.Path(tempfile.mkdtemp()) / "app.json"
    f.write_text(page if isinstance(page, str) else json.dumps(page), encoding="utf-8")
    built = [{"site": "JHRV", "day": D(int(now[8:10]) + 1), "average": average}]
    root, said = files(rows, fell), io.StringIO()
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with mock.patch.object(rs.tw, "build", lambda *a: built), redirect_stdout(said):
        code = rs.main(["--page", str(f), "--runs", "none", "--now", now], root=root)
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, "it writes nothing"
    return code, said.getvalue()


def test_what_the_update_is_told():
    code, t = told(CALL + NEXT, FELL)
    assert code == 0 and t.count("Row owed") == 1, t
    for x in ('10" (5-17), report mornings 2026-12-25 to 2026-12-27', '14" (Fri 12/25 2", Sat 12/26 12")', 'passed it by 4"', 'NBM (2026-12-26T17:00Z): 2.4" (Sun 12/27 2.4")',
              "three_way.py's average, 2.4\"", 'START, most likely for the mornings left: 2" (2.4" before rounding)', 'Range to start from: 0-6"\n', "snow_from 2026-12-27, snow_to 2026-12-27"):
        assert x in t, (x, t)
    _, t = told(row(23, 25, 28, 20), FELL, average=3)
    assert 'The call less the reports: 6"' in t and '4.0" (Sun 12/27 2.4", Mon 12/28 1.6")' in t and 'left: 5" (4.6" before' in t and "start from: 2-11" in t and "snow_from 2026-12-27, snow_to 2026-12-28" in t, t
    assert "NO AVERAGE" in told(CALL, FELL, average=None)[1] and "No storm of ours is falling" in told(NEXT, FELL)[1]
    _, t = told(CALL, {26: 12})
    assert "Fri 12/25 MISSING" in t and "isn't known" in t and "START" in t and "less the reports" not in t


def test_the_start_and_the_range():
    assert rs.start([1.9, 1.5, 0.2], 2.4) == 2.4 + 1.5 + 0.2 and rs.start([1.9, 1.5], None) == 3.4, "NBM's own amount, tomorrow's from the average where there is one"
    assert round(rs.start([1.9, 1.5, 0.2], 2.4, 3.0), 6) == 5.6 and rs.start([1.9], 2.4, 3.0) == 2.4, "Alta's second morning from its own start"
    want = {0: (0, 3), 1: (0, 5), 2: (0, 6), 3: (1, 8), 4: (1, 10), 6: (3, 13), 8: (4, 16), 10: (6, 18), 14: (9, 24)}
    assert {ml: rs.spread(ml) for ml in want} == want
    assert rs.spread(2.49) == want[2] and rs.spread(2.5) == want[3] and rs.spread(0.4) == want[0], "from a whole inch, half up"


def test_alta_takes_both_starts():
    s = {"site": "CLN", "call": None, "later": None, "rest": [], "got": [(D(26), 4)], "first": D(27), "last": D(29)}
    page = {"runs": {"nbm": {"run": "x"}}, "sites": {"CLN": SITE}}
    with mock.patch.object(rs, "nbm_mornings", lambda *a: [2.0, 4.0, 1.0]):
        both = rs.report([s], page, None, {("CLN", D(27)): 3.0, ("CLN", D(28)): 7.0}, "x")
        one = rs.report([s], page, None, {("CLN", D(27)): 3.0}, "x")
    assert "The Mon 12/28 report starts from 7.0\"" in both and '(11.0" before rounding)' in both, both
    assert "starts from 7" not in one and '(8.0" before rounding)' in one, one


def test_the_range_line_at_a_colorado_site():
    s = lambda c: {"site": c, "call": {"issued": "2026-12-24", "first": "2026-12-25", "last": "2026-12-27", "lo": 1, "ml": 2, "hi": 4}, "later": None, "rest": [], "got": [(D(25), 1), (D(26), 0)],  # noqa: E731
                   "first": D(27), "last": D(27)}
    p = {"runs": {"nbm": {"run": "2026-12-26T17:00Z"}}, "sites": dict.fromkeys(("SCEC2", "CLN"), SITE)}
    said = {c: rs.report([s(c)], p, None, {}, "none") for c in ("SCEC2", "CLN")}
    assert "The top may come in" in said["SCEC2"] and "The top may come in" not in said["CLN"], said


def test_the_call_is_the_one_from_before_the_storm():
    late = row(25, 25, 27, 18, at="chat@09:00")
    _, t = told(CALL + late, FELL)
    assert 'Called before it began (2026-12-24): 10" (5-17)' in t and 'passed it by 4"' in t and "what is left (" not in t, t
    assert 'Logged once it was falling (2026-12-25): 18" (9-36), report mornings 2026-12-25 to 2026-12-27. The whole storm' in t, t
    _, t = told(CALL + late + REST, FELL)
    assert 'Called before it began (2026-12-24): 10"' in t and 'what is left (2026-12-26): 3"' in t and '18"' not in t, t
    _, t = told(late, FELL)
    assert "NO CALL of ours from before it began" in t and "less the reports" not in t and "START" in t, t


def test_the_update_after_a_storm_grew():
    longer = CALL + row(26, 27, 28, 5)
    assert "snow_from 2026-12-27, snow_to 2026-12-28" in told(longer, FELL)[1]
    page = {"made": "2026-12-27T17:00Z", "runs": {"nbm": {"run": "2026-12-27T16:00Z"}}, "sites": {"JHRV": {"nbm6": {"from": "2026-12-27T12:00Z", "in": [1, 0, 0, 0] * 5}}}}
    _, t = told(longer, {**FELL, 27: 3}, page, "2026-12-27T17:10Z", 1)
    assert '10" (5-17), report mornings 2026-12-25 to 2026-12-27. It stays the graded number.' in t and '17" (Fri' in t and "snow_from 2026-12-28, snow_to 2026-12-28" in t, t


def test_a_missing_or_stale_input_is_refused():
    page = lambda made="2026-12-26T18:24Z", run="2026-12-26T17:00Z", site=SITE: {"made": made, "runs": {"nbm": {"run": run}}, "sites": {"JHRV": site}}  # noqa: E731
    for p, why in ((page(made="2026-12-26T15:00Z"), "the live page is from"), (page(run="2026-12-26T05:00Z"), "its NBM run is from"), (page(run=None), "its NBM run is missing"),
                   ("not json", "can't be read"), (page(site={}), "no 6 h NBM"), (page(site={"nbm6": {**STEPS, "in": STEPS["in"][:3]}}), "all of the Sun 12/27 report"),
                   (page(site={"nbm6": {"from": "2026-12-26T18:00Z", "in": STEPS["in"]}}), "all of the Sun 12/27 report"), (page(site={"nbm6": {**STEPS, "in": [0, None, 1, 1]}}), "all of the Sun 12/27 report")):
        code, t = told(CALL, FELL, p)
        assert code == 1 and "REFUSED, no start" in t and why in t and "START" not in t and "snow_from 2026-12-27" in t, (why, t)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
