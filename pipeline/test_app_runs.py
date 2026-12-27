"""Tests for app_runs.py: python3 pipeline/test_app_runs.py   (no network)"""
import datetime as dt
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_runs as ar  # noqa: E402

UTC = dt.timezone.utc
MORNING = dt.datetime(2026, 12, 23, 16, 0, tzinfo=UTC)          # 9 am Mountain
FILL = [f"Filler {i}" for i in range(ar.FEWEST)]


def jackson(*rows, others="CLOSED"):
    """The resort's list, as it sends it, with enough other runs to count as whole."""
    rows = [*rows, *((n, others, "") for n in FILL)]
    return json.dumps({"trails": {"x": {"name": "a lift"}, **{str(i): {"name": n, "openingStatus": o, "groomingStatus": g, "trailLevel": "BLUE_SQUARE"} for i, (n, o, g) in enumerate(rows)}}})


def powder(*rows, updated="2026-12-23T05:10:00", changed="2026-12-20T05:10:00"):
    rows = [*rows, *((n, "closed", "No") for n in FILL)]
    return json.dumps({"LastUpdate": "2026-12-23T09:00:00", "SnowReport": {"LastUpdate": updated}, "MountainAreas": [{"Trails": [{"Name": n, "StatusEnglish": o, "Grooming": g, "UpdateDate": changed} for n, o, g in rows]}]}, separators=(",", ":"))


def site(*names, mountain="jackson"):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "maps").mkdir()
    (d / "data").mkdir()
    (d / "maps" / "data.json").write_text(json.dumps({mountain: {"runs": [[n, ""] for n in names]}}))
    (d / "maps" / "status.json").write_text(json.dumps({mountain: {"d": "2026-12-01", "r": {}}}))
    return d


def load(d, name):
    return json.loads((d / name).read_text())


def test_each_list_is_read():
    powder = json.dumps({"MountainAreas": [{"Trails": [{"Name": "Mary Jane", "StatusEnglish": "open", "Grooming": "No"}, {"Name": "Cramner", "StatusEnglish": "open", "Grooming": "Yes"},
                                                       {"Name": "Derailer", "StatusEnglish": "closed", "Grooming": "No"}, {"Name": "Lil' Rodeo", "StatusEnglish": "open_ski_school_only", "Grooming": "Yes"},
                                                       {"Name": "Vagabond", "StatusEnglish": "lower_open", "Grooming": "Yes"}]}]})
    assert ar.powder(powder) == [("Mary Jane", True, False), ("Cramner", True, True), ("Derailer", False, False), ("Lil' Rodeo", False, True), ("Vagabond", "part", True)]
    powdr = [{"name": "Copperopolis", "type": "alpine_trail", "status": "open", "groom_status": "groomed"}, {"name": "Tubing", "type": "other", "status": "open", "groom_status": "groomed"}]
    assert ar.powdr(json.dumps(powdr)) == [("Copperopolis", True, True)]
    assert ar.alta('x{"name":"Devil\\u0027s Elbow","slug":"a","open":true,"groomed":false,"difficulty":"blue"}') == [("Devil's Elbow", True, False)]
    aspen = {"areas": [{"trails": [{"name": "Naked Lady", "isOpen": False, "isDayOpen": True, "isGroomed": True}]}, {"trails": None}]}
    assert ar.aspen(json.dumps(aspen)) == [("Naked Lady", True, True)]


def test_a_word_the_lists_never_used_is_refused_on_many_runs():
    six = [f"Run {i}" for i in range(6)]
    for list_ in (jackson(("Sundance", "OPEN", ""), others="Shut"), jackson(("Sundance", "OPEN", ""), *((n, "Open", "") for n in six)), jackson(("Sundance", "OPEN", ""), *((n, "OPEN", "Combed") for n in six)), jackson(("Sundance", "OPEN", "")).replace("openingStatus", "status"),
                  jackson(("Sundance", "OPEN", "")).replace("groomingStatus", "grooming")):
        d = site("Sundance")
        assert ar.main(d, MORNING, lambda k: list_) == 1 and load(d, "maps/status.json")["jackson"]["d"] == "2026-12-01" and not (d / "data" / "groomed.json").exists()


def test_a_word_the_lists_never_used_on_a_few_runs_leaves_only_those_out():
    five = [(f"Run {i}", "Maybe", "") for i in range(4)] + [("Rendezvous", "OPEN", "Combed")]
    d = site("Sundance", "Run 0", "Gros Ventre")
    assert ar.main(d, MORNING, lambda k: jackson(("Sundance", "OPEN", "Groomed AM"), ("Gros Ventre", "CLOSED", ""), *five)) == 0
    assert load(d, "maps/status.json")["jackson"] == {"d": "2026-12-23", "r": {"Sundance": "g", "Gros Ventre": "c"}}
    # it takes no code from a run with a similar name
    d = site("Crags Run", "Sundance")
    assert ar.main(d, MORNING, lambda k: jackson(("Crags Run", "Maybe", ""), ("The Crags", "CLOSED", ""), ("Sundance", "OPEN", ""))) == 0
    assert load(d, "maps/status.json")["jackson"]["r"] == {"Sundance": "o"}
    # Copper, Dec 24 2026: expected to open is not open yet
    assert ar.powdr(json.dumps([{"name": "Far East", "type": "alpine_trail", "status": "expected", "groom_status": "not_groomed"}])) == [("Far East", False, False)]


def test_text_where_aspen_sends_a_flag_is_refused():
    try:
        ar.aspen(json.dumps({"areas": [{"trails": [{"name": "Naked Lady", "isOpen": True, "isDayOpen": True, "isGroomed": "no"}]}]}))
        raise AssertionError("a word isn't a flag")
    except KeyError:
        pass


def test_names_match_literally_first_then_loosely():
    rows = [("The Crags", True, True), ("Crags Run", False, False), ("Upper Teewinot", True, True), ("Lower Teewinot", True, False), ("Après Vous", True, False), ("3 Bears", True, True)]
    got = ar.matched("jackson", ["Crags Run", "The Crags", "Teewinot", "Upper Teewinot", "Apres Vous", "Not There"], rows)
    assert got == {"Crags Run": "c", "The Crags": "g", "Teewinot": "o", "Upper Teewinot": "g", "Apres Vous": "o"}, got     # its upper half has a line of its own
    assert ar.matched("jackson", ["Teewinot"], rows) == {"Teewinot": "p"} and ar.matched("altabird", ["Three Bears"], rows) == {"Three Bears": "g"}
    assert ar.matched("jackson", ["Upper Solitude", "Crags"], [("Lower Solitude", True, True), ("Crags", True, True)]) == {"Crags": "g"}      # never the other half's


def test_partly_open():
    assert ar.matched("jackson", ["Gros Ventre"], [("Upper Gros Ventre", False, False), ("Lower Gros Ventre", True, True)]) == {"Gros Ventre": "h"}
    assert ar.matched("steamboat", ["Vagabond"], [("Vagabond", "part", True)]) == {"Vagabond": "h"}


def test_the_reading_goes_to_the_maps_and_the_record():
    d = site("Amphitheater", "Sundance")
    assert ar.main(d, MORNING, lambda k: jackson(("Amphitheater", "OPEN", "Groomed AM"), ("Sundance", "OPEN", ""))) == 0
    assert load(d, "maps/status.json") == {"jackson": {"d": "2026-12-23", "r": {"Amphitheater": "g", "Sundance": "o"}}}
    assert load(d, "data/groomed.json") == {"jackson": {"runs": ["Amphitheater", "Sundance"], "days": {"2026-12-23": "go"}}}
    assert [x.name for x in (d / "data").iterdir()].count("runs.json") == 0                       # app_maps.py's list for the map buttons


def test_a_list_from_yesterday_says_so_and_is_not_todays_grooming():
    d = site("Mary Jane", mountain="winterpark")
    assert ar.main(d, MORNING, lambda k: powder(("Mary Jane", "open", "Yes"), updated="2026-12-22T05:10:00")) == 0
    assert load(d, "maps/status.json") == {"winterpark": {"d": "2026-12-22", "r": {"Mary Jane": "g"}}} and load(d, "data/groomed.json") == {}


def test_a_day_with_no_run_changed_is_still_today():
    d = site("Mary Jane", mountain="winterpark")
    ar.main(d, MORNING, lambda k: powder(("Mary Jane", "open", "Yes")))
    d2 = site("49er", mountain="copper")
    old = int(dt.datetime(2026, 12, 20, 12, tzinfo=UTC).timestamp())
    ar.main(d2, MORNING, lambda k: json.dumps([{"name": n, "type": "alpine_trail", "status": "open", "groom_status": "groomed", "updated": old, "updated_at": "2026-12-20"} for n in ["49er", *FILL]], separators=(",", ":")))
    assert load(d, "maps/status.json")["winterpark"]["d"] == load(d2, "maps/status.json")["copper"]["d"] == "2026-12-23"
    assert list(load(d, "data/groomed.json")["winterpark"]["days"]) == list(load(d2, "data/groomed.json")["copper"]["days"]) == ["2026-12-23"]


def test_one_resorts_error_page_does_not_hide_behind_its_neighbor():
    d = site("Bassackwards", mountain="altabird")
    snowbird = json.dumps([{"name": n, "type": "alpine_trail", "status": "open", "groom_status": "groomed"} for n in ["Bassackwards", *FILL]])
    assert ar.main(d, MORNING, lambda k: snowbird if k == "snowbird" else "<html>sorry") == 1 and load(d, "maps/status.json")["altabird"]["d"] == "2026-12-01"


def test_the_lists_are_asked_every_three_hours_by_day_only():
    def day(get):
        d, asked = site("Sundance"), []
        for h in range(24):
            t = dt.datetime(2026, 12, 23, 7, 5, tzinfo=UTC) + dt.timedelta(hours=h)                # hourly from 12:05 am Mountain
            ar.main(d, t, lambda k: asked.append(h) or get(h))
        return asked, load(d, "maps/status.json")["jackson"]
    asked, last = day(lambda h: jackson(("Sundance", "OPEN", "")))
    assert asked == [6, 9, 12] and last == {"d": "2026-12-23", "r": {"Sundance": "o"}}             # between readings and in the evening, the held one
    asked, _ = day(lambda h: jackson(("Sundance", "OPEN" if h > 7 else "CLOSED", "")))             # all closed before the lifts start: asked again
    assert asked == [6, 7, 8, 11]


def test_the_record_keeps_the_first_reading_after_eight_and_new_runs():
    log = {}
    ar.keep(log, "2026-12-23", {"jackson": {"A": "g", "B": "o"}})
    ar.keep(log, "2026-12-23", {"jackson": {"A": "c", "B": "c"}})
    ar.keep(log, "2026-12-24", {"jackson": {"B": "g", "C": "o"}})
    assert log == {"jackson": {"runs": ["A", "B", "C"], "days": {"2026-12-23": "go", "2026-12-24": "-go"}}}, log
    d = site("Sundance")
    ar.main(d, dt.datetime(2026, 12, 23, 13, 5, tzinfo=UTC), lambda k: jackson(("Sundance", "OPEN", "")))       # 6:05 am: shown, not recorded
    assert load(d, "maps/status.json")["jackson"]["d"] == "2026-12-23" and not (d / "data" / "groomed.json").exists()


def test_a_list_that_fails_keeps_the_last_one_with_its_day():
    d = site("Sundance")
    assert ar.main(d, MORNING, lambda k: "<html>down for maintenance") == 1       # every list failed: the job says so
    assert load(d, "maps/status.json")["jackson"]["d"] == "2026-12-01"          # never read: the copy the maps came with
    ar.main(d, MORNING + dt.timedelta(days=1), lambda k: jackson(("Sundance", "OPEN", "")))
    ar.main(d, MORNING + dt.timedelta(days=2), lambda k: jackson(("Sundance", "CLOSED", "")))       # nothing open: no news, no failure
    assert load(d, "maps/status.json")["jackson"] == {"d": "2026-12-24", "r": {"Sundance": "o"}}
    assert list(load(d, "data/groomed.json")["jackson"]["days"]) == ["2026-12-24"]
    assert ar.main(d, MORNING + dt.timedelta(days=2, hours=1), lambda k: jackson(("Fundance", "OPEN", ""))) == 1       # none of the map's names in it


def test_no_storm_maps_no_requests():
    d = pathlib.Path(tempfile.mkdtemp())
    ar.main(d, MORNING, lambda k: 1 / 0)


def test_the_last_day_a_run_was_open_is_kept():
    """A bowl shut for a day by wind is told from one that has not opened: Jackson's Headwall runs, Dec 24 to 26 2026."""
    d, hours = site("Fremont", "Corbet's Couloir", "Sundance"), dt.timedelta(hours=24)
    (d / "data" / "groomed.json").write_text(json.dumps({"jackson": {"runs": ["Fremont", "Corbet's Couloir"], "days": {"2026-12-05": "oc", "2026-12-21": "oc", "2026-12-22": "cc"}}}))
    read = lambda now, f: ar.main(d, now, lambda k: jackson(("Fremont", f, ""), ("Corbet's Couloir", "CLOSED", ""), ("Sundance", "OPEN", "GROOMED"))) or load(d, "maps/status.json")["jackson"]
    x = read(MORNING, "CLOSED")                                                      # the first time, from the mornings kept so far
    assert x["seen"] == {"Fremont": "2026-12-21"} and x["r"]["Fremont"] == "c" and x["at"].startswith("2026-12-23T16")
    x = read(MORNING + dt.timedelta(hours=3), "OPEN")                                # opened at noon, which the morning record never sees
    assert "seen" not in x and load(d, "data/groomed.json")["jackson"]["days"]["2026-12-23"][0] == "c"
    assert read(MORNING + hours, "CLOSED")["seen"] == {"Fremont": "2026-12-23"}
    assert "seen" not in read(MORNING + hours * 15, "CLOSED")                        # too long ago to say it will be back


def test_runs_on_hold_are_named():
    d = site("Slalom Slope", "Pallavicini", "Ramrod", mountain="abasin")
    x = ar.main(d, MORNING, lambda k: powder(("Slalom Slope", "hold", "No"), ("Pallavicini", "closed", "No"), ("Ramrod", "open", "Yes"))) or load(d, "maps/status.json")["abasin"]
    assert x == {"d": "2026-12-23", "r": {"Slalom Slope": "c", "Pallavicini": "c", "Ramrod": "g"}, "at": "2026-12-23T16:00:00+00:00", "wait": ["Slalom Slope"]}


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"ok ({len(tests)} tests)")
