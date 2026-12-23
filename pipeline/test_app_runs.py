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


def jackson(*rows):
    """The resort's list, as it sends it, with enough other runs to count as whole."""
    rows = [*rows, *((n, "CLOSED", None) for n in FILL)]
    return json.dumps({"trails": {str(i): {"name": n, "openingStatus": o, "groomingStatus": g, "trailLevel": "BLUE_SQUARE"} for i, (n, o, g) in enumerate(rows)}})


def site(*names):
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "maps").mkdir()
    (d / "data").mkdir()
    (d / "maps" / "data.json").write_text(json.dumps({"jackson": {"runs": [[n, ""] for n in names]}}))
    (d / "maps" / "status.json").write_text('{"jackson":{"d":"2026-12-01","r":{}}}')
    return d


def load(d, name):
    return json.loads((d / name).read_text())


def test_each_list_is_read():
    powder = json.dumps({"MountainAreas": [{"Trails": [{"Name": "Mary Jane", "StatusEnglish": "open", "Grooming": "No"}, {"Name": "Cramner", "StatusEnglish": "open", "Grooming": "Yes"},
                                                       {"Name": "Derailer", "StatusEnglish": "closed", "Grooming": "No"}, {"Name": "Lil' Rodeo", "StatusEnglish": "open_ski_school_only", "Grooming": "Yes"},
                                                       {"Name": "Vagabond", "StatusEnglish": "lower_open", "Grooming": "Yes"}]}]})
    assert ar.powder(powder) == [("Mary Jane", True, False), ("Cramner", True, True), ("Derailer", False, False), ("Lil' Rodeo", False, True), ("Vagabond", True, True)]
    powdr = [{"name": "Copperopolis", "type": "alpine_trail", "status": "open", "groom_status": "groomed"}, {"name": "Tubing", "type": "other", "status": "open", "groom_status": "groomed"}]
    assert ar.powdr(json.dumps(powdr)) == [("Copperopolis", True, True)]
    assert ar.alta('x{"name":"Devil\\u0027s Elbow","slug":"a","open":true,"groomed":false,"difficulty":"blue"}') == [("Devil's Elbow", True, False)]
    aspen = {"areas": [{"trails": [{"name": "Naked Lady", "isOpen": False, "isDayOpen": True, "isGroomed": True}]}, {"trails": None}]}
    assert ar.aspen(json.dumps(aspen)) == [("Naked Lady", True, True)]


def test_names_match_literally_first_then_loosely():
    rows = [("Crags", True, True), ("Crags Run", False, False), ("Upper Teewinot", True, True), ("Lower Teewinot", True, False), ("Après Vous", True, False), ("3 Bears", True, True)]
    got = ar.matched("jackson", ["Crags Run", "The Crags", "Teewinot", "Teewinot (U)", "Apres Vous", "Not There"], rows)
    assert got == {"Crags Run": "c", "The Crags": "g", "Teewinot": "p", "Teewinot (U)": "g", "Apres Vous": "o"}, got
    assert ar.matched("altabird", ["Three Bears"], rows) == {"Three Bears": "g"}


def test_a_closed_half_does_not_hide_the_groomed_half():
    assert ar.matched("jackson", ["Gros Ventre"], [("Upper Gros Ventre", False, False), ("Lower Gros Ventre", True, True)]) == {"Gros Ventre": "g"}


def test_the_reading_goes_to_the_maps_and_the_record():
    d = site("Amphitheater", "Sundance")
    ar.main(d, MORNING, lambda k: jackson(("Amphitheater", "OPEN", "Groomed"), ("Sundance", "OPEN", None)))
    assert load(d, "maps/status.json") == {"jackson": {"d": "2026-12-23", "r": {"Amphitheater": "g", "Sundance": "o"}}}
    assert load(d, "data/groomed.json") == {"jackson": {"runs": ["Amphitheater", "Sundance"], "days": {"2026-12-23": "go"}}}


def test_the_lists_are_asked_every_three_hours_by_day_only():
    d, asked = site("Sundance"), []

    def get(k):
        asked.append(k)
        return jackson(("Sundance", "OPEN", None))

    for h in range(24):
        ar.main(d, dt.datetime(2026, 12, 23, 7, 5, tzinfo=UTC) + dt.timedelta(hours=h), get)       # hourly from 12:05 am Mountain
    assert len(asked) == 3, asked                                                                 # 6, 9 and 12
    assert load(d, "maps/status.json")["jackson"]["r"] == {"Sundance": "o"}                       # between readings, the held one


def test_the_record_keeps_the_first_reading_after_eight_and_new_runs():
    log = {}
    ar.keep(log, "2026-12-23", {"jackson": {"A": "g", "B": "o"}})
    ar.keep(log, "2026-12-23", {"jackson": {"A": "c", "B": "c"}})
    ar.keep(log, "2026-12-24", {"jackson": {"B": "g", "C": "o"}})
    assert log == {"jackson": {"runs": ["A", "B", "C"], "days": {"2026-12-23": "go", "2026-12-24": "-go"}}}, log
    d = site("Sundance")
    ar.main(d, dt.datetime(2026, 12, 23, 13, 5, tzinfo=UTC), lambda k: jackson(("Sundance", "OPEN", None)))       # 6:05 am: shown, not recorded
    assert load(d, "maps/status.json")["jackson"]["d"] == "2026-12-23" and not (d / "data" / "groomed.json").exists()


def test_a_list_that_fails_keeps_the_last_one_with_its_day():
    d = site("Sundance")
    ar.main(d, MORNING, lambda k: "<html>down for maintenance")
    assert load(d, "maps/status.json")["jackson"]["d"] == "2026-12-01"          # never read: the copy the maps came with
    ar.main(d, MORNING + dt.timedelta(days=1), lambda k: jackson(("Sundance", "OPEN", None)))
    ar.main(d, MORNING + dt.timedelta(days=2), lambda k: '{"trails": {}}')      # an empty list isn't a closed mountain
    assert load(d, "maps/status.json")["jackson"] == {"d": "2026-12-24", "r": {"Sundance": "o"}}
    assert list(load(d, "data/groomed.json")["jackson"]["days"]) == ["2026-12-24"]


def test_no_storm_maps_no_requests():
    d = pathlib.Path(tempfile.mkdtemp())
    ar.main(d, MORNING, lambda k: 1 / 0)


if __name__ == "__main__":
    tests = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for t in tests:
        t()
    print(f"ok ({len(tests)} tests)")
