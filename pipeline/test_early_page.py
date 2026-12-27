"""Tests for early_page.py: python3 pipeline/test_early_page.py   (no network; the page itself is drawn by test_app_days.py's test_the_go_page and, here, from a file this script made)"""
import base64
import datetime as dt
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import early_page as ep  # noqa: E402

NOW = dt.datetime(2026, 12, 22, 10, 50, tzinfo=dt.timezone.utc)
HEAD = "morning,resort,read_at,low,high,since,writer,note\n"


def test_as_good_needs_every_number_and_one_inch():
    deep, noon = {"CABTP": 4, "CO070": 5, "SCEC2": 2}, {"CABTP": {"hrrr": 0.8, "nbm": 2.3}, "CO070": {"hrrr": 1.8, "nbm": 2.2}, "SCEC2": {"hrrr": 1.8, "nbm": 2.3}}
    assert ep.as_good("CABTP", deep, noon) == ["CO070"]                                     # A-Basin's gauge is 2" behind
    assert ep.as_good("CO070", deep, noon) == ["CABTP"]                                     # 1" at the gauges and 1.0" in HRRR: still just as good
    assert ep.as_good("CABTP", deep | {"SCEC2": 3}, noon) == ["CO070", "SCEC2"]
    assert ep.as_good("CO070", deep, noon | {"CABTP": {"hrrr": 0.7, "nbm": 2.3}}) == []     # one model alone more than 1" behind is enough
    assert ep.as_good("CABTP", deep | {"CO070": None}, noon) == [] == ep.as_good("CABTP", deep, noon | {"CO070": {"nbm": 2.2}}) == ep.as_good("CABTP", {}, {})


def test_whose_report_decides():
    say = lambda *a: ep.rival(*a)["say"]  # noqa: E731
    assert say("CABTP", ["CO070"]) == "Copper is just as good. Its 5:00 report decides, before Empire."
    assert say("CABTP", ["CO070"], "5") == "Copper is just as good. Its 5:00 report decides, before Empire: Copper if its Overnight shows more than our 5\" for Winter Park."
    assert say("CO070", ["CABTP"], "5") == "Winter Park is just as good. Copper's 5:00 report decides, before Empire: stay with Copper if its Overnight shows at least our 5\" for Winter Park."
    assert say("CO070", ["CABTP", "SCEC2"]).endswith("before Empire. A-Basin is just as good too.") and ep.rival("CO070", ["CABTP"])["url"] == ep.REPORT["CO070"][1]
    assert say("CABTP", ["SCEC2"]) == "A-Basin is just as good. Check its report before Empire; not up, stay with Winter Park."
    x = ep.rival("SCEC2", ["CABTP", "CO070"])
    assert x["site"] == "CO070" and x["button"] == "Copper's report" and x["say"].endswith("stay with A-Basin. Winter Park is just as good too.")
    assert ep.rival("CABTP", []) is None


def rows(text):
    d = tempfile.mkdtemp()
    f = pathlib.Path(d) / "stakes.csv"
    f.write_text(HEAD + text, encoding="utf-8")
    out = ep.ad.rows(f)
    shutil.rmtree(d)
    return out


def test_stakes_take_off_what_was_there_last_evening():
    eve, five = "m/afternoon", "m/5am"
    got, at = ep.stakes(rows(f"2026-12-22,winter-park,17:20,1,2,16:00,{eve},\n2026-12-22,winter-park,03:44,6,7,16:00,{five},\n2026-12-22,copper,03:45,5,6,04:00,{five},\n2026-12-22,a-basin,03:45,,,unknown,{five},dark\n"
                             f"2026-12-21,copper,17:20,1,1,04:00,{eve},\n"), "2026-12-22")
    assert got == {"CABTP": {"in": [4, 6], "since": "5:20 pm"}, "CO070": {"in": [5, 6], "since": "04:00"}} and at == "3:45 am"      # yesterday's evening row is no baseline
    got, _ = ep.stakes(rows(f"2026-12-22,copper,17:20,5,6,x,{eve},\n2026-12-22,copper,03:45,1,2,unknown,{five},\n"), "2026-12-22")
    assert got == {"CO070": {"in": [1, 2], "since": None}}                  # lower than last evening: it was cleared, nothing is taken off
    got, _ = ep.stakes(rows(f"2026-12-22,copper,17:20,3,5,x,{eve},\n2026-12-22,copper,03:45,4,5,x,{five},\n"), "2026-12-22")
    assert got["CO070"]["in"] == [0, 2]                                     # never under 0
    got, _ = ep.stakes(rows(f"2026-12-22,copper,17:20,1,2,x,m/pm@17:20,\n2026-12-22,copper,03:45,6,7,x,m/5am@03:45,\n"), "2026-12-22")
    assert got["CO070"]["in"] == [4, 6]                                     # with a time in the labels, from the grading start on
    got, _ = ep.stakes(rows(f"2026-12-22,copper,13:30,5,5,x,{eve},\n2026-12-22,copper,16:35,1,2,x,m/short@16:41,\n2026-12-22,copper,03:45,6,7,x,{five},\n"), "2026-12-22")
    assert got["CO070"]["in"] == [4, 6]                                     # the short update of 4:35 pm reads them, after the clearing
    assert ep.stakes([], "2026-12-22") == ({}, None)


def alert(said, a="2026-12-22T01:00Z", b="2026-12-23T00:00Z", **kv):
    return ep.alert({"event": "Winter Weather Advisory", "from": a, "to": b, "on": ["Eisenhower Tunnel", "Rabbit Ears Pass"], "at": ["CABTP"], "said": said} | kv, NOW)


def test_an_alert_in_a_few_words():
    assert alert("Snow. Additional snow accumulations between 3 and 6 inches.") == {"what": "Winter weather advisory until 5 pm", "where": "Eisenhower Tunnel, Winter Park", "more": '3–6" more'}
    assert alert("Total snow accumulations of 8 to 14 inches.")["more"] == '8–14"' and alert("Snow accumulations up to four inches.")["more"] == 'up to 4"'
    assert alert("Winds gusting to 60 mph.")["more"] is None
    assert alert("", "2026-12-22T19:00Z", "2026-12-23T13:30Z")["what"] == "Winter weather advisory from 12 pm until 6:30 am Wed"


def test_zones_with_their_own_amounts_keep_them():
    a = {"event": "Winter Weather Advisory", "status": "Actual", "messageType": "Alert", "onset": "2026-12-22T01:00:00+00:00", "ends": "2026-12-23T00:00:00+00:00"}
    text = lambda x, where: a | {"description": f"* WHAT...Snow. Additional snow accumulations {x} inches.\n\n* WHERE...{where}."}  # noqa: E731
    by = {39.7209: text("between 5 and 10", "Foothills"), 39.80: text("of 3 to 9", "Mountains"), 39.68: text("of 3 to 9", "The Divide")}
    got = ep.alerts(None, NOW, True, lambda lat, lon: [by[lat]] if lat in by else [])["list"]
    assert [(x["where"], x["more"]) for x in got] == [("Eisenhower Tunnel, Berthoud Pass", '3–9" more'), ("Floyd Hill", '5–10" more')] or \
        [(x["where"], x["more"]) for x in got] == [("Floyd Hill", '5–10" more'), ("Eisenhower Tunnel, Berthoud Pass", '3–9" more')], got
    assert {x["what"] for x in got} == {"Winter weather advisory until 5 pm"}


def make(d, **skip):
    put = lambda n, x: n in skip or ep.put(d / f"{n}.json", x)  # noqa: E731
    put("gauges", {"to": "3 am", "in": {"CABTP": 4, "CO070": 5, "SCEC2": None}})
    more = {"9": [0.5, 1.5], "12": [1.0, 2.5], "16": [3.0, 3.5]}
    put("coming", {"from": "3 am", "resorts": {c: {"more": more, "tapers": "about 4 pm", "noon": {"hrrr": 1.0, "nbm": 2.5}} for c in ("CABTP", "CO070")} | {"SCEC2": {"more": None, "tapers": None, "noon": {"nbm": 2.0}, "why": "only NBM read"}}})
    k = {"temp": [-5, 0], "feels": -29, "feels_at": "9 am", "mostly": -20, "mph": [7, 20], "peak": "9 am", "from": "north", "rough": False, "light": "Good", "shut": [], "hold": {"word": "none", "lifts": []}, "slides": False}
    put("ski", {"say": None, "run": "2026-12-22T09:00Z", "lists": "2026-12-21", "resorts": {c: dict(k) for c in ep.SLUG}})
    put("alerts", {"list": [alert("")], "gaps": ["Copper"]})
    put("avalanche", {c: {"level": 3, "word": "Considerable", "where": f"backcountry near {n}", "warning": None} for c, n in ep.SLUG.items()})
    main = d / "main"
    (main / "live").mkdir(parents=True, exist_ok=True)
    (main / "live" / "stakes.csv").write_text(HEAD + "2026-12-22,copper,03:45,5,6,unknown,m/5am,\n", encoding="utf-8")
    (main / "live" / "forecasts.csv").write_text("issued,site,snow_from,snow_to,snow_ml,source\n2026-12-21,CABTP,2026-12-22,2026-12-22,5,system-day\n2026-12-21,CABTP,2026-12-22,2026-12-23,9,system\n2026-12-22,CABTP,2026-12-22,2026-12-22,8,system\n", encoding="utf-8")
    (d / "drive").mkdir(exist_ok=True)
    if "drive" not in skip:
        shutil.copy(HERE.parent / "app" / "assets" / "drive-dec22.json", d / "drive" / "drive.json")
    return main


WORDS = {"call": "GO", "site": "CABTP", "why": None, "read": [" ".join(["snow"] * 50), " ".join(["cold"] * 50)], "ski": "Cold."}


def draw(page):
    """The page as app.js draws it, tags taken out."""
    js = (HERE.parent / "app" / "app.js").read_text(encoding="utf-8")
    pick = lambda a, b: js[js.index(a):js.index(b, js.index(a))]  # noqa: E731
    code = (pick("  const $ =", "  const ago =") + "const addEventListener = () => 0;" + pick("  const goSpan =", "  /* It needs nothing from the rest")
            + f'Date.now = () => Date.parse("{ep.iso(NOW)}"); process.stdout.write(goPage(JSON.parse(process.argv[1])));')
    html = subprocess.run(["node", "-e", code, json.dumps(page)], capture_output=True, text=True, check=True).stdout
    return html, " ".join(re.sub(r"<[^>]+>", " ", html).split())


def test_a_whole_page():
    with tempfile.TemporaryDirectory() as x:
        d = pathlib.Path(x)
        main = make(d)
        from PIL import Image
        Image.new("RGB", (900, 700), "white").save(d / "shot.png")
        page, notes = ep.build(d, main, NOW, WORDS, [f"CO070={d / 'shot.png'}@100,100,480,320", f"CABTP={d / 'shot.png'}@800,600,480,320", "nonsense", f"CABTP={d / 'shot.png'}@0,0,900,700"])
    assert len(notes) == 3 and all(n.startswith("picture left out") for n in notes), notes
    r = {x["site"]: x for x in page["resorts"]}
    assert [x["site"] for x in page["resorts"]] == ["CABTP", "CO070", "SCEC2"] and r["CO070"]["stake"] == {"in": [5, 6], "since": None} and r["CABTP"]["stake"] is None
    assert base64.b64decode(r["CO070"]["pic"].split(",")[1])[:2] == b"\xff\xd8" and "pic" not in r["CABTP"]
    assert page["rival"]["say"] == 'Copper is just as good. Its 5:00 report decides, before Empire: Copper if its Overnight shows more than our 5" for Winter Park.'     # the evening's number, never one from the same morning
    assert page["pick"]["leave"] == "5:15" and page["unread"] == ["Winter Park's stake", "A-Basin's stake", "Alerts for Copper", "Road cameras and closures", "Any resort's morning report"]
    assert page["ski"]["resorts"]["CO070"]["slides"] and not page["ski"]["resorts"]["CABTP"]["slides"] and not page["ski"]["resorts"]["SCEC2"]["slides"]      # 6 + 1.5; 4 + 1.5; not known
    assert len(json.dumps(page)) < 150_000
    if shutil.which("node"):
        html, text = draw(page)
        assert "Leave by 5:15" in text and '5–6" on the board' in text and '4" deeper gauge, since 4 pm' in text and html.count("data:image/jpeg") == 1 and "Not today's" not in text
        assert "Winter weather advisory until 5 pm . Eisenhower Tunnel, Winter Park." in text and "Considerable, 3 of 5" in text and "Snow in Denver" in text or "Light snow in Denver" in text
        assert 'data-map="winterpark" data-day="2026-12-22"' in html and "<iframe" not in html       # the map loads only when he opens it


def test_whatever_is_missing_the_page_still_draws():
    with tempfile.TemporaryDirectory() as x:
        d = pathlib.Path(x)
        main = make(d, gauges=1, coming=1, ski=1, alerts=1, avalanche=1, drive=1)
        (main / "live" / "stakes.csv").unlink()
        page, _ = ep.build(d, main, NOW, WORDS)
        assert page["rival"] is None and page["ski"] is None and page["road"] is None and page["unread"][:4] == ["Any stake", "The gauges", "Snow still to come", "Wind, cold, light and lifts"]
        assert "Road cameras and closures" not in page["unread"]                # the whole drive is already named
        if shutil.which("node"):
            html, text = draw(page)
            assert "undefined" not in text and "null" not in text and "NaN" not in text and "Snow on the road: not read." in text and "Overnight, at the gauges" in text
        off, _ = ep.build(d, main, NOW, WORDS | {"call": "SKIP", "why": "The storm never came."})
        assert off["rival"] is None and (not shutil.which("node") or "Stay home The storm never came." in draw(off)[1])
        late, _ = ep.build(d, main, NOW + dt.timedelta(minutes=80), WORDS)
        assert late["pick"]["leave"] == "now"
        try:
            ep.build(d, main, NOW, WORDS | {"site": "SMASS"})
            raise AssertionError("a page for Snowmass")
        except SystemExit:
            pass


def test_the_words_are_checked_and_never_block():
    page = {"pick": {"call": "GO"}, "resorts": [{"gauge_in": 4, "more": {"9": [0.5, 1.5]}, "stake": {"in": [4, 5]}}]}
    check = lambda *read, **kv: ep.wrong({"read": list(read), **kv}, page)  # noqa: E731
    ok = " ".join(["word"] * 88) + ' 4" 1.5"'
    assert check(ok) == [] and "has 3 words" in check("only three words")[0]
    assert "look at the road" in check(ok + " Check COtrip first.")[0] and "generic" in check(ok, ski="Be careful out there.")[0]
    assert "nowhere on the page: 9\"" in check(ok + ' 9"')[0] and "dash" in check(ok + " snow — cold")[0]


def test_the_phone_keeps_the_newer_copy_and_only_today_counts_as_today():
    if not shutil.which("node"):
        return
    js = (HERE.parent / "app" / "app.js").read_text(encoding="utf-8")
    code = """const kept = JSON.parse(process.argv[1]), sent = JSON.parse(process.argv[2]), GO_FILES = ["x"], mtDay = () => "2026-12-23";
      const store = { get: () => JSON.stringify(kept), set() {} }, fetch = async () => ({ ok: true, json: async () => sent });""" + js[js.index("  async function goFile("):js.index("  const goSpan =")] + """
      Promise.all([goFile(), goFile(true)]).then((x) => process.stdout.write(JSON.stringify(x.map((e) => e && e.asof))));"""
    ask = lambda kept, sent: json.loads(subprocess.run(["node", "-e", code, json.dumps(kept), json.dumps(sent)], capture_output=True, text=True, check=True).stdout)  # noqa: E731
    e = lambda d, h: {"day": f"2026-12-{d}", "asof": f"2026-12-{d}T{h}:00Z"}  # noqa: E731
    assert ask(e(23, 11), e(23, 10)) == ["2026-12-23T11:00Z"] * 2 and ask(None, e(23, 10)) == ["2026-12-23T10:00Z"] * 2
    assert ask(e(22, 11), e(22, 10)) == ["2026-12-22T11:00Z", None] and ask(e(22, 11), e(23, 10)) == ["2026-12-23T10:00Z"] * 2       # yesterday's is never this morning's
    assert ask(e(23, 10), e(22, 11)) == ["2026-12-23T10:00Z"] * 2          # nor does an old copy from the site push this morning's off the phone


def test_finish_refuses_what_would_not_be_this_mornings_page():
    """Words that can't be drawn, or an earlier morning's readings: no file and exit 1, so that the whole message goes out and not a bare link."""
    with tempfile.TemporaryDirectory() as x:
        d, out, run = pathlib.Path(x), pathlib.Path(x) / "out.json", ep.run
        main = make(d)
        ep.run = lambda *a: {}
        try:
            def go(words, now=NOW):
                out.unlink(missing_ok=True)
                ep.put(d / "words.json", words)
                return ep.finish(d, now, False, main, [], out), out.exists()
            assert go(WORDS) == (1, False)                                                    # no `start` known
            ep.put(d / "morning.json", "2026-12-22")
            assert go(WORDS) == (0, True) and go(WORDS, NOW + dt.timedelta(days=1)) == (1, False)
            for bad in ([], {"site": "SMASS"}, WORDS | {"site": ["CABTP"]}, WORDS | {"call": "MAYBE"}, WORDS | {"read": [1]}, WORDS | {"read": {"a": 1}}, WORDS | {"ski": ["Cold."]}):
                assert go(bad) == (1, False), bad
            assert go(WORDS | {"call": "go", "read": "\n\n".join(WORDS["read"])}) == (0, True)
            page = json.loads(out.read_text(encoding="utf-8"))
            assert page["pick"]["call"] == "GO" and page["read"] == WORDS["read"]
            gate, ep.ec.gate = ep.ec.gate, lambda *a: ("no GO covers today", {})             # a `start` that stops at the gate still clears the folder
            ep.start(d, NOW, True, main)
            ep.ec.gate = gate
            assert not any((d / f"{n}.json").exists() for n in (*ep.PARTS, "words", "morning", "drive/drive"))
        finally:
            ep.run = run


def test_only_a_colorado_call_on_the_near_three_gets_a_page():
    with tempfile.TemporaryDirectory() as x:
        d, gate = pathlib.Path(x), ep.ec.gate
        try:
            for calls, why in (({"utah": {"site": "CLN", "alt": []}}, None), ({"colorado": {"site": "SMASS", "alt": ["CO070"]}}, None), ({}, "no GO covers today")):
                ep.ec.gate = lambda *a, c=calls, w=why: (w, c)
                assert ep.start(d / "go", NOW, True, d) == 0 and not (d / "go").exists()
        finally:
            ep.ec.gate = gate


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
