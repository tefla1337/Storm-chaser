"""Tests for app_open.py: python3 pipeline/test_app_open.py   (opens Chrome when there is one; no network)"""
import json
import pathlib
import re
import shutil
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
    assert ao.wrong('<main id="main"><section class="band goday"><h1>x</h1></section></main>', "", ao.GO) is None and ao.wrong(DRAWN, "", ao.GO) == "the page didn't draw"
    assert ao.wrong(NAV.format("utah") + '<h1>Bar</h1><main id="main"></main>', "", "utah") == "no heading in it"
    assert ao.stood_in('[1:2:INFO:CONSOLE:9] "story.js: ReferenceError: kinds is not defined", source: http://x/v2-pages.js (9)') == "ReferenceError: kinds is not defined" and ao.stood_in(STOPPED) is None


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
        assert bool(got.pop(ao.GO))                 # the GO-day page is looked at too, by its own mark: none of these has it
        assert sum(map(bool, got.values())) == bad, (name, got)


def test_broken_maps_in_chrome():
    """One tab with one map and two layers; the page's own script stands in for the app's."""
    if not ao.CHROME:
        print("   no Chrome here: skipped")
        return
    paint = "for (let i = 0; i < 300; i++) { x.fillStyle = `hsl(${i} 90% 50%)`; x.fillRect(i, 0, 1, 150); }"
    cases = {"good": (paint, None), "one layer fails": ("if (l === 'b') throw 0;" + paint, "B didn't load"), "one layer is blank": ("if (l === 'b') x.clearRect(0, 0, 300, 150); else {" + paint + "}", "B is blank"),
             "no map": (None, "no map on it")}
    every, ao.TABS = ao.TABS, ["utah"]
    try:
        for name, (script, want) in cases.items():
            d = pathlib.Path(tempfile.mkdtemp())
            box = '<div><button data-layer="a">A</button><button data-layer="b">B</button><div class="map"><div class="when"></div><canvas></canvas></div></div>' if script else ""
            js = f"""const cv = document.querySelector("canvas"), x = cv.getContext("2d"), w = document.querySelector(".when");
const go = (l) => {{ try {{ {script} w.textContent = l; cv.dataset.drawn = l; }} catch {{ w.textContent = "This map didn't load"; }} }};
document.querySelectorAll("button").forEach((b) => (b.onclick = () => setTimeout(go, 50, b.dataset.layer))); go("a");""" if script else ""
            (d / "index.html").write_text(f'{NAV.format("utah")}<main id="main"><h1>x</h1>{box}</main><script>{js}</script>')
            assert ao.maps(d) == {"utah": want}, name
    finally:
        ao.TABS = every


def test_a_map_check_cut_short_says_where():
    """A page that freezes on its second layer: the tab before it still counts, and the frozen map is named. A Chrome that never opens a page says so too."""
    if not ao.CHROME:
        print("   no Chrome here: skipped")
        return
    every, limits, chrome, drive = ao.TABS, (ao.LONGEST, ao.QUIET, ao.AGAIN), ao.CHROME, ao.drive
    ao.TABS, ao.LONGEST, ao.QUIET, ao.AGAIN = ["days", "utah"], 60, 5, 58
    try:
        d = pathlib.Path(tempfile.mkdtemp())
        js = """if (location.hash === "#utah") {
  document.querySelector("nav").innerHTML = '<a href="#utah" aria-current="page">x</a>';
  document.querySelector("main").innerHTML = '<h1>x</h1><div><button data-layer="a">A</button><button data-layer="b">B</button><div class="map"><div class="when"></div><canvas></canvas></div></div>';
  const cv = document.querySelector("canvas"), x = cv.getContext("2d");
  const go = (l) => { if (l === "b") for (;;); for (let i = 0; i < 300; i++) { x.fillStyle = `hsl(${i} 90% 50%)`; x.fillRect(i, 0, 1, 150); } cv.dataset.drawn = l; };
  document.querySelectorAll("button").forEach((b) => (b.onclick = () => go(b.dataset.layer))); go("a");
}"""
        (d / "index.html").write_text(f'{NAV.format("days")}<nav></nav><main id="main"><h1>x</h1></main><script>{js}</script>')
        assert ao.maps(d) == {"days": None, "utah": "no answer, stopped at utah, B"}
        ao.CHROME, ao.QUIET = shutil.which("cat"), 1        # starts, and never opens the page
        assert ao.maps(d) == dict.fromkeys(ao.TABS, "no answer, stopped before the first map")
        tries = [{"days": "A is blank", "at": "utah, B"}, {"days": None, "utah": None, "count": 3}]     # a blank map in a first try cut short isn't forgotten
        ao.drive = lambda *a: tries.pop(0)
        assert ao.maps(d) == {"days": "A is blank", "utah": None}
    finally:
        ao.TABS, (ao.LONGEST, ao.QUIET, ao.AGAIN), ao.CHROME, ao.drive = every, limits, chrome, drive


def test_what_fits_on_a_phone():
    """Each page has one thing on it: what a reader would trip over is named, and what is meant to be so is left alone."""
    if not ao.CHROME:
        print("   no Chrome here: skipped")
        return
    pages = {
        "good": ('<p style="font-size:60px">14"<span style="font-size:14px;margin-left:-12px">at the stake</span></p>', None),       # the inch mark hangs over the words
        "a table that slides": ('<div style="overflow-x:auto"><p style="width:900px">' + "one two three " * 9 + "</p></div>", None),
        "for screen readers": ('<p>Alta</p><p style="position:absolute;clip:rect(0 0 0 0);top:60px">Jackson</p>', None),
        "folded": ('<p>Alta</p><div style="height:0;overflow:hidden"><p style="margin:0">Jackson</p></div><p>Copper</p>', None),
        "a bar over the page": ('<div style="position:fixed;top:0;left:0;background:#000"><p>Menu Menu Menu</p></div><p style="margin-top:-60px">Alta Snowbird</p>', None),
        "names collide": ('<div style="display:grid;grid-template-columns:60px 60px;font-size:20px"><b>Alta/Snowbird</b><b>Jackson</b></div>', 'words over words: "Alta/Snowbird" on "Jackson"'),
        "a box over a number": ('<p style="margin:0">9–19"</p><p style="margin:-16px 0 0;position:relative;background:#eee">6 or more</p>', 'words over words: "9–19"" on "6 or more"'),
        "a scale's numbers": ('<div style="display:flex;font-size:13px">' + "".join(f"<span>{n}</span>" for n in (".05", ".1", ".15")) + "</div>", 'words over words: ".05" on ".1"'),
        "too wide": ('<p style="white-space:nowrap">' + "one two three " * 9 + "</p>", "slides sideways by"),
        "cut": ('<div style="overflow:hidden"><p style="white-space:nowrap">' + "one two three " * 9 + "</p></div>", "cut off at the side: one two three"),
    }
    every, ao.TABS = ao.TABS, [n.replace(" ", "-") for n in pages]
    try:
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "index.html").write_text(f"""<!DOCTYPE html><meta charset="utf-8"><style>body {{ margin: 20px; }}</style><nav style="height:1px;overflow:hidden"></nav><main id="main"></main><script>
const P = {json.dumps({t: h for t, (h, _) in zip(ao.TABS, pages.values())})}, t = location.hash.slice(1);
document.querySelector("nav").innerHTML = `<a href="#${{t}}" aria-current="page"></a>`; document.querySelector("main").innerHTML = `<h1>${{t}}</h1>` + P[t];</script>""")
        got = ao.phone(d)
    finally:
        ao.TABS = every
    for (name, (_, want)), said in zip(pages.items(), got.values()):
        assert (said is None) if want is None else (said or "").startswith("at ") and want in said, (name, said)
        assert want is None or all(f"at {w}, " in said for w in ao.PHONES), (name, said)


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
