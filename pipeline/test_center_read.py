"""Tests for center_read.py: python3 pipeline/test_center_read.py   (no network, invented numbers)"""
import contextlib
import datetime as dt
import io
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import center_read as cr  # noqa: E402

UTC = dt.timezone.utc


def store(at, center, short):
    """caic/ from {(run, site): (inches an hour by lead, printed total)}, shortrange/ from {run: {(model, site): (inches an hour, hours held)}}."""
    at = pathlib.Path(at)
    (at / "shortrange").mkdir()
    (at / "caic").mkdir()
    (at / "caic" / "runs.csv").write_text("run_utc,site,total_snow_in\n" + "".join(f"{r},{s},{t}\n" for (r, s), (_, t) in center.items()))
    for (r, s), (rate, _) in center.items():
        (at / "caic" / r).mkdir(exist_ok=True)
        (at / "caic" / r / f"{s}.csv").write_text("lead_h,snow_in\n" + "".join(f"{h},{rate(h) if h else 0}\n" for h in range(85)))
    for r, x in short.items():
        rows = [f"{r},{m},{c},resort,{0 if m == 'hrrr' else h - 1},{h},{v * h if m == 'hrrr' else v}" for (m, c), (v, hold) in x.items() for h in hold]
        (at / "shortrange" / f"{r[:8]}.csv").write_text("run_utc,model,site,point,lead_start_h,lead_end_h,inches\n" + "\n".join(rows) + "\n")
    return cr.Folder(at)


ALL = range(1, 25)
CENTER = {("2026122712", "COPPERMTN"): (lambda h: 0.1 if h <= 48 else 0.2, 24.0), ("2026122912", "COPPERMTN"): (lambda h: 0.1, 8.4),
          ("2026122912", "STEAMBOAT"): (lambda h: 0.0, 0.0),
          ("2026122712", "STEAMBOAT"): (lambda h: 0.1, 8.4)}
SHORT = {"2026122912": {("nbm", "CO070"): (0.2, ALL), ("hrrr", "CO070"): (0.25, ALL), ("nbm", "STORM"): (0.2, range(1, 24)), ("hrrr", "STORM"): (0.05, ALL)},
         "2026122712": {("nbm", "CO070"): (0.1, ALL), ("hrrr", "CO070"): (0.1, ALL), ("nbm", "STORM"): (0.1, ALL), ("hrrr", "STORM"): (0.1, ALL)}}


def test_how_it_did_counts_only_mornings_a_model_had_snow_for_and_never_fills_a_gap():
    with tempfile.TemporaryDirectory() as t:
        tree = store(t, CENTER, SHORT)
        rows = cr.record(tree, t, {("2026-12-28", "steamboat-summit"): 9, ("2026-12-30", "copper"): 5, ("2026-12-30", "steamboat-summit"): 4})
    assert [(x["d"], x["site"], x["fell"]) for x in rows] == [("2026-12-30", "CO070", 5)], rows     # Steamboat Dec 28: 2.4" in all three; Dec 30: under 3", and NBM short of an hour
    x = {k: round(rows[0][k], 2) for k in ("center", "nbm", "hrrr", "early")}
    assert x == {"center": 2.4, "nbm": 4.8, "hrrr": 6, "early": 9.6}, x                              # two days earlier: 24 hours of 0.2, doubled by the printed total
    text = cr.page([], {}, rows)
    assert '1 row with all three models, 1 storm: CAIC WRF 2 km 2.6" (-2.6"), NBM 0.2" (-0.2"), HRRR 1.0" (+1.0")' in text, text
    gap = cr.page([], {}, [{**rows[0], "nbm": None}])
    assert "| ? |" in gap and "Average miss" not in gap
    assert "None yet." in cr.page([], {}, [])


def test_the_next_three_mornings_beside_the_other_models():
    now = dt.datetime(2026, 12, 29, 22, tzinfo=UTC)
    app = {"short": {"d": "2026-12-30"}, "sites": {"CO070": {"short": {"hrrr": 1.0, "rrfs": 2.0}, "mornings": [{"d": "2026-12-30", "nbm": 3.0}, {"d": "2026-12-31", "nbm": 0.5}]}}}
    with tempfile.TemporaryDirectory() as t:
        table, used = cr.ahead(store(t, CENTER, SHORT), app, now)
    assert [d for d, _ in table] == ["2026-12-30", "2026-12-31", "2027-01-01"] and used["CO070"] == "2026-12-29T12:00Z"
    got = {k: v if v is None else round(v, 1) for k, v in table[0][1]["CO070"].items()}
    assert got == {"center": 2.4, "was": None, "nbm": 3.0, "hrrr": 1.0, "rrfs": 2.0}, got            # the older run is over 48 h old: no "run before"
    assert table[1][1]["CO070"]["nbm"] == 0.5 and table[1][1]["CO070"]["hrrr"] is None and table[0][1]["CABTP"]["center"] is None


def test_the_run_before_is_an_older_one():
    center = {("2026122912", "COPPERMTN"): (lambda h: 0.1, 8.4), ("2026122906", "COPPERMTN"): (lambda h: 0.2, 16.8)}
    with tempfile.TemporaryDirectory() as t:
        table, _ = cr.ahead(store(t, center, {}), None, dt.datetime(2026, 12, 29, 22, tzinfo=UTC))
    assert [round(table[0][1]["CO070"][k], 1) for k in ("center", "was")] == [2.4, 4.8]


def test_a_mountain_the_newest_run_lacks_is_not_set_beside_itself():
    center = {("2026122912", "STEAMBOAT"): (lambda h: 0.3, 25.2)} | {(f"20261229{z}", s): (lambda h, v=v: v, 84 * v) for z, v in (("00", 0.1), ("06", 0.2)) for s in ("STEAMBOAT", "COPPERMTN")}
    with tempfile.TemporaryDirectory() as t:
        table, _ = cr.ahead(store(t, center, {}), None, dt.datetime(2026, 12, 29, 20, tzinfo=UTC))
    row = table[1][1]
    assert [round(row[c][k], 1) for c in ("STORM", "CO070") for k in ("center", "was")] == [7.2, 4.8, 4.8, 2.4], row


def test_a_blank_correction_takes_a_report_away_and_two_mountains_are_not_averaged():
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "live").mkdir()
        (pathlib.Path(t) / "live" / "reported.csv").write_text("morning,resort,snow_24h,kind\n2026-12-30,copper,12,reported\n2026-12-30,snowmass,7,reported\n2026-12-30,winterpark,5,history\n2026-12-30,copper,,reported\n")
        assert cr.reports(pathlib.Path(t)) == {("2026-12-30", "snowmass"): 7}
    assert "Average miss" not in cr.page([], {}, [{"d": "2026-12-30", "site": "SMASS", "fell": 7, "center": 5, "nbm": 4, "hrrr": 3, "early": None}])


def test_after_the_season_it_asks_for_nothing():
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        assert cr.main(["--now", "2027-05-02T12:00Z"]) == 0
    assert "leave it out" in said.getvalue()


def test_nothing_saved_says_so():
    said = io.StringIO()
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(said):
        assert cr.main(["--runs", t]) == 1
    assert "could not be read" in said.getvalue() and "Data gaps" in said.getvalue()


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
