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

DAY = dt.date(2026, 12, 23)
NOW = dt.datetime(2026, 12, 23, 17, 34, tzinfo=dt.timezone.utc)


def card(first, last, ml, band=(1, 2)):
    return {"first": first, "last": last, "dates": f"{first} {last}", "ml": ml, "band": band, "trend": []}


def call(word, site, a, b):
    return {"call": word, "site": site, "from": a, "to": b, "best": "", "conf": "low"}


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
    assert numbers(was, now) == {"JHRV": ([("25", "27", 12)], [("25", "27", 10)]), "STORM": ([("26", "26", 5)], [("26", "27", 5)]), "CABTP": ([("26", "27", 2)], []),
                                 "CLN": ([], [("31", "01", 13)])}
    band = su.changes(old({"JHRV": [card("2026-12-25", "2026-12-27", 10.0, (7, 14))]}), {"JHRV": [card("2026-12-25", "2026-12-27", 10.0, (8, 12))]}, {}, DAY)["numbers"]
    assert [x["now"][0]["band"] for x in band] == [[8, 12]]


def numbers(was, now):
    short = lambda v: [(k["first"][-2:], k["last"][-2:], k["ml"]) for k in v]
    return {x["site"]: (short(x["was"]), short(x["now"])) for x in su.changes(old(was), now, {}, DAY)["numbers"]}


def test_a_window_that_splits_merges_or_is_cut_short_is_one_storm():
    w = lambda *v: {"JHRV": [card(f"2026-12-{a}", f"2026-12-{b}", ml) for a, b, ml in v]}
    assert numbers(w((25, 25, 4), (26, 27, 6)), w((25, 27, 10))) == {"JHRV": ([("25", "25", 4), ("26", "27", 6)], [("25", "27", 10)])}
    assert numbers(w((25, 27, 12)), w((25, 26, 9), (27, 27, 3))) == {"JHRV": ([("25", "27", 12)], [("25", "26", 9), ("27", "27", 3)])}
    assert numbers(w((22, 24, 9)), w((22, 23, 9))) == {"JHRV": ([("22", "24", 9)], [("22", "23", 9)])}, "still a number, cut short"
    assert numbers(w((22, 23, 9)), w((22, 23, 8))) == {}, "over"


def test_calls_are_told_apart_day_by_day():
    d = lambda n: f"2026-12-{n}"
    said = lambda was, now: [(x["region"], x["was"] and x["was"]["call"], x["now"] and x["now"]["call"], (x["now"] or x["was"])["from"][-2:], (x["now"] or x["was"])["to"][-2:])
                             for x in su.changes(old(None, was), {}, now, DAY)["calls"]]
    was = {"wyoming": [call("WATCH", "JHRV", d(25), d(27))], "colorado": [call("GO", "CO070", d(22), d(22)), call("SKIP", "SMASS", d(22), d(24))]}
    now = {"wyoming": [call("SKIP", "JHRV", d(25), d(27))], "colorado": [call("SKIP", "SMASS", d(23), d(24))], "utah": [call("WATCH", "CLN", d(31), "2027-01-02")]}
    assert said(was, now) == [("utah", None, "WATCH", "31", "02"), ("wyoming", "WATCH", "SKIP", "25", "27")]
    assert said(was, {"colorado": was["colorado"]}) == [("wyoming", "WATCH", None, "25", "27")]
    split = {**was, "wyoming": [call("WATCH", "JHRV", d(25), d(25)), call("GO", "JHRV", d(26), d(26)), call("WATCH", "JHRV", d(27), d(27))]}
    assert said(was, split) == [("wyoming", "WATCH", "GO", "26", "26")]
    one = lambda a, b, best: {**call("GO", "JHRV", d(a), d(b)), "best": best}
    look = lambda a, b: [(x["was"] and x["was"]["from"][-2:], x["now"] and x["now"]["from"][-2:]) for x in su.changes(old(None, {"wyoming": a}), {}, {"wyoming": b}, DAY)["calls"]]
    assert look([one(23, 25, d(25))], [one(23, 23, ""), one(24, 25, d(25))]) == [] == look([one(23, 25, d(23))], [one(23, 23, d(23)), one(24, 25, "")]), "an early check that keeps the pick"
    assert look([one(25, 25, d(25))], [one(26, 26, d(26))]) == [("25", "26")], "one line for a call that moved a day"
    for k, v in (("best", d(27)), ("conf", "high")):
        before = {**was, "wyoming": [{**was["wyoming"][0], "best": d(26)}]}
        got = su.changes(old(None, before), {}, {**was, "wyoming": [{**before["wyoming"][0], k: v}]}, DAY)["calls"]
        assert len(got) == 1 and got[0]["now"][k] == v and got[0]["was"][k] != v, k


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
    assert move(days(nbm=[2.3, 2.3, 2.3], gefs=[2.3, 2.3, 2.3]), days(nbm=[2.3, 2.3, 4.6], gefs=[2.3, 2.3, 4.6])) == [(6.9, 9.2)], "exactly a third counts"
    line = [{**x, "one": True} for x in days(nbm=[2, 2, 2], ecmwf=[2, 2, 2], gefs=[2, 2, 2])]
    assert move(line, days(nbm=[2, 2, 2], ecmwf=[2, 5, 2], gefs=[2, 5, 2])) == [], "one line read for both ensembles counts once"
    assert move(six, eight, dt.date(2026, 12, 26)) == [], "only the mornings still ahead"
    assert su.moved(old(k), {"JHRV": {"mornings": six}}, DAY) == [], "saved without model numbers"


STATES = """# State detail
## Colorado (2026-12-23)
### Early check (Wed 12/23, 3:50 am)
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
- **Thu 12/31 · Alta (Tier 2): WATCH** decide Saturday. **Question:** Solo?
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
    assert set(s) == {"colorado", "utah", "notes"} and s["colorado"] == {"check": "Go.", "checkAt": "Wed 12/23, 3:50 am", "ahead": s["colorado"]["ahead"], "why": "Because."}
    assert s["utah"]["next"] == "Alta." and s["utah"]["nextDay"] == "Thu 12/24" and s["utah"]["pm"]
    assert sorted(odd) == ["Idaho (2026-12-23)", "Utah, Surprise", "Wyoming (2026-12-22, afternoon)"], odd
    assert [(x.get("where"), x.get("call"), x.get("plain")) for x in b["rows"]] == [("Alta", "WATCH", None), ("Steamboat", "", None), (None, None, "odd bullet")], b["rows"]
    assert b["rows"][0]["ask"] == "Solo?"
    (d / "live" / "briefs" / "2026-12-23.md").write_text("# x\n\n**Lead.**\n\n## On the radar\n- **Fri · Copper: GO.** go.\n", encoding="utf-8")
    b = ad.brief(d)
    ad.words(d, DAY, b)
    assert b["rows"][0]["where"] == "Copper", "a state is missing, so today's brief keeps its own list"
    d = folder()
    b = ad.brief(d)
    o, s, odd = ad.words(d, DAY, b)
    assert s == {} and b["rows"][0]["call"] == "GO" and not odd


def test_nothing_in_the_state_file_goes_missing_unnamed():
    text = STATES.replace("2026-12-22, afternoon", "2026-12-23").replace("## Idaho (2026-12-23)\nx\n", "").replace("### Surprise\nx\n", "")
    look = lambda t: ad.states(folder(states=t), DAY, "2026-12-23")
    assert "odd" not in look(text) and set(look(text)) == {"colorado", "utah", "wyoming", "notes"}
    assert look(text.replace("### Early check (Wed 12/23, 3:50 am)\n", ""))["odd"] == ["Colorado, the text above its first part"]
    assert look(text.replace("### Why\nOld", "###Why\nOld"))["wyoming"] == {"why": "Old."}
    assert look(text.replace("### Why\nOld", "### \nOld"))["odd"] == ["Wyoming, a part with no name"]
    assert look(text.replace("## Colorado", "# Colorado"))["odd"] == ["# Colorado (2026-12-23)"] and look(text.replace("## Utah", "##Utah"))["odd"] == ["Colorado, ##Utah (2026-12-23, afternoon)"]
    assert look(text.replace("## Wyoming", "# Wyoming"))["odd"] == ["Utah, # Wyoming (2026-12-23)"]
    assert look(text.replace("### Our numbers", "### Why"))["colorado"]["why"] == "- **x**\n\nBecause."
    assert set(look(text.replace("## Utah (2026-12-23, afternoon)", "## Utah (2026-12-24)"))) == {"colorado", "wyoming", "notes", "odd"}, "one wrong date hides one state"


def test_the_early_checks_sentence_keeps_the_kept_days():
    """An early check puts its sentence in Overall's first paragraph, under the days line: the evening's words otherwise, so the evening's split stays."""
    told = "## Overall (2026-12-23)\n<!-- days: 2026-12-23 to 2026-12-24 -->\nSnow.\n"
    d, seen = folder(states=STATES, overview=told), []
    logs(d)
    subprocess.run(["git", "-C", str(d), "init", "-q"], check=True)
    u = json.loads(su.save(d, NOW - dt.timedelta(hours=9), None).read_text(encoding="utf-8"))
    assert u["overview"]["overall"] == "Snow." and u["overview"]["story"] == [{"from": "2026-12-23", "to": "2026-12-24", "hangs": False, "text": "Snow."}]
    real = su.day_split.add
    try:
        su.day_split.add = lambda *a, keep=False, **k: seen.append(keep) or real(*a, keep=keep, **k)
        (d / "live" / "overview.md").write_text(told.replace("Snow.", "**Wednesday 3:50 am:** go. Snow."), encoding="utf-8")
        assert su.snapshot(d, NOW, None)["overview"]["story"][0]["text"] == "**Wednesday 3:50 am:** go. Snow." and seen == [True]
    finally:
        su.day_split.add = real


def test_words_nobody_saved_are_not_given_an_older_time():
    d = folder(states=STATES, overview="## Overall (2026-12-23)\nMorning.\n")
    logs(d)
    subprocess.run(["git", "-C", str(d), "init", "-q"], check=True)
    su.save(d, NOW - dt.timedelta(hours=17), None)
    su.save(d, NOW, None)                                          # replaces the first, which was never committed
    subprocess.run(["cp", str(next((d / "live" / "updates").iterdir())), str(d / "live" / "updates" / "2026-12-22-1700.json")], check=True)
    (d / "live" / "updates" / "2026-12-22-1500.json").write_text("{", encoding="utf-8")

    def page():
        data = {"brief": ad.brief(d), "problems": []}
        data["overview"], data["states"], _ = ad.words(d, DAY, data["brief"])
        data["decisions"] = ad.decisions(d, DAY)
        return ad.updates(d, NOW + dt.timedelta(hours=8), DAY, data, ad.our_calls(d, DAY)[1], {c: {"mornings": []} for c in ad.SITES}), data["problems"]
    got, problems = page()
    assert got["at"] == "2026-12-23T17:34Z" and len(got["earlier"]) == 1 and [p["what"] for p in problems] == ["the kept update 2026-12-22-1500.json"]
    (d / "live" / "overview.md").write_text("## Overall (2026-12-23, afternoon)\nAfternoon.\n", encoding="utf-8")
    got, _ = page()
    assert got["at"] is None and len(got["earlier"]) == 2 and got["changed"]["since"] == "2026-12-23T17:34Z" and got["moved"] == []


def test_words_mended_after_the_save_are_still_that_update():
    save = lambda **w: {"overview": {"changed": "Alta is up two.", "pm": True, "long": "a"} | w, "brief": {"day": "2026-12-28"}, "states": {}, "written": "2026-12-28", "timing": {}, "calls": {}, "decisions": {}}  # noqa: E731
    page = {"changed": "Alta is up two.", "pm": True, "long": "a word put right"}
    assert su.same_but_mended(save(), page, {"day": "2026-12-28"})
    assert not su.same_but_mended(save(), page | {"changed": "Alta is back down."}, {"day": "2026-12-28"})     # the next update, not saved yet
    assert not su.same_but_mended(save(pm=None), page, {"day": "2026-12-28"})                                  # the afternoon's words over the morning's What changed
    assert not su.same_but_mended(save(), page, {"day": "2026-12-29"}) and not su.same_but_mended(save(changed=None), page | {"changed": None}, {"day": "2026-12-28"})
    # a short update that moved nothing is quiet over them too, and after one that did, mended words are still its own
    put_right = save(long="a word put right")
    assert su.still(save(), put_right, mended=True) and not su.still(save(), put_right) and not su.still(save(), put_right | {"timing": {"CLN": []}}, mended=True)
    assert su.same_but_mended(save() | {"short": "16:37"}, page, {"day": "2026-12-28"})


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


def test_which_update_a_saved_one_is():
    """By the headings of its words, in either file: an update saved late, or one that dated only one of them, is still the one it is."""
    d = folder(states=STATES)
    logs(d)
    of = lambda over, states="": ((d / "live/overview.md").write_text(over, encoding="utf-8"), (d / "live/states.md").write_text(states, encoding="utf-8"), su.slot(su.snapshot(d, NOW, None)))[2]  # noqa: E731
    day = "## Overall (2026-12-23{})\nx.\n"
    assert [of(day.format(x)) for x in ("", ", morning", ", afternoon")] == ["am", "mid", "pm"]
    assert of("", "## Utah (2026-12-23, morning)\n### Why\nx.\n") == "mid" and of(day.format(", morning"), "## Utah (2026-12-23, afternoon)\n### Why\nx.\n") == "pm"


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


def test_a_save_with_the_same_words_keeps_their_split():
    """The early check saves again without writing the day-by-day words anew: the boxes stay with the words, though the models moved."""
    said = "## Headline (2026-12-23)\n%s\n\n## Overall (2026-12-23)\n%s\n"
    d = folder(states=STATES, overview=said % ("Old.", "Old words."))
    logs(d)
    page = lambda nbm: {"made": "2026-12-23T17:00Z", "runs": {"nbm": {"run": "x"}, "utah": {}}, "sites": {"CABTP": {"mornings": [], "nbm6": {"from": "2026-12-20T12:00Z", "in": nbm}}}}  # noqa: E731
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)  # noqa: E731
    split = lambda p: [x["in"] for x in json.loads(p.read_text(encoding="utf-8"))["calls"]["CABTP"][0]["split"]]  # noqa: E731
    git("init", "-q")
    one = split(su.save(d, NOW, page([1, 0, 0, 0] * 15)))
    git("add", "-A")
    git("commit", "-qm", "x")
    (d / "live" / "overview.md").write_text(said % ("Old.", "**Wednesday 3:50 am:** Go.\n\nOld words."), encoding="utf-8")
    assert sum(one) == 9 and split(su.save(d, NOW + dt.timedelta(minutes=5), page([0, 0, 1, 0] * 15))) == one
    (d / "live" / "overview.md").write_text(said % ("New.", "New words."), encoding="utf-8")
    assert split(su.save(d, NOW + dt.timedelta(minutes=9), page([0, 0, 1, 0] * 15))) != one


def test_a_short_update():
    """It dates no section but its own, is quiet when it moved nothing, and the page then goes on from the update before it."""
    d = folder(states=STATES, overview="## Overall (2026-12-23, afternoon)\nAfternoon.\n\n## Long range (2026-12-23, afternoon)\nFar.\n")
    logs(d)
    git = lambda *a: subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)  # noqa: E731
    git("init", "-q")

    def keep(hours, said=None):
        at = dt.datetime(2026, 12, 23, 20, 30, tzinfo=dt.timezone.utc) + dt.timedelta(hours=hours)          # 1:30 pm
        if said:
            su.looked(d, at, said)
        u = json.loads(su.save(d, at, None, bool(said)).read_text(encoding="utf-8"))
        git("add", "-A")
        git("commit", "-qm", "x")
        return u
    main_ = keep(0)
    assert "short" not in main_ and "look" not in main_["overview"]
    one = keep(3, "The 12z charts\nare in; nothing moved.")
    over = (d / "live/overview.md").read_text(encoding="utf-8")
    assert over.endswith("Far.\n\n## Latest look (2026-12-23, 4:30 pm)\nThe 12z charts are in; nothing moved.\n") and over.count("(2026-12-23, afternoon)") == 2
    assert (one["short"], one["quiet"], su.slot(one), one["written"]) == ("16:30", True, "pm+16:30", "2026-12-23")
    assert one["overview"]["look"] == {"day": "2026-12-23", "at": "4:30 pm", "text": "The 12z charts are in; nothing moved."}
    with (d / "live/forecasts.csv").open("a", encoding="utf-8") as fh:
        fh.write("2026-12-23,CABTP,2026-12-24,2026-12-24,,,,7,medium,system,,3,12,2026-12-25,2026-12-25\n")
    two = keep(5, "Winter Park gets 7\".")
    over = (d / "live/overview.md").read_text(encoding="utf-8")
    assert two["quiet"] is False and over.count("## Latest look") == 1 and "(2026-12-23, 6:30 pm)" in over
    three = keep(6, "Nothing moved.")
    assert three["quiet"] and [u["at"] for u in su.load(d, 9, quiet=False)] == [two["at"], main_["at"]] and len(su.load(d, 9)) == 4
    data = {"brief": ad.brief(d), "problems": []}
    data["overview"], data["states"], odd = ad.words(d, DAY, data["brief"])
    data["decisions"] = ad.decisions(d, DAY)
    got = ad.updates(d, NOW + dt.timedelta(hours=12), DAY, data, ad.our_calls(d, DAY)[1], {c: {"mornings": []} for c in ad.SITES})
    assert got["at"] == two["at"] and got["changed"]["since"] == main_["at"] and [x["site"] for x in got["changed"]["numbers"]] == ["CABTP"], got["changed"]
    assert not [x for x in odd if "Latest" in x] and max(ad.dated(d)) == ("2026-12-23", "pm"), "its heading is no main update's"
    # a main update written since hides it, and needn't take it out
    look = lambda clock, label, day="2026-12-23": ((d / "live/overview.md").write_text(f"## Overall ({day}{label})\nx.\n\n## Latest look (2026-12-23, {clock})\nSaid.\n", encoding="utf-8"), ad.look(d, dt.date(2026, 12, 24)))[1]  # noqa: E731
    assert look("12:21 pm", ", morning") and not look("12:21 pm", ", afternoon") and look("4:41 pm", ", afternoon") and look("11:31 pm", ", afternoon")
    assert not look("11:31 pm", "", "2026-12-24") and not look("11:31 pm", "", "2026-12-25")
    # what it must not break: words with a line of their own after the section
    (d / "live/overview.md").write_text("## Latest look (2026-12-23, 4:30 pm)\nOld.\n\n## Overall (2026-12-23)\nx.\n", encoding="utf-8")
    su.looked(d, NOW, "New.")
    assert (d / "live/overview.md").read_text(encoding="utf-8") == "## Overall (2026-12-23)\nx.\n\n## Latest look (2026-12-23, 10:34 am)\nNew.\n"


def test_the_last_calls_and_what_fell():
    """The Dec 23 brief worked these out by hand from the same reports: Winter Park 9" against 9", Copper 9" against 6"."""
    d = folder()
    logs(d)
    got = ad.graded(d, DAY)
    assert {c: [(x["first"], x["last"], x["lo"], x["ml"], x["hi"], x["got"]) for x in v] for c, v in got.items()} == {
        "CABTP": [("2026-12-22", "2026-12-23", 5, 9, 15, 9)], "CO070": [("2026-12-22", "2026-12-23", 3, 6, 11, 9)]}, got      # Alta's second report isn't in
    assert ad.graded(d, dt.date(2026, 12, 27)).keys() == got.keys() and ad.graded(d, dt.date(2026, 12, 28)) == {}


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
