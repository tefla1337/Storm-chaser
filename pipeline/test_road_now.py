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
            "Snow with icy and snow packed spots.": "snow", "Slushy.": "spots", "High wind.": None, "Patchy blowing snow. Dry.": "clear", "Seasonal closure.": None, "Snow packed in areas.": "spots"}
    assert {k: rn.level(k) for k in want} == want


def test_the_page():
    got = rn.read(PAGE, {"denver": {"level": "wet", "what": "I-70 at I-25"}, "herman": {"level": "clear", "what": "x"}}, ad.when("2026-12-24T19:15Z"))
    assert [(r["road"], r["from"], r["level"], r["at"]) for r in got["reports"]] == [("I-70", 212.5, "spots", "2026-12-24T19:00Z"), ("I-70", 238.7, "clear", "2026-12-24T19:00Z"), ("US 6", 219.9, "snow", "2026-12-24T18:43Z")]
    assert [(r["way"], r["from"], r["to"], r["at"]) for r in got["closed"]] == [("westbound", 213.0, 216.0, "2026-12-24T07:05Z")]
    see = rn.looks(got)
    assert {k: x["level"] for k, x in see.items()} == {"denver": "wet", "floyd": "clear", "idaho": "clear", "herman": "spots", "eisenhower": "spots", "loveland": "snow", "abasin": "snow"}, "the worse of the two; the rest not known"
    assert see["denver"]["from"] == "road camera" and rn.looks(None) == {}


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


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
