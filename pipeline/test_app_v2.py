"""Tests for app_v2.py, the new app laid into the built site: python3 pipeline/test_app_v2.py   (no network, no Chrome)"""
import contextlib
import io
import hashlib
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "v2" / "make")]
import app_days  # noqa: E402
import app_v2  # noqa: E402
import plans as take_plans  # noqa: E402


def track(run, hours=(0, 6), part=""):
    name = lambda h: f"{run[:13].replace('-', '').replace('T', '')}-{h:03}{part}"  # noqa: E731
    return {"run": run, "frames": [{"h": h, "img": f"track/{name(h)}.webp", "p": [[h, 1]], "c": [["L", 990]], "t": [[540, h]]} for h in hours], "nx": 3}


def site(run="2026-12-27T12:00Z"):
    """What app.yml has built when app_v2.py runs, without the maps."""
    d = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(ROOT / "app", d, dirs_exist_ok=True)
    (d / "data").mkdir()
    (d / "data" / "track.json").write_text(json.dumps(track(run)))
    return d


def run(d, *a, **k):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        bad = app_v2.main(d, *a, **k)
    return bad, out.getvalue()


def no_season(site, scores):                    # the real one reads live/, which tests.yml takes away; app.yml's own build on every pull request runs it
    (site / "data" / "season.json").write_text("{}")


app_v2.season = no_season


def test_storm_track_by_the_hour():
    d = site()
    whole = (d / "data" / "track.json").read_text()
    app_v2.hours(d)
    head = json.loads((d / "data" / "hours" / "head.json").read_text())
    for f in head["frames"]:                    # put back together it is the same file, and today's app still has the whole one
        f |= json.loads((d / "data" / f.pop("at")).read_text())
    assert head == json.loads(whole) and (d / "data" / "track.json").read_text() == whole
    for r in ("2026-12-27T18:00Z", "2026-12-28T00:00Z"):
        (d / "data" / "track.json").write_text(json.dumps(track(r, part="-full")))
        app_v2.hours(d)
    assert sorted({f.name[:10] for f in (d / "data" / "hours").glob("[0-9]*")}) == ["2026122718", "2026122800"]     # a page still open on the run before finds its hours
    (d / "data" / "track.json").write_text("{")
    bad, said = run(d)
    assert "the storm track by the hour" in bad and "::error::" in said
    assert not (d / "data" / "hours" / "head.json").exists() and (d / "v2.html").exists()        # so the page asks for the whole file, not an older run


def test_beside_and_in_front():
    d = site()
    mine = (d / "index.html").read_text()
    assert run(d)[0] == []
    assert (d / "index.html").read_text() == mine and not (d / "old.html").exists() and (d / "sw.js").read_text() == (ROOT / "app" / "sw.js").read_text()
    assert all((d / f.name).read_text() == f.read_text() for f in (ROOT / "app").iterdir() if f.suffix in {".js", ".css"})       # none of today's own files is touched
    new = (d / "v2.html").read_text()
    d = site()
    assert run(d, front=True)[0] == []
    old, moved = (d / "old.html").read_text(), (d / "v2.html").read_text()
    assert 'location.replace("./" + location.hash)' in moved and "v2-" not in moved                                                # a tab left open on the trial's address
    front, sw = (d / "index.html").read_text(), (d / "sw.js").read_text()
    of = re.search(r'<meta name="art" content="(\w{16})">\n', front)
    assert front.replace(of[0], "") == new
    # the worker knows what each file of assets/ holds, by the same list the page names, and is v2's own otherwise
    art = json.loads(re.search(r"^  ART = (.*),$", sw, re.M)[1])
    assert re.sub(r"^  ART = .*$", "  ART = {},", sw, flags=re.M).replace(f'"{of[1]}"', '""') == (ROOT / "v2" / "sw.js").read_text()
    held = {f.relative_to(d).as_posix() for f in (d / "assets").rglob("*") if f.is_file()}
    assert {f for f in held if "/day-" not in f} == set(art) and "assets/peak/alta-mountain-s.webp" in art
    assert all(hashlib.sha256((d / f).read_bytes()).hexdigest().startswith(h) and len(h) == 16 for f, h in art.items())
    assert old.replace(app_v2.NO_WORKER + "\n", "").replace(app_v2.BACK, "") == mine and app_v2.BACK in old and old.index("serviceWorker") < old.index("app.js")
    # each app saves the page for no signal only while that page is its own, and both workers pass over a set with a script missing (tried in Chrome, Dec 27 2026: before, a
    # phone that opened its saved copy just after a switch kept one app's page with the other's scripts, and it never opened)
    mark = lambda f: re.search(r'if \(page && !/ src="([\w.\\-]+)"/\.test\(await page', (d / f).read_text())[1].replace("\\", "")  # noqa: E731
    assert f' src="{mark("v2-live.js")}"' in new and f' src="{mark("app.js")}"' in mine and mark("app.js") not in new and mark("v2-live.js") not in mine
    opened = [(ROOT / a / "sw.js").read_text().split("async function saved()")[1] for a in ("app", "v2")]
    assert opened[0] == opened[1] and "held.some" in opened[0]
    try:
        run(d, front=True)
        raise AssertionError("laid v2 over v2: today's app would be lost")
    except ValueError:
        pass


def test_everything_the_page_and_the_saved_copy_ask_for_is_there():
    d = site()
    run(d, front=True)
    page, live = (d / "index.html").read_text(), (d / "v2-live.js").read_text()
    asks = re.findall(r'(?:src|href)="([^"#]+)"', page)
    assert "https://" not in re.sub(r"<meta.*?>", "", page)                                     # it asks no other company for anything
    assert len(asks) > 8 and all((d / a).exists() for a in asks), [a for a in asks if not (d / a).exists()]
    faces = re.findall(r"url\(([^)]+)\)", (d / "v2-fonts.css").read_text())
    names = re.search(r'\["(400[^\]]+)\]\.map', live)[1].replace('"', "").split(", ")
    assert {f"assets/barlow-{n}.woff2" for n in names} == {f.strip("\"'") for f in faces} and all((d / f.strip("\"'")).exists() for f in faces)
    ours = re.findall(r'url\("([^"]+)"\)', (d / "v2-type.css").read_text())                    # the page's own two, and what no signal needs of them
    assert len(ours) == 2 and all((d / f).exists() and f'"{f}"' in live for f in ours) and page.index("v2-look.css") < page.index("v2-type.css")
    for n in ("assets/outline.json", "assets/normal500.json", "season.json", "alta.json", "skiday.json"):
        assert n in live and (d / n).exists(), n
    for k in ("wide", "near", "colorado", "utah", "wyoming"):
        assert all((d / f"assets/terrain-{k}-{t}.webp").exists() for t in ("night", "shade"))


def test_home_headline_long_or_short():
    """One statement is set largest and the rest goes under it; a long one steps down; a date's full stop is no end of a sentence."""
    pick = lambda f, a: re.search(rf"^const {a} = (?:.*;$|[\s\S]*?^}};)", (ROOT / "v2" / f).read_text(encoding="utf-8"), re.M)[0]  # noqa: E731
    code = "const inline = (s) => s, opening = (s) => s; let D;" + pick("charts.js", "sentence") + pick("story.js", "bigLine") + pick("story.js", "headParts") + pick("story.js", "headline") + """
      const say = (h, overall) => ((D = { overview: { headline: h, overall } }), headline());
      console.log(JSON.stringify([say("Dense snow for Utah Wednesday. California gets more."), say("Quiet week, powder next weekend"), say("Snow from Jan. 2 to Jan. 4 in Utah. Then dry."),
        say("A ".repeat(40) + "end. B."), say("A ".repeat(60) + "end."), say("", "The opening."), say(undefined, undefined), say("Why wait? Go."), say("The U.S. model is wet. Utah waits."), say("Storm on Fri. and Sat. for Utah.")]));"""
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]
    a, b, c, two, three, none, empty, ask, us, fri = json.loads(r.stdout)
    assert a == '<h1>Dense snow for Utah Wednesday</h1><p class="x-more">California gets more.</p>' and b == "<h1>Quiet week, powder next weekend</h1>"
    assert "Jan. 4 in Utah" in c.split("</h1>")[0] and 'class="len2"' in two and 'class="len3"' in three
    assert none == "<h1>The opening</h1>" and empty == "<h1></h1>" and ask.startswith("<h1>Why wait?</h1>")
    assert us.startswith("<h1>The U.S. model is wet") and fri == "<h1>Storm on Fri. and Sat. for Utah</h1>"
    css = (ROOT / "v2" / "type.css").read_text(encoding="utf-8")
    assert all(f"h1.{k} " in css for k in ("len2", "len3"))


def test_a_mountain_with_a_picture_has_all_of_it():
    """Its files, and amounts by height that are still the ones the live maps and our numbers use (pipeline/app_bands.json)."""
    js, home = (ROOT / "v2" / "peak.js").read_text(encoding="utf-8"), ROOT / "v2" / "assets" / "peak"
    maps = json.loads((ROOT / "pipeline" / "app_bands.json").read_text(encoding="utf-8"))["maps"]
    rows = re.findall(r'^  [A-Z0-9]+: \{ live: "(\w+)",.* pics: \[(\[.*\])\] \},$', js, re.M)
    assert rows and rows[0][0] in maps, rows
    for live, pics in rows:
        names = re.findall(r'\["(\w+)"', pics)
        for name in names:
            assert all((home / f"{name}-{k}{s}.webp").exists() for k in ("mountain", "cloudy", "share") for s in ("", "-s")), name
            assert len(names) == 1 or (home / f"{name}-t.webp").exists(), name
            fixed = json.loads((home / f"{name}.json").read_text(encoding="utf-8"))
            assert all(len(x["line"]) > 1 and len(x.get("label", [0, 0])) == 2 for x in fixed["lifts"].values()), name
            areas = {n: share for n, _, _, share in fixed["areas"]}
            assert len(areas) > 2 and all(0.2 < v < 2 for v in areas.values()) and set(fixed["few"]) <= set(areas) and fixed["most"] >= max(areas.values()) - 0.02, (name, areas)
            now = {k: maps[live][k] for k in ("g", "ref", "stake", "curve") if k in maps[live]}
            assert live == "jackson" or fixed["rise"] == now, (name, "drawn with an older rise of snow with height: run the picture's page files again")


def test_every_lap_can_be_drawn_and_found():
    """assets/where/: each mountain's laps are in its own zones and on its own pictures, with an outline inside them and a lift the picture knows, where it shows that lift at all."""
    js, home = (ROOT / "v2" / "where.js").read_text(encoding="utf-8"), ROOT / "v2" / "assets"
    place = dict(re.findall(r'"?(\w+)"?: "([\w-]+)"', js[js.index("const PLACE = {"):js.index("},", js.index("const PLACE = {"))]))
    peaks = re.findall(r'\["(\w+)"', "".join(re.findall(r"pics: \[(.*)\] \},", (ROOT / "v2" / "peak.js").read_text(encoding="utf-8"))))
    assert set(place) == set(peaks) and {f.stem for f in (home / "where").glob("*.json")} == set(place.values())
    for slug in set(place.values()):
        w = json.loads((home / "where" / f"{slug}.json").read_text(encoding="utf-8"))
        assert len(w["laps"]) > 12 and any(q.get("top") for q in w["laps"]), slug
        for q in w["laps"]:
            assert q["a"] in w["areas"] and q["n"] and 1 <= len(q["r"]) <= 6 and q["l"] and all(0 <= x <= 5 for x in q["lv"]), (slug, q["n"])
            if "pic" not in q:
                continue
            lifts = json.loads((home / "peak" / f"{q['pic']}.json").read_text(encoding="utf-8"))["lifts"]
            assert place[q["pic"]] == slug and (q["s"] is None or q["s"] in lifts) and q["ft"] > 250, (slug, q["n"])
            assert q["d"] and all(len(d) > 5 and len(d) % 2 == 0 and all(-1 <= x <= 101 for x in d) for d in q["d"]), (slug, q["n"])
            assert q["box"][0] < q["box"][2] and q["box"][1] < q["box"][3] and all(-1 <= x <= 101 for x in q["at"]), (slug, q["n"])


def test_the_laps_for_a_day():
    """where.js: open runs only, the plan's order, well-known first in a step, one for each lift in a step, a part of the mountain's next lap off another lift when there is room, three at most, and never a lap no picture shows, but for one line of words. And the plan's words, short."""
    if not shutil.which("node"):
        return
    js = (ROOT / "v2" / "where.js").read_text(encoding="utf-8")
    code = 'const cap = (s) => s[0].toUpperCase() + s.slice(1), OPEN = new Set(["o", "g", "p"]);' + js[js.index("function pick("):js.index("/* ---- words")] + "const parts = (s) => s.split(/(?<=\\.)\\s+/).filter(Boolean);" + js[js.index("const intro = "):js.index("/* ---- the button")] + """
const lap = (n, a, l, more = {}) => ({ n, a, l, r: [n], pic: "x", ...more }),
  W = { laps: [lap("A1", "A", "one"), lap("A2", "A", "one"), lap("B1", "B", "one", { top: 1 }), lap("C1", "C", "two", { via: ["Way"] }), lap("D0", "D", "three", { low: 1 }), lap("E1", "E", "four", { r: ["E1", "E2"] }), lap("F1", "F", "five", { pic: undefined, top: 1 }), lap("G1", "G", "six"), lap("H1", "H", "seven"), lap("H2", "H", "seven"), lap("H3", "H", "eight")] },
  areas = ["A", "B", "C", "D", "E", "F", "G", "H"],
  plan = (...g) => ({ groups: g.map((x) => ({ areas: x.map((i) => ({ i, why: "" })) })) }),
  st = (o) => Object.fromEntries("A1 A2 B1 C1 Way D0 E1 E2 F1 G1 H1 H2 H3".split(" ").map((r) => [r, "o"]).concat(Object.entries(o))),
  see = (p, s) => { const t = today(p, W, areas, st(s)); return [t.picks.map((q) => q.n).join(" "), t.also?.n || ""]; };
console.log(JSON.stringify([see(plan([0, 1], [2]), {}), see(plan([0, 1], [2]), { B1: "c", A1: "h" }), see(plan([2]), { Way: "c" }), see(plan([3, 4]), { E2: "c" }), see(plan([3, 4]), {}), see(plan([5, 0], [2, 4, 6, 7]), {}), see(plan([0]), { A1: "c", A2: "c" }), see(plan([7], [2]), {}),
  why({ why: "Trees beside the runs help you see the bumps. Partly out of the wind, so it may hold a little extra. Groomed runs feel the wind less." }), why({ why: "Sun from 10 am to 2 pm. Something new." }), why({ why: "Sun." }, true),
  intro({ say: "Look for shade. Tucker Mountain should hold the softest snow. Save the Resolution side for the middle of the day." }, [{ g: 0 }]), intro({ say: "Look for shade. Tucker Mountain should hold the softest snow." }, [{ g: 1 }]),
  back({ say: "Stay near trees. May be back: Devil's Castle and Castle Apron, closed today but open in the week before." }), back({ say: "Stay near trees." })]));"""
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got[:8] == [["B1 C1", ""], ["A2 C1", ""], ["", ""], ["D0", ""], ["E1 D0", ""], ["A1 C1 E1", "F1"], ["", ""], ["H1 H3 C1", ""]], got
    assert got[8:] == ["Trees beside it, a bit out of the wind", "Sun from 10 am to 2 pm, something new", "", "Look for shade. Tucker Mountain should hold the softest snow.", "Look for shade.",
                       "May be back: Devil's Castle and Castle Apron.", ""], got[8:]


def test_a_mountain_whose_plan_fails_gets_one_more_try():
    """plans.sh with a stand-in for node: Jackson fails once, Copper every time."""
    t = pathlib.Path(tempfile.mkdtemp())
    (t / "bin").mkdir()
    (t / "bin" / "node").write_text('#!/bin/sh\necho "$3" >> "$SEEN"\ncase "$3" in jackson) [ "$(grep -c jackson "$SEEN")" -ge 2 ];; copper) exit 1;; esac\n')
    (t / "bin" / "node").chmod(0o755)
    for time_left, tries, named in (("1500", {"alta": 1, "jackson": 2, "copper": 2}, ["copper"]), ("0", {"alta": 1, "jackson": 1, "copper": 1}, ["copper", "jackson"])):
        (t / "seen").write_text("")
        with socket.socket() as s:                              # a port nobody uses
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        said = subprocess.run(["sh", str(ROOT / "v2" / "make" / "plans.sh"), str(t), str(t / "made")], capture_output=True, text=True, check=True,
                              env={**os.environ, "PATH": f"{t / 'bin'}:{os.environ['PATH']}", "SEEN": str(t / "seen"), "PORT": str(port), "ONLY": "alta jackson copper", "AGAIN": time_left}).stdout
        seen = (t / "seen").read_text().split()
        assert {m: seen.count(m) for m in tries} == tries, seen
        assert sorted(x.split()[-1] for x in said.splitlines() if x.startswith("::error::")) == named, said


def test_ski_day_plans():
    from PIL import Image
    t = pathlib.Path(tempfile.mkdtemp())
    for k, n in (("alta", 1), ("copper", 1)):
        (t / k).mkdir()
        (t / k / "skiday.json").write_text(json.dumps({k: {"days": {}, "n": n}}))
        Image.new("RGB", (8, 4)).save(t / k / f"day-{k}.png")
    (t / "jackson").mkdir()                                     # a mountain that failed left nothing
    take_plans.take([t / "alta", t / "copper", t / "jackson"], t / "kept")
    (t / "copper" / "skiday.json").write_text(json.dumps({"copper": {"days": {}, "n": 2}}))
    take_plans.take([t / "copper", t / "jackson"], t / "kept")
    got = json.loads((t / "kept" / "skiday.json").read_text())
    assert list(got) == ["alta", "copper"] and got["alta"]["n"] == 1 and got["copper"]["n"] == 2
    for a in (([t / "jackson"], t / "kept"), ([t / "alta"],)):   # nothing new, or not all eight for v2 itself
        try:
            take_plans.take(*a)
            raise AssertionError(a)
        except SystemExit:
            pass
    d = site()
    assert run(d, new=t / "kept")[0] == []
    assert json.loads((d / "skiday.json").read_text()) == got and (d / "assets" / "day-alta.webp").read_bytes() == (t / "kept" / "day-alta.webp").read_bytes()
    d2 = site()                                                 # the branch can't be read: what the last build had goes on
    shutil.copytree(d / "data" / "plans", d2 / "data" / "plans")
    bad, _ = run(d2, new=t / "nowhere")
    assert bad == ["the ski day plans"] and json.loads((d2 / "skiday.json").read_text()) == got


def test_no_old_avalanche_rating_in_the_words():
    if not shutil.which("node"):
        return
    rated = ["- Avalanche (UAC, Salt Lake at Alta/Snowbird): moderate (2 of 5), valid Sun 12/27 6:00 am to Mon 12/28 6:00 am MT. Backcountry zone rating, not the ski area's.",
             "- Avalanche (BTAC, Tetons at Jackson Hole): unavailable (no rating posted). Look: https://bridgertetonavalanchecenter.org/forecasts/#/tetons",
             "- **Avalanche (CAIC, Vail and Summit):** considerable, wind slab,\n  from the center's own page.", "- Avalanche: today's rating comes with the morning update.",
             "- Avalanche (CAIC, zone at Copper): unavailable (Remote end closed connection without response)."]
    keep = ["- Avalanche control closes SR-210 from 5 to 8 am.", "- Avalanche: SR-210 closed for control work until 8 am.", "- I-80 is open."]
    bare = "\n**SR-210:** closed until 8 am.\n\nTeton Pass is open."          # a road line in another shape is never taken with the rating above it
    for f in ("app/app.js", "v2/charts.js"):                    # both apps show the live rating there instead
        js = (ROOT / f).read_text(encoding="utf-8")
        code = js[js.index("const roadWords"):js.index("/* What our update says about one state")] + "console.log(JSON.stringify(JSON.parse(process.argv[1]).map(roadWords)))"
        ask = ["\n".join([*rated, *keep]), "\n".join([keep[0], *rated]), rated[0][2:] + "\nRoads: Teton Pass is open.", "- Roads: Teton Pass is open.", None, rated[0] + bare]
        got = json.loads(subprocess.run(["node", "-e", code, json.dumps(ask)], capture_output=True, text=True, check=True).stdout)
        assert got == ["\n".join(keep), keep[0], "Roads: Teton Pass is open.", "- Teton Pass is open.", "", bare[1:]], (f, got)


def test_a_days_reasons_use_the_pages_own_snow_word():
    if not shutil.which("node"):
        return
    js = (ROOT / "v2" / "charts.js").read_text(encoding="utf-8")
    code = """const plus = (d, n) => (n < 0 ? "before" : d), PLUME = {PLACE: {CLN: 1}}, quality = (c, d) => ({word: snowIs({d8: 8, d11: 11, d13: 13, d15: 15, d20: 20, before: 9}[d] || 0)});
      const day = (d, x, from = "ours", c = "CLN", first = "12\\" new", inches = 12, more = {}) => whyDay(c, d, {why: [first, x, "windy"], new: {in: inches, from, ...more}}).slice(1, -1).join();
      const H = "heavy snow", D = "dry snow";
      console.log(JSON.stringify([["d8", "d11", "d13", "d15"].map((d) => day(d, H)), ["d8", "d13", "d15", "d20"].map((d) => day(d, D)), [day("none", H), day("none", D)], [day("d13", H, "report"), day("d11", H, "report"), day("d13", H, "report", "CLN", "", 12, {measured: true}), day("d15", H, "ours", "STORM"), day("d15", D, "ours", "STORM")],
        [day("d13", H, "ours", "CLN", '2" new on 11" the day before', 2), day("d13", H, "ours", "CLN", '4" new on 12" the day before', 4)], [day("d13", H, "ours", "CLN", "", 12, {thaw: true})], [FELT]]));"""
    got = subprocess.run(["node", "-e", js[js.index("const SNOW_IS"):js.index("/* A powder day")] + js[js.index("const FELT"):js.index("\n};", js.index("const whyDay")) + 3] + code], capture_output=True, text=True, check=True).stdout
    assert json.loads(got) == [["heavy snow", "dense snow", "milder storm", "milder storm"], ["heavy snow", "medium-density snow", "light, dry snow", "blower snow"], ["heavy snow", ""], ["milder storm", "dense snow", "heavy snow", "heavy snow", "dry snow"], ["heavy snow", "milder storm"], ["heavy snow"], [app_days.FELT]], got


def test_a_skip_still_being_weighed_shows_its_second_opinion():
    if not shutil.which("node"):
        return
    p, st = ((ROOT / "v2" / f).read_text(encoding="utf-8") for f in ("pages.js", "story.js"))
    row = {"when": "Thu 12/31 – Sun 1/3", "where": "Alta, or Jackson", "call": "SKIP", "text": "I'd save the trip. Parking."}
    rows = [row | {"take": ["**Second opinion: good, not a trip.** One.", "Two."], "decide": "Decide Tuesday."}, row, row | {"call": "WATCH", "take": ["Our case."]}]
    code = """const D = { brief: { rows: JSON.parse(process.argv[1]) }, sites: {} }, MTN = { CLN: {}, JHRV: {} }, STORMS = [], asOf = () => "2026-12-28", firstMorning = () => "2026-12-29", day = (d) => new Date(d) / 864e5, plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
      const esc = String, inline = String, cap = String, tidy = String, signOf = (x) => x.call, decideWord = (x) => x.decide || "";
      """ + p[p.index("const WHEREIS ="):p.index("/* Home: the story that moves the map.")] + st[st.index("const voices ="):st.index("const theirs =")] + (ROOT / "v2" / "chase.js").read_text(encoding="utf-8").replace('"use strict";', "") + """
      const L = ahead().map((x) => ({ ...x, sites: [] })), trips = L;
      """ + p[p.index("  const to = (x) =>"):p.index(",\n    dec = rows.length")] + """;
      console.log(JSON.stringify([L.map((x) => x.open), L.map(CHASE.trip), L.map(to)]));"""
    opened, page, link = json.loads(subprocess.run(["node", "-e", code, json.dumps(rows)], capture_output=True, text=True, check=True).stdout)
    assert opened == [True, False, True], opened                                                    # a SKIP with nothing left to weigh stays one line
    assert all(x in page[0] for x in ("I'd save the trip. Parking.", "<h2>good, not a trip</h2>", "<p>One.</p>", "<p>Two.</p>", "Decide Tuesday.")), page[0]
    assert [re.search(r'id="(\w*)"', x)[1] for x in page] == ["choice", "choice1", "choice2"]           # each trip's line on Home leads to its own section
    assert [x.split('"')[0] for x in (link[0], link[2])] == ["choice", "choice2"], link
    assert "Our case." in page[2] and "Parking" not in page[2], page[2]                              # its own paragraphs are our case already


def test_the_chase_board_adds_up():
    """The storm chasing page's two totals are the boxes as shown, its cycle runs back over storms with no dry morning between, and a scale's marks are round (v2/chase.js)."""
    if not shutil.which("node"):
        return
    code = """const plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
      const D = { sites: { A: { calls: JSON.parse(process.argv[1]).map(([first, last, before]) => ({ first, last, before: before && { first: before } })) } } };
      """ + (ROOT / "v2" / "chase.js").read_text(encoding="utf-8").replace('"use strict";', "") + """
      const F = (first, last, from = first) => ({ x: { first, last }, from, to: plus(last, 1), at: ["A"] });
      console.log(JSON.stringify([CHASE.total([{ v: 6.4 }, { v: 4.4 }, { v: 2.6 }, { v: null }]), [38, 28, 11, 4].map((v) => [CHASE.scaleTo(v).max, CHASE.scaleTo(v).step]),
        CHASE.cycle("A", F("2027-01-02", "2027-01-04")), CHASE.span(F("2027-01-02", "2027-01-04")), CHASE.span(F("2027-01-04", "2027-01-04")), CHASE.cycle("A", F("2027-01-11", "2027-01-12")), CHASE.cycle("A", F("2027-01-20", "2027-01-21")), CHASE.cycle("A", F("2026-12-31", "2027-01-01"))]));"""
    calls = [["2026-12-31", "2027-01-01", "2026-12-30"], ["2027-01-02", "2027-01-03", None], ["2027-01-04", "2027-01-05", None], ["2027-01-08", "2027-01-09", None], ["2027-01-12", "2027-01-18", None]]
    added, scales, run, board, late, dry, none, ahead = json.loads(subprocess.run(["node", "-e", code, json.dumps(calls)], capture_output=True, text=True, check=True).stdout)
    assert added == 13 and scales == [[40, 10], [30, 10], [15, 5], [4, 1]], (added, scales)
    assert ahead == ["2026-12-30", "2027-01-05"], ahead                                                         # and forward over the storms that follow with no dry morning
    assert run == ["2026-12-30", "2027-01-05"] and board == ["2026-12-30", "2027-01-05"], (run, board)        # from the first report of a storm already falling
    assert late == ["2027-01-01", "2027-01-05"], late                                                          # three mornings before the trip at most
    assert dry == ["2027-01-11", "2027-01-18"] and none == ["2027-01-20", "2027-01-22"], (dry, none)            # the storm of Jan 8 and 9 is another one


def test_the_chase_page_never_makes_up_a_morning():
    """Storm chasing on made-up mornings (v2/chase.js): a morning without a number is a dash and is said so in the totals, home is held against the trip only on days both have, and
    the past storms are held against the best four mornings on the board, not the ski days alone."""
    if not shutil.which("node"):
        return
    code = """const plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10), day = (d) => new Date(`${d}T12:00`), g = (v) => `${v}`, esc = String, md = String, wd = String, num = String,
        cap = String, inline = String, tidy = String, days2 = (a, b) => `${a} to ${b}`, daysFrom = (a, b) => { const o = []; for (let d = a; d <= b; d = plus(d, 1)) o.push(d); return o; },
        howMany = (n) => ["none", "one", "two", "three", "four"][n] || n, firstMorning = () => "2027-01-01", look = (m) => (m.src === "ours" ? "ours" : "theirs"), stepOfSnow = () => "s1",
        quality = () => ({ slr: 11, word: "dense" }), ahead = () => [], shared = () => 0, NAME = String, MTN = { CLN: { region: "utah" }, B: { region: "colorado", slug: "b" } }, SITES = ["CLN", "B"], WIND_AT = {},
        [mornings, ALTA] = JSON.parse(process.argv[1]), line = (c) => mornings[c].map((v, i) => ({ d: plus("2027-01-01", i), v, src: v == null ? null : "ours" })),
        D = { sites: { CLN: { name: "Alta", fell: { days: [] }, calls: [{ first: "2027-01-01", last: "2027-01-05" }] }, B: { name: "Bee", fell: { days: [] }, calls: [] } } };
      """ + (ROOT / "v2" / "chase.js").read_text(encoding="utf-8").replace('"use strict";', "") + """
      const F = { x: { first: "2027-01-03", last: "2027-01-04" }, from: "2027-01-03", to: "2027-01-05", at: ["CLN"], away: ["CLN"] }, all = ["2027-01-01", "2027-01-05"];
      console.log(JSON.stringify([CHASE.grid(F, "CLN", [], all), CHASE.home(F, all), CHASE.winters(F, all), CHASE.grid(F, "CLN", [], ["2027-01-02", "2027-01-05"])]));"""
    past = {"2024-25": [{"from": "2025-01-10", "in": 30, "ratio": 13}, {"from": "2025-02-10", "in": 36, "ratio": 9}, {"total": 400}], "2025-26": [{"from": "2025-12-20", "in": 35, "ratio": 13}, {"total": 300}]}
    draw = lambda alta, home: json.loads(subprocess.run(["node", "-e", code, json.dumps([{"CLN": alta, "B": home}, past])], capture_output=True, text=True, check=True).stdout)  # noqa: E731
    tots = lambda html: re.findall(r'<span class="tot[^"]*"><b>(.*?)</b>(?:<small>(.*?)</small>)?', html)  # noqa: E731
    board, home, past_storms, short = draw([10, 10, 10, 5, 1], [0, 1, 3, 4, 0])
    assert tots(board) == [('15"', ""), ('36"', "")] and "Whole cycle" in board, tots(board)
    assert "Whole cycle" not in short and "All 4 mornings" in short, short                                   # a run longer than the board isn't called whole
    assert 'Alta gets 8" more than Bee on your ski days' in home, home
    assert 'add up to 35"' in past_storms and "once a winter" in past_storms, past_storms                    # 10 + 10 + 10 + 5: one of 35" or more in each winter; the ski days alone are 15"
    board, home, past_storms, _ = draw([10, 10, None, 5, 1], [0, 1, 3, 4, None])
    assert tots(board) == [('5"', "1 of 2 days"), ('26"', "4 of 5 days")] and past_storms == "", (tots(board), past_storms)
    assert 'Alta gets 1" more than Bee on the one ski day with a number for both' in home, home
    _, home, _, _ = draw([0, 0, 0, 0, 0], [None, None, 2, None, None])
    assert "Little or nothing falls in Colorado on the ski days with a number" in home, home
    board, home, _, _ = draw([10, 10, None, None, None], [None] * 5)
    assert tots(board)[0] == ("–", "") and home == "", (tots(board), home)                                   # no number is not 0", and not "little or nothing"


def test_the_go_page_says_when_traffic_builds_only_where_it_was_tested():
    if not shutil.which("node"):
        return
    a = (ROOT / "v2" / "charts.js").read_text(encoding="utf-8")
    code = a[a.index("const GO_CROWD = "):a.index("function goDrive(e)")] + """
      console.log(JSON.stringify(Array.from({ length: 7 }, (_, i) => goCrowd({ day: `2027-01-${String(4 + i).padStart(2, 0)}` }))));"""      # Jan 4 2027 is a Monday
    for zone in ("America/Denver", "Pacific/Auckland"):          # the morning's own weekday, wherever the phone thinks it is
        week = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True, env={**os.environ, "TZ": zone}).stdout)
        assert week[:4] == [""] * 4, week[:4]                    # Monday to Thursday: not asked for, and holiday Mondays aren't as easy as the rest
        for html, name, by in zip(week[4:], ("Friday", "Saturday", "Sunday"), ("6:30", "5:15", "5:45")):
            assert name in html and f"out of Denver by {by}" in html[:html.index("</b>")] and 'href="https://denverdavis.com/i70"' in html, html
            assert not re.search(r"\bhome\b", html), html        # coming home failed its test
    assert a.count("${goCrowd(e)}") == 1


def test_a_mountain_page_says_why():
    if not shutil.which("node"):
        return
    a = (ROOT / "v2" / "charts.js").read_text(encoding="utf-8")
    code = """const markdown = String, written = () => "written Mon", cap = String, dangerNow = () => "", roadWords = (x) => x;
      """ + a[a.index("function ourWords("):a.index("const links = ")] + """
      console.log(ourWords({ why: "**I'm at 13 inches.**", sources: "NBM 18z" }, []) + "|" + ourWords({ skiing: "Soft." }, []));"""
    both, neither = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout.split("|")
    assert "Why these numbers" in both and "I'm at 13" in both and "NBM 18z" in both, both
    assert "<details" not in neither, neither


def test_a_storm_is_named_for_the_days_its_snow_falls():
    if not shutil.which("node"):
        return
    a, b = ((ROOT / "v2" / f).read_text(encoding="utf-8") for f in ("charts.js", "pages.js"))
    cut = lambda js, x, y: js[js.index(x):js.index(y, js.index(x))]  # noqa: E731
    code = """const D = { today: "2026-12-28", sites: { A: { fell: { days: [{ d: "2026-12-26", in: 3 }, { d: "2026-12-27", in: 1 }, { d: "2026-12-28", in: 2 }] } } } };
      const day = (s) => new Date(`${s}T12:00`), wd = (s) => day(s).toLocaleDateString("en-US", { weekday: "short" });
      """ + re.search(r"const mtDay = .*?(?=,\n)", a)[0] + ";\n" + cut(a, "const plus = ", "\n};") + "\n};\n" + cut(b, "const stillToCome = ", "\n") + "\n" + cut(b, "function fallsOn(", "function findStorms(") + cut(b, "const whenFalls = ", "\n};") + """\n};
      console.log(JSON.stringify(JSON.parse(process.argv[1]).map(([from, to, split]) => {
        const s = { from, to, starts: plus(from, -1), calls: [{ site: "A", call: { first: from, last: to, ml: 10, split: split.map(([at, n]) => ({ at, in: n })) } }] };
        s.falls = fallsOn(s);
        return [...s.falls, whenFalls(s)]; })));"""
    ask = [["2026-12-31", "2027-01-01", [["2026-12-30T12:00Z", 3], ["2026-12-31T00:00Z", 4], ["2026-12-31T12:00Z", 2], ["2027-01-01T00:00Z", 1]]],      # Alta's, as it stood that day
           ["2027-01-02", "2027-01-03", [["2027-01-01T12:00Z", 0], ["2027-01-02T00:00Z", 1], ["2027-01-02T12:00Z", 8], ["2027-01-03T00:00Z", 5]]],
           ["2027-01-08", "2027-01-08", []],
           ["2026-12-26", "2026-12-28", [["2026-12-25T12:00Z", 1], ["2026-12-26T12:00Z", 1], ["2026-12-27T12:00Z", 20]]], ["2026-12-26", "2026-12-28", []],
           ["2026-12-28", "2026-12-30", [["2026-12-27T12:00Z", 9], ["2026-12-28T12:00Z", 1], ["2026-12-29T12:00Z", 9]]]]                                                # under way, and over
    got = json.loads(subprocess.run(["node", "-e", code, json.dumps(ask)], capture_output=True, text=True, check=True).stdout)
    assert got == [["2026-12-30", "2026-12-31", "Falls Wed to Thu night."], ["2027-01-02", "2027-01-02", "Falls Fri to Sat night, most of it Sat."],
                   ["2027-01-07", "2027-01-07", "Falls Thu and Thu night."]] + [["2026-12-25", "2026-12-27", "Falls Fri to Sun night."]] * 2 + [["2026-12-27", "2026-12-29", "Falls Sun to Tue night."]], got


def test_each_part_of_the_story_plays_its_own_days():
    if not shutil.which("node"):
        return
    a, story = ((ROOT / "v2" / f).read_text(encoding="utf-8") for f in ("charts.js", "story.js"))
    cut = lambda js, x, y: js[js.index(x):js.index(y, js.index(x))]  # noqa: E731
    code = """globalThis.window = {};
      const D = { today: "2026-12-28", made: "2026-12-28T22:03Z", sites: {}, overview: JSON.parse(process.argv[1]) }, markdown = String, OLD = null, SITES = [];
      const day = (s) => new Date(`${s}T12:00`), wd = (s) => day(s).toLocaleDateString("en-US", { weekday: "short" });
      const mtHour = (t) => +new Date(t).toLocaleString("en-US", { timeZone: "America/Denver", hour: "numeric", hourCycle: "h23" });
      """ + re.search(r"const mtDay = .*?(?=,\n)", a)[0] + ";\n" + cut(a, "const plus = ", "\n};") + "\n};\n" + cut(a, "const sentence = ", "\n};") + "\n};\n" + story.replace('"use strict";', "") + """
      CLOCK.min = Date.parse(D.made); CLOCK.max = at5("2027-01-04");
      const at = (t) => new Date(t).toISOString().slice(0, 13);
      console.log(JSON.stringify(chapters().map((c) => (c.mute ? null : [c.name, at(c.from), at(c.to)]))));"""
    run = lambda o: json.loads(subprocess.run(["node", "-e", code, json.dumps(o)], capture_output=True, text=True, check=True).stdout)  # noqa: E731
    # the update's own days: both counted, 5 am to 5 am; a part on the pattern leads into the next one; no days, no play button
    part = lambda a, b, hangs=False: {"from": a, "to": b, "hangs": hangs, "text": "x"}  # noqa: E731
    assert run({"story": [part("2026-12-29", "2026-12-29"), part(None, None, True), part("2026-12-30", "2026-12-31"), part("2027-01-02", "2027-01-09"), part(None, None)]}) == [
        ["Tuesday", "2026-12-29T12", "2026-12-30T12"], ["What it hangs on", "2026-12-29T00", "2026-12-31T12"], ["Wed to Thu", "2026-12-30T12", "2027-01-01T12"], ["Sat to Sun", "2027-01-02T12", "2027-01-04T12"], None]
    # an update without them: read out of the words, where a possessive ("Monday's 5 inches") names no day to play
    assert run({"overall": "Quiet Tuesday, and Monday's 5 inches are still soft.\n\nA ridge slides east.\n\nSnow from Wednesday to New Year's morning.\n\nMore on Saturday, January 2.\n\nThat's all."}) == [
        ["Tuesday", "2026-12-29T12", "2026-12-30T12"], ["The setup", "2026-12-29T00", "2026-12-31T12"], ["Wed to Fri", "2026-12-30T12", "2027-01-02T12"], ["Saturday", "2027-01-02T12", "2027-01-03T12"], None]
    # what a storm comes down to is a part of its own, with what each model does, and stops where our own number starts
    assert run({"overall": "The cold one is Saturday, and it comes down to whether the trough holds together. The European does. The American opens it. I have 13 inches."}) == [
        ["What it hangs on", "2027-01-01T00", "2027-01-03T12"], ["Saturday", "2027-01-02T12", "2027-01-03T12"]]
    # out of order, a weekday beside its own date, yesterday's name, and the turn of the year
    assert run({"overall": "The big one is Saturday.\n\nBefore that, a little Wednesday.\n\nSunday dropped 3 inches.\n\nThen by Monday morning, January 4, it clears."}) == [
        ["Saturday", "2027-01-02T12", "2027-01-03T12"], ["Wednesday", "2026-12-30T12", "2026-12-31T12"], None, None]    # Jan 4 is past the end of our own numbers here
    assert run({"overall": "Snow Saturday night into Sunday."}) == [["Sat to Sun", "2027-01-02T12", "2027-01-04T12"]]                            # yesterday's name, but beside the day before it


def test_the_maps_and_charts_of_a_card_come_from_the_forecast():
    """Where the two models part over a low, on made-up runs: the half day, the way they part, and nothing when they agree (v2/story.js, "which map and which charts a card gets")."""
    if not shutil.which("node"):
        return
    s = (ROOT / "v2" / "story.js").read_text(encoding="utf-8")
    code = """const HOUR = 36e5, D = {}, STORMS = [], firstMorning = () => "2026-12-29", stormIn = () => null;
      """ + s[s.index("const MAPS = "):s.index("/* each model's own average for a storm")] + s[s.index("const COMPASS = "):s.index("function lowsFig")] + """
      const t0 = Date.parse("2026-12-28T12:00Z"), n = (k, x) => Array(k).fill(x);
      const at = (eu, am) => { D.lows = { run: "2026-12-28T12:00Z", hours: [96, 108, 120], models: { European: { n: 10, at: eu }, American: { n: 10, at: am } } };
        const i = lowAt(t0, t0 + 200 * HOUR); return i < 0 ? null : [i, lowApart(i)[1][0][0], Math.round(100 * lowApart(i)[0])]; };
      const N = [-111, 44, 50], S = [-111, 34, 50], W = [-120, 40, 50], E = [-104, 40, 50], none = n(10, null);
      console.log(JSON.stringify([
        at([none, n(10, N), n(10, N)], [none, n(10, S), n(10, S)]), at([none, none, n(10, W)], [none, none, n(10, E)]), at([none, n(10, N), n(10, N)], [none, n(10, N), n(10, N)]),
        at([none, [...n(1, N), ...n(9, null)], none], [none, [...n(1, S), ...n(9, null)], none]), at([none, none, n(10, N)], [none, none, [...n(5, N), ...n(5, null)]]),
        lowAt(t0, t0 + 10 * HOUR), lowThen([null, [-110, 40, 60], [-104, 38, 60]], t0 + 114 * HOUR), lowThen([null, [-110, 40, 60], null], t0 + 111 * HOUR), lowThen([null, [-110, 40, 60], null], t0 + 112 * HOUR),
        lowThen([null, [-126, 40, 60], [-104, 38, 60]], t0 + 114 * HOUR), whereLow([-111.5, 40.5]), whereLow([-112.5, 36]), whereLow([-104, 40.5]), whereLow(null),
        mapFor({ p: "A ridge builds." }), mapFor({ p: "Snow." }), mapFor({ p: "x", still: true }), mapFor({ p: "A ridge.", show: ["runs", "jet"] })]));"""
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert got == [[1, "North of Utah", 100], [2, "West of Utah", 100], None, None, [2, "North of Utah", 50], -1, [-107, 39, 60], [-110, 40, 60], None, None, "over Alta", "325 miles south of Alta", "400 miles east of Alta", "no closed low here",
                   "pattern", "snow", "pattern", "jet"], got


def test_an_update_can_ask_for_every_map_and_chart_the_page_has():
    s = (ROOT / "v2" / "story.js").read_text(encoding="utf-8")
    sys.path.insert(0, str(ROOT / "pipeline"))
    import app_data
    maps = re.findall(r"(\w+): \"", re.search(r"const MAPS = \{(.*?)\};", s)[1])
    charts = re.findall(r"^  (\w+): \(k", re.search(r"const CHARTS = \{(.*?)\n\};", s, re.S)[1], re.M)
    assert maps + charts and set(maps + charts) == set(app_data.SHOW), (maps, charts)


def test_what_would_change_a_call():
    """The call first on a phone: the sentence that says what would change it, wherever the update put it, never twice and never made up; and the biggest mornings."""
    if not shutil.which("node"):
        return
    st, pg, ch = ((ROOT / "v2" / f).read_text(encoding="utf-8") for f in ("story.js", "pages.js", "charts.js"))
    code = "const " + re.search(r"^const (sentence = [\s\S]*?^};)", ch, re.M)[1] + re.search(r"^const tidy = .*$", pg, re.M)[0] + "const g = String;" + re.search(r"^const sentences = [\s\S]*?^};", st, re.M)[0] + st[st.index("const TURNS"):st.index("/* The call that covers one")] \
        + pg[pg.index("function biggest("):pg.index("/* One number for one model at one place")] + """
      const t = (text, take = [], said) => turns({ text, take }, said), m = (...v) => biggest(v.map((v, i) => ({ d: "d" + i, v }))), say = (...v) => saidBig(m(...v), String);
      console.log(JSON.stringify([
        t("I'd skip it. It would have to come back to about 16\\" at Alta. Cancel the parking."), t("No call yet; I decide Thursday."),
        t("x.", ["**Second opinion: good, not a trip.** It skis well.", "Leaving Friday is better.", "A second cold morning would turn me. Tuesday shows it."]),
        t("x.", ["**Second opinion: go.** It skis well.", "Friday is wind.", "The track is the one thing left. Tuesday shows it."]),
        t("x.", ["I'd go.", "Wind Friday.", "What would change my mind is a warm Friday."]), t("I'd go if it slows down.", [], "I'd go if it slows down."),
        t("I'd go only if Jan. 2 holds up. Then dry."), t("You would have to drive home through it."), t('~6" would have to be 10".'),
        m(5, 7, 2, 11), m(0, 5, 6), m(7, 7, 3), m(4, 4, 4), m(2, 1), m(0, 0), m(), say(0, 5, 6), say(7, 7), say(1, 9)]));"""
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]
    change, no, turn, third, mine, twice, date, you, size, *big = json.loads(r.stdout)
    assert (change, no) == ('It would have to come back to about 16" at Alta.', "") and turn == "A second cold morning would turn me."
    assert third == "The track is the one thing left." and mine == "What would change my mind is a warm Friday." and twice == you == "" and date == "I'd go only if Jan. 2 holds up." and size == 'About 6" would have to be 10".'
    assert [[x["v"] for x in b] for b in big[:7]] == [[11], [5, 6], [7, 7], [], [2], [], []] and big[7:] == ['d1, 5", and d2, 6"', 'd0 and d1, 7" each', 'd1, 9"'], big


def test_homes_large_numbers_are_whole_storms():
    """Under Home's headline each number is one storm of ours, never parts of two added up over a trip's days, and a storm before the trip stays (Dec 30 2026: 17 + 5 of the next one read
    as 22, beside a 22 for New Year's that had dropped out)."""
    if not shutil.which("node"):
        return
    st, pg = ((ROOT / "v2" / f).read_text(encoding="utf-8") for f in ("story.js", "pages.js"))
    cut = lambda s, a, b: s[s.index(a):s.index(b)]  # noqa: E731
    code = """const HOUR = 36e5, g = String, esc = String, md = (d) => d.slice(5), wd = (d) => d.slice(8), days2 = (a, b) => (a === b ? md(a) : `${md(a)}-${md(b)}`), NAME = String,
        plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10), mtDay = (t) => new Date(typeof t === "number" ? t : Date.parse(t.replace("Z", ":00Z"))).toISOString().slice(0, 10),
        MTN = { CLN: { slug: "alta", region: "utah" }, JHRV: { slug: "jackson", region: "wyoming" }, STORM: { slug: "steamboat", region: "colorado" }, CO070: { slug: "copper", region: "colorado" } }, SITES = Object.keys(MTN);
      const [START, TODAY, TRIP, CALLS, FELL, NBM] = JSON.parse(process.argv[1]), firstMorning = () => START, lastOurs = () => Date.parse("2027-01-06"), ahead = () => TRIP, over = () => NBM,
        D = { today: TODAY, sites: Object.fromEntries(SITES.map((c) => [c, { calls: CALLS[c] || [], fell: { days: c === "CLN" ? FELL : [] } }])) },
        line = (c) => [{ d: START, src: c === "CLN" && FELL.some((x) => x.d === START) ? "fell" : "nbm" }];
      """ + cut(pg, "function fallsOn(", "function findStorms(") + re.search(r"^const stillToCome = .*$", pg, re.M)[0] + "const " + re.search(r"over1 = .*(?=,$)", pg, re.M)[0] + ";" + cut(st, "const daysFrom = ", "/* The large numbers") + cut(st, "function picks()", "const pickRow") + """
      console.log(JSON.stringify(picks().map((p) => [p.c, ...p.L.map((k) => [k.v, k.falls, k.when, k.trip].join("|"))])));"""
    draw = lambda *a: json.loads(subprocess.run(["node", "-e", code, json.dumps(a)], capture_output=True, text=True, check=True).stdout)  # noqa: E731
    call = lambda a, b, ml, **k: {"first": f"2027-01-{a:02}", "last": f"2027-01-{b:02}", "ml": ml, **k}  # noqa: E731
    trip = [{"open": True, "call": "GO", "first": "2027-01-04", "last": "2027-01-06", "sites": ["CLN"]}]
    calls = {"CLN": [call(4, 5, 17), call(2, 3, 22), call(6, 7, 8)], "STORM": [call(4, 6, 10)], "CO070": [call(4, 6, 5)], "JHRV": [call(2, 3, 2), call(4, 5, 1)]}
    now = ("2027-01-02", "2027-01-01")
    alta = ["CLN", "22|Falls 01-02|01-02-01-03 reports|before the trip", "17|Falls 03-04|01-04-01-05 reports|", "8|Falls 05-06|01-06-01-07 reports|"]
    boat = ["STORM", "10|Falls 03-05|01-04-01-06 reports|"]
    assert [[re.sub(r"(\d\d)–(\d\d)", r"\1-\2", x) for x in p] for p in draw(*now, trip, calls, [], 5)] == [alta, boat]
    none = draw(*now, [], calls, [], 5)                                     # no trip: Alta, Jackson (under 3" both times, so only the larger), Colorado
    assert [p[0] for p in none] == ["CLN", "JHRV", "STORM"] and len(none[0]) == 4 and none[1][1:] == ["2|Falls 01–02|01-02-01-03 reports|"], none
    assert [p[0] for p in draw(*now, [{**trip[0], "sites": ["CO070"]}], calls, [], 5)] == ["CLN", "JHRV", "CO070"]     # its own mountain, though Steamboat has more
    late = {"CLN": [call(7, 7, 8), call(8, 9, 6)]}                                                        # the report after the trip is snow of its last day
    assert [x.split("|")[3] for x in draw(*now, trip, late, [], 5)[0][1:]] == ["", "after the trip"]
    left = {"CLN": [call(2, 3, 22, left={"gap": False, "in": 16}), call(4, 5, 17)]}                       # this morning's report is in: what is left, on the mornings left
    assert draw("2027-01-02", "2027-01-02", trip, left, [{"d": "2027-01-02", "in": 6}], 5)[0][1:] == ["16|Still to fall, 02|01-03 report|before the trip", "17|Falls 03–04|01-04-01-05 reports|"]
    left["CLN"][0]["left"] = {"gap": True, "in": None}
    assert draw("2027-01-03", "2027-01-02", trip, left, [], 5)[0][1] == "|Can't say|a morning's report is missing|before the trip"
    assert [p[1].split("|")[:2] for p in draw(*now, [], {}, [], 0)] == [["0", "Dry"]] * 3 and draw(*now, [], {}, [], 5)[0][1].startswith("|No number yet|")


def test_has_our_number_held():
    """The chart of our own number on Storm chasing, on made-up updates: a dot each at its own hour, the newest number always written, and no two on top of each other when there are many."""
    if not shutil.which("node"):
        return
    fn = (ROOT / "v2" / "chase.js").read_text(encoding="utf-8").replace('"use strict";', "")
    few = [{"day": "2027-01-01", "pm": False, "ml": 10}, {"day": "2027-01-01", "pm": True, "ml": 6}, {"day": "2027-01-02", "pm": False, "at": "1:30 pm", "ml": 8.5}, {"day": "2027-01-02", "pm": False, "at": "6:30 pm", "ml": 8.5}]
    many = [{"day": f"2027-01-{d:02}", "pm": False, "at": at, "ml": 6 + (d * 5 + i * 3) % 9} for d in range(1, 15) for i, at in enumerate(("4:05 am", "9:35 am", "1:15 pm", "4:05 pm"))]
    code = """const HOUR = 36e5, md = (d) => d.slice(5), num = (d) => +d.slice(8), g = (v) => `${v}`, plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10);
    """ + fn + """
    const h = CHASE.moves({ trend: JSON.parse(process.argv[1]) }, 340, 190);
    console.log(JSON.stringify([[...h.matchAll(/<circle cx="([\\d.]+)"/g)].map((m) => +m[1]), [...h.matchAll(/<text class="(?:now)?" x="([\\d.]+)" y="([\\d.]+)">([\\d.]+)"/g)].map((m) => m.slice(1).map(Number)), (h.match(/<text class="d"[^>]*>[^<"]*</g) || []).length]));"""
    draw = lambda t: json.loads(subprocess.run(["node", "-e", code, json.dumps(t)], capture_output=True, text=True, check=True).stdout)  # noqa: E731
    dots, said, dates = draw(few)
    assert len(dots) == 4 and dates == 2 and [x[2] for x in said] == [8.5, 8.5, 6, 10], (dots, said, dates)      # the last number, then each one where it moved, newest first
    assert [round((x - 34) / 142 * 24, 1) for x in dots] == [5, 16, 37.5, 42.5], dots
    dots, said, dates = draw(many)
    assert len(dots) == 56 and dates <= 11 and said[0][2] == many[-1]["ml"]
    assert all(abs(a[0] - b[0]) > 27 or abs(a[1] - b[1]) > 15 for i, a in enumerate(said) for b in said[:i]), said


def test_every_day_shows_its_reasons_on_a_phone():
    if not shutil.which("node"):
        return
    a = (ROOT / "v2" / "charts.js").read_text(encoding="utf-8")
    said = ["sunny", "partly sunny", "mostly cloudy", "cloudy", "good light", "patchy light", "flat light likely", "flat light all day", "flat light most of the day", "flat light until about noon",
            "flat light after about noon", "heavy snow", "dense snow", "medium-density snow", "light, dry snow", "blower snow", "milder storm", "dry snow", "rain", "breezy", "windy", "very windy", "cold", "very cold", "bitter cold"]
    code = """const TAG = { good: "Good", ok: "OK" }, esc = String, wd = String, num = String, md = String, minus = String, amount = String, g = String;
      const coming = () => null, whyDay = (c, d, w) => w.why;
      const at = (name, tag, why, n) => ({ name, fell: { days: [] }, days: tag ? [{ d: "x", tag, why, new: { in: n, from: "nbm" } }] : [] });
      const D = { sites: { A: at("Alta", "ok", ['6" new, 2" more by 11 am', "heavy snow", "flat light until about noon"], 6), B: at("Basin", "good", ["partly sunny"], 2), C: at("Copper", "good", ['7" new by 11 am', "sunny"], 0),
        J: at("Jackson", "ok", ['1" new on 12" the day before', "cloudy"], 0.6), S: at("Steamboat") } };
      """ + a[a.index("function dayAt("):a.index("/* A powder day's reasons.")] + """
      console.log(JSON.stringify([miniWeek(Object.keys(D.sites), ["x"]).replace(/ data-tip="[^"]*(?:"(?!>)[^"]*)*"/g, "").replace(/<[^>]*>/g, "|").replace(/[|]+/g, "|"), JSON.parse(process.argv[1]).map(brief)]));"""
    grid, words = json.loads(subprocess.run(["node", "-e", code, json.dumps(said)], capture_output=True, text=True, check=True).stdout)
    assert '|OK|6+2"|heavy snow|flat early|Good|2"|part sun|Good|+7"|sunny|OK|1"|on 12"|cloudy|–|' in grid, grid
    assert all(w and max(map(len, w.split())) <= 7 for w in words), words                          # each fits a box a seventh of a phone wide


def test_snow_by_height_is_the_storm_maps_own():
    if not shutil.which("node"):
        return
    a, m = (ROOT / "v2" / "atlas.js").read_text(encoding="utf-8"), json.loads((ROOT / "pipeline" / "app_bands.json").read_text(encoding="utf-8"))["maps"]
    code = a[a.index("const rise = "):a.index("/* Our number is for the stake.")] + "const [J, S] = JSON.parse(process.argv[1]); console.log(JSON.stringify([[6400, 6510, 8180, 9580, 10400].map(rise(J)), [6900, 8668, 10384].map(rise(S))]));"
    j, s = json.loads(subprocess.run(["node", "-e", code, json.dumps([m["jackson"], m["steamboat"]])], capture_output=True, text=True, check=True).stdout)
    assert [round(x, 3) for x in j] == [0.314, 0.346, 0.835, 1, 1] and [round(x, 3) for x in s] == [0.508, 1, 1.477], (j, s)
    assert "E = rise(B)" in (ROOT / "v2" / "make" / "stage.js").read_text(encoding="utf-8") and "curve: B.curve" in (ROOT / "v2" / "make" / "skiday.js").read_text(encoding="utf-8")


def test_the_pictures_sky_is_the_forecasts():
    """The sky behind a mountain's picture: blue only on a clear day, in the days table's own words, and nothing said where the forecast has no cloud."""
    if not shutil.which("node"):
        return
    import app_days
    js = (ROOT / "v2" / "peak.js").read_text(encoding="utf-8")
    code = js[js.index("const CLEAR = "):js.index("function skyAt(")] + js[js.index("const cloudAt = "):js.index("/* how the wind leans the snow")]
    code = "const HOUR = 36e5, at5 = (d) => Date.parse(d + 'T12:00Z');" + code + """
const steps = [{ t: "2027-01-01T12:00Z", sky: [100, null] }, { t: "2027-01-01T18:00Z", sky: [0, 0] }];
const D = { sites: { A: { days: [{ d: "2027-01-01", sky: 20 }, { d: "2027-01-02", sky: null }], steps }, B: { days: [], steps: [{ t: "2027-01-01T12:00Z", sky: [null, null] }] }, C: {} } };
console.log(JSON.stringify([[0, 37, 38, 62, 63, 87, 88, 100].map((x) => cloudWord(x / 100)),
  [cloudOn("A", "2027-01-01"), cloudOn("A", "2027-01-02"), cloudAt("A", Date.parse("2027-01-01T13:00Z")), cloudOn("B", "2027-01-01"), cloudOn("C", "2027-01-01"), cloudOn("A", "2027-01-05")],
  [0, 0.2, 0.7, 1, null].map(calm).map((x) => [x.clouds, x.w[1]])]));"""
    words, clouds, skies = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
    assert words == ["sunny" if x <= app_days.SUNNY else "partly sunny" if x <= app_days.PARTLY else "mostly cloudy" if x <= app_days.MOSTLY else "cloudy" for x in (0, 37, 38, 62, 63, 87, 88, 100)]
    assert clouds == [0.2, None, 1, None, None, None], clouds
    assert skies[0] == skies[1] == [0, 0] and 0 < skies[2][0] < 1 and skies[3] == [1, 0.6] and skies[4][1] == 0, skies


def test_the_page_signs_its_messages_to_the_live_map():
    peak = (ROOT / "v2" / "peak.js").read_text(encoding="utf-8")
    assert "const say = (m) => {" in peak and "=> frame?.contentWindow?.postMessage(" not in peak  # as an arrow's own value the message has no sender in Safari, and the map never flies in


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
