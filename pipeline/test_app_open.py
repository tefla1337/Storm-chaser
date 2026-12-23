"""Tests for app_open.py: python3 pipeline/test_app_open.py   (opens Chrome when there is one; no network)"""
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_open as ao  # noqa: E402

LOADING = '<main id="main"><p class="loading">Loading the forecast</p></main>'


def test_what_counts_as_drawn():
    assert ao.wrong('<main id="main"><section id="next"><h1>Wed</h1></section></main>', 'id="next"') is None
    assert ao.wrong(LOADING, "<h1").startswith("still loading") and ao.wrong("", "<h1") == "no page came back"
    assert ao.wrong('<h1>Bar</h1><main id="main"></main>', "<h1") == "no <h1 in it"


def test_a_script_error_is_caught():
    if not ao.CHROME:
        print("   no Chrome here: skipped")
        return
    good = "document.querySelector('main').innerHTML = '<h1 id=\"next\">x</h1>'"
    for script, ok in ((good, True), ("let D; const note = `${D.runs}`;" + good, False)):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "index.html").write_text(f"{LOADING}<script>{script}</script>")
        assert all(ao.check(d).values()) != ok and any(ao.check(d).values()) != ok


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
