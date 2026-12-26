"""Tests for road_now.py: python3 pipeline/test_road_now.py   (no network)"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_drive as ad  # noqa: E402
import road_now as rn  # noqa: E402
from scan_text import scan_text  # noqa: E402

# as COtrip's list read on Dec 24 2026, cut short; the closure is made up
PAGE = """Road Conditions
I-70: Icy spots.
I-70
12/24/26 2:00PM EST

Between CO 9 and Exit 228: Georgetown (near Georgetown) from Mile Point 212.5 to Mile Point 226.9. Icy spots. Wet.

Patchy Blowing Snow. Wind gusts of up to 53 mph are expected.

I-70: High wind.
I-70
12/24/26 2:00PM EST

Between Exit 238 and Exit 254: US 40; Genesee from Mile Point 238.7 to Mile Point 252.4. High wind. Dry.

Patchy Blowing Snow. Wind gusts of up to 45 mph are expected.

US 6: Snow with icy and snow packed spots.
US 6
12/24/26 1:43PM EST

Between Montezuma Road and I-70; Loveland Pass from Mile Point 219.9 to Mile Point 229.9. Snow with icy and snow packed spots.

CO 9: Icy and snow packed.
CO 9
12/24/26 2:00PM EST

Between 3rd Street and I-70 (near Frisco) from Mile Point 66.6 to Mile Point 297.2. Icy and snow packed.

I-70 westbound: Road closed.
I-70
12/24/26 12:05AM MST

Between Exit 216 and Exit 213 from Mile Point 216 to Mile Point 213. Road closed due to a crash. Snow packed.
"""


def test_the_states_words():
    want = {"Icy spots. Slushy. Wet in areas.": "spots", "Icy and snow packed.": "snow", "Snow with ice and snow packed.": "snow", "Icy and snow packed spots. Wet.": "spots", "Wet.": "wet", "High wind. Dry.": "clear",
            "Snow with icy and snow packed spots.": "snow", "Slushy.": "spots", "High wind.": None, "Patchy blowing snow. Dry.": "clear", "Seasonal closure.": None, "Snow packed in areas.": "spots", "Snow packed and blowing snow.": "snow", "Icy and blowing snow.": "snow", "Snow packed with icy spots.": "snow",
            "Snowpacked.": "snow", "Icy.": "snow", "Snow packed spots.": "spots", "Snow packed. Wet.": "snow", "Wet in areas.": "wet",
            "Blowing and drifting snow. Dry.": "clear", "Drifting snow. Dry.": "clear", "Snowplows in the area. Wet.": "wet", "Snow covered.": "snow", "Snow-packed.": "snow"}
    assert {k: rn.level(k) for k in want} == want


def test_the_page():
    got = rn.read(PAGE, {"denver": {"level": "wet", "what": "I-70 at I-25"}, "herman": {"level": "clear", "what": "x"}}, ad.when("2026-12-24T19:15Z"))
    assert [(r["road"], r["from"], r["level"], r["at"]) for r in got["reports"]] == [("I-70", 212.5, "spots", "2026-12-24T19:00Z"), ("I-70", 238.7, "clear", "2026-12-24T19:00Z"), ("US 6", 219.9, "snow", "2026-12-24T18:43Z")]
    assert [(r["way"], r["from"], r["to"], r["at"]) for r in got["closed"]] == [("westbound", 213.0, 216.0, "2026-12-24T07:05Z")]
    see = {k: rn.worst(v) for k, v in rn.looks(got).items()}
    assert len(rn.looks(got)["herman"]) == 2
    assert {k: x["level"] for k, x in see.items()} == {"denver": "wet", "floyd": "clear", "idaho": "clear", "herman": "spots", "georgetown": "spots", "tunnel": "spots", "eisenhower": "spots", "loveland": "snow", "abasin": "snow"}, "the worse of the two; the rest not known"
    assert see["denver"]["from"] == "road camera" and rn.looks(None) == {}


def test_a_lane_is_not_a_road():
    assert all(rn.closure(x) for x in ("Road closed.", "Closed due to safety concerns.", "All lanes closed.", "Road closure.", "Tunnel closed.", "All westbound lanes closed.", "Both directions closed.",
                                              "Eastbound closed.", "Safety closure.", "Road closed due to a one vehicle crash."))
    assert not any(rn.closure(x) for x in ("Right lane closed.", "Express lane closed.", "Left lane closure.", "Seasonal closure.", "Exit ramp closed.", "Icy spots.", "Traffic impacts."))
    assert rn.read(PAGE.replace("I-70 westbound", "I-70 Westbound"), {}, ad.when("2026-12-24T19:15Z"))["closed"][0]["way"] == "westbound"
    for name, way in (("", None), (" in both directions", None), (" Both Directions", None), (" Eastbound", "eastbound"), (" Northbound", None)):
        got = rn.read(PAGE.replace("I-70 westbound:", f"I-70{name}:"), {}, ad.when("2026-12-24T19:15Z"))
        assert got["closed"][0]["way"] == way and ad.checked(got) == got
    for name in ("Frontage Road", "Business", "Eastbound Ramp"):
        assert not rn.read(PAGE.replace("I-70 westbound:", f"I-70 {name}:"), {}, ad.when("2026-12-24T19:15Z"))["closed"], "not our road"


def test_every_spot_has_a_place():
    assert set(rn.PLACES) == set(ad.SPOTS)


def test_the_command():
    with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as said, contextlib.redirect_stderr(io.StringIO()):
        page, out = pathlib.Path(d) / "p.txt", pathlib.Path(d) / "o.json"
        page.write_text(PAGE)
        assert rn.main([str(page), "--camera", "copper=snow:I-70 at CO 91: milepost 195", "--out", str(out)]) == 0
        assert json.loads(out.read_text())["cameras"] == {"copper": {"level": "snow", "what": "I-70 at CO 91: milepost 195"}} and "not known: denver" in said.getvalue()
        page.write_text("Service unavailable")
        for bad in (["--camera", "copper=icy:x"], []):
            try:
                rn.main([str(page), *bad, "--out", str(out)])
                raise AssertionError("saved a page with nothing in it, or a level that isn't one")
            except SystemExit as e:
                assert e.code == 2
        assert rn.held(out)["cameras"] and rn.held(pathlib.Path(d) / "none") is None


def test_the_steps_read_the_roads_for_him():
    """Aybars, Dec 24 2026: "check it yourself" removes the purpose of the section."""
    here = pathlib.Path(rn.__file__).parent
    early, scan = (here / "SCAN-EARLY.md").read_text(encoding="utf-8"), scan_text()
    for x in ('"READING COTRIP" in the header of `pipeline/road_now.py`', "python3 pipeline/app_drive.py --out", "never tell him to look", "never guess a level", "`live/road-now.json` if step 4 wrote it",
              "Closures not known", "[warning](SCAN.md#warnings)"):
        assert x in early, x
    assert "READING COTRIP" in rn.__doc__
    assert "only if its `day` is today" in early
    page = (here.parent / "app" / "app.js").read_text(encoding="utf-8").lower()
    assert "check the road" not in page and "before you leave" not in page
    for s in (early, scan):
        assert "cotrip.org" not in s and "to open before" not in s and "No program can read" not in s
    for x in ("never tell him to check a road", "#### Warnings\n", "specific to this situation", "days 4 to 7 included", "Each CHECK BY HAND is fixed the same way, or answered in Data gaps, before the push"):
        assert x in scan, x


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
