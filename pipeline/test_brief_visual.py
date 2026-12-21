"""Checks for the brief's picture (pipeline/brief_visual.py): it shows the brief's own numbers and nothing else."""
import contextlib
import datetime as dt
import io
import pathlib
import sys
import tempfile
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import band_score as b  # noqa: E402
import brief_visual as v  # noqa: E402

DAY = "2026-12-20"
HEAD = "issued,site,start,end,snow_ml,source,snow_lo,snow_hi,snow_from,snow_to"
RAW = ["2026-12-20,SCEC2,2026-12-21,2026-12-22,7,system,3,12,2026-12-22,2026-12-23",
       "2026-12-20,JHRV,2026-12-21,2026-12-22,3,system,0,8,2026-12-21,2026-12-21",      # band and odds n/a
       "2026-12-20,CLN,2026-12-21,2026-12-22,16,system,10,30,2026-12-22,2026-12-23",
       "2026-12-20,CLN,2026-12-21,2026-12-22,17,nws,11,22,2026-12-22,2026-12-23",       # not ours
       "2026-12-20,STORM,2026-12-21,2026-12-22,8,system,,,2026-12-22,2026-12-23",       # no snow range
       "2026-12-19,CLN,2026-12-20,2026-12-21,13,system,9,20,2026-12-21,2026-12-22"]     # another day


def rows(raw=RAW):
    return [dict(zip(HEAD.split(","), x.split(","))) for x in raw]


def texts(svg):
    return [e.text for e in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")]


def test_same_rows_as_the_text():
    cs = v.calls(rows(), DAY)
    assert [c["site"] for c in cs] == ["CLN", "JHRV", "SCEC2"]      # fixed order, our ranged rows of the day only
    assert len(cs) == len(b.issued_lines(rows(), DAY, {}))


def test_odds_are_band_scores():
    for c in v.calls(rows(), DAY):
        if c["ok"]:
            for t, p in b.lines(c["lo"], c["ml"], c["hi"]):
                assert v.odds(c, t) == (p, f"{round(100 * p)}%")
    cln, jhrv, _ = v.calls(rows(), DAY)
    assert v.odds(cln, 6.0) == (0.95, "95%")          # the text drops 6" here (under half of 16"); same shape
    assert v.odds(jhrv, 6.0) == (None, "n/a")
    small = {"ok": True, "lo": 1, "ml": 2, "hi": 4}
    assert v.odds(small, 12.0) == (0.0, "≤5%")        # past 1.5x the high end: the text gives no number


def test_picture_shows_every_number():
    cs = v.calls(rows(), DAY)
    for theme in v.THEMES:
        got = texts(v.draw(cs, dt.date.fromisoformat(DAY), theme))
        for want in ('16"', '3"', '7"', "10", "30", "95%", "80%", "60%", "10%", "n/a", "Tue + Wed combined (Dec 22–23)"):
            assert want in got, (theme, want)
        assert got.count('16"') == 1                  # one total across the window, never repeated per day


def test_bar_ends_follow_the_numbers():
    svg = ET.fromstring(v.draw([c for c in v.calls(rows(), DAY) if c["site"] == "CLN"], dt.date.fromisoformat(DAY), "light"))
    rects = [(float(r.get("x")), float(r.get("width")), r.get("height")) for r in svg.iter("{http://www.w3.org/2000/svg}rect")
             if r.get("x")]
    per_in = (v.W - v.PAD - 84 - (v.PAD + v.NAME_W + 6)) / 30
    thin = next(r for r in rects if r[2] == "6.0")
    thick = next(r for r in rects if r[2] == "14.0")
    b0, b1 = b.band(10, 16, 30)
    assert abs(thin[1] - 20 * per_in) < 0.2 and abs(thick[1] - (b1 - b0) * per_in) < 0.2
    assert abs(thick[0] - thin[0] - (b0 - 10) * per_in) < 0.2


def test_overlapping_windows_get_their_own_row():
    raw = [RAW[2], "2026-12-20,CLN,2026-12-22,2026-12-23,5,system,2,9,2026-12-23,2026-12-24",
           "2026-12-20,CLN,2026-12-25,2026-12-26,6,system,2,9,2026-12-26,2026-12-27"]
    assert [len(r) for _, r in v.lanes(v.calls(rows(raw), DAY))] == [2, 1]


def test_labels_never_touch_or_reach_the_name():
    for amounts in ((5, 6, 7), (0, 0, 3), (0, 1, 2)):
        lo, ml, hi = v.spread(*amounts, lambda x: 6.5 * x)
        assert ml - lo >= 8 and hi - ml >= 8 and lo >= 0, amounts


def test_a_day_called_on_another_row_gets_no_dot():
    raw = [RAW[2], "2026-12-20,CLN,2026-12-22,2026-12-23,5,system,2,9,2026-12-23,2026-12-24"]
    got = texts(v.draw(v.calls(rows(raw), DAY), dt.date.fromisoformat(DAY), "light"))
    assert got.count("·") == 2 * 2                    # Dec 21 and 25 are uncalled, on each of the two rows


def test_missing_most_likely_still_shows_the_ends():
    raw = ["2026-12-20,CLN,2026-12-21,2026-12-22,,system,4,11,2026-12-22,2026-12-23"]
    got = texts(v.draw(v.calls(rows(raw), DAY), dt.date.fromisoformat(DAY), "light"))
    assert "4" in got and "11" in got and "?" in got


def test_cli_writes_both_themes_and_a_quiet_day_writes_nothing():
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        (d / "live" / "briefs").mkdir(parents=True)
        (d / "live" / "forecasts.csv").write_text("\n".join(["# note", HEAD] + RAW) + "\n", encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            v.main(["--main", str(d), "--issued", DAY])
            assert sorted(p.name for p in (d / "live" / "briefs").iterdir()) == [f"{DAY}.dark.svg", f"{DAY}.light.svg"]
            v.main(["--main", str(d), "--issued", "2026-12-18"])
        first, second = buf.getvalue().strip().split("\n")
        assert ET.fromstring(first.replace('"></picture>', '"/></picture>').replace('.svg">', '.svg"/>')).tag == "picture"
        assert second.startswith("no picture")
        assert len(list((d / "live" / "briefs").iterdir())) == 2


if __name__ == "__main__":
    fails = 0
    for name, f in sorted(globals().items()):
        if name.startswith("test_") and callable(f):
            try:
                f()
                print("ok  ", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
