"""Tests for band_score.py (synthetic rows only). Run: python pipeline/test_band_score.py"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import band_score as b  # noqa: E402


def test_method_example():
    # playbook/method.md §4: 11-30", most likely 18" -> likely 14-24"; 12"+ 85%, 18"+ 50%, 24"+ 25%; 6" dropped (< 9)
    assert b.band(11, 18, 30) == (14, 24)
    assert b.lines(11, 18, 30) == [(12.0, 0.85), (18.0, 0.5), (24.0, 0.25)]


def test_na_reasons():
    assert b.na_reason(0, 0, 3) == "most likely 0"
    assert b.na_reason(0, 4, 9) == "low 0"
    assert b.na_reason(4, 4, 9) == "a tie or out of order"
    assert b.na_reason(None, 4, 9) == "a missing number"
    assert b.na_reason(2, 4, 9) is None


def test_cap_and_drop():
    # far above the high end: dropped over 1.5x hi; low lines capped at 95%
    assert all(t <= 1.5 * 8 for t, _ in b.lines(2, 4, 8))
    assert b.chance(6, 10, 12, 30) == 0.95
    assert b.chance(30, 2, 3, 4) == 0.05


def test_half_up():
    assert b.half_up(2.5) == 3 and b.half_up(3.5) == 4 and b.half_up(2.49) == 2


def test_grade_and_counts():
    rows = [{"unit": "A", "lo": 11, "ml": 18, "hi": 30, "obs": 20},    # inside 14-24
            {"unit": "A", "lo": 11, "ml": 18, "hi": 30, "obs": 30},    # above
            {"unit": "B", "lo": 0, "ml": 3, "hi": 8, "obs": 7},        # n/a, 6"+
            {"unit": "C", "lo": 2, "ml": 4, "hi": 9, "obs": None}]     # not graded
    g = b.grade_rows(rows)
    assert g["not_graded"] == 1 and g["na_graded"] == 1 and g["na_6in"] == 1 and g["na"] == {"low 0": 1}
    assert [x["pos"] for x in g["graded"]] == ["inside", "above"]
    c = b.band_cell(g["graded"])
    assert c["size"] == "counts" and c["inside"] == 1 and c["above"] == 1
    # the line verifies at report >= line
    assert (18.0, 0.5, True) in g["graded"][1]["lines"] and (24.0, 0.25, False) in g["graded"][0]["lines"]


def test_labels_need_rows_and_units():
    narrow = [{"unit": i % 12, "pos": "inside" if i % 5 == 0 else "above", "lines": []} for i in range(40)]
    c = b.band_cell(narrow)
    assert c["size"] == "label" and c["label"] == "too narrow"
    few_units = [dict(x, unit=x["unit"] % 5) for x in narrow]
    assert b.band_cell(few_units)["size"] == "share" and b.band_cell(few_units)["label"] == ""
    assert b.band_cell(narrow[:25])["size"] == "share"
    assert b.band_cell(narrow[:19])["size"] == "counts"


def test_odds_label_and_determinism():
    items = [(i % 15, i, 6.0, 0.8, i % 4 == 0) for i in range(60)]   # stated 80%, observed 25%
    c = b.odds_cell(items)
    assert c["label"] == "overstated" and abs(c["diff"] - (0.25 - 0.8)) < 1e-9
    assert b.odds_cell(items)["ci"] == c["ci"]
    ok = [(i % 15, i, 6.0, 0.5, i % 2 == 0) for i in range(60)]
    assert b.odds_cell(ok)["label"] == "consistent"


def test_brier_reference_is_per_line():
    # ChatGPT, PR 85: 6" reached 3 of 4, 12" reached 0 of 4. Pooled share .375 would give .234; per line it is
    # (4 * .75 * .25 + 0) / 8 = .09375.
    items = [(i, i, 6.0, 0.5, i < 3) for i in range(4)] + [(i, i, 12.0, 0.2, False) for i in range(4)]
    c = b.odds_cell(items)
    assert abs(c["brier_ref"] - 0.09375) < 1e-9
    assert abs(b.odds_cell(items[:4])["brier_ref"] - 0.1875) < 1e-9   # one line alone: unchanged


def test_odds_minimums_count_rows_not_lines():
    # ChatGPT, PR 85: 10 rows from 10 units with three lines each is 30 lines but 10 rows: counts only, no label
    items = [(u, u, t, 0.8, False) for u in range(10) for t in (6.0, 12.0, 18.0)]
    c = b.odds_cell(items)
    assert c["n"] == 30 and c["rows"] == 10 and c["size"] == "counts" and c["label"] == ""
    line = b.odds_line("all lines", c)
    assert "%" not in line and "10 rows" in line   # counts only: no stated share printed
    many = [(u % 12, u, t, 0.8, False) for u in range(30) for t in (6.0, 12.0)]
    assert b.odds_cell(many)["size"] == "label"


def test_summary_has_no_row_amounts():
    rows = [{"unit": f"R{i}", "set": "main", "lo": 3, "ml": 6, "hi": 12, "obs": 7.3, "keep": True} for i in range(3)]
    md = b.summary([], rows, [], rows)
    assert "7.3" not in md


def test_brief_text_abasin_shows_18():
    # ChatGPT, PR 85: the Dec 20 brief's A-Basin line (3-12", most likely 7") left out 18", which sits at exactly
    # 1.5x the high end and is kept by the rule ("over 1.5x" drops, "at" keeps)
    assert b.brief_text(3, 7, 12) == 'likely 4–9". Odds (est.): 6"+ 60%, 12"+ 10%, 18"+ 5%.'
    assert b.brief_text(11, 18, 30) == 'likely 14–24". Odds (est.): 12"+ 85%, 18"+ 50%, 24"+ 25%.'   # SCAN.md example


def test_brief_text_na():
    assert b.brief_text(0, 3, 8) == "band and odds n/a (low 0)."
    assert b.brief_text(5, 5, 9) == "band and odds n/a (a tie or out of order)."
    assert b.brief_text(None, 4, 9) == "band and odds n/a (a missing number)."


def test_brief_cli():
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        b.main(["--brief", "3", "7", "12"])
    assert buf.getvalue().strip().endswith('18"+ 5%.')


def test_issued_lines_fixture():
    head = "issued,site,start,end,snow_ml,source,snow_lo,snow_hi,snow_from,snow_to".split(",")
    raw = ["2026-12-20,SCEC2,2026-12-21,2026-12-22,7,system,3,12,2026-12-22,2026-12-23",      # band
           "2026-12-20,JHRV,2026-12-21,2026-12-22,3,system,0,8,2026-12-21,2026-12-21",        # n/a, one morning
           "2026-12-20,CLN,2026-12-21,2026-12-22,16,nws,11,19,2026-12-22,2026-12-23",         # not ours
           "2026-12-20,STORM,2026-12-21,2026-12-22,8,system,,,2026-12-22,2026-12-23",         # no snow range
           "2026-12-19,CLN,2026-12-20,2026-12-21,16,system,10,30,2026-12-21,2026-12-22"]      # another day
    rows = [dict(zip(head, x.split(","))) for x in raw]
    out = b.issued_lines(rows, "2026-12-20", {"SCEC2": "arapahoebasin"})
    assert out == ['SCEC2 (arapahoebasin), Tue + Wed combined (reports 2026-12-22..2026-12-23): 3–12", most likely 7", '
                   'likely 4–9". Odds (est.): 6"+ 60%, 12"+ 10%, 18"+ 5%.',
                   'JHRV, Mon (reports 2026-12-21..2026-12-21): 0–8", most likely 3", band and odds n/a (low 0).']
    # the same rows the grader reads: the brief and the grade can't pick different rows
    assert len(b.system_ranged(rows)) == 3


def test_same_day_revision():
    head = "issued,site,start,end,snow_ml,source,snow_lo,snow_hi,snow_from,snow_to".split(",")
    raw = ["2026-12-21,SMASS,2026-12-22,2026-12-23,11,system,5,18,2026-12-22,2026-12-23",
           "2026-12-21,STORM,2026-12-22,2026-12-23,6,system,2,11,2026-12-22,2026-12-23",
           "2026-12-21,SMASS,2026-12-22,2026-12-23,9,system,5,17,2026-12-22,2026-12-23",
           "2026-12-21,SMASS,2026-12-22,2026-12-23,10,system,5,17,2026-12-22,2026-12-23"]
    rows = [dict(zip(head, x.split(","))) for x in raw]
    out = b.issued_lines(rows, "2026-12-21", {})
    assert [("[current number" in x) for x in out] == [False, False, False, True], out
    assert [("[replaced later today" in x) for x in out] == [True, False, True, False], out
    # the live grade reads one row of the call only, the first where no morning update logged one
    import json
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        (t / "live").mkdir()
        (t / "pipeline").mkdir()
        (t / "live" / "forecasts.csv").write_text("\n".join([",".join(head)] + raw) + "\n", encoding="utf-8")
        (t / "live" / "reported.csv").write_text("morning,resort,snow_24h,kind,window\n", encoding="utf-8")
        (t / "pipeline" / "obs.json").write_text(json.dumps({"sites": [], "reports": {}}), encoding="utf-8")
        assert [(r["site"], r["ml"]) for r in b.load_live(t)] == [("SMASS", 11.0), ("STORM", 6.0)]
        # an overnight row, then the morning's: that one is graded, and the newest line is the current number even when it is the graded one
        by = lambda *runs: [f"{x},opus-5.6/{r}" for x, r in zip([raw[0], raw[2], raw[3]], runs)]
        for runs, graded in ((("scan", "morning"), 9.0), (("scan", "morning", "afternoon"), 9.0), (("scan", "afternoon"), 11.0), (("scan", "short@12:21"), 11.0), (("short@12:21", "scan"), 9.0)):
            (t / "live" / "forecasts.csv").write_text("\n".join([",".join(head + ["writer"])] + by(*runs)) + "\n", encoding="utf-8")
            assert [r["ml"] for r in b.load_live(t)] == [graded], runs
            if runs[0].startswith("short"):
                continue                # never written before the day's first
            out = b.issued_lines(b.read_forecasts(t), "2026-12-21", {})
            assert ["[current number" in x for x in out] == [False] * (len(runs) - 1) + [True], out
            assert ["[replaced later today" in x for x in out] == [True] * (len(runs) - 1) + [False], out


def test_start_range():
    """playbook/model-trust.md, "Ranges widen with distance"."""
    assert b.start_shares(9, 4) == (0.33, 2.2) and b.start_shares(6, 6) == (0.33, 2.2), "9 inches and under"
    assert b.start_shares(30, 7) == (0.34, 2.0) and b.start_shares(18, 9) == (0.34, 2.0), "18 inches and over"
    assert [b.start_shares(12, d) is None for d in (1, 3, 4, 9, 10)] == [True, True, False, False, True]
    assert b.start_shares(5.9, 5) is None
    for d in (4, 7):       # a bigger call never gets a smaller end
        for i in (0, 1):
            ends = [m * b.start_shares(m, d)[i] for m in range(6, 41)]
            assert ends == sorted(ends)
        for m in range(6, 41):
            lo, hi = b.start_shares(m, d)
            assert 0.5 <= m * lo < m < m * hi
    assert b.range_text(14, 7) == "start at 4\u201331\", most likely 14\"", b.range_text(14, 7)
    assert "by judgment" in b.range_text(4, 5) and "by judgment" in b.range_text(12, 3)


def test_colorados_range():
    """playbook/model-trust.md, "Colorado's ranges come from past storms"."""
    at = b.learned_range
    assert at("STORM", 9, 3, 3) == (4, 16) and at("SCEC2", 7, 4, 3) == (2, 12) and at("CABTP", 4, 1, 1) == (2, 8), "worked by the research script's own curve"
    for call in (("CLN", 9, 4, 3), ("HIGH", 9, 4, 3), ("STORM", 9, 2, 2), ("STORM", 9, 9, 3), ("STORM", 9, 4, 1), ("STORM", 9, 4, 4), ("STORM", 2, 4, 3), ("STORM", 25, 4, 3),
                 ("SCEC2", 6, 1, 1), ("STORM", 1, 1, 1), ("STORM", 16, 1, 1), ("STORM", None, 4, 3), (None, 9, 4, None)):
        assert at(*call) is None, call
    for site, first, n, sizes in [(s, d, 3, range(3, 25)) for s in b.STORM_PLACE for d in b.STORM_FIRST] + [(s, 1, 1, range(2, 16)) for s in b.NEXT_PLACES]:
        got = [at(site, m, first, n) for m in sizes]
        assert all(1 <= lo < m < hi for (lo, hi), m in zip(got, sizes)), "always gives a band and odds"
        assert got == sorted(got) and [h for _, h in got] == sorted(h for _, h in got), "a bigger call never gets a smaller end"
    assert b.range_text(9, 3, "STORM", 3).startswith("start at 4\u201316\", most likely 9\"") and b.range_text(9, 4, "STORM", 4) == b.range_text(9, 4), "a longer storm: the old card"
    assert "--at takes" in b.range_text(9, 4, "HIGH", 3) and "--at takes" in b.range_text(4, 1, "cabtp", 1) and "by judgment" in b.range_text(8, 4, "SMASS", 1)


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
