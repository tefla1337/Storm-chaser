"""Tests for save_update.py, live/states.md and the tables app_data.py makes from our calls: python3 pipeline/test_save_update.py   (no network)"""
import datetime as dt
import json
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_data as ad  # noqa: E402
import save_update as su  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = dt.date(2026, 12, 23)
NOW = dt.datetime(2026, 12, 23, 17, 34, tzinfo=dt.timezone.utc)


def card(first, last, ml, band=(1, 2)):
    return {"first": first, "last": last, "dates": f"{first} {last}", "ml": ml, "band": band, "trend": []}


def call(word, site, a, b):
    return {"call": word, "site": site, "from": a, "to": b, "best": ""}


def old(calls=None, decided=None, models=None):
    return {"calls": calls or {}, "decisions": decided or {}, "models": models or {}}


def test_nothing_changed():
    k, c = card("2026-12-25", "2026-12-27", 12.0), call("SKIP", "JHRV", "2026-12-25", "2026-12-27")
    saved = json.loads(json.dumps(old({"JHRV": [k]}, {"wyoming": [c]})))        # as read back from the file, where a pair is a list
    assert su.changes(saved, {"JHRV": [k]}, {"wyoming": [c]}, DAY) == {"calls": [], "numbers": []}


def test_numbers_that_moved_began_and_went():
    was = {"JHRV": [card("2026-12-25", "2026-12-27", 12.0)], "STORM": [card("2026-12-26", "2026-12-26", 5.0)], "CABTP": [card("2026-12-26", "2026-12-27", 2.0)],
           "CLN": [card("2026-12-22", "2026-12-23", 16.0)]}                       # over this morning: never news
    now = {"JHRV": [card("2026-12-25", "2026-12-27", 10.0)], "STORM": [card("2026-12-26", "2026-12-27", 5.0)], "CLN": [card("2026-12-31", "2027-01-01", 13.0)]}
    got = {x["site"]: (x["was"] and (x["was"]["last"], x["was"]["ml"]), x["now"] and (x["now"]["last"], x["now"]["ml"])) for x in su.changes(old(was), now, {}, DAY)["numbers"]}
    assert got == {"JHRV": (("2026-12-27", 12.0), ("2026-12-27", 10.0)), "STORM": (("2026-12-26", 5.0), ("2026-12-27", 5.0)),
                   "CABTP": (("2026-12-27", 2.0), None), "CLN": (None, ("2027-01-01", 13.0))}, got
    band = su.changes(old({"JHRV": [card("2026-12-25", "2026-12-27", 10.0, (7, 14))]}), {"JHRV": [card("2026-12-25", "2026-12-27", 10.0, (8, 12))]}, {}, DAY)["numbers"]
    assert [x["now"]["band"] for x in band] == [[8, 12]]


def test_calls_that_changed_and_days_already_gone():
    was = {"wyoming": [call("WATCH", "JHRV", "2026-12-25", "2026-12-27")], "colorado": [call("GO", "CO070", "2026-12-22", "2026-12-22"), call("SKIP", "SMASS", "2026-12-22", "2026-12-24")]}
    now = {"wyoming": [call("SKIP", "JHRV", "2026-12-25", "2026-12-27")], "colorado": [call("SKIP", "SMASS", "2026-12-23", "2026-12-24")], "utah": [call("WATCH", "CLN", "2026-12-31", "2027-01-02")]}
    got = [(x["region"], x["was"] and x["was"]["call"], x["now"] and x["now"]["call"]) for x in su.changes(old(None, was), {}, now, DAY)["calls"]]
    assert got == [("utah", None, "WATCH"), ("wyoming", "WATCH", "SKIP")], got
    gone = su.changes(old(None, was), {}, {"colorado": was["colorado"]}, DAY)["calls"]
    assert [(x["region"], x["now"]) for x in gone] == [("wyoming", None)], gone


def days(**models):
    return [{"d": f"2026-12-{25 + i}", **{k: v[i] for k, v in models.items() if v[i] is not None}} for i in range(3)]


def test_how_big_a_model_move_counts():
    k = {"JHRV": [card("2026-12-25", "2026-12-27", 10.0)]}
    move = lambda a, b, today=DAY: [(x["was"], x["now"]) for x in su.moved(old(k, None, {"JHRV": a}), {"JHRV": {"mornings": b}}, today)]
    six, eight = days(nbm=[2, 2, 2], ecmwf=[2, 2, 2], gefs=[2, 2, 2]), days(nbm=[2, 4, 2], ecmwf=[2, 4, 2], gefs=[2, 4, 2])
    assert move(six, eight) == [(6, 8)] and move(eight, six) == [], "2 inches is a third of 6 but not of 8"
    assert move(days(nbm=[7, 7, 7], ecmwf=[7, 7, 7], gefs=[7, 7, 7]), days(nbm=[7, 7, 2], ecmwf=[7, 7, 2], gefs=[7, 7, 2])) == [(21, 16)], "5 inches always"
    assert move(days(nbm=[1, 1, 1], ecmwf=[1, 1, 1], gefs=[1, 1, 1]), days(nbm=[1, 1, 6], ecmwf=[1, 1, 1], gefs=[1, 1, 1])) == [], "one model alone moves the average too little"
    assert move(days(nbm=[1, 1, 1], ecmwf=[1, 1, None], gefs=[1, 1, None]), days(nbm=[9, 9, 9], ecmwf=[1, 1, 1], gefs=[1, 1, 1])) == [], "one model is not enough"
    assert move(days(nbm=[1, 1, 1], ecmwf=[1, 1, 1], gefs=[1, 1, None]), days(nbm=[4, 4, 4], ecmwf=[4, 4, 4], gefs=[1, 1, 1])) == [(3, 12)], "the same models both times"
    assert move(six, eight, dt.date(2026, 12, 26)) == [], "only the mornings still ahead"
    assert su.moved(old(k), {"JHRV": {"mornings": six}}, DAY) == [], "saved without model numbers"


STATES = """# State detail
## Colorado (2026-12-23)
### 5 am check
Go.

### Ahead
- **Sat 12/26 · Steamboat (Tier 3):** a refresh.
- odd bullet
### Our numbers
- **x**
### Why
Because.
## Utah (2026-12-23, afternoon)
### Next ski day (Thu 12/24)
Alta.
### Ahead
- **Thu 12/31 · Alta (Tier 2): WATCH** decide Saturday. **Question:** Sarah?
### Surprise
x
## Wyoming (2026-12-22, afternoon)
### Why
Old.
## Notes (2026-12-23)
Footer.
## Idaho (2026-12-23)
x
"""


def folder(**files):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "live" / "briefs").mkdir(parents=True)
    (d / "live" / "briefs" / "2026-12-22.md").write_text("# x\n\n**Lead.**\n\n## On the radar\n- **Fri · Copper: GO.** go.\n", encoding="utf-8")
    for name, text in files.items():
        (d / "live" / f"{name}.md").write_text(text, encoding="utf-8")
    return d


def test_state_sections_and_the_radar_made_from_them():
    d = folder(states=STATES, overview="## Headline (2026-12-23)\nNew.\n\n## Overall (2026-12-22)\nOld.\n\n## What changed (2026-12-23, afternoon)\nWhy.\n")
    assert ad.written_day(d, DAY) == "2026-12-23" and ad.written_day(d, dt.date(2026, 12, 22)) == "2026-12-22"
    b = ad.brief(d)
    o, s, odd = ad.words(d, DAY, b)
    assert o["headline"] == "New." and o["overall"] is None and o["changed"] == "Why."
    assert set(s) == {"colorado", "utah", "notes"} and s["colorado"] == {"check": "Go.", "ahead": s["colorado"]["ahead"], "why": "Because."}
    assert s["utah"]["next"] == "Alta." and s["utah"]["nextDay"] == "Thu 12/24" and s["utah"]["pm"]
    assert sorted(odd) == ["Idaho (2026-12-23)", "Utah, Surprise"], odd
    assert [(x.get("where"), x.get("call"), x.get("plain")) for x in b["rows"]] == [("Alta", "WATCH", None), ("Steamboat", "", None), (None, None, "odd bullet")], b["rows"]
    assert b["rows"][0]["ask"] == "Sarah?"
    d = folder()
    b = ad.brief(d)
    o, s, odd = ad.words(d, DAY, b)
    assert s == {} and b["rows"][0]["call"] == "GO" and not odd


HEAD = "issued,site,start,end,water_ml,water_lo,water_hi,snow_ml,conf,source,note,snow_lo,snow_hi,snow_from,snow_to\n"


def logs(d):
    row = lambda day, site, lo, ml, hi: f"{day},{site},2026-12-21,2026-12-22,,,,{ml},medium,system,,{lo},{hi},2026-12-22,2026-12-23\n"
    live = {"forecasts.csv": HEAD + row("2026-12-20", "CABTP", 4, 8, 14) + row("2026-12-21", "CABTP", 5, 9, 15) + row("2026-12-21", "CO070", 3, 6, 11) + row("2026-12-21", "CLN", 10, 16, 30)
            + row("2026-12-22", "CO070", 6, 9, 12),               # made with the storm under way: not the call that is graded
            "decisions.csv": "kind,issued,time,region,site,alt_sites,ski_from,ski_to,best_day,call,conf,tier,method,writer,did,where,worth,note\n",
            "timing.csv": "issued,site,day,before,during,after\n",
            "reported.csv": "morning,resort,snow_24h,kind,base,pct_open,report_time,captured,note,window,swe_24h,snow_since_close\n" + "".join(
                f"{m},{r},{v},reported,,,,,,report,,\n" for m, r, v in (("2026-12-22", "winterpark", 6), ("2026-12-23", "winterpark", 3), ("2026-12-22", "copper", 7),
                                                                       ("2026-12-23", "copper", 2), ("2026-12-22", "alta", 7)))}
    for name, text in live.items():
        (d / "live" / name).write_text(text, encoding="utf-8")


def test_a_save_is_kept_and_only_its_own_draft_replaced():
    d = folder(states=STATES)
    logs(d)
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)
    git("init", "-q")
    page = {"made": "2026-12-23T17:00Z", "runs": {"nbm": {"run": "x"}, "utah": {}}, "sites": {"JHRV": {"mornings": [{"d": "2026-12-25", "nbm": 1.2, "nws": 1.0, "gefs": 2.8}]}}}
    one = su.save(d, NOW, page)
    assert one.name == "2026-12-23-1034.json"
    u = json.loads(one.read_text(encoding="utf-8"))
    assert u["models"] == {"JHRV": [{"d": "2026-12-25", "nbm": 1.2, "gefs": 2.8}]} and u["at"] == "2026-12-23T17:34Z" and u["states"]["colorado"]["check"] == "Go." and u["calls"]["CABTP"][0]["ml"] == 9
    two = su.save(d, NOW + dt.timedelta(minutes=3), {**page, "made": "2026-12-23T14:00Z"})
    assert not one.exists() and json.loads(two.read_text(encoding="utf-8"))["models"] == {}, "the draft is replaced; a page over 3 h old is not used"
    git("add", "-A")
    git("commit", "-qm", "x")
    three = su.save(d, NOW + dt.timedelta(hours=7), None)
    assert two.exists() and three.exists() and [x["at"] for x in su.load(d, 5)] == ["2026-12-24T00:34Z", "2026-12-23T17:37Z"]
    git("add", "-A")
    git("commit", "-qm", "y")
    try:
        su.save(d, NOW + dt.timedelta(hours=7), None)
        raise AssertionError("a kept update was written over")
    except SystemExit:
        pass


def test_the_last_calls_and_what_fell():
    """The Dec 23 brief worked these out by hand from the same reports: Winter Park 9" against 9", Copper 9" against 6"."""
    d = folder()
    logs(d)
    got = ad.graded(d, DAY)
    assert {c: [(x["first"], x["last"], x["lo"], x["ml"], x["hi"], x["got"]) for x in v] for c, v in got.items()} == {
        "CABTP": [("2026-12-22", "2026-12-23", 5, 9, 15, 9)], "CO070": [("2026-12-22", "2026-12-23", 3, 6, 11, 9)]}, got      # Alta's second report isn't in
    assert ad.graded(d, dt.date(2026, 12, 27)).keys() == got.keys() and ad.graded(d, dt.date(2026, 12, 28)) == {}


def test_every_kept_update_can_be_opened():
    kept = su.load(ROOT, 999)
    assert kept and all(set(u) >= {"at", "overview", "brief", "issued", "calls", "timing", "decisions", "models"} for u in kept)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
