"""Tests for brief_visual.py: python3 pipeline/test_brief_visual.py"""
import contextlib
import csv
import datetime as dt
import io
import pathlib
import re
import sys
import tempfile
import xml.dom.minidom

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import band_score as bs  # noqa: E402
import brief_visual as bv  # noqa: E402

DAY = dt.date(2026, 12, 21)


def row(site="CLN", issued="2026-12-21", first="2026-12-22", last="2026-12-23", lo="10", ml="16", hi="30",
        source="system", writer="m/scan"):
    return {"site": site, "issued": issued, "start": first, "end": last, "snow_from": first, "snow_to": last,
            "snow_lo": lo, "snow_ml": ml, "snow_hi": hi, "source": source, "writer": writer}


def one(*rows, pm=False):
    c, = bv.calls(rows, "2026-12-21", pm)
    return c


def test_newest_row_and_morning_mode():
    am, pm = row(ml="11", lo="6", hi="17"), row(ml="10", lo="6", hi="16", writer="m/afternoon")
    assert (one(am, pm)["ml"], one(am, pm)["am"]) == (11, (6, 11, 17))
    c = one(am, pm, pm=True)
    assert (c["ml"], c["am"], bv.since_morning(c)) == (10, (6, 11, 17), '11" → 10"')
    assert one(am, pm=True)["ml"] == 11                                 # an untouched call still shows after noon
    assert bv.calls([pm], "2026-12-21") == [] and one(pm, pm=True)["am"] is None
    assert bv.calls([row(source="NBM")], "2026-12-21") == []
    assert bv.calls([row(issued="2026-12-22")], "2026-12-21") == []     # never a later issue's row
    c = one(row(), row(hi="34", writer="m/afternoon"), pm=True)
    assert bv.since_morning(c) == 'range 10–30" → 10–34"'


def test_a_window_the_afternoon_moved_replaces_the_mornings():
    later, earlier, wider = (row(first=a, last=b, ml="7", writer="m/afternoon") for a, b in
                             (("2026-12-23", "2026-12-24"), ("2026-12-21", "2026-12-22"), ("2026-12-21", "2026-12-24")))
    for pm in (later, earlier, wider):
        assert one(row(), pm, pm=True)["ml"] == 7 and one(row(), pm)["ml"] == 16                    # the morning's own picture stays
    both = lambda *r: [(c["site"], c["ml"]) for c in bv.calls([row(), *r], "2026-12-21", True)]
    assert both(row(first="2026-12-24", last="2026-12-25", ml="7", writer="m/afternoon")) == [("CLN", 16), ("CLN", 7)]      # another storm
    assert both(row("STORM", first="2026-12-23", last="2026-12-24", ml="7", writer="m/afternoon")) == [("CLN", 16), ("STORM", 7)]
    assert both(row(first="2026-12-22", last="2026-12-22", ml="5", writer="m/afternoon"),                                   # split in two
                row(first="2026-12-23", last="2026-12-24", ml="9", writer="m/afternoon")) == [("CLN", 5), ("CLN", 9)]


def test_the_morning_updates_rows():
    """Between the overnight one's and the afternoon's: each replaces an earlier one's window that shares a morning, never a later one's."""
    am, mid, pm = row(ml="11", lo="6", hi="17"), row(ml="9", lo="5", hi="15", writer="m/morning"), row(ml="10", lo="6", hi="16", writer="m/afternoon")
    c = one(am, mid, pm=True)
    assert (c["ml"], c["am"], bv.since_morning(c), one(am, mid)["ml"]) == (9, (6, 11, 17), '11" → 9"', 11)
    c = one(am, mid, pm, pm=True)
    assert c["ml"] == 10 and [x[1:] for x in c["trend"]] == [("am", 11), ("mid", 9), ("pm", 10)]
    moved = lambda w, ml: row(first="2026-12-23", last="2026-12-24", ml=ml, writer=w)  # noqa: E731
    assert one(am, moved("m/morning", "7"), pm=True)["ml"] == 7 == one(am, moved("m/mid@10:05", "7"), pm=True)["ml"]
    assert one(am, moved("m/morning", "7"), pm, pm=True)["ml"] == 10                                    # the afternoon went back to the old mornings
    assert one(am, mid, moved("m/afternoon", "8"), pm=True)["ml"] == 8
    timing = [dict(issued="2026-12-21", site="CLN", ski_day="2026-12-22", to_report="", before_chair=b, lift_hours="1", after_close="0", basis="HRRR 12z", writer=w)
              for b, w in (("4", "m/scan"), ("6", "m/morning"))]
    chair = lambda later: [x["inches"][0] for x in bv.days(timing, "2026-12-21", later)]  # noqa: E731
    assert chair(True) == [6] and chair(False) == [4]


def test_trend_same_mornings_only():
    c = one(row(issued="2026-12-19", ml="14"), row(issued="2026-12-20", ml="18"),
            row(issued="2026-12-20", ml="19", writer="m/afternoon"), row())
    assert c["trend"] == [("2026-12-19", "am", 14), ("2026-12-20", "am", 18),
                          ("2026-12-20", "pm", 19), ("2026-12-21", "am", 16)] and bv.change(c, DAY) == (-3, "")
    assert bv.change(one(row(issued="2026-12-18", ml="15"), row()), DAY) == (1, "Fri")
    c = [c for c in bv.calls([row(issued="2026-12-20", last="2026-12-24"), row()], "2026-12-21")]
    assert len(c) == 1 and bv.change(c[0], DAY) is None                 # other mornings are another forecast


def test_single_morning_line():
    wp = dict(site="CABTP", lo="5", ml="9", hi="15")
    am = row("CABTP", last="2026-12-22", lo="1", ml="3", hi="6", source="system-day")
    pm = row("CABTP", last="2026-12-22", lo="2", ml="4", hi="7", source="system-day", writer="m/afternoon")
    plain = bv.draw(bv.calls([row(**wp)], "2026-12-21"), DAY, "light")
    morning, evening = (bv.calls([row(), row(**wp), am, pm], "2026-12-21", x) for x in (False, True))
    assert [(c["site"], c["alone"] and c["alone"]["ml"]) for c in morning] == [("CLN", None), ("CABTP", 3)]
    assert [c["alone"] and c["alone"]["ml"] for c in evening] == [None, 4]                  # the look's newest row
    assert bv.alone_text(evening[1]["alone"]) == 'Tue report alone: 2–7", most likely 4", 6"+ 20%'
    assert bv.height(morning[1]) == bv.height(morning[0]) + bv.ALONE and "alone" not in plain
    for theme in bv.THEMES:
        svg = bv.draw(evening, DAY, theme, True)
        assert svg.count('>Tue report alone: 2–7", most likely 4", 6"+ 20%<') == 1
        assert ">Winter Park, Tue report alone<" in svg and '>3" → 4"<' in svg
    assert "Winter Park Tue report alone 3" in bv.alt(evening, DAY, True)
    assert "alone" not in bv.draw([c for c in evening if c["site"] == "CLN"], DAY, "light", True)
    other = row("CABTP", first="2026-12-24", last="2026-12-24", source="system-day")
    assert bv.calls([row(**wp), other], "2026-12-21")[0]["alone"] is None                   # not a morning of this window
    low = {"day": DAY, "lo": 0.5, "ml": 1, "hi": 2, "am": None}
    assert "out of reach" in bv.alone_text(low) and "odds n/a" in bv.alone_text({**low, "lo": 0})


def test_odds():
    assert bv.odds(one(row())) == [(t, bs.chance(t, 10, 16, 30)) for t in (6, 12, 18, 24)]
    assert [t for t, _ in bv.odds(one(row(lo="3", ml="6", hi="11")))] == [6, 12]
    assert bv.odds(one(row(lo="0", ml="0", hi="3"))) == []


def test_window_text():
    d = dt.date
    assert bv.window_text(d(2026, 12, 22), d(2026, 12, 23)) == ("Mon to Wed morning", "Dec 22–23 morning reports")
    assert bv.window_text(d(2027, 1, 1), d(2027, 1, 1)) == ("Thu to Fri morning", "Jan 1 morning report")
    assert bv.window_text(d(2026, 12, 31), d(2027, 1, 3)) == ("Wed to Sun morning", "Dec 31–Jan 3 morning reports")


def timing(site="CABTP", before="4", lifts="2", after="1.5", day="2026-12-22", basis="RRFS 18z", writer="m/scan", report="3.5"):
    return {"issued": "2026-12-21", "site": site, "ski_day": day, "to_report": report, "before_chair": before, "lift_hours": lifts,
            "after_close": after, "basis": basis, "method": "m1", "writer": writer}


def test_part_never_larger_than_the_report():
    def our(site, call, last="2026-12-23", source="system"):
        return row(site, last=last, source=source, **dict(zip(("ml", "lo", "hi"), call.split(","))))

    def shown(part, rows):
        ds = bv.days([timing(before="6", report=part)], "2026-12-21")
        return bv.draw(bv.calls(rows, "2026-12-21"), DAY, "dark", ds=ds)
    total, alone = our("CABTP", "9,5,15"), our("CABTP", "4,2,7", "2026-12-22", "system-day")
    assert ">Tue report: most likely 4\", ~3.5\" of it since 4 pm Mon<" in shown("3.5", [total, alone])
    nearly = "Tue report: most likely 4{}, nearly all since 4 pm Mon"
    for part in ("4", "4.5"):                                            # as much as that report's most likely, or more
        svg = shown(part, [total, alone])
        assert f">{nearly.format(chr(34))}<" in svg and f"after close. {nearly.format(' in')}." in svg
        assert f"~{part}" not in svg and f"about {part}" not in svg
    lines = re.findall(r'y="([\d.]+)"[^>]*>(Winter Park|~6"|Tue report: most[^<]+)<', shown("4", [total, alone]))
    assert len({y for y, _ in lines[:3]}) == 3, lines                    # its own line: the words are too wide beside the name
    assert ">4 pm Mon to the Tue report: ~4.5\"<" in shown("4.5", [total])   # no number for that morning: the total caps it
    assert ">4 pm Mon to the Tue report: nearly all of the total<" in shown("4.5", [our("CABTP", "4,2,7")])
    assert f">{nearly.format(chr(34))}<" in shown("4.5", [our("CABTP", "4,2,7", "2026-12-22")])     # a one-morning call
    assert ">4 pm Mon to the Tue report: ~4.5\"<" in shown("4.5", [total, {**alone, "site": "SMASS"}, our("SMASS", "9,5,15")])   # another resort's


def test_part_is_read_against_its_own_morning():
    """The best day moved to Wed in the afternoon: Tue's part still goes beside Tue's own number."""
    tue = row("CABTP", last="2026-12-22", ml="4", lo="2", hi="7", source="system-day")
    wed = row("CABTP", first="2026-12-23", ml="8", lo="4", hi="12", source="system-day", writer="m/afternoon")
    cs = bv.calls([row("CABTP", ml="12", lo="6", hi="20"), tue, wed], "2026-12-21", True)
    assert cs[0]["alone"]["day"] == dt.date(2026, 12, 23)
    ds = bv.days([timing(before="6", report="4.5"), timing(before="6", report="4.5", day="2026-12-23")], "2026-12-21")
    assert [bv.since_close(d, cs) for d in ds] == ['Tue report: most likely 4", nearly all since 4 pm Mon',
                                                   'Wed report: most likely 8", ~4.5" of it since 4 pm Tue']


def test_report_hour_only_where_known():
    ds = bv.days([timing(s, before="6", report="4.5") for s in ("CABTP", "SMASS", "SCEC2", "CO070", "STORM")], "2026-12-21")
    assert {d["site"]: "Tue 5 am report" in bv.since_close(d, []) for d in ds} == {
        "CABTP": False, "SMASS": False, "SCEC2": True, "CO070": True, "STORM": True}


def test_mistyped_site_or_day_can_be_put_right():
    day, good = "2026-12-21", timing()
    with contextlib.redirect_stderr(io.StringIO()):
        for typo in (timing("WPARK"), timing(day="2026-12-32"), timing(day="2026-12-21")):
            lost = []
            assert len(bv.days([typo, timing(writer="m/afternoon")], day, True, lost)) == 1 and lost == [], typo
            for other in (timing("SMASS", "6.5"), timing(basis="RRFS 12z")):           # another resort's or another read's row
                lost = []
                bv.days([typo, other], day, False, lost)
                assert len(lost) == 1, (typo, other)
        lost = []
        bv.days([good, timing("WPARK")], day, False, lost)                             # only a later row puts it right
        assert lost == [("WPARK", "2026-12-22")]


def test_refused_row_has_no_stand_in():
    day, good, bad = "2026-12-21", timing(), timing(before="4", report="5", writer="m/afternoon")
    with contextlib.redirect_stderr(io.StringIO()) as err:
        lost = []
        assert bv.days([good, bad], day, True, lost) == [] and lost == [("CABTP", "2026-12-22")]
        assert "to_report" in err.getvalue()
        lost = []
        assert bv.days([good, bad], day, False, lost)[0]["report"] == 3.5 and lost == []          # the morning's picture
        assert len(bv.days([good, bad, timing(before="6", report="5", writer="m/afternoon")], day, True, lost)) == 1 and lost == []


def test_when_it_falls():
    rows = [timing(), timing("SMASS", "6.5"), timing(before="5", writer="m/afternoon")]
    got = [(d["site"], d["inches"][0]) for d in bv.days(rows, "2026-12-21")]
    assert got == [("SMASS", 6.5), ("CABTP", 4)]                        # most by last chair first; no afternoon row yet
    assert dict((d["site"], d["inches"][0]) for d in bv.days(rows, "2026-12-21", True))["CABTP"] == 5
    with contextlib.redirect_stderr(io.StringIO()) as err:
        bad = [timing(basis=""), timing(before=""), timing(after="-1"), timing(before="nan"), timing(day="2026-12-21"),
               timing(day="Tue"), timing("WPARK"), {**timing(writer="m1"), None: ["m/afternoon"]}, timing(before="inf"), {"issued": "2026-12-21", "site": "CABTP"}]
        assert bv.days(bad, "2026-12-21") == []
    assert err.getvalue().count("not drawn") == len(bad)
    assert bv.days([timing(before="2.66667", report="")], "2026-12-21")[0]["inches"][0] == 2.5
    cs = bv.calls([row()], "2026-12-21")
    svg = bv.draw(cs, DAY, "dark", ds=bv.days(rows, "2026-12-21"))
    xml.dom.minidom.parseString(svg)
    assert "When it falls: Tue Dec 22" in svg and "~6.5" in svg and "about 6.5 in before first chair" in svg
    assert "When it falls" not in bv.draw(cs, DAY, "dark")
    assert svg.count(">4 pm Mon to the Tue report: ~3.5\"<") == 2 and "after close. 4 pm Mon to the Tue report: about 3.5 in." in svg
    blank = bv.draw(cs, DAY, "dark", ds=bv.days([timing(report="")], "2026-12-21"))         # not read: said nowhere, never a 0
    assert "about 4 in before first chair" in blank and "4 pm Mon" not in blank and "None" not in blank
    none = bv.draw(cs, DAY, "dark", ds=bv.days([timing(report="0")], "2026-12-21"))         # read, and none by then: that is said
    assert ">4 pm Mon to the Tue report: ~0\"<" in none and "Tue report: about 0 in." in none
    old = {k: v for k, v in timing().items() if k != "to_report"}
    assert bv.days([old], "2026-12-21")[0]["report"] is None
    with contextlib.redirect_stderr(io.StringIO()) as err:                                   # a part can't pass its whole
        assert bv.days([timing(report="4.5"), timing(report="-1"), timing(report="x")], "2026-12-21") == []
    assert err.getvalue().count("not drawn") == 3
    with (pathlib.Path(bv.HERE) / "fixtures" / "day" / "live" / "timing.csv").open(encoding="utf-8") as fh:
        head = next(line for line in fh if not line.startswith("#")).strip().split(",")
    assert head == list(timing())                                       # the saved file has the columns read here; preflight.py holds the real one to them


def test_trend_labels():
    svg = bv.draw(bv.calls([row(issued="2026-12-19", ml="14"), row(issued="2026-12-20", ml="19", writer="m/afternoon"),
                            row()], "2026-12-21"), DAY, "light")
    assert re.findall(r">(\w{3} [ap]m)<", svg) == ["Sat am", "Sun pm", "Mon am"]
    assert "Mon am<" not in bv.draw(bv.calls([row()], "2026-12-21"), DAY, "light")     # one call is no trend


def test_every_site_has_a_name_and_stake():
    assert set(bv.NAMES) == set(bv.STAKES)


def test_draws_every_shape():
    rows = [row(hi="46", ml="28"), row("JHRV", lo="6.5", ml="12.5", hi="20", first="2026-12-31", last="2027-01-02"),
            row("SMASS", lo="0", ml="0", hi="3"), row("CO070", lo="1", ml="", hi="4"), row("NEWSITE", lo="0.5", ml="2", hi="5"),
            row("GTFM", writer="m/afternoon")]
    cs = bv.calls(rows, "2026-12-21", True)
    for theme in bv.THEMES:
        svg = bv.draw(cs, DAY, theme, True)
        doc = xml.dom.minidom.parseString(svg)
        assert "None" not in svg and "nan" not in svg
        xs = [float(t.getAttribute("x")) for t in doc.getElementsByTagName("text")]
        assert 0 <= min(xs) and max(xs) <= bv.W
        for t in ("NEWSITE", "Rendezvous Bowl, 9,580 ft", "Likely band and odds n/a", "new call", "Snow from Wed to Sat morning"):
            assert t in svg, t
    assert "Since this morning" not in bv.draw(cs, DAY, "light")


def test_bar_ends_on_scale():
    svg = bv.draw(bv.calls([row()], "2026-12-21"), DAY, "light")
    x = lambda v: bv.X0 + (bv.X1 - bv.X0) * v / 30                      # a 24"+ box needs room to 30
    b0, b1 = bs.band(10, 16, 30)
    for a, b in ((10, 30), (b0, b1)):
        assert re.search(f'<rect x="{x(a):.1f}" y="[0-9.]+" width="{x(b) - x(a):.1f}"', svg), (a, b)


def test_main_writes_pair_and_line():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "live" / "briefs").mkdir(parents=True)
        with open(d / "live" / "forecasts.csv", "w", newline="") as f:
            w = csv.DictWriter(f, list(row()))
            w.writeheader()
            w.writerows([row(), row(ml="18", writer="m/afternoon")])
        for args, stem in ((), "2026-12-21"), (("--afternoon",), "2026-12-21-pm"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                bv.main(["--issued", "2026-12-21", "--main", str(d), *args])
            line = out.getvalue().strip()
            assert ("16\" → 18\"" in line.replace("&quot;", '"')) == bool(args)
            assert "\n" not in line and all(f"{stem}.{t}.svg" in line for t in bv.THEMES)
            assert all((d / "live" / "briefs" / f"{stem}.{t}.svg").exists() for t in bv.THEMES)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bv.main(["--issued", "2026-12-25", "--main", str(d)])
        assert out.getvalue().startswith("no picture")


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
