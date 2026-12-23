"""Tests for app_open.py: python3 pipeline/test_app_open.py   (opens Chrome when there is one; no network)"""
import pathlib
import re
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import app_open as ao  # noqa: E402

NAV = '<a href="#{}" aria-current="page">x</a>'
LOADING = '<main id="main"><p class="loading">Loading the forecast</p></main>'
DRAWN = '<main id="main"><h1>x</h1></main>'
ALL = len(ao.TABS)
STOPPED = '[1:2:ERROR:CONSOLE:9] "Uncaught TypeError: a is not a function", source: http://127.0.0.1/app.js (9)'


def test_what_counts_as_drawn():
    ok = NAV.format("utah") + DRAWN
    assert ao.wrong(ok, "", "utah") is None and ao.wrong(ok, '"Failed to load resource", source: x', "utah") is None
    assert ao.wrong(ok, "", "wyoming") == "another tab opened in its place"
    assert ao.wrong(ok, STOPPED, "utah") == "a script stopped: Uncaught TypeError: a is not a function"
    assert ao.wrong(LOADING, "", "utah").startswith("still loading") and ao.wrong("", "cannot open display", "utah") == "no page came back: cannot open display"
    assert ao.wrong(NAV.format("utah") + '<h1>Bar</h1><main id="main"></main>', "", "utah") == "no heading in it"


def test_broken_pages_in_chrome():
    if not ao.CHROME:
        print("   no Chrome here: skipped")
        return
    draw = "const go = (t) => { document.querySelector('nav').innerHTML = `<a href=\"#${t}\" aria-current=\"page\">x</a>`; document.querySelector('main').innerHTML = '<h1>x</h1>' };"
    pages = {"good": (draw + "go(location.hash.slice(1))", 0), "never draws": ("let D; const note = `${D.runs}`;" + draw + "go(location.hash.slice(1))", ALL),
             "stops after drawing": (draw + "go(location.hash.slice(1)); setTimeout(() => nothing(), 50)", ALL),
             "a promise fails": (draw + "go(location.hash.slice(1)); Promise.reject(new Error('map'))", ALL), "always the first tab": (draw + "go('today')", ALL - 1)}
    for name, (script, bad) in pages.items():
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "index.html").write_text(f"<nav></nav>{LOADING}<script>{script}</script>")
        got = ao.check(d)
        assert sum(map(bool, got.values())) == bad, (name, got)


def test_what_the_phone_saves():
    """The page's own files are on the list, and it asks no other company for anything. app_open.py --no-signal checks the whole copy (app.yml, on pull requests)."""
    app = pathlib.Path(__file__).resolve().parents[1] / "app"
    names = set(re.findall(r'"([^"]+)"', re.search(r"SAVED = \[\n(.*?)\n", (app / "app.js").read_text())[1]))
    page = (app / "index.html").read_text()
    assert {*re.findall(r'<script src="([^"]+)"', page), "app.css", "./", "assets/overpass.woff2"} <= names and all((app / n).exists() for n in names)
    assert "https://" not in re.sub(r"<meta.*?>", "", page)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
